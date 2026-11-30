import json
import shutil
from pathlib import Path

import pytest

from devblueprint import doc_network
from devblueprint.cli import main
from devblueprint.core import Error, Project, atomic_write, check, git, yaml_text

from conftest import commit


def write_document(root, name, document_id, kind, *, title=None, tags=(), relations=(), body=None):
    path = root / "docs" / name
    metadata = {
        "schema_version": 1, "id": document_id, "type": kind, "title": title or document_id,
        "summary": "Résumé de référence.", "status": "draft" if kind == "review" else "implemented",
        "tags": list(tags), "relations": list(relations),
    }
    atomic_write(path, f"---\n{yaml_text(metadata)}---\n\n# {title or document_id}\n\n{body or 'Texte manuel.'}\n")
    return path


def files(root, *directories):
    return {path.relative_to(root).as_posix(): path.read_bytes()
            for name in directories for path in (root / name).rglob("*") if path.is_file()}


def codes(result):
    return {item["code"] for item in result["issues"]}


def test_copier_network_navigation_and_incremental_sync(tmp_path, generated, invoke, monkeypatch, capsys):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.chdir(tmp_path)
    guide = write_document(generated, "guides/Guide [A].md", "GUIDE-001", "guide", tags=("git", "release"),
                           relations=[{"type": "relates_to", "target": "DEC-001"},
                                      {"type": "depends_on", "target": "ARC-001"},
                                      {"type": "implements", "target": "DES-001"}],
                           body="Texte privé du corps.\n\n~~~markdown\n<!-- blueprint:tags:end -->\n~~~\n\n"
                                "<pre>\n<!-- blueprint:relations:end -->\n</pre>")
    decision = write_document(generated, "decisions/git.md", "DEC-001", "decision", tags=("git",),
                              relations=[{"type": "relates_to", "target": "GUIDE-001"}])
    write_document(generated, "architecture/general.md", "ARC-001", "architecture")
    write_document(generated, "design/new.md", "DES-001", "design", tags=("release",))
    write_document(generated, "reviews/test.md", "REV-001", "review",
                   relations=[{"type": "validates", "target": "DES-001"}])
    original = guide.read_bytes()
    arguments = ("--project", generated)
    before = files(generated, "docs", "artifacts", ".local")
    plan = invoke(*arguments, "doc", "sync", "--dry-run")
    assert plan["ok"] and plan["files"] and plan["files_written"] == 0
    assert "tag-page-missing" in codes(invoke(*arguments, "doc", "sync", "--check", code=1))
    assert files(generated, "docs", "artifacts", ".local") == before
    assert invoke(*arguments, "doc", "sync")["tags_created"] == 2
    assert guide.read_bytes().startswith(original)
    assert invoke(*arguments, "doc", "sync")["files_written"] == 0
    assert invoke(*arguments, "doc", "sync", "--changed")["files_written"] == 0
    assert invoke(*arguments, "doc", "validate")["ok"]
    assert invoke(*arguments, "doc", "index", "--check")["ok"]
    assert invoke(*arguments, "tag", "list")["total"] == 2
    assert len(invoke(*arguments, "tag", "show", "git")["documents"]) == 2
    assert main(["--project", str(generated), "tag", "show", "git", "--limit", "1"]) == 0
    listing = capsys.readouterr().out
    assert listing.startswith("Git\n") and "More results available" in listing
    assert "Texte privé" not in listing
    assert main(["--project", str(generated), "doc", "show", "GUIDE-001"]) == 0
    assert "Texte privé" in capsys.readouterr().out
    assert invoke(*arguments, "doc", "relations", "GUIDE-001")["totals"] == {"incoming": 1, "outgoing": 3}
    assert invoke(*arguments, "doc", "backlinks", "DEC-001")["incoming"] == [
        {"source": "GUIDE-001", "type": "relates_to"},
    ]
    assert invoke(*arguments, "doc", "find", "DEC-001")["document"]["path"].endswith("decisions/git.md")
    context = invoke(*arguments, "doc", "context", "GUIDE-001", "--depth", 2, "--limit", 2)
    assert context["truncated"] and len(context["documents"]) == 2
    assert "Texte privé" not in json.dumps(context)
    graph = invoke(*arguments, "doc", "graph", "GUIDE-001", "--depth", 2,
                   "--direction", "outgoing", "--relation", "relates_to")
    assert [item["id"] for item in graph["documents"]] == ["GUIDE-001", "DEC-001"]
    assert invoke(*arguments, "doc", "search", "privé")["documents"] == []
    assert len(invoke(*arguments, "doc", "search", "privé", "--content")["documents"]) == 1
    assert len(invoke(*arguments, "doc", "search", "--tag", "git", "--type", "guide",
                      "--status", "implemented", "--relation", "relates_to", "--target", "DEC-001")["documents"]) == 1

    tag = generated / "docs/tags/git.md"
    atomic_write(tag, tag.read_bytes().replace(b"## Description\n", b"## Description\n\nDescription locale.\n"))
    archived = generated / "docs/archive/nested/Git #2026.md"
    archived.parent.mkdir(parents=True)
    decision.rename(archived)
    atomic_write(archived, archived.read_bytes().replace(b"title: DEC-001", b"title: Git moved"))
    atomic_write(guide, guide.read_bytes().replace(b"- release\n", b""))
    (generated / "docs/design/new.md").unlink()
    atomic_write(guide, guide.read_bytes().replace(b"- type: implements\n  target: DES-001\n", b""))
    review = generated / "docs/reviews/test.md"
    atomic_write(review, review.read_bytes().replace(b"relations:\n- type: validates\n  target: DES-001\n", b"relations: []\n"))
    full = tmp_path / "Full"
    shutil.copytree(generated, full, ignore=shutil.ignore_patterns(".git"))
    changed = invoke(*arguments, "doc", "sync", "--changed")
    assert changed["mode"] == "incremental"
    invoke("--project", full, "doc", "sync")
    assert files(generated, "docs", "artifacts", ".local") == files(full, "docs", "artifacts", ".local")
    assert b"Git%20%232026.md" in guide.read_bytes()
    assert b"Description locale." in tag.read_bytes()
    assert invoke(*arguments, "tag", "unused")["tags"][0]["name"] == "release"
    assert not invoke(*arguments, "doc", "search", "Git moved")["documents"]
    assert len(invoke(*arguments, "doc", "search", "Git moved", "--include-archived")["documents"]) == 1

    artifact = generated / "artifacts/documentation/index.json"
    index = json.loads(artifact.read_bytes())
    check("documentation-index", index)
    index["documents"]["GUIDE-001"]["title"] = "stale"
    atomic_write(artifact, json.dumps(index))
    assert "documentation-index-stale" in codes(invoke(*arguments, "doc", "validate", code=1))
    invoke(*arguments, "doc", "index")
    assert invoke(*arguments, "doc", "validate")["ok"]
    unused = generated / "docs/tags/version-control.md"
    invoke(*arguments, "tag", "create", "version-control", "--dry-run")
    assert not unused.exists()
    invoke(*arguments, "tag", "create", "version-control")
    assert unused.is_file()
    assert invoke(*arguments, "tag", "create", "version-control")["files"] == []
    assert invoke(*arguments, "tag", "sync")["ok"]
    assert invoke(*arguments, "tag", "validate")["ok"]
    atomic_write(artifact, "manual file")
    assert "documentation-artifact-unmanaged" in codes(invoke(*arguments, "doc", "sync", code=1))
    assert artifact.read_text() == "manual file"


