"""Troca de roupa do Henrizinho. pijama() está em cenas_hospital; moletom(A) põe o moletom roxo por cima (sem simulação: segue o esqueleto)."""
import bpy, numpy as np, os, math
from mathutils import Matrix, Vector
AQ = os.path.dirname(os.path.abspath(__file__)); D = bpy.data
def sobe_barra(o, arm, quanto=.115, faixa=.20):
    """sentado, a barra sobe e pousa em cima do quadril em vez de ser furada pela coxa: comprime a parte de baixo e refaz os pesos pela altura nova"""
    from mathutils.kdtree import KDTree
    me = o.data; n = len(me.vertices); P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(float); bpy.context.view_layer.update(); quad = (o.matrix_world.inverted() @ arm.matrix_world @ arm.data.bones['thigh_l'].head_local).z; tr = (np.abs(P[:, 0]) < .20) & (P[:, 2] < quad + faixa); z0 = P[tr, 2].min(); z1 = quad + faixa
    W = [[(g.group, g.weight) for g in v.groups] for v in me.vertices]; kd = KDTree(n); [kd.insert(p, i) for i, p in enumerate(P)]; kd.balance(); Q = P.copy(); rib = .035; z = P[:, 2]
    novo = np.where(z < z0 + rib, z + quanto, z0 + rib + quanto + (z - z0 - rib) * (z1 - z0 - rib - quanto) / (z1 - z0 - rib)); Q[tr, 2] = novo[tr]; I = np.where(tr & (Q[:, 2] - P[:, 2] > .002))[0]
    for i in I:
        ac = {}
        for _, j, d in kd.find_n(Q[i], 6):
            for g, w in W[j]: ac[g] = ac.get(g, 0) + w / (d + .004)
        tot = sum(ac.values()); [o.vertex_groups[g].remove([int(i)]) for g, _ in W[i]]; [o.vertex_groups[g].add([int(i)], w / tot, 'REPLACE') for g, w in ac.items()]
    me.vertices.foreach_set('co', Q.astype(np.float32).ravel()); me.update()
