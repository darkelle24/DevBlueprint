"""Conservative adapters for literal path fields outside Markdown."""

import ast
import json
from dataclasses import dataclass
from pathlib import PurePosixPath

import yaml

from .core import Error, portable

STRUCTURED = {".yaml", ".yml", ".json"}
PROVENANCE = {"archive", "archives", "examples", "legacy_source", "moved_from", "provenance", "reference_redirects"}


@dataclass(frozen=True)
class PathField:
    start: int
    end: int
    value: str
    quote: str = ""
    report_only: bool = False
    dot: bool = False

    def replacement(self, path):
        path = ("./" if self.dot else "") + path
        if self.quote == '"':
            return json.dumps(path, ensure_ascii=False)
        if self.quote == "'":
            return "'" + path.replace("'", "''") + "'"
        if all(char.isalnum() or char in "/-._" for char in path):
            return path
        return json.dumps(path, ensure_ascii=False)


def root_path(value):
    try:
        return portable(value.removeprefix("./"))
    except Error:
        return None


def structured(text, name, affected):
    root_file = PurePosixPath(name).parent == PurePosixPath(".")
    workflow = name.startswith(".github/workflows/")
    is_json = name.endswith(".json")
    try:
        if is_json:
            json.loads(text)
        tree = yaml.compose(text, Loader=yaml.SafeLoader)
    except (ValueError, yaml.YAMLError, RecursionError):
        return
    stack = [tree]
    seen = set()
    while stack:
        node = stack.pop()
        if id(node) in seen:
            continue
        seen.add(id(node))
        if isinstance(node, yaml.SequenceNode):
            stack.extend(node.value)
        elif isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                if not isinstance(key, yaml.ScalarNode) or key.value in PROVENANCE:
                    continue
                if not isinstance(value, yaml.ScalarNode):
                    stack.append(value)
                    continue
                if value.tag != "tag:yaml.org,2002:str" or value.style not in (None, '"', "'"):
                    continue
                path = root_path(value.value)
                if path not in affected:
                    continue
                if (root_file and key.value in {"path", "file"}) or (
                    workflow and (key.value == "working-directory" or (key.value == "uses" and value.value.startswith("./")))
                ):
                    start, end = value.start_mark.index, value.end_mark.index
                    raw = text[start:end]
                    if raw in (value.value, '"' + value.value + '"', "'" + value.value + "'"):
                        yield PathField(start, end, path, value.style or "", dot=value.value.startswith("./"))


def python_paths(text, affected):
    """Report path literals in I/O calls; their runtime CWD cannot be inferred."""
    try:
        tree = ast.parse(text)
    except (ValueError, SyntaxError, RecursionError):
        return
    lines = text.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    for call in ast.walk(tree):
        if not isinstance(call, ast.Call) or not call.args:
            continue
        function = call.func
        if not (isinstance(function, ast.Name) and function.id in {"open", "Path"}
                or isinstance(function, ast.Attribute) and function.attr in {"open", "Path"}):
            continue
        arg = call.args[0]
        if not isinstance(arg, ast.Constant) or not isinstance(arg.value, str):
            continue
        path = root_path(arg.value)
        if path in affected:
            column = len(lines[arg.lineno - 1].encode("utf-8")[:arg.col_offset].decode("utf-8"))
            start = offsets[arg.lineno - 1] + column
            yield PathField(start, start, path, report_only=True)


def references(text, name, affected):
    suffix = PurePosixPath(name).suffix.casefold()
    if suffix in STRUCTURED:
        yield from structured(text, name, affected)
    elif suffix == ".py":
        yield from python_paths(text, affected)
