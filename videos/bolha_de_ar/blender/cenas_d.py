"""c11 a c16: os mergulhadores, a mão na água, o puxão, o Harrison de hoje, o vídeo no mundo"""
from barco import *
import cenas_a as CA
N11 = n_('c11')
def nada(A, t, p, fr, k=0.0, cab=(0, 0, 0), olha=0):
    """descendo na água de pé inclinado: pernas batendo devagar, braços abertos"""
    v = A.vivo; A.anda('pelvis', np.asarray(p, float)); A.gira('pelvis', atuar.rot(A._eixos()[0], fr)); A.tronco(3 + v(0, t), v(1, t), 0); A.cabeca(cab[0], cab[1] + v(4, t), cab[2] + v(5, t)); X, Y = A._eixos(); U = np.cross(X, Y); U = U if U[2] > 0 else -U; h = A.P('pelvis')
    for l, s, a in (('l', 1, 0.), ('r', -1, math.pi)): b = math.sin(t * 5 + a + k); f = h + X * s * .12 - U * .84 - Y * (.10 + .20 * b); A.perna(l, f, un(Y + X * s * .1), un(Y * .45 - U), un(Y))
    A.solto('l', abre=40 + 6 * math.sin(t * 2 + k), frente=26, dobra=40, afasta=16); A.solto('r', abre=34 + 6 * math.sin(t * 2.3 + k + 1), frente=30, dobra=46, afasta=14)
def segundo(A, nome):
    """mergulhador extra: vira malha comum, com o capacete e a garrafa dele"""
    so_malha(A, nome, 'mergulhador'); return A
@E.cena('c11', N11)
def c11(cache):
    s = mar.dentro(sup=None, fundo=-.2, nev=.030, lado=70, sol=16, expo=.05); mar.superficie(15, lado=74, cel=1.0, fecha=.94, semente=6, cen=(3.4, 2.1)); b = traz('rebocador', (4, 26, 9.2), 0); b.rotation_euler = (math.radians(4), math.radians(176), math.radians(62)); T = N11 / 30; so = pal('c11', 'buscar') / N11
    M = pessoa('mergulhador', (-.62, 0, 0), 150, roupa='mergulho'); B = pessoa('mergulhador', (.75, 1.1, 0), 168, roupa='mergulho'); bpy.context.scene['ator_tex'] = PELE('mergulhador'); des = lambda t, d=0.0: lerp(6.3, 3.0, sai(t / T, 1.35)) + d
    M.gravar(0, N11 - 1, lambda t: nada(M, t, [0, .5 * t / T, des(t)], 16, 0, (10, 8, 0)), pre=0, segura=0); B.gravar(0, N11 - 1, lambda t: nada(B, t, [0, .8 * t / T, des(t, .65)], 20, 2.0, (12, -8, 0)), pre=0, segura=0); caras(M, [(0, x_(desce=.2)), (N11 - 1, x_(desce=.4))]); M.estado(0, 0, 0); [M.olhar(f, V(2, 8, 2)) for f in (0, N11 - 1)]; M.ligar()
    umbilical(M, lambda f: V(-2.4, -3.0, 13.5)); umbilical(B, lambda f: V(-1.2, -2.4, 13.8), nome='vmb'); cb = CA.cano_boca(B); segundo(B, 'dois'); on, ra = sopro(CA.cano_boca(M), 60, cada=.8, semente=4, vel=.8, rmax=.022); bolhas('bol', 60, on, ra); on2, ra2 = sopro(cb, 60, cada=.9, semente=9, vel=.8, rmax=.022); bolhas('bol2', 60, on2, ra2)
    for A, n in ((M, 'f1'), (B, 'f2')): l = K.luz('foco_' + n, 'foco', (0, 0, 0), 420, (1, .97, .88), cone=34, borda=.5, raio=.03); no_osso(A, l, 'head', Matrix.Translation(OM + V(.09, -.24, .16)) @ V(0, -1, -.12).to_track_quat('-Z', 'Y').to_matrix().to_4x4())
    K.luz('contra', 'area', (-2.5, -3.5, 7), 260, (.70, .92, 1), (0, 0, 4.5), 2.2, reflete=False); mar.peixes(46, lambda t: (3.4 - 1.3 * t, 7, 6.0 + .2 * t), .30, 1.3); marinha(900, (0, 1, 4.6), 5)
    k = lambda u: sm((u - so + .22) / .40); camera(N11, lambda u: V(lerp(1.5, -.45, k(u)), lerp(3.6, -4.6, k(u)), lerp(4.4, 6.4, k(u)) - 1.2 * u), lambda u: V(lerp(0, .5, k(u)), lerp(0, 6, k(u)), lerp(des(u * T) + 1.55, 4.0, k(u))), lambda u: lerp(52, 38, k(u)), lambda u: lerp(4.0, 7.0, k(u)), ab=11, inclina=lambda u: lerp(14, -5, sm(u)))
