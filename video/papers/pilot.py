from look import *
import json
T = json.load(open('/home/claude/film/v/'+os.environ.get('VID', 'pilot')+'/t.json')); SH = {s['name']: s for s in T['shots']}
def say(shot, word): return next(c['t0'] for c in T['caps'] if c['s'].startswith(word) and SH[shot]['t0']-.2 <= c['t0'] < SH[shot]['t1'])-SH[shot]['t0']
W, H, N = int(os.environ.get('W', 720)), int(os.environ.get('HH', 1280)), int(os.environ.get('N', 6)); rng = np.random.default_rng(5)
back = lambda x: (lambda x: 1+2.4*(x-1)**3+1.4*(x-1)**2)(min(1, max(0, x)))
def film(name, step):
    d = f'/home/claude/film/{os.environ.get("VID", "pilot")}/{name}'; os.makedirs(d, exist_ok=True); n = int(round((SH[name]['t1']-SH[name]['t0'])*24))+1; t0 = time.time()
    F = [round(n*q) for q in (.12, .5, .92)] if 'still' in sys.argv else range(n); part = next((a for a in sys.argv if '/' in a), None)
    if part: i, k = map(int, part.split('/')); F = [f for f in F if f % k == i]
    for f in F:
        p = f'{d}/{"s_" if "still" in sys.argv else ""}{f:04d}.jpg'
        if 'still' not in sys.argv and os.path.exists(p): continue
        step(f/24); mol.S.render.filepath = p[:-4]+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.rename(p[:-4]+'.tmp.jpg', p)
    print('DONE', name, len(list(F)), round((time.time()-t0)/max(1, len(list(F))), 1), 's/frame', flush=True)
def glass(name, col, alpha=.3, glow=0.):
    m = material(name, col, .05, 0, glow); n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; tr = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader'); fr = n.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value = .45; a = n.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .8; a.inputs[2].default_value = alpha; a.use_clamp = True
    l.new(fr.outputs['Facing'], a.inputs[0]); l.new(a.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(b.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], n['Material Output'].inputs[0]); return m
def half(mat, r=2.2, L=3.6):
    """Half a capsule: open tube with a round end, turned from a profile."""
    P = [(r, 0)]+[(r, L*k/4) for k in range(1, 5)]+[(r*math.cos(a), L+r*math.sin(a)) for a in np.linspace(0, math.pi/2, 14)[1:]]; n = 64; V = []; F = []
    for (q, z) in P: V += [(q*math.cos(2*math.pi*k/n), q*math.sin(2*math.pi*k/n), z) for k in range(n)]
    for i in range(len(P)-1):
        for k in range(n): F.append((i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k))
    me = bpy.data.meshes.new('half'); me.from_pydata(V, [], F); me.shade_smooth(); me.materials.append(mat); return me
def needle(mat, w=.32, L=1.):
    """A six-sided prism with pointed ends, L long."""
    V = [(w*math.cos(math.pi/3*k), w*.7*math.sin(math.pi/3*k), z) for z in (-.38*L, .38*L) for k in range(6)]+[(0, 0, -.5*L), (0, 0, .5*L)]
    F = [(k, (k+1) % 6, 6+(k+1) % 6, 6+k) for k in range(6)]+[(12, (k+1) % 6, k) for k in range(6)]+[(13, 6+k, 6+(k+1) % 6) for k in range(6)]; me = bpy.data.meshes.new('needle'); me.from_pydata(V, [], F); me.materials.append(mat); return me
