# 영상 후보 발행

영상은 주제별 기술 문서에서 재생한다. 영상 보관함에서 제목과 제작 방식으로 검색하거나, 이 브라우저에서 좋아요·싫어요를 표시한 후보만 보고 JSON으로 내려받을 수 있다. 평가 식별자는 `media/vision/` 아래의 상대 경로다.

## 다음 영상 추가

1. 개념 해설은 한 사례로 문제를 제시하고, 입력이 어떤 단계를 거쳐 출력이 되는지 보여준 뒤 처음 질문에 답한다. 전체 과정과 실제 결과를 설명할 수 있도록 1분 이상을 기본으로 잡는다. 같은 대본으로 만든 화면 구성은 한 편을 골라 최신 음성으로 게시한다.
2. 새 영상은 `media/vision/<주제>/`에 저장하고 이 폴더의 `catalog.json`에 등록한다. `kind`는 개념 해설이면 `lesson`, 짧은 예시면 `example`, 제작 실험이면 `lab`이다. `document`는 기술 문서의 slug, `topic`은 주제명, `file`은 MP4 상대 경로, `title`은 영상 제목이다. `method`에는 사용한 도구와 편집 방법을 간단히 적는다. `preview`가 참이면 같은 폴더에 `<영상 이름>.preview.jpg`를, `transcript`가 참이면 `ko.vtt`와 `script.txt`를 함께 올린다. 기존 형식의 Remotion 본편은 `vision_reels.py`의 에피소드 목록에 등록한다.
3. 기존 발행 명령 `./scripts/ship-docs.sh "영상 후보 추가"`를 실행한다. 동기화는 각 MP4의 등록 여부와 대상 문서를 확인하고 보관함과 문서의 플레이어, 제작 방식, 평가 버튼을 갱신한다.

## Vision Transformer 개념 해설 재현

같은 고양이 사진에서 패치의 위치만 섞어 처음 질문과 마지막 분류 결과를 연결한다. `../art/vit/story.json`에서 문장마다 낭독문과 화면 자막을 구분한다. 합성된 실제 발화 길이에 맞춰 장면을 전환한다. 시청자가 패치 한 조각이 토큰이 되는 과정과 그 토큰의 정보가 최종 분류에 쓰이는 과정을 이어서 볼 수 있는지 확인한다.

두 저장소의 상위 폴더에서 아래 명령을 실행한다. 아래 미리보기와 같은 환경에 Segoe UI 글꼴이 필요하다. 저장된 `measurements.json`으로 렌더링할 수 있다. 실험을 다시 하려면 PyTorch와 torchvision을 설치하고 [ViT-B/16 가중치](https://download.pytorch.org/models/vit_b_16-c867db91.pth)를 사용해 첫 번째 Python 명령을 실행한다.

```powershell
$studio = 'ai-daily-routine/scripts/vision-reels/art/vit'
$work = 'video-runtime/vit-overview'
python "$studio/measure.py" 'video-runtime/vit_b_16-c867db91.pth'
python "$studio/speech.py" 'video-runtime/supertonic-3' $work
python "$studio/film.py" $work 'ai-concepts/media/vision/vit-overview'
```

어텐션 계산 예시의 비율은 설명용이다. 1·6·12층 지도는 각 층에서 분류 토큰이 패치에 준 가중치를 헤드별로 구해 평균한 뒤 층마다 밝기를 조정한 것이다. 마지막 비교 수치는 한 사진에서 특정 클래스에 부여한 확률이다. 이를 모델 전체의 정확도로 해석하지 않는다.

## 34–55편 본편 재현

[본편 22개 모아보기](https://fogfog2.github.io/ai-concepts/videos.html?series=34-55)에서 순서대로 확인할 수 있다. 각 문서에는 본편을 먼저 배치하고 짧은 예시는 별도의 평가와 주소를 유지한다.

`../art/series/34.txt`부터 `55.txt`까지의 첫 줄은 에피소드 키, 주제, 제목, 제작 설명이다. 다음 여섯 줄은 장면 제목, 도식 아래의 요점과 세 문장이다. 세로줄로 필드를 나누고 숫자와 약어는 `[화면 표기/낭독]`으로 구분한다. ViT와 같은 음성 생성기를 사용한다. 34·35편에는 저장된 ResNet-18 측정값을 사용하고 36–55편에는 `prep-34-43`, `prep-44-55`의 계산 예시를 사용한다. 각 원본 명세에 담긴 출처는 플레이어 아래에서 확인한다.

두 저장소가 있는 상위 폴더에서 실행한다. 미리보기 환경에 `imageio-ffmpeg`가 추가로 필요하다. 영상 생성은 Windows 맑은 고딕을 사용한다. 번호를 지정하면 해당 편만 다시 합성하고 렌더링할 수 있다. 최종 검사와 등록은 22편 전체가 대상이다.

```powershell
$studio = 'ai-daily-routine/scripts/vision-reels/art/series'
$episodes = 34..55
python "$studio/series.py" @episodes
python "$studio/run.py" --proof @episodes
python "$studio/run.py" @episodes
python "$studio/verify.py"
python "$studio/register.py"
```

`video-runtime/series/<번호>/check.jpg`에서 문장별 화면과 줄바꿈을 확인한다. 검사에서는 전체 프레임, 오디오 타임스탬프의 연속성, 발화 구간별 음량, 자막과 대본을 확인한다. 등록 후 위 발행 절차를 따른다.

## 34–55편 미리보기 재현

34–55편은 주제별로 짧은 예시 한 편을 선정했다. 특징 지도와 마스크를 크게 볼 필요가 있는 합성곱 필터, U-Net, 파놉틱 분할은 도식을 차례로 보여 준다. 수치 차이를 읽는 다른 예시는 두 조건을 같은 화면에 둔다. 음성 수정 시 기존 파일을 갱신하고 목록의 `revision`을 바꾼다. 수치의 출처와 비교 조건은 각 에피소드 JSON 및 `prep-34-43`, `prep-44-55`에 있다.

낭독 대본은 `narration-ko.json`에 조건별로 적는다. 수식은 화면에 두고, 음성은 실제로 무슨 일이 일어나는지 짧은 한국어 문장으로 설명한다. 50편의 “오른쪽으로 두 칸, 아래로 한 칸”은 화면의 좌표 (2, 1)에 해당한다.

미리보기와 본편은 `../narration-profile.json`의 Supertonic 3 한국어 F2 음성, 합성 속도 1.02, 문장 사이 쉼 0.30초, 목표 음량 −16 LUFS를 공유한다. 생성된 발화 길이에 맞춰 미리보기의 화면을 전환한다. 음성 모델과 대본에 해당하는 WAV가 있어야 렌더가 진행된다. 발행 전에는 완성한 MP4를 같은 재생 음량에서 All-Pairs Correlation 본편과 이어 듣고, 숫자와 기술 용어 발음, 문장 끝의 쉼, 두 조건이 바뀌는 시점을 확인한다.

두 저장소가 있는 상위 폴더에서 실행한다. Python 환경에는 `supertonic==1.3.1`, soundfile, PyAV, Pillow, NumPy가 필요하다. FFmpeg와 맑은 고딕, 로컬 Supertonic 3 모델을 준비한다. 아래 예시는 50편의 선정본을 다시 만든다.

```powershell
$studio = 'ai-daily-routine/scripts/vision-reels/candidates'
& "$studio/voice.ps1" 'video-runtime/planned-voice' -Model 'video-runtime/supertonic-3' -Episodes flow-aperture
python "$studio/render.py" 'video-runtime/review-renders' 'video-runtime/planned-voice' flow-aperture
```
