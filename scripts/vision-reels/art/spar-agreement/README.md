# AI Daily 81 · SPAR 답변 위험도

[원 논문](https://arxiv.org/html/2612.39637v1)의 공개 결과와 별도로 실시한 축소 실험이다. Python 3.12와 NumPy를 사용한다. 실행 폴더에서 다음과 같이 재현한다.

```
python -m pip install numpy
python experiment.py replay
```

replay/results.json을 동봉한 results.json과 대조한다. 가정과 지표 정의는 protocol.md에 있다.

measures.npz에 여섯 사례의 입력(cases)과 세 값 D, A, I 및 정답 여부(scores)를 저장했다. all_answers와 all_scores는 네 단어의 가능한 응답 조합 256개와 계산 결과다. 0, 1, 2, 3은 차례로 배, 사과, 감, 자두다. 모형의 추론이나 위험 점수 예측은 포함하지 않는다.

## 영상 제작 저장소에서 본편 재생성

기존 영상 환경의 Supertonic 3 한국어 F2와 Noto Sans KR, 맑은 고딕을 사용한다. 제작 저장소의 상위 폴더에서 실행한 뒤 카탈로그와 보관함을 갱신해 verify.py로 확인한다.

```powershell
$lab = "./ai-daily-routine/scripts/vision-reels/art/spar-agreement"
$py = "./video-runtime/venv/Scripts/python.exe"
$env:PYTHONPATH = "$PWD/video-runtime/iqa/deps"
& $py "$lab/experiment.py" video-runtime/spar-agreement
& $py "$lab/speak.py"
& $py "$lab/film.py" proof
& $py "$lab/film.py" render
& $py "$lab/package.py"
& $py ai-daily-routine/scripts/docs/gen_spar.py ai-concepts
```
