"""Copier rendering and Git-backed updates with file ownership checks."""

from __future__ import annotations

import io
import os
import re
import shutil
import tarfile
import tempfile
from fnmatch import fnmatchcase
from pathlib import Path

from copier import run_copy
from copier._main import Worker
from copier._settings import SettingsModel
from copier.errors import CopierError
from . import git_standard, versions

from .core import (
    TEMPLATE_DIRECTORY, Error, Project, atomic_write, bundle, check, git, json_text, linked,
    parse_yaml, portable, read_json, read_yaml, safe_file, scoped, yaml_text,
)
from .modules import assert_trusted_assets, discover, expected_lock, lock_check, read_lock, text_hash


BASE = ".blueprint/base.json"
ANSWERS = ".copier-answers.yml"
LOCK = "blueprint.lock.yml"
MANIFEST = ".blueprint/manifest.yml"
VERSION = ".blueprint/VERSION"
WRITABLE = {"managed", "shared"}
FIXED_ANSWERS = ("project_name", "project_id", "description", "project_type", "languages")
PROTECTED = ("code", "docs", "config", "docker", "openspec", ".git", ".local", "artifacts")


def matches(name: str, pattern: str) -> bool:
    if pattern.startswith("**/"):
        suffix = pattern[3:]
        return matches(name, suffix) or any(
            matches(name[index + 1 :], suffix) for index, char in enumerate(name) if char == "/"
        )
    if pattern.endswith("/**"):
        return name.startswith(pattern[:-2])
    return fnmatchcase(name, pattern)


def files(root: Path, *, ignore_bytecode: bool = False) -> dict[str, Path]:
    inventory = {}
    seen = set()
    for folder, dirs, names in os.walk(root, followlinks=False):
        if ignore_bytecode:
            dirs[:] = [name for name in dirs if name != "__pycache__"]
        for name in sorted(dirs + names):
            path = Path(folder) / name
            relative = portable(path.relative_to(root).as_posix())
            if linked(path) or relative.casefold() in seen:
                raise Error(f"Invalid or duplicate distribution path: {relative}")
            seen.add(relative.casefold())
            if name in names:
                if not path.is_file():
                    raise Error(f"Unsupported distribution file: {relative}")
                inventory[relative] = path
    return inventory


def verify(inventory: dict, declaration: dict) -> None:
    check("distribution", declaration)
    for required in declaration["required"]:
        portable(required)
        if required not in inventory:
            raise Error(f"Distribution is missing required file: {required}")
    for name in inventory:
        if any(matches(name, pattern) for pattern in declaration["forbidden"]):
            raise Error(f"Distribution contains forbidden file: {name}")
        if not any(matches(name, pattern) for pattern in declaration["allowed"]):
            raise Error(f"Distribution contains undeclared file: {name}")
        if not inventory[name].is_file():
            raise Error(f"Distribution contains unsupported file: {name}")
        try:
            inventory[name].read_text(encoding="utf-8")
        except UnicodeDecodeError:
            raise Error(f"Distribution files must be UTF-8 text: {name}") from None


def manifest(project: Project) -> dict:
    data = read_yaml(project.require(MANIFEST))
    check("manifest", data)
    if data["blueprint_version"] != project.version():
        raise Error("Manifest and VERSION disagree")
    for path in data["root_exceptions"]:
        if "/" in portable(path) or path.endswith("/") or path in {LOCK, ANSWERS, "project.yml"}:
            raise Error("Ownership exceptions must name an eligible root file")
    by_pattern = {}
    for rule in data["rules"]:
        key = rule["pattern"]
        if key.endswith("/**"):
            portable(key[:-3])
        else:
            portable(key)
        if key.casefold() in by_pattern:
            raise Error(f"Duplicate ownership rule: {key}")
        by_pattern[key.casefold()] = rule["owner"]
    for prefix in (*PROTECTED, *(project.logical(key) for key in project.data["paths"])):
        for rule in data["rules"]:
            pattern = rule["pattern"].removesuffix("/**").casefold()
            lower = prefix.casefold()
            if rule["owner"] in WRITABLE and (
                pattern == lower or pattern.startswith(lower + "/") or
                (rule["pattern"].endswith("/**") and lower.startswith(pattern + "/"))
            ):
                raise Error(f"Ownership rule assigns protected project path: {prefix}")
    mandatory = {MANIFEST: "managed", VERSION: "managed", BASE: "generated",
                 ANSWERS: "generated", LOCK: "generated", "project.yml": "project"}
    for name, expected in mandatory.items():
        if owner(name, data, project) != expected:
            raise Error(f"Ownership of {name} must remain {expected}")
    return data


