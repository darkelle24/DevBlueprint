import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from copier._main import Worker

from devblueprint.core import atomic_write, git, read_yaml, yaml_text
from devblueprint import modules


def change_yaml(path, operation):
    data = read_yaml(path)
    operation(data)
    atomic_write(path, yaml_text(data))


def test_child_distribution_and_read_only_validation(generated, invoke):
    assert (generated / ".git").exists()
    assert (generated / ".vscode/tasks.json").is_file()
    for name in ("settings", "extensions", "tasks"):
        json.loads((generated / ".vscode" / f"{name}.json").read_text(encoding="utf-8"))
    assert (generated / ".blueprint/modules/markdownlint/package-lock.json").is_file()
    assert not any((generated / name).exists() for name in ("development", "tests", "pyproject.toml", ".local"))
    assert invoke("--project", generated, "validate", "--contracts-only")["ok"]
    report = invoke("--project", generated, "validate", code=1)
    assert {"run-lychee", "run-markdownlint", "run-openspec"} <= set(report["checks"])
    assert not invoke("--project", generated, "docker", "plan", "--target", "production")["modules"]
    assert len(invoke("--project", generated, "setup", "--plan")["modules"]) == 3
    assert not (generated / ".local/tools").exists()
    assert not modules.registry_path().exists()
    catalog = invoke("--project", generated, "module", "list")["modules"]
    assert {item["module"] for item in catalog if item["required"]} == {"lychee", "markdownlint", "openspec"}
    assert all(not item["enabled"] and not item["installed"] for item in catalog if item["planned"])


@pytest.mark.skipif(sys.platform != "win32", reason="Windows Copier staging optimization")
def test_windows_init_does_not_sync_the_staging_git_index(tmp_path, invoke, monkeypatch):
    def unexpected_sync(*args):
        pytest.fail("Copier should not synchronize a Git index for temporary output")

    monkeypatch.setattr(Worker, "_sync_git_index_executable_bit", unexpected_sync)
    git(tmp_path, "init", "--quiet")
    git(tmp_path, "config", "core.fileMode", "false")
    atomic_write(tmp_path / "existing.txt", "parent project\n")
    git(tmp_path, "add", "existing.txt")
    parent_index = git(tmp_path, "ls-files", "--stage")

    child = tmp_path / "Child"
    invoke("init", child)

    assert (child / "README.md").is_file()
    assert Path(git(child, "rev-parse", "--show-toplevel")) == child
    assert git(tmp_path, "ls-files", "--stage") == parent_index


def test_activation_planning_and_lock_tampering(generated, invoke):
    run = lambda *args, **kw: invoke("--project", generated, *args, **kw)
    assert run("module", "enable", "markdownlint", "--plan")["enabled"]
    assert run("module", "status", "markdownlint")["modules"][0]["mode"] == "shared"
    run("module", "enable", "markdownlint", "--mode", "project")
    lock = run("lock", "check")["lock"]
    assert lock["modules"]["markdownlint"]["tool_version"] == "0.24.2"
    assert run("docker", "plan")["modules"][0]["module"] == "markdownlint"
    assert run("docker", "plan", "--target", "production")["modules"] == []
    contributions = {item["id"]: item for item in run("vscode", "plan")["modules"]}
    assert "Markdownlint" in contributions["markdownlint"]["tasks"][0]["label"]
    workspace = generated / run("vscode", "export")["file"]
    assert "DavidAnson.vscode-markdownlint" in json.loads(workspace.read_text())["extensions"]["recommendations"]
    agent_modules = {item["module"]: item for item in run("agent", "instructions", "--agent", "codex")["modules"]}
    assert agent_modules["markdownlint"]["instructions"]
    assert "markdownlint" in run("docker", "prompt")["prompt"]
    change_yaml(generated / "blueprint.lock.yml",
                lambda data: data["modules"]["markdownlint"].update(tool_version="1.0.0"))
    assert "Lockfile differs" in run("module", "install", "markdownlint", code=1)["error"]
    assert run("lock", "refresh", "--plan")["changed_modules"] == ["markdownlint"]
    run("lock", "refresh")
    assert "cannot be disabled" in run("module", "disable", "markdownlint", code=1)["error"]
    assert "planned" in run("module", "enable", "obsidian", code=1)["error"]


def test_mutations_refuse_unknown_contract_versions(generated, invoke):
    change_yaml(generated / "project.yml", lambda data: data.update(schema_version=2))
    result = invoke("--project", generated, "validate", code=1)
    assert result["issues"][0]["code"] == "invalid-project"
    invoke("--project", generated, "module", "enable", "markdownlint", code=1)
    assert not (generated / ".local").exists()


