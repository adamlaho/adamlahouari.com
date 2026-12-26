"""Second look: bright studio, solid clay-like molecules, one colour per tilt, no surfaces."""
import look; from look import *
from structures import crystal
VIO, COR, YEL = '#6a35d9', '#ff6b4a', '#ffb800'; BG = '#ece6fb'
def studio(w, h, n=16, bg=BG):
    start(w, n); S = mol.S; S.render.resolution_y = h; c = S.cycles; c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 1; S.view_settings.view_transform = 'Standard'
    nt = S.world.node_tree; [setattr(i, 'default_value', rgb(bg)) for i in [x.inputs[0] for x in nt.nodes if x.type == 'BACKGROUND' and not x.inputs[1].default_value < .6]]
    a = [x for x in nt.nodes if x.type == 'BACKGROUND']; a[0].inputs[0].default_value = (.92, .9, 1, 1); a[0].inputs[1].default_value = .62; a[1].inputs[0].default_value = rgb(bg); a[1].inputs[1].default_value = 1; return S
def soft(s, c=(0, 0, 0), k=1.):
    c = Vector(c); light(c+Vector((-12, -16, 20))*s, c, 5200*s*s*k, 14*s, '#fff6ec'); light(c+Vector((18, -10, 6))*s, c, 900*s*s*k, 16*s, '#d9ccff')
def clay(col, name=None): 
    k = 'clay'+(name or col)
    if k not in mol._M: m = material(k, col, .42); b = m.node_tree.nodes['Principled BSDF'].inputs; b['Coat Weight'].default_value = .25; b['Coat Roughness'].default_value = .25
    return mol._M[k]
def tile(el, x, parent, col, r=.46, mark=None, hyd=True):
    """A molecule as one solid piece. `mark` = {atom index: colour}."""
    c = x.mean(0); e = empty(parent, tuple(c)); e['home'] = [float(v) for v in c]; m = clay(col); mark = mark or {}
    for i, (a, p) in enumerate(zip(el, x)):
        if a == 'H' and not hyd and i not in mark: continue
        q = clay(mark.get(i, col)); s = (.72 if i in mark else r) if a != 'H' else (.5 if i in mark else r*.62); obj(ball_mesh('cl'+mark.get(i, col), round(s, 3), q), e, tuple(p-c))
    for i, j in bonds(np.array(el), np.array(x)):
        h = 'H' in (el[i], el[j])
        if h and not hyd and i not in mark and j not in mark: continue
        stick(x[i]-c, x[j]-c, r*.55 if h else r*.92, m, e)
    return e
VIEW = dict(II=(np.array([.555, 0, -.832]), np.array([0, 1, 0])), IV=(np.array([1, 0, 0]), np.array([0, 0, 1])), VIII=(np.array([.92, 0, .39]), np.array([0, 1, 0])))
def frame(name):
    """Rows: right, away from the camera, up. In this frame every molecule is seen edge-on."""
    v, up = VIEW[name]
    if name != 'IV': cell, m = crystal(name); N = np.array([np.linalg.svd(x-x.mean(0))[2][2] for _, x in m]); v = np.linalg.eigh(N.T@N)[1][:, 0]; v = v*np.sign(v[0])
    v = v/np.linalg.norm(v); up = up-(up@v)*v; up /= np.linalg.norm(up); return np.array([np.cross(v, up), v, up])
def wall(name, wx, wz, depth, parent=None, r=.46, cols=(VIO, COR), hyd=False, skip=None):
    """The molecules in a window of the crystal, turned to the edge-on view. Colour = which way the molecule leans."""
    cell, mols = crystal(name); R = frame(name); out_ = []; o = np.mean([x.mean(0) for _, x in mols], 0)
    for i in np.ndindex(15, 15, 15):
        t = (np.array(i)-7)@cell
        for k, (e, x) in enumerate(mols):
            y = (R@(x+t-o).T).T; c = y.mean(0)
            if abs(c[0]) > wx or abs(c[2]) > wz or abs(c[1]) > depth: continue
            n = np.linalg.svd(y-c)[2][2]; col = cols[int(n[0]*n[2] > 0)]; out_.append((tile(e, y, parent, col, r, hyd=hyd), c, col, e, y))
    return out_
