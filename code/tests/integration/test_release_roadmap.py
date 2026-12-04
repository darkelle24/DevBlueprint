"""Release snapshots read committed first-parent evidence, not the worktree."""

from test_git_standard import commit, configure

from devblueprint import release_ledger, release_roadmap
from devblueprint.core import Project, git, read_yaml, yaml_text


def milestone(name, state):
    return dict(name=name, objective=name, state=state, value=name, problems=[], risks=[],
                criteria=["Acceptation"], final_value=name, audit="global")


def feature(name, state, document):
    return dict(name=name, objective=name, state=state, scope=[name], targets=[], priority="essential",
                compatibility="compatible", criteria=["Acceptation"], audit="functional",
                documents=[document], evidence=["evidence.md"])


def test_roadmap_publication_tracks_first_validation_and_revalidation(generated):
    project = Project.load(generated)
    data = {"schema_version": 1, "vision": "Projet", "milestones": {}, "features": {}, "versions": {}}
    for number in (1, 2):
        parent = f"M0{number}"
        overview = f"{parent}.md"
        doc = f"{parent}-F01.md"
        for path in (overview, doc, "evidence.md"):
            (generated / path).write_text("# Preuve\n", encoding="utf-8")
        data["milestones"][parent] = milestone(parent, "in-progress") | {"overview": overview, "documents": [overview]}
        data["features"][f"{parent}-F01"] = feature(parent, "tested", doc)
    roadmap = generated / "config/roadmap.yml"

    def checkpoint(message):
        roadmap.write_text(yaml_text(data), encoding="utf-8")
        return commit(generated, "📝 docs(roadmap): " + message)

    data["milestones"]["M1000"] = milestone("Historical identifier", "in-progress")
    initial = checkpoint("record partial evidence")
    del data["milestones"]["M1000"]
    first = data["features"]["M01-F01"]
    first["state"] = "validated"
    minor = checkpoint("accept first feature")
    first["state"] = "in-progress"
    reopened = checkpoint("reopen first feature")
    first["state"] = "integrated"
    for row in data["milestones"].values():
        row["state"] = "validated"
    data["features"]["M02-F01"]["state"] = "integrated"
    major = checkpoint("accept both milestones")
    first["name"] = "Uncommitted title"
    roadmap.write_text(yaml_text(data), encoding="utf-8")

    trace = release_roadmap.roadmap_trace(project, initial, minor)
    assert trace["milestones"] == {}
    assert trace["features"]["M01-F01"]["event"] == "validated"
    assert trace["features"].keys() == {"M01-F01"}
    assert not release_roadmap.roadmap_trace(project, minor, reopened)["features"]
    trace = release_roadmap.roadmap_trace(project, minor, major)
    assert trace["issues"] == []
    assert trace["milestones"]["M02"]["progress"] == {"validated": 1, "total": 1}
    assert trace["milestones"].keys() == {"M01", "M02"}
    assert trace["features"]["M01-F01"] == {
        "title": "M01", "path": "M01-F01.md", "state": "integrated", "event": "revalidated",
        "validated_at": major, "evidence": ["evidence.md"], "parent": {"id": "M01", "title": "M01", "path": "M01.md"},
    }
    assert trace["features"]["M02-F01"]["event"] == "validated"
    assert not release_roadmap.roadmap_trace(project, major, major)["features"]


def test_invalid_roadmap_yaml_returns_validation_errors(generated, invoke):
    roadmap = generated / "config/roadmap.yml"
    roadmap.write_text("[]\n", encoding="utf-8")
    sha = commit(generated, "📝 docs(roadmap): add invalid configuration")
    result = invoke("--project", generated, "roadmap", "validate", code=1)
    assert not result["ok"] and "roadmap" in result["error"]
    trace = release_roadmap.roadmap_trace(Project.load(generated), None, sha)
    assert trace["issues"] == [{"code": "roadmap-history-unreadable"}]


def test_roadmap_window_starts_at_previous_tag_not_changelog_cutoff():
    publication = {"through": "1" * 40, "commit": "2" * 40}
    assert release_roadmap.previous_boundary([("1.1.0", publication)]) == publication["commit"]


def test_normalize_recovers_only_attested_history_and_keeps_snapshot(generated, invoke):
    def run(*args, **kwargs):
        return invoke("--project", generated, "changelog", *args, **kwargs)

    configure(generated, version={"format": "text", "path": "VERSION"})
    (generated / "VERSION").write_text("1.1.0\n", encoding="utf-8")
    for path in ("M01.md", "M01-F01.md", "evidence.md"):
        (generated / path).write_text("# Preuve\n", encoding="utf-8")
    planning = {"schema_version": 1, "vision": "Projet", "versions": {},
                "milestones": {"M01": milestone("Parent", "in-progress") | {"overview": "M01.md", "documents": ["M01.md"]}},
                "features": {"M01-F01": feature("Titre publié", "tested", "M01-F01.md")}}
    roadmap = generated / "config/roadmap.yml"
    roadmap.write_text(yaml_text(planning), encoding="utf-8")
    commit(generated, "📝 docs(roadmap): record test evidence")
    planning["features"]["M01-F01"]["state"] = "validated"
    roadmap.write_text(yaml_text(planning), encoding="utf-8")
    sha = commit(generated, "📝 docs(roadmap): accept feature")
    git(generated, "tag", "v1.1.0", sha)
    run("migrate", "--apply")
    path = generated / "config/releases.yml"
    data = read_yaml(path)
    data.pop("policy")
    record = {"status": "published", "through": sha, "commit": sha, "tag": "v1.1.0",
              "date": "2026-12-04", "summary": ["Résumé historique."]}
    data["versions"] = {"1.1.0": record, "1.0.0": {"status": "historical"}}
    path.write_text(release_ledger.serialize(data), encoding="utf-8")
    run("generate", "--apply")
    planning["features"]["M01-F01"]["name"] = "Nouveau titre"
    roadmap.write_text(yaml_text(planning), encoding="utf-8")

    report = run("normalize", "--apply")
    assert report["versions_enriched"] == 1
    assert report["association_issues"] == [{"version": "1.0.0", "code": "historical-publication-unattested"}]
    found = read_yaml(path)
    assert found["versions"]["1.1.0"] == record
    assert found["roadmap_publications"]["1.1.0"]["features"]["M01-F01"]["title"] == "Titre publié"
    markdown = (generated / "CHANGELOG.md").read_text(encoding="utf-8")
    assert markdown.index("Résumé historique.") < markdown.index("🚀 Fonctionnalités validées")
    assert "[M01-F01 — Titre publié](<M01-F01.md>)" in markdown
    assert "Nouveau titre" not in markdown
    assert not run("normalize", "--apply")["changed"]
