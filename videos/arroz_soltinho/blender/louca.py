"""LOUÇA, TALHERES E COMIDA do Arroz soltinho. Continua coisas.py. Origem sempre no ponto útil (ponta da colher, fio da faca, fundo do prato)."""
from arroz import *
import noise_ as NZ
def m_talher(): return D.materials.get('metal_talher') or q.mat('metal_talher', (206, 206, 204), .30, 1, trugo=TX + 'dedos.webp', escala=(.12, .12))
def tubo_oval(P, F, S, k=12):
    """varre uma secção arredondada: S = [(centro, meia largura em y, meia espessura)] no plano xz"""
    b = len(P)
    for i, (c, w, e) in enumerate(S):
        d = un(np.asarray(S[min(i + 1, len(S) - 1)][0], float) - np.asarray(S[max(i - 1, 0)][0], float)); up = np.cross(d, [0, 1, 0]); up = un(up) * (1 if up[2] > 0 else -1)
        for a in np.linspace(0, 2 * math.pi, k, endpoint=False): ca, sa = math.cos(a), math.sin(a); P.append(tuple(np.asarray(c) + np.array([0, 1, 0]) * math.copysign(abs(ca) ** .8, ca) * w + up * math.copysign(abs(sa) ** .8, sa) * e))
    F.extend([(b + i * k + j, b + i * k + (j + 1) % k, b + (i + 1) * k + (j + 1) % k, b + (i + 1) * k + j) for i in range(len(S) - 1) for j in range(k)]); F.append(tuple(range(b, b + k))[::-1]); F.append(tuple(range(b + (len(S) - 1) * k, b + len(S) * k)))
