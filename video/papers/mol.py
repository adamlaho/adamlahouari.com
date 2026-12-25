"""Small Blender (Cycles) toolkit for molecules: balls, sticks, cells, lights, and a renderer that takes a function of time."""
import bpy, math, os, sys, time, numpy as np
from mathutils import Matrix, Vector, Quaternion
from structures import bonds
lin = lambda c: c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4
rgb = lambda h: tuple(lin(int(h[i:i+2], 16)/255) for i in (1, 3, 5))+(1,)
FIELD = '#1d0b33'
COLOUR = dict(H='#f4f1fb', C='#8b86a0', N='#4f86ff', O='#ff4b45', S='#ffd03a', Ag='#c9cfdd', Au='#ffc233')
SIZE = dict(H=.27, C=.42, N=.44, O=.44, S=.75, Ag=1.36, Au=1.36)
S = None
def start(res=int(os.environ.get('RES', 768)), samples=4):
    global S, _M, _B; _M, _B = {}, {}
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    r = S.render; r.engine = 'CYCLES'; r.resolution_x = r.resolution_y = res; r.use_persistent_data = True
    if os.environ.get('T1'): r.threads_mode = 'FIXED'; r.threads = 1
    c = S.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = False; c.use_denoising = True
    c.denoising_quality = 'FAST'; c.max_bounces = 2; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 0
    c.caustics_reflective = c.caustics_refractive = False
    S.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
    a = n['Background']; a.inputs[0].default_value = (.36, .32, .5, 1); a.inputs[1].default_value = .55
    b = n.new('ShaderNodeBackground'); b.inputs[0].default_value = rgb(FIELD); m = n.new('ShaderNodeMixShader'); p = n.new('ShaderNodeLightPath')
    l.new(p.outputs['Is Camera Ray'], m.inputs[0]); l.new(a.outputs[0], m.inputs[1]); l.new(b.outputs[0], m.inputs[2]); l.new(m.outputs[0], n['World Output'].inputs[0])
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 60; cam.data.clip_end = 5000
def material(name, colour, rough=.38, metal=0., glow=0.):
    if name not in _M:
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF'].inputs
        b['Base Color'].default_value = rgb(colour); b['Roughness'].default_value = rough; b['Metallic'].default_value = metal
        if glow: b['Emission Color'].default_value = rgb(colour); b['Emission Strength'].default_value = glow
        _M[name] = m
    return _M[name]
def ball_mesh(name, r, mat, seg=28):
    k = ('b', name, r)
    if k not in _B:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg//2, radius=r); o = bpy.context.object; bpy.ops.object.shade_smooth()
        o.data.materials.append(mat); _B[k] = o.data; bpy.data.objects.remove(o)
    return _B[k]
def stick_mesh(name, r, mat):
    k = ('s', name, r)
    if k not in _B:
        bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=r, depth=1); o = bpy.context.object; bpy.ops.object.shade_smooth()
        o.data.materials.append(mat); _B[k] = o.data; bpy.data.objects.remove(o)
    return _B[k]
def obj(data, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new('o', data); o.location = loc; S.collection.objects.link(o)
    if parent: o.parent = parent
    return o
empty = lambda parent=None, loc=(0, 0, 0): obj(None, parent, loc)
def stick(p, q, r, mat, parent=None, name=None):
    p, q = Vector(p), Vector(q); o = obj(stick_mesh(name or mat.name, r, mat), parent, (p+q)/2)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(q-p); o.scale = (1, 1, (q-p).length); return o
def atoms(el, x, parent=None, tint=None, size=1., link=True, r=.13):
    """A molecule around its own centre. `tint` paints its carbon atoms."""
    c = np.mean(x, 0); e = empty(parent, tuple(c)); e['home'] = [float(v) for v in c]
    for a, p in zip(el, x):
        col = tint if (tint and a == 'C') else COLOUR[a]; metal = a in ('Ag', 'Au')
        obj(ball_mesh(a+col, SIZE[a]*size, material(a+col, col, .3 if metal else .38, .35 if metal else 0)), e, tuple(p-c))
    if link:
        m = material('bond'+(tint or ''), tint or '#a9a4bb')
        for i, j in bonds(np.array(el), np.array(x)): stick(x[i]-c, x[j]-c, r, m, e)
    return e
def cell_box(cell, origin, parent=None, colour='#8f78b5', r=.05):
    m = material('box'+colour, colour, glow=.6); P = lambda i, j, k: np.array(origin)+np.array([i, j, k])@cell
    for i in (0, 1):
        for j in (0, 1): stick(P(0, i, j), P(1, i, j), r, m, parent); stick(P(i, 0, j), P(i, 1, j), r, m, parent); stick(P(i, j, 0), P(i, j, 1), r, m, parent)
def light(loc, target, energy, size, colour='#ffffff'):
    d = bpy.data.lights.new('l', 'AREA'); d.energy = energy; d.size = size; d.color = rgb(colour)[:3]; o = obj(d, None, loc)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y'); return o
def lights(scale=1., centre=(0, 0, 0)):
    s = scale; c = Vector(centre); k = s*s
    light(c+Vector((-14, -18, 22))*s, c, 9000*k, 9*s); light(c+Vector((20, -8, 4))*s, c, 2200*k, 12*s, '#ffd9b0'); light(c+Vector((8, 20, 14))*s, c, 6000*k, 8*s, '#b79bff')
def look(eye, target=(0, 0, 0), lens=60):
    cam = S.camera; cam.location = eye; cam.data.lens = lens; cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = (Vector(target)-Vector(eye)).to_track_quat('-Z', 'Y')
ease = lambda x: (lambda x: 4*x**3 if x < .5 else 1-(-2*x+2)**3/2)(min(1, max(0, x)))
out = lambda x: 1-(1-min(1, max(0, x)))**3
def shake(e, t, a=.05, seed=0):
    """Small thermal-looking motion: an illustration, not a simulation."""
    h = e['home']; w = [seed*1.7+k*2.1 for k in range(6)]
    e.location = [h[k]+a*math.sin(5.1*t+w[k])*math.cos(2.3*t+w[k+3]) for k in range(3)]; e.rotation_euler = [a*.6*math.sin(4.3*t+w[k+2]) for k in range(3)]
import json
def cue(name):
    """Length of a shot and the times at which its sentences start, from the recorded voice."""
    for v in os.listdir('/home/claude/film/v'):
        T = json.load(open(f'/home/claude/film/v/{v}/t.json'))
        for i, s in enumerate(T['scenes']):
            if s['shot'] == name: return s['t1']-s['t0'], [g['t0']-s['t0'] for g in T['segs'] if g['scene'] == i]
    raise KeyError(name)
def film(name, step, fps=24):
    """step(t) sets the scene at time t. `python shots.py name still` draws three frames only."""
    seconds = cue(name)[0]+.1; d = f'/home/claude/film/shots/{name}'; os.makedirs(d, exist_ok=True); n = round(seconds*fps); t0 = time.time()
    still = 'still' in sys.argv; part = next((a for a in sys.argv if '/' in a), None)
    frames = [round(n*.12), round(n*.55), n-1] if still else range(n)
    if part: i, k = map(int, part.split('/')); frames = [f for f in frames if f % k == i]
    for f in frames:
        p = f'{d}/{"s_" if still else ""}{f:04d}.jpg'
        if not still and os.path.exists(p): continue
        step(f/fps); S.render.filepath = p[:-4]+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.rename(p[:-4]+'.tmp.jpg', p)
    print(name, len(list(frames)), 'frames', round(time.time()-t0, 1), 's', flush=True)
