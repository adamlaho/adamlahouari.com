/** Geometry and colour shared by the unit-cell figures and the preview images. */

export type Vec3 = [number, number, number];
export type Mat3 = [Vec3, Vec3, Vec3];

const RAD = Math.PI / 180;

/** Lattice vectors (rows) from cell lengths in angstrom and angles in degrees. */
export function cellVectors([a, b, c, al, be, ga]: readonly number[]): Mat3 {
  const [ca, cb, cg, sg] = [
    Math.cos(al * RAD), Math.cos(be * RAD), Math.cos(ga * RAD), Math.sin(ga * RAD),
  ];
  const cx = c * cb;
  const cy = (c * (ca - cb * cg)) / sg;
  return [
    [a, 0, 0],
    [b * cg, b * sg, 0],
    [cx, cy, Math.sqrt(Math.max(0, c * c - cx * cx - cy * cy))],
  ];
}

/** Rotation by `yaw` about the vertical axis, then `pitch` about the horizontal one. */
export function rotation(yaw: number, pitch: number): Mat3 {
  const [cy, sy, cp, sp] = [Math.cos(yaw), Math.sin(yaw), Math.cos(pitch), Math.sin(pitch)];
  return [
    [cy, 0, sy],
    [sp * sy, cp, -sp * cy],
    [-cp * sy, sp, cp * cy],
  ];
}

export function apply(m: Mat3, v: Vec3): Vec3 {
  return [
    m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
    m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
    m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2],
  ];
}

/** Corner i has bit 0 set for +a, bit 1 for +b, bit 2 for +c. */
export function cellCorners(vectors: Mat3): Vec3[] {
  return Array.from({ length: 8 }, (_, i) => {
    const s = [i & 1 ? 0.5 : -0.5, i & 2 ? 0.5 : -0.5, i & 4 ? 0.5 : -0.5];
    return [0, 1, 2].map(
      (k) => s[0] * vectors[0][k] + s[1] * vectors[1][k] + s[2] * vectors[2][k],
    ) as Vec3;
  });
}

export const FACES = [
  [0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3],
] as const;

export const EDGES = [
  [0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7],
] as const;

/** Outward normal of a projected face, already in view space. */
export function faceNormal(pts: Vec3[], face: readonly number[]): Vec3 {
  const [p, q, r] = [pts[face[0]], pts[face[1]], pts[face[3]]];
  const u = [q[0] - p[0], q[1] - p[1], q[2] - p[2]];
  const v = [r[0] - p[0], r[1] - p[1], r[2] - p[2]];
  let n: Vec3 = [
    u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0],
  ];
  const len = Math.hypot(...n) || 1;
  const centre = face.reduce((s, i) => s + pts[i][0] * n[0] + pts[i][1] * n[1] + pts[i][2] * n[2], 0);
  const sign = centre < 0 ? -1 : 1;
  n = [(sign * n[0]) / len, (sign * n[1]) / len, (sign * n[2]) / len];
  return n;
}

/**
 * First-order interference colours, in the order they appear on a
 * Michel-Levy chart, lightened to read on the violet field.
 */
const RAMP: [number, Vec3][] = [
  [0, [250, 241, 205]],
  [0.2, [246, 205, 78]],
  [0.42, [242, 143, 66]],
  [0.64, [226, 76, 128]],
  [0.82, [174, 116, 240]],
  [1, [96, 178, 246]],
];

export function interferenceColour(t: number): Vec3 {
  const x = Math.min(1, Math.max(0, t));
  for (let i = 1; i < RAMP.length; i++) {
    const [x1, c1] = RAMP[i];
    const [x0, c0] = RAMP[i - 1];
    if (x <= x1) {
      const f = (x - x0) / (x1 - x0);
      return c0.map((v, k) => Math.round(v + (c1[k] - v) * f)) as Vec3;
    }
  }
  return RAMP[RAMP.length - 1][1];
}

export const rgb = (c: Vec3, k = 1, a = 1) =>
  `rgba(${c.map((v) => Math.round(Math.min(255, v * k))).join(',')},${a})`;

export const RAMP_CSS = `linear-gradient(90deg, ${RAMP.map(
  ([t, c]) => `${rgb(c)} ${t * 100}%`,
).join(', ')})`;
