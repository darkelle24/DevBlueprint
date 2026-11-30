"""Version catalog, release analysis and checks over the existing Git standard."""

from __future__ import annotations

import re
from contextlib import nullcontext

from . import changelog, git_standard as git, modules, release_ledger as ledger, versions
from .core import Error, Project, atomic_write, portable


TASK = re.compile(r"(?m)^\s*(?:[-*+]|\d+\.)\s+\[([ xX])\]\s+\S")
CHANGE_ID = re.compile(r"(?:\d{4}-\d{2}-\d{2}-)?([a-z0-9]+(?:-[a-z0-9]+)*)\Z")


def sequence(project: Project, rules: git.Policy, *, at: str | None = None) -> list[str]:
    return [] if at is None and git.empty_main(project.root, rules) else git.history(project.root, rules, at=at)


def tags(project: Project, rules: git.Policy, shas: list[str]) -> list[dict]:
    prefix = rules.data["release"]["tag_prefix"]
    index = ledger.positions(shas)
    result = []
    for tag in git.output(project.root, "tag", "--list").splitlines():
        if not tag.startswith(prefix) or not versions.parse(value := tag[len(prefix):]):
            continue
        ref = git.query(project.root, "rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}")
        sha = ref.stdout.strip() if ref.returncode == 0 else None
        product = changelog.version(project.root, rules, sha)[0] if sha in index else None
        result.append({"version": value, "tag": tag, "commit": sha, "on_main": sha in index,
                       "version_matches": product == value, "prerelease": bool(versions.require(value).prerelease)})
    return sorted(result, key=lambda item: (versions.require(item["version"]), item["tag"]), reverse=True)


def inventory(project: Project, rules: git.Policy, *, prereleases: bool = False) -> dict:
    shas = sequence(project, rules)
    records = tags(project, rules, shas)
    data = ledger.load(project) or {"versions": {}}
    stable = next((row["version"] for row in records
                   if row["on_main"] and row["version_matches"] and not row["prerelease"]), None)
    verified = {(item["version"], item["tag"], item["commit"]) for item in records if item["version_matches"]}
    recorded = {value: item for value, item in data["versions"].items() if item["status"] == "published"}
    published = [value for value, item in recorded.items() if (value, item["tag"], item["commit"]) in verified]
    return {
        "ok": True,
        "declared": changelog.version(project.root, rules, shas[-1] if shas else None)[0],
        "target": data.get("target"),
        "latest_stable_tagged": stable,
        "tagged": [row for row in records if prereleases or not row["prerelease"]],
        "published": sorted((v for v in published if prereleases or not versions.require(v).prerelease),
                            key=versions.require, reverse=True),
        "unverified_publication_records": sorted(recorded.keys() - set(published), key=versions.require, reverse=True),
        "historical": sorted((v for v, item in data["versions"].items() if item["status"] == "historical"),
                             key=versions.require, reverse=True),
    }


def require_ledger(project: Project) -> dict:
    data = ledger.load(project)
    if data is None:
        raise Error("No release ledger. Run blueprint changelog migrate for a preview.")
    return data


def changelog_view(project: Project, rules: git.Policy, *, apply: bool = False, index_only: bool = False) -> dict:
    if apply:
        with project.project_lock():
            result = changelog_view(project, rules)
            if result["would_change"]:
                atomic_write(project.path(rules.data["changelog"]["path"]), result["markdown"])
            return {"ok": True, "changed": result["would_change"], "path": rules.data["changelog"]["path"]}
    data = require_ledger(project)
    index = ledger.positions(sequence(project, rules))
    if index_only:
        return {"ok": True, "schema_version": 1, "versions": data["versions"], "target": data.get("target"),
                "changes": data.get("changes", {}), "entries": entry_rows(data, index)}
    target = project.path(rules.data["changelog"]["path"])
    rendered = ledger.render(data, index)
    previous = target.read_text(encoding="utf-8-sig") if target.is_file() else None
    return {"ok": True, "would_change": rendered != previous, "markdown": rendered}


