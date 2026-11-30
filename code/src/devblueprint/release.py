"""Read-only release readiness checks and GitHub event reporting."""

from __future__ import annotations

import re
from contextlib import nullcontext
from pathlib import Path

from . import audit, changelog, modules, release_ledger, release_manager, versions
from .core import Error, Project, atomic_write, bundled, json_text, linked, read_json, scoped
from .git_standard import (
    SHA, Policy, boundary, changed, commit, empty_main, history, message_result, output, repo, require_full_history,
    query, revision, validate_items, version_sources,
)


ACKNOWLEDGEMENTS = ("tests", "migrations", "notes", "approval", "roadmap")


def release(project: Project, rules: Policy, acknowledgements: set[str], *, check: bool,
            target: str | None = None, exact: bool = False, draft: dict | None = None) -> dict:
    root = repo(project)
    sequence = [] if empty_main(root, rules) else history(root, rules)
    head = sequence[-1] if sequence else None
    read_at = head if exact else None
    report = changelog.scan(project, rules, at=read_at)
    first = boundary(sequence, rules.data["changelog"]["start_after"])
    version = report["version"]
    if target is not None and not changelog.semver(target):
        raise Error("Target version must be valid Semantic Versioning")
    target = target or version
    preparing = bool(target and target != version)
    tag = rules.data["release"]["tag_prefix"] + target if target else None
    ledger = release_ledger.load(project, read_at)
    if draft is not None and ledger is not None:
        ledger = ledger | {"target": target, "versions": ledger["versions"] | {target: draft}}
    if ledger is not None and target:
        release_ledger.target_version(target, release_ledger.settings(ledger))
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
            and query(root, "show-ref", "--verify", "--quiet", f"refs/tags/{tag}").returncode == 1)},
    ]
    if ledger is not None and target:
        equivalents = [row["tag"] for row in release_manager.tags(project, rules, sequence)
                       if versions.compare(versions.require(row["version"]), versions.require(target)) == 0]
        statuses.append({"check": "unused-semver-precedence", "ok": not equivalents, "tags": equivalents})
    if rules.data["release"]["monotonic_versions"]:
        changes = [item["sha"] for item in report["missing"] + report["documented"] if item["version_changed"]
                   and item["previous_version"]
                   and versions.compare(versions.require(item["version"]), versions.require(item["previous_version"])) <= 0]
        valid_target = not preparing or bool(version and changelog.semver(target) > changelog.semver(version))
        statuses.append({"check": "version-precedence", "ok": not changes and valid_target, "commits": changes})
    release_policy = rules.data["release"]
    if release_policy["roadmap"]:
        statuses.append({"check": "roadmap", "ok": project.path(release_policy["roadmap"]).is_file()
                         and "roadmap" in acknowledgements, "evidence": "human"})
    plan = []
    if ledger is not None and target:
        plan, extra = structured_checks(project, rules, ledger, target, sequence, version, audits, preparing)
        statuses.extend(extra)
    elif release_policy["openspec_changes"]:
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
            "changelog": report["path"], "audit_plan": plan}


def structured_checks(project, rules, ledger, target, sequence, declared, audits, preparing):
    policy = release_ledger.settings(ledger)
    candidate = ledger["versions"].get(target, {})
    version = versions.require(target)
    current = versions.parse(declared)
    final = version.truncate()
    previous = current if current and current.truncate() != final else versions.parse(candidate.get("previous"))
    kind = versions.kind(final, previous)
    head = sequence[-1] if sequence else None
    tagged = release_manager.tags(project, rules, sequence)
    prior = next((tag for tag in tagged if tag["version_matches"] and not tag["prerelease"]), None)
    if prior and versions.require(prior["version"]) < final:
        previous = versions.require(prior["version"])
        kind = versions.kind(final, previous)
    start = boundary(sequence, prior["commit"]) if prior else 0
    commits = [commit(project.root, sha) for sha in sequence[start:]]
    touched = sorted(set().union(*(changed(project.root, item) for item in commits)))
    messages = [message_result(rules, item.message, merge=len(item.parents) > 1, email=item.email)
                for item in commits]
    rows = [row for row in release_manager.entry_rows(ledger, release_ledger.positions(sequence))
            if row["sha"] in sequence[start:]]
    changes = release_manager.targeted_changes(ledger, target)
    breaking = (any(row.get("compatibility") == "breaking" for row in [candidate, *rows, *changes])
                or any(item["breaking"] for item in messages))
    feature = (any(item.get("change_type") == "feat" for item in changes)
               or bool(prior and any(item["type"] == "feat" for item in [*messages, *rows])))
    minimum = release_manager.minimum_kind(previous or current, policy, breaking=breaking, feature=feature)
    levels = ("PATCH", "MINOR", "MAJOR")
    plan = release_manager.audit_plan(policy, kind, touched, breaking=breaking)
    statuses = [
        {"check": "release-summary", "ok": bool(candidate.get("summary"))},
        {"check": "release-record", "ok": candidate.get("status") in {"planned", "in-development"}},
        {"check": "release-target", "ok": ledger.get("target") in {None, target}},
        {"check": "release-type-compatibility", "ok": levels.index(kind) >= levels.index(minimum),
         "actual": kind, "minimum": minimum},
        {"check": "compatibility", "ok": candidate.get("compatibility") in {"compatible", "breaking"}
         and (not breaking or kind != "PATCH" and bool(candidate.get("migrations")))},
    ]
    if "global" in plan:
        statuses.append({"check": "global-audit", "ok": any(
            report["independent"] and report["verdict"] == "approved" and report["scope"] == "global"
            and report["target_version"] == target and report["state"] in {"exact", "evidence-only", "version-only"}
            for report in audits["reports"]
        )})
    if "architecture" in plan:
        statuses.append({"check": "architecture-audit", "ok": any(
            report["independent"] and report["verdict"] == "approved" and report["scope"] == "architecture"
            and report["target_version"] == target and report["state"] in {"exact", "evidence-only", "version-only"}
            for report in audits["reports"]
        )})
    if "roadmap" in plan and not rules.data["release"]["roadmap"]:
        statuses.append({"check": "roadmap", "ok": False})
    if "roadmap" in plan:
        statuses.append({"check": "release-milestone", "ok": bool(candidate.get("milestone"))})
    try:
        catalog = modules.discover(project)
        lock = modules.lock_check(project, catalog)
        mismatch = [name for name, value in candidate.get("modules", {}).items()
                    if catalog.get(name, {}).get("module_version") != value]
        statuses.append({"check": "module-compatibility", "ok": not mismatch, "mismatched": mismatch})
        active = "openspec" in lock["modules"]
        independent_review_available = "elephant-goldfish" in lock["modules"]
    except Error as exc:
        statuses.append({"check": "module-compatibility", "ok": False, "error": str(exc)})
        active = independent_review_available = False
    if "global" in plan:
        statuses.append({"check": "elephant-goldfish", "ok": True,
                         "state": "operator-evidence-required" if independent_review_available else "unavailable"})
    # Task completion is derived from the candidate, not edited by release commands.
    statuses.append(release_manager.openspec_states(project, rules, ledger, target, at=head, active=active))
    if not preparing:
        index = release_ledger.positions(sequence)
        previous_releases = [index[item["through"]] for _, item in release_ledger.released(ledger, index)]
        boundary_index = index.get(candidate.get("through"), -1)
        statuses.append({"check": "release-candidate",
                         "ok": boundary_index > max(previous_releases, default=-1),
                         "through": candidate.get("through")})
    return plan, statuses