def malha(nome, P, F, m, esc=1.0, liso=True, normais=True):
    me = D.meshes.new(nome); me.from_pydata([tuple(p) for p in P], [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', (P[l.vertex_index][0] * esc, P[l.vertex_index][1] * esc)) for l in me.loops]
    if normais: bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return q.obj(nome, me, m, liso=liso)
def colher(nome='colher', a=.0225, b=.0165, fundo=.0078, cabo=.135):
    """colher de aço; origem no meio da concha, na altura da borda; cabo para +x. a, b = meios eixos da concha. sopa: .0225; chá: colher(a=.0155, b=.0115, fundo=.0048, cabo=.095)"""
    R = raiz(nome); P, F = [], []; na, nr = 40, 12; t = .0007
    for lado in (0, 1):
        for i in range(nr + 1):
            r = i / nr
            for k in range(na): an = 2 * math.pi * k / na; eg = 1 - .10 * math.cos(an); x = a * r * math.cos(an); y = b * r * math.sin(an) * eg; z = -fundo * (1 - r ** 2.2) + (t if lado == 0 else -t); P.append((x, y, z))
    n = (nr + 1) * na
    for lado in (0, 1): F += [(lado * n + i * na + k, lado * n + i * na + (k + 1) % na, lado * n + (i + 1) * na + (k + 1) % na, lado * n + (i + 1) * na + k)[::1 if lado == 0 else -1] for i in range(nr) for k in range(na)]
    F += [(nr * na + k, nr * na + (k + 1) % na, n + nr * na + (k + 1) % na, n + nr * na + k) for k in range(na)]; malha(nome + '_c', P, F, m_talher(), 1)
    P, F = [], []; tubo_oval(P, F, [((a * .93, 0, -.0006), .0052, .0008), ((a + .006, 0, .0014), .0036, .0014), ((a + .022, 0, .0046), .0030, .0016), ((a + cabo * .45, 0, .0085), .0036, .0014), ((a + cabo * .85, 0, .0100), .0066, .0013), ((a + cabo * .98, 0, .0102), .0064, .0012), ((a + cabo, 0, .0102), .0040, .0010)]); malha(nome + '_h', P, F, m_talher()); return fim(R)
def colher_caps(a=.0225, b=.0165, fundo=.0078, cabo=.135):
    C = []
    for i in range(-3, 4):
        x = a * i / 3.4; m = math.sqrt(max(0, 1 - (x / a) ** 2)); Y = [b * m * j / 4 for j in range(-4, 5)]; Z_ = [-fundo * (1 - min(1, math.hypot(x / a, y / b)) ** 2.2) - .0004 for y in Y]; C += [((x, Y[j], Z_[j]), (x, Y[j + 1], Z_[j + 1]), .0009) for j in range(8)]
    return C + [((a, 0, 0), (a + .022, 0, .0046), .0017), ((a + .022, 0, .0046), (a + cabo, 0, .0102), .0020)]
def colher_pau(nome='pau'):
    """colher de pau escaneada: origem no meio da pá; cabo para +x; pá deitada"""
    v = ph('wooden_spoon', nome=nome + '_e'); L = [o for o in v.children_recursive if o.type == 'MESH']; P = np.concatenate([np.array([x.co[:] for x in o.data.vertices]) for o in L]); e = int(np.argmax(np.ptp(P, 0))); w = [np.ptp(P[(P[:, e] > s * np.ptp(P[:, e]) * .25) if s > 0 else (P[:, e] < s * np.ptp(P[:, e]) * .25)], 0) for s in (1, -1)]; lar = [sorted(x)[1] for x in w]; s = 1 if lar[0] > lar[1] else -1
    o_ = [k for k in range(3) if k != e]; lo = o_[0] if np.ptp(P[:, o_[0]]) > np.ptp(P[:, o_[1]]) else o_[1]; ba = [k for k in o_ if k != lo][0]; M = np.zeros((3, 3)); M[0, e] = -s; M[1, lo] = 1; M[2, ba] = 1
    if np.linalg.det(M) < 0: M[2] *= -1
    Q = P @ M.T; x0 = Q[:, 0].min(); pa = Q[Q[:, 0] < x0 + .06]; c = np.array([x0 + .030, (pa[:, 1].min() + pa[:, 1].max()) / 2, pa[:, 2].mean()]); T_ = Matrix.Translation(-V(*c)) @ Matrix(M.tolist()).to_4x4()
    R = raiz(nome); q.ATUAL[0] = 'cena'
    for o in L: o.data.transform(T_); o.parent = R
    D.objects.remove(v, do_unlink=True); q.ATUAL[0] = 'cena'; print('PAU', np.round(Q.min(0) - c, 3), np.round(Q.max(0) - c, 3)); return R
def faca(nome='faca', L=.185, H=.044):
    """faca de cozinha: origem no fio, perto do cabo; lâmina para -x, fio para baixo (z = 0), costas para cima"""
    R = raiz(nome); n = 34; P, F = [], []
    for i in range(n + 1):
        u = i / n; x = -L * u; fio = .020 * max(0, u - .35) ** 2.1 * 2.1; cos_ = H - .016 * u ** 3.2 - .001; cos_ = max(cos_, fio + .0002) if u < 1 else fio + .0002; e = .0011 * (1 - .75 * u); P += [(x, 0, fio), (x, -e * .55, fio + (cos_ - fio) * .30), (x, -e, cos_), (x, e, cos_), (x, e * .55, fio + (cos_ - fio) * .30)]
    F = [(i * 5 + k, i * 5 + (k + 1) % 5, (i + 1) * 5 + (k + 1) % 5, (i + 1) * 5 + k) for i in range(n) for k in range(5)] + [(0, 1, 2, 3, 4), tuple(n * 5 + k for k in (4, 3, 2, 1, 0))]; o = malha(nome + '_l', P, F, D.materials.get('metal_lamina') or q.mat('metal_lamina', (214, 214, 214), .17, 1), liso=False); md = materiais()['mad2']
    P, F = [], []; tubo_oval(P, F, [((-.001, 0, H * .62), .0048, H * .34), ((.010, 0, H * .62), .0075, .0135), ((.040, 0, H * .60), .0092, .0125), ((.080, 0, H * .58), .0092, .0135), ((.108, 0, H * .52), .0088, .0150), ((.116, 0, H * .49), .0060, .0115)], 20); malha(nome + '_h', P, F, md, 8); [q.torno(nome + '_r', [(0, 0), (.0034, 0), (.0034, .0188), (0, .0188)], m_talher(), 20, (x, -.0094, H * .60), (rad(-90), 0, 0)) for x in (.026, .056, .088)]; return fim(R)
# ---------------------------------------------------------------- alho, cebola, óleo
def m_alho(): return C.verniz(M_('alho_m', (240, 228, 196), .42), .3, .2)
def dente(nome='dente', k=1.0, casca=False, semente=1):
    """dente de alho deitado: comprimento .026 em x, a base chata para -x"""
    n, m = 22, 20; P = []; g = random.Random(semente); f = g.uniform(0, 6)
    for i in range(n + 1):
        u = i / n; r = .0086 * math.sin(math.pi * min(1, .10 + .90 * u) ** .92) ** .80 * (1 - .38 * u); x = (-.5 + u) * .026
        for j in range(m): a = 2 * math.pi * j / m; q_ = 1 - .26 * max(0, math.cos(a)) ** 2 + (.05 * math.sin(9 * a + f) if casca else .012 * math.sin(4 * a + f)); P.append(V(x, r * q_ * math.sin(a), r * q_ * math.cos(a) * -.95 + .0032 * math.sin(math.pi * u)) * k * (1.06 if casca else 1))
    F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)] + [tuple(range(m))[::-1], tuple(range(n * m, n * m + m))]
    R = raiz(nome); malha(nome + '_m', P, F, C.verniz(M_('casca_alho', (236, 218, 204), .55), .4, .25) if casca else m_alho(), 20); return fim(R)
