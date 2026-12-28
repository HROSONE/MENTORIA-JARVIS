"""c10 a c14: hospital e o coração"""
from inverno import *
from base import *
import cenas_hospital as HO, cama as BR
from poses import LADOS, Z as Z3
GLB_P = E.PERS + '/lia_descalca.glb'
def some_malha(A, *nomes):
    """recolhe uma peça do ator para dentro do quadril (o motor precisa que ela exista)"""
    T = Matrix.Translation(Vector(A.pos0)) @ Matrix.Rotation(math.radians(A.giro), 4, 'Z')
    for n in nomes:
        o = A.O[n]; me = o.data; [o.modifiers.remove(m) for m in list(o.modifiers) if m.type != 'ARMATURE']; c = o.matrix_world.inverted() @ (T @ V(0, .02, .93))
        for v in me.vertices: v.co = c + v.co * 1e-4
        o.vertex_groups.clear(); o.vertex_groups.new(name='pelvis').add(list(range(len(me.vertices))), 1, 'REPLACE')
def pes(A, corte=.95, cor=None):
    """pernas e pés descalços de verdade (com dedos e unhas) no esqueleto da atriz; acima de 'corte' a malha se recolhe"""
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=GLB_P, bone_heuristic='TEMPERANCE'); nv = [o for o in D.objects if o not in a]; r = next(o for o in nv if o.type == 'MESH' and o.name.split('.')[0] == 'corpo'); bpy.context.view_layer.update(); W = r.matrix_world.copy(); r.parent = None; r.matrix_world = Matrix(); r.data.transform(W); [r.modifiers.remove(m) for m in list(r.modifiers)]; r.shape_key_clear() if r.data.shape_keys else None
    N_ = [v.normal.copy() for v in r.data.vertices]
    for v, n in zip(r.data.vertices, N_): v.co = V(0, .02, corte - .02) + (v.co - V(0, .02, corte)) * 1e-3 if v.co.z > corte else v.co + n * (.0015 if v.co.z > .30 else 0)
    T = Matrix.Translation(Vector(A.pos0)) @ Matrix.Rotation(math.radians(A.giro), 4, 'Z'); r.data.transform(A.arm.matrix_world.inverted() @ T); r.parent = A.arm; r.matrix_parent_inverse = Matrix(); r.matrix_basis = Matrix(); x = r.modifiers.new('esq', 'ARMATURE'); x.object = A.arm; x.use_deform_preserve_volume = True; r.name = 'pes'; r['viva'] = 1; r['fonte'] = GLB_P; r['malha'] = 'corpo'; r['cor'] = list(cor or (1, 1, 1, 1)); [D.objects.remove(o, do_unlink=True) for o in nv if o is not r]; A.O['pes'] = r
    vs = {i for g in r.data.vertices for i in ()}; return r
def disco(nome, r, m, loc, rot, n=72):
    me = D.meshes.new(nome); P = [(r * math.cos(6.28318 * i / n), 0, r * math.sin(6.28318 * i / n)) for i in range(n)]; me.from_pydata(P, [], [tuple(range(n))]); u = me.uv_layers.new(name='UVMap'); [setattr(u.data[i], 'uv', (.5 + P[v.vertex_index][0] / r / 2, .5 + P[v.vertex_index][2] / r / 2)) for i, v in enumerate(me.loops)]; o = q.obj(nome, me, m); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; return o
def bata(A, tex='bata.webp'):
    """roupa lisa azul-clara de hospital, sem pontas no tecido"""
    o = A.O['camiseta']; o['camisa'] = tex; A.O['calca']['tex'] = 'bata.webp' if tex == 'bata.webp' else ''; T = Matrix.Translation(Vector(A.pos0)) @ Matrix.Rotation(math.radians(A.giro), 4, 'Z'); W = T.inverted() @ o.matrix_world; g = o.vertex_groups.new(name='peito'); [g.add([v.index], sm((.19 - abs(c.x)) / .05) * sm((c.z - .92) / .06) * sm((1.38 - c.z) / .05), 'REPLACE') for v in o.data.vertices for c in [W @ v.co] if c.y < .02 and abs(c.x) < .19 and .92 < c.z < 1.38]; x = o.modifiers.new('peito', 'SMOOTH'); x.factor, x.iterations, x.vertex_group = .5, 800, 'peito'; x = o.modifiers.new('alisa', 'SMOOTH'); x.factor, x.iterations = .5, 9; x = o.modifiers.new('folga', 'DISPLACE'); x.strength, x.mid_level = .011, 0
def leito(A, N, baixa=0, vira=lambda f: 0, sobe=0, extra=None, vivo=1):
    L = HO.LEITO; f = lambda t: (HO.recostado(A, L, t, sobe, baixa=baixa(t * 30) if callable(baixa) else baixa, vira=vira(t * 30), resp=vivo), extra(L, t) if extra else None); A.gravar(0, N - 1, f, pre=0, segura=0); return L
