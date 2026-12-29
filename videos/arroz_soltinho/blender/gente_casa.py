"""QUEM APARECE: a mãe de avental HRYZ e o Henrizinho. Mãos: punho() fecha a mão em volta de um cabo que tem caminho próprio; pinca() (poses.py) segura coisa fina; palma por cima = pousa()."""
from louca import *
import types, sys
for _p in ('marte_volta/blender', 'bolha_de_ar/blender'): sys.path.append(os.path.abspath(AQ + '/../../' + _p))
import mae as MAE_, atuar
from atuar import curva, rot
from poses import Lugar, corpo, pes_em_pe, pes_sentado, mao_alta, pinca, palma, olhos, em_volta, PINCA, PAPEL, CONVERSA, ABERTA, APONTA, _D
from captura import mistura
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from cenas_nave import rosto, media, so_entre
Z = FO.Z; LADOS = (('l', 1), ('r', -1)); SO = lambda L: (lambda t: float(curva(t, L)))
def base_f():                                                                                  # funções da mão que fecha (bolha_de_ar/base.py), sem brigar com outros 'base'
    s_ = importlib.util.spec_from_file_location('base_bolha', os.path.abspath(AQ + '/../../bolha_de_ar/blender/base.py')); m = importlib.util.module_from_spec(s_); fps = E.FPS; s_.loader.exec_module(m); E.FPS = fps; return m          # aquele vídeo é de 30 quadros por segundo; este é de 24
