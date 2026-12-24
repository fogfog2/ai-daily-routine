"""Render the project's established Korean voice and generate the cue sheet."""

import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[4] / "video-runtime/iqa"
sys.path.insert(0, str(HERE.parent / "vit"))
from speech import narrate


def script():
    for i, block in enumerate(
        (HERE / "story.txt").read_text("utf8").strip().split("\n\n")
    ):
        title, *cues = block.splitlines()
        yield dict(
            scene=i,
            title=title,
            lines=[
                [re.sub(r"\[([^/]+?)/([^\]]+?)\]", rf"\{k}", cue) for k in (2, 1)]
                for cue in cues
            ],
        )


if __name__ == "__main__":
    narrate(WORK.parent / "supertonic-3", WORK, list(script()))
