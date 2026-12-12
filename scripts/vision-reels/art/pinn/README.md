# 57편 · 열전도 방정식으로 보는 물리 정보 신경망

[본편과 웹 실험](https://fogfog2.github.io/ai-concepts/docs/physics-informed-neural-networks.html#candidate-cfbc60235e3393d4) · [공학 해설 제작 기준](../../ENGINEERING_LESSONS_KR.md) · [측정 조건과 자료 사전](experiment.md)

하나의 실험으로 금속 막대의 온도 기록, 자동 미분, 잔차와 손실, 3가지 학습 조건의 비교를 설명한다. 관측 구간은 0~6초, 평가 구간은 6.2~20초다. 열확산율 추정은 정문제와 비교하기 위한 개념 예시이며 학습 결과는 정문제에 해당한다.

## 다시 만들기

ai-daily-routine, ai-concepts, video-runtime의 공통 상위 폴더에서 실행한다. 실험에는 Python 3.12, NumPy, PyTorch가 필요하다. 영화는 CUDA 12 NVRTC와 compute capability 8.0 이상 GPU, Noto Sans KR 가변 글꼴, Consolas, Segoe UI, Supertonic 3, soundfile, Pillow, PyAV, imageio-ffmpeg, Chrome, Playwright를 사용한다. 음성 모델은 video-runtime/supertonic-3에 둔다.

    $py = './video-runtime/venv/Scripts/python.exe'
    $studio = 'ai-daily-routine/scripts/vision-reels/art/pinn'
    & $py "$studio/experiment.py" video-runtime/pinn
    & $py "$studio/voice_track.py"
    & $py "$studio/film.py" proof
    & $py "$studio/film.py" render
    & $py "$studio/figures.py"
    & $py "$studio/package.py"
    & $py "$studio/verify.py"

- 첫 단계 대신 공개 ZIP의 data.npz, observations.csv, scores.csv, summary.json을 video-runtime/pinn에 풀면 본편에서 쓴 예측값을 그대로 사용할 수 있다.
- story.txt에 화면 표기와 읽는 법을 나눠 적었다. 음성 길이를 기준으로 자막과 장면을 배치한다. film.py render 3처럼 번호를 주면 해당 장만 다시 출력하며 장 번호는 0부터 시작한다. 수정한 장을 포함해 다시 합칠 때는 film.py finish를 사용한다.
- rig.cu는 100 mm 막대와 센서를 직접 렌더링한다. 여기에 온도를 표시할 때는 실험의 기준해를 사용한다. 장치의 재질 표현과 받침대는 설명을 위한 시각화다.
- package.py가 첫 실행의 세 신경망을 networks.json에 기록한다. scripts/docs/gen_pinn.py가 이 값과 probe.html을 문서에 포함한다. 갱신 후 문서와 카탈로그를 다시 빌드한다. verify.py는 영상 전체, 대본, 수치, 도판과 배포 자료를 검사한다.
- 원 논문과 열전도 예제 링크는 문서와 인쇄용 해설에 포함했다. 본편 수치는 이 주제를 위해 수행한 실험에서 얻었다.