# ---------------------------------------------------------------- corredor alagado
HY, HZ, RB = CA.HY, CA.HZ, CA.RB
def corredor(claro=.55, nev=.16):
    """corredor do navio de cabeça para baixo, que acaba na escotilha do banheiro"""
    s = mar.dentro(sup=None, areia=False, claro=claro, sol=0, nev=nev, forca=.55, expo=.25); br = q.mat('aco_b', rug=.45, tex=TX + 'aco_branco.png', escala=1.6, spec=.4); es = q.mat('aco_e2', rug=.6, tex=TX + 'aco_escuro.png', escala=.8, spec=.4); am = K.cor('cano_a', (236, 188, 44), .45); L_, H0, H1, C_ = 1.15, .05, 2.55, -3.4
    for n, c, z in (('par_e', (-L_, C_, 1.3), (.05, 8, 2.6)), ('par_d', (L_, C_, 1.3), (.05, 8, 2.6)), ('chao_c', (0, C_, H0), (2.4, 8, .05)), ('teto_c', (0, C_, H1), (2.4, 8, .05))): q.caixa(n, c, z, br, grao='y' if n[0] == 'p' else 'x', bisel=0)
    parede_casco(y=HY, z=HZ, r=RB, tinta='aco_branco', larg=2.4, alt=2.7, porta=True)
    for y in (-6, -4.4, -2.8, -1.2): [q.caixa('caverna', c, z, es, bisel=.006) for c, z in (((-L_ + .05, y, 1.3), (.07, .08, 2.5)), ((L_ - .05, y, 1.3), (.07, .08, 2.5)), ((0, y, .10), (2.3, .08, .07)), ((0, y, 2.50), (2.3, .08, .07)))]
    for x, r in ((-.92, .035), (-.80, .022), (.88, .028)): q.tubo('cano_c', [(x, -7.2, .17), (x, HY - .05, .17)], r, am)
    for y in (-5, -2.2): q.torno('lamp_c', [(.05, 0), (.075, .02), (.075, .10), (.05, .12), (0, .12)], K.cor('louca', (244, 246, 248), .2), 24, (.35, y, .08))
    K.quadro('placa_c', .62, .23, K.foto('placa_n', TX + 'placa.png', .5, .4), (-L_ + .03, -1.9, 1.72), (0, 0, 90)); return s
def boiando(N, itens, semente=5):
    r = np.random.default_rng(semente)
    for o, p in itens:
        a, b = r.uniform(0, 6, 3), r.uniform(-60, 60, 3); [K.anima(o, f, (p[0] + .03 * math.sin(f / 30 + a[0]), p[1] + .02 * math.sin(f / 26 + a[1]), p[2] + .03 * math.sin(f / 22 + a[2])), tuple(b + np.array([14, 10, 18]) * math.sin(f / 40 + a[0]))) for f in range(0, N + 6, 6)]
