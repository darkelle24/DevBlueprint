"""Check that the reference developer image can index code without a network."""
import os
from pathlib import Path
import subprocess
import uuid

import pytest


@pytest.mark.docker
@pytest.mark.skipif(os.environ.get("DEVBLUEPRINT_TEST_DOCKER") != "1", reason="requires a Linux Docker engine")
def test_graphify_recipe(tmp_path):
    module = Path(__file__).resolve().parents[2] / "template/.blueprint/modules/graphify"
    fixture = tmp_path / "input"
    fixture.mkdir(mode=0o755)
    (fixture / "example.py").write_text("class GraphFixture:\n    pass\n", encoding="utf-8")
    tag = "devblueprint/graphify-test:" + uuid.uuid4().hex
    subprocess.run(["docker", "build", "-t", tag, "-f", str(module / "docker/Dockerfile"), str(module)],
                   timeout=660, check=True)
    try:
        job = subprocess.run(["docker", "run", "--rm", "--network", "none", "--read-only",
                              "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                              "--tmpfs", "/tmp", "-e", "HOME=/tmp", "-e", "GRAPHIFY_OUT=/tmp/graphify-out",
                              "-e", "GRAPHIFY_MAX_WORKERS=1", "-v", f"{fixture}:/workspace:ro",
                              tag, "update", "."], capture_output=True, timeout=180, text=True)
        assert job.returncode == 0, job.stdout + job.stderr
    finally:
        subprocess.run(["docker", "image", "rm", tag], timeout=30, check=True)
