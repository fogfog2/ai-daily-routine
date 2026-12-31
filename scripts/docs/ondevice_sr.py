"""Device-oriented sections for the existing Super-Resolution lesson."""
import json
from pathlib import Path

PROBE = Path(__file__).resolve().parents[1] / "vision-reels/art/nano-sr/probe.json"
ROOT = "../media/vision/nano-sr"
PAPER = "https://arxiv.org/html/2607.10495v1"
MODEL = "https://github.com/filippawlicki/nanovsr/tree/73caf14d6ddf9fd115165c5546be62aacf49b6a2"
MAI = "https://arxiv.org/html/2611.00963v1"
EDGE = "https://openaccess.thecvf.com/content/CVPR2025/papers/Hadji_Edge-SD-SR_Low_Latency_and_Parameter_Efficient_On-device_Super-Resolution_with_Stable_CVPR_2025_paper.pdf"

METHODS = f"""
  <section id="on-device">
    <h2><span class="n">06</span>온디바이스 화질 향상은 어디서 시작할까?</h2>
    <p>매대에서 휴대폰으로 딸기를 확대한다고 하자. 씨 끝이 뭉개지는 이유가 어두운 조명인지, 손떨림인지,
    이미 작게 저장된 사진인지에 따라 <strong>기기 안에서 활용할 수 있는 정보</strong>가 다르다.
    확대하기 전에 촬영 원본과 화면에 띄울 때까지 허용되는 시간을 먼저 확인한다.</p>
    <div class="scroller"><table class="data">
      <thead><tr><th>사용 장면</th><th>무엇을 계산하나</th><th>어디서 실패하나</th></tr></thead>
      <tbody>
        <tr><td>어두운 곳에서 촬영</td><td>RAW 연사를 정렬하고 신뢰도가 높은 표본을 합쳐 잡음과 색 보간 오차를 줄인다.</td><td>움직인 잎이나 가려진 씨가 두 겹으로 남을 수 있다.</td></tr>
        <tr><td>한 장을 즉시 확대</td><td>작은 CNN이 저해상도에서 특징을 추출하고 마지막에 채널을 픽셀로 옮긴다.</td><td>샤프닝으로 반사광과 압축 블록까지 강조될 수 있다.</td></tr>
        <tr><td>라이브 미리보기</td><td>단방향 영상 SR이 이전 화면의 특징을 재사용한다.</td><td>화면이 갑자기 바뀌면 이전 장면의 흔적이 남는지 확인한다.</td></tr>
        <tr><td>녹화 영상 보정</td><td>양방향 모델이 앞뒤 화면을 모두 읽고 같은 시점의 특징을 합친다.</td><td>미래 입력을 기다리고 중간 특징을 저장해야 한다.</td></tr>
        <tr><td>갤러리 사진 보정</td><td>경량 확산 모델이 자연스러운 질감을 추정한다.</td><td>원본에 없던 무늬가 생기거나 타일 경계가 보일 수 있다.</td></tr>
      </tbody>
    </table></div>
    <p><a href="https://research.google/pubs/handheld-multi-frame-super-resolution/">Google의 손떨림 기반 다중 프레임 복원</a>은
    손이 미세하게 움직일 때 센서가 조금씩 다른 위치를 관측한다는 점을 이용한다. 기준 프레임에 맞춘 RAW 표본을 합치며
    색까지 복원한다. 서로 어긋난 영역의 기여도를 낮춰야 잔상이 줄어든다.
    <a href="denoising.html">노이즈 제거</a>는 불규칙한 변동을 줄이고,
    <a href="deblurring.html">디블러링</a>은 노출 중 퍼진 경계를 좁힌다.
    <a href="hdr-tone-mapping.html">톤 매핑</a>은 표시할 밝기 범위를 조절한다. 각각의 효과를 분리해서 비교해야 한다.</p>
    <p><strong>잡음을 먼저 줄이는 경우.</strong> 저조도 사진에서 딸기 씨와 비슷한 크기의 잡음이 보이면
    같은 배율로 확대한 결과를 노이즈 제거 전후로 비교한다. 잡음이 줄면서 씨 끝이 사라질 수도 있기 때문이다.
    <a href="https://openaccess.thecvf.com/content/CVPR2026W/MAI/papers/Kayani_Real_Image_Denoising_with_Knowledge_Distillation_for_High-Performance_Mobile_NPUs_CVPRW_2026_paper.pdf">Kayani 등(MAI 2026, 표 2)</a>은
    큰 교사 모델의 출력을 이용해 3×3 합성곱과 ReLU 위주로 구성한 작은 노이즈 제거 모델을 학습했다.
    Snapdragon 8 Elite에서 같은 모델로 1920×1088 영상을 한 장 처리할 때 GPU는 127 ms, NPU는 46.1 ms가 걸렸다.
    카메라가 초당 30장을 보낸다면 이 단계만으로도 한 프레임 간격을 넘는다.</p>
    <p><strong>한 장만 남았다면</strong> 입력의 열화에 맞는 모델을 고른다.
    <a href="{EDGE}">Edge-SD-SR (CVPR 2025, §3.5)</a>은 저해상도 입력을 활용해
    한 단계 확산으로 복원하고 디코더를 실제 추론 출력에 맞춰 조정한다. 논문에서 Galaxy S24의
    QNN 2.19, 가중치 8비트·활성값 16비트 조건으로 128×128 패치 한 장을 512×512로 키우는 데 약 38 ms가 걸렸다.
    512×512 사진 전체를 2048×2048로 키우려면 겹치는 타일 25회를 처리해 약 1.1초가 걸렸다.
    패치 한 장의 시간으로 사진 전체의 응답을 예측하면 비용을 과소평가한다.</p>
  </section>

  <section id="deployment">
    <h2><span class="n">07</span>모바일 NPU에서 4K 한 장을 처리하는 비용</h2>
    <p><a href="{MAI}">Mobile AI 2026 보고서 표 1·2</a>는 같은 3배 확대를 두 가지 기기와 정밀도로 평가했다.
    입력은 1280×720, 출력은 3840×2160이다. 아래 값은 <strong>각 트랙 우승 모델의 논문 보고값</strong>이다.</p>
    <div class="scroller"><table class="data">
      <thead><tr><th>모델</th><th>가속기와 정밀도</th><th>PSNR</th><th>실행 시간</th></tr></thead>
      <tbody>
        <tr><td>AntYSP</td><td>Snapdragon 8 Elite Gen 5 NPU · INT8</td><td>29.96 dB</td><td>4.33 ms</td></tr>
        <tr><td>ZTE_cv</td><td>Dimensity 9500 NPU · FP16</td><td>30.91 dB</td><td>110 ms</td></tr>
      </tbody>
    </table></div>
    <p>두 행은 모델 구조, 기기, 런타임이 모두 다르다. <strong>정밀도만 바꾼 효과</strong>를 보려면 같은 모델을 추적한다.
    AntYSP의 FP32 대비 INT8 손실은 0.08 dB였다. 팀은 학습 때 여러 경로를 둔 블록을 배포 전에 합치고,
    <a href="ondevice-quantization.html">양자화 인식 학습</a>으로 반올림 영향을 줄였다.
    이 페이지의 기존 INT8 영상에서 병합과 반올림의 순서를 비교할 수 있다.</p>
    <div class="note"><b>30 fps 미리보기는 한 장에 평균 33.3 ms를 쓴다.</b>
    앱에서는 카메라 입력, 색 변환, 메모리 복사, 추론, 화면 합성을 나눠 잰다.
    가속기가 지원하지 않는 연산이 CPU나 GPU로 넘어가는지도 추적한다.
    예를 들어 1280×720의 32채널 INT8 특징 맵 하나만 28.1 MiB다.
    가로세로를 먼저 3배 키우면 같은 채널 수에서 253.1 MiB가 된다.
    이는 한 텐서의 크기를 계산한 예이며 앱 전체의 최대 메모리와는 다르다.</div>
    <p><a href="mobile-runtime.html">실기기 프로파일링</a>에서는 같은 입력을 연속 재생해 초기 구동과 열이 오른 뒤의
    중앙값·95백분위 지연, 전력, 프레임 누락을 함께 기록한다. 작은 패치로 나눌 때는 겹침 폭을 바꾸며
    경계의 줄무늬와 중복 계산량을 확인한다.</p>
  </section>

  <section>
    <h2><span class="n">08</span>NanoVSR은 이전 화면에서 무엇을 남길까?</h2>
    <p><a href="{PAPER}">NanoVSR (ECCV 2026)</a>은 <a href="optical-flow.html">광류</a>를 따로 계산하지 않고
    현재 프레임의 특징과 누적 상태를 더해 합성곱으로 갱신한다. 저자들은 Vimeo-90K의 짧은 영상으로 먼저 학습한 뒤
    REDS 영상으로 학습을 이어 갔다. <a href="{MODEL}">공식 구현</a>에는 2026년 12월 공개된
    라이브용 <strong>226k-ONEWAY</strong>도 있다. 이 이름은 양방향 원형에서 왔다. 역방향 경로를 뺀 단방향 모델의
    배포 파라미터는 150,789개이고 양방향은 225,797개다.</p>
    <figure><a href="{ROOT}/figure-2.png"><img loading="lazy" width="3000" height="1750" style="width:100%;height:auto;display:block"
    src="{ROOT}/figure-2.png" alt="딸기 영상의 직전 상태와 현재 입력에서 갱신한 상태로 4배 복원 결과를 만드는 과정"></a>
    <figcaption>입력 112×112에서 상태 한 개는 32채널이다. 청록색은 각 위치에서 32개 숫자의 절댓값을 평균한 값이다. 확대하려면 도판을 누른다.</figcaption></figure>
    <p><strong>연산 경로를 합치는 방법.</strong> 학습하는 동안 같은 특징을 3×3 합성곱, 1×1 합성곱, 항등 경로로 보낸다.
    배포할 때는 각 경로의 배치 정규화 통계를 고정하고 가중치와 편향에 반영한다. 1×1 필터와 항등 필터를 3×3 중앙에 놓고
    세 필터와 편향을 각각 더하면 같은 계산을 한 번에 할 수 있다. 비선형 활성화는 합친 뒤에 적용한다.
    아래 1 px 이동 조건에서 병합 전후 단방향 모델의 최대 출력 차이는 FP32에서 0.000003 미만이었다.</p>
    <p><strong>출력은 어떻게 커질까?</strong> 두 번의 픽셀 셔플로 한 변을 112 → 224 → 448로 늘린다.
    모델이 계산한 보정값을 현재 프레임의 쌍선형 확대 결과에 더한다. 비교 실험의 바이큐빅 기준선은 이 내부 경로와 별개다.</p>
    <p><strong>왜 처리량만 보면 안 될까?</strong> 논문 표 2에서 양방향 226k는 Jetson Orin NX 16 GB, 25 W,
    TensorRT FP16, 15장 묶음으로 320×180 입력에서 43.86 fps, 480×270에서 19.55 fps를 기록했다.
    양방향으로 가운데 한 장을 복원하려면 미래 일곱 장이 들어와야 한다. 단방향은 이 대기가 없다.</p>
    <div class="note"><label for="sr-rate">입력 속도 </label><select id="sr-rate"><option>24</option><option selected>30</option><option>60</option></select> fps
    <br>미래 7장을 모으는 시간은 <strong><output id="sr-wait" for="sr-rate">233.3 ms</output></strong>다.
    <br>7 ÷ 입력 fps로 계산한 예시다. 추론과 표시 시간은 별도로 더한다.</div>
  </section>
"""

