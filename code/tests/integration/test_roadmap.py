"""Roadmap contracts through the CLI, Copier and the pinned OpenSpec tool."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from conftest import commit
from test_git_standard import audit_fixture
from devblueprint.core import atomic_write, git, read_yaml, yaml_text


ROOT = Path(__file__).resolve().parents[3]
LEGACY_TEMPLATE = "c2114c0bafb5c84ade2198b055a4d4c6d97a4aaf"
COMPATIBILITY = "Preserve the documented interface."


def fixture_roadmap(project):
    release = {"milestone": "M01", "objective": "Useful scope", "audit": "global",
               "criteria": ["Acceptance recorded"], "compatibility": COMPATIBILITY}
    feature = {"name": "First", "objective": "Deliver", "scope": ["Feature scope"],
               "compatibility": COMPATIBILITY, "state": "in-progress",
               "targets": ["0.9.0"], "priority": "important", "audit": "functional",
               "criteria": ["Proof"]}
    data = {"schema_version": 1, "vision": "Useful roadmap", "current_milestone": "M01",
            "milestones": {"M01": {"name": "Foundation", "objective": "Support",
                "target": "1.0.0", "previous_major": None, "state": "in-progress",
                "value": "Stable project", "problems": [], "risks": [], "criteria": ["Proof"],
                "final_value": "Stable foundation", "audit": "global"}},
            "versions": {"0.10.0": release | {"kind": "minor"}, "1.0.0": release | {"kind": "major"},
                         "0.9.0": release | {"kind": "minor"}},
            "features": {"M01-F01": feature, "M01-F02": feature | {"name": "Second",
                "state": "planned", "depends_on": ["M01-F01"], "targets": ["0.10.0"]}}}
    file = project / "config/roadmap.yml"
    atomic_write(file, yaml_text(data))
    return file, data


def test_roadmap_moves_splits_and_prioritizes(generated, invoke):
    run = lambda *args, **kw: invoke("--project", generated, "roadmap", *args, **kw)
    assert not run("validate")["configured"]
    file, data = fixture_roadmap(generated)
    assert [row["version"] for row in run("versions")["versions"]] == ["0.9.0", "0.10.0", "1.0.0"]
    result = run("next")
    assert result["ready"][0]["id"] == "M01-F01"
    assert result["blocked"][0]["blockers"]["features"] == ["M01-F01"]
    data["features"]["M01-F01"].update(state="deferred", targets=["0.10.0"])
    data["features"]["M01-F02"].update(state="planned", depends_on=[], derived_from="M01-F01")
    atomic_write(file, yaml_text(data))
    assert run("show", "M01-F01")["targets"] == ["0.10.0"]
    assert run("next")["ready"][0]["id"] == "M01-F02"
    result = run("prompt", "M01-F02", "--mode", "constrained")["prompt"]
    assert "Feature scope" in result and "constrained" in result and "Useful roadmap" not in result
    assert not run("show", "M01-F02")["published_in"]
    data["features"]["M01-F01"]["depends_on"] = ["M01-F02"]
    atomic_write(file, yaml_text(data))
    assert any("cycle" in item["message"] for item in run("validate", code=1)["issues"])


def test_native_context_reads_only_documents_for_requested_phase(generated, invoke):
    fixture_roadmap(generated)
    directory = generated / "docs/roadmap/M01/F01"
    directory.mkdir(parents=True)
    for name in ("F01", "PROMPT", "PROGRESS", "REQUESTS", "AUDIT", "TESTS"):
        atomic_write(directory / f"{name}.md", f"Contenu {name}\n")
    run = lambda *args, **kw: invoke("--project", generated, "roadmap", "context", *args, **kw)
    start = run("M01-F01", "--purpose", "start")
    assert start["milestone"] == "M01" and start["criteria"] == ["Proof"]
    assert {row["kind"] for row in start["documents"]} == {"definition", "prompt"}
    resumed = run("M01-F01", "--purpose", "resume")
    assert {row["kind"] for row in resumed["documents"]} == {"prompt", "progress"}
    assert resumed["documents"][1]["text"] == "Contenu PROGRESS\n"
    absent = run("M01-F02")
    assert absent["documents"] == [] and absent["missing"] == ["definition", "prompt"]
    assert not directory.with_name("F02").exists()


def test_native_context_bounds_output_and_rejects_ambiguous_feature_ids(generated, invoke):
    file, data = fixture_roadmap(generated)
    data["milestones"]["M02"] = {key: value for key, value in data["milestones"]["M01"].items()
                                  if key != "target"}
    data["features"]["M02-F01"] = {**data["features"]["M01-F01"], "targets": []}
    atomic_write(file, yaml_text(data))
    run = lambda *args, **kw: invoke("--project", generated, "roadmap", "context", *args, **kw)
    ambiguous = run("F01", code=1)
    assert ambiguous["issues"] == [{"code": "ambiguous-feature", "ids": ["M01-F01", "M02-F01"]}]
    assert run("F02")["id"] == "M01-F02"
    assert run("../../F01", code=1)["issues"][0]["code"] == "unknown-feature"
    file = generated / "docs/roadmap/M01/F01/PROMPT.md"
    file.parent.mkdir(parents=True)
    atomic_write(file, "x" + "é" * 8192)
    doc = run("M01-F01")["documents"][0]
    assert doc["truncated"] and len(doc["text"].encode()) <= 8192


@pytest.mark.parametrize("change", ["roadmap-generations", "2026-12-01-roadmap-generations"])
def test_native_openspec_archive_preserves_multiple_associations(generated, invoke, monkeypatch, change):
    script = os.environ.get("DEVBLUEPRINT_TEST_OPENSPEC")
    binary = [shutil.which("node"), script] if script else [shutil.which("openspec")]
    if not all(binary):
        pytest.skip("OpenSpec 2.2.0 is not available")
    monkeypatch.setenv("OPENSPEC_TELEMETRY", "0")

    def openspec(*args):
        return subprocess.run([*binary, *args], cwd=generated, check=True, text=True,
                              capture_output=True, timeout=30).stdout

    assert openspec("--version").strip() == "2.2.0"
    (generated / "openspec").mkdir(exist_ok=True)
    atomic_write(generated / "openspec/config.yaml", "schema: spec-driven\n")
    file, data = fixture_roadmap(generated)
    overview = "docs/roadmap.md"
    atomic_write(generated / overview, "---\nschema_version: 1\nid: DES-002\ntype: design\n"
                 "title: Planning\nsummary: Show the plan.\nstatus: proposed\ntags: []\nrelations: []\n---\n\n# Planning\n")
    data["milestones"]["M01"].update(documents=[overview], overview=overview)
    for row in data["features"].values():
        row["changes"] = [change]
    atomic_write(file, yaml_text(data))

    def associations(*args, **kwargs):
        return invoke("--project", generated, "roadmap", "changes", *args, **kwargs)

    assert "missing" in associations("M01-F01", code=1)["issues"][0]["message"]
    openspec("new", "change", change)
    source = ROOT / "openspec/changes/roadmap-generations"
    active = generated / "openspec/changes" / change
    shutil.copytree(source, active, dirs_exist_ok=True)
    tasks = active / "tasks.md"
    atomic_write(tasks, tasks.read_text(encoding="utf-8").replace("- [ ]", "- [x]"))
    openspec("validate", change, "--strict")
    result = associations("M01-F01")["changes"][0]
    assert result["state"] == "active" and result["features"] == ["M01-F01", "M01-F02"]
    invoke("--project", generated, "doc", "sync")
    overview_path = generated / overview
    assert f"/changes/{change}/proposal.md" in overview_path.read_text(encoding="utf-8")
    openspec("archive", change, "--yes", "--skip-specs")
    archived = associations("M01-F02")["changes"][0]
    assert archived["state"] == "archived" and "/archive/" in archived["path"]
    invoke("--project", generated, "doc", "sync")
    assert "/changes/archive/" in overview_path.read_text(encoding="utf-8")
    assert not invoke("--project", generated, "roadmap", "show", "M01-F02")["published_in"]
    if change != "roadmap-generations":
        data["features"]["M01-F02"]["changes"] = ["roadmap-generations"]
        atomic_write(file, yaml_text(data))
        assert all("ambiguous" in item["message"] for item in associations("M01-F01", code=1)["issues"])
        data["features"]["M01-F02"]["changes"] = [change]
        atomic_write(file, yaml_text(data))
    openspec("new", "change", change)
    atomic_write(active / "proposal.md", "# Collision\n")
    assert "ambiguous" in associations("M01-F01", code=1)["issues"][0]["message"]


def test_copier_update_preserves_child_roadmap_and_policy(tmp_path, invoke, monkeypatch):
    from devblueprint import modules

    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "safe.directory")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", ROOT.as_posix())
    child = tmp_path / "ExistingChild"
    with monkeypatch.context() as legacy:
        legacy.setattr(modules, "__version__", "0.1.2")
        invoke("init", child, "--template", ROOT, "--ref", LEGACY_TEMPLATE)
    assert not (child / "config/roadmap.yml").exists()
    file, data = fixture_roadmap(child)
    policy = child / "config/releases.yml"
    atomic_write(policy, yaml_text({"schema_version": 1, "policy": {"versioning": "semver_strict"},
                                   "deployments": {"0.1.2": [{"environment": "Child test", "evidence": "Operator report"}]},
                                   "entries": {}, "versions": {}}))
    changelog = child / "CHANGELOG.md"
    atomic_write(changelog, "# Journal du projet enfant\n\n- Note éditoriale propre au projet.\n")
    prompt = child / "docs/roadmap/M01/F01/PROMPT.md"
    atomic_write(prompt, "# Prompt propre au projet enfant\n")
    prompt_bytes = prompt.read_bytes()
    roadmap_bytes, policy_bytes, changelog_bytes = file.read_bytes(), policy.read_bytes(), changelog.read_bytes()
    commit(child, "Set project-owned planning and policy")
    candidate = tmp_path / "CandidateTemplate"
    candidate.mkdir()
    for name in ("copier.yml", "distribution.yml"):
        shutil.copyfile(ROOT / name, candidate / name)
    shutil.copytree(ROOT / "code/template", candidate / "code/template", ignore=shutil.ignore_patterns("__pycache__"))
    git(candidate, "init", "--quiet")
    commit(candidate, "Package candidate template in test workspace")
    args = ("--project", child, "update", "--template", candidate, "--ref", "HEAD")
    plan = invoke(*args, "--plan")
    assert not any(row["path"] in {"config/roadmap.yml", "config/releases.yml", "CHANGELOG.md"} for row in plan["actions"])
    assert not git(child, "status", "--porcelain")
    assert invoke(*args)["actions"] == plan["actions"]
    assert file.read_bytes() == roadmap_bytes and policy.read_bytes() == policy_bytes
    assert changelog.read_bytes() == changelog_bytes
    assert prompt.read_bytes() == prompt_bytes
    assert invoke("--project", child, "roadmap", "context", "M01-F01")["documents"][0]["text"] == prompt_bytes.decode()
    assert not (child / "docs/roadmap/m01.md").exists()
    assert (child / ".agents/skills/blueprint-roadmap/SKILL.md").is_file()
    assert (child / ".blueprint/templates/roadmap.yml").is_file()
    assert not read_yaml(child / ".blueprint/templates/roadmap.yml")["milestones"]
    assert invoke("--project", child, "skill", "validate")["ok"]
    assert invoke("--project", child, "roadmap", "validate")["ok"]
    assert invoke("--project", child, "validate", "--contracts-only")["ok"]


def test_explicit_major_policy_and_breaking_gitmoji(generated, invoke):
    git_config = generated / "config/git.yml"
    config = read_yaml(git_config)
    config["version"] = {"format": "text", "path": "VERSION"}
    atomic_write(git_config, yaml_text(config))
    atomic_write(generated / "VERSION", "1.4.0\n")
    policy = generated / "config/releases.yml"
    data = {"schema_version": 1, "entries": {}, "versions": {}, "policy": {"versioning": "semver_strict"}}
    atomic_write(policy, yaml_text(data))
    commit(generated, "🔧 chore: Establish a stable version")
    run = lambda *args, **kwargs: invoke("--project", generated, *args, **kwargs)
    assert "compatibility break" in run("release", "suggest", "--kind", "major", code=1)["error"]
    data["policy"]["versioning"] = "product_evolution"
    atomic_write(policy, yaml_text(data))
    result = run("release", "suggest", "--kind", "major")
    assert result["suggested"] == "2.0.0" and "elephant-goldfish-required" in result["audit"]
    candidate = {"status": "in-development", "compatibility": "compatible",
                 "summary": ["Substantial compatible capability"], "previous": "1.4.0"}
    data["versions"]["2.0.0"] = candidate
    atomic_write(policy, yaml_text(data))
    plan = run("release", "plan", "--version", "2.0.0")
    checks = {row["check"]: row for row in plan["checks"]}
    assert checks["release-type-compatibility"]["ok"]
    assert not checks["generation-value"]["ok"] and not checks["elephant-goldfish"]["ok"]
    candidate.update(major_justification="Connect the core services",
                     generation_changes=["Capability accumulated in 1.4.0"],
                     release_changes=["Compatible integration delivered now"])
    candidate["migration_details"] = [{
        "required": False, "mode": "automatic", "affected_versions": "1.x",
        "affected_components": "Configuration", "impact": "Continue with the existing configuration",
        "prerequisites": "Preserve the project files", "command": "blueprint nonexistent-migration",
        "validation": "README.md", "residual_risk": "Review the project-specific settings",
    }]
    atomic_write(policy, yaml_text(data))
    checks = {row["check"]: row for row in run("release", "plan", "--version", "2.0.0")["checks"]}
    assert checks["generation-value"]["ok"]
    assert checks["migration-evidence"]["issues"][0]["code"] == "unknown-migration-command"
    notes = run("release", "notes", "2.0.0")["prompt"]
    assert "Depuis la génération précédente" in notes and "Nouveautés propres à cette release" in notes
    assert run("release", "suggest", "--kind", "patch")["suggested"] == "1.4.1"
    assert run("release", "suggest", "--kind", "minor")["suggested"] == "1.5.0"
    assert (generated / "VERSION").read_text(encoding="utf-8").strip() == "1.4.0"
    assert not git(generated, "tag", "--list")
    assert run("git", "commit-message", "--type", "docs", "--scope", "cli", "--breaking",
               "--description", "Retire the public interface")["message"].startswith("💥 docs(cli)!:")
    path = generated / "message.txt"
    atomic_write(path, "✨ feat(cli)!: Retire the public interface\n")
    assert "breaking-marker-requires-boom" in run("git", "validate", "--message-file", path, code=1)["issues"]
    assert run("release", "compare", "1.10.0", "1.9.0")["comparison"] == 1


def version_source(project, value):
    path = project / "config/git.yml"
    config = read_yaml(path)
    config["version"] = {"format": "text", "path": "VERSION"}
    atomic_write(path, yaml_text(config))
    atomic_write(project / "VERSION", value + "\n")


def write_ledger(project, records, **extra):
    document = {"schema_version": 1, "entries": {}, "versions": records,
                "policy": {"versioning": "semver_strict"}} | extra
    atomic_write(project / "config/releases.yml", yaml_text(document))


def test_strict_release_applies_minimum_to_initial_target_and_prerelease(generated, invoke):
    version_source(generated, "1.4.0")
    release = {"status": "in-development", "summary": ["First stable release"]}
    write_ledger(generated, {"1.4.0": release}, target="1.4.0")
    commit(generated, "🔧 chore: Establish the version")
    run = lambda *args, **kw: invoke("--project", generated, "release", *args, **kw)
    assert run("suggest")["initial_release_candidate"]

    atomic_write(generated / "interface.txt", "changed public interface\n")
    commit(generated, "💥 feat(core)!: Change stable interface")
    sha = git(generated, "rev-parse", "HEAD")
    result = run("suggest")
    assert result["breaking"] and result["type"] == "MAJOR" and result["suggested"] == "2.0.0"

    record = release | {"compatibility": "breaking", "migration_exemption": "No stored data"}
    write_ledger(generated, {"2.5.1": record, "2.0.0": record})
    wrong = {row["check"]: row for row in run("plan", "--version", "2.5.1")["checks"]}
    assert not wrong["release-type-compatibility"]["ok"]
    assert not wrong["release-type-compatibility"]["components_reset"]
    good = {row["check"]: row for row in run("plan", "--version", "2.0.0")["checks"]}
    assert good["release-type-compatibility"]["ok"] and not good["breaking-evidence"]["ok"]
    write_ledger(generated, {"2.0.0": record},
                 entries={sha: {"markdown": (
                     "### 💥 feat(core)!: Change stable interface\n\n"
                     "#### 💥 Ruptures\n\n- 💥 feat(core)!: Change stable interface\n\n"
                     "#### Compatibilité et migration\n\n**BREAKING CHANGE** The interface changed.\n")}})
    good = {row["check"]: row for row in run("plan", "--version", "2.0.0")["checks"]}
    assert good["breaking-evidence"]["ok"]

    atomic_write(generated / "VERSION", "1.5.0-rc.1\n")
    write_ledger(generated, {"1.5.0-rc.1": record | {"previous": "1.4.0", "final": "1.5.0"}},
                 target="1.5.0-rc.1")
    commit(generated, "🔖 release(core): Prepare a candidate")
    suggest = run("suggest")
    assert suggest["type"] == "MAJOR" and suggest["suggested"] == "2.0.0"


@pytest.mark.parametrize("release_target", [{}, {"target": "1.5.0-rc.1"}])
def test_prerelease_suggestion_inherits_breaking_final_record(generated, invoke, release_target):
    version_source(generated, "1.4.0")
    commit(generated, "🔧 chore: Establish the stable version")
    git(generated, "tag", "v1.4.0")
    atomic_write(generated / "VERSION", "1.5.0-rc.1\n")
    atomic_write(generated / "feature.txt", "Compatible first phase\n")
    commit(generated, "✨ feat(core): Introduce the first phase")
    write_ledger(generated, {
        "1.5.0-rc.1": {"status": "in-development", "final": "1.5.0", "previous": "1.4.0"},
        "1.5.0": {"status": "planned", "compatibility": "breaking"},
    }, **release_target)

    def run(*args, **kwargs):
        return invoke("--project", generated, "release", *args, **kwargs)

    plan = run("plan", "--version", "1.5.0-rc.1")
    version = next(row for row in plan["checks"] if row["check"] == "release-type-compatibility")
    assert version["minimum"] == "MAJOR" and not version["ok"]
    suggestion = run("suggest")
    assert suggestion["breaking"] and suggestion["type"] == version["minimum"]
    assert suggestion["suggested"] == "2.0.0"
    assert run("suggest", "--channel", "rc")["suggested"] == "2.0.0-rc.1"


def test_release_honors_roadmap_dependencies_scope_and_final_openspec(generated, invoke):
    version_source(generated, "0.9.0")
    file, data = fixture_roadmap(generated)
    data["versions"]["0.10.0"]["depends_on"] = ["0.9.0"]
    data["features"]["M01-F02"]["priority"] = "essential"
    atomic_write(file, yaml_text(data))
    version = "0.10.0-rc.1"
    candidate = {"status": "planned", "milestone": "M01", "summary": ["Targeted work"],
                 "compatibility": "compatible", "final": "0.10.0"}
    stable = {"status": "planned", "openspec": ["final-tasks"]}
    atomic_write(generated / "openspec/changes/final-tasks/proposal.md", "# Final delivery\n")
    tasks = generated / "openspec/changes/final-tasks/tasks.md"
    atomic_write(tasks, "- [ ] Verify the final delivery\n")
    commit(generated, "🔧 chore: Prepare a phased release")
    head = git(generated, "rev-parse", "HEAD")

    def checks():
        result = invoke("--project", generated, "release", "plan", "--version", version, "--ack", "roadmap")
        return {row["check"]: row for row in result["checks"]}

    assert checks()["roadmap-traceability"]["reason"] == "release-ledger-required"
    write_ledger(generated, {version: candidate, "0.10.0": stable})
    invalid = checks()
    assert invalid["roadmap"]["ok"] and not invalid["roadmap-traceability"]["ok"]
    assert invalid["roadmap-traceability"]["pending_versions"] == ["0.9.0"]
    assert invalid["roadmap-traceability"]["missing_features"] == ["M01-F02"]
    assert invalid["roadmap-traceability"]["blocked_features"]["M01-F02"]["features"] == ["M01-F01"]
    assert invalid["openspec-tasks"]["pending"] == ["final-tasks"]

    git(generated, "tag", "v0.9.0", head)
    published = {"status": "published", "date": "2026-12-01", "tag": "v0.9.0", "commit": head,
                 "through": head, "summary": ["Prerequisite shipped"], "features": ["M01-F01"]}
    candidate["features"] = ["M01-F02"]
    for row in data["features"].values():
        row["state"] = "tested"
    atomic_write(file, yaml_text(data))
    atomic_write(tasks, "- [x] Verify the final delivery\n")
    write_ledger(generated, {"0.9.0": published, version: candidate, "0.10.0": stable})
    commit(generated, "🔧 chore: Record release evidence")
    valid = checks()
    assert valid["roadmap"]["ok"] and valid["roadmap-traceability"]["ok"] and valid["openspec-tasks"]["ok"]


def test_publication_requires_committed_ledger_and_first_parent_boundary(generated, invoke):
    version_source(generated, "0.9.0")
    fixture_roadmap(generated)
    commit(generated, "🔧 chore: Establish the product")
    head = git(generated, "rev-parse", "HEAD")
    git(generated, "tag", "v0.9.0", head)
    record = {"status": "published", "date": "2026-12-01", "tag": "v0.9.0", "commit": head,
              "through": head, "summary": ["Published"], "features": ["M01-F01"]}

    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    write_ledger(generated, {"0.9.0": record})
    assert run("release", "versions")["unverified_publication_records"] == ["0.9.0"]
    assert not run("release", "verify", "--version", "0.9.0", code=1)["published"]
    assert run("roadmap", "show", "M01-F01")["published_in"] == []
    commit(generated, "🔧 chore: Record the published version")
    assert run("release", "versions")["published"] == ["0.9.0"]
    assert run("release", "verify", "--version", "0.9.0")["published"]
    assert run("roadmap", "show", "M01-F01")["published_in"] == ["0.9.0"]

    record["through"] = "a" * 40
    record["features"] = ["M01-F02"]
    write_ledger(generated, {"0.9.0": record})
    assert "publication-evidence-mismatch" in run("changelog", "generate", code=1)["error"]
    assert run("roadmap", "show", "M01-F02")["published_in"] == []
    commit(generated, "🔧 chore: Record an invalid boundary")
    inventory = run("release", "versions")
    assert inventory["published"] == [] and inventory["unverified_publication_records"] == ["0.9.0"]


def test_update_012_to_100_keeps_roadmap_optional(tmp_path, invoke, monkeypatch):
    from devblueprint import modules

    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "safe.directory")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", ROOT.as_posix())
    child = tmp_path / "Child"
    with monkeypatch.context() as legacy:
        legacy.setattr(modules, "__version__", "0.1.2")
        invoke("init", child, "--template", ROOT, "--ref", LEGACY_TEMPLATE)
    assert (child / ".blueprint/VERSION").read_text(encoding="utf-8").strip() == "0.1.2"
    commit(child, "🔧 chore: Preserve the installed socle")
    candidate = tmp_path / "Template100"
    candidate.mkdir()
    for name in ("copier.yml", "distribution.yml"):
        shutil.copyfile(ROOT / name, candidate / name)
    shutil.copytree(ROOT / "code/template", candidate / "code/template", ignore=shutil.ignore_patterns("__pycache__"))
    git(candidate, "init", "--quiet")
    commit(candidate, "🔧 chore: Package the 1.0.0 template")
    monkeypatch.setattr(modules, "__version__", "0.1.2")
    invoke("--project", child, "validate", "--contracts-only")
    args = ("--project", child, "update", "--template", candidate, "--ref", "HEAD")
    assert "CLI is incompatible" in invoke(*args, "--plan", code=1)["error"]
    # A Git hook can leave the child's repository context in the environment.
    monkeypatch.setenv("GIT_DIR", str(child / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(child))
    monkeypatch.setenv("GIT_INDEX_FILE", str(child / ".git/index"))
    monkeypatch.setattr(modules, "__version__", "1.0.0")
    assert not invoke("--project", child, "validate", "--contracts-only", code=1)["ok"]
    before = git(child, "rev-parse", "HEAD")
    plan = invoke(*args, "--plan")
    assert plan["git_backup"] == before and not git(child, "status", "--porcelain")
    assert invoke(*args)["actions"] == plan["actions"]
    assert (child / ".blueprint/VERSION").read_text(encoding="utf-8").strip() == "1.0.0"
    assert not (child / "config/roadmap.yml").exists()
    assert invoke("--project", child, "validate", "--contracts-only")["ok"]

def test_git_snapshot_ignores_stale_native_config(tmp_path):
    from devblueprint.distribution import write_git_snapshot

    source = tmp_path / "source"
    source.mkdir()
    git(source, "init", "--quiet")
    atomic_write(source / "copier.yml", "_subdirectory: code/template\n_answers_file: .copier-answers.yml\n")
    atomic_write(source / "distribution.yml", "schema_version: 1\n")
    atomic_write(source / "code/template/example.txt", "Committed template\n")
    commit(source, "🔧 chore: Establish the template")
    staged = tmp_path / "staged"
    staged.mkdir()

    # A native process environment can have stale Git variables absent from os.environ.
    overrides = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "safe.directory", "GIT_CONFIG_VALUE_0": None}
    saved = {name: os.environ.get(name) for name in overrides}

    def set_native(values):
        for name, value in values.items():
            if value is None:
                os.unsetenv(name)
            else:
                os.putenv(name, value)

    try:
        set_native(overrides)
        assert write_git_snapshot(source, "HEAD", staged) == git(source, "rev-parse", "HEAD")
    finally:
        set_native(saved)
    assert (staged / "code/template/example.txt").read_text(encoding="utf-8") == "Committed template\n"

def test_number_ready_features_after_audit_and_approval(generated, invoke):
    version_source(generated, "1.0.0")
    path, data = fixture_roadmap(generated)
    data["milestones"]["M01"].pop("target")
    data["milestones"]["M01"].pop("previous_major")
    data["versions"].clear()
    for feature in data["features"].values():
        feature.update(targets=[], documents=["README.md"], evidence=["README.md"])
    atomic_write(path, yaml_text(data))
    write_ledger(generated, {})
    commit(generated, "🔧 chore: Plan unnumbered features")
    run = lambda *args, **kwargs: invoke("--project", generated, *args, **kwargs)
    first, second = ("--feature", "M01-F01"), ("--feature", "M01-F02")
    assert run("roadmap", "next")["target"] is None
    assert run("roadmap", "list")["milestones"][0]["target"] is None
    blocked = run("release", "suggest", *second, code=1)
    assert "M01-F01" in blocked["error"]
    for feature in data["features"].values():
        feature["state"] = "validated"
    data["features"]["M01-F01"]["changes"] = ["dynamic-delivery"]
    atomic_write(path, yaml_text(data))
    change = generated / "openspec/changes/dynamic-delivery"
    atomic_write(change / "proposal.md", "# Dynamic delivery\n")
    atomic_write(change / "tasks.md", "- [ ] Verify the delivery\n")
    commit(generated, "🔧 chore: Qualify both features")
    assert "independent audit" in run("release", "suggest", *first, code=1)["error"]
    head = git(generated, "rev-parse", "HEAD")
    git(generated, "tag", "v1.1.0-rc.1", head)
    audit_fixture(generated, "REV-001", head, current="1.0.0", target=None)
    commit(generated, "📝 docs(audit): Record approval of the unnumbered candidate")
    assert "dynamic-delivery" in run("release", "suggest", *first, code=1)["error"]
    atomic_write(change / "tasks.md", "- [x] Verify the delivery\n")
    commit(generated, "🔧 chore: Complete OpenSpec verification")
    assert "independent audit" in run("release", "suggest", *second, code=1)["error"]
    audit_fixture(generated, "REV-002", git(generated, "rev-parse", "HEAD"), current="1.0.0", target=None)
    commit(generated, "📝 docs(audit): Approve the corrected unnumbered candidate")
    ledger = generated / "config/releases.yml"
    previous = ledger.read_bytes()
    assert run("release", "suggest", "--kind", "patch", *first)["suggested"] == "1.0.1"
    suggestion = run("release", "suggest", *second, *first)
    assert suggestion["suggested"] == "1.2.0"
    assert suggestion["roadmap_features"] == ["M01-F01", "M01-F02"]
    assert ledger.read_bytes() == previous
    draft = ("release", "prepare", "--apply", "--version", "1.2.0", *first, *second)
    assert "approval" in run(*draft, code=1)["error"]
    assert ledger.read_bytes() == previous
    prepared = run(*draft, "--ack", "approval", "--summary", "Ship approved work", "--compatibility", "compatible")
    assert prepared["record"]["allocation"]["audit"] == "REV-002"
    assert prepared["record"]["features"] == ["M01-F01", "M01-F02"]
    assert run(*draft, "--ack", "approval")["record"] == prepared["record"]
    assert "already belong" in run("release", "suggest", *first, code=1)["error"]
    assert "active roadmap release" in run("release", "prepare", "--apply", "--version", "1.3.0", code=1)["error"]
    assert read_yaml(path)["features"]["M01-F01"]["targets"] == []
    numbered = next(row for row in run("roadmap", "versions")["versions"] if row["version"] == "1.2.0")
    assert numbered["features"] == ["M01-F01", "M01-F02"]
    rc = run("release", "prepare", "--apply", "--version", "1.2.0-rc.1")
    assert rc["record"]["features"] == prepared["record"]["features"]
    rc_plan = run("release", "plan", "--version", "1.2.0-rc.1")
    assert next(row for row in rc_plan["checks"] if row["check"] == "roadmap-allocation")["ok"]
    run(*draft, "--ack", "approval")
    planned = run("release", "plan", "--version", "1.2.0")
    checks = {row["check"]: row for row in planned["checks"]}
    assert checks["roadmap-allocation"]["ok"] and checks["roadmap-traceability"]["ok"]
    assert "missing" not in repr(checks["openspec-tasks"])
    git(generated, "tag", "v1.2.0+collision", head)
    planned = run("release", "plan", "--version", "1.2.0")
    assert not next(row for row in planned["checks"] if row["check"] == "unused-semver-precedence")["ok"]


def test_release_migration_requires_committed_verified_evidence(generated, invoke):
    version_source(generated, "0.9.0")
    guide = generated / "docs/migration.md"
    atomic_write(guide, "# Migration\n\n## Procedure\n")
    commit(generated, "🔧 chore: Document the migration procedure")
    verification = {"tools": "existing", "tests_passed": True, "customizations_preserved": True,
                    "recovery_verified": True}
    migration = {"required": True, "mode": "assisted", "affected_versions": "0.9.x",
                 "affected_components": "Configuration", "impact": "The original configuration will fail",
                 "prerequisites": "Prepare a clean copy", "command": "blueprint update --plan",
                 "guide": "docs/migration.md#procedure", "validation": "docs/migration-check.md",
                 "residual_risk": "Review external settings", "verification": verification}
    candidate = {"status": "planned", "compatibility": "breaking", "summary": ["Update the public contract"],
                 "migration_details": [migration], "compatibility_notes": [
                     {"kind": "contract", "description": "Configuration now has a strict format"},
                     {"kind": "manual_action", "description": "Run the procedure",
                      "references": ["docs/migration.md#procedure"]},
                     {"kind": "deprecation", "description": "The old setting is deprecated"},
                     {"kind": "backward_compatibility", "description": "Existing workflow names still work"},
                 ]}
    write_ledger(generated, {"0.10.0": candidate}, target="0.10.0")
    run = lambda *args, **kwargs: invoke("--project", generated, *args, **kwargs)

    def migration_check():
        plan = run("release", "plan", "--version", "0.10.0", "--ack", "migrations")
        return next(row for row in plan["checks"] if row["check"] == "migration-evidence")

    assert not migration_check()["ok"]
    evidence = generated / migration["validation"]
    atomic_write(evidence, "# Executed migration and rollback checks\n")
    assert not migration_check()["ok"]
    commit(generated, "🔧 chore: Record representative migration results")
    candidate["migration_details"][0]["verification"]["recovery_verified"] = False
    write_ledger(generated, {"0.10.0": candidate}, target="0.10.0")
    assert migration_check()["issues"][0]["missing_checks"] == ["recovery_verified"]
    candidate["migration_details"][0]["verification"]["recovery_verified"] = True
    write_ledger(generated, {"0.10.0": candidate}, target="0.10.0")
    assert migration_check()["ok"]
    notes = run("release", "notes", "0.10.0")["prompt"]
    for signal in ("💥 **BREAKING CHANGE**", "🛠️ Migration obligatoire", "🗑️ Dépréciation",
                   "🦖 Rétrocompatibilité", "📖 [Guide de migration]"):
        assert signal in notes
    assert notes.index("Update the public contract") < notes.index("💥 **BREAKING CHANGE**")
    candidate["compatibility_notes"][1]["references"] = ["docs/migration.md#missing"]
    write_ledger(generated, {"0.10.0": candidate}, target="0.10.0")
    assert any(issue["code"] == "invalid-compatibility-reference"
               for issue in run("changelog", "validate", code=1)["issues"])
