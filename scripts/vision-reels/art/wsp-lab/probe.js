// Numeric controls mirror experiment.py. All boundary tests use integer tenths.
(() => {
  const host=document.querySelector('#probe');
  const shadow=host.attachShadow({mode:'open'});
  const reference=__REFERENCE__;
  const cases=['원본','기준 높이기','밝기 계수 제거','센서 오차'];
  shadow.innerHTML=`<style>
    :host{display:block;container-type:inline-size}
    *{box-sizing:border-box}
    .frame{color:#ecf3fd;background:#101721;font:14px/1.7 'Noto Sans KR',system-ui,sans-serif;letter-spacing:-.02em;padding:6px;border-radius:10px;word-break:keep-all}
    .modes{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:22px}
    button{font:inherit;border:1px solid #314358;background:#161f2b;cursor:pointer;color:#cfdaea;padding:7px 15px;border-radius:8px}
    button:hover,button[aria-pressed=true]{color:#62eac9;border-color:#62eac9;background:#10312e}
    .columns{display:grid;grid-template-columns:1fr 1.6fr;align-items:center;gap:6%}
    label{display:block;color:#c8d4e7}
    output{float:right;color:#62eac9;font-variant-numeric:tabular-nums}
    input{display:block;accent-color:#62eac9;width:100%;margin:10px 0 22px;cursor:pointer}
    .matrix{width:100%;border-spacing:5px;text-align:center;table-layout:fixed}
    th{font-size:13px;color:#bdc9da;font-weight:500}
    td{border-radius:5px;background:#163333;color:#6fe3ce;height:41px;font-weight:600}
    .fp{background:#402e1f;color:#ffb56b}.fn{background:#442433;color:#ffa19f}
    .muted{color:#9badc5;font-size:13px}.score{text-align:center;margin-top:12px;font-size:16px}
    .score b{color:#62eac9}
    .result{border-top:1px solid #2c3949;margin-top:22px;padding-top:18px;color:#c7d5e7}
    @container(max-width:780px){.columns{grid-template-columns:1fr;gap:15px}.frame{padding:16px}.modes{gap:6px}button{font-size:13px;padding:6px 10px}}
    @container(max-width:460px){.frame{padding:6px}.matrix{border-spacing:3px}td,th{font-size:11px}td{height:33px}.score{font-size:14px}.modes{display:grid;grid-template-columns:1fr 1fr}}
  </style><div class="frame">
    <div class="modes">${cases.map(c=>'<button>'+c+'</button>').join('')}</div>
    <div class="columns">
      <div>
        <label>밝기 가중치<output></output><input type="range" min="0" max="8"></label>
        <label>불량 판정 기준<output></output><input type="range" min="6" max="16"></label>
        <label>위치 센서 오차<output></output><input type="range" min="-4" max="4"></label>
        <div class="muted">점수 = 측정 편차의 수치(mm) + 밝기 가중치 × 밝기 지수<br>점수가 기준 이상이면 불량으로 판정합니다.</div>
      </div>
      <div>
        <table class="matrix"><caption>실제 중심 편차 (mm) · 조명별 판정</caption>
          <thead><tr><th>조명</th>${reference.base.rows.slice(0,6).map(r=>'<th>'+r.offset.toFixed(1)+'</th>').join('')}</tr></thead>
          <tbody></tbody>
        </table>
        <div class="score" role="status"></div>
      </div>
    </div>
    <div class="result"></div>
  </div>`;
  const inputs=[...shadow.querySelectorAll('input')], outputs=shadow.querySelectorAll('output');
  const buttons=[...shadow.querySelectorAll('button')];
  const examples=Object.values(reference);
  const values=d=>[d.weight,d.threshold,d.drift].map(x=>Math.round(x*10));
  function update(){
    const settings=inputs.map((el,i)=>{
      outputs[i].textContent=(el.value/10).toFixed(1)+(i===2?' mm':'');
      return +el.value;
    });
    const [weight,threshold,drift]=settings;
    buttons.forEach((b,i)=>b.setAttribute('aria-pressed',values(examples[i]).every((v,k)=>v===settings[k])));
    let fp=0,fn=0;
    const rows=reference.base.rows.map(r=>{
      const score=Math.round(r.offset*10)+drift+weight*r.light;
      const reject=score>=threshold;
      const error=reject===r.truth?'ok':reject?'fp':'fn';
      if(error==='fp')fp++;
      if(error==='fn')fn++;
      const label={ok:'○',fp:'거부',fn:'누락'}[error];
      const description='점수 '+(score/10).toFixed(1)+' · '+(reject?'불량':'정상')+' 판정 · '+(error==='ok'?'정답':label);
      return '<td class="'+error+'" title="'+description+'" aria-label="'+description+'">'+label+'</td>';
    });
    shadow.querySelector('tbody').innerHTML=['밝음 +1','보통 0','어둠 −1'].map((light,i)=>'<tr><th>'+light+'</th>'+rows.slice(6*i,6*i+6).join('')+'</tr>').join('');
    shadow.querySelector('.score').innerHTML='<b>'+(18-fp-fn)+' / 18 정답</b>　정상 거부 '+fp+'건 · 불량 누락 '+fn+'건';
    const message=drift?'위치 입력에 오차가 있습니다. 센서가 정확할 때와 같은 설정으로 비교하세요.':
      fn>reference.base.fn?'원본보다 더 많은 불량을 놓쳤습니다. 정상 거부만 보고 채택하면 안 됩니다.':
      fp+fn===0?'18개 조건을 통과했습니다. 센서 오차를 −0.2 mm로 바꿔 보세요.':
      '밝기 가중치를 낮추고 조명에 따라 판정이 달라지는 칸을 찾아보세요.';
    shadow.querySelector('.result').textContent=message+' ○는 올바른 판정입니다. 여섯 형상을 조명 세 가지에서 반복한 합성 계산입니다.';
  }
  inputs.forEach(el=>el.oninput=update);
  buttons.forEach((b,i)=>b.onclick=()=>{
    inputs.forEach((el,j)=>el.value=values(examples[i])[j]);update();
  });
  buttons[0].click();
})();
