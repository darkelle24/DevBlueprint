"""Verify optional distribution, local launch and preservation of existing client settings."""

import asyncio
import io
import os
import subprocess
import sys
import tomllib
from pathlib import Path
from zipfile import ZipFile

import pytest

from devblueprint import remote_workspace
from devblueprint.core import Error, Project, read_yaml
from devblueprint.remote_server import Workspace, seed
from devblueprint.remote_workspace import DEPLOYMENT, WHEEL, configure_client, probe, replace_generated


@pytest.fixture
def wheel(tmp_path):
    path = tmp_path / WHEEL
    with ZipFile(path, "w") as package:
        package.writestr("devblueprint/remote_server.py", "# unit-test fixture")
    return path


def test_optional_module_lifecycle(generated, invoke):
    flags = ("--project", generated)
    status, = invoke(*flags, "module", "status", "remote-workspace")["modules"]
    assert status["available"] and not status["enabled"] and not status["installed"]
    planned = invoke(*flags, "setup", "--plan")
    assert all(item["installation"]["module"] != "remote-workspace" for item in planned["modules"])
    project = (generated / "project.yml").read_bytes()
    lock = (generated / "blueprint.lock.yml").read_bytes()
    invoke(*flags, "remote", "init", "--mode", "local", "--plan")
    assert (generated / "project.yml").read_bytes() == project
    assert (generated / "blueprint.lock.yml").read_bytes() == lock

    invoke(*flags, "remote", "init", "--mode", "local")
    locked = read_yaml(generated / "blueprint.lock.yml")["modules"]["remote-workspace"]
    assert locked["tool_version"] == "1.30.0"
    assert {"docker/Dockerfile", "install.py", "docker/requirements.txt"} <= set(locked["integrity"])
    installation = invoke(*flags, "module", "install", "remote-workspace")
    installed = Path(installation["target"])
    assert (installed / "docker/Dockerfile").is_file()
    assert invoke(*flags, "module", "doctor", "remote-workspace")["ok"]
    assert invoke(*flags, "module", "install", "remote-workspace")["reused"]
    assert invoke(*flags, "remote", "status")["mode"] == "local"
    invoke(*flags, "module", "uninstall", "remote-workspace")
    assert not installed.exists()
    invoke(*flags, "module", "disable", "remote-workspace")
    assert "remote-workspace" not in read_yaml(generated / "blueprint.lock.yml")["modules"]


def test_generated_docker_and_ssh_configuration(generated, invoke, wheel, tmp_path):
    flags = ("--project", generated)
    identity = tmp_path / "dedicated private key"
    identity.write_text("private material", encoding="utf-8")
    known_hosts = tmp_path / "verified hosts"
    known_hosts.write_text("host key", encoding="utf-8")
    invoke(*flags, "remote", "init", "--mode", "docker-remote", "--host", "server.example.invalid",
           "--port", "2225", "--user", "workspace", "--identity-file", identity,
           "--known-hosts-file", known_hosts, "--agent", "codex", "--agent", "hermes")
    assert "server.example.invalid" not in (generated / "project.yml").read_text()
    invoke(*flags, "remote", "generate", "--wheel", wheel, "--plan")
    assert not (generated / DEPLOYMENT).exists()
    invocation = invoke(*flags, "remote", "generate", "--wheel", wheel)
    deployment = generated / DEPLOYMENT
    compose = read_yaml(deployment / "compose.yaml")
    service = compose["services"]["workspace"]
    assert compose["name"] == invocation["workspace"]
    assert service["network_mode"] == "none"
    assert service["read_only"] and service["user"] == "20001:20001"
    assert service["cap_drop"] == ["ALL"] and service["security_opt"] == ["no-new-privileges:true"]
    assert service["volumes"] == ["project:/workspace"]
    assert service["pids_limit"] == 128
    assert "ports" not in service and "privileged" not in service
    assert all(b"private material" not in item.read_bytes() for item in deployment.iterdir())
    assert b"server.example.invalid" not in (deployment / "compose.yaml").read_bytes()
    configurations = invoke(*flags, "remote", "connect")["connections"]
    codex = tomllib.loads((generated / configurations[0]).read_text(encoding="utf-8"))
    hermes = read_yaml(generated / configurations[1])
    for entry in (codex["mcp_servers"][compose["name"]], hermes["mcp_servers"][compose["name"]]):
        assert entry["command"] == "ssh"
        assert "env_vars" not in entry
        assert {"StrictHostKeyChecking=yes", "ForwardAgent=no", "ClearAllForwardings=yes"} <= set(entry["args"])
        assert entry["args"][-2:] == ["server.example.invalid", "blueprint-workspace"]
    assert invoke(*flags, "remote", "update")["workspace"] == compose["name"]
    compose_file = deployment / "compose.yaml"
    compose_file.write_text("# customization", encoding="utf-8")
    assert "modified" in invoke(*flags, "remote", "update", code=1)["error"]
    assert compose_file.read_text(encoding="utf-8") == "# customization"


