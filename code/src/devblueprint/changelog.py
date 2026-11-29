"""First-parent history coverage and safe context for editorial changelog work."""

from __future__ import annotations

import json
import re
import tomllib
from xml.etree import ElementTree

from .core import Error, Project, bundled, portable
from .git_standard import (
    SHA, Commit, Policy, boundary, changed, commit, empty_main, history, message_result,
    normalize_emoji, output, query, require_full_history, revision,
)


VERSION = re.compile(
    r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(?:-([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*))?(?:\+[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*)?\Z"
)
MARKER = re.compile(r"^<!-- blueprint:commit ([a-f0-9]+) -->$")
END = "<!-- blueprint:end -->"


def semver(value: object) -> tuple | None:
    if not isinstance(value, str) or not (parsed := VERSION.fullmatch(value)):
        return None
    a, b, c, suffix = parsed.groups()
    tokens = suffix.split(".") if suffix else []
    if any(token.isascii() and token.isdigit() and len(token) > 1 and token[0] == "0" for token in tokens):
        return None
    order = [(0, int(token)) if token.isascii() and token.isdigit() else (1, token) for token in tokens]
    return int(a), int(b), int(c), not suffix, order


def snapshot(root, sha: str, path: str) -> str | None:
    path = portable(path)
    entry = output(root, "ls-tree", "-z", sha, "--", ":(literal)" + path)
    if not entry:
        return None
    if not entry.startswith(("100644 blob ", "100755 blob ")):
        raise Error("Version source must be an ordinary file in Git")
    return output(root, "show", f"{sha}:{path}")


def version(root, rules: Policy, sha: str | None) -> tuple[str | None, str]:
    spec = rules.data["version"]
    kind = spec["format"]
    if kind == "none":
        return None, "disabled"
    if sha is None:
        return None, "absent"
    try:
        contents = snapshot(root, sha, spec["path"])
        if contents is None:
            return None, "absent"
        if kind == "text":
            value = contents.strip()
        elif kind == "csproj":
            if "<!DOCTYPE" in contents.upper():
                return None, "unknown"
            key = spec.get("key", "Version")
            choices = {node.text.strip() for node in ElementTree.fromstring(contents).iter()
                       if node.tag.split("}")[-1] == key and node.text}
            value = next(iter(choices)) if len(choices) == 1 else None
        else:
            value = json.loads(contents) if kind == "json" else tomllib.loads(contents)
            for key in spec["key"].split("."):
                value = value[key]
        return (value, "known") if semver(value) else (None, "unknown")
    except (Error, ValueError, KeyError, TypeError, ElementTree.ParseError):
        return None, "unknown"


def commit_link(root, sha: str) -> str | None:
    result = query(root, "config", "--get", "remote.origin.url")
    if result.returncode:
        return None
    # Never emit the origin URL, credentials, query, or fragments.
    match = re.fullmatch(
        r"(?:https://(?:[^/\s]+@)?github\.com/|(?:ssh://)?git@github\.com[:/])"
        r"([A-Za-z0-9-]+)/([A-Za-z0-9_.-]+)", result.stdout.strip()
    )
    if not match or match[2] in {".", ".."}:
        return None
    return f"https://github.com/{match[1]}/{match[2].removesuffix('.git')}/commit/{sha}"


def details(project: Project, rules: Policy, item: Commit) -> dict:
    source = project.root
    previous, previous_state = version(source, rules, item.parents[0] if item.parents else None)
    current, state = version(source, rules, item.sha)
    result = message_result(rules, item.message, merge=len(item.parents) > 1, email=item.email)
    is_version_change = bool(item.parents and state == "known" and previous_state != "unknown" and current != previous)
    maintenance = (
        rules.data["changelog"]["maintenance_exemption"]
        and ((len(item.parents) > 1 and result["type"] == "merge")
             or (result["type"], result["scope"]) == ("docs", "changelog"))
        and result["ok"] and not result["breaking"]
        and changed(source, item) == {portable(rules.data["changelog"]["path"])}
    )
    return {
        "sha": item.sha, "parents": list(item.parents), "merge": len(item.parents) > 1, "date": item.date,
        "type": result["type"] if result["type"] in rules.data["types"] else None,
        "emoji": result["emoji"], "breaking": result["breaking"],
        "version": current, "previous_version": previous, "version_changed": is_version_change,
        "version_uncertain": state in {"unknown", "absent"} and rules.data["version"]["format"] != "none"
        or previous_state == "unknown",
        "commit_link": commit_link(source, item.sha), "maintenance": maintenance,
        "commands": [
            f"git show --no-patch --format=fuller {item.sha}",
            f"git diff --name-status --find-renames {item.parents[0]} {item.sha}" if item.parents
            else f"git show --format= --name-status --find-renames {item.sha}",
            f"git diff --find-renames {item.parents[0]} {item.sha}" if item.parents
            else f"git show --format= --find-renames {item.sha}",
        ],
    }


def entries(text: str) -> tuple[dict[str, list[str]], list[dict]]:
    blocks: dict[str, list[str]] = {}
    issues = []
    current = None
    closed = False
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        if fenced := re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line):
            token, suffix = fenced.groups()
            if fence is None:
                fence = token
            elif token.startswith(fence) and not suffix.strip():
                fence = None
            continue
        if fence is not None:
            continue
        if line == END:
            if closed:
                issues.append({"code": "duplicate-end", "line": number})
            closed = True
            current = None
        elif line.lstrip().startswith("<!-- blueprint:commit"):
            match = MARKER.fullmatch(line)
            current = None
            if not match or not SHA.fullmatch(match[1]) or closed:
                issues.append({"code": "invalid-marker", "line": number})
            elif match[1] in blocks:
                issues.append({"code": "duplicate-sha", "sha": match[1], "line": number})
            else:
                current = blocks.setdefault(match[1], [])
        elif current is not None:
            current.append(line)
    if blocks and not closed:
        issues.append({"code": "missing-end-marker"})
    return blocks, issues


CATEGORIES = (
    "Changes", "Changements", "Added", "Changed", "Deprecated", "Removed", "Fixed", "Security",
    "Performance", "Tests", "Documentation", "Infrastructure", "Compatibility",
)


def section_present(lines: list[str], names: tuple[str, ...]) -> bool:
    for index, line in enumerate(lines):
        if any(line == f"**{name}**" for name in names):
            following = next((candidate for candidate in lines[index + 1:] if candidate.strip()), "")
            if following.strip() and not following.lstrip().startswith(("**", "#", "<!--", "---")):
                return True
    return False


def validate_entry(lines: list[str], item: dict, rules: Policy) -> list[str]:
    heading = next((line for line in lines if line.strip() and line.strip() != "---"), "")
    failures = []
    sha = item["sha"]
    if f"Date : {item['date']}" not in lines:
        failures.append("incorrect-commit-date")
    commit_field = next((line[9:] for line in lines if line.startswith("Commit : ")), "")
    match = re.fullmatch(r"(?:\[)?\x60([a-f0-9]{7,64})\x60(?:\]\(([^)]+)\))?", commit_field)
    if not match or not sha.startswith(match[1]) or (item["commit_link"] and match[2] != item["commit_link"]):
        failures.append("incorrect-commit-reference")
    if item["version_changed"]:
        if heading != f"## 🔖 VERSION {item['version']}":
            failures.append("missing-or-incorrect-version-separator")
        previous = item["previous_version"] or "—"
        if f"**Changement de version : {previous} → {item['version']}**" not in lines:
            failures.append("incorrect-version-transition")
    elif heading.startswith("## 🔖 VERSION"):
        failures.append("unexpected-version-separator")
    else:
        match = re.fullmatch(r"### (\S+) (\S.*)", heading)
        emoji = normalize_emoji(match[1]) if match else None
        known = {normalize_emoji(value) for value in rules.glyphs.values()}
        if emoji not in known or (item["emoji"] and emoji != normalize_emoji(item["emoji"])):
            failures.append("incorrect-entry-gitmoji")
    if not section_present(lines, CATEGORIES):
        failures.append("missing-changes")
    if not section_present(lines, ("Impact",)):
        failures.append("missing-impact")
    if item["breaking"] and not section_present(lines, ("Breaking", "Compatibility", "Compatibilité")):
        failures.append("missing-breaking-description")
    return failures


def scan(project: Project, rules: Policy, *, at: str | None = None, before: str | None = None) -> dict:
    root = project.root
    require_full_history(root)
    sequence = [] if at is None and empty_main(root, rules) else history(root, rules, at=at)
    options = rules.data["changelog"]
    first = boundary(sequence, options["start_after"])
    window_start = boundary(sequence, before) if before is not None else first
    path = portable(options["path"])
    local = project.path(path)
    content = (snapshot(root, at, path) or "") if at else local.read_text(encoding="utf-8-sig") if local.is_file() else ""
    existing, issues = entries(content.lstrip("\ufeff"))
    index = {sha: number for number, sha in enumerate(sequence)}
    last = len(sequence)
    for sha in existing:
        if sha not in index:
            issues.append({"code": "sha-outside-first-parent", "sha": sha})
        else:
            if index[sha] >= last:
                issues.append({"code": "out-of-order", "sha": sha})
            last = index[sha]
    missing, warnings, exempt = [], [], []
    for sha in sequence[first:]:
        item = details(project, rules, commit(root, sha))
        if item["version_uncertain"]:
            warnings.append({"code": "product-version-uncertain", "sha": sha})
        if sha in existing:
            issues.extend({"code": code, "sha": sha} for code in validate_entry(existing[sha], item, rules))
        elif item["maintenance"]:
            exempt.append(sha)
        else:
            missing.append(item)
    current, state = version(root, rules, sequence[-1] if sequence else None)
    return {
        "ok": not missing and not issues, "project": project.data["project"]["id"], "branch": rules.data["main_branch"],
        "path": path, "version": current, "version_state": state, "start_after": options["start_after"],
        "considered": len(sequence) - first, "integrated": sequence[window_start:], "missing": missing,
        "exempt": exempt, "issues": issues, "warnings": warnings,
    }


def prompt(project: Project, rules: Policy, report: dict, limit: int | None = None) -> str:
    count = limit if limit is not None else rules.data["changelog"]["batch_size"]
    if not 1 <= count <= 100:
        raise Error("The prompt batch limit must be between 1 and 100")
    source = bundled(".blueprint/prompts/changelog.md").read_text(encoding="utf-8").strip()
    mapping = ", ".join(f"{kind} {'/'.join(rules.emoji(name) for name in names)}"
                        for kind, names in rules.data["types"].items())
    lines = [
        source, "", f"Projet {report['project']}, branche {report['branch']}, changelog {report['path']}.",
        f"Version du produit {report['version'] or 'indéterminée'} ({report['version_state']}).",
        f"Convention Gitmoji + Conventional Commits, langue {rules.data['language']}, "
        f"maximum {rules.data['max_subject']} caractères. Scope obligatoire {rules.data['scope_required']}.",
        f"Associations autorisées {mapping}.",
        "Format par entrée: marqueur \x60<!-- blueprint:commit SHA_COMPLET -->\x60, titre "
        "\x60### <gitmoji> <titre>\x60, \x60Date : YYYY-MM-DD\x60, \x60Commit : \x60 "
        "avec le SHA abrégé en code et le lien si disponible, une catégorie non vide et \x60**Impact**\x60.",
        "Pour une version, utiliser \x60## 🔖 VERSION X\x60 et \x60**Changement de version : A → X**\x60 "
        "dans la même entrée. Pour une rupture, ajouter \x60**Breaking**\x60 avec son impact.",
        f"Lot de {min(count, len(report['missing']))} sur {len(report['missing'])} commits manquants, "
        "du plus ancien au plus récent pour l'examen.", "",
    ]
    for item in report["missing"][:count]:
        lines.extend([
            f"## {item['sha']}", f"Date Git {item['date']}. Merge {'oui' if item['merge'] else 'non'}.",
            "Parents " + (", ".join(item["parents"]) or "aucun") + ".",
        ])
        if item["commit_link"]:
            lines.append(f"Lien {item['commit_link']}")
        if item["version_changed"]:
            lines.append(f"Version {item['previous_version'] or '—'} → {item['version']}.")
        if item["version_uncertain"]:
            lines.append("Version indéterminée dans au moins un arbre Git.")
        lines.extend(["", "\x60\x60\x60shell", *item["commands"], "\x60\x60\x60", ""])
    return "\n".join(lines) + "\n"
