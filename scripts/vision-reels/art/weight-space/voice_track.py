import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "vit"))
from speech import narrate

work = HERE.parents[4] / "video-runtime"


def script():
    for i, scene in enumerate(
        (HERE / "story.txt").read_text("utf8").strip().split("\n\n")
    ):
        header, *lines = scene.splitlines()
        title, detail = header.split("|")
        yield {
            "scene": i,
            "title": title,
            "detail": detail,
            "lines": [
                [re.sub(r"\[([^/]+?)/([^\]]+?)\]", rf"\{n}", line) for n in (2, 1)]
                for line in lines
            ],
        }


if __name__ == "__main__":
    narrate(work / "supertonic-3", work / "weight-space", list(script()))
