"""Git behavior verified on real, disposable repositories."""

import hashlib
import json
import os
import sys
from pathlib import Path

import pytest

from devblueprint import git_standard, vscode_git
from devblueprint.core import Project, atomic_write, git, read_yaml, yaml_text


def configure(root, **values):
    path = root / "config/git.yml"
    atomic_write(path, yaml_text(read_yaml(path) | values))


def commit(root, message, *, author="author@example.invalid"):
    git(root, "add", "-A")
    git(root, "-c", "user.name=Git Standard", "-c", f"user.email={author}", "-c", "commit.gpgsign=false",
        "commit", "-m", message)
    return git(root, "rev-parse", "HEAD")


def run_for(invoke, generated):
    return lambda *args, **kwargs: invoke("--project", generated, *args, **kwargs)


def entry(item, *, title="Décrit le changement observé"):
    sha = item["sha"]
    if item["version_changed"]:
        heading = (f"---\n\n## 🔖 VERSION {item['version']}\n\n"
                   f"**Changement de version : {item['previous_version']} → {item['version']}**")
    else:
        bang = "!" if item["breaking"] else ""
        heading = f"### {item['emoji'] or '🔧'} {item['type'] or 'chore'}(fixture){bang}: {title}"
    breaking = "\n\n#### Compatibilité et migration\n\nLes utilisateurs doivent migrer." if item["breaking"] else ""
    reference = f"\x60{sha[:12]}\x60"
    if item["commit_link"]:
        reference = f"[{reference}]({item['commit_link']})"
    summary = ("\n\n### Résumé de la version\n\n- ✨ feat(fixture): Résume la période complète."
               if item["version_changed"] else "")
    return (f"<!-- blueprint:commit {sha} -->\n{heading}\n\nDate : {item['date']}\nCommit : {reference}\n\n"
            f"#### Résumé\n\nLes utilisateurs peuvent vérifier ce changement.\n\n"
            f"#### 🔧 Configuration\n\n- 🔧 chore(fixture, tests), ✅ test(fixture): Décrit la fixture."
            f"{breaking}{summary}\n\n")


def write_log(project, report):
    log = project / report["path"]
    items = {item["sha"]: item for item in report["missing"] + report["documented"]}
    atomic_write(log, "# Journal\n\n" + "".join(entry(items[sha]) for sha in reversed(report["integrated"]) if sha in items)
                 + "<!-- blueprint:end -->\n")


ACK = [part for item in ("tests", "migrations", "notes", "approval") for part in ("--ack", item)]


@pytest.mark.parametrize("subject,issue", [
    ("feat(cli): absent", "expected-gitmoji-conventional-subject"),
    ("🥑 feat(cli): invalide", "unknown-unicode-gitmoji"),
    ("✨ nope(cli): invalide", "commit-type-not-allowed"),
    ("🐛 feat(cli): invalide", "gitmoji-type-mismatch"),
    ("✨ feat(other): invalide", "scope-not-allowed-or-missing"),
    ("✨ feat: absent", "scope-not-allowed-or-missing"),
    ("💥 feat(cli): explicite", "breaking-gitmoji-requires-breaking-marker"),
])
def test_commit_validation(generated, invoke, tmp_path, subject, issue):
    configure(generated, scopes=["cli"], scope_required=True)
    message = tmp_path / "message"
    atomic_write(message, subject)
    result = run_for(invoke, generated)("git", "validate", "--message-file", message, code=1)
    assert issue in result["issues"]


def test_unicode_breaks_and_bot_context(generated, invoke, tmp_path):
    run = run_for(invoke, generated)
    configure(generated, automatic=[{"email": "bot@example.invalid", "subjects": ["Automated update"]}])
    drafted = run("git", "commit-message", "--type", "feat", "--scope", "cli", "--emoji", "💥",
                  "--description", "Gérer l’été", "--breaking-note", "Migrer")
    assert drafted["ok"] and drafted["breaking"]
    assert drafted["message"].startswith("💥 feat(cli)!:")
    assert run("git", "commit-message", "--type", "build", "--emoji", "🐳", "--description",
               "Build image", "--conventional")["message"] == "build: Build image"
    path = tmp_path / "message"
    atomic_write(path, "🐛 fix(cli): Fix issue\nBREAKING CHANGE: misplaced")
    assert "invalid-breaking-footer" in run("git", "validate", "--message-file", path, code=1)["issues"]
    atomic_write(path, "⚡ perf: Faster")
    assert run("git", "validate", "--message-file", path)["ok"]
    atomic_write(path, "Merge branch 'topic'")
    assert not run("git", "validate", "--message-file", path, code=1)["ok"]
    commit(generated, "Automated update", author="bot@example.invalid")
    assert run("git", "validate")["checked"] == 1


