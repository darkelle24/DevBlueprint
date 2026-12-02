"""Install the locked PyPI wheels in a private environment, also used by Docker."""
import os
from pathlib import Path
import subprocess
import sys
import venv


def install(target, semantic=False):
    if not (3, 11, 5) <= sys.version_info[:3] < (3, 15):
        raise ValueError("Graphify requires Python 3.11.5 through 3.14")
    venv.EnvBuilder(with_pip=True, symlinks=False).create(target)
    python = target / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    wheels = os.environ.get("DEVBLUEPRINT_GRAPHIFY_WHEELS")
    index = ["--no-index", "--find-links", str(Path(wheels).resolve())] if wheels else [
        "--index-url", "https://pypi.org/simple"]
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("PIP_", "PYTHON"))}
    env["PIP_CONFIG_FILE"] = os.devnull
    subprocess.run([str(python), "-I", "-m", "pip", "--disable-pip-version-check", "install",
                    "--only-binary=:all:", "--require-hashes", "--no-input", *index,
                    "-r", str(Path(__file__).with_name("requirements.lock")),
                    *(["-r", str(Path(__file__).with_name("semantic.lock"))] if semantic else [])],
                   env=env, check=True, timeout=600, stdout=subprocess.PIPE)


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve(), "--semantic" in sys.argv[2:])
