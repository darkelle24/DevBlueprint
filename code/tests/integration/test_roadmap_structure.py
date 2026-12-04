import json
import subprocess

import pytest

from conftest import commit
from devblueprint import distribution
from devblueprint.core import Project, atomic_write, git, json_text, read_json, read_yaml, yaml_text
from devblueprint.modules import text_hash
from devblueprint.release import roadmap_release_check
from devblueprint.roadmap import Roadmap
from devblueprint.roadmap_structure import rewrite_links
from test_roadmap import fixture_roadmap


def test_structure_migration_moves_planning_into_canonical_markdown(generated, invoke):
    config, old = fixture_roadmap(generated)
    overview = "docs/roadmap/m01.md"
    old["milestones"]["M01"].update(overview=overview, documents=[overview])
    atomic_write(config, yaml_text(old))
    atomic_write(generated / overview, "# Foundation\n")
    atomic_write(generated / "docs/notes.md", "# Notes\n\n[Foundation](roadmap/m01.md)\n")
    run = lambda *args: invoke("--project", generated, "roadmap", *args)
    plan = run("migrate-structure")
    assert plan["counts"] == {"milestones": 1, "features": 2}
    assert read_yaml(config) == old
    run("migrate-structure", "--apply")
    assert "features" not in read_yaml(config)
    assert (generated / "docs/roadmap/M001/F002/M001-F002.md").is_file()
    assert "[Foundation](roadmap/M001/M001.md)" in (generated / "docs/notes.md").read_text(encoding="utf-8")
    result = run("show", "M01-F02")
    assert result["id"] == "M001-F002"
    assert result["depends_on"] == ["M001-F001"]
    assert run("migrate-structure", "--apply")["changes"] == []
    assert run("validate")["coverage"]["features"] == 2
    git(generated, "init")
    commit(generated)
    head = git(generated, "rev-parse", "HEAD")
    assert Roadmap(Project.load(generated), at=head).features["M001-F002"]["state"] == "planned"


def test_invalid_structure_migration_restores_project_files(generated, invoke):
    config, old = fixture_roadmap(generated)
    old["features"]["M01-F02"]["depends_on"] = ["M01-F99"]
    before = yaml_text(old).encode("utf-8")
    atomic_write(config, before)
    result = invoke("--project", generated, "roadmap", "migrate-structure", "--apply", code=1)
    assert not result["ok"]
    assert config.read_bytes() == before
    assert not (generated / "docs/roadmap/M001/M001.md").exists()


def test_retirement_verifies_original_bytes_and_preserves_unrelated_files(generated, invoke):
    config, old = fixture_roadmap(generated)
    legacy = "openspec/changes/old/proposal.md"
    old["features"]["M01-F01"]["evidence"] = [legacy]
    old["versions"]["0.9.0"]["migrations"] = [legacy]
    atomic_write(config, yaml_text(old))
    source = generated / "openspec/changes/old/proposal.md"
    source.parent.mkdir(parents=True)
    body = b"# Historical proposal\r\n\r\n- Requirement.\r\n"
    source.write_bytes(body)
    foreign = generated / "docs/local-notes.md"
    foreign.write_bytes(b"Project notes.")
    guide = generated / "docs/legacy-guide.md"
    guide.write_bytes(b"# Guide\n\n[proposal]: ../openspec/changes/old/proposal.md\n")
    run = lambda *args: invoke("--project", generated, "roadmap", *args)
    plan = run("migration", "--retire-legacy")
    item, = plan["items"]
    dest = generated / item["destination"]
    assert source.is_file() and not dest.exists()
    run("migration", "--retire-legacy", "--apply")
    assert not source.exists()
    assert dest.read_bytes().endswith(body)
    assert foreign.read_bytes() == b"Project notes."
    assert f"[proposal]: {item['destination'].removeprefix('docs/')}" in guide.read_text(encoding="utf-8")
    roadmap = read_yaml(config)
    assert roadmap["features"]["M01-F01"]["evidence"] == [item["destination"]]
    assert roadmap["versions"]["0.9.0"]["migrations"] == [item["destination"]]
    assert run("migration", "--retire-legacy", "--apply")["items"] == []


def test_document_sync_keeps_archive_payload_opaque(generated, invoke):
    source = generated / "openspec/specs/custom/spec.md"
    payload = (b"# Spec\n\n<!-- blueprint:relations:start -->\n"
               b"Verbatim historical marker.\n<!-- blueprint:relations:end -->\n")
    atomic_write(source, payload)
    result = invoke("--project", generated, "roadmap", "migration", "--retire-legacy", "--apply")
    archive = generated / result["items"][0]["destination"]
    before = archive.read_bytes()
    assert before.endswith(payload)
    assert invoke("--project", generated, "doc", "sync")["ok"]
    assert archive.read_bytes().startswith(before)
    assert invoke("--project", generated, "validate", "--contracts-only")["ok"]


