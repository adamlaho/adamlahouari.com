"""Experimental crystals of acridine: the CSD entries used in the paper (Table S1), read from the reference folder of M. Kilgour's public E2EMolMats repository."""
import numpy as np, os
D = '/home/claude/influencefunctional/e2emolmats/crystals_reference/acridine/'; FILES = dict(II=2, III=3, IV=4, VI=6, VII=7, VIII=8, IX=9)
def crystal(name):
    S = np.zeros((3, 3)); el, x = [], []
    for l in open(D+f'Form{FILES[name]}.pdb'):
        if l[:5] == 'SCALE': S[int(l[5])-1] = [float(l[10+10*k:20+10*k]) for k in range(3)]
        if l[:6] in ('ATOM  ', 'HETATM'): el.append(l[76:78].strip().capitalize() or l[12:16].strip()[0]); x.append([float(l[30+8*k:38+8*k]) for k in range(3)])
    cell = np.linalg.inv(S).T; el = np.array(el); x = np.array(x); R = dict(H=.31, C=.76, N=.71); r = np.array([R[e] for e in el]); inv = np.linalg.inv(cell)
    d = x[:, None]-x[None]; f = np.round(d@inv); v = d-f@cell; L = np.linalg.norm(v, axis=2); B = (L < 1.22*(r[:, None]+r[None])) & (L > .1); seen = set(); mols = []
    for s in range(len(el)):
        if s in seen: continue
        pos = {s: x[s]}; q = [s]; seen.add(s)
        while q:
            i = q.pop()
            for j in np.where(B[i])[0]:
                if j not in seen: seen.add(j); pos[j] = pos[i]-v[i, j]; q.append(j)
        k = sorted(pos); p = np.array([pos[i] for i in k]); c = np.floor(p.mean(0)@inv); mols.append((el[k], p-c@cell))
    return cell, mols
if __name__ == '__main__':
    from scipy.spatial import cKDTree
    for n in FILES:
        cell, m = crystal(n); M = sum({'H': 1.008, 'C': 12.011, 'N': 14.007}[a] for e, _ in m for a in e); P = []; own = []
        for q, i in enumerate(np.ndindex(3, 3, 3)):
            for k, (e, p) in enumerate(m): P.append(p+(np.array(i)-1)@cell); own += [q*len(m)+k]*len(p)
        P = np.vstack(P); own = np.array(own); a = np.vstack([p for _, p in m]); ia = np.repeat(np.arange(len(m))+13*len(m), 23); d, j = cKDTree(P).query(a, k=40); d = np.where(own[j] == ia[:, None], 99, d)
        ab = np.linalg.norm(cell, axis=1); print(n, 'Z', len(m), 'atoms', {(len(e), ''.join(sorted(set(e)))) for e, _ in m}, 'density %.3f' % (M/.60221/abs(np.linalg.det(cell))), 'closest contact %.2f' % d.min(), 'planarity', round(max(np.linalg.svd(p-p.mean(0))[1][2] for _, p in m), 2), ab.round(2))
