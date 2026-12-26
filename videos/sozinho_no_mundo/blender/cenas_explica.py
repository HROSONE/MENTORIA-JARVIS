"""os quadros VIDA REAL: garganta (b3), coxa (b6), da cama até andar (b7), gerador (c5), 19 incêndios por dia (d1), geladeira (g2), mapa da zona norte (i4a)"""
import bpy, math, json, os, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, cidade3d as C, atuar
from poses import *
from cenas_cidade import qs, chave, voo
from cenas_mercado import suave
from cenas_hospital import recostado, Lugar, TOPO
from lucia import anda
D = bpy.data; V = lambda *a: Vector(a); un = atuar.un; curva = atuar.curva; AQ = os.path.dirname(os.path.abspath(__file__)); GEO = json.load(open(AQ + '/geo_sp.json')); ANAT = os.path.abspath(AQ + '/../../biblioteca3d/anatomia/anatomia.glb')
def estudio(N, fundo=(96, 146, 186), chao=(96, 146, 186), expo=.7, luz=1.0, alvo=(0, 0, 1), cubinho=.10, esc=1.0, claro=.42):
    """fundo infinito azul do canal, com luz de cima e contraluz; esc = tamanho da cena"""
    s = K.novo(cubinho * esc, forca=claro, cor=(.62, .80, 1)); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = expo; m = K.cor('fundo_cg', fundo, .9); R = 3.0 * esc; P = [(-9 * esc, 0)] + [(5 * esc + R * math.sin(a), R - R * math.cos(a)) for a in np.linspace(0, math.pi / 2, 14)] + [(5 * esc + R, 12 * esc)]; me = D.meshes.new('ciclo'); X = (-16 * esc, 16 * esc); me.from_pydata([(x, y, z) for x in X for y, z in P], [], [(i, len(P) + i, len(P) + i + 1, i + 1) for i in range(len(P) - 1)]); me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = D.objects.new('ciclo', me); s.collection.objects.link(o)
    a = Vector(alvo); K.luz('cg_chave', 'area', tuple(a + V(-2.4, -2.6, 2.8) * esc), 160 * luz * esc ** 2, (1, .95, .88), tuple(a), 1.6 * esc, reflete=False); K.luz('cg_contra', 'area', tuple(a + V(2.6, 2.2, 2.2) * esc), 150 * luz * esc ** 2, (.55, .78, 1), tuple(a), 1.4 * esc, reflete=False); K.luz('cg_frente', 'area', tuple(a + V(2.6, -3.2, .6) * esc), 40 * luz * esc ** 2, (.8, .9, 1), tuple(a), 2.0 * esc, reflete=False); K.luz('cg_fundo', 'area', (0, -1.5 * esc, 6.0 * esc), 1500 * luz * esc ** 2 * (claro > .2), (.92, .97, 1), (0, 7 * esc, 2.0 * esc), 3.5 * esc, reflete=False); return s
def prisma(nome, P, h, m, z=0.0, bisel=0.0):
    """contorno plano com altura"""
    n = len(P); me = D.meshes.new(nome); me.from_pydata([(x, y, z) for x, y in P] + [(x, y, z + h) for x, y in P], [], [list(range(n))[::-1], list(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); me.materials.append(m); o = D.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
    if bisel: b = o.modifiers.new('b', 'BEVEL'); b.width = bisel; b.segments = 3; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(50); b.harden_normals = False
    return o
def malha(nome, P, F, m, liso=True):
    me = D.meshes.new(nome); me.from_pydata([tuple(p) for p in P], [], [tuple(int(i) for i in f) for f in F]); me.materials.append(m); liso and [setattr(p, 'use_smooth', True) for p in me.polygons]; o = D.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); return o
def grade(nome, G, m, vira=False):
    """superfície a partir de uma grade (nu, nv, 3)"""
    a, b = G.shape[:2]; I = np.arange(a * b).reshape(a, b); o = malha(nome, G.reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4), m); uv = o.data.uv_layers.new(name='UVMap')
    for l in o.data.loops: i, j = divmod(l.vertex_index, b); j = b - 1 - j if vira else j; uv.data[l.index].uv = (j / (b - 1), i / (a - 1))
    return o
def disco(nome, raio, m, loc):
    """foto redonda virada para -y"""
    n = 72; A_ = [2 * math.pi * i / n for i in range(n)]; me = D.meshes.new(nome); me.from_pydata([(raio * math.cos(a), 0, raio * math.sin(a)) for a in A_], [], [list(range(n))]); uv = me.uv_layers.new(name='UVMap')
    for l in me.loops: a = A_[l.vertex_index]; uv.data[l.index].uv = (.5 + .5 * math.cos(a), .5 + .5 * math.sin(a))
    me.materials.append(m); o = D.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); o.location = loc; return o
def ossos(filtro, m, M=None):
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=ANAT); nv = [o for o in D.objects if o not in a]; bpy.context.view_layer.update(); L = {}
    for o in nv:
        if o.type == 'MESH' and filtro(o.data.name.split('.')[0], o): o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); o.data.materials.clear(); o.data.materials.append(m); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; L[o.data.name] = o
        else: D.objects.remove(o, do_unlink=True)
    return L