def test_configuration_precedence(generated, invoke, tmp_path):
    run = lambda *args, **kw: invoke("--project", generated, *args, **kw)
    run("module", "enable", "markdownlint")
    atomic_write(tmp_path / "user-data/config/modules/markdownlint.yml",
                 "schema_version: 1\nvalues: {rules: {MD013: true, MD040: false}}\n")
    atomic_write(generated / "config/modules/markdownlint.yml",
                 "schema_version: 1\nvalues: {rules: {MD013: false}}\n")
    atomic_write(generated / ".local/config/modules/markdownlint.yml",
                 "schema_version: 1\nvalues: {rules: {MD013: true, MD012: false}}\n")
    effective = run("module", "config", "markdownlint", "--set", "rules.MD013=false")
    assert effective["origins"] == {
        "rules.default": "module_default", "rules.MD013": "cli", "globs": "module_default",
        "rules.MD040": "user", "rules.MD012": "local",
    }
    assert effective["values"]["rules"]["MD013"] is False
    assert not (generated / ".local/generated/markdownlint.yml").exists()
    run("module", "configure", "markdownlint")
    assert run("module", "status", "markdownlint")["modules"][0]["configured"]
    atomic_write(generated / ".local/config/modules/markdownlint.yml",
                 "schema_version: 1\nvalues: {rules: {secret: do-not-print}}\n")
    assert "do-not-print" not in str(run("validate", code=1))


def test_unknown_modules_and_protected_ownership(generated, invoke):
    change_yaml(generated / "project.yml", lambda data: data["modules"].update(
        missing={"enabled": False, "installation": "shared"}))
    assert any(item["code"] == "lockfile" for item in invoke("--project", generated, "validate", code=1)["issues"])
    change_yaml(generated / ".blueprint/manifest.yml",
                lambda data: data["rules"].append({"pattern": "code/personal.txt", "owner": "managed"}))
    assert any(item["code"] == "ownership" for item in invoke("--project", generated, "validate", code=1)["issues"])


def test_document_templates_relations_and_duplicate_ids(generated, invoke):
    run = lambda *args, **kw: invoke("--project", generated, *args, **kw)
    ids = []
    for kind in ("discussion", "decision", "design", "architecture", "guide", "reference", "review"):
        proposal = run("doc", "new", kind, "Exemple", "--summary", "Un résumé")
        ids.append(proposal["id"])
    assert len(set(ids)) == 7
    assert run("doc", "validate")["ok"]
    file = next((generated / "docs/design").glob("*.md"))
    updated = file.read_text(encoding="utf-8").replace("relations: []",
        "relations:\n- {type: relates_to, target: ARC-999}\n- {type: relates_to, target: REF-001, project: another}\n")
    atomic_write(file, updated)
    atomic_write(file.with_name("duplicate.md"), updated)
    result = run("doc", "validate", code=1)
    assert {item["code"] for item in result["issues"]} == {"duplicate-id", "external-relation", "missing-relation"}
    assert result["schema_version"] == 1


def test_events_and_agent_selection(generated, invoke):
    run = lambda *args, **kw: invoke("--project", generated, *args, **kw)
    change_yaml(generated / "project.yml",
                lambda data: data["validation"]["events"].update({"tests.completed": "required"}))
    assert run("event", "simulate", "tests.completed")["events"][0]["mode"] == "required"
    run("docker", "prompt", "--agent", "hermes", code=1)
    change_yaml(generated / "project.yml", lambda data: data["agents"].update(hermes={"enabled": True}))
    assert "# Demande pour Hermes" in run("docker", "prompt", "--agent", "hermes")["prompt"]


def test_cli_stdout_is_utf8_in_a_legacy_console(generated):
    result = subprocess.run(
        [sys.executable, "-m", "devblueprint", "--project", str(generated), "docker", "prompt"],
        env={**os.environ, "PYTHONIOENCODING": "cp1252"},
        capture_output=True, check=True, timeout=60,
    )
    assert "Langages déclarés" in result.stdout.decode("utf-8")


def test_distribution_policy_is_opt_in_for_publication(generated):
    pure = read_yaml(generated / "project.yml")
    assert pure["publication"]["enabled"] is False
    workflow = (generated / ".github/workflows/publish-images.yml").read_text(encoding="utf-8")
    assert "vars.DEVBLUEPRINT_PUBLISH_IMAGES" in workflow
    assert "packages: write" in workflow
    assert "\"v*\"" in workflow
