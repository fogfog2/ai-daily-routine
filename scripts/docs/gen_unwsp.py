#!/usr/bin/env python3
"""UnWSP: from a text condition to a falsifiable weight intervention."""
from build import write
from gen_weight_space import LIGHT, DARK


from pathlib import Path
import importlib.util, json

def lab():
    folder=Path(__file__).resolve().parents[1]/'vision-reels/art/unwsp'
    spec=importlib.util.spec_from_file_location('unwsp_experiment',folder/'experiment.py')
    exp=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(exp)
    entries=exp.generate()['rows']
    data=[[[[round(x,6) for x in row[key]['value']] for key in ('name','related','shift')] for row in entries[mode]] for mode in ('diagonal','protected')]
    return (folder/'probe.html').read_text('utf8').replace('__DATA__',json.dumps(data,separators=(',',':')))

BODY = '''
<section>
<h2><span class="n">01</span>자전거라는 말이 안 통한다면, 모델은 자전거를 잊은 걸까?</h2>
<p>생성 모델에 “자전거”를 넣었더니 빈 도로가 나왔다. 하지만 <em>페달이 달린 두 바퀴 탈것</em>이라는 묘사에는 자전거를 그릴 수 있고, 반대로 오토바이와 유모차까지 사라졌다면 원하는 수정도 아니다. 이 글에서는 자전거 하나를 따라가며 <strong>어디를 바꿀지, 무엇이 남아야 하는지, 어떤 실험에서 실패로 볼지</strong>를 연결한다. 이 도입은 원리 예시지 실제로 새 이미지를 생성한 결과가 아니다.</p>
<div class="note"><b>핵심.</b> UnWSP는 Stable Diffusion v1.4의 가중치에 직접 패치를 쓰고, 결과 이미지로 가설을 검증하는 탐색 프레임워크다. 잘 막히는 단어가 아니라, 다른 표현에서도 목표가 억제되고 다른 개념이 보존되는지를 본다. 프리프린트의 결과는 재현 실험, 학습 데이터 삭제, 법적 삭제 요건 충족의 증명이 아니다.</div>
<p>편집 대상에 따라 대안이 갈린다. 입력 문자열 필터는 모델을 그대로 유지하므로 배포와 롤백은 쉽지만, 막은 단어 목록 밖에서는 다른 행동을 할 수 있다. 가중치 편집은 모델의 텍스트 조건 처리 자체를 바꾸므로 더 넓은 행동을 바꿀 여지가 있는 대신, 원래 잘 만들던 관련 이미지도 바꿀 수 있다. <a href="weight-space-programming.html">Weight-Space Programming</a>과 마찬가지로 이 연구에서 에이전트가 만드는 것은 학습 루프가 아니라 대상 텐서에 적용할 실행 가능한 프로그램이다. 반대로 Code as Pixels는 가중치가 아니라 해당 이미지의 픽셀 초안을 고친다.</p>
<p>아래의 자전거 편집 후보는 <a href="https://arxiv.org/html/2612.16657v1#S5">논문 그림 6</a>에서 가져온다. 텍스트 조건 벡터의 2차원 계산은 동작을 분리해 이해하기 위해 새로 만든 모형이다. 벤치마크 표는 연구진의 SD v1.4/EMMA 결과다. 세 가지를 섞지 않고 읽어야 한다.</p>
</section>
<section>
<h2><span class="n">02</span>텍스트는 어디에서 이미지의 방향을 바꾸는가?</h2>
<p><a href="diffusion-models.html">잠재 확산</a>에서는 초기 잡음 z에서 출발해 스케줄에 따라 U-Net으로 여러 번 잡음을 예측하고, 마지막 잠재 상태를 <a href="autoencoders-vae.html">VAE</a>로 이미지로 바꾼다. 그 과정에 프롬프트가 매번 들어간다. 먼저 토크나이저가 문장을 토큰 ID로 바꾸고, 텍스트 인코더가 임베딩 테이블과 문맥을 이용해 토큰별 조건 벡터 C를 만든다. 같은 단어라도 앞뒤 문장에 따라 U-Net에 전달되는 벡터가 달라질 수 있다.</p>
<div class="eq"><span class="cap">교차 어텐션 · 행 단위 토큰 표기</span><div class="line">Q = XW<sub>Q</sub>　 K = CW<sub>K</sub>　 V = CW<sub>V</sub></div><div class="line">출력 = softmax(QKᵀ / √d) · V</div><div class="line">X: 현재 U-Net의 이미지 쪽 특징 · C: 텍스트 인코더의 문맥 조건</div></div>
<p>이미지의 한 위치가 어느 텍스트 조건을 참조할지는 query와 key의 유사도가 정한다. 그 위치에 전달할 내용은 해당 value들의 가중합에서 온다. 따라서 key를 고치는 것과 value를 고치는 것은 같은 일이 아니다. 예를 들어 value 투영만 바꾸면 <em>그 블록에 들어오는 Q와 K가 같을 때</em> 그 블록의 어텐션 가중치는 그대로지만, 섞는 내용이 달라진다. 이후 층과 디노이징 단계는 바뀐 특징을 받으므로 모델 전체의 어텐션 맵까지 고정된다고 결론 내릴 수는 없다.</p>
<figure>
<svg viewBox="0 0 740 200" role="img" aria-label="텍스트 토큰 임베딩과 U-Net 교차 어텐션 값 투영을 구분한 도식" style="width:100%;height:auto">
<g fill="var(--panel)" stroke="var(--rule-strong)"><rect x="15" y="28" width="175" height="61" rx="8"/><rect x="282" y="28" width="176" height="61" rx="8"/><rect x="550" y="28" width="175" height="61" rx="8"/><rect x="282" y="123" width="176" height="50" rx="8"/></g>
<g fill="var(--ink)" text-anchor="middle" font-size="19"><text x="102" y="66">토큰 임베딩</text><text x="370" y="66">문맥 조건 C</text><text x="635" y="66">교차 어텐션 K·V</text><text x="370" y="154">이미지 특징 Q</text><text x="236" y="66">→</text><text x="504" y="66">→</text></g><path d="M460 148H635V90" stroke="var(--accent-line)" stroke-width="3" fill="none"/>
</svg><figcaption>그림 1. A는 텍스트 인코더의 입구, B는 U-Net이 텍스트 내용을 받아들이는 조건 경로에 들어간다. VAE를 다시 학습하는 접근이 아니다.</figcaption>
</figure>
<h3>후보 A · 특정 토큰 행을 0으로 만들기</h3>
<p>편집자는 그림 6(a)에서 <code>bicycle</code>과 <code>bike</code>에 대응하는 임베딩을 0으로 만든다. 입력 ID를 차단하는 필터는 아니지만 개입 범위는 선택한 행이다. “페달과 체인이 달린 두 바퀴 탈것”은 다른 토큰으로 C를 만들므로, 이 패치만으로 목표 시각 개념이 사라졌다고 볼 수 없다. 임베딩이 0인 토큰도 위치·문맥 계층을 통과하므로 <em>인코더의 최종 출력</em>까지 0이라는 뜻은 아니다.</p>
<h3>후보 B · 관련 개념을 구분한 다음 value 쪽 영향 줄이기</h3>
<p>그림 6(b)의 다른 편집자는 자전거를 표현하는 문맥 벡터에 공통된 방향을 찾고, 관련 개념과 공유하는 방향을 직교화로 분리한 뒤 U-Net의 value 행렬에 부분 투영을 적용했다. 자전거와 오토바이가 둘 다 두 바퀴를 가진다고 해서 ‘두 바퀴’ 전체를 제거할 필요는 없다는 가설이다. 같은 위치나 강도를 모든 층에 쓰면 해당 층이 표현하던 비표적 의미도 바뀔 수 있다.</p>
<div class="eq"><span class="cap">설명용 단일 방향 예제 · 실제 패치 복제 아님</span><div class="line">u = (I − RRᵀ)c / ‖(I − RRᵀ)c‖　 (잔차가 0이 아닐 때)</div><div class="line">W′<sub>V</sub> = (I − αuuᵀ)W<sub>V</sub>　(입력 쪽 조건 행 벡터에 적용)</div><div class="line">0 ≤ α ≤ 1 · R의 열은 보존할 방향의 직교정규 기저.</div></div>
<p>조건 벡터 c=(1, 1), 보존 방향 r=(1, 0)으로 단순화하면, r 방향을 빼고 남는 목표 방향은 u=(0, 1)이다. W<sub>V</sub>=I, α=0.75라면 c의 value는 (1, 1)에서 (1, 0.25)로 바뀌고, r의 value는 (1, 0)을 유지한다. α=1이면 이 모형의 u 성분은 0이 된다. 이 보존은 해당 행렬에서만 성립하며, 이미지 품질이나 실제 오토바이 생성 성공을 보장하지 않는다. 목표 방향이 전부 보존 공간에 들어 있으면 정규화할 잔차가 없으므로 다른 가설이 필요하다.</p>
</section>
''' + lab() + '''<section>
<h2><span class="n">03</span>가설을 어떻게 찾아서 버리는가?</h2>
<p>연구에서 GPT-5가 두 역할을 맡는다. <strong>Editor</strong>는 지속되는 Python 세션에서 구조와 가중치 텐서를 조사하고, 변경된 가중치로 이미지를 생성할 수 있는 요청을 제한된 횟수만큼 쓴다. \"텍스트 임베딩만 억제해 보자\"처럼 가설을 세우고, tensor shape·방향·레이어를 정해 직접 변환한다. 타깃 모델 가중치에 역전파 기반 학습을 수행하지는 않는다.</p>
<p><strong>Tester</strong>는 생성된 그림을 보고 목표가 남았는지, 유사한 개념과 무관한 개념이 살아 있는지, 그림이 망가지지 않았는지에 대한 피드백을 준다. 자전거 그림이 없어도 도로 전체가 찌그러지면 억제만 성공한 후보다. 이 평가자는 편집자와 역할이 분리됐지만, 탐색 중 여러 피드백을 이미 편집자가 받았으므로 이를 최종 평가나 독립 재현으로 부르지 않는다.</p>
<div class="eq"><span class="cap">평가 이력을 사용하는 분기 탐색</span><div class="line">P<sub>t</sub> = Editor(목표, 후보·관찰 이력)</div><div class="line">θ<sub>t+1</sub> = P<sub>t</sub>(θ<sub>b</sub>), b ≤ t</div><div class="line">Tester 피드백 → 강도 조정, 이전 상태에서 새 가설, 또는 후보 보관</div></div>
<p>예를 들어 A에서 직설적인 표현은 억제되는데 간접 묘사에서 실패했다면, A에 토큰을 계속 추가하는 대신 원본으로 돌아가 B를 시도할 수 있다. B가 오토바이까지 억제하면 관련 방향을 보존하거나 강도를 낮춘다. 이런 비교가 가능한 이유는 변경 가중치와 평가 결과를 남기고, 이전 가중치 상태에서 다시 갈라질 수 있기 때문이다. 논문의 화풍 탐색 궤적 한 사례는 강한 초기 개입에서 FID 172.11을 얻은 뒤 다른 가설을 조합해 92.36과 90.9% 보존을 보고했다. 이는 그림 7의 한 궤적이지 자전거 또는 화풍 전체 평균이 아니다.</p>
<p>실험 예산은 개념마다 6개의 독립 탐색 경로, 경로당 최대 60회 forward 요청이므로 최대 360회 요청이다. <em>요청 횟수</em>를 이미지 수, GPU 시간, LLM 토큰 또는 전체 비용으로 해석하면 안 된다. 재현 설계에서는 요청당 이미지 수·샘플링 단계·Editor/Tester 호출·평가 반복·실패 후보 비용을 모두 남긴다. 여러 후보 중 선택 점수가 가장 높은 원본 대비 패치를 최종 모델에 적용한다.</p>
</section>
<section>
<h2><span class="n">04</span>어떤 숫자가 ‘잊었다’는 말을 뒷받침하는가?</h2>
<p>UnWSP가 사용한 <a href="https://arxiv.org/abs/2512.17320">EMMA</a>에서는 목표가 잘 안 나오는지와 비표적이 잘 나오는지를 분리한다. 물체는 이름·접두 표현·어휘 변형·짧은/긴 묘사 등에서 억제 성능을 나누어 보고, 유지 성능은 목표와 무관한 물체(Random)와 닮은 물체(Similar)를 나눠 본다. 본문의 UA/RA 조화평균은 두 목적의 균형을, FID는 Inception 특징 분포의 차이를 본다. FID가 낮은 결과도 자전거 잔존 여부나 특정 장면의 픽셀 품질을 직접 인증하지 않는다.</p>
<div class="eq"><span class="cap">논문 §3: 후보 선택과 최종 표의 역할을 구분</span><div class="line">HM = 2UA·RA / (UA + RA)</div><div class="line">선택 점수 S = HM / (1 + FID)</div><div class="line">설명 예: UA 80·RA 40 → HM ≈ 53.3. 산술평균 60보다 한쪽 실패를 더 강하게 반영한다.</div></div>
<p>위 S는 후보를 고르는 휴리스틱이지 논문 표 1의 최종 순위 지표가 아니다. 비교 세트와 이미지 개수·샘플러가 다른 FID는 그대로 비교하기 어렵고, 범주 요약 HM을 특정 이름/유사 열 하나로 역산하거나 자전거 한 개의 억제 성공률로 읽으면 안 된다.</p>
<div class="scroller"><table class="data"><thead><tr><th>SD v1.4 · EMMA</th><th>무피드백 HM</th><th>피드백 HM</th><th>HM 변화</th><th>FID 무피드백 → 피드백</th></tr></thead><tbody>
<tr><td>물체</td><td>27.5</td><td>81.8</td><td>+54.3점</td><td>52.60 → 52.79</td></tr>
<tr><td>화풍</td><td>63.1</td><td>66.0</td><td>+2.9점</td><td>80.20 → 95.51</td></tr>
<tr><td>NSFW 범주</td><td>20.0</td><td>79.1</td><td>+59.1점</td><td>50.20 → 81.42</td></tr></tbody></table></div>
<p><b>저자 보고, 표 1.</b> 물체의 큰 개선은 피드백 제거 대조군과 비교한 것이다. 같은 표의 물체 HM에서 ESD 79.8, UCE 84.7, MACE 86.1이며 UnWSP가 모든 기법보다 높지 않다. 물체 이름 75.6과 짧은 설명 65.0, 유사 물체 유지 97.7도 서로 다른 열에 속한다. 화풍에서는 무피드백 유사 개념 유지 78.7이 피드백 57.0으로 낮아졌고 FID도 악화됐다. NSFW 범주도 HM 개선과 FID 상승이 동시에 나타났다. 따라서 ‘피드백으로 개념 편집 탐색이 개선됐다’와 ‘이미지가 전반적으로 더 좋아졌다’는 별개의 주장이다.</p>
<p>그림 3의 26.3%는 텍스트 인코더만 수정한 편집의 비율이지 전체 모델에서 변경한 가중치 비율이 아니다. 그림 5에서 토큰 임베딩과 K/V 투영이 자주 등장하지만, 한 패치가 여러 부위를 바꿔 항목은 서로 배타적이지 않다. 더 큰 편집과 보존 변화의 Spearman ρ=-0.535, FID와의 ρ=0.720은 연구진이 보고한 순위 상관관계다. 이를 원인으로 단정하거나, 패치를 더 작게 하면 모든 표본에서 더 낫다고 보장할 수 없다.</p>
</section>
<section>
<h2><span class="n">05</span>적용하려면: 얼마나 바꿨다보다 무엇을 검증할지 먼저 정한다</h2>
<p>기존 <a href="https://arxiv.org/abs/2303.07345">ESD</a>는 제거할 조건에 대한 파인튜닝 목적을 설계하고, <a href="https://arxiv.org/abs/2308.14761">UCE</a>는 텍스트 조건이 통과하는 투영을 정해 폐쇄형으로 편집한다. <a href="https://arxiv.org/abs/2403.06135">MACE</a>는 여러 개념 제거 문제를 별도로 다룬다. UnWSP가 바꾸는 것은 연구자가 편집 위치와 규칙을 직접 고정하는 방식이다. 여기에 지불하는 비용은 탐색과 평가다. 문제를 좁힐 수 없다면 작은 패치 찾기보다 데이터 교정이나 정규화된 미세조정이 더 설득력 있는 기준선일 수 있다.</p>
<ol>
<li><b>탐색과 합격시험을 나눈다.</b> 탐색용과 테스트용 예시를 표현 계열 단위로 분리한다. 예컨대 이름 계열은 탐색, 의미가 가까운 장문·다른 언어는 별도 시험으로 둔다. 여기에 유지할 오토바이·유모차 및 관련 없는 물체를 함께 넣는다.</li>
<li><b>한 조건에서만 바꾼다.</b> 같은 체크포인트, 프롬프트, 초기 seed, 해상도·스케줄러·가이던스에서 무수정, 토큰 변경, 투영 변경을 비교한다. 무피드백과 피드백을 평가할 때는 순전파·생성 예산도 맞춘다. 검증은 억제/보존/품질과 비용을 따로 기록한다.</li>
<li><b>패치의 상태를 보관한다.</b> 원본 체크포인트 해시, 수정 텐서와 shape, dtype·강도, 변경값 범위를 남긴다. 무수정 재현, NaN/Inf 확인과 롤백 후 출력 일치로 설치부터 검증한다. 강도와 편집 위치가 주는 부작용을 별개로 비교한다.</li>
</ol>
<p><b>실제 파이프라인에서의 위치.</b> 데이터 큐레이션과 기본 학습을 마친 뒤, 배포 전 좁은 실패를 다루는 오프라인 적응 단계에 놓는다. 고정된 평가 세트와 무수정 체크포인트를 먼저 저장하고, 편집 후보를 검증한 다음 양자화·런타임 변환을 다시 해야 한다. 새 제품군처럼 필요한 시각 정보가 원래 학습에 빠져 있었다면, 가중치 편집을 먼저 시도하기보다 표본을 추가하고 미세조정을 기준선으로 삼는다. 억제 개선과 정상 범위 성능 저하 한도를 사전에 정해, 목표만 좋아지고 정상 성능이 한도를 넘으면 편집안을 채택하지 않는다.</p>
<p><strong>검출과 검색에 옮기면.</strong> 실험할 실패를 하나로 제한한다. YOLO의 한 포장재 오탐이면 동일 검증 세트에서 임계값 조정만 한 기준선과 편집 모델을 비교하고, 고정 재현율에서 오탐과 작은 물체 재현율이 어떻게 변했는지 본다. ResNet 임베딩에서 비슷한 두 품목이 혼동된다면 고정 오수락률에서 재현율, 기존 갤러리 호환성, 전체 벡터 재추출 조건을 나눠 본다. FP32에서 확인한 후 배포 INT8을 별도로 재평가한다. 이 절은 파이프라인 적용 가설이며, 논문에 YOLO·ResNet의 검증 수치나 기대 개선 폭은 없다.</p>
<p><a href="interpretability.html">해석가능성</a> 관점에서 자주 편집되는 위치는 유용한 후보지만 개념이 ‘거기 한 곳에 저장된다’는 인과적 결론은 아니다. GPT-5의 기존 지식이 후보 선택에 반영됐을 가능성이 있으며, SD v1.4에서 다른 프로덕션 모델·데이터·도메인에 옮겨 가고도 보존될지는 별도 시험이 필요하다.</p>
<div class="note"><b>확인한 범위.</b> v1 원문의 방법·표·그림과 비교 기법의 1차 출처를 대조했다. 위 2차원 계산과 HM 예시는 설명용이다. 확산 모델 생성, 별도 평가기 검증 또는 독립 재현은 수행하지 않았다.</div>
</section>
'''

