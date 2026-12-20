#!/usr/bin/env python3
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build import write

LIGHT = dict(paper="#eff0f2", panel="#e5e6ea", ink="#14161c", **{
    "ink-soft": "#4d505c", "ink-faint": "#7c808c", "rule": "#cfd1d8",
    "rule-strong": "#abadb6", "accent": "#5a3a94", "accent-fill": "#e4dcf3",
    "accent-line": "#7c5cba", "muted": "#84878e", "muted-fill": "#dfe0e4", "warn": "#a04628",
})
DARK = dict(paper="#101116", panel="#18191f", ink="#e6e7ee", **{
    "ink-soft": "#a3a5b2", "ink-faint": "#757885", "rule": "#212228", "rule-strong": "#383a48",
    "accent": "#ad93ec", "accent-fill": "#1e1834", "accent-line": "#7761b8",
    "muted": "#868892", "muted-fill": "#1a1b21", "warn": "#e0865e",
})

BODY = r"""
  <section>
    <h2><span class="n">01</span>정답만 가르치면 잃는 것</h2>
    <p>
      작은 모델을 만드는 가장 단순한 방법은 작은 모델을 처음부터 학습시키는 것이다.
      같은 데이터로 학습해도 큰 모델과 성능 차이가 날 수 있다.
      지식 증류의 물음은 여기서 나온다 — <em>이미 학습된 큰 모델의 판단을 옮겨 담을 수는 없나.</em>
    </p>
    <p>
      열쇠는 <strong>큰 모델이 내놓는 확률 분포</strong>에 있다.
      개 이미지를 분류할 때 정답 라벨은 <code>[개=1, 고양이=0, 자동차=0]</code>이지만,
      학습된 모델은 <code>[개=0.9, 고양이=0.09, 자동차=0.01]</code> 같은 값을 낸다.
    </p>
    <p>
      이 차이가 중요하다. "고양이일 확률이 자동차보다 9배 높다"는 정보는
      <strong>정답 라벨에는 없는 것</strong>이다. 클래스들이 서로 얼마나 닮았는지,
      즉 모델이 학습한 <em>구조</em>가 거기 담겨 있다.
      Hinton은 이를 <strong>암흑 지식</strong>이라 불렀다.
    </p>
    <div class="note">
      <b>정답 라벨은 정보량이 적다.</b> one-hot 벡터는 "이것이 정답"이라고만 말하고
      나머지 클래스에 대해서는 전부 똑같이 "아니다"라고 한다.
      교사 모델의 출력은 <em>오답들 사이의 순위와 확률비</em>까지 알려주므로,
      학생이 정답 외의 클래스에도 얼마나 확률을 배정할지 배울 수 있다.
    </div>
  </section>

  <section>
    <h2><span class="n">02</span>온도 — 작은 확률을 들여다보기</h2>
    <p>
      <strong>설명용 계산.</strong> 이번에는 교사가 개에 0.999, 고양이에 0.0009, 자동차에 0.0001을
      배정했다고 하자. 두 오답의 확률비는 여전히 9지만 오답 전체에 배정된 확률은 0.001에 불과하다.
    </p>
    <p>
      해법이 <strong>온도</strong>다. softmax에 들어가기 전 로짓을 <code>T</code>로 나눈다.
    </p>
    <div class="eq">
      <span class="cap">온도가 붙은 softmax — 분포를 부드럽게 편다</span>
      <div class="line">p<sub>i</sub> = exp( z<sub>i</sub> / T ) / Σ<sub>j</sub> exp( z<sub>j</sub> / T )</div>
      <div class="line">T = 1&nbsp;&nbsp; 원래 분포&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;[0.999, 0.0009, 0.0001]</div>
      <div class="line">T = 4&nbsp;&nbsp; 부드러워짐&nbsp;&nbsp;&nbsp;&nbsp;[0.7854, 0.1361, 0.0786]</div>
      <div class="line">T → ∞&nbsp; 균등분포에 수렴</div>
    </div>
    <p>
      원래 확률을 각각 1/T제곱한 뒤 다시 합이 1이 되도록 나누면 같은 결과를 얻는다.
      T = 4에서 오답의 합은 약 0.2146으로 커지지만 고양이와 자동차의 확률비는
      9<sup>1/4</sup> ≈ 1.732로 <strong>작아진다</strong>. 각 항을 반올림해 표시하면 합이 1과 조금 다를 수 있다.
      학생과 교사 <strong>양쪽에 같은 온도</strong>를 적용해 비교한다.
    </p>
    <div class="eq">
      <span class="cap">증류 손실 — 두 항의 가중합</span>
      <div class="line">L = α · T² · KL( p<sup>T</sup><sub>교사</sub> ‖ p<sup>T</sup><sub>학생</sub> ) + (1−α) · CE( y, p<sub>학생</sub> )</div>
      <div class="line">∂KL/∂zᵢ = (pᵀ학생,ᵢ − pᵀ교사,ᵢ) / T</div>
    </div>
    <p>
      여기서 zᵢ는 온도로 나누기 전 학생 로짓이다. 정답 항은 T = 1에서 계산한다.
      <a href="https://arxiv.org/pdf/1503.02531">Hinton 등 식 (2)–(4)</a>에서
      로짓 크기에 비해 T가 충분히 크면 두 확률의 차이도 대략 1/T에 비례한다.
      따라서 KL 기울기는 대략 1/T²로 작아진다. T²은 이 효과를 보정한다.
      모든 온도에서 기울기 크기가 같아진다는 보장은 없다.
    </p>
    <div class="note">
      <b>구현 확인.</b> <a href="https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.kl_div.html">PyTorch의 kl_div</a>는
      첫 인수에 학생 로그 확률, 두 번째에 교사 확률을 받는다. 아래는 [배치, 클래스] 분류용이다.
      기본 mean은 클래스 수로도 나누므로 배치 평균 KL을 원할 때는 batchmean을 쓴다.
    </div>
    <pre class="eq" style="white-space:pre-wrap;overflow-wrap:anywhere">import torch.nn.functional as F

def kd_loss(student, teacher, labels, t=4.0, alpha=0.5):
    log_q = F.log_softmax(student / t, dim=-1)
    p = F.softmax(teacher.detach() / t, dim=-1)
    kl = F.kl_div(log_q, p, reduction="batchmean")
    ce = F.cross_entropy(student, labels)
    return alpha * t**2 * kl + (1 - alpha) * ce</pre>
    <p>
      <a href="https://arxiv.org/pdf/2203.08679">DKD (CVPR 2022, 식 6)</a>는 같은 온도에서
      KL을 정답 대 나머지의 이진 KL과, 오답끼리 다시 정규화한 조건부 KL로 분해한다.
      원래 KL에서 두 번째 항의 계수는 1 − p교사(정답)이다. 위 예제에서 이 계수가 0.001에서
      약 0.2146으로 바뀐다. DKD는 두 항에 서로 독립적인 가중치를 준다.
    </p>
  </section>

  <section>
    <h2><span class="n">03</span>무엇을 옮길 것인가 — 세 갈래</h2>
    <p>
      출력 분포만 옮기는 것이 전부가 아니다. 증류는 <strong>무엇을 맞추게 하느냐</strong>에 따라 갈린다.
    </p>

    <div class="scroller">
      <table class="data">
        <thead>
          <tr><th>종류</th><th>맞추는 대상</th><th>특징</th></tr>
        </thead>
        <tbody>
          <tr><td>응답 기반</td><td>최종 출력 분포</td><td class="hi">구조가 달라도 가능</td></tr>
          <tr><td>특징 기반</td><td>중간 층의 표현</td><td>더 강한 신호 · 층 대응 필요</td></tr>
          <tr><td>관계 기반</td><td class="hi">표본 사이의 관계</td><td>차원이 달라도 됨</td></tr>
        </tbody>
      </table>
    </div>
    <p>
      <strong>응답 기반.</strong> 위 KL을 계산하려면 같은 클래스 순서로 정렬한 두 분포가 필요하다.
      API가 최상위 클래스 이름만 반환하면 나머지 확률이나 온도를 바꾼 전체 분포를 복원할 수 없다.
    </p>
    <p>
      <strong>특징 기반.</strong> 대응하는 층을 고르고 필요하면 1×1 투영으로 채널 수를 맞춘다.
      <a href="https://pubmed.ncbi.nlm.nih.gov/42308071/">Lin 등 (IEEE TPAMI, 2026년 10월호)</a>은
      같은 위치에서도 교사와 학생의 수용 영역이 달라 주변 문맥이 어긋날 수 있다고 지적한다.
      예를 들어 상품 전체를 보는 교사와 포장 글자만 보는 학생은 특징맵 모양이 같아도 다른 정보를 담을 수 있다.
    </p>
    <p>
      <strong>관계 기반</strong>은 발상이 다르다. 개별 표현이 아니라
      <em>표본 A와 표본 B가 표현 공간에서 얼마나 떨어져 있는가</em>를 맞추게 한다.
      절대 위치가 아니라 상대 구조를 옮기므로 차원 불일치 문제가 사라진다.
    </p>
    <div class="note">
      <b>논문 결과 · <a href="https://arxiv.org/pdf/1910.01108">DistilBERT 표 1·3</a>.</b>
      BERT-base와 비교하면 파라미터는 1억 1천만 개에서 6,600만 개로 40% 줄었다.
      GLUE 9과제 평균은 79.5에서 77.0으로 2.5점 낮아졌다. 논문의 97%는 두 점수의 비율(약 96.86%)이다.
      CPU, 배치 1에서 STS-B 전체를 처리한 시간은 668초에서 410초로 약 38.62% 줄었다.
      같은 작업량의 처리율은 약 1.63배다. 표에 CPU 모델·정밀도·전후처리 범위는 명시되지 않아
      이 결과로 다른 장치의 단일 입력 지연을 추정할 수 없다.
    </div>
  </section>

  <section>
    <h2><span class="n">04</span>왜 잘 되는가 — 그리고 언제 안 되는가</h2>
    <p>
      정답 라벨과 교사가 서로 다른 방향으로 학생을 이끌 수도 있다.
      <a href="https://openaccess.thecvf.com/content/ICCV2025/papers/Sun_Knowledge_Distillation_with_Refined_Logits_ICCV_2025_paper.pdf">RLD (ICCV 2025)</a>는
      교사가 틀렸을 때 생기는 손실 간 충돌을 줄이기 위해 라벨로 교사 로짓을 조정한다.
      라벨 자체가 틀렸다면 먼저 표본을 재검토해야 한다.
    </p>

    <figure>
      <div class="plate">
        <svg viewBox="0 0 700 224" role="img" aria-label="정답 라벨과 교사 모델 출력의 정보량 비교. one-hot 라벨은 정답 하나만 표시하고 나머지를 모두 0으로 두지만, 교사의 부드러운 분포는 오답들 사이의 순위와 확률비까지 담아 클래스 간 유사 구조를 전달한다.">
          <g font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">
            <defs>
              <marker id="kd-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                <path d="M 0 0 L 10 5 L 0 10 z" fill="var(--accent-line)"/>
              </marker>
            </defs>

            <text x="26" y="20" font-size="10" letter-spacing="1.2" fill="var(--muted)">정답 라벨 (one-hot)</text>

            <g>
              <rect x="30" y="36" width="30" height="76" fill="var(--muted-fill)" stroke="var(--rule)" stroke-width="0.8"/>
              <rect x="30" y="36" width="30" height="76" fill="var(--warn)" opacity="0.5"/>
              <text x="45" y="126" text-anchor="middle" font-size="8" fill="var(--ink-soft)">개</text>
              <text x="45" y="30" text-anchor="middle" font-size="8" fill="var(--warn)">1.0</text>

              <rect x="68" y="36" width="30" height="76" fill="var(--muted-fill)" stroke="var(--rule)" stroke-width="0.8"/>
              <text x="83" y="126" text-anchor="middle" font-size="8" fill="var(--ink-faint)">고양이</text>
              <text x="83" y="30" text-anchor="middle" font-size="8" fill="var(--ink-faint)">0</text>

              <rect x="106" y="36" width="30" height="76" fill="var(--muted-fill)" stroke="var(--rule)" stroke-width="0.8"/>
              <text x="121" y="126" text-anchor="middle" font-size="8" fill="var(--ink-faint)">자동차</text>
              <text x="121" y="30" text-anchor="middle" font-size="8" fill="var(--ink-faint)">0</text>
            </g>

            <text x="26" y="152" font-size="8.5" fill="var(--warn)">고양이와 자동차가 똑같이 "아니다"</text>
            <text x="26" y="166" font-size="8.5" fill="var(--ink-faint)">클래스 간 관계 정보가 없다</text>

            <line x1="182" y1="26" x2="182" y2="212" stroke="var(--rule)" stroke-width="1"/>

            <text x="208" y="20" font-size="10" letter-spacing="1.2" fill="var(--accent)">교사 출력 (T = 4)</text>

            <g>
              <rect x="212" y="36" width="30" height="76" fill="var(--muted-fill)" stroke="var(--rule)" stroke-width="0.8"/>
              <rect x="212" y="52.311" width="30" height="59.689" fill="var(--accent)" opacity="0.6"/>
              <text x="227" y="126" text-anchor="middle" font-size="8" fill="var(--ink-soft)">개</text>
              <text x="227" y="49" text-anchor="middle" font-size="8" fill="var(--accent)">0.7854</text>

              <rect x="250" y="36" width="30" height="76" fill="var(--muted-fill)" stroke="var(--rule)" stroke-width="0.8"/>
              <rect x="250" y="101.659" width="30" height="10.341" fill="var(--accent)" opacity="0.6"/>
              <text x="265" y="126" text-anchor="middle" font-size="8" fill="var(--ink-soft)">고양이</text>
              <text x="265" y="92" text-anchor="middle" font-size="8" fill="var(--accent)">0.1361</text>

              <rect x="288" y="36" width="30" height="76" fill="var(--muted-fill)" stroke="var(--rule)" stroke-width="0.8"/>
              <rect x="288" y="106.030" width="30" height="5.970" fill="var(--accent)" opacity="0.6"/>
              <text x="303" y="126" text-anchor="middle" font-size="8" fill="var(--ink-soft)">자동차</text>
              <text x="303" y="101" text-anchor="middle" font-size="8" fill="var(--accent)">0.0786</text>
            </g>

            <text x="208" y="152" font-size="8.5" fill="var(--accent)">고양이 / 자동차 확률비 ≈ 1.732</text>
            <text x="208" y="166" font-size="8.5" fill="var(--ink-faint)">→ 정답에 없던 구조 정보 (암흑 지식)</text>

            <line x1="360" y1="26" x2="360" y2="212" stroke="var(--rule)" stroke-width="1"/>

            <text x="386" y="20" font-size="10" letter-spacing="1.2" fill="var(--ink-soft)">증류 구조</text>

            <rect x="386" y="36" width="96" height="34" fill="var(--muted-fill)" stroke="var(--rule-strong)" stroke-width="1.3"/>
            <text x="434" y="52" text-anchor="middle" font-size="9" fill="var(--ink-soft)">교사 (큰 모델)</text>
            <text x="434" y="64" text-anchor="middle" font-size="8" fill="var(--ink-faint)">얼림 ❄</text>

            <path d="M434 74 L434 96" stroke="var(--accent-line)" stroke-width="1.4" marker-end="url(#kd-a)"/>
            <text x="444" y="90" font-size="8" fill="var(--accent)">부드러운 목표</text>

            <rect x="386" y="100" width="96" height="34" fill="var(--accent-fill)" stroke="var(--accent-line)" stroke-width="1.6"/>
            <text x="434" y="116" text-anchor="middle" font-size="9" fill="var(--accent)">학생 (작은 모델)</text>
            <text x="434" y="128" text-anchor="middle" font-size="8" fill="var(--accent)">학습</text>

            <rect x="506" y="100" width="80" height="34" fill="var(--muted-fill)" stroke="var(--rule-strong)" stroke-width="1.2"/>
            <text x="546" y="121" text-anchor="middle" font-size="8.5" fill="var(--ink-soft)">정답 라벨</text>
            <path d="M502 117 L490 117" stroke="var(--rule-strong)" stroke-width="1.2" marker-end="url(#kd-a)"/>

            <text x="386" y="160" font-size="8.5" fill="var(--ink-soft)">L = α·T²·KL(교사‖학생) + (1−α)·CE(정답)</text>
            <text x="386" y="178" font-size="8.5" fill="var(--ink-faint)">이 예제는 교사 가중치를 고정한다.</text>
            <text x="386" y="192" font-size="8.5" fill="var(--warn)">교사의 오답이 전해질 수 있다</text>
            <text x="386" y="206" font-size="8.5" fill="var(--ink-faint)">교사 오답군에서 학생을 따로 평가한다</text>
          </g>
        </svg>
      </div>
      <figcaption>
        <span class="tag">Fig. 1</span>
        T = 4의 확률을 같은 축에 표시했다. 1.732는 이 사진에 대해 교사가 부여한 두 확률의 비다.
        클래스 간 임베딩 거리는 이 값으로 결정되지 않는다.
      </figcaption>
    </figure>
    <p>
      <strong>제품 적용 가설.</strong> <a href="repvit.html">RepViT</a> 같은 학생 모델을
      같은 초기값·증강·학습 횟수로 정답만 사용한 경우와 증류한 경우로 나눠 본다.
      고정 교사를 평가 모드로 놓고 같은 크롭을 입력한다. 검증 세트를 교사 정답군과 오답군으로 나눠
      각각의 표본 수, 학생 정확도, 교사와 같은 오답을 낸 비율을 기록한다.
      마지막 비율의 분모는 교사가 틀린 표본 수다. 최종 INT8 모델에서도 혼동 품목별 재현율을 확인한다.
    </p>
  </section>

  <section>
    <h2><span class="n">05</span>생성 모델에서는 무엇을 옮길까?</h2>
    <p>
      대형 언어모델에서는 증류의 의미가 조금 달라졌다.
      어휘가 수만 개라 전체 확률 분포를 다루는 비용이 크고,
      무엇보다 <strong>교사가 API 뒤에 있어</strong> 로짓을 못 받는 경우가 많다.
    </p>
    <p>
      교사가 생성한 답변으로 학생을 지도 미세조정하면 생성된 토큰을 정답으로 삼게 된다.
      <a href="https://arxiv.org/abs/2305.02301">Distilling Step-by-Step!</a>은
      라벨 예측과 교사가 생성한 근거 설명을 별도 과제로 학습한다.
      설명의 문체가 비슷해져도 정답률과 근거의 타당성은 따로 검증해야 한다.
    </p>
    <p>
      <strong>확산 모델에서는 학생 크기와 샘플링 단계 수를 구분한다.</strong>
      <a href="https://openaccess.thecvf.com/content/CVPR2026/papers/Han_LIFT_and_PLACE_A_Simple_Stable_and_Effective_Knowledge_Distillation_CVPR_2026_paper.pdf">LIFT와 PLACE (CVPR 2026)</a>는
      작은 학생이 큰 교사의 잡음 제거 출력을 따라가도록 먼저 전체적인 관계를 맞춘 뒤 잔차를 줄이고,
      공간별 오차에 따라 지도 신호를 조정한다. 모델을 작게 만드는 것만으로 필요한 샘플링 횟수까지 정해지지는 않는다.
    </p>
  </section>
"""

