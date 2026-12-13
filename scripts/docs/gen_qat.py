#!/usr/bin/env python3
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build import write

LIGHT = dict(paper="#f0eff2", panel="#e6e4ea", ink="#16141c", **{
    "ink-soft": "#504c5b", "ink-faint": "#7f7b8b", "rule": "#d1cfd8",
    "rule-strong": "#adaab6", "accent": "#4b3a8c", "accent-fill": "#e1dcf3",
    "accent-line": "#6d5cb5", "muted": "#84868e", "muted-fill": "#dfe0e4", "warn": "#a04628",
})
DARK = dict(paper="#100f17", panel="#18171f", ink="#e6e5ee", **{
    "ink-soft": "#a3a1b0", "ink-faint": "#767384", "rule": "#212029", "rule-strong": "#383546",
    "accent": "#9d8ee8", "accent-fill": "#1b1836", "accent-line": "#6a5cb5",
    "muted": "#868892", "muted-fill": "#1a1a21", "warn": "#e0865e",
})

BODY = r"""
  <section>
    <h2><span class="n">01</span>PTQ 가 안 될 때</h2>
    <p>
      <a href="calibration.html">캘리브레이션</a>을 아무리 잘 해도
      정확도가 회복되지 않는 경우가 있다. 이때 검토할 방법이 <strong>QAT</strong>다 —
      <em>학습 과정에 양자화를 넣는 것</em>이다.
    </p>
    <p>
      PTQ 와 QAT 의 차이를 한 줄로 하면 이렇다.
    </p>
    <div class="eq">
      <span class="cap">언제 양자화를 아는가</span>
      <div class="line">PTQ&nbsp; 학습 → <strong>끝난 뒤</strong> 양자화</div>
      <div class="line">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 모델은 양자화될 줄 모른 채 학습됐다</div>
      <div class="line">&nbsp;</div>
      <div class="line">QAT&nbsp; 학습 <strong>중에</strong> 양자화를 시뮬레이션</div>
      <div class="line">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 모델이 <em>양자화 오차를 보상하도록</em> 학습된다</div>
    </div>
    <p>
      핵심은 마지막 줄이다. QAT 는 양자화를 <em>피하는</em> 것이 아니라,
      <strong>양자화가 있는 상태에서 최선인 가중치</strong>를 찾는다.
      오차가 생기는 것은 같지만 그 오차를 전제로 나머지가 조정된다.
    </p>
    <div class="note">
      <b>어디서 오차가 커졌을까?</b> 같은 검증 입력으로 원본과 PTQ 출력을 비교한다.
      <a href="quantization-error.html">층별 오차 분석</a>에서 특정 층만 민감하다면
      그 층의 정밀도를 높이거나 스케일을 다시 정해 본다. 목표 장치에서 허용하는 연산과
      메모리 예산 안에서 정확도가 부족할 때 학습 비용을 들여 QAT를 시험한다.
    </div>
  </section>

  <section>
    <h2><span class="n">02</span>반올림의 기울기로 학습할 수 있을까?</h2>
    <p>
      학습에 양자화를 넣으려면 문제가 하나 있다.
      <strong>반올림은 거의 모든 곳에서 기울기가 0이고, 값이 뛰는 경계에서는 미분할 수 없다.</strong>
    </p>
    <div class="eq">
      <span class="cap">round 의 기울기 — 쓸 수가 없다</span>
      <div class="line">round(0.2) = 0&nbsp;&nbsp; 기울기 0</div>
      <div class="line">round(0.7) = 1&nbsp;&nbsp; 기울기 0</div>
      <div class="line">round(1.4) = 1&nbsp;&nbsp; 기울기 0</div>
      <div class="line">&nbsp;</div>
      <div class="line">// 계단 함수다 — 평평한 곳은 기울기 0, 경계는 불연속</div>
      <div class="line">// 그대로 역전파하면 <strong>학습 신호가 전혀 안 흐른다</strong></div>
    </div>
    <p>
      해법이 <strong>Straight-Through Estimator</strong>다. 발상은 대담할 만큼 단순하다 —
      <em>순전파에서는 반올림하고, 역전파에서는 반올림이 없었던 셈 친다.</em>
    </p>
    <div class="eq">
      <span class="cap">순전파 · 정수 코드 q와 복원값 x̂</span>
      <div class="line">q = clip(round(x / s) + z, qₘᵢₙ, qₘₐₓ)</div>
      <div class="line">x̂ = s · (q − z)</div>
    </div>
    <p>
      s는 양의 스케일, z는 정수 영점이다. <a href="https://onnx.ai/onnx/operators/onnx__QuantizeLinear.html#quantizelinear-21">ONNX QuantizeLinear 버전 21</a>에서
      INT8 범위는 [−128, 127]이고 정확히 중간이면 짝수 쪽으로 반올림한다.
      <strong>역전파</strong>에서는 반올림의 기울기를 1로 간주하는 STE를 쓸 수 있다.
      이 근사와 경계 처리 방법은 학습 알고리즘이 정한다. ONNX의 순전파 명세와 구분한다.
    </p>
    <div class="note">
      <b>설명용 계산 · INT8, s = 0.25, z = −3.</b>
      x = 0.625이면 x/s = 2.5가 2로 반올림된다. 그 뒤 영점을 더하면 q = −1, 복원값은 0.5다.
      영점을 먼저 더하고 반올림하면 −0.5가 0이 되어 결과가 달라진다.
      x = 40이면 160 − 3 = 157이 127로 포화되고 복원값은 32.5다.
    </div>
  </section>

  <section>
    <h2><span class="n">03</span>가짜 양자화 — 학습은 실수로 한다</h2>
    <p>
      아래는 INT8 배포를 가정한 예다.
      <strong>fp32 로 학습하되 양자화 오차만 흉내</strong>낸다.
      이것을 <em>fake quantization</em> 이라 부른다.
    </p>

    <figure>
      <div class="plate">
        <svg viewBox="0 0 700 234" role="img" aria-label="가짜 양자화 노드의 동작. 학습 중에는 fp32 값을 양자화했다가 곧바로 되돌려 오차만 남기고, 범위 안에서 STE로 기울기를 전달한다. 아래는 정수 커널로 변환된 예다.">
          <g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
            <defs>
              <marker id="qa-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                <path d="M 0 0 L 10 5 L 0 10 z" fill="var(--accent-line)"/>
              </marker>
              <marker id="qa-g" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                <path d="M 0 0 L 10 5 L 0 10 z" fill="var(--warn)"/>
              </marker>
            </defs>

            <text x="24" y="18" font-size="9.5" letter-spacing="1.2" fill="var(--ink-soft)">학습 중 — 가짜 양자화 노드</text>

            <rect x="24" y="34" width="60" height="26" fill="var(--muted-fill)" stroke="var(--rule-strong)" stroke-width="1.1"/>
            <text x="54" y="51" text-anchor="middle" font-size="8" fill="var(--ink-soft)">fp32 값</text>
            <path d="M88 47 L112 47" stroke="var(--accent-line)" stroke-width="1.3" marker-end="url(#qa-a)"/>

            <rect x="116" y="30" width="84" height="34" fill="var(--accent-fill)" stroke="var(--accent-line)" stroke-width="1.5"/>
            <text x="158" y="45" text-anchor="middle" font-size="8" fill="var(--accent)">양자화</text>
            <text x="158" y="57" text-anchor="middle" font-size="8" fill="var(--accent)">→ 역양자화</text>

            <path d="M204 47 L228 47" stroke="var(--accent-line)" stroke-width="1.3" marker-end="url(#qa-a)"/>
            <rect x="232" y="34" width="80" height="26" fill="var(--muted-fill)" stroke="var(--rule-strong)" stroke-width="1.1"/>
            <text x="272" y="51" text-anchor="middle" font-size="8" fill="var(--ink-soft)">fp32 (오차 포함)</text>

            <path d="M316 47 L340 47" stroke="var(--accent-line)" stroke-width="1.3" marker-end="url(#qa-a)"/>
            <rect x="344" y="34" width="70" height="26" fill="var(--muted-fill)" stroke="var(--rule-strong)" stroke-width="1.1"/>
            <text x="379" y="51" text-anchor="middle" font-size="8" fill="var(--ink-soft)">다음 층</text>

            <text x="430" y="44" font-size="8" fill="var(--ink-faint)">값은 fp32 이지만</text>
            <text x="430" y="56" font-size="8" fill="var(--ink-faint)">INT8 로 표현 가능한 값만 남는다</text>

            <path d="M272 78 L158 78" stroke="var(--warn)" stroke-width="1.4" marker-end="url(#qa-g)"/>
            <path d="M150 78 L60 78" stroke="var(--warn)" stroke-width="1.4" marker-end="url(#qa-g)"/>
            <text x="200" y="94" text-anchor="middle" font-size="8" fill="var(--warn)">역전파 — 범위 안에서 STE 적용</text>

            <line x1="24" y1="110" x2="674" y2="110" stroke="var(--rule)" stroke-width="1"/>

            <text x="24" y="130" font-size="9.5" letter-spacing="1.2" fill="var(--accent)">배포 예시 — 정수 커널로 변환된 경우</text>

            <rect x="24" y="144" width="60" height="26" fill="var(--accent)" opacity="0.35" stroke="var(--accent-line)" stroke-width="1.1"/>
            <text x="54" y="161" text-anchor="middle" font-size="8" fill="var(--ink)">INT8</text>
            <path d="M88 157 L112 157" stroke="var(--accent-line)" stroke-width="1.3" marker-end="url(#qa-a)"/>
            <rect x="116" y="144" width="84" height="26" fill="var(--accent)" opacity="0.35" stroke="var(--accent-line)" stroke-width="1.1"/>
            <text x="158" y="161" text-anchor="middle" font-size="8" fill="var(--ink)">정수 곱셈</text>
            <path d="M204 157 L228 157" stroke="var(--accent-line)" stroke-width="1.3" marker-end="url(#qa-a)"/>
            <rect x="232" y="144" width="80" height="26" fill="var(--accent)" opacity="0.35" stroke="var(--accent-line)" stroke-width="1.1"/>
            <text x="272" y="161" text-anchor="middle" font-size="8" fill="var(--ink)">INT32 누산</text>

            <text x="340" y="155" font-size="8" fill="var(--accent)">변환 후 실제 정밀도와</text>
            <text x="340" y="167" font-size="8" fill="var(--ink-faint)">누산기 동작을 확인한다</text>

            <line x1="24" y1="186" x2="674" y2="186" stroke="var(--rule)" stroke-width="1"/>
            <text x="24" y="206" font-size="8.5" fill="var(--ink-soft)">핵심: 학습과 배포의 <tspan fill="var(--accent)">수치 동작이 일치</tspan>해야 한다 — 경계값과 포화값으로 확인한다</text>
            <text x="24" y="222" font-size="8" fill="var(--warn)">런타임의 반올림 방식·연산자 융합까지 시뮬레이션이 따라가야 정확히 재현된다</text>
          </g>
        </svg>
      </div>
      <figcaption>
        <span class="tag">Fig. 1</span>
        가짜 양자화 노드는 <strong>양자화했다가 곧바로 되돌린다</strong>.
        값은 여전히 fp32 지만 <em>INT8 로 표현 가능한 값만</em> 남으므로,
        모델은 그 제약 아래에서 최선을 찾도록 학습된다.
        배포 후에는 <a href="mobile-runtime.html">런타임</a>에서 실제 정수 커널이 선택됐는지 확인한다.
      </figcaption>
    </figure>

    <p>
      <strong>제품 검증안.</strong> 동일한 카메라 프레임을 가짜 양자화 모델, 내보낸 그래프, NPU에 순서대로 넣는다.
      첫 불일치가 생기는 층에서 채널 축, 스케일, 영점, 포화 비율을 확인한다.
      합성곱과 BN을 합쳤다면 <a href="structural-reparameterization.html">융합 후 가중치</a>를 기준으로 비교한다.
      야간 영상에서만 오차가 크다면 조명별로 검출 재현율과 오탐 수를 나눠 본다.
    </p>
  </section>

  <section>
    <h2><span class="n">04</span>스케일도 학습한다</h2>
    <p>
      <a href="https://openreview.net/pdf?id=rkgO66VKDS">LSQ (ICLR 2020, 식 1–5)</a>는
      손실을 줄이는 방향으로 양자화 간격 s를 학습한다. 간격을 줄이면 작은 값은 세밀하게 표현하지만
      큰 값이 더 쉽게 잘린다. 이 논문의 b비트 가중치는 [−2<sup>b−1</sup>, 2<sup>b−1</sup>−1],
      부호 없는 활성값은 [0, 2<sup>b</sup>−1]을 사용한다. 4비트라면 각각 [−8, 7]과 [0, 15]다.
    </p>
    <div class="eq">
      <span class="cap">LSQ의 근사 기울기 · 아래와 위 정수 한계를 l, u로 표기</span>
      <div class="line">r = x/s　·　x̂ = s round(clip(r, l, u))</div>
      <div class="line">l &lt; r &lt; u　→　∂x̂/∂x ≈ 1,　∂x̂/∂s ≈ round(r) − r</div>
      <div class="line">r ≤ l 또는 r ≥ u　→　∂x̂/∂x ≈ 0,　∂x̂/∂s ≈ l 또는 u</div>
    </div>
    <p>
      <strong>설명용 계산.</strong> 4비트 가중치에 s = 0.25를 쓴다.
      x = 0.5625면 r = 2.25라서 복원값은 0.5, 스케일에 대한 기울기는 −0.25다.
      x = 2면 r = 8이 7로 잘려 복원값은 1.75다. 이때 입력 기울기는 0이지만
      스케일 기울기는 7이다. 포화된 값도 표현 범위를 바꾸는 학습 신호를 줄 수 있다.
    </p>
    <p>
      실제 업데이트에는 위 기울기에 상류 기울기 ∂L/∂x̂를 곱해 합산한다.
      논문은 한 층의 가중치 N개가 간격을 공유할 때 그 합에 1/√(N·u)를 곱해 업데이트 크기를 조절한다.
    </p>
  </section>

  <section>
    <h2><span class="n">05</span>실무에서의 QAT</h2>
    <p>
      <strong>논문 조건.</strong> LSQ의 ImageNet 실험은 같은 구조로 학습한 부동소수점 모델을 미세조정했다.
      8비트는 1에폭, 2·3·4비트는 90에폭을 사용했고 첫 층과 마지막 층은 8비트로 유지했다.
      필요한 기간은 정밀도와 초기 모델에 따라 검증해야 한다.
    </p>
    <div class="scroller">
      <table class="data">
        <thead><tr><th>방법</th><th>바꾸는 대상</th><th>먼저 확인할 것</th></tr></thead>
        <tbody>
          <tr><td>통계 기반 PTQ</td><td>스케일·영점</td><td>보정 입력의 대표성</td></tr>
          <tr><td>재구성 기반 PTQ</td><td>층·블록별 반올림이나 스케일</td><td>보정 세트 밖의 오차</td></tr>
          <tr><td>LSQ 방식 QAT</td><td>가중치와 양자화 간격</td><td>과제 손실과 배포 후 품질</td></tr>
        </tbody>
      </table>
    </div>
    <p>
      <strong>PTQ에서도 최적화를 할 수 있다.</strong> AdaRound는 반올림 방향을,
      BRECQ는 블록 출력의 재구성을 다룬다.
      <a href="https://openaccess.thecvf.com/content/CVPR2026/papers/Hwang_LS-ViT_Least-Squares_Hessian_Based_Block_Reconstruction_for_Low-Bit_Post-Training_Quantization_of_Vision_Transformers_CVPR_2026_paper.pdf">LS-ViT (CVPR 2026, 표 1)</a>는
      여러 보정 입력에서 블록 출력 변화와 기울기의 관계를 최소제곱으로 근사해 어떤 오차에 더 큰 비용을 줄지 정한다.
      <a href="https://github.com/hhh7748/LS-ViT">저자 구현</a>의 <code>utils/block_recon.py</code>에서 확인할 수 있다.
    </p>
    <div class="note">
      <b>논문 결과 · ImageNet-1K, DeiT-S, 가중치와 활성값 각각 3비트.</b>
      보정 이미지 1,024장, 배치 32, 최적화 20,000회 조건에서 재구성 지표만 바꾼
      FIMA-Q*와 LS-ViT의 Top-1은 각각 69.13%와 69.41%였다. 차이는 0.28%p다.
      두 방법 모두 PTQ다. 이 수치로 QAT의 개선 폭이나 모바일 장치의 지연을 추정할 수 없다.
    </div>
  </section>
"""

