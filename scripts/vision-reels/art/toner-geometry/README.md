# AI Daily 82 · Toner 입력 특징 보정

[원 논문](https://arxiv.org/html/2612.47176v1)의 공개 결과와 별도로 실시한 축소 실험이다. Python 3.12와 NumPy를 사용한다. 실행 폴더에서 다음과 같이 재현한다.

```
python -m pip install numpy
python experiment.py replay
```

replay/results.json을 동봉한 results.json과 대조한다. 가정과 지표 정의는 protocol.md에 있다.

measures.npz의 input, target, gram, iterations, weights, out은 각각 입력과 목표, 입력 2차 모멘트, 뉴턴·슐츠 중간 단계, 가중치와 출력이다. 각 배율마다 보정 끔과 켬 순으로 정렬했다.

저자 코드와 대조하려면 PyTorch CPU 환경에서 [공식 고정 버전](https://github.com/mohamad-amin/Toner/tree/90a2a6775c89aee0ccd71b8cc446788fab6853ac/src/toner)의 linalg.py와 reference.py를 upstream/toner에 담고 빈 __init__.py를 그 폴더에 둔다. python compare_reference.py upstream replay/check.json을 실행한다. 파일 두 개의 SHA-256을 확인한 뒤 공식 MuonT의 여덟 결과를 대조한다. reference-results.json은 최초 대조 기록이다. 저자 구현은 이 묶음에 포함하지 않았다.

## 영상 제작 저장소에서 본편 재생성

기존 영상 환경의 Supertonic 3 한국어 F2와 Noto Sans KR, 맑은 고딕을 사용한다. 제작 저장소의 상위 폴더에서 실행한 뒤 카탈로그와 보관함을 갱신해 verify.py로 확인한다.

```powershell
$lab = "./ai-daily-routine/scripts/vision-reels/art/toner-geometry"
$py = "./video-runtime/venv/Scripts/python.exe"
$env:PYTHONPATH = "$PWD/video-runtime/iqa/deps"
& $py "$lab/experiment.py" video-runtime/toner-geometry
& $py "$lab/speak.py"
& $py "$lab/film.py" proof
& $py "$lab/film.py" render
& $py "$lab/package.py"
& $py ai-daily-routine/scripts/docs/gen_toner_geometry.py ai-concepts
```