def cabeca(nome='cabeca', loc=(0, 0, 0), giro=0):
    """cabeça de alho inteira"""
    n, m = 44, 120; P = []; rr = su([(0, .010), (.03, .019), (.12, .0275), (.28, .0315), (.46, .0290), (.60, .0205), (.70, .0115), (.80, .0062), (.92, .0046), (1, .0050)])
    for i in range(n + 1):
        u = i / n; r = float(rr(u)); z = .050 * u + (.0035 if u == 0 else 0); g_ = max(0, 1 - ((u - .3) / .42) ** 2)
        for j in range(m): a = 2 * math.pi * j / m; g = 1 + .13 * g_ * (abs(math.sin(a * 4.5 + .3)) ** .55 - .7) + .010 * math.sin(37 * a) * (1 - .4 * g_); P.append((r * g * math.cos(a) + .004 * max(0, u - .7), r * g * math.sin(a), z))
    F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)] + [tuple(range(m))[::-1], tuple(range(n * m, n * m + m))]; R = raiz(nome); malha(nome + '_m', P, F, C.verniz(M_('casca_alho', (236, 218, 204), .55), .4, .25), 20); fim(R, loc); R.rotation_euler = (0, 0, rad(giro)); return R
def cubinhos(nome, pts, lado, m, semente=1, achata=.6):
    """pedacinhos picados à faca: cada um é um bloquinho de cantos macios e faces tortas; devolve (objeto, base (n, k, 3)) para mexer depois"""
    g = np.random.default_rng(semente); n = len(pts); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0); c = np.array([v.co for v in bm.verts]); f0 = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); c = c / (np.abs(c) ** 7).sum(1, keepdims=True) ** (1 / 7) * .5; k = len(c)
    s = lado * g.uniform(.62, 1.40, (n, 1, 3)) * np.array([1, 1, achata]); b = np.repeat(c[None], n, 0); T1, T2 = g.uniform(-.38, .38, (2, n, 1)); b[..., 0] += T1 * b[..., 1] + g.uniform(-.25, .25, (n, 1)) * b[..., 2]; b[..., 1] *= 1 + T2 * b[..., 0] * 1.3; b[..., 2] *= 1 + g.uniform(-.5, .5, (n, 1)) * b[..., 0]; fa = g.uniform(0, 6.28, (n, 1, 3)); b += .030 * np.sin(b[:, :, [1, 2, 0]] * 11 + fa); b *= s; a = g.uniform(0, 6.28, n); t = g.uniform(-.45, .45, n); Rz = np.zeros((n, 3, 3)); Rz[:, 0, 0] = Rz[:, 1, 1] = np.cos(a); Rz[:, 1, 0] = np.sin(a); Rz[:, 0, 1] = -np.sin(a); Rz[:, 2, 2] = 1; Rx = np.zeros((n, 3, 3)); Rx[:, 1, 1] = Rx[:, 2, 2] = np.cos(t); Rx[:, 2, 1] = np.sin(t); Rx[:, 1, 2] = -np.sin(t); Rx[:, 0, 0] = 1; b = np.einsum('nij,njk,nvk->nvi', Rz, Rx, b)
    v = (b + np.asarray(pts)[:, None]).reshape(-1, 3); me = D.meshes.new(nome); me.from_pydata([tuple(x) for x in v], [], [tuple(i * k + q_ for q_ in f) for i in range(n) for f in f0]); return q.obj(nome, me, m, liso=True), b