_BF = []
def fecha(*a, **k): _BF or _BF.append(base_f()); return _BF[0].fecha_em(*a, **k)
def avental(M):
    """avental azul com HRYZ no peito: superfície própria um dedo acima da roupa, presa nos mesmos ossos"""
    R_ = M.O['roupa']; W = R_.matrix_world; P = [W @ v.co for v in R_.data.vertices]; F = [tuple(p.vertices) for p in R_.data.polygons]; bv = BVHTree.FromPolygons(P, F); kd = KDTree(len(P)); [kd.insert(p, i) for i, p in enumerate(P)]; kd.balance(); gn = {g.index: g.name for g in R_.vertex_groups}; cx, cy = 0., -.035
    n, m = 46, 60; z1, z0 = 1.262, .505; ZZ = np.linspace(z1, z0, m); meio = su([(z0, 74), (.80, 76), (.915, 70), (.965, 58), (1.01, 43), (1.10, 37), (1.20, 33), (z1, 30)]); H = np.zeros((m, n + 1)); AN = np.zeros((m, n + 1))
    for j, z in enumerate(ZZ):
        g = float(meio(z)); AN[j] = np.linspace(-g, g, n + 1)
        for i, a in enumerate(AN[j]):
            a = math.radians(a); d = V(math.sin(a), -math.cos(a), 0); h = bv.ray_cast(V(cx, cy, z) + d * .5, -d); H[j, i] = (h[0] - V(cx, cy, z)).length if h[0] is not None and (h[0] - V(cx, cy, z)).dot(d) > 0 else 0
    for j in range(m):                                                                         # fecha buracos (entre as pernas) com o contorno convexo em x
        a = np.radians(AN[j]); x, y = H[j] * np.sin(a), H[j] * np.cos(a); Y = y.copy()
        for i in range(n + 1):
            for k in range(0, i):
                for l in range(i + 1, n + 1, 3):
                    if x[l] - x[k] > 1e-6 and x[k] <= x[i] <= x[l]: Y[i] = max(Y[i], y[k] + (y[l] - y[k]) * (x[i] - x[k]) / (x[l] - x[k]))
        H[j] = np.maximum(H[j], np.hypot(x, Y) * (y > -.02))
    jq = int(np.argmin(np.abs(ZZ - .86)))
    for j in range(jq + 1, m): H[j] = np.maximum(H[j], H[jq] * .5 + H[j - 1] * .5) + .0006 * (1 + .9 * np.sin(np.radians(AN[j]) * 5.0 + 1)) * min(1, (j - jq) / 12)
    k_ = np.hanning(9)[1:-1]; k_ /= k_.sum(); H = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 3, 'edge'), k_, 'valid'), 0, H); H = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 3, 'edge'), k_, 'valid'), 1, H); Q, U = [], []
    for j in range(m):
        s_ = 0
        for i in range(n + 1): a = math.radians(AN[j, i]); Q.append(V(cx, cy, ZZ[j]) + V(math.sin(a), -math.cos(a), 0) * (H[j, i] + .010)); U.append((.5 + a * H[j, i] / .52, 1 - (z1 - ZZ[j]) / (z1 - z0)))
    f = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(m - 1) for i in range(n)]
    def prende_(nome, Q, f, U, mt, peso=None):
        me = D.meshes.new(nome); me.from_pydata([tuple(p) for p in Q], [], f); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = q.obj(nome, me, mt, liso=True); G = {}
        for i, p in enumerate(Q):
            w = {}
            for _, ix, dd in kd.find_n(p, 10):
                for g in R_.data.vertices[ix].groups: w[gn[g.group]] = w.get(gn[g.group], 0) + g.weight / (dd + .01)
            t = sum(w.values()); w = {a: b / t for a, b in w.items()}; k = min(1, max(0, (.93 - p.z) / .10))
            if k > 0: s_ = max(0, min(1, (p.z - .50) / .40)); cx_ = max(-1, min(1, p.x / .10)); co = {'pelvis': .55 + .35 * s_, 'thigh_l': (.225 - .175 * s_) * (1 + cx_), 'thigh_r': (.225 - .175 * s_) * (1 - cx_)}; w = {a: w.get(a, 0) * (1 - k) + co.get(a, 0) * k for a in set(w) | set(co)}
            for a, b in w.items():
                if b > .004: (G.get(a) or G.setdefault(a, o.vertex_groups.new(name=a))).add([i], b, 'REPLACE')
        o.parent = M.arm; o.matrix_parent_inverse = M.arm.matrix_world.inverted(); md = o.modifiers.new('arm', 'ARMATURE'); md.object = M.arm; md = o.modifiers.new('e', 'SOLIDIFY'); md.thickness = .0022; md.offset = 1; o['viva'] = 1; return o
    mt = q.mat('avental_m', rug=.86, tex=TX + 'avental.webp', normal=K.PH + 'textura/rough_linen/' + next(x for x in os.listdir(K.PH + 'textura/rough_linen') if 'nor_gl' in x), escala=1.0, relevo=.5, spec=.2); M.O['avental'] = prende_('avental', Q, f, U, mt); fm = M_('avental_f', (92, 140, 164), .8)
    def fita(nome, C, larg, fecha_=False):                                                     # fita chata ao longo de C = [(ponto, para fora, lado)]
        Q = [c + n_ * .003 + l_ * larg * s_ for c, n_, l_ in C for s_ in (-1, 1)]; k = len(C); f = [(2 * i, 2 * i + 1, 2 * ((i + 1) % k) + 1, 2 * ((i + 1) % k)) for i in range(k if fecha_ else k - 1)]; M.O[nome] = prende_(nome, Q, f, [(0, 0)] * len(Q), fm)
    def anel(z):                                                                               # contorno do corpo nessa altura, liso
        r = [];
        for i in range(96): a = 2 * math.pi * i / 96; d = V(math.sin(a), -math.cos(a), 0); h = bv.ray_cast(V(cx, cy, z) + d * .5, -d); g_ = abs((math.degrees(a) + 180) % 360 - 180); r.append((h[0] - V(cx, cy, z)).length + .0002 + .0123 * min(1, max(0, (float(meio(z)) + 9 - g_) / 9)))
        return np.convolve(np.pad(np.array(r), 3, 'wrap'), k_, 'valid')
    ZC = np.linspace(.990, .966, 4); RA = [anel(z) for z in ZC]; Q_ = [V(cx, cy, z) + V(math.sin(2 * math.pi * i / 96), -math.cos(2 * math.pi * i / 96), 0) * float(r[i]) for z, r in zip(ZC, RA) for i in range(96)]; M.O['avental_c'] = prende_('avental_c', Q_, [(k * 96 + i, k * 96 + (i + 1) % 96, (k + 1) * 96 + (i + 1) % 96, (k + 1) * 96 + i) for k in range(3) for i in range(96)], [(0, 0)] * len(Q_), fm)
    cp = M.O['corpo']; Wc = cp.matrix_world; bc = BVHTree.FromPolygons(P + [Wc @ v.co for v in cp.data.vertices], F + [tuple(i + len(P) for i in p.vertices) for p in cp.data.polygons])
    for s in (1, -1):
        c0 = Q[n - 2 if s > 0 else 2]; c1 = Q[3 * (n + 1) + (n - 2 if s > 0 else 2)]; L_ = [c1, c0 * .5 + V(s * .072, -.150, 1.29) * .5, V(s * .076, -.125, 1.33), V(s * .070, -.07, 1.40), V(s * .060, -.01, 1.43), V(s * .040, .05, 1.41), V(0, .07, 1.39)]; pp = q.catmull(L_, 6) if hasattr(q, 'catmull') else [L_[int(i)].lerp(L_[min(len(L_) - 1, int(i) + 1)], i - int(i)) for i in np.linspace(0, len(L_) - 1, 41)]; C = []
        for i, p in enumerate(pp): h = bc.find_nearest(p); n_ = (p - h[0]).normalized() if (p - h[0]).length > 1e-4 else h[1]; n_ = n_ if n_.dot(h[1]) > 0 else -n_; C.append([h[0] + n_ * (.0035 + .0100 * min(1, max(0, (1.292 - p.z) / .03))), n_])
        for _ in range(3): C = [[(C[max(0, i - 1)][0] + C[i][0] * 2 + C[min(len(C) - 1, i + 1)][0]) / 4, C[i][1]] for i in range(len(C))]
        fita(f'avental_a{s}', [(c, n_, (C[min(i + 1, len(C) - 1)][0] - C[max(0, i - 1)][0]).normalized().cross(n_).normalized()) for i, (c, n_) in enumerate(C)], .0085)
    return M.O['avental']
