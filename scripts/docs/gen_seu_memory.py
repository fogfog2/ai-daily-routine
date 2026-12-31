from pathlib import Path
import sys
from daily_explain import publish

BASE = Path(__file__).resolve().parents[1] / "vision-reels/art/seu-memory"
LAB = """
<div id="trial">
<div class="pair">
<div><div class="parcel"><img src="__MEDIA__/tray.png" alt="왼쪽에 표시한 상자"><i></i></div>왼쪽 입력</div>
<div><div class="parcel"><img src="__MEDIA__/tray.png" alt="오른쪽에 표시한 상자"><i style="left:81.25%"></i></div>오른쪽 입력</div>
</div>
<style>
#trial .parcel{position:relative;margin:0 auto 6px;max-width:280px}
#trial .parcel img{width:100%;display:block;margin:0}
#trial .parcel i{position:absolute;left:18.75%;top:6.25%;transform:translate(-50%,-50%);aspect-ratio:1;background:#6fff5c}
#trial .strip{display:grid;grid-template-columns:repeat(11,1fr);gap:3px;margin:6px 0 14px}
#trial .strip span{background:var(--paper);border:1px solid var(--rule);border-radius:5px;padding:5px 0;font-size:14px;text-align:center}
#trial .strip .ok{background:#126052;color:#fff}
#trial .strip .pick{outline:3px solid #ec8c28;outline-offset:-2px}
</style>
<div class="switch"><button data-case="0">큰 스티커 · 80px</button><button data-case="1">작은 스티커 · 24px</button></div>
<label for="eventPos">스티커가 붙은 상자 <b id="sequence"></b></label>
<input id="eventPos" type="range" min="1" max="22" value="8" step="1">
<b>원래 64칸</b><div class="strip"></div><b>요약 16칸</b><div class="strip"></div>
<small>초록색은 좌우를 구별한 순서입니다. 주황색 테두리는 지금 고른 상자입니다.</small>
<div aria-live="polite"><strong></strong><p class="detail"></p></div>
</div>
<script>
(()=>{
 const data=__DATA__,lab=document.querySelector('#trial'),input=lab.querySelector('input');
 let mode=0;
 function draw(){
 const n=+input.value,row=data.cases[mode*22+n-1];
 lab.querySelectorAll('i').forEach(x=>x.style.width=row.px/768*100+'%');
 lab.querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===mode)));
 lab.querySelector('#sequence').textContent=n+'번째';
 lab.querySelectorAll('.strip').forEach((el,j)=>{
    el.innerHTML=data.cases.slice(mode*22,mode*22+22).map((r,i)=>'<span class="'+(r[j?'pooled':'full']?'ok ':'')+(n===i+1?'pick':'')+'">'+(i+1)+'</span>').join('');
 });
 lab.querySelector('strong').textContent='원래 '+(row.full?'가능':'불가')+' · 요약 '+(row.pooled?'가능':'불가');
 lab.querySelector('.detail').textContent=n>=21?'최근 두 장은 두 방식 모두 원래 64칸을 남깁니다.':mode?'스티커 칸은 17위입니다. 15칸에서 빠지고 전체 평균은 좌우가 같습니다.':'스티커가 1위입니다. 요약한 칸의 번호로 좌우를 구별합니다. 색만 남기면 두 입력의 요약값은 같습니다.';
 }
 input.addEventListener('input',draw);lab.querySelectorAll('button').forEach((b,i)=>b.onclick=()=>{mode=i;draw()});draw();
})();
</script>"""
CH = [
    (
        "상자가 다 지나간 뒤에 묻는다면",
        "카메라 앞을 딸기 상자 22개가 지나간다. 초록 스티커는 여덟 번째에만 있다. 영상을 다시 볼 수 없다면, 어느 쪽에 붙었는지 답하려면 어떤 기록을 남겨야 할까?",
        "최근 두 장과 과거 장면의 토큰 배분",
        "이 실험에서는 오래된 장면부터 지운다. 7장만 저장하면 16번째부터 남는다.",
        "SEU-Mem은 최근 장면과 과거 사건을 나누어 관리한다. 연구진은 저장 공간과 질문에 답할 때 읽는 토큰 수를 따로 제한했다. 논문 표 3에서 읽는 양을 448개로 맞춘 조건을 따라가 보자. 최근 두 장에 128개를 쓰면 남은 320개로는 64개씩 5장 또는 16개씩 20장을 보관할 수 있다.",
    ),
    (
        "어떤 15칸을 고를까?",
        "논문에서는 학습된 시각 특징이 이전 장면을 대표하는 벡터에서 얼마나 떨어져 있는지 계산한다. 차이가 큰 열다섯 개를 고르고 현재 장면 전체의 평균을 하나 더 붙인다. 비슷한 장면을 걸러 내고 어떤 과거 사건을 교체할지도 정한다.",
        "스티커 크기에 따른 순위와 15칸의 색",
        "오른쪽 숫자는 왼쪽 위에서 시작해 가로 방향으로 센 칸 번호다. 마지막은 상자 전체 평균이다.",
        "직접 만든 예제에서는 768×768 그림을 8×8로 나눠 각 칸의 RGB 평균을 구했다. 이전 상자 전체의 RGB 평균과 유클리드 거리가 큰 순서대로 15칸을 뽑는다. 한 변이 80픽셀인 스티커는 1위, 24픽셀은 17위다. 선택한 칸 번호도 함께 기록한다.",
    ),
    (
        "작은 스티커는 언제 남을까?",
        "표시가 붙은 상자를 8번째에서 18번째로 옮긴 다음 스티커 크기를 바꿔 보자. 같은 시점의 기록이 남았더라도 확인할 수 있는 내용은 달라진다.",
        "크기와 순서에 따른 좌우 구별 여부",
        "같은 상자 장면에 대해 스티커가 등장할 순서 22곳을 바꾸었다. 서로 독립적인 22개 영상의 정확도로 해석할 수 없다.",
        "좌우 한 쌍에서 특징 값과 원래 칸 번호 중 하나라도 달라야 구분할 수 있다. 큰 스티커는 요약 후 22개 시점 모두 구분된다. 작은 스티커는 최근 두 장에만 남는다. 왼쪽과 오른쪽의 바탕색이 같아 스티커를 옮겨도 화면 전체 평균은 같다.",
    ),
    (
        "논문에서 푼 질문은 다르다",
        "Luo와 Li가 보고한 EgoSchema 영상 500편의 5지선다 결과에서 SEU-Unnorm Prior는 같은 448토큰으로 7개 시점을 읽을 때 43.8%, 22개 시점을 읽을 때 46.8%를 맞혔다. 차이는 3.0%포인트다.",
        "",
        "",
        "딸기 예제는 선택과 저장을 설명하는 축소 실험이다. 학습된 모델과 논문의 사건 교체 알고리즘을 실행하지 않았다. 448은 읽은 특징의 수다. 위치 번호를 포함한 실제 저장 바이트가 같다는 뜻은 아니다. <a href='snapback-depth.html'>79편 오렌지의 깊이 경계도 살펴보기</a>",
    ),
]
if __name__ == "__main__":
    publish(
        Path(sys.argv[1]).resolve(),
        BASE,
        "오래 기억하려고 한 장에서 남기는 정보를 줄였다. 그러자 큰 스티커와 작은 스티커에서 정반대의 결과가 나왔다.",
        [
            ("입력", "딸기 상자 22개"),
            ("읽기", "448토큰"),
            ("질문", "왼쪽과 오른쪽"),
            ("변수", "크기와 순서"),
        ],
        CH,
        LAB,
    )
