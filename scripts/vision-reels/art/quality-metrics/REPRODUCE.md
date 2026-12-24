# 화질 지표 실험 다시 실행하기

ZIP을 푼 폴더의 reference.png가 기준 영상이다. 새 폴더에 이 파일과 experiment.py만 복사한 뒤 그 안에서 실행한다. Python 3.12를 썼다.

    python -m pip install numpy scipy pillow scikit-image==0.26.0 torch==2.10.0 torchvision==0.25.0 lpips==0.1.4
    python experiment.py

처음 한 번은 torchvision이 공개 SqueezeNet 1.1 가중치를 받는다. CPU 계산이다. 원본 재렌더링이나 음성·영상 생성은 필요 없다.

- results.json에 모든 점수와 7개 층의 LPIPS 기여량이 있다. PSNR이 무한대인 원본 대조군은 null로 기록한다.
- A와 B 뒤 숫자는 절대 오차 크기다. shift는 한 픽셀 이동이다. PNG는 각 조건의 8비트 영상이다.
- 각 npz의 diff는 기준 대비 부호 있는 밝기 차이다. ssim, luminance, contrast_structure는 유효 창의 SSIM, 밝기 유사도, 대비·구조 결합항이다. 원본 좌표 (x, y)의 값은 [y-5, x-5]로 찾는다.
- 계산 환경에 따라 마지막 자릿수는 다를 수 있다. 결과를 대조할 때는 평균 SSIM과 LPIPS의 절대 허용 오차 0.00001을 권한다. 세부 조건과 참고 링크는 experiment.md에 있다.
