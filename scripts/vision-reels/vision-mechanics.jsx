import React from 'react';
import {
  mint,
  amber,
  blue,
  ink,
  dim,
  line,
  panel,
  range,
  clamp,
  mix,
  Text,
  Tile,
  Arrow,
  Caption,
} from './research-drawing';

function Enclosure({ gap = 4, penalty = true, reveal = 1 }) {
  // Both 2×2 boxes lie on the same scanline, so their enclosure has height 2.
  const side = 2,
    delta = 2 + gap,
    intersection = 2 * Math.max(0, -gap);
  const union = 8 - intersection,
    cover = 2 * (side + delta);
  const iou = intersection / union,
    giou = iou - (cover - union) / cover;
  const x = 67,
    y = 197,
    unit = 64,
    width = (cover / 2) * unit;
  return (
    <g>
      <Caption>
        {penalty ? '두 상자를 감싸는 최소 직사각형 C' : '같은 높이의 정답 상자와 예측 상자'}
      </Caption>
      <defs>
        <pattern id="enclosure-stripes" patternUnits="userSpaceOnUse" width="9" height="9">
          <path d="M-1 1l2-2M0 9l9-9M8 10l2-2" stroke={amber} strokeWidth="2" />
        </pattern>
      </defs>
      {range(9).map((i) => (
        <path key={i} d={`M${x + i * unit} ${y - 13}v156`} stroke={line} strokeDasharray="3 6" />
      ))}
      {penalty && gap > 0 && (
        <rect
          x={x + side * unit}
          y={y}
          width={gap * unit * reveal}
          height={2 * unit}
          fill="url(#enclosure-stripes)"
        />
      )}
      <rect
        x={x}
        y={y}
        width={2 * unit}
        height={2 * unit}
        fill={blue}
        fillOpacity=".35"
        stroke={blue}
        strokeWidth="4"
      />
      <rect
        x={x + delta * unit}
        y={y}
        width={2 * unit}
        height={2 * unit}
        fill={mint}
        fillOpacity=".45"
        stroke={mint}
        strokeWidth="4"
      />
      {penalty && (
        <rect
          x={x - 5}
          y={y - 5}
          width={width + 10}
          height={2 * unit + 10}
          fill="none"
          stroke={amber}
          strokeWidth="2"
          strokeDasharray="8 6"
        />
      )}
      <Text x={x} y={162} color={blue}>
        정답
      </Text>
      <Text x={x + delta * unit + side * unit} y={162} color={mint} anchor="end">
        예측
      </Text>
      <Text x={60} y={388} color={blue}>
        IoU {iou.toFixed(2)}
      </Text>
      {penalty && (
        <Text x={334} y={388} color={amber}>
          GIoU {giou.toFixed(2)}
        </Text>
      )}
      <Caption foot>
        {gap < 0
          ? `겹친 넓이 ${Number(intersection.toFixed(1))} · 합집합과 감싸는 넓이 ${Number(union.toFixed(1))}`
          : penalty
            ? `합집합 8   /   감싸는 넓이 ${Number(cover.toFixed(1))}`
            : `상자 간격 ${gap.toFixed(1)}칸 · 겹친 넓이 0`}
      </Caption>
    </g>
  );
}

