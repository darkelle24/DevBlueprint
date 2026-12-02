"""Exercise Copier, the actual pinned CLI, and local navigation on real files."""
from dataclasses import replace

from devblueprint.graphify_integrity import inventory
import os
from pathlib import Path

import pytest

from conftest import commit
from devblueprint import graphify, modules
from devblueprint.core import Project, atomic_write, git, read_json


def test_catalog_scope_and_configuration(generated, invoke, tmp_path):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    assert run("graphify", "status") == {"state": "disabled"}
    item, = run("module", "status", "graphify")["modules"]
    assert item["available"] and not item["installed"] and not item["enabled"]
    assert not (generated / ".agents/skills/blueprint-graphify").exists()
    run("module", "enable", "graphify")
    assert run("graphify", "status")["state"] == "missing"
    assert run("graphify", "git-hook")["state"] == "skipped"
    assert "Enable semantic" in run("graphify", "semantic", "docs/README.md", "--model", "local", code=1)["error"]
    for path in ("app.py", "Service.cs", ".env.py", "secrets.py", "bin/Ignore.cs", "obj/Ignore.cs",
                 "vendor/lib.py", "env/conf.py", "ignored.py", "custom.py", ".private/key.py"):
        atomic_write(generated / "code" / path, "class Visible: pass\n")
    atomic_write(generated / ".gitignore", "code/ignored.py\n")
    atomic_write(generated / "code/credential.py", "data = '-----BEGIN PRIVATE KEY-----'\n")
    atomic_write(generated / "config/modules/graphify.yml", "schema_version: 1\nvalues: {exclude: [code/custom.py]}\n")
    hidden = tmp_path / "outside"
    hidden.mkdir()
    atomic_write(hidden / "external.py", "class Outside: pass\n")
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(hidden), str(generated / "code/link"))
    else:
        (generated / "code/link").symlink_to(hidden, target_is_directory=True)
    os.link(hidden / "external.py", generated / "code/hard.py")
    project = Project.load(generated)
    ctx = modules.context(project, modules.discover(project), "graphify")
    assert set(graphify.snapshot(ctx)["files"]) == {"code/app.py", "code/Service.cs"}
    assert "graphify" not in {m["module"] for m in run("docker", "plan", "--target", "production")["modules"]}
    assert "graphify" in {m["module"] for m in run("docker", "plan", "--target", "ci")["modules"]}


@pytest.mark.network
@pytest.mark.skipif(not os.environ.get("DEVBLUEPRINT_GRAPHIFY_WHEELS") and os.environ.get("DEVBLUEPRINT_TEST_NETWORK") != "1",
                    reason="provide a wheelhouse or enable network installation")
