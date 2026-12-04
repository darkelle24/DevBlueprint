"""Pinned Lychee adapter for the module registry."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from .core import Error, read_yaml, scoped
from .modules import ModuleContext, installation, installed, registry, runtime_for, same_installation_path

def release_asset(context: ModuleContext) -> dict:
    asset = read_yaml(context.source / "releases.yml").get(f"{context.system}-{context.architecture}")
    if not asset:
        raise Error(f"Lychee has no verified release for {context.system}/{context.architecture}")
    return asset


def executable(context: ModuleContext, root: Path, runtime: tuple) -> list[str]:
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
    output = execute([*command, "--version"], target)
    expected = context.lock["tool_version"]
    if context.name == "lychee":
        expected = f"lychee {expected}"
    if output.returncode or output.stdout.strip() != expected:
        raise Error(f"{context.name} failed its locked version check")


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
    install_lychee(context, target, runtime)
    verify_install(context, target, runtime)


def available_command(context: ModuleContext) -> list[str]:
    runtime = runtime_for(context)
    key, target = installation(context, runtime)
    entry = registry()["installations"].get(key)
    if (not entry or entry["state"] != "installed" or not same_installation_path(entry["path"], target)
            or not installed(context, target, runtime)):
        raise Error(f"{context.name} is unavailable. Run blueprint setup.")
    return executable(context, target, runtime)


def link_inputs(context: ModuleContext) -> str:
    from .documentation import has_verbatim_payload

    project = context.project
    folders = (project.logical("documentation"), ".agents/skills")
    sources = [project.path(name) for name in ("README.md", "AGENTS.md", "CHANGELOG.md")]
    for name in folders:
        folder = project.path(name)
        sources.extend(folder.rglob("*.md"))
    paths = set()
    for path in sources:
        relative = path.relative_to(project.root).as_posix()
        if any(part in {".git", ".local", "node_modules", "__pycache__"} for part in relative.split("/")):
            continue
        if project.path(relative).is_file() and not has_verbatim_payload(path, relative):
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
