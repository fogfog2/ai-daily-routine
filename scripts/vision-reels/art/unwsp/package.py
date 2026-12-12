"""Publish the same computed values to figures, the note and the data bundle."""

from graphics import (
    BG,
    D,
    DATA,
    HERE,
    HOT,
    INK,
    Image,
    L,
    M,
    OUT,
    PAPER,
    TEAL,
    V,
    WARM,
    WORK,
    box,
    line,
    txt,
)
from scenes import model, vector
from zipfile import ZipFile, ZIP_DEFLATED
from playwright.sync_api import sync_playwright
from experiment import generate


def plate(n, title, note):
    im = Image.new("RGB", (3000, 1670), BG)
    txt(im, 117, 99, "AI CONCEPTS    /    UnWSP", 53, TEAL, "mb", "l")
    txt(im, 2883, 99, f"0{n}   /   03", 50, M, "mb", "r")
    line(im, (117, 168), (2883, 168), INK, 5)
    txt(im, 117, 289, title, 92, INK, "b", "l", 2766)
    box(im, 0, 1460, 3000, 210, D)
    txt(im, 117, 1565, note, 52, PAPER, "r", "l", 2766)
    return im


def publish(im, n):
    im.save(OUT / f"figure-{n}.png", optimize=True)
    im.resize((915, 510), Image.Resampling.LANCZOS).save(
        WORK / f"figure-{n}.jpg", quality=96
    )


def diagrams():
    im = plate(
        1,
        "자전거를 지우고 오토바이는 남길 수 있을까?",
        "사고 실험   /   설계 형상 2종 · 길이 단위 mm · 확산 모델이 생성한 그림이 아니다.",
    )
    for i, (kind, txt1, txt2, dim, col) in enumerate(
        [
            (
                "bike",
                "억제할 대상   /   자전거",
                "이름을 빼고 페달과 체인만 묘사한다.",
                1050,
                HOT,
            ),
            (
                "moto",
                "보존할 대상   /   오토바이",
                "두 바퀴를 공유하는 이웃 개념도 확인한다.",
                1190,
                TEAL,
            ),
        ]
    ):
        x = 783 + i * 1434
        txt(im, x, 449, txt1, 62, col)
        model(im, x, 884, 1150, kind, az=17)
        txt(im, x, 1290, f"앞뒤 바퀴 축간 거리   {dim:,} mm", 46, M)
        txt(im, x, 1382, txt2, 54, INK)
    publish(im, 1)
    im = plate(
        2,
        "이름을 바꿨을 때도 같은 가중치를 거칠까?",
        "논문 그림 6에서 발췌한 두 탐색 후보의 원리도   /   색 블록은 예시이며, 실제 임베딩 측정값이 아니다.",
    )
    for j, (name, col, text, ex) in enumerate(
        [
            (
                "A    /    특정 단어의 임베딩",
                HOT,
                "선택한 두 행을 0으로 만든다.",
                "다른 토큰은 이 행을 읽지 않는다.",
            ),
            (
                "B    /    문맥의 밸류 투영",
                TEAL,
                "보존할 방향과 겹치는 성분을 분리한다.",
                "남은 방향만 부분적으로 약화한다.",
            ),
        ]
    ):
        x = 783 + j * 1434
        txt(im, x, 471, name, 68, col)
        txt(im, x, 1236, text, 57, INK)
        txt(im, x, 1353, ex, 54, M)
    for i, word in enumerate(["bicycle", "bike", "pedal", "chain"]):
        y = 645 + 136 * i
        txt(im, 149, y, word, 64, HOT if i < 2 else M, "mb", "l")
        for j in range(8):
            x = 535 + j * 106
            box(im, x, y - 47, 94, 94, WARM if i < 2 else (TEAL if (j + i) % 3 else L))
            if i < 2:
                txt(im, x + 47, y, "0", 56, HOT, "mb")
    for j in (0, 1):
        x = 1640 + 721 * j
        vector(im, x, 1055, x, 580, M, 6, 26)
        vector(im, x, 1055, x + 458, 1055, TEAL, 13, 44)
        vector(im, x, 1055, x + 419, 1055 - (113 if j else 419), HOT, 13, 44)
        txt(im, x + 212, 1124, "편집 후" if j else "편집 전", 49, M)
    txt(im, 2624, 702, "공유 성분 유지", 47, TEAL)
    txt(im, 2624, 801, "목표 성분 감소", 47, HOT)
    publish(im, 2)
    im = plate(
        3,
        "같은 강도로 줄여도 보존되는 방향은 다르다",
        "직접 계산   /   합성 조건 4개 · α = 0.75 · 단위 없는 좌표 (가로, 세로) · 음수는 축의 반대 방향을 뜻한다.",
    )
    for j, label in enumerate(
        ["입력 조건", "편집 전", "대각선 전체 약화", "세로축만 약화"]
    ):
        txt(im, [423, 1080, 1760, 2550][j], 504, label, 62, INK)
    for i, (key, label) in enumerate(
        zip(
            DATA["inputs"],
            ["자전거", "이름 없는 묘사", "오토바이", "다른 문맥의 오토바이"],
        )
    ):
        y = 694 + i * 195
        line(im, (100, y - 95), (2900, y - 95), L, 4)
        txt(im, 422, y, label, 56, INK)
        for j, mode in enumerate(["baseline", "diagonal", "protected"]):
            x = [1080, 1760, 2550][j]
            val = V[mode][75][key]["value"]
            txt(
                im,
                x,
                y,
                f"({val[0]:g}, {val[1]:g})",
                65,
                M if not j else HOT if i == 3 or (i == 2 and j == 1) else TEAL,
                "mb",
            )
    publish(im, 3)


