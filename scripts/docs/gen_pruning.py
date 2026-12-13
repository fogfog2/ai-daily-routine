#!/usr/bin/env python3
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build import write

LIGHT = dict(paper="#f0f0ef", panel="#e6e6e4", ink="#18181a", **{
    "ink-soft": "#515259", "ink-faint": "#808289", "rule": "#d2d2d3",
    "rule-strong": "#aeaeb0", "accent": "#00646b", "accent-fill": "#d4e9eb",
    "accent-line": "#238a92", "muted": "#85868a", "muted-fill": "#dfdfe1", "warn": "#a04628",
})
DARK = dict(paper="#111213", panel="#191a1c", ink="#e7e8ea", **{
    "ink-soft": "#a4a6ab", "ink-faint": "#777980", "rule": "#222325", "rule-strong": "#383a3d",
    "accent": "#48c3cb", "accent-fill": "#0d2a2d", "accent-line": "#2b868d",
    "muted": "#87898f", "muted-fill": "#1b1c1f", "warn": "#e0865e",
})

BODY = r"""
  <section>
    <h2><span class="n">01</span>어떤 수가 줄었는가</h2>
    <p>
      필터의 절반을 0으로 바꾼 뒤에도 모델 파일과 지연이 그대로일 수 있다.
      먼저 <strong>0이 아닌 가중치 수, 저장 바이트, 실제 실행 시간</strong>을 따로 세자.
      밀집 텐서에 마스크만 곱하면 첫 번째 수만 줄어든다.
    </p>
    <p>
      <strong>논문 결과.</strong> <a href="https://arxiv.org/abs/1506.02626">Han 등</a>은
      ImageNet에서 AlexNet을 학습하고 작은 연결을 제거한 다음 남은 가중치를 재학습했다.
      이 조건에서 정확도 손실 없이 파라미터 수를 6,100만 개에서 670만 개로 줄였다고 보고했다.
      이 비율을 다른 백본의 안전한 제거율로 쓸 근거는 없다.
    </p>
    <p>
      <strong>복권 가설</strong>은 원래 초기값에서 다시 학습하면 밀집 모델에 필적할 수 있는
      부분망이 존재한다는 가설이다. 학습을 끝낸 모델에서 임의의 연결을 바로 지워도 된다는 뜻은 아니다.
    </p>
    <div class="note">
      <b>양자화와 함께 쓴다면</b> <a href="qat.html">양자화</a>는 값 하나의 비트 수를,
      가지치기는 남길 연결을 바꾼다. 두 변환을 적용한 뒤 정확도와 실행 커널을 다시 확인한다.
    </div>
  </section>

  <section>
    <h2><span class="n">02</span>무엇을 기준으로 자를 것인가</h2>
    <p>
      가장 단순한 기준은 <strong>크기</strong>다. 절댓값이 작은 순서로 잘라낸다.
      값싸고 놀랍도록 잘 작동해서 오랫동안 기본값이었다.
    </p>
    <p>
      더 원리적인 기준은 <em>"이 가중치를 없애면 손실이 얼마나 오르는가"</em>다.
      손실을 2차까지 전개하면 헤시안이 등장한다.
    </p>
    <div class="eq">
      <span class="cap">정지점에서의 2차 근사 · 가중치 i를 0으로 만들 때</span>
      <div class="line">다른 값 고정 (OBD)　ΔL ≈ Hᵢᵢ wᵢ² / 2</div>
      <div class="line">다른 값 보정 (OBS)　ΔL ≈ wᵢ² / (2 (H⁻¹)ᵢᵢ)</div>
    </div>
    <p>
      H는 손실의 헤시안이다. 첫 식은 i만 바꾸며, 둘째 식은 양의 정부호인 H를 가정하고
      나머지 좌표까지 움직여 2차 근사 손실을 최소화한다.
      <a href="https://proceedings.neurips.cc/paper/1992/file/303ed4c69846ab36c2904d3ba8573050-Paper.pdf">OBS 원문 식 (5)</a>에서
      사용하는 역행렬의 대각 원소는 일반적으로 대각 원소의 역수와 다르다.
    </p>
    <p>
      <strong>설명용 계산.</strong> H의 두 행이 (2, 1), (1, 2)이고 w₁ = 1이라 하자.
      w₁을 지우고 w₂를 고정하면 손실 증가 추정치는 1이다.
      w₂를 0.5만큼 늘리면 (H⁻¹)₁₁ = 2/3이므로 추정치는 0.75다.
      큰 모델에서는 전체 역행렬을 구하는 비용 때문에 층별로 근사하기도 한다.
    </p>
    <p>
      반면 <a href="https://arxiv.org/abs/2306.11695">Wanda</a>는 출력 행 i마다
      |Wᵢⱼ| · ‖X[:, j]‖₂가 작은 연결부터 지운다. X의 각 행은 보정 입력 하나다.
      자주 큰 값이 들어오는 채널은 가중치가 작아도 살아남을 수 있다.
    </p>
  </section>

  <section>
    <h2><span class="n">03</span>비정형 희소성의 함정</h2>
    <p>
      <strong>비정형 희소성</strong>은 0이 되는 위치에 규칙이 없다.
      밀집 커널에 그대로 넘기면 0을 포함해 같은 크기의 행렬을 곱한다.
      희소 커널이라면 0을 건너뛸 수 있지만 인덱스 읽기와 불규칙한 메모리 접근 비용이 생긴다.
      어느 희소도부터 이득인지는 텐서 모양, 자료형, 장치와 커널에 따라 달라진다.
    </p>

    <figure>
      <div class="plate">
        <svg viewBox="0 0 700 226" role="img" aria-label="왼쪽은 20칸 중 9칸에 값이 남은 비정형 예시, 가운데는 가로 네 칸마다 두 값이 남은 2:4 예시, 오른쪽은 다섯 채널 중 두 채널을 제거한 예시다.">
          <g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
            <text x="24" y="18" font-size="9.5" letter-spacing="1.2" fill="var(--warn)">비정형 — 0이 흩어져 있다</text>

            <g>
              <rect x="24" y="30" width="132" height="88" fill="var(--muted-fill)" stroke="var(--rule-strong)" stroke-width="1.1"/>
              <g fill="var(--accent)" opacity="0.7">
                <rect x="30" y="36" width="14" height="14"/><rect x="80" y="36" width="14" height="14"/>
                <rect x="130" y="36" width="14" height="14"/><rect x="55" y="58" width="14" height="14"/>
                <rect x="105" y="58" width="14" height="14"/><rect x="30" y="80" width="14" height="14"/>
                <rect x="80" y="80" width="14" height="14"/><rect x="55" y="80" width="14" height="14"/>
                <rect x="55" y="98" width="14" height="14"/>
              </g>
              <g stroke="var(--rule)" stroke-width="0.5" fill="none">
                <line x1="49" y1="30" x2="49" y2="118"/><line x1="74" y1="30" x2="74" y2="118"/>
                <line x1="99" y1="30" x2="99" y2="118"/><line x1="124" y1="30" x2="124" y2="118"/>
                <line x1="24" y1="52" x2="156" y2="52"/><line x1="24" y1="74" x2="156" y2="74"/>
                <line x1="24" y1="96" x2="156" y2="96"/>
              </g>
            </g>
            <text x="24" y="136" font-size="8.5" fill="var(--ink-faint)">20칸 중 11칸이 0 · 희소도 55%</text>
            <text x="24" y="156" font-size="8.5" fill="var(--warn)">밀집 커널은 0도 곱한다</text>
            <text x="24" y="170" font-size="8.5" fill="var(--warn)">희소 커널은 위치를 읽는다</text>
            <text x="24" y="190" font-size="8.5" fill="var(--ink-faint)">값과 인덱스의 크기를 더한다.</text>
            <text x="24" y="204" font-size="8.5" fill="var(--ink-faint)">손익분기점은 커널마다 다르다.</text>

            <line x1="196" y1="26" x2="196" y2="214" stroke="var(--rule)" stroke-width="1"/>

            <text x="220" y="18" font-size="9.5" letter-spacing="1.2" fill="var(--accent)">2:4 예시 — 가로 4칸씩 묶기</text>

            <g>
              <rect x="220" y="30" width="176" height="88" fill="var(--muted-fill)" stroke="var(--accent-line)" stroke-width="1.3"/>
              <g fill="var(--accent)" opacity="0.75">
                <rect x="224" y="34" width="18" height="14"/><rect x="268" y="34" width="18" height="14"/>
                <rect x="312" y="34" width="18" height="14"/><rect x="356" y="34" width="18" height="14"/>
                <rect x="246" y="56" width="18" height="14"/><rect x="290" y="56" width="18" height="14"/>
                <rect x="334" y="56" width="18" height="14"/><rect x="378" y="56" width="18" height="14"/>
                <rect x="224" y="78" width="18" height="14"/><rect x="268" y="78" width="18" height="14"/>
                <rect x="312" y="78" width="18" height="14"/><rect x="356" y="78" width="18" height="14"/>
                <rect x="246" y="100" width="18" height="14"/><rect x="290" y="100" width="18" height="14"/>
                <rect x="334" y="100" width="18" height="14"/><rect x="378" y="100" width="18" height="14"/>
              </g>
              <g stroke="var(--accent-line)" stroke-width="0.9" fill="none" opacity="0.55">
                <line x1="264" y1="30" x2="264" y2="118" opacity="0.25"/><line x1="308" y1="30" x2="308" y2="118" stroke-width="2.5"/>
                <line x1="352" y1="30" x2="352" y2="118" opacity="0.25"/>
              </g>
            </g>
            <text x="220" y="136" font-size="8.5" fill="var(--accent)">희소도 50% · 네 칸마다 두 값</text>
            <text x="220" y="156" font-size="8.5" fill="var(--accent)">FP16 예시 · 값 하나당 위치 2비트</text>
            <text x="220" y="170" font-size="8.5" fill="var(--accent)">지원 커널에서 압축 형식 사용</text>
            <text x="220" y="190" font-size="8.5" fill="var(--ink-faint)">Ampere 희소 행렬곱의 이론 한계는</text>
            <text x="220" y="204" font-size="8.5" fill="var(--ink-faint)">밀집 행렬곱 처리량의 2배다.</text>

            <line x1="430" y1="26" x2="430" y2="214" stroke="var(--rule)" stroke-width="1"/>

            <text x="454" y="18" font-size="9.5" letter-spacing="1.2" fill="var(--ink-soft)">구조적 가지치기 — 통째로</text>

            <g>
              <rect x="454" y="34" width="30" height="76" fill="var(--accent)" opacity="0.6" stroke="var(--rule-strong)" stroke-width="0.8"/>
              <rect x="490" y="34" width="30" height="76" fill="var(--warn)" opacity="0.25" stroke="var(--warn)" stroke-width="1.1" stroke-dasharray="3 2"/>
              <rect x="526" y="34" width="30" height="76" fill="var(--accent)" opacity="0.6" stroke="var(--rule-strong)" stroke-width="0.8"/>
              <rect x="562" y="34" width="30" height="76" fill="var(--warn)" opacity="0.25" stroke="var(--warn)" stroke-width="1.1" stroke-dasharray="3 2"/>
              <rect x="598" y="34" width="30" height="76" fill="var(--accent)" opacity="0.6" stroke="var(--rule-strong)" stroke-width="0.8"/>
            </g>
            <text x="505" y="126" text-anchor="middle" font-size="8" fill="var(--warn)">제거</text>
            <text x="577" y="126" text-anchor="middle" font-size="8" fill="var(--warn)">제거</text>

            <text x="454" y="156" font-size="8.5" fill="var(--accent)">✓ 행렬이 실제로 작아진다</text>
            <text x="454" y="170" font-size="8.5" fill="var(--accent)">채널 정렬과 커널 선택을 확인한다</text>
            <text x="454" y="190" font-size="8.5" fill="var(--warn)">정확도는 재학습 전후로 비교한다</text>
            <text x="454" y="204" font-size="8.5" fill="var(--ink-faint)">채널·헤드·층 단위로 자른다</text>
          </g>
        </svg>
      </div>
      <figcaption>
        <span class="tag">Fig. 1</span>
        색칠한 칸은 남긴 값이다. 왼쪽은 전체에서 빈칸이 절반을 넘지만,
        셋째 행의 첫 네 칸에는 세 값이 남아 있다. 열 수도 4의 배수가 아니다.
        가운데처럼 같은 축에서 네 칸씩 묶어야 2:4 여부를 판정할 수 있다.
      </figcaption>
    </figure>
  </section>

  <section>
    <h2><span class="n">04</span>네 개를 어느 방향으로 묶을까?</h2>
    <p>
      <strong>공식 명세.</strong> <a href="https://docs.nvidia.com/deeplearning/tensorrt/latest/inference-library/data-formats-tensors.html">TensorRT의 2:4 조건</a>은
      네 값마다 0이 <strong>최소 두 개</strong>다. 합성곱 가중치 [K, C, R, S]에서 C는 4의 배수여야 한다.
      출력 채널 k와 커널 위치 (r, s)를 고정한 뒤 입력 채널 C를 네 개씩 나눈다.
      상수 가중치를 쓰는 MatrixMultiply에서는 축소 축 K를 따라 검사한다.
    </p>
    <div class="eq">
      <span class="cap">설명용 계산 · 입력 채널 8개, 전체 희소도는 둘 다 50%</span>
      <div class="line">통과　[3, 0, 0, 1] [0, 2, 4, 0] → 비영 원소 2개와 2개</div>
      <div class="line">실패　[3, 2, 0, 1] [0, 0, 4, 0] → 비영 원소 3개와 1개</div>
    </div>
    <p>
      <strong>저장량 계산.</strong> <a href="https://docs.pytorch.org/docs/2.15/sparse.html">PyTorch 2.15의 FP16 반구조 희소 텐서</a>에서
      네 값의 64비트는 두 값 32비트와 위치 정보 2×2비트로 바뀐다.
      따라서 64×64 행렬의 값과 위치 정보는 8,192바이트에서 4,608바이트로 줄어든다.
      원래의 9/16(56.25%)이 남는다. 객체 관리 비용과 정렬 여유분은 제외했다.
    </p>
    <p>
      <strong>실행 확인.</strong> TensorRT 공식 로그 예시에는 희소 커널 후보 53개 중 실제 선택된 층이 22개다.
      FP16 또는 INT8에서 <code>kSPARSE_WEIGHTS</code>를 켜도 밀집 커널이 더 빠르면 그쪽을 고른다. Ampere의 이론상 2배는 해당 행렬곱의 최대 처리량을 말한다.
      다른 NPU에는 각 장치의 지원 조건을 적용한다.
    </p>
    <p>
      <strong>채널을 통째로 지울 때</strong>는 앞 합성곱의 출력, BN 계수, 다음 합성곱의 입력을 함께 줄인다.
      잔차 덧셈의 양쪽도 채널이 맞아야 한다.
      <a href="https://github.com/VainF/Torch-Pruning">DepGraph 저자 구현</a>에서는
      <code>get_pruning_group</code>으로 연결된 연산을 찾고 <code>check_pruning_group</code>으로
      채널을 전부 없애는 경우 등을 거른다.
      <a href="https://doi.org/10.1109/TPAMI.2025.3610113">ACLI (IEEE TPAMI, 2026년 1월호)</a>는
      어떤 필터를 지울지 정하기 위해 다음 층에 전달되는 절대 오차의 상한을 이용한다.
    </p>
    <p>
      <strong>제품 적용 가설.</strong> 카메라 검출기의 채널을 줄여도 정렬 패딩이 늘면 지연이 줄지 않을 수 있다.
      같은 장비·런타임에서 640×640, 배치 1, FP16을 고정하고 원본과 채널 축소본을 재컴파일한다.
      예열 후 장치 완료를 기다려 추론만의 지연과 전처리·복사·후처리를 포함한 지연을 각각 p50·p95로 비교한다.
      작은 물체 AP와 <a href="roofline.html">메모리 전송량</a>도 함께 기록한다.
    </p>
    <div class="note">
      <b>어텐션 헤드는 생각보다 많이 잘린다.</b> 학습된 트랜스포머에서
      상당수의 헤드를 제거해도 성능이 거의 유지된다는 분석이 여럿 나왔다.
      다수의 층에서 <em>헤드 하나만 남겨도</em> 큰 손실이 없는 경우가 보고됐다.
      다만 어떤 헤드가 중요한지는 층마다 다르고, 과제에 따라서도 달라진다.
    </div>
  </section>

  <section>
    <h2><span class="n">05</span>양자화와 같은 단위로 비교하기</h2>
    <p>
      <a href="https://proceedings.mlr.press/v202/frantar23a.html">SparseGPT (ICML 2023)</a>는
      GPT 계열에서 층별 재구성 오차를 줄이도록 남은 가중치를 보정하며 재학습 없이 50% 이상 희소화한 결과를 보고했다.
      Wanda는 남은 가중치를 보정하지 않는다. 두 방법 모두 실제 모델과 과제에서 품질을 다시 평가해야 한다.
    </p>
    <div class="scroller">
      <table class="data">
        <thead><tr><th>FP16 네 값 기준</th><th>값 저장량</th><th>추가로 세는 항목</th></tr></thead>
        <tbody>
          <tr><td>밀집 텐서에 0 두 개</td><td>64비트</td><td>마스크를 별도 보관하면 그 비용</td></tr>
          <tr><td>FP16 2:4 압축 예시</td><td>32비트</td><td>위치 4비트</td></tr>
          <tr><td>4비트 양자화</td><td>16비트</td><td>그룹별 스케일과 필요시 영점</td></tr>
        </tbody>
      </table>
    </div>
    <p>저장량은 같은 기준의 가중치로 계산한다. 속도는 실제 선택된 커널로, 품질은 같은 평가 데이터로 비교한다.</p>
  </section>
"""