@pytest.mark.parametrize("kind", ["specification", "feature"])
def test_retirement_preserves_previously_imported_crlf_in_git(generated, invoke, kind):
    config, old = fixture_roadmap(generated)
    legacy = "openspec/changes/old/proposal.md"
    old["features"]["M01-F01"]["evidence"] = [legacy]
    atomic_write(config, yaml_text(old))
    payload = b"# Legacy specification\r\n\r\n[Local requirement](../other.md)"
    atomic_write(generated / legacy, payload)
    mapping = {legacy: {"type": kind, "owner": "M01-F01", "title": "Original"}}
    atomic_write(generated / "mapping.yml", yaml_text(mapping))
    run = lambda *args: invoke("--project", generated, "roadmap", "migration", *args)
    imported = run("--mapping", "mapping.yml", "--apply")
    destination = imported["items"][0]["destination"]
    if kind == "feature":
        migrated = invoke("--project", generated, "roadmap", "migrate-structure", "--apply")
        destination = migrated["path_map"][destination]
    before = (generated / destination).read_bytes()
    assert before.endswith(payload)
    assert run("--retire-legacy", "--apply")["items"][0]["destination"] == destination
    assert invoke("--project", generated, "roadmap", "validate")["ok"]
    commit(generated)
    saved = subprocess.check_output(["git", "show", f"HEAD:{destination}"], cwd=generated, timeout=30)
    assert saved == (generated / destination).read_bytes() and saved.endswith(payload)


def test_generated_projects_do_not_ship_retired_module(generated, invoke):
    listed = invoke("--project", generated, "module", "list")["modules"]
    assert "openspec" not in {module["module"] for module in listed}
    assert not (generated / ".blueprint/modules/openspec").exists()
    assert "openspec" not in read_yaml(generated / "blueprint.lock.yml")["modules"]


def test_update_retires_managed_files_and_preserves_child_documents(generated, invoke, monkeypatch):
    settings = generated / "project.yml"
    data = read_yaml(settings)
    data["modules"]["openspec"] = {"enabled": True, "installation": "shared"}
    atomic_write(settings, yaml_text(data))
    old_module = ".blueprint/modules/openspec/module.yml"
    atomic_write(generated / old_module, "id: openspec\n")
    base = generated / ".blueprint/base.json"
    index = read_json(base)
    index["files"][old_module] = {"sha256": text_hash((generated / old_module).read_bytes()), "owner": "managed"}
    atomic_write(base, json_text(index))
    original = generated / "openspec/specs/custom/spec.md"
    atomic_write(original, b"# Child requirement\r\n")
    atomic_write(generated / "code/app.py", "ANSWER = 42\n")
    commit(generated)
    before = original.read_bytes()
    run = lambda *args: invoke("--project", generated, "update", *args)
    plan = run("--plan")
    assert plan["ok"] and original.is_file()
    item, = plan["retired_documents"]
    assert not (generated / item["destination"]).exists()

    def fail_baseline(path, data):
        if path == generated / ".blueprint/base.json":
            raise OSError("Simulated interruption after retiring the legacy source")
        atomic_write(path, data)

    with monkeypatch.context() as failed:
        failed.setattr(distribution, "atomic_write", fail_baseline)
        assert not invoke("--project", generated, "update", code=1)["ok"]
    assert original.read_bytes() == before and not (generated / item["destination"]).exists()
    assert (generated / old_module).is_file()
    assert not git(generated, "status", "--porcelain")
    assert run()["ok"]
    assert not original.exists() and not (generated / old_module).exists()
    assert (generated / item["destination"]).read_bytes().endswith(before)
    assert (generated / "code/app.py").read_text() == "ANSWER = 42\n"
    assert "openspec" not in read_yaml(settings)["modules"]
    assert invoke("--project", generated, "validate", "--contracts-only")["ok"]


def test_update_preserves_independently_managed_openspec(generated, invoke):
    source = generated / "openspec/local-settings.yml"
    original = b"project_owned: true\n"
    atomic_write(source, original)
    commit(generated)
    result = invoke("--project", generated, "update")
    assert result["retired_documents"] == []
    assert source.read_bytes() == original
    assert not git(generated, "status", "--porcelain")


def test_release_candidate_keeps_legacy_identifiers_after_migration(generated, invoke):
    config, old = fixture_roadmap(generated)
    old["features"]["M01-F01"].update(state="validated", priority="essential", evidence=["README.md"])
    atomic_write(config, yaml_text(old))
    project = Project.load(generated)
    candidate = {"milestone": "M01", "features": ["M01-F01"]}
    before, _ = roadmap_release_check(project, None, Roadmap(project), [], "0.9.0", candidate)
    assert before["ok"]
    invoke("--project", generated, "roadmap", "migrate-structure", "--apply")
    after, _ = roadmap_release_check(project, None, Roadmap(project), [], "0.9.0", candidate)
    assert after["ok"] and after["features"] == ["M001-F001"]
    run = lambda *args: invoke("--project", generated, "roadmap", *args)
    planning = run("get", "M001-F001")["document"]["metadata"]["planning"]
    run("set", "M001-F001", json.dumps({"planning": planning | {"state": "implemented", "evidence": []}}), "--apply")
    blocked, _ = roadmap_release_check(project, None, Roadmap(project), [], "0.9.0", candidate)
    assert not blocked["ok"]
    missing = blocked["blocked_features"]["M001-F001"]
    assert missing["acceptance"] == ["implemented"]
    assert missing["evidence"] == ["evidence"]


