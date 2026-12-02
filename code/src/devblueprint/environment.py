"""Docker plans, agent instructions and advisory event policies."""

from __future__ import annotations

import re
from pathlib import Path

from .core import Error, Project, atomic_write, check, json_text, linked, read_yaml
from .modules import assert_trusted_assets, docker_process, effective, lock_check, markdownlint_rules, selected


DEFAULT_SECURITY = [
    "Keep secrets, authentication tokens and AI conversations out of build contexts and image layers.",
    "Use an unprivileged runtime user and avoid privileged containers and the Docker socket.",
    "Pin tool versions and base images; separate persistent data from the image.",
    "Keep development tools out of production unless the application specifically needs them.",
]
COMPATIBLE_AGENTS = {"native", "supported", "not_required"}
DOCKER_TARGETS = ("development", "ci", "production")


def docker_path(project: Project, relative: str) -> Path:
    return project.root if relative == "." else project.path(relative)


def docker_config(project: Project) -> dict:
    if not project.data["docker"]["enabled"]:
        return {"schema_version": 1, "targets": {}}
    data = read_yaml(project.require(project.data["docker"]["config"]))
    check("docker", data)
    for target in data["targets"].values():
        context = docker_path(project, target["context"])
        file = project.path(target["dockerfile"])
        if not file.is_relative_to(context):
            raise Error("Dockerfile must be inside its declared context")
        if target.get("compose"):
            project.path(target["compose"])
    return data


def docker_plan(project: Project, catalog: dict, target: str) -> dict:
    lock = lock_check(project, catalog)
    config = docker_config(project)
    recipe_entries, validators, issues = [], [], []
    if not project.data["docker"]["enabled"]:
        issues.append("Docker is disabled in project.yml")
    if not any(entry["environment"] == "docker" and entry["usage"] == target for entry in project.data["targets"]):
        issues.append(f"No declared Docker target for {target}")
    for name in selected(project, catalog):
        module = catalog[name]
        recipe = module.get("docker", {})
        if target in module.get("targets", {}).get("usages", ()):
            validators.append({"module": name, "scope": "host-or-development-environment"})
        if target not in recipe.get("targets", []):
            if target != "production" and not module.get("activation"):
                issues.append(f"Active module {name} has no Docker recipe for {target}")
            continue
        assert_trusted_assets(project, name, catalog)
        recipe_entries.append({
            "module": name, "recipe": lock["modules"][name]["docker_recipe"], "context": recipe["context"],
            "dependencies": module["dependencies"], "platforms": lock["modules"][name]["platforms"],
            "module_version": module["module_version"], "tool_version": module["tool_version"],
        })
        if not module["platforms"]["docker"]:
            issues.append(f"Active module {name} declares a Docker recipe but lacks Docker compatibility")
        if any(target not in catalog[dep].get("docker", {}).get("targets", []) for dep in module["dependencies"]):
            issues.append(f"A dependency of {name} has no Docker recipe for {target}")
    configured = config["targets"].get(target)
    if configured and not project.path(configured["dockerfile"]).is_file():
        issues.append("Configured Dockerfile is missing")
    return {
        "target": target, "enabled": project.data["docker"]["enabled"], "project": project.data["project"]["id"],
        "languages": project.data["project"]["languages"], "modules": recipe_entries,
        "validation_modules": validators, "issues": issues,
        "application_dockerfile_declared": configured is not None,
        "configuration": {key: value for key, value in configured.items() if key != "test"} if configured else None,
        "files": [
            "project.yml", "blueprint.lock.yml", project.data["docker"]["config"], ".dockerignore",
            project.logical("code"), "docker/",
        ], "security": DEFAULT_SECURITY,
    }


