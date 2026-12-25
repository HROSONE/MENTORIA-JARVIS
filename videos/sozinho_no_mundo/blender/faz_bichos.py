"""prepara os bichos: uma malha por material, tamanho real, frente em -Y, pés em z = 0.
uso: blender -b --python faz_bichos.py -- galinha0.blend onca.glb saida.blend
Modelos: galinha "Galaxy Abundant" e "Puma" (sem nome público), Sketchfab, CC BY (ver CREDITOS.md)"""
import bpy, sys, numpy as np
from mathutils import Matrix
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); D = bpy.data
def imagem(m, soq):
    b = m.node_tree.nodes.get('Principled BSDF')
    def sobe(s_):
        for l in s_.links:
            if l.from_node.type == 'TEX_IMAGE': return l.from_node.image
            for e in l.from_node.inputs:
                r = sobe(e)
                if r: return r
    return sobe(b.inputs[soq])
def material(nome, cor, normal=None, asp=.7):
    m = D.materials.new(nome); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = asp; t = n.new('ShaderNodeTexImage'); t.image = cor; l.new(t.outputs[0], b.inputs['Base Color'])
    if normal: normal.colorspace_settings.name = 'Non-Color'; u = n.new('ShaderNodeTexImage'); u.image = normal; k = n.new('ShaderNodeNormalMap'); l.new(u.outputs[0], k.inputs['Color']); l.new(k.outputs[0], b.inputs['Normal'])
    return m
def pix(i): v = np.empty(len(i.pixels), np.float32); i.pixels.foreach_get(v); return v.reshape(i.size[1], i.size[0], 4)
def nova(nome, p): i = D.images.new(nome, p.shape[1], p.shape[0]); i.pixels.foreach_set(p.astype(np.float32).ravel()); i.pack(); return i
# --- galinha
with D.libraries.load(a[0]) as (f, t): t.objects = ['galinha']
g = t.objects[0]; bpy.context.scene.collection.objects.link(g); g.name = 'diretora'; m0 = g.data.materials[0]; ci, ni = imagem(m0, 'Base Color'), imagem(m0, 'Normal'); print('GAL cor', ci.name, 'normal', ni and ni.name)
g.data.materials.clear(); g.data.materials.append(material('pena', ci, ni, .62)); g.data.polygons.foreach_set('material_index', np.zeros(len(g.data.polygons), np.int32))
# --- onça: junta por textura; a córnea e os tufos transparentes saem
v = set(D.objects); bpy.ops.import_scene.gltf(filepath=a[1]); n = [o for o in D.objects if o not in v]; bpy.context.view_layer.update(); G = {'onca': [], 'onca_olho': []}; IM = {}
for o in [x for x in n if x.type == 'MESH']:
    nm = o.data.materials[0].name.split('.')[0]; c = imagem(o.data.materials[0], 'Base Color'); k = 'onca_olho' if nm in ('EyeWhite', 'Iris', 'IrisRing', 'Pupils') else 'onca' if nm not in ('EyeBall', 'ChinFur', 'EarFur') else None
    if not k: D.objects.remove(o, do_unlink=True); continue
    if nm in ('Skin', 'Iris'): IM[k] = (c, imagem(o.data.materials[0], 'Normal'))
    w = o.matrix_world.copy(); o.parent = None; o.data.transform(w); o.matrix_world = Matrix(); G[k].append(o)
for o in n:
    try:
        if o.type != 'MESH': D.objects.remove(o, do_unlink=True)
    except ReferenceError: pass
