"""New look: full-frame vertical shots, dark set, rim lights, glossy atoms, glowing Hirshfeld surfaces."""
import os, sys, math, time, numpy as np, bpy
import mol; from mol import *
from structures import crystal, supercell, bonds
mol.COLOUR.update(C='#3a3f55', H='#e9edf7', O='#ff2f3d', N='#3d7bff')
def begin(w=720, h=1280, samples=12):
    start(w, samples); S = mol.S; S.render.resolution_y = h; c = S.cycles
    c.max_bounces = 4; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 4; c.transparent_max_bounces = 6
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - High Contrast'; S.view_settings.exposure = .55
    n, l = S.world.node_tree.nodes, S.world.node_tree.links; n.clear(); o = n.new('ShaderNodeOutputWorld'); b = n.new('ShaderNodeBackground'); m = n.new('ShaderNodeMapRange'); t = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB')
    l.new(t.outputs['Window'], s.inputs[0]); l.new(s.outputs['Y'], r.inputs[0]); e = r.color_ramp.elements; e[0].color = rgb('#05030d'); e[1].color = rgb('#0a0618'); q = e.new(.5); q.color = rgb('#231046'); l.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1
    a = n.new('ShaderNodeBackground'); a.inputs[0].default_value = (.12, .1, .25, 1); a.inputs[1].default_value = .5; mx = n.new('ShaderNodeMixShader'); p = n.new('ShaderNodeLightPath')
    l.new(p.outputs['Is Camera Ray'], mx.inputs[0]); l.new(a.outputs[0], mx.inputs[1]); l.new(b.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0])
    return S
def rig(s=1., c=(0, 0, 0)):
    c = Vector(c); k = s*s
    light(c+Vector((-13, -14, 16))*s, c, 5200*k, 7*s, '#ffe9d6'); light(c+Vector((16, 12, 5))*s, c, 9500*k, 5*s, '#7b5cff'); light(c+Vector((-15, 13, -3))*s, c, 7000*k, 5*s, '#ff5a8a'); light(c+Vector((3, -14, -14))*s, c, 900*k, 9*s, '#6fbcff')
def shiny(m, rough=.18, coat=.6):
    b = m.node_tree.nodes['Principled BSDF'].inputs; b['Roughness'].default_value = rough; b['Coat Weight'].default_value = coat; b['Coat Roughness'].default_value = .06
def gloss():
    for k, m in mol._M.items():
        if not k.startswith(('box', 'hs')): shiny(m)
def focus(d, f=2.2): c = mol.S.camera.data; c.dof.use_dof = True; c.dof.focus_distance = d; c.dof.aperture_fstop = f/10
# d_norm colours: red = closer than contact, white = contact, blue = further apart
LO = -.72
def dcol(d, lo=None, hi=1.1):
    lo = lo or LO
    red, white, blue = [np.array(rgb(h)[:3]) for h in ('#ff0218', '#ded6ff', '#1c36f0')]; x = np.where(d < 0, np.clip(d/lo, 0, 1)**.55, np.clip(d/hi, 0, 1)**.8)[:, None]
    return np.where(d[:, None] < 0, white*(1-x)+red*x, white*(1-x)+blue*x)
def hs_mesh(name, kind='solid', m=0):
    z = np.load(f'/home/claude/film/hs_{name}_{m}.npz'); c = z['v']; cell, mols = crystal(name); cen = mols[m][1].mean(0); me = bpy.data.meshes.new('hs'); me.from_pydata((c-cen).tolist(), [], z['f'].tolist()); me.shade_smooth()
    a = me.color_attributes.new('dn', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[dcol(z['d']), np.ones(len(c))].ravel()); g = me.attributes.new('heat', 'FLOAT', 'POINT'); g.data.foreach_set('value', np.clip(z['d']/LO, 0, 1)); me.materials.append(hs_mat(kind)); return me, cen
def hs_mat(kind):
    if 'hs'+kind in mol._M: return mol._M['hs'+kind]
    m = bpy.data.materials.new('hs'+kind); mol._M['hs'+kind] = m; m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; at = n.new('ShaderNodeVertexColor'); at.layer_name = 'dn'; h = n.new('ShaderNodeAttribute'); h.attribute_name = 'heat'
    l.new(at.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .16; b.inputs['Coat Weight'].default_value = .8; b.inputs['Coat Roughness'].default_value = .04
    p = n.new('ShaderNodeMath'); p.operation = 'MULTIPLY'; p.inputs[1].default_value = .55; l.new(h.outputs['Fac'], p.inputs[0]); l.new(at.outputs[0], b.inputs['Emission Color']); l.new(p.outputs[0], b.inputs['Emission Strength'])
    if kind == 'glass':
        fr = n.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value = .35; tr = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader'); mr = n.new('ShaderNodeMath'); mr.operation = 'MULTIPLY_ADD'; mr.inputs[1].default_value = .75; mr.inputs[2].default_value = .16; mr2 = n.new('ShaderNodeMath'); mr2.operation = 'ADD'; mr2.use_clamp = True
        l.new(fr.outputs['Facing'], mr.inputs[0]); l.new(mr.outputs[0], mr2.inputs[0]); l.new(h.outputs['Fac'], mr2.inputs[1]); l.new(mr2.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(b.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], n['Material Output'].inputs[0])
    return m
def kabsch(a, b):
    """Rotation (possibly improper) that takes centred a onto centred b."""
    u, _, v = np.linalg.svd(a.T@b); return (u@v).T
def hs_copies(name, reps, kind='solid', parent=None, m=0):
    """The surface on every symmetry copy of molecule m in a block of the crystal."""
    me, cen = hs_mesh(name, kind, m); cell, mols, o = supercell(name, reps); ref = crystal(name)[1][m][1]; ref = ref-ref.mean(0); out_ = []
    for e, x in mols:
        c = x.mean(0); R = kabsch(ref, x-c)
        if np.abs((R@ref.T).T-(x-c)).max() > .25: continue
        ob = bpy.data.objects.new('hs', me); mol.S.collection.objects.link(ob); M = Matrix(R.tolist()).to_4x4(); M.translation = Vector(c); ob.parent = parent; ob.matrix_local = M; out_.append(ob)
    return out_, len(mols)
def shoot(path): mol.S.render.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); print(path, round(time.time()-t, 1), 's', flush=True)