def prepare_draft(project: Project, rules: git.Policy, value: str, *, summary: list[str],
                  milestone: str | None, compatibility: str | None, apply: bool) -> dict:
    root = project.root
    with project.project_lock() if apply else nullcontext():
        data = require_ledger(project)
        policy = ledger.settings(data)
        target = ledger.target_version(value, policy)
        shas = sequence(project, rules)
        head = shas[-1] if shas else None
        current = versions.parse(changelog.version(root, rules, head)[0])
        records = tags(project, rules, shas)
        if any(versions.compare(versions.require(record["version"]), target) == 0 for record in records):
            raise Error("A tag already exists at this SemVer precedence")
        if current is None or versions.compare(target, current) < 0:
            raise Error("A draft requires a known product version and a target at least as recent")
        item = data["versions"].setdefault(value, {"status": "planned"})
        if item["status"] not in {"planned", "in-development"}:
            raise Error("Only planned or in-development release records can be prepared")
        if summary:
            item["summary"] = summary
        if milestone:
            item["milestone"] = milestone
        if compatibility:
            item["compatibility"] = compatibility
        if target.prerelease:
            item["final"] = str(target.truncate())
        if current < target:
            item.setdefault("previous", str(current))
        data["target"] = value
        ledger.validate(data)
        generated = ledger.render(data, ledger.positions(shas))
        if apply:
            path = project.path(ledger.source_path(project))
            previous = path.read_bytes()
            atomic_write(path, ledger.serialize(data))
            try:
                atomic_write(project.path(rules.data["changelog"]["path"]), generated)
            except BaseException:
                atomic_write(path, previous)
                raise
    return {"ok": True, "dry_run": not apply, "target_version": value, "source": ledger.source_path(project),
            "record": item, "head": head}


def entry_rows(data: dict, index: dict[str, int]) -> list[dict]:
    result = []
    blocks, _ = changelog.entries(ledger.projection(data, index))
    for sha, version in ledger.assignment(data, index).items():
        entry = data["entries"][sha]
        current = []
        in_summary = False
        for line in blocks.get(sha, []):
            if line.startswith("#"):
                in_summary = line == "### Résumé de la version"
            if in_summary:
                continue
            if current and line.startswith("  ") and line.strip():
                for row in current:
                    row["description"] += " " + line.strip()
                continue
            current = []
            if not line.startswith(("- ", "* ", "+ ")):
                continue
            changes, description = changelog.qualified_changes(line[2:])
            for emoji, kind, scopes, breaking in changes:
                current.append({
                    "sha": sha, "version": version, "emoji": emoji, "type": kind,
                    "scopes": [s.strip() for s in (scopes or "").split(",") if s.strip()],
                    "description": description, "modules": entry.get("modules", []),
                    "compatibility": "breaking" if breaking else entry.get("compatibility", "unknown"),
                    **{k: entry.get(k, []) for k in ("references", "openspec", "migrations", "commits", "tasks")},
                })
            result.extend(current)
    return result


