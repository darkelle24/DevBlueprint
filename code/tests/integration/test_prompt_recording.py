"""Prompt intake keeps original bytes and uses stable documentary relations."""

from test_roadmap import fixture_roadmap


def test_multi_feature_prompt_is_recorded_once(generated, invoke, tmp_path):
    fixture_roadmap(generated)
    source = tmp_path / "request.md"
    original = "# Demande\r\n\r\nContraintes communes : été.\r\n".encode()
    source.write_bytes(original)

    def run(*args, **kw):
        return invoke("--project", generated, "roadmap", *args, **kw)

    args = ("record-prompt", "--input", source, "--title", "Demande globale",
            "--scope", "M01-F01", "--scope", "M01-F02", "--apply")
    result = run(*args)
    canonical = result["original"]
    assert canonical["path"] == "docs/roadmap/M001/prompts/M001-P001-demande-globale.md"
    assert (generated / canonical["path"]).read_bytes().split(b"\n---\n\n", 1)[1] == original
    assert len(result["references"]) == 2
    for number, item in enumerate(result["references"], 1):
        assert item["path"] == f"docs/roadmap/M001/F{number:03}/prompts/M001-F{number:03}-P001-reference.md"
        assert item["metadata"]["relations"] == [{"type": "relates_to", "target": canonical["metadata"]["id"]}]
        text = (generated / item["path"]).read_bytes()
        assert original not in text
        assert b"../../prompts/M001-P001-demande-globale.md" in text
    assert run(*args)["original"] == canonical
    (generated / result["references"][0]["path"]).unlink()
    assert any(issue["code"] == "incomplete-prompt-record" for issue in run("validate", code=1)["issues"])
    assert run(*args)["references"][0]["metadata"]["id"] == result["references"][0]["metadata"]["id"]
    assert run("validate")["ok"]


def test_single_feature_prompt_never_creates_references_or_synthesis(generated, invoke, tmp_path):
    fixture_roadmap(generated)
    source = tmp_path / "request.md"
    original = b"# Demande\n\n" + b"- A separate paragraph.\n\n" * 1000
    source.write_bytes(original)
    args = ("--project", generated, "roadmap", "record-prompt", "--input", source,
            "--scope", "M01-F01", "--title", "Un essai : spécial ?", "--apply")
    result = invoke(*args)
    assert result["references"] == []
    scope = generated / "docs/roadmap/M001/F001"
    path, = (scope / "prompts").iterdir()
    assert path.name == "M001-F001-P001-un-essai-special.md"
    assert path.read_bytes().split(b"\n---\n\n", 1)[1] == original
    assert not (scope / "prompt.md").exists()
    assert not (scope / "subtasks").exists()


def test_resume_detects_an_outdated_explicit_synthesis(generated, invoke, tmp_path):
    from devblueprint.core import yaml_text

    fixture_roadmap(generated)
    run = lambda *args: invoke("--project", generated, "roadmap", *args)
    run("migrate-structure", "--apply")
    source = tmp_path / "request.md"
    source.write_text("First instruction.", encoding="utf-8")
    params = ("record-prompt", "--input", source, "--scope", "M001-F001", "--title", "Requirement", "--apply")
    original = run(*params)["original"]["metadata"]
    path = generated / "docs/roadmap/M001/F001/prompt.md"
    synthesis = {"schema_version": 1, "id": "M001-F001:SUMMARY", "type": "prompt_synthesis",
                 "title": "Explicit synthesis", "summary": "The first instruction", "status": "draft",
                 "owner": "M001-F001", "created_on": original["created_on"], "tags": [],
                 "relations": [{"type": "relates_to", "target": original["id"]}],
                 "sources": {original["id"]: original["source_sha256"]}, "agent": "reviewer",
                 "skill_version": "1.0.0", "contradictions": []}
    path.write_text(f"---\n{yaml_text(synthesis)}---\n\n# Explicit synthesis\n", encoding="utf-8")
    command = ("context", "M001-F001", "--purpose", "resume")
    assert run(*command)["synthesis"]["status"] == "current"
    source.write_text("A new correction.", encoding="utf-8")
    corrected = run(*params)["original"]["metadata"]["id"]
    result = run(*command)["synthesis"]
    assert result["status"] == "stale" and result["added"] == [corrected]
    assert "A new correction." not in path.read_text(encoding="utf-8")
