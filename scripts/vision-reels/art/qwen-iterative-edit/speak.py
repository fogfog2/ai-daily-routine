import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(HERE.parent / "vit"))
from speech import narrate

story = []
for i, block in enumerate((HERE / "story.txt").read_text("utf8").strip().split("\n\n")):
    title, *lines = block.splitlines()
    phrases = [
        [re.sub(r"\[([^/]+)/([^\]]+)\]", rf"\{j}", line) for j in (2, 1)]
        for line in lines
    ]
    assert not any(re.search(r"[\dA-Za-z\[]", a) for a, b in phrases)
    story.append({"scene": i, "title": title, "lines": phrases})
narrate(ROOT / "video-runtime/supertonic-3", ROOT / "video-runtime" / HERE.name, story)
