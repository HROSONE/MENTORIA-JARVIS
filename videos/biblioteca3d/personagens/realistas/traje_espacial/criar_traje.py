"""Traje espacial HRYZ do Henrizinho, parte 2 (Blender): veste o esqueleto do davi.glb, faz luvas a partir da mão dele, capacete de vidro, mochila de oxigênio, caixa do peito, anéis e lanternas.
uso: blender -b --python criar_traje.py -- traje.npz traje_espacial.glb [foto.png]"""
import bpy, bmesh, sys, os, math, numpy as np
from mathutils import Vector, Matrix
npz, sai, *foto = sys.argv[sys.argv.index('--') + 1:]; AQ = os.path.dirname(os.path.abspath(__file__)); D = np.load(npz)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=AQ + '/../davi.glb')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); corpo = bpy.data.objects['corpo']; col = bpy.context.scene.collection; NOVOS = []
def mat(n, cor, rug=.7, met=0., alfa=1., emi=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = met; b.inputs['Alpha'].default_value = alfa
    if emi: b.inputs['Emission Color'].default_value = (*cor, 1); b.inputs['Emission Strength'].default_value = emi
    if alfa < 1: m.blend_method = 'BLEND'
    return m
M = dict(tecido=mat('traje_tecido', (.80, .79, .76), .85), bota=mat('traje_bota', (.62, .62, .61), .7), sola=mat('traje_sola', (.045, .047, .05), .85), luva=mat('traje_luva', (.66, .66, .65), .7), casco=mat('traje_casco', (.84, .84, .83), .32), escuro=mat('traje_escuro', (.035, .038, .045), .5), metal=mat('traje_metal', (.55, .57, .60), .32, 1.), azul=mat('traje_azul', (.05, .36, .70), .45), vidro=mat('traje_vidro', (.75, .86, .95), .03, 0., .10), luz=mat('traje_luz', (1., .95, .85), .3, 0, 1, 2.), tela=mat('traje_tela', (.10, .75, .85), .3, 0, 1, 1.2), placa=mat('traje_placa', (.86, .86, .85), .4), laranja=mat('traje_laranja', (.85, .23, .04), .5))
def prende(o, W):
    for n, w in W.items():
        g = o.vertex_groups.new(name=n)
        if isinstance(w, float): g.add(range(len(o.data.vertices)), w, 'REPLACE')
        else:
            q = np.round(w, 3)
            for u in np.unique(q[q > .004]): g.add(np.nonzero(q == u)[0].tolist(), float(u), 'REPLACE')
    o.parent = arm; m = o.modifiers.new('arm', 'ARMATURE'); m.object = arm; NOVOS.append(o); return o
def de_malha(n, v, t, m):
    me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], t.tolist()); me.materials.append(M[m]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(n, me); col.objects.link(o); return o
def enxuga(o, r):
    bpy.context.view_layer.objects.active = o; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = r; bpy.ops.object.modifier_apply(modifier='d')
o = de_malha('traje_tecido', D['tecido_v'], D['tecido_t'], 'tecido'); prende(o, {k[9:]: D[k] for k in D.files if k.startswith('tecido_w_')})
o.modifiers.remove(o.modifiers['arm']); enxuga(o, .42); o.modifiers.new('arm', 'ARMATURE').object = arm
for p, r in (('bota', .4), ('sola', .5)):
    o = de_malha('traje_' + p, D[p + '_v'], D[p + '_t'], p); enxuga(o, r); V = np.array([v.co for v in o.data.vertices]); l = V[:, 0] > 0; k = np.clip((-V[:, 1] - .095) / .05, 0, 1); c = np.clip((V[:, 2] - .085) / .07, 0, 1); W = {}
    for s, m in (('l', l), ('r', ~l)): W['calf_' + s] = m * c; W['foot_' + s] = m * (1 - c) * (1 - k); W['ball_' + s] = m * (1 - c) * k
    prende(o, W)
# luvas: a mão dele engrossada, lisa, com punho
bpy.ops.object.select_all(action='DESELECT'); l = corpo.copy(); l.data = corpo.data.copy(); col.objects.link(l); l.shape_key_clear(); l.name = 'traje_luva'; l.data.materials.clear(); l.data.materials.append(M['luva'])
G = {g.index: g.name for g in l.vertex_groups}; b = bmesh.new(); b.from_mesh(l.data); MW = l.matrix_world; dl = b.verts.layers.deform.active
def na_mao(v): return sum(w for i, w in v[dl].items() if G[i].split('_')[0] in ('hand', 'index', 'middle', 'ring', 'pinky', 'thumb')) > .30
bmesh.ops.delete(b, geom=[v for v in b.verts if not na_mao(v)], context='VERTS'); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0003)
for _ in range(2): bmesh.ops.smooth_vert(b, verts=b.verts, factor=.35, use_axis_x=True, use_axis_y=True, use_axis_z=True)
b.normal_update(); esc = MW.to_scale().x
for v, n in [(v, v.normal.copy()) for v in b.verts]: v.co += n * (.0062 / esc)
bmesh.ops.subdivide_edges(b, edges=b.edges, cuts=1, use_grid_fill=True, smooth=.6); b.to_mesh(l.data); b.free(); l.data.polygons.foreach_set('use_smooth', [True] * len(l.data.polygons)); NOVOS.append(l); l_ = l
# peças rígidas
def peca(n, m, osso, faz, bisel=0., liso=True, mw=Matrix()):
    me = bpy.data.meshes.new(n); b = bmesh.new(); faz(b)
    if bisel: bmesh.ops.bevel(b, geom=[e for e in b.edges if e.calc_face_angle(0) > .6], offset=bisel, segments=3, affect='EDGES', profile=.6)
    b.transform(mw); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); me.materials.append(M[m]); me.polygons.foreach_set('use_smooth', [liso] * len(me.polygons)); o = bpy.data.objects.new(n, me); col.objects.link(o); 
    if liso:
        me.set_sharp_from_angle(angle=.7)
    return prende(o, {osso: 1.})
