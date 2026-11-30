"""Generate and connect an optional Docker workspace."""

from __future__ import annotations

import base64
import hashlib
import io
import json
import math
import queue
import re
import shutil
import subprocess
import threading
import time
import tomllib
from pathlib import Path
from sys import platform
from zipfile import BadZipFile, ZipFile

import yaml
from packaging.utils import parse_wheel_filename
from packaging.version import Version

from . import __version__, environment, modules
from .core import Error, Project, atomic_write, json_text, linked, lock_for, parse_yaml, read_yaml, user_root, yaml_text

MODULE = "remote-workspace"
LOCAL = ".local/remote-workspace"
DEPLOYMENT = f"{LOCAL}/deployment"
WHEEL = f"devblueprint-{__version__}-py3-none-any.whl"
ASSETS = ("install.py", "instructions.md", "docker/requirements.txt")


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def workspace_name(project: Project) -> str:
    _, relative = modules.configuration_paths(project, MODULE)
    local = project.path(relative)
    if local.is_file():
        layer = read_yaml(local)
        values = layer.get("values") if isinstance(layer, dict) else None
        if not isinstance(values, dict):
            raise Error("Invalid local remote workspace configuration")
        recorded = values.get("workspace_name")
        if recorded is not None:
            if not isinstance(recorded, str) or not re.fullmatch(r"blueprint-[a-z0-9-]{1,52}", recorded):
                raise Error("Invalid workspace name in the local configuration")
            return recorded
    identifier = project.data["project"]["id"][:42].rstrip("-")
    return f"blueprint-{identifier}-{modules.clone_id(project)[:8]}"


def configuration(project: Project, catalog: dict) -> dict:
    result = modules.effective(project, catalog, MODULE)
    for key in ("host", "user", "identity_file", "known_hosts_file", "workspace_name"):
        if result["values"][key] is not None and result["origins"].get(key) != "local":
            raise Error(f"Set {key} in the local module configuration")
    if result["origins"].get("port") not in ("module_default", "local"):
        raise Error("Set port in the local module configuration")
    values = result["values"]
    if not math.isfinite(values["cpu"]):
        raise Error("The CPU limit must be a finite number")
    return values


def init(arguments, project: Project, catalog: dict) -> dict:
    _, relative = modules.configuration_paths(project, MODULE)
    location = project.path(relative)
    layer = read_yaml(location) if location.is_file() else {"schema_version": 1, "values": {}}
    if not isinstance(layer, dict) or not isinstance(layer.get("values"), dict):
        raise Error("Invalid local remote workspace configuration")
    values = dict(layer["values"])
    values.setdefault("workspace_name", workspace_name(project))
    for key in ("mode", "base_image", "cpu", "memory_mb", "host", "port", "user",
                "identity_file", "known_hosts_file", "agents"):
        value = getattr(arguments, key, None)
        if value is not None:
            values[key] = value
    validated = modules.effective(project, catalog, MODULE, values)["values"]
    if not math.isfinite(validated["cpu"]):
        raise Error("The CPU limit must be a finite number")
    if MODULE not in modules.selected(project, catalog):
        modules.set_enabled(project, catalog, MODULE, True, "project", plan=arguments.plan)
    if not arguments.plan:
        atomic_write(location, yaml_text({**layer, "values": values}))
    return {"ok": True, "plan": arguments.plan, "configuration": relative}


