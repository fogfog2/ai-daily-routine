"""Generate practical lessons from checked, executable examples."""
from dataclasses import dataclass
from html import escape
if __package__:
    from .build import write
else:
    from build import write

DATE = "2026-12-12"

@dataclass(frozen=True)
class Lesson:
    slug: str
    title: str
    question: str
    stage: str
    tags: str
    summary: str
    when: str
    start: str
    mechanism: str
    formula: str
    example: str
    code: str
    bars: str
    unit: str
    protocol: str
    risk: str
    evidence: str
    refs: str
    related: str
    date: str = DATE

    def row(self):
        return (self.title, self.question, "", self.slug, self.stage, self.summary, self.date, self.tags.split())

REPVIT_SOURCE = "https://github.com/THU-MIG/RepViT/blob/298f42075eda5d2e6102559fad260c970769d34e"
REPVIT_CHECK = """from copy import deepcopy
import torch
from torch import nn
from model.repvit import repvit_m1_0, RepVGGDW
from utils import replace_batchnorm

torch.set_num_threads(1)
model = repvit_m1_0(distillation=True).eval()
state = torch.load("repvit_m1_0_distill_300e.pth",
                   map_location="cpu", weights_only=True)
model.load_state_dict(state["model"], strict=True)
fused = deepcopy(model)
replace_batchnorm(fused)
fused.eval()

for net in (model, fused):
    print(sum(p.numel() for p in net.parameters()))
    for cls in (RepVGGDW, nn.Conv2d, nn.Linear):
        print(cls.__name__, sum(isinstance(m, cls)
                                for m in net.modules()))

zeros = torch.zeros(1, 3, 224, 224)
corner = zeros.clone()
corner[:, :, 0, 0] = 1
rng = torch.Generator().manual_seed(21)
noise = torch.randn(zeros.shape, generator=rng)
with torch.inference_mode():
    for x in (zeros, corner, noise):
        a, b = model(x), fused(x)
        print((a - b).abs().max().item())
        torch.testing.assert_close(a, b, atol=1e-4, rtol=1e-4)"""