def hook():
    begin(W, H, N); rig(.62); G = empty(); up, dn = empty(G), empty(G); obj(half(glass('capA', '#ff2d6f', .42)), up); o = obj(half(glass('capB', '#e9e4ff', .22)), dn); o.rotation_euler = (math.pi, 0, 0); o.scale = (.97, .97, 1)
    bead = [ball_mesh('bead%d' % k, .27, material('bead%d' % k, c, .2)) for k, c in enumerate(['#ffffff', '#ffb3cc', '#b8a4ff'])]; B = []
    while len(B) < 230:
        p = rng.uniform([-1.9, -1.9, -5], [1.9, 1.9, 5]); 
        if np.hypot(p[0], p[1]) < 1.85 and np.hypot(np.hypot(p[0], p[1]), max(0, abs(p[2])-3.5)) < 1.85: b = obj(bead[len(B) % 3], G, tuple(p)); B.append((b, p, rng.normal(0, 1, 3)))
    tb = say('hook', 'vanished')
    def step(t):
        x = max(0, t-tb); k = 1-math.exp(-2.6*x); up.location = (0, 0, 7.5*k); dn.location = (0, 0, -7.5*k); up.rotation_euler = (.9*k, .4*k, 0); dn.rotation_euler = (-.7*k, .5*k, 0)
        for b, p, v in B: d = p/np.linalg.norm(p)+.55*v; b.location = tuple(p*(1+.4*k)+d*5.2*k+np.array([0, 0, -1.2*x*x])); s = max(.001, 1-.38*x); b.scale = (s,)*3
        G.rotation_euler = (.35+.12*math.sin(t), .62-.1*t, .5+1.1*t); z = ease(t/3.4); look((0, -31+7*z, 1), (0, 0, .2), 52)
    film('hook', step)
def hook2():
    begin(W, H, N); rig(.75); G = empty(); mats = [glass('n%d' % k, c, .34) for k, c in enumerate(['#ff4f86', '#a98bff', '#f3eeff'])]; A_ = []
    for i in range(95):
        d = rng.normal(0, 1, 3); d /= np.linalg.norm(d); L = rng.uniform(4.5, 11); o = obj(needle(mats[i % 3], rng.uniform(.16, .42), 1.), G); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(d)); A_.append((o, d, L, rng.uniform(0, 1)))
    tb = say('hook2', 'But')
    def step(t):
        for o, d, L, q in A_: k = out((t-.1-q*tb*.8)/1.1)*(.62+.38*back((t-tb)/.8)); l = max(.01, L*k); o.scale = (min(1, .4+k), min(1, .4+k), l); o.location = tuple(d*l*.5)
        G.rotation_euler = (.3*t, .2, .5*t); look((0, -27+4*t, 2), (0, 0, 0), 44)
    film('hook2', step)
def one():
    begin(W, H, N); rig(.6); G = empty(); el, x = crystal('RESORA03')[1][0]; c = x.mean(0); m0 = atoms(el, x-c, G, r=.12); me, _ = hs_mesh('RESORA03', 'glass'); o = obj(me, G)
    # neighbours whose O-H...O contact with this molecule is short
    cell, mols = crystal('RESORA03'); Nb = []
    for i in np.ndindex(3, 3, 3):
        for e, p in mols:
            q = p+(np.array(i)-1)@cell; d = np.linalg.norm(q[:, None]-x[None], axis=2)
            if d.min() < .1: continue
            oh = [(a, b) for a in range(14) for b in range(14) if {e[a], el[b]} == {'O', 'H'} and d[a, b] < 1.95]
            if oh: Nb.append((atoms(e, q-c, G, r=.12), q.mean(0)-c, [(q[a]-c, x[b]-c) for a, b in oh]))
    hb = material('hb', '#ff2038', glow=5); D = []
    for m, cc, prs in Nb:
        for a, b in prs:
            for z in np.linspace(.22, .78, 4): D.append(obj(ball_mesh('hb', .075, hb), G, tuple(a*(1-z)+b*z)))
    gloss(); print('neighbours', len(Nb), flush=True); t1, t2, t3 = say('one', 'and the'), say('one', 'The red'), say('one', 'to its')
    def step(t):
        k = back((t-t1+.1)/.9); s = max(.001, k); o.scale = (s,)*3; o.hide_render = t < t1-.1; a = back(t/.6); m0.scale = (max(.01, a),)*3
        z = ease((t-t2+.1)/1.); q = ease((t-t3+.35)/.7)
        for m, cc, _ in Nb: m.hide_render = q <= 0; m.scale = (max(.001, q),)*3; m.location = tuple(cc+cc/np.linalg.norm(cc)*9*(1-q)); [setattr(ch, 'hide_render', q <= 0) for ch in m.children]
        for d in D: d.hide_render = q < .97
        G.rotation_euler = (1.15+.1*math.sin(t), .25, .2+.62*t); look((0, -19.5+3.5*z-8.5*q, 2.2), (0, 0, 0), 50)
    film('one', step)
