"""Exercise a real Docker MCP workspace and its persistent Git checkout."""

import asyncio
import os
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from devblueprint import __version__
from devblueprint.core import git
from devblueprint.remote_workspace import DEPLOYMENT, WHEEL, launch_command, probe


@pytest.mark.docker
@pytest.mark.skipif(os.environ.get("DEVBLUEPRINT_TEST_DOCKER") != "1", reason="requires a Linux Docker engine")
def test_docker_mcp_workspace_persists_files(generated, invoke, tmp_path):
    mcp = pytest.importorskip("mcp")
    from mcp.client.stdio import stdio_client
    from devblueprint.core import Project

    checkout = Path(__file__).resolve().parents[3]
    subprocess.run(
        [sys.executable, "-m", "build", "--wheel", "--no-isolation", "--outdir", str(tmp_path)],
        cwd=checkout, check=True, timeout=120,
    )
    flags = ("--project", generated)
    invoke(*flags, "remote", "init", "--mode", "docker-local")
    info = invoke(*flags, "remote", "generate", "--wheel", tmp_path / WHEEL)
    fragment, = invoke(*flags, "remote", "connect", "--agent", "codex")["connections"]
    entry = tomllib.loads((generated / fragment).read_text(encoding="utf-8"))["mcp_servers"][info["workspace"]]
    image = f"{info['workspace']}:{__version__}"
    compose = ["docker", "compose", "--project-name", info["workspace"],
               "-f", str(generated / DEPLOYMENT / "compose.yaml")]
    project = Project.load(generated, exact=True)
    launch = launch_command(project, {"mode": "docker-local"})
    bundle = tmp_path / "project.bundle"
    git(generated, "checkout", "-b", "workspace-test")
    git(generated, "add", "-A")
    git(generated, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
        "commit", "-m", "Initial project")
    git(generated, "bundle", "create", str(bundle), "workspace-test")

    async def session_test(write_file):
        env = {name: os.environ[name] for name in entry.get("env_vars", []) if name in os.environ}
        params = mcp.StdioServerParameters(command=entry["command"], args=entry["args"], env=env)
        async with stdio_client(params, errlog=sys.__stderr__) as (read, write), mcp.ClientSession(read, write) as session:
            await session.initialize()

            async def call(name, args=None):
                reply = await session.call_tool(name, args or {})
                assert not reply.isError, reply.content
                return reply.structuredContent

            assert (await call("read_file", {"path": "README.md"}))["text"]
            if write_file:
                other = await asyncio.create_subprocess_exec(
                    *launch, stdin=asyncio.subprocess.DEVNULL,
                    stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL,
                )
                try:
                    assert await asyncio.wait_for(other.wait(), timeout=10) != 0
                finally:
                    if other.returncode is None:
                        other.kill()
                        await other.wait()
                await call("write_file", {"path": "code/remote-test.txt", "text": "persistent\n"})
                test = await call("run_command", {"argv": ["grep", "^persistent$", "code/remote-test.txt"]})
                assert test["exit_code"] == 0 and test["stdout"].strip() == "persistent"
                status = await call("git_status")
                assert "?? code/remote-test.txt" in status["stdout"]
            read_result = await call("read_file", {"path": "code/remote-test.txt"})
            assert read_result["text"] == "persistent\n"

    try:
        subprocess.run([*compose, "config", "--quiet"], check=True, timeout=30)
        subprocess.run([*compose, "build", "workspace"], check=True, timeout=300)
        invoke(*flags, "remote", "seed", "--bundle", bundle, "--branch", "workspace-test")
        assert probe(launch, timeout=45)["ok"]
        asyncio.run(asyncio.wait_for(session_test(True), timeout=60))
        subprocess.run([*compose, "build", "workspace"], check=True, timeout=300)
        asyncio.run(asyncio.wait_for(session_test(False), timeout=60))
    finally:
        subprocess.run(["docker", "rm", "-f", f"{info['workspace']}-session"], check=False, timeout=30)
        subprocess.run([*compose, "down", "--volumes"], check=False, timeout=60)
        subprocess.run(["docker", "image", "rm", image], check=False, timeout=60)
