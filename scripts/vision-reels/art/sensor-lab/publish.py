"""Create print plates, lecture notes, numerical browser samples and reproducibility bundles."""

import html
import json
import sys
import zipfile

from bench import readings, shot
from graphs import PALETTE, graph, key, value
from ink import INK, PAPER, TEAL, L, M, box, line, middle, stamp, txt
from lesson import HERE, SITE, WORK, meta, read, story
from mechanism import mechanism
from PIL import Image
from playwright.sync_api import sync_playwright


def guide(n):
    return json.loads((HERE / "guides.json").read_text("utf8"))[str(n)]


def new(n, k, s):
    p = Image.new("RGB", (3000, 1750), PAPER)
    txt(p, 72, 84, f"FIG. 0{k}    /    {meta(n)['en'].upper()}", 43, TEAL, "mb", "l")
    txt(p, 2924, 84, f"AI CONCEPTS    /    {n}", 42, M, "mono", "r")
    line(p, (72, 152), (2926, 152), INK, 5)
    txt(p, 73, 268, s, 80, INK, "b", "l", 2836)
    return p


def heading(p, x, y, tag, s, c=INK):
    stamp(p, x, y - 34, tag, c, 44)
    txt(p, x + 104, y, s, 49, c, "b", "l", 1170)


def save(p, n, j, s):
    line(p, (72, 1601), (2926, 1601), L, 4)
    txt(p, 73, 1668, s, 43, M, "r", "l", 2840)
    p.save(SITE / meta(n)["slug"] / f"figure-{j}.png", dpi=(400, 400))
    p.resize((900, 525), Image.Resampling.LANCZOS).save(
        WORK / str(n) / f"fig{j}.jpg", quality=95
    )


def figures(n):
    m = meta(n)
    g = guide(n)
    (SITE / m["slug"]).mkdir(exist_ok=True, parents=True)
    p = new(n, 1, m["title"])
    heading(p, 71, 432, "A", m["rig"] + "  ·  3D 모식도")
    heading(p, 1672, 432, "B", "합성 입력과 기준 자료")
    p.paste(shot(n, 0.69, 1516, 948, 3), (72, 547))
    graph(p, n, -1, 1823, 664, 1030, 707, 44)
    save(
        p,
        n,
        1,
        g[6]
        + "     /     "
        + key(n, -1)
        + "     /     형상과 변위는 설명을 위해 확대할 수 있음",
    )
    p = new(
        n,
        2,
        "같은 자료에서 비교하는 세 가지 조건"
        if n != 67
        else "구간의 폭과 추가 부하에 따른 변화",
    )
    for j in range(3):
        x = 74 + 970 * j
        heading(p, x, 444, "ABC"[j], m["names"][j], PALETTE[j])
        graph(p, n, j, x + 117, 660, 746, 671, 37)
        if j:
            line(p, (x - 60, 400), (x - 60, 1510), L, 3)
    save(
        p,
        n,
        2,
        key(n, 1)
        + "    /    "
        + {
            63: "오른쪽 색 영역은 2,000 rpm 초과",
            65: "오른쪽 색 영역은 학습 종료 이후",
            59: "그림의 세로축은 ±15 µm로 제한",
            66: "첫 번째 시험 하중",
            61: "첫 번째 시험 기록",
            62: "색의 번호는 군집별로 임의 배정",
            64: "조건마다 상위 20개 선택",
            67: "점 하나가 시험 기록 하나입니다.",
        }.get(n, "가로축과 세로축의 범위를 통일했습니다."),
    )
    p = new(n, 3, story(n)[4]["title"] + "    /    " + m["metric"])
    heading(p, 76, 420, "A", "계산 과정")
    middle(p, mechanism(n, 2, 1.0), 623, 992)
    line(p, (1220, 400), (1220, 1510), L, 4)
    heading(p, 1340, 420, "B", "세 조건의 평가 결과")
    scores = readings(n)["scores"]
    upper = {62: 1, 64: 20, 67: 100}.get(n, max(scores) * 1.08)
    for j, c in enumerate(PALETTE[:3]):
        y = 640 + j * 292
        txt(p, 1341, y, m["names"][j], 54, INK, "b", "l")
        txt(p, 2905, y, value(n, j), 67, c, "b", "r")
        box(p, 1340, y + 81, 1568, 80, L)
        if scores[j] > 0:
            box(p, 1340, y + 81, 1568 * scores[j] / upper, 80, c)
    for j in range(5):
        txt(p, 1340 + 392 * j, 1478, f"{j * upper / 4:.3g}", 37, M, "mono")
    save(p, n, 3, g[5])


