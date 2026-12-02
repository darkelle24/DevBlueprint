"""Scoped, local code graph generations. Graphify owns extraction and navigation."""
from __future__ import annotations

import fnmatch
import hashlib
import os
import re
import shutil
import tempfile
import time
import uuid
import webbrowser
from contextlib import contextmanager
from pathlib import Path

from . import modules
from .core import Error, atomic_write, git, json_text, linked, portable, read_json, scoped
from .external_tools import available_command, execute as process
from .graphify_integrity import digest, inventory

CODE = frozenset(".py .pyi .cs .js .jsx .ts .tsx .rs .go .java .cpp .cc .c .h .hpp .rb .kt .swift .lua .php".split())
OMIT = frozenset("artifacts node_modules __pycache__ bin obj build dist vendor coverage venv env target packages graphify-out".split())
PRIVATE = re.compile(r"(?:^|[._-])(?:secrets?|credentials?|private[-_]?key|tokens?|passwords?|id_rsa)(?:[._-]|$)", re.I)
KEY = re.compile(rb"-----BEGIN (?:[A-Z ]*PRIVATE KEY|OPENSSH PRIVATE KEY)-----|(?:AKIA|ASIA)[A-Z0-9]{16}|gh[pousr]_[A-Za-z0-9]{30,}|sk-(?:proj-)?[A-Za-z0-9_-]{32,}")
LITERAL_SECRET = re.compile(rb"""(?i)\b(?:api[_-]?key|client[_-]?secret|access[_-]?token|password)\s*[:=]\s*['"][^'"\r\n]{8,}['"]""")
GENERATION = re.compile(r"g-[0-9a-f]{32}")


def snapshot(context, mirror=None):
    project, config = context.project, context.configuration
    roots = [portable(value) for value in (config["include"] or [project.logical("code")])]
    for root in roots:
        if not project.path(root).is_dir():
            raise Error(f"Missing Graphify source directory: {root}")
    blocked = [project.logical(key).casefold() for key in ("artifacts", "configuration")]
    candidates = git(project.root, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *roots)
    ignored = set(git(project.root, "ls-files", "-z", "--cached", "--ignored", "--exclude-standard", "--", *roots).split("\0"))
    files = {}
    total_bytes = 0
    for name in sorted(set(candidates.split("\0")) - ignored):
        path = Path(name)
        parts = name.casefold().split("/")
        if (path.suffix.lower() not in CODE or any(p.startswith(".") or p in OMIT or PRIVATE.search(p) for p in parts)
                or any(name.casefold().startswith(p + "/") for p in blocked)
                or any(fnmatch.fnmatchcase(name, pattern) for pattern in config["exclude"])):
            continue
        if not any(name.startswith(root + "/") for root in roots):
            continue
        # A tracked file can become a link (including a Windows junction in a parent).
        cursor = project.root
        for part in path.parts:
            cursor /= part
            if linked(cursor):
                break
        else:
            source = project.path(name)
            if not source.is_file() or source.stat().st_nlink != 1:
                continue
            size = source.stat().st_size
            if size > 8 * 1024**2 or total_bytes + size > 128 * 1024**2 or len(files) >= 10000:
                raise Error("Graphify scope exceeds its size limit. Narrow include or exclude.")
            content = source.read_bytes()
            if b"\x00" in content or KEY.search(content) or LITERAL_SECRET.search(content):
                continue
            total_bytes += len(content)
            files[name] = hashlib.sha256(content).hexdigest()
            if mirror:
                atomic_write(scoped(mirror, name), content)
    try:
        branch = git(project.root, "symbolic-ref", "--short", "HEAD")
    except Error:
        branch = git(project.root, "rev-parse", "HEAD")
    return {"files": files, "branch": branch, "configuration": config,
            "tool_version": context.lock["tool_version"], "integrity": context.lock["integrity"]}


def location(project):
    return project.path(project.logical("artifacts") + "/graphify")


def current(project):
    root = location(project)
    pointer = scoped(root, "current.json")
    if pointer.exists():
        name = read_json(pointer)
        if not isinstance(name, str) or not GENERATION.fullmatch(name):
            raise Error("Invalid Graphify generation reference")
        return scoped(root, name)
    return None


def generation_metadata(directory):
    if directory is not None:
        try:
            value = read_json(scoped(directory, "metadata.json"))
            if isinstance(value, dict) and all(isinstance(value.get(k), dict)
                                               for k in ("snapshot", "statistics", "outputs")):
                return value
        except (Error, OSError):
            pass
    return {}


def state(context, stamp):
    generation = current(context.project)
    if generation is None:
        return {"state": "missing", "files": len(stamp["files"])}
    metadata = generation_metadata(generation)
    outputs = metadata.get("outputs", {})
    complete = all(scoped(generation, n).is_file() and digest(scoped(generation, n)) == outputs.get(n)
                   for n in ("graph.json", "graph.html", "GRAPH_REPORT.md"))
    return {**metadata.get("statistics", {}), "state": "fresh" if complete and metadata.get("snapshot") == stamp else "stale",
            "directory": str(generation)}


