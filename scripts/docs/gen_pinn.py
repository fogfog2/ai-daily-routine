"""Korean lesson on heat conduction with three trained browser-side networks."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build import write

ASSETS = HERE.parent / "vision-reels/art/pinn"
MEDIA = "../media/vision/physics-informed-neural-networks"
LIGHT = dict(
    paper="#f7f8f5",
    panel="#eaf0ef",
    ink="#142d3c",
    **{
        "ink-soft": "#405969",
        "ink-faint": "#596d77",
        "rule": "#cbd8d6",
        "rule-strong": "#91aba9",
        "accent": "#006b66",
        "accent-fill": "#daeeeb",
        "accent-line": "#17867e",
        "muted": "#708683",
        "muted-fill": "#e3ebe8",
        "warn": "#b44621",
    },
)
DARK = dict(
    paper="#0d202b",
    panel="#132d3b",
    ink="#ebf5f3",
    **{
        "ink-soft": "#c5d8db",
        "ink-faint": "#a1bbc4",
        "rule": "#31505a",
        "rule-strong": "#5a818a",
        "accent": "#6fe0d1",
        "accent-fill": "#1e453f",
        "accent-line": "#57c1b4",
        "muted": "#94a8a4",
        "muted-fill": "#1f3a45",
        "warn": "#ffb48b",
    },
)


def plate(n, alt, caption):
    url = f"{MEDIA}/figure-{n}.png"
    return f'''<figure>
<a href="{url}"><img width="3000" height="1750" loading="lazy" src="{url}" alt="{alt}" style="display:block;width:100%;height:auto"></a>
<figcaption><span class="tag">FIG. 0{n}</span>{caption}　<a href="{url}" download>원본 PNG</a></figcaption>
</figure>'''


probe = (
    (ASSETS / "probe.html")
    .read_text("utf8")
    .replace("__MODEL__", (ASSETS / "networks.json").read_text("utf8").strip())
)
BODY = f'''
<section>
<h2><span class="n">01</span>마지막 기록에서 14초가 더 지나면</h2>
<p>가열을 멈춘 금속 막대의 가운데가 처음엔 70°C였다. 6초 동안 관측했더니 51.1°C까지 내려갔다. 그때 센서가 꺼졌다. 가열을 멈춘 지 20초가 될 때까지 같은 속도로 식는다고 보아도 될까?</p>
<p><strong>물리 정보 신경망</strong>(Physics-Informed Neural Network, PINN)은 관측과 함께 물리 법칙을 학습에 활용한다. 이번에는 신경망이 예측하는 온도의 변화가 열전도 방정식과 얼마나 잘 맞는지 검사한다. 온도를 모르는 곳에서도 온도 함수의 기울기와 휘어짐은 계산할 수 있기 때문이다.</p>
<div class="note"><a href="#experiment">온도 예측 실험</a>　<a href="{MEDIA}/pinn-heat.pdf">도판과 해설 PDF · 3쪽</a>　<a href="{MEDIA}/experiment.zip" download>코드와 데이터 ZIP</a>　<a href="{MEDIA}/overview.mp4">본편 MP4</a></div>
</section>
<section>
<h2><span class="n">02</span>가열을 멈춰도 잠시 더 뜨거워지는 곳</h2>
<p>길이 100 mm의 균일한 금속 막대를 가정하자. 양 끝을 20°C로 유지하고 옆면은 단열한다. 내부에는 열원이 없다. 온도가 변하는 방향을 길이 방향 하나로 제한한 <strong>1차원 열전도</strong> 문제다. 센서의 열용량과 접촉 저항은 생략했다.</p>
{plate(1, "세 온도 센서가 놓인 금속 막대와 위치와 시간에 따른 온도장의 관측점 18개", "A는 설계 치수로 렌더링한 장치다. B에서 가로축은 위치, 세로축은 시간이다. 점으로 표시한 18개 온도만 학습에 제공했다.")}
<p>시작할 때는 안쪽 아홉 곳을 10 mm 간격으로 읽었다. 이후 2초, 4초, 6초에는 20, 50, 80 mm 세 곳씩 읽었다. 80 mm 위치는 처음 32.3°C에서 4초 뒤 36.6°C가 됐다. 그동안 왼쪽에서 흘러든 열이 오른쪽으로 빠져나간 열보다 많았다.</p>
<p>이 온도들은 정확한 해를 계산할 수 있는 식에서 뽑았다. 실물 센서의 잡음은 넣지 않았다. 정답을 따로 보관해 두면 6초 이후의 예측이 실제로 얼마나 빗나갔는지 확인할 수 있다.</p>
</section>
<section>
<h2><span class="n">03</span>온도를 모르는 곳에서 방정식을 검사한다</h2>
<p>신경망은 위치 <i>x</i>와 시각 <i>t</i>를 받아 온도 <i>T</i>를 예측한다. 그 예측을 시간으로 한 번 미분하면 한 지점에서 온도가 변하는 속도를 얻는다. 위치로 두 번 미분하면 곡선이 어느 쪽으로 얼마나 휘어 있는지 알 수 있다. 이 계산을 학습 과정에서 <strong>자동 미분</strong>으로 수행한다.</p>
<div class="note"><b>열전도 방정식의 잔차</b>　<i>r</i> = ∂<i>T</i>/∂<i>t</i> − α ∂²<i>T</i>/∂<i>x</i>²<br>
막대에서 열이 얼마나 빠르게 퍼지는지 나타내는 열확산율 α의 단위는 mm²/s다. 두 항은 모두 °C/s 단위다. 이 둘의 차이가 0이면 그 지점에서 식이 맞는다.</div>
{plate(2, "관측점과 방정식 검사점, 40 mm 위치의 12초 시점에서 계산한 두 가지 변화율", "초기값 570으로 훈련한 모델을 예시 좌표에서 미분했다. 시간 변화율은 −1.5183°C/s, 열확산율과 공간 이차 미분의 곱은 −1.5238°C/s다.")}
<p>잔차가 작다고 정답이 보장되지는 않는다. 예를 들어 어디서나 20°C라고 답해도 시간 변화율과 휘어짐이 모두 0이다. 양 끝의 조건까지 맞지만 시작 시각의 기록과 어긋난다. 그래서 이 실험에서는 <strong>온도 관측 오차와 방정식 잔차를 함께 줄였다.</strong></p>
<p>위치는 100 mm, 시간은 20초, 양 끝 온도에 대한 온도차는 50°C로 나누었다. 이렇게 단위를 없앤 뒤 관측 오차의 평균 제곱과 잔차 평균 제곱의 0.1배를 더했다. 0.1은 이 실험에서 정한 가중치다. 양 끝의 온도는 세 모델 모두 20°C가 나오도록 출력 식에 직접 반영했다.</p>
</section>
<section id="experiment">
<h2><span class="n">04</span>세 모델에 같은 위치와 시각을 물어보자</h2>
<p>시작 화면에서는 막대 가운데 50 mm, 시각 20초를 선택했다. 먼저 <b>관측만</b>을 누른 뒤 두 물성 조건으로 바꿔 보자. 그래프의 점선은 식에서 계산한 기준 온도이고 실선은 신경망이 예측한 온도다. 아래 값은 저장해 둔 첫 실행의 가중치로 브라우저에서 직접 계산한다.</p>
{probe}
<p><b>한 번 더 해 보기</b>　위치를 80 mm로 옮겨 시각을 0초에서 4초로 바꿔 보자. 초반에는 온도가 상승한다. 위치를 100 mm로 옮기면 세 모델이 항상 같은 값을 낸다. 양 끝을 20°C로 고정했기 때문이다.</p>
</section>
<section>
<h2><span class="n">05</span>한 점과 시험 구간 전체를 따로 비교한다</h2>
<p>한가운데의 20초 기준 온도는 30.31°C다. 첫 실행에서 관측만 이용한 모델은 21.68°C, 올바른 열확산율을 넣은 모델은 30.32°C, 열확산율을 절반으로 넣은 모델은 40.30°C로 예측했다.</p>
{plate(3, "가운데 온도의 시간 변화와 초기값 다섯 개에 따른 시험 구간 평균 절대 오차", "초기 가중치 다섯 가지를 각 조건에 동일하게 적용했다. A는 첫 실행, B는 다섯 실행의 개별 결과와 평균이다.")}
<div class="scroller"><table class="data" style="width:100%">
<thead><tr><th>학습 조건</th><th>열확산율</th><th>관측값 18개 오차</th><th>6초 이후 오차</th></tr></thead>
<tbody><tr><td>관측만</td><td>사용 안 함</td><td>0.222°C</td><td>2.81°C</td></tr>
<tr><td>올바른 물성</td><td>80 mm²/s</td><td>0.042°C</td><td class="hi">0.016°C</td></tr>
<tr><td>잘못된 물성</td><td>40 mm²/s</td><td>1.887°C</td><td>5.30°C</td></tr></tbody></table></div>
<p>표에서 오차는 예측과 정답 사이 절대 차이의 평균이다. 6.2초부터 20초까지 0.2초 간격으로 70개 시각을 택하고, 막대 내부 1~99 mm의 99곳에서 온도를 비교했다. 먼저 한 실행의 6,930개 오차를 평균하고 다시 다섯 실행을 평균했다. 다섯 실행은 같은 온도 기록을 사용했다.</p>
<div class="note"><b>6초 이후에도 물리 법칙은 알려 줬다.</b>　방정식은 0초부터 20초까지 시공간 전체에서 고른 256곳에 적용했다. 6초 뒤의 온도 정답은 주지 않았다. 이 정보의 차이를 알아야 세 조건의 성능 차이를 해석할 수 있다.</div>
</section>
<section>
<h2><span class="n">06</span>열확산율까지 모른다면</h2>
<p>지금까지는 재료의 물성을 주고 온도를 구하는 <strong>정문제</strong>를 풀었다. 반대로 온도 기록에서 열확산율을 찾는 일은 <strong>역문제</strong>다. 신경망의 가중치와 함께 열확산율도 조절할 수 있다. 단, 시작 온도만 보면 여러 열확산율이 같은 기록을 설명한다. 물성을 구분할 만큼 다양한 관측이 있는지 확인해야 한다. 영상의 역문제는 응용 예시이며 이번 표에는 정문제의 수치만 담았다.</p>
<p>이상적인 막대에서는 해석식으로 온도를 바로 계산할 수 있다. 이번에는 그 식을 검증 기준으로 썼다. 같은 방법이 실제 부품에서 얼마나 정확할지는 옆면의 열 손실, 불균일한 재료, 측정 잡음을 포함해 따로 시험해야 한다.</p>
<details><summary><b>기준 온도 계산식과 재현 조건</b></summary>
<p>무차원 위치를 s = x/100, 무차원 시간을 τ = t/20으로 두었다. 기준 온도는 20 + 50 sin(πs) exp(−0.16π²τ) + 18 sin(2πs) exp(−0.64π²τ)로 계산했다. 두 성분이 서로 다른 속도로 줄어들어 온도 분포가 바뀐다.</p>
<p>모든 신경망에 뉴런 32개인 은닉층 두 개와 tanh 활성화를 썼다. 같은 시작 가중치에서 Adam으로 각각 2,400회 학습했다. 양 끝을 고정하기 위해 네트워크 출력에 4s(1−s)를 곱해 무차원 온도로 사용했다. 자세한 설정과 수치 원본은 아래 ZIP에 있다.</p></details>
<p><a href="{MEDIA}/experiment.zip" download>실험 코드·가중치·결과표</a>　<a href="{MEDIA}/pinn-heat.pdf">해설 PDF</a>　<a href="{MEDIA}/script.txt">대본</a>　<a href="{MEDIA}/ko.vtt" download>한국어 자막</a></p>
</section>
'''
READING = [
    '<a href="https://arxiv.org/abs/1711.10561">Raissi, Perdikaris &amp; Karniadakis, Physics Informed Deep Learning I</a> · 신경망으로 미분방정식의 해를 근사하는 원리.',
    '<a href="https://maziarraissi.github.io/PINNs/">Physics Informed Deep Learning</a> · 저자들이 설명하는 해의 근사와 미지 계수의 추정.',
    '<a href="https://deepxde.readthedocs.io/en/stable/demos/pinn_forward/heat.html">DeepXDE, Heat equation</a> · 한 개의 사인 성분으로 본 열전도 예제. 이 글은 같은 방정식에 두 성분을 더한 독립 실험이다.',
    '<a href="https://proceedings.neurips.cc/paper/2021/hash/df438e5206f31600e6ae4af72f2725f1-Abstract.html">Krishnapriyan et al., Characterizing possible failure modes in physics-informed neural networks</a> · 방정식이 있어도 학습이 어려워지는 사례. NeurIPS 2021.',
    '<a href="weight-space-learning.html">56편 Weight Space Learning</a> · 좌표를 입력받는 신경망 자체를 데이터로 쓰는 다른 실험.',
]
if __name__ == "__main__":
    write(
        "physics-informed-neural-networks.html",
        title="물리 정보 신경망 (PINN) — 온도계가 꺼진 뒤에도 온도를 예측할 수 있을까?",
        eyebrow="Training · Physics-Informed Neural Networks · 2026-12-12",
        h1="물리 정보 신경망 (PINN)",
        subtitle="온도계가 꺼진 뒤에도 온도를 예측할 수 있을까?",
        dek="온도 기록은 6초에서 끝났다. <strong>열전도 방정식</strong>을 학습에 넣고 20초 뒤의 온도를 계산해 본다. 재료의 물성을 잘못 알고 있을 때 어떤 일이 생기는지도 확인한다.",
        spec=[
            ("관측", "처음 6초 · 18개"),
            ("입력", "위치와 시각"),
            ("출력", "예측 온도"),
            ("실험", "세 조건 · 각 5회"),
        ],
        body=BODY,
        reading=READING,
        light=LIGHT,
        dark=DARK,
        date="2026-12-12",
    )
