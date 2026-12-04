"""Continuous history and merge consolidation in disposable Git repositories."""

import pytest
from test_git_standard import commit, configure, entry, write_log

from devblueprint import changelog, git_standard, release, release_ledger
from devblueprint.core import Project, git, read_yaml


def test_timeline_uses_branch_version_without_a_release(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, "changelog", *args, **kwargs)

    configure(generated, version={"format": "text", "path": "VERSION"})
    (generated / "VERSION").write_text("1.0.0\n", encoding="utf-8")
    first = commit(generated, "✨ feat(core): establish the product")
    write_log(generated, run("scan", code=1))
    run("migrate", "--timeline", "--apply")
    commit(generated, "📝 docs(changelog): adopt continuous history")
    git(generated, "switch", "-c", "feature/example")
    (generated / "VERSION").write_text("1.1.0\n", encoding="utf-8")
    bump = commit(generated, "✨ feat(core): introduce the next minor")
    report = run("missing", code=1)
    assert [row["sha"] for row in report["missing"]] == [bump]
    path = generated / "config/releases.yml"
    data = read_yaml(path)
    data["entries"][bump] = {"markdown": entry(report["missing"][0]).split("\n", 1)[1]}
    path.write_text(release_ledger.serialize(data), encoding="utf-8")
    run("generate", "--apply")
    text = (generated / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "**Version actuelle : V1.1.0**" in text
    assert "UNRELEASED" not in text
    assert text.index("## 🔖 VERSION 1.1.0") < text.index(first)
    assert run("validate")["ok"]
    assert not run("generate", "--apply")["changed"]


@pytest.mark.parametrize(("bump", "nested"), [(None, False), ("1.1.0", False), (None, True)])
def test_no_ff_merge_keeps_target_and_each_origin(generated, invoke, bump, nested):
    def run(*args, **kwargs):
        return invoke("--project", generated, "changelog", *args, **kwargs)

    path = generated / "config/releases.yml"
    rendered = generated / "CHANGELOG.md"
    log_args = [str(path.relative_to(generated)).replace("\\", "/"), "CHANGELOG.md"]
    g = ("-c", "user.name=Tests", "-c", "user.email=test@example.invalid")

    def integrate(branch):
        git(generated, *g, "merge", "--no-ff", "--no-commit", "-X", "ours", branch)
        git(generated, "restore", "--source=HEAD", "--staged", "--worktree", "--", *log_args)
        return commit(generated, "🔀 merge(core): integrate the feature")

    def cover():
        data = read_yaml(path)
        for item in run("missing", code=1)["missing"]:
            markdown = entry(item).split("\n", 1)[1]
            if nested and item["sha"] == b:
                markdown += "\n#### 📝 Documentation\n\n" + "".join(
                    f"- 📝 docs(fixture): Document item {i}.\n" for i in range(50))
            data["entries"][item["sha"]] = {"markdown": markdown}
        path.write_text(release_ledger.serialize(data), encoding="utf-8")
        run("generate", "--apply")
        commit(generated, "📝 docs(changelog): document origin commits")

    configure(generated, version={"format": "text", "path": "VERSION"})
    (generated / "VERSION").write_text("1.0.0\n", encoding="utf-8")
    commit(generated, "✨ feat(core): establish the product")
    write_log(generated, run("scan", code=1))
    run("migrate", "--timeline", "--apply")
    commit(generated, "📝 docs(changelog): adopt continuous history")
    git(generated, "switch", "-c", "feature/example")
    (generated / "feature.txt").write_text("Feature", encoding="utf-8")
    a = commit(generated, "✨ feat(core): add a feature")
    if nested:
        git(generated, "switch", "-c", "nested")
    (generated / "feature.txt").write_text("Corrected", encoding="utf-8")
    if bump:
        (generated / "VERSION").write_text(bump + "\n", encoding="utf-8")
    b = commit(generated, "🐛 fix(core): correct a feature")
    project = Project.load(generated)
    rules = git_standard.policy(project)
    source = "nested" if nested else "feature/example"
    assert set(run("merge", "--source", source, "--target", "main", code=1)["missing"]) == {a, b}
    push = {"ref": f"refs/heads/{source}", "before": "0" * 40, "after": b}
    report, _ = release.analyze_event(project, rules, push)
    assert report["status"] == "changelog-incomplete"
    cover()
    if nested:
        # Document the part that was on the outer branch before the nested merge.
        git(generated, "switch", "feature/example")
        cover()
        middle = integrate("nested")
        run("merge", "--commit", middle, "--apply")
        assert run("validate")["ok"]
        commit(generated, "📝 docs(changelog): consolidate the nested integration")
    git(generated, "switch", "main")
    (generated / "target.txt").write_text("Main moved", encoding="utf-8")
    direct = commit(generated, "🐛 fix(core): change the target independently")
    cover()
    before = path.read_bytes(), rendered.read_bytes()
    preview = run("merge", "--source", "feature/example", "--target", "main")
    assert preview["duplicate_lines"] == 1
    assert set(preview["changes"][0]["origins"]) == {a, b}
    if nested:
        assert len(preview["changes"]) == 51
    assert (path.read_bytes(), rendered.read_bytes()) == before
    sha = integrate("feature/example")
    git(generated, "branch", "-d", "feature/example")
    assert run("merge", "--commit", sha, "--apply")["changed"]
    assert not run("merge", "--commit", sha, "--apply")["changed"]
    assert run("validate")["ok"]
    result = rendered.read_text(encoding="utf-8")
    assert result.index(sha) < result.index(direct)
    if bump:
        assert f"**Version actuelle : V{bump}**" in result
        assert result.count(f"## 🔖 VERSION {bump}") == 1
    assert f"<!-- blueprint:commit {a} -->" not in result
    assert all(f"`{oid[:12]}`" in result for oid in (a, b))
    assert {a, b, direct, sha} <= read_yaml(path)["entries"].keys()
    data = read_yaml(path)
    data["entries"][sha]["consolidation"]["changes"][0]["origins"] = [direct]
    path.write_text(release_ledger.serialize(data), encoding="utf-8")
    assert {"code": "merge-provenance-mismatch", "sha": sha} in run("validate", code=1)["issues"]


def test_forgejo_links_require_explicit_host_and_omit_credentials(generated):
    sha = "1" * 40
    git(generated, "config", "remote.origin.url", "git@forge.example.invalid:team/project.git")
    assert changelog.commit_link(generated, sha) is None
    git(generated, "config", "devblueprint.forgejoHost", "forge.example.invalid")
    assert changelog.commit_link(generated, sha) == f"https://forge.example.invalid/team/project/commit/{sha}"