def test_multiple_scopes_and_extended_catalog(generated, invoke):
    run = run_for(invoke, generated)
    assert "scope-not-allowed-or-missing" in run(
        "git", "commit-message", "--type", "fix", "--scope", "cli, config", "--description", "Example", code=1,
    )["issues"]
    configure(generated, multiple_scopes=True, scopes=["cli", "config"])
    assert run("git", "commit-message", "--type", "fix", "--emoji", "🩹", "--scope", "cli, config",
               "--description", "Example")["ok"]
    assert not run("git", "commit-message", "--type", "fix", "--scope", "cli, cli", "--description", "Example", code=1)["ok"]


def test_real_hook_install_reject_validates_and_uninstalls(generated, invoke, monkeypatch, tmp_path):
    run = run_for(invoke, generated)
    path = generated / ".git/hooks/commit-msg"
    path.parent.mkdir(exist_ok=True)
    atomic_write(path, "#!/bin/sh\nexit 0\n")
    assert "already belongs" in run("git", "hooks", "install", code=1)["error"]
    assert "exit 0" in path.read_text()
    path.unlink()
    git(generated, "config", "core.hooksPath", ".hooks")
    assert "core.hooksPath" in run("git", "hooks", "install", code=1)["error"]
    git(generated, "config", "--unset", "core.hooksPath")
    assert run("git", "hooks", "install", "--plan")["would_change"] and not path.exists()
    assert run("git", "hooks", "install")["changed"]
    assert not run("git", "hooks", "install")["changed"]
    binary = tmp_path / "bin"
    binary.mkdir()
    wrapper = binary / "blueprint"
    atomic_write(wrapper, f'#!/bin/sh\nexec "{Path(sys.executable).as_posix()}" -m devblueprint "$@"\n')
    wrapper.chmod(0o755)
    monkeypatch.setenv("PATH", str(binary) + os.pathsep + os.environ["PATH"])
    git(generated, "add", "-A")
    args = ("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m")
    assert git_standard.query(generated, *args, "no convention").returncode != 0
    bad = "💥 feat: Introduce rupture\n\nBREAKING CHANGE: Transition required\n# This line remains under whitespace cleanup"
    assert git_standard.query(generated, *args, bad).returncode != 0
    result = git_standard.query(generated, *args, "✨ feat: Add café")
    assert result.returncode == 0, result.stdout + result.stderr
    atomic_write(generated / "reader.md", "[Page](docs/untracked.md)\n")
    atomic_write(generated / "docs/untracked.md", "# Page\n")
    git(generated, "add", "reader.md")
    before = git(generated, "write-tree")
    result = git_standard.query(generated, *args, "📝 docs: link page")
    assert result.returncode != 0 and "untracked.md" in result.stdout + result.stderr
    assert git(generated, "write-tree") == before
    assert run("git", "hooks", "uninstall")["changed"] and not path.exists()