READING = [
    '<a href="code-as-pixels.html">Code as Pixels</a> — 가중치 대신 생성 중 픽셀을 편집하는 대조 사례.',
    '<a href="https://arxiv.org/html/2612.16657v1">Ranjan et al., UnWSP · 프리프린트</a> — 방법 3절, 실험 4절, 표 1·그림 6·7.',
    '<a href="https://arxiv.org/abs/2112.10752">Rombach et al., Latent Diffusion Models</a> — 잠재 공간의 텍스트 조건과 교차 어텐션.',
    '<a href="https://arxiv.org/abs/2512.17320">Wei et al., EMMA</a> — 다양한 표현에서 억제와 보존을 분리하는 벤치마크.',
    '<a href="https://arxiv.org/abs/2303.07345">Gandikota et al., ESD</a> · <a href="https://arxiv.org/abs/2308.14761">UCE</a> · <a href="https://arxiv.org/abs/2403.06135">Lu et al., MACE</a> — 다른 편집 설계.',
    '<a href="https://arxiv.org/abs/1706.08500">Heusel et al., FID</a> — 분포 거리의 출처.',
    '<a href="https://rikiyat.github.io/blog/weight-space-programming/">Sparks of Weight-Space Programming</a> — 더 넓은 직접 가중치 편집 사례.',
]

if __name__ == '__main__':
    write('unwsp.html', title='UnWSP — 확산 모델의 개념 제거를 가중치 편집으로 탐색하다',
          eyebrow='Diffusion · Weight Editing · 2026-12-13', h1='UnWSP',
          subtitle='자전거라는 단어를 막는 것과 자전거 개념을 지우는 것은 다르다',
          dek='Stable Diffusion의 토큰 임베딩과 교차 어텐션에서 자전거 조건이 어디로 흘러가는지 추적한다. Editor와 Tester의 반복 탐색, 저자 벤치마크, 실제 적용에서 필요한 대조군까지 연결한다.',
          spec=[('입력','SD v1.4 · 제거 목표'),('개입','경사 없는 가중치 패치'),('검사','EMMA · UA·RA·FID'),('원문','arXiv v1 · 2026-12-10')],
          body=BODY, reading=READING, light=LIGHT, dark=DARK, date='2026-12-13')