def environment(private):
    keys = ("SYSTEMROOT", "WINDIR", "COMSPEC", "PATH", "PATHEXT", "LANG", "LC_ALL")
    env = {k: os.environ[k] for k in keys if k in os.environ}
    return env | dict.fromkeys(("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_CACHE_HOME",
                                "TMPDIR", "TMP", "TEMP"), str(private)) | {
        "GRAPHIFY_NO_AUTO_REFRESH": "1", "GRAPHIFY_QUERY_LOG_DISABLE": "1", "GRAPHIFY_NO_TIPS": "1",
        "GRAPHIFY_MAX_WORKERS": "1", "PYTHONUTF8": "1", "GIT_CEILING_DIRECTORIES": str(private.parent),
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "OPENBLAS_NUM_THREADS": "1",
    }


@contextmanager
def source_mirror(project):
    # A stable absolute input root lets the upstream manifest recognize unchanged files.
    path = project.path(".local/graphify-input")
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        path.mkdir()
    except FileExistsError:
        # Preserve unexpected or interrupted work; the new path forces a fresh upstream scan.
        with tempfile.TemporaryDirectory(dir=path.parent) as temp:
            yield Path(temp)
    else:
        try:
            yield path
        finally:
            shutil.rmtree(path)


def generate(context, command, full):
    started = time.monotonic()
    project = context.project
    root = location(project)
    root.mkdir(parents=True, exist_ok=True)
    if not scoped(root, ".gitignore").exists():
        atomic_write(scoped(root, ".gitignore"), "*\n")
    previous = current(project)
    target = scoped(root, "g-" + uuid.uuid4().hex)
    target.mkdir()
    published = False
    try:
        with source_mirror(project) as mirror, tempfile.TemporaryDirectory(dir=mirror.parent) as private:
            stamp = snapshot(context, mirror)
            if not stamp["files"]:
                raise Error("No eligible code files in the selected scope")
            old_metadata = generation_metadata(previous)
            verified_previous = bool(old_metadata and old_metadata["outputs"] == inventory(previous))
            if verified_previous and not full:
                old = old_metadata["snapshot"]
                if all(old.get(k) == stamp[k] for k in ("configuration", "integrity", "tool_version", "branch")):
                    for item in previous.iterdir():
                        if linked(item):
                            raise Error("Unexpected link in Graphify generation")
                        if item.name in ("graph.json", "manifest.json", "cache", "GRAPH_REPORT.md") or item.name.startswith(".graphify"):
                            if item.is_dir():
                                for folder, dirs, names in os.walk(item):
                                    if any(linked(Path(folder) / n) for n in dirs + names):
                                        raise Error("Unexpected link in Graphify cache")
                                shutil.copytree(item, target / item.name)
                            else:
                                shutil.copyfile(item, target / item.name)
            env = environment(Path(private)) | {"GRAPHIFY_OUT": str(target)}
            result = process([*command, "update", ".", *(["--force"] if full else [])], mirror, environment=env)
            delta = re.search(r"Incremental: re-extracting (\d+) of (\d+) scanned files", result.stdout + result.stderr)
            if result.returncode or not (target / "graph.json").is_file():
                raise Error("Graphify AST update failed; the previous generation was preserved")
            result = process([command[0], "-I", str(context.source / "offline_html.py"), str(target)],
                             mirror, environment=env)
            if result.returncode or not (target / "GRAPH_REPORT.md").is_file():
                raise Error("Graphify did not produce its report and offline visualization")
        graph = read_json(target / "graph.json")
        stats = {"files": len(stamp["files"]), "nodes": len(graph["nodes"]),
                 "relations": len(graph.get("links", graph.get("edges", []))),
                 "seconds": round(time.monotonic() - started, 3),
                 "graph_bytes": (target / "graph.json").stat().st_size,
                 "report_bytes": (target / "GRAPH_REPORT.md").stat().st_size}
        if delta:
            stats["reparsed_files"] = int(delta[1])
        atomic_write(target / "metadata.json", json_text({"snapshot": stamp, "statistics": stats,
                                                         "outputs": inventory(target)}))
        if snapshot(context) != stamp:
            raise Error("Sources changed during indexing; retry the update")
        atomic_write(scoped(root, "current.json"), json_text(target.name))
        published = True
        if verified_previous and old_metadata["outputs"] == inventory(previous):
            shutil.rmtree(previous)
        return {"state": "fresh", "directory": str(target), **stats}
    finally:
        if not published:
            shutil.rmtree(target)


