# 83편 · 온디바이스 초해상도와 NanoVSR

[논문](https://arxiv.org/html/2607.10495v1)과 [공식 코드](https://github.com/filippawlicki/nanovsr/tree/73caf14d6ddf9fd115165c5546be62aacf49b6a2)의 공개 체크포인트 두 개를 사용한다. Scott Bauer가 촬영한 [USDA ARS K9188-1](https://commons.wikimedia.org/wiki/File:Closeup_of_a_strawberry.jpg) 사진 한 장으로 합성한 입력이다. 공개 사진의 원본은 strawberry.jpg다. 실험 가정과 범위는 protocol.md에 있다.

## 내려받은 자료에서 재실행

Python 3.12에서 다음과 같이 실행한다. 첫 실행 때 저자 저장소의 고정 버전 모델 정의와 v1.0 및 v1.1 가중치를 받아 SHA-256을 검사한다. 인터넷 연결이 필요하다. 학습과 모바일 속도 측정은 하지 않는다.

    python -m pip install torch==2.10.0 numpy==2.5.4 Pillow==12.3.0
    python experiment.py replay

replay/results.json의 cases를 동봉한 results.json과 비교한다. 각 배열의 순서는 전체와 씨 주변이다. CPU와 라이브러리에 따라 반올림 경계의 픽셀에서 작은 차이가 날 수 있다. fusion_max_abs는 이동 1 px 조건의 중앙 프레임에서 배포용 병합 전후 출력 차이의 최댓값이다. 클리핑·양자화 전 단위다.

measures.npz는 NumPy로 읽는다. gt와 input은 중앙 정답과 중앙 입력이다. shift, still, whole, fast, cut은 각각 1, 0, 4, 16 px 이동과 장면 전환이다. 뒤에 _lr을 붙이면 저해상도 15장, _history와 _current는 직전 상태와 현재 상태의 채널별 절댓값을 평균한 지도다. _bicubic은 보간, _reset과 _past는 단방향 상태 초기화와 유지, _both는 양방향의 중앙 출력이다. 모든 픽셀 데이터는 RGB 순서다.

## 제작 저장소에서 본편을 다시 만들 때

제작 소스는 ai-daily-routine/scripts/vision-reels/art/nano-sr에 있다. 두 저장소의 상위 폴더에서 프로젝트의 Supertonic 3 한국어 F2, PyAV, imageio-ffmpeg, OpenCV, ReportLab, Noto Sans KR과 맑은 고딕이 있는 환경을 쓴다. 저장소에서는 produce-lab의 사진을 공유한다.

    $lab = "ai-daily-routine/scripts/vision-reels/art/nano-sr"
    python "$lab/experiment.py" video-runtime/nano-sr
    python "$lab/speak.py"
    python "$lab/film.py" proof
    python "$lab/film.py" render
    python "$lab/package.py"
    python ai-daily-routine/scripts/docs/gen_super_resolution.py ai-concepts
    python "$lab/verify.py"

공통 build-docs.py 후처리가 영상과 탐색 링크를 삽입한다. probe.json의 기준값, 장면표, 음성의 숫자와 공개 결과를 함께 검증한다.