def bundle():
    assert generate() == DATA
    with ZipFile(OUT / "experiment.zip", "w", compression=ZIP_DEFLATED) as z:
        for src, dst in [
            (HERE / "experiment.py", "experiment.py"),
            (HERE / "experiment.md", "README.md"),
            (WORK / "values.json", "values.json"),
        ]:
            z.write(src, dst)


def print_note():
    notes = [
        (
            "이름을 쓰지 않는 질문을 남겨 둔다",
            "자전거라는 단어를 피한 채 페달과 체인의 관계만 묘사한다. 이 표현에서 자전거가 다시 나타난다면 처음 막은 이름만으로는 억제 범위를 판단할 수 없다. 반대로 오토바이도 사라지면 보존에 실패한 것이다.",
            "같은 체크포인트와 같은 초기 잡음에서 무수정 모델과 편집 모델을 비교한다. 탐색에 사용한 표현과 최종 시험에 남긴 표현을 구분하고, 장면의 품질은 물체의 유무와 따로 기록한다.",
        ),
        (
            "편집할 위치에 따라 영향 범위가 달라진다",
            "A는 bicycle과 bike에 해당하는 토큰 임베딩을 바꾼다. 문맥과 위치가 추가되므로 해당 토큰의 최종 출력까지 0이라고 가정할 수 없다. B는 다른 표현도 거치는 교차 어텐션에서 밸류를 바꾼다.",
            "편집자가 프로그램을 쓰면 평가자가 생성 결과를 보고 피드백을 준다. 이전 가중치에서 다른 가설로 다시 시작할 수 있다. 그림 6의 두 후보는 별도 탐색에서 나왔고 어느 하나도 최종 해법을 뜻하지 않는다.",
        ),
        (
            "지킨 것은 특정 방향 하나다",
            "대각선과 세로축 모두 자전거의 세로 성분을 1에서 0.25로 줄인다. 세로축만 약화하면 (1, 0)은 유지된다. 하지만 문맥이 달라져 입력이 (1, 0.4)가 되면 그 세로 성분도 0.1로 줄어든다.",
            "여기까지는 단일 행렬의 계산이다. 별도로 저자들이 보고한 EMMA 물체 조화평균은 피드백 없이 27.5점, 적용 후 81.8점이다. 이는 자전거 개별 점수나 위 네 조건에서 계산한 결과가 아니다.",
        ),
    ]
    doc = """<!doctype html><html lang="ko"><meta charset="utf-8"><title>UnWSP · 개념 제거 검증</title><style>
    @page{size:A4;margin:0} *{box-sizing:border-box}body{margin:0;color:#142d3c;font-family:"Noto Sans KR",sans-serif;word-break:keep-all}section{position:relative;width:210mm;height:296mm;padding:16mm;break-after:page}section:last-child{break-after:auto}img{width:100%;height:auto}h1{font-size:18pt;letter-spacing:-.6pt;margin:9mm 0 4mm}p{font-size:11.8pt;line-height:1.85;margin:3mm 0}footer{position:absolute;bottom:15mm;width:178mm;border-top:1px solid #97aeaf;font-size:9pt;padding-top:4mm;color:#356361}a{color:inherit}header{letter-spacing:.08em;font-size:10pt;color:#007d78;margin-bottom:8mm}</style>"""
    for i, (title, one, two) in enumerate(notes, 1):
        doc += f'<section><header>AI CONCEPTS    /    UnWSP　　　　　기술 해설　0{i} / 03</header><img src="{OUT.as_uri()}/figure-{i}.png"><h1>{title}</h1><p>{one}</p><p>{two}</p><footer>Ranjan et al. · UnWSP (2026), §3–5, Fig. 6, Table 1　 <a href="https://arxiv.org/abs/2612.16657">arXiv:2612.16657</a></footer></section>'
    source = WORK / "note.html"
    source.write_text(doc, "utf8")
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        page = b.new_page()
        page.goto(source.as_uri())
        page.emulate_media(media="print")
        page.evaluate("document.fonts.ready")
        assert page.evaluate("[...document.images].every(i=>i.naturalWidth===3000)")
        assert page.evaluate(
            "[...document.querySelectorAll('footer')].every(f=>f.getBoundingClientRect().top>f.previousElementSibling.getBoundingClientRect().bottom)"
        )
        page.pdf(
            path=OUT / "unwsp.pdf", prefer_css_page_size=True, print_background=True
        )
        b.close()


if __name__ == "__main__":
    diagrams()
    bundle()
    print_note()
