"""Generate the lab note and the shared widget from the measured values."""

import json
import runpy
from pathlib import Path

import build
from gen_weight_space import DARK, LIGHT

ART = Path(__file__).resolve().parents[1] / "vision-reels/art/wsp-lab"
BODY = """
<section>
<h2><span class="n">01</span>밝은 곳에서만 부품을 잘못 거부한다면</h2>
<p><a href="../wsp.html">WSP 리서치 허브</a>에서 연구 흐름을 확인하고 <a href="../wsp.html#prompt">편집 프롬프트</a>를 작성할 수 있다. 여기서는 요청문에 왜 보존 조건을 넣어야 하는지 가상 검사기로 확인한다.</p>
<p>가로 60 mm, 세로 40 mm, 두께 6 mm의 금속판에 지름 10 mm의 구멍이 있다. 가로 방향 중심 편차가 1 mm 이상이면 불량으로 정한다. 실제 영상을 처리하지 않고, 센서가 읽은 편차와 밝기 지수 두 값을 선형 분류기의 입력으로 제공한다.</p>
<div class="eq"><span class="cap">원본 가중치 [1, 0.4]</span><div class="line">점수 = 측정 편차 / 1 mm + 0.4 × 밝기 지수</div><div class="line">점수 ≥ 1 이면 불량</div></div>
<p>밝기 지수는 밝음 +1, 보통 0, 어두움 −1이다. 편차가 0.8 mm인 정상 판의 점수는 밝을 때 1.2다. 정상인데도 거부된다. 이 실패를 고치되 다른 조명에서 놓치는 불량을 늘리지 않는 것이 목표다.</p>
<figure><img style="width:100%" src="../media/vision/wsp-lab/figure-1.png" alt="중심 편차 0.8 mm인 가상 금속판의 형상과 불량 판정 기준"><figcaption>도판 1. 설계 치수로 투영한 가상 금속판. 실측 자료와 구분한다.</figcaption></figure>
</section>
<section>
<h2><span class="n">02</span>판정 기준과 가중치를 따로 바꾼다</h2>
<p><a href="weight-space-programming.html">Weight-Space Programming</a>에서 편집자 역할의 언어 모델은 목표와 증거를 보고 대상 가중치를 직접 읽거나 쓰는 코드를 제안할 수 있다. 이 실험에서는 편집 원리를 분리하기 위해 두 후보를 직접 설계했다. 언어 모델의 탐색 성능은 측정하지 않았다.</p>
<p>A는 점수를 그대로 둔 채 기준을 1.4로 높인다. B는 기준을 유지하고 밝기 가중치를 0으로 만든다. 가중치 변화량은 [0, −0.4]다. 밝은 곳에서 본 정상 판은 A와 B 모두 통과한다. 이제 밝기와 위치를 바꿔 보자.</p>
<figure><img style="width:100%" src="../media/vision/wsp-lab/figure-2.png" alt="원본과 판정 기준 변경, 밝기 계수 변경의 점수 비교"><figcaption>도판 2. 밝은 조명에서 편차 0.8 mm인 조건 하나를 비교했다.</figcaption></figure>
</section>
<section id="experiment">
<h2><span class="n">03</span>검증 실험</h2>
<p>위치 여섯 가지를 조명 세 가지에서 반복한다. 밝은 여섯 조건은 설계에 쓰고, 보통과 어두운 열두 조건은 보존 여부를 확인하는 데 쓴다. 격자 한 칸은 조건 하나다. 정수로 0.1 단위까지 계산해 경계에서 반올림 오류를 피한다.</p>
<div id="probe"></div><script src="../wsp-probe.js" defer></script>
<p>원본은 정상 판을 한 번 거부하고 불량을 두 번 놓친다. A는 정상 거부를 없애지만 불량을 다섯 번 놓친다. 예를 들어 어두울 때 편차 1.6 mm의 점수는 1.2다. 기준을 1.4로 올리면서 이 불량까지 통과한다. B는 18개 조건에서 모두 맞힌다.</p>
<p>밝기 항을 출력에서 빼는 단순 후처리도 같은 결과를 낸다. 위치 정보가 정확하면 이 합성 문제의 정답을 이미 알 수 있기 때문이다. 위치 센서가 0.2 mm씩 작게 읽으면 B도 편차 1 mm인 판을 세 조명에서 모두 놓친다. 이는 한 형상을 세 번 검사한 결과다.</p>
<figure><img style="width:100%" src="../media/vision/wsp-lab/figure-3.png" alt="오판 건수는 원본 3건, 기준 변경 5건, 가중치 변경 0건, 센서 오차 추가 시 3건"><figcaption>도판 3. 각 조건에서 정상 9건, 불량 9건을 검사했다. 세 조명에서 같은 부품 형상을 반복한다.</figcaption></figure>
</section>
<section id="downloads">
<h2><span class="n">04</span>개발자에게 필요한 기록</h2>
<p>편집 전 모델 버전, 실패한 입력, 바꿔도 되는 층, 관측 가능한 값과 실행 예산을 지정한다. 원본과 간단한 보정도 함께 평가한다. 탐색에서 보지 않은 조건에서 불량 누락이 늘어나면 변경을 거부한다. 저장한 복사본을 다시 열어 같은 점수가 나오는지도 점검한다.</p>
<p><a href="../media/vision/wsp-lab/wsp-lab.pdf">인쇄용 PDF</a> · <a href="../media/vision/wsp-lab/experiment.zip" download>실험 코드, 재실행 안내와 원자료</a> · <a href="../media/vision/wsp-lab/overview.mp4" download>본편 MP4</a> · <a href="../media/vision/wsp-lab/ko.vtt" download>한국어 자막</a></p>
</section>
"""
READING = [
    '<a href="https://rikiyat.github.io/blog/weight-space-programming/">Takehi et al. · Sparks of Weight-Space Programming</a> (2026) · 가중치 직접 편집을 제안한 원 보고.',
    '<a href="https://github.com/RikiyaT/lm_understand-logs">공식 코드와 실험 로그</a> · 실제 편집자에게 허용한 입력과 실행 기록.',
    '<a href="https://arxiv.org/abs/2612.35333">Metzl et al. · 뇌우 예측 모델의 직접 편집 실험</a> · 단순 보정과 다른 계절의 대조 시험을 설계한 사례.',
    '<a href="../wsp.html#fields">분야별 검증 질문과 프롬프트</a> · <a href="weight-space-learning.html">가중치 공간 학습</a>.',
]


