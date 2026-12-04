"""Structured lifecycle documents through the public CLI and document network."""

import pytest

from test_roadmap import fixture_roadmap


def test_create_prompt_and_resolve_it_by_id(generated, invoke):
    fixture_roadmap(generated)
    run = lambda *args, **kw: invoke("--project", generated, "roadmap", *args, **kw)
    arguments = ("create", "prompt", "--owner", "M01-F01", "--title", "Development prompt")
    preview = run(*arguments)
    path = generated / preview["path"]
    assert not path.parent.exists()
    run(*arguments, "--apply")
    assert "## Prompt" in path.read_text(encoding="utf-8")
    assert run("get", "M01-F01:PROMPT")["document"]["metadata"]["owner"] == "M01-F01"
    assert "body" not in run("get", "M01-F01:PROMPT")["document"]
    assert "## Prompt" in run("get", "M01-F01:PROMPT", "--body")["document"]["body"]
    assert run("context", "M01-F01")["documents"][0]["kind"] == "prompt"
    assert invoke("--project", generated, "validate", "--contracts-only")["ok"]


def test_export_filters_and_resolves_moved_documents(generated, invoke):
    fixture_roadmap(generated)
    run = lambda *args, **kw: invoke("--project", generated, "roadmap", *args, **kw)
    created = run("create", "prompt", "--owner", "M01-F01", "--title", "Development prompt", "--apply")
    moved = generated / "docs/moved-prompt.md"
    (generated / created["path"]).rename(moved)
    assert run("context", "M01-F01")["documents"][0]["path"] == "docs/moved-prompt.md"
    result = run("export", "--type", "prompt", "--status", "draft", "--field", "id")
    assert result == {"ok": True, "schema_version": 1, "documents": [{"path": "docs/moved-prompt.md",
                                                                      "metadata": {"id": "M01-F01:PROMPT"}}]}
    assert run("export", "--type", "prompt", "--status", "active")["documents"] == []
    search = invoke("--project", generated, "doc", "search", "--type", "prompt", "--status", "draft")
    assert [document["id"] for document in search["documents"]] == ["M01-F01:PROMPT"]


def test_validate_rejects_duplicate_ids_and_incompatible_schema(generated, invoke):
    fixture_roadmap(generated)
    run = lambda *args, **kw: invoke("--project", generated, "roadmap", *args, **kw)
    created = run("create", "prompt", "--owner", "M01-F01", "--title", "Development prompt", "--apply")
    text = (generated / created["path"]).read_text(encoding="utf-8")
    other = generated / "docs/other.md"
    other.write_text(text, encoding="utf-8")
    assert any(item["code"] == "duplicate-id" for item in run("validate", code=1)["issues"])
    other.write_text(text.replace("schema_version: 1", "schema_version: 2"), encoding="utf-8")
    assert any("Unsupported lifecycle document schema_version" in item["message"]
               for item in run("validate", code=1)["issues"])
    other.write_text(text.replace("schema_version: 1", "schema_version: 1\nschema_version: 1"), encoding="utf-8")
    assert any("invalid YAML" in item["message"] for item in run("validate", code=1)["issues"])


@pytest.mark.parametrize("kind, section", [
    ("milestone", "Objectifs"), ("feature", "Objectif"), ("specification", "Exigences"),
    ("request", "Demande originale"), ("technical_design", "Décisions"), ("progress", "Checkpoint"),
    ("audit", "Constats"), ("tests", "Résultats"), ("validation", "Vérifications"),
    ("migration_report", "Inventaire"),
])
def test_document_types_use_their_own_templates(generated, invoke, kind, section):
    fixture_roadmap(generated)
    owner = "M01" if kind == "milestone" else "M01-F01"
    run = lambda *args, **kw: invoke("--project", generated, "roadmap", *args, **kw)
    created = run("create", kind, "--owner", owner, "--title", "Titre", "--apply")
    record = run("get", created["metadata"]["id"], "--body")["document"]
    assert record["metadata"]["type"] == kind
    assert f"## {section}\n" in record["body"]
    assert invoke("--project", generated, "validate", "--contracts-only")["ok"]