function Field({ radius = 1, progress = 1 }) {
  const n = 7,
    step = 31,
    origin = [49, 158];
  return (
    <g>
      <Caption>중앙 출력 위치에서 입력 방향으로 거슬러 보기</Caption>
      {range(n * n).map((i) => {
        const c = i % 7,
          r = Math.floor(i / 7),
          dist = Math.max(Math.abs(c - 3), Math.abs(r - 3));
        const on = dist <= radius && dist <= progress * radius + 0.001;
        return (
          <rect
            key={i}
            x={origin[0] + step * c}
            y={origin[1] + step * r}
            width={step - 2}
            height={step - 2}
            rx="3"
            fill={dist === 0 ? amber : on ? (dist === 1 ? mint : blue) : panel}
            stroke={line}
          />
        );
      })}
      <Text x={310} y={208} size={22} color={dim}>
        연결되는 입력 위치
      </Text>
      <Text x={310} y={269} size={42} color={mint}>
        {2 * radius + 1} × {2 * radius + 1}
      </Text>
      <Text x={310} y={327} size={22}>
        공간 합성곱 {radius}회
      </Text>
      <Caption foot>스트라이드 1 · 팽창률 1 · 중앙 위치 기준</Caption>
    </g>
  );
}
function UibRoute({ extra, p }) {
  const labels = ['DW₁', '1×1 확장', 'DW₂', '1×1 투영'];
  return (
    <g>
      <Caption>가로로는 연산 순서 · 막대 수는 채널 폭의 예시</Caption>
      {labels.map((label, i) => {
        const x = 29 + i * 153,
          active = i !== 0 || extra,
          n = i === 1 || i === 2 ? 6 : 3,
          c = i % 2 ? blue : mint;
        return (
          <g key={label}>
            <Tile x={x} y={170} w={130} h={148} border={active ? c : line} />
            <Text x={x + 65} y={206} size={20} color={active ? c : dim} anchor="middle">
              {label}
            </Text>
            {active ? (
              range(n).map((j) => (
                <rect
                  key={j}
                  x={x + 65 - n * 7 + j * 14}
                  y={231}
                  width="11"
                  height={52}
                  rx="3"
                  fill={c}
                />
              ))
            ) : (
              <Text x={x + 65} y={266} color={dim} size={20} anchor="middle">
                통과
              </Text>
            )}
            {i < 3 && <Arrow x={x + 132} y={248} dx={18} dy={0} c={dim} />}
          </g>
        );
      })}
      <path d="M52 355h537" stroke={line} strokeWidth="3" />
      <circle cx={52 + 537 * p} cy="355" r="8" fill={amber} />
      <Caption foot>
        {extra
          ? 'ExtraDW · 채널 확장 전후에 공간 정보를 모읍니다.'
          : '역병목 · 확장된 채널에서 공간 합성곱을 수행합니다.'}
      </Caption>
    </g>
  );
}

