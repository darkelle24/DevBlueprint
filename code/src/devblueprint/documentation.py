"""Markdown metadata, stable IDs and relations."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from .core import Error, Project, check, emit_report, linked, parse_yaml, scoped, yaml_text


TYPES = {
    "discussion": ("DISC", "discussions"),
    "decision": ("DEC", "decisions"),
    "design": ("DES", "design"),
    "architecture": ("ARC", "architecture"),
    "guide": ("GUIDE", "guides"),
    "reference": ("REF", "reference"),
    "review": ("REV", "reviews"),
}


def issue(code: str, message: str, path: str | None = None, severity: str = "error") -> dict:
    entry = {"severity": severity, "code": code, "message": message}
    if path:
        entry["path"] = path
    return entry


def markdown_metadata(path: Path) -> dict | None:
    return parse_markdown_metadata(path.read_text(encoding="utf-8-sig"))


def parse_markdown_metadata(text: str) -> dict | None:
    contents = text.splitlines()
    if not contents or contents[0] != "---":
        return None
    try:
        end = contents.index("---", 1)
    except ValueError:
        raise Error("Unterminated YAML front matter") from None
    metadata = parse_yaml("\n".join(contents[1:end]), "front matter")
    check("document", metadata, "front matter")
    expected = TYPES[metadata["type"]][0]
    if not metadata["id"].startswith(expected + "-"):
        raise Error("Document ID prefix differs from its type")
    if metadata["type"] == "review" and metadata["status"] in ("approved", "implemented") and (
        not metadata.get("evidence")
    ):
        raise Error("An approved or implemented review must cite evidence")
    if metadata.get("updated_on", "9999-12-31") < metadata.get("created_on", ""):
        raise Error("Document updated_on precedes created_on")
    return metadata


def scan(root: Path, project_id: str | None) -> tuple[dict, list]:
    indexed, issues = {}, []
    if not root.is_dir():
        return indexed, [issue("missing-docs", "Documentation directory is missing")]
    for path in sorted(root.rglob("*.md")):
        relative = path.relative_to(root).as_posix()
        try:
            if linked(path) or not scoped(root, relative).is_file():
                raise Error("Documentation path is a symbolic link or special file")
            metadata = markdown_metadata(path)
            if metadata is None:
                if any(folder == path.relative_to(root).parts[0] for _, folder in TYPES.values()):
                    issues.append(issue("missing-front-matter", "This document directory requires metadata", relative))
                continue
            document_id = metadata["id"]
            if document_id in indexed:
                issues.append(issue("duplicate-id", f"Duplicate document ID {document_id}", relative))
            else:
                indexed[document_id] = (relative, metadata)
        except (Error, OSError, UnicodeError) as exc:
            message = str(exc) if isinstance(exc, Error) else "Document could not be read"
            issues.append(issue("document-invalid", message, relative))
    for document_id, (relative, metadata) in indexed.items():
        for relation in metadata["relations"]:
            target = relation["target"]
            if relation.get("project", project_id) != project_id:
                issues.append(issue("external-relation", f"External document {target} cannot be verified", relative, "warning"))
            elif target == document_id:
                issues.append(issue("self-relation", f"Document {target} references itself", relative))
            elif target not in indexed:
                issues.append(issue("missing-relation", f"Local document {target} does not exist", relative))
    return indexed, issues


def validate_docs(root: Path, project_id: str | None = None) -> dict:
    _, issues = scan(root, project_id)
    return emit_report(["document-metadata", "document-id-uniqueness", "document-relations"], issues)


def new(project: Project, kind: str, title: str, summary: str, *, plan: bool) -> dict:
    indexed, issues = scan(project.path(project.logical("documentation")), project.data["project"]["id"])
    if any(item["code"] in ("duplicate-id", "document-invalid") for item in issues):
        raise Error("Fix invalid or duplicate document IDs before allocating a new one")
    prefix, folder = TYPES[kind]
    greatest = max((int(key.split("-")[1]) for key in indexed if key.startswith(prefix + "-")), default=0)
    document_id = f"{prefix}-{greatest + 1:03d}"
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60]
    relative = f"{project.logical('documentation')}/{folder}/{document_id.lower()}-{slug or kind}.md"
    path = project.path(relative)
    if path.exists():
        raise Error(f"Document already exists: {relative}")
    metadata = {
        "schema_version": 1, "id": document_id, "type": kind, "title": title, "status": "draft",
        "summary": summary, "tags": [], "relations": [], "created_on": date.today().isoformat(),
    }
    check("document", metadata)
    template = project.require(f".blueprint/templates/{kind}.md").read_text(encoding="utf-8")
    text = f"---\n{yaml_text(metadata)}---\n\n" + template.replace("{{title}}", title)
    if not plan:
        # O_EXCL prevents replacing a file created outside the project lock.
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8", newline="\n") as file:
            file.write(text)
    return {"plan": plan, "file": relative, "id": document_id}
