"use client";

import { useEffect, useMemo, useRef, useState } from 'react';
import type { PointerEvent } from 'react';
import { apply, rotation, type Vec3 } from '@/lib/crystal';

/** Silver lattice constant, angstrom. */
const A = 4.0853;
/** Distance to the {100} planes relative to the {111} planes. */
const RATIO = 1.15;

const SITES: Record<string, { label: string; colour: Vec3 }> = {
  facet111: { label: '{111} facet, 9 neighbours', colour: [205, 208, 222] },
  facet100: { label: '{100} facet, 8 neighbours', colour: [96, 178, 246] },
  edge: { label: 'Edge, 7 neighbours', colour: [242, 143, 66] },
  corner: { label: 'Corner, 6 or fewer', colour: [226, 76, 128] },
};

const NEIGHBOURS: Vec3[] = [];
for (const s of [-1, 1]) for (const t of [-1, 1]) {
  NEIGHBOURS.push([s, t, 0], [s, 0, t], [0, s, t]);
}

/** Cut an fcc lattice along {111} and {100} planes; keep the atoms that show. */
function build(diameter: number) {
  // Centre-to-facet distance in half-lattice units. The factor makes the volume
  // close to that of a sphere this wide; the readout uses the real atom count.
  const d111 = ((diameter * 10) / A) * 0.9;
  const lim111 = d111 * Math.sqrt(3);
  const lim100 = d111 * RATIO;
  const inside = (x: number, y: number, z: number) =>
    Math.max(Math.abs(x), Math.abs(y), Math.abs(z)) <= lim100 &&
    Math.abs(x) + Math.abs(y) + Math.abs(z) <= lim111;
  const n = Math.ceil(lim100);
  let total = 0;
  const surface: { p: Vec3; site: keyof typeof SITES }[] = [];
  for (let x = -n; x <= n; x++) for (let y = -n; y <= n; y++) for (let z = -n; z <= n; z++) {
    if ((x + y + z) & 1 || !inside(x, y, z)) continue;
    total++;
    let c = 0;
    for (const [i, j, k] of NEIGHBOURS) if (inside(x + i, y + j, z + k)) c++;
    if (c < 12) {
      surface.push({
        p: [x, y, z],
        site: c >= 9 ? 'facet111' : c === 8 ? 'facet100' : c === 7 ? 'edge' : 'corner',
      });
    }
  }
  const actual = (2 * Math.cbrt((3 * total * (A ** 3 / 4)) / (4 * Math.PI))) / 10;
  return { total, surface, actual };
}