N12 = n_('c12')
def braco_solto(H, tex='harrison_frio'): so_braco(H); bpy.context.scene['ator_tex'] = PELE(tex); recolhe(H, 'calca')
@E.cena('c12', N12)
def c12(cache):
    """o facho da lanterna varre o corredor e acha a mão mole"""
    s = corredor(); H = pessoa('harrison', (CA.XH, HY + .44, 0), 0, tex='harrison_frio', roupa='cueca'); braco_solto(H); a = pal('c12', 'mão'); H.gravar(0, N12 - 1, lambda t: CA.mao_h(H, CA.C_ + [-.01 + .010 * math.sin(t * 1.7), .06 + .012 * math.sin(t * 1.3), .012 + .016 * math.sin(t * 2.0)], 0, d=(.10 * math.sin(t * 1.5), -1, -.42 + .08 * math.sin(t * 1.9)), pa=(.9, .1, -.45), pose=CA.MOLE), pre=0, segura=0); H.estado(0, 0, 0); H.olhar(0, V(0, -3, 1.5)); H.ligar()
    g = traz('toque', mat=K.cor('pano_b', (248, 248, 246), .9, spec=.15), escala=.30); ga = garrafa(); boiando(N12, [(g, (-.52, -1.6, 1.72)), (ga, (.55, -2.3, 1.05))]); marinha(1500, (0, -1.6, 1.3), 3.4)
    P = lambda u: V(.10 * math.sin(u * 5) - .10, lerp(-5.2, -.62, sai(u, 1.5)), 1.42 + .05 * math.sin(u * 7)); AL = lambda u: V(lerp(.75, 0, sm(u * N12 / (a - 2))), lerp(-3.0, .30, sm(u * N12 / (a - 4))), lerp(1.0, 1.34, sm(u * N12 / (a - 2)))); l = K.luz('lanterna', 'foco', P(0), 620, (1, .97, .90), cone=46, borda=.55, raio=.03)
    for f in range(N12): u = f / (N12 - 1); p = P(u) + V(.16, 0, .20); l.location = p; l.rotation_euler = (AL(min(1, u + .05)) + V(.02, 0, .02) - p).to_track_quat('-Z', 'Y').to_euler(); l.keyframe_insert('location', frame=f); l.keyframe_insert('rotation_euler', frame=f)
    K.luz('enche_k', 'area', (0, -1.2, 2.40), 9, (.50, .86, 1), (0, .2, 1.3), .8, reflete=False); camera(N12, P, AL, lambda u: lerp(26, 38, sm(u)), lambda u: max(.8, (V(0, .28, 1.36) - P(u)).length), ab=9, inclina=lambda u: lerp(-13, 5, sai(u)))
