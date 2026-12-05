"""Continuous history and merge consolidation in disposable Git repositories."""

import io
import json

import pytest
from test_git_standard import commit, configure, entry, write_log

from devblueprint import changelog, git_standard, release, release_ledger
from devblueprint.core import Project, git, read_yaml


def test_timeline_uses_branch_version_without_a_release(generated, invoke, tmp_path):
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
    payload = tmp_path / "transition.json"
    info = {"summary": "Introduit la version mineure.",
            "changes": [{"type": "feat", "description": "Étendre le catalogue."}]}
    payload.write_text(json.dumps(info), encoding="utf-8")
    assert run("record", "--input", payload, code=1)["issues"] == [
        {"code": "missing-version-summary", "field": "version_summary"}]
    payload.write_text(json.dumps(info | {"version_summary": ["Le catalogue est étendu."]}), encoding="utf-8")
    assert run("record", "--input", payload) == {"ok": True, "commit": bump}
    text = (generated / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "**Version actuelle : [V1.1.0](#version-1.1.0)**" in text
    assert "[← Version précédente : V1.0.0](#version-1.0.0)" in text
    assert "[Version suivante : V1.1.0 →](#version-1.1.0)" in text
    assert "· Version : [V1.0.0](#version-1.0.0)" in text
    assert "· Version : [V1.1.0](#version-1.1.0)" in text
    assert "UNRELEASED" not in text
    assert text.index("## 🔖 VERSION 1.1.0") < text.index(first)
    assert run("validate")["ok"]
    assert not run("generate", "--apply")["changed"]


def test_timeline_archives_major_with_relative_links(generated, invoke, tmp_path):
    def run(*args, **kwargs):
        return invoke("--project", generated, "changelog", *args, **kwargs)

    configure(generated, version={"format": "text", "path": "VERSION"})
    (generated / "VERSION").write_text("1.0.0\n", encoding="utf-8")
    reader = generated / "docs" / "history.md"
    reader.write_text("[First](../CHANGELOG.md#version-1.0.0)\n", encoding="utf-8")
    first = commit(generated, "✨ feat(core): establish the first major")
    write_log(generated, run("scan", code=1))
    run("migrate", "--timeline", "--apply")
    commit(generated, "📝 docs(changelog): adopt continuous history")
    (generated / "VERSION").write_text("2.0.0\n", encoding="utf-8")
    bump = commit(generated, "✨ feat(core): introduce the second major")
    payload = tmp_path / "entry.json"
    payload.write_text(json.dumps({"summary": "Nouvelle génération.", "version_summary": ["Passage à la V2."],
                                  "changes": [{"type": "feat", "description": "Étendre le catalogue."}]}),
                       encoding="utf-8")
    run("record", "--input", payload)
    root = (generated / "CHANGELOG.md").read_text(encoding="utf-8")
    archive = (generated / "changelog/CHANGELOG-V1.md").read_text(encoding="utf-8")
    assert first not in root and bump in root
    assert first in archive and bump not in archive
    assert "Sommaire des versions" not in root + archive
    assert "changelog/CHANGELOG-V1.md#version-1.0.0" in root
    assert "../CHANGELOG.md#version-2.0.0" in archive
    assert reader.read_text(encoding="utf-8") == "[First](../changelog/CHANGELOG-V1.md#version-1.0.0)\n"
    index = json.loads((generated / "changelog/index.json").read_text(encoding="utf-8"))
    assert index["current_version"] == "2.0.0"
    assert index["generations"]["1"]["archived"]
    assert run("validate")["ok"]
    assert not run("generate", "--apply")["changed"]
    git(generated, "add", "--", "CHANGELOG.md", "config/releases.yml", "changelog")
    git(generated, "-c", "user.name=Tests", "-c", "user.email=test@example.invalid",
        "commit", "-m", "📝 docs(changelog): archive the first major")
    (generated / "VERSION").write_text("3.0.0\n", encoding="utf-8")
    third = commit(generated, "✨ feat(core): introduce the third major")
    payload.write_text(payload.read_text(encoding="utf-8").replace("V2", "V3"), encoding="utf-8")
    run("record", "--input", payload)
    one = (generated / "changelog/CHANGELOG-V1.md").read_text(encoding="utf-8")
    two = (generated / "changelog/CHANGELOG-V2.md").read_text(encoding="utf-8")
    root = (generated / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "CHANGELOG-V2.md#version-2.0.0" in one and "../CHANGELOG.md#version-2.0.0" not in one
    assert "CHANGELOG-V1.md#version-1.0.0" in two and "../CHANGELOG.md#version-3.0.0" in two
    assert first in one and bump in two and third in root
    assert run("validate")["ok"]


@pytest.mark.parametrize(("bump", "nested"), [(None, False), ("1.1.0", False), (None, True)])
def test_no_ff_merge_keeps_target_and_each_origin(generated, invoke, bump, nested):
    def run(*args, **kwargs):
        return invoke("--project", generated, "changelog", *args, **kwargs)

    path = generated / "config/releases.yml"
    rendered = generated / "CHANGELOG.md"
    log_args = [str(path.relative_to(generated)).replace("\\", "/"), "CHANGELOG.md"]
    g = ("-c", "user.name=Tests", "-c", "user.email=test@example.invalid")

    def integrate(branch, *, rewrite=False):
        git(generated, *g, "merge", "--no-ff", "--no-commit", "-X", "ours", branch)
        git(generated, "restore", "--source=HEAD", "--staged", "--worktree", "--", *log_args)
        if rewrite:
            (generated / "feature.txt").write_text("Edited during merge", encoding="utf-8")
        return commit(generated, "🔀 merge(core): integrate the feature")

    def cover():
        data = read_yaml(path)
        for item in run("missing", code=1)["missing"]:
            markdown = entry(item).split("\n", 1)[1]
            if item["sha"] in {a, b}:
                markdown += "\n#### Références et traçabilité\n\n- [Référence 1](<feature.txt>)\n"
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
    git(generated, "config", "remote.origin.url", "https://github.com/example/project.git")
    write_log(generated, run("scan", code=1))
    run("migrate", "--timeline", "--apply")
    data = read_yaml(path)
    data["target"] = "2.0.0"
    data["versions"]["2.0.0"] = {"status": "planned"}
    path.write_text(release_ledger.serialize(data), encoding="utf-8")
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
    compact = run("merge", "--source", "feature/example", "--target", "main", "--compact")
    assert compact == {"ok": True, "changed": False, "commits": len(preview["commits"]), "duplicate_lines": 1}
    assert run("merge", "--commit", "absent-ref", "--compact", code=1) == {
        "ok": False, "issues": [{"code": "commit-unavailable", "field": "commit"}]}
    if nested:
        assert len(preview["changes"]) == 51
    assert (path.read_bytes(), rendered.read_bytes()) == before
    if not nested and not bump:
        git(generated, "switch", "-c", "review-merge")
        altered = integrate("feature/example", rewrite=True)
        result = run("merge", "--commit", altered, "--apply", "--compact", code=1)
        assert result["issues"] == [{"code": "merge-content-needs-review", "paths": ["feature.txt"]}]
        assert (path.read_bytes(), rendered.read_bytes()) == before
        git(generated, "switch", "main")
    sha = integrate("feature/example")
    git(generated, "branch", "-d", "feature/example")
    if not nested and not bump:
        original = path.read_bytes()
        data = read_yaml(path)
        data["versions"][data["target"]]["summary"] = ["Résumé remplacé pendant le merge."]
        path.write_text(release_ledger.serialize(data), encoding="utf-8")
        assert not run("merge", "--commit", sha, "--apply", code=1)["ok"]
        path.write_bytes(original)
    assert run("merge", "--commit", sha, "--compact")["would_change"]
    assert run("merge", "--commit", sha, "--apply")["changed"]
    assert not run("merge", "--commit", sha, "--compact")["would_change"]
    assert not run("merge", "--commit", sha, "--apply")["changed"]
    assert run("validate")["ok"]
    result = rendered.read_text(encoding="utf-8")
    assert result.count("- [feature](<feature.txt>)") == 1
    migrated = run("normalize-references", "--apply")
    assert migrated["references_migrated"] == 2
    assert not run("generate", "--apply")["changed"]
    assert not run("normalize-references")["would_change"]
    assert result.index(sha) < result.index(direct)
    if bump:
        assert f"**Version actuelle : [V{bump}](#version-{bump})**" in result
        assert result.count(f"## 🔖 VERSION {bump}") == 1
    assert f"<!-- blueprint:commit {a} -->" not in result
    assert all(f"`{oid[:12]}`" in result for oid in (a, b))
    assert all(f"https://github.com/example/project/commit/{oid}" in result for oid in (a, b))
    git(generated, "config", "--unset", "remote.origin.url")
    assert run("validate")["ok"]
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


def test_record_needs_only_semantics_and_is_atomic_on_error(generated, invoke, tmp_path, monkeypatch):
    def run(*args, **kwargs):
        return invoke("--project", generated, "changelog", *args, **kwargs)

    configure(generated, version={"format": "text", "path": "VERSION"})
    (generated / "VERSION").write_text("1.2.0\n", encoding="utf-8")
    oid = commit(generated, "✨ feat(core): establish the product")
    run("migrate", "--timeline", "--apply")
    payload = tmp_path / "entry.json"
    contents = {"summary": "Ajoute le produit.", "changes": [
        {"type": "feat", "scopes": ["core"], "description": "Créer le catalogue."},
        {"type": "test", "scopes": ["core"], "description": "Vérifier le catalogue."}]}
    payload.write_text(json.dumps(contents | {"references": ["missing.md"]}), encoding="utf-8")
    ledger_path = generated / "config/releases.yml"
    view = generated / "CHANGELOG.md"
    before = ledger_path.read_bytes(), view.read_bytes()
    monkeypatch.setattr("sys.stdin", io.StringIO("{}"))
    assert run("record", "--input", "-", code=1)["issues"] == [
        {"code": "schema-required", "field": "summary"},
        {"code": "schema-required", "field": "changes"},
    ]
    invalid = run("record", "--input", payload, code=1)
    assert invalid["issues"][0]["field"] == "references[0]"
    assert (ledger_path.read_bytes(), view.read_bytes()) == before
    payload.write_text(json.dumps(contents | {"summary": changelog.END}), encoding="utf-8")
    invalid = run("record", "--input", payload, code=1)
    assert invalid["issues"][0]["field"] == "summary"
    assert (ledger_path.read_bytes(), view.read_bytes()) == before
    (generated / "guide [été] (2)#1.md").write_text("# Étape finale\n", encoding="utf-8")
    contents["references"] = ["guide [été] (2)%231.md#étape-finale"] * 2
    payload.write_text(json.dumps(contents), encoding="utf-8")
    assert run("record", "--input", payload, "--commit", "absent-ref", code=1)["issues"] == [
        {"code": "commit-unavailable", "field": "commit"}]
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(contents)))
    preview = run("record", "--input", "-", "--dry-run")
    assert preview["commit"] == oid and preview["dry_run"]
    assert (ledger_path.read_bytes(), view.read_bytes()) == before
    assert run("record", "--input", payload) == {"ok": True, "commit": oid}
    assert run("record", "--input", payload) == {"ok": True, "commit": oid}
    text = view.read_text(encoding="utf-8")
    assert "✨ feat(core): establish the product" in text
    assert "✅ test(core): Vérifier le catalogue." in text
    assert text.count(
        r"- [guide \[été\] (2)#1](<guide%20%5B%C3%A9t%C3%A9%5D%20%282%29%231.md#étape-finale>)"
    ) == 1
    assert run("index")["reference_details"][oid][0]["path"] == "guide [été] (2)#1.md"
    assert "· Version : [V1.2.0](#version-1.2.0)" in text
    assert run("validate")["ok"]


