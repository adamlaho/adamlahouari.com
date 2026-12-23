import { ImageResponse } from 'next/og';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { COMPOUNDS, MAX_ENERGY, POLYMORPHS } from './polymorphs';
import { FACES, apply, cellCorners, cellVectors, faceNormal, interferenceColour, rgb, rotation } from './crystal';

export const OG_SIZE = { width: 1200, height: 630 };

/** Link-preview image: a title over the same 65 unit cells as the home page. */
export async function ogImage(title: string, sub: string) {
  const [semi, medium] = await Promise.all(
    ['600', '500'].map((w) => readFile(join(process.cwd(), `assets/archivo-latin-${w}-normal.woff`))),
  );
  const m = rotation(0.62, 0.42);
  const polys: { points: string; fill: string }[] = [];
  POLYMORPHS.forEach((p, i) => {
    const row = COMPOUNDS.indexOf(p.compound);
    const x = 70 + (p.energy / MAX_ENERGY) * 1050;
    const y = 372 + row * 26 + ((i % 3) - 1) * 6;
    const pts = cellCorners(cellVectors(p.cell)).map((c) => apply(m, c));
    for (const face of FACES) {
      const n = faceNormal(pts, face);
      if (n[2] <= 0) continue;
      const light = 0.5 + 0.55 * Math.max(0, n[0] * -0.35 + n[1] * 0.6 + n[2] * 0.72);
      polys.push({
        points: face.map((k) => `${(x + pts[k][0] * 2.4).toFixed(1)},${(y - pts[k][1] * 2.4).toFixed(1)}`).join(' '),
        fill: rgb(interferenceColour(p.energy / MAX_ENERGY), light),
      });
    }
  });
  const long = title.length > 70;
  return new ImageResponse(
    (
      <div style={{ width: '100%', height: '100%', display: 'flex', background: '#1d0b33', color: '#f5effb', fontFamily: 'Archivo' }}>
        <svg width="1200" height="630" viewBox="0 0 1200 630" style={{ position: 'absolute', left: 0, top: 0 }}>
          {polys.map((p, i) => <polygon key={i} points={p.points} fill={p.fill} stroke="#1d0b33" strokeWidth="0.8" />)}
        </svg>
        <div style={{ display: 'flex', flexDirection: 'column', padding: '56px 64px' }}>
          <div style={{ fontSize: long ? 46 : title.length > 30 ? 62 : 92, fontWeight: 600, lineHeight: 1.1, letterSpacing: '-0.02em', maxWidth: 1060 }}>{title}</div>
          <div style={{ fontSize: 30, fontWeight: 500, marginTop: 22, color: '#bcaacf', maxWidth: 1000 }}>{sub}</div>
        </div>
      </div>
    ),
    {
      ...OG_SIZE,
      fonts: [
        { name: 'Archivo', data: semi, weight: 600 },
        { name: 'Archivo', data: medium, weight: 500 },
      ],
    },
  );
}