def document(n, browser):
    m = meta(n)
    g = guide(n)
    dst = SITE / m["slug"]
    q = (
        (HERE / "layout.html")
        .read_text("utf8")
        .replace("__TITLE__", m["topic"] + " · " + m["title"])
    )
    url = "https://fogfog2.github.io/ai-concepts/docs/" + m["slug"] + ".html"
    titles = [m["title"], story(n)[2]["title"], story(n)[5]["title"]]
    body = [" ".join(line[1] for line in a["lines"]) for a in story(n)]
    subs = [
        ("실험 조건", g[2], g[6] + "을 살펴보자."),
        ("비교할 때의 기준", g[3], g[5]),
        ("결과를 해석할 때", g[4], g[7]),
    ]
    for j, (sub, text, note) in enumerate(subs):
        values = "　 · 　".join(
            f"{label} {value(n, k)}" for k, label in enumerate(m["names"])
        )
        q += f"""<section><header>AI CONCEPTS &nbsp; / &nbsp; {n}<span>{m["en"].upper()}</span></header>
<h1>{titles[j]}</h1><p class="lead">{[g[0], g[1], body[4]][j]}</p>
<img src="{(dst / f"figure-{j + 1}.png").as_uri()}" alt="{titles[j]}">
<h2>{sub}</h2><p>{text}</p>"""
        if j < 2:
            q += f"<h2>{['무엇을 관찰할까', story(n)[3]['title']][j]}</h2><p>{body[1 + 2 * j]}</p>"
        q += f"<aside>{note if j else g[7]}</aside>"
        if j == 2:
            q += f"""<p><b>{values}</b></p><h2>참고 문헌과 자료</h2>
<p class="refs"><a href="{m["paper"]}">{html.escape(m["author"])}</a><br>
<a href="{m["code"]}">{html.escape(m["library"])}</a>　/　<a href="{url}">본편과 웹 실험</a>　/　<a href="{url}#downloads">실험 자료</a></p>"""
        q += f"<footer><span>SENSOR LAB &nbsp; / &nbsp; SYNTHETIC DATA</span><span>0{j + 1} &nbsp; / &nbsp; 03</span></footer></section>"
    page = browser.new_page()
    path = WORK / str(n) / "note.html"
    path.write_text(q + "</html>", "utf8")
    page.goto(path.as_uri())
    page.emulate_media(media="print")
    page.evaluate("document.fonts.ready")
    assert page.evaluate("[...document.images].every(i=>i.naturalWidth===3000)")
    for size in [11.1, 10.8, 10.5, 10.2, 9.9]:
        page.add_style_tag(content=f"body{{font-size:{size}pt}}")
        gaps = page.evaluate(
            "[...document.querySelectorAll('footer')].map(el=>el.getBoundingClientRect().top-el.previousElementSibling.getBoundingClientRect().bottom)"
        )
        if min(gaps) > 16:
            break
    assert min(gaps) > 0, (n, gaps)
    page.pdf(path=dst / "notes.pdf", prefer_css_page_size=True, print_background=True)
    page.close()
    print(n, "PDF", size, min(gaps), flush=True)


def data(n):
    a = readings(n)
    keys = ["x", "ref", "y", "scores", "obs"] + {
        59: ["sd"],
        62: ["labels"],
        63: ["extrapolation"],
        64: ["labels"],
        67: ["targets", "radii", "covered"],
    }.get(n, [])
    small = {
        key: a[key].round(7).tolist() if a[key].dtype != bool else a[key].tolist()
        for key in keys
    }
    (SITE / meta(n)["slug"] / "samples.json").write_text(
        json.dumps(small, separators=(",", ":")) + "\n", "utf8", newline="\n"
    )


