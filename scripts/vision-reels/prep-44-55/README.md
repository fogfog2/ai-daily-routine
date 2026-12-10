# 기존 비전 영상의 후속 제작안 · 44–55편

공개된 **33편의 대본을 영상이 있는 32개 문서의 본문과 대조**했다. 깊이 추정은 EndoDA3와 EndoStreamDepth 두 편을 함께 보았다. 앞서 편성한 34–43편은 영상이 없던 문서에 들어간다. 여기에 **이미 영상이 있는 문서에서 한 편을 더 볼 이유**를 기준으로 12편을 추가했다. 나머지 20개 문서에는 후속 후보를 한 개씩 기록했다. [34–43편 제작안](../prep-34-43/README.md)

52편 본편은 33편 ResNet 해설의 발화 속도에 맞춰 **1분 05초**로 편집했다. 아래 표와 PDF에는 최초 편성 시간을 기록했다.

## 우선 제작할 12편

먼저 학습과 추론을 혼동하기 쉬운 검출과 추적을 다룬다. 이어 같은 상자·픽셀·광선에서 무엇을 관측할 수 있는지 비교하고, 마지막에는 모델 내부의 학습과 배포 경로를 따라간다. **목표 길이 합계는 20:16**이다. 각 대본에 장면별 시간, 내레이션, 애니메이션 지시, 두 비교 상태와 기술 출처가 있다. [12편 스토리보드 PDF](storyboards.pdf)

