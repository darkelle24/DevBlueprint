"""Discover reusable Skills and prepare bounded plans without running an agent."""

from __future__ import annotations

import re
from graphlib import CycleError, TopologicalSorter
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

from .core import Error, Project, check, json_text, linked, parse_yaml, read_json, read_yaml
from .doc_network import Network
from .documentation import read_front_matter
from .modules import selected, text_hash


CATALOG = ".blueprint/agents/catalog.yml"
KINDS = ("skills", "workflows", "profiles", "models")
RUNTIMES = ("codex", "hermes")
MODES = ("autonomous", "guided", "constrained")
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
DOCUMENT_ID = re.compile(r"(?:DISC|DEC|DES|ARC|GUIDE|REF|REV)-[0-9]{3,}")


def require_items(names, catalog, label: str) -> None:
    missing = sorted(set(names) - catalog.keys())
    if missing:
        raise Error(f"{label}: unknown entries: {', '.join(missing)}")


def native_metadata(path: Path, name: str) -> str:
    with path.open("rb") as file:
        # Skills have small selection metadata. Bound the read even for malformed files.
        header = read_front_matter(BytesIO(file.read(8192)))
    if header is None:
        raise Error(f"{name}: Skill requires YAML front matter")
    metadata = parse_yaml(header, f"{name} Skill")
    if not isinstance(metadata, dict) or metadata.get("name") != name or not (
        isinstance(metadata.get("description"), str) and 0 < len(metadata["description"].strip()) <= 1024
    ):
        raise Error(f"{name}: invalid Skill name or description")
    return metadata["description"].strip()


