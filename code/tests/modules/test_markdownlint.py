import os
import stat
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from devblueprint import modules
from devblueprint.core import Project, atomic_write


def make_context(path):
    project = Project.load(path)
    return modules.context(project, modules.discover(project), "markdownlint")


def test_missing_prerequisites(generated, invoke, monkeypatch):
    invoke("--project", generated, "module", "enable", "markdownlint")
    adapter = modules.adapter()
    monkeypatch.setattr(adapter["shutil"], "which", lambda _: None)
    result = invoke("--project", generated, "module", "doctor", "markdownlint", code=1)
    assert "Node.js and npm" in result["error"]
    assert not modules.registry_path().exists()


def test_simulated_failure_recovery_and_version_coexistence(generated, invoke, monkeypatch):
    invoke("--project", generated, "module", "enable", "markdownlint")
    context = make_context(generated)
    adapter = dict(modules.adapter())
    monkeypatch.setattr(modules, "adapter", lambda: adapter)
    runtime = ("node", "npm", "v22.16.0", "10.9.2")
    monkeypatch.setattr(modules, "runtime_for", lambda _: runtime)

    def fail(source, destination, version, tools):
        raise adapter["InstallError"]("simulated install failure")

    def fake_install(source, destination, version, tools):
        atomic_write(destination / "test-version", version)

    monkeypatch.setitem(adapter, "install", fail)
    with pytest.raises(modules.Error, match="simulated"):
        modules.install(context)
    entries = modules.registry()["installations"]
    key, path = modules.installation(context, runtime)
    assert entries[key]["state"] == "incomplete"
    assert not path.exists()

    monkeypatch.setitem(adapter, "install", fake_install)
    monkeypatch.setattr(modules, "installed", lambda ctx, root, _: (root / "test-version").is_file())
    assert not modules.install(context)["reused"]
    assert modules.install(context)["reused"]
    other_version = replace(context, lock={**context.lock, "tool_version": "0.20.0"})
    assert not modules.install(other_version)["reused"]
    assert {entry["tool_version"] for entry in modules.registry()["installations"].values()} == {"0.24.2", "0.20.0"}


@pytest.mark.network
@pytest.mark.skipif(os.environ.get("DEVBLUEPRINT_TEST_NETWORK") != "1", reason="set DEVBLUEPRINT_TEST_NETWORK=1")
def test_real_npm_install_shared_across_clones_with_different_config(generated, invoke, tmp_path):
    other = tmp_path / "Clone"
    invoke("init", other, "--id", "exampleproject")
    for project in (generated, other):
        invoke("--project", project, "module", "enable", "markdownlint")
    atomic_write(other / "config/modules/markdownlint.yml",
                 "schema_version: 1\nvalues: {rules: {MD013: true}}\n")
    first = invoke("--project", generated, "module", "install", "markdownlint")
    second = invoke("--project", other, "module", "install", "markdownlint")
    assert first["target"] == second["target"]
    assert not first["reused"] and second["reused"] and second["references"] == 2
    assert invoke("--project", generated, "module", "doctor", "markdownlint")["installed"]
    atomic_write(generated / "README.md", "# Guide\n\n" + "un axe " * 40 + "fin\n")
    atomic_write(other / "README.md", (generated / "README.md").read_bytes())
    assert invoke("--project", generated, "module", "run", "markdownlint")["files"] >= 1
    report = invoke("--project", other, "module", "run", "markdownlint", code=1)
    assert any(finding["rule"] == "MD013" for finding in report["findings"])
    assert invoke("--project", other, "module", "doctor", "markdownlint")["ok"]
    detached = invoke("--project", generated, "module", "uninstall", "markdownlint")
    assert detached["installations"][0]["remaining_references"] == 1
    assert invoke("--project", other, "module", "doctor", "markdownlint")["ok"]


def test_registry_equivalent_paths(tmp_path):
    installed = tmp_path / "tool"
    installed.mkdir()
    unrelated = tmp_path / "other"
    unrelated.mkdir()
    assert modules.same_installation_path(str(unrelated / ".." / installed.name), installed)
    assert not modules.same_installation_path(str(unrelated), installed)


@pytest.mark.skipif(os.name != "posix", reason="POSIX bind mount permissions")
def test_docker_lint_mount_is_readable_inside_a_private_directory(generated, invoke, monkeypatch):
    invoke("--project", generated, "module", "enable", "markdownlint", "--mode", "docker")
    atomic_write(generated / "docs" / "guide.md", "# Guide\n")
    context = make_context(generated)
    runtime = ("docker", "", "x64", "engine")
    key, target = modules.installation(context, runtime)
    monkeypatch.setattr(modules, "runtime_for", lambda _: runtime)
    monkeypatch.setattr(modules, "installed", lambda *_: True)
    monkeypatch.setattr(modules, "registry", lambda: {
        "installations": {key: {"state": "installed", "path": target}},
    })

    def run(args, *, cwd, **kwargs):
        assert args[args.index("--mount") + 1] == f"type=bind,src={cwd},dst=/workspace,readonly"
        assert stat.S_IMODE(cwd.parent.stat().st_mode) == 0o700
        assert stat.S_IMODE(cwd.stat().st_mode) == 0o755
        assert stat.S_IMODE((cwd / "docs").stat().st_mode) == 0o755
        for name in (".markdownlint-cli2.yaml", "docs/guide.md"):
            assert stat.S_IMODE((cwd / name).stat().st_mode) == 0o644
        return subprocess.CompletedProcess(args, 0, stdout="", stderr="")

    monkeypatch.setattr(modules.subprocess, "run", run)
    assert modules.lint(context)["ok"]