def test_real_child_graph_lifecycle(generated, invoke, tmp_path, monkeypatch):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    py = generated / "code/app.py"
    cs = generated / "code/Core.cs"
    atomic_write(py, "class WidgetBase:\n    pass\n\nclass BlueWidget(WidgetBase):\n    pass\n")
    atomic_write(cs, "class CatalogBase { }\nclass InventoryCatalog : CatalogBase { public int Count() { return 1; } }\n")
    agent_file = generated / "AGENTS.md"
    original = agent_file.read_bytes()
    run("module", "enable", "graphify")
    installed = run("module", "install", "graphify")
    assert run("module", "doctor", "graphify")["ok"]
    assert run("module", "update", "graphify")["reused"]
    package = next(Path(installed["target"]).rglob("graphify/skill-codex.md"))
    atomic_write(package, b"tampered")
    assert not run("module", "doctor", "graphify", code=1)["ok"]
    assert not run("module", "install", "graphify")["reused"]
    run("module", "configure", "graphify")
    skill = generated / ".agents/skills/blueprint-graphify/SKILL.md"
    assert skill.is_file() and (skill.parent / "query.md").is_file()
    assert agent_file.read_bytes() == original
    built = run("graphify", "build")
    output = Path(built["directory"])
    assert built["files"] == 2 and built["nodes"] > 4
    graph = read_json(output / "graph.json")
    assert {"code/Core.cs", "code/app.py"} <= {n.get("source_file") for n in graph["nodes"]}
    assert any("BlueWidget" in n["label"] for n in graph["nodes"])
    assert any("InventoryCatalog" in n["label"] for n in graph["nodes"])
    assert any(e.get("confidence") == "EXTRACTED" for e in graph.get("links", graph.get("edges", [])))
    assert (output / "GRAPH_REPORT.md").is_file()
    assert '<script src="http' not in (output / "graph.html").read_text(encoding="utf-8")
    assert run("graphify", "update")["reused"]
    project = Project.load(generated)
    ctx = modules.context(project, modules.discover(project), "graphify")
    different_version = replace(ctx, lock=ctx.lock | {"tool_version": "0.9.125"})
    assert graphify.state(different_version, graphify.snapshot(different_version))["state"] == "stale"
    with monkeypatch.context() as patch:
        opened = []
        patch.setattr(graphify.webbrowser, "open", lambda uri: opened.append(uri) is None)
        assert run("graphify", "open")["file"] == str(output / "graph.html")
        assert opened == [(output / "graph.html").as_uri()]
    atomic_write(output / "graph.json", "{}")
    assert run("graphify", "status")["state"] == "stale"
    output = Path(run("graphify", "update")["directory"])
    assert inventory(output) == read_json(output / "metadata.json")["outputs"]
    assert "BlueWidget" in run("graphify", "explain", "BlueWidget")["result"]
    assert "WidgetBase" in run("graphify", "path", "BlueWidget", "WidgetBase")["result"]
    limited = run("graphify", "query", "WidgetBase", "--budget", "32", "--limit", "2")
    assert len(limited["result"].splitlines()) <= 2 and len(limited["result"]) <= 128
    assert not run("graphify", "explain", "zzzzzzzzzzzzunknown", code=1)["ok"]
    atomic_write(py, py.read_text() + "\n# incremental check after native queries\n")
    refreshed = run("graphify", "update")
    assert refreshed["reparsed_files"] == 1 and not output.exists()
    output = Path(refreshed["directory"])
    atomic_write(py, py.read_text().replace("BlueWidget", "GreenWidget"))
    cs.rename(cs.with_name("Moved.cs"))
    atomic_write(generated / "code/new.py", "def FreshFunction():\n    return 3\n")
    assert run("graphify", "status")["state"] == "stale"
    assert "stale" in run("graphify", "query", "GreenWidget", code=1)["error"]
    with monkeypatch.context() as patch:
        from subprocess import CompletedProcess
        patch.setattr(graphify, "process", lambda *args, **kw: CompletedProcess([], 1, "", "failed"))
        assert "preserved" in run("graphify", "update", code=1)["error"]
        assert Path(run("graphify", "status")["directory"]) == output
    updated = Path(run("graphify", "update")["directory"])
    nodes = read_json(updated / "graph.json")["nodes"]
    assert any("GreenWidget" in n["label"] for n in nodes)
    assert not any("BlueWidget" in n["label"] or n.get("source_file") == "code/Core.cs" for n in nodes)
    assert any("FreshFunction" in n["label"] for n in nodes)
    cs.with_name("Moved.cs").unlink()
    config = generated / "config/modules/graphify.yml"
    atomic_write(config, "schema_version: 1\nvalues: {refresh: on-demand, max_depth: 1}\n")
    run("graphify", "query", "FreshFunction")
    assert "InventoryCatalog" not in (Path(run("graphify", "status")["directory"]) / "graph.json").read_text(encoding="utf-8")
    commit(generated)
    git(generated, "checkout", "-b", "other")
    assert run("graphify", "status")["state"] == "stale"
    run("graphify", "rebuild")
    custom = config.read_bytes()
    assert run("update")["to_version"]
    assert config.read_bytes() == custom
    peer = tmp_path / "OtherChild"
    invoke("init", peer)
    invoke("--project", peer, "module", "enable", "graphify")
    second = invoke("--project", peer, "module", "install", "graphify")
    assert second["reused"] and second["target"] == installed["target"]
    # Exercise Hermes-only preparation with the official claw reference from the wheel.
    peer_project = Project.load(peer)
    peer_project.data["agents"] = {"codex": {"enabled": False}, "hermes": {"enabled": True}}
    for target in peer_project.data["targets"]:
        if target.get("agent") == "codex":
            target["agent"] = "hermes"
    peer_project.save()
    invoke("--project", peer, "module", "configure", "graphify")
    hermes = invoke("--project", peer, "agent", "instructions", "--agent", "hermes")
    assert ".agents/skills/blueprint-graphify/SKILL.md" in hermes["skills"]
    run("module", "disable", "graphify")
    assert not skill.exists() and run("graphify", "status")["state"] == "disabled"
    run("module", "uninstall", "graphify")
    assert invoke("--project", peer, "module", "doctor", "graphify")["ok"]
    assert agent_file.read_bytes() == original and config.read_bytes() == custom