def bundle(n):
    m = meta(n)
    g = guide(n)
    dest = SITE / m["slug"]
    info = read(n, "summary.json")
    val = readings(n)
    fields = "\n".join("- " + key + "  " + str(list(v.shape)) for key, v in val.items())
    more = {
        58: "slow, fast의 열은 수정 위치, 속도, 예상 위치, 위치 이득, 속도 이득 순이다.",
        59: "sd는 잠재 함수의 표준편차다. kernels는 센서 잡음 분산을 포함한 관측 공분산이다.",
        60: "steps는 학습 0, 10, 50, 200, 600, 1200회의 예측이다. loss는 10회마다 저장한 훈련 손실이다.",
        61: "clean, noisy의 앞 160개는 학습용이다. axes와 energy는 축과 분산 비율이다. all_preds는 시험 전체의 복원이다.",
        62: "x와 ref는 회전수와 전류, labels는 합성한 운전 조건, y는 각 방식의 군집 번호다. centres에 해당하는 centers0~2는 원 단위의 좌표다.",
        63: "trees는 개별 나무 예측, mask는 학습 범위 안 여부, extrapolation은 범위 밖 오차다.",
        64: "x와 ref는 시험용 회전수와 전류, labels는 바꾼 기록 여부, y는 이상 점수순 순위다. anomaly는 부호를 뒤집은 score_samples다.",
        65: "states는 기준 크기로 나눈 위치와 속도다. history는 목적함수 평가별 손실과 두 가중치다. mask가 채점 시점이다.",
        66: "loads와 disp는 하중과 처짐이다. 앞 400쌍이 학습용이다. all_preds는 전체 시험 하중 예측이다. branch와 trunk의 행렬곱으로 복원할 수 있다.",
        67: "targets는 조건별 시험 정답, y는 예측선, errors는 보정용 절대 오차, radii는 반폭, covered는 포함 여부다.",
    }
    md = f"""# {n}편 · {m["topic"]}

{g[0]}

## 실행 방법

Python 3.12에서 아래 명령으로 실행한다. 실행 환경은 NumPy {info["numpy"]}, PyTorch {info["torch"]}, scikit-learn {info["scikit-learn"]}이다. CPU를 사용한다. 정밀 재검산에는 함께 제공한 data.npz를 사용한다.

    python -m pip install numpy scipy torch scikit-learn threadpoolctl
    python experiment.py {n} rerun

공통 실험 코드 중 {info["experiment"]} 함수가 이 편의 실험이다. 난수 초기값은 {n}이다. GPU나 외부 데이터는 필요하지 않다. 단일 합성 실험이므로 특정 장치의 측정 성능을 의미하지 않는다.

## 실험과 평가

{g[2]}

{g[3]}

{g[5]}

{g[4]}

## 자료 사전

curves.csv의 첫 두 열은 {m["xlabel"]}와 {m["ylabel"]} 기준 자료다. 나머지 열은 {" → ".join(m["names"])} 순이다. data.npz에는 반올림 전 값이 있다. x는 가로축, ref는 기준 자료, y는 조건별 결과, scores는 {m["metric"]}, obs는 별도로 표시할 관측점이다. 점 자료가 별도 배열에 있는 편은 obs가 비어 있다.

{more[n]}

{fields}

## 출처

- [{m["author"]}]({m["paper"]})
- [{m["library"]}]({m["code"]})
"""
    with zipfile.ZipFile(
        dest / "experiment.zip", "w", compression=zipfile.ZIP_DEFLATED
    ) as z:
        z.writestr("README.md", md)
        z.write(HERE / "experiment.py", "experiment.py")
        for name in ("data.npz", "summary.json", "curves.csv"):
            z.write(WORK / str(n) / name, name)


if __name__ == "__main__":
    with sync_playwright() as engine:
        browser = engine.chromium.launch(channel="chrome")
        for number in list(map(int, sys.argv[1:])) or range(58, 68):
            figures(number)
            document(number, browser)
            data(number)
            bundle(number)
        browser.close()
