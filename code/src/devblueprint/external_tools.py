"""Pinned OpenSpec and Lychee adapters for the module registry."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import urlopen

from .core import Error, json_text, linked, read_json, read_yaml, scoped
from .modules import ModuleContext, adapter, clone_id, installation, installed, registry, runtime_for, same_installation_path

OPENSPEC_PACKAGE = "@fission-ai/openspec"
OPENSPEC_ENV = {"OPENSPEC_TELEMETRY": "0", "DO_NOT_TRACK": "1", "CI": "1"}
OPENSPEC_RECEIPT = ".local/generated/openspec-files.json"
OPENSPEC_SKILL_FILE = re.compile(r"(?:\.agents|\.hermes)/skills/(?:\.openspec-target|openspec(?:-[a-z0-9-]+)?/.+)")
HERMES_SKILL = re.compile(r"\.hermes/skills/(openspec(?:-[a-z0-9-]+)?)")


def release_asset(context: ModuleContext) -> dict:
    asset = read_yaml(context.source / "releases.yml").get(f"{context.system}-{context.architecture}")
    if not asset:
        raise Error(f"Lychee has no verified release for {context.system}/{context.architecture}")
    return asset


def executable(context: ModuleContext, root: Path, runtime: tuple) -> list[str]:
    if context.name == "graphify":
        return [str(scoped(root, "Scripts/python.exe" if os.name == "nt" else "bin/python")), "-I", "-m", "graphify"]
    if context.name == "openspec":
        script = scoped(root, f"node_modules/{OPENSPEC_PACKAGE}/bin/openspec.js")
        return [runtime[0], str(script)]
    return [str(scoped(root, "lychee.exe" if context.system == "windows" else "lychee"))]


def execute(args: list[str], cwd: Path, *, environment=None, stdin=None) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(args, cwd=cwd, env=environment, input=stdin, timeout=240,
                              capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    except (OSError, subprocess.TimeoutExpired):
        raise Error(f"{Path(args[0]).name} could not complete") from None


def verify_install(context: ModuleContext, target: Path, runtime: tuple) -> None:
    command = executable(context, target, runtime)
    if context.name == "lychee" and context.system == "windows":
        try:
            digest = hashlib.sha256(Path(command[0]).read_bytes()).hexdigest()
        except OSError:
            raise Error("Lychee binary is missing") from None
        if digest != release_asset(context)["sha256"]:
            raise Error("Lychee executable differs from the locked release")
    output = execute([*command, "--version"], target, environment=os.environ | OPENSPEC_ENV)
    expected = context.lock["tool_version"]
    if context.name in ("lychee", "graphify"):
        expected = f"{context.name} {expected}"
    if output.returncode or output.stdout.strip() != expected:
        raise Error(f"{context.name} failed its locked version check")


def install_openspec(source: Path, target: Path, version: str, runtime: tuple) -> None:
    manifest = read_json(source / "package.json")
    lock = read_json(source / "package-lock.json")
    if (manifest["dependencies"] != {OPENSPEC_PACKAGE: version} or lock["lockfileVersion"] != 3
            or lock["packages"][""]["dependencies"] != manifest["dependencies"]
            or lock["packages"][f"node_modules/{OPENSPEC_PACKAGE}"]["version"] != version):
        raise Error("OpenSpec npm package and lock versions disagree")
    for name, record in lock["packages"].items():
        if name:
            resolved = urlsplit(record.get("resolved", ""))
            if (resolved.scheme != "https" or resolved.netloc != "registry.npmjs.org"
                    or not resolved.path.endswith(".tgz") or resolved.query or resolved.fragment
                    or record.get("link") or not re.fullmatch(r"sha512-[A-Za-z0-9+/]{86}==", record.get("integrity", ""))):
                raise Error("OpenSpec npm lock contains a dependency without approved provenance")
    for name in ("package.json", "package-lock.json"):
        shutil.copyfile(source / name, target / name)
    npm_environment = {
        key: value for key, value in os.environ.items()
        if not key.lower().startswith(("npm_config_", "npm_token", "node_auth_token"))
    }
    adapter()["command"](
        [runtime[1], "ci", "--ignore-scripts", "--no-audit", "--no-fund", "--no-progress",
         "--registry=https://registry.npmjs.org", "--userconfig=.npm-user-empty",
         "--globalconfig=.npm-global-empty", "--cache=.npm-cache", "--fetch-retries=1", "--fetch-timeout=30000"],
        cwd=target, environment=npm_environment,
    )
    shutil.rmtree(target / ".npm-cache")


def install_lychee(context: ModuleContext, target: Path, runtime: tuple) -> None:
    asset = release_asset(context)
    version = context.lock["tool_version"]
    url = f"https://github.com/lycheeverse/lychee/releases/download/lychee-v{version}/{asset['filename']}"
    binary = Path(executable(context, target, runtime)[0])
    archive = target / "release.download"
    try:
        with urlopen(url, timeout=30) as response:
            data = response.read(32 * 1024 * 1024 + 1)
        if len(data) > 32 * 1024 * 1024 or hashlib.sha256(data).hexdigest() != asset["sha256"]:
            raise Error("Lychee release SHA-256 differs from its lock")
        if context.system == "windows":
            binary.write_bytes(data)
        else:
            archive.write_bytes(data)
            with tarfile.open(archive, "r:gz") as release:
                members = [member for member in release.getmembers()
                           if Path(member.name).name == "lychee" and member.isfile()]
                if len(members) != 1 or members[0].size > 64 * 1024 * 1024:
                    raise Error("Lychee archive has an unexpected executable")
                with release.extractfile(members[0]) as source, binary.open("wb") as output:
                    shutil.copyfileobj(source, output)
                binary.chmod(0o755)
            archive.unlink()
    except (OSError, URLError, tarfile.TarError):
        raise Error("The official Lychee release could not be downloaded or read") from None


def install_tool(context: ModuleContext, target: Path, runtime: tuple) -> None:
    target.mkdir()
    if context.name == "graphify":
        extras = ["--semantic"] if context.configuration["semantic"] else []
        result = subprocess.run([runtime[0], "-I", str(context.source / "install.py"), str(target), *extras],
                                cwd=target, timeout=660, capture_output=True)
        if result.returncode:
            raise Error("Graphify installation failed. Check wheel availability, network and locked hashes.")
    elif context.name == "openspec":
        install_openspec(context.source, target, context.lock["tool_version"], runtime)
    else:
        install_lychee(context, target, runtime)
    verify_install(context, target, runtime)


def available_command(context: ModuleContext) -> list[str]:
    runtime = runtime_for(context)
    key, target = installation(context, runtime)
    entry = registry()["installations"].get(key)
    if (not entry or entry["state"] != "installed" or not same_installation_path(entry["path"], target)
            or (context.name == "graphify" and clone_id(context.project) not in entry["projects"])
            or not installed(context, target, runtime)):
        raise Error(f"{context.name} is unavailable. Run blueprint setup.")
    return executable(context, target, runtime)


def openspec_environment(directory: Path) -> dict:
    return os.environ | OPENSPEC_ENV | {
        "TMPDIR": str(directory), "TMP": str(directory), "TEMP": str(directory),
        "XDG_CONFIG_HOME": str(directory / "config"), "XDG_DATA_HOME": str(directory / "data"),
        "XDG_CACHE_HOME": str(directory / "cache"), "OPENSPEC_CONCURRENCY": "1",
    }


def openspec_skill_files(project) -> dict:
    receipt = project.path(OPENSPEC_RECEIPT)
    files = read_json(receipt) if receipt.is_file() else {}
    if not isinstance(files, dict) or any(
        not isinstance(name, str) or not OPENSPEC_SKILL_FILE.fullmatch(name)
        or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
        for name, digest in files.items()
    ):
        raise Error("Invalid OpenSpec Skill receipt")
    return files


def generated_openspec_files(stage: Path):
    for path in sorted(stage.rglob("*")):
        name = path.relative_to(stage).as_posix()
        if linked(path):
            # On Unix OpenSpec exposes Hermes Skills through its own shared project copy.
            match = HERMES_SKILL.fullmatch(name)
            if not match:
                raise Error("OpenSpec generated an unexpected linked path")
            source = scoped(stage, f".agents/skills/{match[1]}")
            if not source.is_dir() or path.resolve() != source:
                raise Error("OpenSpec generated a link outside its shared Skill")
            for shared in sorted(source.rglob("*")):
                if linked(shared):
                    raise Error("OpenSpec generated a link inside a shared Skill")
                if shared.is_file():
                    yield f"{name}/{shared.relative_to(source).as_posix()}", shared
        elif path.is_file():
            yield name, path


def setup_openspec(context: ModuleContext) -> dict:
    from .distribution import apply_changes, current_bytes
    from .modules import text_hash

    project = context.project
    command = available_command(context)
    runtimes = [name for name in ("codex", "hermes") if project.data["agents"].get(name, {}).get("enabled")]
    previous = openspec_skill_files(project)
    with tempfile.TemporaryDirectory(dir=project.path(".local")) as directory:
        stage = Path(directory) / "stage"
        stage.mkdir()
        output = execute([*command, "init", str(stage), "--tools", ",".join(runtimes) or "none",
                          "--scope", "project", "--profile", "core", "--no-animation"],
                         stage, environment=openspec_environment(Path(directory)))
        if output.returncode:
            raise Error(f"Official OpenSpec init failed (exit {output.returncode})")
        files = {}
        pending = {}
        for name, path in generated_openspec_files(stage):
            if name.startswith("openspec/"):
                if current_bytes(project, name) is None:
                    pending[name] = (None, path.read_bytes())
                continue
            if not OPENSPEC_SKILL_FILE.fullmatch(name):
                raise Error(f"Unexpected file generated by OpenSpec: {name}")
            after = path.read_bytes()
            before = current_bytes(project, name)
            files[name] = text_hash(after)
            if before is not None and text_hash(before) not in (files[name], previous.get(name)):
                raise Error(f"OpenSpec Skill has local changes: {name}")
            if before != after:
                pending[name] = (before, after)
        for name in sorted(previous.keys() - files.keys()):
            before = current_bytes(project, name)
            if before is not None:
                if text_hash(before) != previous[name]:
                    raise Error(f"OpenSpec Skill has local changes: {name}")
                pending[name] = (before, None)
        after = json_text(files).encode("utf-8")
        before = current_bytes(project, OPENSPEC_RECEIPT)
        if before != after:
            pending[OPENSPEC_RECEIPT] = (before, after)
        apply_changes(project, pending)
    return {"runtimes": runtimes, "skill_files": len(files)}


def validate_openspec(context: ModuleContext) -> dict:
    if not context.project.path("openspec/config.yaml").is_file():
        raise Error("OpenSpec project is unconfigured. Run blueprint setup.")
    command = available_command(context)
    args = [*command, "validate", "--all", "--json", "--no-interactive"]
    if context.configuration["strict"]:
        args.append("--strict")
    with tempfile.TemporaryDirectory() as directory:
        output = execute(args, context.project.root, environment=openspec_environment(Path(directory)))
    if not output.stdout.strip() and output.returncode == 0:
        return {"module": "openspec", "ok": True, "items": 0, "findings": []}
    try:
        report = json.loads(output.stdout)
        findings = [{"id": item["id"], "type": item["type"], "issues": len(item["issues"])}
                    for item in report["items"] if not item["valid"]]
    except (ValueError, KeyError, TypeError):
        raise Error(f"OpenSpec did not return a validation report (exit {output.returncode})") from None
    return {"module": "openspec", "ok": output.returncode == 0 and not findings,
            "items": len(report["items"]), "findings": findings}


def link_inputs(context: ModuleContext) -> str:
    project = context.project
    folders = (project.logical("documentation"), "openspec", ".agents/skills")
    sources = [project.path(name) for name in ("README.md", "AGENTS.md", "CHANGELOG.md")]
    for name in folders:
        folder = project.path(name)
        sources.extend(folder.rglob("*.md"))
    paths = set()
    for path in sources:
        relative = path.relative_to(project.root).as_posix()
        if any(part in {".git", ".local", "node_modules", "__pycache__"} for part in relative.split("/")):
            continue
        if project.path(relative).is_file():
            paths.add(f"./{relative}")
    return "\n".join(sorted(paths))


def check_links(context: ModuleContext) -> dict:
    command = available_command(context)
    sources = link_inputs(context)
    with tempfile.TemporaryDirectory() as directory:
        config = Path(directory) / "lychee.toml"
        config.touch()
        args = [*command, "--config", str(config), "--no-progress", "--no-ignore", "--format", "json", "--files-from", "-"]
        local = execute([*args, "--offline", "--include-fragments"], context.project.root, stdin=sources)
        result = link_report(local)
        if context.configuration["online"]:
            online = [*args, "--scheme", "http", "--scheme", "https", "--exclude-all-private", "--timeout", "10"]
            for expression in context.configuration["exclude_remote"]:
                online.append(f"--exclude={expression}")
            remote = link_report(execute(online, context.project.root, stdin=sources))
            result["remote"] = remote
            result["ok"] = result["ok"] and remote["ok"]
    return {"module": "lychee", **result}


def link_report(output: subprocess.CompletedProcess) -> dict:
    try:
        report = json.loads(output.stdout)
        errors = report["error_map"]
        statuses = (item["status"].get("code") for entries in errors.values() for item in entries)
        temporary = sum(
            isinstance(status, int) and (status in (408, 425, 429) or 500 <= status <= 599)
            for status in statuses
        )
        return {"ok": output.returncode == 0, "links": report["total"], "errors": report["errors"],
                "temporary_http_errors": temporary, "timeouts": report["timeouts"], "sources": sorted(errors)}
    except (ValueError, KeyError, TypeError, AttributeError):
        raise Error(f"Lychee did not return a validation report (exit {output.returncode})") from None
