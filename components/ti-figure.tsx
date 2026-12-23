"use client";

import { useState } from 'react';

/** kT at 300 K, kJ/mol. */
const KT = 0.0083144626 * 300;

/**
 * Thermodynamic integration between two harmonic wells, where everything is
 * known in closed form:  <dU/dlambda> = kT/2 * (r - 1) / (1 + lambda (r - 1))
 * and dF = kT/2 ln r, with r = k1/k0.
 */
export function TiFigure() {
  const [windows, setWindows] = useState(5);
  const [ratio, setRatio] = useState(20);
  const g = (l: number) => ((KT / 2) * (ratio - 1)) / (1 + l * (ratio - 1));
  const exact = (KT / 2) * Math.log(ratio);
  const nodes = Array.from({ length: windows }, (_, i) => i / (windows - 1));
  const estimate = nodes.slice(1).reduce((s, l, i) => s + ((g(l) + g(nodes[i])) / 2) * (l - nodes[i]), 0);

  const [W, H, L, B, T, R] = [640, 360, 52, 44, 30, 14];
  const top = g(0) * 1.06;
  const X = (l: number) => L + l * (W - L - R);
  const Y = (v: number) => H - B - (v / top) * (H - B - T);
  const curve = Array.from({ length: 121 }, (_, i) => `${i ? 'L' : 'M'}${X(i / 120)} ${Y(g(i / 120))}`).join('');
  const area = `M${X(0)} ${Y(0)}${nodes.map((l) => `L${X(l)} ${Y(g(l))}`).join('')}L${X(1)} ${Y(0)}Z`;
  const stepSize = [2, 5, 10, 20, 50].find((s) => top / s <= 5) ?? 100;
  const ticks = Array.from({ length: Math.floor(top / stepSize) + 1 }, (_, i) => i * stepSize);

  return (
    <figure className="grid lg:grid-cols-[minmax(0,1fr)_20rem] gap-8 lg:gap-12 items-center">
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label={`Integrand against lambda, sampled at ${windows} points`}>
        {ticks.map((t) => (
          <g key={t}>
            <line x1={L} x2={W - R} y1={Y(t)} y2={Y(t)} stroke="var(--field-line)" />
            <text x={L - 10} y={Y(t) + 5} textAnchor="end" fontSize="15" fill="var(--field-muted)">{t}</text>
          </g>
        ))}
        {[0, 0.5, 1].map((l) => (
          <text key={l} x={X(l)} y={H - B + 22} textAnchor="middle" fontSize="15" fill="var(--field-muted)">{l}</text>
        ))}
        <text x={L} y={16} fontSize="15" fill="var(--field-muted)">Mean of ∂U/∂λ (kJ/mol)</text>
        <text x={X(0.75)} y={H - B + 22} textAnchor="middle" fontSize="15" fill="var(--field-muted)">λ</text>
        <path d={area} fill="rgba(226,76,128,0.35)" />
        <path d={curve} fill="none" stroke="var(--field-accent)" strokeWidth="2.5" />
        {nodes.map((l) => <circle key={l} cx={X(l)} cy={Y(g(l))} r="5" fill="#e24c80" stroke="var(--field)" strokeWidth="1.5" />)}
      </svg>
      <div>
        <label className="block text-sm">
          Simulations along the path: <strong className="tabular-nums">{windows}</strong>
          <input type="range" min={2} max={24} value={windows} onChange={(e) => setWindows(+e.target.value)} className="w-full block" />
        </label>
        <label className="block text-sm mt-3">
          Final well stiffer by a factor of <strong className="tabular-nums">{ratio}</strong>
          <input type="range" min={2} max={60} value={ratio} onChange={(e) => setRatio(+e.target.value)} className="w-full block" />
        </label>
        <dl className="mt-3 text-sm">
          {[
            ['Free energy from the points', estimate],
            ['Exact value', exact],
            ['Error', estimate - exact],
          ].map(([k, v]) => (
            <div key={k as string} className="flex justify-between py-1.5 border-t border-field-line">
              <dt className="text-field-muted">{k}</dt>
              <dd className="tabular-nums">{(v as number).toFixed(2)} kJ/mol</dd>
            </div>
          ))}
        </dl>
      </div>
      <figcaption className="lg:col-span-2 text-sm text-field-muted max-w-[46rem]">
        One particle in a harmonic well whose stiffness changes along λ, at 300 K. This case has an exact answer,
        so every number here is analytic. The shaded area is the free energy found by joining the points.
      </figcaption>
    </figure>
  );
}
