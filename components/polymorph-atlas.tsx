"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import type { PointerEvent as ReactPointerEvent, KeyboardEvent } from 'react';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { COMPOUNDS, MAX_ENERGY, POLYMORPHS } from '@/lib/polymorphs';
import {
  EDGES, FACES, RAMP_CSS, apply, cellCorners, cellVectors, faceNormal,
  interferenceColour, rgb, rotation, type Vec3,
} from '@/lib/crystal';

type View = 'compound' | 'density';

const N = POLYMORPHS.length;
const CORNERS = POLYMORPHS.map((p) => cellCorners(cellVectors(p.cell)));
const COLOURS = POLYMORPHS.map((p) => interferenceColour(p.energy / MAX_ENERGY));
/** Keyboard order: by compound, then by energy. */
const ORDER = POLYMORPHS.map((_, i) => i).sort(
  (i, j) =>
    COMPOUNDS.indexOf(POLYMORPHS[i].compound) - COMPOUNDS.indexOf(POLYMORPHS[j].compound) ||
    POLYMORPHS[i].energy - POLYMORPHS[j].energy,
);
const START = POLYMORPHS.findIndex((p) => p.refcode === 'EHOWIH03');

const E_TICKS = [0, 1, 2, 3, 4, 5];
const E_MAX = 5;
const RHO_MIN = 1.1;
const RHO_MAX = 1.6;
const RHO_TICKS = [1.1, 1.2, 1.3, 1.4, 1.5, 1.6];

/** Room for the compound names, left of the plot. */
const gutter = (w: number) => (w < 520 ? 126 : 136);

interface Frame { l: number; r: number; t: number; b: number }

function frameFor(view: View, w: number, h: number): Frame {
  return view === 'compound'
    ? { l: gutter(w), r: w - 14, t: 0, b: h - 40 }
    : { l: 52, r: w - 22, t: 26, b: h - 52 };
}

/** Target centre of every cell for a view, with crowded points spread sideways. */
function layout(view: View, w: number, h: number): [number, number][] {
  const f = frameFor(view, w, h);
  const out: [number, number][] = new Array(N);
  if (view === 'density') {
    POLYMORPHS.forEach((p, i) => {
      out[i] = [
        f.l + ((p.density - RHO_MIN) / (RHO_MAX - RHO_MIN)) * (f.r - f.l),
        f.b - (p.energy / E_MAX) * (f.b - f.t),
      ];
    });
    return out;
  }
  const row = (f.b - f.t) / COMPOUNDS.length;
  COMPOUNDS.forEach((compound, k) => {
    const mid = f.t + row * (k + 0.64);
    const lanes = [0, -1, 1];
    const lastX = new Map<number, number>();
    ORDER.filter((i) => POLYMORPHS[i].compound === compound).forEach((i) => {
      const x = f.l + (POLYMORPHS[i].energy / E_MAX) * (f.r - f.l);
      // First lane with room; otherwise the one whose last cell is furthest back.
      const free = lanes.find((l) => x - (lastX.get(l) ?? -1e9) > 15);
      const lane =
        free ?? lanes.reduce((m, l) => ((lastX.get(l) ?? 0) < (lastX.get(m) ?? 0) ? l : m), 0);
      lastX.set(lane, x);
      out[i] = [x, mid + lane * row * 0.2];
    });
  });
  return out;
}