@pytest.mark.parametrize("alter", [
    lambda source: source.replace("schema_version: 1", "schema_version: 9"),
    lambda source: source.replace("schema_version: 1", "schema_version: ["),
    lambda source: source.replace("schema_version: 1", "schema_version: 1\nschema_version: 1"),
    lambda source: source.replace("schema_version: 1", "schema_version: 1\nunknown: value"),
    lambda source: source.replace("tags: []", "tags: ['../outside']"),
    lambda source: source.replace("tags: []", "tags: [git, git]"),
    lambda source: source.replace("tags: []", "tags: [Git]"),
    lambda source: source.replace("tags: []", "tags: [con]"),
])
def test_invalid_metadata_is_reported_without_writes(generated, invoke, alter):
    path = write_document(generated, "guides/guide.md", "GUIDE-001", "guide")
    atomic_write(path, alter(path.read_text(encoding="utf-8")))
    before = files(generated, "docs", "artifacts", ".local")
    report = invoke("--project", generated, "doc", "sync", "--dry-run", code=1)
    assert "document-invalid" in codes(report)
    assert files(generated, "docs", "artifacts", ".local") == before


def test_relation_resolution_and_duplicate_ids(generated, invoke):
    args = ("--project", generated)
    decision = write_document(generated, "decisions/git.md", "DEC-001", "decision")
    write_document(generated, "guides/guide.md", "GUIDE-001", "guide",
                   relations=[{"type": "relates_to", "target": "DEC-001"},
                              {"type": "relates_to", "project": "external", "target": "ARC-001"}])
    report = invoke(*args, "doc", "sync")
    assert "external-relation" in codes(report)
    atomic_write(generated / "project.yml", (generated / "project.yml").read_bytes()
                 + b"\ndocumentation:\n  markdown_backlinks: true\n  strict_external: true\n")
    assert "external-relation" in codes(invoke(*args, "doc", "sync", code=1))
    project = generated / "project.yml"
    atomic_write(project, project.read_bytes()
                 + b"  external_projects:\n    external:\n      ARC-001: https://example.org/doc(a).md\n")
    assert invoke(*args, "doc", "sync", "--changed")["ok"]
    assert b"blueprint:backlinks:start" in decision.read_bytes()
    edges = invoke(*args, "doc", "relations", "GUIDE-001")["outgoing"]
    assert edges[1]["resolved"] and edges[1]["url"] == "https://example.org/doc(a).md"
    duplicate = decision.with_name("duplicate.md")
    shutil.copyfile(decision, duplicate)
    assert {"duplicate-id", "ambiguous-relation"} <= codes(invoke(*args, "doc", "validate", code=1))
    duplicate.unlink()
    decision.unlink()
    assert "missing-relation" in codes(invoke(*args, "doc", "sync", code=1))


