# Retrato de um personagem no Blender Cycles com nível de cinema: pele com subsuperfície e poros, olho com córnea, cabelo fio a fio (curvas), luz de estúdio.
# uso: blender -b --python retrato.py -- --ficha fichas/davi.json --glb davi.glb --dados <mpfb/data> --vista rosto|corpo|tresq --saida x.png [--amostras 64 --larg 640 --alt 800 --threads 2]
import bpy, sys, os, json, math, numpy as np
from mathutils import Vector, Matrix, Quaternion
A = sys.argv[sys.argv.index('--') + 1:]
def arg(n, d=None): return A[A.index('--' + n) + 1] if '--' + n in A else d
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mh import corpo, centro, cabelo_procedural, medidas_cabeca
FICHA = json.load(open(arg('ficha'))); VISTA = arg('vista', 'rosto'); D = arg('dados')
bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=arg('glb')); arm = next(o for o in cena.objects if o.type == 'ARMATURE'); O = {o.name.split('.')[0]: o for o in cena.objects if o.type == 'MESH'}
for o in [o for o in cena.objects if o.type == 'MESH' and (o.name.startswith('cabelo') or o.name.startswith('Icosphere'))]: bpy.data.objects.remove(o)
for o in cena.objects:
    if o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
        k = o.data.shape_keys.key_blocks if o.data.shape_keys else {}
        for n, v in json.loads(arg('rosto', '{"mouth-corner-puller":0.62,"eyebrows-left-inner-up":0.08,"eyebrows-right-inner-up":0.08,"eye-left-slit":0.10,"eye-right-slit":0.10}')).items():
            if n in k: k[n].value = v
        if o.name[:5] in ('corpo', 'roupa'): m = o.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = 2 if o.name[:5] == 'corpo' else 1
# pose: gira o osso em eixo do MUNDO
def girar(osso, eixo, g):
    pb = arm.pose.bones[osso]; bpy.context.view_layer.update(); M = arm.matrix_world @ pb.matrix; c = M.translation.copy()
    pb.matrix = arm.matrix_world.inverted() @ (Matrix.Translation(c) @ Matrix.Rotation(math.radians(g), 4, Vector(eixo)) @ Matrix.Translation(-c) @ M); bpy.context.view_layer.update()
def P(osso): bpy.context.view_layer.update(); return (arm.matrix_world @ arm.pose.bones[osso].matrix).translation.copy()
for s, l in ((1, 'l'), (-1, 'r')):
    sx = 1 if P('hand_' + l).x > 0 else -1; a, b = P('upperarm_' + l), P('lowerarm_' + l); ang = math.degrees(math.atan2(abs(b.x - a.x), a.z - b.z)); girar('upperarm_' + l, (0, 1, 0), sx * (ang - 9)); a, b = P('lowerarm_' + l), P('hand_' + l); ang = math.degrees(math.atan2((b.x - a.x) * sx, a.z - b.z)); girar('lowerarm_' + l, (0, 1, 0), sx * (ang - 4)); girar('lowerarm_' + l, (1, 0, 0), -14)
for l in 'lr':
    sx = 1 if P('hand_' + l).x > 0 else -1; girar('clavicle_' + l, (0, 1, 0), sx * 4); girar('lowerarm_' + l, (P('hand_' + l) - P('lowerarm_' + l)).normalized(), sx * 40)
    ix, pk, md = P('index_01_' + l), P('pinky_01_' + l), P('middle_03_' + l) - P('middle_01_' + l); ex = (pk - ix).normalized(); n_ = ex.cross(md).normalized(); dentro = Vector((-sx, 0, 0)); s_ = 1 if ex.cross(md).dot(dentro) > 0 else -1
    for k_, g_ in (('index', 14), ('middle', 19), ('ring', 23), ('pinky', 27)):
        for q in '123': girar(f'{k_}_0{q}_{l}', ex, s_ * g_)