def deployment_files(project: Project, catalog: dict, config: dict, wheel: Path) -> dict[str, bytes]:
    plan = environment.docker_plan(project, catalog, "development")
    if plan["issues"]:
        raise Error("Review blueprint docker plan development before generating the workspace",
                    result={"issues": plan["issues"]})
    try:
        name, version, _, tags = parse_wheel_filename(wheel.name)
        if name != "devblueprint" or version != Version(__version__) or not any(
            str(tag) == "py3-none-any" for tag in tags
        ):
            raise ValueError
    except ValueError:
        raise Error(f"Supply a portable DevBlueprint wheel for version {__version__}") from None
    if not wheel.is_file() or wheel.stat().st_size > 32 * 1024 * 1024:
        raise Error("The wheel must be a regular file smaller than 32 MiB")
    package = wheel.read_bytes()
    try:
        with ZipFile(io.BytesIO(package)) as archive:
            if "devblueprint/remote_server.py" not in archive.namelist():
                raise BadZipFile
    except BadZipFile:
        raise Error("Supply a DevBlueprint wheel that includes the remote workspace server") from None
    workspace = workspace_name(project)
    source = modules.assert_trusted_assets(project, MODULE, catalog)
    compose = {
        "name": workspace,
        "services": {
            "workspace": {
                "image": f"{workspace}:{__version__}",
                "build": {
                    "context": ".", "args": {"BASE_IMAGE": config["base_image"], "WHEEL_SHA256": digest(package)},
                },
                "user": "20001:20001", "network_mode": "none", "read_only": True, "init": True,
                "cap_drop": ["ALL"], "security_opt": ["no-new-privileges:true"],
                "cpus": config["cpu"], "mem_limit": f"{config['memory_mb']}m", "pids_limit": 128,
                "logging": {"driver": "none"}, "tmpfs": ["/tmp:rw,nosuid,nodev,size=128m"],
                "environment": {"HOME": "/tmp", "DEVBLUEPRINT_HOME": "/tmp/devblueprint"},
                "volumes": ["project:/workspace"],
            },
        },
        "volumes": {"project": {}},
    }
    launcher = (
        "#!/bin/sh\nset -e\n"
        '[ "$SSH_ORIGINAL_COMMAND" = blueprint-workspace ] || exit 126\n'
        'case "$0" in /*) ;; *) exit 126 ;; esac\n'
        'cd -P "$(/usr/bin/dirname -- "$0")"\n'
        'exec /usr/bin/docker compose --env-file /dev/null -f "$PWD/compose.yaml" '
        f"--project-name {workspace} run -T --rm --no-deps --pull never --name {workspace}-session workspace\n"
    )
    return {
        "Dockerfile": (source / "docker/Dockerfile").read_bytes(),
        "requirements.txt": (source / "docker/requirements.txt").read_bytes(),
        ".dockerignore": b"*\n!Dockerfile\n!requirements.txt\n!devblueprint-*.whl\n",
        WHEEL: package,
        "compose.yaml": yaml_text(compose).encode(),
        "compose.env": b"# No environment overrides.\n",
        "docker-plan.json": json_text(plan).encode(),
        "ssh-launcher.sh": launcher.encode(),
    }


def replace_generated(project: Project, directory: str, files: dict[str, bytes], *, plan: bool) -> list[str]:
    inventory = project.path(f"{directory}/.blueprint-generated.json")
    try:
        old = json.loads(inventory.read_text(encoding="utf-8")) if inventory.is_file() else {}
    except ValueError:
        raise Error("Invalid generated file inventory") from None
    if not isinstance(old, dict):
        raise Error("Invalid generated file inventory")
    obsolete = old.keys() - files.keys()
    if obsolete and (directory != DEPLOYMENT or any(
        not re.fullmatch(r"devblueprint-[a-zA-Z0-9.+]+-py3-none-any\.whl", name) for name in obsolete
    )):
        raise Error("Unexpected generated file inventory. Move the directory aside before regenerating.")
    pending = {}
    originals = {}
    for name in sorted(files.keys() | obsolete):
        path = project.path(f"{directory}/{name}")
        pending[path] = files.get(name)
        originals[path] = path.read_bytes() if path.exists() else None
        if originals[path] is not None and old.get(name) != digest(originals[path]):
            raise Error(f"Generated file was modified: {name}. Preserve it before regenerating.")
    if not plan:
        originals[inventory] = inventory.read_bytes() if inventory.exists() else None
        pending[inventory] = json_text({name: digest(data) for name, data in files.items()}).encode()
        changed = []
        try:
            for path, contents in pending.items():
                if contents is None:
                    path.unlink(missing_ok=True)
                else:
                    atomic_write(path, contents)
                changed.append(path)
        except OSError:
            for path in reversed(changed):
                if originals[path] is None:
                    path.unlink(missing_ok=True)
                else:
                    atomic_write(path, originals[path])
            raise
    return [f"{directory}/{name}" for name in files]


