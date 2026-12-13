# 논문 해설 본편 — UnWSP / Code as Pixels

UnWSP는 [공학 해설 본편](../unwsp/README.md)으로 제작합니다. 아래 렌더 명령은 UnWSP에서 이 제작기로 연결되며 별도의 세로 영상 제작 환경이 필요합니다. 두 회차는 원문 보고 수치와 설명용 도식을 구분합니다. 논문 실험을 새로 실행하지 않습니다. 기술별 본편 한 편만 제작하고 별도 짧은 버전이나 생성 비교는 등록하지 않습니다. 게시일과 논문의 최초 제출일은 별개입니다.

1. 두 저장소의 최신 main을 남겨 둔 작업 공간에서 `site-pages`를 공개 저장소에 연결합니다. Python 환경에 `supertonic==1.3.1`, Pillow, NumPy, soundfile, FFmpeg를 준비합니다. Supertonic 3 ONNX와 F2 스타일은 공식 배포본을 사용합니다.
2. 해당 날짜에 제작할 한 주제만 렌더링합니다. `SLUG`는 `unwsp` 또는 `code-as-pixels`입니다.

   ```sh
   python scripts/vision-reels/art/research-papers/render.py "$SLUG" "$MODEL_DIR" "$WORK_DIR" "site-pages/media/vision/$SLUG"
   python scripts/vision-reels/art/research-papers/register.py "$SLUG" "$(TZ=Asia/Seoul date +%F)"
   ./scripts/ship-docs.sh --dry-run
   ```

3. Code as Pixels 타이머는 `timer_art.py`로 재현한 설명용 도식이지 논문 모델 출력이 아닙니다. RGB 차이와 알파 합성은 실제 계산하고, 알파가 0인 픽셀을 합성 전후 비교합니다. 편집 정확도와 생성 점수는 구분합니다. 작화·해설은 Dot에서 작성했으며 Astra xhigh 실행으로 기록하지 않습니다.
4. 런타임의 `check.jpg`(UnWSP는 `cut-check.jpg`)로 프레임과 자막을 검수합니다. 영상·대본·자막 간 시간, 음량, All-Pairs Correlation 기준 영상 대비 발음·전환을 확인합니다. 문서와 영상 보관함의 재생·평가 버튼을 확인한 뒤 `ship-docs.sh`로 양쪽 main을 발행합니다. 클라우드에 Git 인증이 없으면 연결된 GitHub 도구로 동일한 변경만 fast-forward 반영합니다. 생성된 검수 프레임·모델·임시 음성 파일은 게시하지 않습니다.
