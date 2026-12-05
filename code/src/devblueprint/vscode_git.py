"""Add the distributed Git contributions to JSON or JSONC without rewriting existing text."""

import json
import re

from .core import Error, Project, atomic_write, bundled, json_text, read_json


COPILOT = "github.copilot.chat.commitMessageGeneration.instructions"
LABELS = {
    "DevBlueprint: Validate Commits", "DevBlueprint: Changelog Status",
    "DevBlueprint: Scan Missing Changelog Entries", "DevBlueprint: Generate Changelog Prompt",
    "DevBlueprint: Validate Changelog", "DevBlueprint: Release Check",
    "DevBlueprint: Preview Changelog Merge", "DevBlueprint: Record Changelog Entry",
    "DevBlueprint: Review Changelog", "DevBlueprint: Draft Changelog",
    "DevBlueprint: Generate Audit Prompt", "DevBlueprint: Audit Status",
    "DevBlueprint: Generate Release Prompt",
    "DevBlueprint: Suggest Release Version", "DevBlueprint: Check Module Compatibility",
}
DOCUMENTATION_LABELS = {
    "DevBlueprint: Index Documentation", "DevBlueprint: Validate Documentation",
    "DevBlueprint: Synchronize Documentation", "DevBlueprint: Check Documentation Synchronization",
    "DevBlueprint: Synchronize Tags",
    "DevBlueprint: List Tags", "DevBlueprint: Find Document", "DevBlueprint: Generate Documentation Context",
    "DevBlueprint: Repair Changed Links", "DevBlueprint: Preview Link Repair",
    "DevBlueprint: Repair Last Commit Links", "DevBlueprint: Repair Selected Commit Links",
    "DevBlueprint: Repair All Links", "DevBlueprint: Check All Links", "DevBlueprint: Check Changed Links",
}
DOCUMENTATION_INPUTS = {"devblueprintDocumentId", "devblueprintContextDocumentId", "devblueprintLinkCommit"}
AGENT_LABELS = {
    "DevBlueprint: List Skills", "DevBlueprint: Validate Skills", "DevBlueprint: List Workflows",
    "DevBlueprint: Plan Workflow", "DevBlueprint: List Agent Profiles", "DevBlueprint: Prepare Agent Context",
    "DevBlueprint: Validate Required Modules",
}
AGENT_INPUTS = {"devblueprintWorkflow", "devblueprintAgentProfile"}
TOKENS = re.compile(r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/|,(?=\s*[\]}])')


def mask(text: str, *, trailing=False) -> str:
    def substitute(match):
        token = match[0]
        if token.startswith("/") or (trailing and token == ","):
            return "".join(ch if ch in "\r\n" else " " for ch in token)
        return token
    return TOKENS.sub(substitute, text)


def add_items(text: str, key: str, additions: list[dict], *, identity=None) -> tuple[str, list[str]]:
    clean = mask(mask(text), trailing=True)
    decoder = json.JSONDecoder()

    def skip(index):
        return re.compile(r"\s*").match(clean, index).end()

    try:
        document = json.loads(clean)
        if not isinstance(document, dict):
            raise ValueError
        start = skip(0)
        index = skip(start + 1)
        value_end = None
        seen = set()
        while clean[index] != "}":
            name, tail = decoder.raw_decode(clean, index)
            if name in seen:
                raise ValueError
            seen.add(name)
            value_start = skip(skip(tail) + 1)
            value, tail = decoder.raw_decode(clean, value_start)
            if name == key:
                if not isinstance(value, list):
                    raise ValueError
                value_end = tail - 1
            index = skip(tail)
            if clean[index] == ",":
                index = skip(index + 1)
        if value_end is None:
            pos = index
            current = []
        else:
            pos = value_end
            current = document[key]
        if any(not isinstance(item, dict) for item in current):
            raise ValueError
    except (ValueError, IndexError, TypeError):
        raise Error("VS Code configuration is not an editable JSON/JSONC object") from None

    planned, conflicts = [], []
    for addition in additions:
        matches = (
            [item for item in current if item.get(identity) == addition[identity]]
            if identity else [item for item in current if item == addition]
        )
        if not matches:
            planned.append(addition)
        elif identity and matches != [addition]:
            conflicts.append(addition[identity])
    if not planned:
        return text, conflicts
    prior = mask(text)[:pos].rstrip()[-1:]
    delimiter = "" if prior in ("{", "[", ",") else ","
    if value_end is None:
        encoded = json.dumps(key) + ": " + json_text(planned).rstrip()
    else:
        encoded = ",\n  ".join(json.dumps(item, ensure_ascii=False) for item in planned)
    return text[:pos] + delimiter + "\n  " + encoded + "\n" + text[pos:], conflicts


def contributions() -> tuple[list[dict], list[dict], list[dict]]:
    settings = read_json(bundled(".vscode/settings.json"))
    tasks = read_json(bundled(".vscode/tasks.json"))
    return (settings[COPILOT], [task for task in tasks["tasks"] if task["label"] in LABELS],
            [item for item in tasks["inputs"] if item["id"] not in DOCUMENTATION_INPUTS | AGENT_INPUTS])


def merge(project: Project, *, plan: bool) -> dict:
    copilot, tasks, inputs = contributions()
    return merge_files(project, (
        (".vscode/settings.json", [(COPILOT, copilot, None)], {}),
        (".vscode/tasks.json", [("tasks", tasks, "label"), ("inputs", inputs, "id")], {"version": "2.0.0"}),
    ), plan=plan)


def merge_documentation(project: Project, *, plan: bool) -> dict:
    return merge_tasks(project, DOCUMENTATION_LABELS, DOCUMENTATION_INPUTS, plan=plan)


def merge_agents(project: Project, *, plan: bool) -> dict:
    return merge_tasks(project, AGENT_LABELS, AGENT_INPUTS, plan=plan)


def merge_tasks(project: Project, labels: set[str], input_ids: set[str], *, plan: bool) -> dict:
    data = read_json(bundled(".vscode/tasks.json"))
    tasks = [item for item in data["tasks"] if item["label"] in labels]
    inputs = [item for item in data["inputs"] if item["id"] in input_ids]
    return merge_files(project, (
        (".vscode/tasks.json", [("tasks", tasks, "label"), ("inputs", inputs, "id")], {"version": "2.0.0"}),
    ), plan=plan)


def merge_files(project: Project, files: tuple, *, plan: bool) -> dict:
    updates, conflicts = [], []
    for relative, contributions_to_file, default in files:
        path = project.path(relative)
        current = path.read_bytes().decode("utf-8") if path.exists() else json_text(default)
        bom = "\ufeff" if current.startswith("\ufeff") else ""
        result = current.removeprefix("\ufeff")
        for key, incoming, identity in contributions_to_file:
            result, duplicate = add_items(result, key, incoming, identity=identity)
            conflicts.extend(duplicate)
        result = bom + result
        if result != current:
            updates.append((relative, path, result))
    if not plan and not conflicts:
        for _, path, result in updates:
            atomic_write(path, result)
    return {"ok": not conflicts, "plan": plan, "files": [name for name, _, _ in updates],
            "custom_task_conflicts": conflicts}
