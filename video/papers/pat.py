"""Crystal walls seen exactly along a lattice direction, one full period deep: the picture is a true projection of the crystal."""
from clay import *
import csd
DIR = dict(II=((0, 1, 0), 'a'), III=((1, 0, 0), 'b'), IV=((1, 0, 0), 'b'), VI=((1, 0, 0), 'b'), VII=((1, 0, 0), 'b'), VIII=((1, 0, 0), 'b'), IX=((0, 0, 1), 'b'))
def frame(name, d=None, up=None):
    cell = csd.crystal(name)[0]; a, b = DIR.get(name, (None, None)); v = np.array(d or a)@cell; L = np.linalg.norm(v); v = v/L; u = cell['abc'.index(up or b)]; u = u-(u@v)*v; u = u/np.linalg.norm(u); return np.array([np.cross(v, u), v, u]), L
def wall(name, wx, wz, parent=None, r=.6, cols=(VIO, COR), d=None, up=None):
    cell, mols = csd.crystal(name); R, L = frame(name, d, up); o = np.mean([x.mean(0) for _, x in mols], 0); res = []; K = 9
    for i in np.ndindex(2*K+1, 2*K+1, 2*K+1):
        t = (np.array(i)-K)@cell
        for e, x in mols:
            y = (R@(x+t-o).T).T; c = y.mean(0)
            if abs(c[0]) > wx or abs(c[2]) > wz or not -L/2 <= c[1] < L/2: continue
            n = np.linalg.svd(y-c)[2][2]; col = cols[int(n[0]*n[2] > 0)]; res.append((tile(e, y, parent, col, r, hyd=False), c, col, e, y))
    return res
if __name__ == '__main__':
    for k, (n, d, u) in enumerate((('II', None, None), ('II', (1, 0, -2), 'b'), ('III', None, None), ('IV', None, None), ('VI', None, None), ('VII', None, None), ('VIII', None, None), ('VIII', (2, 0, 1), 'b'), ('IX', None, None), ('IX', (1, 0, 0), 'b'))):
        studio(560, 322, 4, '#f7f4ff'); soft(1.5); m = wall(n, 21, 13, d=d, up=u); look((0, -60, 0), (0, 0, 0), 50); c = mol.S.camera.data; c.type = 'ORTHO'; c.ortho_scale = 34; mol.S.render.filepath = f'/home/claude/film/t/p{k}.jpg'; bpy.ops.render.render(write_still=True); print(n, d, len(m), flush=True)