LESSONS = [
Lesson("ema-weights", "가중치 지수이동평균 · EMA", "마지막 스텝의 흔들림을 얼마나 남길까?", "train", "common training",
"최근 가중치에 더 큰 비중을 주는 별도 모델을 유지한다. 갱신 주기와 감쇠율이 기억하는 시간을 직접 계산한다.",
"옵티마이저 갱신 직후",
"마지막 미니배치에 가려진 물체가 몰리면 그 배치가 밀어 준 방향으로 학습이 끝난다. 같은 모델을 한 벌 더 만들어 최근 경로를 부드럽게 따라가게 하면 어떨까? 온라인 모델은 계속 학습하고 평균 모델은 평가용으로 보관한다.",
"처음에는 학습 모델을 복사한다. 스텝마다 기존 평균에 β, 새 파라미터에 1−β를 배정한다. k번 전 기여는 βᵏ 배로 줄어든다. β=0.99면 반감기는 약 69회다. 10스텝마다 한 번만 복사하면 같은 β로 반감기도 약 690스텝이 된다. 스텝 기준 감쇠를 유지하려면 10회 간격의 계수를 β¹⁰으로 바꾼다. 중간 관측을 건너뛰므로 경로까지 같아지지는 않는다.",
"m₀ = θ₀  ·  mₜ = β mₜ₋₁ + (1−β) θₜ",
"초깃값 2에서 두 번 갱신한 파라미터가 4와 3이다. β가 0.9라면 첫 평균은 2.2이고 다음 평균은 2.28이다. 마지막 값 3과 어느 쪽이 좋은지는 검증 데이터로 판단한다.",
"""m = 2.0
for weight in (4.0, 3.0):
    m = 0.9 * m + 0.1 * weight
assert round(m, 2) == 2.28""",
"초깃값:2|첫 평균:2.2|둘째 평균:2.28|최종 원본:3","가중치 한 좌표",
"검출 학습에서 같은 스텝의 원본과 EMA를 eval 모드로 평가한다. 전체 AP, 작은 물체 AP, 조명별 재현율을 같은 검증 세트로 비교한다. PyTorch의 AveragedModel과 get_ema_multi_avg_fn을 쓸 때는 실제 파라미터가 갱신된 뒤 update_parameters를 호출한다. 재시작 파일에는 평균과 갱신 횟수, β를 함께 저장한다.",
"미세조정 직후에는 이전 도메인의 흔적이 오래 남을 수 있다. 짧은 학습에서는 β를 낮추거나 시작 시점을 늦춰 비교한다. BatchNorm 통계는 별도 버퍼다. 복사·평균·재추정 중 어떤 정책을 썼는지 고정한다. 정수 카운터까지 평균하지 않는다.",
"EMA 연구는 평균 모델의 일반화와 교사 역할을 구분해 분석한다. DINO에서는 이 평균이 학생에게 학습 목표를 제공한다. 평가용 복사본만 유지하는 실험과 학습 과정 자체가 달라진다.",
"ema torch dino byol swa","dino-self-distillation swa model-soups"),
Lesson("swa", "확률적 가중치 평균 · SWA", "한 번의 학습에서 어느 시점을 모을까?", "train", "common training",
"학습 후반의 여러 지점을 균등하게 평균한다. 저장 시점과 BatchNorm 재추정에 따라 달라지는 결과를 확인한다.",
"학습 후반 → 평가 직전",
"같은 학습에서 검증 점수가 비슷한 가중치 세 개를 얻었다. 마지막 것만 남기기 전에 세 점의 중심을 평가해 볼 수 있다. 한 번의 학습 안에서 해를 여러 개 모으므로 별도 모델 세 개를 다시 훈련할 필요가 없다.",
"원 논문은 비교적 높은 고정 또는 주기적 학습률로 후반 경로를 탐색한다. 주기적 학습률이라면 매 주기의 같은 위상에서 표본을 모은다. 누적 개수 k와 현재 평균만 있으면 과거 체크포인트 전체를 메모리에 둘 필요가 없다.",
"mₖ = mₖ₋₁ + (θₖ − mₖ₋₁) / k",
"후반 세 지점의 한 좌표가 1, 5, 3.6이면 첫 두 값의 중심은 3이고 최종 평균은 3.2다. 매번 두 수를 반씩 섞으면 최종값은 3.3이다. 이때 마지막 표본의 비중은 1/2로, 의도한 1/3보다 크다.",
"""m = 0.0
for k, w in enumerate([1, 5, 3.6], 1):
    m += (w - m) / k
assert round(m, 2) == 3.2""",
"첫 표본:1|둘째 표본:5|셋째 표본:3.6|SWA:3.2","가중치 한 좌표",
"전체 학습 예산을 고정한다. 예를 들어 100에폭 가운데 마지막 20에폭에서 5에폭마다 갱신하고 같은 예산의 일반 학습과 비교한다. 평균 전후의 검증 손실과 AP를 기록한다. PyTorch에서는 SWALR로 학습률을 관리하고 통계가 필요한 모델은 update_bn으로 훈련용 입력을 다시 통과시킨다.",
"학습률이 이미 거의 0이면 비슷한 점만 모인다. 반대로 초기의 덜 학습된 구간까지 포함하면 평균 성능이 나빠질 수 있다. 마지막 체크포인트의 BN 통계를 그냥 가져온 결과와 새로 추정한 결과를 나란히 기록하면 원인을 구분할 수 있다.",
"Izmailov 등의 실험은 SGD 경로에서 표본을 모으는 방식이다. 평균이 낮은 손실 영역에 머무는지는 두 지점 사이를 보간해 검증 손실을 그려 보면 점검할 수 있다. 두 점의 결과만으로 전체 영역을 보장할 수는 없다.",
"swa torch ema soup rebase","ema-weights model-soups backprop-optimizers"),
Lesson("model-soups", "Model Soups", "여러 번의 미세조정 결과를 한 모델에 담을 수 있을까?", "align", "common training efficiency",
"같은 초기 모델에서 출발한 후보를 균등 평균하거나 검증 성능에 따라 선별한다. 추론 한 번으로 얻는 결과와 앙상블의 차이를 살펴본다.",
"미세조정 후보 선정 → 양자화 전",
"같은 사전학습 모델로 학습률과 증강 강도만 바꿔 세 번 학습했다. 가장 좋은 모델만 배포하면 나머지 두 실험은 버려진다. 모델 수를 늘릴 여유가 없는 장비에서는 후보의 가중치를 미리 평균해 하나의 모델로 평가할 수 있다.",
"Uniform soup은 모든 후보에 같은 비중을 준다. Greedy soup은 검증 점수순으로 시작해 다음 후보를 포함한 평균을 평가한다. 정한 기준을 만족하면 채택하고 채택 개수만 늘린다. 입력에 대해 선형인 모델도 여러 층의 파라미터에 대해서는 곱으로 얽혀 있다. 따라서 가중치 평균과 출력 평균은 일반적으로 다르다. 같은 특징 h를 받는 단일 선형 헤드의 가중치와 편향만 평균하는 경우에는 로짓 평균과 일치하지만, 각 모델의 특징 추출기까지 함께 평균하면 그 등식은 보장되지 않는다.",
"θ′ = θ̄ + (θ후보 − θ̄) / (채택 수 + 1)",
"<strong>왜 출력 앙상블과 다를까? (설명용 계산)</strong> 편향·활성화가 없는 두 층의 스칼라 모델 f(x)=w₂·w₁·x를 생각하자. A=(1, 4), B=(4, 1)이면 두 출력은 각각 4x다. 출력 앙상블도 4x다. 반면 층별 가중치를 평균하면 (2.5, 2.5)이므로 soup의 출력은 6.25x다. 예를 들어 x=1이면 4와 6.25가 된다. 비선형 활성화가 없어도 층 사이의 곱에서 교차항이 생긴다. 아래 계산은 가상의 스칼라 모델이며 실제 성능 개선이 아니다.</p><p><strong>선택 규칙의 설명용 가상 AP.</strong> 후보가 개별 검증 점수순 A, B, C라고 하자. 시작 AP 42.0 → A+B 혼합 평가를 42.4로 가정해 채택 → A+B+C 혼합 평가를 41.8로 가정해 C를 제외한다. AP 숫자는 실제 검출기 측정이 아니며 코드에 입력했다. 채택된 파라미터를 k개 평균한 상태에서만 수식의 분모 k+1을 사용한다.",
"""def model(weights, x):
    return weights[0] * weights[1] * x

weights_a, weights_b = (1, 4), (4, 1)
mean_weights = tuple((a + b) / 2 for a, b in zip(weights_a, weights_b))
for x in (-2, 0, 1, 3):
    ensemble = (model(weights_a, x) + model(weights_b, x)) / 2
    assert ensemble == 4 * x
    assert model(mean_weights, x) == 6.25 * x

# Fictional validation AP values; no detector evaluation.
kept, score = ["A"], 42.0
for name, measured in [("B", 42.4), ("C", 41.8)]:
    if measured > score:
        kept.append(name)
        score = measured
assert kept == ["A", "B"]""",
"A:42|A + B:42.4|A + B + C:41.8","가상 검증 AP · 0~100",
"입력 정규화, 클래스 순서, 기반 체크포인트 해시를 먼저 확인한다. 평균은 FP32에서 계산하고 필요한 BN 통계를 다시 추정한다. 단독 최선, 균등 평균, 탐욕 선택, 출력 앙상블을 동일한 검증 세트에서 비교한다. 후보별 단독 성능으로 순서를 고정하고 허용 기준(예: 엄격한 개선 또는 동률 허용)을 미리 정한다. <a href='https://github.com/mlfoundations/model-soups/blob/main/main.py#L157-L165'>저자 공개 코드</a>는 엄격한 개선(&gt;)만 채택하며, 논문 그림 1 설명의 동률 허용(≥)과는 다르다. 선택 과정에 쓰지 않은 시험 세트로 마지막 한 번을 평가한다. 검출에서는 클래스 순서와 헤드/앵커/후처리를 동일하게 하고 양자화 전후의 AP와 실기기 지연을 따로 확인한다.",
"ResNet과 RegNet처럼 구조가 다르면 좌표별 평균을 정의하기 어렵다. 같은 구조여도 서로 다른 초기화에서 시작하면 채널 대응이 바뀔 수 있다. 같은 기반 모델을 썼어도 두 모델의 중간점에서 손실이 치솟으면 해당 조합을 제외한다.",
"<strong>논문 결과 · 동일 비교군.</strong> <a href='https://proceedings.mlr.press/v162/wortsman22a/wortsman22a.pdf#page=7'>Wortsman 등(ICML 2022) 표 4</a>는 JFT-3B에서 사전학습한 ViT-G/14를 ImageNet에 미세조정한 사례다. 별도의 검증 세트로 선택한 단일 최선 모델은 ImageNet Top-1 90.72%, greedy soup은 90.94%(+0.22%p)다. 다섯 분포 이동 평가(IN-V2, IN-R, IN-Sketch, ObjectNet, IN-A)의 단순 평균은 84.38% → 85.02%(+0.64%p)다. 후보 58개 중 14개가 채택되었다. 시험 세트마다 최선 모델을 골라 비교하는 oracle 행과는 기준이 다르다. 저자는 앙상블과 달리 배포 시 모델 하나를 사용하지만, 이 수치는 특정 분류 실험의 정확도이며 검출 AP 개선이나 목표 NPU의 지연 보장이 아니다. <small>검토: 2026-12-24.</small>",
"soup swa rebase task ties","swa model-merging task-arithmetic weight-space-programming"),
Lesson("task-arithmetic", "Task Arithmetic", "두 작업의 변화량을 더할 때 기준점은 어디인가?", "align", "common alignment training",
"공통 기반 가중치를 빼서 작업별 차분을 만들고 덧셈과 감산을 비교한다. 계수에 따라 평균과 같아지는 조건을 계산한다.",
"작업별 미세조정 후",
"같은 백본에서 출발한 모델 A는 저조도 사진, B는 가려진 사진으로 미세조정했다. 각 결과에서 출발점을 빼면 학습으로 이동한 방향이 남는다. 이 방향을 얼마나 반영할지 계수로 정한다.",
"각 작업 벡터는 미세조정된 텐서에서 공통 기반 텐서를 뺀 것이다. 두 계수가 각각 0.5면 기반 항이 상쇄돼 A와 B의 산술평균과 같다. 각각 1이면 기반에서 이동하는 거리가 달라진다. 음수 계수는 해당 방향과 반대로 이동시키는 실험이다.",
"τᵢ = θᵢ − θ₀  ·  θ′ = θ₀ + ατᴬ + βτᴮ",
"기준값 10에서 A가 14, B가 8이 됐다면 변화량은 +4와 −2다. 둘을 그대로 더하면 12, 반씩 더하면 11이다. 같은 가중치 두 개라도 계수에 따라 다른 결과가 생긴다.",
"""base, a, b = 10, 14, 8
def compose(u, v):
    return base + u * (a - base) + v * (b - base)
assert compose(1, 1) == 12
assert compose(.5, .5) == (a + b) / 2""",
"기반:10|A:14|B:8|합성:12|평균:11","가중치 한 좌표",
"원본과 두 단독 모델을 먼저 평가한다. 검증 세트에서 α, β를 0, 0.5, 1로 바꾼 아홉 조합을 비교한다. 저조도와 가림 성능 외에 정상 조명의 회귀를 별도로 기록한다. 헤드 의미가 다르면 공유 백본만 합성하고 각 헤드를 고정해 평가한다.",
"차분에는 학습 잡음과 원하지 않는 편향도 들어간다. 방향을 빼는 것만으로 데이터 삭제나 망각을 보장할 수 없다. 큰 계수에서 한 작업의 성능이 급락하면 변화량의 크기와 좌표별 부호 충돌을 본다.",
"Ilharco 등의 연구는 사전학습 모델과 미세조정 모델의 차분으로 작업 추가와 억제를 실험했다. 어떤 정보를 어느 층에서 바꿀지 직접 제안하는 편집 실험과는 비교 기준을 따로 둔다.",
"task ties soup rebase lora","model-merging model-soups weight-space-programming"),
Lesson("model-merging", "Model Merging · TIES", "서로 반대로 움직인 가중치를 어떻게 합칠까?", "align", "common alignment efficiency",
"작업 벡터의 작은 변화와 부호 충돌을 분리한다. TIES의 정리·부호 선택·선택 평균을 세 좌표로 계산한다.",
"병합 후보 생성 → 작업별 검증",
"두 분류기를 섞으면 첫 번째 작업의 이득이 사라지는 경우가 있다. 한 좌표를 두 작업이 서로 반대 방향으로 밀었다면 단순 평균에서 변화가 사라질 수 있다. TIES는 남길 방향을 먼저 정한다.",
"공통 기반에서 뺀 각 벡터의 작은 절댓값을 제거한다(Trim). 남은 값의 합으로 좌표별 부호를 고른다(Elect). 그 부호와 일치하는 0이 아닌 값만 평균한다(Disjoint Merge). 마지막으로 병합 강도 λ를 곱해 기반에 더한다.",
"sⱼ = sign(Σᵢ Δᵢⱼ)  ·  θ′ⱼ = θ₀ⱼ + λ mean(Δᵢⱼ | sⱼ Δᵢⱼ > 0)",
"세 작업의 차분이 (4, 0.2, 1), (−2, 3, 0.1), (1, 2, −0.1)이다. 각각 절댓값 상위 두 개만 남긴다. 첫 좌표의 부호는 양수이므로 4와 1만 평균한다. 둘째 좌표는 3과 2, 셋째는 1만 남는다.",
"""rows = [(4, .2, 1), (-2, 3, .1), (1, 2, -.1)]
def trim(row):
    cut = sorted(map(abs, row))[-2]
    return [v if abs(v) >= cut else 0 for v in row]
def elect(col):
    keep = [v for v in col if v * sum(col) > 0]
    return sum(keep) / len(keep) if keep else 0
assert list(map(elect, zip(*map(trim, rows)))) == [2.5, 2.5, 1]""",
"좌표 1:2.5|좌표 2:2.5|좌표 3:1","병합한 변화량 · λ 적용 전",
"같은 모델과 데이터에서 단순 평균, 작업 벡터 합, TIES를 비교한다. 유지 비율과 λ는 검증 세트에서만 정한다. 평균 점수와 가장 크게 악화된 작업의 점수 차이를 함께 기록한다. 위 코드는 합이 0이면 변화량을 0으로 두며 경계 동률은 모두 유지한다.",
"뉴런 순서가 다르면 부호 충돌 자체가 의미 없을 수 있다. 동일 초기화와 텐서 키, 출력 라벨 순서를 확인한다. LoRA는 같은 층의 실제 ΔW를 복원해 비교한다. 인자 A와 B를 따로 평균하면 원래 없던 교차항이 생긴다.",
"TIES 연구는 작은 변화와 부호 충돌을 서로 다른 간섭 원인으로 다룬다. Git Re-Basin은 순열 대칭에 따른 뉴런 대응을 다룬다. 좌표를 맞추는 문제와 그 좌표에서 어떤 값을 남길지는 단계가 다르다.",
"ties task rebase soup lora","task-arithmetic model-soups weight-space-learning lora"),
Lesson("hard-negative-mining", "Hard Negative Mining", "가장 비슷한 오답이 언제 학습에 도움이 될까?", "train", "vision feature training",
"배치 속 가까운 오답을 찾고, 너무 쉬운 쌍과 의심스러운 라벨을 구분한다. 검증 세트로 혼동 개선과 전체 성능을 함께 측정한다.",
"임베딩 학습 · 배치 구성",
"투명 용기에 든 오이와 애호박을 구분해야 하는데 배치에는 음료수만 잔뜩 있다면 대부분의 음성 쌍이 이미 멀다. 손실에 기여할 만한 오답을 배치 안에서 골라 학습 신호를 만든다.",
"기준 샘플 a와 같은 정체성의 p, 다른 정체성의 n을 고른다. 거리가 작을수록 가깝다. d(a,n)이 d(a,p)보다 작으면 hard, 그보다 크면서 마진 안에 들면 semi-hard다. Batch-hard는 기준마다 가장 먼 양성과 가장 가까운 음성을 고른다. 자기 자신은 양성에서 제외한다.",
"L = max(0, d(a,p) − d(a,n) + m)",
"제곱 유클리드 거리로 양성이 0.30, 마진이 0.20이다. 음성 거리가 0.18이면 손실은 0.32, 0.42이면 0.08, 0.85이면 0이다. 가운데 사례가 semi-hard다. 거리 함수를 바꾸면 같은 마진의 의미도 달라진다.",
"""positive, margin = .30, .20
negatives = [.18, .42, .85]
loss = [max(0, positive - n + margin) for n in negatives]
assert [round(x, 2) for x in loss] == [.32, .08, 0]""",
"Hard:0.32|Semi-hard:0.08|Easy:0","삼중항 손실",
"예컨대 16개 품목을 4장씩 뽑으면 배치 64장에서 기준 하나당 양성 3개와 음성 60개가 생긴다. 촬영 세션을 섞고 동일 영상을 복사한 프레임은 제거한다. 무작위·semi-hard·batch-hard를 같은 배치 예산에서 비교한다. 혼동 품목의 Recall@1과 전체 FMR을 함께 기록한다.",
"가장 가까운 음성은 라벨 오류일 수 있다. 포장 단위와 개별 상품을 같은 것으로 볼지 먼저 결정한다. 반복해서 뽑히는 상위 음성 쌍을 사람이 확인한다. 모든 음성을 쓰는 지도 대조학습에서는 온도가 어려운 음성에 주어지는 비중에도 영향을 준다.",
"FaceNet은 온라인 삼중항 선택을, Hermans 등은 배치 내부에서 어려운 쌍을 고르는 전략을 다룬다. 논문 간 수치를 비교하기 전에 백본, 분할, 거리 정의와 평가 프로토콜부터 맞춘다.",
"face hard supcon metric arc","metric-learning similarity-threshold open-set-ood"),
Lesson("open-set-ood", "Open-set Recognition과 OOD", "처음 보는 물체와 낯선 촬영 조건을 구분할 수 있을까?", "eval", "vision feature safety",
"미등록 클래스 거부와 입력 분포 변화 탐지를 분리한다. 알려진 물체를 얼마나 유지하면서 미지 입력을 거르는지 측정한다.",
"검증 → 거부 임계값 설정",
"학습에 없던 과일을 처음 본 경우와 익숙한 과일을 적외선 카메라로 찍은 경우를 생각해 보자. 앞은 클래스 집합이 바뀌었고 뒤는 촬영 분포가 달라졌다. 후자도 인식해야 하는 제품이라면 무조건 거부하는 정책은 손해다.",
"개방집합 인식은 알려진 클래스를 분류하면서 미등록 클래스를 거부한다. OOD 탐지는 정해 둔 기준 분포에서 벗어났는지를 판단한다. 가장 단순한 기준선은 최대 소프트맥스 확률(MSP)이다. 임베딩에서는 등록 벡터와의 최대 코사인 유사도도 비교할 수 있다.",
"수락 조건  maxₖ p(k | x) ≥ t  ·  미지 수락률 = 수락한 미지 수 / 전체 미지 수",
"알려진 사진 100장 중 92장을 수락하고 그중 87장을 맞혔다. 미지 40장 중 8장도 통과했다. 알려진 입력 유지율은 92%, 알려진 입력의 정분류·수락률은 87%, 미지 수락률은 20%다. 수락된 알려진 입력만 보면 정확도는 약 94.6%로 보인다.",
"""known, accepted, correct = 100, 92, 87
unknown, leaked = 40, 8
assert correct / known == .87
assert round(correct / accepted, 3) == .946
assert leaked / unknown == .2""",
"알려진 입력 유지:92|정분류 및 수락:87|미지 입력 수락:20","비율(%) · 분모는 본문 참조",
"기존 품목의 새 촬영 세션, 외형이 비슷한 미등록 품목, 완전히 다른 물체, 센서 변화 네 그룹을 분리한다. 검증에 쓴 미지 품목과 시험용 미지 품목도 겹치지 않게 한다. 알려진 입력 유지율을 같은 수준으로 맞춘 뒤 그룹별 미지 수락률과 검토 대기량을 비교한다.",
"분포 밖에서도 softmax가 과신할 수 있다. 에너지 점수는 로짓의 절대 수준에도 반응한다. E = −T log Σ exp(zₖ/T)를 쓰면 보통 낮은 쪽을 분포 안으로 보며 점수 방향을 명시해야 한다. 갤러리 확장이나 양자화 후에는 임계값을 재검증한다.",
"OpenMax는 열린 클래스 집합의 문제를 다루고, MSP·ODIN·에너지 기반 연구는 다른 점수와 입력 처리 전략을 비교한다. 어느 범위까지 정상으로 정의했는지에 따라 같은 사진의 정답이 달라진다.",
"open msp odin energy oe","similarity-threshold hard-negative-mining evaluation-benchmarks test-time-adaptation", date="2026-12-14"),
Lesson("roofline", "Roofline 모델과 메모리 대역폭", "연산량을 절반으로 줄여도 지연이 그대로인 이유", "infer", "common on-device efficiency",
"연산량과 이동 바이트를 나눠 병목을 추정한다. 가속기의 처리량 상한과 실행 시간 하한을 실제 프로파일과 비교한다.",
"백본 선정 → 장비 프로파일링",
"중간 특징 맵을 외부 메모리에 두 번 기록하는 경량 모델은 곱셈이 적어도 느릴 수 있다. 가속기가 계산할 수 있는 양과 데이터가 도착하는 속도 두 가지가 처리량을 제한한다.",
"관찰할 메모리 경계를 먼저 정한다. 외부 DRAM을 기준으로 연산 수 F를 읽고 쓴 바이트 Q로 나눈 값이 연산 집약도 I다. 같은 정밀도에서 계산 상한 P와 지속 대역폭 B를 사용한다. P/B보다 왼쪽이면 대역폭 상한이 더 낮다.",
"I = F / Q  ·  처리량 ≤ min(P, B I)  ·  시간 ≥ max(F / P, Q / B)",
"가상 장비가 초당 4조 연산, 20 GB/s를 낸다고 하자. 연산 20억 회와 전송 40 MB는 각각 0.5 ms와 2 ms가 걸린다. 연산만 반으로 줄여도 하한은 2 ms다. 전송량만 10 MB로 줄이면 하한이 0.5 ms가 된다. 여기서는 십진 단위와 MAC당 2연산을 사용한다.",
"""def bound_ms(ops, size):
    return 1000 * max(ops / 4e12, size / 20e9)
assert bound_ms(2e9, 40e6) == 2
assert bound_ms(1e9, 40e6) == 2
assert bound_ms(2e9, 10e6) == .5""",
"원본:2|연산 절반:2|전송 ¼:0.5","시간 하한(ms)",
"같은 입력 크기와 배치에서 준비 실행 후 장비 완료를 기다려 지연을 잰다. 연산자별 실행 위치와 DRAM 카운터를 수집하고, 융합 전후 쓰기 횟수와 p50·p95를 비교한다. 중간 결과가 SRAM에 남는다면 논리적 텐서 크기를 모두 더한 값보다 외부 트래픽이 작다.",
"하한을 실측 지연으로 해석하지 않는다. 작은 커널, 코어 이용률, 동기화, 온도에 따른 클럭 제한이 남는다. INT8 TOPS와 FP16 연산 수를 섞거나 한쪽에서만 MAC을 두 번 세면 비교가 어긋난다.",
"Williams 등의 Roofline은 연산 집약도에 따른 상한 모델이다. 모바일 CNN의 depthwise 연산은 채널 간 재사용이 제한되므로 실제 하드웨어에서 일반 합성곱과 비교할 가치가 있다.",
"roof survey mobile mobile2 one","efficient-backbone mobile-runtime structural-reparameterization"),
Lesson("structural-reparameterization", "Structural Re-parameterization", "학습용 세 갈래를 배포용 합성곱 하나로 바꾸기", "infer", "vision on-device arch",
"RepVGG의 Conv–BN 접기와 병렬 커널 덧셈을 직접 계산한다. 변환 후 출력 일치와 정수 양자화 오차를 따로 점검한다.",
"학습 완료 → 배포 그래프 변환",
"같은 입력에 3×3 합성곱, 1×1 합성곱, 항등 경로를 각각 적용해 더한 뒤 ReLU를 통과시킨다. 각 경로의 BN 통계를 고정하면 합산 전에는 아핀 연산만 남는다. 이때 세 경로를 한 커널과 한 편향으로 합칠 수 있다.",
"출력 채널마다 a = γ / √(분산 + ε)를 계산한다. Conv에는 a를 곱하고 편향에 평균과 β를 반영한다. 1×1 커널은 3×3 중앙에 놓고 나머지는 0으로 둔다. 항등 경로는 대응되는 입출력 채널의 중앙만 1인 커널로 표현한 뒤 BN을 접는다.",
"W′ = a W  ·  b′ = a(b − μ) + β  ·  W배포 = Σ W′  ·  b배포 = Σ b′",
"한 채널에서 중심 외 가중치를 0으로 두자. BN을 접은 세 경로가 2x+1, 3x−2, x라면 합은 6x−1이다. 입력 2에서는 각 경로가 5, 4, 2를 내며 합과 단일 경로가 모두 11이다.",
"""def branches(x):
    return (2*x + 1) + (3*x - 2) + x
for x in [-2, 0, 2]:
    assert branches(x) == 6*x - 1
assert branches(2) == 11""",
"3×3:5|1×1:4|항등:2|단일 커널:11","입력 2에서 활성화 전 출력",
"원본을 eval 모드로 고정하고 복사본만 변환한다. 같은 실제 입력과 경계 픽셀 테스트에서 로짓의 최대 절대 오차를 확인한다. 허용 오차 안이면 배포 그래프를 내보낸 뒤 다시 비교한다. PTQ는 변환된 그래프에서 보정하고 장비의 커널 실행 수와 지연을 측정한다.",
"합산 전 개별 ReLU가 있다면 선형 결합이 성립하지 않는다. stride·padding·group과 공간 정렬도 맞아야 한다. FP32에서 등가여도 반올림과 커널 범위 변화로 INT8에서는 오차가 커질 수 있다.",
"RepVGG와 MobileOne은 학습 그래프와 추론 그래프를 다르게 설계한다. 일반 컴파일러의 연산자 융합은 중간 메모리 쓰기를 줄이면서도 내부 연산은 남길 수 있다. 두 방식의 실제 결과를 그래프와 프로파일에서 구분한다.",
"rep one repq mobile2 jacob","efficient-backbone roofline quantization-error"),
Lesson("quantization-error", "양자화 오차 분석과 혼합 정밀도", "한 층만 FP16으로 복구한다면 어디를 고를까?", "infer", "vision on-device efficiency",
"출력 오차가 큰 층과 최종 정확도에 민감한 층을 구분한다. 한 층씩 복구한 결과와 실행 지연을 함께 비교한다.",
"PTQ 보정 후 → 배포 검증",
"층별 오차가 가장 큰 곳부터 FP16으로 바꾸면 정확도가 회복될까? 뒤쪽 연산이 잡음을 상쇄할 수도 있고 작은 차이가 두 클래스의 순위를 뒤집을 수도 있다. 오차 크기와 실제 성능 민감도를 별도로 측정한다.",
"첫 실험에서는 동일한 FP 입력을 한 층에 넣고 양자화 후 복원한 출력과 비교한다. 둘째 실험에서는 누적 오차를 포함한 전체 INT8 모델에서 해당 층만 복구한다. 복원한 활성값의 축·스케일·영점을 맞춘 뒤 원소별 오차와 방향 변화를 계산한다.",
"MSE = Σᵢ (yᵢ − ŷᵢ)² / n  ·  회복량 = AP복구 − AP전체INT8",
"가상 기준선은 FP32 40.0 AP, INT8 38.0 AP다. 한 층씩 복구한 AP가 A 38.2, B 39.4, C 39.1이면 B의 회복량은 1.4%p다. 추가 지연 예산이 0.5 ms이고 B만 0.9 ms가 걸린다면 C가 더 좋은 후보일 수 있다.",
"""trials = {"A": (38.2, .2), "B": (39.4, .9), "C": (39.1, .4)}
valid = {k: ap for k, (ap, ms) in trials.items() if ms <= .5}
assert max(valid, key=valid.get) == "C"
assert round(valid["C"] - 38, 1) == 1.1""",
"A:0.2|B:1.4|C:1.1","기준선 대비 AP 회복량(%p)",
"보정 세트를 고정하고 검증 데이터에서 후보를 추린다. 임베딩은 코사인 유사도뿐 아니라 이웃 순위가 뒤집힌 비율도 기록한다. 층을 묶어 재컴파일한 후 입력 복사부터 후처리까지의 지연과 메모리를 다시 잰다. 최종 설정은 별도 시험 세트로 확인한다.",
"개별 회복량의 합은 조합 효과를 보장하지 않는다. FP16 경계가 추가되면 변환 비용이 생기고 일부 연산은 CPU로 이동할 수 있다. 0 벡터의 코사인 값은 정의되지 않으므로 별도 집계한다.",
"HAWQ 계열은 손실 곡률로 정밀도 배치의 민감도를 추정한다. 여기서 사용한 단일 층 복구는 직접 다시 평가하는 방식이다. 두 접근은 필요한 계산 예산이 다르다.",
"jacob white hawq hawq2 obc","ondevice-quantization calibration structural-reparameterization qat"),
Lesson("test-time-adaptation", "테스트 시점 적응 · TTA", "어두워진 카메라에서 모델의 확신을 높이면 정답도 늘까?", "align", "common training safety",
"정답이 없는 입력으로 모델을 갱신하는 Tent의 순서를 따라간다. 오답의 엔트로피도 줄어드는 이유를 계산하고, 연속 영상에서 적응을 멈출 조건을 설계한다.",
"배포 후 · 입력 분포가 바뀔 때",
"""조명이 바뀐 뒤 카메라가 토마토를 자꾸 사과라고 판단한다. 같은 토마토가 여러 프레임에 걸쳐 화면을 채운다. 비슷한 오답을 반복해서 학습하면 어떻게 될까?</p>
    <p>테스트 시점 적응(Test-Time Adaptation)은 배포 후 들어온 데이터로 모델의 상태나 일부 파라미터를 바꾼다. 여기서는 학습 원본과 정답 라벨을 쓰지 않는 온라인 분류를 다룬다. 여러 변환을 거친 사진의 예측을 평균하는 테스트 시점 증강(Test-Time Augmentation)도 TTA로 줄여 쓰므로, 먼저 다음 입력에 무엇이 남는지 확인하자.</p>
    <p>조명만 달라졌다면 기존 품목을 잘 구별하는 것이 목표다. 처음 보는 품목이라면 <a href="open-set-ood.html">미등록 입력의 거부</a>부터 검토한다. 분류기에 없는 정답을 기존 클래스 중 하나로 확신하게 만들 위험이 있다.""",
"""Tent는 한 배치에 들어온 B개 입력 각각의 클래스 확률 pᵢₖ로 엔트로피를 구한 뒤 평균한다. 예측이 한 클래스에 몰릴수록 그 입력의 엔트로피가 낮아진다. 배치 전체의 평균 확률을 먼저 구하면 다른 목적함수가 된다. 예를 들어 두 장이 서로 다른 클래스를 확률 1로 예측하면 각 엔트로피는 0이지만 두 분포의 평균은 (0.5, 0.5)라서 엔트로피가 ln 2다.</p>
    <p><strong>저자 구현의 한 스텝.</strong> <a href="https://github.com/DequanWang/tent/blob/master/tent.py">tent.py</a>의 <code>configure_model</code>은 BatchNorm2d가 현재 배치 통계를 사용하게 하고, 학습 대상은 해당 층의 배율 γ와 편향 β로 제한한다. <code>forward_and_adapt</code>는 현재 배치의 로짓을 구하고 손실을 역전파해 파라미터를 갱신한 뒤, 처음 구했던 로짓을 반환한다.</p>
    <p>따라서 <code>steps=1</code>이고 상태를 유지하면 현재 배치의 통계는 지금 예측에 쓰이고, 새 γ와 β는 다음 배치부터 쓰인다. 같은 배치를 갱신 뒤 다시 추론하면 연산량과 평가 조건이 달라진다. 매번 원상 복구하는 옵션도 구분해서 기록한다.""",
"L = −(1/B) Σᵢ Σₖ pᵢₖ ln pᵢₖ　·　(γ, β) ← (γ, β) − η ∇L　(단순 경사하강 예시)",
"""<strong>설명용 가정.</strong> 실제 정답은 토마토다. 두 번의 예측에서 (사과, 토마토) 확률을 (0.60, 0.40)과 (0.95, 0.05)로 가정한다. 두 번 모두 틀렸지만 엔트로피는 0.673에서 0.199로 줄었다. 정답의 음의 로그 확률은 오히려 0.916에서 2.996으로 커졌다. 자연로그를 썼으며 단위는 nat이다. 두 확률은 임의로 고른 값이다.</p>
    <p>왜 이런 방향이 가능할까? 사과와 토마토의 로짓 차이를 d, 사과 확률을 p = sigmoid(d)라 하면 dH/dd = −d·p(1−p)다. 사과를 더 선호하는 d &gt; 0에서 d를 직접 경사하강으로 갱신하면 d가 더 커진다. 실제 Tent에서는 여러 입력이 γ와 β를 공유하므로 개별 입력이 항상 이렇게 움직이지는 않는다. 아래 정답 손실은 사후 평가에만 쓴다.""",
"""from math import log

def scores(p_apple):
    p_tomato = 1 - p_apple
    entropy = -sum(p * log(p) for p in (p_apple, p_tomato))
    return entropy, -log(p_tomato)

h0, nll0 = scores(0.60)
h1, nll1 = scores(0.95)
assert h1 < h0 and nll1 > nll0
assert [round(x, 3) for x in (h0, h1, nll0, nll1)] == [
    0.673, 0.199, 0.916, 2.996
]""",
"엔트로피 A:0.673|엔트로피 B:0.199|정답 손실 A:0.916|정답 손실 B:2.996","자연로그 손실(nat) · A와 B는 가정한 두 예측",
"""<strong>제품 적용 가설.</strong> 조명 변화에는 배치 통계만 바꿔도 도움이 될 수 있지만, 한 품목이 오래 보이면 그 통계가 해당 품목에 치우칠 수 있다. 주간 → 야간 → 같은 물체의 연속 프레임 → 주간 순서로 촬영한 세션을 보존한다. 학습률과 중단 기준을 고를 세션과 최종 평가 세션을 분리한다.</p>
    <p>같은 초기 모델로 ① 완전 고정, ② 현재 배치 통계만 사용, ③ 통계와 γ·β를 함께 갱신하는 세 조건을 비교한다. ①과 ②의 차이에서 통계 효과를, ②와 ③의 차이에서 파라미터 갱신 효과를 본다. 조건을 바꿀 때 모델과 옵티마이저를 함께 초기화한다. 각 실험 안에서는 장면이 바뀌어도 상태를 유지한 결과와 세션마다 초기화한 결과를 구분한다.</p>
    <p>배치 크기와 프레임 간격을 고정하고, 시간순 예측을 저장한 뒤에만 정답과 대조한다. 야간 정확도, 주간 복귀 후 품목별 재현율, 미등록 수락률을 따로 집계한다. 장치·정밀도·배치를 명시하고 프레임을 모으는 시간과 전처리, 추론, 역전파, 후처리를 포함한 p95 지연 및 최대 메모리를 잰다. BN을 합성곱에 접은 추론 전용 NPU 그래프라면 통계와 γ·β를 갱신할 수 있는 경로가 있는지 먼저 확인한다.""",
"한 클래스의 예측 비중이 급증해도 실제로 같은 물체를 오래 보고 있을 수 있다. 검증 세션에서 정한 쏠림 기준을 연속해서 넘으면 갱신을 멈추고 동결 모델로 복귀하는 정책을 시험한다. 모델과 옵티마이저를 모두 복원한 뒤 같은 입력에서 초기 출력이 재현되는지 확인한다. 엔트로피만으로 배포 성공을 판단하지 않는다.",
"""<strong>논문 결과.</strong> <a href="https://openaccess.thecvf.com/content/CVPR2026/papers/Kim_AcTTA_Rethinking_Test-Time_Adaptation_via_Dynamic_Activation_CVPR_2026_paper.pdf">AcTTA (CVPR 2026, 표 2)</a>는 ImageNet-C의 15종 손상, 강도 5, ViT-B/16, 배치 128에서 세 시드 평균 분류 오류율을 보고했다. 정규화 계수만 갱신한 Tent는 53.85%, 활성함수 중심과 양쪽 기울기 계수까지 함께 갱신한 AcTTA는 52.37%였다. 오류율 차이는 1.48%p다. 학습률을 10배로 바꾼 별표 행은 비교에서 제외했다. 이 결과를 단일 프레임 카메라의 개선 폭으로 쓸 수 없다.</p>
    <p>SAR 연구는 작은 배치와 시간에 따른 클래스 불균형에서 적응이 불안정해질 수 있음을 보여준다. EATA는 신뢰할 수 있고 중복이 적은 입력을 선별하며, CoTTA는 일부 파라미터를 원래 상태로 확률적으로 복구한다. 어떤 방법이 유리한지 판단할 때는 입력 순서와 초기화 주기, 하이퍼파라미터 선택에 정답을 썼는지부터 대조한다.""",
"tent cotta eata sar pitfalls actta","open-set-ood normalization structural-reparameterization mobile-runtime", date="2026-12-14"),
Lesson("repvit", "RepViT · 모바일 CNN의 배포 변환", "분류 헤드가 두 개인데 왜 배포 모델에는 하나만 남을까?", "arch", "vision arch on-device efficiency",
"RepViT-M1.0의 깊이별 합성곱과 증류 헤드를 각각 병합한다. 합성 입력으로 변환 오차를 확인하고, ImageNet 정확도와 장치 지연을 해석한다.",
"학습 완료 → 내보내기 전",
f"""카메라용 분류기에 RepViT-M1.0의 증류 체크포인트를 불러오자 파라미터가 730만 개가 넘는다. 논문 표에는 680만 개라고 쓰여 있다. 가중치 파일을 잘못 고른 걸까? 먼저 학습 그래프와 배포 그래프가 각각 어떤 연산을 포함하는지 확인하자.</p>
    <p>RepViT는 경량 비전 트랜스포머에서 공간과 채널을 나눠 처리하는 설계를 가져온 CNN이다. <a href="{REPVIT_SOURCE}/model/repvit.py#L313-L346">저자 코드의 M1.0</a>에 224×224 이미지를 넣으면 첫 두 합성곱이 가로세로를 각각 두 번 절반으로 줄인다. 네 단계의 특징맵은 56×56×56 → 28×28×112 → 14×14×224 → 7×7×448 순이다. 표기는 높이×너비×채널이다.</p>
    <p>첫 보폭 1 블록에서는 채널별로 이웃 픽셀을 섞고, SE가 입력에 따라 채널을 조절한다. 이어 1×1 합성곱으로 56채널을 112채널로 늘리고 GELU를 거쳐 56채널로 줄인 뒤 채널 혼합기의 입력을 더한다. SE는 일부 블록에만 있다. 보폭 2 블록은 해상도가 달라져 아래 항등 경로를 그대로 쓸 수 없다.""",
f"""<strong>공간 경로는 더한다.</strong> <a href="{REPVIT_SOURCE}/model/repvit.py#L83-L121">RepVGGDW</a>에는 3×3 depthwise와 그 뒤의 BN, 편향이 있는 1×1 depthwise, 항등 경로가 있다. 세 출력을 더한 뒤 다시 BN을 적용한다. 평가 모드에서 첫 BN을 3×3에 접은 결과를 K₃, b₃라고 하자. 1×1 가중치 K₁은 3×3 중앙에 놓고, 항등 커널 I는 중앙만 1로 둔다. 세 경로를 더한 뒤 마지막 BN의 배율 a = γ/√(분산 + ε)와 평균 μ, 편향 β를 적용한다. 여기서 1×1은 채널별 필터다. 뒤에서 여러 채널을 섞는 1×1과 역할이 다르다.</p>
    <p><strong>분류 헤드는 평균한다.</strong> 전역 평균 풀링으로 얻은 448차원 특징 h가 두 헤드에 공통으로 들어간다. <a href="{REPVIT_SOURCE}/model/repvit.py#L162-L215">증류 옵션을 켠 분류기</a>는 학습 때 두 출력을 따로 반환하고 평가 때 두 로짓을 평균한다. 각 헤드의 BN을 선형층에 먼저 접으면 (W₁h+b₁ + W₂h+b₂)/2를 하나의 선형층으로 계산할 수 있다. softmax를 각 헤드에 먼저 적용한 뒤 확률을 평균하면 일반적으로 값이 달라진다.""",
"K = a·(K₃ + pad(K₁) + I)　·　b = a·(b₃ + b₁ − μ) + β",
"""<strong>설명용 계산.</strong> 한 채널의 3×3 필터에서 중앙과 오른쪽만 각각 2와 −1이고 편향은 1이다. 중앙 입력 3, 오른쪽 입력 2라면 출력은 5다. 1×1 경로는 0.5×3 + 0.5 = 2, 항등 경로는 3이다. 바깥 BN의 a = 0.5, μ = 2, β = 1이면 최종 출력은 5다. 병합 커널의 중앙은 1.75, 오른쪽은 −0.5, 편향은 0.75다. 아래 코드는 오른쪽 이웃이 패딩인 경우도 확인한다.""",
"""def branches(center, right):
    spatial = 2 * center - right + 1
    point = 0.5 * center + 0.5
    return 0.5 * (spatial + point + center - 2) + 1

def fused(center, right):
    return 1.75 * center - 0.5 * right + 0.75

for pair in [(3, 2), (3, 0), (0, 0), (-2, 4)]:
    assert branches(*pair) == fused(*pair)
assert fused(3, 2) == 5
assert fused(3, 0) == 6""",
"내부 · 세 경로:5|내부 · 병합:5|경계 · 세 경로:6|경계 · 병합:6","가상 입력의 최종 출력값",
f"""<strong>코드 검증 · 2026-12-21.</strong> <a href="https://github.com/THU-MIG/RepViT/releases/download/v1.0/repvit_m1_0_distill_300e.pth">저자 공개 M1.0 증류 가중치(300에폭)</a>를 불러와 원본은 보존하고 복사본에만 <a href="{REPVIT_SOURCE}/utils.py#L227">replace_batchnorm</a>을 적용했다. CPU FP32, 단일 스레드, PyTorch 2.8.0, torchvision 0.23.0, timm 0.9.16에서 확인했다. RepVGGDW 23개가 각각 단일 합성곱이 되면서 Conv2d 모듈 수는 126개에서 103개로, Linear는 2개에서 1개로 바뀌었다. 등록 파라미터 수는 7,302,796개에서 6,810,312개로 줄었다. 뒤의 수를 백만 단위 소수 첫째 자리로 반올림하면 논문 표의 6.8M과 일치한다.</p>
    <p>배치 1의 3×224×224 입력을 사용했다. 모두 0인 입력, 좌상단 세 채널만 1인 입력, 시드 21의 표준정규 입력에서 변환 전후 로짓의 최대 절대 차이는 각각 약 1.53×10⁻⁵, 1.67×10⁻⁵, 8.34×10⁻⁶이었다. 이 검사는 세 입력에서 부동소수점 변환을 점검한다. 실제 사진의 분류 정확도와 정수 커널 속도는 별도 평가가 필요하다.</p>
    <details><summary>저자 저장소에서 검증하기 · Python과 PyTorch</summary><p>저자 저장소 커밋 298f420의 루트에 위 파일을 원래 이름으로 놓고 실행한다. 계산 환경에 따라 마지막 자릿수가 달라질 수 있다.</p><pre class="eq" style="white-space:pre-wrap;overflow-wrap:anywhere">{escape(REPVIT_CHECK)}</pre></details>
    <p><strong>제품 적용 가설.</strong> 합성곱을 합쳐도 SE와 GELU의 실행 위치에 따라 전체 지연이 달라질 수 있다. 동일한 실제 촬영 세션으로 FP32 원본, 병합본, 내보낸 그래프, INT8 변환본을 순서대로 비교한다. PTQ는 병합본에서 다시 보정한다. 목표 NPU와 컴파일러 버전을 고정하고 배치 1에서 예열 후 장치 동기화를 포함해 추론 전용과 전처리·복사·후처리 포함 p95를 따로 잰다. CPU 전환 횟수와 조명별 재현율도 기록한다.""",
"훈련 모드의 배치 통계는 입력에 따라 바뀐다. 고정된 이동 통계를 쓰는 평가 모드에서 비교한다. 바깥 BN을 빼먹거나 두 헤드의 가중치만 평균하고 편향을 버리면 로짓이 달라진다. 입력 의존적인 SE나 GELU는 이 덧셈으로 제거할 수 없다.",
"""<strong>논문 결과.</strong> <a href="https://openaccess.thecvf.com/content/CVPR2024/papers/Wang_RepViT_Revisiting_Mobile_CNN_From_ViT_Perspective_CVPR_2024_paper.pdf">CVPR 2024 표 1·2</a>에서 RepViT-M1.0의 ImageNet-1K 224×224, 300에폭 Top-1은 증류 없이 78.6%, RegNetY-16GF 교사로 증류하면 80.0%다. 차이는 1.4%p다. 증류 450에폭의 80.3%를 비교하면 학습 기간도 달라진다.</p>
    <p>논문의 1.0 ms는 iPhone 12, Core ML Tools, 배치 1에서 보고한 분류 모델 지연이다. 해당 측정 설명에는 연산별 정밀도와 카메라 전후처리 포함 범위가 명시되지 않았다. 다른 NPU의 INT8 지연이나 카메라 전체 처리 시간으로 환산하지 않는다.""",
"repvit repvitcode exportrep rep one mobile2 repq","efficient-backbone knowledge-distillation structural-reparameterization peft-adapters quantization-error", date="2026-12-21"),
]

