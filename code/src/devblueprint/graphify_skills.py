"""Project-scoped Skill exposure without invoking Graphify's hook installer."""
import os
import sys
from pathlib import Path

from . import modules
from .core import Error, json_text, read_json, scoped
from .distribution import apply_changes, current_bytes
from .external_tools import available_command

RECEIPT = ".local/generated/graphify-skills.json"
SKILL = "blueprint-graphify"
BASE = f".agents/skills/{SKILL}"
FILES = {f"{BASE}/SKILL.md", f"{BASE}/query.md"}


def navigation_reference(reference):
    # Reuse the upstream traversal table. Later examples assume graphify-out and
    # bypass DevBlueprint's scope, so expose only the applicable section.
    source = reference.read_text(encoding="utf-8")
    start = source.find("Two traversal modes")
    end = source.find("First check the graph exists:", start)
    if start < 0 or end < 0:
        raise Error("Graphify navigation reference differs from the locked format")
    return ("# Navigation Graphify\n\n" + source[start:end].strip() +
            "\n\nDevBlueprint utilise le parcours BFS avec une profondeur bornée. "
            "Pour suivre un lien entre deux symboles, utiliser `blueprint graphify path`.\n").encode()


def sync(project, context=None):
    receipt = project.path(RECEIPT)
    previous = read_json(receipt) if receipt.is_file() else {}
    if not isinstance(previous, dict) or set(previous) - FILES:
        raise Error("Invalid Graphify skill receipt")
    wanted = {}
    if context and any(v.get("enabled") for v in project.data["agents"].values()):
        command = available_command(context)
        root = Path(command[0]).parent.parent
        # The wheel ships separate Codex and Hermes (claw) references.
        lib = "Lib/site-packages" if os.name == "nt" else f"lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages"
        runtime = "codex" if project.data["agents"].get("codex", {}).get("enabled") else "claw"
        reference = scoped(root, f"{lib}/graphify/skills/{runtime}/references/query.md")
        wanted = {f"{BASE}/SKILL.md": (context.source / "skills/SKILL.md").read_bytes(),
                  f"{BASE}/query.md": navigation_reference(reference)}
    pending = {}
    for name in previous.keys() | wanted.keys():
        before, after = current_bytes(project, name), wanted.get(name)
        if before is not None and modules.text_hash(before) != previous.get(name):
            raise Error(f"Preserve or move the customized Graphify Skill before continuing: {name}")
        if before != after:
            pending[name] = (before, after)
    after = json_text({k: modules.text_hash(v) for k, v in wanted.items()}).encode() if wanted else None
    before = current_bytes(project, RECEIPT)
    if before != after:
        pending[RECEIPT] = (before, after)
    apply_changes(project, pending)
    return {"skills": sorted(wanted)}