def test_metadata_edit_preserves_manual_body_and_rejects_inconsistent_results(generated, invoke):
    fixture_roadmap(generated)
    run = lambda *args, **kw: invoke("--project", generated, "roadmap", *args, **kw)
    created = run("create", "tests", "--owner", "M01-F01", "--title", "Campaign", "--apply")
    key = created["metadata"]["id"]
    path = generated / created["path"]
    path.write_bytes(path.read_bytes() + b"\r\nManual content\r\n")
    old = path.read_bytes()
    payload = '{"result":"passed", "executed":2, "passed":1, "failed":0, "skipped":0}'
    assert "Tests executed" in run("set", key, payload, "--apply", code=1)["error"]
    assert path.read_bytes() == old
    run("set", key, '{"summary":"New summary"}', "--apply")
    assert path.read_bytes().split(b"\n---\n", 1)[1] == old.split(b"\n---\n", 1)[1]
    assert run("get", key)["document"]["metadata"]["summary"] == "New summary"


def test_legacy_migration_requires_mapping_and_never_removes_sources(generated, invoke):
    from devblueprint.core import atomic_write, yaml_text

    manifest, roadmap = fixture_roadmap(generated)
    for row in roadmap["features"].values():
        row["changes"] = ["old-change"]
    atomic_write(manifest, yaml_text(roadmap))
    source = "openspec/changes/archive/2026-11-30-old-change/proposal.md"
    legacy = b"# Change\r\n\r\nOriginal text.\r\n"
    atomic_write(generated / source, legacy)
    run = lambda *args, **kw: invoke("--project", generated, "roadmap", "migration", *args, **kw)
    first = run()
    assert first["items"][0]["owners"] == ["M01-F01", "M01-F02"]
    assert first["items"][0]["state"] == "decision_required"
    assert not (generated / "docs/roadmap").exists()
    mapping = "config/migration.yml"
    atomic_write(generated / mapping, yaml_text({source: {"type": "request", "owner": "M01-F01", "title": "Legacy proposal"}}))
    plan = run("--mapping", mapping)
    path = generated / plan["items"][0]["destination"]
    assert plan["items"][0]["state"] == "planned" and not path.exists()
    run("--mapping", mapping, "--apply")
    assert path.read_bytes().endswith(legacy)
    assert (generated / source).read_bytes() == legacy
    assert run("--mapping", mapping, "--apply")["items"][0]["state"] == "verified"
    atomic_write(generated / source, legacy + b"An edit.\n")
    assert run("--mapping", mapping, "--apply", code=1)["items"][0]["state"] == "conflict"
    assert path.read_bytes().endswith(legacy)


def test_native_workflow_starts_with_roadmap_validation(generated, invoke):
    result = invoke("--project", generated, "workflow", "plan", "feature", "--step", "specify")
    assert "openspec" not in result["modules"]
    assert result["steps"][0]["validate"] == ["roadmap validate"]


def test_project_classification_and_dependency_cycles(generated, invoke):
    fixture_roadmap(generated)
    run = lambda *args, **kw: invoke("--project", generated, "roadmap", *args, **kw)
    for owner in ("M01-F01", "M01-F02"):
        run("create", "feature", "--owner", owner, "--title", owner, "--apply")
    run("set", "M01-F01", '{"category":"payments","components":["ledger"]}', "--apply", code=1)
    (generated / "config/lifecycle.yml").write_text(
        "schema_version: 1\ncategories: [payments]\ncomponents: [ledger]\n", encoding="utf-8"
    )
    run("set", "M01-F01", '{"category":"payments","components":["ledger"],'
        '"relations":[{"type":"depends_on","target":"M01-F02"}]}', "--apply")
    assert len(run("export", "--category", "payments")["documents"]) == 1
    result = run("set", "M01-F02", '{"relations":[{"type":"depends_on","target":"M01-F01"}]}', "--apply", code=1)
    assert any(item["code"] == "lifecycle-dependency-cycle" for item in result["issues"])