SOURCES = {
    "repvit": ("2307.09283", "RepViT: Revisiting Mobile CNN From ViT Perspective (CVPR 2024)"),
    "repvitcode": (REPVIT_SOURCE + "/model/repvit.py", "RepViT · 저자 모델 구현"),
    "exportrep": (REPVIT_SOURCE + "/export_coreml.py", "RepViT · Core ML 변환 코드"),
    "tent": ("2006.10726", "Tent · Fully Test-time Adaptation by Entropy Minimization (ICLR 2021)"),
    "cotta": ("2203.13591", "Continual Test-Time Domain Adaptation (CVPR 2022)"),
    "eata": ("2204.02610", "Efficient Test-Time Model Adaptation without Forgetting (ICML 2022)"),
    "sar": ("2302.12400", "Towards Stable Test-Time Adaptation in Dynamic Wild World (ICLR 2023)"),
    "pitfalls": ("2306.03536", "On Pitfalls of Test-Time Adaptation (ICML 2023)"),
    "actta": ("2603.26096", "AcTTA · Rethinking Test-Time Adaptation via Dynamic Activation (CVPR 2026)"),
    "ema": ("2411.18704", "Exponential Moving Average of Weights in Deep Learning"),
    "torch": ("https://docs.pytorch.org/docs/main/generated/torch.optim.swa_utils.AveragedModel.html", "PyTorch · AveragedModel"),
    "dino": ("2104.14294", "Emerging Properties in Self-Supervised Vision Transformers"),
    "byol": ("2006.07733", "Bootstrap Your Own Latent"),
    "swa": ("1803.05407", "Averaging Weights Leads to Wider Optima and Better Generalization"),
    "soup": ("https://proceedings.mlr.press/v162/wortsman22a.html", "Model soups · ICML 2022"),
    "rebase": ("2209.04836", "Git Re-Basin"),
    "task": ("2212.04089", "Editing Models with Task Arithmetic"),
    "ties": ("2306.01708", "TIES-Merging"),
    "lora": ("2106.09685", "LoRA"),
    "face": ("1503.03832", "FaceNet"),
    "hard": ("1703.07737", "In Defense of the Triplet Loss for Person Re-Identification"),
    "supcon": ("2004.11362", "Supervised Contrastive Learning"),
    "metric": ("2003.08505", "A Metric Learning Reality Check"),
    "arc": ("1801.07698", "ArcFace"),
    "open": ("1511.06233", "Towards Open Set Deep Networks"),
    "msp": ("1610.02136", "A Baseline for Detecting Misclassified and Out-of-Distribution Examples"),
    "odin": ("1706.02690", "ODIN"),
    "energy": ("2010.03759", "Energy-based Out-of-distribution Detection"),
    "oe": ("1812.04606", "Deep Anomaly Detection with Outlier Exposure"),
    "roof": ("https://doi.org/10.1145/1498765.1498785", "Roofline · Communications of the ACM"),
    "survey": ("1703.09039", "Efficient Processing of Deep Neural Networks"),
    "mobile": ("1704.04861", "MobileNets"),
    "mobile2": ("1801.04381", "MobileNetV2"),
    "one": ("2206.04040", "MobileOne"),
    "rep": ("2101.03697", "RepVGG"),
    "repq": ("2311.05317", "RepQ"),
    "jacob": ("1712.05877", "Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference"),
    "white": ("2106.08295", "A White Paper on Neural Network Quantization"),
    "hawq": ("1905.03696", "HAWQ"),
    "hawq2": ("1911.03852", "HAWQ-V2"),
    "obc": ("2208.11580", "Optimal Brain Compression"),
}

