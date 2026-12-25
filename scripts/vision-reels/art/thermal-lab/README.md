# 68–70편 · 열 센서판 실험

같은 9 × 9 가상 센서판에서 잡음 제거, 압축 복원, 조건 없는 생성을 비교한다. 실제 센서에서 측정한 온도가 아니다. 가설과 통제 조건은 [실험 계획](protocol.md), 논문과 구현 링크는 [주제 목록](topics.json), 수치 해설은 [도판 설명](guides.json)에 있다. 각 편의 ZIP에 해당 회차의 원자료와 실행 방법을 담았다.

| 편 | 기술문서 | 조건 | 평가 |
| --- | --- | --- | --- |
| 68 | graph-neural-networks | 학습한 이웃 혼합을 0~32회 반복 | 256장 전체 점 RMSE와 장별 최고 온도의 평균 |
| 69 | autoencoders-vae | 같은 모델에 열점 1개와 2개를 각각 입력 | 256쌍에서 조건별 전체 점 RMSE |
| 70 | diffusion-models | 역과정의 신경망 입력 t와 65−t | 같은 초기화 256쌍에서 장별 최근접 기준 RMSE의 평균 |

## 제작

두 저장소와 video-runtime이 나란히 놓인 상위 폴더에서 실행한다. Python 3.12, NumPy 2.5.4, PyTorch 2.10.0, Pillow, PyAV, imageio-ffmpeg, soundfile, Supertonic 1.3.1, Playwright, Chrome을 사용한다. 글꼴은 Windows의 Noto Sans KR 가변 글꼴과 Consolas, 음성 모델은 video-runtime/supertonic-3을 쓴다. 공통 narration-profile.json과 art/vit/speech.py를 사용한다.

    $py = './video-runtime/venv/Scripts/python.exe'
    $studio = './ai-daily-routine/scripts/vision-reels/art/thermal-lab'
    $episodes = 68..70
    foreach ($n in $episodes) {
        & $py "$studio/experiment.py" $n "video-runtime/thermal-lab/$n"
    }
    & $py "$studio/voice_track.py" @episodes
    foreach ($n in $episodes) {
        $env:THERMAL_EPISODE = $n
        & $py "$studio/film.py" proof
        & $py "$studio/film.py" render
        & $py "$studio/package.py"
        & $py "$studio/verify.py" --repeat
    }

기존 결과를 쓸 때는 첫 반복문 대신 ZIP의 data.npz와 summary.json을 해당 번호 폴더에 푼다. 각 대본의 장 제목 다음 줄부터 한 줄씩 합성한다. 대괄호 안에서 화면 표기와 발음을 슬래시로 나눈다. film.py는 실제 발화 길이에 맞춰 일곱 장을 렌더링한다. verify.py의 --repeat는 ZIP에 든 코드로 다시 계산해 모든 배열과 지표를 대조한다.

## 기술문서

package.py가 출력한 probe-68.json부터 probe-70.json까지의 값을 scripts/docs/thermal_lab.py가 읽는다. 각 문서의 첫 사례를 슬라이더로 조작할 수 있다. 원자료를 바꾸면 guides.json과 대본, 도판 수치, 자막, 영상 길이 표기를 함께 검토한다.

일반 빌드에서 site-pages를 공개 사이트 체크아웃으로 연결한 뒤 scripts/docs의 gen_gnn.py, gen_vae.py, gen_diffusion.py를 실행한다. sync-catalog.sh가 카탈로그, 영상 보관함과 본문 탐색을 갱신한다. 형제 폴더 ai-concepts에 결과가 있는 환경에서는 아래 명령으로 모바일과 데스크톱의 검색, 자막, 중간 탐색, 평가 동기화, 각 단계의 81개 색상, 다운로드를 검사한다.

    & $py "$studio/check_site.py"

## 오프라인 모아보기

    & $py "$studio/bundle.py"

video-runtime/thermal-lab/index.html에서 세 편을 바로 재생할 수 있다. AI-Concepts-68-70.zip을 다른 곳에 풀 때는 하위 폴더를 함께 유지하고 index.html을 연다. 영상, 자막, 웹 실험, 고해상도 도판, PDF와 재현 자료가 포함된다. 논문과 참고 구현으로 이동하는 링크만 인터넷 연결을 사용한다.

