"""ASSADOR DE LUZ: pega um cenário pronto (.blend) e grava, em cada vértice, a luz que chega ali (Cycles, com rebatidas), separada por grupo de lâmpadas.
Tudo vira um arquivo próprio (cena.bin + cena.json) que o Three.js abre direto; a luz não custa nada por quadro e cada grupo tem o seu botão.
blender -b cena.blend --python assa.py -- saida grupos=luz;luzverm caixa=x0,x1,y0,y1,z0,z1 passo=.16 corte=.07 am=96 olhos=0,.5,1.2;0,3,1.6..."""
import bpy, sys, time, json, numpy as np, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:]; sai = A[0]; K = dict(a.split('=', 1) for a in A[1:]); T0 = time.time(); D, C = bpy.data, bpy.context
def diz(*a): print('ASSA', round(time.time() - T0, 1), *a, flush=True)
grupos = [g.split('+') for g in K.get('grupos', 'luz').split(';')]; cx = [float(x) for x in K['caixa'].split(',')]; passo = float(K.get('passo', .16)); corte = float(K.get('corte', .07)); am = int(K.get('am', 96))
olhos = [Vector([float(v) for v in p.split(',')]) for p in K['olhos'].split(';')]; alc = float(K.get('alcance', 4.5))
# 1. junta tudo num objeto só
dg = C.evaluated_depsgraph_get(); mats, MI = [], {}; VV, FF, MM, SM, UVs = [], [], [], [], []; base = 0; bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
for o in list(D.objects):
    if o.type not in ('MESH', 'FONT', 'CURVE') or o.hide_render: continue
    e = o.evaluated_get(dg); me = D.meshes.new_from_object(e); me.transform(o.matrix_world); ms = [s.material for s in o.material_slots]
    for m in ms:
        if m.name not in MI: MI[m.name] = len(mats); mats.append(m)
    mp = [MI[m.name] for m in ms] or [0]; n0 = len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for f in bm.faces[n0:]: f.material_index = mp[min(f.material_index, len(mp) - 1)]
    D.meshes.remove(me)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); diz('junto', len(bm.faces), 'faces', len(mats), 'materiais')
# 2. retalha as faces grandes para a luz ter onde variar
for k in range(8):
    L = corte * (1 if k > 3 else 1); E = [e for e in bm.edges if e.calc_length() > L * 1.5 and max((f.calc_area() for f in e.link_faces), default=0) > L * L * 1.2]
    if not E: break
    bmesh.ops.subdivide_edges(bm, edges=E, cuts=1, use_grid_fill=True)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); diz('retalhado', len(bm.faces))
# 3. tira o que nenhuma câmera enxerga
bv = BVHTree.FromBMesh(bm); bm.faces.ensure_lookup_table(); fora = []
for f in bm.faces:
    c, n = f.calc_center_median(), f.normal; ve = False; P = sorted(olhos, key=lambda p: (p - c).length_squared)[:14]
    alvos = [c + n * .003] + ([v.co.lerp(c, .12) + n * .003 for v in f.verts] if f.calc_area() > 4e-4 else [])
    for a in alvos:
        for p in P:
            d = p - a; l = d.length
            if d.dot(n) <= 0: continue
            if bv.ray_cast(a, d / l, l)[0] is None: ve = True; break
        if ve: break
    if not ve: fora.append(f)
todo = D.meshes.new('todo'); bm.to_mesh(todo); diz('escondidas', len(fora), 'de', len(bm.faces)); oculto = len(fora)
idx_f = np.ones(len(bm.faces), bool); idx_f[[f.index for f in fora]] = False
# visível = o que se assa; o escondido continua na cena só para fazer sombra
b2 = bm.copy(); b2.faces.ensure_lookup_table(); bmesh.ops.delete(b2, geom=[b2.faces[f.index] for f in fora], context='FACES'); vis = D.meshes.new('vis'); b2.to_mesh(vis); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[f for f in bm.faces if idx_f[f.index]], context='FACES'); esc = D.meshes.new('esc'); bm.to_mesh(esc)
for o in list(D.objects): D.objects.remove(o)
col = C.scene.collection; ov, oe = D.objects.new('vis', vis), D.objects.new('esc', esc); [col.objects.link(o) for o in (ov, oe)]
for me in (vis, esc): [me.materials.append(m) for m in mats]
# 4. sondas: cubinhos de 2 mm; cada lado mede a luz que chega daquela direção (serve para gente e objetos que se mexem)
n = [max(2, int(round((cx[2 * i + 1] - cx[2 * i]) / passo)) + 1) for i in range(3)]; g = np.stack(np.meshgrid(*[cx[2 * i] + passo * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).transpose(2, 1, 0, 3).reshape(-1, 3); N = len(g); e = .001
q = np.array([[(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)], [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)], [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)], [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)]], float) * e
sv = (g[:, None, None] + q[None]).reshape(-1, 3); sm = D.meshes.new('son'); sm.vertices.add(len(sv)); sm.vertices.foreach_set('co', sv.ravel()); nf = N * 6; sm.loops.add(nf * 4); sm.loops.foreach_set('vertex_index', np.arange(nf * 4)); sm.polygons.add(nf); sm.polygons.foreach_set('loop_start', np.arange(nf) * 4); sm.polygons.foreach_set('loop_total', np.full(nf, 4)); sm.update(); pr = mats.index(next(m for m in mats if not m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value)); sm.materials.append(mats[pr]); os_ = D.objects.new('son', sm); col.objects.link(os_)
os_.visible_diffuse = os_.visible_glossy = os_.visible_shadow = os_.visible_transmission = False; diz('sondas', n, N)
# 5. assa
sc = C.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = am; cy.use_denoising = False; cy.max_bounces = 7; cy.diffuse_bounces = 6; cy.sample_clamp_indirect = 6; cy.caustics_reflective = cy.caustics_refractive = False; cy.use_adaptive_sampling = False; sc.render.bake.target = 'VERTEX_COLORS'; sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = True; sc.render.bake.use_pass_color = False
sc.world = D.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
forca = {m.name: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value for m in mats}; luzes = {m.name for m in mats if m.name.startswith('luz')}; RES = []
for gi, gr in enumerate(grupos):
    if gi: cy.samples = int(K.get('am2', am))
    for m in mats: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = forca[m.name] if m.name in gr else 0
    for o in (ov, os_): o.data.color_attributes.new(f'L{gi}', 'FLOAT_COLOR', 'CORNER'); o.data.color_attributes.active_color_index = gi; o.data.attributes.active_color_index = gi
    bpy.ops.object.select_all(action='DESELECT'); r = []
    for o in (ov, os_):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active = o; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}); a = np.zeros(len(o.data.loops) * 4, 'f4'); o.data.color_attributes[f'L{gi}'].data.foreach_get('color', a); r.append(a.reshape(-1, 4)[:, :3]); diz('grupo', gr, o.name, len(r[-1]), 'média', r[-1].mean(0).round(3))
    RES.append(r)
