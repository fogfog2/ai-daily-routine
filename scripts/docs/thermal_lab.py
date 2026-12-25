"""Append a controlled interactive experiment to an existing AI Concepts article."""

import json
from html import escape
from pathlib import Path

ART = Path(__file__).resolve().parents[1] / "vision-reels" / "art" / "thermal-lab"


def read(filename):
    return json.loads((ART / filename).read_text("utf8"))


def thermal_section(episode):
    n = str(episode)
    info = read("topics.json")[n]
    guides = read("guides.json")[n]
    probe = read("probe-" + n + ".json")
    folder = "../media/vision/" + info["folder"]
    how = {
        68: "횟수를 올리며 오른쪽 열점의 밝기와 전체 오차를 비교해 보자. 0회는 잡음이 섞인 입력이다.",
        69: "열점을 하나에서 둘로 바꿔 보자. 오른쪽의 복원에는 같은 인코더와 디코더를 썼다.",
        70: "0회부터 64회까지 움직여 보자. 오른쪽 신경망에만 단계 번호를 거꾸로 알려 주었다.",
    }[episode]
    links = [
        ("overview.mp4", "본편 MP4"),
        ("ko.vtt", "한국어 자막"),
        ("script.txt", "시간표와 대본"),
        ("guide.pdf", "인쇄용 PDF"),
        ("experiment.zip", "코드와 원자료 ZIP"),
    ]
    links += [(f"figure-{i}.png", f"도판 {i}") for i in (1, 2, 3)]
    downloads = "".join(
        f'<a download href="{folder}/{path}">{label}</a>' for path, label in links
    )
    summary = "".join(
        f"<details><summary>{title}</summary><p>{a}</p><p>{b}</p></details>"
        for title, a, b in guides
    )
    src = (ART / "probe.html").read_text("utf8")
    tokens = {
        "NUMBER": n,
        "QUESTION": escape(info["title"]),
        "HOW": how,
        "DOWNLOADS": downloads,
        "SUMMARY": summary,
        "PAPER": escape(info["paper"]),
        "URL": info["url"],
        "CODE": info["code"],
        "REF": escape(info["ref"]),
        "DATA": json.dumps(probe, ensure_ascii=False, separators=(",", ":")),
        "MAX": str(probe["max"]),
        "TITLE": probe["title"],
        "START": str(probe["initial"]),
        "LEFT": probe["base"],
        "RIGHT": probe["pred"],
    }
    for key, value in tokens.items():
        src = src.replace("@@" + key + "@@", value)
    assert "@@" not in src
    return src
