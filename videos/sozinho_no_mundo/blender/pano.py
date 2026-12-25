"""PANO DO MOLETOM sentado: tecido simulado da barriga para baixo (a parte de cima segue o esqueleto). Usar depois de A.gravar e antes de A.ligar:
    pano.veste(A, 'h4', f1)               a cena inteira sentado
    pano.veste(A, 'i9', f1, de=72)        só simula a partir do quadro 72 (corte dentro da cena); antes disso segue o esqueleto
Guarda em $CACHE/pano_<cena>_<assinatura>.pc2; muda sozinho se a pose mudar."""
import bpy, numpy as np, os, struct, math, hashlib
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
D = bpy.data
PRE, ASSENTA = 64, 26


def _malha(o, dg):
    e = o.evaluated_get(dg); m = e.to_mesh(); v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); W = np.array(o.matrix_world); r = (v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]).astype(np.float32); e.to_mesh_clear(); return r


def _ilhas(me):
    n = len(me.vertices); ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); r = np.arange(n)
    while True:
        m = np.minimum(r[ed[:, 0]], r[ed[:, 1]]); q = r.copy(); np.minimum.at(q, ed[:, 0], m); np.minimum.at(q, ed[:, 1], m); q = q[q]
        if (q == r).all(): return r, ed
        r = q


def cos_justo(A):
    """a cintura da calça acompanha a cintura do corpo quando ele dobra (antes o cós abria como um balde)"""
    from mathutils.kdtree import KDTree
    o, col, arm = A.O['calca'], A.O['colisor'], A.arm; bpy.context.view_layer.update(); W = o.matrix_world; Wc = col.matrix_world; quad = (arm.matrix_world @ arm.data.bones['thigh_l'].head_local).z; kd = KDTree(len(col.data.vertices)); [kd.insert(Wc @ v.co, v.index) for v in col.data.vertices]; kd.balance(); Gc = {g.index: g.name for g in col.vertex_groups}; G = {g.index: g.name for g in o.vertex_groups}; g_ = o.vertex_groups.new(name='cos'); alto = max((W @ v.co).z for v in o.data.vertices)
    for v in o.data.vertices:
        z = (W @ v.co).z; k = max(0., min(1., (z - (alto - .10)) / .06)); k = k * k * (3 - 2 * k)
        if k <= 0: continue
        n = {}
        for _, i, d in kd.find_n(W @ v.co, 4):
            for g in col.data.vertices[i].groups:
                m = Gc[g.group]
                if m.startswith(('spine', 'pelvis')): n[m] = n.get(m, 0) + g.weight / (d + .004)
        t = sum(n.values()) or 1; a = {G[g.group]: g.weight * (1 - k) for g in v.groups if G[g.group] in arm.data.bones}
        for m, w in n.items(): a[m] = a.get(m, 0) + k * w / t
        [o.vertex_groups[i].remove([v.index]) for i in [g.group for g in v.groups]]
        for m, w in a.items():
            if w > 1e-4: (o.vertex_groups.get(m) or o.vertex_groups.new(name=m)).add([v.index], w, 'REPLACE')
        g_.add([v.index], k, 'REPLACE')
    m = o.modifiers.new('cos', 'SHRINKWRAP'); m.target = col; m.wrap_method = 'NEAREST_SURFACEPOINT'; m.wrap_mode = 'ABOVE_SURFACE'; m.offset = .005; m.vertex_group = 'cos'; ia = next(j for j, y in enumerate(o.modifiers) if y.type == 'ARMATURE'); o.modifiers.move(len(o.modifiers) - 1, ia + 1)


def forro(A):
    """barriga de pano roxo por baixo do moletom: fecha o vão entre a barra e o cós quando ele dobra o corpo"""
    import bmesh
    col, arm = A.O['colisor'], A.arm; W = col.matrix_world; quad = (arm.matrix_world @ arm.data.bones['thigh_l'].head_local).z; f = col.copy(); f.data = col.data.copy(); f.name = 'forro'; bpy.context.scene.collection.objects.link(f); f.hide_render = f.hide_viewport = False; bm = bmesh.new(); bm.from_mesh(f.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not (quad + .015 < (W @ v.co).z < quad + .26) or abs(v.co.x) > .15 or v.co.y > -.02], context='VERTS'); bm.to_mesh(f.data); bm.free(); m = D.materials.get('forro_moletom') or D.materials.new('forro_moletom'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.085, .028, .235, 1); b.inputs['Roughness'].default_value = .95; f.data.materials.clear(); f.data.materials.append(m); [setattr(q, 'use_smooth', True) for q in f.data.polygons]; [setattr(q, 'material_index', 0) for q in f.data.polygons]
    if not f.data.uv_layers: f.data.uv_layers.new()
    f['viva'] = 1; return f


