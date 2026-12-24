"""Publish figures, print handout, web assets and reproducible experiment inputs."""

from graphics import *
from zipfile import ZipFile, ZIP_DEFLATED
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

titles = [
    "PSNR이 놓친 차이",
    "잡음은 어디에 큰 영향을 줄까?",
    "한 칸만 바뀌어도 달라지는 점수",
]


def head(i, sub):
    im = Image.new("RGB", (3000, 1890), PAPER)
    txt(im, 110, 103, "AI CONCEPTS    /    IMAGE QUALITY", 50, TEAL, "e")
    txt(im, 2890, 103, f"0{i}   /   03", 51, GRAY, "m", "r")
    box(im, 110, 177, 2780, 4, DARK)
    txt(im, 105, 315, titles[i - 1], 100, DARK, "h")
    txt(im, 110, 477, sub, 54, GRAY, "r")
    return im


def save(im, i, sub):
    box(im, 0, 1660, 3000, 230, DARK)
    txt(im, 110, 1773, sub, 53, INK, "b", "l", 2780)
    im.save(OUT / f"figure-{i}.png")
    im.resize((1000, 630)).save(WORK / f"fig{i}.png")


def figures():
    im = head(
        1,
        "가상 카메라의 흑백 기준 영상 1장   /   480 × 320 px   /   8비트   /   직접 계산",
    )
    for i, key in enumerate(["reference", *KEY]):
        x = 110 + i * 943
        c = [DARK, TEAL, RUST][i]
        txt(im, x, 632, ["기준 영상", "A   밝기 이동", "B   무작위 잡음"][i], 62, c)
        im.paste(picture(key, 891, 594), (x, 717))
        txt(
            im,
            x,
            1411,
            ["원본과 비교", "모든 픽셀에 +10", "픽셀마다 +10 또는 −10"][i],
            49,
            GRAY,
        )
        txt(
            im,
            x,
            1544,
            "MSE  0"
            if i == 0
            else f"MSE  {R[key]['mse']:.0f}    /    {R[key]['psnr']:.2f} dB",
            54,
            c,
            "m",
        )
    save(
        im,
        1,
        "PSNR = 10 × log (255² / MSE)   ·   상용로그   /   두 경우 모두 절대 오차가 10이라 제곱하면 100이다.",
    )
    im = head(
        2,
        "같은 기준 영상 1장   /   11 × 11 가우스 창   /   표준편차 1.5 px   /   유효한 창 145,700개",
    )
    for j, key in enumerate(KEY):
        x = 110 + j * 1410
        c = [TEAL, RUST][j]
        txt(im, x, 636, ["A   밝기 이동", "B   무작위 잡음"][j], 62, c)
        txt(im, x + 1130, 636, f"평균  {R[key]['ssim']:.3f}", 63, DARK, "b", "r")
        im.paste(picture("ssim" + key, 1128, 744), (x, 728))
        if j:
            for mode, (xx, yy) in enumerate([(99, 20), (219, 161)]):
                px = x + (xx - 5) * 2.4
                py = 728 + (yy - 5) * 2.4
                dot(im, px, py, 21, DARK)
                dot(im, px, py, 13, INK)
                ln(im, [(px, py), (x + 1190, py)], INK, 4)
                txt(im, 2888, py - 18, ["배경", "눈금"][mode], 47, DARK, "b", "r")
                txt(im, 2888, py + 47, f"{local(key, xx, yy):.3f}", 52, DARK, "m", "r")
    txt(im, 110, 1565, "국소 SSIM", 52, DARK)
    ramp(im, 550, 1545, 1860, 43)
    txt(im, 488, 1565, "0", 52, RUST, "m", "r")
    txt(im, 2467, 1565, "1", 52, TEAL, "m")
    txt(im, 2889, 1565, "높을수록 유사", 45, GRAY, "b", "r")
    save(
        im,
        2,
        "두 지도 모두 0~1 범위로 표시했다. 잡음의 영향은 렌즈 눈금보다 매끈한 배경에서 더 크게 나타났다.",
    )
    im = head(
        3,
        "원본 1장과 비교한 세 조건   /   화살표는 원본에 더 가까워지는 방향   /   LPIPS v0.1 · SqueezeNet",
    )
    im.paste(picture("error", 1125, 750), (110, 622))
    txt(im, 110, 1498, "C   한 칸 이동 후 밝기 차이의 절댓값 × 5", 49, GRAY)
    for i, (key, desc) in enumerate(
        zip(["", *KEY, "shift"], ["조건", "A  밝기 이동", "B  잡음", "C  1 px 이동"])
    ):
        y = 717 + 193 * i
        c = [GRAY, TEAL, RUST, DARK][i]
        box(im, 1320, y - 94, 1566, 4 if i == 0 else 2, DARK)
        txt(im, 1320, y, desc, 53, c)
        for j, m in enumerate(["psnr", "ssim", "lpips"]):
            val = (
                (f"{R[key][m]:.2f}" if j == 0 else f"{R[key][m]:.3f}")
                if key
                else ["PSNR ↑", "SSIM ↑", "LPIPS ↓"][j]
            )
            txt(im, 2130 + j * 374, y, val, 54, DARK, "m" if key else "b", "r")
    txt(
        im,
        1320,
        1498,
        "PSNR 단위는 dB이며 나머지 두 지표는 무차원이다.",
        47,
        GRAY,
        "r",
        "l",
        1550,
    )
    save(
        im,
        3,
        "C에서 위치를 되돌린 뒤 양쪽에 공통으로 남은 479 × 320 px만 비교하면 MSE는 0이다.",
    )