@E.cena('b3', qs('b3'))
def b3(cache):
    """o tubo sai da garganta; depois as pregas vocais por dentro: inchadas e tortas, e aos poucos voltando ao normal"""
    N = qs('b3'); T = N / 24; c1 = int(3.95 * 24); E.CORTES.append(c1); s = estudio(N, expo=.55, alvo=(0, 0, 1.55), luz=.55); D.objects['ciclo'].location = (0, 0, 1.05); D.objects['ciclo'].rotation_euler = (0, 0, math.radians(114)); K.luz('fundo_b3', 'area', (.6, -1.2, 2.6), 260, (.9, .96, 1), (-3.5, -1.2, 1.6), 2.0, reflete=False); os_ = K.cor('osso_cg', (222, 212, 190), .5); L = ossos(lambda n, o: (o.matrix_world @ o.bound_box[0] if False else sum(((o.matrix_world @ Vector(b)) for b in o.bound_box), Vector()) / 8).z > 1.38 and 'costal' not in n and 'orgao' not in n, os_); P = np.concatenate([np.array([v.co[:] for v in list(o.data.vertices)[::7]]) for o in L.values()]); print('CRANIO', P.min(0).round(3), P.max(0).round(3), len(L)); J = {k: np.mean([v.co[:] for v in o.data.vertices], 0).round(3).tolist() for k, o in L.items() if any(x in k for x in ('hyoid', 'mandible', 'third_cervical', 'sixth_cervical', 'seventh_cervical', 'maxilla'))}; print('PECAS', J)
    tm = Vector((0, J['osso__mandible'][1] - .045, J['osso__mandible'][2] + .030)); RO = Matrix.Translation(tm) @ Matrix.Rotation(math.radians(-17), 4, 'X') @ Matrix.Translation(-tm)
    for k_, o in L.items():
        if 'mandible' in k_ or 'lower' in k_: o.data.transform(RO)
    hy = np.array(next(v for k, v in J.items() if 'hyoid' in k)); ma = np.array(next((v for k, v in J.items() if 'mandible' in k), hy + [0, -.03, .04])); fr = -1 if ma[1] < np.array(next(v for k, v in J.items() if 'third_cervical' in k))[1] else 1; x0 = hy[0]; tq = K.cor('traq', (206, 150, 140), .45); tu = C.verniz(K.cor('tubo_ar', (150, 214, 236), .12, spec=.8), .8, .05)
    for i in range(9): q.torno('anel', [(.0095, -.0024), (.0122, -.0016), (.0122, .0016), (.0095, .0024)], tq, 36, (x0, hy[1] - fr * .012, hy[2] - .060 - i * .0072))
    q.torno('laringe', [(.0105, -.034), (.0135, -.026), (.0125, -.018), (.0165, -.006), (.0185, .008), (.0165, .018), (.0125, .020)], tq, 40, (x0, hy[1] - fr * .012, hy[2] - .024)); q.torno('traq_in', [(.0100, -.150), (.0100, -.050)], K.cor('traq2', (176, 96, 92), .5), 36, (x0, hy[1] - fr * .012, hy[2]))
    zb = J['osso__left_maxilla'][2] - .024; ym = J['osso__left_maxilla'][1]; gy = hy[1] - fr * .012; pts = [V(x0, gy, hy[2] - .120), V(x0, gy, hy[2] - .06), V(x0, gy + fr * .001, hy[2] - .02), V(x0, gy + fr * .002, zb - .020), V(x0, gy + fr * .012, zb - .002), V(x0, ym - .010, zb + .002), V(x0, ym + .035, zb - .008), V(x0, ym + .085, zb - .034), V(x0, ym + .13, zb - .075)]
    cu = D.curves.new('trilho_t', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); [setattr(sp.points[i], 'co', (*p, 1)) for i, p in enumerate(pts)]; sp.use_endpoint_u = True; sp.order_u = 4; ob = D.objects.new('t', cu); s.collection.objects.link(ob); bpy.context.view_layer.update(); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W_ = np.array([v.co[:] for v in me.vertices]); D.objects.remove(ob, do_unlink=True); se = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W_, axis=0), axis=1))]; ext = W_[-1] - W_[-2]; ext /= np.linalg.norm(ext); at = lambda u: W_[-1] + ext * (u - se[-1]) if u > se[-1] else np.array([np.interp(u, se, W_[:, i]) for i in range(3)]); n = 90; m = 18; sai = suave([(.6, 0), (3.7, .34)]); tb = grade('tubo_ar', np.zeros((n, m + 1, 3)), tu); tb['viva'] = 1; a_ = np.linspace(0, 2 * np.pi, m + 1)
    def tubo_(f):
        d = sai(f / 24); C_ = np.array([at(d + u) for u in np.linspace(0, se[-1], n)]); t = np.gradient(C_, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; l = np.array([1., 0, 0]); b = np.cross(t, l); R_ = .0052; G = C_[:, None] + R_ * (np.cos(a_)[None, :, None] * l + np.sin(a_)[None, :, None] * b[:, None]); tb.data.vertices.foreach_set('co', G.reshape(-1, 3).astype(np.float32).ravel()); tb.data.update()
    K.por_quadro(tubo_); tubo_(0)
    # por dentro, em centímetros (1 = 1 cm), longe do crânio
    B0 = np.array([0, 0, 40.]); r = np.random.default_rng(5); mu = K.cor('mucosa', (214, 118, 112), .28, spec=.6); C.verniz(mu, .7, .12); pr = C.verniz(K.foto('prega', C.T + 'v_prega.png', .24), .7, .10); na, nz = 96, 46; A_ = np.linspace(0, 2 * np.pi, na + 1); rui = lambda a, z: .035 * np.sin(5 * a + 3 * z) + .03 * np.sin(9 * a - 5 * z + 1) + .02 * np.sin(17 * a + 9 * z); zz = np.linspace(-4.5, 1.7, nz); G = np.zeros((nz, na + 1, 3))
    for i, z in enumerate(zz): R1 = (1.02 if z < -.5 else 1.02 + .55 * (z + .5) ** 1.3) + rui(A_, z) + (.07 * np.cos(z * 7) if z < -.6 else 0); G[i] = np.stack([np.cos(A_) * R1, np.sin(A_) * R1 * 1.12, np.full(na + 1, z)], 1)
    for i, z in enumerate(zz): fa_ = .34 * np.exp(-((z - .62) / .17) ** 2) * np.abs(np.cos(A_)) ** 1.6 + .30 * np.exp(-((z - .45) / .42) ** 2) * np.clip(-np.sin(A_), 0, 1) ** 3 * (1 - .75 * np.exp(-(np.cos(A_) / .22) ** 2)); ra_ = np.hypot(G[i, :, 0], G[i, :, 1]); G[i, :, :2] *= (1 - fa_ / ra_)[:, None]
    grade('via', G[:, ::-1] + B0, mu); q.torno('fundo_v', [(0, 0), (1.1, 0)], K.cor('fundo_v', (40, 10, 12), .9), 40, tuple(B0 + [0, 0, -4.45])); inch = lambda t: float(curva(t, [(3.9, 1), (5.7, 1), (7.8, 0)])); nu, nv = 40, 60; FO = {}
    for e in (-1, 1): FO[e] = grade('prega', np.zeros((nv, nu, 3)), pr, e < 0); FO[e]['viva'] = 1
    U, Y = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='xy')
    def pregas(f):
        t = f / 24; k = inch(t); som = max(0, math.sin(t * 2.4 + 1.1)) ** .4 * (t > 4.2)
        for e in (-1, 1):
            ab = .26 * (1 - som) + som * (.028 + .055 * max(0, math.sin(t * 40 + (1.6 * k if e > 0 else 0))) + .05 * k); yy = Y * 1.35; bo = ab * np.clip((1.02 - yy) / 2, 0, 1) * 1.15 + .008; calo = k * (.11 * np.exp(-((yy - (.12 if e > 0 else -.18)) / .30) ** 2) + .05 * np.sin(Y * 7 + e)); bo = np.maximum(bo - calo * .55, .003); q_ = U ** 1.6; x = e * (bo + (1.75 - bo) * q_); y = yy; dx_ = np.abs(x) - bo; cr = np.sqrt(np.clip(1 - np.clip(1 - dx_ / .11, 0, 1) ** 2, 0, 1)); z = -.16 + .16 * cr + .05 * np.exp(-((dx_ - .22) / .16) ** 2) - .10 * np.clip(dx_ - .35, 0, 1) + k * .17 * np.exp(-((dx_ - .15) / .17) ** 2) * np.clip(1 - (yy / 1.1) ** 4, 0, 1) + .03 * som * math.sin(t * 40) * np.exp(-(dx_ / .12) ** 2); P_ = np.stack([x, y, z], 2) + B0; P_ = P_ if e > 0 else P_[:, ::-1]; FO[e].data.vertices.foreach_set('co', P_.reshape(-1, 3).astype(np.float32).ravel()); FO[e].data.update()
    K.por_quadro(pregas); pregas(0); br = K.luz('endo', 'area', tuple(B0 + [.5, .6, 5.6]), 300, (1, .96, .92), tuple(B0), .6, reflete=False); ve = K.luz('endo_v', 'area', tuple(B0 + [-.6, .3, 5.2]), 0, (1, .16, .12), tuple(B0), .7, reflete=False); K.energia(ve, [(0, 300), (int(5.7 * 24), 300), (int(7.8 * 24), 20), (N, 20)]); E.EXPO[:] = [(0, -.05), (c1 - 1, -.05), (c1, -.25), (N, -.25)]
    for f in range(N):
        if f < c1: k = f / c1; g = math.radians(66 - 26 * k); p = V(x0 + .62 * math.sin(g), hy[1] + fr * .62 * math.cos(g) * .9 + fr * .03, hy[2] + .06); E.cam(f, p, V(x0, hy[1] + fr * .035, hy[2] + .025), 42, .62, 5.6)
        else: k = (f - c1) / (N - c1); p = V(*B0) + V(.25 * math.sin(k * 2), -.35 + .25 * k, 6.4 - .7 * k); E.cam(f, p, V(*B0) + V(0, .02, 0), 50, 6.3, 9)