N13 = n_('c13')
@E.cena('c13', N13)
def c13(cache):
    """de pertinho, do outro lado: a mão agarra e puxa"""
    s = corredor(claro=.62, nev=.10); H = pessoa('harrison', (CA.XH, HY + .44, 0), 0, tex='harrison_frio', roupa='cueca'); M = pessoa('mergulhador', (CA.XM, -.46, 0), 180, roupa='mergulho'); PM, PH, e = CA.aperto(M, H, CA.C_); bpy.context.scene['ator_tex'] = PELE('harrison_frio'); so_braco(H); recolhe(H, 'calca'); a = pal('c13', 'puxou'); m = pal('c13', 'mão'); C0 = CA.C_
    fe = lambda t: sm((t * 30 - m + 2) / 6); px = lambda t: .15 * sm((t * 30 - a) / 4) - .05 * sm((t * 30 - a - 6) / 6) + .05 * sm((t * 30 - a - 13) / 5); tr = lambda t: math.sin(t * 66) * .004 * (.3 + sm((t * 30 - a) / 3)) * fe(t)
    H.gravar(0, N13 - 1, lambda t: CA.mao_h(H, C0 + [lerp(-.030, -e['g'], fe(t)) + tr(t), lerp(.10, e['av'], fe(t)) + px(t), lerp(.0, e['z'], fe(t)) + tr(t)], 0, d=(0, -1, lerp(-.34, -e['inc'], fe(t))), pa=(1, 0, lerp(.25, e['rol'], fe(t))), pose=mistura_d(CA.MOLE, PH, fe(t))), pre=0, segura=0)
    M.gravar(0, N13 - 1, lambda t: (CA.corpo_m(M, t, dy=px(t) * .7, cab=(4, -10, 0)), CA.mao_m(M, C0 + [lerp(.047, e['g'], fe(t)) + tr(t), lerp(-.095, -e['av'], fe(t)) + px(t), lerp(.012, e['z'], fe(t)) + tr(t)], d=(0, 1, lerp(.10, -e['inc'], fe(t))), pa=(-1, 0, lerp(-.25, e['rol'], fe(t))), pose=mistura_d(CA.ABERTA, PM, fe(t)))), pre=0, segura=0); so_malha(M, 'mer', 'mergulhador'); H.estado(0, 0, 0); H.olhar(0, V(0, -3, 1.5)); H.ligar()
    K.luz('pr', 'area', (.75, -.45, 1.95), 24, (.92, .98, 1), (0, .28, 1.34), .4, reflete=False); K.luz('ct', 'area', (-.7, .1, 1.0), 14, (.35, .82, 1), (0, .28, 1.34), .4, reflete=False); marinha(500, (0, 0, 1.35), 1.4, tam=.0008); r = np.random.default_rng(2); n = 90; v = r.normal(0, 1, (n, 3)) * (.16, .22, .12) + (0, 0, .30); t0 = a / 30 + r.uniform(-.05, .25, n); O_ = np.array(C0) + r.normal(0, .035, (n, 3))
    def bo(f): t = f / 30 - t0; x = O_ + v * t[:, None] * (1 + t[:, None]); x[t < 0] = np.nan; return x
    bolhas('bol', n, bo, .0008 + .0032 * r.random(n) ** 2); g = lambda u: px(u * (N13 - 1) / 30); camera(N13, lambda u: V(lerp(.50, .30, sai(u)), lerp(.34, .02, sm(u)) + g(u) * .6, lerp(1.60, 1.42, sm(u))), lambda u: V(0, .285 + g(u) * .8, 1.345), lambda u: lerp(50, 44, u), ab=11, inclina=lambda u: lerp(16, -8, sm(u)))
# ---------------------------------------------------------------- hoje
N14 = n_('c14')
@E.cena('c14', N14)
def c14(cache):
    s = ar_livre(expo=.05, sol_dir=(-.55, .50, -.62)); convés(); oceano(-2.1, (0, -6)); A = pessoa('cozinheiro', tex='cozinheiro_azul', roupa='camisa'); h = pal('c14', 'hoje?'); fz = pal('c14', 'faz')
    def pose(t): v = sm((t * 30 - fz + 4) / 8); pose_pe(A, t, frente=2 + 5 * v, cabeca=(-1 + 3 * v, 4 - 9 * v, -5 * v + 3 * math.sin(t * 2))); A.solto('l', abre=19, frente=8, dobra=24, afasta=12); A.solto('r', abre=20, frente=8, dobra=26, afasta=12)
    A.gravar(0, N14 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.1, mouth_corner_puller=.35)), (fz, x_(sobe=.3, mouth_corner_puller=.6)), (h, x_(sobe=1.0, abre=.55, mouth_corner_puller=1.0, mouth_open=.24)), (N14 - 1, x_(sobe=.95, abre=.5, mouth_corner_puller=1.0, mouth_open=.26))]); A.estado(0, 0, 0); A.ligar(); cam = lambda u: orb((0, 0, lerp(1.60, 1.74, u)), lerp(38, -14, sai(u, 1.8)), lerp(2.0, .98, sai(u, 1.5))); [A.olhar(f, cam(f / (N14 - 1))) for f in range(0, N14, 3)]
    K.luz('enche_c', 'area', (1.0, -2.0, 1.9), 34, (1, .97, .92), (0, 0, 1.6), 1.4, reflete=False); camera(N14, cam, lambda u: V(0, -.05, lerp(1.58, 1.68, sm(u))), lambda u: lerp(46, 74, sm(u)), ab=8, inclina=lambda u: lerp(10, -4, sm(u)))