def docker_prompt(project: Project, catalog: dict, target: str, agent: str | None) -> str:
    if agent is None:
        matching = next((option.get("agent") for option in project.data["targets"]
                         if option["platform"] == "docker" and option["usage"] == target and option.get("agent")), None)
        agent = matching or next((name for name, entry in project.data["agents"].items() if entry["enabled"]), None)
    if not agent or not project.data["agents"].get(agent, {}).get("enabled", False):
        raise Error("Select or declare an enabled agent in project.yml")
    plan = docker_plan(project, catalog, target)
    entries = "\n".join(
        f"- {item['module']} {item['tool_version']}: {item['recipe']} (context {item['context']})"
        for item in plan["modules"]
    ) or "- Aucun module actif applicable."
    configuration = plan["configuration"] or {}
    integration = []
    if configuration.get("compose"):
        integration.append(f"Adapter Docker Compose à l'aide de {configuration['compose']}.")
    if configuration.get("devcontainer"):
        integration.append("Créer ou adapter la configuration Dev Containers.")
    if configuration.get("ci"):
        integration.append("Créer ou adapter le workflow GitHub Actions de validation.")
    if not plan["application_dockerfile_declared"]:
        integration.append("Déclarer le Dockerfile applicatif dans la configuration Docker du projet.")
    integration.append("Créer ou adapter Docker Compose si l'application a besoin de services complémentaires.")
    issues = "\n".join("- " + item for item in plan["issues"]) or "- Aucun signalement du plan."
    security = "\n".join("- " + item for item in plan["security"])
    agent_name = "Codex" if agent == "codex" else "Hermes"
    return (
        f"# Demande pour {agent_name}\n\n"
        f"Projet {plan['project']}, cible Docker {target}. Langages déclarés : {', '.join(plan['languages']) or 'à analyser'}.\n"
        "Analyser les contraintes applicatives, runtimes et services avant de modifier les fichiers. "
        f"Examiner {', '.join(plan['files'])}.\n\n"
        f"Réutiliser les installateurs et versions verrouillées des recettes applicables.\n{entries}\n\n"
        f"Traiter les points suivants avant la construction.\n{issues}\n\n"
        "Construire les Dockerfiles adaptés en composant leurs étapes. "
        + " ".join(integration) + "\n"
        "Tester les images et la commande applicative, documenter les choix et préserver les fichiers hors périmètre.\n\n"
        f"Contraintes de construction et d'exécution.\n{security}\n"
    )


def docker_action(project: Project, catalog: dict, target: str, action: str, *, dry_run: bool) -> dict:
    plan = docker_plan(project, catalog, target)
    requested = docker_config(project)["targets"].get(target)
    if not requested or plan["issues"]:
        raise Error("Docker target is not ready. Review blueprint docker plan.", result=plan)
    context = docker_path(project, requested["context"])
    dockerfile = project.require(requested["dockerfile"])
    dockerignore = context / ".dockerignore"
    specialized_ignore = dockerfile.with_name(dockerfile.name + ".dockerignore")
    selected_ignore = specialized_ignore if specialized_ignore.exists() or linked(specialized_ignore) else dockerignore
    if linked(selected_ignore) or not selected_ignore.is_file():
        raise Error("Docker context requires its own .dockerignore")
    if action == "build":
        args = ["build", "-t", requested["image"], "-f", str(dockerfile), str(context)]
    else:
        if not requested.get("test"):
            raise Error("Docker target requires an explicit smoke-test command")
        args = ["run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
                "--security-opt", "no-new-privileges", requested["image"], *requested["test"]]
    if not dry_run:
        docker_process(*args)
    return {"ok": True, "plan": dry_run, "image": requested["image"], "target": target,
            "dockerfile": requested["dockerfile"], "context": requested["context"], "operation": action}


