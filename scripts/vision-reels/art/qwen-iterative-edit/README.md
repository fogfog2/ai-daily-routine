# AI Daily 78 · Qwen-Image-3.5의 연속 편집

## 공개 파일로 다시 계산하기

Python 3.12 환경에서 아래 명령을 실행한다. 알리바바 클라우드가 공개한 예시 파일 세 장을 내려받아 파일별 SHA-256을 확인한다. API 키나 모델 호출은 필요 없다. 예시 파일이 교체되면 검사를 멈춘다.

```powershell
python -m pip install numpy pillow
python experiment.py replay
```

replay/results.json과 함께 제공된 results.json을 비교한다. measures.npz에는 최대 채널 차이(maxRGB), 처음 정한 사각형(box), 그 바깥의 마스크(outsideMask)가 들어 있다. 바이트 단위로 색을 비교하며 색 관리 변환이나 이미지 정렬, 크기 변경을 거치지 않는다. 영역 정의와 가설은 protocol.md에 있다.

- [모델 정보](https://www.alibabacloud.com/help/en/model-studio/qwen-image-3-5)
- [포스터 원본 및 API 예시](https://www.alibabacloud.com/help/en/model-studio/qwen-image-edit-guide)
- [요청 사양](https://help.aliyun.cn/en/model-studio/qwen-image-generation-and-editing-api-reference)

## 본편 제작 환경

제작 저장소의 상위 작업 폴더에서 기존 영상 가상 환경과 로컬 Supertonic 3 모델을 사용한다. 영상 소스는 저장소에 있으며 이 실험 ZIP에는 측정에 필요한 코드와 수치만 넣었다. 포스터는 Alibaba Cloud의 공개 예시, 끝의 딸기 사진은 Scott Bauer, USDA ARS K9188-1이다. 상품 카드는 설명용이다.

```powershell
$lab = "./ai-daily-routine/scripts/vision-reels/art/qwen-iterative-edit"
$py = "./video-runtime/venv/Scripts/python.exe"
$env:PYTHONPATH = "$PWD/video-runtime/iqa/deps"
& $py "$lab/experiment.py" video-runtime/qwen-iterative-edit
& $py "$lab/speak.py"
& $py "$lab/film.py" proof
& $py "$lab/film.py" render
& $py "$lab/package.py"
& $py ai-daily-routine/scripts/docs/gen_qwen_edit.py ai-concepts
```