N15 = n_('c15')
@E.cena('c15', N15)
def c15(cache):
    """a mesma pessoa, já de roupa de mergulho: o capacete desce e trava"""
    s = ar_livre(expo=.05, sol_dir=(-.55, .50, -.62)); convés(); oceano(-2.1, (0, -6)); A = pessoa('harrison', tex='harrison_mergulho', roupa='mergulho'); m = pal('c15', 'mergulhador')
    def pose(t): b = max(0, t - (m + 1) / 30); pose_pe(A, t, frente=1, cabeca=(0, 0, 0), vivo=0.0, quadril=.018 * math.exp(-b * 9) * math.sin(b * 26) * (b > 0) + .012); A.solto('l', abre=22, frente=8, dobra=30, afasta=14); A.solto('r', abre=22, frente=8, dobra=30, afasta=14)
    A.gravar(0, N15 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.3, mouth_corner_puller=.8)), (N15 - 1, x_(sobe=.35, mouth_corner_puller=.95, mouth_open=.10))]); A.estado(0, 0, 0); [A.olhar(f, V(0, -3, 1.75)) for f in (0, N15 - 1)]; A.ligar(); c = A.cap; bpy.context.scene.frame_set(0); bpy.context.view_layer.update(); W = c.matrix_world.copy()
    for f in range(N15): k = sm(f / (m + 1)) ** .8 if f < m + 1 else 1; b = max(0, f - m - 1) / 30; c.matrix_world = Matrix.Translation((0, 0, .62 * (1 - k) + .012 * math.exp(-b * 12) * math.sin(b * 40))) @ W; c.keyframe_insert('location', frame=f)
    K.linear(c); K.luz('enche_c', 'area', (1.0, -2.2, 2.0), 38, (1, .97, .92), (0, 0, 1.6), 1.4, reflete=False); camera(N15, lambda u: orb((0, 0, lerp(1.95, 1.50, sm(u))), lerp(-26, 16, sai(u, 1.6)), lerp(1.45, 1.30, sm(u))), lambda u: V(0, -.03, lerp(1.80, 1.72, sm(u))), lambda u: lerp(48, 44, u), ab=9, inclina=lambda u: lerp(-9, 7, sm(u)))