def test_reconnect_adds_program_files_to_windows_codex_docker_entry(generated, invoke, wheel, tmp_path, monkeypatch):
    flags = ("--project", generated)
    invoke(*flags, "remote", "init", "--mode", "docker-local")
    name = invoke(*flags, "remote", "generate", "--wheel", wheel)["workspace"]
    client = tmp_path / "config.toml"
    original = 'mcp_servers = {} # keep this comment\nmodel = "test"'
    client.write_text(original, encoding="utf-8")
    connect = (*flags, "remote", "connect", "--agent", "codex", "--config-file", client)

    monkeypatch.setattr(remote_workspace, "platform", "linux")
    invoke(*connect)
    assert "env_vars" not in tomllib.loads(client.read_text(encoding="utf-8"))["mcp_servers"][name]

    monkeypatch.setattr(remote_workspace, "platform", "win32")
    assert invoke(*connect)["connections"][0]["changed"]
    fragment, = invoke(*flags, "remote", "connect", "--agent", "codex")["connections"]
    entry = tomllib.loads((generated / fragment).read_text(encoding="utf-8"))["mcp_servers"][name]
    assert entry["env_vars"] == ["ProgramFiles"]
    assert tomllib.loads(client.read_text(encoding="utf-8"))["mcp_servers"][name] == entry
    assert not invoke(*connect)["connections"][0]["changed"]

    invoke(*flags, "remote", "disconnect", "--agent", "codex", "--config-file", client)
    assert client.read_text(encoding="utf-8") == original


@pytest.mark.parametrize(("agent", "original"), [
    ("codex", b'# keep this comment\r\nmodel = "test-model"\r\n[mcp_servers.other]\r\ncommand = "other"'),
    ("hermes", b'# keep this comment\r\nmcp_servers:\r\n    other:\r\n        command: other\r\nmodel: test-model'),
    ("hermes", b"# keep this comment\nmodel: test-model"),
    ("hermes", b"mcp_servers: {} # keep this comment\r\nmodel: test-model"),
    ("hermes", b"mcp_servers: # unset\nmodel: test-model"),
    ("codex", b'mcp_servers = {} # keep this comment\r\nmodel = "test"'),
])
def test_managed_entry_is_idempotent_and_preserves_exact_existing_bytes(tmp_path, agent, original):
    path = tmp_path / "config"
    path.write_bytes(original)
    name = "blueprint-repository-1234"
    entry = {"command": "ssh", "args": ["-T", "test host"]}
    assert configure_client(path, agent, name, entry, plan=True)["changed"]
    assert path.read_bytes() == original
    assert configure_client(path, agent, name, entry, plan=False)["changed"]
    assert not configure_client(path, agent, name, entry, plan=False)["changed"]
    assert configure_client(path, agent, name, None, plan=False)["changed"]
    assert path.read_bytes() == original