def owner(name: str, policy: dict, project: Project) -> str:
    if name in policy["root_exceptions"]:
        return policy["root_exceptions"][name]
    protected = (*PROTECTED, *(project.logical(key) for key in project.data["paths"]))
    if any(name.casefold() == prefix.casefold() or name.casefold().startswith(prefix.casefold() + "/")
           for prefix in protected):
        if name.startswith("openspec/"):
            return "tool_managed"
        if name.startswith((".local/", "artifacts/")):
            return "generated"
        return "project"
    exact = next((rule["owner"] for rule in policy["rules"] if rule["pattern"] == name), None)
    if exact:
        return exact
    prefixes = [rule for rule in policy["rules"] if matches(name, rule["pattern"])]
    return max(prefixes, key=lambda r: len(r["pattern"]))["owner"] if prefixes else "project"


def template_directory(settings: object) -> str:
    directives = {"_subdirectory", "_answers_file", "_templates_suffix", "_min_copier_version"}
    if (
        not isinstance(settings, dict)
        or any(not isinstance(key, str) or (key.startswith("_") and key not in directives) for key in settings)
        or settings.get("_subdirectory") not in (TEMPLATE_DIRECTORY, "template")
        or settings.get("_answers_file") != ANSWERS
    ):
        raise Error("Template has unsupported Copier directives")
    return settings["_subdirectory"]


def write_git_snapshot(source: Path, revision: str, staging: Path) -> str:
    try:
        commit = git_standard.output(
            source, "rev-parse", "--verify", "--end-of-options", f"{revision}^{{commit}}",
        ).strip()
    except FileNotFoundError:
        raise Error("Git is required") from None
    if not re.fullmatch(r"[0-9a-f]{40,64}", commit):
        raise Error("Git did not return a commit identifier")
    # Read the chosen commit's config so historic template tags remain usable.
    settings = parse_yaml(git_standard.output(source, "show", f"{commit}:copier.yml"), "copier.yml")
    directory = template_directory(settings)
    proc = git_standard.query(
        source, "archive", "--format=tar", commit, "--", "copier.yml", "distribution.yml", directory, binary=True,
    )
    if proc.returncode:
        diagnostic = " ".join(proc.stderr.decode("utf-8", "replace").split())
        detail = f": {diagnostic[:240]}" if diagnostic else f" (Git exit {proc.returncode})"
        raise Error("Could not read the template at the selected Git revision" + detail)
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(proc.stdout)) as archive:
        for member in archive:
            identifier = portable(member.name).casefold()
            if identifier in seen:
                raise Error("Template Git snapshot contains colliding portable paths")
            seen.add(identifier)
            path = scoped(staging, member.name)
            if member.isdir():
                path.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                atomic_write(path, archive.extractfile(member).read())
            else:
                raise Error("Template Git snapshot contains a link or special file")
    return commit


