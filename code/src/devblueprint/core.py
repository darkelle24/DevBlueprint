"""Contracts, safe filesystem access and project context."""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from filelock import FileLock
from jsonschema import Draft202012Validator

from . import __version__


class Error(Exception):
    """Actionable CLI error."""

    def __init__(self, message: str, *, result: dict | None = None):
        super().__init__(message)
        self.result = result


class UniqueLoader(yaml.SafeLoader):
    """Reject ambiguous YAML mappings."""

    def construct_mapping(self, node, deep=False):
        self.flatten_mapping(node)
        mapping = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, (str, int, bool)) or key in mapping:
                raise yaml.constructor.ConstructorError(
                    None, None, "unsupported or duplicate YAML key", key_node.start_mark
                )
            mapping[key] = self.construct_object(value_node, deep=deep)
        return mapping


# The contracts use ISO dates as strings, including plain YAML scalars.
UniqueLoader.yaml_implicit_resolvers = {
    key: [(tag, pattern) for tag, pattern in resolvers if tag != "tag:yaml.org,2002:timestamp"]
    for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def yaml_text(value: Any) -> str:
    return yaml.safe_dump(value, allow_unicode=True, sort_keys=False, width=100)


def json_text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def parse_yaml(text: str, label: str) -> Any:
    try:
        return yaml.load(text, Loader=UniqueLoader)
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        where = f" at line {mark.line + 1}" if mark else ""
        raise Error(f"{label}: invalid YAML{where}") from None


def read_yaml(path: Path) -> Any:
    return parse_yaml(path.read_text(encoding="utf-8"), path.name)


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError):
        raise Error(f"{path.name}: invalid JSON") from None


def atomic_write(path: Path, contents: str | bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
        try:
            file.write(contents.encode("utf-8") if isinstance(contents, str) else contents)
            file.close()
            if path.exists():
                temporary.chmod(path.stat().st_mode)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


WINDOWS_DEVICES = re.compile(r"(?i)^(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\.|$)")
INVALID_COMPONENT = re.compile(r'[\x00-\x1f<>:"\\|?*]')


def portable(path: str) -> str:
    if not isinstance(path, str) or not path:
        raise Error("Expected a portable relative path")
    normalized = path.removesuffix("/")
    parts = normalized.split("/")
    if any(
        not part or part in (".", "..") or part.casefold() == ".git" or
        part.endswith((" ", ".")) or INVALID_COMPONENT.search(part) or WINDOWS_DEVICES.match(part)
        for part in parts
    ):
        raise Error("Unsafe or non-portable relative path")
    return normalized


def linked(path: Path) -> bool:
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        return True
    # Python 3.11 has no Path.is_junction.
    try:
        return bool(getattr(path.lstat(), "st_file_attributes", 0) & 0x400)
    except FileNotFoundError:
        return False


def scoped(root: Path, relative: str) -> Path:
    current = root.resolve()
    for component in portable(relative).split("/"):
        current /= component
        if linked(current):
            raise Error(f"Symbolic links and junctions are unsupported in {relative}")
    return current


TEMPLATE_DIRECTORY = "code/template"


def bundle() -> Path:
    packaged = Path(__file__).resolve().parent / "_bundle"
    if (packaged / "copier.yml").is_file():
        return packaged
    return Path(__file__).resolve().parents[3]


def safe_file(root: Path, relative: str) -> Path:
    path = scoped(root, relative)
    if not path.is_file():
        raise Error(f"Missing file: {relative}")
    return path


def bundled(relative: str) -> Path:
    return safe_file(bundle() / TEMPLATE_DIRECTORY, relative)


@lru_cache
def validator(name: str) -> Draft202012Validator:
    schema = read_json(bundled(f".blueprint/schemas/{name}.schema.json"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)


def format_issue(issue) -> str:
    location = ".".join(str(part) for part in issue.absolute_path) or "$"
    # Validator messages may repeat user input, including secrets.
    return f"{location} violates {issue.validator}"


def check(name: str, value: Any, label: str | None = None) -> None:
    errors = sorted(validator(name).iter_errors(value), key=lambda e: tuple(map(str, e.path)))
    if errors:
        details = ", ".join(format_issue(issue) for issue in errors[:8])
        raise Error(f"{label or name}: {details}")


def schema_check(schema: dict, value: Any, label: str) -> None:
    Draft202012Validator.check_schema(schema)
    error = next(Draft202012Validator(schema).iter_errors(value), None)
    if error:
        raise Error(f"{label}: {format_issue(error)}")


def emit_report(checks: list[str], issues: list[dict]) -> dict:
    report = {
        "schema_version": 1,
        "ok": not any(issue["severity"] == "error" for issue in issues),
        "checks": checks,
        "issues": issues,
    }
    check("validation-report", report)
    return report


def git(root: Path, *arguments: str, index: str | None = None) -> str:
    environment = {
        key: value for key, value in os.environ.items()
        if key.upper() not in {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"}
    }
    environment["GIT_OPTIONAL_LOCKS"] = "0"
    environment["GIT_NO_REPLACE_OBJECTS"] = "1"
    if index is not None:
        environment["GIT_INDEX_FILE"] = index
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), *arguments],
            capture_output=True, check=False, encoding="utf-8", errors="replace", timeout=60, env=environment,
        )
    except FileNotFoundError:
        raise Error("Git is required") from None
    if proc.returncode:
        raise Error(f"Git {arguments[0]} failed in the selected repository")
    return proc.stdout.strip("\r\n")


