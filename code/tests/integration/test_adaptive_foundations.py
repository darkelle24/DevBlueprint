import os
from pathlib import Path

import pytest

from devblueprint import external_tools, modules
from devblueprint.core import Project, atomic_write, read_json, read_yaml, yaml_text


def configure(path, edit):
    data = read_yaml(path)
    edit(data)
    atomic_write(path, yaml_text(data))


def test_resolve_generalist_guided_and_constrained_plans(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    document = run("doc", "new", "architecture", "Instruction privée", "--summary", "NEVER_EXPORT_ME")
    generalist = run("workflow", "plan", "feature", "--step", "verify")
    assert generalist["mode"] == "autonomous" and generalist["profile"] is None
    assert [item["id"] for item in generalist["preload"]] == ["blueprint-feature"]
    assert [step["id"] for step in generalist["steps"]] == ["verify"]
    guided = run("agent", "context", "documentalist", "--document", document["id"])
    assert guided["mode"] == "guided"
    assert guided["documents"][0]["id"] == document["id"]
    assert "NEVER_EXPORT_ME" not in str(guided)
    constrained = run("agent", "context", "classifier", "--document", document["id"])
    assert constrained["mode"] == "constrained" and constrained["document_limit"] == 1
    assert constrained["limits"]["stop_on_error"]
    assert not constrained["restrictions_enforced_by_runtime"]
    assert "requires a profile" in run("agent", "plan", "--mode", "constrained", code=1)["error"]
    assert "requires mode" in run("agent", "plan", "classifier", "--mode", "guided", code=1)["error"]
    assert run("agent", "plan", "--runtime", "hermes", code=1)["error"].startswith("Runtime")
    assert not modules.registry_path().exists()


def test_catalog_validates_dependencies_and_missing_references(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    catalog_path = generated / ".blueprint/agents/catalog.yml"
    configure(catalog_path, lambda data: data["skills"]["blueprint-context"]["depends_on"].append("blueprint-git"))
    configure(catalog_path, lambda data: data["skills"]["blueprint-git"]["depends_on"].append("blueprint-context"))
    assert "Cyclic" in run("skill", "doctor", code=1)["error"]
    configure(catalog_path, lambda data: data["skills"]["blueprint-git"]["depends_on"].clear())
    configure(catalog_path, lambda data: data["skills"]["blueprint-git"]["references"].append("missing.md"))
    assert "missing.md" in run("workflow", "validate", code=1)["error"]


def test_model_description_is_declarative_and_unverified_is_guided(generated, invoke):
    atomic_write(generated / "config/agents.yml", """schema_version: 1
models:
  local-fixture:
    runtime: codex
    provider: local
    identifier: fixture
    capabilities: {tool_calling: declared}
    context: {effective_input_tokens: 12000, reserved_output_tokens: 3000}
    mode: autonomous
    evaluation: {status: unverified}
""")
    args = ("--project", generated, "agent", "plan", "--model", "local-fixture")
    assert invoke(*args)["mode"] == "guided"
    assert "requires verified" in invoke(*args, "--mode", "autonomous", code=1)["error"]


def test_required_module_target_validation(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    project = Project.load(generated, exact=True)
    catalog = modules.discover(project)
    catalog["test-default"] = {**catalog["markdownlint"], "id": "test-default",
                               "activation": {"policy": "default_enabled", "installation": "shared"}}
    assert "test-default" in modules.selected(project, catalog)
    project.data["modules"]["test-default"] = {"enabled": False, "installation": "shared"}
    assert "test-default" not in modules.selected(project, catalog)

    config = generated / "project.yml"
    configure(config, lambda data: data.update(targets=[
        {"environment": "native", "platform": "windows", "architecture": "arm64", "usage": "ci"},
    ]))
    assert "lychee is incompatible" in run("lock", "check", code=1)["error"]
    configure(config, lambda data: data.update(targets=[
        {"environment": "docker", "platform": "docker", "usage": "production"},
    ]))
    assert run("lock", "refresh")["lock"]["modules"] == {}
    assert run("validate")["ok"]
    assert run("setup")["modules"] == []


@pytest.mark.network
def test_locked_validators_official_skills_and_existing_project(generated, invoke):
    if os.environ.get("DEVBLUEPRINT_TEST_NETWORK") != "1":
        pytest.skip("Set DEVBLUEPRINT_TEST_NETWORK=1 to download the locked tools")

    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    configure(generated / "project.yml", lambda data: data["agents"].update(hermes={"enabled": True}))
    run("setup")
    assert (generated / ".agents/skills/openspec-propose/SKILL.md").is_file()
    assert (generated / ".hermes/skills/openspec-propose/SKILL.md").is_file()
    assert ".hermes/skills/openspec-propose/SKILL.md" in run("agent", "instructions", "--agent", "hermes")["skills"]
    assert not (generated / ".agents/skills/graphify").exists()
    assert Path(run("module", "path", "openspec")["path"]).is_dir()
    assert run("validate")["ok"]
    run("doc", "new", "architecture", "Public contracts", "--summary", "Exercise Markdown headings and metadata.")
    run("doc", "sync")
    assert run("validate")["ok"]

    project = Project.load(generated, exact=True)
    context = modules.context(project, modules.discover(project), "openspec")
    command = external_tools.available_command(context)
    outcome = external_tools.execute([*command, "new", "change", "sample-change"], generated,
                                     environment=os.environ | external_tools.OPENSPEC_ENV)
    assert outcome.returncode == 0
    tasks = generated / "openspec/changes/sample-change/tasks.md"
    atomic_write(tasks, "## 1. Verification\n\n- [x] 1.1 Preserve this task.\n")
    before = tasks.read_bytes()
    user_skill = generated / ".agents/skills/team-custom/SKILL.md"
    atomic_write(user_skill, "---\nname: team-custom\ndescription: Team procedure.\n---\n\n# Team procedure\n")
    run("setup")
    assert tasks.read_bytes() == before and user_skill.is_file()
    assert run("skill", "show", "team-custom")["owner"] == "project"
    assert read_json(generated / ".local/generated/openspec-files.json")

    atomic_write(generated / "docs/broken.md", "# Broken link\n\n[Missing](does-not-exist.md)\n")
    links = run("module", "run", "lychee", code=1)
    assert links["errors"] == 1 and links["sources"]