function drawCell(
  ctx: CanvasRenderingContext2D, corners: Vec3[], colour: Vec3,
  x: number, y: number, scale: number, yaw: number, pitch: number, alpha: number, glass = false,
) {
  const m = rotation(yaw, pitch);
  const pts = corners.map((c) => apply(m, c));
  const px = (i: number) => x + pts[i][0] * scale;
  const py = (i: number) => y - pts[i][1] * scale;
  ctx.lineJoin = 'round';
  for (const face of FACES) {
    const n = faceNormal(pts, face);
    if (n[2] <= 0) continue;
    const light = 0.5 + 0.55 * Math.max(0, n[0] * -0.35 + n[1] * 0.6 + n[2] * 0.72);
    ctx.beginPath();
    face.forEach((i, k) => (k ? ctx.lineTo(px(i), py(i)) : ctx.moveTo(px(i), py(i))));
    ctx.closePath();
    ctx.fillStyle = rgb(colour, light, glass ? 0.3 * alpha : alpha);
    ctx.fill();
    if (!glass) {
      ctx.strokeStyle = `rgba(29,11,51,${0.75 * alpha})`;
      ctx.lineWidth = 0.75;
      ctx.stroke();
    }
  }
  if (glass) {
    ctx.strokeStyle = rgb(colour, 1.05, 0.95);
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    for (const [i, j] of EDGES) {
      ctx.moveTo(px(i), py(i));
      ctx.lineTo(px(j), py(j));
    }
    ctx.stroke();
  }
  return { px, py };
}

function fit(canvas: HTMLCanvasElement) {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const w = canvas.clientWidth;
  const h = canvas.clientHeight;
  if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
  }
  const ctx = canvas.getContext('2d')!;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);
  return { ctx, w, h };
}

const ease = (t: number) => 1 - Math.pow(1 - t, 3);

