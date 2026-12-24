"""Print and reproduction package generated from the exact film data."""

from zipfile import ZIP_DEFLATED, ZipFile

from experiment import generate
from graphics import BG, DATA, HERE, HOT, INK, OUT, TEAL, WORK, Image, L, M, line, txt
from playwright.sync_api import sync_playwright
from scenes import plate

NOTES = [
    (
        "가상 검사대와 정답 규칙",
        "위치와 조명을 따로 기록한다",
        "60 × 40 × 6 mm 금속판의 관통 구멍 지름은 10 mm다. 위치 센서가 중심 편차를 정확하게 알려 준다고 가정한다. 실제 카메라에서 추출한 측정값은 사용하지 않았다.",
        "중심 편차가 1 mm 이상이면 불량이다. 밝은 조명 아래서 편차가 0.8 mm인 정상 판이 거부됐다. 판을 그대로 둔 채 조명만 바꿔도 판정이 바뀌는지 확인한다.",
    ),
    (
        "가중치를 직접 편집하는 두 단계",
        "실패를 확인하고 한 번에 한 값만 바꾼다",
        "밝기 지수는 어두울 때 −1, 보통일 때 0, 밝을 때 +1이다. 점수가 판정 기준 이상이면 거부한다. 밝은 조건의 정상 판은 원본 점수가 1.2다. 기준을 올려도, 밝기 계수를 없애도 이 사례는 해결된다.",
        "WSP에서 언어 모델은 목표와 대상 가중치를 읽고 수정할 값을 제안한다. 여기서는 직접 정한 수치로 원리를 보였다. 언어 모델이 스스로 수정안을 찾아낸 실험은 아니다.",
    ),
    (
        "조명 세 가지에서 생긴 오판",
        "실패 한 건을 고친 뒤 다른 입력을 살핀다",
        "여섯 형상을 조명 세 가지에서 반복했다. 각 방식에서 정상 9건과 불량 9건을 판정했다. 밝은 6건은 설계에, 나머지 12건은 보존 확인에 썼다. 18개 조건은 독립 표본이 아니다.",
        "밝기 항을 뺀 후처리도 B와 같은 결과를 낸다. 센서가 0.2 mm만큼 작게 읽으면 편차 1 mm인 판을 세 번 놓친다. 프롬프트에 비교할 보정 방법과 새 조건의 허용 오류를 명시한다.",
    ),
]


def figures():
    for i, (title, *_) in enumerate(NOTES, 1):
        im = Image.new("RGB", (3000, 1670), BG)
        txt(
            im,
            125,
            123,
            "WEIGHT SPACE PROGRAMMING    /    0" + str(i),
            48,
            TEAL,
            "mb",
            "l",
        )
        txt(im, 120, 304, title, 105, INK, "b", "l")
        line(im, (120, 442), (2880, 442), L, 4)
        if i == 1:
            model = Image.new("RGB", (1510, 1120), BG)
            plate(model, 755, 500, 19.8, 0.42, 0.9, 0.8)
            im.paste(model, (0, 495))
            rows = [
                "가상 판   60 × 40 × 6 mm",
                "구멍 지름   10 mm",
                "중심 편차   0.8 mm",
                "불량 조건   편차 ≥ 1 mm",
                "기대 판정   정상",
            ]
            for j, v in enumerate(rows):
                txt(im, 1650, 660 + 190 * j, v, 67, TEAL if j == 4 else INK, "b", "l")
        elif i == 2:
            txt(
                im,
                1500,
                630,
                "점수 = 편차의 수치 (mm) + 밝기 계수 × 밝기 지수",
                77,
                TEAL,
            )
            cols = [["밝음  /  편차 0.8 mm", "밝기 계수", "판정 기준", "점수", "판정"]]
            for key, label in zip(
                ["base", "threshold", "patch"],
                ["원본", "A   기준 변경", "B   가중치 편집"],
            ):
                v = DATA[key]
                r = v["rows"][2]
                cols.append(
                    [
                        label,
                        v["weight"],
                        v["threshold"],
                        r["score"],
                        "거부" if r["reject"] else "통과",
                    ]
                )
            for j, row in enumerate(cols):
                for x, v in zip([600, 1340, 1820, 2280, 2690], row):
                    txt(
                        im,
                        x,
                        864 + 194 * j,
                        v,
                        62,
                        M if not j else HOT if v == "거부" else INK,
                    )
        else:
            cols = [["조건별 건수", "정상 거부 / 9", "불량 누락 / 9", "전체 오판 / 18"]]
            for key, label in zip(
                DATA,
                ["원본", "A   기준 1.4", "B   밝기 계수 0", "B + 센서 오차 −0.2 mm"],
            ):
                v = DATA[key]
                cols.append([label, v["fp"], v["fn"], v["fp"] + v["fn"]])
            for j, row in enumerate(cols):
                for x, v in zip([615, 1440, 1990, 2580], row):
                    txt(
                        im,
                        x,
                        590 + 222 * j,
                        v,
                        64,
                        M if not j else TEAL if j == 3 else HOT if j == 4 else INK,
                    )
        im.save(OUT / f"figure-{i}.png")


def package():
    assert generate() == DATA
    with ZipFile(OUT / "experiment.zip", "w", compression=ZIP_DEFLATED) as z:
        z.write(HERE / "experiment.py", "experiment.py")
        z.write(HERE / "experiment.md", "README.md")
        z.write(WORK / "values.json", "values.json")
    doc = """<!doctype html><html lang="ko"><meta charset="utf-8"><title>WSP · 가중치 편집 실험</title>
    <style>@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:'Noto Sans KR',sans-serif;word-break:keep-all;color:#162634}
    section{padding:17mm;width:210mm;height:296mm;position:relative;break-before:page}
    header{color:#106C64;font-size:11pt;font-weight:700;margin-bottom:9mm}
    img{width:100%}h1{font-size:18pt;margin:9mm 0 5mm}p{font-size:12pt;line-height:1.83}
    footer{position:absolute;bottom:15mm;width:176mm;border-top:1px solid #acc1c1;padding-top:5mm;font-size:10pt}a{color:#106c64}</style>"""
    for i, (_, title, first, second) in enumerate(NOTES, 1):
        doc += f"""<section><header>AI CONCEPTS　 /　가중치 직접 편집　　　　　합성 실험 　 0{i} / 03</header>
        <img src="{OUT.as_uri()}/figure-{i}.png"><h1>{title}</h1><p>{first}</p><p>{second}</p>
        <footer>원 보고　<a href="https://rikiyat.github.io/blog/weight-space-programming/">Takehi et al. · Sparks of Weight-Space Programming (2026)</a><br>
        대조군 설계 참고　<a href="https://arxiv.org/abs/2612.35333">Metzl et al. · arXiv 2612.35333</a></footer></section>"""
    page = WORK / "note.html"
    page.write_text(doc, encoding="utf8")
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        tab = b.new_page()
        tab.goto(page.as_uri())
        tab.emulate_media(media="print")
        tab.evaluate("document.fonts.ready")
        assert tab.evaluate("[...document.images].every(i=>i.naturalWidth===3000)")
        assert tab.evaluate(
            "[...document.querySelectorAll('footer')].every(f=>f.getBoundingClientRect().top>f.previousElementSibling.getBoundingClientRect().bottom)"
        )
        tab.pdf(
            path=OUT / "wsp-lab.pdf", prefer_css_page_size=True, print_background=True
        )
        b.close()


if __name__ == "__main__":
    figures()
    package()
