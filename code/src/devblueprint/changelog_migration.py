"""Migrate reference blocks without rewriting release or merge evidence."""

from contextlib import nullcontext
from difflib import unified_diff

from . import changelog, changelog_references as refs, release_ledger as ledger, release_manager
from .core import Error, atomic_write


def plan(text, resolver, replacements, *, path, report, details=False, installed=()):
    for start, _, sha, body in refs.blocks(text):
        report["blocks_checked"] += 1
        is_installed = "\n".join(body) in installed
        links, issues = [], []
        seen = set()
        for line in body:
            if not line.strip() or line in refs.GROUPS or (is_installed and refs.GROUP_HEADING.fullmatch(line)):
                continue
            if line in seen:
                continue
            seen.add(line)
            try:
                links.append(refs.read_link(line, resolver))
            except (ValueError, Error) as exc:
                issues.append({"code": str(exc) if isinstance(exc, ValueError) else "unsupported-reference",
                               **({"line_text": line} if details else {})})
        if not links and not issues:
            issues.append({"code": "empty-reference-section"})
        rendered = refs.render(links)
        link_lines = [line for line in rendered if line.startswith("- ")]
        if len(set(link_lines)) != len(links):
            issues.append({"code": "ambiguous-reference"})
        if issues:
            report["exceptions"].append({"path": path, "line": start + 1, **({"commit": sha} if sha else {}),
                                         "issues": issues})
            continue
        if rendered != body and not is_installed:
            replacements[refs.fingerprint(body)] = "\n".join(rendered)
            report["blocks_changed"] += 1
            report["references_migrated"] += len(links)
            report["duplicates_removed"] += sum(line in seen for line in body) - len(links)


def normalize_references(project, rules, *, apply=False, details=False):
    path = rules.data["changelog"]["path"]
    target = project.path(path)
    with project.project_lock() if apply else nullcontext():
        original = target.read_bytes()
        text = original.decode("utf-8")
        before = ledger.load(project)
        existing = {} if before is None else before.get("reference_display", {})
        replacements = dict(existing)
        if before is not None:
            shas = release_manager.sequence(project, rules, worktree=True)
            index = ledger.positions(shas)
            baseline = ledger.render_history(project, rules, before, index)
            if baseline != text.removeprefix("\ufeff").replace("\r\n", "\n"):
                raise Error("The generated changelog differs from the release ledger. Reconcile it before migrating references.")

        report = {"ok": True, "dry_run": not apply, "changed": False, "path": path,
                  "blocks_checked": 0, "blocks_changed": 0, "references_migrated": 0,
                  "duplicates_removed": 0, "exceptions": []}
        resolver = refs.Resolver(project, path, text.removeprefix("\ufeff"))
        installed = set(existing.values())
        plan(text, resolver, replacements, path=path, report=report, details=details, installed=installed)
        if before is not None:
            # The render can hide original commits incorporated through a merge.
            visible = {match[1] for line in text.splitlines() if (match := changelog.MARKER.fullmatch(line))}
            for sha, entry in before["entries"].items():
                if sha in visible:
                    continue
                source = f"<!-- blueprint:commit {sha} -->\n" + entry["markdown"]
                plan(refs.apply_display(source, existing), resolver, replacements,
                     path=ledger.source_path(project), report=report, details=details, installed=installed)

        rendered = refs.apply_display(text, replacements)
        report["would_change"] = rendered != text or replacements != existing
        if details:
            report["diff"] = "\n".join(unified_diff(text.splitlines(), rendered.splitlines(),
                                                     fromfile=path, tofile=path, n=0, lineterm=""))
        if apply and report["would_change"]:
            if target.read_bytes() != original:
                raise Error("The changelog changed during migration; retry")
            if before is None:
                atomic_write(target, rendered)
            else:
                after = before | {"reference_display": replacements}
                ledger.validate(after)
                expected = ledger.render_history(project, rules, after, index)
                if expected != rendered.removeprefix("\ufeff").replace("\r\n", "\n"):
                    raise Error("Reference migration would diverge from the generated changelog")
                if release_manager.sequence(project, rules, worktree=True) != shas:
                    raise Error("Git history changed during migration; retry")
                report["changed"] = release_manager.write_views(project, rules, before, after, rendered)
                return report
            report["changed"] = True
        return report
