import json

import pytest

from devblueprint.cli import main
from devblueprint.core import git


@pytest.fixture(autouse=True)
def isolated_registry(tmp_path, monkeypatch):
    monkeypatch.setenv("DEVBLUEPRINT_HOME", str(tmp_path / "user-data"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "no-global-git-config"))


@pytest.fixture
def invoke(capsys):
    def run(*arguments, code=0):
        found = main(["--json", *map(str, arguments)])
        captured = capsys.readouterr()
        assert found == code, captured.out + captured.err
        return json.loads(captured.out)
    return run


@pytest.fixture
def generated(tmp_path, invoke):
    project = tmp_path / "ExampleProject"
    invoke("init", project)
    return project


def commit(root, message="Checkpoint"):
    git(root, "add", "-A")
    git(
        root, "-c", "user.name=DevBlueprint Tests", "-c", "user.email=tests@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "-m", message,
    )