@E.cena('b6', qs('b6'))
def b6(cache):
    """fatia da coxa, limpa como modelo de aula: o músculo encolhe do dia 1 ao dia 10 e o contorno antigo fica marcado"""
    N = qs('b6'); T = N / 24; s = estudio(N, expo=.10, alvo=(0, 0, .9), luz=.9); pe = K.cor('pele_cg', (222, 170, 140), .5); go = K.cor('gord_cg', (240, 212, 140), .5); mu = K.tx('red_sand', .22, 'musc_cg', .42, .5, cor=(172, 46, 44)) if False else C.verniz(K.cor('musc_cg', (178, 48, 46), .40), .35, .25); mu2 = C.verniz(K.cor('musc_cg2', (158, 38, 40), .40), .35, .25); os_ = K.cor('osso_cg', (236, 228, 206), .5); me_ = K.cor('medula', (226, 160, 96), .6); fa = K.cor('fascia', (238, 226, 214), .5); br = K.cor('base_cg', (208, 222, 232), .35); enc = suave([(1.6, 0), (7.4, 1)]); k = lambda t: 1 - .105 * enc(t); H = .62
    q.torno('base', [(0, 0), (.74, 0), (.76, .02), (.76, .05), (.70, .07), (0, .07)], br, 96, (0, 0, 0)); esc_ = q.vazio('coxa', (0, 0, .07)); q.PAI[0] = esc_; q.torno('pele', [(.46, 0), (.475, .30), (.50, H), (.478, H + .004)], pe, 96); q.torno('gordura', [(.480, H), (.440, H + .003), (.430, H - .01), (.430, H - .10)], go, 96); q.torno('fasc', [(.432, H - .012), (0, H - .012)], fa, 96); q.PAI[0] = None
    q.torno('osso', [(.088, 0), (.088, H + .035), (.080, H + .042), (.052, H + .040), (.050, H + .02)], os_, 64, (0, .03, .07)); q.torno('medula', [(.052, H + .024), (0, H + .026)], me_, 48, (0, .03, .07)); r = np.random.default_rng(2); MU = []
    CE = [np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) * ra for a, ra in ((-90, .325), (-140, .285), (-40, .285), (-90, .175), (178, .300), (2, .300), (48, .300), (132, .300), (90, .330), (90, .200))]; OS = np.array([0, .03]); w = h = .11
    for i_, c in enumerate(CE):
        P = []
        for x in np.linspace(0, 2 * np.pi, 96, endpoint=False):
            d = np.array([math.cos(x), math.sin(x)]); L_ = [((o_ - c) @ (o_ - c) / 2) / (d @ (o_ - c)) - .006 / (d @ (o_ - c) / np.linalg.norm(o_ - c)) for j_, o_ in enumerate(CE) if j_ != i_ and d @ (o_ - c) > 1e-3]; b_ = c @ d; L_.append(-b_ + math.sqrt(b_ * b_ - c @ c + .422 ** 2)); v_ = c - OS; b_ = v_ @ d; di_ = b_ * b_ - v_ @ v_ + .102 ** 2
            if di_ > 0 and b_ < 0: L_.append(-b_ - math.sqrt(di_))
            L_ = np.maximum(np.array(L_), .02); P.append((L_ ** -9.).sum() ** (-1 / 9))
        P = np.array(P); P = (P + np.roll(P, 1) + np.roll(P, -1) + np.roll(P, 2) + np.roll(P, -2)) / 5; t_, n_ = np.array([1., 0]), np.array([0, 1.]); w = h = float(P.min()) * 1.02; o = prisma('musculo', [(p_ * math.cos(x), p_ * math.sin(x)) for p_, x in zip(P, np.linspace(0, 2 * np.pi, 96, endpoint=False))], .10, mu if i_ % 2 else mu2, 0, .012); o.location = (c[0], c[1], .07 + H - .085); MU.append((o, c))
        for _ in range(int(150 * w * h / .012)):                                    # feixes: pontinhos claros na face cortada
            u, v = r.uniform(-.85, .85, 2)
            if u * u + v * v < .72: p = t_ * w * u + n_ * h * v; x = q.torno('feixe', [(0, .0012), (r.uniform(.003, .0075), 0)], K.cor('feixe', (206, 92, 84), .5), 7, (p[0], p[1], .1006)); x.parent = o
    ant = q.torno('antes', [(.503, -.002), (.509, .001), (.509, .007), (.503, .010)], q.emissor('luz_antes', (120, 214, 255), 2.4), 128, (0, 0, .07 + H)); K.some(ant, [(0, 0), (int(1.7 * 24), 1)])
    for f in range(N):
        v = k(f / 24); esc_.scale = (v, v, 1); esc_.keyframe_insert('scale', frame=f)
        for o, c in MU: o.scale = (v * .985, v * .985, 1); o.location = (c[0] * v, c[1] * v, .07 + H - .085); o.keyframe_insert('scale', frame=f); o.keyframe_insert('location', frame=f)
        t = f / 24; u = t / T; g = math.radians(-24 + 46 * u); E.cam(f, V(2.5 * math.sin(g), -2.5 * math.cos(g), 1.95 + .25 * u), V(0, 0, .56), 46 + 5 * u, 2.7, 8)