@pytest.mark.parametrize("order", [("blueprint-a", "blueprint-b"), ("blueprint-b", "blueprint-a")])
@pytest.mark.parametrize(("agent", "initial"), [
    ("hermes", b"# user config\nmodel: test\n"),
    ("hermes", b"mcp_servers:\n  external:\n    command: other\nmodel: test\n"),
    ("codex", b"mcp_servers = {}\r\nmodel = 'test'"),
])
def test_multiple_managed_connections_are_independent(tmp_path, order, agent, initial):
    path = tmp_path / "config"
    path.write_bytes(initial)
    for name in order:
        configure_client(path, agent, name, {"command": "ssh", "args": [name]}, plan=False)
    configure_client(path, agent, order[0], {"command": "ssh", "args": ["updated"]}, plan=False)
    for name in reversed(order):
        assert configure_client(path, agent, name, None, plan=False)["changed"]
    assert path.read_bytes() == initial


def test_managed_deployment_replaces_previous_wheel_without_touching_unmanaged_files(generated):
    project = Project.load(generated, exact=True)
    previous = "devblueprint-0.1.1-py3-none-any.whl"
    replace_generated(project, DEPLOYMENT, {previous: b"old", "compose.yaml": b"compose"}, plan=False)
    directory = generated / DEPLOYMENT
    unmanaged = directory / "local-notes.txt"
    unmanaged.write_bytes(b"own settings")
    replace_generated(project, DEPLOYMENT, {WHEEL: b"new", "compose.yaml": b"compose"}, plan=True)
    assert (directory / previous).exists()
    replace_generated(project, DEPLOYMENT, {WHEEL: b"new", "compose.yaml": b"compose"}, plan=False)
    assert not (directory / previous).exists()
    assert (directory / WHEEL).read_bytes() == b"new"
    assert unmanaged.read_bytes() == b"own settings"


def test_managed_entry_refuses_unmanaged_conflict_or_edits(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text('[mcp_servers.workspace]\ncommand = "existing"\n', encoding="utf-8")
    with pytest.raises(Error, match="unmanaged"):
        configure_client(path, "codex", "workspace", {"command": "ssh"}, plan=False)
    path.write_text("", encoding="utf-8")
    configure_client(path, "codex", "workspace", {"command": "ssh"}, plan=False)
    changed = path.read_bytes().replace(b'"ssh"', b'"other"')
    path.write_bytes(changed)
    with pytest.raises(Error, match="edited"):
        configure_client(path, "codex", "workspace", None, plan=False)
    assert path.read_bytes() == changed


def test_probe_performs_stdio_init_discovery_and_health(tmp_path):
    pytest.importorskip("mcp")
    server = tmp_path / "mcp_probe.py"
    server.write_text(
        "from mcp.server.fastmcp import FastMCP\n"
        "mcp = FastMCP('test')\n"
        "def health() -> dict[str, object]:\n"
        "    return {'ok': True, 'read_write': True}\n"
        "for name in ['workspace_health', 'workspace_context', 'read_file', 'write_file', 'run_command', 'git_status']:\n"
        "    mcp.add_tool(health, name=name)\n"
        "mcp.run(transport='stdio')\n",
        encoding="utf-8",
    )
    info = probe([sys.executable, str(server)], timeout=10)
    assert info["ok"] and info["workspace"]["read_write"] and info["tools_available"] == 6


def test_actual_server_discovery_over_stdio(tmp_path):
    mcp = pytest.importorskip("mcp")
    from mcp.client.stdio import stdio_client

    launcher = tmp_path / "mcp_server.py"
    launcher.write_text("from pathlib import Path\nfrom devblueprint.remote_server import create_server\n"
                        "create_server(Path.cwd()).run(transport='stdio')\n", encoding="utf-8")

    async def check():
        params = mcp.StdioServerParameters(command=sys.executable, args=[str(launcher)],
                                          env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parents[2] / "src")},
                                          cwd=tmp_path)
        async with stdio_client(params) as (read, write), mcp.ClientSession(read, write) as session:
            await session.initialize()
            tools = {entry.name for entry in (await session.list_tools()).tools}
            assert {"read_file", "apply_patch", "run_command", "git_status"} <= tools

    asyncio.run(asyncio.wait_for(check(), timeout=20))


