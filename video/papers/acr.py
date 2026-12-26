import os; os.environ['VID'] = 'acr'
import look; look.LO = -.2
from pilot import *
IND = dict(II=[0], IV=[0, 4, 8], VIII=[0, 4])
def forms(name, reps, parent, kind='solid'):
    """Every molecule of the block, each with the surface of its own symmetry-independent molecule."""
    cell, mols, _ = supercell(name, reps); base = crystal(name)[1]; k = len(base); out_ = []
    for m in IND[name]:
        me, cen = hs_mesh(name, kind, m); ref = base[m][1]-cen
        for i, (e, x) in enumerate(mols):
            if (i % k)//4 != m//4: continue
            c = x.mean(0); R = kabsch(ref, x-c); assert np.abs((R@ref.T).T-(x-c)).max() < .1, (name, m, i)
            o = bpy.data.objects.new('hs', me); mol.S.collection.objects.link(o); M = Matrix(R.tolist()).to_4x4(); M.translation = Vector(c); o.parent = parent; o.matrix_local = M; out_.append((o, M.copy(), np.array(c)))
    assert len(out_) == len(mols); return out_
def flat_(): el, x = crystal('II')[1][0]; c = x.mean(0); u, s, v = np.linalg.svd(x-c); v[2] *= np.linalg.det(v); return el, x-c, v
def hook():
    begin(W, H, N); rig(.8); el, x, v = flat_(); y = x@v.T; G = empty(); m = atoms(el, y, G, r=.13); sw = []
    for i in range(46): e = atoms(el, y, None, r=.13); d = rng.normal(0, 1, 3); d /= np.linalg.norm(d); sw.append((e, d, rng.uniform(.5, 1.3), rng.uniform(-3, 3, 3)))
    gloss(); tb = say('hook', 'Eight')
    def step(t):
        G.rotation_euler = (1.15+.25*t, .25*math.sin(t), -.5+.42*t); k = back(t/.5); G.scale = (max(.01, .7+.3*k),)*3; x_ = max(0, t-tb+.08); q = 1-math.exp(-1.9*x_)
        for e, d, s, r in sw: e.location = tuple(d*s*24*q); e.rotation_euler = tuple(r*(1+t)); z = max(.001, min(1, x_*7)); e.scale = (z,)*3; [setattr(c, 'hide_render', x_ <= 0) for c in e.children]
        look((0, -26-10*q, 2), (0, 0, 0), 46)
    film('hook', step)
def one():
    begin(W, H, N); rig(.75); el, x, v = flat_(); G = empty(); atoms(el, x, G, r=.13); me, _ = hs_mesh('II', 'glass'); o = obj(me, G); gloss(); tb = say('one', 'In a'); base = Matrix(v.tolist())
    def step(t):
        k = back((t-tb+.15)/.7); o.scale = (max(.001, k),)*3; o.hide_render = t < tb-.15
        G.rotation_euler = (Matrix.Rotation(.35+.55*t, 3, 'Z')@Matrix.Rotation(1.15, 3, 'X')@base).to_euler(); look((0, -23+1.2*t, 3), (0, 0, 0), 46)
    film('one', step)
def pack_(shot, name, reps, a0, dist, r=1.45, span=.42, spin=.4, push=1.2):
    begin(W, H, N); rig(r); G = empty(); P = forms(name, reps, G); P.sort(key=lambda p: p[2][2]+.3*p[2][0]); print(shot, len(P), flush=True)
    def step(t):
        for i, (o, M, h) in enumerate(P):
            k = out((t+.06-i*span/len(P))/.5); d = h/np.linalg.norm(h)*16*(1-k); R = M.to_3x3().to_4x4()@Matrix.Rotation(2*(1-k), 4, 'Z'); R.translation = Vector(h+d); o.matrix_local = R
        G.rotation_euler = (.2, .05, a0+spin*t); look((0, -dist+push*t, dist*.28), (0, 0, 0), 46)
    film(shot, step)
def macro(shot, name, reps, y, r=1.5):
    begin(W, H, N); rig(r); G = empty(); forms(name, reps, G)
    def step(t): look((-7+1.5*t, y, 5-.7*t), (-3+1.1*t, 0, 0), 44)
    film(shot, step)
def add():
    begin(W, H, N); rig(1.35); G = empty(); _, mols, _ = supercell('II', (2, 3, 2)); ms = [atoms(e, x, G, r=.13) for e, x in mols]; C_ = np.array([x.mean(0) for _, x in mols]); new = []
    mol.COLOUR['Cy'] = '#ffc21f'
    for g, tgt in enumerate(([2, -8, 2], [-9, -5, 7], [9, -4, -6])):
        i = int(np.argmin(np.linalg.norm(C_-np.array(tgt), axis=1))); e, x = mols[i]; e = e.copy(); n = int(np.argmax(e == 'N')); d = x[n]-x[e == 'C'].mean(0); e[n] = 'C'; x = np.vstack([x, x[n]+1.09*d/np.linalg.norm(d)]); e = np.append(e, 'H'); new.append((ms[i], C_[i], atoms(e, x, G, '#ffc21f', r=.13)))
    gloss(); t1, t2, t3 = say('add', 'We added'), say('add', 'With'), say('add', 'Form II')
    def step(t):
        for i, m in enumerate(ms): shake(m, t, .06, i)
        for g, (p, h, q) in enumerate(new):
            k = ease((t-t1-.2-g*.45)/1.3); go = np.array([[6, -26, 10], [-22, -20, 4], [20, -22, -8]][g]); p.location = tuple(h+np.array([0, 5, 0])*0+go*1.2*k); s = max(.001, 1-1.4*k); p.scale = (s,)*3; [setattr(c, 'hide_render', k > .7) for c in p.children]
            q.location = tuple(np.array(q['home'])+go*(1-k)); s = max(.001, min(1, (t-t1+.1)*3)); q.scale = (s,)*3; q.rotation_euler = (2*(1-k), 0, 3*(1-k)); [setattr(c, 'hide_render', t < t1) for c in q.children]
        G.rotation_euler = (.14, 0, -.3+.13*t); z = ease((t-t2)/2); look((0, -70+12*z, 17-4*z), (0, 0, 0), 46)
    film('add', step)
def end():
    begin(W, H, N); rig(1.7); G = empty(); forms('VIII', (2, 2, 3), G)
    def step(t): z = ease(t/2.6); G.rotation_euler = (.2, .05, 1.1+.25*t); look((0, -34-66*z, 8+20*z), (0, 0, 0), 46)
    film('end', step)
ALL = dict(hook=hook, one=one, II=lambda: pack_('II', 'II', (2, 3, 2), .3, 78), IV=lambda: pack_('IV', 'IV', (3, 1, 1), .9, 78), VIII=lambda: pack_('VIII', 'VIII', (2, 1, 2), .3, 84, 1.5, 1.6, .33, 5), tie=lambda: macro('tie', 'II', (3, 3, 2), -36), add=add, limit=lambda: macro('limit', 'IV', (4, 1, 1), -33), end=end)
if __name__ == '__main__':
    for n in (ALL if sys.argv[1] == 'all' else sys.argv[1].split(',')): ALL[n]()