def arvore_bv(*O):
    from mathutils.bvhtree import BVHTree; dg = bpy.context.evaluated_depsgraph_get(); B = []
    for o in O: e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); B.append(BVHTree.FromPolygons([e.matrix_world @ v.co for v in m.vertices], [tuple(t.vertices) for t in m.loop_triangles])); e.to_mesh_clear()
    return B
def quarto(): s = BR.quarto_h(1); return s
N10 = n_('c10')
@E.cena('c10', N10)
def c10(cache):
    """macro no braço congelado: a agulha encosta, enverga e quebra"""
    s = quarto(); A = moca((1.36, 0, 0), -90, tex='gelo_h', casaco=False); bata(A); leito(A, N10, vivo=0); A.cara(0, eye_left_opened_up=.3, eye_right_opened_up=.3); A.olhar(0, V(-1, 0, 2.6)); A.estado(0, 0, 0); A.ligar(); bpy.context.scene.frame_set(0); BR.lencol(A, x0=-.1, x1=.98)
    ag, qb = pal('c10', 'agulha'), pal('c10', 'quebrava'); el, mo = [A.arm.matrix_world @ A.arm.pose.bones[n].head for n in ('lowerarm_r', 'hand_r')]; bv, = arvore_bv(A.O['corpo']); c = el.lerp(mo, .42); h = bv.ray_cast(c + V(0, 0, .3), V(0, 0, -1)); P, Np = h[0], h[1]; ex = (mo - el).normalized(); la = V(0, 0, 1).cross(ex).normalized(); fora = la if la.y > 0 else -la; d = (Np * .80 + fora * .52 - ex * .16).normalized()      # direção da seringa (da pele para fora)
    r = np.random.default_rng(5); tri = []; n = 9000
    for _ in range(n):
        u, v = r.uniform(-.35, 1.0), r.uniform(-.05, .05); k = bv.ray_cast(el.lerp(mo, u) + la * v + V(0, 0, .25), V(0, 0, -1)); (k[0] and k[0].z > .74) and tri.append((k[0][:], k[1][:]))
    pt, nn = np.array([t[0] for t in tri]), np.array([t[1] for t in tri]); ma = np.sin(pt[:, 0] * 90 + np.sin(pt[:, 1] * 130) * 2) + np.sin(pt[:, 1] * 160 + 1) + r.normal(0, .8, len(pt)) > .1; g = K.cor('geada', (236, 244, 252), .35, spec=.5); cristais('gelo_braco', pt[ma], nn[ma], .0011, g, r, .5)
    raiz = q.vazio('seringa'); velho = q.PAI[0]; q.PAI[0] = raiz; vd = K.cor('cristal_100_seringa', (255, 255, 255), .0); az = K.cor('canhao', (60, 150, 226), .3); aco = q.mat('aco_ag', (220, 224, 228), .12, 1); pr = K.cor('borracha_s', (26, 28, 32), .5); bra = K.cor('embolo', (238, 242, 246), .35); liq = K.cor('cristal_133_soro', (214, 240, 255), .0); LN = .034
    q.torno('canhao', [(0, LN - .001), (.0019, LN), (.0024, LN + .004), (.0034, LN + .006), (.0036, LN + .013), (0, LN + .013)], az, 32); q.torno('bico', [(0, LN + .011), (.0024, LN + .012), (.0026, LN + .0185), (.0062, LN + .0222), (0, LN + .0225)], bra, 32); q.torno('corpo_s', [(.0020, LN + .011), (.0022, LN + .017), (.0066, LN + .021), (.0068, LN + .095), (.0125, LN + .096), (.0125, LN + .098), (.0061, LN + .098), (.0060, LN + .023), (.0014, LN + .018)], vd, 48); q.torno('soro_s', [(0, LN + .0235), (.0058, LN + .0235), (.0058, LN + .066), (0, LN + .066)], liq, 40); q.torno('pistao', [(0, LN + .0665), (.0059, LN + .0675), (.0059, LN + .074), (0, LN + .075)], pr, 40); q.torno('haste', [(.0026, LN + .075), (.0026, LN + .140), (.0100, LN + .141), (.0100, LN + .144), (0, LN + .144)], bra, 32); [q.caixa('risco', (0, -.00685, LN + .03 + i * .006), (.0050 if i % 5 else .0078, .0002, .0005), pr, bisel=0) for i in range(11)]
    q.PAI[0] = velho; NS = 26; f0, fc = 0, ag + 3; aberta = lambda f: (0 if f < fc else 1.0 * em(f, fc, qb + 4) ** 1.3)
    qz = d.to_track_quat('Z', 'Y'); raiz.rotation_mode = 'QUATERNION'; raiz.rotation_quaternion = qz; lado = qz @ V(1, 0, 0); lado = (la - d * la.dot(d)).normalized()
    avanco = lambda f: lerp(.050, 0, sm(f / fc)) if f < fc else -.0105 * aberta(f) if f < qb + 4 else lerp(-.0105, .010, sai((f - qb - 4) / 14))
    for f in range(N10): raiz.location = P + d * avanco(f) + (V(0, 0, .0006 * math.sin(f * 2.4)) if fc < f < qb + 4 else V(0, 0, 0)); raiz.keyframe_insert('location', frame=f)
    def tubo(C, ra): 
        V_ = []; n8 = 10
        for i, p in enumerate(C):
            t = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); a = t.cross(la).normalized(); b = t.cross(a)
            for j in range(n8): w = 6.2832 * j / n8; V_.append((p + a * math.cos(w) * ra + b * math.sin(w) * ra)[:])
        return V_
    fac = [(i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j) for i in range(NS - 1) for j in range(10)]; kq = 11; qf = qb + 4
    def curva_ag(f):
        base = P + d * (LN + avanco(f)); 
        if f < qf: b_ = aberta(f); return [P.lerp(base, i / (NS - 1)) + (lado * .75 + Np * .5) * (.0125 * b_ ** .5 * math.sin(math.pi * i / (NS - 1)) if f >= fc else 0) if f >= fc else base - d * LN * (1 - i / (NS - 1)) for i in range(NS)]
        vib = .0030 * math.exp(-(f - qf) * .25) * math.sin((f - qf) * 2.1); return [base - d * LN * (1 - i / (NS - 1)) + lado * vib * (1 - i / (NS - 1)) for i in range(NS)]
    def presa(f):
        C = curva_ag(f); return tubo(C if f < qf else [C[max(i, kq)] for i in range(NS)], .00062)
    ag_o = viva('agulha', aco, presa(0), fac); q0 = curva_ag(qf - 1)[:kq + 1]; cm = sum(q0, V(0, 0, 0)) / len(q0)
    def solta(f):
        if f < qf: return [(0, 0, -20)] * (NS * 10)
        t = (f - qf) / 30 * .55; R = Matrix.Rotation(t * 26, 3, la) @ Matrix.Rotation(t * 9, 3, Np); p = cm + (lado * .16 - ex * .10 + V(0, 0, .30)) * t - V(0, 0, 1.6 * t * t); C = [p + R @ (q0[min(i, kq)] - cm) for i in range(NS)]; return tubo(C, .00062)
    so = viva('ponta', aco, solta(0), fac); K.por_quadro(lambda f: [(o.data.vertices.foreach_set('co', np.array(fn(f), np.float32).ravel()), o.data.update()) for o, fn in ((ag_o, presa), (so, solta))])
    n = 260; W = r.normal(0, .22, (n, 3)) + np.array(Np) * .35; onde = lambda f: np.where(((f - qf) / 30 * .6 > 0), np.array(P) + W * max(0, (f - qf) / 30 * .6) - np.array([0, 0, 1.2]) * max(0, (f - qf) / 30 * .6) ** 2, np.nan) if f > qf else np.full((n, 3), np.nan); particulas('lascas', n, g, onde, .0009, 5)
    K.luz('p_ag', 'area', P + Np * .55 + ex * .35 + fora * .2, 4.2, (.90, .96, 1), tuple(P), .35); K.luz('c_ag', 'area', P - ex * .5 + la * .35 + V(0, 0, .25), 8, (.62, .82, 1), tuple(P), .3)
    camera(N10, lambda u: P + fora * lerp(.17, .085, sm(u)) + ex * lerp(.15, .135, sm(u)) + V(0, 0, lerp(.10, .045, sm(u))), lambda u: P + d * lerp(.045, .026, sm(u)) + V(0, 0, .004), 46, ab=lambda u: lerp(11, 16, u), inclina=lambda u: lerp(-10, 6, sm(u)))