def test_event_merge_version_and_repair_genuine_history(generated, invoke, tmp_path):
    run = run_for(invoke, generated)
    configure(generated, version={"format": "text", "path": "VERSION"})
    atomic_write(generated / "VERSION", "1.0.0\n")
    git(generated, "remote", "add", "origin", "https://credential-never-repeat@github.com/test-owner/test-repo.git")
    root = commit(generated, "🔧 chore: Create example")
    atomic_write(generated / "code/test.txt", "test")
    test_sha = commit(generated, "✅ test: Add a fixture")
    git(generated, "checkout", "-b", "topic")
    atomic_write(generated / "code/topic.txt", "fixture-secret-never-repeat")
    side = commit(generated, "✨ feat: Add scope")
    for filename, text in {
        "feature.txt": "new workflow", "bugs.txt": "two independent fixes", "refactor.txt": "simpler design",
        "performance.txt": "improved cache", "config.txt": "new configuration", "dependencies.txt": "a version",
        "documentation.txt": "document the workflow", "test_feature.txt": "checks",
    }.items():
        atomic_write(generated / "code" / filename, text)
    side_tip = commit(generated, "♻️ refactor: Finish integration")
    git(generated, "checkout", "main")
    git(generated, "-c", "user.name=Merge", "-c", "user.email=merge@example.invalid",
        "merge", "--no-ff", "-m", "Merge branch 'topic'", "topic")
    merge = git(generated, "rev-parse", "HEAD")
    atomic_write(generated / "VERSION", "1.1.0\n")
    bump = commit(generated, "🔖 release: Set version")
    atomic_write(generated / "docs/example.md", "# Example\n")
    docs = commit(generated, "📝 docs: Explain examples")

    scan = run("changelog", "scan", code=1)
    assert [item["sha"] for item in scan["missing"]] == [root, test_sha, merge, bump, docs]
    assert scan["missing"][2]["parents"] == [test_sha, side_tip]
    assert scan["missing"][3]["version_changed"] and scan["missing"][3]["previous_version"] == "1.0.0"
    assert "credential-never-repeat" not in str(scan) and "fixture-secret-never-repeat" not in str(scan)
    prompt = run("changelog", "prompt", "--limit", "3")["prompt"]
    assert f"## {merge}" in prompt and f"## {bump}" not in prompt
    assert f"git diff --find-renames {test_sha} {merge}" in prompt
    assert side not in scan["integrated"]
    diff = git(generated, "diff", "--name-only", test_sha, merge)
    assert {"code/" + name for name in ("feature.txt", "bugs.txt", "refactor.txt", "performance.txt",
                                         "config.txt", "dependencies.txt", "documentation.txt", "test_feature.txt")} <= set(diff.splitlines())
    version_prompt = run("changelog", "prompt", "--from", bump, "--agent", "hermes")["prompt"]
    assert "Agent hermes" in version_prompt and f"git log --first-parent --reverse {bump}" in version_prompt
    assert scan["missing"][3]["version_range"]["count"] == 4
    assert "Brouillon de travail" in run("changelog", "draft", "--limit", "1")["prompt"]
    assert "fixture-secret-never-repeat" not in prompt and "credential-never-repeat" not in prompt

    event = tmp_path / "push-event.json"
    atomic_write(event, json.dumps({"ref": "refs/heads/main", "before": root, "after": docs}))
    ci = run("git", "ci", "--event-file", event)
    assert ci["status"] == "changelog-incomplete" and ci["commits"]["checked"] == 4
    assert ci["coverage"]["integrated"] == [test_sha, merge, bump, docs]
    assert (generated / "artifacts/git/changelog-prompt.md").is_file()
    assert not run("release", "plan")["ready"]
    assert not run("release", "check", code=1)["ready"]

    log = generated / "CHANGELOG.md"
    historical = "\n## Anciennes versions\n\n- Un historique antérieur.\n"
    blocks = "".join(entry(item) for item in reversed(scan["missing"]))
    atomic_write(log, "# Journal\n\n" + blocks + "<!-- blueprint:end -->\n" + historical)
    assert run("changelog", "validate")["ok"]
    atomic_write(log, log.read_text(encoding="utf-8").replace("<!-- blueprint:end -->", ""))
    assert {"code": "missing-end-marker"} in run("changelog", "validate", code=1)["issues"]
    atomic_write(log, "# Journal\n\n" + blocks + "<!-- blueprint:end -->\n" + historical)
    maintenance = commit(generated, "📝 docs(changelog): Document the main history")
    assert run("changelog", "validate")["exempt"] == [maintenance]
    assert historical in log.read_text(encoding="utf-8")
    result = run("release", "check", *ACK, code=1)
    assert result["suggested_local_tag"] == "v1.1.0"
    assert not next(check for check in result["checks"] if check["check"] == "independent-audit")["ok"]
    review = run("changelog", "review-prompt", "--version", "1.1.0")["prompt"]
    assert f"## {merge}" in review and f"## {docs}" not in review

    # A merge can contain a breaking change without a breaking marker in its Git subject.
    text = log.read_text(encoding="utf-8")
    merge_entry = entry(scan["missing"][2])
    rupture = "\n#### 💥 Ruptures\n\n- 💥 feat(fixture)!: Les consommateurs doivent migrer.\n"
    atomic_write(log, text.replace(merge_entry, merge_entry + rupture + "\n"))
    assert {"sha": merge, "code": "missing-breaking-description"} in run("changelog", "validate", code=1)["issues"]
    migration = "\n#### Compatibilité et migration\n\n**BREAKING CHANGE** Remplacer la configuration historique.\n\n"
    atomic_write(log, text.replace(merge_entry, merge_entry + rupture + migration))
    assert run("changelog", "validate")["ok"]
    assert not git(generated, "tag", "--list")

    atomic_write(log, log.read_text(encoding="utf-8").replace("## 🔖 VERSION 1.1.0", "### 🔖 Version"))
    errors = run("changelog", "validate", code=1)["issues"]
    assert {"sha": bump, "code": "missing-or-incorrect-version-separator"} in errors


