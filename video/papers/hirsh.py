"""Hirshfeld surfaces (weight 0.5) of every independent molecule, with d_norm, from the crystal structures."""
import numpy as np, sys
from chmpy import StockholderWeight
from chmpy.surface import stockholder_weight_isosurface
from structures import crystal
N = dict(H=1, C=6, N=7, O=8)
def surface(name, m=0, sep=.13):
    cell, mols = crystal(name); el, x = mols[m]; E, X = [], []
    for i in np.ndindex(5, 5, 7):
        for k, (e, p) in enumerate(mols):
            q = p+(np.array(i)-[2, 2, 3])@cell
            if k == m and i == (2, 2, 3): continue
            keep = np.linalg.norm(q[:, None]-x[None], axis=2).min(1) < 9
            E += [N[a] for a in e[keep]]; X.append(q[keep])
    s = StockholderWeight.from_arrays(np.array([N[a] for a in el]), x, np.array(E), np.vstack(X))
    iso = stockholder_weight_isosurface(s, sep=sep); p = iso.vertex_prop
    return iso.vertices, iso.faces, iso.normals, {k: np.asarray(v) for k, v in p.items()}
if __name__ == '__main__':
    for n in sys.argv[1:]:
        for m in range({'RESORA03': 1, 'RESORA08': 1, 'II': 1, 'IV': 1, 'VIII': 1}[n]):
            v, f, nn, p = surface(n, m); d = p['d_norm']; t = v[f]; vol = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum()/6
            cell, mols = crystal(n); print(n, len(v), len(f), list(p), 'd_norm %.2f..%.2f' % (d.min(), d.max()), 'volume %.1f, per molecule in the cell %.1f' % (abs(vol), np.linalg.det(cell)/len(mols)))
            np.savez(f'hs_{n}_{m}.npz', v=v, f=f, d=d, n=nn)