def generate():
    pages = build.OUT_DIR.parent
    if not pages.is_dir():
        pages = ART.parents[4] / "ai-concepts"
        build.OUT_DIR = pages / "docs"
    values = runpy.run_path(str(ART / "experiment.py"))["generate"]()
    widget = (
        (ART / "probe.js")
        .read_text("utf8")
        .replace("__REFERENCE__", json.dumps(values, separators=(",", ":")))
    )
    (pages / "wsp-probe.js").write_text(widget, "utf8")
    build.write(
        "wsp-lab.html",
        title="WSP 검증 실험 — 조명이 바뀌면 왜 불량이 될까?",
        eyebrow="Weight Space Programming · 2026-12-24",
        h1="WSP 검증 실험",
        subtitle="가중치 하나를 고치고 다른 조건에서 다시 시험한다",
        dek="가상 금속판의 검사 모델로 판정 기준 변경과 직접 편집을 비교한다. 밝은 조명에서 찾은 수정안이 어두운 조명에서도 통하는지 확인한다.",
        spec=[
            ("입력", "위치와 조명"),
            ("모델", "선형 분류기"),
            ("비교", "6개 위치 × 3개 조명"),
            ("자료", "합성 데이터"),
        ],
        body=BODY,
        reading=READING,
        light=LIGHT,
        dark=DARK,
        date="2026-12-24",
    )


if __name__ == "__main__":
    generate()