READING = [
    "Jacob et al., <em>Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference</em> (arXiv:1712.05877) — 가짜 양자화와 QAT 의 표준 형식.",
    "Bengio et al., <em>Estimating or Propagating Gradients Through Stochastic Neurons for Conditional Computation</em> (프리프린트, arXiv:1308.3432) — STE 의 출처.",
    "Esser et al., <em>Learned Step Size Quantization</em> (arXiv:1902.08153) — 스케일을 학습 파라미터로.",
    "Nagel et al., <em>Up or Down? Adaptive Rounding for Post-Training Quantization</em> (arXiv:2004.10568) — AdaRound. PTQ 와 QAT 사이의 절충.",
    "Li et al., <em>BRECQ: Pushing the Limit of Post-Training Quantization by Block Reconstruction</em> (arXiv:2102.05426) — 블록 단위 재구성.",
    "Nagel et al., <em>A White Paper on Neural Network Quantization</em> (백서·프리프린트, arXiv:2106.08295) — PTQ·QAT 선택 기준 정리.",
]

write(
    "qat.html",
    title="QAT — 깎일 것을 알고 자라게 하기",
    eyebrow="On-Device · Quantization-Aware Training · 2017–2026",
    h1="QAT",
    subtitle="깎일 것을 알고 자라게 하기 — 학습에 양자화를 넣는다",
    dek=(
        "정수 모델에서 사라진 정확도를 학습으로 되찾을 수 있을까? "
        "QAT는 순전파에서 반올림과 포화를 흉내 내고 역전파에서는 근사 기울기를 쓴다. "
        "<strong>값이 잘려도 양자화 간격은 학습할 수 있는 이유</strong>를 계산해 본다."
    ),
    spec=[
        ("PTQ 와 차이", "양자화를 알고 학습"),
        ("핵심 트릭", "STE (순전파≠역전파)"),
        ("학습 방식", "가짜 양자화 (fp32 로)"),
        ("발전", "스케일도 학습 대상"),
        ("전제", "학습·배포 수치 일치"),
    ],
    body=BODY,
    reading=READING,
    light=LIGHT,
    dark=DARK,
    date="2026-12-14",
)
