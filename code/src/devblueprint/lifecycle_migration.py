"""One-way import of explicitly mapped legacy Markdown, without a legacy binary."""

import os
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from . import documentation, lifecycle
from .core import Error, linked, read_yaml, yaml_text


IMPORTABLE = {"feature", "request", "technical_design", "progress", "specification"}
KINDS = {"proposal.md": "feature", "tasks.md": "progress", "design.md": "technical_design"}


def register(operations, action):
    parser = action(operations, "migration", "inventory or import explicitly mapped legacy OpenSpec Markdown")
    parser.add_argument("--mapping", help="project-relative YAML correspondence file")
    parser.add_argument("--apply", action="store_true", help="create native drafts; never delete originals")


def inventory(roadmap):
    from .roadmap import legacy_changes_root

    project = roadmap.project
    configured = project.path(legacy_changes_root(project))
    default = project.path("openspec")
    roots = [default] if configured.is_relative_to(default) else [default, configured]
    changes = [configured, default / "changes"]
    items = {item["source"]: item for root in roots for item in inventory_tree(roadmap, root, changes)}
    return [items[source] for source in sorted(items)]


def inventory_tree(roadmap, base, changes):
    project = roadmap.project
    if not base.exists():
        return
    if not base.is_dir():
        raise Error("The legacy root is not a directory")
    associations = {}
    for key, candidates in roadmap.locations.items():
        for path, state in candidates:
            if len(candidates) == 1 and state != "ambiguous":
                associations.setdefault(path, set()).update(roadmap.associations[key])

    def unreadable(error):
        raise error

    for directory, folders, files in os.walk(base, onerror=unreadable):
        directory = Path(directory)
        for name in sorted(folders + files):
            file = directory / name
            source = file.relative_to(project.root).as_posix()
            if linked(file):
                if name in folders:
                    folders.remove(name)
                yield {"source": source, "state": "unsafe_path"}
                continue
            if name in folders:
                continue
            change_root = next((root for root in changes if file.is_relative_to(root)), None)
            parts = file.relative_to(change_root or base).parts
            archived = change_root is not None and parts[0] == "archive"
            offset = 2 if archived else 1
            subset = parts[offset:]
            change = change_root is not None and len(parts) > offset
            kind = None
            if change and len(subset) == 1:
                kind = KINDS.get(name)
            if name == "spec.md" and ((change_root is None and len(parts) == 3 and parts[0] == "specs") or
                                       (change and len(subset) == 3 and subset[0] == "specs")):
                kind = "specification"
            item = {"source": source, "state": "decision_required" if kind else "not_importable"}
            if kind:
                if not file.is_file():
                    yield {"source": source, "state": "unsafe_path"}
                    continue
                association = (change_root.joinpath(*parts[:offset]).relative_to(project.root).as_posix()
                               if change_root is not None else None)
                item.update(suggested_type=kind, archived=archived, owners=sorted(associations.get(association, [])))
            yield item


def import_plan(roadmap, items, mapping):
    project = roadmap.project
    indexed, issues = lifecycle.records(project)
    issues.extend(lifecycle.project_issues(roadmap, indexed))
    if issues:
        raise Error("Resolve native document errors before importing", result={"issues": issues})
    by_source = {}
    for key, (_, data) in indexed.items():
        if origin := data.get("legacy_source"):
            by_source.setdefault(origin["path"], set()).add(key)
    pending, originals = {}, {}
    reserved = set(indexed)
    owners = roadmap.milestones.keys() | roadmap.features.keys()
    known = {item["source"] for item in items if "suggested_type" in item}
    if mapping.keys() - known:
        raise Error("The mapping names a source that is not importable")
    for item in items:
        source = item["source"]
        if source not in known:
            continue
        content = project.require(source).read_bytes()
        origin = {"path": source, "sha256": sha256(content).hexdigest()}
        item["sha256"] = origin["sha256"]
        if source not in mapping:
            continue
        entry = mapping[source]
        if (not isinstance(entry, dict) or entry.keys() != {"type", "owner", "title"}
                or not all(isinstance(value, str) for value in entry.values())):
            raise Error("Mapping entries require exactly type, owner and title strings")
        kind, owner = entry["type"], entry["owner"]
        if kind not in IMPORTABLE or owner not in owners:
            raise Error("A mapping entry selects an unsupported type or unknown owner")
        origin.update(byte_length=len(content), mapped_title=entry["title"])
        token = sha256(source.encode("utf-8")).hexdigest()[:16].upper()
        key, destination = lifecycle.location(project, kind, owner, token)
        data = lifecycle.draft(kind, owner, key, entry["title"], legacy_source=origin)
        item.update(id=key, destination=destination, state="conflict")
        if by_source.get(source, {key}) != {key}:
            continue
        try:
            content.decode("utf-8")
        except UnicodeError:
            item["state"] = "invalid_encoding"
            continue
        if key in indexed:
            relative, existing = indexed[key]
            destination = f"{project.logical('documentation')}/{relative}"
            item["destination"] = destination
            with BytesIO(project.require(destination).read_bytes()) as stream:
                header = documentation.read_front_matter(stream)
                if (header is not None and documentation.document_metadata(header) == existing
                        and existing.get("legacy_source") == origin and stream.read(len(content) + 1) == b"\n" + content):
                    item["state"] = "verified"
            continue
        if key in reserved or project.path(destination).exists():
            continue
        reserved.add(key)
        item["state"] = "planned"
        originals[source] = content
        pending[destination] = f"---\n{yaml_text(data)}---\n\n".encode("utf-8") + content
    return pending, originals


def execute(arguments, roadmap):
    project = roadmap.project
    if arguments.apply and not arguments.mapping:
        raise Error("Applying an import requires an explicit --mapping")
    mapping = read_yaml(project.require(arguments.mapping)) if arguments.mapping else {}
    if not isinstance(mapping, dict) or not all(isinstance(key, str) for key in mapping):
        raise Error("Expected a mapping keyed by legacy source path")
    items = inventory(roadmap)
    pending, originals = import_plan(roadmap, items, mapping)
    ok = not any(item["state"] in {"conflict", "invalid_encoding", "unsafe_path"} for item in items)
    if arguments.apply and ok:
        from .doc_network import Change, apply

        if any(project.require(source).read_bytes() != content for source, content in originals.items()):
            raise Error("A source changed during migration planning")
        apply(project, [Change(path, None, content) for path, content in pending.items()])
        for item in items:
            if item["state"] == "planned":
                destination = item["destination"]
                if project.require(destination).read_bytes() != pending[destination]:
                    raise Error(f"Migrated document verification failed: {destination}")
                item["state"] = "imported"
    return {"ok": ok, "schema_version": 1, "plan": not arguments.apply, "items": items}
