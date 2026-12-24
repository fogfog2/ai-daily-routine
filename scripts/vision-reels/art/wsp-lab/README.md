# WSP 검증 실험

[실험 설계와 경계 조건](experiment.md) · [대본](story.txt) · [허브 관리](../../../../wsp/README.md)

실험 코드만 실행할 때는 Python 3.10 이상과 표준 라이브러리를 쓴다. 영상은 프로젝트 공통 Supertonic 3 한국어 F2 프로필과 art/vit/speech.py를 사용한다. Python 3.12, NumPy, Pillow, PyAV, imageio-ffmpeg, soundfile, Supertonic, Playwright, Chrome과 Windows Noto Sans KR 가변 글꼴, Consolas가 있는 제작 환경에서 두 저장소와 video-runtime의 상위 폴더를 기준으로 실행한다.

```powershell
$py = (Resolve-Path video-runtime/venv/Scripts/python.exe).Path
$art = (Resolve-Path ai-daily-routine/scripts/vision-reels/art/wsp-lab).Path
New-Item -ItemType Directory -Force video-runtime/wsp-lab | Out-Null
Push-Location video-runtime/wsp-lab
& $py "$art/experiment.py"
Pop-Location
& $py "$art/voice_track.py"
& $py "$art/film.py" proof
& $py "$art/film.py" render
& $py "$art/package.py"
& $py "$art/verify.py"
& $py ai-daily-routine/scripts/docs/gen_wsp_lab.py
```

음성 모델은 video-runtime/supertonic-3을 기본으로 읽는다. WSP_LAB_MODEL, WSP_LAB_WORK, WSP_LAB_OUT 환경 변수로 모델, 중간 작업, 영상 출력 폴더를 지정할 수 있다. 위치를 바꾸면 values.json도 해당 작업 폴더에 생성한다. 실험 코드 수정 후에는 판정표와 본문, 도판 및 내레이션이 일치하는지 다시 확인한다.

story.txt의 각 장은 제목과 짧은 구분어로 시작한다. 대괄호는 화면 표기와 실제 발음을 나눈다. 24개 발화의 시간으로 7개 장면을 그린다. 도입은 설계 치수에서 투영한 3D 관통 구멍과 조명 모식도다. 수치는 values.json에서 읽는다. verify.py는 등록한 원자료와 대본, 전체 프레임, 오디오 크기와 음량, 자막 및 자료 묶음을 검사한다.

gen_wsp_lab.py가 기술문서와 두 페이지 공용 wsp-probe.js를 생성한다. 일반 발행 시 sync-catalog.sh의 build-docs.py 단계에서 문서에 플레이어와 탐색 기능을 붙인다. 보관함과 허브, 문서의 동일 평가 키는 wsp-lab/overview.mp4다.
