"""Scaffold a module draft without exposing it in the child catalog."""

import argparse
import re
from pathlib import Path

from devblueprint.core import check, yaml_text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("module")
    name = parser.parse_args().module
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 80:
        parser.error("module ID must be kebab-case (80 characters maximum)")
    directory = Path(__file__).resolve().parent / "drafts" / name
    directory.mkdir(parents=True, exist_ok=False)
    manifest = {
        "schema_version": 1,
        "id": name,
        "module_version": "0.1.0",
        "tool_version": "0.0.0",
        "description": "Replace with the real tool description before distribution.",
        "category": "cli_tool",
        "platforms": {"windows": False, "linux": False, "docker": False},
        "architectures": ["x64"],
        "dependencies": [],
        "installations": ["project"],
        "implementation": name,
        "operations": ["doctor"],
        "configuration": {"defaults": "config/defaults.yml", "schema": "config/config.schema.json"},
        "agents": {},
        "vscode": {},
        "permissions": [],
        "diagnostics": ["Replace with working diagnostics."],
        "events": [],
    }
    check("module", manifest)
    (directory / "config").mkdir()
    (directory / "module.yml").write_text(yaml_text(manifest), encoding="utf-8")
    (directory / "config/defaults.yml").write_text("schema_version: 1\nvalues: {}\n", encoding="utf-8")
    (directory / "config/config.schema.json").write_text(
        '{"$schema":"https://json-schema.org/draft/2020-12/schema","type":"object","additionalProperties":false}\n',
        encoding="utf-8",
    )
    print(directory)


if __name__ == "__main__":
    main()