LAB = r"""
  <section id="experiment">
    <h2><span class="n">09</span>딸기 씨의 윤곽은 이전 일곱 장 덕분에 살아날까?</h2>
    <p>사진 한 장에서 서로 다른 위치를 잘라 만든 영상이다. <strong>현재 프레임은 항상 같은 112×112 픽셀</strong>이다.
    먼저 이동을 ‘정지’로 바꾸고, 측정 범위를 ‘전체’와 ‘씨 주변’으로 번갈아 확인해 보자.
    아래 그림은 공개 모델을 PC에서 직접 실행해 저장한 출력이다.</p>
    <style>
      #experiment, #downloads, #on-device, #deployment { scroll-margin-top:4rem }
      .ns-lab {border:1px solid var(--rule-strong);background:var(--panel);padding:1.1rem;display:grid;gap:1rem}
      .ns-grid {display:grid;grid-template-columns:1fr 1fr;gap:.8rem}
      .ns-lab label {min-width:0;font-size:.83rem;font-weight:650}
      .ns-lab select, #sr-rate {border:1px solid var(--rule-strong);border-radius:5px;background:var(--paper);color:var(--ink);font:inherit;padding:.5rem}
      .ns-lab select {margin-top:.25rem;width:100%;min-height:42px;font-size:.96rem}
      .ns-lab :focus-visible, #sr-rate:focus-visible {outline:3px solid var(--accent-line);outline-offset:2px}
      .ns-work {display:grid;grid-template-columns:1.32fr 1fr;gap:1rem;align-items:center}
      .ns-view {overflow:hidden;position:relative;isolation:isolate;aspect-ratio:1;background:#0a1420}
      .ns-view img,.ns-view div {position:absolute;inset:0;width:100%;height:100%}
      .ns-view img {display:block;max-width:none}
      .ns-crop img {transform:scale(2.8)}
      #ns-divider {position:absolute;inset:0 auto 0 50%;background:white;width:2px;box-shadow:0 0 3px #222}
      #ns-divider::before {content:"↔";font:700 22px/36px system-ui;color:white;position:absolute;top:50%;transform:translate(-50%,-50%);width:36px;text-align:center;border:2px solid white;background:#0a1827;border-radius:50%}
      #ns-slide {position:absolute;inset:0;width:100%;height:100%;margin:0;cursor:ew-resize;opacity:0;touch-action:pan-y}
      .ns-view:focus-within {outline:3px solid var(--accent-line);outline-offset:3px}
      .ns-values {display:grid;gap:.7rem;line-height:1.4;font-variant-numeric:tabular-nums}
      .ns-values div {border-top:1px solid var(--rule);padding-top:.65rem;font-size:.86rem}
      .ns-values b {display:block;font-size:clamp(1.1rem,3vw,1.55rem);letter-spacing:-.025em}
      #ns-delta {color:var(--accent)}
      .ns-lab small {font-size:.84rem;line-height:1.6;color:var(--ink-soft)}
      .ns-footer {display:flex;gap:1.5rem;align-items:center;flex-wrap:wrap}
      .ns-footer input {accent-color:var(--accent);width:1.1rem;height:1.1rem;vertical-align:middle}
      .ns-links {display:flex;gap:.8rem 1.2rem;flex-wrap:wrap}
      @media(max-width:670px){
        .ns-work {grid-template-columns:1fr}
        .ns-values {grid-template-columns:repeat(3,1fr);gap:.45rem}
        .ns-values div {font-size:.77rem}
        .ns-values b {font-size:1.02rem}
        .ns-lab {padding:.75rem;gap:.75rem}
        .ns-lab select {font-size:.86rem;padding:.4rem .2rem}
        .ns-grid {gap:.5rem}
      }
    </style>
    <div class="ns-lab">
      <div class="ns-grid">
        <label>원본 이동량 / 프레임<select id="ns-case">
          <option value="still">정지 · 같은 화면</option><option value="shift" selected>1 px씩 이동</option>
          <option value="whole">4 px씩 이동</option><option value="fast">16 px씩 이동</option><option value="cut">장면 전환</option>
        </select></label>
        <label>측정 범위 (px)<select id="ns-region"><option value="1">씨 주변 160×160</option><option value="0">전체 448×448</option></select></label>
        <label>왼쪽 기준<select id="ns-ref"><option value="reset">단방향 초기화</option><option value="bicubic">바이큐빅</option><option value="gt">원본 사진</option></select></label>
        <label>오른쪽 복원<select id="ns-model"><option value="past">단방향 유지</option><option value="both">양방향</option></select></label>
      </div>
      <div class="ns-work">
        <div id="ns-view" class="ns-view ns-crop">
          <img id="ns-right" src="@ROOT@/samples/shift_past.png" alt="단방향 유지 결과">
          <div id="ns-mask" style="clip-path:inset(0 50% 0 0)"><img id="ns-left" src="@ROOT@/samples/shift_reset.png" alt="단방향 초기화 결과"></div>
          <span id="ns-divider"></span>
          <input id="ns-slide" type="range" min="0" max="100" value="50" aria-label="왼쪽 기준 영상의 표시 비율">
        </div>
        <div class="ns-values" aria-live="polite" aria-atomic="true">
          <div>왼쪽 PSNR<b id="ns-base">35.467 dB</b></div>
          <div>오른쪽 PSNR<b id="ns-score">35.553 dB</b></div>
          <div>오른쪽 − 왼쪽<b id="ns-delta">+0.086 dB</b></div>
        </div>
      </div>
      <div class="ns-footer"><label><input type="checkbox" id="ns-error"> 오차 지도 보기</label><small>경계선을 밀거나 방향키로 비교하세요.</small></div>
      <small id="ns-desc"></small>
      <noscript>조건 변경에는 자바스크립트가 필요하다. <a href="@ROOT@/figure-3.png">이동과 정지 비교 도판</a>에서 결과를 확인할 수 있다.</noscript>
    </div>
    <p><strong>화면 전체와 씨 주변의 결론이 갈렸다.</strong> 단방향 모델에서 직전 상태를 유지했을 때
    1 px씩 이동한 경우 전체 PSNR은 0.278 dB, 씨 주변은 0.086 dB 올랐다.
    정지 상태에서는 전체가 0.223 dB 오르는 동안 씨 주변은 0.042 dB 낮아졌다.
    이 차이가 사람 눈에 띄는지, 품종 구별을 돕는지는 따로 시험해야 한다.</p>
    <details><summary>실험 조건과 해석 범위</summary>
      <ul>
        <li><a href="https://commons.wikimedia.org/wiki/File:Closeup_of_a_strawberry.jpg">Scott Bauer의 USDA 공개 사진</a> 한 장에서
        448×448 영역을 가로로 옮겨 자른 뒤 바이큐빅으로 축소했다. 장면 전환은 앞선 일곱 장만 아래로 900 px 떨어진 곳에서 가져왔다.</li>
        <li>PC의 PyTorch CPU FP32로 실행해 8비트 RGB로 반올림했다.
        가운데 한 장 전체 또는 중앙 160×160의 RGB 평균제곱오차로 PSNR을 계산했다. 단위는 dB이며 높을수록 원본 픽셀에 가깝다.</li>
        <li>초기화와 유지는 같은 가중치를 쓴다. 양방향은 다른 모델이며 미래 일곱 장까지 쓴다.
        두 모델의 점수 차이를 미래 정보만의 효과로 읽을 수 없다. 15장은 한 사진에서 나온 시점이라 독립 표본은 한 장이다.</li>
        <li>실제 촬영에서는 밝기 변화, 가림, 빠른 움직임과 압축을 따로 시험한다.
        잔상은 장면 전환 직후, 깜빡임은 정지 구간의 같은 위치에서 확인한다.
        식품 검사라면 원본을 남기고 흠집을 놓치거나 없던 점을 검출하는 비율도 함께 비교한다.</li>
      </ul>
    </details>
  </section>
  <section id="downloads">
    <h2><span class="n">10</span>83편 영상과 재현 자료</h2>
    <div class="ns-links"><a href="@ROOT@/overview.mp4" download>본편 MP4</a><a href="@ROOT@/ko.vtt" download>한국어 자막</a>
      <a href="@ROOT@/script.txt">시간표와 대본</a><a href="@ROOT@/notes.pdf">인쇄용 PDF</a>
      <a href="@ROOT@/experiment.zip" download>코드와 측정값 ZIP</a></div>
    <div class="ns-links"><a href="@ROOT@/figure-1.png">도판 1 · 입력 비교</a><a href="@ROOT@/figure-2.png">도판 2 · 상태 갱신</a>
      <a href="@ROOT@/figure-3.png">도판 3 · 국소 오차</a></div>
  </section>
  <script>
  (() => {
    const rows = @CASES@;
    const el = key => document.getElementById('ns-' + key);
    const rate = document.getElementById('sr-rate');
    function delay() {
      document.getElementById('sr-wait').textContent = (7000 / Number(rate.value)).toFixed(1) + ' ms';
    }
    function slide() {
      const pos = Number(el('slide').value);
      el('divider').style.left = pos + '%';
      el('mask').style.clipPath = 'inset(0 ' + (100-pos) + '% 0 0)';
      el('slide').setAttribute('aria-valuetext', '왼쪽 ' + pos + '%');
    }
    function draw() {
      const key = el('case').value, r = Number(el('region').value);
      const ref = el('ref').value, model = el('model').value;
      const gt = ref === 'gt', err = el('error');
      if (gt) err.checked = false;
      err.disabled = gt;
      const suffix = err.checked ? '-err.png' : '.png';
      el('view').classList.toggle('ns-crop', r===1);
      el('left').src = '@ROOT@/samples/' + (gt ? 'gt' : 'shift_'+ref) + suffix;
      el('right').src = '@ROOT@/samples/' + key + '_' + model + suffix;
      for (const [name,field] of [['left','ref'],['right','model']]) {
        el(name).alt = el(field).selectedOptions[0].text + (err.checked ? ' 오차 지도' : ' 사진');
      }
      const score = rows[key][model][r], base = gt ? null : rows[key][ref][r];
      el('base').textContent = gt ? '원본' : base.toFixed(3) + ' dB';
      el('score').textContent = score.toFixed(3) + ' dB';
      el('delta').textContent = gt ? '—' : (score >= base ? '+' : '') + (score-base).toFixed(3) + ' dB';
      el('delta').style.color = !gt && score < base ? 'var(--warn)' : 'var(--accent)';
      el('desc').textContent = (err.checked ? '밝을수록 오차가 큽니다. RGB 절대 차이의 평균을 0~16으로 고정했습니다. ' : '') +
        (model==='both' ? '양방향은 앞뒤 7장씩을 읽습니다. 단방향과 가중치도 다릅니다.' :
         '단방향 유지는 이전 7장을 처리한 상태를 현재 화면의 특징에 더합니다.') +
        (gt ? ' 오차 지도를 보려면 왼쪽에서 복원 방식을 선택하세요.' : '');
    }
    rate.addEventListener('change',delay);
    el('slide').addEventListener('input',slide);
    for (const key of ['case','region','ref','model','error']) el(key).addEventListener('change',draw);
    delay(); slide(); draw();
  })();
  </script>
"""


def sections():
    values = json.loads(PROBE.read_text("utf8"))["cases"]
    return METHODS + LAB.replace("@ROOT@", ROOT).replace("@CASES@", json.dumps(values))

