"""Print figures, measured data for the browser and reproduction bundle."""

import json
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
from film import (
    AFTER,
    BEFORE,
    DAY,
    DIFF,
    HERE,
    MAP0,
    OUT,
    WORK,
    D,
    box,
    corners,
    count,
    line,
    txt,
)
from ink import arrow
from PIL import Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

TEAL = "#00695d"
INK = "#102236"
MUTE = "#485f71"
PAPER = "#f7f8f6"
RED = "#b84221"
GUIDE = "https://www.alibabacloud.com/help/en/model-studio/qwen-image-edit-guide"
MODEL = "https://www.alibabacloud.com/help/en/model-studio/qwen-image-3-5"
API = "https://help.aliyun.cn/en/model-studio/qwen-image-generation-and-editing-api-reference"


def plate(pg, title):
    pic = Image.new("RGB", (3000, 1750), PAPER)
    txt(
        pic,
        116,
        103,
        "AI DAILY    /    78      +      QWEN-IMAGE-3.5",
        45,
        TEAL,
        "en",
        "l",
        1800,
    )
    txt(pic, 2875, 103, f"2026.12.31     /     0{pg}", 45, MUTE, "mb", "r")
    line(pic, (115, 169), (2880, 169), INK, 4)
    txt(pic, 112, 287, title, 94, INK, "b", "l", 2780)
    line(pic, (115, 1576), (2880, 1576), "#b1c6c8", 3)
    txt(
        pic,
        116,
        1658,
        "자료   Alibaba Cloud Model Studio   ·   Sky Book Fair 편집 예시",
        39,
        MUTE,
        "r",
        "l",
        1966,
    )
    txt(
        pic, 2878, 1658, "야간판 PNG 한 쌍   /   1,536 × 1,920", 39, TEAL, "b", "r", 900
    )
    return pic


def draw():
    p = plate(1, "수정한 결과를 다음 요청에 다시 넣습니다")
    for j, (arr, lab, cap) in enumerate(
        [
            (DAY, "원본", "낮 행사 포스터"),
            (BEFORE, "첫 번째 편집", "야간 행사로 변경"),
            (AFTER, "두 번째 편집", "도장만 청록색으로"),
        ]
    ):
        x = [561, 1500, 2439][j]
        txt(p, x, 451, lab, 56, TEAL)
        p.paste(
            Image.fromarray(arr).resize((688, 860), Image.Resampling.LANCZOS),
            (x - 344, 539),
        )
        if j:
            corners(p, x + 223, 549, 115, 69, "#fde28a", 23, 6)
        txt(p, x, 1485, cap, 54, INK)
        if j:
            arrow(p, (x - 542, 957), (x - 407, 957), TEAL, 10, 38)
    p.save(OUT / "figure-1.png")
    p = plate(2, "같은 픽셀의 빨강·초록·파랑을 각각 비교합니다")
    for j, arr in enumerate([BEFORE, AFTER]):
        x = 128 + 758 * j
        txt(p, x, 477, ["변경 전", "변경 후"][j], 56, TEAL, "b", "l")
        crop = Image.fromarray(arr[54:79, 1308:1333]).resize(
            (675, 675), Image.Resampling.NEAREST
        )
        p.paste(crop, (x, 574))
        box(p, x + 324, 898, 27, 27, None, "#fada52", 5)
    txt(p, 133, 1364, "도장 속 한 점   (1320, 66)", 58, INK, "b", "l", 1390)
    txt(
        p,
        133,
        1464,
        "왼쪽 위를 (0, 0)으로 놓고 두 파일에서 같은 칸을 읽습니다.",
        43,
        MUTE,
        "r",
        "l",
        1422,
    )
    for k, col in enumerate(["색", "이전", "이후", "차이"]):
        txt(p, 1797 + 300 * k, 587, col, 54, MUTE)
    for j, c in enumerate([RED, TEAL, "#225fb8"]):
        y = 774 + 172 * j
        line(p, (1670, y - 95), (2860, y - 95), "#c4d1d8", 3)
        for k, val in enumerate(
            ["RGB"[j], D["values"][0][j], D["values"][1][j], D["absDiff"][j]]
        ):
            txt(p, 1797 + 300 * k, y, val, 75, c if k in (0, 3) else INK, "en")
    txt(p, 2262, 1345, f"가장 큰 차이    {D['maxDiff']}", 77, TEAL)
    txt(p, 2262, 1455, "채널별 밝기 범위    0–255", 42, MUTE)
    p.save(OUT / "figure-2.png")
    p = plate(3, "사각형을 조금 넓히면 바깥의 차이는 사라집니다")
    p.paste(
        Image.fromarray(MAP0).resize((1440, 1040), Image.Resampling.NEAREST), (126, 411)
    )
    corners(p, 286, 571, 1120, 720, "#5acfff", 68, 9)
    corners(p, 206, 491, 1280, 880, "#48ebc1", 68, 9)
    txt(p, 846, 1514, "노란색은 처음 측정선 밖에서 색이 달라진 픽셀", 42, INK)
    for j, (hint, val) in enumerate(
        [
            ("처음 측정선 밖  ·  차이 > 0", count(0, 0)),
            ("같은 영역  ·  차이 > 5", count(0, 5)),
            ("사방 16픽셀 확장 후  ·  차이 > 0", count(16, 0)),
        ]
    ):
        y = 502 + j * 327
        txt(p, 1710, y, hint, 51, INK, "b", "l", 1160)
        txt(p, 1710, y + 131, f"{val:,} 픽셀", 95, TEAL, "b", "l", 1160)
        line(p, (1710, y + 232), (2862, y + 232), "#c4d1d8", 3)
    txt(
        p,
        1708,
        1464,
        "파랑은 처음 측정선, 민트색은 확장한 측정선입니다.",
        42,
        MUTE,
        "r",
        "l",
        1182,
    )
    p.save(OUT / "figure-3.png")


