"""Single source of thermal fields for articles, print figures, and repeatable downloads."""

import json
from zipfile import ZIP_DEFLATED, ZipFile

from graphics import (
    BG,
    DATA,
    GOLD,
    HERE,
    INK,
    LUT,
    OUT,
    RAW,
    ST,
    TEAL,
    TOPIC,
    WORK,
    D,
    Image,
    M,
    N,
    board,
    heat,
    line,
    txt,
)
from playwright.sync_api import sync_playwright

notes = json.loads((HERE / "guides.json").read_text("utf8"))[str(N)]
sc = DATA["scores"]


def panels():
    if N == 68:
        truth = RAW["target"][-256]
        return [
            (
                truth,
                [
                    ("기준", truth, "열점 한 곳"),
                    ("잡음 추가", ST[0, 0], "표준편차 3°C"),
                ],
                "합성 센서판  ·  90 × 90 × 3 mm",
                "9 × 9점    /    간격 10 mm    /    첫 시험 지도",
            ),
            (
                None,
                [
                    ("자기 값", ST[0, 0], "약 30%"),
                    ("이웃 평균", RAW["neighbor"][0], "약 70%"),
                    ("1회 갱신", ST[1, 0], "두 값의 가중합"),
                ],
                "첫 시험 지도  ·  연결된 이웃만 평균",
                "학습 2,048장    /    하나의 혼합비를 모든 점에 공유",
            ),
            (
                None,
                [(f"{r}회 갱신", ST[r, 0], f"RMSE  {sc[r]:.2f}°C") for r in (0, 1, 32)],
                "시험 256장  ·  전체 점 RMSE",
                "첫 시험 지도    /    수치는 256장 × 81점    /    낮을수록 좋음",
            ),
        ]
    if N == 69:
        tr = RAW["target"]
        avg = RAW["baseline"]
        return [
            (
                tr[0, 0],
                [
                    ("학습 예시", RAW["train"][0], "열점 한 곳"),
                    ("평균 지도", avg, "2,048장 평균"),
                ],
                "합성 센서판  ·  90 × 90 × 3 mm",
                "9 × 9점    /    간격 10 mm    /    열점의 위치만 변경",
            ),
            (
                None,
                [
                    ("입력", tr[0, 0], "온도 81개"),
                    ("샘플 복원", RAW["decoded"][0], "좌표 1쌍 추출"),
                    ("평균 복원", ST[0, 0], "잠재 평균 사용"),
                ],
                "첫 시험 지도  ·  잠재 좌표 2개",
                "인코더가 구한 평균  ({:.2f}, {:.2f})    /    표준편차  ({:.3f}, {:.3f})".format(
                    *RAW["mu"][0, 0], *RAW["std"][0, 0]
                ),
            ),
            (
                None,
                [
                    ("학습 밖 입력", tr[1, 0], "열점 간격 40 mm"),
                    ("평균 지도", avg, f"RMSE  {DATA['base'][1]:.2f}°C"),
                    ("VAE 복원", ST[1, 0], f"RMSE  {sc[1]:.2f}°C"),
                ],
                "열점 2개  ·  시험 256장",
                "첫 시험 지도    /    수치는 256장 × 81점    /    낮을수록 좋음",
            ),
        ]
    return [
        (
            RAW["bank"][12],
            [
                ("기준 지도", RAW["bank"][2], "25가지 중 하나"),
                ("초기 잡음", ST[0, 0, 0], "생성의 출발점"),
            ],
            "합성 센서판  ·  90 × 90 × 3 mm",
            "9 × 9점    /    간격 10 mm    /    잡음은 온도 눈금으로 환산",
        ),
        (
            None,
            [
                (f"단계 {64 - j}", ST[j, 0, 0], label)
                for j, label in [(0, "초기 잡음"), (40, "40회 갱신"), (64, "64회 갱신")]
            ],
            "정상 번호  ·  첫 생성 궤적",
            "중간 상태도 같은 온도 눈금으로 환산    /    물리 시뮬레이션과 구분",
        ),
        (
            None,
            [
                ("최근접 기준", RAW["bank"][RAW["ids"][0, 0]], "정상 예시 기준"),
                ("정상 번호", ST[-1, 0, 0], f"평균  {sc[0]:.2f}°C"),
                ("반전 번호", ST[-1, 1, 0], f"평균  {sc[1]:.2f}°C"),
            ],
            "동일한 잡음 256쌍  ·  최근접 RMSE",
            "첫 생성 예시    /    각 결과의 최근접 RMSE를 256장에 걸쳐 평균",
        ),
    ]


