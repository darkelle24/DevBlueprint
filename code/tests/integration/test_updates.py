import shutil
from pathlib import Path

import pytest

from devblueprint.core import atomic_write, git, read_yaml, yaml_text
from conftest import commit


@pytest.fixture
def versioned_template(tmp_path, monkeypatch):
    from devblueprint import modules

    monkeypatch.setattr(modules, "__version__", "0.1.2")
    root = tmp_path / "source"
    root.mkdir()
    checkout = Path(__file__).resolve().parents[3]
    for name in ("copier.yml", "distribution.yml"):
        shutil.copyfile(checkout / name, root / name)
    shutil.copytree(checkout / "code/template", root / "template", ignore=shutil.ignore_patterns("__pycache__"))
    settings = root / "copier.yml"
    current_settings = settings.read_text(encoding="utf-8")
    atomic_write(settings, current_settings.replace("_subdirectory: code/template", "_subdirectory: template"))
    originals = {}
    for path in (".blueprint/VERSION", ".blueprint/manifest.yml", "blueprint.lock.yml"):
        file = root / "template" / path
        content = file.read_text(encoding="utf-8")
        if path == "blueprint.lock.yml":
            content = content.replace(">=1.0.0,<2.0.0", ">=0.1.0,<0.2.0")
        originals[path] = content.replace("1.0.0", "0.1.1", 1)
        atomic_write(file, originals[path].replace("0.1.1", "0.1.0"))
    git(root, "init", "--quiet")
    commit(root, "Fixture V0.1.0")
    git(root, "tag", "v0.1.0")
    (root / "code").mkdir()
    (root / "template").rename(root / "code/template")
    atomic_write(settings, current_settings)
    for path, original in originals.items():
        atomic_write(root / "code/template" / path, original)
    for path in (".vscode/settings.json", "README.md.jinja", "docs/README.md", "CHANGELOG.md"):
        file = root / "code/template" / path
        file.write_text(file.read_text(encoding="utf-8").replace("utf8", "utf8bom")
                        if path.startswith(".vscode") else "Template change\n", encoding="utf-8")
    commit(root, "Fixture V0.1.1")
    git(root, "tag", "v0.1.1")
    return root


@pytest.fixture
def old_child(tmp_path, invoke, versioned_template):
    child = tmp_path / "Child"
    invoke("init", child, "--template", versioned_template, "--ref", "v0.1.0")
    (child / "code/user.cs").write_text("custom code", encoding="utf-8")
    (child / "docs/README.md").write_text("custom docs", encoding="utf-8")
    (child / "config/modules/custom.yml").write_text("local value", encoding="utf-8")
    (child / "private.txt").write_text("unknown", encoding="utf-8")
    (child / "CHANGELOG.md").write_bytes(b"# User history\n\n- Existing release notes.\n")
    (child / "config/git.yml").write_bytes(b"schema_version: 1\nmain_branch: trunk\nmultiple_scopes: true\n")
    (child / ".vscode/tasks.json").write_bytes(b'{"version":"2.0.0","tasks":[{"label":"Team custom"}]}\n')
    (child / ".vscode/launch.json").write_text("custom debug", encoding="utf-8")
    invoke("--project", child, "module", "enable", "markdownlint")
    commit(child)
    return child


def test_real_copier_rendered_update_preserves_child(old_child, versioned_template, invoke):
    args = ("--project", old_child, "update", "--template", versioned_template, "--ref", "v0.1.1")
    planned = invoke(*args, "--plan")
    assert planned["from_version"] == "0.1.0"
    assert planned["to_version"] == "0.1.1"
    assert old_child.joinpath(".blueprint/VERSION").read_text().strip() == "0.1.0"
    assert {item["path"] for item in planned["actions"]}.issuperset({".vscode/settings.json", ".blueprint/base.json"})
    result = invoke(*args)
    assert result["actions"] == planned["actions"]
    assert "utf8bom" in old_child.joinpath(".vscode/settings.json").read_text()
    assert old_child.joinpath("CHANGELOG.md").read_bytes() == b"# User history\n\n- Existing release notes.\n"
    assert read_yaml(old_child / "config/git.yml")["main_branch"] == "trunk"
    assert b"Team custom" in (old_child / ".vscode/tasks.json").read_bytes()
    for name, value in (("code/user.cs", "custom code"), ("docs/README.md", "custom docs"),
                        ("config/modules/custom.yml", "local value"), ("private.txt", "unknown"),
                        (".vscode/launch.json", "custom debug")):
        assert old_child.joinpath(name).read_text(encoding="utf-8") == value
    assert invoke("--project", old_child, "validate", "--contracts-only")["ok"]
    commit(old_child)
    assert invoke(*args, "--plan")["actions"] == []