def test_squash_rebase_and_changelog_only_merge(generated, invoke):
    run = run_for(invoke, generated)
    root = commit(generated, "🔧 chore: Set initial structure")
    git(generated, "checkout", "-b", "squash")
    atomic_write(generated / "code/squash.txt", "feature")
    original = commit(generated, "✨ feat: Branch-only change")
    git(generated, "checkout", "main")
    git(generated, "merge", "--squash", "squash")
    squash = commit(generated, "✨ feat: Ship a squash")
    git(generated, "checkout", "-b", "rebase")
    atomic_write(generated / "code/rebase.txt", "feature")
    before_rebase = commit(generated, "♻️ refactor: Align code")
    git(generated, "checkout", "main")
    atomic_write(generated / "code/main.txt", "feature")
    direct = commit(generated, "📝 docs: Add context")
    git(generated, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "rebase", "main", "rebase")
    rebased = git(generated, "rev-parse", "HEAD")
    git(generated, "checkout", "main")
    git(generated, "merge", "--ff-only", "rebase")
    git(generated, "checkout", "-b", "maint")
    atomic_write(generated / "CHANGELOG.md", "# Journal amélioré\n")
    commit(generated, "📝 docs(changelog): Record old entries")
    git(generated, "checkout", "main")
    git(generated, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
        "merge", "--no-ff", "-m", "Merge branch 'maint'", "maint")
    merge = git(generated, "rev-parse", "HEAD")
    report = run("changelog", "scan", code=1)
    assert [row["sha"] for row in report["missing"]] == [root, squash, direct, rebased]
    assert report["exempt"] == [merge]
    assert original not in report["integrated"] and before_rebase not in report["integrated"]
    atomic_write(generated / "code/extra.txt", "change")
    atomic_write(generated / "CHANGELOG.md", "# Journal\n")
    mixed = commit(generated, "📝 docs(changelog): Modify other files too")
    assert mixed in [row["sha"] for row in run("changelog", "scan", code=1)["missing"]]


def test_history_errors_and_non_product_updates(generated, invoke, tmp_path):
    run = run_for(invoke, generated)
    configure(generated, version={"format": "json", "path": "package.json", "key": "version"})
    atomic_write(generated / "package.json", '{"version":"0.1.0"}')
    root = commit(generated, "🔧 chore: Start repository")
    atomic_write(generated / ".blueprint/VERSION", "0.1.5\n")
    child = commit(generated, "🔧 chore: Refresh DevBlueprint")
    result = run("changelog", "diff", child)
    assert not result["version_changed"] and result["version"] == "0.1.0"
    report = run("changelog", "scan", code=1)
    log = generated / "CHANGELOG.md"
    root_entry = entry(report["missing"][0])
    atomic_write(log, "# Journal\n\n" + root_entry + root_entry
                 + "<!-- blueprint:commit 1234 -->\n<!-- blueprint:commit " + "a" * 40 + " -->\n")
    issues = run("changelog", "validate", code=1)["issues"]
    assert {"duplicate-sha", "invalid-marker", "sha-unavailable"} <= {issue["code"] for issue in issues}
    atomic_write(log, "# Journal\n")
    configure(generated, changelog={"start_after": child})
    git(generated, "reset", "--soft", root)
    assert "rewritten" in run("changelog", "scan", code=1)["error"]
    shallow = tmp_path / "shallow"
    git(tmp_path, "clone", "--no-local", "--depth", "1", str(generated), str(shallow))
    assert git(shallow, "rev-parse", "--is-shallow-repository") == "true"
    assert "Shallow" in invoke("--project", shallow, "changelog", "scan", code=1)["error"]


