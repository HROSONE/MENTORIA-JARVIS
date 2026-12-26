"""A ENFERMEIRA LÚCIA (sempre de costas ou em silhueta), a sala dos despertadores, os despertadores e o caderno"""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, atuar
from cenas_hospital import TX, glb
from cenas_predio import tintas
from poses import Z, un
D = bpy.data; V = lambda *a: Vector(a); sm = lambda u: (lambda k: k * k * (3 - 2 * k))(min(1, max(0, u)))
VERDE = (62, 142, 146)
def ajusta(g, pos, giro):
    """axila: solda a costura e alisa a dobra que se cruzava (mancha preta); nuca: o couro recua 7 mm para não furar o cabelo"""
    import bmesh
    from mathutils.kdtree import KDTree
    I = (Matrix.Translation(Vector((*pos, 0))) @ Matrix.Rotation(math.radians(giro), 4, 'Z')).inverted(); o = g.O['roupa']; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5 / max(o.matrix_world.to_scale().x, 1e-6)); bm.to_mesh(o.data); bm.free(); M = I @ o.matrix_world; vg = o.vertex_groups.new(name='axila')
    for v in o.data.vertices:
        c = M @ v.co; w = max(0, 1 - max(0, math.hypot((abs(c.x) - .165) / 1.0, (c.z - 1.215) / 1.1) - .045) / .055)
        if w > 0: vg.add([v.index], w, 'REPLACE')
    m = o.modifiers.new('axila', 'CORRECTIVE_SMOOTH'); m.factor = .5; m.iterations = 14; m.smooth_type = 'LENGTH_WEIGHTED'; m.use_only_smooth = True; m.vertex_group = 'axila'
    h, c = g.O['cabelo'], g.O['corpo']; Mh, Mc = I @ h.matrix_world, I @ c.matrix_world; H = [Mh @ v.co for v in h.data.vertices]; kd = KDTree(len(H)); [kd.insert(p, i) for i, p in enumerate(H)]; kd.balance(); topo = max(p.z for p in H); cen = Vector((0, sum(p.y for p in H) / len(H) - .02, topo - .10)); Ci = Mc.inverted()
    dentro = {}
    for v in c.data.vertices:
        p = Mc @ v.co
        if p.z > topo - .17 and p.y > cen.y + .005 and kd.find(p)[2] < (.016 if p.y < cen.y + .045 else .06): dentro[v.index] = p.copy(); v.co = Ci @ (p + (cen - p).normalized() * .007)
    # touca por baixo do cabelo: tapa o vão da malha junto do rabo
    im = next(n.image for n in h.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE'); W, A_ = im.size; px = np.array(im.pixels[:], np.float32).reshape(A_, W, 4); uv0 = h.data.uv_layers[0].data; cand = [tuple(uv0[i].uv) for i in range(0, len(uv0), 7)]; cor = np.array([px[int((v % 1) * (A_ - 1)), int((u % 1) * (W - 1))] for u, v in cand]); ok = cor[:, 3] > .97; alvo = np.median(cor[ok, :3].mean(1)); k = min((abs(cor[i, :3].mean() - alvo), i) for i in np.where(ok)[0])[1]
    bm = bmesh.new(); bm.from_mesh(h.data); uv = bm.loops.layers.uv.active; df = bm.verts.layers.deform.verify(); gi = h.vertex_groups['head'].index if 'head' in h.vertex_groups else h.vertex_groups.new(name='head').index; Hi = Mh.inverted(); nv = {}
    from mathutils.bvhtree import BVHTree
    bv = BVHTree.FromPolygons(H, [tuple(f.vertices) for f in h.data.polygons]); oc = Vector((0, max(p.y for p in H if p.z > topo - .05) * .35, topo - .095)); NA, NB = 25, 14; R = np.full((NB, NA), np.nan)
    dr = lambda b, a: Vector((math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b))); AN = [math.radians(-84 + 168 * a / (NA - 1)) for a in range(NA)]; BN = [math.radians(-38 + 118 * b / (NB - 1)) for b in range(NB)]
    for b in range(NB):
        for a in range(NA): r = bv.ray_cast(oc, dr(BN[b], AN[a])); R[b, a] = r[3] if r[0] else np.nan
    md = np.nanmedian(R)
    RT = np.full((NB, NA), np.nan)
    for b in range(NB):                                                             # no vão, usa o raio dos vizinhos; nunca sai do cabelo
        for a in range(NA):
            viz = R[max(0, b - 2):b + 3, max(0, a - 2):a + 3]; r = min(np.nanmin(viz) if np.isfinite(viz).any() else md, md * 1.15) - .0025; RT[b, a] = r if np.isfinite(R[max(0, b - 1):b + 2, max(0, a - 1):a + 2]).any() else np.nan; q_ = bm.verts.new(Hi @ (oc + dr(BN[b], AN[a]) * r)); q_[df][gi] = 1.0; nv[b, a] = q_
    for b in range(NB - 1):
        for a in range(NA - 1):
            F = bm.faces.new((nv[b, a], nv[b, a + 1], nv[b + 1, a + 1], nv[b + 1, a])); F.smooth = True
            for lo in F.loops: lo[uv].uv = cand[k]
    bm.to_mesh(h.data); bm.free()
    esc = []
    for v in c.data.vertices:                                                      # o couro que passa da touca vai para baixo dela
        p = Mc @ v.co - oc; r = p.length; az, el = math.atan2(p.x, p.y), math.asin(max(-1, min(1, p.z / max(r, 1e-6)))); a, b = (az - AN[0]) / (AN[1] - AN[0]), (el - BN[0]) / (BN[1] - BN[0])
        if 0 <= a <= NA - 1 and 1 <= b <= NB - 1 and r < .16:
            t = RT[int(b):int(b) + 2, int(a):int(a) + 2]
            if np.isfinite(t).all() and r > t.min() - .005: v.co = Ci @ (oc + p * ((t.min() - .005) / r)); esc.append(v.index)
    bm = bmesh.new(); bm.from_mesh(c.data); bm.verts.ensure_lookup_table(); ce = {i for i in esc}; bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in ce for v in f.verts)], context='FACES'); bm.to_mesh(c.data); bm.free()