lo = None
for k, os_ in G.items():
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in os_]; bpy.context.view_layer.objects.active = os_[0]; bpy.ops.object.join() if len(os_) > 1 else None; o = bpy.context.view_layer.objects.active; o.name = k; P = np.array([x.co for x in o.data.vertices])
    if lo is None: lo = P[:, 2].min(); ym = P[(P[:, 2] < lo + 12), 1].mean()
    P = (P - [0, ym, lo]) * .0074; o.data.vertices.foreach_set('co', P.astype('f4').ravel()); c, nr = IM[k]; p = pix(c); print('ONCA', k, len(P), P.min(0).round(3), P.max(0).round(3), 'cor média', p[..., :3].mean((0, 1)).round(3), nr and nr.name)
    if k == 'onca':                                                              # o modelo é cinza: pelo de suçuarana é castanho-claro (areia avermelhada), com o claro e o escuro do original
        H, Wd = p.shape[:2]; o.data.calc_loop_triangles(); T = np.array([t.loops for t in o.data.loop_triangles]); V = np.array([l.vertex_index for l in o.data.loops]); U = np.array([u.uv for u in o.data.uv_layers.active.data]) % 1.0001; NV = np.array([x.normal for x in o.data.vertices]); pos = np.full((H, Wd, 6), np.nan)
        for t in T:                                                              # onde cada ponto da textura cai no corpo
            u = U[t] * [Wd - 1, H - 1]; a0, a1 = np.floor(u.min(0)).astype(int), np.ceil(u.max(0)).astype(int); a1 = np.minimum(a1, [Wd - 1, H - 1])
            if (a1 - a0).max() > 200: continue
            X, Y = np.meshgrid(np.arange(a0[0], a1[0] + 1), np.arange(a0[1], a1[1] + 1)); d = np.linalg.det([[u[1, 0] - u[0, 0], u[2, 0] - u[0, 0]], [u[1, 1] - u[0, 1], u[2, 1] - u[0, 1]]])
            if abs(d) < 1e-9: continue
            b1 = ((X - u[0, 0]) * (u[2, 1] - u[0, 1]) - (Y - u[0, 1]) * (u[2, 0] - u[0, 0])) / d; b2 = ((u[1, 0] - u[0, 0]) * (Y - u[0, 1]) - (u[1, 1] - u[0, 1]) * (X - u[0, 0])) / d; m = (b1 > -.6) & (b2 > -.6) & (b1 + b2 < 1.6)
            if m.any(): B = np.stack([1 - b1 - b2, b1, b2], -1)[m]; pos[Y[m], X[m]] = B @ np.concatenate([P[V[t]], NV[V[t]]], 1)
        ok = ~np.isnan(pos[..., 0]); x, y, z, nx, ny, nz = np.nan_to_num(pos).transpose(2, 0, 1); S_ = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); ax = np.abs(x)
        l_ = p[..., :3].mean(2); from_ = l_.copy()
        for _ in range(12): from_ = (from_ + np.roll(from_, 4, 0) + np.roll(from_, -4, 0) + np.roll(from_, 4, 1) + np.roll(from_, -4, 1)) / 5
        fino = np.clip(l_ / (from_ + .02), .55, 1.5); r = np.random.default_rng(3).normal(0, 1, (H, Wd)); r = (r + np.roll(r, 1, 0) + np.roll(r, 2, 0) + np.roll(r, 3, 0)) / 4
        claro = np.maximum.reduce([S_(.1, .85, -nz) * (z > .30), S_(.075, .035, ax) * S_(.62, .50, z) * (y < -.2) * (y > -.6), S_(-.735, -.765, y) * S_(.74, .715, z), S_(.1, 1, -np.sign(x) * nx) * S_(.55, .42, z) * S_(.04, .16, z) * .6, S_(.70, .685, z) * (y < -.62)])
        esc = np.maximum.reduce([S_(1.17, 1.27, y), S_(.84, .87, z) * S_(-.1, .5, ny) * (ax > .05), S_(.026, .010, np.hypot(ax - .040, (z - .712) * 1.5)) * S_(-.725, -.745, y) * .55]); dorso = S_(.3, 1, nz) * (y > -.62) * (z > .55)
        cor = np.array([.66, .43, .245]) * np.ones((H, Wd, 1)); cor = cor * (1 - .22 * dorso[..., None]); mix = lambda c, k, w: c * (1 - w[..., None]) + np.array(k) * w[..., None]; cor = mix(cor, (.90, .82, .71), claro); cor = mix(cor, (.13, .085, .06), esc); cor *= (fino * (1 + .10 * r))[..., None]
        sat = S_(.12, .30, p[..., :3].max(2) - p[..., :3].min(2)); pele = np.where(ok, 1 - sat * 0, 1); garra = (z < .03) * 0
        nariz = (y < -.762) & (ax < .034) & (z > .655) & (z < .70) & ok; p[..., :3] = np.clip(np.where(nariz[..., None], p[..., :3] * [1.0, .72, .66], cor), 0, 1); p[..., 3] = 1; c = nova('onca_cor', p)
    else: m_ = p[..., :3].max(2, keepdims=True); st = np.clip((m_ - p[..., :3].min(2, keepdims=True)) / (m_ + 1e-3) * 2, 0, 1); p[..., :3] = p[..., :3] * (1 - st) + m_ * np.array([1.0, .66, .20]) * st; p[..., 3] = 1; c = nova('onca_olho_cor', p)          # olho de adulto é âmbar
    o.data.materials.clear(); o.data.materials.append(material(k + '_m', c, nr if k == 'onca' else None, .82 if k == 'onca' else .15)); o.data.polygons.foreach_set('material_index', np.zeros(len(o.data.polygons), np.int32))
for o in D.objects: [setattr(x, 'use_smooth', True) for x in o.data.polygons]
for i in D.images:
    if i.users and max(i.size) > 1024: i.scale(1024, 1024)
bpy.ops.file.pack_all(); [D.images.remove(i) for i in list(D.images) if not i.users]; bpy.ops.wm.save_as_mainfile(filepath=a[2], compress=True)
