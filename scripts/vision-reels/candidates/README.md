# 영상 후보 발행

영상은 주제별 기술 문서에서 재생한다. 영상 보관함에서 제목과 제작 방식으로 검색하거나, 이 브라우저에서 좋아요·싫어요를 표시한 후보만 보고 JSON으로 내려받을 수 있다. 평가 식별자는 `media/vision/` 아래의 상대 경로다.

## 다음 영상 추가

1. 새 MP4를 공개 사이트의 `media/vision/<주제>/<새 버전>.mp4`에 저장한다. 기존 버전은 원래 경로에 둔다.
2. 후보 한 개마다 이 폴더의 `catalog.json`에 항목을 추가한다. `document`는 기술 문서의 slug, `topic`은 주제명, `file`은 MP4 상대 경로, `title`은 기존 버전과 구별되는 제목이다. `method`에는 사용한 도구와 어떤 입력을 어떻게 편집했는지 한국어 한 문장으로 적는다. 대표 이미지를 함께 올릴 때는 같은 폴더에 `<영상 이름>.preview.jpg`를 저장하고 `preview`를 `true`로 둔다. 기존 형식의 Remotion 본편은 평소처럼 `vision_reels.py`의 에피소드 목록에 등록한다.
3. 기존 발행 명령 `./scripts/ship-docs.sh "영상 후보 추가"`를 실행한다. 동기화는 각 MP4의 등록 여부와 대상 문서를 확인하고 보관함과 문서의 플레이어, 제작 방식, 평가 버튼을 갱신한다.

## 34–55편 미리보기 재현

34–55편은 각 재생기 아래에서 같은 화면의 본편 음성과 이전 음성을 오갈 수 있다. 음성을 다시 편집할 때는 초판 MP4와 대표 이미지를 별도 경로에 보관한다. 새 음성은 기존 미리보기 경로에 게시하고, 목록의 `revision`을 갱신한 뒤 `previousVoice`에 비교할 초판 경로를 적는다.

각 대본의 두 비교 조건과 같은 한국어 음성을 사용했다. 동시 비교형은 두 도식을 같은 화면에 놓고, 순차 해설형은 설명 중인 조건만 표시한다. 수치의 출처와 비교 조건은 각 에피소드 JSON 및 `prep-34-43`, `prep-44-55`에 있다.

낭독 대본은 `narration-ko.json`에 조건별로 적는다. 수식은 화면에 두고, 음성은 실제로 무슨 일이 일어나는지 짧은 한국어 문장으로 설명한다. 50편의 “오른쪽으로 두 칸, 아래로 한 칸”은 화면의 좌표 (2, 1)에 해당한다.

미리보기와 본편은 `../narration-profile.json`의 Supertonic 3 한국어 F2 음성, 합성 속도 1.02, 문장 사이 쉼 0.30초, 목표 음량 −16 LUFS를 공유한다. 생성된 발화 길이에 맞춰 미리보기의 화면을 전환한다. 음성 모델과 대본에 해당하는 WAV가 있어야 렌더가 진행된다. 발행 전에는 완성한 MP4를 같은 재생 음량에서 All-Pairs Correlation 본편과 이어 듣고, 숫자와 기술 용어 발음, 문장 끝의 쉼, 두 조건이 바뀌는 시점을 확인한다.

두 저장소가 있는 상위 폴더에서 실행한다. Python 환경에는 `supertonic==1.3.1`, soundfile, PyAV, Pillow, NumPy가 필요하다. FFmpeg와 맑은 고딕, 로컬 Supertonic 3 모델을 준비한다. 아래 예시는 50편 두 가지를 다시 만든다.

```powershell
$studio = 'ai-daily-routine/scripts/vision-reels/candidates'
& "$studio/voice.ps1" 'video-runtime/planned-voice' -Model 'video-runtime/supertonic-3' -Episodes flow-aperture
python "$studio/render.py" 'video-runtime/review-renders' 'video-runtime/planned-voice' flow-aperture
```
