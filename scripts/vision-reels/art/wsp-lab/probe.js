// The same recorded measurements drive the hub, lesson and video.
(() => {
  const host = document.querySelector('#probe');
  if (!host || host.shadowRoot) return;
  const rows = __IMAGES__;
  const methods = __REFERENCE__;
  const names = {base:'원래 검사기',bias:'항상 1 빼기',patch:'가중치 편집',post:'출력에서 빼기'};
  const url = new URL('media/vision/wsp-lab/', document.currentScript.src);
  const root = host.attachShadow({mode:'open'});
  const group = (id,label,options) => `<div class="group" role="group" aria-label="${label}"><b>${label}</b>
    ${Object.entries(options).map(([value,text])=>`<button data-key="${id}" data-value="${value}">${text}</button>`).join('')}</div>`;
  root.innerHTML = `<style>
    :host{display:block;min-width:0;text-align:left;color:#eef8ff;background:#091724;border-radius:20px;overflow:hidden}
    *{box-sizing:border-box}section{padding:clamp(14px,3.5vw,30px);font:15px/1.55 system-ui,sans-serif;letter-spacing:-.02em;container-type:inline-size}
    .group{display:flex;gap:6px;align-items:center;margin:0 0 9px}.group b{width:54px;font-size:14px;color:#bdd0e3}
    button{border:1px solid #3e556c;background:#14273a;color:inherit;font:inherit;font-weight:650;border-radius:9px;min-height:41px;flex:1;padding:6px 2px;cursor:pointer;white-space:nowrap}
    button[aria-pressed=true]{color:#04271f;background:#62ebce;border-color:#62ebce}button:focus-visible{outline:3px solid #ffda73;outline-offset:2px}
    .tray{aspect-ratio:7/6;max-width:420px;margin:auto;background-size:400% 600%;background-repeat:no-repeat;border-radius:14px}
    .body{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:22px;align-items:center}
    .stats{color:#ffdb83;text-align:center;margin:11px 0 0;font-weight:700}
    .card{margin-top:8px;border:1px solid #31475c;padding:10px 14px;border-radius:11px}
    .card>div{display:flex;justify-content:space-between;align-items:baseline}.card small{font-size:14px;color:#bad0df}.card b{font-size:18px}
    .ok{color:#65f1cf}.bad{color:#ff977e}.foot{margin:18px 0 0;padding-top:13px;border-top:1px solid #324658;color:#d3e1f0}
    @container(max-width:615px){.body{grid-template-columns:1fr;gap:5px}.tray{max-width:300px}.card{padding:8px 13px}button{font-size:14px}.group b{width:47px}}
  </style>
  <section>
    <div class="body"><div>
    ${group('truth','수량',{4:'4알',5:'5알',6:'6알'})}
    ${group('color','가격표',{red:'빨강',blue:'파랑',none:'없음'})}
    ${group('layout','배치',{0:'A',1:'B'})}
    ${group('overlap','간격',{0:'떨어짐',1:'두 알 겹침 · 6알'})}
    ${group('mask','보기',{0:'합성 팩',1:'빨간 영역'})}
    </div><div><div class="tray" role="img"></div><div class="stats"></div></div></div>
    <div aria-live="polite"><div class="answers"></div><div class="foot"></div></div>
  </section>`;
  const q=s=>root.querySelector(s);
  const state={truth:5,color:'red',layout:0,overlap:0,mask:0};
  function update(){
    for(const b of root.querySelectorAll('button')){
      b.setAttribute('aria-pressed',String(state[b.dataset.key])===b.dataset.value);
    }
    const i=rows.findIndex(r=>r.truth===state.truth && r.layout===state.layout && r.color===state.color && r.overlap===Boolean(state.overlap));
    const row=rows[i], [r,p]=row.x, tray=q('.tray');
    tray.dataset.sample=row.id;
    tray.style.backgroundImage='url("'+new URL(state.mask?'masks.png':'packs.webp',url)+'?v=20270101-tomato")';
    tray.style.backgroundPosition=(i%4*100/3)+'% '+(Math.floor(i/4)*20)+'%';
    const description=state.mask?'빨간 영역':'합성 팩';
    tray.setAttribute('aria-label',description+' · 실제 '+row.truth+'알 · '+(row.overlap?'두 알 겹침':'서로 떨어짐'));
    q('.stats').textContent='전체 '+r+'개  ·  위쪽 '+p+'개  ·  실제 '+row.truth+'알';
    const eq={base:r+' × 1 + '+p+' × 0',bias:r+' − 1',patch:r+' × 1 + '+p+' × (−1)',post:r+' − '+p};
    q('.answers').innerHTML=Object.entries(methods).map(([key,v])=>{
      const item=v.rows[i];
      if(item.id!==row.id)throw new Error('측정 순서 불일치');
      return `<div class="card" data-method="${key}"><div><strong>${names[key]}</strong><b class="${item.correct?'ok':'bad'}">${item.answer}알 · ${item.correct?'정답':'오답'}</b></div><small>${eq[key]} = ${item.answer}</small></div>`;
    }).join('');
    q('.foot').textContent=row.overlap?(p?'원래 검사기는 겹친 두 알을 하나로 세고 가격표를 한 번 더 세서 우연히 맞혔습니다.':'붙어 있는 두 알은 빨간 영역 하나입니다. 위쪽에서 빼 줄 가격표도 없습니다.'):p?'가격표만 파랑으로 바꿔 보세요. 실제 개수는 같아도 위쪽에서 세는 수가 달라집니다.':'위쪽에서 센 수가 0이므로 편집한 검사기는 전체 개수를 유지합니다. 항상 하나를 빼면 한 알이 모자랍니다.';
  }
  root.addEventListener('click',e=>{
    const b=e.target.closest('button');
    if(!b)return;
    const {key,value}=b.dataset;
    state[key]=key==='color'?value:Number(value);
    if(key==='overlap'&&state.overlap)state.truth=6;
    if(state.truth<6)state.overlap=0;
    update();
  });
  update();
})();