N16 = n_('c16')
@E.cena('c16', N16)
def c16(cache):
    """as telas com o vídeo saem voando em volta da Terra; uma vem até a câmera e emenda no começo"""
    s = K.novo(.3, forca=0); q.ceu(TX + 'espaco.hdr', 1.0, 0, sol=0); s['expo'] = .1; E.AJUSTE[:] = [.3, 0, 0, 0, 0, 0, .55, 1]; rs = np.random.default_rng(1); es = rs.normal(0, 1, (1500, 3)); es = es / np.linalg.norm(es, axis=1)[:, None] * 40; particulas('estrelas', 1500, K.tela('luz_estrela', None, 3.0, (226, 238, 255)), lambda f: es, rs.uniform(.02, .09, 1500), 2); m = K.foto('terra', TX + 'terra.jpg', .55, .3); nl, na = 64, 128; V_, F_, U_ = [], [], []
    for j in range(nl + 1):
        for i in range(na + 1): a, b = 2 * math.pi * i / na, math.pi * j / nl; V_.append((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b))); U_.append((i / na, 1 - j / nl))
    F_ = [(j * (na + 1) + i, (j + 1) * (na + 1) + i, (j + 1) * (na + 1) + i + 1, j * (na + 1) + i + 1) for j in range(nl) for i in range(na)]; me = D.meshes.new('terra'); me.from_pydata(V_, [], F_); u = me.uv_layers.new(name='UV'); [setattr(u.data[l.index], 'uv', U_[l.vertex_index]) for l in me.loops]; t = q.obj('terra', me, m, liso=True); T = N16 / 30
    [K.anima(t, f, (0, 0, 0), (0, 0, lerp(52, 112, f / (N16 - 1)))) for f in range(N16)]; K.linear(t); ro, w = pal('c16', 'rodou'), pal('c16', 'porque'); tl = [K.tela(f'tela_q{k}', TX + f'quadro{k}.png', 1.0) for k in range(3)]; br = K.cor('borda_t', (244, 248, 250), .35); r = np.random.default_rng(3); n = 34
    DF = float(os.environ.get('DF', .565)); CM = lambda u: orb((0, 0, 0), lerp(-30, 12, sai(u, 1.5)), lerp(4.6, 3.9, sm(u)), lerp(1.2, .15, sm(u)))
    for k in range(n):
        pr = k == 0; e = q.vazio(f'tel{k}'); q.PAI[0] = e; L_ = .40 if pr else r.uniform(.20, .34); o = K.quadro(f'tq{k}', L_, L_ * 16 / 9, tl[k % 3 if not pr else 0], (0, -.006, 0)); o2 = K.quadro(f'tv{k}', L_, L_ * 16 / 9, tl[k % 3 if not pr else 0], (0, .006, 0)); o2.rotation_euler.rotate_axis('Y' if abs(o2.rotation_euler.x) > 1 else 'Z', math.pi); q.caixa(f'tb{k}', (0, 0, 0), (L_ + .02, .010, L_ * 16 / 9 + .02), br, bisel=.003); q.PAI[0] = None; a0, inc, R1, v = r.uniform(0, 360), r.uniform(-38, 38), r.uniform(1.30, 1.75), r.uniform(26, 52); f0 = 0 if pr else (r.integers(0, 6) if k < 9 else r.integers(max(1, ro - 6), ro + 22))
        for f in range(N16):
            x = f / 30; g = sm((f - f0) / 14); an = math.radians(a0 + v * x); ic = math.radians(inc); p = V(math.cos(an) * math.cos(ic), math.sin(an) * math.cos(ic), math.sin(ic)) * lerp(.96 if pr else .45, R1, g)
            if pr: z = sm((f - w + 8) / (N16 - 1 - w + 8)); c = CM(f / (N16 - 1)); al = V(0, 0, lerp(.1, .02, 1)); d = (al - c).normalized(); p0 = V(-.62, -1.25, .30 + .03 * math.sin(x * 3)); p = p0.lerp(c + d * DF, z); q0 = (c - p).to_track_quat('-Y', 'Z')
            else: q0 = (p * 1.0).to_track_quat('-Y', 'Z')
            e.rotation_mode = 'QUATERNION'; e.location = p; e.rotation_quaternion = q0; e.scale = (lerp(.6, 1, g) if not pr else 1,) * 3; [e.keyframe_insert(c_, frame=f) for c_ in ('location', 'rotation_quaternion', 'scale')]
        K.linear(e)
    K.luz('sol_t', 'sol', (0, 0, 5), 5.0, (1, .97, .92), None).rotation_euler = V(.62, .70, -.35).to_track_quat('-Z', 'Y').to_euler(); K.luz('azul', 'area', (-4, -3, 2), 420, (.4, .75, 1), (0, 0, 0), 3, reflete=False)
    camera(N16, CM, lambda u: V(0, 0, .02), lambda u: 50, ab=16)
