#!/usr/bin/env python3
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build import write

LIGHT = dict(paper="#f0f0f1", panel="#e5e6e9", ink="#15171b", **{
    "ink-soft": "#4e5158", "ink-faint": "#7d8088", "rule": "#d0d1d5",
    "rule-strong": "#acaeb3", "accent": "#0b5f6b", "accent-fill": "#d5e9ec",
    "accent-line": "#2a8794", "muted": "#84868c", "muted-fill": "#dfe0e3", "warn": "#a3492a",
})
DARK = dict(paper="#0f1113", panel="#171a1d", ink="#e5e8ea", **{
    "ink-soft": "#a1a6ab", "ink-faint": "#75797f", "rule": "#212527", "rule-strong": "#373d41",
    "accent": "#4fc2d3", "accent-fill": "#0c2a30", "accent-line": "#2d838f",
    "muted": "#86898f", "muted-fill": "#191c1f", "warn": "#e0855e",
})

BODY = r"""
  <section>
    <h2><span class="n">01</span>합성곱 하나가 하는 두 가지 일</h2>
    <p>
      경량 백본의 거의 모든 아이디어는 관찰 하나에서 출발한다.
      <strong>표준 합성곱은 두 가지 일을 동시에 한다.</strong>
      (<a href="cnn-basics.html">CNN 기초</a>에서 본 지역 연결과 가중치 공유 위에서 하는 이야기다.)
    </p>
    <ul>
      <li><strong>공간적으로 섞는다</strong> — 이웃 픽셀을 본다 (3×3 창)</li>
      <li><strong>채널을 섞는다</strong> — 모든 입력 채널을 조합해 출력 채널을 만든다</li>
    </ul>
    <p>
      두 일을 한 연산에 묶어 두면 비용이 곱해진다.
      <code>C<sub>in</sub> × C<sub>out</sub> × k × k</code> 개의 파라미터가 필요하다.
      그렇다면 <em>둘을 분리하면</em> 어떻게 될까.
    </p>
    <div class="eq">
      <span class="cap">가중치 수 · 편향 제외, 입력 채널당 깊이별 필터 1개</span>
      <div class="line">① Depthwise&nbsp;&nbsp; 채널마다 따로 3×3&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;C<sub>in</sub> · k²</div>
      <div class="line">② Pointwise&nbsp;&nbsp; 1×1 로 채널만 섞기&nbsp;&nbsp;&nbsp; C<sub>in</sub> · C<sub>out</sub></div>
      <div class="line">&nbsp;</div>
      <div class="line">표준:&nbsp; C<sub>in</sub> · C<sub>out</sub> · k²</div>
      <div class="line">분리:&nbsp; C<sub>in</sub> · k² + C<sub>in</sub> · C<sub>out</sub></div>
      <div class="line">비율:&nbsp; <strong>1/C<sub>out</sub> + 1/k²</strong></div>
    </div>
    <p>
      <a href="https://arxiv.org/abs/1704.04861">MobileNet 논문 식 (5) 바로 아래</a>에서 유도한 비율은
      두 방식의 출력 공간 크기가 같을 때 위치당 곱셈·누산 횟수에도 적용된다.
      k = 3이면 출력 채널이 늘수록 비율은 1/9에 가까워진다.
      출력 채널이 1개라면 오히려 1 + 1/9가 된다. 마지막 1×1 연산이 추가되기 때문이다.
    </p>
    <div class="eq">
      <span class="cap">설명용 계산 · k = 3, 비율 = 분리 / 표준</span>
      <div class="line">C<sub>in</sub>&nbsp; C<sub>out</sub>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;표준&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;분리&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;비율</div>
      <div class="line">&nbsp;32&nbsp;&nbsp; 64&nbsp;&nbsp;&nbsp; 18,432&nbsp;&nbsp;&nbsp;&nbsp; 2,336&nbsp;&nbsp; 0.127</div>
      <div class="line">128&nbsp; 128&nbsp;&nbsp; 147,456&nbsp;&nbsp;&nbsp; 17,536&nbsp;&nbsp; 0.119</div>
      <div class="line">256&nbsp; 512&nbsp; 1,179,648&nbsp;&nbsp; 133,376&nbsp;&nbsp; 0.113</div>
      <div class="line">512&nbsp; 512&nbsp; 2,359,296&nbsp;&nbsp; 266,752&nbsp;&nbsp; 0.113</div>
    </div>
    <p>
      첫 행에서 2,336 / 18,432 ≈ 12.67%다. 가중치 수는 약 87.33% 줄었다.
      <strong>입력 채널을 먼저 늘리는 블록</strong>에는 이 비율을 그대로 적용할 수 없다.
    </p>
  </section>

  <section>
    <h2><span class="n">02</span>좁은 곳에서 활성함수를 쓰지 않는다</h2>
    <p>
      MobileNetV2 는 블록 구조를 다시 짰다. 이름이 <strong>inverted residual</strong> 인데,
      기존 잔차 블록과 <em>반대 방향</em>이라 그렇다.
    </p>
    <p>
      <a href="residual-connections.html">ResNet 의 병목 블록</a>은 <em>넓게 → 좁게 → 넓게</em> 간다.
      MobileNetV2 는 <em>좁게 → 넓게 → 좁게</em> 간다.
      1×1 로 채널을 늘리고, depthwise 로 공간을 처리하고, 1×1 로 다시 줄인다.
    </p>
    <div class="eq">
      <span class="cap">MobileNetV2 예시 · 보폭 1, 같은 공간 크기와 입출력 채널 수</span>
      <div class="line">입력 (좁음, 24ch)</div>
      <div class="line">&nbsp;&nbsp;↓ 1×1 확장 (×6 → 144ch) + ReLU6</div>
      <div class="line">&nbsp;&nbsp;↓ 3×3 depthwise + ReLU6</div>
      <div class="line">&nbsp;&nbsp;↓ 1×1 축소 (→ 24ch)&nbsp;&nbsp;<strong>활성함수 없음</strong></div>
      <div class="line">출력 (좁음) ⊕ 입력</div>
    </div>
    <p>
      <a href="https://arxiv.org/abs/1801.04381">MobileNetV2</a>는 좁은 표현에 비선형 함수를 적용할 때
      정보가 사라질 위험을 줄이기 위해 마지막 투영 뒤에 ReLU를 두지 않는다.
      위 블록의 합성곱 가중치는 24×144 + 9×144 + 144×24 = <strong>8,208개</strong>다.
      입출력이 24채널인 표준 3×3 한 층은 5,184개다. 확장과 축소를 모두 세면 앞 절과 비교 결과가 달라진다.
      두 구조는 비선형 연산과 표현 능력도 다르다.
    </p>
    <div class="note">
      <b>설명용 계산 · 배치 1, FP16, 56×56.</b> 24채널 텐서 하나는 147 KiB,
      144채널 텐서 하나는 882 KiB다. 확장 결과 전체를 외부 메모리에 썼다가 한 번 읽으면
      이 경계에서 1,764 KiB를 전송한다. MobileNetV2 논문처럼 채널을 나눠 처리하거나 연산을 융합하면
      큰 텐서 전체를 동시에 저장할 필요가 줄어든다. 실제 최대 메모리는 버퍼 재사용과 작업 공간까지 반영해 측정한다.
    </div>
  </section>

  <section>
    <h2><span class="n">03</span>FLOPs 를 줄였는데 안 빨라진다</h2>
    <p>
      <a href="pruning-sparsity.html">가지치기</a>처럼 분리 합성곱도 줄어든 연산량을 지연으로 바로 환산할 수 없다.
      여기서 MAC은 곱셈과 누산 한 쌍이다. 부동소수점 곱셈과 덧셈을 각각 한 번으로 세면 1 MAC은 2 FLOPs다.
      논문에 따라 한 쌍을 한 번으로 세기도 하므로 비교 전에 단위를 맞춘다.
    </p>
    <p>
      표준 합성곱은 입력 한 채널을 여러 출력 채널에 재사용한다. 입력 채널마다 필터 하나를 쓰는
      depthwise에서는 그 재사용이 줄어든다. 이때 <a href="roofline.html">연산 집약도</a>가 낮으면
      메모리 대역폭이 속도를 제한할 수 있다.
    </p>

    <figure>
      <div class="plate">
        <svg viewBox="0 0 700 232" role="img" aria-label="표준 합성곱에서는 한 입력 채널을 여러 출력 채널에 쓰고, depthwise에서는 입력 채널별로 필터 하나를 적용한다. 실제 지연은 장치에서 측정한다.">
          <g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
            <text x="24" y="18" font-size="9.5" letter-spacing="1.2" fill="var(--muted)">표준 합성곱 — 읽은 데이터로 많이 계산한다</text>

            <rect x="24" y="30" width="60" height="60" fill="var(--muted-fill)" stroke="var(--rule-strong)" stroke-width="1.2"/>
            <text x="54" y="64" text-anchor="middle" font-size="8" fill="var(--ink-soft)">입력 Cin</text>
            <path d="M92 60 L118 60" stroke="var(--muted)" stroke-width="1.3"/>
            <rect x="124" y="30" width="60" height="60" fill="var(--accent)" opacity="0.25" stroke="var(--accent-line)" stroke-width="1.3"/>
            <text x="154" y="56" text-anchor="middle" font-size="8" fill="var(--ink)">모든 채널</text>
            <text x="154" y="70" text-anchor="middle" font-size="8" fill="var(--ink)">× 모든 출력</text>
            <text x="196" y="52" font-size="8" fill="var(--accent)">연산 밀도 높음</text>
            <text x="196" y="66" font-size="8" fill="var(--ink-faint)">여러 출력에 입력 재사용</text>

            <line x1="24" y1="106" x2="674" y2="106" stroke="var(--rule)" stroke-width="1"/>

            <text x="24" y="126" font-size="9.5" letter-spacing="1.2" fill="var(--warn)">Depthwise — 읽고 조금만 계산한다</text>

            <g>
              <rect x="24" y="138" width="18" height="44" fill="var(--muted-fill)" stroke="var(--rule-strong)" stroke-width="1"/>
              <rect x="46" y="138" width="18" height="44" fill="var(--muted-fill)" stroke="var(--rule-strong)" stroke-width="1"/>
              <rect x="68" y="138" width="18" height="44" fill="var(--muted-fill)" stroke="var(--rule-strong)" stroke-width="1"/>
              <rect x="90" y="138" width="18" height="44" fill="var(--muted-fill)" stroke="var(--rule-strong)" stroke-width="1"/>
            </g>
            <text x="66" y="196" text-anchor="middle" font-size="8" fill="var(--ink-faint)">채널마다 독립</text>

            <path d="M116 160 L142 160" stroke="var(--warn)" stroke-width="1.3"/>
            <g>
              <rect x="148" y="138" width="18" height="44" fill="var(--warn)" opacity="0.22" stroke="var(--warn)" stroke-width="1"/>
              <rect x="170" y="138" width="18" height="44" fill="var(--warn)" opacity="0.22" stroke="var(--warn)" stroke-width="1"/>
              <rect x="192" y="138" width="18" height="44" fill="var(--warn)" opacity="0.22" stroke="var(--warn)" stroke-width="1"/>
              <rect x="214" y="138" width="18" height="44" fill="var(--warn)" opacity="0.22" stroke="var(--warn)" stroke-width="1"/>
            </g>
            <text x="244" y="152" font-size="8" fill="var(--warn)">채널 간 재사용이 없다</text>
            <text x="244" y="166" font-size="8" fill="var(--warn)">대역폭이 병목일 수 있다</text>
            <text x="244" y="180" font-size="8" fill="var(--ink-faint)">전송량과 실행 시간을 함께 측정</text>

            <line x1="410" y1="114" x2="410" y2="222" stroke="var(--rule)" stroke-width="1"/>

            <text x="436" y="132" font-size="9.5" letter-spacing="1.2" fill="var(--ink-soft)">그래서 무엇을 봐야 하나</text>
            <text x="436" y="154" font-size="8.5" fill="var(--warn)">✗ FLOPs · 파라미터 수</text>
            <text x="436" y="168" font-size="8.5" fill="var(--ink-faint)">논문에 흔히 적히지만 대리 지표일 뿐</text>
            <text x="436" y="190" font-size="8.5" fill="var(--accent)">✓ 목표 장비에서 잰 실제 지연</text>
            <text x="436" y="204" font-size="8.5" fill="var(--ink-faint)">실제 읽기·쓰기 바이트도 확인한다</text>
          </g>
        </svg>
      </div>
      <figcaption>
        <span class="tag">Fig. 1</span>
        <a href="https://arxiv.org/abs/1807.11164">ShuffleNet V2 (ECCV 2018)</a>에서 MAC은 메모리 접근 비용을 가리킨다.
        FLOPs 가 같아도 지연이 크게 다를 수 있으므로,
        <strong>메모리 접근량을 줄이는 설계 지침</strong>을 실측으로 제시했다 —
        예를 들어 고정된 연산량의 1×1 합성곱에서 입출력 채널 수가 같을 때 논문의 접근 비용 모형이 최소가 된다.
      </figcaption>
    </figure>

    <p>
      <a href="repvit.html">RepViT</a>는 학습 때 병렬로 둔 깊이별 합성곱 경로를 배포 전에 합친다.
      이렇게 하면 채널 수를 바꾸지 않고도 중간 결과를 덜 쓸 수 있다.
      변환 전후의 수치 일치와 속도 변화는 각각 따로 확인한다.
    </p>
  </section>

  <section>
    <h2><span class="n">04</span>사람이 정하던 것을 탐색으로</h2>
    <p>
      경량 모델에는 정할 것이 많다 — 층마다 채널 수, 확장 비율, 커널 크기, 어디서 해상도를 줄일지.
      손으로 조율하기에는 조합이 너무 많다.
    </p>
    <p>
      <a href="nas.html"><strong>NAS</strong></a>(신경망 구조 탐색)가 이 일을 자동화한다.
      중요한 것은 <em>무엇을 목표로 두느냐</em>다. 초기 NAS 는 정확도만 봤지만,
      모바일용 탐색은 <strong>실제 장비에서 잰 지연</strong>을 목표에 넣는다.
    </p>
    <div class="eq">
      <span class="cap">MnasNet 식 (2)–(3) · 목표 지연 T</span>
      <div class="line">maximize&nbsp; ACC(m) × [ LAT(m) / T ]<sup>w</sup></div>
      <div class="line">&nbsp;</div>
      <div class="line">LAT(m) = <strong>목표 장비에서 실측한 지연</strong></div>
      <div class="line">w = α　(LAT ≤ T),　w = β　(LAT &gt; T)</div>
    </div>
    <p>
      <a href="https://arxiv.org/abs/1807.11626">MnasNet</a>에서 α = 0, β = −1인 예를 보면
      목표 이내에서는 정확도만 반영하고 목표의 1.25배가 걸리면 정확도에 0.8을 곱한다.
      두 지수가 같으면 목표 앞뒤에서 같은 식을 쓴다.
      MobileNetV3 는 탐색 결과에 <em>사람의 판단</em>을 더했다 —
      마지막 단계의 비싼 층을 손으로 잘라내고, 활성함수를 hard-swish 로 바꿔
      모바일에서 계산하기 쉽게 만들었다.
    </p>
    <p>
      <a href="https://www.ecva.net/papers/eccv_2024/papers_ECCV/papers/05647.pdf">MobileNetV4 (ECCV 2024, 그림 4)</a>의
      UIB는 확장 전과 확장·축소 사이에 depthwise를 각각 넣거나 뺀다.
      앞 예제에서 같은 해상도라면 3×3 필터를 24채널 쪽에 놓을 때는 위치당 216 MAC,
      144채널 쪽에서는 1,296 MAC이다. 이는 위치 선택을 설명하는 계산이다.
    </p>
    <div class="note">
      <b>탐색 결과는 장비에 묶인다.</b> <a href="mobile-runtime.html">모바일 런타임</a>에 따라 최적의 구조가 달라질 수 있다.
      가속기마다 지원 연산자와 최적화가 다르기 때문이다. <a href="structural-reparameterization.html">RepVGG의 배포 변환</a> 후에는 <a href="roofline.html">메모리 전송량</a>도 비교한다.
      그래서 NAS 로 얻은 구조를 <em>다른 장비에 그대로 가져다 쓰면</em> 이점이 사라지는 경우가 있다.
    </div>
  </section>

  <section>
    <h2><span class="n">05</span>백본만으로는 끝나지 않는다</h2>
    <p>
      경량 백본은 온디바이스의 <strong>한 조각</strong>일 뿐이다.
      실제 배포에서는 다른 축들과 함께 쓰인다.
    </p>

    <div class="scroller">
      <table class="data">
        <thead>
          <tr><th>축</th><th>무엇을 줄이나</th><th>재학습</th></tr>
        </thead>
        <tbody>
          <tr><td>경량 구조</td><td class="hi">연산량 · 파라미터</td><td>필요 (처음부터)</td></tr>
          <tr><td><a href="quantization.html">양자화</a></td><td class="hi">비트 수 → 메모리·대역폭</td><td>불필요 (사후 가능)</td></tr>
          <tr><td><a href="pruning-sparsity.html">가지치기</a></td><td>연결 수</td><td>대개 필요</td></tr>
          <tr><td><a href="knowledge-distillation.html">증류</a></td><td>—(작은 모델의 품질을 올림)</td><td>필요</td></tr>
        </tbody>
      </table>
    </div>
    <p>
      실무 순서는 대개 이렇다. <strong>경량 백본으로 시작해 증류로 품질을 끌어올리고,
      마지막에 양자화한다.</strong> 양자화가 부족하면 <a href="calibration.html">캘리브레이션</a>을
      조정하고, 그래도 안 되면 <a href="qat.html">QAT</a> 로 올라간다. 다만 지원 연산자와 정밀도는 모델을 고를 때부터 확인한다.
    </p>
    <div class="note">
      <b>경량 구조와 양자화는 충돌하기도 한다.</b>
      depthwise 층은 채널별 분포 편차가 커서 <a href="ondevice-quantization.html"><em>채널 단위 양자화</em></a>가 아니면
      정확도가 크게 떨어지는 경우가 알려져 있다.
      "각각 잘 되니 합치면 잘 되겠지"가 성립하지 않는 지점이라,
      조합은 실측으로 확인해야 한다.
    </div>
    <p>
      <strong>제품 적용 가설.</strong> 1×1 확장 뒤의 큰 텐서가 지연을 좌우한다면 융합 여부에 따라
      백본 순위가 달라질 수 있다. 같은 카메라 입력, 배치 1, INT8, 같은 컴파일러와 클럭 조건에서
      예열 후 장치 완료를 기다린다. 추론만의 p50·p95와 전처리·복사·후처리를 포함한 p50·p95를 분리하고
      외부 메모리 전송량, CPU로 넘어간 연산, 조명별 분류 정확도도 기록한다.
    </p>
  </section>
"""

