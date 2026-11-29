"""Read-only release readiness checks and GitHub event reporting."""

from __future__ import annotations

import re
from pathlib import Path

from . import changelog
from .core import Error, Project, atomic_write, json_text, linked, read_json, scoped
from .git_standard import (
    SHA, Policy, boundary, empty_main, history, message_result, output, repo, require_full_history,
    query, revision, validate_items,
)


ACKNOWLEDGEMENTS = ("tests", "migrations", "notes", "approval", "roadmap")


def release(project: Project, rules: Policy, acknowledgements: set[str], *, check: bool) -> dict:
    root = repo(project)
    report = changelog.scan(project, rules)
    sequence = [] if empty_main(root, rules) else history(root, rules)
    first = boundary(sequence, rules.data["changelog"]["start_after"])
    version = report["version"]
    tag = rules.data["release"]["tag_prefix"] + version if version else None
    branch = f"refs/heads/{rules.data['main_branch']}"
    on_main = query(root, "symbolic-ref", "-q", "HEAD").stdout.strip() == branch
    statuses = [
        {"check": "main-with-history", "ok": bool(sequence and on_main)},
        {"check": "clean-working-tree", "ok": not output(root, "status", "--porcelain", "--untracked-files=all")},
        {"check": "commit-messages", **validate_items(root, rules, sequence[first:])},
        {"check": "changelog-coverage", "ok": report["ok"], "missing": len(report["missing"]),
         "issues": len(report["issues"])},
        {"check": "product-version", "ok": report["version_state"] == "known" and not report["warnings"]},
        {"check": "available-local-tag", "ok": bool(tag
            and not query(root, "check-ref-format", f"refs/tags/{tag}").returncode
            and not output(root, "tag", "--list", tag).strip())},
    ]
    if rules.data["release"]["monotonic_versions"]:
        changes = []
        for index in range(max(1, first), len(sequence)):
            sha = sequence[index]
            current, _ = changelog.version(root, rules, sha)
            previous, _ = changelog.version(root, rules, sequence[index - 1])
            if current and previous and current != previous and changelog.semver(current) <= changelog.semver(previous):
                changes.append(sha)
        statuses.append({"check": "version-precedence", "ok": not changes, "commits": changes})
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
            "product_version": version, "suggested_local_tag": tag, "checks": statuses,
            "changelog": report["path"]}


def event_sha(value: object, *, allow_null: bool = False) -> str | None:
    if not isinstance(value, str) or not SHA.fullmatch(value):
        raise Error("GitHub event contains an invalid history bound")
    if set(value) == {"0"}:
        if allow_null:
            return None
        raise Error("GitHub event has an empty Git object ID")
    return value


def analyze_event(project: Project, rules: Policy, event: dict) -> tuple[dict, str]:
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
    ok = messages["ok"] and (report["ok"] or not rules.data["changelog"]["blocking_push"])
    return {"ok": ok, "status": "complete" if report["ok"] else "changelog-incomplete", "event": "push",
            "commits": messages, "coverage": report, "before": before, "after": head}, changelog.prompt(project, rules, report)


def github_event(project: Project, rules: Policy, event_path, report_dir: str) -> dict:
    try:
        raw = read_json(event_path)
        result, prompt = analyze_event(project, rules, raw)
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