N11 = n_('c11')
@E.cena('c11', N11)
def c11(cache):
    """coração dentro das costelas de gelo: uma única batida em toda a cena"""
    s = estudio(14, 7); a = set(D.objects); bpy.ops.import_scene.gltf(filepath=q.BIB + '/anatomia/anatomia.glb'); nv = [o for o in D.objects if o not in a]; bpy.context.view_layer.update(); oi = pal('c11', 'oito'); KO = ('rib', 'costal', 'sternum', 'thoracic_vertebra', 'clavicle', 'manub', 'xiph')
    gel = K.cor('cristal_99_osso', (96, 156, 236), .0); cor_ = q.mat('coracao', (176, 44, 52), .26, spec=.6); F = [o for o in nv if o.type == 'MESH' and any(k in o.name for k in KO)]; co = next(o for o in nv if o.type == 'MESH' and 'coracao' in o.name); W = {o: np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in F + [co]}; oe = [np.array([o.matrix_world @ v.co for v in o.data.vertices]).mean(0) for o in nv if o.type == 'MESH' and o.name.startswith('orgao__olho_e')][0]; od = [np.array([o.matrix_world @ v.co for v in o.data.vertices]).mean(0) for o in nv if o.type == 'MESH' and o.name.startswith('orgao__olho_d')][0]; vira_ = oe[0] < od[0]
    Rz = np.diag([-1., -1., 1.]) if vira_ else np.eye(3); W = {o: p @ Rz.T for o, p in W.items()}; m = W[co].mean(0); print('CORACAO', m.round(3), np.ptp(W[co], 0).round(3)); alvo = np.array([0, 0, 1.35]); objs = {}
    import bmesh
    for o, p in W.items():
        me = o.data.copy(); me.transform(Matrix()); me.vertices.foreach_set('co', (p - m + alvo).astype(np.float32).ravel()); me.materials.clear(); me.materials.append(cor_ if o is co else gel); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); (bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=1, use_grid_fill=True), [bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True) for _ in range(5)]) if o is co else None; [setattr(f, 'smooth', True) for f in bm.faces]; bm.to_mesh(me); bm.free(); x = q.obj('ossog' if o is not co else 'coracao_o', me, None, liso=True); objs[o] = x
    [D.objects.remove(o, do_unlink=True) for o in nv]; c = objs[co]; c.data.transform(Matrix.Translation(-Vector(alvo))); c.location = alvo; ba = oi
    for f in range(N11):
        u = f - ba; k = (.085 * math.exp(-((u - 3) / 2.4) ** 2) - .085 * math.exp(-((u - 8) / 2.8) ** 2) + .020 * math.exp(-((u - 15) / 3.5) ** 2)); c.scale = (1 + k, 1 + k, 1 - .4 * k); c.keyframe_insert('scale', frame=f); c.rotation_euler = (0, 0, .5 * k); c.keyframe_insert('rotation_euler', frame=f)
    Lc = K.luz('bat', 'ponto', (.04, -.16, 1.36), .5, (1, .30, .22), raio=.03); K.energia(Lc, [(0, .5), (ba, .5), (ba + 4, 9), (ba + 9, 1.4), (ba + 18, .5)]); luzes(V(0, 0, 1.35), .9, (.4, -1))
    ml = K.cor('moldura_m', (232, 238, 244), .35); q.caixa('mon_c', (0, .06, 1.735), (.50, .05, .29), ml, bisel=.018, seg=4); q.tubo('mon_h', [(0, .09, 1.80), (0, .16, 2.1), (0, .16, 6.5)], .013, ml)
    t0 = K.quadro('m0', .46, .25, K.tela('luz_m0', TX + 'mon_reto.png', 1.7), (0, .033, 1.735)); t1 = K.quadro('m1', .46, .25, K.tela('luz_m1', TX + 'mon_bate.png', 1.7), (0, .033, 1.735)); K.some(t0, [(0, 1), (ba + 2, 0)]); K.some(t1, [(0, 0), (ba + 2, 1)])
    camera(N11, lambda u: orb((0, 0, 1.35), lerp(64, -6, sm(u)), lerp(.42, .96, sm(u)), lerp(-.10, .02, sm(u))), lambda u: V(0, 0, lerp(1.335, 1.40, sm(u))), lambda u: lerp(46, 58, sm(u)), foco=lambda u: lerp(.38, .90, sm(u)), ab=11, inclina=lambda u: lerp(12, -4, sm(u)))