def prende_sobrancelha(M, n=430):
    """sobrancelha de fios de verdade no lugar do risco da biblioteca; cada fio nasce na pele e copia o movimento da pele embaixo dele"""
    b, c = M.O['sobrancelhas'], M.O['corpo']; Wc = c.matrix_world; W3 = np.array(Wc)[:3, :3]; me = c.data; kc = me.shape_keys.key_blocks; nv = len(me.vertices); ba = np.empty(nv * 3); kc[0].data.foreach_get('co', ba); ba = ba.reshape(-1, 3); BW = ba @ W3.T + np.array(Wc)[:3, 3]; bv = BVHTree.FromPolygons([V(*p) for p in BW], [tuple(p.vertices) for p in me.polygons]); kd = KDTree(nv); [kd.insert(V(*p), i) for i, p in enumerate(BW)]; kd.balance(); a = rad(M.giro); E_ = np.array([math.cos(a), math.sin(a), 0]); F_d = np.array([math.sin(a), -math.cos(a), 0]); C = np.array([b.matrix_world @ v.co for v in b.data.vertices]); h = M.R0[M.ix['head']][:3, 3]; u = (C - h) @ E_; g = np.random.default_rng(9); P_, FC, RZ = [], [], []; K_ = 6
    for sg in (1, -1):
        X = C[u * sg > .002]; x = (X - h) @ E_ * sg; x0, x1 = np.percentile(x, [2, 98]); bi = np.linspace(x0, x1, 9); m = [X[(x >= bi[k] - 1e-4) & (x <= bi[k + 1] + 1e-4)][:, 2] for k in range(8)]; zc = np.array([.5 * (q_.min() + q_.max()) if len(q_) else np.nan for q_ in m]); xc = (bi[1:] + bi[:-1]) / 2; ok = ~np.isnan(zc); pz = np.polyfit(xc[ok], zc[ok], 2); fy = (X @ F_d).max() + .02
        for _ in range(n):
            t = g.random() ** .92; esp = np.interp(t, [0, .12, .5, 1], [.0026, .0036, .0027, .0008]); xr = x0 + (x1 - x0) * t; off = g.uniform(-1, 1); zr = np.polyval(pz, xr) + off * esp; ang = np.interp(t, [0, .15, .5, 1], [68, 42, 16, -14]) - off * 16 + g.normal(0, 7); L_ = np.interp(t, [0, .2, .8, 1], [.0052, .0078, .0072, .0048]) * g.uniform(.75, 1.15); w0 = .00016 * g.uniform(.8, 1.3); q0 = len(P_)
            for k in range(K_):
                e = k / (K_ - 1); aa = rad(ang - 26 * e); xk, zk = xr + L_ * e * math.cos(aa), zr + L_ * e * math.sin(aa); o_ = V(*(h + E_ * sg * xk)); o_.z = zk; o_ = o_ - V(*F_d) * (V(*F_d).dot(o_)) + V(*F_d) * fy; r = bv.ray_cast(o_, V(*-F_d)); r = r if r[0] is not None else bv.find_nearest(o_); nn = r[1] if r[1].dot(V(*F_d)) > 0 else -r[1]; pt = r[0] + nn * (.00015 + .0011 * math.sin(math.pi * min(1, e * .8))); la = np.cross([*nn], E_ * sg * math.cos(aa) + Z * math.sin(aa)); la /= np.linalg.norm(la) + 1e-9; w = w0 * (1 - .8 * e ** 2); P_ += [np.array(pt) - la * w, np.array(pt) + la * w]; RZ += [r[0], r[0]]
            FC += [(q0 + 2 * k, q0 + 2 * k + 1, q0 + 2 * k + 3, q0 + 2 * k + 2) for k in range(K_ - 1)]
    P_ = np.array(P_); mb = D.meshes.new('mae_sobr'); mb.from_pydata(P_.tolist(), [], FC); mb.materials.append(q.mat('sobr_mae', (46, 29, 21), .55, spec=.3)); o = D.objects.new('mae_sobr', mb); bpy.context.scene.collection.objects.link(o); o.vertex_groups.new(name='head').add(list(range(len(P_))), 1, 'REPLACE'); o.shape_key_add(name='Basis'); viz = [kd.find_n(p, 4) for p in RZ]; I = np.array([[i for _, i, _ in v] for v in viz]); W_ = np.array([[1 / (d + 1e-6) for _, _, d in v] for v in viz]); W_ = (W_ / W_.sum(1, keepdims=True))[..., None]
    for k in kc[1:]:
        co = np.empty(nv * 3); k.data.foreach_get('co', co); d = (((co.reshape(-1, 3) - ba) @ W3.T)[I] * W_).sum(1)
        if np.abs(d).max() > 2e-5: o.shape_key_add(name=k.name).data.foreach_set('co', (P_ + d).astype(np.float32).ravel())
    o.parent = M.arm; o.matrix_parent_inverse = M.arm.matrix_world.inverted(); md = o.modifiers.new('arm', 'ARMATURE'); md.object = M.arm; o['viva'] = 1; D.objects.remove(b, do_unlink=True); M.O['sobrancelhas'] = o
