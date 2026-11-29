"""Check the standalone wheel boundary, including hidden Copier files."""

import tomllib
from pathlib import Path
from zipfile import ZipFile


def check_wheel():
    version = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    wheel = Path("dist") / f"devblueprint-{version}-py3-none-any.whl"
    with ZipFile(wheel) as archive:
        contents = set(archive.namelist())
    embedded = "devblueprint/_bundle/"
    expected = {
        embedded + path.as_posix()
        for path in Path("code/template").rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    }
    expected.update({embedded + "copier.yml", embedded + "distribution.yml"})
    actual = {path for path in contents if path.startswith(embedded)}
    if actual != expected:
        raise SystemExit(f"Wheel distribution differs: missing {expected - actual}, extra {actual - expected}")
    if any(not path.startswith(("devblueprint/", f"devblueprint-{version}.dist-info/")) for path in contents):
        raise SystemExit("Internal content escaped into the wheel")
    print(f"Wheel distribution verified ({len(actual)} embedded files)")


if __name__ == "__main__":
    check_wheel()
