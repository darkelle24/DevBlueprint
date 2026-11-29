"""Module discovery, lockfile, configuration layers and built-in operations."""

from __future__ import annotations

import hashlib
import os
import platform
import re
import runpy
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from packaging.specifiers import InvalidSpecifier, SpecifierSet

from . import __version__
from .core import (
    Error, Project, atomic_write, bundled, check, json_text, linked, lock_for,
    portable, read_json, read_yaml, schema_check, scoped, user_config, user_root, yaml_text,
)


ASSETS = ("package.json", "package-lock.json", "install.py", "smoke.md", "docker/Dockerfile", ".dockerignore")
MODULE_BASE = ".blueprint/modules"
APPROVED = {"markdownlint": "markdownlint-npm"}
ARCHITECTURES = {"amd64": "x64", "x86_64": "x64", "arm64": "arm64", "aarch64": "arm64"}


def sha(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def text_hash(content: bytes) -> str:
    return sha(content.replace(b"\r\n", b"\n"))


def discover(project: Project) -> dict[str, dict]:
    catalog = project.path(MODULE_BASE)
    if not catalog.is_dir():
        raise Error("Missing module catalog")
    result = {}
    for folder in sorted(catalog.iterdir()):
        if folder.name.startswith("."):
            continue
        if linked(folder) or not folder.is_dir():
            raise Error("Invalid entry in the module catalog")
        module = read_yaml(project.require(f"{MODULE_BASE}/{folder.name}/module.yml"))
        check("module", module)
        if module["id"] != folder.name:
            raise Error("Module ID differs from its directory")
        base = f"{MODULE_BASE}/{folder.name}/"
        for path in module["configuration"].values():
            project.require(base + portable(path))
        if docker := module.get("docker"):
            recipe = project.require(base + portable(docker["recipe"]))
            context = project.path(docker["context"])
            if not context.is_dir() or not recipe.is_relative_to(context) or not context.is_relative_to(folder):
                raise Error(f"Invalid Docker context for {folder.name}")
        result[folder.name] = module
    for module in result.values():
        if any(dep not in result for dep in module["dependencies"]):
            raise Error(f"Unknown dependency of {module['id']}")
    return result


def selected(project: Project, catalog: dict[str, dict]) -> list[str]:
    options = project.data["modules"]
    for module_id, config in options.items():
        if module_id not in catalog:
            raise Error(f"Unknown module: {module_id}")
        if config["installation"] not in catalog[module_id]["installations"]:
            raise Error(f"Unsupported installation mode for {module_id}")
    ordered = []
    inspecting = set()

    def visit(module_id):
        if module_id in ordered:
            return
        if module_id in inspecting:
            raise Error(f"Cyclic module dependency: {module_id}")
        if not options.get(module_id, {}).get("enabled"):
            raise Error(f"Required module must be enabled: {module_id}")
        inspecting.add(module_id)
        for dependency in catalog[module_id]["dependencies"]:
            visit(dependency)
        inspecting.remove(module_id)
        ordered.append(module_id)

    for module_id in sorted(options):
        if options[module_id]["enabled"]:
            visit(module_id)
    return ordered


def artifact_hashes(project: Project, module_id: str, module: dict) -> dict:
    names = set(ASSETS if module_id == "markdownlint" else ())
    names.update(module["configuration"].values())
    if docker := module.get("docker"):
        names.add(docker["recipe"])
    return {
        name: text_hash(project.require(f"{MODULE_BASE}/{module_id}/{name}").read_bytes())
        for name in sorted(names)
    }


def expected_lock(project: Project, catalog: dict, cli_range: str) -> dict:
    result = {
        "schema_version": 1,
        "blueprint_version": project.version(),
        "cli_version_range": cli_range,
        "modules": {},
    }
    for module_id in selected(project, catalog):
        module = catalog[module_id]
        entry = {
            "module_version": module["module_version"],
            "tool_version": module["tool_version"],
            "dependencies": module["dependencies"],
            "platforms": {
                target: module["architectures"] for target, enabled in module["platforms"].items() if enabled
            },
            "integrity": artifact_hashes(project, module_id, module),
        }
        if docker := module.get("docker"):
            entry["docker_recipe"] = f"{MODULE_BASE}/{module_id}/{docker['recipe']}"
        result["modules"][module_id] = entry
    check("lockfile", result)
    return result


def read_lock(project: Project) -> dict:
    lock = read_yaml(project.require("blueprint.lock.yml"))
    check("lockfile", lock)
    try:
        compatible = __version__ in SpecifierSet(lock["cli_version_range"])
    except InvalidSpecifier:
        raise Error("Invalid CLI version range in blueprint.lock.yml") from None
    if not compatible:
        raise Error("Installed CLI is incompatible with blueprint.lock.yml")
    return lock


def lock_check(project: Project, catalog: dict) -> dict:
    lock = read_lock(project)
    expected = expected_lock(project, catalog, lock["cli_version_range"])
    if lock != expected:
        raise Error("Lockfile differs from the active catalog. Review and run blueprint lock refresh.")
    return lock


def trusted(module_id: str, module: dict) -> Path:
    if APPROVED.get(module_id) != module["implementation"]:
        raise Error(f"No trusted implementation is registered for {module_id}")
    base = f"{MODULE_BASE}/{module_id}"
    reference = bundled(f"{base}/module.yml")
    if read_yaml(reference) != module:
        raise Error(f"{module_id}: catalog manifest differs from the installed CLI")
    return reference.parent


def assert_trusted_assets(project: Project, module_id: str, catalog: dict) -> Path:
    module = catalog[module_id]
    source = trusted(module_id, module)
    for name, digest in artifact_hashes(project, module_id, module).items():
        if digest != text_hash(scoped(source, name).read_bytes()):
            raise Error(f"{module_id}: catalog asset differs from the installed CLI: {name}")
    return source


def set_enabled(project: Project, catalog: dict, name: str, enabled: bool, mode: str | None, *, plan: bool) -> dict:
    if name not in catalog:
        raise Error(f"Unknown module: {name}")
    current = lock_check(project, catalog)
    modules = project.data["modules"]
    previous = modules.get(name, {"installation": "shared"})
    modules[name] = {"enabled": enabled, "installation": mode or previous["installation"]}
    lock = expected_lock(project, catalog, current["cli_version_range"])
    if enabled:
        assert_trusted_assets(project, name, catalog)
    for key in set(current["modules"]) & set(lock["modules"]):
        if current["modules"][key] != lock["modules"][key]:
            raise Error(f"Changing activation would alter the locked version of {key}")
    if not plan:
        before = project.require("project.yml").read_bytes()
        project.save()
        try:
            atomic_write(project.path("blueprint.lock.yml"), yaml_text(lock))
        except OSError:
            atomic_write(project.path("project.yml"), before)
            raise
    return {"module": name, **modules[name], "plan": plan, "files": ["project.yml", "blueprint.lock.yml"]}


def refresh(project: Project, catalog: dict, *, plan: bool) -> dict:
    current = read_lock(project)
    for name in selected(project, catalog):
        assert_trusted_assets(project, name, catalog)
    target = expected_lock(project, catalog, current["cli_version_range"])
    module_ids = current["modules"].keys() | target["modules"].keys()
    changes = sorted(name for name in module_ids if current["modules"].get(name) != target["modules"].get(name))
    if not plan and current != target:
        atomic_write(project.path("blueprint.lock.yml"), yaml_text(target))
    return {"plan": plan, "file": "blueprint.lock.yml", "changed_modules": changes, "lock": target}


def configuration_paths(project: Project, name: str) -> tuple[str, str]:
    return f"{project.logical('configuration')}/modules/{name}.yml", f".local/config/modules/{name}.yml"


def effective(project: Project, catalog: dict, name: str, override: dict | None = None) -> dict:
    module = catalog.get(name)
    if module is None:
        raise Error(f"Unknown module: {name}")
    source = assert_trusted_assets(project, name, catalog)
    project_config, local_config = configuration_paths(project, name)
    layers = (
        ("module_default", scoped(source, module["configuration"]["defaults"])),
        ("user", scoped(user_config(), f"modules/{name}.yml")),
        ("project", project.path(project_config)),
        ("local", project.path(local_config)),
    )
    values, origins = {}, {}

    def merge(target, incoming, origin, prefix=""):
        for key, value in incoming.items():
            if not isinstance(key, str):
                raise Error("Module configuration keys must be strings")
            path = f"{prefix}{key}"
            if isinstance(value, dict):
                if not isinstance(target.get(key), dict):
                    target[key] = {}
                    origins.pop(path, None)
                merge(target[key], value, origin, path + ".")
            else:
                for previous in list(origins):
                    if previous.startswith(path + "."):
                        del origins[previous]
                target[key] = value
                origins[path] = origin

    schema = read_json(scoped(source, module["configuration"]["schema"]))
    partial = dict(schema, required=[])
    partial["properties"] = {**schema["properties"], "rules": dict(schema["properties"]["rules"], required=[])}
    for origin, file in layers:
        if file.exists():
            layer = read_yaml(file)
            check("configuration", layer, origin)
            schema_check(partial, layer["values"], origin)
            merge(values, layer["values"], origin)
            schema_check(schema, values, origin)
    if override:
        merge(values, override, "cli")
    schema_check(schema, values, f"{name} configuration")
    for glob in values["globs"]:
        validate_glob(glob)
    return {"values": values, "origins": origins}


def validate_glob(pattern: str) -> None:
    if not pattern.endswith(".md") or pattern.startswith(("!", "#", "-")):
        raise Error("Markdownlint accepts only relative include globs ending in .md")
    portable(re.sub(r"[*?\[\]]", "x", pattern))


def configure(project: Project, catalog: dict, name: str, override: dict | None, *, plan: bool) -> dict:
    selected_module(project, catalog, name)
    result = effective(project, catalog, name, override)
    target = f".local/generated/{name}.yml"
    output = {"config": result["values"]["rules"], "globs": result["values"]["globs"]}
    if not plan:
        atomic_write(project.path(target), yaml_text(output))
    return {"module": name, "file": target, "plan": plan, "origins": result["origins"]}


def clone_id(project: Project) -> str:
    return sha(os.path.normcase(str(project.root)).encode("utf-8"))


def registry_path() -> Path:
    return scoped(user_root(), "registry.json")


def registry() -> dict:
    path = registry_path()
    state = read_json(path) if path.exists() else {"schema_version": 1, "installations": {}}
    check("registry", state)
    return state


def save_registry(state: dict) -> None:
    check("registry", state)
    atomic_write(registry_path(), json_text(state))


def registry_lock():
    return lock_for(scoped(user_root(), "registry.lock"))


def selected_module(project: Project, catalog: dict, name: str) -> dict:
    if name not in selected(project, catalog):
        raise Error(f"Module is not enabled: {name}")
    module = catalog[name]
    lock_check(project, catalog)
    assert_trusted_assets(project, name, catalog)
    return module


@lru_cache
def adapter() -> dict:
    return runpy.run_path(str(bundled(f"{MODULE_BASE}/markdownlint/install.py")))


@dataclass(frozen=True)
class ModuleContext:
    project: Project
    manifest: dict
    lock: dict
    source: Path
    mode: str
    system: str
    architecture: str
    configuration: dict

    @property
    def name(self) -> str:
        return self.manifest["id"]

    @property
    def permissions(self) -> tuple[str, ...]:
        return tuple(self.manifest["permissions"])


def context(project: Project, catalog: dict, name: str, override: dict | None = None) -> ModuleContext:
    manifest = selected_module(project, catalog, name)
    lock = read_lock(project)["modules"][name]
    mode = project.data["modules"][name]["installation"]
    system = "docker" if mode == "docker" else platform.system().lower()
    architecture = ARCHITECTURES.get(platform.machine().lower(), "unsupported")
    if system != "docker" and architecture not in lock["platforms"].get(system, []):
        raise Error(f"{name} does not support {system}/{architecture}")
    return ModuleContext(project, manifest, lock, trusted(name, manifest), mode, system,
                         architecture, effective(project, catalog, name, override)["values"])


def installation(context: ModuleContext, runtime: tuple) -> tuple[str, Path | str]:
    identity = {
        "platform": context.system, "architecture": runtime[2] if context.mode == "docker" else context.architecture,
        "mode": context.mode,
        "lock": context.lock, "runtime": runtime[2:],
    }
    if context.mode == "project":
        identity["clone"] = clone_id(context.project)
    key = sha(json_text(identity).encode("utf-8"))
    if context.mode == "docker":
        return key, f"devblueprint/{context.name}:{context.lock['tool_version']}-{key[:12]}"
    root = context.project.path(".local") if context.mode == "project" else user_root()
    return key, scoped(root, f"tools/{context.name}/{key}")


def docker_process(*args: str) -> subprocess.CompletedProcess:
    executable = shutil.which("docker")
    if not executable:
        raise Error("Docker CLI is unavailable")
    try:
        result = subprocess.run(
            [executable, *args], capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=900, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        raise Error(f"Docker {args[0]} could not complete") from None
    if result.returncode:
        raise Error(f"Docker {args[0]} failed (exit {result.returncode}). Check the Docker daemon and selected context.")
    return result


def runtime_for(context: ModuleContext) -> tuple:
    if context.mode == "docker":
        result = docker_process("info", "--format", "{{.OSType}} {{.Architecture}} {{.ID}}")
        server = result.stdout.split()
        architecture = ARCHITECTURES.get(server[1]) if len(server) == 3 else None
        if architecture not in context.lock["platforms"].get("docker", []) or server[0] != "linux":
            raise Error("The Docker target requires a compatible Linux daemon")
        return ("docker", "", architecture, server[2])
    implementation = adapter()
    try:
        return implementation["prerequisites"]()
    except implementation["InstallError"] as error:
        raise Error(str(error)) from None


def installed(context: ModuleContext, target: Path | str, runtime: tuple) -> bool:
    implementation = adapter()
    try:
        if context.mode == "docker":
            docker_process("image", "inspect", str(target))
            result = docker_process(
                "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
                "--security-opt", "no-new-privileges", str(target), "/opt/markdownlint/smoke.md",
            )
            return f"markdownlint-cli2 v{context.lock['tool_version']}" in result.stdout
        implementation["verify_install"](target, context.lock["tool_version"], runtime[0])
    except (implementation["InstallError"], Error):
        return False
    return True


def install(context: ModuleContext, *, plan: bool = False) -> dict:
    runtime = runtime_for(context)
    key, target = installation(context, runtime)
    result = {"module": context.name, "mode": context.mode, "target": str(target), "plan": plan}
    if plan:
        return result
    implementation = adapter()
    with registry_lock():
        state = registry()
        entries = state["installations"]
        entry = entries.get(key)
        if entry and entry["path"] != str(target):
            raise Error("Registry installation path differs from the computed path")
        users = dict(entry["projects"]) if entry else {}
        healthy = bool(entry and entry["state"] == "installed" and installed(context, target, runtime))
        if not healthy and isinstance(target, Path) and target.exists() and not entry:
            raise Error("Installation directory exists outside the registry")
        users[clone_id(context.project)] = {
            "id": context.project.data["project"]["id"], "root": str(context.project.root),
        }
        entries[key] = {
            "module": context.name, "module_version": context.lock["module_version"],
            "tool_version": context.lock["tool_version"], "platform": context.system,
            "architecture": runtime[2] if context.mode == "docker" else context.architecture,
            "mode": context.mode, "path": str(target),
            "state": "installed" if healthy else "incomplete", "projects": users,
        }
        save_registry(state)
        if not healthy:
            try:
                if context.mode == "docker":
                    docker_process(
                        "build", "--platform", f"linux/{'amd64' if runtime[2] == 'x64' else 'arm64'}",
                        "-t", str(target), "-f", str(context.source / context.manifest["docker"]["recipe"]),
                        str(context.source),
                    )
                    if not installed(context, target, runtime):
                        raise Error("Built image failed the Markdownlint diagnostic")
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with tempfile.TemporaryDirectory(dir=target.parent) as staging:
                        stage = Path(staging) / "install"
                        implementation["install"](context.source, stage, context.lock["tool_version"], runtime)
                        # Work under the registry lock and only replace a registered application directory.
                        if target.exists():
                            saved = Path(staging) / "previous"
                            target.rename(saved)
                            try:
                                stage.rename(target)
                            except OSError:
                                saved.rename(target)
                                raise
                        else:
                            stage.rename(target)
            except implementation["InstallError"] as error:
                raise Error(str(error)) from None
            entries[key]["state"] = "installed"
            save_registry(state)
        return {**result, "reused": healthy, "references": len(users)}


def uninstall(project: Project, catalog: dict, name: str, *, plan: bool = False) -> dict:
    if name not in catalog:
        raise Error(f"Unknown module: {name}")
    if plan or not registry_path().exists():
        return detach_installations(project, name, plan=True) | {"plan": plan}
    with registry_lock():
        return detach_installations(project, name, plan=False)


def detach_installations(project: Project, name: str, *, plan: bool) -> dict:
    state = registry()
    clone = clone_id(project)
    matches = [
        (key, entry) for key, entry in state["installations"].items()
        if entry["module"] == name and clone in entry["projects"]
    ]
    actions = []
    for key, entry in matches:
        remaining = len(entry["projects"]) - 1
        if not remaining and entry["mode"] == "project":
            target = project.path(f".local/tools/{name}/{key}")
            if entry["path"] != str(target):
                raise Error("Registry installation path differs from the computed private path")
            if not plan:
                if target.exists():
                    shutil.rmtree(target)
                del state["installations"][key]
                save_registry(state)
        elif not plan:
            del entry["projects"][clone]
            save_registry(state)
        actions.append({"target": entry["path"], "remaining_references": remaining})
    return {"module": name, "plan": plan, "detached": bool(actions) and not plan,
            "installations": actions}


def diagnostics(context: ModuleContext) -> dict:
    runtime = runtime_for(context)
    key, target = installation(context, runtime)
    entry = registry()["installations"].get(key)
    healthy = bool(entry and entry["state"] == "installed" and installed(context, target, runtime))
    result = {
        "module": context.name, "ok": healthy, "mode": context.mode,
        "locked_version": context.lock["tool_version"],
        "registered": bool(entry and clone_id(context.project) in entry["projects"]),
        "installed": healthy,
    }
    if context.mode == "docker":
        result.update(docker_platform=f"linux/{runtime[2]}")
    else:
        result.update(node=runtime[2], npm=runtime[3])
    return result


def module_status(project: Project, catalog: dict, name: str | None = None) -> list[dict]:
    enabled = set(selected(project, catalog))
    if name is not None and name not in catalog:
        raise Error(f"Unknown module: {name}")
    installations = registry()["installations"].values()
    result = []
    for key, manifest in catalog.items():
        if name and key != name:
            continue
        mode = project.data["modules"].get(key, {}).get("installation")
        records = [
            item for item in installations
            if item["module"] == key and item["mode"] == mode
            and item["module_version"] == manifest["module_version"]
            and item["tool_version"] == manifest["tool_version"]
            and clone_id(project) in item["projects"]
        ]
        installed_here = any(item["state"] == "installed" for item in records)
        configured = False
        if key in enabled:
            generated = project.path(f".local/generated/{key}.yml")
            if generated.is_file():
                values = effective(project, catalog, key)["values"]
                configured = read_yaml(generated) == {"config": values["rules"], "globs": values["globs"]}
        result.append({
            "module": key, "available": True, "enabled": key in enabled, "mode": mode,
            "installed": installed_here, "configured": configured,
            "incomplete": any(item["state"] == "incomplete" for item in records),
            "tool_version": manifest["tool_version"], "module_version": manifest["module_version"],
        })
    return result


def lint(context: ModuleContext) -> dict:
    runtime = runtime_for(context)
    key, target = installation(context, runtime)
    entry = registry()["installations"].get(key)
    if not entry or not installed(context, target, runtime):
        raise Error("Markdownlint is unavailable. Run blueprint setup.")
    files = set()
    for pattern in context.configuration["globs"]:
        for file in context.project.root.glob(pattern):
            relative = file.relative_to(context.project.root).as_posix()
            if any(part.startswith(".") or part == "node_modules" for part in relative.split("/")):
                continue
            if context.project.path(relative).is_file():
                files.add(relative)
    if not files:
        raise Error("No Markdown files matched the effective configuration")
    with tempfile.TemporaryDirectory() as temporary:
        scope = Path(temporary)
        for name in sorted(files):
            atomic_write(scoped(scope, name), context.project.require(name).read_bytes())
        atomic_write(scope / ".markdownlint-cli2.yaml", yaml_text({
            "config": context.configuration["rules"],
            "globs": [":" + name for name in sorted(files)],
        }))
        if context.mode == "docker":
            if "," in str(scope):
                raise Error("Docker Markdownlint requires a temporary path without a comma")
            args = ["docker", "run", "--rm", "--network", "none", "--read-only", "--mount",
                    f"type=bind,src={scope},dst=/workspace,readonly", str(target), "--config",
                    ".markdownlint-cli2.yaml"]
        else:
            args = [runtime[0], str(adapter()["executable"](target)), "--config", ".markdownlint-cli2.yaml"]
        result = subprocess.run(args, cwd=scope, capture_output=True, text=True, encoding="utf-8",
                                errors="replace", check=False, timeout=240)
    # markdownlint output can include excerpts of project content. Keep only locations/rule identifiers.
    findings = []
    for line in (result.stdout + "\n" + result.stderr).splitlines():
        if match := re.match(r"(.+?\.md:\d+(?::\d+)?)\s+(?:error\s+)?(MD\d{3})\b", line):
            findings.append({"location": match[1], "rule": match[2]})
    return {"module": context.name, "ok": result.returncode == 0, "files": len(files),
            "exit_code": result.returncode, "findings": findings}