| 순서 | 기존 영상 · 문서 범위 | 기존 영상에서 본 것 | 후속 영상의 질문과 대본 | 목표 |
|---|---|---|---|---:|
| 44 | [17편](https://fogfog2.github.io/ai-concepts/docs/yolox.html#video-explainer) · [＋ YOLOX (심화)](https://fogfog2.github.io/ai-concepts/docs/yolox.html) 01–02절 | SimOTA가 학습할 양성 격자를 고르는 과정 | [격자 한 칸에서 검출 상자가 어떻게 나올까?](../yolox-head-decode.json) | 1:34 |
| 45 | [6편](https://fogfog2.github.io/ai-concepts/docs/detr-lineage.html#video-explainer) · [③ DETR 계보](https://fogfog2.github.io/ai-concepts/docs/detr-lineage.html) 01–02절 | RT-DETRv4의 학습 전용 교사와 증류 가중치 | [가장 싼 짝부터 고르면 왜 더 비싸질까?](../detr-global-matching.json) | 1:39 |
| 46 | [13편](https://fogfog2.github.io/ai-concepts/docs/object-tracking.html#video-explainer) · [다중 객체 추적](https://fogfog2.github.io/ai-concepts/docs/object-tracking.html) 02·04절 | Verifier가 가림 뒤 개별 점의 경로를 고르는 과정 | [흐릿한 검출도 이전 물체를 이어 줄까?](../bytetrack-low-score.json) | 1:36 |
| 47 | [10편](https://fogfog2.github.io/ai-concepts/docs/segmentation.html#video-explainer) · [분할](https://fogfog2.github.io/ai-concepts/docs/segmentation.html) 02절 | CAR-SAM의 양자화 오차와 프롬프트 마스크 품질 | [붙어 있는 두 컵을 마스크 한 장에서 셀 수 있을까?](../panoptic-pixel-ids.json) | 1:27 |
| 48 | [27편](https://fogfog2.github.io/ai-concepts/docs/iou-losses.html#video-explainer) · [IoU 계열 손실](https://fogfog2.github.io/ai-concepts/docs/iou-losses.html) 04절 | GIoU가 떨어진 두 상자 사이의 빈 영역을 반영하는 방식 | [겹침이 같은 두 상자를 어떻게 구별할까?](../diou-ciou-shape.json) | 1:40 |
| 49 | [1편](https://fogfog2.github.io/ai-concepts/docs/depth-estimation.html#video-explainer) · [5편](https://fogfog2.github.io/ai-concepts/docs/depth-estimation.html#video-endostreamdepth) · [깊이 추정](https://fogfog2.github.io/ai-concepts/docs/depth-estimation.html) 01·03절 | EndoDA3의 재투영 신뢰도와 EndoStreamDepth의 시간적 안정성 | [사진에서 똑같이 보이는 두 물체의 거리는?](../monocular-scale.json) | 1:36 |
| 50 | [7편](https://fogfog2.github.io/ai-concepts/docs/optical-flow.html#video-explainer) · [Optical Flow](https://fogfog2.github.io/ai-concepts/docs/optical-flow.html) 02절 | 상관 타일을 고르고 조회하는 계산 비용 | [직선만 보일 때 놓치는 움직임은?](../flow-aperture.json) | 1:37 |
| 51 | [15편](https://fogfog2.github.io/ai-concepts/docs/nerf-3d.html#video-explainer) · [NeRF & 3D 표현](https://fogfog2.github.io/ai-concepts/docs/nerf-3d.html) 02절 | 가우시안 층의 합성과 3DGS 렌더러의 메모리 접근 | [광선을 두 번 샘플하면 앞 물체가 더 진해질까?](../nerf-density-step.json) | 2:06 |
| 52 | [33편](https://fogfog2.github.io/ai-concepts/docs/residual-connections.html#video-explainer) · [잔차 연결](https://fogfog2.github.io/ai-concepts/docs/residual-connections.html) 03절 | 잔차를 더한 순전파 출력과 특징 지도 | [지름길은 기울기를 어떻게 돌려보낼까?](../resnet-backward-path.json) | 1:35 |
| 53 | [22편](https://fogfog2.github.io/ai-concepts/docs/lora.html#video-explainer) · [LoRA](https://fogfog2.github.io/ai-concepts/docs/lora.html) 04절 | BiLaLoRA가 저랭크 보정을 어느 층에 넣을지 고르는 방법 | [학습한 어댑터를 떼고도 왜 출력이 같을까?](../lora-merge-matrix.json) | 1:39 |
| 54 | [29편](https://fogfog2.github.io/ai-concepts/docs/dino-self-distillation.html#video-explainer) · [DINO 와 자기증류](https://fogfog2.github.io/ai-concepts/docs/dino-self-distillation.html) 02–03절 | DINOv3가 패치 사이의 Gram 관계를 유지하는 목표 | [작은 조각이 어떤 큰 화면을 따라 배울까?](../dino-multicrop-teacher.json) | 1:42 |
| 55 | [32편](https://fogfog2.github.io/ai-concepts/docs/interpretability.html#video-explainer) · [해석가능성](https://fogfog2.github.io/ai-concepts/docs/interpretability.html) 02–03절 | Grad-CAM이 클래스 점수에 기여하는 공간 위치를 시각화하는 방식 | [같이 복원하는 두 표현 중 어떤 쪽이 더 희소할까?](../sae-sparse-code.json) | 2:05 |

### 제작할 때 구분할 지점

- **44편**은 문서 01절에 그린 일반적인 네 변 거리 방식과 공식 YOLOX 구현의 차이를 대사에 반영했다. YOLOX 실험은 격자에 중심 오프셋을 더하고, 로그 폭·높이에 지수를 취해 스트라이드를 곱한다. 물체성은 회귀 타워의 특징에서 읽는다. [YOLOXHead 구현](https://github.com/Megvii-BaseDetection/YOLOX/blob/main/yolox/models/yolo_head.py)
- **46·47편**은 기존의 점 추적과 마스크 양자화에서 과제를 바꾼다. 46편의 판정 대상은 특정 프레임에서 기존 ID에 검출이 연결되는지이고, 47편은 같은 픽셀에 저장하는 정답의 형식이다. 36편의 U-Net 가로 연결은 이들 마스크를 만드는 네트워크 구조를 다룬다.
- **49·51편**은 이전 영상에서 언급된 투영과 색 누적을 다른 실험으로 검사한다. 26편은 두 카메라의 간격과 시차를 연결했다. 49편은 카메라 한 대에서 물체 크기와 거리를 함께 바꾼다. 51편은 균일한 물질의 두께를 고정한 채 광선의 구간 수만 바꾼다.
- **52–55편**에서는 직접 전달되는 기울기, 병합 가중치, 자기증류 뷰 쌍, 희소 코드 중 하나씩을 화면에서 조작한다. 35편은 BatchNorm 통계로 합성곱을 접는 계산이고, 53편은 학습된 저랭크 행렬의 곱을 더하는 계산이다. 40편에서는 고정된 교사 로짓의 온도를 바꿨다. 54편에서는 학생의 이동 평균으로 교사 가중치를 갱신한다.

### 화면에 사용할 수치

이 12편의 숫자는 공식을 검토할 수 있도록 만든 합성 예제다. 44편의 상자 픽셀, 45편의 전체 매칭 비용, 48편의 세 상자 점수, 51편의 두 반구간 가중치, 55편의 복원 오차와 희소성 비용을 같은 입력으로 다시 계산할 수 있다. 스튜디오에서 `python prep-44-55/examples.py`를 실행하면 참조 수치가 생성된다. [입력 및 계산식](examples.py) · [12편의 참조값](examples.json)

## 다른 20개 문서의 후보

이 표는 편성 전에 비교 연출과 실험 준비물을 결정할 후보 목록이다. 기존 영상에서 이어지는 내용을 첫 열에 기록했다. 시험 입력이나 모델 실측이 필요한 주제는 제작 시 그 결과를 대본에 넣는다.

| 기존 영상에서 다룬 범위 | 보완할 문서 절 | 후속 기술 | 제안하는 비교 |
|---|---|---|---|
| [2편](https://fogfog2.github.io/ai-concepts/docs/rf-detr.html#video-explainer) · Atto의 디코더 0층과 실행 시간 | [④ RF-DETR](https://fogfog2.github.io/ai-concepts/docs/rf-detr.html) 01절 | 디코더가 있는 RF-DETR의 변형 가능 어텐션 | 기준점은 고정하고 표본 오프셋만 옮겨, 어떤 위치의 특징을 섞는지 비교한다. |
| [19편](https://fogfog2.github.io/ai-concepts/docs/vision-transformer.html#video-explainer) · 패치 크기와 전역 어텐션 표의 크기 | [Vision Transformer](https://fogfog2.github.io/ai-concepts/docs/vision-transformer.html) 04절 | Swin의 이동 윈도우 | 같은 토큰에서 2개 층을 거쳐 닿는 이웃을 고정 윈도우와 이동 윈도우로 칠한다. |
| [3편](https://fogfog2.github.io/ai-concepts/docs/super-resolution.html#video-explainer) · 모바일 INT8 학습과 반올림 순서 | [Super-Resolution](https://fogfog2.github.io/ai-concepts/docs/super-resolution.html) 01–03절 | 초해상도와 조건부 평균 | 같은 저해상 무늬로 줄어드는 두 고해상 후보와 그 평균을 만든 뒤 MSE와 사라진 결을 읽는다. |
| [16편](https://fogfog2.github.io/ai-concepts/docs/image-quality-metrics.html#video-explainer) · 부분 참조 영상의 품질 지도 | [화질 평가 지표](https://fogfog2.github.io/ai-concepts/docs/image-quality-metrics.html) 01–02절 | 같은 MSE에서 달라지는 SSIM | 같은 원본에 제곱오차 합을 맞춘 두 왜곡을 만들고 전체 PSNR과 창별 SSIM 지도를 비교한다. |
| [4편](https://fogfog2.github.io/ai-concepts/docs/local-features.html#video-explainer) · LoMa의 대응선 및 PCK·자세 평가 | [지역 특징과 매칭](https://fogfog2.github.io/ai-concepts/docs/local-features.html) 02–03절 | 최근접 거리 비율 검사 | 1위 거리를 고정하고 2위 거리만 바꿔 반복 무늬에서 어떤 대응을 보류하는지 본다. |
| [9편](https://fogfog2.github.io/ai-concepts/docs/denoising.html#video-explainer) · 모바일 RAW 프레임 결합과 배포 비용 | [노이즈 제거](https://fogfog2.github.io/ai-concepts/docs/denoising.html) 04절 | Noise2Noise의 정답 조건 | 같은 신호에 독립이고 조건부 평균이 0인 잡음을 더한 경우와 고정 편향이 더해진 경우의 학습 목표를 비교한다. |
| [12편](https://fogfog2.github.io/ai-concepts/docs/isp-pipeline.html#video-explainer) · 분광 센서가 RGB 색 보정에 주는 단서 | [ISP](https://fogfog2.github.io/ai-concepts/docs/isp-pipeline.html) 01–02절 | Bayer 디모자이킹 | 같은 색 경계에서 실제로 측정된 한 채널과 이웃에서 보간한 두 채널을 따로 켜 본다. |
| [24편](https://fogfog2.github.io/ai-concepts/docs/ondevice-quantization.html#video-explainer) · 기울기로 층별 비트를 배정하는 방법 | [온디바이스 양자화](https://fogfog2.github.io/ai-concepts/docs/ondevice-quantization.html) 02절 | 정수 누산과 재양자화 | 같은 짧은 내적에서 영점 보정을 적용하거나 생략해 누산값을 읽고 출력 스케일로 되돌린다. |
| [30편](https://fogfog2.github.io/ai-concepts/docs/flash-attention.html#video-explainer) · 순전파 온라인 소프트맥스와 메모리 트래픽 | [FlashAttention](https://fogfog2.github.io/ai-concepts/docs/flash-attention.html) 04절 | 역전파의 어텐션 확률 재계산 | 같은 확률 블록을 저장해 읽거나 행별 정규화 통계로 재계산하며 저장 원소와 곱셈을 센다. |
| [31편](https://fogfog2.github.io/ai-concepts/docs/vision-language-models.html#video-explainer) · HAWK가 입력 뒤 남길 시각 토큰을 고르는 규칙 | [Vision-Language 모델](https://fogfog2.github.io/ai-concepts/docs/vision-language-models.html) 02절 | 시각 인코더와 언어 모델 사이의 커넥터 | 같은 패치 수에서 선형 투영과 정해진 수의 학습 질의로 압축하는 연결을 비교한다. |
| [8편](https://fogfog2.github.io/ai-concepts/docs/deblurring.html#video-explainer) · 자이로와 영상에서 흐림 커널을 추정하는 절차 | [디블러링](https://fogfog2.github.io/ai-concepts/docs/deblurring.html) 02절 | 역필터에서 노이즈가 증폭되는 이유 | 같은 주파수 성분을 작은 커널 값으로 나눈 결과와 정규화한 역필터의 복원·잡음 크기를 비교한다. |
| [11편](https://fogfog2.github.io/ai-concepts/docs/hdr-tone-mapping.html#video-explainer) · 채널별 게인과 국소 톤 보정 | [HDR 과 톤 매핑](https://fogfog2.github.io/ai-concepts/docs/hdr-tone-mapping.html) 02절 | 노출 브래케팅과 유령상 | 정지 배경은 고정하고 움직이는 물체의 노출 간 위치만 바꿔 단순 합성에서 생기는 이중 윤곽을 본다. |
| [18편](https://fogfog2.github.io/ai-concepts/docs/nms.html#video-explainer) · 겹친 상자의 점수를 낮추는 Soft-NMS | [NMS](https://fogfog2.github.io/ai-concepts/docs/nms.html) 04절 | DIoU-NMS의 억제 결정 | 최고 점수 상자를 고정하고 후보의 중심 거리와 억제 임계값을 함께 표시해 남는 후보를 비교한다. |
| [21편](https://fogfog2.github.io/ai-concepts/docs/controlnet.html#video-explainer) · 영 초기화된 연결의 학습 | [ControlNet](https://fogfog2.github.io/ai-concepts/docs/controlnet.html) 03–04절 | 확산 단계별 조건 적용 구간 | 같은 시드·프롬프트·조건 강도로 조건을 거는 구간만 바꿔 윤곽 추종과 질감 차이를 비교한다. |
| [28편](https://fogfog2.github.io/ai-concepts/docs/efficient-backbone.html#video-explainer) · MobileNetV4 UIB에서 공간 연산을 넣는 위치 | [경량 백본](https://fogfog2.github.io/ai-concepts/docs/efficient-backbone.html) 02절 | MobileNetV2 선형 병목 | 같은 좁은 투영 출력에 ReLU를 넣거나 빼서 음수 성분까지 다음 층에 전달되는지 본다. |
| [14편](https://fogfog2.github.io/ai-concepts/docs/pruning-sparsity.html#video-explainer) · NuWa가 중간 채널을 통째로 제거하는 방식 | [Pruning & Sparsity](https://fogfog2.github.io/ai-concepts/docs/pruning-sparsity.html) 03–04절 | 2대4 반구조적 희소성 | 0의 총개수가 같은 두 행에서 네 값씩 묶었을 때 지원 커널의 패턴을 만족하는지 검사한다. |
| [20편](https://fogfog2.github.io/ai-concepts/docs/clip.html#video-explainer) · 배치 내 대조 학습과 제로샷 후보 순위 | [CLIP](https://fogfog2.github.io/ai-concepts/docs/clip.html) 04절 | CLIP의 공간 관계 구분 | 같은 컵과 접시의 좌우만 바꾼 그림과 두 캡션으로 2×2 유사도표를 실측해 정답 순위를 비교한다. |
| [26편](https://fogfog2.github.io/ai-concepts/docs/curriculum-data-quality.html#video-explainer) · 합성 스테레오의 카메라 및 물체 분포 | [데이터 품질과 커리큘럼](https://fogfog2.github.io/ai-concepts/docs/curriculum-data-quality.html) 02·04절 | 근접 중복 제거와 과잉 제거 | 연속 촬영한 같은 장면과 드문 유사 장면을 섞고 중복 기준을 바꿔 남는 고유 장면을 센다. |
| [23편](https://fogfog2.github.io/ai-concepts/docs/nas.html#video-explainer) · 예산을 제한한 후보 순위 평가 | [NAS](https://fogfog2.github.io/ai-concepts/docs/nas.html) 03절 | DARTS의 연속 완화 | 한 간선의 두 연산을 가중합한 탐색 상태와 한 연산만 선택한 최종 구조의 출력을 비교한다. |
| [25편](https://fogfog2.github.io/ai-concepts/docs/mixture-of-experts.html#video-explainer) · MoECLIP이 패치별 전문가를 선택·결합하는 과정 | [Mixture of Experts](https://fogfog2.github.io/ai-concepts/docs/mixture-of-experts.html) 04절 | 전문가 분산 배치의 비용 | 전문가와 라우팅을 고정하고 장치 배치만 바꿔 활성 파라미터, 상주 가중치와 장치 간 전송을 센다. |

## 문서 연결

완성된 후속편은 해당 문서의 기존 영상 다음 자리에 배치한다. 예를 들어 깊이 추정은 세 번째 영상 패널이 된다. 기존 필터는 영상이 있는 **문서**를 세므로 같은 글에 영상을 한 편 더 발행하면 이 글의 영상 수만 늘어난다. 현재 44–55편은 제작 대본 단계다.
