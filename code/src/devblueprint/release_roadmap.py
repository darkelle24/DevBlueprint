"""Derive release associations from committed roadmap acceptance transitions."""

from functools import lru_cache
from pathlib import PurePosixPath
from urllib.parse import quote

from . import changelog, changelog_references as refs, git_standard as git, versions
from .core import Error, check, parse_yaml, portable

ACCEPTED = {"validated", "integrated"}
GROUPS = ("milestones", "features")


def eligible(value):
    parsed = versions.require(value)
    return not parsed.prerelease and parsed.patch == 0


def previous_boundary(publications):
    return next((record["commit"] for value, record in reversed(list(publications)) if eligible(value)), None)


def roadmap_trace(project, previous, through):
    from .roadmap import source
    from . import prompt_records, roadmap_structure

    path = source(project)
    result = {"milestones": {}, "features": {}, "issues": []}

    def issue(code, key=None):
        result["issues"].append({"code": code, **({"id": key} if key else {})})

    def snapshot(sha):
        text = changelog.snapshot(project.root, sha, path)
        if text is not None:
            data = parse_yaml(text, path)
            if isinstance(data, dict) and data.get("schema_version") == 2:
                return roadmap_structure.load(project, data, sha)
            check("roadmap", data, path)
            return data
        return None

    try:
        final = snapshot(through)
        if final is None:
            issue("roadmap-snapshot-unavailable")
            return result
        baseline = snapshot(previous) if previous else None
        if previous and baseline is None:
            issue("roadmap-baseline-unavailable")
            return result
        def changes(*bounds):
            return git.output(project.root, "rev-list", "--first-parent", "--full-history", "--reverse",
                              *bounds, "--", ":(literal)" + path,
                              ":(literal)" + project.logical("documentation") + "/roadmap").splitlines()

        commits = changes(through)
        window = set(changes(through, f"^{previous}") if previous else commits)
        states, seen, transitions = {}, set(), {}
        for sha in commits:
            data = snapshot(sha) or {group: {} for group in GROUPS}
            current = {prompt_records.canonical_or_legacy_scope(key): item["state"]
                       for group in GROUPS for key, item in data[group].items()}
            for key, state in current.items():
                if state in ACCEPTED and states.get(key) not in ACCEPTED:
                    if sha in window:
                        event = ("revalidated" if key in seen else "validated") if key in states else None
                        transitions[key] = (sha, event)
                    seen.add(key)
            states = current

    except (Error, OSError, UnicodeError):
        issue("roadmap-history-unreadable")
        return result

    @lru_cache(maxsize=None)
    def exists(relative):
        try:
            return changelog.snapshot_bytes(project.root, through, portable(relative)) is not None
        except Error:
            return False

    resolver = refs.Resolver(project, "CHANGELOG.md", "", at=through)

    def definition(key, row, kind):
        documents = row.get("documents", [])
        identified = []
        for path in documents:
            if PurePosixPath(path).suffix.casefold() != ".md" or not exists(path):
                continue
            metadata = resolver.metadata(path)
            if metadata and metadata["type"] == kind and metadata["id"] == key:
                identified.append(path)
        if len(identified) > 1:
            return None
        if identified:
            path = identified[0]
        elif kind == "milestone":
            path = row.get("overview")
        else:
            # Legacy rows can point at their parent's overview, which isn't a feature definition.
            accepted_names = {key.casefold(), key.rsplit("-", 1)[-1].casefold()}
            matches = [p for p in documents if PurePosixPath(p).suffix.casefold() == ".md"
                       and PurePosixPath(p).stem.casefold() in accepted_names]
            path = matches[0] if len(matches) == 1 else None
        if not path or not exists(path) or len(row["name"].splitlines()) != 1:
            return None
        metadata = resolver.metadata(path)
        if metadata and metadata["type"] in {"milestone", "feature"} and (metadata["type"], metadata["id"]) != (kind, key):
            return None
        return {"title": row["name"], "path": path}

    for group in GROUPS:
        for key, row in sorted(final[group].items()):
            identity = prompt_records.canonical_or_legacy_scope(key)
            if row["state"] not in ACCEPTED or identity not in transitions:
                continue
            sha, event = transitions[identity]
            if not event:
                issue("roadmap-validation-transition-ambiguous", key)
                continue
            item = definition(key, row, "milestone" if group == "milestones" else "feature")
            if item is None:
                issue("roadmap-definition-unavailable", key)
                continue
            item.update(state=row["state"], event=event, validated_at=sha)
            if group == "milestones":
                states = [f["state"] for fid, f in final["features"].items() if fid.startswith(key + "-")]
                item["progress"] = {"validated": sum(s in ACCEPTED for s in states), "total": len(states)}
            else:
                parent = key.rsplit("-", 1)[0]
                owner = final["milestones"].get(parent)
                parent_doc = definition(parent, owner, "milestone") if owner else None
                if parent_doc is None:
                    issue("roadmap-parent-definition-unavailable", key)
                    continue
                evidence = row.get("evidence", [])
                if not evidence or not all(exists(p) for p in evidence):
                    issue("roadmap-validation-evidence-unavailable", key)
                    continue
                if any(final["features"].get(dep, {}).get("state") not in ACCEPTED for dep in row.get("depends_on", [])):
                    issue("roadmap-validation-dependency-unmet", key)
                    continue
                item.update(parent={"id": parent, **parent_doc}, evidence=evidence)
            result[group][key] = item
    return result


def section(trace, path, *, level=4):
    def link(key, item):
        href = changelog.project_reference_href(quote(item["path"], safe="/"), path)
        return f"[{key} — {refs.escape_label(item['title'])}](<{href}>)"

    def event(item):
        return " · revalidé" if item["event"] == "revalidated" else ""

    lines = []
    heading = "#" * level
    if trace.get("milestones"):
        lines += ["", f"{heading} 🎯 Jalons validés", ""]
        for key, item in trace["milestones"].items():
            progress = item["progress"]
            lines.append(f"- {link(key, item)} · {progress['validated']}/{progress['total']} fonctionnalités validées" + event(item))
    if trace.get("features"):
        lines += ["", f"{heading} 🚀 Fonctionnalités validées", ""]
        by_parent = {}
        for key, item in trace["features"].items():
            by_parent.setdefault(item["parent"]["id"], []).append((key, item))
        for parent, items in by_parent.items():
            lines.append(f"- {link(parent, items[0][1]['parent'])}")
            lines.extend(f"  - {link(key, item)}{event(item)}" for key, item in items)
    return lines
