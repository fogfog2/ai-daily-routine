import React from 'react';
import { Text, Arrow, mint, amber, dim, ink, clamp } from './research-drawing';
import photo from './art/gradcam/input.png';
import input from './art/residual/skip.png';
import on from './art/residual/on.png';
import off from './art/residual/off.png';
import cell from './art/residual/cell.json';

const w = 284, h = 142;
function MapPanel({ x, image, title, y = 168, mark = true }) {
  const cx = x + (cell.col + .5) * w / 112, cy = y + (cell.row + .5) * h / 56;
  return <g>
    <Text x={x} y={y-16} size={21} color={mint}>{title}</Text>
    <image href={image} x={x} y={y} width={w} height={h} style={{ imageRendering: 'pixelated' }} />
    {mark && <g fill="none"><circle cx={cx} cy={cy} r={10} stroke="#172329" strokeWidth={5}/>
      <circle cx={cx} cy={cy} r={10} stroke="white" strokeWidth={2.5}/></g>}
  </g>;
}
function Route({ total }) {
  const t = total * 3 % 1;
  return <g>
    <Text x={32} y={99} size={23}>같은 특징을 두 경로로 전달</Text>
    <image href={photo} x={34} y={128} width={218} height={109}/>
    <Text x={32} y={266} size={19} color={dim}>입력 사진 · 448 × 224</Text>
    <Text x={300} y={178} size={22} color={mint}>지름길 · 입력 그대로</Text>
    <Text x={300} y={350} size={22} color={amber}>합성곱 경로 · 잔차</Text>
    <path d="M102 320H242V214H548V279" fill="none" stroke={mint} strokeWidth="4"/>
    <path d="M242 320V380H548V279" fill="none" stroke={amber} strokeWidth="4"/>
    <circle cx={268+254*t} cy={214} r={8} fill={mint}/>
    <circle cx={268+254*t} cy={380} r={8} fill={amber}/>
    <Text x={36} y={326} size={22}>특징 x</Text>
    <circle cx={548} cy={279} r={23} fill="#223740" stroke={ink}/>
    <Text x={548} y={288} size={27} anchor="middle">+</Text>
    <Arrow x={575} y={279} dx={43} dy={0}/>
    <Text x={32} y={454} size={21} color={dim}>두 경로를 더한 뒤 ReLU를 적용합니다.</Text>
  </g>;
}
function Cell({ idx, phase }) {
  const disabled = idx === 2 && phase > .45;
  const amount = disabled ? 0 : cell.skip;
  const correction = cell.residual;
  const raw = amount + correction;
  const entries = [['입력 항', amount, mint],['잔차 항', correction, amber],['합산 후 ReLU', Math.max(raw,0), ink]];
  return <g>
    <Text x={33} y={104} size={24}>{disabled ? '지름길 끄기' : '지름길 켜기'} · 54행 77열</Text>
    {entries.map(([label,value,color],i) => {
      const y = 144 + i*82;
      return <g key={label} opacity={i > idx ? 0 : 1}>
        <Text x={34} y={y+32} size={23} color={color}>{label}</Text>
        <rect x={183} y={y+2} width={320} height={38} rx={4} fill="#12262e"/>
        <rect x={245 + Math.min(0,value)*70} y={y+9} width={Math.abs(value)*70} height={24} fill={color}/>
        <path d={`M245 ${y}v43`} stroke="#dfebea" strokeWidth={1.5}/>
        <Text x={623} y={y+32} anchor="end" size={27}>{value.toFixed(2)}</Text>
      </g>;
    })}
    <Text x={34} y={437} size={23} color={mint}>{disabled ? 'ReLU(−0.50) = 0' : idx === 0 ? '지름길의 입력값부터 읽습니다.' : '3.53 + (−0.50) ≈ 3.03'}</Text>
  </g>;
}
function Maps({ disabled, reveal = 1 }) {
  return <g>
    <Text x={32} y={100} size={24}>첫 번째 채널 · 지름길 {disabled ? '끄기' : '켜기'}</Text>
    <MapPanel x={32} image={input} title="블록 입력"/>
    <MapPanel x={344} image={on} title="블록 출력"/>
    {disabled && <g opacity={reveal}><MapPanel x={344} image={off} title=""/></g>}
    <defs><linearGradient id="res-scale"><stop stopColor="#12212a"/><stop offset="1" stopColor="#ede783"/></linearGradient></defs>
    <rect x={32} y={351} width={596} height={10} fill="url(#res-scale)"/>
    <Text x={32} y={393} size={19} color={dim}>0</Text>
    <Text x={628} y={393} size={19} color={dim} anchor="end">공통 최댓값 {cell.limit.toFixed(2)}</Text>
    <Text x={32} y={449} size={23} color={mint}>표시한 칸의 출력　{(disabled ? cell.off : cell.on).toFixed(2)}</Text>
  </g>;
}
function Response({ idx, phase }) {
  const f = idx === 0 ? 0 : idx === 1 ? 2.7*Math.sin(phase*2*Math.PI) : 0;
  const x = 340+90*f, y = 360-45*Math.max(0,1+f);
  return <g>
    <Text x={34} y={104} size={23}>설명용 입력 x = 1 · 보정값을 바꿔 보기</Text>
    <path d="M70 360H610 M340 360V160" fill="none" stroke={dim} strokeWidth={2}/>
    <path d="M70 360H250L610 180" fill="none" stroke={mint} strokeWidth={4}/>
    <path d={`M${x} 360V${y}`} stroke={amber} strokeWidth={2} strokeDasharray="5 4"/>
    <circle cx={x} cy={y} r={10} fill={amber}/>
    <Text x={74} y={179} size={22} color={dim}>출력 ReLU(1 + F)</Text>
    <Text x={71} y={395} size={20}>−3</Text><Text x={340} y={395} anchor="middle" size={20}>0</Text>
    <Text x={610} y={395} anchor="end" size={20}>+3</Text>
    <Text x={35} y={451} size={23} color={amber}>보정값 F = {f.toFixed(2)}　→　출력 {Math.max(0,1+f).toFixed(2)}</Text>
  </g>;
}
export const residualScenes = {
  skipRoute: props => <Route {...props}/>, skipCell: props => <Cell {...props}/>,
  skipMaps: ({idx,phase}) => <Maps disabled={idx > 0} reveal={idx === 1 ? clamp(phase*3) : 1}/>,
  skipMeaning: props => <Response {...props}/>,
};
export const residualComparisons = {'resnet-skip': disabled => <Maps disabled={disabled}/>};