def barro(g, m, nome):
    """congela a pessoa na pose do quadro atual como estátua"""
    dg = bpy.context.evaluated_depsgraph_get(); P, F, k = [], [], 0
    for n, o in g.O.items():
        if n in ('cilios', 'sobrancelhas'): continue
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); co = np.array([(e.matrix_world @ v.co)[:] for v in me.vertices]); tr = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', tr); P.append(co); F.append(tr.reshape(-1, 3) + k); k += len(co); e.to_mesh_clear()
    return malha(nome, np.concatenate(P), np.concatenate(F), m)
@E.cena('b7', qs('b7'))
def b7(cache):
    """da cama até andar: sete estátuas numa linha do tempo; no fim a câmera acelera"""
    N = qs('b7'); T = N / 24; s = estudio(N, expo=.45, alvo=(0, 0, 1), luz=1.0, cubinho=.16); D.objects['ciclo'].scale = (3, 1, 1); ba = [C.verniz(K.cor(f'barro{i}', c, .42), .3, .2) for i, c in enumerate(((112, 150, 188), (122, 164, 200), (134, 178, 210), (148, 192, 220), (166, 206, 228), (188, 218, 234), (236, 196, 96)))]; br = K.cor('movel_cg', (206, 220, 230), .45); az = K.cor('trilho_cg', (84, 160, 208), .4); X = [-7.2, -4.7, -2.4, -.2, 1.7, 3.4, 5.1]; g = K.Gente('lucas12', (0, 0, 0), 0, 1.52); arm = g.arm
    E.EXPO[:] = E.EXPO
    def cama(x, enc): q.caixa('colch', (x + .0, 0, .56), (2.0, .92, .16), br, bisel=.05, seg=4); q.caixa('estr', (x, 0, .42), (2.04, .94, .08), az, bisel=.015); [q.caixa('pe', (x + a, b, .19), (.06, .06, .38), az) for a in (-.92, .92) for b in (-.40, .40)]; an = math.radians(enc); q.caixa('encosto', (x + .36 + .32 * math.cos(an), 0, .66 + .32 * math.sin(an)), (.74, .88, .13), br, bisel=.045, seg=4, giro=(0, -an, 0)) if enc else q.caixa('travess', (x + .74, 0, .69), (.40, .66, .12), br, bisel=.055, seg=5)
    LE = lambda x, d=0: Lugar((x + d, 0), -90)
    def deita(t, x, inc):
        """de costas no colchão; inc = graus do tronco para cima"""
        L = LE(x); corpo(g, L, 0, .82, frente=-4, baixa=0); Xe, _ = g._eixos(); g.gira('pelvis', rot(Xe, -86 + inc)); g.gira('pelvis', rot(Z, -90)); q0 = g.P('pelvis'); g.anda('pelvis', np.array([x + .10 + .02 * inc / 40, 0, .64 + .11]) - q0); g.cabeca(baixa=8 + inc * .25)
        for l, e in LADOS: g.perna(l, np.array([x - .80, 0, .64 + .045]) + L.E * e * .10, un(Z + L.E * e * .2), un(Z * .95 + L.F * .2)); g.braco(l, np.array([x + .16 - .003 * inc, 0, .69]) + L.E * e * .30, un(L.E * e - L.F * .3), un(L.F - L.E * e * .1), -Z, pose='mesa', ombro=1)
    def pose(i):
        x = X[i]; g.zera()
        if i == 0: deita(0, x, 0)
        elif i == 1: deita(0, x, 38)
        elif i == 2: g.sentado(0, (x, -.16, .73), 0, pes=[(x + .11, -.66), (x - .11, -.66)], frente=16, cabeca=(20, 0, 0)); [g.braco(l, np.array([x + e * .33, -.20, .67]), un(g.E * e - g.F * .5), un(g.E * e * .5 + g.F * .8 - Z * .1), -Z, pose='mesa', ombro=3) for l, e in LADOS]
        elif i == 3: g.sentado(0, (x, 0, .56), 0, pes=[(x + .12, -.52), (x - .12, -.52)], frente=34, cabeca=(-14, 0, 0)); [g.braco(l, np.array([x + e * .27, -.46, .815]), un(g.E * e - Z * .6), un(g.F * .7 - Z * .3), un(-Z - g.F * .2), pose='segura', ombro=4) for l, e in LADOS]
        elif i == 4: g.em_pe(0, (x, 0), 0, frente=15, cabeca=(10, 0, 0)); [g.braco(l, np.array([x + e * .26, -.31, .90]), un(g.E * e - Z * .8), un(g.F * .7 - Z * .4), un(-Z), pose='segura', ombro=4) for l, e in LADOS]
        elif i == 5: g.em_pe(0, (x, 0), 0, frente=5, cabeca=(4, 0, 0)); g.braco('r', np.array([x - .30, -.12, .84]), un(-g.E - Z * .8 - g.F * .3), un(g.F * .8 - Z * .5), un(-Z), pose='segura', ombro=2); g.solto('l', abre=9, frente=8, dobra=18, afasta=4)
        else: anda(g, 1.25, [(x, 1.44), (x, -3)], 1.15, .60, frente=2, cabeca=(-4, 0, 0))
    for i in range(7): g.gravar(0, 1, lambda t, i=i: pose(i)); s.frame_set(0); barro(g, ba[i], f'estatua{i}')
    for o in list(g.O.values()): D.objects.remove(o, do_unlink=True)
    r = arm
    while r.parent: r = r.parent
    [D.objects.remove(o, do_unlink=True) for o in [x for x in D.objects if x in (arm, r)]]; cama(X[0], 0); cama(X[1], 38); q.caixa('banco', (X[2], .22, .56), (1.0, .92, .16), br, bisel=.05, seg=4); q.caixa('banco_e', (X[2], .22, .42), (1.04, .94, .08), az, bisel=.015); [q.caixa('pe', (X[2] + a, .22 + b, .19), (.06, .06, .38), az) for a in (-.44, .44) for b in (-.40, .40)]; x = X[3]; q.caixa('ass', (x, .06, .42), (.50, .48, .07), br, bisel=.02); q.caixa('cost', (x, .31, .74), (.48, .05, .42), br, bisel=.02); [q.tubo('cad', [(x + a, b, 0), (x + a, b, .42)], .016, az) for a in (-.22, .22) for b in (-.14, .28)]
    for x, y in ((X[3], -.28), (X[4], -.14)):                                       # andador
        for e in (-1, 1): q.tubo('anda', [(x + e * .27, y - .42, .02), (x + e * .27, y - .30, .86), (x + e * .27, y - .22, .90 - .06 * 0), (x + e * .27, y - .02, .90), (x + e * .27, y + .06, .84), (x + e * .28, y + .14, .02)], .014, az, 12); q.tubo('anda', [(x + e * .27, y - .36, .42), (x + e * .275, y + .10, .42)], .010, az)
        for z in (.36, .70): q.tubo('anda', [(x - .27, y - .37 + .1 * (z > .5) * .6, z), (x + .27, y - .37 + .1 * (z > .5) * .6, z)], .010, az)
    x = X[5]; q.tubo('beng', [(x - .30, -.20, .01), (x - .30, -.19, .82), (x - .30, -.16, .865), (x - .30, -.06, .865)], .012, az, 12)
    q.caixa('linha', (-1.0, -1.02, .006), (15.4, .05, .012), q.emissor('luz_linha', (110, 200, 255), 1.6), bisel=0); [q.torno('marco', [(0, .020), (.075, .020), (.085, 0)], q.emissor('luz_marco', (170, 226, 255), 2.0) if i < 6 else q.emissor('luz_marco2', (255, 206, 96), 2.6), 40, (x, -1.02, 0)) for i, x in enumerate(X)]
    for k in range(-3, 4): K.luz(f'fila{k}', 'area', (k * 2.6 - 1, -2.6, 3.0), 55, (1, .95, .88), (k * 2.6 - 1, 0, .8), 1.6, reflete=False) if k % 2 == 0 else None
    cx = curva; an = [(0, X[0] + .2), (1.6, X[0] + .5), (9.8, X[3] + .4), (12.0, X[6]), (T, X[6] + .1)]
    for f in range(N): t = f / 24; x = float(chave(an, t)); d = float(chave([(0, 3.7), (9.6, 4.3), (12, 3.6)], t)); E.cam(f, V(x - .9, -d, 1.35), V(x + .15, 0, .82), 30, d + .1, 7)
