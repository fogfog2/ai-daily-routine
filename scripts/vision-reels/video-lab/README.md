# 같은 Grad-CAM 장면을 세 방식으로 제작하기

[비교 영상](gradcam-remotion-comfy.mp4)의 왼쪽은 배포된 Remotion 영상, 오른쪽은 ComfyUI 기본 노드로 실측 지도 두 장을 보간한 결과다. [스토리보드](../gradcam-class-map.json)의 첫 장면 마지막 대사(15.891–22.000초)를 사용한다. 고양이와 커피 사진은 고정되고, 설명할 클래스를 바꾸면 강조 위치가 달라진다. 오른쪽 중간 프레임은 두 결과 사이의 시각적 전환이다. 원래 모델에서 측정한 값은 양 끝 지도에 있다.

## 로컬 시작

Linux 또는 Windows WSL2에서 Git, Python 3.12와 venv, FFmpeg 및 ffprobe를 설치한 뒤 아래 명령을 실행한다. GPU 실행은 WSL에서도 nvidia-smi가 GPU 이름과 VRAM을 표시해야 한다. PyTorch 설치 페이지에서 드라이버와 호환되는 CUDA wheel index URL을 골라 TORCH_INDEX_URL에 설정한다. [PyTorch 설치](https://pytorch.org/get-started/locally/)

```bash
cd scripts/vision-reels/video-lab
python3 lab.py prepare
bash start-local.sh
```

스크립트는 run/ComfyUI에 고정 버전과 전용 Python 환경을 설치하고 CUDA 텐서를 사용할 수 있는지 확인한 뒤 http://127.0.0.1:8188 에서 실행한다. CPU 전용은 별도 환경에서 다음처럼 시작한다.

```bash
VISION_COMFY_DIR="$PWD/run/ComfyCPU" bash start-local.sh --cpu
```

## 제작 경로

1. **Remotion 기준본**. prepare가 기존 배포 영상의 동일 구간을 run/baseline.mp4로 추출한다. 전체 재렌더는 [기존 제작 안내](../README.md)를 따른다.
2. **ComfyUI 경량 경로**. 서버를 켠 상태에서 두 번째 터미널의 같은 디렉터리에서 `python3 lab.py blend run/ComfyUI`를 실행한다. CPU 설치 시 인수는 run/ComfyCPU다. input에 실측 지도를 복사하고 기본 ImageBlend → ImageBatch → CreateVideo → SaveVideo 그래프를 제출한다. 결과는 해당 설치의 output/vision-lab에 저장된다.
3. **ComfyUI LTX-2.5 로컬 생성**. [모델 접근](https://huggingface.co/Lightricks/LTX-2.5)을 확보하고 UI에 run/ltx-local.json을 연다. 워크플로의 Model Links 메모대로 필수 가중치를 models 아래 각 디렉터리에 둔다. LoadImage에 run/cat.png를 업로드하고 세로 비율, 8초, prompt enhance 꺼짐을 확인한 뒤 Run을 누른다. 22B INT8 모델 및 별도 텍스트 인코더가 필요하다. 메모리 부족 시 ResolutionSelector의 megapixels를 낮춰 재시도하고, 가중치 로드 단계부터 실패하면 경량 경로를 사용한다. 출력을 run/ltx.mp4로 복사한다.
4. **Google Flow**. [Flow](https://labs.google/flow/about)에서 로그인한 뒤 새 프로젝트의 Frames to Video에서 첫 프레임으로 run/cat.png를 올리고 run/prompt.txt 내용을 붙인다. LTX와 동일하게 시작 프레임 하나, 세로 9:16, 8초로 생성한다. 계정에서 해당 설정을 지원하는 모델을 선택하고 결과를 run/flow.mp4로 내려받는다. 사용 모델, 표시된 크레딧, 생성 시간을 기록한다.

## 결과 비교

```bash
python3 lab.py compare run/flow.mp4 run/ltx.mp4
```

run/comparison.mp4의 열 순서는 기준본, Flow, LTX다. 경량 경로의 MP4도 인수에 추가할 수 있다. 기준본 한국어 음성을 공통으로 붙이고 첫 6.109초를 비교한다. 시선이 잔으로 이동하는 시점, 원본 사진 형태와 위치의 보존, 끝 프레임과 run/coffee.png의 강조 위치 일치 여부를 확인한다. 생성본의 색 농도나 최대점은 실측 데이터로 인용하지 않는다. 속도 비교 시 GPU 이름, VRAM, 해상도, 대기 포함 시간, 재시도 횟수를 함께 기록한다.
