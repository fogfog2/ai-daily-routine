#!/usr/bin/env python3
"""Code as Pixels: frozen flow models with an explicit pixel-space draft."""
from build import write
from gen_weight_space import LIGHT, DARK

BODY = '''
<section><h2><span class="n">01</span>숫자가 틀린 타이머를 다시 그려야 할까?</h2>
<p>사진 속 타이머에 24초가 남았다. 20초가 지난 모습을 요청하면 답은 <strong>00:04</strong>다. 생성 모델이 지시문 속 20을 그대로 옮기면 그럴듯한 사진이지만 틀린 결과다. 그림 6의 MiniMax-H3-Image 단독 예시는 실제로 00:20을 표시했다. 논문 그림 6의 이 사례는 숫자·배치의 정확성과 자연스러운 질감이 서로 다른 문제라는 걸 보여 준다. Code as Pixels는 계산과 그리기를 코드에, 그림의 자연스러운 정리는 <a href="diffusion-models.html">확산·플로 모델</a>에 맡긴다.</p>
<p>코딩 에이전트는 파이썬으로 글자를 쓰고, 객체를 붙이고, 좌표를 옮긴다. 생성 모델의 가중치는 그대로다. 가중치를 바꿔 이후 모든 입력의 동작에 영향을 주는 <a href="unwsp.html">UnWSP</a>와 다르게, 여기서 수정하는 것은 현재 이미지의 중간 결과다.</p></section>
<section><h2><span class="n">02</span>원본이 없어도 중간 상태를 이미지로 꺼낸다</h2>
<p>편집은 원본 이미지에서 시작한다. 새 이미지 생성은 플로 샘플러를 중간에 멈추고, 지금의 시끄러운 잠재 상태를 최종 깨끗한 상태로 한 번 추정한 후 <a href="autoencoders-vae.html">VAE</a>로 디코딩한다. 정규화된 선형 경로에서 잡음 수준을 σ, 속도 예측을 v<sub>θ</sub>라 하면 논문의 추정은 다음과 같다.</p>
<div class="eq"><span class="cap">플로 중간 상태에서 꺼내는 초안</span><div class="line">x̂₀ = x<sub>σ</sub> − σv<sub>θ</sub></div><div class="line">ε̂ = x<sub>σ</sub> + (1−σ)v<sub>θ</sub></div></div>
<p>정확한 최종 이미지가 아니라 모델의 현재 예측이다. 너무 이르면 잘못된 구조를 보고 고칠 수 있고, 너무 늦거나 낮은 노이즈에서 시작하면 정교하게 합성할 여지가 줄어든다. 에이전트는 타이머 숫자처럼 정확도가 필요한 경우, 확산 정리 대신 코드 결과를 그대로 합성하는 경로도 선택할 수 있다.</p></section>
<section><h2><span class="n">03</span>코드 초안 → 마스크 → 국소 확산 → 원본 합성</h2>
<figure><svg viewBox="0 0 730 155" role="img" aria-label="픽셀 초안을 만든 뒤 원본과의 차이를 마스크로 만들고 동결 모델로 국소 디노이징한 후 원본에 합성한다" style="width:100%;height:auto"><g fill="var(--panel)" stroke="var(--rule-strong)"><rect x="12" y="26" width="155" height="62" rx="8"/><rect x="193" y="26" width="155" height="62" rx="8"/><rect x="374" y="26" width="155" height="62" rx="8"/><rect x="555" y="26" width="155" height="62" rx="8"/></g><g font-size="17" fill="var(--ink)" text-anchor="middle"><text x="89" y="62">Python 픽셀 초안</text><text x="270" y="62">픽셀 차이 마스크</text><text x="451" y="62">국소 디노이징</text><text x="632" y="62">원본과 합성</text><text x="180" y="62">→</text><text x="361" y="62">→</text><text x="542" y="62">→</text><text x="365" y="126">동결 가중치 · 마스크가 0인 곳은 원본 픽셀</text></g></svg><figcaption>그림 1. 논문 3절의 처리 흐름을 재구성했다. 타이머는 설명 사례이며 새 모델 출력이 아니다.</figcaption></figure>
<p>원본과 파이썬 초안의 픽셀마다 평균 절대 RGB 차이를 비교한다. 논문 설정은 2/255를 넘는 곳을 표시하고 생성 모드 8픽셀, 편집 모드 16픽셀만큼 마스크를 확장한 다음, 최대 풀링으로 잠재 격자에 옮긴다. 확장으로 그리기 경계의 이음매를 다듬을 수 있지만, 주변을 넓게 포함하면 보존 범위도 줄어든다.</p>
<h3>계산 예시: 한 픽셀이 수정 후보가 되는 조건</h3>
<p>8비트 값으로 적으면 세 채널의 절대 차이가 (9, 0, 0)인 픽셀의 평균은 3이라 마스크에 들어간다. (3, 3, 0)의 평균은 정확히 2여서 엄격한 부등호를 통과하지 못한다. 다만 두 번째 픽셀이 첫 번째 픽셀 가까이에 있으면 마스크 확장 후에 포함될 수 있다. 따라서 <em>코드로 직접 바꾼 픽셀</em>과 <em>확산이 만지는 픽셀</em>은 같은 집합이 아니다.</p>
<p>소스와 초안을 재인코딩하고 같은 잡음을 섞는다. 마스크 안에는 코드가 고친 구조가 남도록 초안을 넣고 동결 모델로 디노이징한다. 매 단계 마스크 밖에는 같은 시점의 노이즈가 더해진 소스 잠재 상태를 다시 넣는다. 편집 강도는 시작 잡음 수준과 초안 비중, 원본 쪽 드리프트를 얼마나 상쇄하는지에 따라 달라진다.</p>
<div class="eq"><span class="cap">최종 픽셀 합성과 보존 조건</span><div class="line">I<sub>out</sub> = A · D(z₀) + (1−A) · I<sub>in</sub></div><div class="line">경계를 부드럽게 한 픽셀 마스크 A가 0이면 인코딩 전 원본 픽셀을 복사한다.</div></div>
<p><strong>합성 예시:</strong> 세 위치의 원본 밝기가 [40, 80, 120], 재디코딩 결과가 [45, 160, 130], 경계를 부드럽게 한 알파가 [0, 1, 0.5]라면 출력은 [40, 160, 125]다. 첫 위치는 재디코딩만 하면 45지만 합성 후에는 40이 된다. 두 예시는 공식을 설명하는 계산이며 모델 평가가 아니다.</p>
<p>잠재 상태만 고정하면 VAE 재구성 오차가 생길 수 있다. 그래서 마지막 픽셀 합성이 중요하다. 단, 마스크 확대 경계나 전체 스타일 편집처럼 마스크가 0이 아닌 곳에는 픽셀 일치 보장이 없다. 반복 편집에서는 앞 결과를 다음 입력으로 쓰므로, 잘못 선택한 영역에 쌓인 변화까지 자동으로 복구되지는 않는다.</p></section>
<section><h2><span class="n">04</span>저자 평가로 확인한 이득과 비용</h2>
<div class="scroller"><table class="data"><thead><tr><th>평가와 측정 단위</th><th>동결 모델 단독</th><th>Code as Pixels 결합</th></tr></thead><tbody><tr><td>생성 7개 평균 · Qwen-Image · 같은 시드</td><td>69.90</td><td>79.88</td></tr><tr><td>GEditBench v2 · MiniMax-H3-Image · Elo</td><td>1041.4</td><td>1109.6 단일 실행 / 1134.1 추가 탐색</td></tr><tr><td>RISEBench++ · MiniMax-H3-Image · 정지 이미지 편집 1,000건 정확도</td><td>13.60%</td><td>42.00% 단일 실행 / 42.50% 추가 탐색</td></tr><tr><td>MSE-Bench · MiniMax-H3-Image · 100개 세션의 5회차까지 누적 성공률</td><td>34%</td><td>96%</td></tr></tbody></table></div>
<p>저자는 GPT-6.2 Sol medium을 주 코딩 에이전트로 사용하고, FLUX.1-dev·Qwen-Image·LongCat-Image·MiniMax-H3-Image 등 동결된 네 백본을 검증했다. 단일 실행은 한 파이프라인을 뜻하며, 일반 편집에서는 최대 3회의 검토·수정을 할 수 있다. 추가 탐색은 여러 후보 생성과 자기 검토로 추론량을 늘린 설정이다. 이 설정의 Elo 1134.1과 Nano-Banana-3의 1133.6 차이는 0.5에 불과해 일반적 우위로 해석할 수 없다.</p>
<p>Qwen-Image GEdit-Bench v1 절제 실험에서 종합 Q<sub>O</sub>는 코드만 사용 6.06, 전체 이미지 디노이징 6.58, 적응형 CaP 6.89다. 마지막 두 설정은 마스크 외 샘플링 설정도 다르므로 차이 전부가 마스크의 순수 효과라고 단정하지 않는다. RISEBench++는 저자의 Qwen2.5-VL-72B-Instruct 채점 결과다. MSE-Bench의 34%와 96%는 다섯 번째 편집 한 건의 정확도가 아니라, 다섯 번 연속 편집을 거친 세션의 누적 결과다. 표는 논문 표 1·2와 부록 C·E를 인용한 것으로 실험을 재실행한 값이 아니다.</p></section>
<section><h2><span class="n">05</span>정확한 오버레이는 결정적 렌더링부터</h2>
<p>복잡한 화면에서는 에이전트가 수정 좌표부터 틀릴 수 있다. 품질을 확인하려면 수정된 글자·좌표와 마스크가 0인 곳의 변경 픽셀 수를 각각 측정한다. 마스크가 맞지만 결과가 어색할 때만 국소 디노이징이나 재시도를 늘리면 비용 원인을 분리할 수 있다.</p>
<p>기술 영상이라면 도표 수치, 화살표, 자막, <a href="interpretability.html">Grad-CAM</a> 실측 맵은 코드나 편집기의 원본 레이어로 보존하는 쪽이 적합하다. 분위기와 질감에만 별도 생성 단계를 쓰는 것은 응용 아이디어다. 논문은 정적 2D 이미지 평가로, 시간 일관성이나 영상 속 실측 오버레이 정확도를 검증하지 않았다.</p></section>
'''
if __name__ == '__main__':
    write('code-as-pixels.html', title='Code as Pixels — 코드로 구조를 고치고 확산으로 질감을 잇다',
          eyebrow='Image Editing · Flow Matching · 2026-12-14', h1='Code as Pixels', subtitle='정확한 구조는 코드로, 자연스러운 질감은 모델로',
          dek='타이머 숫자 하나를 제대로 바꾸는 사례에서, 코딩 에이전트와 동결된 생성 모델을 연결하는 방법을 본다.',
          spec=[('입력','원본 또는 생성 중간 추정'),('개입','픽셀 코드 + 국소 디노이징'),('보존','마스크 0 영역의 픽셀'),('원문','arXiv v1 · 2026-12-10')],
          body=BODY, reading=['<a href="https://arxiv.org/html/2612.17346v1">Du et al., Code as Pixels</a> — 3절의 처리 방식, 그림 6, 표 1·2와 부록 B·C·E.', '<a href="https://hongyang-du.github.io/code_as_pixels/">저자 프로젝트 페이지</a> · <a href="https://github.com/Hongyang-Du/code_as_pixels">공개 코드</a>.'], light=LIGHT, dark=DARK, date='2026-12-14')
