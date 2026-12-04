"""Resolve removed references through verified native lifecycle imports."""

from collections import defaultdict
from functools import cached_property, lru_cache
from hashlib import sha256
from io import BytesIO
from urllib.parse import quote, urlsplit, urlunsplit

from . import changelog, documentation, git_standard as git
from .core import Error


class Imports:
    def __init__(self, resolver, head=None):
        self.resolver = resolver
        self.project = resolver.project
        self.head = head or resolver.at
        self.resolve = lru_cache(maxsize=None)(self.resolve)

    @cached_property
    def candidates(self):
        from .lifecycle import records

        path = self.project.logical("documentation")
        result = defaultdict(list)
        if self.resolver.at:
            files = git.output(self.project.root, "ls-tree", "-r", "--name-only", "-z", self.resolver.at,
                               "--", ":(literal)" + path).split("\0")
            indexed = ((file, self.resolver.metadata(file)) for file in files if file.lower().endswith(".md"))
        else:
            rows, issues = records(self.project)
            if issues:
                return result
            indexed = ((f"{path}/{file}", meta) for file, meta in rows.values())
        for file, meta in indexed:
            for kind in ("legacy_source", "moved_from"):
                if meta and (origin := meta.get(kind)):
                    result[origin["path"]].append((file, origin, kind))
        return result

    def resolve(self, destination):
        try:
            parsed = urlsplit(destination)
            if parsed.scheme or parsed.netloc or not parsed.path:
                return None
            relative = self.resolver.resolve(destination).path
            if relative is None:
                return None
            root = self.project.root
            head = self.head or git.revision(root, "HEAD", empty=True)
            if not head:
                return None
            # Do not replace a document that still exists, even if its fragment is broken.
            if self.resolver.valid(parsed.path):
                return None
            candidates = self.candidates.get(relative, [])
            if len(candidates) != 1:
                return None
            path, origin, kind = candidates[0]
            parent = git.output(root, "log", "-1", "--first-parent", "-m", "--format=%P", "--diff-filter=D",
                                head, "--", ":(literal)" + relative).split()
            source = changelog.snapshot_bytes(root, parent[0] if parent else head, relative)
            if source is None or sha256(source).hexdigest() != origin["sha256"]:
                return None
            target = (changelog.snapshot_bytes(root, self.resolver.at, path) if self.resolver.at
                      else self.project.require(path).read_bytes())
            if target is None:
                return None
            if kind == "legacy_source":
                from .roadmap_structure import GENERATED

                with BytesIO(target) as stream:
                    if (len(source) != origin["byte_length"] or documentation.read_front_matter(stream) is None
                            or stream.read(len(source) + 1) != b"\n" + source
                            or GENERATED.sub(b"", stream.read()).strip()):
                        return None
            else:
                prior = documentation.parse_markdown_metadata(source.decode("utf-8"))
                current = self.resolver.metadata(path)
                if not prior or not current or prior["title"].casefold() != current["title"].casefold():
                    return None
            href = changelog.project_reference_href(quote(path, safe="/"), self.resolver.changelog_path)
            candidate = urlunsplit(("", "", href, parsed.query, parsed.fragment))
            return candidate if self.resolver.valid(candidate) else None
        except (Error, OSError, UnicodeError, ValueError):
            return None


def verified(project, path, text, redirects, at=None):
    if redirects:
        from .changelog_references import Resolver

        imports = Imports(Resolver(project, path, text, at=at))
        issues = [{"code": "unverified-reference-redirect", "reference": old}
                  for old, new in redirects.items() if imports.resolve(old) != new]
        if issues:
            raise Error("References no longer match their verified native import", result={"issues": issues})
    return redirects
