"""Project Git policy, commit validation and explicit repository hooks."""

from __future__ import annotations

import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .core import Error, Project, bundled, check, git, linked, portable, read_json, read_yaml, scoped


SHA = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
SUBJECT = re.compile(r"([^ \t]+) ([a-z][a-z0-9-]*)(?:\(([a-z0-9]+(?:[./_-][a-z0-9]+)*)\))?(!)?: (\S(?:.*\S)?)\Z")
TRAILER = re.compile(r"(?:BREAKING CHANGE|BREAKING-CHANGE|[A-Za-z][A-Za-z0-9-]*):[ \t]+\S")
NATIVE_MERGE = re.compile(r"Merge (?:pull request #[1-9][0-9]* from \S+|(?:remote-tracking )?(?:branch(?:es)?|tags?|commits?) .+)")
HOOK = b'#!/bin/sh\n# DevBlueprint commit-msg v1\nexec blueprint git validate --hook --message-file "$1"\n'


def query(root: Path, *args: str) -> subprocess.CompletedProcess:
    env = {key: value for key, value in os.environ.items()
           if key.upper() not in {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_NAMESPACE"}}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_REPLACE_OBJECTS="1")
    return subprocess.run(["git", "-C", str(root), *args], text=True, encoding="utf-8", errors="replace",
                          capture_output=True, timeout=60, check=False, env=env)


def output(root: Path, *args: str) -> str:
    result = query(root, *args)
    if result.returncode:
        raise Error(f"Git {args[0]} failed. Check the repository and requested history bounds.")
    return result.stdout


def repo(project: Project) -> Path:
    top = Path(git(project.root, "rev-parse", "--show-toplevel")).resolve()
    if top != project.root:
        raise Error("The DevBlueprint project must be the root of its Git worktree")
    return top


def revision(root: Path, value: str, *, empty: bool = False) -> str | None:
    resolved = query(root, "rev-parse", "--verify", "--end-of-options", f"{value}^{{commit}}")
    if not resolved.returncode and SHA.fullmatch(resolved.stdout.strip()):
        return resolved.stdout.strip()
    if empty and value == "HEAD" and not query(root, "symbolic-ref", "-q", "HEAD").returncode:
        return None
    raise Error("The Git history boundary is unavailable locally. Fetch the full history or select an existing commit.")


def require_full_history(root: Path) -> None:
    if output(root, "rev-parse", "--is-shallow-repository").strip() != "false":
        raise Error("Shallow clone. Fetch full history (git fetch --unshallow) and retry.")


def normalize_emoji(emoji: str) -> str:
    return emoji.removesuffix("\ufe0f")


@dataclass
class Policy:
    data: dict
    glyphs: dict[str, str]

    def emoji(self, name: str) -> str:
        return self.glyphs[name]


def policy(project: Project) -> Policy:
    # Older installed blueprints can use the package defaults before adoption.
    installed = project.path(".blueprint/git").exists()
    source = project.require if installed else bundled
    defaults = read_yaml(source(".blueprint/git/defaults.yml"))
    check("git", defaults)
    path = project.path(f"{project.logical('configuration')}/git.yml")
    override = read_yaml(path) if path.is_file() else {"schema_version": 1}
    check("git", override, "git.yml")
    effective = defaults | override
    for section in ("changelog", "release"):
        effective[section] = defaults[section] | override.get(section, {})
    effective["main_branch"] = effective["main_branch"].strip()
    if query(project.root, "check-ref-format", f"refs/heads/{effective['main_branch']}").returncode:
        raise Error("Git policy contains an invalid main branch")
    for path in (effective["changelog"]["path"], effective["release"]["roadmap"],
                 effective["release"]["openspec_changes"]):
        if path is not None:
            portable(path)
    version = effective["version"]
    if version["format"] != "none":
        if "path" not in version:
            raise Error("Git policy version source requires a path")
        portable(version["path"])
        if version["path"] == effective["changelog"]["path"]:
            raise Error("The changelog and version source must use separate files")
        if version["format"] in {"json", "toml"} and not version.get("key"):
            raise Error("JSON and TOML version sources require a dotted key")
        if version["format"] == "csproj" and version.get("key") and not re.fullmatch(r"[A-Za-z_][\w.-]*", version["key"]):
            raise Error("Invalid csproj version element")
    catalog = read_json(source(".blueprint/git/gitmojis.json"))
    glyphs = catalog["gitmojis"] | catalog["devblueprint_extensions"]
    if any(name not in glyphs for names in effective["types"].values() for name in names):
        raise Error("Git policy contains a name absent from the Gitmoji catalog and DevBlueprint extensions")
    return Policy(effective, glyphs)


@dataclass(frozen=True)
class Commit:
    sha: str
    parents: tuple[str, ...]
    date: str
    email: str
    message: str


def commit(root: Path, sha: str) -> Commit:
    shown = output(root, "show", "-s", "--format=%H%x00%P%x00%cI%x00%ae%x00%B", sha)
    actual, parents, date, email, message = shown.split("\0", 4)
    return Commit(actual, tuple(parents.split()), date.split("T", 1)[0], email, message.rstrip())


def changed(root: Path, item: Commit) -> set[str]:
    args = [item.parents[0], item.sha] if item.parents else ["--root", item.sha]
    names = output(root, "diff-tree", "-r", "--name-only", "--no-renames", "--no-commit-id", "-z", *args)
    return set(names.rstrip("\0").split("\0")) if names else set()


def message_result(rules: Policy, message: str, *, merge: bool = False, email: str = "",
                   subject_only: bool = False) -> dict:
    lines = message.splitlines()
    subject = lines[0] if lines else ""
    settings = rules.data
    issues = []
    if subject != subject.strip() or len(subject) > settings["max_subject"] or any(not c.isprintable() for c in subject):
        issues.append("subject-format-or-length")
    # A single trailer block follows a blank line. Continuation lines are permitted.
    footer = message.rstrip().split("\n\n")[-1].splitlines() if "\n\n" in message.rstrip() else []
    trailer_block = bool(footer and TRAILER.match(footer[0]) and all(
        TRAILER.match(line) or line.startswith((" ", "\t")) for line in footer
    ))
    trailers = footer if trailer_block else []
    breaking_footer = any(re.match(r"BREAKING(?: CHANGE|-CHANGE):[ \t]+\S", line) for line in trailers)
    if any(re.match(r"BREAKING(?: CHANGE|-CHANGE):", line) and line not in trailers for line in lines[1:]):
        issues.append("invalid-breaking-footer")
    if merge and settings["merge"] == "native" and NATIVE_MERGE.fullmatch(subject):
        names = settings["types"].get("merge", [])
        return {"ok": not issues, "issues": issues, "kind": "native-merge", "type": "merge", "scope": None,
                "emoji": rules.emoji(names[0]) if names else None, "breaking": breaking_footer}
    if any(email == entry["email"] and subject in entry["subjects"] for entry in settings["automatic"]):
        return {"ok": not issues, "issues": issues, "kind": "automatic", "type": None, "scope": None,
                "emoji": None, "breaking": breaking_footer}
    match = SUBJECT.fullmatch(subject)
    if not match:
        return {"ok": False, "issues": [*issues, "expected-gitmoji-conventional-subject"], "kind": "invalid",
                "type": None, "scope": None, "emoji": None, "breaking": breaking_footer}
    emoji, kind, scope, bang, _ = match.groups()
    emoji_name = next((name for name, glyph in rules.glyphs.items() if normalize_emoji(glyph) == normalize_emoji(emoji)), None)
    if kind not in settings["types"]:
        issues.append("commit-type-not-allowed")
    if emoji_name is None:
        issues.append("unknown-unicode-gitmoji")
    elif emoji_name not in settings["types"].get(kind, ()):
        issues.append("gitmoji-type-mismatch")
    if emoji_name == "boom" and not (bang or breaking_footer):
        issues.append("breaking-gitmoji-requires-breaking-marker")
    if (settings["scope_required"] and not scope) or (scope and settings["scopes"] and scope not in settings["scopes"]):
        issues.append("scope-not-allowed-or-missing")
    openspec = [line for line in trailers if line.startswith("OpenSpec:")]
    valid_references = all(re.fullmatch(r"OpenSpec: [a-z0-9]+(?:-[a-z0-9]+)*", line) for line in openspec)
    if ((settings["openspec"] == "required" and not openspec and not subject_only)
            or (settings["openspec"] != "off" and not valid_references)):
        issues.append("openspec-reference")
    return {"ok": not issues, "issues": issues, "kind": "conventional", "type": kind, "scope": scope,
            "emoji": emoji if emoji_name else None, "breaking": bool(bang or breaking_footer)}


def history(root: Path, rules: Policy, *, at: str | None = None) -> list[str]:
    require_full_history(root)
    head = at or revision(root, f"refs/heads/{rules.data['main_branch']}", empty=False)
    return output(root, "rev-list", "--first-parent", "--reverse", head).splitlines()


def empty_main(root: Path, rules: Policy) -> bool:
    return revision(root, "HEAD", empty=True) is None and (
        output(root, "symbolic-ref", "HEAD").strip() == f"refs/heads/{rules.data['main_branch']}"
    )


def boundary(sequence: list[str], after: str | None) -> int:
    if after is None:
        return 0
    if not SHA.fullmatch(after) or after not in sequence:
        raise Error("Coverage boundary is no longer on the first-parent chain. Check for rewritten history.")
    return sequence.index(after) + 1


def validate_items(root: Path, rules: Policy, shas: list[str]) -> dict:
    invalid = []
    for sha in shas:
        item = commit(root, sha)
        result = message_result(rules, item.message, merge=len(item.parents) > 1, email=item.email)
        if not result["ok"]:
            invalid.append({"sha": sha, "issues": result["issues"]})
    return {"ok": not invalid, "checked": len(shas), "invalid": invalid}


def validate_text(root: Path, rules: Policy, path: Path, *, hook: bool) -> dict:
    raw = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    if not hook:
        return message_result(rules, raw)
    git_path = Path(output(root, "rev-parse", "--path-format=absolute", "--git-path", "MERGE_HEAD").strip())
    ident = output(root, "var", "GIT_AUTHOR_IDENT")
    email = re.search(r"<([^<>]+)>", ident)
    comment = query(root, "config", "--get", "core.commentChar")
    char = comment.stdout.strip() if not comment.returncode else "#"
    cleanup = query(root, "config", "--get", "commit.cleanup").stdout.strip()
    strip_comments = cleanup == "strip" or (cleanup in ("", "default") and os.environ.get("GIT_EDITOR") != ":")
    raw = "\n".join(
        line for line in raw.splitlines() if not (strip_comments and len(char) == 1 and line.startswith(char))
    ).strip("\n")
    return message_result(rules, raw, merge=git_path.is_file(), email=email[1] if email else "")


def hook_action(project: Project, operation: str, *, plan: bool) -> dict:
    root = repo(project)
    custom = query(root, "config", "--get", "core.hooksPath")
    if custom.returncode != 1:
        raise Error("An existing core.hooksPath or Git configuration error prevents automatic hook management")
    common = Path(output(root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())
    hook = scoped(common, "hooks/commit-msg")
    current = hook.read_bytes() if hook.is_file() else None
    if linked(hook) or (hook.exists() and current != HOOK):
        raise Error("The commit-msg hook already belongs to the project. Preserve it and wire in blueprint explicitly.")
    install = operation == "install"
    change = (current is None) if install else (current == HOOK)
    if change and not plan:
        if install:
            hook.parent.mkdir(parents=True, exist_ok=True)
            with hook.open("xb") as stream:
                stream.write(HOOK)
            try:
                hook.chmod(0o755)
            except OSError:
                hook.unlink()
                raise
        else:
            hook.unlink()
    return {"ok": True, "plan": plan, "operation": operation, "changed": change and not plan,
            "would_change": change, "hook": "hooks/commit-msg"}
