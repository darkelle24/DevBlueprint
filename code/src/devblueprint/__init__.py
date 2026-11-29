"""DevBlueprint's Python package."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("devblueprint")
except PackageNotFoundError:
    __version__ = "0.1.2"