def test_pull_request_title_and_forced_event(generated, invoke, tmp_path):
    run = run_for(invoke, generated)
    configure(generated, openspec="required")
    base = commit(generated, "🔧 chore: Initialize\n\nOpenSpec: git-standard")
    git(generated, "checkout", "-b", "topic")
    configure(generated, validate_pr_title=False)
    atomic_write(generated / "code/topic.txt", "new")
    head = commit(generated, "✨ feat: Add topic\n\nOpenSpec: git-standard")
    git(generated, "checkout", "main")
    event = tmp_path / "pr.json"
    payload = {"pull_request": {"base": {"ref": "main", "sha": base}, "head": {"sha": head}, "title": "invalid"}}
    atomic_write(event, json.dumps(payload))
    assert not run("git", "ci", "--event-file", event, code=1)["title"]["ok"]
    payload["pull_request"]["title"] = "✨ feat: Squash topic"
    atomic_write(event, json.dumps(payload))
    assert run("git", "ci", "--event-file", event)["commits"]["checked"] == 1
    clean = tmp_path / "reports"
    clean.mkdir()
    assert run("git", "ci", "--event-file", event, "--output", clean)["ok"]
    assert sorted(x.name for x in clean.iterdir()) == ["changelog-prompt.md", "git-report.json"]
    assert "empty" in run("git", "ci", "--event-file", event, "--output", clean, code=1)["error"]
    atomic_write(event, json.dumps({"ref": "refs/heads/main", "before": base, "after": head, "forced": True}))
    forced = run("git", "ci", "--event-file", event, code=1)
    assert forced["status"] == "history-or-event-error"
    atomic_write(event, '{"inputs": null}')
    dispatch = run("git", "ci", "--event-file", event, "--event-name", "workflow_dispatch",
                   "--event-ref", "refs/heads/main")
    assert dispatch["event"] == "workflow_dispatch" and dispatch["coverage"]["head"] == base


def test_archived_references_and_destructive_maintenance(generated, invoke):
    run = run_for(invoke, generated)
    tasks = generated / "openspec/changes/archive/2026-change/tasks.md"
    tasks.parent.mkdir(parents=True)
    atomic_write(tasks, "# Tâches du changement\n")
    before = commit(generated, "📝 docs: Add archived specification")
    report = run("changelog", "scan", code=1)
    log = generated / "CHANGELOG.md"
    reference = "#### Références et traçabilité\n\n- [Tâches](openspec/changes/archive/2026-change/tasks.md#tâches-du-changement)\n"
    original = "# Journal\n\n" + entry(report["missing"][0]) + reference + "\n<!-- blueprint:end -->\n\n## Anciennes versions\n"
    atomic_write(log, original.replace("#tâches-du-changement", "#absente"))
    assert {"code": "invalid-reference", "sha": before} in run("changelog", "validate", code=1)["issues"]
    atomic_write(log, original)
    assert run("changelog", "validate")["ok"]
    commit(generated, "📝 docs(changelog): Add archived references")
    original = original.replace("Les utilisateurs peuvent vérifier ce changement.", "Le rapport clarifie la traçabilité.")
    atomic_write(log, original)
    correction = commit(generated, "📝 docs(changelog): Clarify traceability\n\nChangelog-Correction: Summarize the archive link")
    assert correction in run("changelog", "validate")["exempt"]
    atomic_write(log, "# Journal\n\n<!-- blueprint:end -->\n")
    destructive = commit(generated, "📝 docs(changelog): Delete history")
    damaged = run("changelog", "validate", code=1)
    assert {"code": "maintenance-altered-history", "sha": destructive} in damaged["issues"]
    assert destructive not in damaged["exempt"]
    atomic_write(log, original.replace(f"<!-- blueprint:commit {before} -->", entry(damaged["missing"][-1])
                                       + f"<!-- blueprint:commit {before} -->"))
    assert run("changelog", "validate")["ok"]


