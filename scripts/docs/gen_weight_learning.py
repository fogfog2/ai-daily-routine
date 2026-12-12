"""Korean lesson on weight-space learning with a trained, browser-side SDF."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build import write

ASSETS = HERE.parent / "vision-reels/art/weight-space"
MEDIA = "../media/vision/weight-space-learning"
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
    .replace("__MODEL__", (ASSETS / "model-481.json").read_text("utf8").strip())
)
BODY = f'''
<section>
<h2><span class="n">01</span>모델 한 개가 데이터 한 점이 된다</h2>
<p>가운데 구멍을 보고 금속판을 두 종류로 나눈다고 하자. 사진이 있다면 윤곽을 살펴볼 수 있다. 그런데 남아 있는 자료가 <strong>구멍의 모양을 학습한 신경망</strong>뿐이라면 어떨까?</p>
<p>신경망이 학습한 숫자를 모두 꺼내 한 줄에 놓자. 숫자 하나를 축 하나로 삼으면 모델 한 개는 가중치 공간의 점 하나가 된다. 이 예에서는 모델마다 가중치와 편향이 총 97개다. 두 번째 신경망은 이 97차원 공간에서 원형 구멍을 기록한 모델과 긴 구멍을 기록한 모델을 구별하는 규칙을 배운다.</p>
<div class="note"><b>함께 보는 자료</b>　<a href="{MEDIA}/weight-space-learning.pdf">도판과 해설 PDF · 3쪽</a>　<a href="{MEDIA}/experiment.zip" download>실험 코드와 가중치 ZIP</a>　<a href="{MEDIA}/overview.mp4">본편 MP4</a>　<a href="#experiment">연결 바꿔 보기</a></div>
</section>
<section>
<h2><span class="n">02</span>첫 번째 신경망에 형상을 기록한다</h2>
<p>가상 금속판에서 반지름과 중심 위치를 바꿔 원형 구멍 300개를 설계했다. 각 원에 대응하는 긴 구멍은 같은 중심과 면적을 갖도록 만들었다. 이렇게 하면 넓이만 알아내서는 쌍의 어느 쪽이 원형인지 구별할 수 없다.</p>
{plate(1, "같은 넓이의 원형 구멍과 긴 구멍, 긴 구멍의 부호 거리장", "480번과 481번은 모두 334.0 mm²다. 설계값으로 렌더링한 금속판에서 중앙 40 × 40 mm만 사용했다. 모서리 체결 구멍과 표면 질감은 학습에서 제외했다.")}
<p>한 점에서 경계까지의 최단 거리를 구하고, 구멍 안이면 음수, 밖이면 양수로 기록한다. 이렇게 만든 <strong>부호 거리장</strong>에서 거리 0인 점들을 이으면 구멍의 테두리가 된다. 신경망이 좌표를 받아 거리를 돌려주게 하면 좌표를 얼마나 촘촘히 찍느냐에 따라 다양한 해상도로 윤곽을 그릴 수 있다.</p>
<p>형상마다 입력 2개, 은닉 뉴런 24개, 출력 1개인 신경망을 따로 학습했다. 시험 모델 120개를 각각 101 × 101개 좌표에서 평가했다. 설계 거리와 예측 거리 사이의 평균 절대 오차는 <strong>0.103 mm</strong>였다. 이 숫자는 첫 모델의 거리 오차다. 다음 단계에서 물을 것은 두 번째 모델이 구멍의 종류를 맞히는지다.</p>
</section>
<section id="experiment">
<h2><span class="n">03</span>뉴런의 이름표를 바꾸면 무슨 일이 생길까?</h2>
<p>한 뉴런에는 입력 가중치 두 개, 편향 한 개, 출력 가중치 한 개가 있다. 입력과 출력 연결을 통째로 옮기면 마지막 덧셈의 순서만 바뀐다. 2 + 7과 7 + 2의 합이 같은 것과 같다. 이런 성질을 <strong>순열 대칭</strong>이라고 한다.</p>
{probe}
<p>이 예제에서 뉴런 하나가 최종 출력에 보태는 양은 <code>v × ReLU(wₓ x + wᵧ y + b)</code>다. ReLU는 음수만 0으로 바꾼다. 네 계수의 짝을 유지한 채 24개 항을 재배열해도 합은 같다. 맨 끝에는 공통 출력 편향 한 개가 더해진다. 입력 좌표는 20으로 나눴고 결과에 20을 곱해 밀리미터로 되돌렸다.</p>
{plate(2, "학습한 거리장, 뉴런 묶음 전체를 옮긴 거리장, 출력 연결만 옮긴 거리장", "모델 481에서 B와 A의 최대 차이는 부동소수점 반올림 수준이다. C에서는 출력 연결만 옮긴 결과가 A와 평균 6.13 mm 달랐다. 위의 실험은 선택한 한 점을, 도판은 격자 전체를 비교한다.")}
</section>
<section>
<h2><span class="n">04</span>두 번째 신경망은 가중치를 어떻게 읽을까?</h2>
<p>분류기에는 첫 번째 신경망의 가중치와 편향만 전달했다. 설계 좌표와 복원한 윤곽, 모델 번호는 입력에서 제외했다. 분류기는 학습할 때만 각 모델이 기록한 구멍의 종류를 정답으로 받았다.</p>
<ul>
<li><strong>한 줄로 펼치기</strong>　97개 숫자를 순서대로 입력한다. 첫 번째 칸과 다섯 번째 칸을 서로 다른 규칙으로 읽을 수 있다. 같은 기능을 하는 모델도 뉴런을 재배열하면 숫자의 자리가 달라진다.</li>
<li><strong>뉴런별로 묶기</strong>　뉴런마다 네 숫자를 같은 작은 신경망에 통과시켜 64개 특징을 얻는다. 24개 뉴런에서 얻은 특징을 항목별로 평균 내고 출력 편향을 붙여 분류한다. 평균은 읽는 순서에 영향을 받지 않는다. <a href="https://proceedings.neurips.cc/paper_files/paper/2017/hash/f22e4747da1aa27e363d86d40ff442fe-Abstract.html">Deep Sets</a>의 아이디어를 이 구조에 맞춰 적용했다.</li>
</ul>
<p>형상 쌍을 통째로 배정해 학습 400개, 검증 80개, 시험 120개로 나눴다. 검증 손실이 가장 작은 학습 시점을 선택했다. 분류기 초기값을 다섯 번 바꿔 같은 시험 세트에서 비교했다.</p>
{plate(3, "한 줄로 펼친 분류기의 평균 정답률 68.0%, 묶음 분류기의 평균 정답률 96.8%", "왼쪽은 원래 순서에서의 정답률이다. 오른쪽은 모델의 기능을 유지한 채 뉴런을 섞었을 때 판정이 바뀐 비율이다.")}
<div class="scroller"><table class="data" style="width:100%">
<thead><tr><th>입력 방식</th><th>분류기 매개변수</th><th>평균 정답률</th><th>판정 변경 횟수</th></tr></thead>
<tbody><tr><td>한 줄로 펼침</td><td>6,337개</td><td>68.0%</td><td>4,154 / 12,000</td></tr>
<tr><td>뉴런별 묶음</td><td>6,625개</td><td class="hi">96.8%</td><td class="hi">0 / 12,000</td></tr></tbody>
</table></div>
<p><strong>틀린 답도 그대로였다.</strong> 초기값 270의 묶음 분류기는 긴 구멍 483번을 원형으로 잘못 판단했다. 뉴런을 스무 번 섞어도 답은 원형이었다. 순서가 달라져도 답을 지키는 능력과 정답을 맞히는 능력은 따로 측정해야 한다.</p>
<div class="note">비교 횟수 12,000은 시험 모델 120개에 순열 20개와 초기값 5개를 적용한 합계다. 같은 구조로 학습한 두 가지 합성 형상에 한정한 결과다. 분류기의 크기와 구조도 달라 정답률 차이 전부를 순열 대칭만으로 설명할 수 없다. 실제 가공품의 검사 성능은 이 실험으로 알 수 없다.</div>
</section>
<section>
<h2><span class="n">05</span>가중치로 무엇을 더 할 수 있을까?</h2>
<p><a href="https://arxiv.org/abs/2603.10090">Han 등의 조사 논문</a>은 가중치 공간 연구를 이해, 표현, 생성으로 나눈다. 이번 실험에서 같은 기능을 만드는 서로 다른 배열을 찾은 일은 <strong>이해</strong>에 해당한다. 뉴런별 특징을 모아 모델 한 개를 벡터로 요약한 일은 <strong>표현</strong>에 해당한다.</p>
<p>그 벡터를 이용하면 유사한 모델을 검색할 수 있다. 영상에서는 시험 모델 481과 학습 모델 400개의 분류기 내부 벡터를 비교해 코사인 유사도가 높은 세 개를 골랐다. 이 유사도가 모든 치수의 유사성을 보장하지는 않는다.</p>
<p><strong>생성</strong>은 원하는 특성을 조건으로 새 모델의 가중치를 만드는 연구다. 이번 영상에서는 개념도로만 다뤘다. 에이전트가 기존 모델의 숫자를 직접 수정하는 예는 <a href="weight-space-programming.html">Weight-Space Programming</a>에서 볼 수 있다.</p>
</section>
<section>
<h2><span class="n">06</span>실험을 다시 확인하려면</h2>
<p><a href="{MEDIA}/experiment.zip" download>실험 자료 ZIP</a>에 학습 코드, 실행 안내서, 모델 600개의 가중치, 형상별 오차, 분류기별 정답 수와 판정 변경 횟수를 담았다. <code>fields.csv</code>의 481번과 <code>readers.csv</code>의 초기값 270부터 살펴보자. 이 수치와 도판은 이 글을 위해 새로 만든 합성 실험에서 얻었다.</p>
<p><a href="{MEDIA}/weight-space-learning.pdf">인쇄용 해설 PDF</a>　<a href="{MEDIA}/script.txt">시간표와 대본</a>　<a href="{MEDIA}/ko.vtt" download>한국어 자막</a></p>
</section>
'''
READING = [
    '<a href="https://arxiv.org/abs/2603.10090">Han et al., A Survey of Weight Space Learning</a> · 가중치 이해와 표현, 생성의 관계를 정리한 2026년 사전 공개 논문.',
    '<a href="https://proceedings.mlr.press/v202/navon23a.html">Navon et al., Equivariant Architectures for Learning in Deep Weight Spaces</a> · 은닉 뉴런의 순열 대칭을 반영하는 층의 설계. ICML 2023.',
    '<a href="https://proceedings.neurips.cc/paper_files/paper/2023/hash/4e9d8aeeab6120c3c83ccf95d4c211d3-Abstract-Conference.html">Zhou et al., Permutation Equivariant Neural Functionals</a> · 암시적 표현 분류와 모델 성능 예측 사례. NeurIPS 2023.',
    '<a href="https://proceedings.neurips.cc/paper_files/paper/2017/hash/f22e4747da1aa27e363d86d40ff442fe-Abstract.html">Zaheer et al., Deep Sets</a> · 원소의 순서에 무관한 집합 표현. 2017.',
]
if __name__ == "__main__":
    write(
        "weight-space-learning.html",
        title="Weight Space Learning — 가중치만 보고 구멍의 모양을 알아낼 수 있을까?",
        eyebrow="Training · Weight Space Learning · 2026-12-12",
        h1="Weight Space Learning",
        subtitle="가중치만 보고 구멍의 모양을 알아낼 수 있을까?",
        dek="가상 금속판 600개의 형상을 각각 작은 신경망에 기록했다. 학습이 끝난 <strong>신경망 자체를 데이터로 삼는 법</strong>을 살펴보고, 뉴런의 연결을 직접 바꿔 본다.",
        spec=[
            ("기록하는 모델", "좌표 → 부호 거리"),
            ("읽는 모델", "가중치 → 형상"),
            ("실험", "원형과 긴 구멍 300쌍"),
            ("검증", "시험 모델 120개"),
        ],
        body=BODY,
        reading=READING,
        light=LIGHT,
        dark=DARK,
        date="2026-12-12",
    )