def barra_chao(A, tempos=None, quanto=.150, faixa=.27, fofo=.016):
    """sentado NO CHÃO: a barra do moletom sobe até a cintura, faz uma dobra fofa e larga as coxas (antes ela virava um saco embaixo do quadril). tempos = [(s, 0..1)] anima a subida; sem tempos fica sempre em cima"""
    from mathutils.kdtree import KDTree
    o = A.O['camiseta']; me = o.data; arm = A.arm; n = len(me.vertices); P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(float); bpy.context.view_layer.update(); mi = o.matrix_world.inverted() @ arm.matrix_world; quad = (mi @ arm.data.bones['thigh_l'].head_local).z; cin = (mi @ arm.data.bones['pelvis'].head_local); tr = (np.abs(P[:, 0]) < .21) & (P[:, 2] < quad + faixa); z0 = P[tr, 2].min(); z1 = quad + faixa; alvo = quad + .045; q_ = max(quanto, alvo - z0); z = P[:, 2]; rib = .035
    k = np.clip((z - z0 - rib) / (z1 - z0 - rib), 0, 1); nz = np.where(z < z0 + rib, z + q_, z0 + rib + q_ + k * (z1 - z0 - rib - q_)); Q = P.copy(); Q[tr, 2] = nz[tr]; c = np.array([cin.x, P[tr, 1].mean()]); d = P[:, :2] - c; r = np.linalg.norm(d, axis=1) + 1e-6; b = np.sin(np.pi * np.clip(k, 0, 1)) ** .8 * fofo * (1 + .45 * np.sin(np.arctan2(d[:, 1], d[:, 0]) * 7 + 1.3) * (1 - k)) - .012 * (z < z0 + rib); Q[tr, :2] += (d / r[:, None] * b[:, None])[tr]
    nomes = {g.index: g.name for g in o.vertex_groups}; W = [[(g.group, g.weight) for g in v.groups] for v in me.vertices]; kd = KDTree(n); [kd.insert(p, i) for i, p in enumerate(P)]; kd.balance(); pel = o.vertex_groups['pelvis'].index if 'pelvis' in o.vertex_groups else None
    for i in np.where(tr)[0]:
        ac = {}
        for _, j, dd in kd.find_n(Q[i], 6):
            for g, w in W[j]: g = pel if pel is not None and nomes[g].startswith(('thigh', 'calf')) else g; ac[g] = ac.get(g, 0) + w / (dd + .004)
        tot = sum(ac.values()); [o.vertex_groups[g].remove([int(i)]) for g, _ in W[i]]; [o.vertex_groups[g].add([int(i)], w / tot, 'REPLACE') for g, w in ac.items()]
    # pesos alisados pela vizinhança da malha: a barra dobra inteira, sem dentes
    ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); G = len(o.vertex_groups); WM = np.zeros((n, G)); [WM.__setitem__((v.index, g.group), g.weight) for v in me.vertices for g in v.groups]; gr = np.bincount(ed.ravel(), minlength=n)[:, None] + 1e-9; I = np.where(tr)[0]
    for _ in range(14): So = np.zeros_like(WM); np.add.at(So, ed[:, 0], WM[ed[:, 1]]); np.add.at(So, ed[:, 1], WM[ed[:, 0]]); WM[I] = .4 * WM[I] + .6 * (So / gr)[I]
    for i in I:
        w = WM[i]; ks = np.argsort(-w)[:5]; t_ = w[ks].sum(); [o.vertex_groups[g.group].remove([int(i)]) for g in list(me.vertices[int(i)].groups)]; [o.vertex_groups[int(g)].add([int(i)], w[g] / t_, 'REPLACE') for g in ks if w[g] > 1e-4]
    for x in (o, bpy.data.objects['calca']):                                         # alisa só o que a dobra estragou, guardando o desenho original da roupa
        m = x.modifiers.new('dobra', 'CORRECTIVE_SMOOTH'); m.factor, m.iterations, m.smooth_type, m.rest_source = .5, 14, 'LENGTH_WEIGHTED', 'ORCO'; ia = next(j for j, y in enumerate(x.modifiers) if y.type == 'ARMATURE'); x.modifiers.move(len(x.modifiers) - 1, ia + 1)
    if not bpy.data.objects.get('piso_roupa'):                                       # o chão achata a roupa no contato, em vez de ela boiar ou atravessar
        pm = bpy.data.meshes.new('piso_roupa'); pm.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); pi = bpy.data.objects.new('piso_roupa', pm); bpy.context.scene.collection.objects.link(pi); pi.location = (*arm.matrix_world.translation[:2], .005); pi.hide_render = True; pm.materials.append(bpy.data.materials.get('piso_roupa') or bpy.data.materials.new('piso_roupa'))
    for x in (o, bpy.data.objects['calca']): m = x.modifiers.new('piso', 'SHRINKWRAP'); m.target = bpy.data.objects['piso_roupa']; m.wrap_method = 'NEAREST_SURFACEPOINT'; m.wrap_mode = 'OUTSIDE'; ia = next(j for j, y in enumerate(x.modifiers) if y.name == 'dobra'); x.modifiers.move(len(x.modifiers) - 1, ia + 1)
    if tempos is None: me.vertices.foreach_set('co', Q.astype(np.float32).ravel()); me.update(); return o
    o.shape_key_add(name='solto', from_mix=False); sk = o.shape_key_add(name='sentou', from_mix=False); sk.data.foreach_set('co', Q.astype(np.float32).ravel())
    for t, v in tempos: sk.value = v; sk.keyframe_insert('value', frame=t * 24)
    return o
def moletom(A, pos, giro, sentado=True):
    velha = A.O['camiseta']; D.objects.remove(velha, do_unlink=True)
    with D.libraries.load(AQ + '/moletom.blend') as (de, para): para.objects = ['moletom']
    o = para.objects[0]; o.name = 'camiseta'; bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(math.radians(giro), 4, 'Z'); next(m for m in o.modifiers if m.type == 'ARMATURE').object = A.arm; o['camisa'] = AQ + '/tex/moletom.png'; A.O['camiseta'] = o
    if sentado: sobe_barra(o, A.arm)
    for x in [x for x in D.objects if x.type == 'ARMATURE' and x != A.arm]: D.objects.remove(x, do_unlink=True)
    return o
def no_osso(A, os_, osso, M=None):
    """peças rígidas presas a um osso; M = de onde o ator foi criado (se não foi na origem). Sem parentesco: o exportador grava a matriz de cada quadro"""
    bpy.context.view_layer.update(); arm = A.arm; base = (arm.matrix_world @ arm.data.bones[osso].matrix_local).inverted(); R = [(o, base @ (M or Matrix()) @ o.matrix_world.copy()) for o in os_]
    def h(sc, dg=None):
        e = arm.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.matrix_world @ e.pose.bones[osso].matrix
        for o, r in R: o.matrix_world = m @ r
    bpy.app.handlers.frame_change_post.append(h); return os_