def test_ambiguous_short_sha_is_rejected(generated, invoke, tmp_path):
    run = run_for(invoke, generated)
    parent = commit(generated, "🔧 chore: Initialize collision fixture")
    tree = git(generated, "rev-parse", "HEAD^{tree}")
    algorithm = git(generated, "rev-parse", "--show-object-format")
    header = (f"tree {tree}\nparent {parent}\nauthor Fixture <test@example.invalid> 1735689600 +0000\n"
              "committer Fixture <test@example.invalid> 1735689600 +0000\n\n🐛 fix: Fixture ").encode()
    seen = {}
    for index in range(200_000):
        content = header + f"{index}\n".encode()
        digest = hashlib.new(algorithm, f"commit {len(content)}\0".encode() + content).hexdigest()
        prefix = digest[:7]
        if prefix in seen:
            break
        seen[prefix] = content
    else:
        pytest.fail("No collision found for the seven-character Git abbreviation")
    obj = tmp_path / "commit-object"
    objects = []
    for contents in (seen[prefix], content):
        obj.write_bytes(contents)
        objects.append(git(generated, "hash-object", "-t", "commit", "-w", str(obj)))
    sha, _ = objects
    git(generated, "update-ref", "refs/heads/main", sha, parent)
    report = run("changelog", "scan", code=1)
    write_log(generated, report)
    log = generated / "CHANGELOG.md"
    text = log.read_text(encoding="utf-8").replace(sha[:12] + "\x60", prefix + "\x60", 1)
    atomic_write(log, text)
    assert {"sha": sha, "code": "ambiguous-commit-reference"} in run("changelog", "validate", code=1)["issues"]


def test_version_summary_limit_and_multiple_version_ranges(generated, invoke):
    run = run_for(invoke, generated)
    configure(generated, version={"format": "pattern", "path": "project.godot",
                                  "key": r'^config/version="([^"]+)"$'})
    path = generated / "project.godot"
    atomic_write(path, '[application]\nconfig/version="1.0.0"\n')
    commit(generated, "🔧 chore: Initial version")
    atomic_write(path, '[application]\nconfig/version="1.1.0"\n')
    first = commit(generated, "🔖 release: First transition")
    atomic_write(path, '[application]\nconfig/version="1.2.0"\n')
    last = commit(generated, "🔖 release: Second transition")
    report = run("changelog", "scan", code=1)
    assert report["summary"]["missing_version_changes"] == 2
    assert report["missing"][-1]["version_range"] == {"after": first, "through": last, "count": 1}
    write_log(generated, report)
    path = generated / "CHANGELOG.md"
    summary = "- ✨ feat(fixture): Résume la période complète."
    atomic_write(path, path.read_text(encoding="utf-8").replace(summary, "\n".join([summary] * 6), 1))
    issues = run("changelog", "validate", code=1)["issues"]
    assert {"code": "invalid-version-summary-size", "sha": last} in issues


def audit_fixture(project, review_id, sha, *, findings=(), verdict="approved", independent=True,
                  supersedes=(), resolves=(), target="1.1.0", current="1.0.0", scope="release"):
    path = project / "docs/reviews" / f"{review_id.lower()}.md"
    path.parent.mkdir(exist_ok=True)
    metadata = {
        "schema_version": 1, "type": "review", "id": review_id, "title": f"Test fixture {review_id}",
        "summary": "Synthetic evidence for deterministic Git integration tests", "status": "implemented", "tags": [],
        "created_on": "2026-11-29", "evidence": ["Synthetic evidence only"],
        "relations": [{"type": "relates_to", "target": prior} for prior in supersedes],
        "extensions": {"audit": {
            "date": "2026-11-29", "scope": scope, "commit": sha, "current_version": current,
            "target_version": target, "reviewer": "Fixture", "independent": independent,
            "method": "Synthetic fixture", "requirements": ["Fixture requirement"], "tools": ["Git"],
            "checks": ["Fixture check"], "tests_executed": [], "tests_simulated": ["Synthetic evidence"],
            "tests_configured": [], "results": ["Synthetic result"], "limitations": ["No actual audit performed"],
            "recommendations": [], "conclusion": "Fixture conclusion", "verdict": verdict,
            "findings": [{"id": f"I{index}", "severity": severity, "description": "Fixture finding",
                          "evidence": ["Fixture evidence"]} for index, severity in enumerate(findings, 1)],
            "supersedes": list(supersedes), "resolves": list(resolves),
        }},
    }
    atomic_write(path, "---\n" + yaml_text(metadata) + f"---\n\n# Synthetic fixture {review_id}\n")
    return path