def citation(key):
    target, name = SOURCES[key]
    if not target.startswith("https://"):
        target = "https://arxiv.org/abs/" + target
    return f'<a href="{target}">{escape(name)}</a>'

def plot(item):
    values = [pair.split(":") for pair in item.bars.split("|")]
    ceiling = 100 if item.unit.startswith(("가상 검증", "비율")) else max(float(v) for _, v in values)
    desc = escape(item.unit + " · " + item.bars.replace("|", ", "), quote=True)
    rows = []
    for i, (label, value) in enumerate(values):
        width = 268 * float(value) / ceiling
        rows.append(f'''<g transform="translate(0 {i*38+6})">
          <text x="8" y="21">{escape(label)}</text>
          <rect x="142" y="7" width="268" height="16" rx="3" fill="var(--rule)"/>
          <rect x="142" y="7" width="{width:.2f}" height="16" rx="3" fill="var(--accent)"/>
          <text x="470" y="21" text-anchor="end">{value}</text></g>''')
    return f'''<figure><svg viewBox="0 0 480 {len(rows)*38+12}" role="img" aria-label="{desc}" style="width:100%;display:block">
    <g fill="var(--ink)" font-size="15">{''.join(rows)}</g></svg>
    <figcaption>설명용 예제 · {escape(item.unit)} · 막대는 0에서 시작한다.</figcaption></figure>'''