def test_version_navigation_keeps_jump_and_repeated_version_anchors_stable():
    shas = [str(n) * 40 for n in range(1, 7)]
    states = dict(zip(shas, ["1.0.0", "1.1.0", "1.1.4", "3.0.0", "1.1.4", None]))
    data = {"entries": dict.fromkeys(shas)}

    def lookup(sha):
        return states[sha], "known" if states[sha] else "unknown"

    attribution, periods = release_ledger.version_navigation(data, release_ledger.positions(shas), lookup)
    assert [row["value"] for row in periods] == ["1.0.0", "1.1.0", "1.1.4", "3.0.0", "1.1.4"]
    assert attribution[shas[-1]] is None
    before = release_ledger.version_navigation(data, release_ledger.positions(shas[:4]), lookup)[1]
    assert before == periods[:4]
    assert len({row["anchor"] for row in periods}) == len(periods)


def test_undocumented_old_period_keeps_its_place(generated):
    project = Project.load(generated)
    rules = git_standard.policy(project)
    first, second = "1" * 40, "2" * 40
    data = {"timeline": True, "entries": {second: {"markdown": "### Nouveau\n\nDate : 2026-01-01\n"}}}
    rendered = release_ledger.render_history(project, rules, data, release_ledger.positions([first, second]),
                                             read_version=lambda sha: ("1.0.0" if sha == first else "2.0.0", "known"))
    assert rendered.index('<a id="version-2.0.0">') < rendered.index('<a id="version-1.0.0">')


