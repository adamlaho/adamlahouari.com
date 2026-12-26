"""The 15 CrystalMath structures and 7 experimental ones, fully relaxed with the MolCryst model (files from Adam)."""
import re, numpy as np
KN = {'071-c98': 'II', '024-c10': 'III', '000-c16': 'IV', '010-c25': 'VI', '102-c35': 'VII', '000-c13': 'VIII', '000-c90': 'IX'}
def load(path='/home/claude/film/csp/batch_cell_opt.xyz'):
    L = open(path).read().splitlines(); i = 0; out = {}
    while i < len(L):
        n = int(L[i]); h = L[i+1]; g = lambda k: re.search(k+r'=("[^"]*"|\S+)', h).group(1).strip('"'); rows = [l.split()[:4] for l in L[i+2:i+2+n]]; src = g('source_file'); m = re.search(r'struct_(\d+)_cell(\d+)', src)
        name = f'{int(m[1]):03d}-c{m[2]}' if m else 'exp '+re.sub('(?i)form', '', src); out[name] = dict(cell=np.array(g('Lattice').split(), float).reshape(3, 3), el=np.array([r[0] for r in rows]), x=np.array([r[1:] for r in rows], float), e=float(g('mace_energy')), z=n//23, sg=g('spacegroup')); i += n+2
    return out
def mols(s):
    cell, el, x = s['cell'], s['el'], s['x']; R = dict(H=.31, C=.76, N=.71); r = np.array([R[e] for e in el]); inv = np.linalg.inv(cell); d = x[:, None]-x[None]; v = d-np.round(d@inv)@cell; D = np.linalg.norm(v, axis=2); B = (D < 1.22*(r[:, None]+r[None])) & (D > .1); seen = set(); res = []
    for a in range(len(el)):
        if a in seen: continue
        pos = {a: x[a]}; q = [a]; seen.add(a)
        while q:
            i = q.pop()
            for j in np.where(B[i])[0]:
                if j not in seen: seen.add(j); pos[j] = pos[i]-v[i, j]; q.append(j)
        k = sorted(pos); p = np.array([pos[i] for i in k]); res.append((el[k], p-np.floor(p.mean(0)@inv)@cell))
    return res
def finger(s, rc=14):
    """Fingerprint that ignores the choice of cell: sorted centre distances with the angle between ring normals, per molecule."""
    m = mols(s); c = np.array([p.mean(0) for _, p in m]); n = np.array([np.linalg.svd(p-p.mean(0))[2][2] for _, p in m]); f = []
    for a in range(len(m)):
        v = [];
        for t in np.ndindex(9, 9, 9):
            T = (np.array(t)-4)@s['cell']
            for b in range(len(m)):
                d = np.linalg.norm(c[b]+T-c[a])
                if .1 < d < rc: v.append((d, np.degrees(np.arccos(min(1, abs(n[a]@n[b]))))))
        v = np.array(sorted(v)); f.append(np.concatenate([v[:30, 0], np.sort(v[:30, 1])/10]))
    return np.mean(f, 0)
if __name__ == '__main__':
    S = load(); e0 = min(s['e']/s['z'] for s in S.values()); K = 96.485; P = {k: finger(s) for k, s in S.items()}; E = [k for k in S if k.startswith('exp')]
    for k in sorted(S, key=lambda k: S[k]['e']/S[k]['z']):
        s = S[k]; rho = s['z']*179.22/.60221/abs(np.linalg.det(s['cell'])); near = sorted((round(float(np.sqrt(np.mean((P[k]-P[q])**2))), 2), q) for q in S if q != k)[:2]; print(f"{k:9s} {s['sg']:9s} Z={s['z']:2d} mol={len(mols(s))} dE={K*(s['e']/s['z']-e0):5.2f} rho={rho:.3f} nearest {near}", KN.get(k, ''))