def render(item, titles):
    links = ' · '.join(f'<a href="{k}.html">{escape(titles[k])}</a>' for k in item.related.split())
    parts = [
        ("문제가 생기는 순간", f'<p>{item.start}</p>'),
        ("계산 원리", f'<p>{item.mechanism}</p><div class="eq"><span class="cap">핵심 식</span>{escape(item.formula)}</div>'),
        ("숫자로 확인하기", f'<p>{item.example}</p>{plot(item)}<details open><summary>Python 3으로 계산 확인</summary><pre class="eq" style="white-space:pre-wrap;overflow-wrap:anywhere">{escape(item.code)}</pre></details>'),
        ("실험 설계와 실패 조건", f'<p>{item.protocol}</p><div class="note"><b>주의할 점</b> {item.risk}</div>'),
        ("연구 결과의 해석", f'<p>{item.evidence}</p><p>이어서 읽기 · {links}</p>'),
    ]
    body = '\n'.join(f'<section><h2><span class="n">{i:02}</span>{name}</h2>{markup}</section>' for i, (name, markup) in enumerate(parts, 1))
    colors = {"arch": ("#126554", "#75dfbe"), "train": ("#24654c", "#8ad7b6"), "align": ("#6441a0", "#c7afff"),
              "infer": ("#105c95", "#98ceff"), "eval": ("#92411d", "#ffb284")}
    light, dark = colors[item.stage]
    def palette(tokens):
        return dict(zip("paper panel ink ink-soft ink-faint rule rule-strong accent accent-fill accent-line muted muted-fill warn".split(), tokens.split()))
    write(item.slug + ".html", title=item.title, eyebrow="AI Concepts · 실무 노트", h1=escape(item.title),
          subtitle=item.question, dek=item.summary, spec=[("적용 시점", item.when), ("예제", "Python 3 · 표준 문법"), ("근거", "원문과 가상 계산 구분")],
          body=body, reading=[citation(k) for k in item.refs.split()], date=item.date,
          light=palette(f"#fafaf7 #f1f1ed #1b2029 #374251 #53616a #d8ddd9 #aab3b5 {light} #e8eeee {light} #738088 #dee2e3 #99361c"),
          dark=palette(f"#14171d #1e232a #f6f5f1 #cbd2da #a9b4bf #37414b #56646f {dark} #23313b {dark} #939ca4 #303844 #ffb180"))

def generate(rows):
    titles = {row[3]: row[0] for row in rows}
    for lesson in LESSONS:
        render(lesson, titles)

if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from catalog import DOCS
    generate(DOCS)
