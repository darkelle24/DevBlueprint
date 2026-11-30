"""Measure the local documentation CLI without invoking an AI provider."""

import json
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from devblueprint.cli import main
from devblueprint.core import atomic_write, yaml_text


def timed(project, *command):
    output = StringIO()
    start = perf_counter()
    with redirect_stdout(output):
        code = main(["--project", str(project), "--json", *command])
    elapsed = round(perf_counter() - start, 3)
    result = output.getvalue()
    if code:
        raise RuntimeError(result)
    return elapsed, len(result.encode("utf-8")), json.loads(result)


def benchmark(project, count):
    with redirect_stdout(StringIO()):
        if main(["init", str(project), "--id", "doc-benchmark"]):
            raise RuntimeError("The benchmark project could not be generated")
    sources = project / "docs/guides"
    for number in range(1, count + 1):
        document_id = f"GUIDE-{number:04d}"
        meta = {
            "schema_version": 1, "id": document_id, "type": "guide", "title": f"Guide {number}",
            "status": "implemented", "summary": "Documentation de référence pour le test de volume.",
            "tags": ["documentation", f"group-{number % 20}"],
            "relations": [{"type": "relates_to", "target": f"GUIDE-{(number % count) + 1:04d}"}],
        }
        atomic_write(sources / f"{document_id}.md", f"---\n{yaml_text(meta)}---\n\n# Guide {number}\n")
    creation, _, created = timed(project, "doc", "sync")
    full, _, repeated = timed(project, "doc", "sync")
    incremental, _, cached = timed(project, "doc", "sync", "--changed")
    file = sources / "GUIDE-0001.md"
    starting = file.read_bytes()
    atomic_write(file, starting.replace(b"title: Guide 1\n", b"title: Guide updated\n"))
    updated, _, changed = timed(project, "doc", "sync", "--changed")
    atomic_write(file, file.read_bytes().replace(b"title: Guide updated\n", b"title: Guide revised\n"))
    full_updated, _, full_change = timed(project, "doc", "sync")
    index = project / "artifacts/documentation/index.json"
    index.unlink()
    indexing, _, _ = timed(project, "doc", "index")
    search, search_bytes, _ = timed(project, "doc", "search", "référence", "--limit", "10")
    context, context_bytes, _ = timed(project, "doc", "context", "GUIDE-0001", "--depth", "2", "--limit", "10")
    return {
        "documents": count, "initial_sync_s": creation, "full_noop_s": full, "incremental_noop_s": incremental,
        "incremental_title_change_s": updated, "full_title_change_s": full_updated,
        "index_s": indexing, "search_s": search, "context_s": context,
        "initial_writes": created["files_written"], "full_noop_writes": repeated["files_written"],
        "incremental_noop_writes": cached["files_written"], "incremental_title_writes": changed["files_written"],
        "full_title_writes": full_change["files_written"], "index_bytes": index.stat().st_size,
        "search_json_bytes": search_bytes, "context_json_bytes": context_bytes,
    }


if __name__ == "__main__":
    work = Path(".local").resolve()
    work.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="doc-benchmark-", dir=work) as temporary:
        for size in (10, 100, 500, 1000):
            print(json.dumps(benchmark(Path(temporary) / f"size-{size}", size)), flush=True)
