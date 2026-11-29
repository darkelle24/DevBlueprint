"""Pinned standalone npm installer used by the SDK and the Docker recipe."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit


PACKAGE = "markdownlint-cli2"


class InstallError(Exception):
    pass


def command(args, cwd=None, environment=None):
    try:
        result = subprocess.run(
            args, cwd=cwd, env=environment, capture_output=True,
            text=True, encoding="utf-8", errors="replace", check=False, timeout=240,
        )
    except (OSError, subprocess.TimeoutExpired):
        raise InstallError("Could not run " + Path(args[0]).name) from None
    if result.returncode:
        raise InstallError(f"{Path(args[0]).name} failed (exit {result.returncode})")
    return result.stdout.strip()


def prerequisites():
    node = shutil.which("node")
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if not node or not npm:
        raise InstallError("Node.js and npm must both be available on PATH")
    node_version = command([node, "--version"])
    npm_version = command([npm, "--version"])
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", node_version) or int(node_version[1:].split(".")[0]) < 22:
        raise InstallError("Markdownlint requires Node.js >=22")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", npm_version) or int(npm_version.split(".")[0]) < 9:
        raise InstallError("Markdownlint requires npm >=9")
    return node, npm, node_version, npm_version


def executable(root):
    package = root / "node_modules" / PACKAGE
    data = json.loads((package / "package.json").read_text(encoding="utf-8"))
    return package / data["bin"][PACKAGE] if isinstance(data["bin"], dict) else package / data["bin"]


def verify_install(root, version, node):
    try:
        package = root / "node_modules" / PACKAGE / "package.json"
        installed = json.loads(package.read_text(encoding="utf-8"))["version"]
        script = executable(root).resolve(strict=True)
        script.relative_to(root.resolve(strict=True))
        if installed != version:
            raise InstallError("Installed Markdownlint version differs from the lock")
        with tempfile.TemporaryDirectory() as directory:
            smoke = Path(directory) / "smoke.md"
            smoke.write_text("# Markdownlint smoke test\n", encoding="utf-8")
            output = command([node, str(script), smoke.name], cwd=smoke.parent)
        if not re.search(rf"markdownlint-cli2\s+v?{re.escape(version)}(?:\s|$)", output):
            raise InstallError("Installed Markdownlint executable did not report its locked version")
    except (OSError, KeyError, ValueError, RuntimeError):
        raise InstallError("Installation is missing or incomplete") from None


def check_lock(source, version):
    manifest = json.loads((source / "package.json").read_text(encoding="utf-8"))
    lock = json.loads((source / "package-lock.json").read_text(encoding="utf-8"))
    if (
        manifest["dependencies"] != {PACKAGE: version}
        or lock["lockfileVersion"] != 3
        or lock["packages"][""]["dependencies"] != {PACKAGE: version}
        or lock["packages"][f"node_modules/{PACKAGE}"]["version"] != version
    ):
        raise InstallError("npm package and lock versions disagree")
    for name, entry in lock["packages"].items():
        if not name:
            continue
        resolved = urlsplit(entry.get("resolved", ""))
        if (
            resolved.scheme != "https" or resolved.netloc != "registry.npmjs.org"
            or not resolved.path.endswith(".tgz") or resolved.query or resolved.fragment
            or not re.fullmatch(r"sha512-[A-Za-z0-9+/]{86}==", entry.get("integrity", ""))
            or entry.get("link")
        ):
            raise InstallError("npm lock contains a dependency without approved provenance")


def install(source, destination, version, runtime):
    node, npm, _, _ = runtime
    check_lock(source, version)
    destination.mkdir(parents=True, exist_ok=True)
    for name in ("package.json", "package-lock.json"):
        shutil.copyfile(source / name, destination / name)
    environment = {
        key: value for key, value in os.environ.items()
        if not key.lower().startswith(("npm_config_", "npm_token", "node_auth_token"))
    }
    command(
        [npm, "ci", "--ignore-scripts", "--no-audit", "--no-fund", "--no-progress",
         "--registry=https://registry.npmjs.org", "--userconfig=.npm-user-empty",
         "--globalconfig=.npm-global-empty", "--cache=.npm-cache",
         "--fetch-retries=1", "--fetch-timeout=30000"],
        cwd=destination, environment=environment,
    )
    shutil.rmtree(destination / ".npm-cache")
    verify_install(destination, version, node)


if __name__ == "__main__":
    source, destination, version = sys.argv[1:]
    try:
        install(Path(source), Path(destination), version, prerequisites())
    except InstallError as error:
        sys.exit(str(error))