READING = [
    "Howard et al., <em>MobileNets: Efficient Convolutional Neural Networks for Mobile Vision Applications</em> (프리프린트, arXiv:1704.04861) — depthwise separable.",
    "Sandler et al., <em>MobileNetV2: Inverted Residuals and Linear Bottlenecks</em> (arXiv:1801.04381) — 좁은 곳에서 ReLU 를 쓰지 않는 이유.",
    "Ma et al., <em>ShuffleNet V2: Practical Guidelines for Efficient CNN Architecture Design</em> (arXiv:1807.11164) — FLOPs 가 아니라 실측 지연.",
    "Tan et al., <em>MnasNet: Platform-Aware Neural Architecture Search for Mobile</em> (arXiv:1807.11626) — 지연을 목표에 넣은 탐색.",
    "Howard et al., <em>Searching for MobileNetV3</em> (arXiv:1905.02244) — 탐색 결과에 사람의 조정을 더한 사례.",
    "Qin et al., <em>MobileNetV4 -- Universal Models for the Mobile Ecosystem</em> (ECCV 2024, arXiv:2404.10518) — UIB의 공간 연산 위치.",
    "Ding et al., <em>RepVGG: Making VGG-style ConvNets Great Again</em> (arXiv:2101.03697) — 학습 구조와 추론 구조의 분리.",
]

write(
    "efficient-backbone.html",
    title="경량 백본 — 휴대폰에서 도는 신경망",
    eyebrow="Vision · On-Device · 2017–2026",
    h1="경량 백본",
    subtitle="휴대폰에서 도는 신경망 — FLOPs 를 줄여도 빨라지지 않는 이유",
    dek=(
        "출력 64채널인 3×3 합성곱을 둘로 나누면 가중치 수가 줄어든다. 여기에 채널 확장까지 더하면 어떻게 될까? "
        "<strong>한 층과 블록 전체</strong>의 비용을 따로 계산하고, 실제 지연에 영향을 주는 메모리 이동을 살펴본다."
    ),
    spec=[
        ("핵심", "공간 · 채널 분리"),
        ("분리 / 표준", "1/C_out + 1/k²"),
        ("V2의 마지막 투영", "선형 병목"),
        ("함정", "FLOPs ≠ 지연"),
        ("탐색 목표", "실측 지연"),
    ],
    body=BODY,
    reading=READING,
    light=LIGHT,
    dark=DARK,
    date="2026-12-21",
)
