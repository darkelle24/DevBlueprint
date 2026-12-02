"""Inventory ordinary files in Graphify-owned directories, refusing linked entries."""
import hashlib
import os
import re
from pathlib import Path

from .core import Error, linked


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory(root: Path, *, runtime=False):
    result = {}
    if not root.is_dir() or linked(root):
        raise Error("Missing or linked Graphify directory")
    for folder, dirs, names in os.walk(root, onerror=raise_error):
        # CPython creates this alias on 64-bit Linux even with symlinks=False.
        if runtime and Path(folder) == root and "lib64" in dirs and (root / "lib64").is_symlink():
            if os.readlink(root / "lib64") != "lib":
                raise Error("Unexpected Graphify lib64 target")
            dirs.remove("lib64")
            result["lib64"] = "symlink:lib"
        for name in dirs + names:
            if linked(Path(folder) / name):
                raise Error("Unexpected link in Graphify directory")
        if runtime:
            dirs[:] = [d for d in dirs if d != "__pycache__"]
        for name in names:
            path = Path(folder) / name
            relative = path.relative_to(root).as_posix()
            if relative == "metadata.json" and not runtime:
                continue
            if not path.is_file():
                raise Error("Unexpected special file in Graphify directory")
            # Native query/explain/path write this timestamp beside the graph.
            if (not runtime and relative == "cache/last_query_stamp" and path.stat().st_size <= 32
                    and re.fullmatch(rb"[0-9]+\.[0-9]+", path.read_bytes())):
                continue
            result[relative] = digest(path)
    return result


def raise_error(error):
    raise error
