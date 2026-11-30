"""MCP tools for a single Linux workspace, started inside the project container."""

from __future__ import annotations

import os
import selectors
import signal
import stat
import subprocess
import sys
import tempfile
import time
from contextlib import ExitStack, contextmanager
from pathlib import Path
from uuid import uuid4

WORKSPACE = Path("/workspace/project")
LIMIT = 32_768
DIRECTORY = getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)


def parts(path: str) -> list[str]:
    if path == ".":
        return []
    names = path.split("/")
    if (len(path) > 4096 or len(names) > 32 or "\\" in path or "\0" in path
            or any(name in ("", ".", "..", ".git") for name in names)):
        raise ValueError("Use a relative workspace path without traversal or Git metadata")
    return names


class Workspace:
    def __init__(self, root: Path):
        self.root = root

    @contextmanager
    def directory(self, names: list[str], *, create=False):
        with ExitStack() as stack:
            fd = os.open(self.root, DIRECTORY)
            stack.callback(os.close, fd)
            for name in names:
                if create:
                    try:
                        os.mkdir(name, dir_fd=fd)
                    except FileExistsError:
                        pass
                fd = os.open(name, DIRECTORY, dir_fd=fd)
                stack.callback(os.close, fd)
            yield fd

    @contextmanager
    def parent(self, path: str, *, create=False):
        names = parts(path)
        if not names:
            raise ValueError("A file path is required")
        with self.directory(names[:-1], create=create) as fd:
            yield fd, names[-1]

    @staticmethod
    def regular(info):
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("Only ordinary files with one link are supported")
        return info

    def read(self, path: str, offset: int = 0) -> dict:
        if not 0 <= offset < 2**63:
            raise ValueError("Invalid file offset")
        with self.parent(path) as (fd, name):
            flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
            with os.fdopen(os.open(name, flags, dir_fd=fd), "rb") as stream:
                self.regular(os.fstat(stream.fileno()))
                stream.seek(offset)
                contents = stream.read(LIMIT + 1)
        return {"text": contents[:LIMIT].decode("utf-8", errors="replace"),
                "next_offset": offset + LIMIT if len(contents) > LIMIT else None}

    def write(self, path: str, text: str, replace: bool = False) -> None:
        data = text.encode("utf-8")
        if len(data) > 262_144:
            raise ValueError("File content exceeds 256 KiB")
        with self.parent(path, create=not replace) as (fd, name):
            mode = 0o644
            if replace:
                mode = self.regular(os.stat(name, dir_fd=fd, follow_symlinks=False)).st_mode & 0o777
            temporary = f".blueprint-write-{uuid4().hex}"
            flags = os.O_WRONLY | os.O_NOFOLLOW | os.O_CREAT | os.O_EXCL
            with os.fdopen(os.open(temporary, flags, mode, dir_fd=fd), "wb") as stream:
                try:
                    stream.write(data)
                    stream.flush()
                    if replace:
                        os.replace(temporary, name, src_dir_fd=fd, dst_dir_fd=fd)
                    else:
                        os.link(temporary, name, src_dir_fd=fd, dst_dir_fd=fd, follow_symlinks=False)
                finally:
                    try:
                        os.unlink(temporary, dir_fd=fd)
                    except FileNotFoundError:
                        pass

    def files(self, path: str, depth: int, matches: str) -> dict:
        if not 1 <= depth <= 8:
            raise ValueError("Depth must be between 1 and 8")
        names = parts(path)
        entries = []
        examined = 0

        def visit(fd, prefix, remaining):
            nonlocal examined
            with os.scandir(fd) as listing:
                for item in listing:
                    examined += 1
                    if examined > 2000 or len(entries) >= 200:
                        return True
                    if item.name == ".git" or item.is_symlink():
                        continue
                    relative = "/".join([*prefix, item.name])
                    directory = item.is_dir(follow_symlinks=False)
                    if (directory or item.is_file(follow_symlinks=False)) and matches in relative:
                        entries.append({"path": relative, "type": "directory" if directory else "file"})
                    if directory and remaining > 1:
                        try:
                            child = os.open(item.name, DIRECTORY, dir_fd=fd)
                        except (FileNotFoundError, NotADirectoryError):
                            continue
                        try:
                            if visit(child, [*prefix, item.name], remaining - 1):
                                return True
                        finally:
                            os.close(child)
            return False

        with self.directory(names) as fd:
            truncated = visit(fd, names, depth)
        return {"entries": sorted(entries, key=lambda item: item["path"]), "truncated": truncated}

    def move(self, source: str, destination: str) -> None:
        with self.parent(source) as (src, name), self.parent(destination) as (dst, new_name):
            before = self.regular(os.stat(name, dir_fd=src, follow_symlinks=False))
            os.link(name, new_name, src_dir_fd=src, dst_dir_fd=dst, follow_symlinks=False)
            after = os.stat(new_name, dir_fd=dst, follow_symlinks=False)
            if (before.st_dev, before.st_ino) != (after.st_dev, after.st_ino):
                os.unlink(new_name, dir_fd=dst)
                raise ValueError("File changed during move")
            os.unlink(name, dir_fd=src)

    def remove(self, path: str) -> None:
        with self.parent(path) as (fd, name):
            self.regular(os.stat(name, dir_fd=fd, follow_symlinks=False))
            os.unlink(name, dir_fd=fd)

    def run(self, argv: list[str], cwd: str = ".", timeout: int = 30, stdin: bytes = b"") -> dict:
        if (not argv or len(argv) > 120 or not argv[0] or not 1 <= timeout <= 120
                or any("\0" in arg for arg in argv)
                or sum(len(arg.encode("utf-8")) for arg in argv) > LIMIT
                or len(stdin) > 262_144):
            raise ValueError("Invalid command arguments, input size or timeout")
        environment = {name: os.environ[name] for name in ("HOME", "PATH", "LANG") if name in os.environ}
        environment.update(GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1", PYTHONUTF8="1")
        with self.directory(parts(cwd)) as fd, tempfile.TemporaryFile() as input_file:
            input_file.write(stdin)
            input_file.seek(0)
            with subprocess.Popen(
                argv, stdin=input_file, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                cwd=f"/proc/self/fd/{fd}", env=environment, start_new_session=True,
            ) as process, selectors.DefaultSelector() as selector:
                output = {"stdout": bytearray(), "stderr": bytearray()}
                selector.register(process.stdout, selectors.EVENT_READ, "stdout")
                selector.register(process.stderr, selectors.EVENT_READ, "stderr")
                deadline = time.monotonic() + timeout
                truncated = False
                timed_out = False
                try:
                    while selector.get_map() and time.monotonic() < deadline:
                        for key, _ in selector.select(max(0, deadline - time.monotonic())):
                            data = os.read(key.fd, 8192)
                            if not data:
                                selector.unregister(key.fileobj)
                                continue
                            target = output[key.data]
                            remaining = LIMIT - len(target)
                            target.extend(data[:remaining])
                            truncated |= len(data) > remaining
                    process.wait(timeout=max(0, deadline - time.monotonic()))
                    timed_out = bool(selector.get_map()) and time.monotonic() >= deadline
                except subprocess.TimeoutExpired:
                    timed_out = True
                finally:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                return {
                    "exit_code": process.wait(), "timed_out": timed_out, "truncated": truncated,
                    **{name: data.decode("utf-8", errors="replace") for name, data in output.items()},
                }


def create_server(root: Path):
    from mcp.server.fastmcp import FastMCP

    workspace = Workspace(root)
    server = FastMCP("DevBlueprint workspace", instructions=(
        "Call workspace_context first. Use these tools for remote files, Git and tests. "
        "Use the project instructions and Skills returned by DevBlueprint."
    ))

    @server.tool()
    def workspace_context(agent: str = "codex") -> dict[str, object]:
        """Find remote project instructions, available tools and the agent's Skill paths."""
        if agent not in ("codex", "hermes"):
            raise ValueError("Select codex or hermes")
        agent_details = workspace.run(["blueprint", "--json", "agent", "instructions", "--agent", agent])
        if agent_details["exit_code"]:
            agent_details = {
                "hint": f"Enable {agent} in the remote project.yml for its workflows and full instructions.",
                "skills": workspace.run(["blueprint", "--json", "skill", "list", "--runtime", agent]),
            }
        return {
            "instructions": [
                "Use the MCP tools for remote files, Git and tests.",
                "Read AGENTS.md and the Skill files listed by the remote CLI.",
                "The workspace is offline. Ask the operator for upstream Git transfers.",
            ],
            "project": workspace.run(["blueprint", "--json", "status"]),
            "agent": agent_details,
        }

    @server.tool()
    def workspace_health() -> dict[str, object]:
        """Check the workspace can read, write and execute with the reported runtime user."""
        with tempfile.TemporaryDirectory(dir=root, prefix=".blueprint-doctor-") as folder:
            probe = Path(folder).relative_to(root).as_posix() + "/probe"
            workspace.write(probe, "blueprint\n")
            file_ok = workspace.read(probe)["text"] == "blueprint\n"
        tools = {}
        for argv in (["git", "--version"], ["rg", "--version"], ["blueprint", "--version"]):
            try:
                result = workspace.run(argv, timeout=5)
                tools[argv[0]] = result["stdout"].splitlines()[0] if result["exit_code"] == 0 else None
            except (IndexError, OSError):
                tools[argv[0]] = None
        project_ready = (root / ".git").is_dir() and (root / "project.yml").is_file()
        non_root = os.getuid() != 0
        docker_socket = os.path.exists("/var/run/docker.sock")
        network_isolated = {item.name for item in Path("/sys/class/net").iterdir()} == {"lo"}
        status = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines())
        no_new_privileges = status.get("NoNewPrivs", "").strip() == "1"
        no_capabilities = int(status.get("CapEff", "1").strip(), 16) == 0
        return {
            "ok": (file_ok and project_ready and non_root and not docker_socket and network_isolated
                   and no_new_privileges and no_capabilities and all(tools.values())),
            "project_ready": project_ready,
            **({} if project_ready else {"hint": "Seed the volume with a DevBlueprint Git bundle."}),
            "read_write": file_ok, "non_root": non_root, "docker_socket": docker_socket,
            "network_isolated": network_isolated, "no_new_privileges": no_new_privileges,
            "no_capabilities": no_capabilities, "tools": tools,
        }

    @server.tool()
    def list_files(path: str = ".", depth: int = 2, matches: str = "") -> dict[str, object]:
        """List directories and files or filter their names by a literal string."""
        return workspace.files(path, depth, matches)

    @server.tool()
    def read_file(path: str, offset: int = 0) -> dict[str, object]:
        """Read up to 32 KiB of UTF-8 text with a byte offset for the next page."""
        return workspace.read(path, offset)

    @server.tool()
    def search_text(text: str, path: str = ".") -> dict[str, object]:
        """Search ordinary project files for a literal string using ripgrep."""
        if not text or len(text) > 1024 or "\n" in text:
            raise ValueError("Provide a single nonempty search string")
        return workspace.run(["rg", "--no-config", "--fixed-strings", "--line-number", "--color=never",
                              "--max-count", "50", "--", text, "."], path)

    @server.tool()
    def write_file(path: str, text: str, replace: bool = False) -> str:
        """Create a text file or explicitly replace an existing regular file."""
        workspace.write(path, text, replace)
        return path

    @server.tool()
    def apply_patch(patch: str) -> dict[str, object]:
        """Apply a unified Git diff to the workspace without changing Git's index."""
        return workspace.run(["git", "apply", "--whitespace=nowarn", "-"], stdin=patch.encode("utf-8"))

    @server.tool()
    def move_file(source: str, destination: str) -> str:
        """Rename a regular file. An existing destination causes the operation to fail."""
        workspace.move(source, destination)
        return destination

    @server.tool()
    def delete_file(path: str, confirm: bool = False) -> str:
        """Delete one regular file after explicitly confirming the requested path."""
        if not confirm:
            raise ValueError("Confirm the requested deletion first")
        workspace.remove(path)
        return path

    @server.tool()
    def run_command(argv: list[str], cwd: str = ".", timeout: int = 30) -> dict[str, object]:
        """Run a build, test, Git or DevBlueprint command as an argument array inside Docker."""
        return workspace.run(argv, cwd, timeout)

    @server.tool()
    def git_status() -> dict[str, object]:
        """Report the current branch and changed files in the project."""
        return workspace.run(["git", "status", "--short", "--branch"])

    return server


