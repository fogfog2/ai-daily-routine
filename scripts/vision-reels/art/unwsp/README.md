# UnWSP · 모델이 자전거를 잊었을까?

[기술문서와 본편](https://fogfog2.github.io/ai-concepts/docs/unwsp.html#candidate-36f517a2a1527dcd) · [논문 원문](https://arxiv.org/html/2612.16657v1)

공개판 대본은 story.txt, 수치와 대조 조건은 experiment.md에 있다. 논문 그림 6의 두 후보를 바탕으로 합성한 입력을 설명하며 확산 모델을 재현하지 않는다. 이미지에 등장하는 자전거와 오토바이는 studio.py에서 치수를 정한 자체 모형이다. 입력 단어를 바꾸는 예시와 단일 밸류 행렬 계산, 실제 논문 표 1의 EMMA 수치를 구분한다.

## 본편을 다시 만들기

56편과 같은 Python 3.12, PyTorch CUDA 12 NVRTC, NVIDIA GPU, NumPy, Pillow, PyAV, imageio-ffmpeg, soundfile, Supertonic 3, Playwright 및 Chrome 환경을 사용한다. 글꼴은 Windows Noto Sans KR 가변 글꼴, Segoe UI 및 Consolas를 사용한다. 아래 명령은 두 저장소와 video-runtime이 나란히 있는 상위 폴더에서 실행한다.

    & ./video-runtime/venv/Scripts/python.exe ai-daily-routine/scripts/vision-reels/art/unwsp/build.py video-runtime/supertonic-3 video-runtime/unwsp ai-concepts/media/vision/unwsp

- 실험만 반복하려면 별도 폴더에서 experiment.py를 실행한다. 외부 패키지가 필요 없다.
- 한국어 F2 해설에는 공통 narration-profile.json과 art/vit/speech.py를 사용한다. story.txt의 대괄호는 화면 표기와 발음의 쌍이다. 45개 문장의 실제 발화 길이를 기준으로 10개 장면을 만든다.
- film.py proof로 문장별 배치를, verify.py가 만든 cut-check.jpg로 최종 영상의 첫 화면과 끝 화면, 장면 전환을 확인한다. 공개판은 H.264 24 fps, 1080×1920, 한국어 AAC 48 kHz다.
- package.py는 같은 수치로 도판 3장, PDF와 재실행 ZIP을 만든다. gen_unwsp.py는 experiment.py에서 계산한 좌표를 probe.html에 포함한다. 대본을 변경하면 화면의 수치, 장 이동 시간과 재생 시간, 카탈로그의 revision을 다시 맞춘다. 기술문서와 보관함 모두 unwsp/overview.mp4 평가 키를 유지한다.
