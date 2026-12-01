import React from 'react';
import { Text, Tile, clamp, dim, ink, mint, amber, range } from './research-drawing';
import input from './art/gradcam/input.png';
import catOverlay from './art/gradcam/overlay-cat.png';
import coffeeOverlay from './art/gradcam/overlay-coffee.png';
import evidence from './art/gradcam/maps.json';

const { width: cols, height: rows, targets } = evidence;
const names = { cat: '줄무늬 고양이', coffee: '에스프레소' };
const overlays = { cat: catOverlay, coffee: coffeeOverlay };
const warm = (v) => 'rgb(255,' + Math.round(85 + 155 * v) + ',32)';

function Field({ values, x, y, w, feature = false, lines = false }) {
  const step = w / cols;
  return (
    <g transform={`translate(${x} ${y})`}>
      {values.map((row, r) => row.map((v, c) => (
        <rect key={r * cols + c} x={c * step} y={r * step} width={step} height={step}
          fill={feature ? mint : warm(v)} fillOpacity={v * (feature ? 1 : 0.83)}
          stroke={lines ? '#cad7d0' : 'none'} strokeOpacity={0.24} strokeWidth={0.8} />
      )))}
    </g>
  );
}

// The ring marks the measured grid cell, including when the colored overlay is interpolated.
function Photo({ target = 'cat', x = 50, y = 128, w = 560, heat = 1, smooth = 1, ring = 1 }) {
  const h = w / 2;
  const [r, c] = targets[target].peak;
  const cx = x + ((c + 0.5) / cols) * w;
  const cy = y + ((r + 0.5) / rows) * h;
  return (
    <g>
      <image href={input} x={x} y={y} width={w} height={h} />
      <rect x={x} y={y} width={w} height={h} fill="#0c1519" opacity={0.55 * heat} />
      {smooth < 1 && <g opacity={heat * (1 - smooth)}>
        <Field values={targets[target].map} x={x} y={y} w={w} lines />
      </g>}
      {smooth > 0 && <image href={overlays[target]} x={x} y={y} width={w} height={h} opacity={heat * smooth} />}
      <g opacity={ring} fill="none">
        <circle cx={cx} cy={cy} r={w / 45} stroke="#162329" strokeWidth={5} />
        <circle cx={cx} cy={cy} r={w / 45} stroke="#fffbe9" strokeWidth={2.6} />
      </g>
    </g>
  );
}

function TargetView({ target, heat = 1, smooth = 1, ring = 1, caption }) {
  const [r, c] = targets[target].peak;
  return (
    <g>
      <Text x={50} y={104} size={24} color={ink}>{'설명할 클래스   ' + names[target]}</Text>
      <Photo {...{ target, heat, smooth, ring }} />
      <Text x={50} y={454} size={22} color={mint}>
        {caption || `최대 반응   ${r + 1}행 ${c + 1}열  ·  지도별 상대 강도`}
      </Text>
    </g>
  );
}

function Features({ idx, phase }) {
  const plane = targets.cat.featureMap;
  const reveal = idx === 0 ? clamp(phase * 1.4 - 0.4) : 1;
  const sweep = Math.min(cols - 1, Math.floor(phase * cols));
  const w = 280, step = w / cols, y = 182;
  return (
    <g>
      <Text x={35} y={103} size={23}>사진의 위치를 보존하는 마지막 블록</Text>
      <Text x={35} y={161} size={21} color={dim}>입력 사진</Text>
      <Text x={345} y={161} size={21} color={dim}>특징 채널 {targets.cat.peakChannel}</Text>
      <Photo x={35} y={y} w={w} heat={0} ring={0} />
      <rect x={345} y={y} width={w} height={w / 2} fill="#102027" />
      <g opacity={reveal}><Field x={345} y={y} w={w} values={plane} feature lines /></g>
      {idx === 1 && [35,345].map((x) => <rect key={x} x={x + sweep * step} y={y}
        width={step} height={w / 2} fill={amber} fillOpacity={0.1} stroke={amber} strokeWidth={2} />)}
      <Text x={35} y={363} size={20} color={dim}>448 × 224 픽셀</Text>
      <Text x={345} y={363} size={20} color={mint}>14 × 7 위치</Text>
      <Text x={35} y={450} size={22} color={mint}>밝은 칸일수록 이 채널의 특징값이 큽니다.</Text>
    </g>
  );
}

