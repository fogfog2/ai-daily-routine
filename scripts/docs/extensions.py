"""Keep additions to legacy HTML reproducible across navigation rebuilds."""
import re

DINO = """<section>
    <h2><span class="n">06</span>식품 검색에서 어떤 특징을 꺼낼까?</h2>
    <p><strong>실험 설계 예시.</strong> 같은 상품을 다른 날 찍은 사진으로 찾는다고 하자. 검출 상자의 여백과 이미지 정규화를 고정한다. <a href="https://github.com/facebookresearch/dinov2">DINOv2</a>의 전역 CLS 토큰과 패치 토큰 평균을 각각 L2 정규화해 두 기준선을 만든다. 레지스터 토큰은 공간 평균에서 제외한다.</p>
    <div class="eq"><span class="cap">0이 아닌 벡터 · 코사인 검색</span>
      <div class="line">u = f(x) / ‖f(x)‖₂</div><div class="line">u = (0.6, 0.8), v = (1, 0) → u·v = 0.6</div></div>
    <p>같은 촬영 세션의 연속 프레임을 질의와 갤러리 양쪽에 넣지 않는다. 전체 Recall@1과 가림·반사 조건별 Recall@1을 비교한다. 미등록 품목의 오수락은 <a href="similarity-threshold.html">별도 임계값 평가</a>로 본다.</p>
    <p>특징을 고정한 기준선부터 측정한 뒤 투영층만 학습한 버전, 상위 블록을 추가로 푼 버전을 비교한다. 경량 학생과 교사의 차원이 다르면 학습용 투영을 두거나 배치 내 쌍별 유사도를 맞춘다. 학습 중 학생을 따라가는 <a href="ema-weights.html">EMA 교사</a>와 고정된 사전학습 교사를 구분한다.</p>
    <div class="note"><b>배포 확인.</b> 학생을 INT8로 변환한 뒤 기존 갤러리와 새 갤러리에서 각각 검색한다. 벡터 차원이 같아도 좌표의 의미가 달라질 수 있다. 갤러리에는 모델과 전처리 버전을 같이 기록한다.</div>
  </section>"""

def extend(html, slug):
    if slug != "dino-self-distillation":
        return html
    html = html.replace('대개 <strong>백본을 얼려 두고 머리만 학습</strong>한다.', '한 가지 기준선은 <strong>백본을 고정하고 머리만 학습</strong>하는 것이다.')
    html = html.replace('디코더를 올린 구성이 그 예이고,', '디코더를 올린 것처럼 백본을 재사용할 수 있다.').replace('쪽도 같은 패턴을 쓴다.', '과제에서도 백본 활용 사례가 있다. 실제로 어느 층을 고정했는지는 학습 설정을 확인한다.')
    start, end = "<!-- dino-practice -->", "<!-- /dino-practice -->"
    html = re.sub(start + ".*?" + end + r"\s*", "", html, flags=re.S)
    if html.count("<footer>") != 1:
        raise ValueError("Missing DINO footer")
    return html.replace("<footer>", f"{start}\n  {DINO}\n  {end}\n\n  <footer>")