def test_roadmap_set_validates_projected_planning_before_write(generated, invoke):
    fixture_roadmap(generated)
    run = lambda *args, **kwargs: invoke("--project", generated, "roadmap", *args, **kwargs)
    run("migrate-structure", "--apply")
    path = generated / "docs/roadmap/M001/F002/M001-F002.md"
    before = path.read_bytes()
    current = run("get", "M001-F002")["document"]["metadata"]["planning"]
    for planning in ({}, current | {"depends_on": ["M001-F999"]}):
        assert not run("set", "M001-F002", json.dumps({"planning": planning}), "--apply", code=1)["ok"]
        assert path.read_bytes() == before
    valid = current | {"objective": "Revised objective"}
    assert run("set", "M001-F002", json.dumps({"planning": valid}), "--apply")["ok"]
    assert run("show", "M001-F002")["objective"] == "Revised objective"
    assert run("validate")["ok"]


def test_moved_document_rewrites_links_without_editing_code_examples():
    body = (
        b"```md\r\n[example](../../notes.md)\r\n```\r\n"
        b"``[example](../../notes.md)``\r\n"
        b"\r\n    [example](../../notes.md)\r\n\r\n"
        b">\r\n>     [example](../../notes.md)\r\n"
        b"<pre>[example](../../notes.md)</pre>\r\n"
        b'<a href="../../notes.md">Notes</a>\r\n'
        b'<a href=../../notes.md>Notes</a>\r\n'
        b'<a href="../../Guide&#32;with&#32;spaces.md?q=1&amp;r=2">Guide</a>\r\n'
        b'<a\r\n  src="../../example.md" href="../../notes.md">Notes</a>\r\n'
        b'\\<a href="../../notes.md">Example</a>\r\n'
        b"\\\\[Notes](../../notes.md)\r\n"
        b"\\[example](../../notes.md) and text](../../notes.md)\r\n"
        b"[spec](<../../Guide with spaces.md#section> \"title\")\r\n"
        b"[notes](../../notes.md?plain=1#heading)\r\n"
        b"[code]: ../../notes.md\r\n"
    )
    updated = rewrite_links(
        body, "docs/roadmap/M01/F01/PROMPT.md", "docs/roadmap/M001/F001/prompts/prompt.md",
        {"docs/roadmap/notes.md": "docs/notes.md"},
    )
    assert updated == (
        b"```md\r\n[example](../../notes.md)\r\n```\r\n"
        b"``[example](../../notes.md)``\r\n"
        b"\r\n    [example](../../notes.md)\r\n\r\n"
        b">\r\n>     [example](../../notes.md)\r\n"
        b"<pre>[example](../../notes.md)</pre>\r\n"
        b'<a href="../../../../notes.md">Notes</a>\r\n'
        b'<a href=../../../../notes.md>Notes</a>\r\n'
        b'<a href="../../../Guide%20with%20spaces.md?q=1&amp;r=2">Guide</a>\r\n'
        b'<a\r\n  src="../../example.md" href="../../../../notes.md">Notes</a>\r\n'
        b'\\<a href="../../notes.md">Example</a>\r\n'
        b"\\\\[Notes](../../../../notes.md)\r\n"
        b"\\[example](../../notes.md) and text](../../notes.md)\r\n"
        b"[spec](<../../../Guide%20with%20spaces.md#section> \"title\")\r\n"
        b"[notes](../../../../notes.md?plain=1#heading)\r\n"
        b"[code]: ../../../../notes.md\r\n"
    )


def test_add_subtask_and_record_its_own_validation(generated, invoke, tmp_path):
    fixture_roadmap(generated)
    run = lambda *args: invoke("--project", generated, "roadmap", *args)
    run("migrate-structure", "--apply")
    subtask = run("add", "subtask", "--parent", "M001-F001", "--title", "Qualification",
                  "--objective", "Vérifier le contrat", "--criterion", "Cas nominal vérifié", "--apply")
    assert subtask["id"] == "M001-F001-ST001"
    report = run("create", "tests", "--owner", subtask["id"], "--title", "Essai", "--apply")
    assert report["path"].endswith("/subtasks/ST001/tests/M001-F001-T001-ST001-essai.md")
    other = run("create", "tests", "--owner", "M001-F001", "--title", "Nouvel essai", "--apply")
    assert other["path"].endswith("/tests/M001-F001-T002-nouvel-essai.md")
    request = tmp_path / "subtask.md"
    request.write_text("Vérifier le cas nominal.", encoding="utf-8")
    original = run("record-prompt", "--scope", subtask["id"], "--input", request,
                   "--title", "Qualification", "--apply")
    assert original["references"] == []
    assert original["original"]["path"].endswith("/subtasks/ST001/prompts/M001-F001-P001-ST001-qualification.md")
    assert run("validate")["coverage"]["subtasks"] == 1
