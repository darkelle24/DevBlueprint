"""Read-only release readiness checks and GitHub event reporting."""

from __future__ import annotations

import re
from pathlib import Path

from . import audit, changelog
from .core import Error, Project, atomic_write, bundled, json_text, linked, read_json, scoped
from .git_standard import (
    SHA, Policy, boundary, changed, commit, empty_main, history, message_result, output, repo, require_full_history,
    query, revision, validate_items, version_sources,
)


ACKNOWLEDGEMENTS = ("tests", "migrations", "notes", "approval", "roadmap")


def release(project: Project, rules: Policy, acknowledgements: set[str], *, check: bool,
            target: str | None = None) -> dict:
    root = repo(project)
    report = changelog.scan(project, rules)
    sequence = [] if empty_main(root, rules) else history(root, rules)
    first = boundary(sequence, rules.data["changelog"]["start_after"])
    version = report["version"]
    if target is not None and not changelog.semver(target):
        raise Error("Target version must be valid Semantic Versioning")
    target = target or version
    preparing = bool(target and target != version)
    tag = rules.data["release"]["tag_prefix"] + target if target else None
    audits = audit.status(project, rules, sequence, target, committed_only=True)
    bump = report["last_version_change"]
    audited_before_bump = True
    if not preparing and bump:
        before_bump = sequence[:sequence.index(bump)]
        prior_review = audit.status(project, rules, before_bump, target, committed_only=True)
        sources = version_sources(rules.data)
        parent = before_bump[-1]
        initial_version, _ = changelog.version(root, rules, parent)
        item = commit(root, bump)
        audited_before_bump = bool(
            prior_review["approved"] and initial_version and sources and len(item.parents) == 1
            and changed(root, item) == {source["path"] for source in sources}
            and all(audit.only_version_edit(root, rules, parent, bump, source, initial_version, target)
                    for source in sources)
        )
    branch = f"refs/heads/{rules.data['main_branch']}"
    on_main = query(root, "symbolic-ref", "-q", "HEAD").stdout.strip() == branch
    statuses = [
        {"check": "main-with-history", "ok": bool(sequence and on_main)},
        {"check": "clean-working-tree", "ok": not output(root, "status", "--porcelain", "--untracked-files=all")},
        {"check": "commit-messages", **validate_items(root, rules, sequence[first:])},
        {"check": "changelog-coverage", "ok": report["ok"], "missing": len(report["missing"]),
         "issues": len(report["issues"])},
        {"check": "product-version", "ok": report["version_state"] == "known" and not report["warnings"]},
        {"check": "independent-audit", "ok": audits["approved"] and audited_before_bump,
         "available": audits["available"], "latest": audits["latest"], "state": audits["latest_state"],
         "audited_before_version_change": audited_before_bump,
         "blocking": audits["blocking"], "issues": audits["issues"]},
        {"check": "version-sources", "ok": bool(version and all(
            changelog.version(root, rules, report["head"], spec=spec) == (version, "known")
            for spec in version_sources(rules.data)
        ))},
        {"check": "available-local-tag", "ok": bool(tag
            and not query(root, "check-ref-format", f"refs/tags/{tag}").returncode
            and not output(root, "tag", "--list", tag).strip())},
    ]
    if rules.data["release"]["monotonic_versions"]:
        changes = [item["sha"] for item in report["missing"] + report["documented"] if item["version_changed"]
                   and item["previous_version"]
                   and changelog.semver(item["version"]) <= changelog.semver(item["previous_version"])]
        valid_target = not preparing or bool(version and changelog.semver(target) > changelog.semver(version))
        statuses.append({"check": "version-precedence", "ok": not changes and valid_target, "commits": changes})
    release_policy = rules.data["release"]
    if release_policy["roadmap"]:
        statuses.append({"check": "roadmap", "ok": project.path(release_policy["roadmap"]).is_file()
                         and "roadmap" in acknowledgements, "evidence": "human"})
    if release_policy["openspec_changes"]:
        directory = project.path(release_policy["openspec_changes"])
        pending = []
        if directory.is_dir():
            for change in sorted(directory.iterdir()):
                if change.name == "archive" or not change.is_dir():
                    continue
                relative = (change / "tasks.md").relative_to(project.root).as_posix()
                source = project.path(relative)
                if not source.is_file() or re.search(r"(?m)^\s*(?:[-*+]|\d+\.)\s+\[ \]", source.read_text(encoding="utf-8")):
                    pending.append(relative)
        statuses.append({"check": "openspec-tasks", "ok": not pending, "pending": pending})
    for item in ("tests", "migrations", "notes", "approval"):
        statuses.append({"check": item, "ok": item in acknowledgements, "evidence": "human"})
    ready = all(status["ok"] for status in statuses)
    return {"ok": ready if check else True, "ready": ready, "project": report["project"], "branch": report["branch"],
            "product_version": version, "target_version": target, "suggested_local_tag": tag, "checks": statuses,
            "schema_version": 1, "head": report["head"], "phase": "pre-version" if preparing else "pre-release",
            "changelog": report["path"]}