def _traz(nome):
    v = set(D.objects); bpy.ops.import_scene.gltf(filepath=AQ + f'/glb/{nome}.glb'); bpy.context.view_layer.update(); N = [o for o in D.objects if o not in v]; M = [o for o in N if o.type == 'MESH']
    for o in M: w = o.matrix_world.copy(); o.parent = None; o.data.transform(w); o.matrix_world = Matrix(); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    [D.objects.remove(o) for o in N if o.type != 'MESH']; return M
def capacete(A):
    """capacete azul preso na cabeça; o cabelo é abaixado para caber dentro dele"""
    import numpy as np
    P = _traz('capacete')
    for o in P:
        f = 'Object_4' in o.name or 'Object_6' in o.name or 'Object_7' in o.name; o.data.transform(Matrix.Translation((0, -.082, 1.362)) @ Matrix.Diagonal((.0665, .0515, .053 if f else .047, 1))); o.name = 'capacete_' + o.name[-3:]
        if len(o.data.polygons) > 20000: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = .4; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    from mathutils.bvhtree import BVHTree                                        # a alça passa por baixo do queixo, sem entrar na pele: cada trecho sai o quanto precisa, e os vizinhos acompanham
    pele = D.objects['corpo'].data; Mp = D.objects['corpo'].matrix_world; bv = BVHTree.FromPolygons([Mp @ x.co for x in pele.vertices], [x.vertices for x in pele.polygons]); PT, DS = [], []
    AL = [o for o in P if all(m and m.name in ('black', 'plastic_3') for m in o.data.materials)]
    for o in AL:
        for x in o.data.vertices:
            r = bv.find_nearest(x.co, .03)
            if r[0] is None: continue
            f = .006 + .005 * max(0, min(1, (1.24 - x.co.z) / .03)) - (x.co - r[0]).dot(r[1])
            if 0 < f < .03: PT.append(tuple(x.co)); DS.append(tuple(r[1] * f))
    if PT:
        PT, DS = np.array(PT), np.array(DS); PT, DS = PT[::max(1, len(PT) // 1500)], DS[::max(1, len(DS) // 1500)]
        for o in AL:
            for x in o.data.vertices:
                w = np.exp(-(((PT - np.array(x.co)) ** 2).sum(1)) / (2 * .009 ** 2)); t = w.sum()
                if t > .02: m = w * np.linalg.norm(DS, axis=1); x.co += Vector((DS * m[:, None]).sum(0) / (m.sum() + 1e-9)) * min(1, t)
    c = D.objects['cabelo'].data; n = len(c.points); v = np.empty(n * 3, np.float32); a = c.attributes['position'].data; a.foreach_get('vector', v); v = v.reshape(-1, 3); ce = np.array([0, -.062, 1.325]); ra = np.array([.101, .119, .121]); d = (v - ce) / ra; l = np.linalg.norm(d, axis=1); k = np.clip((v[:, 2] - 1.318) / .03, 0, 1); f = np.where(l > 1, 1 / l, 1); f = 1 + (f - 1) * k; v = ce + (v - ce) * f[:, None]; a.foreach_set('vector', v.astype(np.float32).ravel()); c.update_tag(); return no_osso(A, P, 'head')
def gruda(o, roupa):
    """malha que acompanha a roupa: cada ponto fica preso ao triângulo mais perto do pano (posição e altura sobre ele)"""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    V0 = np.array([roupa.matrix_world @ v.co for v in roupa.data.vertices]); roupa.data.calc_loop_triangles(); T = np.array([t.vertices for t in roupa.data.loop_triangles]); bv = BVHTree.FromPolygons([Vector(v) for v in V0], T.tolist()); P = np.array([v.co for v in o.data.vertices]); I, B = [], []
    def base(V, I): a, b, c = V[T[I, 0]], V[T[I, 1]], V[T[I, 2]]; n = np.cross(b - a, c - a); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; return a, b - a, c - a, n
    I = np.array([bv.find_nearest(Vector(p))[2] for p in P]); a, u, v, n = base(V0, I); M = np.stack([u, v, n], 2); K_ = np.linalg.solve(M, (P - a)[..., None])[..., 0]; o['viva'] = 1
    def h(sc, dg=None):
        e = roupa.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); V = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', V); W = np.array(e.matrix_world); V = V.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; e.to_mesh_clear(); a, u, v, n = base(V, I); o.data.vertices.foreach_set('co', (a + u * K_[:, :1] + v * K_[:, 1:2] + n * K_[:, 2:]).astype(np.float32).ravel()); o.data.update()
    bpy.app.handlers.frame_change_post.append(h); return o
def alca(roupa, lado, mat):
    """alça da mochila: sai de trás do ombro, desce pelo peito e volta por baixo do braço, encostada no pano"""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    bv = BVHTree.FromPolygons([roupa.matrix_world @ v.co for v in roupa.data.vertices], [tuple(p.vertices) for p in roupa.data.polygons]); e = lado; Q = []
    for x, y, z in ((.090, .30, 1.06), (.095, .30, 1.13), (.098, .16, 1.30), (.100, .02, 1.40), (.104, -.12, 1.34), (.110, -.26, 1.20), (.118, -.30, 1.08), (.126, -.30, .99), (.150, -.28, .925), (.26, -.16, .895), (.32, -.02, .885), (.26, .12, .880), (.15, .26, .875), (.085, .30, .872)):
        o = Vector((e * min(x, .11) * .8, -.02, min(z, 1.06) if z > .95 else z)); d = (Vector((e * x, y, z)) - o).normalized(); h = bv.ray_cast(o, d, .5); Q.append(np.array(h[0] + d * .004) if h[0] else None)
    Q = [p for p in Q if p is not None]; C = []
    G = np.concatenate([[2 * Q[0] - Q[1]], Q, [2 * Q[-1] - Q[-2]]])
    for i in range(1, len(G) - 2):
        for u in np.linspace(0, 1, 9, endpoint=False): a, b, c, d = G[i - 1:i + 3]; C.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    C = np.array(C + [G[-2]]); N = []
    for i, p in enumerate(C): r = bv.find_nearest(Vector(p)); n = np.array(p - np.array([0, -.02, p[2] if p[2] < 1.06 else 1.0])); n /= np.linalg.norm(n); C[i] = np.array(r[0]) + n * .0035; N.append(n)
    for _ in range(4): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; V, F, U = [], [], []; w, g = .0145, .0045; dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    for p, t, n in zip(C, T, N): l = np.cross(t, n); l /= np.linalg.norm(l); n = np.cross(l, t); V += [p - l * w, p - l * w * .9 + n * g, p + l * w * .9 + n * g, p + l * w]
    for i in range(len(C) - 1):
        for j in range(3): F.append((4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4)); U += [(j / 3, dist[i] * 20), ((j + 1) / 3, dist[i] * 20), ((j + 1) / 3, dist[i + 1] * 20), (j / 3, dist[i + 1] * 20)]
    me = D.meshes.new('alca'); me.from_pydata([tuple(v) for v in V], [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[i], 'uv', x) for i, x in enumerate(U)]; me.materials.append(mat); o = D.objects.new('alca', me); bpy.context.scene.collection.objects.link(o)
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return o
def mochila(A, osso='spine_03', lanterna=True):
    """mochila verde de lona; as alças são nossas e acompanham o moletom"""
    import bmesh, quarto as q, cenarios as K
    P = _traz('mochila'); roupa = A.O['camiseta']
    for o in P:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 1.30], context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.transform(Matrix.Translation((0, .158, .985)) @ Matrix.Rotation(math.radians(5), 4, 'X') @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Diagonal((.074, .080, .074, 1)) @ Matrix.Translation((0, 0, -.55))); o.name = 'mochila'
    m = K.cor('lona_alca', (74, 66, 34), .85)
    for e in (1, -1): gruda(alca(roupa, e, m), roupa)
    if lanterna:
        L = [q.tubo('lanterna', [(-.122, .172, .96), (-.122, .172, 1.03)], .0155, K.cor('lant_c', (26, 27, 30), .4)), q.tubo('lanterna', [(-.122, .172, .935), (-.122, .172, .965)], .021, K.cor('lant_b', (40, 42, 46), .35)), q.tubo('lanterna', [(-.122, .172, 1.03), (-.108, .172, 1.075), (-.088, .166, 1.09)], .003, m)]; P += L
    return no_osso(A, P, osso)
