"""Shared SemVer precedence for product, release and module versions."""

from semantic_version import SimpleSpec, Version

from .core import Error


def parse(value: object) -> Version | None:
    if not isinstance(value, str):
        return None
    try:
        return Version(value)
    except ValueError:
        return None


def require(value: object) -> Version:
    version = parse(value)
    if version is None:
        raise Error("Expected a valid Semantic Versioning 2.0.0 version")
    return version


def compare(left: Version, right: Version) -> int:
    return int(left > right) - int(left < right)


def matches(value: str, constraint: str) -> bool:
    try:
        spec = SimpleSpec(constraint)
    except ValueError as exc:
        raise Error(f"Invalid SemVer range: {constraint}") from exc
    return spec.match(require(value))


def kind(target: Version, previous: Version | None = None) -> str:
    if target.prerelease:
        return target.prerelease[0].upper()
    if previous:
        if target.major != previous.major:
            return "MAJOR"
        if target.minor != previous.minor:
            return "MINOR"
        if target.patch != previous.patch:
            return "PATCH"
    return "PATCH" if target.patch else "MINOR" if target.minor or target.major == 0 else "MAJOR"