@E.cena('c5', qs('c5'))
def c5(cache):
    """a casa do gerador: o motor treme, o ponteiro desce até o vazio, a luz falha e tudo para"""
    N = qs('c5'); T = N / 24; s = K.novo(.10, neblina=.02, cor_neblina=(.03, .032, .036), forca=.03); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = 1.05; K.sala(-2.6, 2.8, -2.2, 1.9, 2.8, K.tx('concrete_wall_006', 2.0, 'par_g', .85), K.tx('concrete_floor_worn_001', 2.0, 'chao_g', .6), K.cor('teto_g', (96, 98, 100), .9)); am = C.verniz(K.cor('ger_am', (206, 148, 26), .42), .4, .2); pr = K.cor('ger_pr', (26, 27, 30), .5); al = K.cor('ger_al', (150, 154, 158), .35, 1); cz = K.cor('ger_cz', (92, 98, 104), .5); fim = 8.35; viv = lambda t: float(curva(t, [(0, 1), (6.4, 1), (7.0, .45), (7.3, .9), (7.8, .3), (fim, 0)]))
    q.caixa('berco', (.1, .75, .12), (3.3, 1.05, .22), pr, bisel=.015); mo = q.vazio('motor', (0, 0, 0)); q.PAI[0] = mo; q.caixa('bloco', (-.25, .75, .72), (1.25, .56, .74), am, bisel=.03, seg=3); [q.torno('cab', [(0, .10), (.085, .095), (.10, .07), (.10, 0)], pr, 28, (-.72 + .31 * i, .75, 1.09)) for i in range(4)]; [q.tubo('col', [(-.72 + .31 * i, .62, 1.12), (-.72 + .31 * i, .42, 1.10), (-.72 + .31 * i, .38, .98)], .030, al, 14) for i in range(4)]; q.tubo('coletor', [(-.85, .37, .96), (.40, .37, .96)], .046, al, 18); q.torno('altern', [(0, -.45), (.30, -.44), (.34, -.40), (.34, .36), (.28, .42), (0, .43)], cz, 56, (.95, .75, .70), (0, math.pi / 2, 0)); [q.caixa('aleta', (.95, .75 + .345 * math.sin(a), .70 + .345 * math.cos(a)), (.60, .012, .03), cz, bisel=.002, giro=(-a, 0, 0)) for a in np.linspace(0, 2 * math.pi, 26, endpoint=False)]; q.caixa('radiador', (-1.32, .75, .80), (.16, .86, 1.10), pr, bisel=.02); [q.caixa('colm', (-1.41, .75, .32 + .055 * i), (.02, .78, .012), al, bisel=0) for i in range(18)]; [q.tubo('mang', [(-1.22, .60 + .3 * j, 1.20 - .7 * j), (-1.02, .60 + .3 * j, 1.22 - .7 * j), (-.88, .64 + .22 * j, 1.05 - .5 * j)], .034, pr, 14) for j in (0, 1)]; q.torno('volante', [(0, .03), (.26, .03), (.27, 0), (.26, -.03), (0, -.03)], al, 48, (.48, .75, .66), (0, math.pi / 2, 0)); q.PAI[0] = None
    pol = q.vazio('polia', (-.98, .75, .80)); q.PAI[0] = pol; [q.caixa('pa', (0, .16 * math.cos(a), .16 * math.sin(a)), (.02, .30, .10), al, bisel=.004, giro=(a, .35, 0)) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]; q.PAI[0] = None
    q.tubo('escape', [(.40, .37, .96), (.62, .40, 1.25), (.62, .60, 1.9), (.62, .60, 2.9)], .055, al, 18); q.caixa('tanque', (1.95, -.35, 1.02), (.62, .95, .92), K.cor('tanque_g', (62, 98, 120), .45), bisel=.05, seg=4); [q.caixa('tq_pe', (1.95 + a, -.35 + b, .29), (.06, .06, .58), pr) for a in (-.24, .24) for b in (-.38, .38)]; q.tubo('mang_c', [(1.70, -.30, .60), (1.45, -.1, .30), (.9, .25, .28), (.3, .42, .42)], .016, pr, 10)
    fx = 1.634; di = disco('mostrador', .20, K.foto('m_tanque', C.T + 'h_tanque.png', .35), (fx, -.35, 1.12)); di.rotation_euler = (0, 0, -math.pi / 2); q.torno('aro_m', [(.196, .004), (.222, .016), (.226, 0), (.222, -.012)], al, 64, (fx + .004, -.35, 1.12), (0, -math.pi / 2, 0)); ag = q.vazio('agulha', (fx - .010, -.35, 1.12)); q.PAI[0] = ag; q.caixa('ponteiro', (0, 0, .062), (.004, .011, .150), K.cor('pont', (232, 66, 34), .4), bisel=.001); q.torno('pino', [(0, .012), (.014, .010), (.016, 0)], pr, 24, (0, 0, 0), (0, -math.pi / 2, 0)); q.PAI[0] = None; ng = suave([(0, .60), (3.2, .40), (6.2, .06), (7.6, 0)]); fo = 0.0
    lamp = K.quadro('tela_lamp', .9, .10, K.tela('tela_mlamp', None, 5.0, (255, 236, 200)), (.2, -.4, 2.70)); lamp.rotation_euler = (math.pi / 2, 0, 0); te = K.luz('luz_teto_g', 'area', (.2, -.4, 2.62), 60, (1, .92, .78), (.4, 0, 0), .9, .3, reflete=False); K.luz('fresta', 'area', (-2.3, -1.7, 2.2), 7, (.55, .72, 1), (.8, .2, .8), .5, reflete=False); W_ = []; rr = np.random.default_rng(3)
    for f in range(N + 1):
        t = f / 24; v = viv(t); fo += v * 1.4; tr = v * .0042; mo.location = (tr * math.sin(f * 2.1), tr * math.sin(f * 2.9 + 1), tr * .8 * math.sin(f * 2.5 + 2)); mo.keyframe_insert('location', frame=f); pol.rotation_euler = (fo, 0, 0); pol.keyframe_insert('rotation_euler', frame=f); a = math.radians(-120 + 240 * ng(t)) + .01 * v * math.sin(f * 2.3); ag.rotation_euler = (a * 1, 0, 0); ag.keyframe_insert('rotation_euler', frame=f); W_.append((f, 60 * (0 if t > fim + .1 else (.35 + .65 * v) * (1 if v > .95 else rr.uniform(.35, 1)))))
    K.energia(te, W_); K.liga(lamp, [(f, w / 60) for f, w in W_]); voo(N, [(0, (-1.75, -1.55, 1.45)), (3.6, (.30, -1.05, 1.28)), (8.0, (1.02, -.52, 1.16)), (T, (.86, -.62, 1.20))], [(0, (.0, .70, .80)), (3.6, (1.35, -.05, 1.05)), (8.0, (1.63, -.35, 1.12)), (T, (1.63, -.33, 1.12))], [(0, 25), (3.6, 28), (8, 34), (T, 32)], 5)
