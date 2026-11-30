"""DevBlueprint's Python package."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("devblueprint")
except PackageNotFoundError:
    import tomllib
    from pathlib import Path

    with (Path(__file__).resolve().parents[3] / "pyproject.toml").open("rb") as source:
        __version__ = tomllib.load(source)["project"]["version"]
