"""One-way import of explicitly mapped legacy Markdown, without a legacy binary."""

import os
import re
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from . import documentation, lifecycle
from .core import Error, linked, read_json, read_yaml, yaml_text


IMPORTABLE = {"feature", "request", "technical_design", "progress", "specification"}
KINDS = {"proposal.md": "feature", "tasks.md": "progress", "design.md": "technical_design"}


def register(operations, action):
    parser = action(operations, "migration", "inventory or import explicitly mapped legacy OpenSpec Markdown")
    parser.add_argument("--mapping", help="project-relative YAML correspondence file")
    parser.add_argument("--apply", action="store_true", help="create native drafts; never delete originals")
    parser.add_argument("--retire-legacy", action="store_true", help="archive legacy sources and remove verified originals")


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
    if arguments.retire_legacy:
        if arguments.mapping:
            raise Error("--retire-legacy cannot be combined with --mapping")
        from .distribution import apply_changes

        pending = retire_generated(roadmap.project)
        generated = sorted(pending)
        result = plan_retirement(roadmap, pending)
        if arguments.apply:
            apply_changes(roadmap.project, pending)
            for item in result["items"]:
                if item["state"] == "planned":
                    item["state"] = "archived"
        return result | {"plan": not arguments.apply, "generated_cleanup": generated}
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