for l in 'lr': sx = 1 if P('thigh_' + l).x > 0 else -1; girar('thigh_' + l, (0, 1, 0), sx * 6.5); girar('foot_' + l, (0, 1, 0), -sx * 6.5)
girar('head', (0, 1, 0), 2.5)
# ---------------------------------------------------------------- materiais
def nos(m): m.use_nodes = True; return m.node_tree, next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def poros(nt, b, esc, forca, dist, extra=None):
    N = nt.nodes; co = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = esc; n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = esc * 0.45; n.inputs['Detail'].default_value = 6
    mx = N.new('ShaderNodeMath'); mx.operation = 'ADD'; nt.links.new(co.outputs['Object'], v.inputs['Vector']); nt.links.new(co.outputs['Object'], n.inputs['Vector']); nt.links.new(v.outputs['Distance'], mx.inputs[0]); nt.links.new(n.outputs['Fac'], mx.inputs[1])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = forca; bp.inputs['Distance'].default_value = dist; nt.links.new(mx.outputs[0], bp.inputs['Height'])
    if b.inputs['Normal'].links: nt.links.new(b.inputs['Normal'].links[0].from_socket, bp.inputs['Normal'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
def variar(nt, b):                                                            # manchinhas naturais de cor (sangue sob a pele) e brilho irregular
    N = nt.nodes; co = N.new('ShaderNodeTexCoord'); ori = b.inputs['Base Color'].links[0].from_socket
    for esc, cor, f in ((38, (1.0, 0.80, 0.76, 1), 0.55), (320, (0.93, 0.84, 0.80, 1), 0.50)):
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = esc; n.inputs['Detail'].default_value = 5; nt.links.new(co.outputs['Object'], n.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = 0.45; r.inputs['From Max'].default_value = 0.72; r.inputs['To Max'].default_value = f; nt.links.new(n.outputs['Fac'], r.inputs['Value'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; nt.links.new(r.outputs[0], mx.inputs['Factor']); nt.links.new(ori, mx.inputs[6]); mx.inputs[7].default_value = cor; ori = mx.outputs[2]
    nt.links.new(ori, b.inputs['Base Color']); r = N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = 0.36; r.inputs['To Max'].default_value = 0.56; nt.links.new(n.outputs['Fac'], r.inputs['Value']); nt.links.new(r.outputs[0], b.inputs['Roughness'])
for m in bpy.data.materials:
    if not m.use_nodes: continue
    n0 = m.name.split('.')[0]; nt, b = nos(m)
    if n0 == 'pele':
        b.subsurface_method = 'RANDOM_WALK_SKIN'; b.inputs['Subsurface Weight'].default_value = 1.0; b.inputs['Subsurface Radius'].default_value = (1.0, 0.32, 0.17); b.inputs['Subsurface Scale'].default_value = 0.0045; b.inputs['Roughness'].default_value = 0.44; b.inputs['Specular IOR Level'].default_value = 0.42; b.inputs['Coat Weight'].default_value = 0.06; b.inputs['Coat Roughness'].default_value = 0.28; poros(nt, b, 1050, 0.38, 0.0006); variar(nt, b)
    elif n0 == 'roupa':
        b.inputs['Roughness'].default_value = 0.92; b.inputs['Sheen Weight'].default_value = 0.25; b.inputs['Sheen Roughness'].default_value = 0.5; poros(nt, b, 1100, 0.30, 0.0006)
    elif n0 == 'olho': b.inputs['Specular IOR Level'].default_value = 0.2; b.inputs['Roughness'].default_value = 0.25; b.inputs['Subsurface Weight'].default_value = 0.15; b.inputs['Subsurface Scale'].default_value = 0.003
    elif n0 == 'dentes': b.inputs['Subsurface Weight'].default_value = 0.4; b.inputs['Subsurface Scale'].default_value = 0.002; b.inputs['Roughness'].default_value = 0.18
# ---------------------------------------------------------------- câmera (antes dos olhos: o olhar aponta para ela)
cab = P('head'); z = cab.z + 0.10; alt = max((o.matrix_world @ Vector(c)).z for o in cena.objects if o.type == 'MESH' for c in o.bound_box)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cena.collection.objects.link(cam); cena.camera = cam
pos, alvo, lente = {'rosto': ((-0.17, -1.12, z + 0.03), (0, -0.09, z - 0.06), 85), 'tresq': ((-0.85, -1.05, z + 0.06), (0, -0.07, z - 0.06), 70), 'corpo': ((-0.55, -3.6, 0.95), (0, 0, alt * 0.5), 72)}[VISTA]
cam.location = pos; cam.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lente; cam.data.dof.use_dof = VISTA != 'corpo'; cam.data.dof.focus_distance = (Vector(pos) - Vector((0, -0.09, z))).length; cam.data.dof.aperture_fstop = 9.0
# córnea: casca transparente com brilho, abaulada na frente
mc = bpy.data.materials.new('cornea'); mc.use_nodes = True; nt = mc.node_tree; nt.nodes.clear(); ou, mi, tr, gl, fr = [nt.nodes.new(x) for x in ('ShaderNodeOutputMaterial', 'ShaderNodeMixShader', 'ShaderNodeBsdfTransparent', 'ShaderNodeBsdfGlossy', 'ShaderNodeFresnel')]; gl.inputs['Roughness'].default_value = 0.015; fr.inputs['IOR'].default_value = 1.22
nt.links.new(fr.outputs[0], mi.inputs[0]); nt.links.new(tr.outputs[0], mi.inputs[1]); nt.links.new(gl.outputs[0], mi.inputs[2]); nt.links.new(mi.outputs[0], ou.inputs[0])
dg = bpy.context.evaluated_depsgraph_get(); frente = -1
for nome in ('olhoE', 'olhoD'):
    ob = O.get(nome)
    if not ob: continue
    ev = ob.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev); me.transform(ob.matrix_world); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); c = (co.max(0) + co.min(0)) / 2; r = np.linalg.norm(co - c, axis=1).max()
    polo = co[0] - c if len(co) else c; ini = Vector(co[np.argmin(co[:, 1])] - c).normalized(); mira = (Vector(pos) - Vector(c)).normalized(); q_ = ini.rotation_difference(mira); q_ = Quaternion().slerp(q_, min(1, math.radians(14) / max(q_.angle, 1e-6))); R_o = np.array(q_.to_matrix()); co = (co - c) @ R_o.T + c
    m2 = me.copy(); m2.vertices.foreach_set('co', co.ravel()); m2.materials.clear(); m2.materials.append(ob.data.materials[0]); n2 = bpy.data.objects.new(nome + '_mira', m2); cena.collection.objects.link(n2); ob.hide_render = True; d = (co - c) / r; eixo_o = R_o @ np.array(ini); f = np.clip((d @ eixo_o - 0.86) / 0.14, 0, 1); co = c + d * r * (1.012 + 0.085 * f * f * (3 - 2 * f))[:, None]; me.vertices.foreach_set('co', co.ravel()); me.materials.clear(); me.materials.append(mc); k = bpy.data.objects.new('cornea' + nome, me); cena.collection.objects.link(k)
# ---------------------------------------------------------------- cabelo fio a fio, em curvas presas ao couro cabeludo
V, VT, F, G, gr = corpo(D, FICHA['corpo']); olhos, kk, Ch, orelhas = medidas_cabeca(V, gr, F, G)
pb = lambda p: np.stack([p[..., 0] * .1, -p[..., 2] * .1, p[..., 1] * .1], -1); rng = np.random.default_rng(4)
OM = np.asarray(olhos); oe = np.array(orelhas); azE = float(np.mean(np.arctan2(np.abs(oe[:, 0] - Ch[0]), oe[:, 2] - Ch[2]))); yE = float(oe[:, 1].mean() - OM[1]) / kk
fc = [vs for (vs, _), g in zip(F, G) if g == 'body' and V[vs][:, 1].min() > OM[1] - 1.0 * kk and np.linalg.norm(V[vs].mean(0) - Ch) < 1.7 * kk]; tris = np.array([(vs[0], vs[a], vs[a + 1]) for vs in fc for a in range(1, len(vs) - 1)]); a_, b_, c_ = V[tris[:, 0]], V[tris[:, 1]], V[tris[:, 2]]; nf = np.cross(b_ - a_, c_ - a_); ar = np.linalg.norm(nf, axis=1); nf /= ar[:, None] + 1e-12
def contorno(p):                                                              # altura mínima do cabelo (em k, a partir dos olhos) por ângulo: testa, têmpora, costeleta, orelha, nuca
    az = np.arctan2(np.abs(p[:, 0] - Ch[0]), p[:, 2] - Ch[2]); return np.interp(az, [0, 0.35, 0.62, 0.82, azE - 0.36, azE - 0.27, azE - 0.14, azE - 0.02, azE + 0.20, azE + 0.38, azE + 0.55, math.pi], [0.52, 0.53, 0.52, 0.38, 0.18, yE - 0.02, yE + 0.02, yE + 0.36, yE + 0.36, yE + 0.02, yE - 0.40, yE - 0.52])
print('ORELHA', azE, yE, 'olhos', OM, 'Ch', Ch, 'k', kk)
NF = int(arg('fios', 90000)); R0, Nn = np.zeros((0, 3)), np.zeros((0, 3))
while len(R0) < NF:
    n_ = NF * 2; t = rng.choice(len(tris), n_, p=ar / ar.sum()); u, v = rng.random(n_), rng.random(n_); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; p_ = a_[t] + u[:, None] * (b_[t] - a_[t]) + v[:, None] * (c_[t] - a_[t]); m_ = nf[t]; m_ = m_ * np.sign((m_ * (p_ - Ch)).sum(1))[:, None]
    folga = (p_[:, 1] - OM[1]) / kk - contorno(p_); ok = (folga > rng.normal(0.035, 0.028, n_)) & np.all([np.linalg.norm(p_ - o, axis=1) > 0.27 * kk for o in oe], axis=0); R0 = np.vstack([R0, p_[ok]]); Nn = np.vstack([Nn, m_[ok]])
R0, Nn = R0[:NF], Nn[:NF]; borda = np.clip(((R0[:, 1] - OM[1]) / kk - contorno(R0)) / 0.22, 0, 1)
C_ = (R0 - Ch) / kk; alto = np.clip(((R0[:, 1] - OM[1]) / kk - 0.34) / 0.42, 0, 1); alto = alto * alto * (3 - 2 * alto); frente_ = np.clip(C_[:, 2] / 0.9, -1, 1)
def ruido(p, s, e): r = np.random.default_rng(s); W = r.normal(0, e, (6, 3)); f = r.uniform(0, 6.28, 6); return np.sin(p @ W.T + f).mean(1)
G_ = np.stack([ruido(R0 / kk, 10 + i, 9) for i in range(3)], 1); GG = np.stack([ruido(R0 / kk, 20 + i, 26) for i in range(3)], 1)      # mechas: grandes e pequenas
comp = kk * (0.12 + 0.27 * alto * (0.95 + 0.25 * np.clip(frente_, 0, 1))) * rng.uniform(0.72, 1.08, NF) * (0.60 + 0.40 * borda)
fr1 = np.clip(frente_, 0, 1); topo = np.stack([0.42 - 0.75 * np.clip(C_[:, 0], 0, 0.8), 0.10 - 0.35 * fr1, 0.85 + 0 * alto], 1); baixo = np.stack([0 * alto, -1 + 0 * alto, -0.30 - 0 * alto], 1)
dirr = topo * alto[:, None] + baixo * (1 - alto)[:, None] + 0.50 * G_ + 0.55 * GG + rng.normal(0, 0.06, (NF, 3)); dirr = dirr - Nn * ((dirr * Nn).sum(1) - 0.12 - 0.24 * alto * (0.6 + 0.8 * GG[:, 0]))[:, None]; K = 9; Pts = np.zeros((NF, K, 3)); Pts[:, 0] = R0 - Nn * 0.01; p = R0.copy(); d = Nn * (0.40 + 0.45 * alto)[:, None] + dirr * 0.7; d /= np.linalg.norm(d, axis=1)[:, None]
for i in range(1, K):
    f = i / (K - 1); alvo = dirr + np.array([0, -1.0, 0.0]) * (1.15 * f * alto)[:, None]; alvo -= Nn * np.minimum(0, (alvo * Nn).sum(1) + 0.02)[:, None] * 1.0; alvo /= np.linalg.norm(alvo, axis=1)[:, None] + 1e-9; d = d * 0.62 + alvo * 0.38 + rng.normal(0, 0.025, (NF, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = p + d * (comp / (K - 1))[:, None]
    rr = p - Ch; dist = np.linalg.norm(rr, axis=1); r0 = np.linalg.norm(R0 - Ch, axis=1); falta = np.maximum(0, r0 * 0.995 + 0.012 * kk - dist); p = p + rr / dist[:, None] * falta[:, None]; Pts[:, i] = p
cv = bpy.data.hair_curves.new('cabelo'); cv.add_curves([K] * NF); W3 = pb(Pts)
oc = O['corpo']; zc = np.empty(len(oc.data.vertices) * 3); oc.data.vertices.foreach_get('co', zc); zc = zc.reshape(-1, 3) @ np.array(oc.matrix_world)[:3, :3].T + np.array(oc.matrix_world)[:3, 3]; W3[..., 2] += zc[:, 2].max() - pb(V[sorted(gr['body'])])[:, 2].max()   # o GLB foi levado para o chão
hb = arm.data.bones['head']; Mr = arm.matrix_world @ hb.matrix_local; Mp = arm.matrix_world @ arm.pose.bones['head'].matrix; X = np.array(Mp @ Mr.inverted()); W3 = W3 @ X[:3, :3].T + X[:3, 3]; cv.position_data.foreach_set('vector', W3.astype(np.float32).ravel())
ra = cv.attributes.get('radius') or cv.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.tile(np.linspace(1, 0.25, K) ** 0.7 * 0.000066, NF).astype(np.float32)); hc = bpy.data.objects.new('cabelo', cv); cena.collection.objects.link(hc)
mh_ = bpy.data.materials.new('fio'); mh_.use_nodes = True; nt = mh_.node_tree; nt.nodes.clear(); ou, h = nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'MELANIN'
for n, val in (('Melanin', 0.80), ('Melanin Redness', 0.45), ('Roughness', 0.30), ('Radial Roughness', 0.42), ('Random Color', 0.25), ('Random Roughness', 0.2)):
    if n in h.inputs: h.inputs[n].default_value = val
nt.links.new(h.outputs[0], ou.inputs[0]); cv.materials.append(mh_)
# ---------------------------------------------------------------- estúdio
W = bpy.data.worlds.new('w'); cena.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (0.50, 0.66, 0.80, 1); W.node_tree.nodes['Background'].inputs[1].default_value = 0.45
cab = P('head'); alt = max((o.matrix_world @ Vector(c)).z for o in cena.objects if o.type == 'MESH' for c in o.bound_box)
me = bpy.data.meshes.new('fundo'); n = 24; pf = [(x, 1.6 * 1.0 if False else y, z) for x in (-6, 6) for (y, z) in [(-4, 0)] + [(1.2 + 1.2 * math.sin(a), 1.2 - 1.2 * math.cos(a)) for a in np.linspace(0, math.pi / 2, n)] + [(2.4, 6)]]; L = n + 2; me.from_pydata(pf, [], [(i, i + 1, L + i + 1, L + i) for i in range(L - 1)]); [setattr(q, 'use_smooth', True) for q in me.polygons]; mf = bpy.data.materials.new('f'); mf.use_nodes = True; bf = mf.node_tree.nodes['Principled BSDF']; bf.inputs['Base Color'].default_value = (0.30, 0.52, 0.68, 1); bf.inputs['Roughness'].default_value = 0.9; me.materials.append(mf); cena.collection.objects.link(bpy.data.objects.new('fundo', me))
def area(p, alvo, pot, tam, cor):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = pot; l.size = tam; l.color = cor; o = bpy.data.objects.new('a', l); o.location = p; o.rotation_euler = (Vector(alvo) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cena.collection.objects.link(o)
z = cab.z + 0.10; area((-1.1, -1.5, z + 0.75), (0, 0, z - 0.1), 46, 0.9, (1, 0.94, 0.87)); area((1.6, -1.1, z + 0.1), (0, 0, z - 0.2), 13, 1.5, (0.82, 0.91, 1)); area((0.9, 1.3, z + 0.7), (0, 0, z), 20, 0.9, (1, 0.97, 0.94)); area((0, -2.6, 1.2), (0, 0, 0.6), 22, 2.0, (1, 0.98, 0.95))
r = cena.render; r.engine = 'CYCLES'; cy = cena.cycles; cy.samples = int(arg('amostras', 64)); cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.use_adaptive_sampling = True; r.resolution_x, r.resolution_y = int(arg('larg', 640)), int(arg('alt', 800)); r.threads_mode = 'FIXED'; r.threads = int(arg('threads', 2)); cy.transparent_max_bounces = 16
cena.view_settings.view_transform = 'AgX'; cena.view_settings.look = 'AgX - Medium High Contrast'; r.filepath = arg('saida'); r.image_settings.file_format = 'PNG'; ('--seco' in A) or bpy.ops.render.render(write_still=True); print('PRONTO', arg('saida'), 'altura', round(alt, 2))