def agents(project: Project, catalog: dict, agent: str) -> dict:
    from .agent_catalog import Catalog

    if not project.data["agents"].get(agent, {}).get("enabled", False):
        raise Error(f"Agent is not enabled: {agent}")
    result = []
    for name in selected(project, catalog):
        compatibility = catalog[name]["agents"].get(agent, "unsupported")
        path = f".blueprint/modules/{name}/instructions.md"
        if name == "graphify":
            path = ".blueprint/modules/graphify/skills/SKILL.md"
        result.append({
            "module": name, "compatibility": compatibility,
            "instructions": path if compatibility in COMPATIBLE_AGENTS and project.path(path).is_file() else None,
        })
    skills = Catalog(project, catalog)
    return {
        "agent": agent, "targets": [target for target in project.data["targets"] if target.get("agent") == agent],
        "start": ["AGENTS.md", "project.yml"], "modules": result,
        "git_instructions": ".blueprint/instructions/git/commit.md"
        if project.path(".blueprint/instructions/git/commit.md").is_file() else None,
        "documentation_instructions": ".blueprint/instructions/documentation.md"
        if project.path(".blueprint/instructions/documentation.md").is_file() else None,
        "execution_instructions": ".blueprint/instructions/execution.md"
        if project.path(".blueprint/instructions/execution.md").is_file() else None,
        "skills": [skills.skill_reference(name, agent)["path"]
                   for name, active in sorted(skills.skill_status(agent).items()) if active],
        "skill_discovery": {
            "codex": "project .agents/skills, explicit $skill-name",
            "hermes": "trust .hermes/skills for OpenSpec and configure .agents/skills in skills.external_dirs",
        }[agent],
    }


def vscode(project: Project, catalog: dict) -> dict:
    return {
        "modules": [
            {"id": name, **catalog[name]["vscode"]}
            for name in selected(project, catalog)
        ],
        "workspace": [".vscode/settings.json", ".vscode/extensions.json", ".vscode/tasks.json"],
    }


def vscode_export(project: Project, catalog: dict, *, plan: bool) -> dict:
    lock_check(project, catalog)
    contributions = vscode(project, catalog)["modules"]
    settings, tasks, extensions = {}, {}, set()
    for fragment in contributions:
        assert_trusted_assets(project, fragment["id"], catalog)
        if fragment["id"] == "markdownlint":
            values = effective(project, catalog, "markdownlint")["values"]
            fragment["settings"]["markdownlint.config"] = markdownlint_rules(catalog["markdownlint"], values)
        for key, value in fragment.get("settings", {}).items():
            if key in settings and settings[key] != value:
                raise Error(f"Conflicting VS Code setting: {key}")
            settings[key] = value
        for task in fragment.get("tasks", []):
            if task["label"] in tasks:
                raise Error(f"Conflicting VS Code task: {task['label']}")
            tasks[task["label"]] = {"type": "process", "problemMatcher": [], **task}
        extensions.update(fragment.get("extensions", []))
    target = ".local/generated/devblueprint.code-workspace"
    workspace = {
        "folders": [{"path": "../.."}],
        "settings": settings,
        "extensions": {"recommendations": sorted(extensions)},
        "tasks": {"version": "2.0.0", "tasks": list(tasks.values())},
    }
    if "graphify" in selected(project, catalog):
        workspace["tasks"]["inputs"] = [{"id": "graphifySearch", "type": "promptString",
                                         "description": "Graphify symbol or search terms"}]
    if not plan:
        atomic_write(project.path(target), json_text(workspace))
    return {"plan": plan, "file": target, "modules": [entry["id"] for entry in contributions]}


def events(project: Project, catalog: dict, event: str | None = None) -> dict:
    contents = read_yaml(project.require(".blueprint/events/catalog.yml"))
    if not isinstance(contents, dict) or set(contents) != {"schema_version", "events"} or (
        type(contents["schema_version"]) is not int or contents["schema_version"] != 1
    ) or not isinstance(contents["events"], list) or any(
        not isinstance(item, str) or not re.fullmatch(r"[a-z]+(?:[._][a-z]+)+", item) for item in contents["events"]
    ):
        raise Error("Invalid event catalog")
    standard = contents["events"]
    if len(set(standard)) != len(standard):
        raise Error("Duplicate event identifier")
    policies = project.data["validation"]["events"]
    if set(policies) - set(standard):
        raise Error("Unknown event in validation policy")
    if event and event not in standard:
        raise Error("Unknown event")
    for name, module in catalog.items():
        if set(module.get("events", [])) - set(standard):
            raise Error(f"Unknown event declared by {name}")
    active = selected(project, catalog)
    return {"simulation": bool(event), "events": [
        {"event": item, "mode": policies.get(item, "disabled"),
         "modules": [name for name in active if item in catalog[name]["events"]]}
        for item in ([event] if event else standard)
    ]}