def prompt(project: Project, rules: Policy, target: str, agent: str) -> str:
    if not changelog.semver(target):
        raise Error("Target version must be valid Semantic Versioning")
    report = changelog.scan(project, rules)
    sequence = [] if not report["head"] else history(project.root, rules, at=report["head"])
    audits = audit.status(project, rules, sequence, target)
    source = bundled(".blueprint/prompts/release.md").read_text(encoding="utf-8").strip()
    return source + "\n\n" + audit.context(project, rules, report, audits, agent=agent, scope="release") + (
        f'\nContrôle candidat \x60blueprint release check --version {target}\x60.'
        f'\nAudit préalable \x60blueprint audit prompt --scope release --version {target} --agent {agent}\x60.\n'
    )


def event_sha(value: object, *, allow_null: bool = False) -> str | None:
    if not isinstance(value, str) or not SHA.fullmatch(value):
        raise Error("GitHub event contains an invalid history bound")
    if set(value) == {"0"}:
        if allow_null:
            return None
        raise Error("GitHub event has an empty Git object ID")
    return value


def analyze_event(project: Project, rules: Policy, event: dict, *, event_name: str | None = None,
                  event_ref: str | None = None) -> tuple[dict, str]:
    root = repo(project)
    branch = rules.data["main_branch"]
    if "pull_request" in event:
        pr = event["pull_request"]
        if pr["base"]["ref"] != branch:
            return {"ok": True, "status": "skipped", "event": "pull_request"}, ""
        require_full_history(root)
        base, head = event_sha(pr["base"]["sha"]), event_sha(pr["head"]["sha"])
        revision(root, base)
        revision(root, head)
        output(root, "merge-base", base, head)
        shas = output(root, "rev-list", "--reverse", f"{base}..{head}").splitlines()
        messages = validate_items(root, rules, shas)
        title = (message_result(rules, pr["title"], subject_only=True)
                 if rules.data["validate_pr_title"] else {"ok": True, "issues": []})
        return {"ok": messages["ok"] and title["ok"], "status": "checked", "event": "pull_request",
                "commits": messages, "title": {key: title[key] for key in ("ok", "issues")},
                "base": base, "head": head}, ""
    if event_name == "workflow_dispatch":
        if event_ref != f"refs/heads/{branch}":
            return {"ok": True, "status": "skipped", "event": "workflow_dispatch"}, ""
        report = changelog.scan(project, rules, at=revision(root, "HEAD"))
        messages = validate_items(root, rules, report["integrated"])
        protected = not any(issue["code"] == "maintenance-altered-history" for issue in report["issues"])
        return {
            "ok": messages["ok"] and protected and (report["ok"] or not rules.data["changelog"]["blocking_push"]),
            "status": "complete" if report["ok"] else "changelog-incomplete", "event": "workflow_dispatch",
            "commits": messages, "coverage": report,
        }, changelog.prompt(project, rules, report)
    if event["ref"] != f"refs/heads/{branch}" or event.get("deleted"):
        return {"ok": True, "status": "skipped", "event": "push"}, ""
    if event.get("forced"):
        raise Error("GitHub reported a forced push. Review the rewritten history and changelog references.")
    before, head = event_sha(event["before"], allow_null=True), event_sha(event["after"])
    revision(root, head)
    report = changelog.scan(project, rules, at=head, before=before)
    sequence = history(root, rules, at=head)
    start = max(boundary(sequence, before), boundary(sequence, rules.data["changelog"]["start_after"]))
    messages = validate_items(root, rules, sequence[start:])
    protected = not any(issue["code"] == "maintenance-altered-history" for issue in report["issues"])
    ok = messages["ok"] and protected and (report["ok"] or not rules.data["changelog"]["blocking_push"])
    return {"ok": ok, "status": "complete" if report["ok"] else "changelog-incomplete", "event": "push",
            "commits": messages, "coverage": report, "before": before, "after": head}, changelog.prompt(project, rules, report)


def github_event(project: Project, rules: Policy, event_path, report_dir: str, *,
                 event_name: str | None = None, event_ref: str | None = None) -> dict:
    try:
        raw = read_json(event_path)
        result, prompt = analyze_event(project, rules, raw, event_name=event_name, event_ref=event_ref)
    except (Error, KeyError, TypeError, AttributeError) as exc:
        message = str(exc) if isinstance(exc, Error) else "Invalid GitHub event structure"
        result = {"ok": False, "status": "history-or-event-error", "error": message}
        prompt = ""
    path = Path(report_dir)
    if path.is_absolute():
        if linked(path) or not path.is_dir() or any(path.iterdir()):
            raise Error("An absolute report directory must be an existing, empty, regular directory")
        directory = path.resolve()
    else:
        directory = project.path(report_dir)
    if not prompt:
        prompt = "# Changelog\n\nAucun lot produit. Consulter git-report.json pour le statut.\n"
    for name, contents in {"git-report.json": json_text(result), "changelog-prompt.md": prompt}.items():
        atomic_write(scoped(directory, name), contents)
    return result
