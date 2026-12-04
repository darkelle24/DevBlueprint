"""Versioned lifecycle documents over the existing Markdown network."""

import re
from datetime import date
from graphlib import CycleError, TopologicalSorter
from io import BytesIO
from uuid import uuid4

from . import documentation
from .core import Error, bundled, check, parse_yaml, read_yaml, validator, yaml_text


SCHEMA = "lifecycle-v1"
CLASSIFICATION = "lifecycle-classification-v1"
EXPORT_VERSION = 1
STEMS = {"milestone": None, "feature": None, "prompt": "PROMPT", "progress": "PROGRESS",
         "technical_design": "DESIGN", "specification": "SPEC", "request": "REQ",
         "audit": "AUD", "tests": "TEST", "validation": "VAL", "migration_report": "MIG"}
COLLECTIONS = {"specification": "specifications", "request": "requests", "audit": "audits", "tests": "tests",
               "validation": "validations", "migration_report": "migrations"}
IMMUTABLE = {"id", "type", "owner", "schema_version", "created_on", "updated_on", "legacy_source"}


def metadata(data: dict) -> dict:
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        raise Error("Unsupported lifecycle document schema_version")
    check(SCHEMA, data, "lifecycle front matter")
    for tag in data["tags"]:
        documentation.tag_name(tag)
    kind, owner, key = data["type"], data["owner"], data["id"]
    stem = STEMS[kind]
    expected = owner if stem is None else f"{owner}:{stem}"
    expected = re.escape(expected) + (r"-[A-F0-9]{16}" if kind in COLLECTIONS else "")
    if not re.fullmatch(expected, key) or (kind in {"feature", "milestone"} and ("-" in owner) != (kind == "feature")):
        raise Error("Lifecycle document ID does not match its owner and type")
    if data.get("updated_on", data["created_on"]) < data["created_on"]:
        raise Error("Document updated_on precedes created_on")
    if kind == "tests" and "executed" in data:
        if data["executed"] != data["passed"] + data["failed"]:
            raise Error("Tests executed must equal passed plus failed; skipped tests were not executed")
        result = data.get("result")
        if ((result == "passed" and (not data["passed"] or data["failed"]))
                or (result == "failed" and not data["failed"])
                or (result == "not_run" and data["executed"])):
            raise Error("Test counts contradict the recorded result")
    return data


def register(operations, action):
    new = action(operations, "create", "preview or create a lifecycle document")
    new.add_argument("type", choices=STEMS)
    new.add_argument("--owner", required=True)
    new.add_argument("--title", required=True)
    new.add_argument("--summary")
    new.add_argument("--apply", action="store_true")
    get = action(operations, "get", "resolve a structured lifecycle document")
    get.add_argument("id")
    get.add_argument("--body", action="store_true")
    update = action(operations, "set", "update metadata without editing the Markdown body")
    update.add_argument("id")
    update.add_argument("metadata", help="JSON object of the properties to update")
    update.add_argument("--apply", action="store_true")
    export = action(operations, "export", "export structured lifecycle metadata")
    export.add_argument("--type", choices=STEMS)
    export.add_argument("--status")
    export.add_argument("--owner")
    export.add_argument("--category")
    export.add_argument("--field", action="append")
    schema = action(operations, "schema", "show the versioned lifecycle metadata contract")
    schema.add_argument("type", choices=STEMS)


def project_issues(roadmap, records):
    owners = roadmap.milestones.keys() | roadmap.features.keys()
    project = roadmap.project
    path = project.path(f"{project.logical('configuration')}/lifecycle.yml")
    if path.exists():
        try:
            settings = read_yaml(path)
            check(CLASSIFICATION, settings, path.name)
        except Error as exc:
            return [documentation.issue("lifecycle-classification-invalid", str(exc), path.relative_to(project.root).as_posix())]
    else:
        settings = {}
    properties = validator(CLASSIFICATION).schema["properties"]
    categories = set(properties["categories"]["default"]) | set(settings.get("categories", []))
    components = set(settings.get("components", []))
    graph = TopologicalSorter()
    issues = []
    for key, (path, data) in records.items():
        if data["type"] not in STEMS:
            continue
        if data["owner"] not in owners:
            issues.append(documentation.issue("unknown-lifecycle-owner", f"Unknown roadmap owner {data['owner']}", path))
        if "category" in data and data["category"] not in categories:
            issues.append(documentation.issue("lifecycle-unknown-category", f"Unknown category {data['category']}", path))
        for component in sorted(set(data.get("components", [])) - components):
            issues.append(documentation.issue("lifecycle-unknown-component", f"Unknown component {component}", path))
        graph.add(key, *(rel["target"] for rel in data["relations"] if rel["type"] == "depends_on"))
    try:
        graph.prepare()
    except CycleError as exc:
        chain = exc.args[1]
        issues.append(documentation.issue("lifecycle-dependency-cycle", "Dependency cycle: " + " -> ".join(chain)))
    return issues


def records(project):
    root = project.path(project.logical("documentation"))
    if not root.exists():
        return {}, []
    scanned, issues = documentation.scan(root, project.data["project"]["id"])
    return scanned, [item for item in issues if item["severity"] == "error"]


def path_for(project, owner, stem):
    folder = owner.replace("-", "/", 1)
    return f"{project.logical('documentation')}/roadmap/{folder}/{stem}.md"