explain = [
    [
        (
            "재현 조건",
            "시드 20261224로 각 픽셀의 부호를 한 번 뽑았다. 기준 영상의 밝기 범위를 제한해 계산 도중 0이나 255에서 잘리지 않도록 했다.",
        ),
        (
            "왜 동점일까?",
            "같은 위치의 밝기를 뺀 뒤 제곱한다. 차이가 +10이든 −10이든 각 픽셀의 제곱오차는 100이다. 평균인 MSE도 같고 최대 신호값도 255로 같으므로 PSNR이 일치한다.",
        ),
        (
            "읽는 방법",
            "배경을 확대해 보면 B에 작은 알갱이가 보인다. 같은 PSNR만으로 잡음과 밝기 이동을 구별할 수 없다. 여기서의 잡음은 두 값만 갖는다.",
        ),
    ],
    [
        (
            "창 안에서 보는 것",
            "각 창에서 평균 밝기, 대비, 구조의 유사도를 비교한다. A는 평균 밝기가 달라져도 이웃 간 밝기 차이는 그대로다. B는 픽셀마다 변화 방향이 달라진다.",
        ),
        (
            "두 위치 비교",
            "왼쪽 위가 (0, 0)일 때 B의 배경 (99, 20)과 눈금 (219, 161)을 표시했다. 가우스 가중치를 적용하고 영상 가장자리 5픽셀은 평균에서 제외했다.",
        ),
        (
            "변화량 확인",
            "오차 크기를 5와 20으로 바꿔도 이 원본에서는 A의 평균 SSIM이 높았다. 같은 그림의 여러 창과 여러 조건을 독립적인 사진 표본으로 셀 수 없다.",
        ),
    ],
    [
        (
            "정렬 확인",
            "C는 첫 열을 복제하고 나머지 열을 오른쪽으로 한 칸 옮긴 결과다. 같은 좌표를 그대로 빼면 윤곽이 남는다. 정렬 후에는 양쪽에서 관측된 열만 비교한다.",
        ),
        (
            "LPIPS 읽기",
            "회색조를 RGB 세 채널에 복제해 같은 신경망에 넣었다. 사람의 유사도 판단으로 학습한 가중치를 이용해 일곱 층의 특징 차이를 합했다. 작은 값이 더 비슷하다.",
        ),
        (
            "어디까지 말할 수 있나?",
            "임의로 설계한 카메라 한 장에 관한 계산이다. 직접 관찰자 조사를 진행하지 않았으며, 다른 장면이나 모델에서는 수치와 순서가 달라질 수 있다.",
        ),
    ],
]


def pdf():
    pdfmetrics.registerFont(TTFont("KR", "C:/Windows/Fonts/malgun.ttf"))
    pdfmetrics.registerFont(TTFont("BoldKR", "C:/Windows/Fonts/malgunbd.ttf"))
    doc = canvas.Canvas(str(OUT / "quality-metrics.pdf"), pagesize=A4)
    doc.setTitle("화질 평가 지표  |  같은 PSNR, 다른 무늬")
    doc.setAuthor("AI Concepts")
    for i, pars in enumerate(explain, 1):
        doc.drawImage(str(OUT / f"figure-{i}.png"), 27, 468, width=541, height=340.83)
        y = 429
        for title, para in pars:
            doc.setFont("BoldKR", 14)
            doc.setFillColor(HexColor(TEAL))
            doc.drawString(34, y, title)
            doc.setFont("KR", 11.5)
            doc.setFillColor(HexColor(DARK))
            y -= 23
            line = ""
            for word in para.split():
                if doc.stringWidth(line + " " + word, "KR", 11.5) > 522:
                    doc.drawString(34, y, line)
                    line = ""
                    y -= 18
                line = (line + " " + word).strip()
            doc.drawString(34, y, line)
            y -= 38
        assert y > 65
        doc.setFont("KR", 10)
        doc.setFillColor(HexColor(GRAY))
        doc.drawString(
            34, 78, "원 논문과 구현    /    아래 항목을 누르면 해당 자료가 열립니다."
        )
        doc.setFillColor(HexColor(TEAL))
        for x, tag, url in [
            (34, "Wang 외 · SSIM", "https://www.cns.nyu.edu/~lcv/ssim/"),
            (
                205,
                "Zhang 외 · LPIPS",
                "https://openaccess.thecvf.com/content_cvpr_2018/html/Zhang_The_Unreasonable_Effectiveness_CVPR_2018_paper.html",
            ),
            (
                385,
                "LPIPS 공식 코드",
                "https://github.com/richzhang/PerceptualSimilarity",
            ),
        ]:
            doc.drawString(x, 51, tag)
            doc.linkURL(url, (x, 43, x + 140, 68), relative=0)
        doc.showPage()
    doc.save()


def package():
    save_web()
    scores = {
        k: {m: row[m] for m in ["mse", "psnr", "ssim", "lpips"]} for k, row in R.items()
    }
    (HERE / "scores.json").write_text(
        json.dumps(scores, indent=2) + "\n", encoding="utf8"
    )
    with ZipFile(OUT / "experiment.zip", "w", ZIP_DEFLATED) as z:
        for filename in ["experiment.py", "experiment.md", "REPRODUCE.md"]:
            z.write(HERE / filename, filename)
        z.write(WORK / "results.json", "results.json")
        for key in R:
            for ext in [".png", ".npz"]:
                z.write(WORK / (key + ext), key + ext)


if __name__ == "__main__":
    figures()
    pdf()
    package()