T = lambda *p: Matrix.Translation(p); R = lambda a, e: Matrix.Rotation(a, 4, e)
def cubo(sx, sy, sz): return lambda b: (bmesh.ops.create_cube(b, size=1.), bmesh.ops.scale(b, vec=(sx, sy, sz), verts=b.verts))
def cil(r, h, seg=32, r2=None): return lambda b: bmesh.ops.create_cone(b, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
def toro(R_, r, sx=1., sy=1., n=64, k=14):
    def f(b):
        V = [[b.verts.new(((R_ + r * math.cos(q)) * math.cos(a) * sx, (R_ + r * math.cos(q)) * math.sin(a) * sy, r * math.sin(q))) for q in [2 * math.pi * j / k for j in range(k)]] for a in [2 * math.pi * i / n for i in range(n)]]
        for i in range(n):
            for j in range(k): b.faces.new((V[i][j], V[(i + 1) % n][j], V[(i + 1) % n][(j + 1) % k], V[i][(j + 1) % k]))
    return f
def tubo(P, r, k=14, n=72, gomo=.035, larg=1.):
    P = [Vector(p) for p in P]
    def cr(t):
        t *= len(P) - 1; i = min(int(t), len(P) - 2); u = t - i; a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]; return .5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
    def f(b):
        A = None; X = Vector((0, 0, 1))
        for i in range(n + 1):
            c = cr(i / n); t = (cr(min(1, i / n + .01)) - cr(max(0, i / n - .01))).normalized(); X = (X - t * X.dot(t)); X = X.normalized() if X.length > .01 else t.orthogonal().normalized(); Y = t.cross(X); g = r * (1 + gomo * math.cos(i * math.pi)); N = [b.verts.new(c + (X * math.cos(q) * larg + Y * math.sin(q)) * g) for q in [2 * math.pi * j / k for j in range(k)]]
            if A: [b.faces.new((A[j], A[(j + 1) % k], N[(j + 1) % k], N[j])) for j in range(k)]
            A = N
    return f
C = Vector((0, -.050, 1.330)); RV = .168; PE = 'spine_03'
def esfera(r, corta, dentro=False):
    def f(b):
        bmesh.ops.create_uvsphere(b, u_segments=72, v_segments=48, radius=r); bmesh.ops.scale(b, vec=(1, 1.03, 1.04), verts=b.verts)
        # plano que separa o vidro (frente) do casco (atrás e em cima)
        n = Vector((0, 1, .28)).normalized(); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=n * .035, plane_no=n, clear_outer=corta == 'vidro', clear_inner=corta == 'casco'); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, -.137), plane_no=(0, 0, 1), clear_inner=True)
    return f
