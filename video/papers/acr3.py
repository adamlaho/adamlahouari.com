import os; os.environ['VID'] = 'acr3'
from clay import *
import json, pat, csd
from pilot import film as _film, say, SH, back
from acr import flat_
import pilot; os.environ['VID'] = 'acr3'
W, H, N = int(os.environ.get('W', 648)), int(os.environ.get('HH', 1152)), int(os.environ.get('N', 6)); rng = np.random.default_rng(4); INK = '#20104a'
film = _film; hide = lambda e, h: [setattr(c, 'hide_render', h) for c in e.children]
def ortho(sc): look((0, -60, 0), (0, 0, 0), 50); c = mol.S.camera.data; c.type = 'ORTHO'; c.ortho_scale = sc
el, x_, v_ = flat_(); Y = x_@v_.T; Y = Y[:, [0, 2, 1]]; NI = int(np.argmax(el == 'N')); Y[:, 2] *= -1 if Y[NI, 2] < 0 else 1
def one():
    studio(W, H, N); soft(.8); G = empty(); tile(el, Y, G, VIO, .5, {NI: '#ffffff'}); t2 = say('one', 'It is small')
    def step(t): k = ease((t-t2)/1.3); G.rotation_euler = (.3-1.62*k+.1*math.sin(t), .1*(1-k), -.75+.5*t*(1-.6*k)); s = max(.01, back(t/.5)); G.scale = (s,)*3; look((0, -30, 4+3*k), (0, 0, 0), 50)
    film('one', step)
def drop(ms, order, t, t0, span, seed=0, far=(0, 0, 16)):
    """Tiles fall into place, one after the other."""
    n = len(ms)
    for r, i in enumerate(order):
        m = ms[i]; k = (t-t0-r*span/n)/.42; hide(m[0], k <= 0)
        if k <= 0: continue
        q = back(k); h = m[1]; m[0].location = tuple(h+np.array(far)*(1-out(k))); m[0].rotation_euler = (0, 1.6*(1-q), 0)
def walls():
    for n in csd.FILES:
        studio(640, 372, N, '#f7f4ff'); soft(1.5); ms = pat.wall(n, 19, 12); ortho(31); o = np.argsort([m[1][0]+rng.normal(0, 3) for m in ms]); SH['w_'+n] = dict(t0=0, t1=1.55); film('w_'+n, lambda t: drop(ms, o, t, -.05, 1.0, far=(0, 0, 12)))
def viii():
    studio(W, H, N); soft(1.5); ms = pat.wall('VIII', 15, 21); ortho(42); o = np.argsort([m[1][2]+rng.normal(0, 3) for m in ms]); C = mol.S.camera; t2 = say('viii', 'We grew')
    def step(t): drop(ms, o, t, t2-.25, 1.3, far=(0, 0, 30)); C.data.ortho_scale = 42-2.2*ease(t/5.5)
    film('viii', step)
def heat():
    """Form III, molecules rattling about their sites: rigid-body motion whose size grows like sqrt(T). An illustration, not a trajectory."""
    studio(W, H, N); soft(1.3); ms = pat.wall('III', 12, 18); ortho(36); t0 = say('heat', 'We sim'); t1 = say('heat', 'and we'); nn = len(ms); f = rng.uniform(5, 11, (nn, 6, 2)); p = rng.uniform(0, 6.28, (nn, 6, 2))
    def step(t):
        T = 250+100*ease((t-t0-.2)/(t1-t0+.6)); a = math.sqrt(T/300)*(.35+.65*((T-250)/100)); C = mol.S.camera.data; C.ortho_scale = 36
        for i, m in enumerate(ms): q = np.sin(f[i]*t+p[i]).sum(1)/1.0; m[0].location = tuple(m[1]+.24*a*q[:3]); m[0].rotation_euler = tuple(.085*a*q[3:])
    film('heat', step)
