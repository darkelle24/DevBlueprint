import os
from pathlib import Path

import pytest

from devblueprint.core import atomic_write, read_yaml, yaml_text, bundle
from devblueprint.modules import docker_process


def test_docker_project_command_plans_without_daemon(generated, invoke):
    dockerfile = "docker/Dockerfile"
    atomic_write(generated / dockerfile, "FROM scratch\n")
    atomic_write(generated / "config/docker.yml", yaml_text({
        "schema_version": 1,
        "targets": {"development": {"dockerfile": dockerfile, "context": "docker", "image": "example:test",
                                    "test": ["--help"], "devcontainer": True, "ci": True}},
    }))
    atomic_write(generated / "docker/.dockerignore", ".env\n")
    assert invoke("--project", generated, "docker", "build", "--plan")["image"] == "example:test"
    assert invoke("--project", generated, "docker", "test", "--plan")["plan"]
    prompt = invoke("--project", generated, "docker", "prompt")["prompt"]
    assert "GitHub Actions" in prompt and "Dev Containers" in prompt


@pytest.mark.docker
@pytest.mark.skipif(os.environ.get("DEVBLUEPRINT_TEST_DOCKER") != "1", reason="set DEVBLUEPRINT_TEST_DOCKER=1")
def test_real_markdownlint_recipe_and_project_docker_commands(generated, invoke):
    invoke("--project", generated, "module", "enable", "markdownlint", "--mode", "docker")
    runtime = invoke("--project", generated, "setup")["modules"][0]["installation"]
    assert invoke("--project", generated, "module", "doctor", "markdownlint")["ok"]
    atomic_write(generated / "README.md", "# Docker lint check\n")
    assert invoke("--project", generated, "module", "run", "markdownlint")["ok"]
    context = ".blueprint/modules/markdownlint"
    dockerfile = context + "/docker/Dockerfile"
    # The test target uses the pinned reference context to exercise CLI build/test, too.
    atomic_write(generated / "config/docker.yml", yaml_text({
        "schema_version": 1,
        "targets": {"development": {"dockerfile": dockerfile, "context": context,
                                    "image": runtime["target"], "test": ["/opt/markdownlint/smoke.md"]}},
    }))
    assert invoke("--project", generated, "docker", "build")["ok"]
    assert invoke("--project", generated, "docker", "test")["ok"]
    result = docker_process("image", "inspect", "--format", "{{.Config.User}}", runtime["target"])
    assert result.stdout.strip() == "node"