function patchClass(c, r) {
  if (r > 3 && c < 7) return 2;
  if ((r === 2 || r === 3) && c >= 3 && c < 6) return 1;
  return 0;
}
function SimilarityMap({ p }) {
  const n = 10,
    h = 6,
    c0 = Math.min(8, Math.floor(9 * p)),
    r0 = c0 < 3 ? 1 : c0 < 6 ? 2 : 5;
  const cat = patchClass(c0, r0),
    colors = ['#6594a6', '#e5b47c', '#75ae91'];
  return (
    <g>
      <Caption>기준 패치를 옮겨 유사도 지도의 변화를 봅니다.</Caption>
      {[false, true].map((scores, k) => {
        const x = 35 + 328 * k,
          y = 180,
          s = 26;
        return (
          <g key={k}>
            <Text x={x} y={156} size={20} color={scores ? mint : dim}>
              {scores ? '기준점과의 유사도' : '장면의 패치'}
            </Text>
            {range(n * h).map((i) => {
              const c = i % n,
                r = Math.floor(i / n),
                a = patchClass(c, r);
              return (
                <rect
                  key={i}
                  x={x + c * s}
                  y={y + r * s}
                  width={s - 1}
                  height={s - 1}
                  fill={scores ? (a === cat ? mint : panel) : colors[a]}
                />
              );
            })}
            <rect
              x={x + c0 * s + 1}
              y={y + r0 * s + 1}
              width={s - 3}
              height={s - 3}
              fill="none"
              stroke="#fff"
              strokeWidth="3"
            />
          </g>
        );
      })}
      <Caption foot>흰 테두리가 기준 패치 · 오른쪽 밝은 곳이 유사한 패치</Caption>
    </g>
  );
}
const cosine = (a) => Math.cos((a * Math.PI) / 180);
function Gram({ a = 0, b = 60, loss = false }) {
  const sim = cosine(b - a),
    delta = 0.5 - sim,
    v = [1, sim, sim, 1];
  const x = 173,
    y = 325,
    len = 125;
  return (
    <g>
      <Caption>
        {loss ? '교사 G의 비대각 원소는 0.50' : '두 단위 벡터의 내적으로 만드는 그람 행렬 G'}
      </Caption>
      <circle
        cx={x}
        cy={y}
        r={len}
        fill="none"
        stroke={line}
        strokeWidth="1.5"
        strokeDasharray="5 6"
      />
      {[a, b].map((deg, i) => {
        const dx = len * cosine(deg),
          dy = -len * Math.sin((deg * Math.PI) / 180),
          c = i ? amber : blue;
        return (
          <g key={i}>
            <Arrow x={x} y={y} dx={dx} dy={dy} c={c} />
            <Text x={x + dx} y={y + dy - 12} size={19} anchor="middle" color={c}>
              {i ? 'B' : 'A'}
            </Text>
          </g>
        );
      })}
      <Text x={395} y={147} size={20} color={dim}>
        {loss ? '학생의 G' : 'G = X Xᵀ'}
      </Text>
      {v.map((n, i) => {
        const left = 386 + (i % 2) * 86,
          top = 173 + Math.floor(i / 2) * 74;
        return (
          <g key={i}>
            <Tile
              x={left}
              y={top}
              w={82}
              h={70}
              color={i % 3 === 0 ? panel : n >= 0 ? '#386c67' : '#76583e'}
            />
            <Text x={left + 41} y={top + 44} anchor="middle" size={22}>
              {n.toFixed(2)}
            </Text>
          </g>
        );
      })}
      <Text x={389} y={370} size={23} color={mint}>
        끼인각 {Math.round(b - a)}°
      </Text>
      <Caption foot>
        {loss
          ? `두 비대각 원소의 제곱 차이 합 = ${(2 * delta ** 2).toFixed(2)}`
          : '행과 열의 패치 순서는 A, B입니다.'}
      </Caption>
    </g>
  );
}
function TeacherClock({ p }) {
  const x = 60 + 528 * p;
  return (
    <g>
      <Caption>학습 후반 정제 단계의 교사 업데이트</Caption>
      <Text x={44} y={175} size={20} color={blue}>
        학생 업데이트
      </Text>
      <path d="M60 219h530" stroke={blue} strokeWidth="3" />
      {range(27).map((i) => (
        <path key={i} d={`M${60 + i * 20} 212v14`} stroke={blue} />
      ))}
      <Text x={44} y={282} size={20} color={amber}>
        Gram 교사 갱신
      </Text>
      {range(4).map((i) => (
        <g key={i}>
          <circle cx={60 + 176 * i} cy={324} r="9" fill={x >= 60 + 176 * i ? amber : line} />
          <Text x={60 + 176 * i} y={369} size={17} anchor="middle">
            {i ? '+' + i * 10 + 'k' : '시작'}
          </Text>
        </g>
      ))}
      <path d={`M${x} 203v138`} stroke={mint} strokeWidth="3" />
      <Caption foot>연구 설정에서 10,000회마다 EMA 교사를 복사합니다.</Caption>
    </g>
  );
}