def snap():
    """One cell of Form II: the tiles try orientations, then lock onto the directions of the crystal."""
    studio(W, H, N); soft(1.); cell, mols = csd.crystal('II'); G = empty(); cen = np.sum(cell, 0)/2; bx = material('ln', INK, .5); fr = [f@cell-cen for f in np.array(list(np.ndindex(2, 2, 2)))]
    for i in range(8):
        for k in range(3):
            j = i ^ (1 << k)
            if j > i: stick(fr[i], fr[j], .09, bx, G)
    ms = []
    for e, x in mols:
        c = np.linalg.solve(cell.T, x.mean(0)); x = x-np.floor(c)@cell-cen; n = np.linalg.svd(x-x.mean(0))[2][2]; ms.append((tile(e, x, G, VIO if n[1]*n[0] > 0 else COR, .46, hyd=False), x.mean(0)))
    R = rng.uniform(-2.4, 2.4, (len(ms), 5, 3)); t2 = say('snap', 'uses geo')
    def step(t):
        for i, (m, h) in enumerate(ms):
            u = min(3.999, max(0, t/t2*4)); a = int(u); f = ease((u-a)*1.6); A_, B_ = R[i, a], (R[i, a+1] if a < 3 else np.zeros(3)); m.rotation_euler = tuple(A_*(1-f)+B_*f if t < t2 else np.zeros(3))
            s = 1+.12*max(0, 1-abs(t-t2-.1)/.2); m.scale = (s,)*3
        G.rotation_euler = (.2, 0, .3+.05*t); look((0, -41, 8), (0, 0, 0), 50)
    film('snap', step)
def two():
    studio(W, H, N); soft(.9); e2 = el.copy(); e2[NI] = 'C'; d = Y[NI]-Y[el == 'C'].mean(0); y2 = np.vstack([Y, Y[NI]+1.09*d/np.linalg.norm(d)]); e2 = np.append(e2, 'H'); A_, B_ = empty(None, (0, 0, 4.6)), empty(None, (0, 0, -6.4)); tile(el, Y, A_, VIO, .5, {NI: '#ffffff'}); q = tile(e2, y2, B_, YEL, .5, {NI: '#ff3d6e', len(e2)-1: '#ff3d6e'}); t2 = say('two', 'Take')
    def step(t):
        for k, G in enumerate((A_, B_)): G.rotation_euler = (.25+.06*math.sin(t+k), .05, -.3+.12*math.sin(.9*t))
        s = back((t-t2)/.5); B_.scale = (max(.001, s),)*3; hide(q, s <= 0); look((0, -38, 2.5), (0, 0, 0), 50)
    film('two', step)
def guest():
    studio(W, H, N); soft(1.5); ms = pat.wall('II', 14, 21, r=.62); ortho(42); t0 = say('guest', 'Mix'); pk = [min(range(len(ms)), key=lambda i: np.linalg.norm(ms[i][1]-np.array(g))) for g in ([-5, -4, 6], [5, -4, -5])]; new = [tile(ms[i][3], ms[i][4], None, YEL, .62, hyd=False) for i in pk]
    def step(t):
        for g, (i, m) in enumerate(zip(pk, new)): k = out((t-.15-g*.35)/.8); h = ms[i][1]; m.location = tuple(h+np.array([(-1)**(g+1)*20, -8, 6])*(1-k)); m.rotation_euler = (0, 3*(1-k), 0); hide(ms[i][0], k > .72); s = 1+.25*max(0, 1-abs(t-1.1-g*.3)/.3); m.scale = (s,)*3
        mol.S.camera.data.ortho_scale = 42-2*ease(t/3)
    film('guest', step)
ALL = dict(one=one, walls=walls, viii=viii, snap=snap, heat=heat, two=two, guest=guest)
if __name__ == '__main__':
    for n in (ALL if sys.argv[1] == 'all' else sys.argv[1].split(',')): ALL[n]()
