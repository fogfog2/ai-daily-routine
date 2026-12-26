# 30편 · FlashAttention

[해설 원고](story.txt) · [계산 조건과 참고 자료](REPRODUCE.md) · [계산 결과](results.json)

첫 두 칸과 마지막 한 칸으로 나눠도 정규화 기준을 맞추면 같은 가중평균이 나온다. 첫 장면의 사진은 이 저장소의 Grad-CAM 입력 중 Stefan van der Walt의 Chelsea(CC0)다. 사진에 대응하는 점수표와 칩 내부 블록의 움직임은 설명용 모식도다. 세 항의 계산에는 고정된 가상 수치를 사용했다. 마지막 장면의 A100 수치는 논문 그림 2에서 옮겼다.

## 한국어 해설과 영상

최근 화질 평가 편과 같은 `art/vit/speech.py`와 공통 `narration-profile.json`을 쓴다. Supertonic 3의 한국어 F2, 속도 1.02, 합성 8단계다. 음성 합성용 한글과 자막 표기는 `[표기/발음]`으로 분리한다. 문장 사이는 0.30초, 장면 사이는 0.62초다. 문장마다 음성과 설정으로 캐시 키를 만든다. 전체 발화에 맞춰 장면을 배치한 뒤 2회 음량 보정으로 통합 음량을 약 -16 LUFS에 맞춘다.

두 저장소와 video-runtime이 있는 폴더에서 실행한다. Windows, Python 3.12, Noto Sans KR 가변 글꼴, Segoe UI, Consolas, 맑은 고딕으로 확인했다. 로컬 모델은 video-runtime/supertonic-3 아래 onnx와 voice_styles를 사용한다. 영상 환경은 supertonic 1.3.1, numpy, soundfile, Pillow, av, imageio-ffmpeg가 필요하다. 도판은 reportlab과 pypdf가 설치된 Python에서 Poppler의 pdftoppm을 사용한다.

```powershell
$studio = 'ai-daily-routine/scripts/vision-reels/art/flashattention'
$voicePython = 'video-runtime/venv/Scripts/python.exe'
& $voicePython "$studio/experiment.py" | Set-Content -Encoding utf8 "$studio/results.json"
& $voicePython "$studio/narrate.py"
& $voicePython "$studio/film.py"
& $voicePython "$studio/film.py" install
python "$studio/package.py"
```

마지막 줄은 인쇄용 패키지가 설치된 Python으로 실행한다. `film.py`는 video-runtime/flashattention에 overview.mp4, overview.preview.jpg, ko.m4a, 문장 시간표와 자막을 만든다. install은 검수 후 기존 30편의 video.mp4, poster.jpg, ko.vtt, script.txt를 갱신한다. 기존 주소와 평가 키는 flashattention-online/video.mp4다. 기술문서와 보관함은 flashattention-online.json의 edition을 읽는다. 원래의 scenes는 이전 Remotion 제작 기록이다. 원고를 변경할 때는 새 재생 시간에 맞춰 edition.seconds와 README의 시간을 갱신한다.

## 확인 구간

| 시작 | 화면 |
| --- | --- |
| 00:00 | 사진 조각 수와 점수표 크기 |
| 00:25 | 한 행의 가중평균 |
| 01:00 | 첫 블록의 최댓값과 두 합 |
| 01:25 | 새 기준으로 보정하고 다음 항 더하기 |
| 01:51 | 보정을 생략한 비교 계산 |
| 02:13 | A100의 전송량과 실행 시간 |