def avental_solto(M, N, f0):
    """para a mãe que anda (chamar depois de gravar): em cada quadro a saia do avental é levada para a frente da coxa e cai dali para baixo; o resultado fica assado, um formato por quadro"""
    def gaussian_filter(A, sg, mode=None):                                                      # o Python do Blender não tem scipy
        for x, g_ in enumerate(sg): R_ = int(3 * g_ + 1); k_ = np.exp(-.5 * (np.arange(-R_, R_ + 1) / g_) ** 2); k_ /= k_.sum(); A = np.apply_along_axis(lambda v: np.convolve(np.pad(v, R_, 'edge'), k_, 'valid'), x, A)
        return A
    o, r = M.O['avental'], M.O['roupa']; so = next(m for m in o.modifiers if m.type == 'SOLIDIFY'); so.show_viewport = False; sc = bpy.context.scene; m_, n_ = 60, 47; K0, ult = [], None
    def pts(b): dg = bpy.context.evaluated_depsgraph_get(); e = b.evaluated_get(dg); me = e.to_mesh(); P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', P); W = np.array(e.matrix_world); P = P.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; F = [tuple(p.vertices) for p in me.polygons]; no = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', no); no = no.reshape(-1, 3) @ W[:3, :3].T; e.to_mesh_clear(); return P, F, no
    for f in range(f0, N):
        sc.frame_set(f); P, F, no = pts(o); Q, G, _ = pts(r); bv = BVHTree.FromPolygons([Vector(q_) for q_ in Q], G); d_ = np.array(M.R0[M.ix['pelvis']][:3, :3]); fr = P.reshape(m_, n_, 3)[8:26, 14:33].reshape(-1, 3).mean(0) - Q.mean(0); fr[2] = 0; fr /= np.linalg.norm(fr); u = Vector(fr); D_ = np.zeros(m_ * n_)
        for k in range(24 * n_, m_ * n_):
            h = bv.ray_cast(Vector(P[k]) + u * .45, -u, .45)
            if h[0] is not None: D_[k] = max(0, (h[0] - Vector(P[k])).dot(u) + .014)
        D_ = D_.reshape(m_, n_)
        for j in range(25, m_): D_[j] = np.maximum(D_[j], D_[j - 1] * .97)                      # abaixo da coxa o pano cai reto
        for _ in range(3): D_ = np.maximum(D_, gaussian_filter(D_, (2.2, 4.5), mode='nearest'))
        D_ = gaussian_filter(D_, (1.0, 1.5), mode='nearest') + .004 * (D_ > .001); D_[:24] = 0; K0.append(P + D_.reshape(-1, 1) * fr)
    me = o.data.copy(); b = D.objects.new('avental_b', me); sc.collection.objects.link(b); [me.vertices.foreach_set('co', K0[0].astype(np.float32).ravel())]; b.shape_key_add(name='Basis')
    for i, P in enumerate(K0): k = b.shape_key_add(name=f'q{i}'); k.data.foreach_set('co', P.astype(np.float32).ravel()); [(setattr(k, 'value', v), k.keyframe_insert('value', frame=f)) for f, v in ((f0 + i - 1, 0), (f0 + i, 1), (f0 + i + 1, 0)) if f >= f0 - 1]
    a = me.shape_keys.animation_data.action; [setattr(kp, 'interpolation', 'CONSTANT') for c in a.fcurves for kp in c.keyframe_points]; md = b.modifiers.new('e', 'SOLIDIFY'); md.thickness = .0022; md.offset = 1; b['viva'] = 1
    D.objects.remove(o, do_unlink=True); M.O['avental'] = b; sc.frame_set(0); print('AVENTAL ASSADO', len(K0)); return b