def query_entries(project: Project, rules: git.Policy, *, version=None, series=None, module=None, kind=None,
                  breaking=False, migration=False, openspec=None, since_stable=False, limit=30,
                  after_version=None, through_version=None) -> dict:
    data = require_ledger(project)
    index = ledger.positions(sequence(project, rules))
    rows = entry_rows(data, index)
    if version == "unreleased":
        rows = [row for row in rows if row["version"] is None]
    elif version:
        versions.require(version)
        rows = [row for row in rows if row["version"] == version]
    if series:
        if not re.fullmatch(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.x", series):
            raise Error("Use a version series such as 0.1.x")
        rows = [row for row in rows if row["version"] and row["version"].startswith(series[:-1])]
    lower = versions.require(after_version) if after_version else None
    upper = versions.require(through_version) if through_version else None
    if lower is not None and upper is not None and versions.compare(lower, upper) >= 0:
        raise Error("The version interval must be increasing")

    def within(value: str | None) -> bool:
        if lower is None and upper is None:
            return True
        parsed = versions.parse(value)
        return parsed is not None and (lower is None or parsed > lower) and (
            upper is None or versions.compare(parsed, upper) <= 0
        )

    rows = [row for row in rows if within(row["version"])]
    if since_stable:
        stable = inventory(project, rules)["latest_stable_tagged"]
        if stable:
            tag = next(row for row in tags(project, rules, list(index))
                       if row["version"] == stable and row["version_matches"])
            rows = [row for row in rows if index.get(row["sha"], -1) > index[tag["commit"]]]
    rows = [row for row in rows if (not module or module in row["modules"] or module in row["scopes"])
            and (not kind or kind == row["type"]) and (not breaking or row["compatibility"] == "breaking")
            and (not migration or row["migrations"]) and (not openspec or openspec in row["openspec"])]
    if not 1 <= limit <= 1000:
        raise Error("Query limit must be between 1 and 1000")
    selected = {value: item for value, item in data["versions"].items()
                if (value == version or series and value.startswith(series[:-1])
                    or not version and not series and (migration or openspec or lower or upper))
                and within(value) and (not migration or item.get("migrations"))
                and (not openspec or openspec in item.get("openspec", []))}
    _, archive = ledger.archive_sections(data)
    return {"ok": True, "total": len(rows), "entries": rows[:limit], "versions": selected,
            "archive": {value: content for value, content in archive.items() if value in selected}}


def metadata_issues(project: Project, rules: git.Policy, data: dict, shas: list[str], *, at: str | None = None) -> list[dict]:
    issues = []
    path = rules.data["changelog"]["path"]
    index = ledger.positions(shas)
    history_commits = {}
    valid = changelog.reference_checker(project, path, ledger.render(data, index), at)
    actual_tags = None

    def linked_source(reference: str) -> bool:
        if "://" in reference or reference.startswith("#"):
            return valid(reference)
        try:
            reference = portable(reference)
            return bool(changelog.snapshot_bytes(project.root, at, reference) is not None) if at else project.path(reference).is_file()
        except Error:
            return False

    def references(subject: str, item: dict) -> None:
        for key in ("references", "migrations", "tasks", "audits"):
            for reference in item.get(key, []):
                if not linked_source(reference):
                    issues.append({"code": "invalid-ledger-reference", "subject": subject, "reference": reference})

    for sha, item in data["entries"].items():
        references(sha, item)
        if sha not in index or not item.get("commits"):
            continue
        integrated = git.commit(project.root, sha)
        if len(integrated.parents) < 2:
            issues.append({"code": "non-merge-change-commits", "sha": sha})
            continue
        children = git.output(project.root, "rev-list", sha, "^" + integrated.parents[0]).splitlines()
        allowed = set(children) - {sha}
        for other in item["commits"]:
            if other not in allowed or other in history_commits:
                issues.append({"code": "invalid-or-duplicate-change-commit", "sha": sha, "commit": other})
            history_commits[other] = sha
    for value, item in data["versions"].items():
        references(value, item)
        if item["status"] != "published":
            continue
        if actual_tags is None:
            actual_tags = {row["tag"]: row for row in tags(project, rules, shas)}
        tag = actual_tags.get(item["tag"])
        if (not tag or tag["version"] != value or tag["commit"] != item["commit"]
                or not tag["version_matches"] or index.get(item["commit"], -1) < index.get(item["through"], 0)):
            issues.append({"code": "publication-evidence-mismatch", "version": value})
        for change in item.get("openspec", []):
            if data.get("changes", {}).get(change, {}).get("released_in") != value:
                issues.append({"code": "publication-change-mismatch", "version": value, "change": change})
    for name, item in data.get("changes", {}).items():
        references(name, item)
        for dependency in item.get("dependencies", []):
            if dependency == name or dependency not in data["changes"]:
                issues.append({"code": "invalid-change-dependency", "change": name, "dependency": dependency})
    return issues


def openspec_states(project: Project, rules: git.Policy, data: dict, target: str, *, at: str | None = None,
                    active: bool) -> dict:
    folder = rules.data["release"]["openspec_changes"]
    associations = data.get("changes", {})
    required = {name for name, item in associations.items() if item["targets"][-1] == target
                and item.get("required", True) and item.get("status") not in {"abandoned", "deferred"}}
    required.update(data["versions"].get(target, {}).get("openspec", []))
    if not active or not folder:
        return {"check": "openspec-tasks", "ok": not required, "state": "not-applicable", "pending": sorted(required)}
    base = project.path(folder)
    candidates: dict[str, list[tuple[str, str]]] = {}
    if at:
        paths = git.output(project.root, "ls-tree", "-r", "--name-only", at, "--", ":(literal)" + folder).splitlines()
    else:
        paths = [p.relative_to(project.root).as_posix() for p in base.glob("*/proposal.md")]
        paths += [p.relative_to(project.root).as_posix() for p in base.glob("archive/*/proposal.md")]
    for path in paths:
        parts = path.removeprefix(folder + "/").split("/")
        if parts[-1] != "proposal.md" or len(parts) not in (2, 3):
            continue
        archived = len(parts) == 3 and parts[0] == "archive"
        if len(parts) == 3 and not archived:
            continue
        name = parts[-2]
        match = CHANGE_ID.fullmatch(name) if archived else None
        canonical = match[1] if match else name
        candidates.setdefault(canonical, []).append((path.rsplit("/", 1)[0] + "/tasks.md", "archived" if archived else "active"))
    states = {}
    for name in sorted(required | {key for key, row in associations.items() if target in row["targets"]}):
        options = candidates.get(name, [])
        if len(options) != 1:
            states[name] = "ambiguous" if options else "missing"
            continue
        path, state = options[0]
        local = project.path(path)
        text = changelog.snapshot(project.root, at, path) if at else local.read_text(encoding="utf-8") if local.is_file() else None
        tasks = TASK.findall(text or "")
        states[name] = state if tasks and all(mark.lower() == "x" for mark in tasks) else "incomplete"
    pending = sorted(name for name in required if states[name] not in {"active", "archived"})
    return {"check": "openspec-tasks", "ok": not pending, "state": "checked", "pending": pending, "changes": states}


def targeted_changes(data: dict, target: str | None) -> list[dict]:
    return [item for item in data.get("changes", {}).values() if target and item["targets"][-1] == target
            and item.get("status") not in {"abandoned", "deferred"}]


def minimum_kind(current, policy: dict, *, breaking: bool, feature: bool) -> str:
    if breaking:
        return "MINOR" if current and current.major == 0 and policy["breaking_pre_1"] == "minor" else "MAJOR"
    return "MINOR" if feature else "PATCH"


def proposal(project: Project, rules: git.Policy, *, channel: str | None = None) -> dict:
    data = ledger.load(project) or {"entries": {}, "versions": {}}
    policy = ledger.settings(data)
    shas = sequence(project, rules)
    root = project.root
    declared = changelog.version(root, rules, shas[-1] if shas else None)[0]
    records = tags(project, rules, shas)
    stable = next((row for row in records if row["version_matches"] and not row["prerelease"]), None)
    index = ledger.positions(shas)
    start = index[stable["commit"]] + 1 if stable else 0
    current = versions.parse(stable["version"] if stable else declared)
    report = changelog.scan(project, rules)
    relevant = [item for item in report["documented"] + report["missing"] if index[item["sha"]] >= start]
    paths = sorted(set().union(*(git.changed(root, git.commit(root, item["sha"])) for item in relevant)))
    rows = [row for row in entry_rows(data, index) if index.get(row["sha"], -1) >= start]
    target = data.get("target")
    changes = targeted_changes(data, target)
    record = data["versions"].get(target, {})
    breaking = (any(item["breaking"] or data["entries"].get(item["sha"], {}).get("compatibility") == "breaking"
                    for item in relevant)
                or any(item.get("compatibility") == "breaking" for item in [*rows, *changes, record]))
    feature = (any(item["type"] == "feat" for item in relevant + rows)
               or any(item.get("change_type") == "feat" for item in changes))
    kind = minimum_kind(current, policy, breaking=breaking, feature=feature).lower()
    if channel and channel not in policy["channels"]:
        raise Error("Pre-release channel is not enabled")
    recommended = None
    initial_target = bool(not stable and target and target == declared and not channel
                          and record.get("status") in {"planned", "in-development"})
    if current:
        if initial_target:
            recommended = current
            kind = versions.kind(current.truncate()).lower()
        elif current.prerelease:
            recommended = current.truncate()
        elif relevant or changes:
            recommended = getattr(current, f"next_{kind}")()
        if channel and recommended:
            used = [versions.require(row["version"]) for row in records]
            used.extend(versions.require(v) for v in {*data["versions"], *([declared] if declared else [])})
            series = [int(v.prerelease[1]) for v in used if v.truncate() == recommended and len(v.prerelease) == 2
                      and v.prerelease[0] == channel and v.prerelease[1].isdigit()]
            recommended = versions.require(f"{recommended}-{channel}.{max(series, default=0) + 1}")
    return {"ok": True, "base": str(current) if current else None,
            "base_evidence": "stable-tag" if stable else "declared-version" if declared else "missing",
            "target": target, "suggested": str(recommended) if recommended else None,
            "initial_release_candidate": initial_target,
            "type": kind.upper(), "breaking": breaking, "features": feature, "uncovered_commits": len(report["missing"]),
            "modules": sorted(set().union(*(set(row["modules"]) for row in rows), record.get("modules", {}), {
                path.split("/")[path.split("/").index("modules") + 1] for path in paths
                if path.startswith((".blueprint/modules/", "code/template/.blueprint/modules/"))
                and len(path.split("/")) > path.split("/").index("modules") + 1
            })), "audit": audit_plan(policy, kind.upper(), paths, breaking=breaking),
            "review_required": True}


def audit_plan(policy: dict, kind: str, paths: list[str], *, breaking: bool = False) -> list[str]:
    audit = policy["audit"]
    checks = list(dict.fromkeys(["targeted", "changelog", "notes", "tests", "compatibility", *audit[kind]]))
    if breaking or any(path == rule or rule.endswith("/") and path.startswith(rule)
                       for path in paths for rule in audit["risk_paths"]):
        checks.extend(check for check in ("global", "copier", "migrations") if check not in checks)
    if "global" in checks:
        checks.append("elephant-goldfish-if-available")
    return checks


def notes(project: Project, rules: git.Policy, value: str, *, consolidated: bool = False) -> str:
    data = require_ledger(project)
    policy = ledger.settings(data)
    version = ledger.target_version(value, policy)
    if value not in data["versions"]:
        raise Error("Version is missing from the release ledger")
    index = ledger.positions(sequence(project, rules))
    record = data["versions"][value]
    if record["status"] == "historical":
        _, archive = ledger.archive_sections(data)
        return "\n".join([*ledger.version_section(value, record, policy), "", archive.get(value, "")]).rstrip() + "\n"
    groups = {value}
    if consolidated and not version.prerelease:
        groups |= {other for other in data["versions"] if versions.require(other).prerelease
                   and versions.require(other).truncate() == version}
    if record["status"] in {"planned", "in-development"}:
        groups.add(None)
    lines = ledger.version_section(value, record, policy)
    grouped = {}
    for row in entry_rows(data, index):
        if row["version"] in groups:
            grouped.setdefault(row["type"], []).append(row)
    for kind, rows in grouped.items():
        lines += ["", f"#### {policy['categories'].get(kind, kind)}", ""]
        for row in rows:
            scopes = f"({', '.join(row['scopes'])})" if row["scopes"] else ""
            lines.append(f"- {row['emoji']} {kind}{scopes}: {row['description']} (`{row['sha']}`)")
    return "\n".join(lines).rstrip() + "\n"


def module_report(project: Project, catalog: dict) -> dict:
    lock = modules.lock_check(project, catalog)
    selected = lock["modules"]
    return {"ok": True, "blueprint": lock["blueprint_version"], "modules": [{
        "id": name, "module_version": item["module_version"], "tool_version": item.get("tool_version"),
        "active": name in selected, "locked": selected.get(name), "compatibility": item.get("compatibility", {}),
        "dependencies": item["dependencies"], "maturity": item.get("maturity"),
        "contracts": item.get("contracts", []), "migrations": item.get("migrations", []),
        "history": item.get("history", []),
    } for name, item in sorted(catalog.items())]}