def test_navigation_does_not_target_the_document_title(generated):
    project = Project.load(generated)
    rules = git_standard.policy(project)
    sha = "1" * 40
    data = {"timeline": True, "native_navigation": True, "title": "Version 1.2.0", "entries": {}}
    text = release_ledger.render_history(project, rules, data, {sha: 0}, read_version=lambda _: ("1.2.0", "known"))
    assert text.startswith("# Version 1.2.0\n")
    assert "**Version actuelle : [V1.2.0](#version-120-cycle-1)**" in text
    assert "Sommaire des versions" not in text
    assert "## Version 1.2.0 (cycle 1)" in text


def test_normalize_adds_native_navigation_and_preserves_legacy_aliases(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, "changelog", *args, **kwargs)

    configure(generated, version={"format": "text", "path": "VERSION"})
    for version in ("1.1.11", "1.11.1"):
        (generated / "VERSION").write_text(version + "\n", encoding="utf-8")
        commit(generated, "✨ feat(core): establish version " + version)
    run("migrate", "--timeline", "--apply")
    view = generated / "CHANGELOG.md"
    original = view.read_bytes()
    assert run("normalize", "--dry-run")["would_change"]
    assert view.read_bytes() == original
    assert run("normalize", "--apply")["changed"]
    text = view.read_text(encoding="utf-8")
    native = changelog.markdown_anchors(text.replace('<a id=', '<span id='))
    assert "[← Version précédente : V1.1.11](#version-1111)" in text
    assert "[Version suivante : V1.11.1 →](#version-1111-cycle-2)" in text
    assert "[V1.11.1](#version-1111-cycle-2)" in text
    assert {"version-1111", "version-1111-cycle-2"} <= native
    assert '<a id="version-1.11.1">' in text
    assert not run("normalize", "--apply")["changed"]
    assert not run("generate", "--apply")["changed"]


