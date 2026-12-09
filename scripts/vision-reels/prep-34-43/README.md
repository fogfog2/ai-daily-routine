# 비전 기술 영상 34–43편 제작안

33편에서 살펴본 ResNet-18의 입력 사진과 첫 블록을 출발점으로 삼는다. 34–36편은 특징과 공간 위치가 다음 층에 전달되는 과정을, 37–40편은 작은 모델을 배포하면서 수치와 학습 목표가 달라지는 과정을 다룬다. 41–43편은 상품 사진의 임베딩을 학습한 뒤 후보를 찾고 수락하는 세 결정을 잇는다.

[10편 스토리보드 PDF](storyboards.pdf)에서 장면별 타임코드, 화면 동작, 한국어 대사와 비교 버튼 설명을 함께 볼 수 있다.

기존에 영상이 있던 문서의 보완 주제는 [44–55편 후속 제작안](../prep-44-55/README.md)에 이어진다.

43편 본편은 33편 ResNet 해설의 발화 속도에 맞춰 **1분 04초**로 편집했다. 아래 표와 PDF에는 최초 편성 시간을 기록했다.

## 제작 순서

길이는 한국어 낭독과 애니메이션에 배정한 편집 목표다. 각 대본의 `animation`은 프레임으로 구현할 동작이고 `cues`는 실제로 읽을 문장이다. 모든 편에 네 장면과 두 가지 비교 상태가 있다.

| 순서 | 문서 | 목표 길이 | 영상의 질문과 대본 |
|---|---|---:|---|
| 34 | [CNN 합성곱](https://fogfog2.github.io/ai-concepts/docs/cnn-basics.html) | 1:32 | [같은 사진을 두 필터가 다르게 읽는 이유](../conv-filter-pair.json) |
| 35 | [BatchNorm 폴딩](https://fogfog2.github.io/ai-concepts/docs/normalization.html) | 1:48 | [정규화 층을 합성곱에 접어 넣을 수 있을까?](../batchnorm-fold.json) |
| 36 | [U-Net 가로 연결](https://fogfog2.github.io/ai-concepts/docs/u-net-encoder-decoder.html) | 1:36 | [한 칸 옆의 경계는 어디로 사라졌을까?](../unet-skip-detail.json) |
| 37 | [채널별 INT8](https://fogfog2.github.io/ai-concepts/docs/quantization.html) | 1:40 | [작은 필터 값은 왜 0이 될까?](../int8-channel-scale.json) |
| 38 | [활성값 캘리브레이션](https://fogfog2.github.io/ai-concepts/docs/calibration.html) | 1:48 | [드문 큰 값을 살릴 때 어떤 정밀도를 쓸까?](../activation-range-tail.json) |
| 39 | [양자화 인식 학습](https://fogfog2.github.io/ai-concepts/docs/qat.html) | 1:54 | [반올림 계단에서 가중치는 어떻게 움직일까?](../qat-rounding-step.json) |
| 40 | [지식 증류](https://fogfog2.github.io/ai-concepts/docs/knowledge-distillation.html) | 1:44 | [교사가 틀린 답에 준 점수까지 보는 이유](../distill-temperature.json) |
| 41 | [트리플릿 손실](https://fogfog2.github.io/ai-concepts/docs/metric-learning.html) | 1:30 | [더 가까운 오답이 학습을 깨우는 이유](../triplet-margin.json) |
| 42 | [IVF 벡터 검색](https://fogfog2.github.io/ai-concepts/docs/vector-search.html) | 1:40 | [가장 가까운 상품이 옆 목록에 있다면?](../ivf-probes.json) |
| 43 | [유사도 임계값](https://fogfog2.github.io/ai-concepts/docs/similarity-threshold.html) | 1:34 | [상품을 같은 것으로 인정할 기준은 어디일까?](../match-threshold.json) |

## 촬영에 사용할 자료

- **34–35편**은 32편의 CC0 고양이·커피 합성 사진과 torchvision ResNet-18 ImageNet-1K V1 가중치를 공유한다. 34편에는 첫 합성곱 출력의 0번과 1번 채널, 35편에는 같은 합성곱과 BatchNorm을 접기 전후의 값을 사용한다. 좌표는 1부터 세고 채널 번호는 0부터 센다. 두 채널의 공통 절댓값 최댓값을 색 척도로 쓴다. [입력과 사진 출처](../README.md#grad-cam-실험-재현) · [필터 0](filter-0.png) · [필터 1](filter-1.png)
- **36–43편**은 위치·가중치·활성값·로짓·검색 좌표를 지정한 계산 예시다. 영상에서 이를 설명용 예시로 표시한다. 36편은 풀링 후 같아지는 두 합성 무늬, 37–39편은 복원 오차와 STE 갱신, 40편은 교사 확률, 41–43편은 거리·후보·오류 개수를 계산해 두었다. [예제 입력과 계산식](examples.py) · [장면별 참조 수치](examples.json)
- 같은 Python 환경에서 `python prep-34-43/examples.py`를 실행하면 두 필터 지도와 참조 수치를 다시 생성한다. 로컬 가중치를 쓰려면 `--checkpoint /path/to/resnet18-f37072fd.pth`를 추가한다. CPU와 라이브러리 버전에 따라 마지막 소수 자릿수는 달라질 수 있다.

## 첫 렌더부터 문서 반영까지

34편부터 대본 JSON을 기존 Supertonic 한국어 F2 음성 파이프라인에 전달한다. 예를 들어 스튜디오에서 `python voice.py /path/to/supertonic-3 /tmp/vision-work conv-filter-pair`로 타임코드와 음성을 만든다. 낭독을 들으며 수식·소수의 발음과 장면 길이를 조정한다.

장면의 대사에 맞춰 Remotion에서 이동, 곡선, 수치 변화를 구현하고 각 편의 비교 상태 두 개를 그린다. 완성된 편을 스튜디오와 문서 레지스트리에 연결한 뒤 720×1280 MP4, 자막, 대본, 포스터, 비교 이미지 두 장을 내보낸다. 기존 글에서 ‘영상 기반 설명 보기’를 열어 재생·탐색·자막·비교 전환을 확인하고 ‘영상 있음’ 필터에서 해당 글을 확인한다. [기존 제작 명령](../README.md#재생성)