def notes():
    pdfmetrics.registerFont(TTFont("KR", "C:/Windows/Fonts/malgun.ttf"))
    c = Canvas(str(OUT / "notes.pdf"), pagesize=(842, 595))
    c.setTitle("AI Daily 78 · Qwen-Image-3.5 연속 편집")
    c.setAuthor("AI Concepts")
    for i, paragraph in enumerate(
        [
            [
                "연속 편집을 켜고 직전 RGB 결과와 새 요청을 함께 보낸다. 어떤 사진을 기준으로 삼을지 분명하게 하려면 한 장만 보낸다.",
                "입력은 요청당 최대 10장이다. 투명 배경 강제 출력과 연속 편집은 함께 켤 수 없다.",
            ],
            [
                "각 색의 값을 빼고 부호를 없앤 뒤 가장 큰 차이를 택했다. 빨강은 164에서 16으로, 초록은 33에서 141로, 파랑은 26에서 138로 변했다.",
                "도장 내부의 이 점에서 세 차이는 148, 108, 112다. 픽셀마다 큰 차이 하나를 골라 다음 페이지에서 기준값과 비교한다.",
            ],
            [
                "처음 사각형은 (1280, 32)부터 (1503, 175)까지다. 사각형 밖의 2,916,864픽셀 중 1,581개가 달라졌다. 16픽셀 확장 후 분모는 2,904,064다.",
                "공식 예시 파일을 비교했다. 측정선은 직접 정했으며 모델에 전달한 마스크와 무관하다. 다른 이미지에서도 똑같이 보존된다는 뜻은 아니다.",
            ],
        ],
        1,
    ):
        c.drawImage(str(OUT / f"figure-{i}.png"), 25, 124, 792, 462)
        c.setFont("KR", 11)
        c.setFillColorRGB(0.06, 0.14, 0.23)
        for j, s in enumerate(paragraph):
            assert pdfmetrics.stringWidth(s, "KR", 11) < 785
            c.drawString(52, 100 - 21 * j, s)
        c.setFont("KR", 10)
        c.setFillColorRGB(0.01, 0.42, 0.37)
        for j, (s, url) in enumerate(
            [("편집 예시 원문", GUIDE), ("모델 사양", MODEL), ("API 참조", API)]
        ):
            x = 52 + 132 * j
            c.drawString(x, 33, s)
            c.linkURL(url, (x, 28, x + 108, 50))
        c.showPage()
    c.save()


def pack():
    # Keep only numerical residuals in the experiment, fetch original images by digest when rerunning.
    for name, im in [("before", BEFORE), ("after", AFTER)]:
        Image.fromarray(im[:208, 1248:]).save(OUT / (name + ".png"))
    payload = {**D, "diff": DIFF[:208, 1248:].tolist()}
    assert np.count_nonzero(DIFF[:208, 1248:]) == D["changedTotal"]
    (HERE / "probe.json").write_text(
        json.dumps(payload, separators=(",", ":")), encoding="utf8"
    )
    with ZipFile(OUT / "experiment.zip", "w", ZIP_DEFLATED) as z:
        for name in ["experiment.py", "protocol.md", "README.md"]:
            z.write(HERE / name, name)
        for name in ["results.json", "measures.npz"]:
            z.write(WORK / name, name)


if __name__ == "__main__":
    draw()
    notes()
    pack()