def test_import_verification_survives_generated_backlinks(generated, invoke):
    from devblueprint.core import atomic_write, read_yaml, yaml_text

    fixture_roadmap(generated)
    project = generated / "project.yml"
    atomic_write(project, yaml_text(read_yaml(project) | {"documentation": {"markdown_backlinks": True}}))
    source = "openspec/changes/old/proposal.md"
    atomic_write(generated / source, b"# Original\r\n")
    path = "config/migration.yml"
    entry = {"type": "request", "owner": "M01-F01", "title": "Legacy"}
    atomic_write(generated / path, yaml_text({source: entry}))
    run = lambda *args, **kw: invoke("--project", generated, "roadmap", *args, **kw)
    imported = run("migration", "--mapping", path, "--apply")["items"][0]
    prompt = run("create", "prompt", "--owner", "M01-F01", "--title", "Prompt", "--apply")
    run("set", prompt["metadata"]["id"],
        '{"relations":[{"type":"relates_to","target":"' + imported["id"] + '"}]}', "--apply")
    invoke("--project", generated, "doc", "sync")
    assert b"<!-- blueprint:backlinks:start -->" in (generated / imported["destination"]).read_bytes()
    assert run("migration", "--mapping", path)["items"][0]["state"] == "verified"
    atomic_write(generated / path, yaml_text({source: entry | {"title": "Different"}}))
    assert run("migration", "--mapping", path, code=1)["items"][0]["state"] == "conflict"


def test_invalid_portable_tag_and_failed_count_rejected(generated, invoke):
    fixture_roadmap(generated)
    run = lambda *args, **kw: invoke("--project", generated, "roadmap", *args, **kw)
    report = run("create", "tests", "--owner", "M01-F01", "--title", "Test", "--apply")
    key = report["metadata"]["id"]
    run("set", key, '{"tags":["con"]}', "--apply", code=1)
    run("set", key, '{"result":"failed","executed":1,"passed":1,"failed":0,"skipped":0}', "--apply", code=1)


def test_inventory_uses_the_configured_legacy_root(generated, invoke):
    from devblueprint.core import atomic_write, read_yaml, yaml_text

    manifest, roadmap = fixture_roadmap(generated)
    roadmap["features"]["M01-F01"]["changes"] = ["old"]
    atomic_write(manifest, yaml_text(roadmap))
    policy = generated / "config/git.yml"
    data = read_yaml(policy)
    data.setdefault("release", {})["openspec_changes"] = "legacy/changes"
    atomic_write(policy, yaml_text(data))
    source = "legacy/changes/old/proposal.md"
    atomic_write(generated / source, "# Original\n")
    report = invoke("--project", generated, "roadmap", "migration")
    assert [(item["source"], item["owners"]) for item in report["items"]] == [(source, ["M01-F01"])]


def test_documentation_opt_out_does_not_disable_owner_validation(generated, invoke):
    from devblueprint.core import atomic_write, read_yaml, yaml_text

    manifest, roadmap = fixture_roadmap(generated)
    project = generated / "project.yml"
    data = read_yaml(project)
    data["validation"]["documents"] = False
    atomic_write(project, yaml_text(data))
    validate = lambda **kw: invoke("--project", generated, "validate", "--contracts-only", **kw)
    atomic_write(generated / "docs/broken.md", "---\ninvalid: [\n---\n")
    assert validate()["ok"]
    (generated / "docs/broken.md").unlink()
    invoke("--project", generated, "roadmap", "create", "prompt", "--owner", "M01-F02", "--title", "Prompt", "--apply")
    roadmap["features"].pop("M01-F02")
    atomic_write(manifest, yaml_text(roadmap))
    assert any(issue["code"] == "unknown-lifecycle-owner" for issue in validate(code=1)["issues"])