function TiledAttention({ p }) {
  const n = 8,
    step = 25,
    tile = Math.min(15, Math.floor(p * 16));
  const row = tile % 4,
    col = Math.floor(tile / 4);
  return (
    <g>
      <Caption>점수표를 점선으로 표시하고 현재 타일만 계산합니다.</Caption>
      <Text x={50} y={153} size={20} color={dim}>
        개념상의 QKᵀ
      </Text>
      {range(n * n).map((i) => {
        const c = i % n,
          r = Math.floor(i / n);
        const active = Math.floor(c / 2) === col && Math.floor(r / 2) === row;
        return (
          <rect
            key={i}
            x={51 + c * step}
            y={174 + r * step}
            width={22}
            height={22}
            fill={active ? mint : panel}
            stroke={active ? mint : line}
            strokeDasharray={active ? undefined : '4 3'}
          />
        );
      })}
      <Arrow x={273} y={256} dx={55} dy={0} c={mint} />
      <Tile x={352} y={183} w={235} h={147} border={mint} />
      <Text x={469} y={224} size={22} anchor="middle" color={mint}>
        온칩 메모리
      </Text>
      <Text x={469} y={273} size={21} anchor="middle">
        현재 점수 타일
      </Text>
      <Text x={469} y={305} size={18} color={dim} anchor="middle">
        → 행별 누적값 갱신
      </Text>
      <Caption foot>전체 점수표를 GPU의 큰 메모리에 기록하지 않습니다.</Caption>
    </g>
  );
}
// A common logit shift cancels from z/ℓ. The middle state rescales the old block only.
const accumulators = {
  first: { weights: [0.5, 1, 0], caption: '첫 블록 · 현재 최대 점수 ln 2' },
  rebased: {
    weights: [0.25, 0.5, 0],
    caption: '기준 변경 · 이전 블록에 exp(ln 2 − ln 4) = 1/2',
  },
  merged: {
    weights: [0.25, 0.5, 1],
    caption: '둘째 블록을 더한 결과 · 최대 점수 ln 4',
  },
  all: { weights: [1, 2, 4], caption: '세 항을 한꺼번에 계산 · 원래 지수 가중치' },
};
function Accumulate({ state, progress = 1, from = null, transition = 1 }) {
  const d = accumulators[state],
    start = from ? accumulators[from] : d,
    values = [1, 3, 5];
  const weights = d.weights.map((weight, i) => mix(start.weights[i], weight, transition));
  const den = weights.reduce((sum, w) => sum + w, 0);
  const sum = weights.reduce((total, w, i) => total + w * values[i], 0);
  const show = (n) => Number(n.toFixed(2));
  return (
    <g>
      <Caption>{d.caption}</Caption>
      {weights.map((w, i) => {
        const x = 66 + i * 104,
          h = 42 * Math.sqrt(w) * progress;
        return (
          <g key={i}>
            <rect x={x} y={293 - h} width="60" height={h} rx="4" fill={i === 2 ? amber : blue} />
            <Text x={x + 30} y={281 - h} anchor="middle" size={22} color={w ? ink : dim}>
              {w ? show(w) : '—'}
            </Text>
            <Text x={x + 30} y={330} anchor="middle" size={19} color={dim}>
              V = {values[i]}
            </Text>
          </g>
        );
      })}
      <Tile x={395} y={161} w={217} h={182} border={mint} />
      <Text x={421} y={215} color={mint}>
        분모 ℓ = {show(den)}
      </Text>
      <Text x={421} y={273} color={mint}>
        합 z = {show(sum)}
      </Text>
      <Text x={421} y={312} size={17} color={dim}>
        출력 = z / ℓ
      </Text>
      <Caption foot>
        {state === 'all' || (state === 'merged' && transition === 1)
          ? '최종 출력 27/7 ≈ 3.857 · 두 계산의 비는 같습니다.'
          : state === 'merged'
            ? '새 항의 지수 가중치와 값의 기여를 반영하는 과정'
            : '기준 이동은 지금까지 쌓은 z / ℓ의 비를 보존합니다.'}
      </Caption>
    </g>
  );
}

const headScores = [
    [0.8, 0.1, 0.35, 0.15],
    [0.1, 0.95, 0.2, 0.6],
  ],
  patchIds = 'ABCD';
