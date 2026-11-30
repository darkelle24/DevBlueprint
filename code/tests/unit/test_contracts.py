import pytest
from jsonschema import Draft202012Validator

from devblueprint.core import TEMPLATE_DIRECTORY, Error, bundle, check, portable, read_yaml, validator
from devblueprint.documentation import validate_docs
from devblueprint import distribution


def test_every_schema_compiles():
    paths = (bundle() / TEMPLATE_DIRECTORY / ".blueprint/schemas").glob("*.schema.json")
    names = [path.name.removesuffix(".schema.json") for path in paths]
    assert {"project", "module", "agent-catalog", "lockfile"} <= set(names)
    for name in names:
        Draft202012Validator.check_schema(validator(name).schema)


@pytest.mark.parametrize("filename", ["../secret", "code/../secret", "C:/x", "a\\b", "code/NUL.txt", "foo. ", ".git/config", "/etc/passwd"])
def test_unsafe_paths(filename):
    with pytest.raises(Error):
        portable(filename)
    with pytest.raises(Error):
        portable(filename + "/")


def test_yaml_duplicate_is_rejected(tmp_path):
    path = tmp_path / "invalid.yml"
    path.write_text("x: 1\nx: 2\n", encoding="utf-8")
    with pytest.raises(Error, match="invalid YAML"):
        read_yaml(path)


def test_unknown_schema_properties_are_rejected():
    with pytest.raises(Error, match="additionalProperties"):
        check("configuration", {"schema_version": 1, "values": {}, "secret": "must not appear"})
    with pytest.raises(Error, match="const"):
        check("configuration", {"schema_version": 2, "values": {}})


@pytest.mark.parametrize("path", ["tests/private.py", ".codex/instructions.md", ".blueprint/node_modules/some.js",
                                 ".blueprint/tools/installer.exe", ".blueprint/other/.env",
                                 "code/AGENTS.md", "code/tests/test_internal.py", "code/template/project.yml"])
def test_distribution_forbids_internal_or_sensitive_files(tmp_path, path):
    policy = read_yaml(bundle() / "distribution.yml")
    candidate = tmp_path / "sample"
    candidate.write_text("sample", encoding="utf-8")
    files = {name: candidate for name in [*policy["required"], path]}
    with pytest.raises(Error, match="forbidden"):
        distribution.verify(files, policy)


def test_internal_documentation_is_valid():
    from pathlib import Path
    report = validate_docs(Path(__file__).resolve().parents[3] / "docs", "devblueprint")
    assert report["ok"], report