peca('traje_vidro', 'vidro', PE, esfera(RV, 'vidro'), mw=T(*C)); peca('traje_casco', 'casco', PE, esfera(RV + .007, 'casco'), mw=T(*C)); peca('traje_forro', 'escuro', PE, esfera(RV - .004, 'casco'), mw=T(*C))
n = Vector((0, 1, .28)).normalized(); rr = math.sqrt(RV ** 2 - .035 ** 2); aro = n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
peca('traje_aro', 'metal', PE, toro(rr + .004, .0075, 1., 1.035, 80), mw=T(*(C + n * .035)) @ aro); peca('traje_aro2', 'azul', PE, toro(rr + .006, .0060, 1., 1.035, 80), mw=T(*(C + n * .050)) @ aro)
peca('traje_gola', 'metal', PE, toro(.121, .0125, 1.0, .98, 72), mw=T(0, -.040, 1.187)); peca('traje_gola2', 'casco', PE, toro(.129, .0165, 1.02, .98, 72), mw=T(0, -.036, 1.165)); peca('traje_gola3', 'escuro', PE, toro(.118, .009, 1., .98, 72), mw=T(0, -.041, 1.201))
for s in (1, -1):
    b0 = C + Vector((s * .176, .050, .030)); peca('traje_lant%d' % s, 'casco', PE, cil(.021, .062), .005, mw=T(*b0) @ R(math.pi / 2, 'X')); peca('traje_lantv%d' % s, 'luz', PE, cil(.016, .004), mw=T(*(b0 - Vector((0, .0325, 0)))) @ R(math.pi / 2, 'X')); peca('traje_lanta%d' % s, 'escuro', PE, toro(.018, .003), mw=T(*(b0 - Vector((0, .032, 0)))) @ R(math.pi / 2, 'X'))
# mochila de oxigênio
peca('traje_mochila', 'casco', PE, cubo(.285, .135, .40), .032, mw=T(0, .200, 1.015)); peca('traje_moch_fundo', 'escuro', PE, cubo(.24, .11, .06), .014, mw=T(0, .195, .806)); peca('traje_moch_topo', 'azul', PE, cubo(.291, .10, .020), .006, mw=T(0, .206, 1.135)); peca('traje_moch_tampa', 'placa', PE, cubo(.205, .02, .235), .010, mw=T(0, .266, .985)); peca('traje_moch_costas', 'escuro', PE, cubo(.22, .06, .33), .012, mw=T(0, .135, 1.01))
for k in range(5): peca('traje_grade%d' % k, 'escuro', PE, cubo(.12, .006, .006), .0015, mw=T(0, .277, .885 + k * .012))
peca('traje_antena', 'escuro', PE, cil(.0028, .17, 10, .0016), mw=T(.105, .215, 1.295)); peca('traje_antenab', 'metal', PE, cil(.008, .024, 16), .002, mw=T(.105, .215, 1.222))
# caixa do peito
peca('traje_peito', 'casco', PE, cubo(.168, .052, .108), .013, mw=T(0, -.147, .985) @ R(-.10, 'X')); peca('traje_peitob', 'escuro', PE, cubo(.178, .030, .118), .010, mw=T(0, -.130, .985) @ R(-.10, 'X')); fr = T(0, -.147, .985) @ R(-.10, 'X') @ T(0, -.0265, 0)
peca('traje_visor', 'tela', PE, cubo(.052, .003, .026), .003, mw=fr @ T(-.044, 0, .026)); peca('traje_visorb', 'escuro', PE, cubo(.060, .003, .034), .003, mw=fr @ T(-.044, .0012, .026))
for k, (x, z, m) in enumerate(((.022, .028, 'laranja'), (.046, .028, 'metal'), (.068, .028, 'metal'))): peca('traje_botao%d' % k, m, PE, cil(.0085, .013, 24), .002, mw=fr @ T(x, -.004, z) @ R(math.pi / 2, 'X'))
for s in (1, -1):
    peca('traje_mang%d' % s, 'azul' if s > 0 else 'escuro', PE, tubo([(s * .072, -.150, .945), (s * .122, -.166, .925), (s * .182, -.090, .928), (s * .192, .020, .945), (s * .150, .150, .960)], .0105)); peca('traje_bocal%d' % s, 'metal', PE, cil(.0145, .022, 24), .003, mw=T(s * .074, -.151, .945) @ R(math.pi / 2, 'Y'))
    peca('traje_alca%d' % s, 'escuro', PE, tubo([(s * .075, -.136, 1.030), (s * .090, -.134, 1.085), (s * .104, -.060, 1.168), (s * .104, .060, 1.170), (s * .098, .150, 1.120)], .0085, 12, 40, 0., 1.))