function Cup({ x, y, kept, highlight }) {
  const size = 92;
  return (
    <g transform={`translate(${x} ${y})`}>
      <rect width={2 * size} height={2 * size} rx="6" fill="#334750" />
      <path d="M94 67C36 40 21 125 93 123" fill="none" stroke="#a8cac8" strokeWidth="14" />
      <path d="M78 46h85l-8 78q-7 25-36 25t-35-25z" fill="#9ac6c8" stroke={blue} strokeWidth="3" />
      <ellipse cx="120" cy="46" rx="42" ry="8" fill="#4f7381" stroke={blue} strokeWidth="3" />
      {range(4).map((i) => {
        const left = (i % 2) * size,
          top = Math.floor(i / 2) * size,
          active = kept.includes(i);
        return (
          <g key={i}>
            <rect
              x={left + 2}
              y={top + 2}
              width={size - 4}
              height={size - 4}
              fill={active ? mint : '#13232a'}
              fillOpacity={active ? 0.11 : 0.65}
              stroke={active ? mint : line}
              strokeWidth={active ? 4 : 2}
            />
            <Text x={left + 11} y={top + 25} size={19} color={active ? mint : dim}>
              {patchIds[i]}
            </Text>
            {highlight === i && (
              <rect
                x={left + 7}
                y={top + 7}
                width={size - 14}
                height={size - 14}
                fill="none"
                stroke={amber}
                strokeDasharray="6 4"
              />
            )}
          </g>
        );
      })}
    </g>
  );
}
function HeadMaps({ p }) {
  const head = p > 0.5 ? 1 : 0;
  return (
    <g>
      <Caption>질문 예시 · “컵의 손잡이는 어느 쪽인가?”</Caption>
      <Cup x={43} y={177} kept={[0, 1, 2, 3]} highlight={head ? 1 : 0} />
      <Text x={266} y={169} size={20} color={blue}>
        헤드 {head + 1} · 패치별 관련성
      </Text>
      {headScores[head].map((v, i) => (
        <g key={i}>
          <Text x={272} y={217 + i * 43} size={20}>
            {patchIds[i]}
          </Text>
          <rect
            x={314}
            y={198 + i * 43}
            width={209 * v}
            height="23"
            rx="3"
            fill={head ? amber : mint}
          />
          <Text x={590} y={218 + i * 43} size={18} anchor="end">
            {v.toFixed(2)}
          </Text>
        </g>
      ))}
      <Caption foot>두 헤드가 같은 컵에서 서로 다른 패치에 반응합니다.</Caption>
    </g>
  );
}
function HeadWeights({ p }) {
  // Two illustrative benchmark drops are shifted by the per-dataset minimum.
  const rows = [
    ['자료 1', '큰 하락', '작은 하락', '1, 0'],
    ['자료 2', '작은 하락', '큰 하락', '0, 1'],
  ];
  return (
    <g>
      <Caption>헤드 제외 실험 · 두 헤드와 두 평가 자료의 예시</Caption>
      {['평가 자료', '헤드 1', '헤드 2', '정규화'].map((s, i) => (
        <Text key={s} x={[40, 198, 345, 498][i]} y={167} size={19} color={blue}>
          {s}
        </Text>
      ))}
      {rows.map((r, i) => (
        <g key={r[0]}>
          <Tile
            x={27}
            y={188 + 72 * i}
            w={602}
            h={53}
            border={(p < 0.5 ? 0 : 1) === i ? mint : line}
          />
          {r.map((s, j) => (
            <Text key={j} x={[40, 198, 345, 498][j]} y={223 + 72 * i} size={21}>
              {s}
            </Text>
          ))}
        </g>
      ))}
      <Text x={41} y={371} size={21} color={amber}>
        이 예시의 자료 평균 = (0.50, 0.50)
      </Text>
      <Caption foot>질문별 관련성 점수와 별도로 헤드 가중치를 구합니다.</Caption>
    </g>
  );
}
function Selection({ w = 0.5 }) {
  const scores = headScores[0].map((v, i) => w * v + (1 - w) * headScores[1][i]);
  const kept = range(4)
    .sort((a, b) => scores[b] - scores[a])
    .slice(0, 2);
  return (
    <g>
      <Caption>시각 토큰 네 개 중 두 개를 남기는 합성 예시</Caption>
      <Cup x={43} y={168} kept={kept} />
      {scores.map((s, i) => (
        <g key={i}>
          <Text x={268} y={193 + i * 48} size={20} color={kept.includes(i) ? mint : dim}>
            {patchIds[i]}
          </Text>
          <rect
            x={310}
            y={173 + i * 48}
            width={290 * s}
            height="24"
            rx="3"
            fill={kept.includes(i) ? mint : line}
          />
          <Text x={593} y={193 + i * 48} anchor="end" size={19}>
            {s.toFixed(3)}
          </Text>
        </g>
      ))}
      <Text x={45} y={396} size={21} color={amber}>
        헤드 가중치 {w.toFixed(2)} / {(1 - w).toFixed(2)}
      </Text>
      <Caption foot>남은 패치 · {kept.map((i) => patchIds[i]).join(' → ')} (점수순)</Caption>
    </g>
  );
}

