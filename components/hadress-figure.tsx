"use client";

import { useEffect, useRef, useState } from 'react';
import { Pause, Play } from 'lucide-react';

/** Smooth switching function: 1 in the reactive slab, 0 in the reservoir. */
function weight(x: number, half: number, width: number) {
  const d = Math.abs(x) - half;
  if (d <= 0) return 1;
  if (d >= width) return 0;
  return Math.cos((Math.PI / 2) * (d / width)) ** 2;
}

interface Molecule { x: number; y: number; angle: number; vx: number; vy: number; spin: number }

/** Deterministic, so the drawing is the same on every visit. */
function molecules(n: number): Molecule[] {
  let seed = 7;
  const rand = () => {
    seed = (seed * 16807) % 2147483647;
    return seed / 2147483647;
  };
  const cols = Math.round(n / 7);
  return Array.from({ length: cols * 7 }, (_, i) => {
    const a = rand() * Math.PI * 2;
    return {
      x: -1 + (2 * ((i % cols) + 0.5 + (rand() - 0.5) * 0.7)) / cols,
      y: 0.05 + (0.9 * (Math.floor(i / cols) + 0.5 + (rand() - 0.5) * 0.7)) / 7,
      angle: rand() * Math.PI, vx: Math.cos(a) * 0.05, vy: Math.sin(a) * 0.12, spin: (rand() - 0.5) * 1.6,
    };
  });
}

export function HadressFigure() {
  const [half, setHalf] = useState(0.22);
  const [width, setWidth] = useState(0.3);
  const [playing, setPlaying] = useState(false);
  const ref = useRef<HTMLCanvasElement>(null);
  const mols = useRef<Molecule[]>(molecules(112));

  useEffect(() => {
    const canvas = ref.current!;
    let raf = 0;
    let last = 0;
    const draw = (now: number) => {
      const dt = last ? Math.min(0.05, (now - last) / 1000) : 0;
      last = now;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const [w, h] = [canvas.clientWidth, canvas.clientHeight];
      canvas.width = w * dpr;
      canvas.height = h * dpr;
      const ctx = canvas.getContext('2d')!;
      ctx.scale(dpr, dpr);
      const boxH = h - 92;
      const X = (x: number) => ((x + 1) / 2) * w;

      for (let i = 0; i < w; i += 2) {
        const l = weight((i / w) * 2 - 1, half, width);
        ctx.fillStyle = `rgba(174,116,240,${0.3 * l})`;
        ctx.fillRect(i, 0, 2, boxH);
      }
      for (const m of mols.current) {
        if (playing) {
          m.x += m.vx * dt;
          m.y += m.vy * dt;
          m.angle += m.spin * dt;
          if (m.x < -1) m.x += 2;
          if (m.x > 1) m.x -= 2;
          if (m.y < 0.05 || m.y > 0.95) m.vy = Math.abs(m.vy) * (m.y < 0.5 ? 1 : -1);
        }
        const l = weight(m.x, half, width);
        const [cx, cy] = [X(m.x), m.y * boxH];
        const r = Math.max(4.5, Math.min(8, w / 130));
        if (l < 1) {
          ctx.beginPath();
          ctx.arc(cx, cy, r * 1.45, 0, 7);
          ctx.fillStyle = `rgba(188,170,207,${(1 - l) * 0.75})`;
          ctx.fill();
        }
        if (l > 0) {
          const [dx, dy] = [Math.cos(m.angle) * r * 0.75, Math.sin(m.angle) * r * 0.75];
          for (const s of [-1, 1]) {
            ctx.beginPath();
            ctx.arc(cx + s * dx, cy + s * dy, r * 0.85, 0, 7);
            ctx.fillStyle = `rgba(${s < 0 ? '245,201,69' : '242,143,66'},${l})`;
            ctx.fill();
          }
        }
      }

      // The switching function under the box.
      const [top, bot] = [boxH + 26, h - 8];
      ctx.strokeStyle = '#46305f';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(0, bot + 0.5);
      ctx.lineTo(w, bot + 0.5);
      ctx.moveTo(0, top + 0.5);
      ctx.lineTo(w, top + 0.5);
      ctx.stroke();
      ctx.strokeStyle = '#f5c945';
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      for (let i = 0; i <= w; i += 2) {
        const y = bot - weight((i / w) * 2 - 1, half, width) * (bot - top);
        if (i) ctx.lineTo(i, y);
        else ctx.moveTo(i, y);
      }
      ctx.stroke();
      ctx.fillStyle = '#bcaacf';
      ctx.font = '15px "Archivo Variable", sans-serif';
      ctx.textBaseline = 'bottom';
      ctx.fillText('λ = 1', 2, top - 2);
      ctx.fillText('λ = 0', 2, bot - 3);
      if (playing) raf = requestAnimationFrame(draw);
    };
    raf = requestAnimationFrame(draw);
    const ro = new ResizeObserver(() => {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(draw);
    });
    ro.observe(canvas);
    return () => {
      cancelAnimationFrame(raf);
      ro.disconnect();
    };
  }, [half, width, playing]);

  return (
    <figure>
      <canvas
        ref={ref} className="w-full h-[24rem]" role="img"
        aria-label="A box of molecules. In the middle they are drawn as two atoms, at the sides as single beads, and in between they fade from one to the other."
      />
      <div className="mt-5 flex flex-wrap items-center gap-x-8 gap-y-3 text-sm">
        <button type="button" className="btn" onClick={() => setPlaying((p) => !p)}>
          {playing ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
          {playing ? 'Pause' : 'Let the molecules move'}
        </button>
        <label className="flex items-center gap-3">
          Reactive region
          <input type="range" min={0.05} max={0.5} step={0.01} value={half} onChange={(e) => setHalf(+e.target.value)} />
        </label>
        <label className="flex items-center gap-3">
          Transition width
          <input type="range" min={0.05} max={0.45} step={0.01} value={width} onChange={(e) => setWidth(+e.target.value)} />
        </label>
      </div>
      <figcaption className="mt-5 text-sm text-field-muted max-w-[46rem]">
        Drawing of the method, not simulation output. Molecules are placed at random and move freely. The curve
        is the weight λ given to the atomistic model at each position.
      </figcaption>
    </figure>
  );
}
