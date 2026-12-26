"""One picture per predicted crystal, seen along a lattice direction, one full period deep."""
import sys, pat; from pat import *
import cspread
S = cspread.load(); Q = {k: cspread.mols(s) for k, s in S.items()}; csd.crystal = lambda n: (S[n]['cell'], Q[n])
def best(n):
    cell = S[n]['cell']; N = np.array([np.linalg.svd(x-x.mean(0))[2][2] for _, x in Q[n]]); c = []
    for i in np.ndindex(3, 3, 3):
        i = np.array(i)-1
        if not i.any() or i[np.nonzero(i)[0][0]] < 0: continue
        t = i@cell; L = np.linalg.norm(t); c.append((np.degrees(np.arcsin(np.abs(N@t)/L)).mean()+1.6*max(0, L-6), tuple(int(v) for v in i), L))
    t = min(c); d = np.array(t[1]); up = 'b' if d[1] == 0 else 'c'; return t[1], up, t[2]
for n in S:
    if n.startswith('exp'): continue
    d, up = pat.DIR[cspread.KN[n]] if n in cspread.KN else best(n)[:2]
    big = [False]+([True] if n == '017-c16' else [])
    for b in big:
        w, h, sc = (1080, 1000, 34) if b else (640, 372, 31); studio(w, h, 12 if b else 7, '#ece6fb' if b else '#f7f4ff'); soft(1.5); m = wall(n, 19, 19 if b else 12, d=d, up=up); look((0, -60, 0), (0, 0, 0), 50); c = mol.S.camera.data; c.type = 'ORTHO'; c.ortho_scale = sc
        mol.S.render.filepath = f'/home/claude/film/acr3/csp/{n}{"_big" if b else ""}.jpg'; bpy.ops.render.render(write_still=True); print('OK', n, d, len(m), flush=True)
