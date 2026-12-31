from pathlib import Path
import sys
from daily_explain import publish

BASE = Path(__file__).resolve().parents[1] / "vision-reels/art/spar-agreement"

LAB = """
<div id="trial">
<b>가상 답변 조합 선택</b><div class="switch"></div>
<div id="spInputs"></div>
<style>
#spInputs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;font-size:14px}
#spInputs select{display:block;margin-top:4px;width:100%;background:var(--paper);color:var(--ink);font:inherit;border-radius:8px;padding:8px 0;border:1px solid var(--rule-strong)}
#trial svg{max-width:530px;margin:14px auto;background:#0a1724;border-radius:15px}
#trial svg text{font:600 30px system-ui;fill:white;text-anchor:middle}
#trial svg .lbl{font-size:21px;fill:#9cd8fc}
@media(max-width:390px){#spInputs{grid-template-columns:1fr 1fr}}
</style>
<svg viewBox="0 0 600 475" role="img" aria-label="같은 답을 한 모델끼리 실선으로 연결"></svg>
<small>가운데가 기준 답입니다. 같은 답이면 실선, 다른 답이면 점선을 그었습니다. 정답은 배입니다.</small>
<div aria-live="polite"><strong></strong><p class="detail"></p><p class="note"></p></div>
</div>
<script>
(()=>{
 const data=__DATA__,lab=document.getElementById("trial"),box=lab.querySelector("#spInputs");
 const points=[[300,243],[300,83],[102,373],[498,373]];
 let tags=["기준","동료 1","동료 2","동료 3"];
 box.innerHTML=tags.map(s=>'<label>'+s+'<select>'+data.labels.map(x=>'<option>'+x+'</option>').join('')+'</select></label>').join('');
 const sels=[...box.querySelectorAll('select')];
 lab.querySelector('.switch').innerHTML=data.cases.map((r,i)=>'<button data-case="'+i+'">'+r.name+'</button>').join('');
 const buttons=[...lab.querySelectorAll('button')];
 function render(){
 let a=sels.map(s=>s.value),svg='',nf=0,np=0;
 for(let j=0;j<4;j++)for(let k=0;k<j;k++){
   const [x,y]=points[j],[u,v]=points[k],ok=a[j]===a[k];
   if(ok){if(k===0)nf++;else np++}
   svg+='<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" '+(ok?'stroke="#55e8bb" stroke-width="8"':'stroke="#647a95" stroke-width="3" stroke-dasharray="8 8"')+'/>';
 }
 points.forEach(([x,y],j)=>svg+='<g transform="translate('+x+' '+y+')"><circle r="67" fill="#152738" stroke="'+(j?'#6ccffd':'#ffda73')+'" stroke-width="4"/><text class="lbl" y="-14">'+tags[j]+'</text><text y="25">'+a[j]+'</text></g>');
 lab.querySelector('svg').innerHTML=svg;
 buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(data.cases[i].answers.join()==a.join())));
 lab.querySelector('strong').textContent='고립도 '+((np-nf)/3).toFixed(2)+' · '+(a[0]==='배'?'정답':'오답');
 lab.querySelector('.detail').textContent='동료 간 일치 '+np+'/3 − 기준과 일치 '+nf+'/3';
 lab.querySelector('.note').textContent=nf===3?'모두 같은 답을 해도 실제 정답과 대조해야 합니다.':nf===0&&np===3?'기준만 다른 답입니다. 기준 모델 혼자 맞았을 수도 있습니다.':'같은 고립도라도 동료끼리 얼마나 동의하는지 살펴보세요.';
 }
 sels.forEach(s=>s.onchange=render);buttons.forEach((b,i)=>b.onclick=()=>{sels.forEach((s,j)=>s.value=data.cases[i].answers[j]);render()});buttons[0].click();
})();
</script>"""
CH = [
    (
        "세 표가 반대라는 말에 빠진 정보",
        "배 그림 한 장을 본 기준 모델이 사과라고 답했다고 하자. 다른 모델 세 개가 모두 이 답에 반대한다. 셋이 모두 배라고 한 경우와 배·감·자두로 흩어진 경우를 구별할 수 있을까?",
        "기준이 사과라고 한 두 상황에서 동료 사이의 일치 관계",
        "직접 구성한 가상 응답이다. 가운데가 기준이고 바깥이 동료다. 초록색 선은 같은 답을 연결한다.",
        "SPAR는 기준 모델이 내놓은 답을 유지한다. 목표는 질문을 얼마나 자동 처리하고 어떤 답을 검토 대상으로 돌릴지 정할 수 있도록, 틀릴 위험이 큰 답을 앞에 놓는 것이다.",
    ),
    (
        "여섯 쌍으로 계산하는 고립도",
        "기준과 동료 사이 세 쌍, 동료끼리 세 쌍을 센다. 논문에서는 답의 단어가 얼마나 겹치는지를 토큰 F1으로 계산한다. 여기서는 한 단어씩만 쓰므로 같으면 1, 다르면 0이다.",
        "기준과의 일치율, 동료 간 일치율과 차이",
        "기준과의 일치율이 0으로 같아도 동료 간 일치율은 1 또는 0이다.",
        "<b>고립도 = 동료 간 일치율 − 기준과의 일치율</b>이다. 값이 1이면 동료들은 서로 완전히 동의하면서 기준에 반대한다. 이 값은 오답 확률과 다르다.",
    ),
    (
        "기준만 맞도록 바꿔 보자",
        "먼저 ‘동료가 모두 배’를 고른 다음 ‘기준만 정답’으로 바꿔 보자. 고립도가 같아도 정답과 오답이 뒤바뀐다. 네 답을 각각 바꾸면 가능한 256가지 조합을 직접 살펴볼 수 있다.",
        "여섯 가상 사례의 답과 고립도 비교",
        "실제 모델을 호출하지 않고 가능한 과일 이름 네 개로 답변 관계식을 계산했다.",
        "논문의 전체 방법은 답이 생성될 때의 토큰 확률과 답변 관계 등 총 50개 특징을 쓴다. 연속형 특징은 참조 집단의 상대 순위로 변환하고 학습한 로지스틱 회귀로 오답 위험을 추정한다. 이 웹 실험에서는 고립도를 계산하는 단계까지만 다룬다.",
    ),
    (
        "검토 순서를 어떻게 평가했을까?",
        "위험이 낮은 답부터 자동으로 받아들인다. 받아들이는 비율을 늘릴 때 채택한 답의 오답률이 얼마나 높아지는지 곡선으로 그린다. 이 곡선 아래 넓이인 AURC는 작을수록 좋다.",
        "",
        "",
        "논문 표 3에서 모델 계열과 데이터셋이 함께 바뀐 네 조건의 평균 AURC는 합의 엔트로피 0.2234, SPAR 0.2076이었다. 이 수치는 과일 예제의 정답률이 아니다. 비교 모델이 셋이면 기준까지 네 번 답을 생성해야 하며, 서로 비슷한 오류도 낼 수 있다. <a href='seu-memory.html'>80편 영상 기억 실험</a>",
    ),
]
if __name__ == "__main__":
    publish(
        Path(sys.argv[1]).resolve(),
        BASE,
        "기준 모델만 다른 답을 했다. 혼자 틀린 것인지, 혼자 맞힌 것인지 배 그림 한 장과 여섯 쌍의 답으로 살펴본다.",
        [
            ("기준", "모델 1개"),
            ("비교", "동료 3개"),
            ("관계", "답변 6쌍"),
            ("실험", "256개 조합"),
        ],
        CH,
        LAB,
        ['<a href="https://github.com/Leo-Yuyang/SPAR">연구팀 저장소와 공개 일정</a>'],
    )