@pytest.mark.parametrize("injection", [
    "\n<!-- blueprint:tags:start -->\n",
    "\n<!-- blueprint:tags:end -->\n",
    "\n<!-- blueprint:tags:end-->\n",
    "\n<!-- blueprint:tags:start -->\nManual\n<!-- blueprint:tags:end -->\n",
    "\n<!-- blueprint:tags:start -->\n<!-- blueprint:tags:start -->\n<!-- blueprint:tags:end -->\n",
])
def test_markers_protect_manual_text(generated, invoke, injection):
    path = write_document(generated, "guides/guide.md", "GUIDE-001", "guide", tags=("git",), body=injection)
    before = path.read_bytes()
    result = invoke("--project", generated, "doc", "sync", code=1)
    assert "generated-markdown-invalid" in codes(result)
    assert path.read_bytes() == before
    assert not (generated / "docs/tags/git.md").exists()


def test_generated_markdown_tampering_is_detected_in_incremental_mode(generated, invoke):
    path = write_document(generated, "guides/guide.md", "GUIDE-001", "guide", tags=("git",))
    invoke("--project", generated, "doc", "sync")
    atomic_write(path, path.read_bytes().replace(b"## Tags\n", b"## Tags\n\nManual addition.\n"))
    result = invoke("--project", generated, "doc", "sync", "--changed", code=1)
    assert "generated-markdown-invalid" in codes(result)
    assert b"Manual addition." in path.read_bytes()


def test_metadata_changes_during_planning_are_rejected_and_crlf_is_preserved(generated, invoke):
    path = write_document(generated, "guides/crlf.md", "GUIDE-001", "guide", tags=("git",))
    original = path.read_bytes().replace(b"\n", b"\r\n")
    atomic_write(path, original)
    network = doc_network.Network(Project.load(generated))
    edited = original.replace(b"title: GUIDE-001", b"title: Updated")
    atomic_write(path, edited)
    report = doc_network.maintain(network, "sync")
    assert not report["ok"]
    assert path.read_bytes() == edited
    assert not (generated / "docs/tags/git.md").exists()
    invoke("--project", generated, "doc", "sync")
    result = path.read_bytes()
    assert result.startswith(edited)
    assert b"\n" not in result.replace(b"\r\n", b"")