# ---------------------------------------------------------------- louça
def prato(nome='prato', loc=(0, 0, 0), cor=(244, 243, 238), pf=None, friso=True, k=1.0):
    P = pf or FO.P_PRATO; R = raiz(nome); e = .0021; m = esmalte('pr_%d%d%d' % cor, cor, .22, .8); dentro = [(r * k, z * k + e) for r, z in P]; fora = [(r * k, z * k - e) for r, z in P]; x, z = P[-1]; q.torno(nome + '_m', [(0, .0004), (P[1][0] * .80 * k, .0004), (P[1][0] * .82 * k, 0), (P[1][0] * .88 * k, 0), (P[1][0] * .90 * k, .0010)] + fora[2:] + [(x * k + .0018, z * k)] + dentro[::-1], m, 128)
    if friso: r0, z0 = P[-2]; q.torno(nome + '_f', [(r0 * k + (x - r0) * k * t, z0 * k + (z - z0) * k * t + e + .00025) for t in (.10, .75)], M_('fx_az', (78, 158, 196), .3), 128)
    return fim(R, loc)
def copo(nome='copo', loc=(0, 0, 0)): R = raiz(nome); q.torno(nome + '_v', [(0, 0), (.028, 0), (.030, .003), (.036, .100), (.0350, .1012), (.0340, .100), (.0285, .010), (0, .008)], cristal('copo', 100, (250, 253, 253)), 96); return fim(R, loc)
def caneca(nome='caneca', loc=(0, 0, 0), giro=0):
    R = raiz(nome); m = esmalte('can_v', (196, 92, 70), .35, .7); q.torno(nome + '_c', [(0, 0), (.036, 0), (.041, .004), (.042, .092), (.0410, .094), (.0385, .092), (.0375, .008), (0, .007)], m, 96); q.tubo(nome + '_a', [(.040, 0, .076), (.062, 0, .080), (.070, 0, .052), (.060, 0, .024), (.040, 0, .022)], .0055, m, 14); fim(R, loc); R.rotation_euler = (0, 0, rad(giro)); return R
def peneira(nome='peneira', loc=(0, 0, 0), giro=0, r=.085):
    """peneira de aço com tela de fios de verdade; origem no centro da borda; cabo para +x"""
    R = raiz(nome); m = M_('metal_tela', (188, 190, 190), .30, 1); P, F = [], []; h = .62; pas = .0031; n = int(r / pas)
    pt = lambda x, y: V(x, y, -h * r * math.sqrt(max(0, 1 - (x * x + y * y) / r / r)) ** .9)
    for ei in (0, 1):
        for i in range(-n, n + 1):
            c = i * pas; l = math.sqrt(max(0, r * r - c * c)); k = max(4, int(l / .0042)); L = [pt(*((c, s) if ei == 0 else (s, c))) for s in np.linspace(-l, l, k * 2 + 1)]; b = len(P); e = .00028
            for j, p in enumerate(L):
                d = (L[min(j + 1, len(L) - 1)] - L[max(j - 1, 0)]).normalized(); nn = V(p.x, p.y, p.z * 1.6).normalized(); w = d.cross(nn).normalized(); nn = w.cross(d); P += [p + w * e, p + nn * e, p - w * e, p - nn * e]
            F += [(b + j * 4 + a, b + j * 4 + (a + 1) % 4, b + (j + 1) * 4 + (a + 1) % 4, b + (j + 1) * 4 + a) for j in range(len(L) - 1) for a in range(4)]
    malha(nome + '_t', P, F, m, normais=False); mt = m_talher(); q.tubo(nome + '_b', [(r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)], .0024, mt, 12, ciclico=True); q.tubo(nome + '_c', [(r + .001, -.010, 0), (r + .035, -.006, .004), (r + .13, -.004, .010), (r + .142, 0, .011), (r + .13, .004, .010), (r + .035, .006, .004), (r + .001, .010, 0)], .0020, mt, 10); q.tubo(nome + '_g', [(-r, -.012, 0), (-r - .010, -.010, -.002), (-r - .012, 0, -.003), (-r - .010, .010, -.002), (-r, .012, 0)], .0018, mt, 10); fim(R, loc); R.rotation_euler = (0, 0, rad(giro)); return R