def figures():
    for number, (shape, items, tag, caption) in enumerate(panels(), 1):
        im = Image.new("RGB", (3000, 1740), BG)
        txt(
            im,
            113,
            116,
            f"AI CONCEPTS    /    {N}    +    " + TOPIC["topic"],
            56,
            TEAL,
            "b",
            "l",
        )
        txt(im, 2880, 116, f"합성 실험    /    0{number}", 51, M, "b", "r")
        line(im, (110, 218), (2890, 218), D, 9)
        txt(im, 110, 356, notes[number - 1][0], 90, INK, "b", "l", 2750)
        if shape is not None:
            board(im, shape, 0.42, 0.71, (565, 965), 7.45)
            txt(im, 565, 1337, "3D 배치도", 60, TEAL)
        for x, (label, arr, detail) in zip([558, 1500, 2442][-len(items) :], items):
            txt(im, x, 557, label, 66, TEAL)
            heat(im, x, 950, arr, 612)
            txt(im, x, 1337, detail, 61, GOLD)
        line(im, (110, 1440), (2890, 1440), D, 9)
        txt(im, 120, 1534, tag, 52, INK, "b", "l", 1730)
        txt(im, 120, 1635, caption, 47, M, "b", "l", 1720)
        im.paste(Image.fromarray(LUT[None]).resize((620, 39)), (2114, 1534))
        txt(im, 2098, 1628, "≤ 20°C", 51, M, "b", "l")
        txt(im, 2744, 1628, "≥ 40°C", 51, GOLD, "b", "r")
        im.save(OUT / f"figure-{number}.png")


def probe():
    def row(a):
        return [float(v) for v in a]

    if N == 68:
        fields = [row(a[0]) for a in ST]
        params = {
            "left": [row(RAW["target"][-256])],
            "right": fields,
            "peaks": DATA["peaks"],
            "ref": DATA["true_peak"],
            "max": 32,
            "initial": 1,
            "title": "갱신 횟수",
            "base": "기준 온도",
            "pred": "갱신 결과",
        }
    if N == 69:
        params = {
            "left": [row(a[0]) for a in RAW["target"]],
            "right": [row(a[0]) for a in ST],
            "mean": row(RAW["baseline"]),
            "baseline": DATA["base"],
            "max": 1,
            "initial": 0,
            "title": "열점 개수",
            "base": "입력",
            "pred": "VAE 복원",
        }
    if N == 70:
        params = {
            "left": [row(a[0, 0]) for a in ST],
            "right": [row(a[1, 0]) for a in ST],
            "max": 64,
            "initial": 64,
            "title": "역방향 갱신 횟수",
            "base": "정상 번호",
            "pred": "반전 번호",
        }
    params.update(n=N, colors=LUT.tolist(), scores=sc)
    path = HERE / f"probe-{N}.json"
    path.write_text(
        json.dumps(params, separators=(",", ":"), ensure_ascii=False) + "\n", "utf8"
    )