N12 = n_('c12')
def medicos(N, L, forma, reacao=None, braco=(9, 8, 22)):
    out = []
    for i, (n, x, y, g, cb) in enumerate(L):
        B = K.Gente(n, (x, y, 0), g, cores={'roupa': (2.7, 2.95, 3.15, 1.0)}); touca_mascara(B); B.gravar(0, N - 1, lambda t, B=B, x=x, y=y, g=g, i=i, cb=cb: (B.em_pe(t, (x, y), g, frente=5, cabeca=tuple(np.array(cb) + np.array(forma(t, i))), vivo=.7), [B.solto(l, abre=braco[0], frente=braco[1], dobra=braco[2]) for l in 'lr'])); out.append(B)
    return out
def touca_mascara(B):
    """touca e máscara cirúrgica feitas sob medida: raios de fora para dentro medem a cabeça em repouso e o pano fica por cima, preso ao osso da cabeça"""
    n_ = next(k for k in B.O if 'cabelo' in k or 'hair' in k) if any('cabelo' in k or 'hair' in k for k in B.O) else None
    if n_: D.objects.remove(B.O.pop(n_), do_unlink=True)
    bpy.context.view_layer.update(); bv, = arvore_bv(B.O['corpo']); P = np.array([(B.O[k].matrix_world @ v.co)[:] for k in ('olhoD', 'olhoE') for v in B.O[k].data.vertices]); e = (P.max(0) + P.min(0)) / 2; g = math.radians(B.giro); fr = B.arm.matrix_world @ B.arm.data.bones['head'].head_local; ff = V(e[0] - fr.x, e[1] - fr.y, 0).normalized(); ld = V(-ff.y, ff.x, 0); c = V(*e) - ff * .078 + V(0, 0, .022)
    def raio(o, d):
        h = bv.ray_cast(o + d * .5, -d); return ((o + d * .5) - h[0]).length if h[0] else .42
    def liga(nome, P_, nu, nv, m, fecha):
        i = np.arange(nu * nv).reshape(nu, nv); i = np.concatenate([i, i[:1]]) if fecha else i; F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); me = D.meshes.new(nome); me.from_pydata([p[:] for p in P_], [], F.tolist()); return prende(q.obj(nome, me, m, liso=True))
    def prende(o):
        o.vertex_groups.new(name='head').add(list(range(len(o.data.vertices))), 1, 'REPLACE'); m = o.modifiers.new('esq', 'ARMATURE'); m.object = B.arm; o['viva'] = 1; return o
    def G(H, sg, volta=False):
        for ax, s_ in enumerate(sg):
            n = int(3 * s_ + 1); k_ = np.exp(-(np.arange(-n, n + 1) / s_) ** 2 / 2); k_ /= k_.sum(); pw = [(0, 0), (0, 0)]; pw[ax] = (n, n); H = np.apply_along_axis(lambda v: np.convolve(v, k_, 'valid'), ax, np.pad(H, pw, 'wrap' if volta and ax == 0 else 'edge'))
        return H
    def MX(H, sz):
        a_, b_ = sz[0] // 2, sz[1] // 2; P_ = np.pad(H, ((a_, a_), (b_, b_)), 'edge'); return np.max([P_[i:i + H.shape[0], j:j + H.shape[1]] for i in range(sz[0]) for j in range(sz[1])], 0)
    nu, nv = 120, 34; R = np.zeros((nu, nv)); dirs = {}; k = B.arm.name
    for a in range(nu):
        az = 2 * math.pi * a / nu; cz = math.cos(az); e0 = math.radians(3 + 7 * max(0, cz) ** 1.5 - 32 * max(0, -cz) ** 1.2)
        for j in range(nv):
            el = e0 + (math.pi / 2 - e0) * j / (nv - 1); d = (ff * math.cos(az) + ld * math.sin(az)) * math.cos(el) + V(0, 0, math.sin(el)); dirs[a, j] = d; R[a, j] = .5 - raio(c, d)
    R = G(np.minimum(R, .16), (2.5, 2), True); t = np.linspace(0, 1, nv); az = np.arange(nu) * 2 * math.pi / nu; R += (.004 + .012 * np.sin(np.pi * np.clip(t * 1.25, 0, 1) ** .55 * .62))[None] + .0022 * np.sin(az * 26)[:, None] * np.exp(-((t - .10) / .10) ** 2)[None]
    liga(k + '_touca', [c + dirs[a, j] * float(R[a, j]) for a in range(nu) for j in range(nv)], nu, nv, K.cor('touca', (96, 168, 214), .9), True)
    nu, nv = 60, 40; A_ = np.linspace(-1.12, 1.12, nu); T = np.linspace(0, 1, nv); Z = np.zeros((nu, nv)); R = np.zeros((nu, nv))
    for i, a in enumerate(A_):
        w = abs(a) / 1.12; alto, baixo = -.040 - .020 * w ** 1.4 + .012 * math.exp(-(a / .20) ** 2), -.142 + .034 * w ** 1.6
        for j, u in enumerate(T): Z[i, j] = lerp(alto, baixo, u); R[i, j] = .5 - raio(c + V(0, 0, Z[i, j]), ff * math.cos(a) + ld * math.sin(a))
    R = np.minimum(np.maximum(R, .05), .14); R = np.maximum(G(MX(R, (7, 9)), (3, 4)), R) + .004 + .0016 * np.sin(T * math.pi * 7)[None] * np.exp(-((A_ / .8) ** 4))[:, None]; pt = lambda i, j: c + V(0, 0, float(Z[i, j])) + (ff * math.cos(A_[i]) + ld * math.sin(A_[i])) * float(R[i, j])
    m = K.cor('mascara', (150, 200, 230), .92); liga(k + '_masc', [pt(i, j) for i in range(nu) for j in range(nv)], nu, nv, m, False)
    for i, sg in ((0, -1), (nu - 1, 1)):
        for j, zf in ((1, -.018), (nv - 2, -.062)):
            p0 = pt(i, j); z0 = p0.z - c.z; L = [p0]
            for u in np.linspace(.15, 1, 7): d = ff * math.cos(sg * lerp(1.12, 1.62, u)) + ld * math.sin(sg * lerp(1.12, 1.62, u)); L.append(c + V(0, 0, lerp(z0, zf, u)) + d * min(.095, .5 - raio(c + V(0, 0, lerp(z0, zf, u)), d) + .002))
            o = q.tubo(f'{k}_alca{i}{j}', [p[:] for p in L], .0013, m); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o, do_unlink=True); me.materials.clear(); prende(q.obj(f'{k}_alcam{i}{j}', me, m, liso=True))