export function NanocrystalFigure() {
  const [size, setSize] = useState(5);
  const crystal = useMemo(() => build(size), [size]);
  const ref = useRef<HTMLCanvasElement>(null);
  const view = useRef({ yaw: 0.5, pitch: 0.35, drag: null as null | [number, number] }).current;
  const drawRef = useRef(() => {});

  useEffect(() => {
    const canvas = ref.current!;
    const draw = () => {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const [w, h] = [canvas.clientWidth, canvas.clientHeight];
      canvas.width = w * dpr;
      canvas.height = h * dpr;
      const ctx = canvas.getContext('2d')!;
      ctx.scale(dpr, dpr);
      // Fixed scale: a 2 nm particle really looks five times smaller than a 10 nm one.
      const nm = Math.min(w, h) / 10.8;
      const unit = (A / 20) * nm;
      const r = Math.max(1.1, (unit * Math.SQRT2) / 2);
      const m = rotation(view.yaw, view.pitch);

      // One shaded sprite per site type.
      const sprites = Object.fromEntries(Object.entries(SITES).map(([k, { colour }]) => {
        const c = document.createElement('canvas');
        const px = Math.ceil(r * 2 * dpr) + 2;
        c.width = c.height = px;
        const g = c.getContext('2d')!;
        const grad = g.createRadialGradient(px * 0.38, px * 0.34, 0, px / 2, px / 2, px / 2);
        const tone = (f: number) => `rgb(${colour.map((v) => Math.min(255, Math.round(v * f))).join(',')})`;
        grad.addColorStop(0, tone(1.2));
        grad.addColorStop(0.55, tone(0.92));
        grad.addColorStop(1, tone(0.42));
        g.fillStyle = grad;
        g.beginPath();
        g.arc(px / 2, px / 2, px / 2 - 0.5, 0, 7);
        g.fill();
        return [k, c];
      }));

      crystal.surface
        .map(({ p, site }) => ({ q: apply(m, p), site }))
        .filter(({ q }) => q[2] > -2)
        .sort((a, b) => a.q[2] - b.q[2])
        .forEach(({ q, site }) => {
          ctx.drawImage(sprites[site], w / 2 + q[0] * unit - r, h / 2 - q[1] * unit - r, 2 * r, 2 * r);
        });

      ctx.strokeStyle = '#f5effb';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(4, h - 8);
      ctx.lineTo(4 + 2 * nm, h - 8);
      ctx.stroke();
      ctx.fillStyle = '#f5effb';
      ctx.font = '15px "Archivo Variable", sans-serif';
      ctx.fillText('2 nm', 4, h - 16);
    };
    drawRef.current = draw;
    draw();
    const ro = new ResizeObserver(draw);
    ro.observe(canvas);
    return () => ro.disconnect();
  }, [crystal, view]);

  const move = (e: PointerEvent) => {
    if (!view.drag) return;
    view.yaw += (e.clientX - view.drag[0]) * 0.008;
    view.pitch = Math.max(-1.4, Math.min(1.4, view.pitch + (e.clientY - view.drag[1]) * 0.008));
    view.drag = [e.clientX, e.clientY];
    requestAnimationFrame(drawRef.current);
  };
  const stop = () => { view.drag = null; };
  const share = (100 * crystal.surface.length) / crystal.total;

  return (
    <figure className="grid lg:grid-cols-[minmax(0,1fr)_20rem] gap-8 lg:gap-12 items-center">
      <canvas
        ref={ref} className="w-full h-[26rem] touch-pan-y cursor-grab active:cursor-grabbing" role="img"
        aria-label={`Silver nanocrystal of ${crystal.total} atoms, ${crystal.actual.toFixed(1)} nanometres wide`}
        onPointerDown={(e) => {
          view.drag = [e.clientX, e.clientY];
          e.currentTarget.setPointerCapture(e.pointerId);
        }}
        onPointerMove={move} onPointerUp={stop} onPointerCancel={stop}
      />
      <div>
        <label className="block">
          <span className="text-3xl font-semibold wide tabular-nums">{crystal.actual.toFixed(1)} nm</span>
          <span className="sr-only">Particle size</span>
          <input
            type="range" min={1.5} max={10} step={0.1} value={size}
            onChange={(e) => setSize(+e.target.value)} className="w-full mt-2"
          />
        </label>
        <dl className="mt-2 text-sm">
          <div className="flex justify-between py-1.5 border-t border-field-line">
            <dt className="text-field-muted">Silver atoms</dt>
            <dd className="tabular-nums">{crystal.total.toLocaleString('en-US')}</dd>
          </div>
          <div className="flex justify-between py-1.5 border-t border-field-line">
            <dt className="text-field-muted">At the surface</dt>
            <dd className="tabular-nums">{share.toFixed(0)}%</dd>
          </div>
        </dl>
        <p className="mt-4 min-h-[4.5rem]">
          {crystal.actual < 4
            ? 'Coated particles in this range, below 4 nm, rearranged their metal core on their own in our simulations.'
            : 'Coated particles of 4 nm and above kept their core in our simulations.'}
        </p>
        <ul className="mt-4 text-sm text-field-muted space-y-1">
          {Object.values(SITES).map(({ label, colour }) => (
            <li key={label} className="flex items-center gap-2.5">
              <span className="w-3 h-3 rounded-full" style={{ background: `rgb(${colour.join(',')})` }} />
              {label}
            </li>
          ))}
        </ul>
      </div>
      <figcaption className="lg:col-span-2 text-sm text-field-muted max-w-[46rem]">
        Ideal geometry computed in your browser: an fcc silver lattice (a = 4.085 Å) cut along {'{111}'} and
        {' {100}'} planes, without the thiolate layer. It is a starting shape, not a relaxed structure. Drag to
        turn it.
      </figcaption>
    </figure>
  );
}