def couro_escuro(M):
    """touca bem fina e escura no couro cabeludo da mãe, por baixo dos fios: sem ela a pele clara aparece entre as mechas e o cabelo parece ralo"""
    from mathutils.kdtree import KDTree
    h, c = M.O['cabelo'], M.O['corpo']; K_ = MAE_.K; n = len(h.data.vertices) // (2 * K_); P = np.empty(len(h.data.vertices) * 3); h.data.vertices.foreach_get('co', P); P = P.reshape(n, K_, 2, 3).mean(2); R = P[:, :3].reshape(-1, 3); kd = KDTree(len(R)); [kd.insert(p, i) for i, p in enumerate(R)]; kd.balance()
    b = bmesh.new(); b.from_mesh(c.data); w = c.matrix_world; b.transform(w); [b.verts.layers.shape.remove(x) for x in list(b.verts.layers.shape)]; zm = R[:, 2].min() - .02
    bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < zm or kd.find(v.co)[2] > .020], context='VERTS'); bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=3, use_grid_fill=True); b.normal_update()
    bmesh.ops.delete(b, geom=[v for v in b.verts if kd.find(v.co)[2] > .0085], context='VERTS')
    for _ in range(18): bmesh.ops.delete(b, geom=[v for v in b.verts if any(e.is_boundary for e in v.link_edges)], context='VERTS')     # recua da linha do cabelo: na testa só aparecem os fios
    for _ in range(6): lim = [v for v in b.verts if v.is_boundary]; nv = [sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary), Vector((0, 0, 0))) / max(1, sum(e.is_boundary for e in v.link_edges)) for v in lim]; [setattr(v, 'co', v.co.lerp(n_, .5)) for v, n_ in zip(lim, nv)]
    b.normal_update(); no = [v.normal.copy() for v in b.verts]
    for v, k in zip(b.verts, no): v.co += k * .0003
    me = D.meshes.new('mae_touca'); b.to_mesh(me); b.free(); [me.uv_layers.remove(u) for u in list(me.uv_layers)]; me.materials.clear(); me.materials.append(M_('mae_couro', (40, 26, 20), .8)); o = D.objects.new('mae_touca', me); bpy.context.scene.collection.objects.link(o); [f.__setattr__('use_smooth', True) for f in me.polygons]; o.vertex_groups.clear(); o.vertex_groups.new(name='head').add(list(range(len(me.vertices))), 1., 'REPLACE')
    bv = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(f.vertices) for f in me.polygons]); X = np.empty(len(h.data.vertices) * 3); h.data.vertices.foreach_get('co', X); X = X.reshape(n, K_, 2, 3); alt = np.random.default_rng(8).uniform(.0008, .0024, n); q_ = 0
    for i in range(n):                                                                         # os fios da frente nasciam enterrados na pele: cada um sobe para cima do couro
        ant = 0.
        for k in range(0, 10):
            c_ = Vector(P[i, k]); l_, nn, _, d_ = bv.find_nearest(c_, .02)
            if l_ is None: up = ant * .8; dr = None if not ant else ult
            else: up = max(0., (alt[i] if k else .0003) - (c_ - l_).dot(nn)); dr = ult = np.array(nn); q_ += up > 0
            if up > 1e-5 and dr is not None: X[i, k] += dr * up
            ant = up
    h.data.vertices.foreach_set('co', X.astype(np.float32).ravel()); h.data.update(); print('FIOS ERGUIDOS', q_)
    o.parent = M.arm; o.matrix_parent_inverse = M.arm.matrix_world.inverted(); md = o.modifiers.new('arm', 'ARMATURE'); md.object = M.arm; o['viva'] = 1; M.O['touca'] = o; print('TOUCA', len(me.vertices), len(me.polygons))
