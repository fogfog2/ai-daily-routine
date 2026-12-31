#!/usr/bin/env python3
"""문서 카탈로그 — 공개 사이트(GitHub Pages)의 단일 출처.

분류는 '파이프라인 단계'다. 모델이 만들어져 서비스되기까지의 순서라
겹침이 거의 없고, 순서 자체가 읽는 순서가 된다.
"""

from docs.gen_practice import LESSONS

STAGES = [
    {
        "id": "basics",
        "no": "01",
        "name": "기초",
        "tagline": "모든 모델의 밑바닥 부품",
        "desc": "구조를 논하기 전에 이미 정해져 있는 것들. 눈에 잘 띄지 않지만 되돌리기는 가장 어렵다.",
    },
    {
        "id": "arch",
        "no": "02",
        "name": "아키텍처",
        "tagline": "무엇을 쌓을 것인가",
        "desc": "어텐션, 합성곱, 상태 공간, 잠재 표현. 문제에 맞는 계산 구조를 선택하고 서로 연결합니다.",
    },
    {
        "id": "train",
        "no": "03",
        "name": "학습",
        "tagline": "어떤 과제로 가르칠 것인가",
        "desc": "사전학습 과제의 설계가 곧 얻어지는 능력을 정한다. 그리고 얼마나 키울지의 경제학.",
    },
    {
        "id": "align",
        "no": "04",
        "name": "적응·정렬",
        "tagline": "학습된 모델을 길들이기",
        "desc": "전부 다시 학습하지 않고 방향만 바꾸는 방법들.",
    },
    {
        "id": "infer",
        "no": "05",
        "name": "추론 최적화",
        "tagline": "같은 모델을 싸고 빠르게",
        "desc": "품질을 내주지 않고 비용과 지연을 줄이는 기법들. 대부분 병목이 연산이 아니라 메모리라는 관찰에서 출발한다.",
    },
    {
        "id": "infra",
        "no": "06",
        "name": "학습 인프라",
        "tagline": "어떻게 굴리는가",
        "desc": "한 장의 GPU에 담기지 않는 모델을 실제로 학습시키는 공학. 무엇을 쪼개고 무엇을 다시 계산할지의 선택.",
    },
    {
        "id": "apply",
        "no": "07",
        "name": "응용·시스템",
        "tagline": "실제로 쓰이는 형태",
        "desc": "모델을 바깥 세계에 연결하는 패턴. 지식을 밖에 두고, 도구를 쥐여 주고, 여러 요청을 한 장비에 태운다.",
    },
    {
        "id": "eval",
        "no": "08",
        "name": "평가·안전",
        "tagline": "잘 됐는지 어떻게 아는가",
        "desc": "만드는 이야기가 끝나면 남는 질문. 무엇을 재고 있는지, 왜 틀리는지, 어디가 뚫리는지, 안을 들여다볼 수 있는지.",
    },
    {
        "id": "detect",
        "no": "09",
        "name": "특집 — 객체 검출",
        "tagline": "손으로 정하던 것을 하나씩 학습으로",
        "desc": (
            "검출기 계보를 순서대로 읽는 특집. 영역 제안 → 앵커 → 라벨 할당 → NMS가 "
            "차례로 학습에 흡수되는 과정이고, 마지막이 현재 도달점인 RF-DETR이다. "
            "위에서부터 읽도록 배열했다."
        ),
    },
]

# 태그 — 단계(STAGES)와 다른 축이다.
#
#   단계는 '만들어지는 순서'라 한 문서가 정확히 하나에 속한다.
#   태그는 '무엇에 관한 것인가'라 여러 개가 붙는다.
#   그래서 단계로는 못 하던 것 — "vision 것만", "on-device 만" — 을 태그가 한다.
#
#   group: domain  큰 갈래. 문서마다 정확히 하나.
#          topic   세부 주제. 여러 개 가능.
TAGS = [
    # ---- 도메인 ----
    {"id": "llm", "group": "domain", "name": "LLM",
     "desc": "언어 모델 쪽 이야기"},
    {"id": "vision", "group": "domain", "name": "Vision",
     "desc": "이미지·영상 쪽 이야기"},
    {"id": "common", "group": "domain", "name": "공통",
     "desc": "어느 도메인에서나 쓰이는 밑바탕"},

    # ---- 주제 ----
    {"id": "detection", "group": "topic", "name": "검출·분류",
     "desc": "물체를 찾고 무엇인지 가른다"},
    {"id": "on-device", "group": "topic", "name": "온디바이스",
     "desc": "작은 장비에 올리기 — 경량화·양자화·가지치기"},
    {"id": "enhance", "group": "topic", "name": "화질 개선",
     "desc": "복원·초해상·생성으로 화질을 올린다"},
    {"id": "feature", "group": "topic", "name": "특징·매칭",
     "desc": "표현을 뽑아 같고 다름을 재는 것"},
    {"id": "generative", "group": "topic", "name": "생성",
     "desc": "없던 것을 만들어내는 모델"},
    {"id": "arch", "group": "topic", "name": "구조",
     "desc": "무엇을 어떻게 쌓는가"},
    {"id": "training", "group": "topic", "name": "학습",
     "desc": "어떤 과제와 방법으로 가르치는가"},
    {"id": "alignment", "group": "topic", "name": "정렬",
     "desc": "학습된 모델을 원하는 방향으로"},
    {"id": "efficiency", "group": "topic", "name": "효율",
     "desc": "같은 결과를 싸고 빠르게"},
    {"id": "systems", "group": "topic", "name": "시스템",
     "desc": "실제로 굴리는 공학"},
    {"id": "safety", "group": "topic", "name": "평가·안전",
     "desc": "잘 됐는지, 어디가 뚫리는지"},
]