def timer(loc=(0, 0, 0), giro=0, k=1.0):
    """timer de cozinha da HRYZ. Devolve (raiz, botão de cima): gira(botão, minutos) põe o número na seta da frente (-y)"""
    R = raiz('timer'); az = esmalte('tm_az', (78, 158, 196), .28, .8); br = esmalte('tm_br', (246, 246, 242), .25, .8); q.torno('tm_b', [(0, 0), (.040, 0), (.0425, .0025), (.0425, .024), (.0410, .0255), (0, .0255)], az, 112); q.caixa('tm_s', (0, -.0430, .0205), (.0026, .0022, .008), M_('tm_verm', (214, 60, 44), .3), bisel=.0006); K.quadro('tm_m', .030, .015, F_('marca_m', 'marca_az', .35), (0, -.04285, .0115), (0, 0, 0)); fim(R, loc); R.rotation_euler = (0, 0, rad(giro)); R.scale = (k,) * 3
    B = raiz('timer_b'); o = q.torno('tm_f', [(.0405, .0262), (.0405, .0440)], F_('tm_fx', 'timer_faixa', .35), 120); uv_volta(o, .0262, .0440); q.torno('tm_t', [(0, .0260), (.0405, .0262)], br, 96); q.torno('tm_c', [(.0405, .0440), (.0385, .0470), (.0200, .0500), (.0180, .0515), (.0170, .0620), (.0150, .0640), (0, .0645)], br, 96); q.caixa('tm_p', (0, 0, .0645), (.030, .0045, .006), az, bisel=.002); ob.fim(B); q.ATUAL[0] = 'cena'; B.parent = R; return R, B
def gira(B, mn, f=None):
    """número mn (0 a 60) na seta. A faixa tem 0..55 em volta"""
    B.rotation_euler = (0, 0, rad(-90) + 2 * math.pi * (mn / 60 + GIRO0)); f is not None and B.keyframe_insert('rotation_euler', frame=f)
