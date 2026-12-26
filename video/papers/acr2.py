import os; os.environ['VID'] = 'acr2'
from clay import *
import json
from pilot import film as _film, say, SH, back
from acr import flat_
import pilot; os.environ['VID'] = 'acr2'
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
    p0 = [say('walls', 'Lay'), say('walls', 'in diff'), say('walls', 'and you')]
    for j, (n, sc, dep) in enumerate((('II', 34, 6.6), ('IV', 38, 3.2), ('VIII', 36, 4.5))):
        studio(864, 298, N, '#f7f4ff'); soft(1.5); ms = wall(n, sc/2+3, sc*.17+4, dep, r=.62); ortho(sc); o = np.argsort([m[1][0]+rng.normal(0, 3) for m in ms])
        SH['w_'+n] = dict(t0=0, t1=2.0); film('w_'+n, lambda t: drop(ms, o, t, 0, 1.15, far=(0, 0, 12)))
def viii():
    studio(W, H, N); soft(1.5); ms = wall('VIII', 15, 21, 4.5, r=.62); ortho(44); o = np.argsort([m[1][2]+rng.normal(0, 3) for m in ms]); C = mol.S.camera; t2 = say('viii', 'We grew')
    def step(t): drop(ms, o, t, t2-.25, 1.3, far=(0, 0, 30)); C.data.ortho_scale = 44-2.2*ease(t/5.5)
    film('viii', step)
def snap():
    """One cell of Form II: the tiles try orientations, then lock onto the directions of the crystal."""
    studio(W, H, N); soft(1.); cell, mols = crystal('II'); G = empty(); cen = np.sum(cell, 0)/2; bx = material('ln', INK, .5); fr = [f@cell-cen for f in np.array(list(np.ndindex(2, 2, 2)))]
    for i in range(8):
        for k in range(3):
            j = i ^ (1 << k)
            if j > i: stick(fr[i], fr[j], .09, bx, G)
    ms = []
    for e, x in mols:
        c = np.linalg.solve(cell.T, x.mean(0)); x = x-np.floor(c)@cell-cen; n = np.linalg.svd(x-x.mean(0))[2][2]; ms.append((tile(e, x, G, VIO if n[1]*n[0] > 0 else COR, .46, hyd=False), x.mean(0)))
    R = rng.uniform(-2.4, 2.4, (len(ms), 5, 3)); t2 = say('snap', 'only geo')
    def step(t):
        for i, (m, h) in enumerate(ms):
            u = min(3.999, max(0, t/t2*4)); a = int(u); f = ease((u-a)*1.6); A_, B_ = R[i, a], (R[i, a+1] if a < 3 else np.zeros(3)); m.rotation_euler = tuple(A_*(1-f)+B_*f if t < t2 else np.zeros(3))
            s = 1+.12*max(0, 1-abs(t-t2-.1)/.2); m.scale = (s,)*3
        G.rotation_euler = (.2, 0, .3+.05*t); look((0, -41, 8), (0, 0, 0), 50)
    film('snap', step)
def coil(n=7, r=.24, w=.06, L=1.):
    P = 120; Q = 6; V, F = [], []
    for i in range(P+1):
        a = 2*math.pi*n*i/P; z = L*i/P; k = min(1, min(i, P-i)/8); c = np.array([r*k*math.cos(a), r*k*math.sin(a), z]); u = np.array([math.cos(a), math.sin(a), 0]); 
        for q in range(Q): b = 2*math.pi*q/Q; V.append(tuple(c+w*(math.cos(b)*u+math.sin(b)*np.array([0, 0, 1]))))
    for i in range(P):
        for q in range(Q): F.append((i*Q+q, i*Q+(q+1) % Q, (i+1)*Q+(q+1) % Q, (i+1)*Q+q))
    me = bpy.data.meshes.new('coil'); me.from_pydata(V, [], F); me.shade_smooth(); me.materials.append(clay('#8b7fb0')); return me
