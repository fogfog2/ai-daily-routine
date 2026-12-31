"""Generate the lab note and the shared widget from the measured values."""

import json
import runpy
from pathlib import Path

import build
from gen_weight_space import DARK, LIGHT

ART = Path(__file__).resolve().parents[1] / "vision-reels/art/wsp-lab"
BODY = """
<section>
<h2><span class="n">01</span>여섯 번째 토마토는 어디에 있을까?</h2>
<p>다섯 알이 든 팩을 검사기에 넣었더니 여섯 알이라고 나온다. 토마토는 그대로 두고 가격표만 파란색으로 바꾸면 다섯 알이 된다. 검사기는 무엇을 셌을까?</p>
<p>이 검사기는 서로 이어진 빨간 픽셀을 한 덩어리로 센다. 꼭지처럼 초록색인 곳은 빠지고, 위쪽의 빨간 가격표는 남는다. 팩 전체에서 이런 덩어리가 6개, 위쪽 띠에는 1개 있다.</p>
<figure><img style="width:100%" src="../media/vision/wsp-lab/figure-1.png?v=20270101-tomato" alt="다섯 알이 든 같은 팩에서 가격표 색만 바꾸면 빨간 영역이 6개에서 5개로 줄어든다."><figcaption>도판 1. 합성 영상과 검사기에 남는 영역. 840 × 720픽셀 중 위에서 190픽셀이 가격표 구역이다.</figcaption></figure>
</section>
<section>
<h2><span class="n">02</span>무조건 하나 빼면 안 될까?</h2>
<p>가격표가 없는 여섯 알 팩도 처음에 세어 보면 6이다. 두 팩에서 똑같이 하나를 빼면 둘 다 5가 된다. 구별할 단서는 이미 입력에 있다. 위쪽 띠에서 센 개수다.</p>
<div class="eq"><span class="cap">전체 개수 R · 위쪽 개수 P</span><div class="line">원본　1 × R + 0 × P = R</div><div class="line">편집　1 × R − 1 × P = R − P</div></div>
<p><a href="weight-space-programming.html">Weight Space Programming(WSP)</a> 원 연구에서는 편집자 역할을 맡은 언어 모델이 대상 신경망의 가중치를 읽고 바꾸는 코드를 작성했다. 이 축소 실험에서는 사람이 마지막 출력층의 가중치 하나를 선택해 0에서 −1로 고쳤다. 빨간 픽셀을 찾는 규칙과 첫 번째 가중치는 고정했다. 재학습은 하지 않았다.</p>
<figure><img style="width:100%" src="../media/vision/wsp-lab/figure-2.png?v=20270101-tomato" alt="항상 하나 빼면 두 팩 모두 5알이 된다. 위쪽 개수만 빼면 각각 5알과 6알이다."><figcaption>도판 2. 고칠 사례와 그대로 맞혀야 하는 사례를 나란히 놓는다.</figcaption></figure>
</section>
<section id="experiment">
<h2><span class="n">03</span>포장을 바꿔 직접 세기</h2>
<p>‘빨간 영역’을 눌러 가격표가 어떻게 보이는지 확인해 보자. 다음으로 ‘두 알 겹침’을 고르면 여섯 알 중 두 알이 붙는다. 어느 쪽이 맞고, 왜 맞았을까?</p>
<div id="probe"></div><script src="../wsp-probe.js?v=20270101-tomato" defer></script>
<p>4·5·6알과 가격표 세 종류를 두 가지로 배치한 18장에서 원래 검사기는 12장, 항상 1을 뺀 검사기는 6장, 가중치를 고친 검사기는 18장을 맞혔다. 이 선형 계산에서는 최종 출력에서 위쪽 개수만 빼는 후처리도 24장 모두에서 직접 편집과 같은 답을 냈다. 이 결과만으로 가중치 편집이 더 낫다고 할 수 없다.</p>
<p>두 알이 겹친 6장에서는 편집 후 한 장도 맞히지 못했다. 빨간 가격표가 붙은 2장은 오히려 원래 검사기가 맞혔다. 과일 한 알을 놓치고 가격표를 한 알로 센 두 실수가 상쇄된 결과다. 겹침을 해결하려면 한 덩어리에서 과일 두 개를 구별할 정보가 필요하다.</p>
<figure><img style="width:100%" src="../media/vision/wsp-lab/figure-3.png?v=20270101-tomato" alt="두 알이 겹친 팩에서 원본은 2장, 편집본은 0장을 맞혔다."><figcaption>도판 3. 직접 생성한 합성 팩에서 조건별로 맞힌 장수. 실제 매장의 정확도나 언어 모델의 편집 성능을 뜻하지 않는다.</figcaption></figure>
</section>
<section id="downloads">
<h2><span class="n">04</span>같은 팩으로 다시 계산하기</h2>
<p>ZIP의 README를 따라 합성 팩 24장과 빨간 영역을 다시 만든다. 대각선을 포함해 이어진 600픽셀 이상만 센다. 위쪽 띠에 과일이 들어가거나 가격표가 그 밖으로 내려오면 이번 규칙의 전제가 깨진다. <a href="../wsp.html#prompt">WSP 허브의 편집 프롬프트</a>에서 어떤 입력의 결과를 보존할지 지정할 수 있다.</p>
<p><a href="../media/vision/wsp-lab/wsp-lab.pdf?v=20270101-tomato">인쇄용 PDF</a> · <a href="../media/vision/wsp-lab/experiment.zip?v=20270101-tomato" download>실험 코드, 재실행 안내와 원자료</a> · <a href="../media/vision/wsp-lab/overview.mp4?v=20270101-tomato" download>본편 MP4</a> · <a href="../media/vision/wsp-lab/ko.vtt?v=20270101-tomato" download>한국어 자막</a></p>
</section>
"""
READING = [
    '<a href="https://rikiyat.github.io/blog/weight-space-programming/">Takehi et al. · Sparks of Weight-Space Programming</a> (2026) · 가중치 직접 편집을 제안한 원 보고.',
    '<a href="https://github.com/RikiyaT/lm_understand-logs">공식 코드와 실험 로그</a> · 실제 편집자에게 허용한 입력과 실행 기록.',
    '<a href="https://arxiv.org/abs/2612.35333">Metzl et al. · 뇌우 예측 모델의 직접 편집 실험</a> · 단순 보정과 다른 계절의 대조 시험을 설계한 사례.',
    '<a href="../wsp.html#fields">분야별 검증 질문과 프롬프트</a> · <a href="weight-space-learning.html">가중치 공간 학습</a>.',
]