# (제목, 부제, uuid, slug, 단계, 한 줄 요약, 날짜, [태그])
#
#   uuid — claude.ai 아티팩트 ID (원본 보관용)
#   slug — 공개 사이트의 파일명이자 URL. docs/<slug>.html
#   태그 — 도메인 1개 + 주제 1~3개. TAGS 의 id 를 쓴다.
DOCS = [
    ("Code as Pixels", "정확한 구조는 코드로, 자연스러운 질감은 모델로", "", "code-as-pixels", "train", "픽셀 초안과 차이 마스크를 이용해 동결된 모델로 수정 지역만 자연스럽게 다듬는 방법.", "2026-12-14", ["vision", "generative", "training"]),
    ("UnWSP", "단어를 막는 것과 개념을 지우는 것은 다르다", "", "unwsp", "align", "가중치 패치와 생성 결과 피드백으로 개념 억제·보존·화질의 균형을 찾는 방법.", "2026-12-13", ["vision", "generative", "alignment"]),
    ("Tokenization", "글자와 단어 사이에서 타협하다",
     "f8f8805b-7531-4174-b236-967c0df9bb60", "tokenization", "basics",
     "BPE가 빈도만 세어 형태소를 찾아내는 과정, 그리고 한국어가 비싼 구조적 원인.", "2026-08-09", ["common", "training"]),
    ("Normalization", "분포를 붙잡아 학습을 안정시키다",
     "ad1cb4e8-ad04-45ea-b015-a12a06428589", "normalization", "basics",
     "평균을 어느 축으로 내느냐가 배치 의존성과 추론 동작을 가른다. Pre-LN과 RMSNorm.", "2026-08-09", ["common", "training"]),
    ("Embeddings & Positional Encoding", "토큰이 벡터가 되고 순서를 얻기까지",
     "1129729a-3605-4549-a164-c6e7b5796444", "embeddings", "basics",
     "어텐션은 순서를 모른다. 위치를 더할 것인가 회전시킬 것인가 — 정현파에서 RoPE까지.", "2026-08-09", ["common", "arch"]),
    ("Backpropagation & Optimizers", "학습이 실제로 도는 방식",
     "bfa7b3c6-9bd9-4f3c-a708-731fc2bc8f7d", "backprop-optimizers", "basics",
     "연쇄 법칙의 계산 순서가 만든 역전파, 그리고 Adam에서 AdamW로 옮겨간 한 줄.", "2026-08-09", ["common", "training"]),

    ("CNN 기초", "합성곱·풀링·수용 영역",
     "", "cnn-basics", "basics",
     "이미지의 규칙성을 구조에 새긴 두 제약. 수용 영역과 해상도의 맞바꿈, 그리고 잔차 연결.", "2026-08-11",
     ["vision", "arch", "training"]),

    ("잔차 연결", "기본값을 항등으로 바꾸기",
     "", "residual-connections", "arch",
     "층을 쌓았더니 학습 오차가 올랐다. 한 줄의 덧셈이 그것을 뒤집었고, 그것만으로는 이번엔 터진다.",
     "2026-08-19", ["common", "arch"]),
    ("Transformer", "모든 단어가 서로를 바라보다",
     "6011e936-624f-4f83-8ab1-1b0a4120d784", "transformer", "arch",
     "셀프 어텐션이 문장 속 모든 단어를 동시에 저울질하는 방식. 현대 LLM의 뼈대.", "2026-08-06", ["common", "arch"]),
    ("Vision Transformer", "이미지를 단어처럼 자르다",
     "52b3884c-6c7e-4495-9085-d45506dabfd4", "vision-transformer", "arch",
     "비전 전용 구조를 걷어낸 대가와 보상 — 편향은 시작점을 높이고 천장을 낮춘다.", "2026-08-09", ["vision", "arch"]),
    ("Mixture of Experts", "필요한 전문가만 깨우는 신경망",
     "5dfd51ef-514f-4c49-b849-4d131cbd2552", "mixture-of-experts", "arch",
     "top-k 라우팅으로 파라미터 수와 토큰당 연산량을 분리하는 구조.", "2026-08-06", ["common", "arch", "efficiency"]),
    ("RNN & LSTM", "순서대로 읽던 시절",
     "6ccc860e-8ce2-4bb8-b9b8-c104ced4bdea", "rnn-lstm", "arch",
     "셀 상태가 그래디언트를 살린 방식과, 어텐션이 이긴 진짜 이유인 순차성 병목.", "2026-08-09", ["common", "arch"]),
    ("Mamba & State Space Models", "다시 순서대로, 그러나 빠르게",
     "", "mamba-ssm", "arch",
     "입력에 따라 변하는 상태공간 모델. 선형 스케일링을 얻고 무엇을 내주었는가.", "2026-08-10", ["common", "arch", "efficiency"]),
    ("Autoencoders & VAE", "압축이 만들어낸 잠재공간",
     "", "autoencoders-vae", "arch",
     "재구성만 시켰더니 의미가 생긴 이유, 그리고 확산 모델이 올라탄 그 공간.", "2026-08-10", ["common", "arch", "generative"]),
    ("U-Net과 인코더·디코더", "작게 보고 다시 크게 그리다",
     "", "u-net-encoder-decoder", "arch",
     "넓은 문맥과 정확한 위치를 함께 쓰는 대칭 구조. 같은 크기의 특징을 이어 붙이는 이유와 그 비용.",
     "2026-09-30", ["vision", "arch", "detection"]),
    ("NAS", "구조를 자동으로 찾기",
     "", "nas", "arch",
     "평가가 비싸다는 난점과 가중치 공유. 목표에 실측 지연을 넣는 것이 진짜 기여였다.", "2026-08-11",
     ["vision", "on-device", "arch"]),
    ("경량 백본", "휴대폰에서 도는 신경망",
     "", "efficient-backbone", "arch",
     "분리 합성곱과 확장 블록의 비용을 따로 계산하고 MobileNetV4의 연산 위치와 메모리 전송량을 살펴본다.", "2026-12-21",
     ["vision", "on-device", "arch"]),
    ("Graph Neural Networks", "격자도 수열도 아닌 데이터",
     "", "graph-neural-networks", "arch",
     "이웃에게 메시지를 받아 자신을 갱신하는 구조. 층을 쌓을수록 뭉개지는 문제까지.", "2026-08-10", ["common", "arch"]),

    ("BERT & Masked LM", "빈칸을 메우며 언어를 익히다",
     "c7cb6375-bd3c-4420-ba3e-ed124da6d17f", "bert-masked-lm", "train",
     "양방향 학습을 막던 제약을 구조가 아니라 과제 교체로 푼 방법.", "2026-08-09", ["llm", "training"]),
    ("Diffusion Models", "잡음 속에서 그림을 꺼내다",
     "f69ce0e7-cf74-4588-b066-1ce2e7b6be53", "diffusion-models", "train",
     "노이즈를 더하는 과정을 거꾸로 되돌리는 법을 배워 이미지를 꺼내는 원리.", "2026-08-06", ["vision", "generative", "training"]),
    ("CLIP", "그림과 말을 같은 공간에 놓다",
     "9fe5e678-28e3-4240-a0b1-d2dbcd7ade9d", "clip", "train",
     "이미지와 텍스트를 하나의 임베딩 공간에 놓아 제로샷 분류를 가능하게 한 학습.", "2026-07-30", ["vision", "feature", "training"]),
    ("Scaling Laws", "크기와 데이터의 최적 배분",
     "11b175e4-3ce3-4bc4-9e51-67fee0d6ce13", "scaling-laws", "train",
     "같은 관측에서 정반대 처방이 나온 이유. Chinchilla의 20:1과 그것을 어기는 근거.", "2026-08-09", ["common", "training"]),
    ("Self-Supervised Learning", "라벨 없이 배우는 법",
     "", "self-supervised-learning", "train",
     "데이터 자신이 정답이 되는 과제 설계. 대조학습과 붕괴를 피하는 장치들.", "2026-08-10", ["common", "training", "feature"]),
    ("GAN", "두 신경망을 맞붙이다",
     "", "gan", "train",
     "판별자를 손실 함수로 쓴 발상, 그리고 확산 모델에 자리를 내준 이유.", "2026-08-10", ["vision", "generative", "training"]),
    ("메트릭 러닝", "같은 것은 가깝게, 다른 것은 멀게",
     "", "metric-learning", "train",
     "클래스가 정해지지 않은 세계에서 거리 자체를 학습한다. 삼중항에서 각도 마진까지.", "2026-12-12",
     ["vision", "feature", "training"]),
    ("DINO 와 자기증류", "라벨 없이 배운 시각 특징",
     "", "dino-self-distillation", "train",
     "교사가 학생의 과거 평균인데도 붕괴하지 않는 이유. 센터링과 샤프닝, DINOv3, 임베딩 검색과 경량화 실험.", "2026-12-12",
     ["vision", "feature", "training"]),
    ("ControlNet", "말로 못 하는 것을 그림으로",
     "", "controlnet", "train",
     "텍스트로는 공간을 지정할 수 없다. 원본을 얼리고 0에서 시작하는 조건 통제.", "2026-08-11",
     ["vision", "generative", "enhance"]),
    ("Super-Resolution", "없는 픽셀을 지어내는 일",
     "", "super-resolution", "train",
     "픽셀 오차를 줄이면 여러 답의 평균이 되어 흐려진다. 목표를 바꾼 과정과 그 대가.", "2026-08-11",
     ["vision", "enhance", "generative"]),
    ("노이즈 제거", "무작위인 것을 가려내기",
     "", "denoising", "train",
     "노이즈와 세부가 둘 다 고주파라는 난점. 깨끗한 정답 없이 학습하는 법까지.", "2026-08-11",
     ["vision", "enhance", "training"]),
    ("디블러링", "겹친 빛을 되돌리기",
     "", "deblurring", "train",
     "흐림은 곱셈이 아니라 합성곱이다. 그냥 나누면 터지고, 지워진 주파수는 되살아나지 않는다.", "2026-08-20",
     ["vision", "enhance", "training"]),
    ("데이터 품질과 커리큘럼", "무엇을 먹이느냐가 정한다",
     "", "curriculum-data-quality", "train",
     "중복 제거와 필터링이 파라미터를 늘리는 것보다 싸게 먹히는 구간.", "2026-08-10", ["common", "training"]),

    ("칼만 필터", "위치 센서가 흔들릴 때 어디까지 믿을까?",
     "", "kalman-filter", "train",
     "왕복 궤적을 0.05초 간격으로 모사하고 위치 센서에 잡음을 더해 두 필터의 추적 오차를 비교했습니다.", "2026-12-12", ["common", "training"]),
    ("가우시안 과정 회귀", "금속판에서 다시 측정할 곳을 어떻게 고를까?",
     "", "gaussian-process-regression", "train",
     "가상 표면의 열세 지점을 측정하고, 커널의 길이 척도 세 가지로 예측선과 불확실성을 계산했습니다.", "2026-12-12", ["common", "training"]),
    ("푸리에 특징", "신경망이 놓친 미세한 가공 무늬를 되찾을 수 있을까?",
     "", "fourier-features", "train",
     "주기가 다른 굴곡을 합성하고 동일한 신경망 세 개에 서로 다른 주파수를 입력해 학습 과정을 비교했습니다.", "2026-12-12", ["common", "training"]),
    ("주성분 분석 (PCA)", "보의 흔들림을 숫자 두 개로 기록할 수 있을까?",
     "", "principal-component-analysis", "train",
     "두 굽힘 모양과 센서 잡음으로 기록 240장을 만들고, 남긴 주성분 수에 따른 복원 오차를 계산했습니다.", "2026-12-12", ["common", "training"]),
    ("K-평균 군집화", "모터의 운전 조건을 이름표 없이 구분할 수 있을까?",
     "", "k-means-clustering", "train",
     "세 운전 조건의 합성 기록을 군집화하고 표준화와 군집 수에 따라 분류가 어떻게 달라지는지 비교했습니다.", "2026-12-12", ["common", "training"]),
    ("랜덤 포레스트 회귀", "모터의 회전수만 알면 소비 전력을 예측할 수 있을까?",
     "", "random-forest-regression", "train",
     "전력 변화가 급격한 가상 모터를 만들고, 세 회귀 모델이 학습 범위 안팎에서 보인 차이를 계산했습니다.", "2026-12-12", ["common", "training"]),
    ("아이솔레이션 포레스트", "회전수도 전류도 평범한데 왜 이상할까?",
     "", "isolation-forest", "train",
     "가상 센서 기록 20건의 관계를 바꾸고 세 가지 입력 조건에서 탐지한 기록과 놓친 기록을 비교했습니다.", "2026-12-12", ["common", "training"]),
    ("신경 미분방정식", "같은 신경망인데 진동이 왜 더 커질까?",
     "", "neural-ode", "train",
     "가상 감쇠 진동에서 가속도 함수를 학습한 뒤, 같은 신경망을 세 가지 적분 조건으로 실행했습니다.", "2026-12-12", ["common", "training"]),
    ("딥오넷 (DeepONet)", "하중이 달라질 때 보의 처짐을 어떻게 예측할까?",
     "", "deep-operator-network", "train",
     "가상 보의 하중과 처짐을 480쌍 생성하고 하중 센서 수를 바꿔 세 신경망의 예측 오차를 비교했습니다.", "2026-12-12", ["common", "training"]),
    ("컨포멀 예측", "90% 예측 구간에 왜 85%만 들어왔을까?",
     "", "conformal-prediction", "train",
     "전력 예측 오차 199개로 구간을 보정하고, 같은 시험 기록에 추가 부하를 가했을 때의 포함률을 계산했습니다.", "2026-12-12", ["common", "training"]),

    ("물리 정보 신경망 (PINN)", "온도계가 꺼진 뒤에도 온도를 예측할 수 있을까?",
     "", "physics-informed-neural-networks", "train",
     "열전도 방정식을 학습에 넣는 법을 알아본다. 금속 막대의 온도 기록 18개로 세 모델을 훈련해 열확산율에 따른 오차를 비교한다.", "2026-12-12",
     ["common", "training"]),

    ("Weight Space Learning", "가중치만 보고 구멍의 모양을 알아낼 수 있을까?",
     "", "weight-space-learning", "train",
     "가상 금속판 600개의 형상을 신경망에 기록하고, 뉴런 순서를 바꿔 가며 가중치를 읽는 두 분류기를 비교한다.", "2026-12-12",
     ["common", "training", "feature"]),

    ("WSP 검증 실험", "조명이 바뀌면 왜 불량이 될까?",
     "", "wsp-lab", "align",
     "Weight Space Programming으로 바꿀 가중치와 보존할 동작을 정한다. 검사 모델을 18개 조건에서 비교하고 연구 동향과 프롬프트 작성으로 이어간다.", "2026-12-24", ["common", "alignment", "training"]),
    ("Weight-Space Programming", "LLM이 신경망 가중치를 읽고 고친다",
     "", "weight-space-programming", "align",
     "직접 가중치 편집의 원리, Qwen 반복 억제 사례와 평가 한계, 선형 예제와 비전 모델 대조 실험 설계.", "2026-12-12", ["common", "alignment", "training", "efficiency"]),
    ("LoRA", "얼린 가중치 옆에 샛길을 내다",
     "dfdb6442-a674-4514-8fd7-9347669eca80", "lora", "align",
     "4,096 × 4,096 행렬에서 랭크 8의 학습 비율 0.39%를 계산하고 병합 비용을 구분한다.", "2026-12-12", ["common", "alignment", "efficiency"]),
    ("RLHF", "선호를 손실 함수로 번역하다",
     "8cbf3343-09a7-4c84-a2eb-cdb53ee864b2", "rlhf", "align",
     "선호 쌍을 보상으로 바꾸고, 끝내 보상 모델을 소거해 버린 DPO의 유도까지.", "2026-08-08", ["llm", "alignment"]),
    ("Instruction Tuning", "지시를 따르게 만들기",
     "", "instruction-tuning", "align",
     "다음 단어를 맞추던 모델이 부탁을 알아듣게 되는 단계. 정렬의 첫 관문.", "2026-08-10", ["llm", "alignment"]),
    ("DPO", "보상 모델을 지워버린 정렬",
     "", "dpo-alignment", "align",
     "RLHF의 최적해를 역산해 강화학습 없이 같은 목표에 도달하는 유도.", "2026-08-10", ["llm", "alignment"]),
    ("RLVR", "채점 가능한 것만 보상한다",
     "", "rlvr", "align",
     "보상을 신경망이 아니라 채점 프로그램이 준다. GRPO 가 가치망까지 걷어내는 대신 생기는 새 실패.", "2026-08-17", ["llm", "alignment", "training"]),
    ("PEFT — Adapter·Prefix·IA³", "LoRA 말고도 있는 길",
     "", "peft-adapters", "align",
     "그룹별 합성곱의 LoRA 병합 조건과 RepViT의 계수 수를 계산하고 BN 통계와 학습 파라미터를 구분한다.", "2026-12-21", ["common", "alignment", "efficiency"]),
    ("Constitutional AI", "사람 라벨 대신 원칙",
     "", "constitutional-ai", "align",
     "모델이 자기 답을 원칙에 비춰 고치게 하는 방식. RLAIF의 실체.", "2026-08-10", ["llm", "alignment", "safety"]),

    ("FlashAttention", "어텐션을 메모리 계층에 맞춰 다시 쓰다",
     "bb1a09e1-70e1-43ec-b223-07bbec025750", "flash-attention", "infer",
     "병목이 FLOPs가 아니라 HBM 왕복이었다는 것. 타일링과 온라인 소프트맥스.", "2026-08-09", ["common", "efficiency", "systems"]),
    ("KV Cache & PagedAttention", "문맥을 페이지로 관리하다",
     "27bddc7c-8e2e-4698-86af-4312ac0351bd", "kv-cache-paged-attention", "infer",
     "GPU 메모리의 60~80%를 낭비하던 구조를, OS의 페이징을 빌려 4% 미만으로.", "2026-08-09", ["llm", "efficiency", "systems"]),
    ("긴 문맥", "넣을 수 있는 길이와 쓸 수 있는 길이",
     "", "long-context", "infer",
     "KV 캐시는 선형, 어텐션은 제곱 — 5만 토큰 언저리에서 병목이 뒤바뀐다. 그리고 표방 길이는 유효 길이가 아니다.", "2026-08-16",
     ["llm", "efficiency", "arch"]),
    ("Speculative Decoding", "초안을 쓰고 한 번에 검산하다",
     "c886662a-20a5-4845-a2ac-6b5a8ec67059", "speculative-decoding", "infer",
     "작은 모델의 초안을 채택해도 출력 분포가 수학적으로 보존되는 이유.", "2026-08-09", ["llm", "efficiency"]),
    ("Quantization", "정밀도를 깎아 모델을 옮기다",
     "590c43d7-94b7-40ca-8941-6838734b52b2", "quantization", "infer",
     "4비트에서도 버티는 이유는 목표를 바꿨기 때문. GPTQ와 AWQ.", "2026-08-09", ["common", "efficiency", "on-device"]),
    ("온디바이스 양자화", "INT8 로 실제 굴리기",
     "", "ondevice-quantization", "infer",
     "W8A8 정수 내적과 채널별 스케일, INT32 편향 범위 및 실제 장비의 실행 경로를 확인한다.", "2026-12-12",
     ["vision", "on-device", "efficiency"]),
    ("캘리브레이션", "보지 못한 입력의 범위를 정하기",
     "", "calibration", "infer",
     "활성값 범위 추정과 보정 데이터 규모별 수렴 실험.", "2026-12-12",
     ["vision", "on-device", "efficiency"]),
    ("QAT", "깎일 것을 알고 자라게 하기",
     "", "qat", "infer",
     "INT8 반올림과 포화, LSQ의 입력·스케일 기울기를 계산하고 블록 재구성 PTQ와 비교한다.", "2026-12-14",
     ["common", "on-device", "training"]),
    ("Knowledge Distillation", "큰 모델의 판단을 옮겨 담다",
     "", "knowledge-distillation", "infer",
     "온도에 따른 오답의 확률비와 KL 기울기를 계산하고, 교사가 틀릴 때 학생을 평가하는 방법을 다룬다.", "2026-12-21", ["common", "efficiency", "on-device"]),
    ("Pruning & Sparsity", "쓰지 않는 연결을 잘라내다",
     "", "pruning-sparsity", "infer",
     "OBD와 OBS의 손실 근사, 2:4 희소성의 축과 저장량, 채널 제거 후 실행 커널을 확인한다.", "2026-12-14", ["common", "efficiency", "on-device"]),

    # ---- 06 학습 인프라 ----
    ("분산 학습 — DP·TP·PP", "한 장에 담기지 않을 때",
     "", "distributed-training", "infra",
     "데이터·텐서·파이프라인 병렬의 분담과 통신량. ZeRO가 줄인 중복.", "2026-08-10", ["common", "systems", "training"]),
    ("데이터 파이프라인", "모델보다 오래 걸리는 일",
     "", "data-pipeline", "infra",
     "수집·라벨링·검수는 일방향이 아니라 순환이다. 라벨 불일치를 활용하는 법.", "2026-12-12",
     ["common", "systems", "training"]),
    ("실험 관리", "재현할 수 없는 개선은 개선이 아니다",
     "", "experiment-tracking", "infra",
     "무엇을 바꿔서 좋아졌는지 모르는 상태를 막는 법. 완전 재현이 불가능한 이유까지.", "2026-10-20",
     ["common", "systems"]),
    ("Mixed Precision", "16비트로 학습하기",
     "", "mixed-precision", "infra",
     "fp16이 언더플로로 무너지는 지점과 loss scaling, 그리고 bf16이 이긴 이유.", "2026-08-10", ["common", "systems", "efficiency"]),
    ("Gradient Checkpointing", "메모리를 연산으로 사다",
     "", "gradient-checkpointing", "infra",
     "활성값을 버리고 필요할 때 다시 계산하는 거래. √n 지점의 유래.", "2026-08-10", ["common", "systems", "efficiency"]),

    ("Qwen-Image-3.5 연속 편집", "도장 색만 바꾸면 다른 픽셀은 그대로일까?",
     "", "qwen-iterative-edit", "apply",
     "직전 결과를 다시 입력하는 방법을 설명하고, 공개 야간 포스터 두 장에서 도장 밖의 RGB 차이를 직접 셉니다.", "2026-12-31", ["vision", "generative"]),
    ("SnapBack 깊이 경계 보정", "오렌지 껍질 끝의 점은 왜 허공에 뜰까?",
     "", "snapback-depth", "apply",
     "기본 모델을 고정한 채 깊이 경계를 고치는 방법을 살펴보고, 색 경계를 한 칸 옮겨 거리 오차를 비교합니다.", "2026-12-31", ["vision", "enhance"]),
    ("SEU-Mem 영상 기억", "여덟 번째 딸기 상자, 초록 스티커는 어느 쪽이었을까?",
     "", "seu-memory", "apply",
     "딸기 상자 22개를 같은 448토큰으로 기억하도록 하고, 초록 스티커의 크기와 등장 순서에 따라 좌우를 구별하는지 확인했습니다.", "2026-12-31", ["vision", "efficiency"]),
    ("SPAR 답변 위험도", "다른 AI 셋이 모두 반대하면 오답일까?",
     "", "spar-agreement", "apply",
     "같은 배 그림에 대해 네 모델의 가상 답변을 놓고, 기준 답과의 불일치와 나머지 세 답 사이의 차이를 따로 계산했습니다.", "2027-01-01", ["vision", "safety"]),
    ("Toner 입력 특징 보정", "색 점수만 네 배로 키우면 학습도 달라질까?",
     "", "toner-geometry", "apply",
     "네 가지 가상 과일의 색과 모양 점수로 작은 행렬을 한 번 학습하고, 입력 보정 전후의 출력을 저자 코드와 대조했습니다.", "2027-01-01", ["vision", "training"]),
    ("RAG", "모델 밖에 기억을 두다",
     "3e03a99a-8acb-47b5-bdc9-9c269de55b78", "rag", "apply",
     "지식을 가중치에서 꺼내 외부로 옮기는 선택과 그 대가.", "2026-08-09", ["llm", "systems", "feature"]),
    ("Model Context Protocol", "도구를 모델에 꽂는 규약",
     "c941306d-b0b9-4e57-a3c7-f14082e3a5a4", "model-context-protocol", "apply",
     "호스트·클라이언트·서버 구조와 프리미티브. 상태를 버린 2026-07-28 개정.", "2026-08-09", ["llm", "systems"]),
    ("In-Context Learning", "가중치를 건드리지 않는 학습",
     "", "in-context-learning", "apply",
     "예시 몇 개로 새 과제를 하는 현상. 무엇을 배우는 게 아니라 무엇을 고르는가.", "2026-08-10", ["llm", "training"]),
    ("Chain-of-Thought", "생각할 시간을 주다",
     "", "chain-of-thought", "apply",
     "중간 과정을 쓰게 했더니 정답률이 오른 이유, 그리고 추론 시간 스케일링.", "2026-08-10", ["llm", "training"]),
    ("AI Agents & Tool Use", "모델에 손을 달아주다",
     "", "ai-agents-tool-use", "apply",
     "관측·결정·행동의 순환. 언제 에이전트가 필요하고 언제 과한가.", "2026-10-20", ["llm", "systems"]),
    ("REA — 역공학 에이전트", "관측에서 구현까지 근거를 잇다",
     "", "rea-reverse-engineering", "apply",
     "Claude·Codex와 분석 도구를 MCP로 연결한다. 근거·가설·미확인을 구분하고 독립 시험으로 재구현을 확인한다.", "2026-10-20",
     ["llm", "systems", "safety"]),
    ("장기 실행 연구 에이전트", "대기·복구·조건부 기억",
     "", "durable-research-agents", "apply",
     "Meta REA·Claude 워크플로·AReaL-RSI. 영속 상태와 연구 절차 개정을 가중치 학습과 구분하고 전체 비용을 평가한다.", "2026-10-20",
     ["llm", "systems", "efficiency"]),
    ("Few-Shot / Zero-Shot", "예시가 거의 없을 때",
     "", "few-shot-learning", "apply",
     "분류를 비교로 바꾼다. 프로토타입과 텍스트 대표, 그리고 좋은 표현이 알고리즘보다 중요하다는 결과.", "2026-08-11",
     ["vision", "feature", "training"]),
    ("Vision-Language 모델", "비교에서 생성으로",
     "", "vision-language-models", "apply",
     "CLIP 이 못 하던 생성. 이미지를 토큰으로 옮기는 커넥터와 해상도·비용의 맞바꿈.", "2026-08-11",
     ["vision", "systems", "feature"]),
    ("벡터 검색", "임베딩을 실제로 쓸 수 있게",
     "", "vector-search", "apply",
     "전수 비교가 불가능해지는 지점과 근사 탐색 세 전략. 검색 파이프라인의 1단계.", "2026-08-11",
     ["common", "feature", "systems"]),
    ("모바일 추론 런타임", "모델과 기기 사이",
     "", "mobile-runtime", "apply",
     "연산자 지원이 모델을 정한다. 그래프 분할과 전처리 불일치, 그리고 발열.", "2026-12-12",
     ["vision", "on-device", "systems"]),
    ("LLM 서빙 — 배칭과 스케줄링", "한 장비에 여러 요청을 태우다",
     "", "llm-serving", "apply",
     "연속 배칭이 처리량을 끌어올리는 원리와 지연·처리량의 맞바꿈.", "2026-08-10", ["llm", "systems", "efficiency"]),

    # ---- 08 평가·안전 ----
    ("평가와 벤치마크", "무엇을 재고 있는가",
     "", "evaluation-benchmarks", "eval",
     "데이터 오염과 포화, 추론 예산과 성공당 비용을 비교하는 법.", "2026-12-12", ["common", "safety"]),
    ("유사도 임계값", "어디서 자를 것인가",
     "", "similarity-threshold", "eval",
     "FMR과 정밀도의 분모, 1:N 검색의 기대 오수락 건수와 FPIR을 계산한다.", "2026-12-12",
     ["vision", "feature", "safety"]),
    ("화질 평가 지표", "무엇을 재고 있는가",
     "", "image-quality-metrics", "eval",
     "같은 PSNR에서 선명도가 달라 보이는 이유를 SSIM 지도와 LPIPS로 비교하고, 한 픽셀의 정렬 오차를 시험한다.", "2026-12-25",
     ["vision", "enhance", "safety"]),
    ("환각", "왜 그럴듯하게 틀리는가",
     "", "hallucination", "eval",
     "구조에서 비롯된 원인과, 완화가 제거를 뜻하지 않는 이유.", "2026-08-10", ["llm", "safety"]),
    ("적대적 예제와 강건성", "보이지 않는 변화로 답이 뒤집힌다",
     "", "adversarial-robustness", "eval",
     "픽셀당 ±8로 정확도가 0이 된다. 버그가 아니라 데이터의 성질이라는 관점까지.", "2026-08-11",
     ["common", "safety", "training"]),
    ("Prompt Injection", "데이터가 명령이 되는 순간",
     "", "prompt-injection", "eval",
     "지시와 데이터를 구분하지 못하는 구조적 취약점. 에이전트에서 커지는 위험.", "2026-10-20", ["llm", "safety", "systems"]),
    ("해석가능성", "안을 들여다볼 수 있는가",
     "", "interpretability", "eval",
     "중첩 때문에 뉴런 하나가 여러 뜻을 갖는 문제와, 희소 오토인코더의 접근.", "2026-08-10", ["common", "safety"]),

    # ---- 09 특집: 객체 검출 (계보 순서대로 읽도록 배열) ----
    ("① Object Detection 계보", "2단계에서 1단계로",
     "71cf0a62-df49-43d2-9335-e5e68bb60e3f", "detection-lineage", "detect",
     "가변 개수 출력이라는 난점, 제안 단계를 없앤 과정, Focal Loss가 푼 클래스 불균형.", "2026-08-09", ["vision", "detection", "arch"]),
    ("② YOLO 계보", "v5에서 YOLO26까지",
     "444d6619-fee3-4b49-a9ec-9e32ec434d5b", "yolo-lineage", "detect",
     "버전 번호의 혼란을 정리하고, 앵커·NMS를 하나씩 없앤 과정과 라이선스 갈림.", "2026-08-09", ["vision", "detection", "on-device"]),
    ("③ DETR 계보", "검출을 집합 예측으로",
     "cd8d4e33-d873-4614-a690-584c59188b09", "detr-lineage", "detect",
     "헝가리안 매칭으로 중복을 원천 차단한 발상과, 실용화까지 걸린 5년.", "2026-08-09", ["vision", "detection", "arch"]),
    ("④ RF-DETR", "실시간 검출의 현재 도달점",
     "5cd17b82-bd3f-4228-b47c-19a02bfce923", "rf-detr", "detect",
     "실시간 최초 60 AP. DINOv2 백본의 이점과 CPU 경로 부재라는 대가, 이전 판단 기준.", "2026-08-09", ["vision", "detection"]),
    ("RTMDet 계열", "검출에서 마스크와 회전 상자까지",
     "", "rtmdet-family", "detect",
     "CSPNeXt와 soft label 할당, tiny부터 x까지의 크기 선택, Ins·R의 과제 확장.", "2026-09-30", ["vision", "detection", "arch", "on-device"]),
    ("NeRF & 3D 표현", "공간을 무엇으로 담을 것인가",
     "", "nerf-3d", "detect",
     "메시가 담지 못하는 것을 함수로, 다시 명시적 덩어리로. 3DGS 이후의 분화까지.", "2026-08-11",
     ["vision", "arch", "generative"]),
    ("Optical Flow", "시간 축의 대응 문제",
     "", "optical-flow", "detect",
     "미지수 2개에 식 1개인 조리개 문제. RAFT의 상관 볼륨과 합성 데이터 의존.", "2026-08-11",
     ["vision", "detection", "feature"]),
    ("깊이 추정", "카메라가 버린 정보를 되찾기",
     "", "depth-estimation", "detect",
     "스테레오·능동센서·단안의 갈림. 오차가 거리의 제곱에 비례하는 이유와 스케일 모호성.", "2026-08-11",
     ["vision", "detection", "arch"]),
    ("ISP", "센서 값을 사진으로 만드는 일",
     "", "isp-pipeline", "detect",
     "화소당 색이 하나뿐이라 66%가 추정값이다. 사람 눈과 인식 모델의 목표가 어긋나는 지점.", "2026-08-11",
     ["vision", "enhance", "on-device"]),
    ("HDR 과 톤 매핑", "담을 수 없는 밝기를 다루는 법",
     "", "hdr-tone-mapping", "detect",
     "넓히는 문제와 좁히는 문제는 방향이 반대다. 휴대폰이 브라케팅 대신 짧은 노출 버스트를 고른 이유.", "2026-08-14",
     ["vision", "enhance", "on-device"]),
    ("다중 객체 추적", "정체성은 곱해진다",
     "", "object-tracking", "detect",
     "검출 오류는 그 프레임에서 끝나지만 정체성 오류는 그 뒤를 전부 오염시킨다.", "2026-08-13",
     ["vision", "detection", "feature"]),
    ("분할", "어디까지가 그것인가",
     "", "segmentation", "detect",
     "시맨틱·인스턴스·판옵틱의 구분, 해상도와 시야의 맞바꿈, 그리고 라벨 비용이라는 장벽.", "2026-08-11",
     ["vision", "detection", "arch"]),
    ("정규화 상관 매칭", "딸기 사진을 돌리면 왜 다른 씨를 고를까?",
     "", "template-correlation", "detect",
     "사진만 돌리고 61×61 조각은 고정해 최고점이 옮겨 가는 과정을 비교했습니다.", "2026-12-26", ["vision", "feature"]),
    ("해리스 코너 검출", "흐려진 딸기에서 같은 점을 다시 찾을 수 있을까?",
     "", "harris-repeatability", "detect",
     "해리스 반응이 큰 32개 지점을 고르고 가우스 흐림에 따른 위치 변화를 측정했습니다.", "2026-12-26", ["vision", "feature"]),
    ("ORB와 거리 비율 검사", "가장 닮은 딸기 씨를 고르면 왜 틀릴까?",
     "", "orb-ratio-test", "detect",
     "35° 회전 사진에서 ORB 후보 400쌍을 두 이웃의 해밍 거리 비율로 걸렀습니다.", "2026-12-26", ["vision", "feature"]),
    ("RANSAC과 기하 검증", "같은 딸기 씨의 엉뚱한 점도 회전 검사를 통과할까?",
     "", "ransac-inliers", "detect",
     "ORB 후보 400쌍에서 RANSAC의 허용 거리만 바꿔 채택된 점과 실제 오차를 대조했습니다.", "2026-12-26", ["vision", "feature"]),
    ("피라미드 루카스·카나데", "빠르게 지나간 딸기를 작게 보면 왜 더 잘 따라갈까?",
     "", "pyramidal-lk", "detect",
     "같은 32픽셀 이동에서 시작 해상도만 바꿔 해리스 점 32개의 추적 오차를 측정했습니다.", "2026-12-26", ["vision", "feature"]),
    ("온디바이스 손 관절 추적", "가려진 손끝도 믿을 수 있을까?",
     "", "hand-tracking", "detect",
     "손 관절 21점과 사과를 한 기기에서 검출하고, 가림에 따른 위치 변화와 병렬 처리 시간을 측정했습니다.", "2026-12-26", ["vision", "detection"]),
    ("지역 특징과 매칭", "같은 지점을 다시 찾기",
     "", "local-features", "detect",
     "전역 벡터가 못 하는 점 대 점 대응. 반복 무늬라는 적과 비율 검사·RANSAC.", "2026-08-11",
     ["vision", "feature"]),
    ("재식별 (Re-ID)", "다른 카메라의 같은 사람",
     "", "person-reid", "detect",
     "뷰·조명·가림이 다 바뀌는데 같다고 해야 한다. 학습에 없던 사람을 찾는 검색 문제.", "2026-08-11",
     ["vision", "feature", "detection"]),
    ("IoU 계열 손실", "상자를 겹침으로 배우기",
     "", "iou-losses", "detect",
     "겹치지 않으면 IoU 의 기울기가 0 이 된다. 그 평지를 GIoU·DIoU·CIoU 가 메워 온 방식.", "2026-08-18",
     ["vision", "detection", "training"]),
    ("NMS", "중복 상자를 걷어내는 마지막 수작업",
     "", "nms", "detect",
     "학습에는 중복이 이롭고 출력에는 해롭다는 어긋남. 가림 상황의 실패와 NMS-free 흐름.", "2026-08-11",
     ["vision", "detection", "efficiency"]),
    ("＋ YOLOv5 (심화)", "격자 위에 앵커를 놓다",
     "e3fde2cf-aa7d-4998-9403-e20e893e89bd", "yolov5", "detect",
     "기존 v7.0의 앵커 디코딩과 라벨 할당을 살펴보고 YOLOv5u의 출력 후보 수와 비교한다.", "2026-12-12", ["vision", "detection", "on-device"]),
    ("＋ YOLOX (심화)", "앵커를 걷어내고 머리를 나누다",
     "8cbd9ed8-0e68-4ee9-aa7f-83b014652264", "yolox", "detect",
     "성능을 끌어올린 것이 왜 백본이 아니라 라벨 할당이었는지.", "2026-08-06", ["vision", "detection", "on-device"]),
]

