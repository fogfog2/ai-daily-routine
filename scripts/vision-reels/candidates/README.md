# AI 개념 본편 제작과 발행

## 새 본편의 기준

1. 새 영상은 [공학 해설 본편 제작 기준](../ENGINEERING_LESSONS_KR.md)을 따른다. 설명할 기술의 예시는 신선식품 분류와 특징 매칭에서 먼저 찾는다. 첫 질문에 등장한 대상을 입력부터 출력까지 따라가며 실측 결과와 설명용 예시를 구별한다. 마지막에는 같은 사례로 처음 질문에 답하고 한계와 실제 쓰임을 짚는다.
2. 1분 이상의 해설을 기본으로 한다. Supertonic 3 한국어 F2의 실제 발화 길이에 맞춰 화면을 바꾸고 수식과 숫자는 한국어로 풀어 읽는다. 같은 주제와 대본은 가장 잘 설명하는 화면 구성 하나와 최신 음성만 쓴다. 짧은 미리보기나 비교용 후보는 따로 만들거나 게시하지 않는다.
3. 본편 MP4, 표지 이미지 `<영상 이름>.preview.jpg`, 한국어 자막 `ko.vtt`, 시간표 대본 `script.txt`를 `media/vision/<주제>/`에 둔다. 표지는 보관함 카드와 플레이어에서 쓸 정지 이미지다. MP4 경로로 좋아요와 싫어요를 구별하므로 기존 본편을 갱신할 때는 경로를 유지한다.
4. 완성본에서 숫자와 용어의 발음, 음량, 장면 전환, 자막을 확인한다. 이 폴더의 `catalog.json`에는 본편만 등록한다. `kind`는 `lesson`으로 두고 `document`, `topic`, `title`, `file`, `duration`, `method`에 대상 문서, 주제, 제목, 영상 경로, 길이, 제작 방법을 기록한다. `preview`와 `transcript`는 모두 참으로 둔다.
5. `./scripts/ship-docs.sh "개념 해설 본편 게시"`로 기술 문서와 영상 보관함을 갱신한다. 본편 재생과 자막, 평가 버튼을 확인한다. 기존 33편은 `vision_reels.py`에서 관리한다. `archived-labs.json`은 기존 제작 실험 50편의 기록으로 보존한다.

공통 제작 환경은 Python, `supertonic==1.3.1`, soundfile, PyAV, Pillow, NumPy, FFmpeg, 맑은 고딕과 로컬 Supertonic 3 모델이다. `../narration-profile.json`에 지정된 F2 음성의 속도는 1.02, 문장 사이 쉼은 0.30초, 목표 음량은 −16 LUFS다.

## Vision Transformer 개념 해설 재현

같은 고양이 사진에서 패치의 위치만 섞어 처음 질문과 마지막 분류 결과를 연결한다. `../art/vit/story.json`에서 문장마다 낭독문과 화면 자막을 구분한다. 합성된 실제 발화 길이에 맞춰 장면을 전환한다. 시청자가 패치 한 조각이 토큰이 되는 과정과 그 토큰의 정보가 최종 분류에 쓰이는 과정을 이어서 볼 수 있는지 확인한다.

두 저장소의 상위 폴더에서 아래 명령을 실행한다. 공통 제작 환경에 Segoe UI 글꼴이 필요하다. 저장된 `measurements.json`으로 렌더링할 수 있다. 실험을 다시 하려면 PyTorch와 torchvision을 설치하고 [ViT-B/16 가중치](https://download.pytorch.org/models/vit_b_16-c867db91.pth)를 사용해 첫 번째 Python 명령을 실행한다.

```powershell
$studio = 'ai-daily-routine/scripts/vision-reels/art/vit'
$work = 'video-runtime/vit-overview'
python "$studio/measure.py" 'video-runtime/vit_b_16-c867db91.pth'
python "$studio/speech.py" 'video-runtime/supertonic-3' $work
python "$studio/film.py" $work 'ai-concepts/media/vision/vit-overview'
```

어텐션 계산 예시의 비율은 설명용이다. 1·6·12층 지도는 각 층에서 분류 토큰이 패치에 준 가중치를 헤드별로 구해 평균한 뒤 층마다 밝기를 조정한 것이다. 마지막 비교 수치는 한 사진에서 특정 클래스에 부여한 확률이다. 이를 모델 전체의 정확도로 해석하지 않는다.

## 34–55편 본편 재현

[본편 22개 모아보기](https://fogfog2.github.io/ai-concepts/videos.html?series=34-55)에서 순서대로 확인할 수 있다. 각 문서에서 본편을 재생하고 다음 편으로 이동할 수 있다.

`../art/series/34.txt`부터 `55.txt`까지의 첫 줄은 에피소드 키, 주제, 제목, 제작 설명이다. 다음 여섯 줄은 장면 제목, 도식 아래의 요점과 세 문장이다. 세로줄로 필드를 나누고 숫자와 약어는 `[화면 표기/낭독]`으로 구분한다. ViT와 같은 음성 생성기를 사용한다. 34·35편에는 저장된 ResNet-18 측정값을 사용하고 36–55편에는 `prep-34-43`, `prep-44-55`의 계산 예시를 사용한다. 각 원본 명세에 담긴 출처는 플레이어 아래에서 확인한다.

두 저장소가 있는 상위 폴더에서 실행한다. 추가로 `imageio-ffmpeg`를 설치한다. 번호를 지정하면 해당 편만 다시 합성하고 렌더링할 수 있다. 최종 검사와 등록은 22편 전체가 대상이다.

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