@E.cena('c12', N12)
def c12(cache):
    """viaja pelas pernas congeladas, dos dedos até a cara de preocupação dos médicos"""
    s = quarto(); A = moca((1.36, 0, 0), -90, tex='gelo_h', casaco=False); bata(A); some_malha(A, 'calca', 'sapatos'); pes(A, cor=(.78, .95, 1.24, 1)); leito(A, N12, vivo=0); A.cara(0, eye_left_opened_up=.3, eye_right_opened_up=.3); A.olhar(0, V(-1, 0, 2.6)); A.estado(0, 0, 0); A.ligar(); bpy.context.scene.frame_set(0); BR.lencol(A, x0=1.02, x1=1.62); bv, = arvore_bv(A.O['pes'])
    r = np.random.default_rng(4); pt, nn = [], []
    for _ in range(26000):
        k = bv.ray_cast(V(r.uniform(.42, 1.02), r.uniform(-.24, .24), 1.6), V(0, 0, -1)); (k[0] and k[0].z > .74) and (pt.append(k[0][:]), nn.append(k[1][:]))
    pt, nn = np.array(pt), np.array(nn); ma = np.sin(pt[:, 0] * 46 + np.sin(pt[:, 1] * 70) * 2) + np.sin(pt[:, 1] * 80 + 1) + r.normal(0, .8, len(pt)) > .45; g = K.cor('geada', (236, 244, 252), .35, spec=.5); cristais('gelo_pernas', pt[ma], nn[ma], .0014, g, r, .5); co = pal('c12', 'cortar')
    ds = [K.Gente] and medicos(N12, (('cientista', -.50, -.30, 90, (15, 6, 0)), ('professora', -.46, .34, 90, (17, -8, 0))), lambda t, i: (-3 * sm((t * 30 - co) / 10), (7 if i == 0 else 6) * math.sin(max(0, t * 30 - co - i * 6) * .34) * math.exp(-max(0, t * 30 - co - 26) * .08) * (t * 30 > co + i * 6), 0)); ped = A.arm.matrix_world @ A.arm.pose.bones['ball_l'].head
    K.luz('p_med', 'area', (.5, -.7, 2.0), 16, (1, .97, .93), (-.5, 0, 1.45), .7); K.luz('p_pe', 'area', (.7, .5, 1.7), 9, (1, .97, .93), (.6, 0, .8), .5); w = lambda u: sm((u - .30) / .42); camera(N12, lambda u: V(lerp(.74, 1.12, sm(u)), lerp(-.20, .04, sm(u)), lerp(1.02, 1.38, sm(u))), lambda u: V(lerp(lerp(.54, .60, u), -.48, w(u)), lerp(.04, .02, u), lerp(.81, 1.40, w(u))), lambda u: lerp(34, 40, sm(u)), foco=lambda u: lerp(.34, 1.6, w(u)), ab=lambda u: lerp(11, 9, u), inclina=lambda u: lerp(13, 0, sm(u)))