class Catalog:
    def __init__(self, project: Project, modules: dict):
        self.project = project
        self.modules = modules
        self.active_modules = set(selected(project, modules))
        self.items = {kind: {} for kind in KINDS}
        filename = project.path(CATALOG)
        if filename.is_file():
            self.merge(read_yaml(filename), "blueprint")
        configured = project.path(f"{project.logical('configuration')}/agents.yml")
        if configured.is_file():
            self.merge(read_yaml(configured), "project")
        self.discover_native()
        self.validate()

    def merge(self, data: dict, owner: str) -> None:
        check("agent-catalog", data)
        for kind in KINDS:
            entries = data.get(kind, {})
            if entries.keys() & self.items[kind].keys():
                raise Error(f"Duplicate {kind} identifier")
            if kind == "skills" and any(value["owner"] != owner for value in entries.values()):
                raise Error("Skill ownership differs from its catalog source")
            if kind == "skills" and owner == "project" and any(
                name == "openspec" or name.startswith("openspec-") for name in entries
            ):
                raise Error("OpenSpec Skill names belong to OpenSpec")
            self.items[kind].update(entries)

    def discover_native(self) -> None:
        from .external_tools import openspec_skill_files

        skills = self.items["skills"]
        official_files = openspec_skill_files(self.project) if "openspec" in self.active_modules else {}
        for directory, runtimes in ((".agents/skills", list(RUNTIMES)), (".hermes/skills", ["hermes"])):
            root = self.project.path(directory)
            if not root.is_dir():
                continue
            for folder in sorted(root.iterdir()):
                name = folder.name
                if not ID.fullmatch(name) or len(name) > 80:
                    continue
                if linked(folder):
                    raise Error(f"Linked Skill directory: {name}")
                relative = f"{directory}/{name}/SKILL.md"
                if not self.project.path(relative).is_file():
                    continue
                official = name == "openspec" or name.startswith("openspec-")
                if official and relative not in official_files:
                    continue
                if official and text_hash(self.project.require(relative).read_bytes()) != official_files[relative]:
                    raise Error(f"OpenSpec Skill has local changes: {relative}")
                if name in skills:
                    if skills[name]["source"] != relative and not (
                        official and skills[name]["type"] == "module"
                    ):
                        raise Error(f"Duplicate native Skill: {name}")
                    if official and directory == ".hermes/skills":
                        native_metadata(self.project.path(relative), name)
                        skills[name]["runtime_sources"]["hermes"] = relative
                        skills[name]["runtimes"] = [runtime for runtime in RUNTIMES
                                                    if runtime in skills[name]["runtime_sources"]]
                    continue
                graph_skill = False
                if name == "blueprint-graphify" and directory == ".agents/skills":
                    receipt = self.project.path(".local/generated/graphify-skills.json")
                    if receipt.is_file():
                        if "graphify" not in self.active_modules:
                            continue
                        graph_skill = True
                        if read_json(receipt).get(relative) != text_hash(self.project.require(relative).read_bytes()):
                            raise Error(f"Graphify Skill has local changes: {relative}")
                module_owner = "openspec" if official else "graphify" if graph_skill else None
                native_runtimes = ["codex"] if official and directory == ".agents/skills" else runtimes
                skills[name] = {
                    "version": self.modules[module_owner]["tool_version"] if module_owner else None,
                    "source": relative, "owner": module_owner or "project",
                    "type": "module" if module_owner else "fundamental", "runtimes": native_runtimes,
                    "runtime_sources": dict.fromkeys(native_runtimes, relative),
                    "modules": [module_owner] if module_owner else [], "commands": [],
                    "depends_on": [], "references": [],
                }

    def validate(self) -> None:
        skills = self.items["skills"]
        for name, skill in skills.items():
            expected = f"/{name}/SKILL.md"
            if not skill["source"].endswith(expected) or not skill["source"].startswith((".agents/skills/", ".hermes/skills/")):
                raise Error(f"{name}: unexpected Skill path")
            skill["description"] = native_metadata(self.project.require(skill["source"]), name)
            require_items(skill["depends_on"], skills, name)
            require_items(skill["modules"], self.modules, name)
            for reference in skill["references"]:
                self.project.require(reference)
        graph = {name: skill["depends_on"] for name, skill in skills.items()}
        try:
            self.skill_order = list(TopologicalSorter(graph).static_order())
        except CycleError:
            raise Error("Cyclic Skill dependencies") from None
        for name, workflow in self.items["workflows"].items():
            require_items(workflow["modules"], self.modules, name)
            require_items(workflow["preload"], skills, name)
            ids = set()
            for step in workflow["steps"]:
                if step["id"] in ids:
                    raise Error(f"{name}: duplicate workflow step")
                ids.add(step["id"])
                require_items([*step["skills"], *step["optional_skills"]], skills, name)
        for name, profile in self.items["profiles"].items():
            require_items([profile["workflow"]], self.items["workflows"], name)
            require_items(profile["preload"] + profile["on_demand"] + profile["disabled"], skills, name)
            if (set(profile["preload"] + profile["on_demand"]) & set(profile["disabled"])
                    or set(profile["preload"]) & set(profile["on_demand"])):
                raise Error(f"{name}: Skill selections overlap")
            if profile["mode"] == "constrained" and not profile["limits"]["stop_on_error"]:
                raise Error(f"{name}: constrained profiles must stop on blocking errors")
        for name, model in self.items["models"].items():
            evidence = model["evaluation"].get("evidence")
            if model["evaluation"]["status"] == "verified" and (not evidence or not model.get("revision")):
                raise Error(f"{name}: verified model requires a revision and local evidence")
            if evidence:
                self.project.require(evidence)

    def get(self, kind: str, name: str) -> dict:
        require_items([name], self.items[kind], kind)
        return self.items[kind][name]

    def runtime(self, requested: str | None) -> str:
        enabled = [name for name in RUNTIMES if self.project.data["agents"].get(name, {}).get("enabled")]
        if requested is None and enabled:
            return enabled[0]
        if requested not in enabled:
            raise Error(f"Runtime is not enabled: {requested or 'configure agents in project.yml'}")
        return requested

    def skill_status(self, runtime: str | None) -> dict:
        active = {}
        for name in self.skill_order:
            skill = self.items["skills"][name]
            active[name] = ((runtime is None or runtime in skill["runtimes"])
                            and set(skill["modules"]) <= self.active_modules
                            and all(active[dependency] for dependency in skill["depends_on"]))
        return active

    def plan(self, *, runtime=None, mode=None, profile=None, model=None, workflow=None,
             step=None, change=None, skill=None, context=False, document=None, tag=None, query=None) -> dict:
        model_data = self.get("models", model) if model else None
        profile_data = self.get("profiles", profile) if profile else None
        runtime = self.runtime(runtime or (model_data["runtime"] if model_data else None))
        if model_data and runtime != model_data["runtime"]:
            raise Error(f"{model}: model runtime differs from the plan")
        if profile_data and runtime not in profile_data["runtimes"]:
            raise Error(f"{profile}: profile is incompatible with {runtime}")
        if profile_data and profile_data["permissions"]["require_isolation"]:
            raise Error("This plan requires isolation. DevBlueprint has no enforceable runtime isolation adapter.")
        if mode is None:
            if profile_data:
                mode = profile_data["mode"]
            elif model_data:
                mode = model_data["mode"] if model_data["evaluation"]["status"] == "verified" else "guided"
            else:
                mode = self.project.data["agents"][runtime].get("mode", "autonomous")
        if profile_data and mode != profile_data["mode"]:
            raise Error(f"{profile}: profile requires mode {profile_data['mode']}")
        if mode == "constrained" and not profile_data:
            raise Error("Constrained mode requires a profile")
        if mode == "autonomous" and model_data and (
            model_data["evaluation"]["status"] != "verified"
            or any(model_data["capabilities"].get(key) != "verified" for key in (
                "tool_calling", "skill_selection", "autonomous_planning", "instruction_following",
            ))
        ):
            raise Error(f"{model}: autonomous mode requires verified model capabilities")
        if profile_data and workflow and workflow != profile_data["workflow"]:
            raise Error(f"{profile}: profile requires workflow {profile_data['workflow']}")
        workflow = workflow or (profile_data["workflow"] if profile_data else None)
        active = self.skill_status(runtime)
        disabled = set(profile_data["disabled"]) if profile_data else set()
        for name in self.skill_order:
            if name in disabled or any(not active[dep] for dep in self.items["skills"][name]["depends_on"]):
                active[name] = False
        preload = list(profile_data["preload"] if profile_data else [])
        if skill:
            preload.append(skill)
        plan = {"runtime": runtime, "mode": mode, "model": model, "profile": profile, "workflow": workflow,
                "steps": [], "execution": "planning-only", "restrictions_enforced_by_runtime": False}
        if model_data:
            plan["declared_model_budget"] = model_data["context"]
        if workflow:
            definition = self.get("workflows", workflow)
            missing = set(definition["modules"]) - self.active_modules
            if missing:
                raise Error(f"{workflow}: inactive modules: {', '.join(sorted(missing))}")
            preload.extend(definition["preload"])
            plan["modules"] = definition["modules"]
            plan["steps"] = [
                {**item, "optional_skills": [name for name in item["optional_skills"] if active[name]]}
                for item in definition["steps"] if step is None or item["id"] == step
            ]
        if step is not None and not plan["steps"]:
            raise Error(f"Unknown workflow step: {step}")
        required = set(preload)
        for item in plan["steps"]:
            required.update(item["skills"])
        for name in sorted(required):
            if not active.get(name):
                raise Error(f"Required Skill is unavailable for {runtime}: {name}")
        dependencies = {}
        for name in self.skill_order:
            ancestors = self.items["skills"][name]["depends_on"]
            dependencies[name] = sorted(set(ancestors).union(*(dependencies[item] for item in ancestors)))
        plan["skill_dependencies"] = {name: dependencies[name] for name in sorted(required) if dependencies[name]}
        preload = list(dict.fromkeys(preload))
        if len(preload) > 8:
            raise Error("The plan exceeds its eight-Skill preload limit")
        plan["preload"] = [self.skill_reference(name, runtime) for name in preload]
        if profile_data:
            on_demand = [name for name in profile_data["on_demand"] if active[name]]
            plan.update(limits=profile_data["limits"], permissions=profile_data["permissions"], on_demand=on_demand)
        if change:
            if not ID.fullmatch(change) or len(change) > 80 or change == "archive" or "openspec" not in self.active_modules:
                raise Error("Expected an active OpenSpec change identifier")
            plan["openspec_change"] = self.project.require(f"openspec/changes/{change}/proposal.md").relative_to(
                self.project.root,
            ).as_posix()
        if context:
            limits = profile_data["context"] if profile_data else {
                "max_documents": 5, "relation_depth": 1, "max_bytes": 16384,
            }
            plan.update(self.prepare_context(limits, document=document, tag=tag, query=query))
        return plan

    def skill_reference(self, name: str, runtime: str) -> dict:
        skill = self.get("skills", name)
        return {"id": name, "path": skill.get("runtime_sources", {}).get(runtime, skill["source"])}

    def prepare_context(self, limits: dict, *, document=None, tag=None, query=None) -> dict:
        if document is not None and not DOCUMENT_ID.fullmatch(document):
            raise Error("Expected a document ID")
        references = []
        if document or tag or query:
            network = Network(self.project)
            network.require_valid()
            maximum = limits["max_documents"]
            if query:
                selection = network.search(SimpleNamespace(
                    query=query, content=False, type=None, tag=None, status=None, relation=None,
                    target=None, limit=maximum, include_archived=False,
                ))
            else:
                selection = network.selection(document_id=document, name=tag, depth=limits["relation_depth"],
                                              limit=maximum)
            references = [{key: item[key] for key in ("id", "path", "type", "depth")}
                          for item in selection["documents"]]
            truncated = selection["truncated"]
        else:
            truncated = False
        result = {"documents": references, "document_limit": limits["max_documents"],
                  "relation_depth": limits["relation_depth"], "context_truncated": truncated,
                  "context_bytes_limit": limits["max_bytes"]}
        while True:
            size = len(json_text(result).encode("utf-8"))
            if size <= limits["max_bytes"]:
                return {**result, "document_context_bytes": size}
            references.pop()
            result["context_truncated"] = True