GIRO0 = 0.0
def tabua(loc=(0, 0, 0), giro=0): return ph('wooden_cutting_board', loc, giro, .86)
# ---------------------------------------------------------------- comida
def bola(nome, r, m, semente=1, rel=.06, esc=2.0, seg=5, forma=(1, 1, 1)):
    """bola irregular (massa, bolinho)"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=seg, radius=1.0)
    for v in bm.verts: p = v.co.copy(); n = NZ.n3(p * esc + V(semente * 3.1, 0, 0)) + .5 * NZ.n3(p * esc * 2.3) + .10 * NZ.n3(p * esc * 6); v.co = V(p.x * forma[0], p.y * forma[1], p.z * forma[2]) * r * (1 + rel * n)
    me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', (math.atan2(me.vertices[l.vertex_index].co.y, me.vertices[l.vertex_index].co.x) / 6.283 * 2, me.vertices[l.vertex_index].co.z / r)) for l in me.loops]; return q.obj(nome, me, m, liso=True)
def ovo(nome='ovo', loc=(0, 0, 0), semente=1):
    """ovo frito: clara com borda dourada e gema alta"""
    R = raiz(nome); n, m = 26, 96; P, F = [], []; g = random.Random(semente); f = [g.uniform(0, 6) for _ in range(4)]
    bo = lambda a: .050 + .006 * math.sin(2 * a + f[0]) + .004 * math.sin(3 * a + f[1]) + .0022 * math.sin(7 * a + f[2]) + .001 * math.sin(17 * a + f[3])
    for i in range(n + 1):
        u = i / n
        for j in range(m): a = 2 * math.pi * j / m; r = bo(a) * u; z = .0052 * (1 - u ** 5) + .0045 * math.exp(-(r / .020) ** 2) + .0009 * math.sin(9 * a + 14 * u + f[1]) * u ** 3 + .0015 * max(0, u - .88) * 8 * (.5 + .5 * math.sin(23 * a)); P.append((r * math.cos(a), r * math.sin(a), z))
    F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)]; me = D.meshes.new(nome); me.from_pydata(P, [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', (P[l.vertex_index][0] / .13 + .5, P[l.vertex_index][1] / .13 + .5)) for l in me.loops]; q.obj(nome + '_c', me, C.verniz(F_('ovo_m', 'ovo', .30), .6, .1), liso=True)
    q.torno(nome + '_g', [(.0205, .0062), (.0200, .0110), (.0172, .0160), (.0120, .0193), (.0060, .0207), (0, .0211)], C.verniz(M_('gema', (246, 158, 22), .20), .9, .05), 72); return fim(R, loc)
def bife(nome='bife', loc=(0, 0, 0), giro=0, fatias=False):
    """bife mal passado com a crosta de verdade e duas fatias já cortadas (modelo de BirdofCinder, CC BY)"""
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../biblioteca3d/objetos/comida/bife_fatiado.glb')); nv = [o for o in D.objects if o not in a]; R = raiz(nome); bpy.context.view_layer.update(); L = [o for o in nv if o.type == 'MESH' and (fatias or 'grande' in o.name)]
    for o in L: W = o.matrix_world.copy(); o.parent = None; o.data.transform(Matrix.Diagonal((1, 1, .68, 1)) @ Matrix.Translation((0, 0, .002)) @ W); o.matrix_world = Matrix.Identity(4); o.name = nome + '_' + o.name; o.parent = R; q.ATUAL[0] = 'cena'
    [C.verniz(m, .35, .28) for m in {m for o in L for m in o.data.materials}]; [D.objects.remove(o, do_unlink=True) for o in nv if o not in L]; R.location = loc; R.rotation_euler = (0, 0, rad(giro)); return R
def aneis(loc=(0, 0, 0), n=16, semente=3, area=.030):
    """cebola dourada na manteiga: tiras largas, moles e translúcidas, deitadas umas sobre as outras"""
    g = random.Random(semente); m = [C.verniz(q.mat(f'grao_ceb_{k}', c, .3, spec=.5), .8, .10) for k, c in enumerate(((222, 170, 96), (182, 112, 52), (236, 204, 142), (150, 84, 38)))]; R = raiz('aneis')
    for i in range(n):
        r = g.uniform(.010, .021); x, y = g.uniform(-area, area), g.uniform(-area * .55, area * .55); z = .0003 + .0075 * (i / n) * (1 - .6 * math.hypot(x / area, y / area)); f = g.uniform(0, 6); ab = g.uniform(1.6, 3.6); P, F = [], []; k = 44; h = g.uniform(.0040, .0070); e = .00055; w1, w2 = g.uniform(0, 6), g.uniform(0, 6); deit = g.uniform(1.0, 1.9) * g.choice((-1, 1))
        for j in range(k + 1):
            t = j / k; a = f + ab * t; rx = r * (1 + .16 * math.sin(2 * a + f) + .07 * math.sin(5 * a + w1)); pt = min(1, min(t, 1 - t) * 6 + .25); tw = deit + .9 * math.sin(a * 1.7 + w2); c = V(x + rx * math.cos(a), y + rx * .8 * math.sin(a), z + .0011 * (1 + math.sin(2.3 * a + w1))); n_ = V(math.cos(a), math.sin(a), 0); up = (V(0, 0, 1) * math.cos(tw) * .55 + n_ * math.sin(tw)).normalized(); lado = up.cross(V(-math.sin(a), math.cos(a), 0)).normalized(); hh = h * pt * (1 + .12 * math.sin(9 * a)); P += [c - up * hh / 2 - lado * e, c - up * hh / 2 + lado * e, c + lado * e * 1.5, c + up * hh / 2 + lado * e, c + up * hh / 2 - lado * e, c - lado * e * .2]
        zmin = min(p.z for p in P); P = [V(p.x, p.y, max(p.z, .0002)) for p in P]
        F = [(j * 6 + q_, j * 6 + (q_ + 1) % 6, (j + 1) * 6 + (q_ + 1) % 6, (j + 1) * 6 + q_) for j in range(k) for q_ in range(6)] + [tuple(range(5, -1, -1)), tuple(k * 6 + q_ for q_ in range(6))]; malha('anel', P, F, m[g.randrange(4)], 40)
    return fim(R, loc)
def colher_servir(nome='servir'): return colher(nome, .034, .025, .0100, .185)