N13 = n_('c13')
def bolsa(cx, cy, lx, ly, bvs, k, giro=0):
    """bolsa térmica laranja, acolchoada, assentada em cima do que estiver embaixo"""
    n = 46; U, V_ = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing='ij'); c, s_ = math.cos(math.radians(giro)), math.sin(math.radians(giro)); X = cx + U * lx / 2 * c - V_ * ly / 2 * s_; Y = cy + U * lx / 2 * s_ + V_ * ly / 2 * c; H = np.array([[max([h[0].z for b in bvs for h in [b.ray_cast(V(x, y, 1.8), V(0, 0, -1))] if h[0]] or [.76]) for x, y in zip(a, b_)] for a, b_ in zip(X, Y)]); H = np.maximum(BR.gf(H, 3.0), H - .004); H = BR.gf(H, 1.6)
    bd = np.clip((1 - np.maximum(np.abs(U), np.abs(V_))) / .10, 0, 1) ** .5; go = np.abs(np.sin(np.pi * (U + 1) * 2.5)) ** .5 * np.abs(np.sin(np.pi * (V_ + 1) * 1.5)) ** .5; Zt = H + .010 + bd * (.012 + .012 * go); Zb = H + .004; i = np.arange(n * n).reshape(n, n); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); bor = np.concatenate([i[:, 0], i[-1, 1:], i[-2::-1, -1], i[0, -2:0:-1]]); lat = [(int(a), int(a) + n * n, int(b) + n * n, int(b)) for a, b in zip(bor, np.roll(bor, -1))]; me = D.meshes.new('bolsa_t'); me.from_pydata(np.concatenate([np.stack([X, Y, Zt], -1).reshape(-1, 3), np.stack([X, Y, Zb], -1).reshape(-1, 3)]).tolist(), [], F.tolist() + lat); m = D.materials.get('bolsa_t') or K.cor('bolsa_t', (206, 78, 14), .6, spec=.3); q.obj('bolsa_t', me, m, liso=True)
    fi = D.materials.get('luz_fio') or K.tela('luz_fio', None, 2.2, (255, 96, 24)); L_ = [(int((.16 + .68 * t_) * (n - 1)), int((.16 + .68 * (j if ii % 2 == 0 else 1 - j)) * (n - 1))) for ii, t_ in enumerate(np.linspace(0, 1, 5)) for j in (0, .5, 1)]; pts = [V(X[a, b], Y[a, b], Zt[a, b] + .002) for a, b in L_]; q.tubo('fio_t', [p[:] for p in pts], .0032, fi)
    L = K.luz(f'q{k}', 'area', (cx, cy, 1.45), 0, (1, .46, .16), (cx, cy, .8), .3, reflete=False); return L
