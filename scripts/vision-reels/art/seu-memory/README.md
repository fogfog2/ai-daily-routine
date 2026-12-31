# AI Daily 80 · SEU-Mem과 8번째 상자

[원 논문](https://arxiv.org/html/2612.47016v1)의 식 (3)과 표 3을 바탕으로 한 별도 실험이다. Python 3.12, NumPy와 Pillow로 실행한다. 모델이나 네트워크는 필요하지 않다.

```powershell
python -m pip install numpy pillow
python experiment.py replay
```

replay/results.json을 동봉한 results.json과 비교한다. 크기별로 1~22번째에 표시한 좌우 입력 쌍을 각각 한 번 비교한다. 알고리즘과 입력 조건은 protocol.md에 있다.

- cases에서 full은 과거 64칸을 그대로 저장, pooled는 15칸에 전체 평균 한 칸을 더해 저장할 때의 좌우 구별 여부다. pooled_color_only는 요약 결과에서 위치 번호를 제거한 뒤의 비교다. 이 경우 최근 두 장은 원래 순서가 유지된다.
- measures.npz의 pixelsums는 무표시, 큰 표시 왼쪽·오른쪽, 작은 표시 왼쪽·오른쪽 순이다. order와 squared는 각 실험의 칸 순위와 거리 제곱의 정수 표현이다. 칸의 RGB 평균 거리를 구하려면 squared의 제곱근을 64 × 96²으로 나눈다.
- active의 축은 크기 2종, 시점 22곳, 방법 2종, 좌우 2종, 토큰 448개, 값 4개 순이다. 각 토큰의 앞 세 값은 RGB 평균에 64 × 96²을 곱한 정수다. 마지막 값은 0부터 시작하는 칸 번호다. 전체 평균은 −1이다. 본편과 웹의 칸 번호는 1부터 센다.
- 입력 PNG 다섯 장을 함께 제공한다. 합성 그림을 다시 그릴 때 Pillow 버전에 따라 회전된 가장자리의 색이 조금 달라질 수 있다. 재현 환경은 versions.txt를 참고한다.

## 본편 재제작

영상 저장소의 기존 제작 환경에서 아래 순서로 실행한다. Supertonic 3 한국어 F2 모델, Noto Sans KR과 맑은 고딕이 필요하다. 컷 길이는 실제 발화와 맞췄다.

```powershell
$lab = "./ai-daily-routine/scripts/vision-reels/art/seu-memory"
$py = "./video-runtime/venv/Scripts/python.exe"
$env:PYTHONPATH = "$PWD/video-runtime/iqa/deps"
& $py "$lab/experiment.py" video-runtime/seu-memory
& $py "$lab/speak.py"
& $py "$lab/film.py" proof
& $py "$lab/film.py" render
& $py "$lab/package.py"
& $py ai-daily-routine/scripts/docs/gen_seu_memory.py ai-concepts
```

기술 문서의 공통 메뉴와 영상 보관함을 생성한 뒤 verify.py로 디코딩과 재현 실험, 웹 동작을 확인한다.
