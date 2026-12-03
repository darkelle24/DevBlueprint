"""Install the module's verified local assets without running external tools."""

from pathlib import Path
from shutil import copyfile


def install(source: Path, target: Path, hashes: dict[str, str]) -> None:
    for name in hashes:
        destination = target / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        copyfile(source / name, destination)
