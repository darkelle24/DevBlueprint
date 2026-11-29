"""Git behavior verified on real, disposable repositories."""

import json
import os
import sys
from pathlib import Path

import pytest

from devblueprint import changelog, git_standard, vscode_git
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
        heading = f"## 🔖 VERSION {item['version']}\n\n**Changement de version : {item['previous_version']} → {item['version']}**"
    else:
        heading = f"### {item['emoji'] or '🔧'} {title}"
    breaking = "\n\n**Breaking**\n\n- Les utilisateurs doivent migrer." if item["breaking"] else ""
    reference = f"\x60{sha[:12]}\x60"
    if item["commit_link"]:
        reference = f"[{reference}]({item['commit_link']})"
    return (f"<!-- blueprint:commit {sha} -->\n{heading}\n\nDate : {item['date']}\nCommit : {reference}\n\n"
            f"**Changements**\n\n- Décrit une modification de la fixture.\n\n**Impact**\n\n"
            f"Les utilisateurs peuvent vérifier ce changement.{breaking}\n\n")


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
                  "--description", "Gérer l’été", "--breaking-note", "Migrer", "--openspec", "git-standard")
    assert drafted["ok"] and drafted["breaking"]
    assert drafted["message"].startswith("💥 feat(cli):")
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
    assert scan["missing"][2]["parents"] == [test_sha, side]
    assert scan["missing"][3]["version_changed"] and scan["missing"][3]["previous_version"] == "1.0.0"
    assert "credential-never-repeat" not in str(scan) and "fixture-secret-never-repeat" not in str(scan)
    prompt = run("changelog", "prompt", "--limit", "3")["prompt"]
    assert f"## {merge}" in prompt and f"## {bump}" not in prompt
    assert f"git diff --find-renames {test_sha} {merge}" in prompt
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
    ack = [part for item in ("tests", "migrations", "notes", "approval") for part in ("--ack", item)]
    assert run("release", "check", *ack)["suggested_local_tag"] == "v1.1.0"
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
    assert {"duplicate-sha", "invalid-marker", "sha-outside-first-parent"} <= {issue["code"] for issue in issues}
    atomic_write(log, "# Journal\n")
    configure(generated, changelog={"start_after": child})
    git(generated, "reset", "--soft", root)
    assert "rewritten" in run("changelog", "scan", code=1)["error"]
    shallow = tmp_path / "shallow"
    git(tmp_path, "clone", "--depth", "1", generated.resolve().as_uri(), str(shallow))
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


def test_copier_contributes_git_settings_and_jsonc_merge(generated, invoke):
    run = run_for(invoke, generated)
    settings = generated / ".vscode/settings.json"
    tasks = generated / ".vscode/tasks.json"
    policy = generated / "config/git.yml"
    assert policy.exists() and (generated / ".github/workflows/git-standard.yml").exists()
    assert json.loads(settings.read_text())[vscode_git.COPILOT] == [{"file": ".blueprint/instructions/git/commit.md"}]
    assert vscode_git.LABELS <= {item["label"] for item in json.loads(tasks.read_text())["tasks"]}
    raw = '{\n  // team setting\n  "editor.tabSize": 7,\n  "' + vscode_git.COPILOT + '": [{"text":"Team instruction"},],\n}\n'
    atomic_write(settings, raw)
    atomic_write(tasks, '{"version":"2.0.0","tasks":[{"label":"Custom","type":"process","command":"team"}]}\n')
    assert run("vscode", "git", "--plan")["files"] == [".vscode/settings.json", ".vscode/tasks.json"]
    assert settings.read_text() == raw
    assert run("vscode", "git")["ok"]
    contents = settings.read_text()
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


def test_main_checkout_installs_same_git_standard(invoke):
    checkout = Path(__file__).resolve().parents[3]
    for name in (
        ".blueprint/git/defaults.yml", ".blueprint/git/gitmojis.json", ".blueprint/schemas/git.schema.json",
        ".blueprint/instructions/git/commit.md", ".github/workflows/git-standard.yml",
    ):
        assert (checkout / name).read_bytes() == (checkout / "code/template" / name).read_bytes()
    assert invoke("--project", checkout, "vscode", "git", "--plan")["files"] == []
    assert invoke("--project", checkout, "git", "validate")["ok"]