def launch_command(project: Project, config: dict) -> list[str]:
    if config["mode"] == "docker-local":
        compose = project.require(f"{DEPLOYMENT}/compose.yaml")
        name = workspace_name(project)
        env_file = project.require(f"{DEPLOYMENT}/compose.env")
        return ["docker", "compose", "--env-file", str(env_file), "-f", str(compose), "--project-name", name,
                "run", "-T", "--rm", "--no-deps", "--pull", "never", "--name", f"{name}-session", "workspace"]
    required = ("host", "user", "identity_file", "known_hosts_file")
    if any(not config[key] for key in required):
        raise Error("Set host, user, identity_file and known_hosts_file with blueprint remote init")
    identity = Path(config["identity_file"]).expanduser()
    known_hosts = Path(config["known_hosts_file"]).expanduser()
    if not all(path.is_absolute() and path.is_file() for path in (identity, known_hosts)):
        raise Error("Supply absolute paths to an SSH identity and a verified known_hosts file")
    if any(character in str(known_hosts) + str(identity) for character in ('"', '%', '$')):
        raise Error("The SSH file paths contain characters reserved by OpenSSH")
    return [
        "ssh", "-F", "none", "-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10",
        "-o", "ServerAliveInterval=15", "-o", "ServerAliveCountMax=2",
        "-o", "StrictHostKeyChecking=yes", "-o", "GlobalKnownHostsFile=none",
        "-o", f'UserKnownHostsFile="{known_hosts.as_posix()}"',
        "-o", "IdentitiesOnly=yes", "-o", "ForwardAgent=no", "-o", "ClearAllForwardings=yes",
        "-i", identity.as_posix(), "-p", str(config["port"]), "-l", config["user"],
        config["host"], "blueprint-workspace",
    ]


def client_entry(agent: str, argv: list[str]) -> dict:
    entry = {"command": argv[0], "args": argv[1:]}
    if agent == "codex":
        entry.update(startup_timeout_sec=30, tool_timeout_sec=130)
        if platform == "win32" and argv[0] == "docker":
            entry["env_vars"] = ["ProgramFiles"]
    else:
        entry.update(timeout=130)
    return entry


def client_text(agent: str, name: str, entry: dict) -> str:
    if agent == "codex":
        settings = "\n".join(f"{key} = {json.dumps(value, ensure_ascii=False)}" for key, value in entry.items())
        return f"[mcp_servers.{name}]\n{settings}\n"
    return yaml_text({"mcp_servers": {name: entry}})


def parse_client(agent: str, content: str) -> dict:
    try:
        config = tomllib.loads(content) if agent == "codex" else parse_yaml(content, "Hermes configuration")
    except (Error, tomllib.TOMLDecodeError):
        raise Error(f"Invalid {agent} configuration. Review it before making changes.") from None
    if config is None:
        config = {}
    if agent == "hermes" and isinstance(config, dict) and config.get("mcp_servers", {}) is None:
        config["mcp_servers"] = {}
    if not isinstance(config, dict) or not isinstance(config.get("mcp_servers", {}), dict):
        raise Error(f"Unexpected mcp_servers settings in the {agent} configuration")
    return config


def configure_client(path: Path, agent: str, name: str, entry: dict | None, *, plan: bool) -> dict:
    if not path.is_absolute() or linked(path) or not path.parent.is_dir():
        raise Error("Supply an absolute configuration file path with an existing parent directory")
    if plan:
        return edit_client(path, agent, name, entry, plan=True)
    key = digest(str(path.resolve()).casefold().encode())
    with lock_for(user_root() / "remote-client-locks" / f"{key}.lock"):
        return edit_client(path, agent, name, entry, plan=False)


