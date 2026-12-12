# 가중치만으로 원형 구멍과 긴 구멍을 구별하기

이 자료에는 2026년 12월 12일 AI Concepts 56편의 합성 실험과 실행 결과가 들어 있다. 가상 형상으로 가중치 공간 학습을 설명하는 독립 예제다. 실물 검사 데이터나 인용 논문의 성능 수치는 포함하지 않았다.

## 다시 실행하기

Python 3.12, NumPy, PyTorch로 실행한다. 배포한 수치는 PyTorch 2.10.0+cu126에서 계산했다.

    python -m pip install numpy torch
    python experiment.py rerun

출력은 rerun 아래에 저장된다. CUDA를 사용할 수 있으면 GPU, 그 외에는 CPU를 사용한다. 장치와 라이브러리 버전에 따라 난수와 수치 연산이 달라질 수 있다. 본편과 같은 값을 확인할 때는 동봉한 CSV와 NPZ를 사용한다.

## 형상과 모델

- fields.csv의 id와 weights.npz의 배열 인덱스가 같다. 2k는 원형, 2k+1은 양 끝이 반원인 긴 구멍이다. 두 형상은 넓이와 중심을 공유한다. 각 쌍을 학습 200쌍, 검증 40쌍, 시험 60쌍 중 하나에만 넣었다.
- geometry는 [cx, cy, cos(angle), sin(angle), h, r] 순이다. 단위는 mm이다. 중심을 원점으로 옮기고 형상의 축에 정렬한 좌표를 u, v라고 하면 부호 거리는 sqrt(max(|u|−h,0)² + v²)−r이다. 음수는 구멍 안쪽이다.
- weights.npz의 z는 [600,24,4] 배열이다. 네 열은 x 가중치, y 가중치, 은닉 편향, 출력 가중치다. b는 모델별 출력 편향이다. 입력 좌표를 20으로 나누고, 예측값에 20을 곱하면 mm가 된다. 숫자 키 0, 10, 50, 200, 700, 1400은 481번의 단계별 매개변수다.
- 각 모델은 단계마다 좌표 384개로 Adam 최적화를 총 1,400회 수행했다. MAE_mm는 101 × 101 격자에서 설계 거리와 모델 거리의 평균 절대 오차다. IoU는 0 이하인 영역의 교집합 크기를 합집합 크기로 나눈 값이다.
- perm은 본편에서 사용한 24개 뉴런의 순열이다. permuted_max_abs_mm는 뉴런과 연결을 모두 옮긴 뒤 원래 출력과의 최대 절대 차이다. broken_MAE_vs_original_mm는 출력 가중치만 옮긴 경우의 평균 절대 차이다.

## 두 분류기

학습 세트에서 네 계수 종류별 통계와 출력 편향 통계를 구해 모든 세트에 적용했다. 형상과 번호, 복원 오차 등은 입력에서 제외했다. flat은 97 → 64 → 1, set은 각 뉴런의 4 → 64 → 64 공유 변환 후 평균을 내고 출력 편향을 붙여 65 → 32 → 1을 계산한다. 중간 활성화는 SiLU다. AdamW로 400회 학습하며 10회마다 검증한 이진 교차 엔트로피가 가장 낮은 시점을 사용했다. 긴 구멍의 예측 확률이 0.5 이상이면 긴 구멍으로 분류했다.

readers.csv에는 초기값 270~274별로 시험한 정답 수(correct)와 각 120개 모델의 뉴런 순서를 20회 바꾼 뒤 정답 여부와 무관하게 원래 판정과 달라진 횟수(flips), 최대 확률 변화(max_delta)가 있다. 이 12,000회 비교는 독립적인 시험 모델 12,000개가 아니다. reader.npz에는 set 초기값 270의 학습 결과와 정규화 통계, 시험 세트의 긴 구멍 예측 확률 probs가 들어 있다. summary.json은 요약 수치다.

## 수치 확인

    import csv, numpy as np
    with open("readers.csv", encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    for key in ("flat", "set"):
        runs = [r for r in rows if r["reader"] == key]
        print(key, np.mean([int(r["correct"]) for r in runs])/120,
              sum(int(r["flips"]) for r in runs)/(120*20*len(runs)))
    w = np.load("weights.npz")
    print(w["field"][481])  # 설계 대비 MAE, 전체 순열 최대 변화, 출력 순열 평균 변화, IoU

[본편과 기술문서](https://fogfog2.github.io/ai-concepts/docs/weight-space-learning.html)