def semantic(context, document, model):
    if not context.configuration["semantic"]:
        raise Error("Enable semantic in the project configuration and install the optional Graphify environment.")
    project = context.project
    name = portable(document)
    if (not name.startswith(project.logical("documentation") + "/") or not name.lower().endswith(".md")
            or any(p.startswith(".") or PRIVATE.search(p) for p in name.split("/"))):
        raise Error("Select one public Markdown source in the project documentation directory")
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._:/-]{0,100}", model) or "cloud" in model.lower():
        raise Error("Select an installed local Ollama model")
    if (any(fnmatch.fnmatchcase(name, pattern) for pattern in context.configuration["exclude"])
            or name not in git(project.root, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", name).split("\0")
            or name in git(project.root, "ls-files", "-z", "--cached", "--ignored", "--exclude-standard", "--", name).split("\0")):
        raise Error("Semantic source is excluded")
    source = project.require(name)
    if source.stat().st_nlink != 1 or source.stat().st_size > 512_000:
        raise Error("Unsupported semantic source")
    content = source.read_bytes()
    if KEY.search(content) or LITERAL_SECRET.search(content) or b"\x00" in content:
        raise Error("Sensitive or binary semantic source")
    command = available_command(context)
    root = location(project)
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as work:
        private = Path(work)
        corpus = private / "corpus"
        atomic_write(scoped(corpus, name), content)
        env = environment(private) | {"OLLAMA_BASE_URL": "http://127.0.0.1:11434/v1",
                                      "GRAPHIFY_OUT": str(private / "result")}
        result = process([*command, "extract", ".", "--backend", "ollama", "--model", model,
                          "--api-timeout", "60", "--max-concurrency", "1"], corpus, environment=env)
        if result.returncode or not (private / "result/graph.json").exists():
            raise Error("Local semantic extraction failed. Check Ollama and the installed model.")
        dest = scoped(root, "semantic-" + uuid.uuid4().hex)
        (private / "result").rename(dest)
    return {"directory": str(dest), "document": name, "model": model, "backend": "ollama"}


def execute(arguments, project, catalog):
    operation = arguments.operation
    if "graphify" not in modules.selected(project, catalog):
        if operation in ("status", "git-hook", "after-task"):
            return {"state": "disabled"}
        raise Error("Enable the graphify module first")
    context = modules.context(project, catalog, "graphify")
    if operation == "doctor":
        return modules.diagnostics(context)
    if operation == "semantic":
        return semantic(context, arguments.document, arguments.model)
    policy = context.configuration["refresh"]
    if operation in ("after-task", "git-hook") and policy != operation:
        return {"state": "skipped", "policy": policy}
    stamp = snapshot(context)
    report = state(context, stamp)
    if operation == "status":
        return report
    command = available_command(context)
    if operation in ("build", "update", "rebuild", "after-task", "git-hook"):
        if report["state"] == "fresh" and operation != "rebuild":
            return report | {"reused": True}
        return generate(context, command, operation == "rebuild")
    if report["state"] != "fresh":
        if policy != "on-demand":
            raise Error("Graph is " + report["state"] + ". Run blueprint graphify update.")
        report = generate(context, command, False)
    output = Path(report["directory"])
    if operation in ("open", "report"):
        path = scoped(output, "graph.html" if operation == "open" else "GRAPH_REPORT.md")
        if not webbrowser.open(path.as_uri()):
            raise Error(f"Open the local file: {path}")
        return {"file": str(path)}
    config = context.configuration
    limit = min(arguments.limit or config["max_results"], config["max_results"])
    budget = min(arguments.budget or config["token_budget"], config["token_budget"])
    args = [operation, arguments.term]
    if operation == "path":
        args.append(arguments.destination)
    if operation == "query":
        args.extend(["--budget", str(budget), "--depth", str(min(arguments.depth or config["max_depth"], config["max_depth"]))])
    with tempfile.TemporaryDirectory(dir=project.path(".local")) as private:
        result = process([*command, *args, "--graph", str(scoped(output, "graph.json"))],
                         Path(private), environment=environment(Path(private)))
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    origin = re.search(r"\[src=(.*?) loc=(.*?) community=|^\s*Source:\s+(.+?) (L\d+)\s*$",
                       result.stdout, re.MULTILINE)
    source = None
    if origin:
        filename, line = origin.groups()[:2] if origin[1] is not None else origin.groups()[2:]
        if filename in stamp["files"]:
            source = {"file": filename, "line": line[:32]}
    if result.returncode and not lines:
        lines = [f"Graphify {operation} failed (exit {result.returncode})"]
    bounded = "\n".join(lines[:limit])[:budget * 4]
    return {"ok": result.returncode == 0, "exit_code": result.returncode, "result": bounded,
            "generation": output.name, "graph": str(output / "graph.json"), "first_source": source,
            "truncated": len(lines) > limit or len("\n".join(lines[:limit])) > budget * 4}
