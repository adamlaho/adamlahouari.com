import type { ReactNode } from 'react';
import { MAX_ENERGY, POLYMORPHS } from '@/lib/polymorphs';
import {
  FACES, apply, cellCorners, cellVectors, faceNormal, interferenceColour, rgb, rotation, type Vec3,
} from '@/lib/crystal';
import type { ResearchArea } from '@/lib/research';

const [W, H] = [240, 150];
const f1 = (n: number) => n.toFixed(1);

/** Six real forms of pyrazinamide, by increasing energy. */
function Crystals() {
  const m = rotation(0.75, 0.5);
  return ['PYRZIN23', 'PYRZIN01', 'PYRZIN16', 'PYRZIN14', 'PYRZIN17', 'PYRZIN15'].map((code, i) => {
    const p = POLYMORPHS.find((q) => q.refcode === code)!;
    const [x, y] = [48 + (i % 3) * 72, 44 + Math.floor(i / 3) * 64];
    const pts = cellCorners(cellVectors(p.cell)).map((c) => apply(m, c));
    return FACES.map((face, k) => {
      const n = faceNormal(pts, face);
      if (n[2] <= 0) return null;
      return (
        <polygon
          key={`${code}${k}`} stroke="#1d0b33" strokeWidth="0.7"
          points={face.map((j) => `${f1(x + pts[j][0] * 2.9)},${f1(y - pts[j][1] * 2.9)}`).join(' ')}
          fill={rgb(interferenceColour(p.energy / MAX_ENERGY), 0.5 + 0.55 * Math.max(0, n[0] * -0.35 + n[1] * 0.6 + n[2] * 0.72))}
        />
      );
    });
  });
}

/** A silver crystal of about 2 nm, cut from the bulk lattice. */
function Nanocrystal() {
  const m = rotation(0.55, 0.45);
  const atoms: Vec3[] = [];
  for (let x = -6; x <= 6; x++) for (let y = -6; y <= 6; y++) for (let z = -6; z <= 6; z++) {
    if ((x + y + z) & 1) continue;
    if (Math.max(Math.abs(x), Math.abs(y), Math.abs(z)) > 5 || Math.abs(x) + Math.abs(y) + Math.abs(z) > 8) continue;
    atoms.push(apply(m, [x, y, z]));
  }
  return atoms.filter((a) => a[2] > 0).sort((a, b) => a[2] - b[2]).map((a, i) => (
    <circle
      key={i} cx={f1(W / 2 + a[0] * 11.5)} cy={f1(H / 2 - a[1] * 11.5)} r="8.1"
      fill={rgb([205, 208, 222], 0.45 + 0.09 * a[2])} stroke="#1d0b33" strokeWidth="0.8"
    />
  ));
}

function Interface() {
  const out: ReactNode[] = [];
  for (let i = 0; i < 9; i++) for (let j = 0; j < 5; j++) {
    const [x, y] = [18 + i * 25.5 + (j % 2 ? 5 : -5), 17 + j * 29];
    const d = Math.abs(x - W / 2);
    const l = d < 34 ? 1 : d > 78 ? 0 : Math.cos((Math.PI / 2) * ((d - 34) / 44)) ** 2;
    const a = i * 1.7 + j * 2.3;
    const [dx, dy] = [Math.cos(a) * 5, Math.sin(a) * 5];
    out.push(
      <g key={`${i}-${j}`}>
        <circle cx={f1(x)} cy={y} r="9" fill="#bcaacf" opacity={f1((1 - l) * 0.8)} />
        <circle cx={f1(x - dx)} cy={f1(y - dy)} r="5.6" fill="#f5c945" opacity={f1(l)} />
        <circle cx={f1(x + dx)} cy={f1(y + dy)} r="5.6" fill="#f28f42" opacity={f1(l)} />
      </g>,
    );
  }
  return out;
}

/** Structures in, one trained model out, drawn as a small network. */
function Pipeline() {
  const layers = [[30, 5], [78, 7], [126, 7], [174, 4], [214, 1]];
  const at = ([x, n]: number[], i: number) => [x, H / 2 + (i - (n - 1) / 2) * 18];
  const lines: ReactNode[] = [];
  const dots: ReactNode[] = [];
  layers.forEach((l, k) => {
    for (let i = 0; i < l[1]; i++) {
      const [x, y] = at(l, i);
      dots.push(<circle key={`${k}-${i}`} cx={x} cy={y} r={k === 4 ? 9 : 5} fill={['#faf1cd', '#f6cd4e', '#f28f42', '#e24c80', '#60b2f6'][k]} />);
      const next = layers[k + 1];
      if (next) for (let j = 0; j < next[1]; j++) {
        const [u, v] = at(next, j);
        lines.push(<line key={`${k}-${i}-${j}`} x1={x} y1={y} x2={u} y2={v} stroke="#8a76a3" strokeWidth="0.6" />);
      }
    }
  });
  return <>{lines}{dots}</>;
}

const ART: Record<ResearchArea['slug'], () => ReactNode> = {
  polymorphs: Crystals, nanocrystals: Nanocrystal, 'reactive-interfaces': Interface, amlp: Pipeline,
};

export function TopicThumb({ slug }: { slug: ResearchArea['slug'] }) {
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full max-w-[16rem] rounded-[var(--radius-lg)] bg-field" aria-hidden="true">
      {ART[slug]()}
    </svg>
  );
}