def prepare_source(staging: Path, source: Path | None, ref: str | None) -> str:
    if (source is None) != (ref is None):
        raise Error("--template and --ref must be provided together")
    if source is not None:
        if not source.is_dir() or linked(source):
            raise Error("--template must be an approved local Git checkout")
        return write_git_snapshot(source, ref, staging)
    original = bundle()
    for name in ("copier.yml", "distribution.yml"):
        shutil.copyfile(safe_file(original, name), staging / name)
    template = original / TEMPLATE_DIRECTORY
    # pip can compile Python data files in site-packages when it installs the wheel.
    installed_bundle = original == Path(__file__).resolve().parent / "_bundle"
    for name, path in files(template, ignore_bytecode=installed_bundle).items():
        destination = scoped(staging, f"{TEMPLATE_DIRECTORY}/{name}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, destination)
    return "bundled"


class _WindowsStagingWorker(Worker):
    def _sync_git_index_executable_bit(self, dst_relpath: Path, src_mode: int) -> None:
        # Copier 9.19.1 probes Git for every rendered file. The temporary output
        # has no tracked files, even when it sits inside the caller's repository.
        pass


def copy_to_staging(source: Path, output: Path, data: dict) -> None:
    options = dict(data=data, defaults=True, quiet=True, settings=SettingsModel(), unsafe=False, skip_tasks=True)
    if os.name == "nt":
        with _WindowsStagingWorker(src_path=str(source), dst_path=output, **options) as worker:
            worker.run_copy()
    else:
        run_copy(str(source), output, **options)


def render(staging: Path, output: Path, data: dict, source: Path | None, ref: str | None) -> tuple[dict, str]:
    staging.mkdir()
    identifier = prepare_source(staging, source, ref)
    directory = template_directory(read_yaml(safe_file(staging, "copier.yml")))
    try:
        copy_to_staging(staging, output, data)
    except CopierError:
        raise Error("Copier could not render the selected template") from None
    inventory = files(output)
    verify(inventory, read_yaml(safe_file(staging, "distribution.yml")))
    if BASE in inventory:
        raise Error("The template must not supply its generated update baseline")
    project = Project.load(output, exact=True)
    manifest(project)
    catalog = discover(project)
    template_catalog = safe_file(staging, f"{directory}/.blueprint/manifest.yml").parent / "modules"
    if {item.name for item in template_catalog.iterdir() if item.is_dir()} != catalog.keys():
        raise Error("The rendered module catalog is incomplete")
    lock_check(project, catalog)
    stored = {"_src_path": "devblueprint", "_commit": identifier, **data}
    atomic_write(output / ANSWERS, yaml_text(stored))
    return inventory, identifier


def baseline(project: Project, inventory: dict, revision: str, ownership_project: Project | None = None) -> dict:
    policy = manifest(project)
    tracked = {}
    for name, path in sorted(inventory.items()):
        ownership = owner(name, policy, ownership_project or project)
        if ownership in WRITABLE:
            tracked[name] = {"sha256": text_hash(path.read_bytes()), "owner": ownership}
    return {"schema_version": 1, "blueprint_version": project.version(), "revision": revision, "files": tracked}


def read_base(project: Project) -> dict:
    data = read_json(project.require(BASE))
    if (not isinstance(data, dict) or set(data) != {"schema_version", "blueprint_version", "revision", "files"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1
            or data["blueprint_version"] != project.version() or not isinstance(data["files"], dict)
            or not isinstance(data["revision"], str)
            or not re.fullmatch(r"bundled|[0-9a-f]{40,64}", data["revision"])):
        raise Error("Invalid update baseline")
    for name, item in data["files"].items():
        if portable(name) != name or not isinstance(item, dict) or set(item) != {"sha256", "owner"} or (
            item["owner"] not in WRITABLE or not isinstance(item["sha256"], str)
            or not re.fullmatch(r"[0-9a-f]{64}", item["sha256"])
        ):
            raise Error("Invalid file in the update baseline")
    if any(data["files"].get(name, {}).get("owner") != "managed" for name in (VERSION, MANIFEST)):
        raise Error("The update baseline is missing its managed version or manifest")
    return data


def create(destination: Path, data: dict, source: Path | None, ref: str | None, *, plan: bool) -> dict:
    if destination.exists() or linked(destination):
        raise Error("Destination already exists")
    if not destination.parent.is_dir():
        raise Error("Destination parent must already exist")
    with tempfile.TemporaryDirectory(dir=destination.parent) as temporary:
        staging = Path(temporary)
        output = staging / "rendered"
        inventory, revision = render(staging / "source", output, data, source, ref)
        project = Project.load(output, exact=True)
        version = project.version()
        atomic_write(output / BASE, json_text(baseline(project, inventory, revision)))
        if not plan:
            git(output, "init", "--quiet", "--initial-branch=main", "--template=")
            if destination.exists() or linked(destination):
                raise Error("Destination was created during generation")
            output.rename(destination)
        return {
            "destination": str(destination), "plan": plan, "blueprint_version": version,
            "revision": revision, "files": sorted([*inventory, BASE]),
        }


def current_bytes(project: Project, name: str) -> bytes | None:
    path = project.path(name)
    if not path.exists():
        return None
    if not path.is_file():
        raise Error(f"Expected a file at {name}")
    return path.read_bytes()


def updates(project: Project, source: Path | None, ref: str | None, *, plan: bool, preserve: list[str]) -> dict:
    head = git(project.root, "rev-parse", "--verify", "HEAD")
    if Path(git(project.root, "rev-parse", "--show-toplevel")).resolve() != project.root:
        raise Error("The project must be at the root of its Git repository")
    if git(project.root, "status", "--porcelain=v1", "--untracked-files=all"):
        raise Error("Commit or stash the working tree before updating")
    policy = manifest(project)
    old = read_base(project)
    requested = {portable(name) for name in preserve}
    answers = read_yaml(project.require(ANSWERS))
    if not isinstance(answers, dict) or set(answers) != {*FIXED_ANSWERS, "_src_path", "_commit"} or (
        answers["_src_path"] != "devblueprint" or answers["_commit"] != old["revision"]
    ):
        raise Error("Copier answers are inconsistent with the update baseline")
    if source is None and old["revision"] != "bundled":
        raise Error("A Git-based project update requires explicit --template and --ref")
    data = {key: answers[key] for key in FIXED_ANSWERS}
    retired = "openspec"
    active_project = Project(project.root, project.data | {"modules": {
        name: value for name, value in project.data["modules"].items() if name != retired}})
    current_catalog = discover(active_project, retirement_update=True)
    with tempfile.TemporaryDirectory() as temporary:
        staging = Path(temporary)
        output = staging / "rendered"
        inventory, revision = render(staging / "source", output, data, source, ref)
        target = Project(output, active_project.data)
        replacement = baseline(target, inventory, revision, project)
        target_policy = manifest(target)
        if versions.require(target.version()) < versions.require(project.version()):
            raise Error("Blueprint downgrades are unsupported")
        target_catalog = discover(target)
        target_lock = expected_lock(target, target_catalog, read_lock(target)["cli_version_range"])
        current_lock = read_lock(project, updating_to=target.version())
        current_active = current_lock | {"modules": {
            name: value for name, value in current_lock["modules"].items() if name != retired}}
        if current_active != expected_lock(active_project, current_catalog, current_lock["cli_version_range"]):
            raise Error("Lockfile differs from the active catalog. Review the existing installation before updating.")
        before_modules, after_modules = current_active["modules"], target_lock["modules"]
        promoted = set(after_modules) - set(before_modules)
        if (any(after_modules.get(name) != entry for name, entry in before_modules.items())
                or any(target_catalog[name].get("activation", {}).get("policy") != "required" for name in promoted)):
            raise Error("The target changes active lock entries. Review the new package and resolve versions explicitly.")
        for name in target_lock["modules"]:
            assert_trusted_assets(target, name, target_catalog)

        actions, conflicts, preserved, pending = [], [], [], {}
        resolved = set()
        for name in sorted(old["files"].keys() | replacement["files"].keys()):
            previous, future = old["files"].get(name), replacement["files"].get(name)
            if owner(name, policy, project) not in WRITABLE or owner(name, target_policy, project) not in WRITABLE:
                # A new managed path was unknown in the old manifest. It may be added if unoccupied.
                if previous or not future or name in policy["root_exceptions"]:
                    preserved.append(name)
                    replacement["files"].pop(name, None)
                    continue
            if previous == future:
                continue
            before = current_bytes(project, name)
            actual = text_hash(before) if before is not None else None
            if (previous and actual != previous["sha256"]) or (previous is None and before is not None):
                # Adopt an identical preinstalled managed file without rewriting it.
                # An occupied path with different content still requires review.
                if future and actual == future["sha256"] and (previous or (
                    owner(name, policy, project) == future["owner"] == "managed"
                )):
                    preserved.append(name)
                    continue
                if name in requested and previous and previous["owner"] == owner(name, policy, project) == "shared" and (
                    future is None or future["owner"] == "shared"
                ):
                    resolved.add(name)
                    preserved.append(name)
                    continue
                conflicts.append({"path": name, "reason": "local content or ownership differs"})
                continue
            action = "remove" if future is None else "add" if previous is None else "replace"
            after = inventory[name].read_bytes() if future else None
            pending[name] = (before, after)
            actions.append({"path": name, "action": action})
        if requested - resolved:
            raise Error("--preserve accepts only paths in an active shared-file conflict")
        retired_assets = project.path(f".blueprint/modules/{retired}")
        if retired_assets.is_dir():
            for path in retired_assets.rglob("*"):
                if path.is_file() or linked(path):
                    relative = path.relative_to(project.root).as_posix()
                    if relative not in pending and not any(row["path"] == relative for row in conflicts):
                        conflicts.append({"path": relative, "reason": "retired asset is not an unchanged managed file"})
        if active_project.data != project.data:
            pending["project.yml"] = (current_bytes(project, "project.yml"), yaml_text(active_project.data).encode("utf-8"))
            actions.append({"path": "project.yml", "action": "remove retired module configuration"})
        from . import lifecycle_migration, roadmap

        documents = []
        retired_manifest = f".blueprint/modules/{retired}/module.yml"
        retiring = retired in current_lock["modules"] or (
            retired_manifest in pending and pending[retired_manifest][1] is None
        )
        if retiring and not conflicts:
            generated = lifecycle_migration.retire_generated(project)
            if pending.keys() & generated.keys():
                raise Error("Generated cleanup overlaps a managed update action")
            pending.update(generated)
            documents = lifecycle_migration.plan_retirement(roadmap.Roadmap(project), pending)["items"]
            actions.extend({"path": name, "action": "remove verified legacy generated file"} for name in generated)
        for name, after in {
            ANSWERS: (output / ANSWERS).read_bytes() if revision != old["revision"] else None,
            LOCK: yaml_text(target_lock).encode("utf-8") if target_lock != current_lock else None,
            BASE: json_text(replacement).encode("utf-8") if replacement != old else None,
        }.items():
            if after is not None:
                pending[name] = (current_bytes(project, name), after)
                actions.append({"path": name, "action": "replace"})
        result = {
            "ok": not conflicts, "plan": plan, "from_version": project.version(),
            "to_version": target.version(), "target_revision": revision, "git_backup": head,
            "actions": actions, "preserved": preserved, "conflicts": conflicts,
            "required_modules_added": sorted(promoted),
            "retired_documents": documents,
        }
        if not plan and not conflicts:
            if git(project.root, "rev-parse", "--verify", "HEAD") != head or git(
                project.root, "status", "--porcelain=v1", "--untracked-files=all",
            ):
                raise Error("Git changed during update planning")
            apply_changes(project, pending)
        return result


def apply_changes(project: Project, pending: dict, *, verify=None) -> None:
    for name, (before, _) in pending.items():
        if current_bytes(project, name) != before:
            raise Error(f"File changed during update planning: {name}")
    completed = []
    try:
        for name, (_, after) in pending.items():
            path = project.path(name)
            if after is None:
                path.unlink()
            else:
                atomic_write(path, after)
            completed.append(name)
            if after is not None and current_bytes(project, name) != after:
                raise Error(f"Written file could not be verified: {name}")
        if verify is not None:
            verify()
    except Exception:
        for name in reversed(completed):
            before, _ = pending[name]
            path = project.path(name)
            if before is None:
                path.unlink(missing_ok=True)
            else:
                atomic_write(path, before)
        raise
