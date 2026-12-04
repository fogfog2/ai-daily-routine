# 영상 후보 발행

영상은 주제별 기술 문서에서 재생한다. 영상 보관함에서 제목과 제작 방식으로 검색하거나, 이 브라우저에서 좋아요·싫어요를 표시한 후보만 보고 JSON으로 내려받을 수 있다. 평가 식별자는 `media/vision/` 아래의 상대 경로다.

## 다음 영상 추가

1. 새 MP4를 공개 사이트의 `media/vision/<주제>/<새 버전>.mp4`에 저장한다. 기존 버전은 원래 경로에 둔다.
2. 후보 한 개마다 이 폴더의 `catalog.json`에 항목을 추가한다. `document`는 기술 문서의 slug, `topic`은 주제명, `file`은 MP4 상대 경로, `title`은 기존 버전과 구별되는 제목이다. `method`에는 사용한 도구와 어떤 입력을 어떻게 편집했는지 한국어 한 문장으로 적는다. 대표 이미지를 함께 올릴 때는 같은 폴더에 `<영상 이름>.preview.jpg`를 저장하고 `preview`를 `true`로 둔다. 기존 형식의 Remotion 본편은 평소처럼 `vision_reels.py`의 에피소드 목록에 등록한다.
3. 기존 발행 명령 `./scripts/ship-docs.sh "영상 후보 추가"`를 실행한다. 동기화는 각 MP4의 등록 여부와 대상 문서를 확인하고 보관함과 문서의 플레이어, 제작 방식, 평가 버튼을 갱신한다.

## 34–55편 미리보기 재현

각 대본의 두 비교 조건과 같은 한국어 음성을 사용했다. 동시 비교형은 두 도식을 같은 화면에 놓고, 순차 해설형은 설명 중인 조건만 표시한다. 수치의 출처와 비교 조건은 각 에피소드 JSON 및 `prep-34-43`, `prep-44-55`에 있다.

두 저장소가 있는 상위 폴더에서 실행한다. 렌더러에는 Python, PyAV, Pillow, NumPy가 필요하고, Windows 음성 합성에는 Microsoft Heami, 글자 렌더링에는 맑은 고딕을 사용한다.

```powershell
$studio = 'ai-daily-routine/scripts/vision-reels/candidates'
& "$studio/voice.ps1" 'video-runtime/planned-voice'
python "$studio/render.py" 'video-runtime/review-renders' 'video-runtime/planned-voice'
```
