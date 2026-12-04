"""Documentary reference formatting and reference-only migrations."""

from devblueprint import changelog, changelog_references as refs
from devblueprint.core import Project


def write(root, path, text="# Document\n"):
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(text, encoding="utf-8")


def test_classification_names_collisions_and_relative_links(generated):
    examples = {
        "docs/roadmap/M04/M04.md": "milestone",
        "docs/roadmap/M04/F10/F10.md": "feature",
        "docs/roadmap/M04/F10/PROMPT.md": "prompt",
        "docs/roadmap/M04/F10/AUDIT.md": "audit",
        "docs/roadmap/M04/F10/TESTS.md": "test",
        "docs/roadmap/M04/F10/DESIGN.md": "design",
        "docs/roadmap/M04/F10/SPECS.md": "specification",
        "docs/roadmap/M04/F10/DECISION.md": "decision",
        "docs/roadmap/M04/F10/evidence.md": "audit",
        "docs/roadmap/M04/F10/MIGRATION.md": "migration",
        "docs/roadmap/M03/F10/PROMPT.md": "prompt",
        "docs/specifications/API [été] (2)#1.md": "specification",
        "openspec/changes/old/proposal.md": "specification",
        "unknown.md": "other",
    }
    for path in examples:
        write(generated, path)
    document = "docs/roadmap/M04/F10/AUDIT.md"
    write(generated, document, """---
schema_version: 1
type: decision
id: DEC-123
title: Décision
summary: Choix d’architecture.
status: proposed
tags: []
relations: []
---
""")
    examples[document] = "decision"
    write(generated, "docs/roadmap/M04/F10/evidence.md", """---
schema_version: 1
type: audit
id: M03-F10:AUD-1234567890ABCDEF
owner: M03-F10
title: Audit
summary: Conclusion.
status: draft
created_on: "2026-12-04"
tags: []
relations: []
---
""")
    resolver = refs.Resolver(Project.load(generated), "logs/CHANGELOG.md", "")
    links = [resolver.from_path(path.replace("#", "%23")) for path in examples]
    assert {link.reference.path: link.reference.category for link in links} == examples
    decision = next(link.reference for link in links if link.reference.path == document)
    assert (decision.document_id, decision.milestone, decision.feature) == ("DEC-123", "M04", "M04-F10")
    rendered = refs.render(links)
    assert rendered == refs.render(reversed(links))
    assert "- [PROMPT.md — M04/F10](<../docs/roadmap/M04/F10/PROMPT.md>)" in rendered
    assert "- [PROMPT.md — M03/F10](<../docs/roadmap/M03/F10/PROMPT.md>)" in rendered
    special = next(line for line in rendered if "API" in line)
    assert special == r"- [API \[été\] (2)#1.md](<../docs/specifications/API%20%5B%C3%A9t%C3%A9%5D%20%282%29%231.md>)"
    assert changelog.reference_issues(["#### Références et traçabilité", *rendered], resolver.valid) == []
    evidence = next(link.reference for link in links if link.reference.name == "evidence.md")
    assert (evidence.document_id, evidence.milestone, evidence.feature) == (
        "M03-F10:AUD-1234567890ABCDEF", "M03", "M03-F10"
    )
    assert refs.GROUPS - set(rendered) == {"**📚 Documentation :**"}


def test_legacy_migration_preserves_bytes_and_reports_exceptions(generated, invoke):
    def run(*args):
        return invoke("--project", generated, "changelog", "normalize-references", *args)

    write(generated, "openspec/changes/old/proposal.md")
    write(generated, "docs/roadmap/M04/F10/TESTS.md", "# Résultat\n")
    view = generated / "CHANGELOG.md"
    original = """# Journal

## 1.2.0
Date : 2026-01-02 · Version : [V1.1.0](#110)
Commit : `abc123`

### Références et traçabilité

- [Référence 1](<openspec/changes/old/proposal.md>)
- [Référence 1](<openspec/changes/old/proposal.md>)
- [Campagne de recette](docs/roadmap/M04/F10/TESTS.md#résultat)

## 1.1.0
### Références et traçabilité

- [Référence 1](<docs/roadmap/M04/F10/TESTS.md>)
- [Cassé](missing.md)

## 1.0.0
### Références et traçabilité

- [Lien avec un titre](openspec/changes/old/proposal.md "Titre")

## Exemples

```markdown
### Références et traçabilité
- [Référence 1](fake.md)
```
"""
    encoded = original.replace("\n", "\r\n").encode("utf-8-sig")
    view.write_bytes(encoded)
    preview = run("--dry-run", "--details")
    assert view.read_bytes() == encoded
    assert preview["references_migrated"] == 2 and preview["duplicates_removed"] == 1
    assert [row["issues"][0]["code"] for row in preview["exceptions"]] == [
        "broken-reference", "unsupported-reference"
    ]
    assert "proposal.md" in preview["diff"] and "abc123" not in preview["diff"]
    assert run("--apply")["changed"]
    expected = original.replace(
        "- [Référence 1](<openspec/changes/old/proposal.md>)\n"
        "- [Référence 1](<openspec/changes/old/proposal.md>)\n"
        "- [Campagne de recette](docs/roadmap/M04/F10/TESTS.md#résultat)",
        "**🧪 Tests et rapports de tests :**\n\n"
        "- [Campagne de recette](docs/roadmap/M04/F10/TESTS.md#résultat)\n\n"
        "**📋 Spécifications :**\n\n- [proposal.md](<openspec/changes/old/proposal.md>)",
    )
    assert view.read_bytes() == expected.replace("\n", "\r\n").encode("utf-8-sig")
    assert not run("--apply")["would_change"]


def test_reference_presentation_signature_retains_links_and_prose():
    entry = (
        "Date : 2026-12-04\n\n#### Références et traçabilité\n\n"
        "**🔗 Autres références :**\n\n- [Fiche](<fiche.md>)\n"
    )
    signature = refs.presentation_signature
    assert signature(entry) == signature(entry.replace("🔗 Autres références", "📚 Documentation"))
    assert signature(entry) != signature(entry.replace("<fiche.md>", "<fiche2.md>"))
    assert signature(entry) != signature(entry.replace("2026-12-04", "2026-12-05"))