export const mechanicsResults = {
  onlineResult: {
    caption: '그림 2 · A100 · GPT-2 medium 어텐션',
    heads: ['측정값', '표준 방식', 'FlashAttention'],
    rows: [
      ['HBM 읽기·쓰기', '40.3 GB', '4.4 GB'],
      ['순전파 + 역전파', '41.7 ms', '7.3 ms'],
    ],
    foot: '시퀀스 1,024 · 헤드 차원 64 · 헤드 16개 · 배치 64',
  },
  hawkResult: {
    caption: '표 1 · Qwen2.5-VL · 고정 해상도',
    heads: ['시각 입력', '토큰 수', '상대 성능'],
    rows: [
      ['전체 입력', '1,296', '100%'],
      ['HAWK', '256', '96.0%'],
    ],
    foot: '토큰 80.2% 감소 · 상대 성능은 평가 자료에 걸친 평균',
  },

  uibResult: {
    caption: 'MobileNetV4 표 1 · 서로 다른 탐색 공간의 결과',
    heads: ['허용 블록', 'Top-1', 'Pixel 8 지연'],
    rows: [
      ['IB', '82.3%', '2.61 ms'],
      ['전체 UIB', '83.3%', '2.68 ms'],
    ],
    foot: 'Pixel 8 EdgeTPU에서 측정한 지연 시간입니다.',
  },
};
export const mechanicsScenes = {
  onlineTile: ({ total }) => <TiledAttention p={total} />,
  onlineFirst: ({ total }) => <Accumulate state="first" progress={clamp(0.25 + total * 1.5)} />,
  onlineMerge: ({ idx, phase }) => (
    <Accumulate
      from={idx === 0 ? 'first' : 'rebased'}
      state={idx === 0 ? 'rebased' : 'merged'}
      transition={idx > 1 ? 1 : clamp(phase * 1.7)}
    />
  ),
  hawkHeads: ({ total }) => <HeadMaps p={total} />,
  hawkWeight: ({ total }) => <HeadWeights p={total} />,
  hawkSelect: ({ total }) => <Selection w={mix(0.5, 0.8, clamp((total - 0.25) * 2.5))} />,

  giouGap: ({ total }) => <Enclosure gap={mix(4, 1, total)} penalty={false} />,
  giouCover: ({ total }) => <Enclosure reveal={clamp(total * 1.8)} />,
  giouMove: ({ total }) => <Enclosure gap={mix(4, 1, clamp(total * 1.4))} />,
  giouOverlap: ({ total }) => <Enclosure gap={-clamp(0.03 + total * 1.7)} />,
  uibSplit: ({ total }) => <Field progress={clamp(0.15 + total * 2)} />,
  uibRoute: ({ idx, total }) => <UibRoute extra={idx > 0} p={(2 * total) % 1} />,
  uibField: ({ total }) => <Field radius={total > 0.43 ? 2 : 1} />,
  gramPatches: ({ total }) => <SimilarityMap p={total} />,
  gramTable: ({ total }) => <Gram a={0} b={mix(21, 60, clamp(total * 1.4))} />,
  gramRotate: ({ idx, phase }) => (
    <Gram
      a={idx === 0 ? 60 * phase : 60 * (idx === 1 ? 1 - clamp(phase * 1.5) : 0)}
      b={idx === 0 ? 60 + 60 * phase : 120}
      loss
    />
  ),
  gramTeacher: ({ total }) => <TeacherClock p={total} />,
};
export const mechanicsComparisons = {
  'flashattention-online': (second) => <Accumulate state={second ? 'merged' : 'all'} />,
  'hawk-visual-tokens': (second) => <Selection w={second ? 0.8 : 0.5} />,

  'giou-enclosure': (second) => <Enclosure gap={second ? 1 : 4} />,
  'mobilenetv4-uib': (second) => <Field radius={second ? 2 : 1} />,
  'dinov3-gram': (second) => <Gram a={second ? 0 : 60} b={120} loss />,
};