def test_release_preflight_counter_audit_version_only_and_stale(generated, invoke):
    run = run_for(invoke, generated)
    configure(generated, version={"format": "text", "path": "VERSION",
                                  "secondary": [{"format": "json", "path": "package.json", "key": "version"}]})
    version = generated / "VERSION"
    package = generated / "package.json"
    atomic_write(version, "1.0.0\n")
    atomic_write(package, '{"version":"1.0.0","private":true}\n')
    original = commit(generated, "🔧 chore: Initialize candidate")
    assert not run("release", "check", "--version", "1.1.0", *ACK, code=1)["ready"]
    assert "Agent hermes" in run("release", "prompt", "--version", "1.1.0", "--agent", "hermes")["prompt"]
    assert "session indépendante" in run("audit", "prompt", "--scope", "security")["prompt"]
    initial = audit_fixture(generated, "REV-001", original, verdict="blocked", findings=("P0", "P1"))
    commit(generated, "📝 docs(audit): Preserve synthetic initial evidence")
    blocked = run("audit", "status", "--version", "1.1.0")
    assert blocked["blocking"] == ["REV-001#I1", "REV-001#I2"] and not blocked["approved"]
    assert "REV-001" in run("audit", "correction-prompt", "REV-001")["prompt"]
    atomic_write(generated / "code/fix.txt", "Synthetic correction\n")
    corrected = commit(generated, "🔒 fix: Close synthetic findings")
    audit_fixture(generated, "REV-002", corrected, findings=("P2",), supersedes=("REV-001",),
                  resolves=("REV-001#I1", "REV-001#I2"))
    commit(generated, "📝 docs(audit): Add synthetic counter-audit")
    write_log(generated, run("changelog", "scan", code=1))
    commit(generated, "📝 docs(changelog): Report candidate changes")
    assert run("release", "check", "--version", "1.1.0", *ACK)["phase"] == "pre-version"
    atomic_write(version, "1.1.0\n")
    atomic_write(package, '{"version":"1.1.0","private":true}\n')
    commit(generated, "🔖 release: Bump candidate")
    write_log(generated, run("changelog", "scan", code=1))
    commit(generated, "📝 docs(changelog): Report version change")
    assert run("release", "check", *ACK)["ready"]
    assert not git(generated, "tag", "--list")
    atomic_write(generated / "code/late.txt", "After review\n")
    commit(generated, "🐛 fix: Change code after audit")
    assert run("audit", "status", "--version", "1.1.0")["latest_state"] == "stale"
    initial_content = initial.read_bytes()
    initial.unlink()
    commit(generated, "📝 docs(audit): Delete initial evidence")
    assert "audit-history-altered" in {item["code"] for item in run("audit", "validate", code=1)["issues"]}
    initial.write_bytes(initial_content)
    current = commit(generated, "📝 docs(audit): Restore original report")
    assert run("audit", "validate")["ok"]
    audit_fixture(generated, "REV-003", current, supersedes=("REV-002",), current="1.1.0")
    commit(generated, "📝 docs(audit): Reaudit exact final code")
    write_log(generated, run("changelog", "scan", code=1))
    commit(generated, "📝 docs(changelog): Report subsequent changes")
    assert run("release", "check", *ACK)["ready"]


def test_release_rejects_invalid_uncommitted_and_non_independent_evidence(generated, invoke):
    run = run_for(invoke, generated)
    configure(generated, version={"format": "text", "path": "VERSION"}, release={"block_p2": True})
    atomic_write(generated / "VERSION", "1.0.0\n")
    candidate = commit(generated, "🔧 chore: Initialize candidate")
    audit_fixture(generated, "REV-001", candidate)
    readiness = run("release", "plan", "--version", "1.1.0")
    assert not next(item for item in readiness["checks"] if item["check"] == "independent-audit")["ok"]
    audit_fixture(generated, "REV-001", candidate, independent=False)
    audit_fixture(generated, "REV-002", "a" * 40, findings=("P2",), verdict="blocked")
    commit(generated, "📝 docs(audit): Add unsuitable fixtures")
    state = run("audit", "status", "--version", "1.1.0")
    assert not state["approved"] and state["reports"][-1]["state"] in {"wrong-history", "evidence-only"}
    audit_fixture(generated, "REV-003", candidate, findings=("P2",))
    assert not run("audit", "validate", "--version", "1.1.0", code=1)["ok"]