def plan_retirement(roadmap, pending):
    from .distribution import current_bytes
    from .prompt_records import folder, serialize, slug
    from .roadmap_structure import rewrite_links, rewrite_unindexed_links

    project = roadmap.project
    root = project.logical("documentation")
    inventory_rows = inventory(roadmap)
    if not inventory_rows:
        return {"ok": True, "items": [], "path_map": {}, "references_updated": []}
    if any(not entry["source"].startswith("openspec/") for entry in inventory_rows):
        raise Error("A custom legacy directory requires explicit mapping and manual review; no files were removed")
    if any(len(roadmap.locations.get(name, [])) != 1 for name in roadmap.associations):
        raise Error("Resolve missing or ambiguous legacy change associations before retiring sources")
    indexed, issues = lifecycle.records(project)
    if issues:
        raise Error("Resolve document errors before retiring legacy files", result={"issues": issues})
    originals = {}
    for key, (relative, data) in indexed.items():
        if origin := data.get("legacy_source"):
            originals.setdefault(origin["path"], []).append((key, f"{root}/{relative}", origin))
    additions, removals, paths, items = {}, {}, {}, []
    for record in inventory_rows:
        source = record["source"]
        if record["state"] == "unsafe_path":
            raise Error(f"Unsafe legacy path requires review: {source}")
        file = project.require(source)
        content = file.read_bytes()
        removals[source] = (content, None)
        if file.name == ".gitkeep" and not content:
            items.append({"source": source, "state": "empty_placeholder"})
            continue
        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise Error(f"Legacy file is not UTF-8; keep it for manual review: {source}") from None
        digest = sha256(content).hexdigest()
        owners = record.get("owners", [])
        parents = {owner.split("-", 1)[0] for owner in owners}
        owner = owners[0] if len(owners) == 1 else next(iter(parents)) if len(parents) == 1 else "PROJECT"
        label = next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), file.name)
        title = " ".join(label.replace("<", "").replace(">", "").split())[:160] or file.name
        kind = "specification"
        if existing := originals.get(source):
            if len(existing) != 1:
                raise Error(f"Multiple imports claim the same legacy source: {source}")
            key, destination, origin = existing[0]
            with project.require(destination).open("rb") as stream:
                documentation.read_front_matter(stream)
                if origin["sha256"] != digest or stream.read(len(content) + 1) != b"\n" + content:
                    raise Error(f"Previously imported bytes differ: {source}")
        else:
            token = sha256(source.encode("utf-8")).hexdigest()[:16].upper()
            key = f"{owner}:SPEC-{token}"
            destination = f"{folder(project, owner)}/archive/{owner}-legacy-{slug(file.stem)}-{token.lower()}.md"
            if current_bytes(project, destination) is not None or key in indexed or destination in additions:
                raise Error(f"Legacy archive destination already exists: {destination}")
            relations = [{"type": "relates_to", "target": value} for value in owners if value in indexed]
            data = lifecycle.metadata({"schema_version": 1, "id": key, "owner": owner, "type": kind,
                                       "title": title, "summary": title, "status": "archived", "tags": [],
                                       "relations": relations, "legacy_source": {"path": source, "sha256": digest,
                                           "byte_length": len(content), "mapped_title": title}})
            additions[destination] = (None, serialize(data, content))
        paths[source] = destination
        items.append({"source": source, "destination": destination, "id": key, "owners": owners,
                      "sha256": digest, "state": "planned"})

    def updated_planning(row, owner=None):
        revised = {field: list(dict.fromkeys(paths.get(path, path) for path in row[field]))
                   for field in ("documents", "evidence", "migrations") if field in row}
        links = [item["destination"] for item in items if "destination" in item and owner in item["owners"]]
        if links:
            revised["documents"] = list(dict.fromkeys([*revised.get("documents", []), *links]))
        result = row | revised
        result.pop("changes", None)
        return result

    inspected = set()
    for relative, data in indexed.values():
        name = f"{root}/{relative}"
        inspected.add(name)
        before = project.require(name).read_bytes()
        stream = BytesIO(before)
        documentation.read_front_matter(stream)
        offset = stream.tell()
        body = before[offset:]
        if not (data.get("legacy_source") or data.get("prompt_role") == "original"):
            body = rewrite_links(body, name, name, paths)
        header = before[:offset]
        if roadmap.native and "planning" in data:
            row = data["planning"]
            planning = updated_planning(row, data["id"])
            if planning != row:
                data = data | {"planning": planning}
                lifecycle.metadata(data)
                header = f"---\n{yaml_text(data)}---\n".encode("utf-8")
        after = header + body
        if after != before:
            additions[name] = (before, after)
    if paths:
        additions.update(rewrite_unindexed_links(project, root, inspected, paths))
    if roadmap.configured:
        from .roadmap import source as roadmap_source

        source = roadmap_source(project)
        config = read_yaml(project.require(source))
        revised = config | {group: {key: updated_planning(row, key) for key, row in config[group].items()}
                            for group in ("milestones", "features", "versions") if group in config}
        if revised != config:
            additions[source] = (current_bytes(project, source), yaml_text(revised).encode("utf-8"))
    if pending.keys() & (additions.keys() | removals.keys()):
        raise Error("The template and legacy migration would both change a project file")
    pending.update(additions)
    pending.update(removals)
    return {"ok": True, "items": items, "path_map": paths,
            "references_updated": sorted(additions.keys() - paths.values())}


def retire_generated(project):
    """Remove only proven generated files, never a project Skill by name alone."""
    from .distribution import current_bytes
    from .modules import text_hash

    receipt = ".local/generated/openspec-files.json"
    pattern = re.compile(r"(?:\.agents|\.hermes)/skills/(?:\.openspec-target|openspec(?:-[a-z0-9-]+)?/.+)")
    pending = {}
    if (before := current_bytes(project, receipt)) is not None:
        data = read_json(project.require(receipt))
        if not isinstance(data, dict):
            raise Error("Invalid legacy Skill receipt; no generated paths were removed")
        for path, digest in data.items():
            if not pattern.fullmatch(path) or not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
                raise Error("Invalid legacy Skill receipt; no generated paths were removed")
            if (content := current_bytes(project, path)) is not None:
                if text_hash(content) != digest:
                    raise Error(f"Modified legacy Skill requires manual review: {path}")
                pending[path] = (content, None)
        pending[receipt] = (before, None)
    settings = ".local/generated/openspec.yml"
    if (before := current_bytes(project, settings)) is not None:
        generated = read_yaml(project.require(settings))
        if isinstance(generated, dict) and generated.keys() == {"strict"} and type(generated["strict"]) is bool:
            pending[settings] = (before, None)
    return pending