def package():
    how = f"""# {N}편 · {TOPIC["topic"]}

Python 3.12, NumPy 2.5.4, PyTorch 2.10.0 CPU 계산으로 만들었다. 같은 환경에서 아래 명령으로 새 폴더에 재실행한다. 원자료를 읽을 때는 np.load("data.npz", allow_pickle=False)를 사용한다.

    python -m pip install numpy==2.5.4 torch==2.10.0
    python experiment.py {N} rerun

시드는 {N}이다. CPU나 라이브러리 버전에 따라 차이가 생길 수 있다. summary.json에는 전체 시험 결과, data.npz에는 xy(mm), centers(mm), 중간 상태와 출력이 들어 있다. 81개 값은 왼쪽 위부터 행 우선이며 정규화한 온도 u를 20 + 20u °C로 바꾼다. 그림만 20~40°C로 색을 제한한다.

68편 states 축은 갱신 횟수·시험 지도·센서이며 target 마지막 256장이 시험 기준이다. 69편 states 축은 열점 조건·시험 지도·센서다. 70편 states 축은 갱신 횟수·번호 조건·생성 번호·센서다. 69·70편의 숫자로 시작하는 키는 학습된 네트워크의 가중치와 편향이다. 이 묶음은 {N}편의 원자료만 담고 있다.

{TOPIC["paper"]}  {TOPIC["url"]}

{TOPIC["ref"]}  {TOPIC["code"]}

"""
    for title, first, second in notes:
        how += f"## {title}\n\n{first}\n\n{second}\n\n"
    with ZipFile(OUT / "experiment.zip", "w", compression=ZIP_DEFLATED) as z:
        z.writestr("README.md", how)
        for src in [
            HERE / "experiment.py",
            HERE / "protocol.md",
            WORK / "summary.json",
            WORK / "data.npz",
        ]:
            z.write(src, src.name)
    doc = """<!doctype html><html lang="ko"><meta charset="utf-8"><title>AI Concepts · 열 센서판</title>
    <style>@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:'Noto Sans KR',sans-serif;word-break:keep-all;color:#152337}
    section{padding:15mm 16mm;width:210mm;height:296mm;position:relative;break-before:page}
    header{color:#145977;font-size:11pt;font-weight:700;margin-bottom:8mm;display:flex;justify-content:space-between}
    img{display:block;width:100%}h1{font-size:17pt;margin:8mm 0 4mm}p{font-size:11.6pt;line-height:1.78;margin:4mm 0}
    footer{position:absolute;bottom:14mm;width:178mm;border-top:1px solid #9EB2BB;padding-top:4mm;font-size:9.7pt;line-height:1.9}
    a{color:#145977}</style>"""
    for i, (title, para, extra) in enumerate(notes, 1):
        doc += f"""<section><header><span>AI CONCEPTS　 /　{N}편　 ·　{TOPIC["topic"]}</span><span>열 센서판 실험　 0{i} / 03</span></header>
        <img src="{OUT.as_uri()}/figure-{i}.png" alt="{title}"><h1>{title}</h1><p>{para}</p><p>{extra}</p>
        <footer>원 논문　<a href="{TOPIC["url"]}">{TOPIC["paper"]}</a><br>
        구현 참고　<a href="{TOPIC["code"]}">{TOPIC["ref"]}</a>　 ·　 수치는 이 자료의 합성 실험 결과</footer></section>"""
    page = WORK / "guide.html"
    page.write_text(doc, encoding="utf8")
    with sync_playwright() as pl:
        browser = pl.chromium.launch(channel="chrome")
        tab = browser.new_page()
        tab.goto(page.as_uri())
        tab.emulate_media(media="print")
        tab.evaluate("document.fonts.ready")
        assert tab.evaluate("[...document.images].every(i=>i.naturalWidth===3000)")
        assert tab.evaluate(
            '[...document.querySelectorAll("footer")].every(f=>f.getBoundingClientRect().top>f.previousElementSibling.getBoundingClientRect().bottom)'
        )
        tab.pdf(
            path=OUT / "guide.pdf", prefer_css_page_size=True, print_background=True
        )
        browser.close()


if __name__ == "__main__":
    figures()
    probe()
    package()