def verify(project: Project, rules: Policy, value: str) -> dict:
    versions.require(value)
    sequence = release_manager.sequence(project, rules)
    report = next((item for item in release_manager.tags(project, rules, sequence)
                   if item["version"] == value), None)
    data = release_ledger.load(project)
    issues = release_manager.metadata_issues(project, rules, data, sequence) if data else []
    return {"ok": bool(report and report["version_matches"] and not issues), "version": value,
            "tag": report, "issues": issues}


def candidate_input_issues(project: Project, rules: Policy, head: str) -> list[str]:
    root = project.root
    index = output(root, "ls-files", "-v", "-z").rstrip("\0").split("\0")
    hidden_changes = {item[2:] for item in index if item and (item[0] == "S" or item[0].islower())}
    paths = {
        "project.yml", "blueprint.lock.yml", ".blueprint/VERSION", ".blueprint/base.json",
        ".blueprint/git/defaults.yml", ".blueprint/git/gitmojis.json",
        f"{project.logical('configuration')}/git.yml", release_ledger.source_path(project),
        rules.data["changelog"]["path"], *(spec["path"] for spec in version_sources(rules.data)),
    }
    if roadmap := rules.data["release"]["roadmap"]:
        paths.add(roadmap)
    catalog_path = project.path(modules.MODULE_BASE)
    if catalog_path.is_dir():
        for folder in catalog_path.iterdir():
            if folder.is_dir() and not folder.name.startswith("."):
                paths.add(f"{modules.MODULE_BASE}/{folder.name}/module.yml")
    changed_inputs = set()
    for path in paths:
        source = project.path(path)
        contents = source.read_bytes().replace(b"\r\n", b"\n") if source.is_file() else None
        snapshot = changelog.snapshot_bytes(root, head, path)
        if snapshot is not None:
            snapshot = snapshot.replace(b"\r\n", b"\n")
        if contents != snapshot:
            changed_inputs.add(path)
    return sorted(hidden_changes | changed_inputs)


def finalize(project: Project, rules: Policy, acknowledgements: set[str], version: str, *, create_tag: bool) -> dict:
    with project.project_lock() if create_tag else nullcontext():
        result = release(project, rules, acknowledgements, check=True, target=version, exact=True)
        result["tag_created"] = False
        input_issues = candidate_input_issues(project, rules, result["head"]) if result["head"] else []
        result["checks"].append({"check": "exact-candidate-inputs", "ok": not input_issues, "paths": input_issues})
        if input_issues:
            result["ok"] = result["ready"] = False
        if result["phase"] != "pre-release":
            result["ok"] = result["ready"] = False
            result["checks"].append({"check": "candidate-version-finalized", "ok": False})
        if not create_tag or not result["ready"]:
            return result
        root = project.root
        if (revision(root, "HEAD") != result["head"]
                or output(root, "status", "--porcelain", "--untracked-files=all")
                or candidate_input_issues(project, rules, result["head"])):
            raise Error("The candidate changed during finalization. Check the current candidate again.")
        command = query(root, "tag", "--", result["suggested_local_tag"], result["head"])
        if command.returncode:
            raise Error("Git could not create the new local tag. Verify that it does not already exist.")
        return result | {"tag_created": True}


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


def acceptable_coverage(report: dict, rules: Policy) -> bool:
    if any(report["structured"] or issue["code"] == "maintenance-altered-history" for issue in report["issues"]):
        return False
    return report["ok"] or not rules.data["changelog"]["blocking_push"]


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
        return {
            "ok": messages["ok"] and acceptable_coverage(report, rules),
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
    ok = messages["ok"] and acceptable_coverage(report, rules)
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