def generate(pages=None):
    if pages is None:
        pages = build.OUT_DIR.parent
        if not pages.is_dir():
            pages = ART.parents[4] / "ai-concepts"
    build.OUT_DIR = pages / "docs"
    values = runpy.run_path(str(ART / "experiment.py"))["generate"]()
    rows = json.loads((ART / "measurements.json").read_text("utf8"))
    widget = (
        (ART / "probe.js")
        .read_text("utf8")
        .replace("__REFERENCE__", json.dumps(values, separators=(",", ":")))
        .replace("__IMAGES__", json.dumps(rows, separators=(",", ":")))
    )
    (pages / "wsp-probe.js").write_text(widget, "utf8")
    build.write(
        "wsp-lab.html",
        title="WSP 검증 실험 — 방울토마토 다섯 알을 왜 여섯 알로 셌을까?",
        eyebrow="Weight Space Programming · 2027-01-01",
        h1="WSP 검증 실험",
        subtitle="방울토마토 다섯 알을 왜 여섯 알로 셌을까?",
        dek="빨간 가격표를 토마토로 세는 검사기의 가중치 하나를 바꾼다. 가격표가 없거나 과일이 겹친 팩에서도 개수를 맞힐 수 있을까?",
        spec=[
            ("입력", "합성 팩 24장"),
            ("모델", "선형 출력층"),
            ("조건", "일반 18장 · 겹침 6장"),
            ("비교", "원본과 수정안 3개"),
        ],
        body=BODY,
        reading=READING,
        light=LIGHT,
        dark=DARK,
        date="2027-01-01",
    )


if __name__ == "__main__":
    import sys

    generate(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None)