def seed(root: Path, branch: str, stream) -> None:
    """Import a reviewed Git bundle into a new project volume via the operator's stdin."""
    if any(root.iterdir()):
        raise ValueError("The workspace already contains data. Seed requires an empty project volume.")
    environment = {
        "PATH": "/usr/bin:/bin", "HOME": "/tmp", "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0",
    }
    subprocess.run(["git", "check-ref-format", f"refs/heads/{branch}"],
                   env=environment, check=True, timeout=10)
    # Stage beside the checkout on the same volume, then publish the complete tree with a rename.
    with tempfile.TemporaryDirectory(dir=root.parent, prefix=".blueprint-seed-") as staging:
        temporary = Path(staging)
        bundle = temporary / "project.bundle"
        with bundle.open("wb") as output:
            remaining = 2 * 1024**3
            while data := stream.read(1024 * 1024):
                remaining -= len(data)
                if remaining < 0:
                    raise ValueError("The Git bundle exceeds 2 GiB")
                output.write(data)
        checkout = temporary / "checkout"
        subprocess.run(
            ["git", "-c", "init.templateDir=", "-c", "core.hooksPath=/dev/null", "clone", "--quiet",
             "--single-branch", f"--branch={branch}", "--", str(bundle), str(checkout)],
            env=environment, check=True, timeout=300,
        )
        subprocess.run(["git", "-C", str(checkout), "remote", "remove", "origin"],
                       env=environment, check=True, timeout=10)
        checkout.replace(root)


def main() -> None:
    if not sys.platform.startswith("linux") or os.getuid() == 0:
        raise SystemExit("The remote MCP server requires an unprivileged Linux process")
    if len(sys.argv) == 3 and sys.argv[1] == "--seed":
        try:
            seed(WORKSPACE, sys.argv[2], sys.stdin.buffer)
        except (ValueError, OSError, subprocess.SubprocessError):
            raise SystemExit("Seeding failed. Check the volume, Git bundle and requested branch.") from None
        return
    if len(sys.argv) != 1:
        raise SystemExit("Unexpected workspace arguments")
    create_server(WORKSPACE).run(transport="stdio")


if __name__ == "__main__":
    main()