# Preserve ordering within each stage for previous/next navigation.
for lesson in LESSONS:
    position = max(i for i, row in enumerate(DOCS) if row[4] == lesson.stage)
    DOCS.insert(position + 1, lesson.row())

ARCHIVE_URL = "https://claude.ai/code/artifact/1d524519-2d1c-4a35-83b1-a64eddcae541"


PAGES_URL = "https://fogfog2.github.io/ai-concepts/"


def url(uid, slug=None):
    """바깥에서 여는 절대주소.

    아티팩트에서 출발한 문서는 원본을 가리키고,
    직접 쓴 문서(uuid 없음)는 공개 사이트의 해당 문서를 가리킨다.
    """
    if uid:
        return "https://claude.ai/code/artifact/" + uid
    return PAGES_URL + href(slug)


def href(slug):
    """공개 사이트의 내부 문서 경로."""
    return "docs/" + slug + ".html"


def by_stage():
    out = []
    for st in STAGES:
        items = [d for d in DOCS if d[4] == st["id"]]
        out.append((st, items))
    return out


def validate():
    # uuid 는 아티팩트에서 출발한 문서만 갖는다.
    # 직접 쓴 문서는 원본 아티팩트가 없으므로 빈 문자열이고, 검사에서 제외한다.
    ids = [d[2] for d in DOCS if d[2]]
    assert len(ids) == len(set(ids)), "중복 UUID"
    assert all(len(i) == 36 for i in ids), "UUID 형식 오류"

    slugs = [d[3] for d in DOCS]
    assert len(slugs) == len(set(slugs)), "중복 slug"
    import re as _re
    bad = [s for s in slugs if not _re.fullmatch(r"[a-z0-9-]+", s)]
    assert not bad, f"slug 형식 오류(영문 소문자·숫자·하이픈만): {bad}"

    # 제목·부제·요약은 평문이어야 한다.
    # HTML 엔티티를 담아 두면 ai.js 가 렌더할 때 한 번 더 이스케이프해
    # 화면에 '&amp;' 라는 글자가 그대로 보인다. 이스케이프는 HTML 에 넣는 쪽 책임이다.
    import re as _re2
    ent = [(d[3], f) for d in DOCS for f in (d[0], d[1], d[5])
           if _re2.search(r"&(amp|lt|gt|quot|#\d+);", f)]
    assert not ent, f"제목·부제·요약에 HTML 엔티티가 있습니다(평문으로 쓸 것): {ent}"

    # 태그 — 정의된 것만 쓰고, 도메인은 정확히 하나여야 한다.
    tag_ids = {t["id"] for t in TAGS}
    domains = {t["id"] for t in TAGS if t["group"] == "domain"}
    for d in DOCS:
        tags = d[7] if len(d) > 7 else []
        bad = [t for t in tags if t not in tag_ids]
        assert not bad, f"{d[3]}: 미정의 태그 {bad}"
        dom = [t for t in tags if t in domains]
        assert len(dom) == 1, f"{d[3]}: 도메인 태그가 {len(dom)}개 (정확히 1개여야 함)"

    stage_ids = {s["id"] for s in STAGES}
    assert all(d[4] in stage_ids for d in DOCS), "미정의 단계 참조"
    empty = [s["name"] for s, items in by_stage() if not items]
    assert not empty, f"빈 단계: {empty}"
    return len(DOCS), len(STAGES)


if __name__ == "__main__":
    n, s = validate()
    print(f"검증 통과: {n}편 / {s}단계")
    for st, items in by_stage():
        print(f"  {st['no']} {st['name']:8} {len(items)}편")