def plano_(P, c, k): return [((x - c[0]) * math.cos(math.radians(c[1])) * k, (y - c[1]) * k) for x, y in P]
CID = [(-46.63, -23.55), (-46.46, -23.47), (-46.75, -23.62), (-46.33, -23.96), (-47.06, -22.90), (-47.46, -23.50), (-45.88, -23.18), (-47.81, -21.18), (-49.38, -20.82), (-49.07, -22.32), (-51.39, -22.13), (-50.43, -21.21), (-47.40, -20.54), (-47.65, -22.73), (-49.95, -22.22), (-48.18, -21.79), (-47.56, -22.41), (-46.54, -23.66), (-45.41, -23.62)]
@E.cena('d1', qs('d1'))
def d1(cache):
    """o estado de São Paulo à noite: dezenove pontos de fogo em um dia; cada um é apagado"""
    N = qs('d1'); T = N / 24; s = estudio(N, fundo=(12, 26, 48), chao=(12, 26, 48), claro=.10, expo=.65, alvo=(0, .2, .2), luz=.55); D.objects['ciclo'].location = (0, 0, -.35); c = (-48.9, -22.4); k = .52; P = plano_(GEO['estado'], c, k); P = P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]; prisma('estado', P[:-1] if P[0] == P[-1] else P, .16, C.verniz(K.cor('estado_m', (44, 84, 128), .55), .3, .2), 0, .006); bo = [V(x, y, .163) for x, y in P]; q.tubo('borda', bo, .007, q.emissor('luz_borda', (110, 190, 255), 1.3), 6, True); G = q.PASTA if False else None
    for i in range(-9, 10): pass
    r = np.random.default_rng(7); ordem = r.permutation(19); fog = q.emissor('luz_fogo', (255, 112, 20), 2.6); hal = q.emissor('luz_brasa', (255, 70, 14), 1.2); azu = q.emissor('luz_bomb', (120, 206, 255), 3)
    for j, i in enumerate(ordem):
        x, y = plano_([CID[i]], c, k)[0]; ta = 2.1 + 2.35 * j / 18; tb = 6.3 + 2.6 * j / 18; a = q.torno('fogo', [(0, .20), (.014, .13), (.026, .06), (.022, .01), (0, 0)], fog, 16, (x, y, .165)); b = q.torno('brasa', [(0, .004), (.050, .003), (.054, 0)], hal, 32, (x, y, .163)); an = q.torno('anel_b', [(.056, .004), (.070, .005), (.074, 0)], azu, 40, (x, y, .164))
        for f in range(N):
            t = f / 24; v = float(curva(t, [(ta, 0), (ta + .22, 1.25), (ta + .4, 1), (tb, 1), (tb + .30, 0)])); u = float(curva(t, [(tb - .14, 0), (tb + .1, 1.5), (tb + .55, 1.55)])) * (t < tb + .6); z = 1 + .16 * math.sin(f * 1.9 + j * 2) + .1 * math.sin(f * 3.1 + j); a.scale = (max(.001, v), max(.001, v), max(.001, v * z)); b.scale = (max(.001, v),) * 3; an.scale = (max(.001, u), max(.001, u), 1); [o.keyframe_insert('scale', frame=f) for o in (a, b, an)]
    voo(N, [(0, (-.5, -3.3, 2.7)), (T, (.55, -2.5, 2.15))], [(0, (0, -.05, .05)), (T, (.25, -.05, .08))], [(0, 34), (T, 36)], 9)
