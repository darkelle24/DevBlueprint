"""Project-owned release metadata and deterministic changelog views."""

from __future__ import annotations

import re
from contextlib import nullcontext
from functools import lru_cache

import yaml

from . import changelog, git_standard as git, versions
from .core import Error, Project, atomic_write, bundled, check, parse_yaml, read_yaml


DEFAULTS = ".blueprint/git/release-defaults.yml"
RELEASE_STATES = {"published", "historical"}
ARCHIVE_HEADING = re.compile(r"(?m)^## v?([0-9][0-9A-Za-z.+-]*)[ \t]*$")


class LedgerDumper(yaml.SafeDumper):
    pass


def literal_multiline(dumper, value):
    style = "|" if "\n" in value else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style=style)


LedgerDumper.add_representer(str, literal_multiline)


def serialize(data: dict) -> str:
    return yaml.dump(data, Dumper=LedgerDumper, allow_unicode=True, sort_keys=False)


def source_path(project: Project) -> str:
    return f"{project.logical('configuration')}/releases.yml"


@lru_cache(maxsize=1)
def defaults() -> dict:
    return read_yaml(bundled(DEFAULTS))


def settings(ledger: dict) -> dict:
    override = ledger.get("policy", {})
    result = defaults() | override
    for key in ("emoji", "categories", "audit"):
        result[key] = defaults()[key] | override.get(key, {})
    if set(result["emoji"]) != set(defaults()["emoji"]) or len({
        git.normalize_emoji(glyph) for glyph in result["emoji"].values()
    }) != len(result["emoji"]):
        raise Error("Release emojis must use distinct glyphs and known identifiers")
    if any(not re.fullmatch(r"[\u2190-\u27ff\U0001f000-\U0001faff][\u200d\ufe0f\u2190-\u27ff\U0001f000-\U0001faff]*", glyph)
           for glyph in result["emoji"].values()):
        raise Error("Release glyphs must be Unicode emoji")
    return result


def load(project: Project, at: str | None = None) -> dict | None:
    relative = source_path(project)
    path = project.path(relative)
    text = changelog.snapshot(project.root, at, relative) if at else (
        path.read_text(encoding="utf-8-sig") if path.is_file() else None
    )
    if text is None:
        return None
    data = parse_yaml(text, relative)
    validate(data)
    return data