# 6. grava: por material, vértices únicos (posição + normal), com a luz média de quem divide o vértice
me = vis; me.calc_loop_triangles(); nl = len(me.loops); lv = np.zeros(nl, 'i4'); me.loops.foreach_get('vertex_index', lv); P = np.zeros(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); NO = np.zeros(nl * 3, 'f4'); me.corner_normals.foreach_get('vector', NO); NO = NO.reshape(-1, 3)
UV = np.zeros(nl * 2, 'f4'); (me.uv_layers[0].data.foreach_get('uv', UV) if me.uv_layers else None); UV = UV.reshape(-1, 2); nt = len(me.loop_triangles); tl = np.zeros(nt * 3, 'i4'); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(-1, 3); tp = np.zeros(nt, 'i4'); me.loop_triangles.foreach_get('polygon_index', tp); pm = np.zeros(len(me.polygons), 'i4'); me.polygons.foreach_get('material_index', pm); tm = pm[tp]
buf, info = [], []; pos = 0
def alisa(l, idx, nn, pp, voltas=3):
    """tira o chuvisco da luz: média com os vizinhos ligados que têm a mesma direção (não atravessa quina)"""
    E = np.concatenate([idx[:, [0, 1]], idx[:, [1, 2]], idx[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); w = (np.clip((nn[E[:, 0]] * nn[E[:, 1]]).sum(1), 0, 1) ** 24).astype('f4'); n = len(l); l = l.copy()
    for _ in range(voltas):
        s_ = np.stack([np.bincount(E[:, 0], w * l[E[:, 1], j], n) for j in range(3)], 1); p_ = np.bincount(E[:, 0], w, n)[:, None]; l = (l * 1.0 + s_) / (1.0 + p_)
    return l
def poe(a):
    global pos
    b = a.tobytes(); b += b'\0' * (-len(b) % 4); buf.append(b); r = [pos, int(a.size)]; pos += len(b); return r
for mi, m in enumerate(mats):
    t = tl[tm == mi]
    if not len(t): continue
    c = t.ravel(); ch = np.concatenate([np.round(P[lv[c]] * 2e4), np.round(NO[c] * 24), np.round(UV[c] * 4096)], 1).astype('i8'); u, prim, inv = np.unique(ch, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); k = c[prim]; cont = np.bincount(inv).astype('f4')[:, None]
    ls = [np.stack([np.bincount(inv, RES[g_][0][c][:, j]) for j in range(3)], 1) / cont for g_ in range(len(grupos))]; ls = [alisa(l, inv.reshape(-1, 3), NO[k], P[lv[k]]) for l in ls]; b = m.node_tree.nodes['Principled BSDF']; tx = b.inputs['Base Color'].links
    n3 = (np.clip(NO[k], -1, 1) * 32767).astype('i2'); n4 = np.zeros((len(k), 4), 'i2'); n4[:, :3] = n3
    def troca(v): return v[:, [0, 2, 1]] * np.array([1, 1, -1], v.dtype)          # Blender (z para cima) -> Three (y para cima)
    n4[:, :3] = troca(n4[:, :3].astype('f4')).astype('i2')
    info.append(dict(mat=m.name, cor=list(b.inputs['Base Color'].default_value)[:3], rug=b.inputs['Roughness'].default_value, metal=b.inputs['Metallic'].default_value, emissao=forca[m.name], tex=(tx[0].from_node.image.filepath if tx else None), pos=poe(troca(P[lv[k]]).astype('f4')), nor=poe(n4), uv=poe(UV[k].astype('f4')) if tx else None, luz=[poe(np.concatenate([l.astype('f2'), np.ones((len(l), 1), 'f2')], 1)) for l in ls], idx=poe(inv.astype('u4'))))
son = []
for g_ in range(len(grupos)):
    v = RES[g_][1].reshape(N, 6, 4, 3).mean(2); s = np.concatenate([v, np.ones((N, 6, 1), 'f4')], 2); s[v.max(2).max(1) < 1e-4] = 0; son.append(poe(s.astype('f4')))
open(sai + '.bin', 'wb').write(b''.join(buf)); json.dump(dict(grupos=grupos, malhas=info, sondas=dict(n=n, o=cx[::2], p=passo, luz=son)), open(sai + '.json', 'w')); diz('PRONTO', 'triângulos', nt, 'MB', round(pos / 1e6, 1))
