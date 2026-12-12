#!/usr/bin/env python3
"""UnWSP: a primary-source explanation of the editing and evaluation loop."""
from build import write
from gen_weight_space import LIGHT, DARK

BODY = '''
<section><h2><span class="n">01</span>자전거라는 단어가 안 먹히면 개념이 지워진 걸까?</h2>
<p>이미지 생성 모델에 “자전거를 그려 줘”라고 했더니 자전거가 나오지 않는다. 그런데 “페달이 달린 두 바퀴 탈것”에는 자전거를 그린다면 실패다. <strong>UnWSP는 특정 개념의 생성만 억제하고, 다른 개념과 기본 화질은 보존하는 가중치 편집</strong>을 탐색한다. 단어 차단이나 학습 데이터 삭제의 증명과는 다르다.</p>
<p>일반 <a href="weight-space-programming.html">Weight-Space Programming</a>에서 편집 대상은 모델의 숫자다. UnWSP는 이 접근을 <a href="diffusion-models.html">텍스트-이미지 확산 모델</a>에 놓고, 그 숫자를 바꾼 후 실제 생성 결과를 관측하는 루프를 만든다. 반대로 Code as Pixels는 모델은 그대로 두고 생성 중 픽셀을 고치는 별개 접근이다.</p></section>
<section><h2><span class="n">02</span>Editor가 패치를 쓰고 Tester가 가설을 되돌려준다</h2>
<figure><svg viewBox="0 0 730 170" role="img" aria-label="Editor의 가중치 패치를 생성 모델에 적용한 다음 Tester가 이미지 결과를 평가해 다음 Editor 가설에 전달한다" style="width:100%;height:auto">
<g fill="var(--panel)" stroke="var(--rule-strong)"><rect x="15" y="23" width="188" height="61" rx="8"/><rect x="270" y="23" width="190" height="61" rx="8"/><rect x="525" y="23" width="190" height="61" rx="8"/></g>
<g fill="var(--ink)" font-size="19" text-anchor="middle"><text x="109" y="60">Editor · 텐서 패치</text><text x="365" y="60">SD v1.4 · 이미지</text><text x="620" y="60">Tester · 행동 평가</text><text x="235" y="60">→</text><text x="493" y="60">→</text><text x="365" y="150">삭제 실패 · 보존 손실 → 다음 가설</text></g><path d="M620 85V115H109V86" fill="none" stroke="var(--accent-line)" stroke-width="3"/></svg><figcaption>그림 1. 논문 3절을 바탕으로 다시 그린 탐색 루프. 같은 후보를 고치거나 이전 상태에서 다른 가지를 탐색한다.</figcaption></figure>
<p>Editor는 지속되는 Python 세션에서 생성 모델의 층과 텐서를 검사하고, 일부 가중치를 변환하는 패치를 실행한다. 경사 계산으로 가중치를 업데이트하지 않는다. Tester는 이름뿐 아니라 의미를 풀어쓴 표현과 다른 언어를 써 보고, 닮은 물체와 무관한 물체가 여전히 잘 나오는지 본다. 두 역할은 분리되지만 연구에선 둘 다 GPT-5 계열을 사용했다.</p>
<div class="eq"><span class="cap">경로를 되돌릴 수 있는 가중치 탐색</span><div class="line">θ<sub>t+1</sub> = P<sub>t</sub>(θ<sub>b</sub>), b ≤ t</div><div class="line">현재 또는 과거 가중치 상태에 새 프로그램 P를 적용한다.</div></div>
<p>요청 예산은 개념당 독립 경로 6개, 경로마다 최대 60회 forward 요청이다. 최대 360회 요청이라는 뜻이지 이미지 생성 수·GPU 시간·토큰 사용량이 360이라는 뜻은 아니다. 업데이트에 역전파가 없더라도 후보 생성·채점·재시도에 비용이 든다.</p></section>
<section><h2><span class="n">03</span>토큰 임베딩을 지울까, 조건이 이미지로 가는 경로를 고칠까?</h2>
<p>논문 그림 6의 두 후보를 비교한다. 첫 후보는 <code>bicycle</code>, <code>bike</code>에 해당하는 토큰 임베딩을 0으로 만든다. 구현은 간단하지만 이름을 쓰지 않고 바퀴와 페달을 묘사하면 모델이 여전히 목표 물체를 만들 수 있다. 둘째 후보는 자전거 조건을 나타내는 부분공간을 구성하되 관련 개념과 공유하는 성분을 분리하고, U-Net 교차 어텐션의 value 투영에서 그 방향의 영향을 줄인다. 이는 후보 사례이지 자전거를 완전히 지운 최종 레시피가 아니다.</p>
<p>교차 어텐션에서 이미지 특징은 query, 텍스트 조건은 key·value를 만든다. key는 어떤 조건을 참조할지, value는 참조한 조건에서 어떤 정보를 받을지에 관여한다. 그래서 텍스트 인코더 입구만 바꾸는 것과 생성부가 조건을 받아들이는 투영을 바꾸는 것은 다른 개입이다. 선택된 편집은 토큰 임베딩과 교차 어텐션 key/value 투영에 반복해서 나타났지만, 같은 위치가 다른 모델에서도 최적이라는 증거는 아니다.</p></section>
<section><h2><span class="n">04</span>표 1 읽기: 삭제와 유지가 함께 좋아야 한다</h2>
<div class="eq"><span class="cap">후보 선택 기준</span><div class="line">HM = 2 × UA × RA / (UA + RA)</div><div class="line">S = HM / (1 + FID)</div></div>
<p>UA는 제거할 개념을 목표대로 억제했는지, RA는 제거 대상이 아닌 개념이 남았는지를 본다. 조화평균 HM은 한쪽이 낮으면 크게 내려간다. FID는 생성 이미지 분포의 차이를 보는 별도 지표로 낮을수록 좋다. 높은 HM이 곧 더 좋은 화질을 뜻하지는 않는다. 탐색 중 Tester의 관찰과 최종 EMMA 벤치마크 수치 역시 별도로 읽는다.</p>
<div class="scroller"><table class="data"><thead><tr><th>EMMA 범주</th><th>무피드백 HM</th><th>피드백 HM</th><th>무피드백 → 피드백 FID</th></tr></thead><tbody><tr><td>물체</td><td>27.5</td><td>81.8</td><td>52.60 → 52.79</td></tr><tr><td>화풍</td><td>63.1</td><td>66.0</td><td>80.20 → 95.51</td></tr><tr><td>NSFW</td><td>20.0</td><td>79.1</td><td>50.20 → 81.42</td></tr></tbody></table></div>
<p>물체에서는 피드백의 효과가 컸지만 기존 UCE(84.7), MACE(86.1)의 HM에는 못 미쳤다. 화풍은 HM 개선이 2.9점에 그치고 FID는 높아졌다. 물체 삭제 점수도 접두 표현 82.1과 짧은 묘사 65.0이 달랐다. 단어를 평가하기 쉬운 실험이 개념 전체를 검증하지는 못한다는 단서다.</p></section>
<section><h2><span class="n">05</span>다른 모델에 적용할 때 가져갈 것은 점수가 아니라 검증 구조</h2>
<p>탐색용 표현과 최종 테스트를 나눈다. 최종 테스트에는 차단 단어를 쓰지 않은 묘사, 형태가 비슷한 근접군, 무관한 정상 사례를 넣고 seed와 추론 설정을 맞춘다. 편집 전후 억제·보존과 생성 품질을 따로 공개하고, 결과가 둔감한 평가기 하나에 의존하지 않는지 살핀다. 변경 텐서와 원본으로 되돌릴 패치를 보관하면 평가가 나빠졌을 때 롤백할 수 있다.</p>
<p>비전 검출·임베딩의 특정 오동작에 응용하려면, 생성 모델의 삭제 점수를 가져오지 말고 실패 감소와 기존 능력의 보존을 각각 정의해야 한다. 예를 들어 특정 반사광 오검출과 비슷한 밝기의 정상 물체 재현율을 함께 측정하고, 단순 임계값 변경보다 나은지 따로 비교한다. <a href="interpretability.html">해석가능성</a> 관점에서 자주 선택된 위치는 다음 실험의 가설이지 인과적 개념 저장소의 증명이 아니다.</p>
<div class="note"><b>근거 범위.</b> SD v1.4와 EMMA를 사용한 저자 보고를 해설했다. 자전거 예시는 논문의 후보를 재구성한 도식이다. 새 생성 실험, 법적·개인정보 삭제 증명, 다른 체크포인트 일반화는 검증하지 않았다.</div></section>
'''
if __name__ == '__main__':
    write('unwsp.html', title='UnWSP — 확산 모델의 개념 제거를 가중치 편집으로 탐색하다',
          eyebrow='Diffusion · Weight Editing · 2026-12-13', h1='UnWSP', subtitle='단어를 막는 것과 개념을 지우는 것은 다르다',
          dek='자전거를 예로, Editor의 텐서 패치와 Tester의 생성 피드백이 어떻게 삭제·보존의 균형을 찾는지 살펴본다.',
          spec=[('입력','SD v1.4 · 제거 목표'),('개입','경사 없는 가중치 패치'),('검사','EMMA · UA·RA·FID'),('원문','arXiv v1 · 2026-12-10')],
          body=BODY, reading=['<a href="https://arxiv.org/html/2612.16657v1">Ranjan et al., UnWSP</a> — 방법 3절, 실험 조건 4절, 표 1과 그림 6.'], light=LIGHT, dark=DARK, date='2026-12-13')