READING = [
    'Lin et al., <a href="https://doi.org/10.1109/TPAMI.2026.3704741"><em>Looking Broader for Knowledge Distillation via Receptive-Field Alignment</em></a> (IEEE TPAMI, 2026) — 수용 영역과 특징 정렬.',
    "Zhao et al., <em>Decoupled Knowledge Distillation</em> (CVPR 2022, arXiv:2203.08679) — 정답과 오답 분포의 분리.",
    "Sun et al., <em>Knowledge Distillation with Refined Logits</em> (ICCV 2025, arXiv:2408.07703) — 교사 오답과 라벨의 충돌.",
    "Han et al., <em>LIFT and PLACE</em> (CVPR 2026, arXiv:2605.19729) — 경량 확산 모델 증류.",
    "Hinton et al., <em>Distilling the Knowledge in a Neural Network</em> (NIPS 2014 워크숍, arXiv:1503.02531) — 원 논문. 온도와 암흑 지식.",
    "Sanh et al., <em>DistilBERT, a distilled version of BERT</em> (NeurIPS 2019 워크숍, arXiv:1910.01108) — GLUE 평균과 CPU 처리 시간.",
    "Romero et al., <em>FitNets: Hints for Thin Deep Nets</em> (arXiv:1412.6550) — 중간 층 특징 증류.",
    "Park et al., <em>Relational Knowledge Distillation</em> (arXiv:1904.05068) — 표본 간 관계를 옮기는 방식.",
    "Mirzadeh et al., <em>Improved Knowledge Distillation via Teacher Assistant</em> (arXiv:1902.03393) — 용량 격차 문제와 조교 모델.",
    "Hsieh et al., <em>Distilling Step-by-Step!</em> (arXiv:2305.02301) — 추론 과정까지 증류.",
]

write(
    "knowledge-distillation.html",
    title="Knowledge Distillation — 큰 모델의 판단을 옮겨 담다",
    eyebrow="Inference · Model Compression · 2015–2026",
    h1="Knowledge Distillation",
    subtitle="큰 모델의 판단을 옮겨 담다 — 정답보다 풍부한 신호",
    dek=(
        "교사가 고양이와 자동차에 배정한 확률의 비가 9에서 1.732로 줄어도, 두 오답에 배정한 확률의 합은 커질 수 있다. "
        "<strong>온도와 손실 가중치</strong>가 학생의 학습 신호를 어떻게 바꾸는지 계산한다."
    ),
    spec=[
        ("옮기는 것", "확률 분포 (구조)"),
        ("핵심 장치", "온도 T"),
        ("보정", "KL 항에 T² 곱"),
        ("실패 조건", "용량 격차 과대"),
        ("LLM 실무", "출력 텍스트 SFT"),
    ],
    body=BODY,
    reading=READING,
    light=LIGHT,
    dark=DARK,
    date="2026-12-21",
)
