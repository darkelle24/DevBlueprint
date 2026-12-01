"""Evidence-backed release audits using standard DevBlueprint review documents."""

from pathlib import PurePosixPath

from . import changelog, documentation, release_ledger
from .core import Error, Project, bundled, check, emit_report
from .git_standard import SHA, Policy, changed, commit, output, version_sources


SCOPES = ("global", "release", "module", "architecture", "security", "documentation", "migration", "changelog")


def reports(project: Project, at: str | None = None) -> tuple[list[dict], list[dict]]:
    relative = f"{project.logical('documentation')}/reviews"
    directory = project.path(relative)
    if at:
        listing = output(project.root, "ls-tree", "-r", "-z", "--name-only", at, "--", ":(literal)" + relative)
        paths = sorted(path for path in listing.rstrip("\0").split("\0") if path.endswith(".md"))
    else:
        paths = sorted(file.relative_to(project.root).as_posix() for file in directory.rglob("*.md"))
    found, issues, ids = [], [], set()
    for path in paths:
        try:
            if at:
                content = changelog.snapshot(project.root, at, path)
                metadata = documentation.parse_markdown_metadata(content or "")
            else:
                metadata = documentation.markdown_metadata(project.require(path))
            if metadata is None or metadata["type"] != "review":
                raise Error("A review document with REV metadata is required")
            audit = metadata.get("extensions", {}).get("audit")
            if metadata["id"] in ids:
                raise Error("Duplicate review ID")
            ids.add(metadata["id"])
            if audit is None:
                continue
            check("audit", audit, "audit metadata")
            if any(audit[key] is not None and not changelog.semver(audit[key])
                   for key in ("current_version", "target_version")):
                raise Error("Invalid audit version")
            if metadata.get("created_on") != audit["date"] or not metadata.get("evidence"):
                raise Error("Audit date and documentary evidence are required")
            if metadata["status"] not in {"approved", "implemented"}:
                raise Error("Audit report must be finalized")
            references = {r["target"] for r in metadata["relations"]
                          if r.get("project", project.data["project"]["id"]) == project.data["project"]["id"]}
            if not set(audit["supersedes"]) <= references:
                raise Error("Counter-audit must link the prior local REV reports")
            if len({finding["id"] for finding in audit["findings"]}) != len(audit["findings"]):
                raise Error("Duplicate audit finding ID")
            found.append(audit | {"id": metadata["id"], "path": path})
        except (Error, OSError, UnicodeError) as exc:
            message = str(exc) if isinstance(exc, Error) else "Audit document could not be read"
            issues.append(documentation.issue("invalid-audit-document", message, path))
    return found, issues


def only_version_edit(root, rules: Policy, parent: str, head: str, spec: dict, before: str, target: str) -> bool:
    path = spec["path"]
    left = changelog.snapshot_bytes(root, parent, path)
    right = changelog.snapshot_bytes(root, head, path)
    if left is None or right is None or changelog.version(root, rules, parent, spec=spec) != (before, "known") or (
        changelog.version(root, rules, head, spec=spec) != (target, "known")
    ):
        return False
    # The source must be byte-for-byte equal after substituting a single version value.
    old, new = before.encode("ascii"), target.encode("ascii")
    offset = left.find(old)
    while offset != -1:
        if left[:offset] + new + left[offset + len(old):] == right:
            old_mode = output(root, "ls-tree", parent, "--", ":(literal)" + path).partition(" ")[0]
            new_mode = output(root, "ls-tree", head, "--", ":(literal)" + path).partition(" ")[0]
            return old_mode == new_mode
        offset = left.find(old, offset + len(old))
    return False


def candidate_state(project: Project, rules: Policy, sequence: list[str], report: dict,
                    approved_paths: set[str]) -> str:
    root = project.root
    before, state = changelog.version(root, rules, report["commit"])
    if before != report["current_version"] or (
        state != "known" and (state != "disabled" or report["target_version"] is not None)
    ):
        return "wrong-version"
    if sequence[-1] == report["commit"]:
        return "exact"
    version_files = {spec["path"]: spec for spec in version_sources(rules.data)}
    bumped = False
    for sha in sequence[sequence.index(report["commit"]) + 1:]:
        item = commit(root, sha)
        paths = changed(root, item)
        changelog_path = rules.data["changelog"]["path"]
        ledger_path = release_ledger.source_path(project)
        if paths and paths <= {changelog_path, ledger_path}:
            if not changelog.details(project, rules, item)["maintenance"]:
                return "stale"
            if ledger_path in paths:
                prior = release_ledger.load(project, item.parents[0])
                current = release_ledger.load(project, sha)
                if not prior or not current or (
                    {k: v for k, v in prior.items() if k != "entries"}
                    != {k: v for k, v in current.items() if k != "entries"}
                    or any(current["entries"].get(key) != row for key, row in prior["entries"].items())
                ):
                    return "stale"
            continue
        if paths and paths <= approved_paths:
            added = output(root, "diff-tree", "-r", "--name-only", "--no-renames", "--diff-filter=A",
                           "--no-commit-id", "-z", item.parents[0], sha).rstrip("\0").split("\0")
            if set(added) == paths:
                continue
        target = report["target_version"]
        if (bumped or not target or not before or len(item.parents) != 1 or not version_files
                or paths != version_files.keys()
                or any(not only_version_edit(root, rules, item.parents[0], sha, spec, before, target)
                       for spec in version_files.values())):
            return "stale"
        bumped = True
    return "version-only" if bumped else "evidence-only"


