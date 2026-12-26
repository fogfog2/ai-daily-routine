# 화질 평가 지표 · PSNR은 같은데 왜 한쪽만 거칠어 보일까?

[기획과 통제 조건](experiment.md) · [실험 재현](REPRODUCE.md) · [한국어 대본](story.txt) · [문서](../../../../../ai-concepts/docs/image-quality-metrics.html#candidate-868ebaadae834783)

## 본편 구성

기존 16편의 후속 기획을 확장했다. 원본이 있는 상황에서 픽셀 오차의 부호를 바꾸고, 정렬 조건의 영향도 별도로 확인한다. 시간은 공통 F2 설정으로 생성한 발화에서 얻었다.

| 시작 | 장면과 질문 | 비교 자료 |
| --- | --- | --- |
| 0분 00초 | 화질 점수는 왜 같을까? | 같은 배경의 A와 B 확대, 부호가 다른 두 오차의 제곱 |
| 0분 11초 | 어떤 조건을 고정할까? | 3D 렌더와 흑백 기준 영상, 밝기 여유 |
| 0분 27초 | 제곱하면 무엇이 사라질까? | 좌표 (100, 90)의 부호와 제곱, 전체 PSNR |
| 0분 53초 | 이웃한 밝기는 어떻게 달라질까? | 11 × 11 창과 한 행의 밝기 |
| 1분 18초 | 어디서 SSIM이 떨어질까? | 같은 범례의 지도, 오차 크기별 평균 |
| 1분 45초 | 사람이 고른 답은 어디에 쓰일까? | LPIPS 학습 모식도와 실제 층별 기여량 |
| 2분 20초 | 이동도 오류로 잡힐까? | 한 픽셀 이동 및 479열 재정렬 |
| 2분 45초 | 복원에서 무엇을 지켜야 할까? | 지표 선택과 눈금 확대 |

## 제작 환경

두 저장소와 video-runtime이 같은 폴더에 있는 Windows 환경이다. Python 3.12, 프로젝트의 Supertonic 3 F2 모델, 공통 narration-profile.json, Noto Sans KR 가변 글꼴, Segoe UI, Consolas, 맑은 고딕을 사용한다. 실험 패키지 외에 mitsuba 3.10, supertonic 1.3.1, soundfile, imageio-ffmpeg, av, opencv-python-headless, reportlab, pypdf와 Playwright가 필요하다. 셔터음은 Sound에서 생성한 2.5초 길이의 스테레오 효과음을 편집해 넣었다. 원본과 연속 생성 파일은 공개 묶음에서 제외한다.

1. video-runtime/iqa 폴더에서 studio.py final을 실행한다. Mitsuba로 렌더한 가상 카메라의 studio.png와 측정 기준인 reference.png를 만든다. 발표 수치 재현에는 ZIP의 기준 파일을 사용한다.
2. 같은 폴더에서 experiment.py, narrate.py를 실행한다. 전자는 측정값과 창별 지도를, 후자는 대괄호 안의 표기와 발음을 분리한 뒤 음성·시간표·자막을 저장한다.
3. 같은 작업 폴더에서 dolly.py를 실행한다. Mitsuba의 경로 추적으로 실제 3D 좌표에서 시점을 이동하며 99프레임을 계산한다. 고정 모형과 조명에 대해 프레임당 12표본을 사용한다. 이 장면의 픽셀은 지표 계산에 들어가지 않는다.
4. 작업 폴더의 Sound 녹음 한 개를 사용해 film.py로 영상을 만든다. package.py가 도판, PDF, ZIP, 웹용 파일과 scores.json을 만든다. gen_image_quality.py가 probe.html에 점수를 넣는다. 영상 식별자는 quality-metrics/overview.mp4다.
5. verify.py는 새 임시 폴더에서 실험을 반복하고 전체 프레임과 오디오, 자막, 인쇄물, 압축 파일을 확인한다. check_site.py는 로컬 문서와 보관함의 연결, 한국어 자막, 탐색, 실험과 내려받기를 두 화면 크기로 검사한다.
