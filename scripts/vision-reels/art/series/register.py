"""Refresh the 22 full lessons and keep the other published lessons."""

import json

from series import STUDIO, WORK, get, read


def register():
    catalog = STUDIO / "candidates/catalog.json"
    previous = read(catalog)
    if any(item.get("kind") != "lesson" for item in previous):
        raise ValueError("The publication catalog accepts only full lessons.")
    checks = {row["no"]: row for row in read(WORK / "qa.json")}
    lessons = []
    for n in range(34, 56):
        row = get(n)
        spec = row["spec"]
        output = row["out"] / "overview.mp4"
        assert output.stat().st_size == checks[n]["size"]
        seconds = round(checks[n]["duration"])
        lessons.append(
            {
                "document": spec["document"],
                "topic": row["name"],
                "file": row["key"] + "/overview.mp4",
                "title": row["title"],
                "method": row["method"] + " Supertonic 3 한국어 F2로 해설했습니다.",
                "kind": "lesson",
                "episode": n,
                "sourceUrl": spec["sourceUrl"],
                "duration": f"{seconds // 60}분 {seconds % 60:02}초",
                "preview": True,
                "transcript": True,
            }
        )
    paths = {x["file"] for x in lessons}
    remaining = [item for item in previous if item["file"] not in paths]
    assert len(paths) == 22 and all(
        item["sourceUrl"].startswith("https://") for item in lessons
    )
    catalog.write_text(
        json.dumps(lessons + remaining, ensure_ascii=False, indent=2) + "\n",
        "utf8",
        newline="\n",
    )


if __name__ == "__main__":
    register()