def test_push_rejects_ledger_only_merge_of_uncovered_changes(generated, invoke):
    configure(generated, version={"format": "text", "path": "VERSION"})
    (generated / "VERSION").write_text("1.0.0\n", encoding="utf-8")
    commit(generated, "✨ feat(core): establish the product")

    def run(*args, **kwargs):
        return invoke("--project", generated, "changelog", *args, **kwargs)

    write_log(generated, run("scan", code=1))
    run("migrate", "--timeline", "--apply")
    target = commit(generated, "📝 docs(changelog): adopt continuous history")
    git(generated, "switch", "-c", "net-zero")
    transient = generated / "transient.txt"
    transient.write_text("Change", encoding="utf-8")
    commit(generated, "✨ feat(core): introduce a transient change")
    transient.unlink()
    commit(generated, "🐛 fix(core): undo the transient change")
    git(generated, "switch", "main")
    git(generated, "-c", "user.name=Tests", "-c", "user.email=test@example.invalid",
        "merge", "--no-ff", "--no-commit", "net-zero")
    path = generated / "config/releases.yml"
    data = read_yaml(path)
    data["versions"]["2.0.0"] = {"status": "planned"}
    path.write_text(release_ledger.serialize(data), encoding="utf-8")
    merge = commit(generated, "🔀 merge(core): integrate net-zero changes")
    project = Project.load(generated)
    event = {"ref": "refs/heads/main", "before": target, "after": merge}
    report, _ = release.analyze_event(project, git_standard.policy(project), event)
    assert not report["ok"]
    assert [row["sha"] for row in report["coverage"]["missing"]] == [merge]