def test_update_keeps_structured_changelog_and_its_source(old_child, versioned_template, invoke):
    def run(*args, **kwargs):
        return invoke("--project", old_child, *args, **kwargs)

    git(old_child, "branch", "-M", "trunk")
    run("changelog", "migrate", "--apply")
    paths = ("config/releases.yml", "CHANGELOG.md", "config/git.yml", "private.txt")
    before = {path: (old_child / path).read_bytes() for path in paths}
    commit(old_child, "Adopt structured history")
    args = ("update", "--template", versioned_template, "--ref", "v0.1.1")
    assert run(*args, "--plan")["ok"]
    assert run(*args)["ok"]
    assert before == {path: (old_child / path).read_bytes() for path in paths}
    assert run("validate", "--contracts-only")["ok"]


def test_dirty_git_and_conflicts_leave_files_unchanged(old_child, versioned_template, invoke):
    args = ("--project", old_child, "update", "--template", versioned_template, "--ref", "v0.1.1")
    target = old_child / ".vscode/settings.json"
    target.write_text("{// local comments\n}\n", encoding="utf-8")
    assert "Commit or stash" in invoke(*args, code=1)["error"]
    commit(old_child, "Customize shared VS Code settings")
    conflict = invoke(*args, "--plan", code=1)
    assert conflict["conflicts"] == [{"path": ".vscode/settings.json", "reason": "local content or ownership differs"}]
    assert not invoke(*args, code=1)["ok"]
    assert target.read_text() == "{// local comments\n}\n"
    assert git(old_child, "status", "--porcelain") == ""
    assert old_child.joinpath(".blueprint/VERSION").read_text().strip() == "0.1.0"
    result = invoke(*args, "--preserve", ".vscode/settings.json")
    assert result["preserved"] == [".vscode/settings.json"]
    assert target.read_text() == "{// local comments\n}\n"
    assert invoke("--project", old_child, "validate", "--contracts-only")["ok"]


def test_target_cannot_reassign_version_control(old_child, versioned_template, invoke):
    policy_path = versioned_template / "code/template/.blueprint/manifest.yml"
    policy = read_yaml(policy_path)
    policy["rules"].append({"pattern": ".blueprint/VERSION", "owner": "project"})
    atomic_write(policy_path, yaml_text(policy))
    commit(versioned_template, "Invalid ownership")
    result = invoke("--project", old_child, "update", "--template", versioned_template, "--ref", "HEAD", code=1)
    assert "Ownership of .blueprint/VERSION" in result["error"]
    assert old_child.joinpath(".blueprint/VERSION").read_text().strip() == "0.1.0"
    assert not git(old_child, "status", "--porcelain")


def test_structural_conflict_leaves_version_unchanged(old_child, versioned_template, invoke):
    target = old_child / ".vscode/settings.json"
    target.unlink()
    atomic_write(target / "personal.txt", "private")
    commit(old_child, "Use the shared path for private settings")
    result = invoke("--project", old_child, "update", "--template", versioned_template, "--ref", "v0.1.1", code=1)
    assert "Expected a file at .vscode/settings.json" in result["error"]
    assert (target / "personal.txt").read_text() == "private"
    assert old_child.joinpath(".blueprint/VERSION").read_text().strip() == "0.1.0"