def check_report_history(project: Project, head: str) -> list[dict]:
    root = project.root
    prefix = f"{project.logical('documentation')}/reviews/"
    history = output(root, "log", "--reverse", "--first-parent", "--diff-merges=first-parent", "--format=%H",
                     "--name-only", "--no-renames", "--diff-filter=MDT", head, "--", ":(literal)" + prefix.rstrip("/"))
    shas = [line for line in history.splitlines() if SHA.fullmatch(line)]
    altered, checked = set(), set()
    for sha in shas:
        item = commit(root, sha)
        if not item.parents:
            continue
        for path in changed(root, item):
            if not path.startswith(prefix) or not path.endswith(".md") or path in checked:
                continue
            try:
                previous = changelog.snapshot(root, item.parents[0], path)
                metadata = documentation.parse_markdown_metadata(previous or "")
                if metadata and metadata["type"] == "review" and metadata["status"] in {"approved", "implemented"}:
                    check("audit", metadata.get("extensions", {}).get("audit"))
                else:
                    continue
            except (Error, UnicodeError):
                # A non-audit document or invalid draft has no preserved audit verdict.
                continue
            checked.add(path)
            try:
                if changelog.snapshot_bytes(root, item.parents[0], path) == changelog.snapshot_bytes(root, head, path):
                    continue
            except Error:
                pass
            altered.add(path)
    return [documentation.issue("audit-history-altered", "Restore the report and add a separate counter-audit", path)
            for path in sorted(altered)]


def status(project: Project, rules: Policy, sequence: list[str], target: str | None = None, *,
           committed_only: bool = False) -> dict:
    head = sequence[-1] if sequence else None
    found, issues = reports(project, at=head if committed_only else None)
    if head:
        issues.extend(check_report_history(project, head))
    by_id = {report["id"]: report for report in found}
    index = {sha: position for position, sha in enumerate(sequence)}
    accepted_states = {"exact", "evidence-only", "version-only"}
    severity = {"P0", "P1", "P2"} if rules.data["release"]["block_p2"] else {"P0", "P1"}
    approved_paths = {report["path"] for report in found}
    invalid = set()
    for report in found:
        sha = report["commit"]
        report["state"] = candidate_state(project, rules, sequence, report, approved_paths) if sha in index else "wrong-history"
        blockers = set()
        for prior_id in report["supersedes"]:
            prior = by_id.get(prior_id)
            if (not prior or not prior["independent"]
                    or (prior["target_version"] != report["target_version"] and
                        not (prior["target_version"] is None and prior["scope"] == "global"))
                    or prior["date"] > report["date"] or index.get(prior["commit"], -1) < 0 or
                    index.get(prior["commit"], -1) >= index.get(sha, -1)):
                invalid.add(report["id"])
                continue
            blockers.update(f"{prior_id}#{finding['id']}" for finding in prior["findings"]
                            if finding["severity"] in severity)
        if not set(report["resolves"]) <= blockers:
            invalid.add(report["id"])
        if report["verdict"] == "approved" and any(finding["severity"] in severity for finding in report["findings"]):
            invalid.add(report["id"])
        if report["state"] == "wrong-version":
            invalid.add(report["id"])
    # Propagate invalid evidence along the strictly increasing counter-audit chain.
    ordered = sorted(found, key=lambda report: (index.get(report["commit"], -1), report["date"], report["id"]))
    for report in ordered:
        if invalid.intersection(report["supersedes"]):
            invalid.add(report["id"])
        if report["id"] in invalid:
            issues.append(documentation.issue("inconsistent-audit-evidence", "Review verdict, target and counter-audit chain",
                                              report["path"]))
    verified_resolutions = {}
    for report in ordered:
        if report["verdict"] == "approved" and report["id"] not in invalid and report["independent"]:
            inherited = set().union(*(verified_resolutions.get(prior, set()) for prior in report["supersedes"]))
            verified_resolutions[report["id"]] = inherited | set(report["resolves"])
    relevant = [report for report in ordered if report["target_version"] == target and report["independent"]]
    eligible = [report for report in relevant if report["state"] in accepted_states and report["id"] not in invalid]
    resolved = set().union(*(verified_resolutions.get(report["id"], set()) for report in eligible))
    blocking = []
    global_reports = [report for report in ordered if report["target_version"] is None and report["scope"] == "global"
                      and report["independent"]] if target is not None else []
    for report in relevant + global_reports:
        if report["commit"] in index:
            blocking.extend(f"{report['id']}#{finding['id']}" for finding in report["findings"]
                            if finding["severity"] in severity and f"{report['id']}#{finding['id']}" not in resolved)
    latest = next((report for report in reversed(eligible) if report["scope"] in {"global", "release"}), None)
    approving = bool(latest and latest["verdict"] == "approved" and not blocking and not issues)
    latest = latest or next((report for report in reversed(relevant) if report["scope"] in {"global", "release"}), None)
    pending_p2 = sorted(f"{report['id']}#{finding['id']}" for report in eligible for finding in report["findings"]
                        if finding["severity"] == "P2" and f"{report['id']}#{finding['id']}" not in resolved)
    validation = emit_report(["audit-document", "audit-evidence", "counter-audit-chain"], issues)
    return validation | {"approved": approving, "head": sequence[-1] if sequence else None, "target": target,
        "available": len(found), "latest": latest["id"] if latest else None,
                         "latest_state": latest["state"] if latest else None, "blocking": blocking, "pending_p2": pending_p2,
                         "reports": [{key: report.get(key) for key in ("id", "path", "date", "scope", "target_version",
                                                     "state", "independent", "verdict", "framework")}
                    | {"eligible": report in eligible} for report in ordered]}