READING = [
    "Han et al., <em>Learning both Weights and Connections for Efficient Neural Networks</em> (arXiv:1506.02626) — 크기 기반 가지치기의 표준 절차.",
    "Frankle &amp; Carbin, <em>The Lottery Ticket Hypothesis</em> (arXiv:1803.03635) — 왜 그렇게 많이 잘려도 되는가.",
    "Frantar &amp; Alistarh, <em>SparseGPT: Massive Language Models Can Be Accurately Pruned in One-Shot</em> (arXiv:2301.00774) — 재학습 없는 사후 가지치기.",
    "Sun et al., <em>A Simple and Effective Pruning Approach for Large Language Models</em> (arXiv:2306.11695) — Wanda. 가중치 × 활성값 기준.",
    '<a href="https://openaccess.thecvf.com/content/CVPR2023/papers/Fang_DepGraph_Towards_Any_Structural_Pruning_CVPR_2023_paper.pdf">Fang et al., DepGraph: Towards Any Structural Pruning</a> (CVPR 2023, arXiv:2301.12900) — 연산 간 의존성.',
    "Mishra et al., <em>Accelerating Sparse Deep Neural Networks</em> (프리프린트, arXiv:2104.08378) — 2:4 구조적 희소성과 하드웨어 지원.",
    "Michel et al., <em>Are Sixteen Heads Really Better than One?</em> (arXiv:1905.10650) — 어텐션 헤드의 중복성.",
]

write(
    "pruning-sparsity.html",
    title="Pruning & Sparsity — 쓰지 않는 연결을 잘라내다",
    eyebrow="Inference · Model Compression · 2015–2026",
    h1="Pruning &amp; Sparsity",
    subtitle="쓰지 않는 연결을 잘라내다 — 그런데 왜 빨라지지 않는가",
    dek=(
        "가중치 절반이 0인 두 행렬 중 하나만 희소 커널의 조건을 만족할 수 있다. "
        "<strong>어느 축에 0이 모였는지</strong> 확인하고 위치 정보까지 넣어 저장량을 계산한다. "
        "그다음 실제로 어떤 커널이 실행됐는지 살펴본다."
    ),
    spec=[
        ("제거 기준", "크기·곡률·입력"),
        ("2:4 조건", "네 값 중 0이 둘 이상"),
        ("FP16 압축 예시", "원본의 56.25%"),
        ("채널 제거", "연결된 층 함께 변경"),
        ("검증", "정확도·크기·지연"),
    ],
    body=BODY,
    reading=READING,
    light=LIGHT,
    dark=DARK,
    date="2026-12-14",
)