@E.cena('g2', qs('g2'))
def g2(cache):
    """geladeira e congelador em corte: o frio (azul) vai embora; embaixo quatro horas, em cima um dia"""
    from cenas_cozinha import geladeira
    N = qs('g2'); T = N / 24; s = estudio(N, fundo=(96, 146, 186), expo=.35, alvo=(0, 0, 1.2), luz=.8); M = {}; r_, po = geladeira(M, (0, 0, .16), 0)
    for o in list(po.children_recursive): D.objects.remove(o, do_unlink=True)
    [D.objects.remove(o, do_unlink=True) for o in list(D.objects) if o.name.startswith('gela_t')]; bo = D.materials['gela_o']; br = D.materials['gela_i']; z0 = 1.70; [q.caixa('cong', p, t, m, bisel=.006) for p, t, m in (((0, .30, z0 + .26), (.68, .04, .56), br), ((-.325, 0, z0 + .26), (.03, .56, .56), br), ((.325, 0, z0 + .26), (.03, .56, .56), br), ((0, 0, z0 - .01), (.68, .58, .035), br), ((0, 0, z0 + .54), (.68, .58, .035), br), ((-.355, 0, z0 + .27), (.02, .60, .64), bo), ((.355, 0, z0 + .27), (.02, .60, .64), bo), ((0, 0, z0 + .60), (.73, .60, .06), bo))]; CO = lambda n, c: K.cor(n, c, .5); r = np.random.default_rng(4)
    it = [('leite', (-.18, .02, .16), (.09, .09, .24), (236, 238, 240)), ('suco', (-.06, .05, .16), (.08, .08, .26), (240, 150, 40)), ('pote', (.13, 0, .16), (.20, .15, .10), (84, 150, 190)), ('pote2', (.13, 0, .262), (.18, .14, .08), (204, 96, 76)), ('queijo', (-.15, 0, .525), (.20, .13, .09), (240, 200, 96)), ('caixa', (.12, .03, .525), (.17, .20, .13), (214, 220, 210)), ('ovos', (0, 0, .865), (.34, .16, .05), (190, 168, 140)), ('carne', (-.15, 0, 1.225), (.22, .16, .06), (180, 60, 60)), ('manteiga', (.14, 0, 1.225), (.14, .09, .06), (244, 220, 130)), ('gelo', (-.14, .0, z0 + .01), (.24, .16, .06), (206, 232, 246)), ('congel', (.14, .02, z0 + .01), (.22, .18, .16), (120, 170, 110)), ('congel2', (-.14, .02, z0 + .075), (.22, .17, .13), (190, 90, 90)), ('sorv', (.13, .0, z0 + .175), (.20, .16, .12), (238, 190, 206))]
    for n, (x, y, z), t, c in it: q.caixa(n, (x, y, z + t[2] / 2), t, CO('m_' + n, c), bisel=min(t) * .14, seg=3)
    for i in range(12): q.torno('ovo', [(0, .056), (.012, .052), (.021, .036), (.023, .022), (.016, .005), (0, 0)], CO('ovo_m', (232, 206, 178) if True else 0), 20, (-.135 + .054 * (i % 6), -.03 + .06 * (i // 6), .885)); 
    for i in range(3): q.torno('maca', [(0, .062), (.010, .070), (.030, .066), (.038, .040), (.030, .010), (.010, .002), (0, .006)], CO('maca_m', (190, 40, 36)), 28, (.02 + .08 * i, -.13, .525))
    fr1 = K.luz('frio1', 'area', (0, -.10, 1.55), 9, (.40, .72, 1), (0, 0, .4), .46, .3, reflete=False); fr2 = K.luz('frio2', 'area', (0, -.10, z0 + .50), 6, (.40, .72, 1), (0, 0, z0), .46, .3, reflete=False); f_ = lambda t: round(t * 24); K.energia(fr1, [(0, 9), (f_(1.2), 9), (f_(3.9), .4), (N, .4)]); K.energia(fr2, [(0, 6), (f_(2.0), 6), (f_(6.2), .3), (N, .3)])
    for nm, z, g0 in (('a', 1.02, lambda t: 4 * chave([(1.0, 0), (3.9, 1)], t)), ('b', 2.02, lambda t: 24 * chave([(1.0, 0), (6.1, 1)], t))):
        x = .98; re = disco('rel_' + nm, .25, K.foto('m_rel' + nm, C.T + 'c_relogio.png', .4), (x, -.10, z)); q.torno('aro', [(.248, .004), (.276, .022), (.282, 0), (.276, -.03), (.248, -.03)], K.cor('aro_r', (36, 60, 92), .3), 64, (x, -.10, z), (math.pi / 2, 0, 0)); h = q.vazio('ph' + nm, (x, -.108, z)); mi = q.vazio('pm' + nm, (x, -.112, z)); pt = K.cor('pont_r', (28, 32, 38), .4); q.PAI[0] = h; q.caixa('hh', (0, 0, .055), (.016, .004, .13), pt, bisel=.001); q.PAI[0] = mi; q.caixa('mm', (0, 0, .085), (.010, .004, .19), pt, bisel=.001); q.torno('pin', [(0, .010), (.012, .008), (.014, 0)], K.cor('pin_r', (210, 60, 40), .4), 20, (0, 0, 0), (math.pi / 2, 0, 0)); q.PAI[0] = None
        for f in range(N): ho = g0(f / 24); h.rotation_euler = (0, ho / 12 * 2 * math.pi, 0); mi.rotation_euler = (0, ho * 2 * math.pi, 0); h.keyframe_insert('rotation_euler', frame=f); mi.keyframe_insert('rotation_euler', frame=f)
    voo(N, [(0, (-.9, -4.7, 1.5)), (T, (.5, -4.4, 1.4))], [(0, (.36, 0, 1.30)), (T, (.32, 0, 1.30))], [(0, 31), (T, 32)], 8)
@E.cena('i4a', 286)
def i4a(cache):
    """a cidade de São Paulo em relevo: o mato da zona norte e dois alfinetes"""
    N = 286; T = N / 24; s = estudio(N, fundo=(120, 160, 190), expo=.35, alvo=(0, .5, .2), luz=.8); D.objects['ciclo'].location = (0, 0, -.3); c = (-46.63, -23.62); k = 5.2; P = plano_(GEO['cidade'], c, k); P = P[:-1] if P[0] == P[-1] else P; P = P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]; prisma('cidade_sp', P, .16, K.cor('cid_m', (224, 216, 198), .7), 0, .006); r = np.random.default_rng(1); PN = np.array(P)
    def dentro(x, y): a, b = PN, np.roll(PN, -1, 0); c_ = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1] + 1e-12) + a[:, 0]); return c_.sum() % 2 == 1
    ph = plano_([(-46.785, -23.425)], c, k)[0]; ve = [K.cor(f'mata{i}', x, .8) for i, x in enumerate(((52, 104, 56), (70, 126, 62), (40, 86, 52)))]; pr = [K.cor(f'casa{i}', x, .7) for i, x in enumerate(((236, 232, 222), (206, 200, 190), (190, 128, 104)))]; n = 0
    for _ in range(9000):
        x, y = r.uniform(PN[:, 0].min(), PN[:, 0].max()), r.uniform(PN[:, 1].min(), PN[:, 1].max()); lat = y / k + c[1]
        if not dentro(x, y): continue
        se = lat > -23.44 + .012 * math.sin(x * 5) or math.hypot(x - ph[0], y - ph[1]) < .11 or lat < -23.80 + .01 * math.sin(x * 9)
        if se and r.random() < .72: h = r.uniform(.05, .10); q.torno('arv', [(0, h), (h * .22, h * .55), (h * .38, h * .12), (0, h * .05)], ve[r.integers(3)], 7, (x, y, .16)); n += 1
        elif not se and r.random() < .16: h = r.uniform(.02, .05) + .13 * math.exp(-((x / .35) ** 2 + ((y - .35) / .35) ** 2)) * r.random(); q.caixa('casa', (x, y, .16 + h / 2), (r.uniform(.018, .034), r.uniform(.018, .034), h), pr[r.integers(3)], bisel=0)
    print('MATA', n)
    for (lo, la), t0, co in (((-46.785, -23.425), 4.15, (236, 70, 40)), ((-46.62, -23.435), 8.5, (255, 176, 40))):
        x, y = plano_([(lo, la)], c, k)[0]; v = q.vazio('pino', (x, y, .20)); q.PAI[0] = v; m = C.verniz(K.cor(f'pino{t0}', co, .3), .8, .08); q.torno('pino_c', [(0, 0), (.010, .05), (.035, .15), (.058, .20), (.062, .235), (.050, .275), (.026, .294), (0, .298)], m, 36); q.torno('pino_f', [(0, .003), (.024, .002), (.026, 0)], K.cor('branco_p', (250, 250, 250), .4), 28, (0, -.061, .235), (math.pi / 2, 0, 0)); q.PAI[0] = None
        for f in range(N): t = f / 24; a = float(curva(t, [(t0, 1), (t0 + .28, 0)])); v.location = (x, y, .17 + 1.4 * a + .03 * abs(math.sin((t - t0 - .28) * 16)) * math.exp(-7 * max(0, t - t0 - .28)) * (t > t0 + .28)); v.scale = (1.15,) * 3 if t > t0 - .05 else (.001,) * 3; v.keyframe_insert('location', frame=f); v.keyframe_insert('scale', frame=f)
    voo(N, [(0, (.2, -2.9, 2.3)), (T, (-.35, -.95, 1.25))], [(0, (0, .1, .1)), (T, (-.35, .85, .22))], [(0, 32), (T, 35)], 7)