FILHO = dict(pelvis='spine_01', spine_01='spine_02', spine_02='spine_03', spine_03='neck_01', neck_01='head', **{f'{a}_{l}': f'{b}_{l}' for l in 'lr' for a, b in (('clavicle', 'upperarm'), ('upperarm', 'lowerarm'), ('lowerarm', 'hand'), ('thigh', 'calf'), ('calf', 'foot'))})
def moletom_gente(g, img, d=.012):
    """o mesmo moletom num figurante (K.Gente): leva cada vértice do esqueleto do Henrizinho para o dele (só posição das juntas), e a roupa de baixo encolhe"""
    import cenarios as K; bpy.context.view_layer.update(); antes = set(D.objects)
    with D.libraries.load(AQ + '/moletom.blend') as (de, para): para.objects = ['moletom']
    o = para.objects[0]; o.name = f'moletom_{g.arm.name}'; bpy.context.scene.collection.objects.link(o); md = next(m for m in o.modifiers if m.type == 'ARMATURE'); me = o.data; J = {k: np.array(v) for k, v in __import__('json').load(open(AQ + '/moletom_juntas.json')).items()}; bg = g.arm.data.bones
    bpy.context.view_layer.update(); ph = lambda n: J[n]; pg = lambda n: np.array(g.arm.matrix_world @ bg[n].head_local); Z0 = Matrix.Rotation(math.radians(g.giro), 4, 'Z'); T = {}
    def certo(n):
        for a, b in (('upperarm', 'upperarm'), ('lowerarm', 'lowerarm'), ('hand', 'lowerarm'), ('thigh', 'pelvis'), ('calf', 'pelvis')):
            if n.startswith(a): return b if b == 'pelvis' else f'{b}_{n[-1]}'
        return n if n in FILHO and n in bg else 'spine_03' if n not in ('head',) else 'neck_01'
    for n in J:
        k = certo(n)
        c = FILHO[k]; a = Vector(ph(c) - ph(k)); b = Z0.inverted().to_3x3() @ Vector(pg(c) - pg(k)); R = Z0.to_3x3() @ a.rotation_difference(b).to_matrix(); e = min(1.25, max(.85, b.length / a.length)); T[n] = (np.array(R) * e, pg(k) - np.array(R) @ ph(k) * e)
    Mw = np.array(o.matrix_world); G_ = {x.index: x.name for x in o.vertex_groups}; nv = len(me.vertices); P = np.array([v.co[:] for v in me.vertices]) @ Mw[:3, :3].T + Mw[:3, 3]; Q = np.zeros((nv, 3)); W = np.zeros(nv)
    for v in me.vertices:
        for x in v.groups:
            n = G_[x.group]
            if n in T and x.weight > 0: R, t = T[n]; Q[v.index] += x.weight * (R @ P[v.index] + t); W[v.index] += x.weight
    Q /= np.maximum(W, 1e-6)[:, None]; zp = pg('pelvis')[2] + .02; b_ = Q[:, 2] < zp; Q[b_, 2] = zp + (Q[b_, 2] - zp) * .42; o.parent = None; o.matrix_world = Matrix(); me.vertices.foreach_set('co', Q.ravel()); me.update()
    for x in list(o.vertex_groups):
        k = certo(x.name) if x.name in J else 'spine_03'
        if k == x.name: continue
        y = o.vertex_groups.get(k) or o.vertex_groups.new(name=k)
        for v in me.vertices:
            for z in v.groups:
                if z.group == x.index and z.weight > 0: y.add([v.index], z.weight, 'ADD')
        o.vertex_groups.remove(x)
    md.object = g.arm; me.materials.clear(); me.materials.append(K.foto('pano_' + os.path.basename(img)[:-4], img, .9)); o['viva'] = 1; g.O['moletom'] = o
    for x in set(D.objects) - antes - {o}: D.objects.remove(x, do_unlink=True)
    # a camiseta e o braço de baixo recuam para não furar
    zq = pg('pelvis')[2]; pul = [pg('hand_l'), pg('hand_r')]
    for nm in ('roupa', 'corpo'):
        b = g.O.get(nm)
        if not b: continue
        L = b.matrix_world; N_ = np.array([v.normal[:] for v in b.data.vertices]); Gb = {x.index: x.name for x in b.vertex_groups}; s_ = L.to_scale()[0]; co = np.array([v.co[:] for v in b.data.vertices]); w3 = np.array([L @ v.co for v in b.data.vertices])
        w = np.array([sum(x.weight for x in v.groups if any(k in Gb[x.group] for k in ('upperarm', 'lowerarm', 'clavicle', 'spine', 'breast', 'pelvis'))) for v in b.data.vertices]); w *= np.clip((w3[:, 2] - zq + .06) / .06, 0, 1) if nm == 'roupa' else np.clip((np.minimum(*[np.linalg.norm(w3 - p, axis=1) for p in pul]) - .05) / .05, 0, 1); w *= np.clip((pg('neck_01')[2] + .01 - w3[:, 2]) / .03, 0, 1)
        co -= N_ * (d / s_ * w)[:, None]; b.data.vertices.foreach_set('co', co.ravel()); b.data.update()
    print('MOLETOM GENTE', nv, np.round(Q.min(0), 2), np.round(Q.max(0), 2)); return o
