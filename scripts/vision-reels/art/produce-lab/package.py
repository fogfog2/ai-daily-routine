"""Shared publication data, figures, printable notes and reproducible archive."""

from zipfile import ZipFile, ZIP_DEFLATED
import json
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from graphics import *
from voice_track import script


def words(n, s):
    return " ".join(line[1] for line in script(n)[s]["lines"])


def figures(n, out):
    m = TOPICS[n]
    idx = m["idx"]
    fail = m["failure"]
    rows = ROWS[n]
    sample = [
        "기준 조각 1개",
        "원본 점 32개",
        "후보 400쌍",
        "후보 400쌍",
        "원본 점 32개",
    ][n - 71]
    example = rows[fail]
    for page in range(1, 4):
        pic = Image.new("RGB", (3000, 1750), "#FAF9F4")

        def label(x, y, st, size=54, color=BG, width=2700):
            left(pic, x, y, st, size, color, width)

        accent = "#006D68"
        label(
            105,
            91,
            f"AI CONCEPTS     /     {n}      +      {m['en'].upper()}",
            43,
            accent,
        )
        right(pic, 2890, 91, f"FIG. 0{page}   /   03", 45, BG)
        line(pic, (105, 167), (2890, 167), BG, 4)
        title = [m["title"], script(n)[2]["title"], script(n)[3]["title"]][page - 1]
        label(105, 271, title, 82)
        if page == 1:
            for x, j, name in [(110, -1, "원본 위치"), (1090, fail, "변환 결과")]:
                label(x, 433, name, 53, accent)
                pic.paste(annotated(n, j, 922, True), (x, 505))
            label(2105, 480, "비교 조건", 46, accent)
            label(2105, 601, condition(n, fail), 79)
            label(2105, 785, "표시한 점의 오차", 46, accent)
            label(2105, 909, f"{example['error'][idx]:.2f} px", 78)
            for i, t in enumerate(
                [
                    "노란 원  /  기준 위치",
                    "파란 십자  /  검출·후보 위치",
                    "좌표는 원본 480 × 480 기준",
                ]
            ):
                label(2105, 1126 + i * 95, t, 46, BG, 782)
        elif page == 2:
            panel = Image.new("RGB", (1080, 1480), BG)
            mechanism(panel, n, 2, 3, 1)
            pic.paste(
                panel.crop((20, 365, 1060, 1450)).resize((1100, 1148)), (105, 380)
            )
            label(1340, 452, "계산 순서", 51, accent)
            for i, (_, sentence) in enumerate(script(n)[2]["lines"]):
                label(1340, 610 + i * 226, f"0{i + 1}", 42, accent)
                label(1340, 698 + i * 226, sentence, 51, BG, 1540)
        else:
            label(105, 450, m["variable"], 49, accent)
            label(740, 450, m["metric"], 49, accent)
            label(2000, 450, "같이 볼 값", 49, accent)
            top = [240, 32, 130, 24, 32][n - 71]
            for j, r in enumerate(rows):
                y = 629 + j * 230
                label(105, y, condition(n, j), 60)
                box(pic, 740, y - 35, 882, 70, "#D9E5E3")
                w = round(882 * metric(n, r) / top)
                if w:
                    box(pic, 740, y - 35, w - 1, 70, accent)
                right(pic, 1905, y, value(n, r), 55, BG)
                label(2000, y, detail(n, j), 49, BG, 884)
            label(
                740,
                1454,
                f"공통 눈금    0 – {top}    /    "
                + [
                    "중심 간 거리",
                    "반경 3 px 이내",
                    "정답에서 3 px 초과",
                    "정답에서 3 px 초과",
                    "유효하고 3 px 이내",
                ][n - 71],
                43,
                accent,
            )
        line(pic, (105, 1577), (2890, 1577), BG, 3)
        label(105, 1657, f"사진 1장  ·  {sample}  ·  직접 계산", 42, accent)
        right(pic, 2890, 1657, SOURCE, 40, BG)
        pic.save(out / f"figure-{page}.png")


def pdf(n, out):
    m = TOPICS[n]
    c = Canvas(str(out / "notes.pdf"), pagesize=(842, 595))
    c.setTitle(m["topic"])
    c.setAuthor("AI Concepts")
    for pg, copy in enumerate(
        [m["method"] + " " + words(n, 1), m["theory"], m["limit"]], 1
    ):
        c.drawImage(str(out / f"figure-{pg}.png"), 25, 120, 792, 462)
        c.setFillColorRGB(0.06, 0.15, 0.19)
        c.setFont("KR", 12)
        lines = []
        for word in copy.split():
            if lines and pdfmetrics.stringWidth(lines[-1] + " " + word, "KR", 12) < 722:
                lines[-1] += " " + word
            else:
                lines.append(word)
        assert len(lines) <= 4
        for i, z in enumerate(lines):
            c.drawString(53, 99 - i * 19, z)
        c.setFont("KR", 10)
        c.setFillColorRGB(0, 0.39, 0.36)
        for j, (label, link) in enumerate(
            [
                ("원 논문", m["paper"]),
                ("OpenCV 구현", m["code"]),
                (
                    "USDA 사진",
                    "https://commons.wikimedia.org/wiki/File:Closeup_of_a_strawberry.jpg",
                ),
            ]
        ):
            x = 53 + j * 120
            c.drawString(x, 20, label)
            c.linkURL(link, (x, 15, x + 110, 34))
        c.showPage()
    c.save()


def package(n, m):
    out = SITE / m["slug"]
    out.mkdir(parents=True, exist_ok=True)
    figures(n, out)
    pdf(n, out)
    cases = []
    for j, row in enumerate(ROWS[n]):
        i = m["idx"]
        name = f"example-{j}.jpg"
        annotated(n, j, 720, True).save(out / name, quality=92, subsampling=0)
        status = (
            ("채택" if row["keptMask"][i] else "제외")
            if n in (73, 74)
            else ("성공" if row["hit"][i] else "실패")
        )
        cases.append(
            dict(
                condition=condition(n, j),
                value=value(n, row),
                detail=detail(n, j),
                file=name,
                point=f"표시한 점의 오차 {row['error'][i]:.2f} px  ·  {status}",
            )
        )
    (HERE / f"probe-{n}.json").write_text(
        json.dumps(cases, ensure_ascii=False, indent=2) + "\n", "utf8"
    )
    with ZipFile(out / "experiment.zip", "w", ZIP_DEFLATED) as z:
        for f in ("strawberry.jpg", "experiment.py", "protocol.md", "topics.json"):
            z.write(HERE / f, f)
        for f in ("arrays.npz", "results.json"):
            z.write(WORK / f, f)
        z.writestr(
            "README.md",
            f"# {n}편 · {m['topic']}\n\n" + (HERE / "protocol.md").read_text("utf8"),
        )
    print(n, out.name, flush=True)


if __name__ == "__main__":
    pdfmetrics.registerFont(TTFont("KR", "C:/Windows/Fonts/malgun.ttf"))
    for n, m in TOPICS.items():
        package(n, m)