function Weights({ idx, phase }) {
  const { channelActivation, channelWeight, peakChannel } = targets.cat;
  const labels = ['공간 평균 기울기', '해당 위치 특징값', '이 채널의 기여'];
  const values = [channelWeight.toFixed(6), channelActivation.toFixed(4), (channelWeight * channelActivation).toFixed(4)];
  return (
    <g>
      <Text x={35} y={103} size={23}>고양이 점수에서 거슬러 올라가기</Text>
      <Text x={35} y={167} size={27} color={mint}>αₖ = 평균(∂점수 / ∂특징값ₖ)</Text>
      <Text x={35} y={212} size={21} color={dim}>{`6행 2열  ·  채널 번호 ${peakChannel} (0부터 시작)`}</Text>
      {values.map((v, i) => {
        const x = 35 + 209 * i;
        const visible = idx === 0 ? (i === 0 ? 0.5 + phase * 0.5 : 0.35) : (idx === 1 && i === 2 ? 0.4 : 1);
        return <g key={v} opacity={visible}>
          <Tile x={x} y={249} w={170} h={92} border={i === 2 ? amber : dim} />
          <Text x={x + 85} y={281} size={18} anchor="middle" color={dim}>{labels[i]}</Text>
          <Text x={x + 85} y={321} size={30} anchor="middle" color={i === 2 ? amber : ink}>{v}</Text>
          {i < 2 && <Text x={x + 190} y={306} anchor="middle" size={23}>{i === 0 ? '×' : '='}</Text>}
        </g>;
      })}
      <Text x={35} y={409} size={24} color={mint}>Grad-CAM = ReLU(Σ 채널별 기여)</Text>
      <rect x={35} y={429} width={590} height={4} fill="#35515a" />
      <rect x={35} y={429} width={590 * (idx === 2 ? clamp(phase * 1.5) : 0)} height={4} fill={mint} />
      <Text x={35} y={467} size={19} color={dim}>가중치와 특징값을 곱한 뒤 512개 채널을 합산</Text>
    </g>
  );
}

function ReadMaps({ idx, phase }) {
  return (
    <g>
      <Text x={35} y={103} size={23}>두 지도는 각각 자기 최댓값을 기준으로 표시</Text>
      {['cat','coffee'].map((target,i) => {
        const x = 35 + 310 * i;
        const heat = idx === 0 ? 0.35 + 0.65 * clamp(phase * 2 - i * 0.3) : 1;
        return <g key={target}>
          <Text x={x} y={160} size={22} color={mint}>{names[target]}</Text>
          <Photo {...{ x, target, heat }} y={178} w={280} ring={heat} />
          {range(28).map((n) => <rect key={n} x={x+n*10} y={347} width={10} height={9}
            fill={warm(n/27)} opacity={n/27} />)}
          <Text x={x} y={389} size={18} color={dim}>0</Text>
          <Text x={x+280} y={389} size={18} color={dim} anchor="end">이 지도의 최대</Text>
        </g>;
      })}
      <Text x={35} y={450} size={21} color={mint}>모델이 어떤 단서를 사용했는지 살펴보세요.</Text>
    </g>
  );
}

export const gradcamScenes = {
  camTargets: ({ idx, phase }) => {
    const target = idx < 2 ? 'cat' : 'coffee';
    const heat = idx === 0 ? 0 : clamp(phase * 3);
    return <TargetView {...{ target, heat }} ring={heat} caption={idx === 0 ? '입력 한 장  ·  ResNet-18 / ImageNet' : undefined} />;
  },
  camFeatures: (props) => <Features {...props} />,
  camWeights: (props) => <Weights {...props} />,
  camUpsample: ({ idx, phase }) => <TargetView target={idx < 2 ? 'cat' : 'coffee'}
    smooth={idx === 0 ? 0 : idx === 1 ? clamp(phase * 1.7) : 1}
    heat={idx === 2 ? clamp(phase * 3) : 1} ring={idx === 2 ? clamp(phase * 3) : 1} />,
  camRead: (props) => <ReadMaps {...props} />,
};
export const gradcamComparisons = {
  'gradcam-class-map': (second) => <TargetView target={second ? 'coffee' : 'cat'} />,
};