def edit_client(path: Path, agent: str, name: str, entry: dict | None, *, plan: bool) -> dict:
    original = path.read_bytes().decode("utf-8") if path.exists() else ""
    configuration = parse_client(agent, original)
    servers = configuration.get("mcp_servers", {})
    marker = "# DevBlueprint managed MCP"
    newline = "\r\n" if "\r\n" in original else "\n"
    pattern = re.compile(
        rf"(?m)^ *{marker} ([a-f0-9]{{64}}) ([01]) ([a-z0-9,-]+)\r?\n(.*?)^ *{marker} end\r?\n",
        re.DOTALL,
    )
    blocks = list(pattern.finditer(original))
    if len(blocks) > 1:
        raise Error("Multiple managed MCP blocks found. Review your client configuration.")
    clean = original
    managed = {}
    if blocks:
        existing = blocks[0]
        names, contents = existing[3], existing[4]
        if digest((names + "\n" + contents).encode()) != existing[1] or set(names.split(",")) - servers.keys():
            raise Error("The managed connection was edited. Preserve it before making changes.")
        managed = {key: servers[key] for key in names.split(",")}
        start = existing.start() - (len(newline) if existing[2] == "1" else 0)
        restored = ""
        previous = re.match(r"# DevBlueprint previous ([A-Za-z0-9+/=]+)\r?\n", contents)
        if previous:
            restored = base64.b64decode(previous[1], validate=True).decode("utf-8")
        clean = original[:start] + restored + original[existing.end():]
        expected = dict(configuration)
        remaining = {key: value for key, value in servers.items() if key not in managed}
        if remaining:
            expected["mcp_servers"] = remaining
        else:
            expected.pop("mcp_servers", None)
        actual = parse_client(agent, clean)
        if actual.get("mcp_servers") == {}:
            actual.pop("mcp_servers")
        if actual != expected:
            raise Error("Other settings depend on this connection block. Remove the entry in your client editor.")
    if name in servers and name not in managed:
        raise Error("An unmanaged MCP server already uses this name")
    if entry is None:
        managed.pop(name, None)
    else:
        managed[name] = entry
    managed = dict(sorted(managed.items()))

    updated = clean
    if managed:
        if agent == "codex":
            contents = "\n".join(client_text(agent, key, value) for key, value in managed.items())
        else:
            contents = yaml_text({"mcp_servers": managed})
        offset = len(clean)
        end = offset
        previous_line = ""
        indent = ""
        current = parse_client(agent, clean)
        if agent == "codex" and current.get("mcp_servers") == {}:
            inline = re.search(r"(?m)^ *mcp_servers *= *\{ *\} *(?:#[^\n]*)?(?:\r?\n|$)", clean)
            if inline:
                offset, end = inline.span()
                previous_line = base64.b64encode(clean[offset:end].encode()).decode()
                contents = "\n".join(
                    f"mcp_servers.{server_name}.{key} = {json.dumps(value, ensure_ascii=False)}"
                    for server_name, server in managed.items() for key, value in server.items()
                ) + "\n"
        if agent == "hermes" and "mcp_servers" in current:
            syntax = yaml.compose(clean, Loader=yaml.SafeLoader)
            direct = next(((key, value) for key, value in syntax.value if key.value == "mcp_servers"), None)
            if direct is None:
                raise Error("Use a direct mcp_servers mapping for automatic Hermes configuration")
            key, value = direct
            if current["mcp_servers"] == {} and value.start_mark.line == key.start_mark.line:
                offset = clean.rfind("\n", 0, key.start_mark.index) + 1
                next_line = clean.find("\n", value.end_mark.index)
                end = len(clean) if next_line < 0 else next_line + 1
                previous_line = base64.b64encode(clean[offset:end].encode()).decode()
            else:
                if not isinstance(value, yaml.MappingNode) or value.flow_style or not value.value:
                    raise Error("Use an indented mcp_servers mapping for automatic Hermes configuration")
                first_key = value.value[0][0]
                if first_key.start_mark.line <= key.start_mark.line:
                    raise Error("Use a direct mcp_servers mapping for automatic Hermes configuration")
                offset = clean.rfind("\n", 0, first_key.start_mark.index) + 1
                end = offset
                indent = " " * first_key.start_mark.column
                contents = "\n".join(indent + line[2:] for line in contents.splitlines()[1:]) + "\n"
        if previous_line:
            contents = f"# DevBlueprint previous {previous_line}\n" + contents
        contents = contents.replace("\n", newline)
        needs_separator = bool(offset and not clean[:offset].endswith("\n"))
        names = ",".join(managed)
        fingerprint = digest((names + "\n" + contents).encode())
        header = f"{indent}{marker} {fingerprint} {int(needs_separator)} {names}{newline}"
        footer = f"{indent}{marker} end{newline}"
        updated = clean[:offset] + (newline if needs_separator else "") + header + contents + footer + clean[end:]
        expected = parse_client(agent, clean)
        expected["mcp_servers"] = {**expected.get("mcp_servers", {}), **managed}
        if parse_client(agent, updated) != expected:
            raise Error("The MCP entry cannot be inserted without changing existing settings")
    if not plan and updated != original:
        if (path.read_bytes().decode("utf-8") if path.exists() else "") != original:
            raise Error("The client configuration changed during this operation. Try again.")
        atomic_write(path, updated.encode("utf-8"))
    return {"agent": agent, "server": name, "changed": updated != original, "plan": plan}