@E.cena('c13', N13)
def c13(cache):
    """de cima, girando e descendo: bolsas quentes, o azul vira cor de gente"""
    s = quarto(); A = moca((1.36, 0, 0), -90, tex='degelo', casaco=False); bata(A); some_malha(A, 'sapatos'); leito(A, N13, vivo=.6, baixa=lambda f: lerp(-4, -17, sm(f / N13))); A.estado(0, 0, 0); A.estado(int(N13 * .28), 0, 0); A.estado(int(N13 * .86), 1, 0); A.olhar(0, V(-1, 0, 2.6)); A.cara(0, eye_left_opened_up=.3, eye_right_opened_up=.3, mouth_open=.1, eyebrows_left_inner_up=.45, eyebrows_right_inner_up=.45); [A.cara(f, eye_left_closure=v, eye_right_closure=v) for f, v in ((0, 0), (int(N13 * .55), 0), (int(N13 * .60), 1), (int(N13 * .68), 1), (int(N13 * .76), .1))]; A.ligar(); bpy.context.scene.frame_set(0); le = BR.lencol(A, x0=-.1, x1=1.50); bv = arvore_bv(A.O['corpo'], A.O['camiseta'], *[o for o in D.objects if o.name.startswith('lencol')])
    Ls = [bolsa(*b, bv, i, g) for i, (b, g) in enumerate((((1.36, .0, .26, .40), 3), ((1.08, .01, .24, .42), -4), ((.80, -.02, .22, .40), 5), ((.52, .02, .22, .38), -5)))]; [K.energia(L, [(0, 0), (int(N13 * .2), 1), (int(N13 * .8), 9)]) for L in Ls]; s['expo'] = .12; fr = K.luz('frio', 'area', (.9, -.6, 2.4), 26, (.50, .74, 1), (1.3, 0, .9), .8); K.energia(fr, [(0, 26), (int(N13 * .25), 26), (int(N13 * .8), 3)]); A.olhar(int(N13 * .72), V(1.74, -.12, 1.80))
    ca = A.arm.matrix_world @ A.arm.pose.bones['head'].head; camera(N13, lambda u: V(lerp(.70, ca.x - .22, sm(u)), lerp(.02, -.12, sm(u)), lerp(2.55, 1.78, sm(u))), lambda u: V(lerp(.86, ca.x + .02, sm(u)), 0, lerp(.8, .98, u)), lambda u: lerp(25, 40, sm(u)), ab=9, inclina=lambda u: lerp(-58, 6, sm(u)))