def test_scoped_audit_blockers_are_not_overridden_by_global_approval(generated, invoke):
    run = run_for(invoke, generated)
    configure(generated, version={"format": "text", "path": "VERSION"})
    atomic_write(generated / "VERSION", "1.0.0\n")
    candidate = commit(generated, "✨ feat(core): initial product")
    audit_fixture(generated, "REV-001", candidate, findings=("P1",), verdict="blocked", scope="architecture")
    audit_fixture(generated, "REV-002", candidate, scope="global")
    commit(generated, "📝 docs(audit): record test evidence")
    report = run("audit", "status", "--version", "1.1.0")
    assert "REV-001#I1" in report["blocking"] and not report["approved"]


def test_copier_contributes_git_settings_and_jsonc_merge(generated, invoke):
    run = run_for(invoke, generated)
    settings = generated / ".vscode/settings.json"
    tasks = generated / ".vscode/tasks.json"
    policy = generated / "config/git.yml"
    assert policy.exists() and (generated / ".github/workflows/git-standard.yml").exists()
    instructions = json.loads(settings.read_text(encoding="utf-8"))[vscode_git.COPILOT]
    assert instructions[0] == {"file": ".blueprint/instructions/git/commit.md"}
    assert any("approved release commit" in item.get("text", "") for item in instructions)
    assert vscode_git.LABELS <= {item["label"] for item in json.loads(tasks.read_text())["tasks"]}
    raw = '{\n  // team setting\n  "editor.tabSize": 7,\n  "' + vscode_git.COPILOT + '": [{"text":"Team instruction"},],\n}\n'
    atomic_write(settings, raw)
    atomic_write(tasks, '{"version":"2.0.0","tasks":[{"label":"Custom","type":"process","command":"team"}]}\n')
    assert run("vscode", "git", "--plan")["files"] == [".vscode/settings.json", ".vscode/tasks.json"]
    assert settings.read_text() == raw
    assert run("vscode", "git")["ok"]
    contents = settings.read_text(encoding="utf-8")
    assert "// team setting" in contents
    parsed = json.loads(vscode_git.mask(vscode_git.mask(contents), trailing=True))
    assert parsed["editor.tabSize"] == 7
    assert parsed[vscode_git.COPILOT][0] == {"text": "Team instruction"}
    assert {item["label"] for item in json.loads(tasks.read_text())["tasks"]} == vscode_git.LABELS | {"Custom"}
    assert run("vscode", "git")["files"] == []
    reserved = next(iter(vscode_git.LABELS))
    custom = json.dumps({"version": "2.0.0", "tasks": [{"label": reserved, "command": "custom"}]})
    atomic_write(tasks, custom)
    assert run("vscode", "git", code=1)["custom_task_conflicts"] == [reserved]
    assert tasks.read_text() == custom


def test_main_checkout_keeps_the_installed_git_standard(invoke, monkeypatch):
    from devblueprint.distribution import read_base, text_hash

    checkout = Path(__file__).resolve().parents[3]
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "safe.directory")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", checkout.as_posix())
    installed = read_base(Project.load(checkout))["files"]
    for name in (
        ".blueprint/git/defaults.yml", ".blueprint/git/gitmojis.json", ".blueprint/schemas/git.schema.json",
        ".blueprint/instructions/git/commit.md",
    ):
        assert text_hash((checkout / name).read_bytes()) == installed[name]["sha256"]
    workflow = ".github/workflows/git-standard.yml"
    assert (checkout / workflow).read_bytes() == (checkout / "code/template" / workflow).read_bytes()
    assert invoke("--project", checkout, "vscode", "git", "--plan")["files"] == []
    primary = git_standard.query(checkout, "show-ref", "--verify", "--quiet", "refs/heads/main")
    args = () if not primary.returncode else ("--head", "refs/remotes/origin/main")
    assert invoke("--project", checkout, "git", "validate", *args)["ok"]