def mae(pos, giro, com_avental=True):
    if 120 < giro % 360 < 250 and 'sol' in D.objects: D.objects['sol'].data.energy *= .07    # de frente para a janela o sol estourava o rosto dela
    pos = (*pos[:2], 0); M = K.Gente('mae_au', pos, giro, altura=1.64, sem=('cabelo',), cores={'corpo': (.82, .74, .67), 'olhoE': (.62, .40, .27), 'olhoD': (.62, .40, .27), 'sobrancelhas': (.34, .28, .24)}); MAE_.penteia(M, pos, giro, M.esc); couro_escuro(M); sp = M.O['sapatos']; b = bmesh.new(); b.from_mesh(sp.data); w = sp.matrix_world; bmesh.ops.delete(b, geom=[v for v in b.verts if (w @ v.co).z > .078], context='VERTS'); b.to_mesh(sp.data); b.free(); prende_sobrancelha(M); M.quem = 'mae'; M.pos0 = (*pos[:2], 0)
    return M
def poe_avental(M):
    """chamar com a mãe ainda na pose de repouso e em (0, 0) giro 0 é o mais simples: aqui o corpo é levado para lá e trazido de volta"""
    r = M.arm
    while r.parent: r = r.parent
    W = r.matrix_world.copy(); T_ = Matrix.Translation(V(*M.pos0)) @ Matrix.Rotation(rad(M.giro), 4, 'Z'); r.matrix_world = T_.inverted() @ W; bpy.context.view_layer.update(); avental(M); N_ = [o for n, o in M.O.items() if n.startswith('avental')]; r.matrix_world = W; bpy.context.view_layer.update(); return N_
def menino(pos, giro):
    if pos[1] > .3 and 120 < giro % 360 < 250: D.objects['sol'].data.energy *= .07
    A = E.ator((*pos[:2], 0), giro); A.quem = 'ele'; A.em_pe = types.MethodType(K.Gente.em_pe, A); return A