export function PolymorphAtlas() {
  const [view, setView] = useState<View>('compound');
  const [selected, setSelected] = useState(START);
  const plotRef = useRef<HTMLCanvasElement>(null);
  const cellRef = useRef<HTMLCanvasElement>(null);

  // Everything the draw loop needs, kept out of React state.
  const s = useRef({
    view: 'compound' as View, selected: START,
    yaw: 0.62, pitch: 0.42, spin: 0.62,
    pos: [] as [number, number][], from: [] as [number, number][], to: [] as [number, number][],
    moveStart: -1, intro: -1, raf: 0, visible: true, still: false,
    drag: null as null | { x: number; y: number; moved: boolean },
  }).current;

  const draw = useCallback((now: number) => {
    s.raf = 0;
    const plot = plotRef.current;
    const cell = cellRef.current;
    if (!plot || !cell) return;
    let again = false;

    const { ctx, w, h } = fit(plot);
    let settle = 1;
    if (s.intro >= 0) {
      settle = ease(Math.min(1, (now - s.intro) / 1500));
      if (settle < 1) again = true;
      else s.intro = -1;
    }
    if (s.moveStart >= 0) {
      const t = ease(Math.min(1, (now - s.moveStart) / 750));
      s.pos = s.to.map(([x, y], i) => [
        s.from[i][0] + (x - s.from[i][0]) * t, s.from[i][1] + (y - s.from[i][1]) * t,
      ]);
      if (t < 1) again = true;
      else s.moveStart = -1;
    }

    // Grid.
    const f = frameFor(s.view, w, h);
    ctx.strokeStyle = '#46305f';
    ctx.lineWidth = 1;
    ctx.beginPath();
    if (s.view === 'compound') {
      for (const e of E_TICKS) {
        const x = Math.round(f.l + (e / E_MAX) * (f.r - f.l)) + 0.5;
        ctx.moveTo(x, f.t);
        ctx.lineTo(x, f.b + 8);
      }
    } else {
      for (const e of E_TICKS) {
        const y = Math.round(f.b - (e / E_MAX) * (f.b - f.t)) + 0.5;
        ctx.moveTo(f.l - 8, y);
        ctx.lineTo(f.r, y);
      }
    }
    ctx.stroke();

    const scale = Math.max(1.25, Math.min(2.1, w / 390));
    const order = POLYMORPHS.map((_, i) => i).filter((i) => i !== s.selected);
    order.push(s.selected);
    for (const i of order) {
      const [x, y] = s.pos[i];
      const on = i === s.selected;
      const turn = (1 - settle) * (2.4 + (i % 7) * 0.5) * (i % 2 ? 1 : -1);
      if (on) {
        ctx.beginPath();
        ctx.arc(x, y, 21, 0, Math.PI * 2);
        ctx.fillStyle = '#1d0b33';
        ctx.fill();
        ctx.strokeStyle = '#f5effb';
        ctx.lineWidth = 1.5;
        ctx.stroke();
      }
      drawCell(ctx, CORNERS[i], COLOURS[i], x, y, scale, s.yaw + turn, s.pitch + turn * 0.4, 0.94);
    }

    // Inspector: one cell, large, turning slowly unless motion is reduced.
    const c = fit(cell);
    if (!s.still && !s.drag) {
      s.spin += 0.0045;
      again = true;
    }
    const corners = CORNERS[s.selected];
    const reach = Math.max(...corners.map((v) => Math.hypot(...v)));
    const k = Math.min(c.w, c.h) * 0.43 / reach;
    const { px, py } = drawCell(
      c.ctx, corners, COLOURS[s.selected], c.w / 2, c.h / 2, k, s.spin, s.pitch, 1, true,
    );
    c.ctx.font = '600 15px "Archivo Variable", sans-serif';
    c.ctx.fillStyle = '#f5effb';
    c.ctx.textAlign = 'center';
    c.ctx.textBaseline = 'middle';
    const placed: [number, number][] = [];
    (['a', 'b', 'c'] as const).forEach((name, axis) => {
      // Of the four parallel edges, label the one furthest from the middle.
      const [mx, my, d] = EDGES.filter(([i, j]) => j - i === 1 << axis)
        .map(([i, j]) => {
          const [ex, ey] = [(px(i) + px(j)) / 2, (py(i) + py(j)) / 2];
          return [ex, ey, Math.hypot(ex - c.w / 2, ey - c.h / 2) + (ey > c.h / 2 ? 2 : 0)];
        })
        .reduce((m, e) => (e[2] > m[2] ? e : m));
      const lx = mx + ((mx - c.w / 2) / (d || 1)) * 14;
      let ly = my + ((my - c.h / 2) / (d || 1)) * 14;
      // Seen end-on, two edges can share a midpoint; keep their labels apart.
      for (const [ox, oy] of placed) if (Math.hypot(lx - ox, ly - oy) < 16) ly = oy + 17;
      placed.push([lx, ly]);
      c.ctx.fillText(name, lx, ly);
    });

    if (again && s.visible) s.raf = requestAnimationFrame(draw);
  }, [s]);

  const wake = useCallback(() => {
    if (!s.raf) s.raf = requestAnimationFrame(draw);
  }, [draw, s]);

  useEffect(() => {
    const plot = plotRef.current!;
    s.still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const place = () => {
      s.pos = layout(s.view, plot.clientWidth, plot.clientHeight);
      s.moveStart = -1;
      wake();
    };
    place();
    if (!s.still) s.intro = performance.now();
    const ro = new ResizeObserver(place);
    ro.observe(plot);
    const io = new IntersectionObserver(([e]) => {
      s.visible = e.isIntersecting;
      if (s.visible) wake();
    });
    io.observe(plot.parentElement!.parentElement!);
    document.fonts?.ready.then(wake);
    return () => {
      ro.disconnect();
      io.disconnect();
      cancelAnimationFrame(s.raf);
      s.raf = 0;
    };
  }, [s, wake]);

  const pick = (i: number) => {
    s.selected = i;
    setSelected(i);
    wake();
  };

  const changeView = (next: View) => {
    const plot = plotRef.current!;
    s.view = next;
    s.from = s.pos;
    s.to = layout(next, plot.clientWidth, plot.clientHeight);
    if (s.still) s.pos = s.to;
    else s.moveStart = performance.now();
    setView(next);
    wake();
  };

  const step = (d: number) => pick(ORDER[(ORDER.indexOf(s.selected) + d + N) % N]);

  const nearest = (e: ReactPointerEvent) => {
    const r = plotRef.current!.getBoundingClientRect();
    const [x, y] = [e.clientX - r.left, e.clientY - r.top];
    let best = -1;
    let dist = 30;
    s.pos.forEach(([a, b], i) => {
      const d = Math.hypot(a - x, b - y);
      if (d < dist) {
        dist = d;
        best = i;
      }
    });
    return best;
  };

  const dragBy = (e: ReactPointerEvent) => {
    if (!s.drag) return;
    const [dx, dy] = [e.clientX - s.drag.x, e.clientY - s.drag.y];
    if (!s.drag.moved && Math.hypot(dx, dy) < 5) return;
    s.drag = { x: e.clientX, y: e.clientY, moved: true };
    s.yaw += dx * 0.008;
    s.spin += dx * 0.008;
    s.pitch = Math.max(-1.2, Math.min(1.2, s.pitch + dy * 0.008));
    wake();
  };

  const startDrag = (e: ReactPointerEvent) => {
    s.drag = { x: e.clientX, y: e.clientY, moved: false };
    e.currentTarget.setPointerCapture(e.pointerId);
  };
  const endDrag = () => {
    s.drag = null;
    wake();
  };

  const onKey = (e: KeyboardEvent) => {
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') step(1);
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') step(-1);
    else return;
    e.preventDefault();
  };

  const p = POLYMORPHS[selected];
  const facts = useMemo(
    () => [
      ['Relative energy', `${p.energy.toFixed(2)} kJ/mol`],
      ['a, b, c', `${p.cell.slice(0, 3).map((v) => v.toFixed(2)).join(', ')} Å`],
      ['α, β, γ', `${p.cell.slice(3).map((v) => v.toFixed(1)).join(', ')}°`],
      ['Density', `${p.density.toFixed(3)} g/cm³`],
    ],
    [p],
  );

  const pctX = (v: number) => `calc(var(--gutter) + (100% - var(--gutter) - 14px) * ${v / E_MAX})`;

  return (
    <figure>
      <div className="flex flex-wrap items-end justify-between gap-4 mb-5">
        <div className="seg" role="group" aria-label="Arrange the crystals">
          <button type="button" aria-pressed={view === 'compound'} onClick={() => changeView('compound')}>
            By compound
          </button>
          <button type="button" aria-pressed={view === 'density'} onClick={() => changeView('density')}>
            Energy against density
          </button>
        </div>
        <p className="text-sm text-field-muted">Point at a crystal to read it. Drag to turn them all.</p>
      </div>

      <div className="grid lg:grid-cols-[minmax(0,1fr)_20rem] gap-8 lg:gap-12">
        <div
          className="relative h-[30rem] outline-offset-8 @container"
          tabIndex={0}
          role="group"
          aria-label="Map of 65 crystal structures. Use the arrow keys to move between them."
          onKeyDown={onKey}
        >
          <canvas
            ref={plotRef}
            className="absolute inset-0 w-full h-full touch-pan-y cursor-grab active:cursor-grabbing"
            onPointerDown={startDrag}
            onPointerMove={(e) => {
              if (s.drag) return dragBy(e);
              if (e.pointerType !== 'mouse') return;
              const i = nearest(e);
              if (i >= 0 && i !== s.selected) pick(i);
            }}
            onPointerUp={(e) => {
              if (s.drag && !s.drag.moved) {
                const i = nearest(e);
                if (i >= 0) pick(i);
              }
              endDrag();
            }}
            onPointerCancel={endDrag}
          />
          <div className="pointer-events-none absolute inset-0 text-sm text-field-muted [--gutter:126px] @min-[520px]:[--gutter:136px]" aria-hidden="true">
            {view === 'compound' ? (
              <>
                {COMPOUNDS.map((c, k) => (
                  <span
                    key={c}
                    className={`absolute left-0 whitespace-nowrap ${c === p.compound ? 'text-field-fg font-semibold' : ''}`}
                    style={{ top: `calc((100% - 40px) * ${(k + 0.64) / COMPOUNDS.length} - 0.75em)` }}
                  >
                    {c}
                  </span>
                ))}
                {E_TICKS.map((e) => (
                  <span key={e} className="absolute bottom-0 -translate-x-1/2 tabular-nums" style={{ left: pctX(e) }}>
                    {e}
                  </span>
                ))}
              </>
            ) : (
              <>
                {E_TICKS.map((e) => (
                  <span
                    key={e}
                    className="absolute left-0 w-9 text-right tabular-nums"
                    style={{ bottom: `calc(52px + (100% - 78px) * ${e / E_MAX} - 0.75em)` }}
                  >
                    {e}
                  </span>
                ))}
                {RHO_TICKS.map((r) => (
                  <span
                    key={r}
                    className="absolute bottom-5 -translate-x-1/2 tabular-nums"
                    style={{ left: `calc(52px + (100% - 74px) * ${(r - RHO_MIN) / (RHO_MAX - RHO_MIN)})` }}
                  >
                    {r.toFixed(1)}
                  </span>
                ))}
                <span className="absolute left-0 -top-1">Relative energy (kJ/mol)</span>
                <span className="absolute bottom-0 -mb-1 right-[22px]">Density (g/cm³)</span>
              </>
            )}
          </div>
          {view === 'compound' && (
            <p className="absolute top-full mt-1 right-0 text-right text-sm text-field-muted" aria-hidden="true">
              Lattice energy above the most stable form (kJ/mol)
            </p>
          )}
        </div>

        <div className="mt-8 lg:mt-0 grid sm:grid-cols-2 lg:grid-cols-1 gap-x-8">
          <canvas
            ref={cellRef}
            className="w-full h-56 touch-pan-y cursor-grab active:cursor-grabbing"
            onPointerDown={startDrag}
            onPointerMove={dragBy}
            onPointerUp={endDrag}
            onPointerCancel={endDrag}
            aria-hidden="true"
          />
          <div>
            <div className="flex items-center justify-between gap-3">
              <div aria-live="polite">
                <p className="text-xl font-semibold leading-tight">{p.compound}</p>
                <p className="text-sm text-field-muted">CSD refcode {p.refcode}</p>
              </div>
              <div className="flex">
                <button type="button" className="p-2.5 text-field-muted hover:text-field-fg" onClick={() => step(-1)} aria-label="Previous crystal">
                  <ChevronLeft className="w-5 h-5" />
                </button>
                <button type="button" className="p-2.5 text-field-muted hover:text-field-fg" onClick={() => step(1)} aria-label="Next crystal">
                  <ChevronRight className="w-5 h-5" />
                </button>
              </div>
            </div>
            <dl className="mt-3 text-sm">
              {facts.map(([k, v]) => (
                <div key={k} className="flex justify-between gap-4 py-1.5 border-t border-field-line">
                  <dt className="text-field-muted">{k}</dt>
                  <dd className="tabular-nums text-right whitespace-nowrap">{v}</dd>
                </div>
              ))}
            </dl>
          </div>
        </div>
      </div>

      <figcaption className="mt-14 lg:mt-12 flex flex-col sm:flex-row sm:items-center gap-x-8 gap-y-3 text-sm text-field-muted">
        <span className="flex items-center gap-2 shrink-0 tabular-nums">
          0
          <span className="block w-28 h-2.5 rounded-sm" style={{ background: RAMP_CSS }} />
          {MAX_ENERGY.toFixed(1)} kJ/mol
        </span>
        <span>
          Unit cells of 65 polymorphs of nine compounds, drawn to a common scale and coloured by relative
          energy. PBE-D4 data from{' '}
          <a className="link" href="/publications/molcryst-mlips-2026">
            MolCryst-MLIPs, Table S3
          </a>
          .
        </span>
      </figcaption>
    </figure>
  );
}
