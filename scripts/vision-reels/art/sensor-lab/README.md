# 58–67편 · 센서로 보는 예측과 불확실성

[본편 10편과 웹 실험](https://fogfog2.github.io/ai-concepts/videos.html?series=58-67) · [공학 해설 제작 기준](../../ENGINEERING_LESSONS_KR.md)

센서로 측정할 수 있는 물리량과 알고 싶은 양을 구분하는 데서 출발한다. 직선 이송대(58, 65), 표면 측정기(59, 60), 양단 지지 보(61, 66), 전동기(62–64, 67)를 여러 관점에서 살펴본다. 장치가 같아도 편별로 별도의 합성 실험을 수행했다. 각 편의 설정과 한계는 guides.json에, 질문·축·단위·세 조건·원문 링크는 topics.json에 있다.

## 다시 만들기

ai-daily-routine, ai-concepts, video-runtime이 있는 상위 폴더에서 실행한다. 실험만 재현할 때는 각 편의 공개 ZIP에 포함된 README.md를 따른다. Python 3.12에서 NumPy, SciPy, scikit-learn, threadpoolctl, PyTorch를 사용하며 실험의 난수 시드는 편 번호다. 기존 결과로 렌더링할 때는 첫 반복문 대신 각 ZIP의 data.npz, curves.csv, summary.json을 해당 번호 폴더에 배치한다.

영상에는 CUDA 지원 PyTorch, NVRTC와 compute capability 8.0 이상 GPU, Pillow, PyAV, imageio-ffmpeg, Supertonic, soundfile, Playwright와 Chrome이 필요하다. 음성 모델 폴더는 video-runtime/supertonic-3이다. Noto Sans KR 가변 글꼴과 Windows의 Consolas, Segoe UI, Georgia를 사용한다.

    $py = './video-runtime/venv/Scripts/python.exe'
    $studio = 'ai-daily-routine/scripts/vision-reels/art/sensor-lab'
    $episodes = 58..67
    foreach ($n in $episodes) {
        & $py "$studio/experiment.py" $n "video-runtime/sensor-lab/$n"
    }
    & $py "$studio/lesson.py" @episodes
    & $py "$studio/film.py" proof @episodes
    & $py "$studio/film.py" render @episodes
    & $py "$studio/publish.py" @episodes
    & $py "$studio/verify.py" @episodes

- 한 편만 만들 때는 `$episodes = @(58)`처럼 지정한다. 58.txt부터 67.txt까지 각 파일에 여섯 장의 해설을 둔다. 화면 표기와 발화가 다르면 `[화면/읽는 법]`으로 적는다. 한국어 F2 음성 길이에 맞춰 각 문장의 시작과 끝을 정한다. 원고의 18개 줄은 카메라 구도를 지정한다. 한 줄 안에서 문장을 분리해도 같은 구도가 이어지며, film.py의 REVEALS에서 비교값을 소개할 문장에 맞춰 막대를 공개한다.
- rig.cu와 bench.py는 기구와 센서를 그리고 graphs.py와 mechanism.py는 원자료와 계산 과정을 시각화한다. film.py proof로 장면을 먼저 확인한다. 영상에 쓴 결과를 publish.py에서 도판, PDF, 웹 실험용 수치, 재현 자료로 내보낸다.
- 새 실험으로 교체할 때 편별 summary.json의 scores를 scores.json에 반영하고 대본, guides.json과 표의 수치를 확인한다. scripts/docs/gen_sensor_lab.py가 이 파일들과 probe.html을 사용한다. 기술문서 생성 뒤 build-docs.py와 카탈로그 동기화 절차로 플레이어, 보관함, 검색 목록을 갱신한다.
- 각 문서의 슬라이더는 저장된 결과를 읽는다. 61편과 66편의 선 그래프에는 첫 시험 사례를 표시하고 표에는 전체 시험 결과를 표시한다. 63편은 학습 범위 안과 바깥을 나눠 평가한다.