def veste(A, cache, nome): A.estado(0, 0, .1); os.environ.get('SEM_PANO') or A.vestir(cache + f'/{nome}.pc2'); A.ligar()
# ---------------------------------------------------------------- mãos
PULSO = 60                                                                                     # pulso de verdade dobra uns 70 graus: acima disto a mão parece quebrada (o dono viu na b54)
_br0 = atuar.Ator.braco
def _braco(s, l, mao, cotovelo, dedos_para=None, palma=None, pose='solta', ombro=0.0):
    """mesmo braço de sempre; se o pulso da mãe passar de PULSO, primeiro o cotovelo gira em volta da linha ombro-mão, depois (só em gesto solto) a mão acompanha o antebraço"""
    M0 = s.M.copy(); _br0(s, l, mao, cotovelo, dedos_para, palma, pose, ombro)
    quem = getattr(s, 'quem', '')
    if dedos_para is None or quem not in ('mae', 'ele') or SEM_TRAVA: return
    m = un(np.asarray(dedos_para, float)); o, e, h = s.P('upperarm_' + l), s.P('lowerarm_' + l), s.P('hand_' + l); dob = lambda f: math.degrees(math.acos(max(-1, min(1, float(f @ m)))))
    if dob(un(h - e)) <= PULSO: return
    solta = pose != 'mesa' and (isinstance(pose, str) or pose in (CONVERSA, ABERTA))
    if quem == 'ele':                                                                          # dele só a mão gira: o cotovelo fica, porque a camisa já foi simulada com ele ali
        if solta: f = un(h - e); s.M = M0; _br0(s, l, mao, cotovelo, rot(un(np.cross(m, f)), dob(f) - PULSO) @ m, palma, pose, ombro)
        return
    ax = un(h - o); c = o + ax * ((e - o) @ ax); X, _ = s._eixos(); sx = 1 if l == 'l' else -1; best = None
    for g in range(-100, 101, 2):
        E_ = c + rot(ax, g) @ (e - c); lat = float((E_ - o) @ X) * sx; k = max(0, dob(un(h - E_)) - PULSO) ** 2 + (.30 * g) ** 2 + (max(0, .01 - lat) * 900) ** 2 + (max(0, E_[2] - o[2] + .06) * 400) ** 2
        if best is None or k < best[0]: best = (k, E_)
    f = un(h - best[1]); x = dob(f) - PULSO
    if x > .5 and solta: m = rot(un(np.cross(m, f)), x) @ m
    s.M = M0; _br0(s, l, mao, un(best[1] - c), m, palma, pose, ombro)
SEM_TRAVA = False
atuar.Ator.braco = _braco
_PG = {}; ABRE = dict(index=(0, 4, 2), middle=(0, 4, 2), ring=(0, 4, 2), pinky=(0, 4, 2), polegar=.1)
def _pega(A, l, raio, ao_longo=.080, polegar=.9):
    k = (A.quem, l, raio, ao_longo)
    if k not in _PG:
        M0 = A.M.copy(); A.zera(); A.dedos(l, ABRE); h = A.P('hand_' + l); m = un(A.P('middle_01_' + l) - h); la = A.P('index_01_' + l) - A.P('pinky_01_' + l); la = un(la - m * (la @ m)); pa = np.cross(m, la) * (1 if l == 'l' else -1); c = h + m * ao_longo + pa * (raio + .0165); _PG[k] = fecha(A, l, [(c - la * .12, c + la * .12, raio)], ABRE, limites=((85, 100, 65),) * 4, polegar=polegar); A.M = M0
    return _PG[k]