peca('traje_cinto', 'metal', 'spine_01', toro(.150, .0100, 1.155, .915, 72), mw=T(0, .002, .872)); peca('traje_cinto2', 'escuro', 'pelvis', toro(.150, .0080, 1.15, .91, 72), mw=T(0, .002, .855))
for s, l in ((1, 'l'), (-1, 'r')):
    a, b = Vector((s * .301, -.015, .919)), Vector((s * .412, -.175, .811)); q = (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    peca('traje_pulso_' + l, 'metal', 'lowerarm_' + l, toro(.0475, .0085, n=48), mw=T(*(a + (b - a) * .880)) @ q); peca('traje_pulsob_' + l, 'azul', 'lowerarm_' + l, toro(.0480, .0070, n=48), mw=T(*(a + (b - a) * .815)) @ q); peca('traje_punho_' + l, 'luva', 'lowerarm_' + l, cil(.044, .040, 40, .036), .004, mw=T(*(a + (b - a) * .955)) @ q)
def uvplaca(o, eixo_u, inv=1):
    V = np.array([v.co for v in o.data.vertices]); u, z = V[:, eixo_u], V[:, 2]; uv = o.data.uv_layers.new(name='UVMap'); a, b = u.min(), u.max(); c, d = z.min(), z.max()
    for L in o.data.loops: k = (u[L.vertex_index] - a) / (b - a); uv.data[L.index].uv = ((k if inv > 0 else 1 - k), (z[L.vertex_index] - c) / (d - c))
# marcas: chapas finas com UV (a imagem entra no Three.js)
M['marca1'] = mat('marca_peito', (1, 1, 1), .5); M['marca2'] = mat('marca_costas', (1, 1, 1), .5); M['marca3'] = mat('marca_bandeira', (1, 1, 1), .7)
uvplaca(peca('marca_peito', 'marca1', PE, cubo(.118, .0016, .034), mw=fr @ T(0, -.0006, -.020)), 0); uvplaca(peca('marca_costas', 'marca2', PE, cubo(.168, .0016, .090), mw=T(0, .2768, 1.035)), 0, -1)
print('PECAS', len(NOVOS), 'TRIANGULOS', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in NOVOS))
# o esqueleto do GLB tem escala e posição próprias: as peças vão para o espaço dele
for o in NOVOS:
    if o is not l_: o.data.transform(arm.matrix_world.inverted()); o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix()
# junta por material: menos chamadas de desenho
bpy.context.view_layer.update(); por = {}
for o in NOVOS: por.setdefault(o.data.materials[0].name, []).append(o)
FIM = []
for n, L in por.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
    if len(L) > 1: bpy.ops.object.join()
    L[0].name = n; FIM.append(L[0])
if foto:
    for n in ('roupa', 'sapatos', 'Icosphere'): 
        if n in bpy.data.objects: bpy.data.objects[n].hide_render = True
    g = corpo.vertex_groups.new(name='some'); g.add([v.index for v in corpo.data.vertices if (corpo.matrix_world @ v.co).z < 1.17], 1., 'REPLACE'); m = corpo.modifiers.new('m', 'MASK'); m.vertex_group = 'some'; m.invert_vertex_group = True
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 520, 860; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .62, .5, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; sl = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sl.data.energy = 3.2; sl.data.angle = .02; sl.rotation_euler = (.9, .2, -.6); col.objects.link(sl); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); col.objects.link(cam); sc.camera = cam; cam.data.lens = 70
    for k, (x, y, z, a) in enumerate(((.9, -3.0, 1.25, .76), (-1.9, 2.4, 1.35, .80), (.35, -1.35, 1.35, 1.18))): cam.location = (x, y, z); cam.rotation_euler = (Vector((0, 0, a)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = foto[0] + '_%d.png' % k; bpy.ops.render.render(write_still=True)
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True)
for o in FIM: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=sai, use_selection=True, export_animations=False, export_yup=True, export_apply=False); print('SALVO', os.path.getsize(sai) // 1024, 'KB')
