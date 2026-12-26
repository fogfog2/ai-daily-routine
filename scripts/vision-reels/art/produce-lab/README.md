# 71–75편 · 딸기 표면에서 같은 지점 찾기

원본은 Scott Bauer가 촬영한 USDA ARS K9188-1 공개 사진 한 장이다. [원본 출처](https://commons.wikimedia.org/wiki/File:Closeup_of_a_strawberry.jpg)와 [실험 설계](protocol.md)를 참고한다. 직접 계산한 결과이며 독립적으로 촬영한 식품 데이터셋의 성능이 아니다.

| 편 | 첫 비교 | 결과를 공개하는 순서 | 한계 |
|---|---|---|---|
|71|45° 회전 사진의 실제 중심과 최고 상관 위치|각도별 위치 오차를 제시한 뒤 25°와 45°의 최고 점수를 대조한다.|높은 상관이 같은 위치를 보장하지 않는다.|
|72|흐림 전 기준점과 흐림 후 이웃 점|원본 기준 반경 3픽셀 안의 점을 σ 순으로 공개한다.|검출 수가 같아도 위치와 순위가 바뀐다.|
|73|원래 지점에서 멀리 떨어진 1순위 후보|두 거리를 비교하고 비율별 오연결과 버린 정답을 확인한다.|비율 검사는 기하 검증과 다르다.|
|74|같은 씨의 서로 다른 지점|허용 거리별 오연결을 공개한 뒤 모형 오차와 실제 오차를 비교한다.|단일 유사변환은 곡면의 회전을 모두 설명하지 못한다.|
|75|이동한 정답과 원본 크기로 추적한 점|시작 단계별 성공 수를 공개하고 실패 위치를 표시한다.|가림과 조명 변화는 검증하지 않았다.|

## 제작과 검증

두 저장소가 함께 있는 상위 폴더에서 실행한다. Windows, Python 3.12, NumPy, opencv-python-headless 5.1.0.95, Pillow, PyAV, imageio-ffmpeg, Supertonic 1.3.1, soundfile, reportlab, pypdf, Playwright와 Chrome을 사용했다. Noto Sans KR 가변 글꼴과 맑은 고딕, Supertonic 3 F2 모델을 사용한다. 공통 설정은 ../../narration-profile.json, 합성기는 ../vit/speech.py, 글꼴과 도형 도구는 ../sensor-lab/ink.py다.

```powershell
$py = './video-runtime/venv/Scripts/python.exe'
$lab = './ai-daily-routine/scripts/vision-reels/art/produce-lab'
$env:PYTHONPATH = "$PWD/video-runtime/iqa/deps"
& $py "$lab/experiment.py" video-runtime/produce-lab
& $py "$lab/voice_track.py"
& $py "$lab/film.py" proof
& $py "$lab/film.py" render
& $py "$lab/package.py"
& $py "$lab/verify.py"
& $py ai-daily-routine/scripts/docs/gen_produce_lab.py ai-concepts
```

문서 생성 후 scripts/catalog.py와 candidates/catalog.json에서 설명과 발화 길이를 확인하고, 사이트의 카탈로그와 본문 플레이어를 갱신한 다음 check_site.py를 실행한다. 이 검사는 새 브라우저 프로필에서 보관함과 문서 사이의 평가 상태, 재생, 중간 탐색, 한국어 자막, 네 가지 실험 조건과 다운로드를 대조한다. 각 공개 ZIP에서 experiment.py를 실행하면 다섯 실험을 함께 재현할 수 있다.