def punho(A, L, l, Q, eixo, pa, raio=.008, w=1.0, cot=None, ombro=2, ao_longo=.080, abre=0.0):
    """mão fechada em volta de um cabo: Q = ponto do cabo no meio da mão, eixo = direção do cabo para o lado do INDICADOR/polegar, pa = para onde a palma olha. abre 0..1 solta os dedos"""
    if w <= 0: return
    P = _pega(A, l, raio, ao_longo); s = 1 if l == 'l' else -1; e = un(eixo); pa = un(np.asarray(pa, float) - e * (np.asarray(pa, float) @ e)); m = np.cross(e, pa) * s; h = np.asarray(Q, float) - m * ao_longo - pa * (raio + .0165)
    if abre > 0: P = {k: (tuple(a * (1 - abre) + b * abre for a, b in zip(P[k], ABRE[k])) if k != 'polegar' else P[k] * (1 - abre) + ABRE[k] * abre) for k in ('index', 'middle', 'ring', 'pinky', 'polegar')}
    M0 = A.M.copy(); C_ = L.E * s * .6 - Z * .9 - L.F * .3 if cot is None else np.asarray(cot, float); A.braco(l, h, C_, m, pa, pose=P, ombro=ombro)
    if raio < .012 and not SEM_TRAVA:                                                          # cabo fino: a mão gira em volta dele até o pulso ficar confortável
        for _ in range(4):
            f = A.dirc('lowerarm_' + l, 'hand_' + l); b = math.degrees(math.acos(max(-1, min(1, float(f @ m))))); al = f - e * (f @ e)
            if b <= PULSO or np.linalg.norm(al) < .15: break
            al = un(al); g = math.degrees(math.atan2(float(np.cross(m, al) @ e), float(m @ al))); gs = np.linspace(0, 1, 41); bs = [math.degrees(math.acos(max(-1, min(1, float(f @ (rot(e, g * x) @ m)))))) for x in gs]; x = next((x for x, y in zip(gs, bs) if y <= PULSO - 4), 1.0)
            m = un(rot(e, g * x) @ m); pa = np.cross(e, m) * -s; h = np.asarray(Q, float) - m * ao_longo - pa * (raio + .0165); A.M = M0.copy(); A.braco(l, h, C_, m, pa, pose=P, ombro=ombro)
    if w < 1: A.M = mistura(A, M0, A.M.copy(), w)
def talher(A, L, a, X_, w=1.0, g=.105, dd=None, pa=None):
    """colher ou garfo perto da boca, mão direita, como gente come: cabo entre o polegar e o indicador (pegada de caneta). a = ponta que vai à boca, X_ = da ponta para o cabo"""
    pinca(A, L, 'r', np.asarray(a, float) + X_ * g, un(L.E * .85 - L.F * .20 + Z * .10) if dd is None else dd, un(-Z * .72 - L.F * .55) if pa is None else pa, w=w, cot=.85, fio=X_)
def luz_troca(N, T, antes=False, **k):
    """a partir do corte T (ou até ele, com antes=True) a lâmpada passa a valer k vezes: luz de comida estoura o rosto"""
    for n, f in k.items():
        l = D.objects[n].data; e = l.energy
        for q in range(N): l.energy = e * (f if (q >= round(T * 24)) != antes else 1); l.keyframe_insert('energy', frame=q)
def pousa(A, L, l, p, dd, pa=(0, 0, -1), pose='mesa', cot=None, ombro=2, w=1.0):
    """mão aberta com a palma em p"""
    s = 1 if l == 'l' else -1; d = un(dd); n = un(np.asarray(pa, float) - d * (np.asarray(pa, float) @ d)); M0 = A.M.copy(); A.braco(l, np.asarray(p, float) - d * .075 - n * .020, L.E * s * .6 - Z * .8 - L.F * .35 if cot is None else np.asarray(cot, float), d, n, pose=pose, ombro=ombro)
    if w < 1: A.M = mistura(A, M0, A.M.copy(), w)
def senta(A, L, t, alt=.548, frente=6, baixa=4, **k):
    r = corpo(A, L, t, alt, frente=frente, baixa=baixa, **k); pes_sentado(A, L); return r
# ---------------------------------------------------------------- lugares
CAD = (MESA[0] + .10, MESA[1] - .60); L_MESA = Lugar((CAD[0], CAD[1] + .03), 180)              # Henrizinho sentado, de frente para a cozinha
L_FOGAO = Lugar((FOG[0] - .10, 1.00), 180); L_ILHA = Lugar((ILHA[0], ILHA[1] + ILHA[3] / 2 + .20), 0)  # mãe no fogão (de costas para a mesa) e atrás da ilha (de frente para nós)
def luz_rosto(p, alvo, w=6, tam=.8, cor=(1, .93, .84), nome='rosto_l'): return E.preenche(nome, p, alvo, w, tam, cor)