def virilha(A):
    """tira o amassado pontudo entre as pernas da calça"""
    o, arm = A.O['calca'], A.arm; W = o.matrix_world; quad = (arm.matrix_world @ arm.data.bones['thigh_l'].head_local).z; g = o.vertex_groups.new(name='virilha'); x0 = W.translation
    for v in o.data.vertices:
        k = max(0., 1 - abs(v.co.x) / .075) * max(0., 1 - abs((W @ v.co).z - quad + .045) / .12)
        if k > 0: g.add([v.index], min(1., k * 1.8), 'REPLACE')
    m = o.modifiers.new('virilha', 'CORRECTIVE_SMOOTH'); m.factor, m.iterations, m.smooth_type, m.rest_source, m.vertex_group = .6, 30, 'SIMPLE', 'ORCO', 'virilha'


def veste(A, nome, f1, f0=0, de=None, piso=0.0, solto=.04, preso=.30, qualidade=7, dobra=12.0, atrito=.2, massa=.6):
    o = A.O['camiseta']; me = o.data; arm = A.arm; s = bpy.context.scene; de = f0 if de is None else de; n = len(me.vertices); bpy.context.view_layer.update(); cos_justo(A); virilha(A); forro(A)
    P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(float); quad = (o.matrix_world.inverted() @ arm.matrix_world @ arm.data.bones['thigh_l'].head_local).z; ilha, ed = _ilhas(me); casca = ilha == np.bincount(ilha).argmax(); mangas = np.abs(P[:, 0]) > .21
    k = np.clip((P[:, 2] - quad - solto) / (preso - solto), 0, 1); w = k * k * (3 - 2 * k); w[mangas | ~casca] = 1
    # a coxa não puxa o pano: quem segura a barra é a cintura
    G = {g.index: g.name for g in o.vertex_groups}; pel = o.vertex_groups['pelvis']
    for v in me.vertices:
        if mangas[v.index]: continue
        t = sum(g.weight for g in v.groups if G[g.group].startswith(('thigh', 'calf'))); 
        if t > 0: [o.vertex_groups[i].remove([v.index]) for i in [g.group for g in v.groups if G[g.group].startswith(('thigh', 'calf'))]]; pel.add([v.index], t, 'ADD')
    ac = arm.animation_data.action; ch = hashlib.md5((str([(c.data_path[-40:], c.array_index, [round(p.co[1], 3) for p in c.keyframe_points if p.co[0] >= de][::7]) for c in ac.fcurves]) + str((f0, f1, de, solto, preso, qualidade, n, PRE, 'cos2', dobra, atrito, massa))).encode()).hexdigest()[:8]; arq = os.path.join(os.environ.get('CACHE', '/tmp/cache'), f'pano_{nome}_{ch}.pc2')
    if not os.path.exists(arq):
        pn = o.vertex_groups.new(name='preso'); [pn.add([i], float(x), 'REPLACE') for i, x in enumerate(w) if x > 0]; Q = []
        for f in range(f0, de): s.frame_set(f); Q.append(_malha(o, bpy.context.evaluated_depsgraph_get()))
        # passagem do repouso (em pé) até a primeira pose, só para o pano cair direito
        b = ac.copy(); arm.animation_data.action = b
        for c in b.fcurves:
            v0 = c.evaluate(de); [c.keyframe_points.remove(p, fast=True) for p in reversed([p for p in c.keyframe_points if p.co[0] < de])]; rep = 1. if c.data_path.endswith('rotation_quaternion') and c.array_index == 0 else 0.
            for t, v in ((de - PRE, rep), (de - ASSENTA, v0)): p = c.keyframe_points.insert(t, v); p.interpolation = 'SINE'; p.easing = 'EASE_IN_OUT'
            c.update()
        pm = D.meshes.new('piso_pano'); x, y = arm.matrix_world.translation[:2]; pm.from_pydata([(x - 3, y - 3, piso), (x + 3, y - 3, piso), (x + 3, y + 3, piso), (x - 3, y + 3, piso)], [], [(0, 1, 2, 3)]); pi = D.objects.new('piso_pano', pm); s.collection.objects.link(pi); cols = [(A.O['colisor'], .004), (A.O['calca'], .0035), (pi, .004)]
        for x_, e in cols: x_.modifiers.new('col', 'COLLISION'); x_.collision.thickness_outer = e; x_.collision.thickness_inner = .03; x_.collision.cloth_friction = atrito; x_.collision.damping = .6
        fica = {o, arm, pi, D.objects['forro'], A.O['colisor'], A.O['calca']}; esc = [x_ for x_ in s.objects if x_ not in fica and not x_.hide_viewport]; [setattr(x_, 'hide_viewport', True) for x_ in esc]; H = list(bpy.app.handlers.frame_change_post); bpy.app.handlers.frame_change_post.clear(); H0 = list(bpy.app.handlers.frame_change_pre); bpy.app.handlers.frame_change_pre.clear(); import time; t0 = time.time()       # só o menino e o chão durante a simulação
        c = o.modifiers.new('pano', 'CLOTH'); t = c.settings; t.quality = qualidade; t.mass = massa; t.tension_stiffness = t.compression_stiffness = 18; t.shear_stiffness = 8; t.bending_stiffness = dobra; t.tension_damping = t.compression_damping = 8; t.bending_damping = .8; t.air_damping = 2; t.vertex_group_mass = 'preso'; t.pin_stiffness = 30
        z = c.collision_settings; z.collision_quality = 4; z.distance_min = .003; z.use_self_collision = True; z.self_distance_min = .003; c.point_cache.frame_start = de - PRE; c.point_cache.frame_end = f1; I = np.where(~casca & (P[:, 2] < quad + preso + .03))[0]
        me.calc_loop_triangles(); T = np.array([q.vertices for q in me.loop_triangles]); T = T[casca[T[:, 0]]]; bv = BVHTree.FromPolygons([Vector(v) for v in P], T.tolist())       # bolso: preso na casca
        if len(I):
            J = np.array([bv.find_nearest(Vector(P[i]))[2] for i in I])
            def base(V): a, u, v = V[T[J, 0]], V[T[J, 1]], V[T[J, 2]]; m = np.cross(u - a, v - a); m /= np.linalg.norm(m, axis=1)[:, None] + 1e-12; return a, np.stack([u - a, v - a, m], 2)
            a, M = base(P); K = np.linalg.solve(M, (P[I] - a)[..., None])
        for f in range(de - PRE, f1 + 1):
            s.frame_set(f)
            if f < de: continue
            V = _malha(o, bpy.context.evaluated_depsgraph_get())
            if len(I): a, M = base(V.astype(float)); V[I] = a + (M @ K)[..., 0]
            Q.append(V)
        [setattr(x_, 'hide_viewport', False) for x_ in esc]; bpy.app.handlers.frame_change_post.extend(H); bpy.app.handlers.frame_change_pre.extend(H0); print('PANO tempo', round(time.time() - t0, 1), 's para', f1 + 1 - de + PRE, 'quadros', flush=True)
        X = np.stack(Q); open(arq, 'wb').write(struct.pack('<12siiffi', b'POINTCACHE2\0', 1, n, float(f0), 1.0, len(X)) + X.tobytes()); o.modifiers.remove(c); arm.animation_data.action = ac; [x_.modifiers.remove(next(m for m in x_.modifiers if m.type == 'COLLISION')) for x_, _ in cols]; D.objects.remove(pi)
        L = np.linalg.norm(X[:, ed[:, 0]] - X[:, ed[:, 1]], axis=2) / (np.linalg.norm(P[ed[:, 0]] - P[ed[:, 1]], axis=1) + 1e-9); print('PANO', nome, 'esticou no máximo', L[de - f0:].max().round(2), 'barra mais baixa', X[de - f0:, :, 2].min().round(3), 'pulo entre quadros (mm)', (np.linalg.norm(np.diff(X[de - f0:], axis=0), axis=2).max() * 1000).round(1) if len(X) - de + f0 > 1 else 0, flush=True)
    [o.modifiers.remove(m) for m in list(o.modifiers)]; o.parent = None; o.matrix_world = Matrix(); m = o.modifiers.new('cache', 'MESH_CACHE'); m.cache_format = 'PC2'; m.filepath = arq; m.interpolation = 'LINEAR'; m.frame_start = f0; m.forward_axis, m.up_axis = 'POS_Y', 'POS_Z'; return o


def bacia(A, L, graus=20):
    """sentar no chão gira a bacia para trás e a coluna compensa: o quadril apoia inteiro, em vez de ficar em cima de uma ponta. Chamar logo depois de corpo()"""
    from atuar import rot
    X, Y = A._eixos(); A.gira('pelvis', rot(X, -graus)); A.tronco(frente=graus * .8); return A