def reg():
    """The three-step path: atoms on springs, then bonds, then neighbours, then no springs. An illustration on the real Form II packing."""
    studio(W, H, N); soft(1.25); cell, mols = crystal('II'); e0, x0 = mols[0]; c0 = x0.mean(0); _, _, v = np.linalg.svd(x0-c0); v[2] *= np.linalg.det(v); T_ = lambda x: (x-c0)@v.T; G = empty(); y0 = T_(x0); L0 = 3.4
    ball = []; co = coil(); m = clay(VIO); hv = [i for i in range(len(e0))]
    for i in hv: a = empty(G, tuple(y0[i])); obj(ball_mesh('rg'+str(e0[i] == 'H'), .34 if e0[i] == 'H' else .56, clay('#ffffff') if e0[i] == 'N' else m), a) if e0[i] != 'N' else obj(ball_mesh('rgN', .6, clay('#ffffff')), a); s = obj(co, G, (y0[i][0], y0[i][1], y0[i][2]-L0)); ball.append((a, s, y0[i], rng.uniform(0, 6, 3), rng.uniform(4.5, 7.5, 3)))
    bd = [(i, j, stick(y0[i], y0[j], .3 if 'H' in (e0[i], e0[j]) else .5, m, G)) for i, j in bonds(np.array(e0), np.array(x0))]
    nb = []
    for i in np.ndindex(5, 5, 5):
        for e, x in mols:
            y = T_(x+(np.array(i)-2)@cell); d = np.linalg.norm(y[:, None]-y0[None], axis=2).min()
            if .1 < d < 5.2 and np.linalg.norm(y.mean(0)) < 13: n = np.linalg.svd(y-y.mean(0))[2][2]; nb.append((tile(e, y, G, VIO if abs(n[2]) > .8 else COR, .46), y.mean(0), bool(y.mean(0)[2] > 1.2 or (y.mean(0)[1] < -3 and y.mean(0)[2] > -3))))
    nb.sort(key=lambda q: np.linalg.norm(q[1])); print('neighbours', len(nb), flush=True); t0, t1, t2, t3, t4 = say('reg', 'Every'), say('reg', 'add the bonds'), say('reg', 'add the nei'), say('reg', 'remove'), say('reg', 'Now it')
    def step(t):
        amp = .34*(1-.55*ease((t-t1)/.8))*(1-.3*ease((t-t2)/1)); off = ease((t-t3)/.7); P = []
        for i, (a, s, h, w, f) in enumerate(ball):
            k = back((t-t0+.5-i*.02)/.45) if t > t0-.5 else 0; j = np.array([math.sin(f[q]*t+w[q]) for q in range(3)])*amp*np.array([.45, .45, 1]); p = h+j; P.append(p); a.location = tuple(p); a.scale = (max(.001, k if t0 > .5 else 1),)*3
            s.hide_render = t < t0-.5 or off >= 1; s.location = (h[0]+j[0]*.5, h[1]+j[1]*.5, h[2]-L0-7*off); s.scale = (max(.01, k),)*2+(max(.01, (L0+j[2]-.3)*k*(1-.35*off)),)
        b = back((t-t1)/.5)
        for i, j, o in bd: p, q = Vector(P[i]), Vector(P[j]); o.hide_render = b <= 0; o.location = (p+q)/2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(q-p); o.scale = (max(.01, b), max(.01, b), (q-p).length*min(1, max(.01, b)))
        for r, (m_, h, late) in enumerate(nb): k = out((t-(t4-.1 if late else t2)-r*.03)/.6); hide(m_, k <= 0); m_.location = tuple(h*(1+1.1*(1-k))+.05*np.sin(np.array([5, 6, 7])*t+r))
        z = ease((t-t2+.2)/1.5); zz = ease((t-t4+.2)/1.4); G.rotation_euler = (0, 0, -.62+.05*t-.25*zz); look((0, -25-13*z-12*zz, 15+5*z-1*zz), (0, 0, -1.3+.5*z+.8*zz), 50)
    film('reg', step)
def two():
    studio(W, H, N); soft(.9); e2 = el.copy(); e2[NI] = 'C'; d = Y[NI]-Y[el == 'C'].mean(0); y2 = np.vstack([Y, Y[NI]+1.09*d/np.linalg.norm(d)]); e2 = np.append(e2, 'H'); A_, B_ = empty(None, (0, 0, 4.6)), empty(None, (0, 0, -6.4)); tile(el, Y, A_, VIO, .5, {NI: '#ffffff'}); q = tile(e2, y2, B_, YEL, .5, {NI: '#ff3d6e', len(e2)-1: '#ff3d6e'}); t2 = say('two', 'Take')
    def step(t):
        for k, G in enumerate((A_, B_)): G.rotation_euler = (.25+.06*math.sin(t+k), .05, -.3+.12*math.sin(.9*t))
        s = back((t-t2)/.5); B_.scale = (max(.001, s),)*3; hide(q, s <= 0); look((0, -38, 2.5), (0, 0, 0), 50)
    film('two', step)
def guest():
    studio(W, H, N); soft(1.5); ms = wall('II', 14, 21, 6.6, r=.62); ortho(42); t0 = say('guest', 'Mix'); pk = [min(range(len(ms)), key=lambda i: np.linalg.norm(ms[i][1]-np.array(g))) for g in ([-5, -4, 6], [5, -4, -5])]; new = [tile(ms[i][3], ms[i][4], None, YEL, .62, hyd=False) for i in pk]
    def step(t):
        for g, (i, m) in enumerate(zip(pk, new)): k = out((t-.15-g*.35)/.8); h = ms[i][1]; m.location = tuple(h+np.array([(-1)**(g+1)*20, -8, 6])*(1-k)); m.rotation_euler = (0, 3*(1-k), 0); hide(ms[i][0], k > .72); s = 1+.25*max(0, 1-abs(t-1.1-g*.3)/.3); m.scale = (s,)*3
        mol.S.camera.data.ortho_scale = 42-2*ease(t/3)
    film('guest', step)
ALL = dict(one=one, walls=walls, viii=viii, snap=snap, reg=reg, two=two, guest=guest)
if __name__ == '__main__':
    for n in (ALL if sys.argv[1] == 'all' else sys.argv[1].split(',')): ALL[n]()