def probe(argv: list[str], timeout: int) -> dict:
    """Perform a bounded MCP stdio handshake and health check."""
    events = queue.Queue(maxsize=16)
    stop = threading.Event()

    def read(pipe):
        try:
            while not stop.is_set():
                line = pipe.readline(131_073)
                events.put_nowait(line)
                if not line or len(line) > 131_072:
                    break
        except (OSError, queue.Full):
            pass

    deadline = time.monotonic() + timeout
    transport = "SSH" if argv[0] == "ssh" else "Docker"
    try:
        with subprocess.Popen(
            argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        ) as child:
            reader = threading.Thread(target=read, args=(child.stdout,), daemon=True)
            reader.start()

            def send(method, params, request_id=None):
                request = {"jsonrpc": "2.0", "method": method, "params": params}
                if request_id is not None:
                    request["id"] = request_id
                child.stdin.write(json.dumps(request).encode() + b"\n")
                child.stdin.flush()

            def receive(request_id):
                while time.monotonic() < deadline:
                    line = events.get(timeout=max(0, deadline - time.monotonic()))
                    if not line:
                        if transport == "SSH" and child.poll() == 255:
                            raise Error("SSH failed. Check reachability, host identity and the dedicated key.")
                        raise Error(f"{transport} closed the stream. Verify the launcher, image and workspace.")
                    if len(line) > 131_072:
                        raise Error("The MCP endpoint sent a response above the diagnostic limit")
                    message = json.loads(line)
                    if isinstance(message, dict) and message.get("id") == request_id:
                        if message.get("jsonrpc") != "2.0" or "result" not in message:
                            raise Error("The MCP endpoint rejected a diagnostic request")
                        return message["result"]
                raise queue.Empty

            try:
                send("initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                                    "clientInfo": {"name": "blueprint-remote-doctor", "version": __version__}}, 1)
                protocol = receive(1).get("protocolVersion", "")
                if protocol not in ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"):
                    raise Error("The MCP protocol version is unsupported")
                send("notifications/initialized", {})
                send("tools/list", {}, 2)
                tools = {tool["name"] for tool in receive(2)["tools"]}
                expected = {"workspace_health", "workspace_context", "read_file", "write_file", "run_command",
                            "git_status"}
                if expected - tools:
                    raise Error("The MCP endpoint does not expose the expected workspace tools")
                send("tools/call", {"name": "workspace_health", "arguments": {}}, 3)
                health = receive(3)
                data = health.get("structuredContent")
                if health.get("isError") or not isinstance(data, dict) or type(data.get("ok")) is not bool:
                    raise Error("Workspace MCP diagnostic failed. Check the volume permissions.")
                return {"ok": data["ok"], "transport": transport, "protocol": protocol,
                        "tools_available": len(tools), "workspace": data}
            finally:
                stop.set()
                child.stdin.close()
                try:
                    child.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait(timeout=2)
                reader.join(timeout=2)
    except (queue.Empty, subprocess.TimeoutExpired):
        raise Error(f"{transport}/MCP timed out. Verify the launcher and container startup.") from None
    except (KeyError, TypeError, AttributeError, ValueError):
        raise Error("Invalid stdio response from MCP. Check shell startup output and server version.") from None
    except OSError:
        raise Error(f"Cannot start the {transport} client or communicate with MCP") from None


def execute(arguments, project: Project, catalog: dict) -> dict:
    operation = arguments.operation
    plan = getattr(arguments, "plan", False)
    if operation == "init":
        if MODULE not in catalog:
            raise Error("Update this project to a template that distributes remote-workspace")
        if not modules.applicable(project, catalog[MODULE]):
            raise Error("Declare a development target before enabling the remote workspace")
        return init(arguments, project, catalog)
    if operation == "status" and MODULE not in modules.selected(project, catalog):
        return {"ok": True, "enabled": False, "available": MODULE in catalog}
    name = workspace_name(project)
    if operation == "disconnect":
        if arguments.config_file:
            if not arguments.agent:
                raise Error("Select an agent with --agent when changing a client file")
            return configure_client(arguments.config_file, arguments.agent, name, None, plan=plan)
        selected = (arguments.agent,) if arguments.agent else ("codex", "hermes")
        affected = []
        for agent in selected:
            directory = f"{LOCAL}/connections/{agent}"
            filename = ".codex/config.toml" if agent == "codex" else "mcp.yaml"
            if project.path(f"{directory}/{filename}").is_file():
                replace_generated(project, directory, {filename: b""}, plan=plan)
                affected.append(agent)
        return {"plan": plan, "disconnected": affected}
    modules.selected_module(project, catalog, MODULE)
    config = configuration(project, catalog)
    mode = config["mode"]
    if operation == "status":
        return {"ok": True, "enabled": True, "mode": mode, "agents": config["agents"],
                "generated": project.path(f"{DEPLOYMENT}/compose.yaml").is_file()}
    if mode == "local":
        return {"ok": True, "mode": mode, "message": "Use the client's native project tools"}
    if operation in ("generate", "update"):
        wheel = arguments.wheel or project.require(f"{DEPLOYMENT}/{WHEEL}")
        files = deployment_files(project, catalog, config, wheel)
        return {"plan": plan, "workspace": name, "files": replace_generated(project, DEPLOYMENT, files, plan=plan)}
    if operation == "seed":
        if mode != "docker-local":
            raise Error("The Docker host operator must seed a remote workspace before connecting")
        if not arguments.bundle.is_file():
            raise Error("Supply an existing Git bundle")
        command = launch_command(project, config)
        try:
            with arguments.bundle.open("rb") as bundle:
                result = subprocess.run(
                    [*command, "--seed", arguments.branch], stdin=bundle, check=False, timeout=360,
                )
        except OSError:
            raise Error("Cannot start Docker to import the Git bundle") from None
        if result.returncode:
            raise Error("Docker could not import the Git bundle. Check the workspace, branch and image.")
        return {"ok": True, "seeded": True, "workspace": name}
    command = launch_command(project, config)
    if operation in ("test", "doctor"):
        if not shutil.which(command[0]):
            raise Error(f"Install or locate the {command[0]} client before running the diagnostic")
        return probe(command, arguments.timeout)
    if arguments.config_file and not arguments.agent:
        raise Error("Select an agent with --agent when changing a client file")
    selected = (arguments.agent,) if arguments.agent else config["agents"]
    results = []
    for agent in selected:
        entry = client_entry(agent, command)
        if arguments.config_file:
            results.append(configure_client(arguments.config_file, agent, name, entry, plan=plan))
        else:
            filename = ".codex/config.toml" if agent == "codex" else "mcp.yaml"
            text = client_text(agent, name, entry)
            results.extend(replace_generated(project, f"{LOCAL}/connections/{agent}", {filename: text.encode()},
                                             plan=plan))
    return {"ok": True, "plan": plan, "connections": results}
