"""CLI routing for the Git, changelog and release standard."""

from pathlib import Path

from . import changelog, git_standard as git, release, vscode_git
from .core import Error, Project


def register(commands, action):
    group = action(commands, "git", "validate Git conventions and manage the local hook").add_subparsers(
        dest="operation", required=True)
    validate = action(group, "validate", "validate a proposed message or a committed range")
    validate.add_argument("--message-file", type=Path)
    validate.add_argument("--hook", action="store_true", help="use Git's actual hook context")
    validate.add_argument("--base", help="exclusive first-parent reference")
    validate.add_argument("--head", help="inclusive commit reference")
    hooks = action(group, "hooks", "manage the commit-msg hook").add_subparsers(dest="hook_operation", required=True)
    action(hooks, "install", "install the project hook explicitly", plan=True)
    action(hooks, "uninstall", "remove the DevBlueprint hook", plan=True)
    draft = action(group, "commit-message", "compose and validate an explicit message")
    draft.add_argument("--type", required=True)
    draft.add_argument("--scope")
    draft.add_argument("--emoji")
    draft.add_argument("--description", required=True)
    draft.add_argument("--breaking", action="store_true")
    draft.add_argument("--breaking-note")
    draft.add_argument("--openspec")
    draft.add_argument("--conventional", action="store_true", help="omit the validated Gitmoji prefix for external tools")
    ci = action(group, "ci", "check a GitHub push or pull-request event")
    ci.add_argument("--event-file", type=Path, required=True)
    ci.add_argument("--output", default="artifacts/git")
    group = action(commands, "changelog", "check first-parent coverage and generate a prompt").add_subparsers(
        dest="operation", required=True)
    for name in ("status", "scan", "validate"):
        action(group, name, f"{name} first-parent changelog coverage")
    prompt = action(group, "prompt", "generate a bounded prompt without running an AI")
    prompt.add_argument("--limit", type=int)
    action(group, "diff", "show first-parent comparison commands for a commit").add_argument("commit")
    group = action(commands, "release", "inspect release readiness without publishing").add_subparsers(
        dest="operation", required=True)
    for name in ("plan", "check"):
        sub = action(group, name, f"{name} release readiness")
        sub.add_argument("--ack", choices=release.ACKNOWLEDGEMENTS, action="append", default=[])


def execute(arguments, project: Project) -> dict | str:
    rules = git.policy(project)
    root = git.repo(project)
    operation = arguments.operation
    if arguments.command == "release":
        return release.release(project, rules, set(arguments.ack), check=operation == "check")
    if arguments.command == "changelog":
        if operation == "diff":
            git.require_full_history(root)
            return changelog.details(project, rules, git.commit(root, git.revision(root, arguments.commit)))
        report = changelog.scan(project, rules)
        if operation == "prompt":
            prompt = changelog.prompt(project, rules, report, arguments.limit)
            return {"prompt": prompt} if arguments.json else prompt
        if operation == "status":
            return {key: value for key, value in report.items() if key not in ("integrated", "missing", "exempt")} | {
                "missing_count": len(report["missing"]), "exempt_count": len(report["exempt"]),
            }
        return report
    if operation == "hooks":
        return git.hook_action(project, arguments.hook_operation, plan=arguments.plan)
    if operation == "ci":
        return release.github_event(project, rules, arguments.event_file, arguments.output)
    if operation == "commit-message":
        allowed = rules.data["types"].get(arguments.type)
        if not allowed:
            raise Error("Unconfigured commit type")
        if any("\n" in value or "\r" in value for value in (
            arguments.description, arguments.scope or "", arguments.breaking_note or "", arguments.openspec or "",
        )):
            raise Error("Commit message inputs must be single lines")
        scope = f"({arguments.scope})" if arguments.scope else ""
        bang = "!" if arguments.breaking else ""
        message = f"{arguments.emoji or rules.emoji(allowed[0])} {arguments.type}{scope}{bang}: {arguments.description}"
        footer = []
        if arguments.breaking_note:
            footer.append(f"BREAKING CHANGE: {arguments.breaking_note}")
        if arguments.openspec:
            footer.append(f"OpenSpec: {arguments.openspec}")
        if footer:
            message += "\n\n" + "\n".join(footer)
        result = git.message_result(rules, message)
        if not result["ok"]:
            return result
        if arguments.conventional:
            message = message.partition(" ")[2]
        return result | {"message": message} if arguments.json else message
    if arguments.message_file:
        if arguments.base or arguments.head:
            raise Error("A message file cannot be combined with Git history bounds")
        return git.validate_text(root, rules, arguments.message_file, hook=arguments.hook)
    if arguments.hook:
        raise Error("Hook context requires a message file")
    head = git.revision(root, arguments.head) if arguments.head else None
    sequence = [] if head is None and git.empty_main(root, rules) else git.history(root, rules, at=head)
    first = git.boundary(sequence, rules.data["changelog"]["start_after"])
    if arguments.base:
        first = max(first, git.boundary(sequence, git.revision(root, arguments.base)))
    return git.validate_items(root, rules, sequence[first:])
