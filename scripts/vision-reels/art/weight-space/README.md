# 56편 · Weight Space Learning

[본편 및 기술문서](https://fogfog2.github.io/ai-concepts/docs/weight-space-learning.html#candidate-365e34e6df88900c)

가중치와 편향을 입력으로 받는 분류기를 설명하는 4분 30초 한국어 세로 영상이다. 학습한 신경망으로 계산한 거리장, 실제 학습 단계별 출력, 순열 실험과 오류 사례, 가중치 공간의 이해·표현·생성을 다룬다. 금속판은 합성 형상의 치수로 직접 렌더링했다. 실험 조건과 데이터 사전은 [experiment.md](experiment.md)에 있다.

## 실행 순서

이 작업 공간에서는 ai-daily-routine, ai-concepts, video-runtime이 나란히 있다. PowerShell에서 이 세 폴더의 상위 경로를 기준으로 실행한다. 실험은 CPU에서도 가능하다. 3D 장면은 CUDA 12 NVRTC와 compute capability 8.0 이상의 NVIDIA GPU를 사용한다. 현재 제작 환경은 Python 3.12, PyTorch 2.10.0+cu126, NumPy, Pillow, PyAV, imageio-ffmpeg, soundfile, Supertonic 3, Playwright, Chrome, Windows용 Noto Sans KR 가변 글꼴과 Segoe UI, Consolas다.

    $py = './video-runtime/venv/Scripts/python.exe'
    $studio = 'ai-daily-routine/scripts/vision-reels/art/weight-space'
    & $py "$studio/experiment.py" video-runtime/weight-space
    & $py "$studio/voice_track.py"
    & $py "$studio/film.py" proof
    & $py "$studio/film.py" render
    & $py "$studio/figures.py"
    & $py "$studio/package.py"
    & $py "$studio/verify.py"

- 영상과 같은 수치로 그리려면 첫 단계 대신 게시된 experiment.zip 속 NPZ, CSV, summary.json을 video-runtime/weight-space에 풀어 둔다. 장치에 따라 재학습 결과가 달라질 수 있다. verify.py는 고정된 대본과 수치가 일치하는지도 확인한다.
- 음성은 video-runtime/supertonic-3의 모델과 기존 narration-profile.json 설정을 쓴다. story.txt는 [화면 표기/발음]을 통해 숫자를 읽고 실제 발화 길이로 자막과 장면을 맞춘다.
- film.py render 2처럼 장 번호를 0부터 지정하면 해당 부분만 출력한다. 그 뒤 film.py finish로 열 장을 합친다. proof는 작업 폴더용 검수 이미지이며 게시 영상은 overview.mp4 한 편이다.
- package.py는 인쇄용 해설, 코드와 측정 결과를 담은 ZIP, 웹 실험용 model-481.json을 쓴다. docs/gen_weight_learning.py는 이 데이터와 probe.html을 문서에 포함한다. 표준 문서 빌드와 카탈로그 동기화로 플레이어와 보관함을 갱신한다.
- 본편과 정지 그림, 원고, 자막, PDF, 실험 ZIP은 ai-concepts/media/vision/weight-space-learning에 둔다. 웹 실험은 외부 서비스 없이 로컬에서 거리 함수를 평가한다.