@pytest.mark.skipif(sys.platform != "linux", reason="Linux workspace primitives")
def test_linux_file_bounds_git_patch_and_command_limits(tmp_path, monkeypatch):
    root = tmp_path / "workspace"
    root.mkdir()
    outside = tmp_path / "outside"
    outside.write_text("private", encoding="utf-8")
    (root / "link").symlink_to(outside)
    (root / "linked-dir").symlink_to(tmp_path, target_is_directory=True)
    os.link(outside, root / "hard-link")
    os.mkfifo(root / "fifo")
    workspace = Workspace(root)
    for name in ("../outside", str(outside), "link", "linked-dir/outside", "hard-link", "fifo", ".git/config"):
        with pytest.raises((OSError, ValueError)):
            workspace.read(name)
    with pytest.raises(OSError):
        workspace.write("linked-dir/rejected", "text")
    assert not (tmp_path / "rejected").exists()
    workspace.write("docs/example.txt", "old\n")
    with pytest.raises(FileExistsError):
        workspace.write("docs/example.txt", "overwrite")
    with pytest.raises(FileExistsError):
        workspace.move("docs/example.txt", "link")
    workspace.move("docs/example.txt", "docs/renamed.txt")
    assert workspace.read("docs/renamed.txt")["text"] == "old\n"
    patch = b"--- a/docs/renamed.txt\n+++ b/docs/renamed.txt\n@@ -1 +1 @@\n-old\n+new\n"
    assert workspace.run(["git", "apply", "-"], stdin=patch)["exit_code"] == 0
    assert workspace.read("docs/renamed.txt")["text"] == "new\n"
    monkeypatch.setenv("OPENAI_API_KEY", "not-inherited")
    result = workspace.run([sys.executable, "-c", "import os; print(os.getenv('OPENAI_API_KEY')); print(os.getcwd())"],
                           "docs")
    assert result["stdout"].splitlines() == ["None", str(root / "docs")]
    large = workspace.run([sys.executable, "-c", "print('x' * 100_000)"])
    assert large["truncated"] and len(large["stdout"]) == 32_768
    timed = workspace.run([sys.executable, "-c", "import time; time.sleep(20)"], timeout=1)
    assert timed["timed_out"] and timed["exit_code"] < 0
    workspace.remove("docs/renamed.txt")
    assert not (root / "docs/renamed.txt").exists()


@pytest.mark.skipif(sys.platform != "linux", reason="Linux Git bundle importer")
def test_seed_preserves_dirty_workspace_on_retry(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()

    def git(*args):
        subprocess.run(["git", "-C", str(repo), *args], check=True, timeout=20)

    git("init", "--initial-branch=main")
    (repo / "source.txt").write_text("source\n", encoding="utf-8")
    git("add", "source.txt")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "Seed")
    bundle = tmp_path / "project.bundle"
    git("bundle", "create", str(bundle), "main")
    root = tmp_path / "volume"
    root.mkdir()
    orphan = root.parent / ".blueprint-seed-interrupted"
    orphan.mkdir()
    with pytest.raises(subprocess.CalledProcessError):
        seed(root, "main", io.BytesIO(b"not a Git bundle"))
    assert not list(root.iterdir())
    seed(root, "main", io.BytesIO(bundle.read_bytes()))
    assert (root / "source.txt").read_text() == "source\n"
    assert (root / ".git").is_dir()
    assert b"[remote " not in (root / ".git/config").read_bytes()
    (root / "source.txt").write_text("uncommitted\n", encoding="utf-8")
    with pytest.raises(ValueError, match="already contains"):
        seed(root, "main", io.BytesIO(bundle.read_bytes()))
    assert (root / "source.txt").read_text() == "uncommitted\n"
