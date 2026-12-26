"""Synthesize one sentence at a time, using the shared F2 profile and sample clock."""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[4] / "video-runtime/flashattention"
OUT = HERE.parents[4] / "ai-concepts/media/vision/flashattention-online"
sys.path.insert(1, str(HERE.parent / "vit"))
from speech import narrate


def script():
    for scene, block in enumerate(
        (HERE / "story.txt").read_text("utf8").strip().split("\n\n")
    ):
        title, *sentences = block.splitlines()
        lines = []
        for text in sentences:
            spoken, caption = [
                re.sub(r"\[([^/]+?)/([^\]]+?)\]", rf"\{k}", text) for k in (2, 1)
            ]
            assert not re.search(r"[\[\]0-9A-Za-z]", spoken), text
            lines.append([spoken, caption])
        yield {"scene": scene, "title": title, "lines": lines}


if __name__ == "__main__":
    narrate(WORK.parent / "supertonic-3", WORK, list(script()))
