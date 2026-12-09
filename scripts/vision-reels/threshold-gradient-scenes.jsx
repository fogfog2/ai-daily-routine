import React from 'react';
import { Text, Arrow, mint, amber, ink, dim, line, clamp } from './research-drawing';

const same = [0.61, 0.77, 0.84, 0.93];
const different = [0.42, 0.68, 0.74, 0.88];
const x = (score) => 130 + (score - 0.4) * 860;

function Ranking({ showCutoff }) {
  return <g>
    <Text x={30} y={112} size={26}>두 검색에서 각각 1위를 반환했습니다.</Text>
    {[[190, '검색 A', '0.77', '같은 상품', mint], [280, '검색 B', '0.74', '다른 상품', amber]].map(([y, query, score, label, color]) =>
      <g key={query}>
        <Text x={32} y={y} size={23}>{query} · 1위</Text>
        <Text x={230} y={y} size={24}>점수 {score}</Text>
        <Text x={451} y={y} size={23} color={color}>{label}</Text>
        <path d={`M32 ${y+24}H625`} stroke={line}/>
      </g>)}
    <Text x={32} y={390} size={23} color={mint}>{showCutoff ? '0.70을 기준으로 삼으면 두 쌍 모두 수락합니다.' : '순위만으로 두 상품이 같은지 결정할 수 있을까요?'}</Text>
  </g>;
}

function Threshold({ cutoff, summary = false }) {
  const missed = same.filter((score) => score < cutoff).length;
  const accepted = different.filter((score) => score >= cutoff).length;
  return <g>
    <Text x={28} y={106} size={25}>같은 상품으로 수락하는 기준　{cutoff.toFixed(2)}</Text>
    <rect x={x(cutoff)} y={136} width={x(0.96)-x(cutoff)} height={153} fill="#254a47" />
    {[[same, '같은 쌍', mint], [different, '다른 쌍', amber]].map(([scores, label, color], row) => {
      const y = 170 + row * 87;
      return <g key={label}><Text x={24} y={y+7} size={20}>{label}</Text>
        <path d={`M115 ${y}H618`} stroke={line} strokeWidth={2} />
        {scores.map((score) => <g key={score}>
          <circle cx={x(score)} cy={y} r={7} fill={score >= cutoff ? color : '#20363e'} stroke={color} strokeWidth={3} />
          <Text x={x(score)} y={y+27} size={16} anchor="middle">{score.toFixed(2)}</Text>
        </g>)}</g>;
    })}
    <path d={`M${x(cutoff)} 136V289`} stroke={ink} strokeDasharray="5 4" strokeWidth={2}/>
    <Text x={28} y={335} size={22} color={amber}>다른 상품의 오수락　{accepted} / 4</Text>
    <Text x={28} y={380} size={22} color={mint}>같은 상품의 누락　{missed} / 4</Text>
    <Text x={28} y={450} size={22} color={dim}>{summary ? '0.70과 0.80 모두 오류 3건 · 오류의 종류가 달라짐' : '채운 점은 수락, 빈 점은 거절 · 점수 ≥ 기준'}</Text>
  </g>;
}

function Gradient({ skip, two = false, progress = 1, verify = false }) {
  return <g>
    <Text x={30} y={106} size={24}>출력에서 입력으로 · 상류 기울기 1</Text>
    <Text x={30} y={167} size={21} color={dim}>입력 쪽</Text><Text x={555} y={167} size={21} color={dim}>출력 쪽</Text>
    <path d="M554 255H493V208H160V255H106" fill="none" stroke={amber} strokeWidth={4}/>
    <Text x={318} y={195} anchor="middle" color={amber}>변환 경로　F′(x) = 0.2</Text>
    <circle cx={470 - 290 * progress} cy={208} r={7} fill={amber}/>
    {skip && <g>
      <path d="M493 255V308H160V255" fill="none" stroke={mint} strokeWidth={4}/>
      <Text x={318} y={346} anchor="middle" color={mint}>항등 경로　dx/dx = 1</Text>
      <circle cx={470 - 290 * progress} cy={308} r={7} fill={mint}/>
      <circle cx={160} cy={255} r={15} fill="#20363e" stroke={ink}/><Text x={160} y={262} anchor="middle" size={24}>+</Text>
    </g>}
    <Arrow x={138} y={255} dx={-43} dy={0} c={ink}/>
    <Text x={28} y={400} size={26} color={ink}>{skip ? '블록 하나　1 + 0.2 = 1.2' : '블록 하나　0.2'}</Text>
    <Text x={28} y={452} size={23} color={dim}>{two ? (skip ? '두 블록　1.2 × 1.2 = 1.44' : '두 블록　0.2 × 0.2 = 0.04') : verify ? '입력 변화 0.01 → 출력 변화 0.012 · 비율 1.2' : '입력 1 근처에서 ReLU가 열린 스칼라 예시'}</Text>
  </g>;
}

function GradientSummary({ limit = false }) {
  return <g>
    <Text x={28} y={108} size={26}>같은 블록을 두 번 연결한 경우</Text>
    {[[150, '경로', '1개', '2개'], [215, '변환만', '0.2', '0.04'], [280, '항등 + 변환', '1.2', '1.44']].map(([y,a,b,c],i)=>
      <g key={a}><path d={`M28 ${y+18}H622`} stroke={line}/>
        {[a,b,c].map((v,k)=><Text key={k} x={[32,345,515][k]} y={y} size={i ? 25 : 21} color={i ? ink : dim}>{v}</Text>)}</g>)}
    <Text x={30} y={375} size={23} color={mint}>{limit ? '출력 ReLU가 닫히면 입력 기울기는 0' : '블록 안에서는 두 경로의 기여를 더합니다.'}</Text>
    <Text x={30} y={430} size={22} color={dim}>{limit ? '잔차의 미분이 음수면 두 경로가 상쇄될 수 있습니다.' : '블록 사이에서는 각 블록의 미분을 곱합니다.'}</Text>
  </g>;
}

export const thresholdGradientScenes = {
  reel43Scene1: ({idx}) => <Ranking showCutoff={idx > 0}/>,
  reel43Scene2: () => <Threshold cutoff={0.70}/>,
  reel43Scene3: ({total}) => <Threshold cutoff={Math.round(70+10*clamp(total*9))/100}/>,
  reel43Scene4: () => <Threshold cutoff={0.80} summary/>,
  reel52Scene1: ({total}) => <Gradient skip={false} progress={clamp(total*2)}/>,
  reel52Scene2: ({total,idx}) => <Gradient skip={total > 0.24} progress={clamp((total-0.24)*2)} verify={idx > 0}/>,
  reel52Scene3: ({total}) => total < 0.5 ? <Gradient skip={total > 0.23} two/> : <GradientSummary/>,
  reel52Scene4: ({total}) => <GradientSummary limit={total > 0.35}/>,
};
export const thresholdGradientComparisons = {
  'match-threshold': (second) => <Threshold cutoff={second ? 0.80 : 0.70}/>,
  'resnet-backward-path': (second) => <Gradient skip={second} two/>,
};