def prompt(project: Project, rules: Policy, coverage: dict, audits: dict, *, scope: str, agent: str,
           subject: str | None = None, correction: str | None = None) -> str:
    name = "audit-correction" if correction else "audit"
    source = bundled(f".blueprint/prompts/{name}.md").read_text(encoding="utf-8").strip()
    if correction:
        entry = next((item for item in audits["reports"] if item["id"] == correction), None)
        if entry is None:
            raise Error("Select a known local audit ID for the correction prompt")
        source += f"\n\nRapport à examiner {entry['id']} dans {entry['path']}."
    return source + "\n\n" + context(project, rules, coverage, audits, agent=agent, scope=scope, subject=subject)


def context(project: Project, rules: Policy, coverage: dict, audits: dict, *, agent: str,
            scope: str, subject: str | None = None) -> str:
    base = coverage["last_version_change"]
    head = coverage["head"]
    start = f"{base}.." if base else ""
    sequence = f"\x60git log --first-parent --reverse {start}{head}\x60" if head else "Historique Git initial."
    version_paths = ", ".join(spec["path"] for spec in version_sources(rules.data)) or "non configurée"
    modules = ", ".join(name for name, config in project.data.get("modules", {}).items() if config["enabled"])
    audit_paths = [f"- {report['id']} {report['path']} ({report['state']}, {report['verdict']})"
                   for report in audits["reports"] if report["target_version"] == audits["target"]]
    return "\n".join([
        f"Agent {agent}, projet {coverage['project']}, branche {coverage['branch']}, SHA {head or 'aucun'}.",
        f"Périmètre {scope}" + (f" dans \x60{PurePosixPath(subject)}\x60." if subject else "."),
        f"Version actuelle {coverage['version'] or 'indéterminée'}, cible {audits['target'] or 'non spécifiée'}.",
        f"Sources de version {version_paths}. Dernier changement connu {base or 'aucun'}.",
        f"Historique depuis la dernière version {sequence}.",
        f"Changelog {coverage['path']}, {len(coverage['missing'])} entrées manquantes, {len(coverage['issues'])} anomalies.",
        f"Roadmap {rules.data['release']['roadmap'] or 'à identifier dans les documents de conception'}.",
        f"OpenSpec {rules.data['release']['openspec_changes'] or 'non configuré'}. Lire tâches, spécifications et archives.",
        f"Modules activés {modules or 'aucun'}. Publication configurée {project.data.get('publication', {}).get('enabled', False)}.",
        "Rapports d’audit identifiés pour la cible",
        *(audit_paths or ["- Aucun rapport trouvé pour ce périmètre de version."]),
        f"Anomalies bloquantes ouvertes {', '.join(audits['blocking']) or 'aucune enregistrée'}.",
        "",
    ])