def validate(data: dict) -> None:
    check("release-ledger", data)
    policy = settings(data)
    targets = set(data["versions"]) | ({data["target"]} if "target" in data else set())
    for value in targets:
        target_version(value, policy)
    for family in data.get("series", {}):
        if not re.fullmatch(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.x", family):
            raise Error(f"Invalid release series: {family}")
    for alias, value in data.get("aliases", {}).items():
        if not re.fullmatch(r"v?(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", alias):
            raise Error(f"Invalid historical version alias: {alias}")
        if value not in data["versions"] or data["versions"][value]["status"] != "historical":
            raise Error(f"Alias {alias} must refer to a historical record")
    seen_precedence = set()
    for value, item in data["versions"].items():
        version = versions.require(value)
        precedence = (version.major, version.minor, version.patch, version.prerelease)
        if precedence in seen_precedence:
            raise Error(f"Multiple ledger versions share SemVer precedence: {value}")
        seen_precedence.add(precedence)
        if previous := item.get("previous"):
            if not versions.require(previous) < version:
                raise Error(f"Previous release must precede {value}")
        if version.prerelease:
            if item.get("final") != f"{version.major}.{version.minor}.{version.patch}":
                raise Error(f"{value} must reference its final version")
        elif "final" in item:
            raise Error(f"Stable release {value} cannot declare a final target")
        if item["status"] == "published" and not {"tag", "commit", "through", "date", "summary"} <= item.keys():
            raise Error(f"Publication evidence is incomplete for {value}")
        if item["status"] == "published" and not item["summary"]:
            raise Error(f"Release summary is required for {value}")
        if item["status"] not in RELEASE_STATES and {"tag", "commit", "date"} & item.keys():
            raise Error(f"Publication evidence belongs to published or historical versions: {value}")
        for module_version in item.get("modules", {}).values():
            versions.require(module_version)
    for change, item in data.get("changes", {}).items():
        for target in item["targets"]:
            target_version(target, policy)
        published = item.get("released_in")
        if published and (published not in item["targets"] or published not in data["versions"]
                          or data["versions"][published]["status"] != "published"
                          or change not in data["versions"][published].get("openspec", [])):
            raise Error(f"Invalid release association for OpenSpec change {change}")
    for sha, entry in data["entries"].items():
        content = entry["markdown"]
        if "<!-- blueprint:" in content:
            embedded, issues = changelog.entries(f"<!-- blueprint:commit {sha} -->\n{content}\n{changelog.END}\n")
            if issues or set(embedded) != {sha}:
                raise Error(f"Unexpected changelog marker inside entry {sha}")
        if sha in entry.get("commits", []):
            raise Error(f"Entry {sha} repeats its integration SHA")


def target_version(value: str, policy: dict):
    version = versions.require(value)
    if version.prerelease and (len(version.prerelease) != 2
                               or version.prerelease[0] not in policy["channels"]
                               or not version.prerelease[1].isdigit()
                               or int(version.prerelease[1]) < 1):
        raise Error(f"Use a configured pre-release channel followed by a positive sequence: {value}")
    return version


def positions(sequence: list[str]) -> dict[str, int]:
    return {sha: index for index, sha in enumerate(sequence)}


def ordered_entries(data: dict, index: dict[str, int]) -> list[str]:
    return sorted(data["entries"], key=lambda sha: (index.get(sha, -1), sha), reverse=True)


def projection(data: dict, index: dict[str, int]) -> str:
    parts = [data.get("prefix", f"# {data.get('title', 'Journal des changements')}\n\n## À paraître\n\n")]
    for sha in ordered_entries(data, index):
        parts.append(f"<!-- blueprint:commit {sha} -->\n")
        parts.append(data["entries"][sha]["markdown"])
        if not parts[-1].endswith("\n"):
            parts.append("\n")
    parts.extend((changelog.END + "\n", data.get("legacy_archive", "")))
    return "".join(parts)


def preserves_adoption(before: str, data: dict, index: dict[str, int], *, allow_correction: bool = False) -> bool:
    if changelog.END not in before and not changelog.entries(before)[0]:
        return not before or data.get("prefix", "") + data.get("legacy_archive", "") == before
    return changelog.preserves_log(before, projection(data, index), allow_correction=allow_correction)


def preserves_published(before: dict, after: dict, *, allow_correction: bool = False) -> bool:
    for value, record in before["versions"].items():
        if record["status"] not in RELEASE_STATES:
            continue
        replacement = after["versions"].get(value, {})
        if allow_correction:
            immutable = ("status", "through", "tag", "commit")
            if any(record.get(key) != replacement.get(key) for key in immutable):
                return False
        elif record != replacement:
            return False
    return True


def released(data: dict, index: dict[str, int]) -> list[tuple[str, dict]]:
    records = sorted(data["versions"].items(), key=lambda pair: versions.require(pair[0]))
    result = []
    last = -1
    for version, item in records:
        if item["status"] != "published":
            continue
        cutoff = index.get(item["through"], -1)
        if cutoff <= last:
            raise Error(f"Release boundary for {version} is missing or out of order on first-parent history")
        result.append((version, item))
        last = cutoff
    return result


def assignment(data: dict, index: dict[str, int]) -> dict[str, str | None]:
    boundaries = [(index[item["through"]], version) for version, item in released(data, index)]
    result = {}
    boundary = 0
    for sha in reversed(ordered_entries(data, index)):
        while boundary < len(boundaries) and index.get(sha, -1) > boundaries[boundary][0]:
            boundary += 1
        result[sha] = boundaries[boundary][1] if boundary < len(boundaries) else None
    return result


def archive_sections(data: dict) -> tuple[str, dict[str, str]]:
    archive = data.get("legacy_archive", "")
    matches = list(ARCHIVE_HEADING.finditer(archive))
    sections = {}
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(archive)
        value = data.get("aliases", {}).get(match[1], match[1])
        if value not in data["versions"] or data["versions"][value]["status"] != "historical":
            raise Error(f"Archive heading has no historical version record: {match[1]}")
        if value in sections:
            raise Error(f"Duplicate archive section for {value}")
        sections[value] = archive[match.end():end].strip("\n")
    return archive[:matches[0].start()] if matches else archive, sections


def display_entry(entry: dict, *, nested: bool) -> str:
    rendered = []
    for line in entry["markdown"].strip("\n").splitlines():
        if nested and line.startswith(("## ", "### ", "#### ")):
            line = "#" + line
        rendered.append(line)
    return "\n".join(rendered)


def version_section(value: str, item: dict, policy: dict) -> list[str]:
    version = versions.require(value)
    previous = versions.parse(item.get("previous"))
    kind = versions.kind(version, previous)
    if not version.prerelease and previous and previous.prerelease and previous.truncate() == version.truncate():
        kind = versions.kind(version)
    status = " — archive éditoriale" if item["status"] == "historical" else ""
    lines = [f"### {policy['emoji'][kind]} v{value} — {kind}{status}"]
    if item.get("summary"):
        lines += ["", "#### Résumé", "", *item["summary"]]
    if item["status"] == "historical" and not item.get("tag"):
        lines += ["", "Métadonnées de publication non renseignées dans l’historique."]
    labels = {"date": "Publication", "tag": "Tag Git", "commit": "Commit",
              "previous": "Version précédente", "milestone": "Jalon", "final": "Version finale",
              "compatibility": "Compatibilité"}
    fields = [f"- {label} · `{item[key]}`" for key, label in labels.items() if key in item]
    if item.get("modules"):
        fields.extend(f"- Module `{name}` · `{version}`" for name, version in sorted(item["modules"].items()))
    for key, label in (("migrations", "Migration"), ("audits", "Audit"), ("references", "Référence"),
                       ("openspec", "OpenSpec"), ("issues", "Problème connu"), ("limitations", "Limitation")):
        fields.extend(f"- {label} · {value}" for value in item.get(key, []))
    if fields:
        lines += ["", *fields]
    return lines


def render(data: dict, index: dict[str, int]) -> str:
    policy = settings(data)
    emoji = policy["emoji"]
    title = data.get("title", "Journal des changements")
    lines = [f"# {title}", "", "<!-- Généré depuis la source de releases du projet. -->",
             "<!-- markdownlint-disable MD024 -->", "", f"## {emoji['UNRELEASED']} Non publié — UNRELEASED"]
    if data.get("target"):
        lines += ["", f"Version cible · `{data['target']}`"]
    candidate = data["versions"].get(data.get("target"), {})
    if candidate.get("status") in {"planned", "in-development"} and candidate.get("summary"):
        lines += ["", "### Résumé de la cible", "", *[f"- {line}" for line in candidate["summary"]]]
    prefix = data.get("prefix", "").splitlines()
    editorial = [line for line in prefix[1:] if not line.startswith(("## À paraître", "<!-- markdownlint-"))]
    if "".join(editorial).strip():
        lines += ["", "\n".join(editorial).strip()]
    groups: dict[str | None, list[str]] = {}
    for sha, value in assignment(data, index).items():
        groups.setdefault(value, []).append(sha)

    def append_entries(shas, *, nested):
        for sha in reversed(shas):
            lines.extend(("", f"<!-- blueprint:commit {sha} -->",
                          display_entry(data["entries"][sha], nested=nested)))

    append_entries(groups.get(None, []), nested=False)
    remainder, archive = archive_sections(data)
    available = [(value, item) for value, item in data["versions"].items() if item["status"] in RELEASE_STATES]
    current_series = None
    for value, item in sorted(available, key=lambda pair: versions.require(pair[0]), reverse=True):
        version = versions.require(value)
        family = f"{version.major}.{version.minor}.x"
        if family != current_series:
            lines += ["", "---", "", f"## {emoji['SERIES']} Série {family} — SERIES"]
            if description := data.get("series", {}).get(family):
                lines += ["", description]
            current_series = family
        else:
            lines += ["", "---"]
        lines += ["", *version_section(value, item, policy)]
        if value in archive:
            lines += ["", archive[value].lstrip("\n")]
        append_entries(groups.get(value, []), nested=True)
    if remainder.strip():
        lines += ["", "---", "", "## Archives éditoriales", "", remainder.strip("\n")]
    return "\n".join(lines).rstrip() + "\n"


def migrate(project: Project, rules: git.Policy, sequence: list[str], *, apply: bool) -> dict:
    source = project.path(source_path(project))
    target = project.path(rules.data["changelog"]["path"])
    if source == target:
        raise Error("The changelog and its source must use distinct paths")
    with project.project_lock() if apply else nullcontext():
        if source.exists():
            raise Error("A release ledger already exists. Use changelog generate.")
        original_bytes = target.read_bytes() if target.is_file() else None
        original = original_bytes.decode("utf-8-sig").replace("\r\n", "\n") if original_bytes else ""
        blocks, issues = changelog.entries(original, preserve_fences=True)
        if issues:
            raise Error("Repair existing changelog markers before migration")
        match = re.search(changelog.MARKER.pattern, original, flags=re.MULTILINE)
        before, marker, archive = original.partition(changelog.END)
        if not marker and not match and (historical := ARCHIVE_HEADING.search(original)):
            before, archive = original[:historical.start()], original[historical.start():]
        prefix = (original[:match.start()] if match else before) or "# Journal des changements\n\n## À paraître\n\n"
        title = next((line[2:] for line in prefix.splitlines() if line.startswith("# ")), "Journal des changements")
        data = {"schema_version": 1, "title": title, "prefix": prefix, "legacy_archive": archive,
                "entries": {sha: {"markdown": "\n".join(lines) + "\n"} for sha, lines in blocks.items()},
                "versions": {}}
        for heading in ARCHIVE_HEADING.finditer(data["legacy_archive"]):
            label = heading[1]
            version = label if versions.parse(label) else label + ".0"
            if not versions.parse(version):
                raise Error(f"Unrecognized archived version: {label}")
            if label != version:
                data.setdefault("aliases", {})[label] = version
            data["versions"][version] = {"status": "historical"}
            parsed = versions.require(version)
            if parsed.prerelease:
                data["versions"][version]["final"] = f"{parsed.major}.{parsed.minor}.{parsed.patch}"
        validate(data)
        index = positions(sequence)
        preserved = preserves_adoption(original, data, index)
        if not blocks.keys() <= index.keys() or not preserved:
            raise Error("Migration would alter changelog history or include a SHA outside first-parent history")
        generated = render(data, index)
        if apply:
            if source.exists() or (target.read_bytes() if target.exists() else None) != original_bytes:
                raise Error("Changelog changed during migration. Retry with the current files.")
            atomic_write(source, serialize(data))
            try:
                atomic_write(target, generated)
            except BaseException:
                source.unlink()
                raise
    return {"ok": True, "dry_run": not apply, "source": source_path(project),
            "before": {"lines": len(original.splitlines()), "entries": len(blocks)},
            "after": {"lines": len(generated.splitlines()), "entries": len(data["entries"]),
                      "archived_versions": list(data["versions"]), "aliases": data.get("aliases", {})}}