def test_scoped_discovery_rejects_case_conflicts_and_links(tmp_path, generated, invoke):
    tags = generated / "docs/Tags"
    tags.mkdir()
    args = ("--project", generated)
    assert "document-path" in codes(invoke(*args, "doc", "validate", code=1))
    tags.rmdir()
    outside = tmp_path / "outside.md"
    outside.write_text("Unchanged", encoding="utf-8")
    link = generated / "docs/shortcut.md"
    try:
        link.symlink_to(outside)
    except OSError:
        pytest.skip("The current Windows environment disallows symbolic links")
    assert "document-path" in codes(invoke(*args, "doc", "sync", code=1))
    assert outside.read_text() == "Unchanged"


def test_apply_rolls_back_after_a_conflicting_write(generated):
    project = Project.load(generated)
    initial = generated / "docs/README.md"
    before = initial.read_bytes()
    concurrent = generated / "docs/occupied.md"
    concurrent.write_bytes(b"Concurrent data")
    changes = [doc_network.Change("docs/README.md", before, b"First update"),
               doc_network.Change("docs/occupied.md", None, b"Second update")]
    with pytest.raises(Error, match="Applied files were restored"):
        doc_network.apply(project, changes)
    assert initial.read_bytes() == before
    assert concurrent.read_bytes() == b"Concurrent data"


def test_copier_update_preserves_documents_tags_and_vscode_tasks(tmp_path, invoke):
    source = tmp_path / "Source"
    source.mkdir()
    checkout = Path(__file__).resolve().parents[3]
    for name in ("copier.yml", "distribution.yml"):
        shutil.copyfile(checkout / name, source / name)
    shutil.copytree(checkout / "code/template", source / "code/template", ignore=shutil.ignore_patterns("__pycache__"))
    git(source, "init", "--quiet")
    commit(source)
    child = tmp_path / "Child"
    invoke("init", child, "--template", source, "--ref", "HEAD")
    args = ("--project", child)
    skill = ".agents/skills/blueprint-documentation/SKILL.md"
    assert (child / skill).read_bytes() == (source / "code/template" / skill).read_bytes()
    assert (child / ".blueprint/instructions/execution.md").is_file()
    assert not (child / "docs/tags").exists()
    assert skill in invoke(*args, "agent", "instructions", "--agent", "codex")["skills"]
    assert "Agent is not enabled" in invoke(*args, "agent", "instructions", "--agent", "hermes", code=1)["error"]
    project = child / "project.yml"
    atomic_write(project, project.read_text(encoding="utf-8").replace("hermes: {enabled: false}", "hermes: {enabled: true}"))
    assert skill in invoke(*args, "agent", "instructions", "--agent", "hermes")["skills"]
    write_document(child, "guides/using.md", "GUIDE-001", "guide", tags=("git",))
    invoke(*args, "doc", "sync")
    tag = child / "docs/tags/git.md"
    atomic_write(tag, tag.read_bytes().replace(b"## Description\n", b"## Description\n\nDescription locale.\n"))
    tasks = child / ".vscode/tasks.json"
    atomic_write(tasks, '{\n// Personalization\n"version":"2.0.0","tasks":[{"label":"Team custom"}]\n}\n')
    invoke(*args, "vscode", "documentation")
    assert b"Check Documentation Synchronization" in tasks.read_bytes()
    assert b"// Personalization" in tasks.read_bytes() and b"Team custom" in tasks.read_bytes()
    before = files(child, "docs", ".vscode")
    commit(child)
    instructions = source / "code/template/.blueprint/instructions/execution.md"
    atomic_write(instructions, instructions.read_bytes() + b"\nTemporary candidate revision.\n")
    commit(source)
    invoke(*args, "update", "--template", source, "--ref", "HEAD")
    assert files(child, "docs", ".vscode") == before
    assert invoke(*args, "validate", "--contracts-only")["ok"]