def lock_for(path: Path) -> FileLock:
    path.parent.mkdir(parents=True, exist_ok=True)
    return FileLock(str(path), timeout=30)


def user_root() -> Path:
    configured = os.environ.get("DEVBLUEPRINT_HOME")
    if configured:
        root = Path(configured).expanduser()
        if not root.is_absolute():
            raise Error("DEVBLUEPRINT_HOME must be an absolute directory")
        return root.resolve()
    if os.name == "nt":
        local = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
        return local / "DevBlueprint"
    data = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    return (data if data.is_absolute() else Path.home() / ".local" / "share") / "devblueprint"


def user_config() -> Path:
    if "DEVBLUEPRINT_HOME" in os.environ or os.name == "nt":
        return user_root() / "config"
    config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return (config if config.is_absolute() else Path.home() / ".config") / "devblueprint"


@dataclass
class Project:
    root: Path
    data: dict

    @classmethod
    def load(cls, path: Path, *, exact: bool = False) -> Project:
        origin = path.resolve()
        candidates = [origin] if exact else (origin, *origin.parents)
        for root in candidates:
            file = root / "project.yml"
            if file.exists() or linked(file):
                data = read_yaml(safe_file(root, "project.yml"))
                check("project", data, "project.yml")
                paths = {key: portable(value) for key, value in data["paths"].items()}
                reserved = (".blueprint", ".local", ".vscode", ".github", ".agents",
                            ".codex", ".devcontainer", "docker", "openspec")
                normalized = [value.casefold() for value in paths.values()]
                for index, value in enumerate(normalized):
                    if any(
                        value == other or value.startswith(other + "/") or other.startswith(value + "/")
                        for other in (*reserved, *normalized[:index])
                    ):
                        raise Error("Project paths overlap each other or a reserved directory")
                for value in paths.values():
                    scoped(root, value)
                docker_config = portable(data["docker"]["config"])
                if (
                    not docker_config.casefold().startswith(paths["configuration"].casefold() + "/")
                    or not docker_config.endswith((".yml", ".yaml"))
                ):
                    raise Error("Docker configuration must be YAML in the project configuration directory")
                scoped(root, docker_config)
                for target in data["targets"]:
                    agent = target.get("agent")
                    if agent and not data["agents"].get(agent, {}).get("enabled", False):
                        raise Error("A target selects an agent that is disabled or undeclared")
                return cls(root, data)
        raise Error("No project.yml found")

    def path(self, relative: str) -> Path:
        return scoped(self.root, relative)

    def require(self, relative: str) -> Path:
        return safe_file(self.root, relative)

    def logical(self, key: str) -> str:
        return portable(self.data["paths"][key])

    def project_lock(self) -> FileLock:
        return lock_for(self.path(".local/project.lock"))

    def version(self) -> str:
        return self.require(".blueprint/VERSION").read_text(encoding="utf-8").strip()

    def save(self) -> None:
        check("project", self.data, "project.yml")
        atomic_write(self.path("project.yml"), yaml_text(self.data))
