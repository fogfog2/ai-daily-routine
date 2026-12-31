# WSP 검증 실험 · 방울토마토와 가격표

[실험 설계와 재현](experiment.md) · [대본](story.txt) · [허브 관리](../../../../wsp/README.md)

실험에는 Python 3.12, NumPy, Pillow, OpenCV가 필요하다. 영상은 공통 Supertonic 3 한국어 F2 프로필과 art/vit/speech.py를 쓴다. PyAV, imageio-ffmpeg, soundfile, Supertonic, ReportLab, pypdf, Playwright, Chrome, Windows 글꼴 Noto Sans KR 가변체, 맑은 고딕, Segoe UI와 Consolas가 있는 제작 환경에서 실행한다.

```powershell
$py = (Resolve-Path video-runtime/venv/Scripts/python.exe).Path
$art = (Resolve-Path ai-daily-routine/scripts/vision-reels/art/wsp-lab).Path
$env:WSP_LAB_WORK = Join-Path $PWD video-runtime/wsp-tomatoes
& $py "$art/experiment.py" $env:WSP_LAB_WORK
& $py "$art/voice_track.py"
& $py "$art/film.py" proof
& $py "$art/film.py" render
& $py "$art/package.py"
& $py ai-daily-routine/scripts/docs/gen_wsp_lab.py ai-concepts
```

기본 모델은 video-runtime/supertonic-3이다. WSP_LAB_MODEL과 WSP_LAB_OUT으로 모델과 출력을 바꾼다. measurements.json을 기존 기록과 대조한다. 입력을 새로 만들면 기록과 대본, 문서의 숫자를 함께 확인한다. gen_wsp_lab.py가 기록에서 두 페이지 공용 wsp-probe.js를 만든다. scripts/build-wsp.py로 허브의 프롬프트도 반영한다.

일반 발행 과정에서 sync-catalog.sh로 문서 후처리와 보관함 갱신을 마친 뒤 같은 환경에서 `& $py "$art/verify.py"`를 실행한다. 공개 사이트는 마지막에 주소를 인자로 덧붙여 검사한다. 플레이어와 보관함, 허브의 동일 평가 키는 wsp-lab/overview.mp4다. 기존 영상 교체 시 세 화면과 도판의 캐시 버전도 함께 갱신한다.

## 40개 발화의 화면 구성

| 시작 | 지금 볼 곳 | 바뀌는 것과 읽을 값 | 다음 단서 |
| --- | --- | --- | --- |
| 0초 | 팩의 홈 | 사람은 5알, 검사기는 6알 | 하나가 더 있다 |
| 9초 | 색 마스크 | 위쪽 덩어리만 사라져 5개 | 하나씩 뺄까 |
| 23초 | 두 번째 팩 | 6알 팩에서도 빼면 5가 된다 | 서로 다른 입력 필요 |
| 39초 | 출력층과 위쪽 띠 | 위쪽 개수에 0을 곱한다 | 0을 편집 |
| 67초 | 두 번째 가중치 | −1을 곱하면 두 팩의 출력이 5와 6으로 갈린다 | 다른 조건 |
| 81초 | 같은 18장 | 정답 12장, 6장, 18장, 후처리도 18장 | 두 알이 붙으면 |
| 99초 | 아래쪽 두 알과 가격표 | 한 알을 놓치고 하나를 더 센다 | 개수만 맞힌 이유 |
| 114초 | 처음 본 가격표 | 겹친 과일은 편집 후 6장 모두 오답 | 영역 분리가 한계 |

대본이나 음성 설정을 바꾸면 timeline.json의 발화와 film.py의 구절 표시 시각을 다시 맞춘다. proof로 장면을 확인한 뒤 본편을 렌더링한다.
