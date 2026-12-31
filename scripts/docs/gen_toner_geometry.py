from pathlib import Path
import sys
from daily_explain import publish

BASE = Path(__file__).resolve().parents[1] / "vision-reels/art/toner-geometry"
LAB = """
<div id="trial">
<b>색 점수의 배율</b>
<div class="switch"><button>1배</button><button>2배</button><button>4배</button><button>8배</button></div>
<svg viewBox="0 0 660 436" aria-label="첫 사과의 두 출력과 목표 좌표" role="img" style="max-width:600px;background:#0a1827;margin:auto;border-radius:16px"></svg>
<small>두 점에서 목표까지 점선을 그었습니다. 가로와 세로의 눈금은 같습니다. 두 값이 같을 때는 점이 겹칩니다.</small>
<div class="pair" aria-live="polite">
<div><b>보정 끔</b><strong></strong><p></p></div>
<div><b>보정 켬</b><strong></strong><p></p></div>
</div>
<p class="detail"></p>
</div>
<script>
(()=>{
 const data=__DATA__,lab=document.getElementById('trial'),buttons=lab.querySelectorAll('button');
 function draw(idx){
  const pair=data.cases.slice(idx*2,idx*2+2);
  let svg='<g stroke="#37526b" stroke-width="2">';
  for(let i=0;i<=4;i++){
   let x=124+i*76,y=362-i*76;
   svg+='<path d="M'+x+' 58 V362 M124 '+y+' H428"/>';
  }
  svg+='</g><g font-size="23" font-weight="600" fill="#fff"><text x="50" y="50">모양</text><text x="463" y="370">색</text><text x="103" y="396">0</text><text x="420" y="396">1</text><text x="96" y="65">1</text><circle cx="428" cy="58" r="10" fill="white"/><text x="456" y="65">목표 (1, 1)</text>';
  pair.forEach((c,i)=>{
    const x=124+304*c.prediction[0][0],y=362-304*c.prediction[0][1],clr=i?'#ffcf70':'#57d8ff';
    svg+='<path stroke="'+clr+'" stroke-width="3" stroke-dasharray="7 7" d="M'+x+' '+y+' L428 58"/><circle cx="'+x+'" cy="'+y+'" r="'+(i?8:15)+'" fill="'+clr+'"/><circle cx="509" cy="'+(193+i*61)+'" r="10" fill="'+clr+'"/><text x="538" y="'+(200+i*61)+'">'+(i?'켬':'끔')+'</text>';
    lab.querySelectorAll("strong")[i].textContent=c.response.toFixed(2)+'배';
    lab.querySelectorAll('.pair p')[i].textContent='오차 '+c.loss.toFixed(3);
  });
  lab.querySelector("svg").innerHTML=svg+'</g>';
  lab.querySelector(".detail").textContent=idx?'출력 비율은 1에 가까워졌지만, 이번 한 번의 학습에서는 평균 제곱 오차가 더 큽니다.':'입력 두 방향의 크기가 같습니다. 보정한 쪽과 끈 쪽의 결과가 겹칩니다.';
  buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(idx===i)));
 }
 buttons.forEach((b,i)=>b.onclick=()=>draw(i));draw(2);
})();
</script>"""
CH = [
    (
        "과일은 그대로 두고 숫자만 바꾼다",
        "붉고 둥근 사과, 초록색이고 둥근 사과, 붉고 긴 사과, 초록색이고 긴 사과를 가정한다. 붉으면 색 점수 +1, 초록색이면 −1이다. 둥글면 모양 점수 +1, 길면 −1이다. 색만 네 배로 표시하면 첫 사과의 좌표는 (1, 1)에서 (4, 1)로 바뀐다.",
        "가상 사과 네 개의 좌표에서 가로축 방향만 길어지는 예",
        "색 점수를 제곱해 평균을 구하면 16이고 모양은 1이다. 부호가 반대인 값이 상쇄되지 않는다.",
        "Toner는 층에 들어오는 값들의 2차 모멘트를 추적한다. 각 입력을 열벡터로 두고 자기 전치와 곱한 행렬을 평균한다. 이 네 점은 색과 모양의 곱을 평균하면 0이므로 대각선에 16과 1만 남는다. 일반적인 입력에는 두 방향의 관계도 남을 수 있다.",
    ),
    (
        "학습 방향을 두 차례 조절한다",
        "논문의 MuonT는 입력 통계를 바탕으로 학습 방향을 조절한다. 먼저 큰 방향의 비중을 줄이고, 행렬의 방향을 정리하는 직교화를 근사한다. 그 뒤 더 약한 지수로 한 번 더 조절한다.",
        "보정 전후의 크기 비와 지수",
        "이 실험은 안쪽 지수 0.5, 바깥 지수 0.125를 사용한다. 첫 보정 직후 1.004는 중간 계산이다.",
        "네 사과를 한 묶음으로 두고 가중치가 모두 0인 2×2 행렬을 한 번 학습했다. 목표는 배율을 바꾸기 전의 점수다. 두 지수를 모두 0으로 둔 경우와 비교했다. 학습률은 0.1, 가중치 감쇠는 0이다. 제곱 오차 여덟 개의 평균을 손실로 썼다.",
    ),
    (
        "비율이 비슷하면 오차도 작을까?",
        "배율을 바꾸면 첫 사과의 출력 두 개가 어디에 놓이는지 확인할 수 있다. 아래의 배수는 색 출력을 모양 출력으로 나눈 값이고, 오차는 네 사과 전체의 평균 제곱 오차다.",
        "색을 네 배로 바꿨을 때 첫 사과의 두 출력과 네 사과 전체 오차",
        "수치는 반올림했다. 출력 비율은 반올림 전의 값으로 계산했다.",
        "색 점수 4배에서 첫 사과의 목표는 (1, 1)이다. 보정을 켜면 비율은 4.02배에서 2.79배로 줄지만 두 출력 모두 1에서 더 멀어진다. 한 번의 학습에서 오차가 커진 결과만으로 긴 훈련의 성능을 판단할 수 없다. 여덟 조건을 저자 공개 코드의 CPU 기준 구현과 대조했을 때 가중치 원소별 최대 차이는 0.000001 미만이었다.",
    ),
    (
        "토큰 수와 학습 시간을 따로 보자",
        "논문에서 Marin 1.2B, 배치 400만 토큰 조건의 MuonT는 목표 검증 손실까지 필요한 토큰을 13% 줄이는 것으로 추정됐다. 반면 똑같이 241억 6천만 토큰을 학습한 시간은 Muon 15시간 53분, MuonT 16시간 10분이었다.",
        "",
        "",
        "H200 여덟 장을 사용했고 두 방법을 각각 한 번 측정했다. 실행 날짜와 코드 버전도 달랐다. 추정한 토큰 절감률을 그대로 시간 절감률로 읽을 수 없는 이유다. <a href='spar-agreement.html'>81편 답변 위험도 실험</a>",
    ),
]
if __name__ == "__main__":
    publish(
        Path(sys.argv[1]).resolve(),
        BASE,
        "같은 사과를 다른 숫자로 표현하면 첫 학습 결과도 달라진다. 색과 모양의 출력 비율을 맞췄을 때 실제 목표에 가까워지는지 따져 본다.",
        [
            ("입력", "가상 사과 4개"),
            ("가중치", "2×2 행렬"),
            ("변수", "색 배율"),
            ("실험", "한 번 업데이트"),
        ],
        CH,
        LAB,
        [
            '<a href="https://github.com/mohamad-amin/Toner/blob/90a2a6775c89aee0ccd71b8cc446788fab6853ac/src/toner/reference.py">저자 공식 MuonT 기준 구현 · 고정 버전</a>'
        ],
    )
