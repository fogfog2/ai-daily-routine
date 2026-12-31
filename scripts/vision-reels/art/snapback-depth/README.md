# AI Daily 79 · SnapBack과 오렌지 경계

[원 논문](https://arxiv.org/html/2612.47022v1)의 3절과 4.2절에서 원리와 보고값을 확인할 수 있다. 이 ZIP은 색 경계 하나를 따라가는 단순 규칙의 재현 자료다. SnapBack의 구현이나 가중치가 필요하지 않다. Python 3.12와 NumPy 환경에서 폴더 안에서 실행한다.

```
python -m pip install numpy
python experiment.py replay
```

replay/results.json을 동봉된 results.json과 대조한다. cases의 첫 행은 흐린 지도, 나머지는 −2칸부터 +2칸까지 옮긴 색 경계다. 0부터 세는 focus 3은 영상의 4번 칸이다. measures.npz에는 정답(truth), 필터 입력(neighborhoods), 계수(weights), 각 조건의 깊이(predictions)와 절대 오차(errors)가 담긴다. 단위는 cm다. 자세한 가정은 protocol.md를 참조한다.

## 제작 저장소에서 본편 만들기

스크립트는 ai-daily-routine/scripts/vision-reels/art/snapback-depth 폴더에 있다. 동급 경로의 ai-concepts 공개 사이트와 video-runtime에 한국어 글꼴, Supertonic 3 모델이 준비된 제작 환경을 사용한다. 프로젝트 루트에서 실행한다.

```powershell
$lab = "./ai-daily-routine/scripts/vision-reels/art/snapback-depth"
$py = "./video-runtime/venv/Scripts/python.exe"
$env:PYTHONPATH = "$PWD/video-runtime/iqa/deps"
& $py "$lab/experiment.py" video-runtime/snapback-depth
& $py "$lab/speak.py"
& $py "$lab/film.py" proof
& $py "$lab/film.py" render
& $py "$lab/package.py"
& $py ai-daily-routine/scripts/docs/gen_snapback.py ai-concepts
```

카탈로그와 영상 보관함을 생성한 뒤 verify.py에서 디코딩과 재현 실험, 웹 동작을 확인한다. 숫자를 읽는 발화 길이가 바뀌면 film.py의 장면 및 자막 시점도 다시 맞춘다.