def lucia(pos, giro, N, pose=None, cor=None):
    import bmesh
    g = K.Gente('mae_au', (*pos, 0), giro, 1.64, dict(cor or CORES)); o = g.O['sapatos']; M = o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (M @ v.co).z > .078], context='VERTS'); bm.to_mesh(o.data); bm.free(); ajusta(g, pos, giro); return g        # o cano da bota furava a barra da calça
CORES = dict(roupa=(.42, 1.9, 1.75, 1.0), **({'corpo': (.05, .1, 3, 1)} if __import__('os').environ.get('AZUL') else {}))                                       # uniforme verde-azulado: tira a cor da roupa original e pinta por cima
def anda(g, t, P, vel=1.05, passo=.60, frente=3, cabeca=(6, 0, 0), braco=1.0, abre=.075, t0=0.0):
    """caminha pelos pontos P=[(x, y), ...] a vel m/s, pé plantado; devolve a distância"""
    P = [np.array(p, float) for p in P]; S = [0]; [S.append(S[-1] + np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]; d = min(S[-1], max(0, (t - t0) * vel))
    def em(x):
        x = min(max(x, 0), S[-1] - 1e-6); i = max(0, int(np.searchsorted(S, x, 'right')) - 1); i = min(i, len(P) - 2); a, b = P[i], P[i + 1]; return a + (b - a) * (x - S[i]) / (S[i + 1] - S[i] + 1e-9), (b - a) / np.linalg.norm(b - a)
    p, _ = em(d); v = em(min(S[-1], d + .22))[0] - em(max(0, d - .22))[0]; v = v / (np.linalg.norm(v) + 1e-9); giro = math.degrees(math.atan2(v[0], -v[1])); f = d / passo; g.em_pe(t, tuple(p), giro, frente=frente, cabeca=cabeca, vivo=.5); g.anda('pelvis', V(0, 0, -.022 + .016 * math.cos(2 * math.pi * f)))
    F, L = np.array([v[0], v[1], 0]), np.array([-v[1], v[0], 0]); z = g.R0[g.ix['foot_l']][2, 3]; w = math.sin(math.pi * f)
    for l, s, o in (('l', 1, 0.), ('r', -1, 1.)):
        u = (f + o) / 2; n = math.floor(u); k = u - n; m = min(1, max(0, (k - .5) / .5)); x0 = (2 * n - o) * passo + passo * .5; x = x0 + 2 * passo * sm(m); c = np.array([p[0], p[1], 0]) + F * (x - d) + L * s * abre; c[2] = z + .085 * min(1, 4 * m * (1 - m)); g.perna(l, c, un(F + L * s * .06), un(F + L * s * .1 - Z * .6 * math.sin(math.pi * m) * (1 - m)), None if False else (0, 0, 1) if m in (0, 1) else None)
    for l, s in (('l', 1), ('r', -1)): g.solto(l, abre=8, frente=3 - s * 20 * w * braco, dobra=16 + 8 * abs(w), afasta=4)
    return d
# ---------------------------------------------------------------- despertadores
def despertador(tipo, loc, giro=0, hora=(4, 52), cor=(196, 60, 52), nome='desp', deita=0, vivo=None):
    """tipo 0 = de corda com dois sinos, 1 = cubinho de pilha, 2 = redondo de plástico. vivo = função(quadro) -> (minutos, tremor)"""
    r = q.vazio(nome, loc, (0, 0, math.radians(giro))); q.PAI[0] = r; m = K.cor(f'desp_{cor}', cor, .32, spec=.6); cr = K.cor('cromo', (206, 210, 214), .12, 1); pr = K.cor('ponteiro', (22, 22, 26), .4); k = {0: 0, 1: 1, 2: 2}[tipo]; mo = K.foto(f'mostrador{k}', TX + f'h_relogio{k}.png', .4, .3)
    if tipo == 0:
        R, zc = .052, .072; c = q.torno('corpo_d', [(0, -.026), (R * .9, -.026), (R, -.020), (R, .018), (R * 1.03, .022), (R * 1.0, .026), (R * .94, .024), (R * .93, .018), (0, .018)], m, 48, (0, 0, zc), (math.pi / 2, 0, 0)); fy = -.0185
        for s in (-1, 1):
            q.torno('sino', [(0, .020), (.012, .018), (.022, .010), (.026, 0), (.0245, 0), (.020, .008), (0, .017)], cr, 32, (s * .031, 0, zc + .058), (0, s * .42, 0)); q.tubo('haste', [(s * .024, 0, zc + .044), (s * .033, 0, zc + .066)], .0025, cr); q.tubo('pe', [(s * .030, 0, zc - .040), (s * .043, 0, .003)], .0045, cr)
        q.tubo('alca', [(-.030, 0, zc + .078), (-.018, 0, zc + .094), (0, 0, zc + .098), (.018, 0, zc + .094), (.030, 0, zc + .078)], .0022, cr); mt = q.caixa('martelo', (0, 0, zc + .066), (.012, .006, .010), cr, bisel=.002); q.tubo('corda', [(-.010, .030, zc), (.010, .030, zc)], .003, cr); rf = R * .92
    elif tipo == 1: W = .086; zc = W / 2; q.caixa('corpo_d', (0, 0, zc), (W, .038, W), m, bisel=.010); fy = -.0193; rf = .036; q.caixa('botao', (0, 0, W + .003), (.030, .016, .006), pr, bisel=.002)
    else: R = .058; zc = .062; q.torno('corpo_d', [(0, -.018), (R * .88, -.018), (R, -.006), (R, .010), (R * .95, .0165), (R * .90, .0165), (R * .88, .013), (0, .013)], m, 48, (0, 0, zc), (math.pi / 2, 0, 0)); fy = -.0135; rf = R * .86; q.caixa('pe', (0, .008, .004), (.060, .045, .008), m, bisel=.003)
    K.disco('face_d', rf, mo, (0, fy, zc)); H = []
    for n, L, e, dy in (('h', .52, .0042, .0012), ('m', .80, .0030, .0020)):
        p = q.vazio('eixo_' + n, (0, fy - dy, zc)); p.parent = r; p0 = q.PAI[0]; q.PAI[0] = p; q.caixa('ponteiro_' + n, (0, 0, rf * L / 2 - .004), (e, .0008, rf * L + .006), pr, bisel=0); q.PAI[0] = p0; H.append(p)
    q.torno('pino', [(0, .003), (.003, .003), (.003, 0)], pr, 14, (0, fy, zc), (math.pi / 2, 0, 0)); q.PAI[0] = None
    def poe(mi, f=None):
        H[0].rotation_euler = (0, mi / 720 * 2 * math.pi, 0); H[1].rotation_euler = (0, mi / 60 * 2 * math.pi, 0)
        if f is not None: [h.keyframe_insert('rotation_euler', frame=f) for h in H]
    poe(hora[0] * 60 + hora[1]); r.rotation_euler.x = math.radians(deita)
    if vivo: r['poe'] = 0; return r, poe
    return r
CORD = [(196, 60, 52), (44, 118, 160), (230, 200, 90), (70, 150, 120), (226, 226, 220), (40, 44, 52), (214, 128, 60), (150, 96, 160)]
def sala(dia=True, relogios=True, cadeira=(.15, -.62), cheia=True, expo=.45):
    """copa dos funcionários do andar de cima; mesa em (0, 0), porta em y = -2.6, janela no fundo (y = 2.4)"""
    s = K.novo(.12, ceu='kloofendal_misty_morning_puresky', forca=1.6 if dia else .02, cor=(.78, .88, 1) if dia else (.4, .6, 1), sol=6 if dia else 0, sol_cor=(1, .84, .62), sol_dir=(.35, -1, -.55)); M = tintas(); X0, X1, Y0, Y1, H = -2.3, 2.3, -2.6, 2.4, 2.7; K.sala(X0, X1, Y0, Y1, H, M['par'], M['chao'], M['teto'], abertas=('y1', 'y0'), barra=M['rod'])
    for a, b, c, d in ((X0 - .1, -.9, 0, H), (.9, X1 + .1, 0, H), (-.9, .9, 0, .95), (-.9, .9, 2.2, H)): q.caixa('parede_j', ((a + b) / 2, Y1 + .07, (c + d) / 2), (b - a, .14, d - c), M['par'], bisel=0)
    for x in (-.88, 0, .88): q.caixa('esquadria', (x, Y1 + .06, 1.575), (.045, .06, 1.25), M['al'])
    q.caixa('peitoril', (0, Y1 - .04, .945), (1.95, .24, .035), M['br'])
    for a, b, c, d in ((X0 - .1, -.5, 0, H), (.5, X1 + .1, 0, H), (-.5, .5, 2.1, H)): q.caixa('parede_p', ((a + b) / 2, Y0 - .07, (c + d) / 2), (b - a, .14, d - c), M['par'], bisel=0)
    for x in (-.53, .53): q.caixa('batente', (x, Y0 - .01, 1.06), (.07, .10, 2.14), M['rod'])
    q.caixa('batente_c', (0, Y0 - .01, 2.13), (1.13, .10, .07), M['rod']); ta = K.cor('tampo_copa', (186, 152, 108), .45); q.caixa('tampo', (0, .1, .735), (1.5, .8, .035), ta); [q.tubo('perna_m', [(x, y, 0), (x, y, .72)], .02, M['al']) for x in (-.68, .68) for y in (-.23, .43)]
    q.caixa('armario', (-2.02, .6, .45), (.5, 1.9, .90), M['mp']); q.caixa('armario_t', (-2.0, .6, .915), (.56, 1.96, .03), M['br']); [q.caixa('puxa', (-1.765, y, .72), (.012, .14, .014), M['al']) for y in (-.05, .6, 1.25)]; q.caixa('prat', (2.12, .5, 1.35), (.30, 2.0, .025), ta); q.caixa('prat', (2.12, .5, 1.75), (.30, 2.0, .025), ta)
    cadeira and K.modelo('painted_wooden_chair_01', (*cadeira, 0), 180); K.modelo('painted_wooden_chair_01', (1.55, 1.4, 0), 40)
    if relogios:
        r = random.Random(12); P = [(-.55, .22, .7525), (-.38, .36, .7525), (-.18, .30, .7525), (.36, .34, .7525), (.52, .20, .7525), (.63, .38, .7525), (-.64, .02, .7525)] + [(-1.95 + .06 * (i % 2), -.22 + i * .235, .93) for i in range(8)] + [(2.10, -.35 + i * .25, 1.3625) for i in range(8)] + [(2.10, -.2 + i * .33, 1.7625) for i in range(5)] + [(-.6 + i * .33, 2.36, .9625) for i in range(5)] + [(1.52, 1.42, .47), (1.1, .9, 0), (1.3, .55, 0), (-1.2, 1.4, 0), (-1.0, 1.75, 0), (.9, 1.6, 0), (-1.35, -.9, 0), (1.45, -.7, 0), (1.7, -1.1, 0), (-1.6, -1.3, 0)]
        for i, (x, y, z) in enumerate(P if cheia else P[:9]): g = math.degrees(math.atan2(x - 0, -(y + 2.4) * -1)) if False else -math.degrees(math.atan2(0 - x, -2.6 - y)) + 180; g = math.degrees(math.atan2(0 - x, y + 2.6)); despertador(r.choice((0, 0, 1, 2)), (x, y, z), g + r.uniform(-16, 16), (r.randrange(12), r.randrange(60)), CORD[i % 8], 'desp%d' % i)
    if dia: K.luz('luz_js', 'area', (0, Y1 - .02, 1.6), 80, (.90, .95, 1), (0, -.6, .7), 1.7, 1.2, reflete=False); K.luz('luz_ps', 'area', (0, -2.4, 2.4), 10, (.88, .94, 1), (0, .2, .8), 1.0, reflete=False)
    s['expo'] = expo; return s
def cracha(loc, giro=8):
    r = q.vazio('cracha', loc, (0, 0, math.radians(giro))); q.PAI[0] = r; o = K.quadro('cracha_f', .070, .105, K.foto('m_cracha', TX + 'h_cracha.png', .22, .5), (0, 0, .0022), (-90, 0, 0)); q.caixa('cracha_v', (0, 0, .0009), (.074, .109, .0018), K.cor('plastico_c', (206, 220, 226), .15, spec=.6), bisel=.0006); a = K.cor('cordao', (34, 104, 140), .7); q.tubo('cordao', [(0, .055, .002), (.015, .085, .003), (.07, .12, .003), (.12, .10, .003), (.135, .04, .003), (.10, .0, .003), (.085, .05, .005), (.05, .105, .004), (.0, .056, .003)], .0028, a); q.PAI[0] = None; return r
def caderno(loc, giro=0, folha=0, vira=None):
    """aberto na dupla 'folha'; vira = próxima dupla: devolve o eixo da folha que vira (gire em Y de 0 a -180 graus)"""
    r = q.vazio('caderno', loc, (0, 0, math.radians(giro))); q.PAI[0] = r; W, H = .155, .212; pa = K.cor('miolo', (236, 230, 212), .85); q.caixa('capa_c', (0, 0, .0015), (W * 2 + .010, H + .008, .003), K.cor('capa_cad', (32, 74, 112), .55)); nx = 16
    def pag(nome, lado, u0, u1, mat, alto=.010, verso=False):
        Vv, F, U = [], [], []
        for i in range(nx + 1):
            t = i / nx; x = W * t; z = .0072 + alto * math.sin(min(1, t * 2.2) * math.pi / 2) * (1 - .35 * t)
            for j, y in enumerate((-H / 2, H / 2)): Vv.append((lado * x, y, z)); U.append(((u0 + (u1 - u0) * t), j))
        for i in range(nx): a = i * 2; F.append((a, a + 2, a + 3, a + 1) if (lado > 0) != verso else (a, a + 1, a + 3, a + 2))
        me = D.meshes.new(nome); me.from_pydata(Vv, [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; return q.obj(nome, me, mat, liso=True)
    m = lambda k: K.foto(f'm_cad{k}', TX + f'h_caderno{k}.png', .85, .2); pag('pag_e', -1, .5, 0, m(folha)); pag('pag_d', 1, .5, 1, m(folha if vira is None else vira)); [q.caixa('miolo', (s * W * .5, 0, .0045), (W * .985, H * .985, .0045), pa, bisel=0) for s in (-1, 1)]; ex = None
    if vira is not None:
        ex = q.vazio('vira_c', (0, 0, .0006)); ex.parent = r; q.PAI[0] = ex; pag('folha_f', 1, .5, 1, m(folha), .0106); pag('folha_v', 1, .5, 0, m(vira), .0102, True)
    q.PAI[0] = None; return r, ex
def vela(loc, h=.10):
    """vela num pires: chama que treme (use K.por_quadro para a luz)"""
    ce = K.cor('cera', (238, 226, 196), .5); q.torno('pires', [(0, .006), (.045, .006), (.060, .014), (.062, .012), (.046, 0), (0, 0)], K.cor('louca', (236, 238, 234), .1), 40, loc); q.torno('vela', [(0, h), (.010, h), (.0125, h + .002), (.013, h - .004), (.013, .006), (0, .006)], ce, 32, loc); q.tubo('pavio', [V(*loc) + V(0, 0, h), V(*loc) + V(.001, 0, h + .010)], .0009, K.cor('pavio', (30, 26, 24), .9))
    ch = q.torno('chama', [(0, .034), (.0022, .026), (.0050, .014), (.0058, .007), (.0040, .001), (0, -.001)], q.emissor('luz_chama', (255, 176, 84), 16), 20, V(*loc) + V(0, 0, h + .007)); return ch
def tremula(ch, luz, N, w=1.0):
    e0 = luz.data.energy
    for f in range(N): t = f / 24; k = 1 + .10 * math.sin(t * 11.3) + .07 * math.sin(t * 17.9 + 1) + .05 * math.sin(t * 5.1); ch.scale = (1 - .1 * (k - 1), 1, k); ch.rotation_euler = (.05 * math.sin(t * 3.1), .06 * math.sin(t * 2.3), 0); ch.keyframe_insert('scale', frame=f); ch.keyframe_insert('rotation_euler', frame=f); luz.data.energy = e0 * k * w; luz.data.keyframe_insert('energy', frame=f)
