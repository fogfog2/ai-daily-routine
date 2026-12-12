"""End-to-end portrait lesson build, also called from research-papers/render.py."""

from pathlib import Path
import os
import subprocess
import sys


def build(model, work, output):
    base = Path(__file__).resolve().parent
    work.mkdir(exist_ok=True, parents=True)
    env = dict(
        os.environ, UNWSP_WORK=str(work), UNWSP_OUT=str(output), UNWSP_MODEL=str(model)
    )
    for step in [
        "experiment.py",
        "voice_track.py",
        "film.py proof",
        "film.py render",
        "package.py",
        "verify.py",
    ]:
        command, *options = step.split()
        subprocess.run(
            [sys.executable, base / command, *options], cwd=work, env=env, check=True
        )


if __name__ == "__main__":
    build(*(Path(arg).resolve() for arg in sys.argv[1:]))
