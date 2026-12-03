import pytest

from devblueprint import release_ledger, release_manager, versions
from devblueprint.core import Error, Project, git, read_yaml, yaml_text

from test_git_standard import commit, configure, write_log


@pytest.mark.parametrize("value", ["0.12", "v0.1.2", "0.01.2", "0.1.2-alpha.01", "0.1.2-rc..1", "1.0.0+"])
def test_invalid_semver(value):
    assert versions.parse(value) is None


def test_semver_order_and_build_metadata():
    expected = ["0.1.2", "0.1.9", "0.1.10", "0.12.0-alpha.1", "0.12.0-beta.1", "0.12.0-rc.2",
                "0.12.0-rc.10", "0.12.0"]
    assert list(map(str, sorted(map(versions.require, reversed(expected))))) == expected
    assert versions.compare(versions.require("0.1.0+one"), versions.require("0.1.0+two")) == 0
    assert versions.kind(versions.require("1.0.0"), versions.require("0.12.0")) == "MAJOR"


def test_changelog_migration_repeatability_and_git_coverage(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    configure(generated, multiple_scopes=True, changelog={"entry_format": "detailed"})
    head = commit(generated, "✨ feat(core, releases): Initial history")
    (generated / "docs/example.txt").write_text("example", encoding="utf-8")
    child = commit(generated, "🐛 fix(core): preserve an example")
    report = run("changelog", "scan", code=1)
    assert [item["sha"] for item in report["missing"]] == [head, child]
    write_log(generated, report)
    changelog_path = generated / "CHANGELOG.md"
    old = changelog_path.read_text(encoding="utf-8")
    changelog_path.write_text(old + "\n## 0.1\n\n- Ancienne note.\n", encoding="utf-8")
    old = changelog_path.read_bytes()
    commit(generated, "📝 docs(changelog): describe history")
    preview = run("changelog", "migrate")
    assert preview["dry_run"]
    assert preview["after"]["aliases"] == {"0.1": "0.1.0"}
    source = generated / "config/releases.yml"
    assert not source.exists() and changelog_path.read_bytes() == old
    run("changelog", "migrate", "--apply")
    generated_bytes = changelog_path.read_bytes()
    assert generated_bytes.index(child.encode()) < generated_bytes.index(head.encode())
    assert "📦 Série 0.1.x" in generated_bytes.decode()
    assert "Ancienne note." in generated_bytes.decode()
    assert source.read_text(encoding="utf-8").count("markdown: |") == 2
    assert not run("changelog", "generate")["would_change"]
    fixes = run("changelog", "query", "--type", "test")
    assert fixes["total"] == 2
    assert run("changelog", "validate")["ok"]
    migration = commit(generated, "📝 docs(changelog): migrate history")
    coverage = run("changelog", "validate")
    assert migration in coverage["exempt"]
    changelog_path.write_text("manual replacement\n", encoding="utf-8")
    assert any(row["code"] == "generated-changelog-drift"
               for row in run("changelog", "validate", code=1)["issues"])
    run("changelog", "generate", "--apply")
    assert changelog_path.read_bytes() == generated_bytes
    archived = run("changelog", "query", "--series", "0.1.x")
    assert archived["versions"]["0.1.0"]["status"] == "historical"
    assert "Ancienne note." in archived["archive"]["0.1.0"]
    assert run("changelog", "query", "--after-version", "0.1.0")["versions"] == {}


def test_adopt_unmarked_archive_and_reject_duplicate_keys(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    path = generated / "CHANGELOG.md"
    path.write_text("# Change history\n\nIntroduction.\n\n## 0.1.1\n\n- Archive.\n", encoding="utf-8")
    commit(generated, "✨ feat(core): initial project")
    assert run("changelog", "migrate", "--apply")["after"]["archived_versions"] == ["0.1.1"]
    assert "Introduction." in path.read_text(encoding="utf-8")
    commit(generated, "📝 docs(changelog): adopt ledger")
    report = run("changelog", "missing", code=1)
    assert len(report["missing"]) == 1 and not report["issues"]
    source = generated / "config/releases.yml"
    with source.open("a", encoding="utf-8") as stream:
        stream.write("versions: {}\n")
    assert not run("release", "versions", code=1)["ok"]


def test_release_dry_run_and_existing_tag(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    configure(generated, version={"format": "text", "path": "VERSION"})
    (generated / "VERSION").write_text("0.1.9\n", encoding="utf-8")
    sha = commit(generated, "✨ feat(core): initial project")
    git(generated, "tag", "v0.1.9", sha)
    git(generated, "tag", "v0.1.10-rc.1", sha)
    assert run("release", "versions")["latest_stable_tagged"] == "0.1.9"
    assert len(run("release", "versions", "--prereleases")["tagged"]) == 2
    assert not run("release", "verify", "--version", "0.1.10-rc.1", code=1)["ok"]
    assert run("release", "verify", "--version", "0.1.9")["ok"]
    before = git(generated, "status", "--porcelain")
    preview = run("release", "prepare", "--version", "0.1.9", "--dry-run")
    assert preview["dry_run"] and not preview["ready"]
    assert not next(row for row in preview["checks"] if row["check"] == "available-local-tag")["ok"]
    result = run("release", "finalize", "--version", "0.1.10", "--create-tag", code=1)
    assert not result["tag_created"]
    assert git(generated, "status", "--porcelain") == before
    assert git(generated, "tag", "--list") == "v0.1.10-rc.1\nv0.1.9"


def test_openspec_states_with_archived_and_reported_changes(generated):
    from devblueprint import git_standard

    project = Project.load(generated)
    rules = git_standard.policy(project)
    data = {
        "versions": {"0.1.2": {"status": "in-development"}},
        "changes": {
            "unfinished": {"targets": ["0.1.2"]},
            "delivered": {"targets": ["0.1.2"]},
            "postponed": {"targets": ["0.1.2", "0.1.3"]},
        },
    }
    changes = generated / "openspec/changes"
    for path, task in (("unfinished", "- [ ] Pending"), ("archive/2026-11-30-delivered", "- [x] Done")):
        (changes / path).mkdir(parents=True, exist_ok=True)
        (changes / path / "proposal.md").write_text("Proposal", encoding="utf-8")
        (changes / path / "tasks.md").write_text(task, encoding="utf-8")
    sha = commit(generated, "✨ feat(core): test OpenSpec associations")
    result = release_manager.openspec_states(project, rules, data, "0.1.2", at=sha, active=True)
    assert result["pending"] == ["unfinished"]
    assert result["changes"] == {"delivered": "archived", "postponed": "missing", "unfinished": "incomplete"}
    assert release_manager.openspec_states(project, rules, {"versions": {}}, "0.1.2", active=False)["ok"]


def test_release_ledger_render_grouping_and_inconsistent_records():
    policy = {"emoji": {"PATCH": "🔨"}}
    data = {"schema_version": 1, "entries": {}, "policy": policy, "versions": {
        "0.1.9": {"status": "historical"}, "0.1.10": {"status": "historical"},
        "0.1.10-rc.1": {"status": "historical", "final": "0.1.10"},
        "0.12.0": {"status": "historical"},
    }}
    release_ledger.validate(data)
    rendered = release_ledger.render(data, {})
    assert rendered.index("Série 0.12.x") < rendered.index("Série 0.1.x")
    assert rendered.index("🔨 v0.1.10 — PATCH") < rendered.index("🎯 v0.1.10-rc.1") < rendered.index("🔨 v0.1.9")
    assert release_ledger.render(data, {}) == rendered
    data["versions"]["0.1.10"]["status"] = "published"
    with pytest.raises(Error, match="Publication evidence"):
        release_ledger.validate(data)


def test_module_versions_and_compatibility(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    report = run("module", "versions")
    spec = next(item for item in report["modules"] if item["id"] == "openspec")
    assert spec["module_version"] == "0.1.0" and spec["tool_version"] == "2.2.0"
    path = generated / ".blueprint/modules/openspec/module.yml"
    item = read_yaml(path)
    item["compatibility"] = {"blueprint": f">{Project.load(generated).version()}"}
    path.write_text(yaml_text(item), encoding="utf-8")
    report = run("module", "compatibility", code=1)
    assert report["error"] == "openspec is incompatible with the installed DevBlueprint version"

def test_prepare_writes_local_draft_only_with_apply(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    configure(generated, version={"format": "text", "path": "VERSION"})
    version_source = generated / "VERSION"
    version_source.write_text("0.1.9\n", encoding="utf-8")
    sha = commit(generated, "✨ feat(core): initial product")
    run("changelog", "migrate", "--apply")
    source = generated / "config/releases.yml"
    options = ("--version", "0.1.10-rc.1", "--summary", "Vérifier le parcours local.")
    original = source.read_bytes()
    preview = run("release", "prepare", *options)
    assert preview["dry_run"] and next(c for c in preview["checks"] if c["check"] == "release-summary")["ok"]
    assert not run("release", "prepare", *options, *("--summary", "extra") * 5, code=1)["ok"]
    assert source.read_bytes() == original
    draft = run("release", "prepare", *options, "--apply")
    assert not draft["dry_run"] and draft["record"]["final"] == "0.1.10"
    assert git(generated, "rev-parse", "HEAD") == sha
    assert not git(generated, "tag", "--list")
    assert version_source.read_text(encoding="utf-8") == "0.1.9\n"
    assert "Vérifier le parcours local." in run("release", "notes", "0.1.10-rc.1")["prompt"]

def test_structured_merge_traces_branch_commits_and_references(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    project = Project.load(generated)
    baseline = commit(generated, "✨ feat(core): initial history")
    git(generated, "checkout", "-b", "topic")
    (generated / "code/demo.txt").write_text("merged feature", encoding="utf-8")
    side = commit(generated, "✨ feat(core): distributed feature")
    git(generated, "checkout", "main")
    git(generated, "-c", "user.name=Merge", "-c", "user.email=merge@example.invalid", "merge",
        "--no-ff", "-m", "Merge branch 'topic'", "topic")
    merge = git(generated, "rev-parse", "HEAD")
    write_log(generated, run("changelog", "scan", code=1))
    run("changelog", "migrate", "--apply")
    data = release_ledger.load(project)
    data["entries"][merge]["commits"] = [side]
    data["entries"][merge]["references"] = ["code/demo.txt"]
    source = generated / "config/releases.yml"
    source.write_text(release_ledger.serialize(data), encoding="utf-8")
    assert run("changelog", "validate")["summary"]["merges_documented"] == 1
    query = run("changelog", "query", "--type", "test")
    assert any(row["sha"] == merge and row["commits"] == [side] for row in query["entries"])
    data["entries"][merge]["commits"].append(baseline)
    data["entries"][merge]["references"].append("docs/missing.md")
    source.write_text(release_ledger.serialize(data), encoding="utf-8")
    issues = run("changelog", "validate", code=1)["issues"]
    assert {row["code"] for row in issues} >= {"invalid-ledger-reference", "invalid-or-duplicate-change-commit"}

def test_ordinary_commit_cannot_rewrite_documented_history(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    project = Project.load(generated)
    sha = commit(generated, "✨ feat(core): initial product")
    write_log(generated, run("changelog", "scan", code=1))
    run("changelog", "migrate", "--apply")
    commit(generated, "📝 docs(changelog): adopt source")
    source = generated / "config/releases.yml"
    data = release_ledger.load(project)
    data["entries"][sha]["markdown"] = data["entries"][sha]["markdown"].replace(
        "Les utilisateurs peuvent vérifier ce changement.", "Résumé remplacé.")
    source.write_text(release_ledger.serialize(data), encoding="utf-8")
    run("changelog", "generate", "--apply")
    (generated / "code/update.txt").write_text("another change", encoding="utf-8")
    mixed = commit(generated, "✨ feat(core): add product data")
    issues = run("changelog", "validate", code=1)["issues"]
    assert {"code": "maintenance-altered-history", "sha": mixed} in issues


def test_release_preflight_requires_major_for_breaking_openspec_after_one(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    configure(generated, version={"format": "text", "path": "VERSION"})
    (generated / "VERSION").write_text("1.2.3\n", encoding="utf-8")
    baseline = commit(generated, "✨ feat(core): initial product")
    git(generated, "tag", "v1.2.3", baseline)
    run("changelog", "migrate", "--apply")
    project = Project.load(generated)
    data = release_ledger.load(project)
    data["changes"] = {"compatibility-change": {"targets": ["1.3.0"], "compatibility": "breaking"}}
    (generated / "config/releases.yml").write_text(release_ledger.serialize(data), encoding="utf-8")
    report = run("release", "prepare", "--version", "1.3.0")
    check = next(item for item in report["checks"] if item["check"] == "release-type-compatibility")
    assert check["minimum"] == "MAJOR" and not check["ok"]

def test_finalize_refuses_hidden_git_inputs(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    configure(generated, version={"format": "text", "path": "VERSION"})
    path = generated / "VERSION"
    path.write_text("0.1.9\n", encoding="utf-8")
    commit(generated, "✨ feat(core): initial product")
    git(generated, "update-index", "--assume-unchanged", "VERSION")
    path.write_text("0.1.10\n", encoding="utf-8")
    assert not git(generated, "status", "--porcelain")
    report = run("release", "finalize", "--version", "0.1.9", "--create-tag", code=1)
    check = next(item for item in report["checks"] if item["check"] == "exact-candidate-inputs")
    assert not check["ok"] and "VERSION" in check["paths"]
    assert not git(generated, "tag", "--list")