def pack(shot, name, reps, a0, dist, rigs):
    begin(W, H, N); rig(rigs); G = empty(); hs, n = hs_copies(name, reps, 'solid', G); assert len(hs) == n*1, (len(hs), n); home = [(o, o.matrix_local.copy(), np.array(o.location)) for o in hs]; home.sort(key=lambda h: h[2][2]+.3*h[2][0])
    def step(t):
        for i, (o, M, h) in enumerate(home):
            k = out((t-i*.55/len(home))/.55); d = h/np.linalg.norm(h)*16*(1-k); Q = Matrix.Rotation(2.2*(1-k), 4, 'Z'); R = (M.to_3x3().to_4x4()@Q); R.translation = Vector(h+d); o.matrix_local = R
        G.rotation_euler = (.22, .06, a0+.42*t); look((0, -dist-5*(1-out(t/.8))+1.2*t, dist*.3), (0, 0, 0), 46)
    film(shot, step)
def gap():
    begin(W, H, N); rig(1.5, (0, 0, 0)); A_, B_ = empty(None, (0, 0, 9.5)), empty(None, (0, 0, -8.5)); a, _ = hs_copies('RESORA03', (2, 2, 2), 'solid', A_); b, _ = hs_copies('RESORA08', (2, 1, 2), 'solid', B_)
    def step(t): k = out(t/.7); A_.location = (-30*(1-k), 0, 10); B_.location = (30*(1-k), 0, -9.5); A_.rotation_euler = (.2, 0, .5+.35*t); B_.rotation_euler = (.2, 0, .9-.35*t); look((0, -73+1.5*t, 9), (0, 0, .3), 50)
    film('gap', step)
def fly():
    begin(W, H, N); rig(1.); G = empty(); cell, mols, _ = supercell('RESORA03', (3, 7, 5)); n = 0
    for e, y in mols:
        c = y.mean(0)
        if np.hypot(c[0]-.4, c[2]) < 3.3 or abs(c[0]) > 13 or abs(c[2]) > 13: continue
        atoms(e, y, G, r=.13); n += 1
    gloss(); L = [light((0, -20, 0), (0, 0, 0), 500, 2, '#ffd9ec')]; print('molecules', n, flush=True)
    def step(t): y = -31+5.6*t; w = .9*math.sin(t*.7); look((.4+w, y, .7*math.sin(t*.9)), (.4-w*.6, y+14, .5*math.sin(t*.5)), 23); focus(11, 1.5); L[0].location = (.4, y+3, 2.4)
    film('fly', step)
def nine():
    begin(W, H, N); rig(1.4); G = empty(); hs, _ = hs_copies('RESORA03', (2, 2, 3), 'solid', G); P = [(o, o.matrix_local.copy(), np.array(o.location)) for o in hs]; tb = say('nine', '9 out')
    def step(t):
        for o, M, h in P: r = np.linalg.norm(h); w = 1+1.6*(1-out((t+.1)/1.2))+.55*max(0, math.sin(min(math.pi, max(0, (t-tb)*3.4-r*.1)))); R = M.copy(); R.translation = Vector(h*w); o.matrix_local = R
        G.rotation_euler = (.24, .05, 1.2+.5*t); look((0, -70+3*t, 19), (0, 0, 0), 46)
    film('nine', step)
def limit():
    begin(W, H, N); rig(1.5); G = empty(); hs, _ = hs_copies('RESORA08', (3, 2, 3), 'solid', G)
    def step(t): look((-9+4.2*t, -21, 6-1.2*t), (-4+3.4*t, 0, 0), 48); focus(17, 1.4)
    film('limit', step)
def end():
    begin(W, H, N); rig(1.6); G = empty(); hs, _ = hs_copies('RESORA03', (3, 3, 4), 'solid', G)
    def step(t): z = ease(t/3.2); G.rotation_euler = (.24, .05, 2.2+.28*t); look((0, -30-58*z, 8+18*z), (0, 0, 0), 46)
    film('end', step)
ALL = dict(hook=hook, hook2=hook2, one=one, A=lambda: pack('A', 'RESORA03', (2, 2, 3), .5, 67, 1.4), B=lambda: pack('B', 'RESORA08', (2, 1, 4), .9, 62, 1.4), gap=gap, fly=fly, nine=nine, limit=limit, end=end)
if __name__ == '__main__':
    for n in (ALL if sys.argv[1] == 'all' else sys.argv[1].split(',')): ALL[n]()