def location(project, kind, owner, token=None):
    stem = STEMS[kind]
    if kind in COLLECTIONS:
        stem = f"{stem}-{token or uuid4().hex[:16].upper()}"
    filename = stem or owner.rsplit("-", 1)[-1]
    if kind in COLLECTIONS:
        filename = f"{COLLECTIONS[kind]}/{filename}"
    return (f"{owner}:{stem}" if stem else owner), path_for(project, owner, filename)


def draft(kind, owner, key, title, summary=None, **extra):
    contract = validator(SCHEMA).schema
    return metadata({
        **{name: rule["default"] for name, rule in contract["properties"].items() if "default" in rule},
        "schema_version": 1, "id": key, "type": kind, "owner": owner, "title": title, "summary": summary or title,
        "created_on": date.today().isoformat(), **extra,
    })


def export_documents(project, indexed, *, kind=None, status=None, owner=None, category=None, fields=None):
    root = project.logical("documentation")
    return [
        {"path": f"{root}/{relative}", "metadata": data if not fields else
         {key: data[key] for key in fields if key in data}}
        for _, (relative, data) in sorted(indexed.items())
        if data["type"] in STEMS and (kind is None or data["type"] == kind)
        and (status is None or data["status"] == status) and (owner is None or data.get("owner") == owner)
        and (category is None or data.get("category") == category)
    ]


def create(arguments, roadmap, indexed):
    project = roadmap.project
    kind, owner = arguments.type, arguments.owner
    key, relative = location(project, kind, owner)
    data = draft(kind, owner, key, arguments.title, arguments.summary)
    path = project.path(relative)
    if arguments.owner not in roadmap.milestones and arguments.owner not in roadmap.features:
        raise Error(f"Unknown roadmap owner {arguments.owner}")
    if data["id"] in indexed or path.exists():
        raise Error(f"Lifecycle document already exists: {data['id']}")
    template = bundled(f".blueprint/templates/lifecycle/{kind}.md").read_text(encoding="utf-8")
    rendered = f"---\n{yaml_text(data)}---\n\n" + template.replace("{{title}}", data["title"])
    if arguments.apply:
        from .doc_network import Change, apply

        apply(project, [Change(relative, None, rendered.encode("utf-8"))])
    return {"ok": True, "plan": not arguments.apply, "path": relative, "metadata": data}


def update(arguments, roadmap, indexed, relative, data):
    project = roadmap.project
    path = f"{project.logical('documentation')}/{relative}"
    edits = parse_yaml(arguments.metadata, "metadata update")
    if not isinstance(edits, dict) or any(not isinstance(key, str) or key in IMMUTABLE for key in edits):
        raise Error("Expected a mapping of editable metadata properties")
    new = data | edits
    changed = new != data
    if changed:
        new["updated_on"] = date.today().isoformat()
    metadata(new)
    local = indexed.keys() - {data["id"]}
    if any(relation["target"] not in local for relation in new["relations"]):
        raise Error("Relations must target existing documents other than this document")
    issues = project_issues(roadmap, indexed | {data["id"]: (relative, new)})
    if issues:
        return {"ok": False, "issues": issues}
    file = project.require(path)
    before = file.read_bytes()
    with BytesIO(before) as contents:
        header = documentation.read_front_matter(contents)
        if header is None or documentation.document_metadata(header) != data:
            raise Error(f"File changed during metadata update: {path}")
        body = contents.read()
    if arguments.apply and changed:
        from .doc_network import Change, apply

        apply(project, [Change(path, before, f"---\n{yaml_text(new)}---\n".encode("utf-8") + body)])
    return {"ok": True, "plan": not arguments.apply, "changed": changed, "path": path, "metadata": new}


def execute(arguments, roadmap):
    if arguments.operation == "schema":
        schema = validator(SCHEMA).schema
        properties = schema["properties"] | {"type": {"const": arguments.type}}
        return {"ok": True, "type": arguments.type, "schema": schema | {"properties": properties}}
    project = roadmap.project
    indexed, issues = records(project)
    issues.extend(project_issues(roadmap, indexed))
    if issues:
        return {"ok": False, "issues": issues}
    if arguments.operation == "create":
        return create(arguments, roadmap, indexed)
    if arguments.operation == "export":
        documents = export_documents(project, indexed, kind=arguments.type, status=arguments.status,
                                     owner=arguments.owner, category=arguments.category, fields=arguments.field)
        return {"ok": True, "schema_version": EXPORT_VERSION, "documents": documents}
    relative, data = indexed.get(arguments.id, (None, {}))
    if data.get("type") not in STEMS:
        raise Error(f"Unknown lifecycle document: {arguments.id}")
    path = f"{project.logical('documentation')}/{relative}"
    if arguments.operation == "set":
        return update(arguments, roadmap, indexed, relative, data)
    result = {"path": path, "metadata": data}
    if arguments.body:
        with BytesIO(project.require(path).read_bytes()) as contents:
            header = documentation.read_front_matter(contents)
            if header is None or documentation.document_metadata(header) != data:
                raise Error(f"File changed during metadata lookup: {path}")
            result["body"] = contents.read().decode("utf-8")
    return {"ok": True, "schema_version": EXPORT_VERSION, "document": result}