N14 = n_('c14')
@E.cena('c14', N14)
def c14(cache):
    """relógio quase meio-dia; a câmera despenca até ela, sentada e tagarelando"""
    s = quarto(); s['expo'] = .22; D.objects['mon2t'].data.materials[0] = K.tela('tela_mon72', TX + 'monitor72.png', 1.2); [D.objects.remove(o, do_unlink=True) for o in list(D.objects) if o.name.startswith(('regua', 'tomada_gas'))]; X = 2.35; me_, fa = pal('c14', 'meio-dia'), pal('c14', 'ela'); q.torno('aro', [(.19, -.02), (.215, -.02), (.215, .03), (.19, .04), (.185, .02), (.19, -.02)], K.cor('aro', (70, 150, 210), .35), 72, (X - .03, 0, 2.02), (0, -math.pi / 2, 0)); disco('mostrador', .195, K.foto('mostrador', TX + 'relogio.png', .4), (X - .036, 0, 2.02), (0, 0, -90)); pt = K.cor('ponteiro', (22, 30, 44), .4); ve = K.cor('pont_v', (214, 40, 36), .4)
    for nome, c, l, m, fn in (('ph', .095, .016, pt, lambda f: 360 * (lerp(8.0, 11.84, sm(f / max(1, me_ + 4))) / 12)), ('pm', .150, .010, pt, lambda f: 360 * lerp(8.0, 11.84, sm(f / max(1, me_ + 4))))):
        o = q.caixa(nome, (0, 0, c / 2 - .012), (.006, l, c), m, bisel=.002); me = o.data; me.transform(Matrix.Translation(o.location)); o.location = (X - .044 - (.006 if nome == 'pm' else 0), 0, 2.02)
        for f in range(N14): o.rotation_euler = (math.radians(-fn(f)) * -1 * -1 if False else math.radians(fn(f)), 0, 0); o.keyframe_insert('rotation_euler', frame=f)
    q.torno('pino', [(0, .012), (.010, .010), (.010, 0), (0, 0)], ve, 24, (X - .044, 0, 2.02), (0, -math.pi / 2, 0)); A = moca((1.36, 0, 0), -90, tex='normal', casaco=False); bata(A)
    def ext(L, t):
        g = t * 30; u = sm((g - fa + 6) / 12); Ma = A.M.copy(); from captura import mistura
        for l, s_ in LADOS: A.braco(l, L(.30 + .02 * math.sin(t * 8 + s_), s_ * (.17 + .02 * math.sin(t * 6)), 1.13 + .05 * math.sin(t * 7.5 + s_ * 1.4)), atuar.un(L.E * s_ * .7 - Z3 * .8), atuar.un(L.F * .75 + Z3 * .55 + L.E * s_ * .2), atuar.un(-L.E * s_ * .5 + Z3 * .75 - L.F * .2), pose='solta', ombro=2)
        A.M = mistura(A, Ma, A.M, u)
    some_malha(A, 'sapatos'); leito(A, N14, sobe=1, baixa=lambda f: 1 + 3 * math.sin(f * .21), vira=lambda f: 9 * math.sin(f * .13), extra=ext); caras(A, [(0, x_(sobe=.4)), (fa + 10, x_(sobe=.55, abre=.15)), (fa + 20, x_(sobe=.2, aperta=.15)), (N14 - 1, x_(sobe=.5))]); fala(A, 4, N14 - 1, 7, 1.0, sorri=.5); piscadas = [A.cara(f, pisca=v) if False else None for f, v in ()]; A.estado(0, 0, 0); [A.olhar(f, V(-1.4, y, 1.35)) for f, y in ((0, -.5), (fa + 12, -.4), (fa + 20, .6), (N14 - 1, .1))]; A.ligar(); bpy.context.scene.frame_set(0); BR.lencol(A, x0=-.1, x1=1.40, teto=1.045)
    medicos(N14, (('cientista', 1.12, -.70, 150, (8, 14, 0)), ('professora', 1.15, .70, 30, (8, -14, 0))), lambda t, i: (-5 * sm((t * 30 - fa - 4) / 10), 5 * math.sin(t * 3 + i), 6 * sm((t * 30 - fa) / 14) * (1 - 2 * i)), braco=(5, -7, 12)); cab = A.arm.matrix_world @ A.arm.pose.bones['head'].head; K.luz('p14', 'area', (.2, -.6, 2.0), 20, (1, .95, .88), tuple(cab), .7); w = lambda u: sm((u - (me_ + 7) / N14) / .20)
    camera(N14, lambda u: V(lerp(lerp(1.52, 1.66, u * 2), lerp(.62, -.08, sm((u - .46) / .54)), w(u)), lerp(-.16, lerp(-.42, .05, u), w(u)), lerp(1.92, 1.36, w(u))), lambda u: V(lerp(2.3, cab.x, w(u)), 0, lerp(2.02, cab.z - .10 - .10 * sm((u - .5) / .5), w(u))), lambda u: lerp(33, 37, w(u)), ab=9, inclina=lambda u: lerp(10, -3, w(u)))
