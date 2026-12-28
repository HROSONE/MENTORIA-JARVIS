"""c5 a c9: a noite de inverno"""
from inverno import *
R_ = random.Random(3); MATA = [(s_ * R_.uniform(9, 24), y + R_.uniform(-1.5, 1.5)) for y in np.arange(-26, 34, 2.6) for s_ in (-1, 1) for _ in range(2)]
def estrada(**k):
    s = noite(**k); malha_neve('chao_neve', h_estrada, -9, 9, -20, 26, .07, m_neve()); malha_neve('campo_neve', lambda x, y: h_estrada(x, y) - .06 - 1.6 * (np.abs(x) < 8.6) * (y > -19.5) * (y < 25.5), -40, 40, -40, 60, .5, m_neve()); mata(MATA, h_estrada); return s

N5 = n_('c5')
@E.cena('c5', N5)
def c5(cache):
    """o carro vem na estrada gelada, perde a traseira e mergulha na vala"""
    s = estrada(); c = sedan(); ca, va = pal('c5', 'caiu'), pal('c5', 'vala'); M_f = K.tela('luz_farol', None, 30, (255, 236, 200)); M_t = K.tela('luz_lanterna', None, 7, (255, 40, 24))
    for sx in (-1, 1):
        a = q.torno('farol', [(0, .03), (.075, .02), (.085, 0), (0, 0)], M_f, 20, (sx * .64, -2.13, .60), (math.pi / 2, 0, 0)); a.parent = c; b = q.caixa('lant', (sx * .74, 2.14, .72), (.16, .03, .12), M_t); b.parent = c
        L = K.luz(f'fl{sx}', 'foco', (sx * .62, -2.25, .62), 900, (1, .88, .68), (sx * .7, -14, .15), cone=46, borda=.6, raio=.06); m = L.matrix_world.copy() if False else None; bpy.context.view_layer.update(); w = L.matrix_world.copy(); L.parent = c; L.matrix_parent_inverse = Matrix(); L.matrix_basis = w
    X = lambda f: float(np.interp(f, *XT)); T = np.arange(N5 + 1.); cru = lambda x, y, n=9: np.convolve(np.pad(np.interp(T, x, y), n // 2, 'edge'), np.hanning(n + 2)[1:-1] / np.hanning(n + 2)[1:-1].sum(), 'valid')
    fx = cru([0, ca - 8, ca + 4, va, va + 6, N5], [-.95, -.9, .6, 3.35, 4.25, 4.3]); fy = cru([0, ca - 6, ca + 6, va, va + 7, N5], [13.5, 5.6, 1.6, -1.1, -1.9, -1.95]); yw = cru([0, ca - 9, ca + 3, va, va + 6, N5], [0, -4, 30, 52, 60, 60])
    for f in range(N5):
        a = math.radians(yw[f]); R = Matrix.Rotation(a, 3, 'Z'); P = {k: R @ V(*k, 0) + V(fx[f], fy[f], 0) for k in ((-.8, -1.5), (.8, -1.5), (-.8, 1.5), (.8, 1.5))}; Hh = {k: float(h_estrada(np.array(p.x), np.array(p.y))) for k, p in P.items()}; fr, tr = (Hh[-.8, -1.5] + Hh[.8, -1.5]) / 2, (Hh[-.8, 1.5] + Hh[.8, 1.5]) / 2; es, di = (Hh[-.8, -1.5] + Hh[-.8, 1.5]) / 2, (Hh[.8, -1.5] + Hh[.8, 1.5]) / 2; pi, ro = math.atan2(tr - fr, 3.0) * -1, math.atan2(es - di, 1.6); bal = .03 * math.exp(-max(0, f - va - 5) * .16) * math.sin((f - va) * .8) * (f > va); c.rotation_mode = 'QUATERNION'
        qn = (Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(-pi + bal, 3, 'X') @ Matrix.Rotation(ro, 3, 'Y')).to_quaternion(); f and qn.dot(qa) < 0 and qn.negate(); qa = qn.copy(); c.location = (fx[f], fy[f], (fr + tr) / 2 + .02 + bal * .5); c.rotation_quaternion = qn; c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_quaternion', frame=f)
    r = np.random.default_rng(8); n = 7500; g0 = np.where(r.random(n) < .45, r.uniform(ca - 8, va, n), va + r.uniform(-1, 5, n)); i0 = g0.astype(int).clip(0, N5 - 1); lado = r.uniform(-1, 1, n); a = np.radians(yw[i0]); ff = np.where(g0 > va - 2, -1.9, r.uniform(-1.6, 1.8, n)); P0 = np.stack([fx[i0] - np.sin(a) * -(-ff) * -1 * 0 + np.sin(a) * -ff + np.cos(a) * lado, fy[i0] + np.cos(a) * ff + np.sin(a) * lado, 0 * a], 1); P0[:, 2] = h_estrada(P0[:, 0], P0[:, 1]) + .05; imp = g0 > va - 2; vv = np.where(imp, 2.3, 1.15); W = np.stack([r.normal(0, 1.1, n) * vv + 1.6 * imp, r.normal(0, 1.0, n) * vv - 1.2 * imp, r.uniform(.4, 2.6, n) * vv], 1)
    def onde(f): t = (f - g0) / 30; p = P0 + W * t[:, None] * np.exp(-t.clip(0) * .8)[:, None] - np.array([0, 0, 3.2]) * (t ** 2)[:, None]; return np.where(((t > 0) & (p[:, 2] > P0[:, 2] - .3))[:, None], p, np.nan)
    particulas('jato', n, m_neve(), onde, .026, 3); neve_caindo((1.5, -4), 2600, 12, 6, 1.1, (1.0, .2), .010)
    pc = lambda u: V(lerp(.2, 2.0, sm(u * 1.1)), lerp(-9.6, -7.4, sai(u)), lerp(.75, 2.0, sm(u))); fu = lambda u: min(N5 - 1, max(0, u * (N5 - 1))); alvo = lambda u: V(float(np.interp(fu(u), T, fx)) * .9, max(-2.2, float(np.interp(fu(u), T, fy))), .75 - .5 * sm((u - .6) / .3)); camera(N5, pc, alvo, lambda u: lerp(34, 40, sm(u)), ab=9, inclina=lambda u: lerp(-7, 5, sm(u)))
N6 = n_('c6')
@E.cena('c6', N6)
def c6(cache):
    """termômetro na beira da estrada: o vermelho despenca até 30 negativos e o gelo toma a placa"""
    s = estrada(fc=.75); X, Y, Z0 = -3.6, -3.0, .95; q.caixa('mourao', (X, Y + .11, .7), (.17, .15, 2.4), K.cor('mourao', (104, 80, 64), .85), bisel=.012); q.caixa('chapeu', (X, Y + .09, 1.93), (.27, .27, .09), m_neve(), bisel=.04, seg=4); w, h = .186, .72; q.caixa('placa_t', (X, Y + .022, Z0 + h / 2), (w + .012, .016, h + .012), K.cor('placa_t', (60, 96, 146), .4), bisel=.004); K.quadro('termo', w, h, K.foto('termo', TX + 'termo.png', .28, .5), (X, Y + .0125, Z0 + h / 2)); px = h / 2480
    zt = lambda t: Z0 + (2480 - (2060 + (t + 40) / 60 * -1800)) * px; vd = K.cor('cristal_100_tubo', (255, 255, 255), .0); q.tubo('canudo', [(X, Y + .004, zt(-43)), (X, Y + .004, zt(21))], .0062, vd); ver = K.cor('vermelho_t', (214, 18, 20), .25, spec=.5); b = q.torno('bulbo', [(0, -.013), (.009, -.0095), (.0125, 0), (.009, .0095), (0, .013)], ver, 28, (X, Y + .004, zt(-43.5)))
    col = q.torno('coluna', [(0, 0), (.0036, 0), (.0036, 1), (0, 1)], ver, 20, (X, Y + .004, zt(-43.5))); tr, ne = pal('c6', '30'), pal('c6', 'negativos'); T = np.arange(N6 + 1.); tp = np.interp(T, [0, 4, tr - 2, tr + 10, ne, N6], [-3, -5, -17, -28.5, -30, -30]); tp = np.convolve(np.pad(tp, 3, 'edge'), np.ones(7) / 7, 'valid')
    for f in range(N6): col.scale = (1, 1, zt(tp[f]) - zt(-43.5)); col.keyframe_insert('scale', frame=f)
    r = np.random.default_rng(4); g = K.cor('geada', (236, 244, 252), .35, spec=.5)
    for i in range(12):                                                                       # o gelo cresce das beiras para o meio
        n = 520; u = i / 11; lad = r.integers(0, 4, n); d = np.abs(r.normal(0, .008 + .013 * u, n)); t = r.random(n); x = np.where(lad == 0, -w / 2 + d, np.where(lad == 1, w / 2 - d, (t - .5) * w)); z = np.where(lad == 2, d * 1.6, np.where(lad == 3, h - d * 1.6, t * h)); ok = np.abs(x) > .016 + .012 * r.random(n); P = np.stack([X + x, np.full(n, Y + .011), Z0 + z], 1)[ok]; o = cristais(f'gelo_t{i}', P, np.tile([0, -1., 0], (len(P), 1)), .0032, g, r, .5); K.some(o, [(0, 0), (4 + int(i * (N6 - 16) / 12), 1)]) if i else None
    K.luz('lz_t', 'area', (X + .7, Y - 1.1, 2.2), 13, (1, .90, .78), (X, Y, 1.35), .5); K.luz('ct_t', 'area', (X - 1.0, Y + .8, 2.0), 16, (.55, .75, 1), (X, Y, 1.35), .5); neve_caindo((X, Y - .4), 900, 2.2, 1.6, .8, (.7, -.1), .0028, chao=.7)
    zf = lambda u: float(np.interp(u * (N6 - 1), T, tp)); camera(N6, lambda u: V(X + lerp(.30, -.05, sm(u)), Y - lerp(.62, .34, sm(u)), zt(zf(u)) + lerp(.16, -.03, sm(u))), lambda u: V(X + lerp(.0, .022, sm(u)), Y, zt(zf(u)) - .012), 48, ab=9, inclina=lambda u: lerp(11, -4, sm(u)))
N7 = n_('c7')
def corpo_frio(A, t, w=1.0, sem=0):
    """mãos fechadas juntas perto do queixo, ombros encolhidos, tremendo"""
    c = A.P('spine_03'); R = A.M[A.ix['spine_03']][:3, :3] @ np.linalg.inv(A.R0[A.ix['spine_03']][:3, :3]) @ atuar.rot([0, 0, 1], A.giro); F, L = R @ np.array([0, -1., 0]), R @ np.array([1., 0, 0]); Z = np.array([0, 0, 1.]); tr = .003 * math.sin(t * 52)
    for l, s_ in (('l', 1), ('r', -1)): A.braco(l, c + F * (.245 + tr) + L * s_ * .062 + Z * (.150 + .012 * math.sin(t * 6.3 + s_)), atuar.un(L * s_ * .55 - Z * .8), atuar.un(Z * .78 + F * .30 - L * s_ * .55), atuar.un(-L * s_ * .8 - F * .55), pose='segura', ombro=6)
@E.cena('c7', N7)
def c7(cache):
    """caminhada: sobe da bota até o rosto e gira para trás, revelando a casa acesa lá longe"""
    s = noite(neblina=.014, lua=(.60, .30, -.70)); hc = lambda x, y: .45 * onda(x, y) * np.clip((np.abs(x) - 1.0) / 2.5, 0, 1) + .085 + .035 * np.sin(y * .9) * np.clip(np.abs(x), 0, 1); m = m_neve(); malha_neve('campo_c', lambda x, y: hc(x, y) - .5 * (np.abs(x) < .40) * (y > -5.26) * (y < 5.26), -40, 40, -62, 14, .16, m); casa(-1.2, -27, .0, 180); mata([(s_ * R_.uniform(3.6, 22), y + R_.uniform(-1, 1)) for y in np.arange(-46, 12, 2.4) for s_ in (-1, 1) for _ in range(2) if not (y < -18 and s_ < 0 and False)], hc)
    for o in [o for o in D.objects if o.name.startswith('pin') and o.type == 'EMPTY' and abs(o.location.x + 1.2) < 5.4 and -36 < o.location.y < -14]: [D.objects.remove(c_, do_unlink=True) for c_ in list(o.children)]
    A = moca(neve=False); v0, ps = 1.05, .60; P = [(0, 1.9), (0, -4.5)]
    def pose(t): anda(A, t, P, vel=v0, passo=ps, frente=13, cabeca=(7 + 3 * math.sin(t * 3.1), 3 * math.sin(t * 2.3), 2 * math.sin(t * 2.9)), abre=.080, t0=-.35, bracos=False); corpo_frio(A, t)
    A.gravar(0, N7 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(dentro=.6, desce=.25, aperta=.45, mouth_open=.12)), (N7 // 2, x_(dentro=.75, desce=.2, aperta=.35, mouth_open=.22, mouth_retraction=.2)), (N7 - 1, x_(dentro=.6, sobe=.2, aperta=.2, mouth_open=.16))]); A.estado(0, .35, 0); [A.olhar(f, V(0, -14, 1.1)) for f in (0, N7 - 1)]; A.ligar()
    xs, ys = np.arange(-.6, .601, .024), np.arange(-5.5, 5.5, .024); X, Y = np.meshgrid(xs, ys, indexing='ij'); nx, ny = X.shape; ii = np.arange(nx * ny).reshape(nx, ny); Fq = np.stack([ii[:-1, :-1], ii[1:, :-1], ii[1:, 1:], ii[:-1, 1:]], -1).reshape(-1, 4); Z0 = hc(X, Y) + .001; passos = []
    for f in range(-40, N7):                                                                  # pegadas: o pé que está no chão afunda a neve
        d = max(0, (f / 30 + .35) * v0) if f > -11 else 0
    fz = {}; 
    for f in range(0, N7):
        bpy.context.scene.frame_set(f)
        for l in 'lr': p = A.arm.matrix_world @ A.arm.pose.bones['foot_' + l].head; b = A.arm.matrix_world @ A.arm.pose.bones['ball_' + l].head; fz.setdefault(l, []).append((p, b))
    cav = {}
    for l in 'lr':
        z = np.array([p[0].z for p in fz[l]]); zm = z.min() + .012
        for f in range(N7):
            if z[f] < zm: a, b = fz[l][f]; k_ = (l, round(a.y / .30)); cav.setdefault(k_, (f, a.copy(), b.copy()))
    antes = [((s_ * .085), 1.9 + .37 - (-1) * 0 + .30 + i * .60 + (.30 if s_ > 0 else 0)) for i in range(6) for s_ in (-1, 1)]
    def alt(f):
        Z = Z0.copy()
        for (l, _), (g, a, b) in cav.items():
            if f >= g - 2: c = (a + b) / 2; u = ((Y - c.y) / .175) ** 2 + ((X - c.x) / .070) ** 2; k = min(1, (f - g + 3) / 3); Z = np.where(u < 2.6, np.minimum(Z, Z0 - .085 * k * np.exp(-u ** 2) + .016 * k * np.exp(-((u - 1.7) / .5) ** 2)), Z)
        for x, y in antes: u = ((Y - y) / .175) ** 2 + ((X - x) / .070) ** 2; Z = np.where(u < 2.6, Z0 - .085 * np.exp(-u ** 2) + .016 * np.exp(-((u - 1.7) / .5) ** 2), Z)
        return np.stack([X, Y, Z], -1).reshape(-1, 3)
    o = viva('trilha', m, alt(0), Fq); K.por_quadro(lambda f: (o.data.vertices.foreach_set('co', alt(f).astype(np.float32).ravel()), o.data.update())); yc = lambda u: 1.9 - v0 * (u * (N7 - 1) / 30 + .35)
    r = np.random.default_rng(3); neve_caindo(lambda f: (0, yc(f / N7) - .6), 2200, 5, 3.2, 1.0, (1.5, .3), .0052)
    K.luz('rosto_f', 'area', (.9, -3.4, 1.9), 26, (.72, .84, 1), (0, -.6, 1.4), 1.0, reflete=False); L = K.luz('segue', 'area', (.7, 0, 1.7), 17, (.80, .90, 1), (0, .8, 1.4), .8, reflete=False); L2 = K.luz('segue2', 'area', (-.9, 0, 1.9), 22, (1, .72, .44), (0, -.5, 1.4), .7, reflete=False)
    for f in range(0, N7, 1): y = yc(f / (N7 - 1)); L.location = (.85, y - 1.25, 1.75); L.keyframe_insert('location', frame=f); L2.location = (-.95, y - 1.0, 1.9); L2.keyframe_insert('location', frame=f)
    ang = lambda u: float(np.interp(u, [0, .30, .52, 1], [58, 44, 40, 172])); T = np.linspace(0, 1, 160); cr = lambda x, y, n=61: np.convolve(np.pad(np.interp(T, x, y), n // 2, 'edge'), np.hanning(n + 2)[1:-1] / np.hanning(n + 2)[1:-1].sum(), 'valid'); An, Zc, Za, Di = cr([0, .28, .50, .95, 1], [66, 48, 42, 166, 170]), cr([0, .28, .5, 1], [.22, 1.35, 1.5, 1.95]), cr([0, .25, .5, 1], [.14, 1.36, 1.40, 1.30]), cr([0, .3, .5, 1], [.95, .85, .90, 2.1]); g = lambda a, u: float(np.interp(u, T, a))
    camera(N7, lambda u: orb((0, yc(u) - .10, 0), g(An, u), g(Di, u), g(Zc, u)), lambda u: V(-.10 * sm((u - .8) / .2), yc(u) - .16 - 2.4 * sm((u - .80) / .20), g(Za, u)), lambda u: lerp(38, 32, u), foco=lambda u: g(Di, u), ab=lambda u: lerp(7, 13, u), inclina=lambda u: lerp(-5, 3, sm(u)))

def deitada(A, u, t=0, joelho=0.0):
    """u = 0 em pé .. 1 caída de lado na neve, de frente para +X. Assenta sozinha no chão"""
    e = sm(u); pose_pe(A, t, frente=3 + 14 * math.sin(math.pi * min(1, u * 1.1)) + 10 * e, cabeca=(8 * (1 - e) - 6 * e, 10 * e, 6 * e), vivo=1 - e)
    k = math.sin(math.pi * min(1, u)) * .8 + .42 * e
    for l, s_ in (('l', 1), ('r', -1)):
        f_ = np.array([lerp(s_ * .085, (-.045 if s_ > 0 else -.135), e), .02 + .20 * k * (1 if s_ > 0 else .75), .057 + (.10 * k if s_ > 0 else .06 * k)]); A.perna(l, f_, atuar.un(np.array([s_ * .08, -1., .1])), atuar.un(np.array([s_ * .1, -1., -.6 * k])))
    from captura import mistura; Ma = A.M.copy(); c = A.P('spine_03')
    for l, s_ in (('l', 1), ('r', -1)): A.braco(l, c + np.array([lerp(s_ * .17, (-.02 if s_ > 0 else -.165), e), -.33 + .02 * s_ - .03 * e * (s_ < 0), .16 - .10 * e + (.05 if s_ > 0 else .10 * e - .02)]), atuar.un(np.array([lerp(s_ * .8, (.5 if s_ > 0 else .05), e), lerp(.3, -.5 if s_ < 0 else .1, e), -.7])), atuar.un(np.array([lerp(-s_ * .25, .05, e), -.95, lerp(.5, .06, e)])), atuar.un(np.array([-.95 * e, -.75 * (1 - e), -.6 * (1 - e) + .1])), pose='solta', ombro=4)
    A.M = mistura(A, Ma, A.M, sm(u / .35)); a = math.radians(88 * e ** 1.25); b = math.radians(78 * sm((u - .35) / .65)); Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Rz = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]]); leva(A, T_(Rx @ Rz))      # gira no próprio eixo e tomba para a frente (-Y)
    R_o = dict(pelvis=.13, spine_03=.13, upperarm_l=.085, upperarm_r=.085, lowerarm_l=.06, lowerarm_r=.06, thigh_l=.105, thigh_r=.105, calf_l=.06, calf_r=.06, foot_l=.057, foot_r=.057, head=.085, hand_l=.03, hand_r=.03); m = min(A.P(n)[2] - r for n, r in R_o.items()); leva(A, T_(p=(0, 0, -m - .040 * e)))
def varanda(**k):
    """frente da casa do amigo: a porta fica em -Y"""
    s = noite(**k); hc = lambda x, y: .16 * onda(x, y) * np.clip((np.hypot(x, y) - 1.6) / 2, 0, 1) + .012 * np.sin(x * 3 + y) * np.sin(y * 2.3); malha_neve('patio', hc, -7, 7, -7, 7, .06, m_neve()); malha_neve('campo_v', lambda x, y: hc(x, y) - .05 - .8 * (np.abs(x) < 6.6) * (np.abs(y) < 6.6), -30, 30, -30, 30, .4, m_neve()); casa(0, -4.5, 0, 180); mata([(s_ * R_.uniform(5.5, 16), y + R_.uniform(-1, 1)) for y in np.arange(-12, 14, 2.6) for s_ in (-1, 1)] + [(x, 11 + R_.uniform(0, 4)) for x in np.arange(-8, 9, 2.4)], hc); return s
N8 = n_('c8')
@E.cena('c8', N8)
def c8(cache):
    """a dois passos da porta ela tropeça e cai; a câmera desce junto"""
    s = varanda(); A = moca(neve=False); ca = pal('c8', 'caiu'); g0, g1 = ca - 4, ca + 13; P = [(0, 1.05), (0, -.55)]; v0 = 1.25; yf = 1.05 - v0 * g0 / 30
    def pose(t):
        f = t * 30
        if f < g0: anda(A, t, P, vel=v0, passo=.56, frente=12, cabeca=(0, 2 * math.sin(t * 3), 0), bracos=False, abre=.08); corpo_frio(A, t)
        else:
            u = min(1, ((f - g0) / (g1 - g0))) ; u = u ** 1.55; deitada(A, u, t); ba = .05 * math.exp(-max(0, f - g1) * .35) * abs(math.sin((f - g1) * .55)) * (f > g1); leva(A, T_(p=(0, yf - .10 * u, ba)))
            if f < g0 + 7: from captura import mistura; Ma = A.M.copy(); A.zera(); anda(A, g0 / 30, P, vel=v0, passo=.56, frente=12, cabeca=(0, 0, 0), bracos=False, abre=.08); corpo_frio(A, t); A.M = mistura(A, A.M.copy(), Ma, sm((f - g0) / 7))
    A.gravar(0, N8 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(dentro=.6, aperta=.3, mouth_open=.2)), (g0 + 2, x_(dentro=.6, aperta=.2, mouth_open=.2)), (g0 + 6, x_(sobe=.7, abre=.6, mouth_open=.6)), (g1, x_(fecha=.8, desce=.5, mouth_open=.35)), (g1 + 14, x_(dentro=.6, aperta=.2, mouth_open=.2))]); A.estado(0, .4, 0); A.olhar(0, V(0, -4, 1.2)); A.olhar(g0, V(0, -4, 1.0)); A.olhar(g1, V(2.5, -1.6, .3)); A.ligar()
    r = np.random.default_rng(9); n = 5200; g = g1 + r.uniform(-1.5, 2.5, n); P0 = np.stack([r.normal(0, .26, n), yf - .15 + r.uniform(-1.55, .25, n), np.full(n, .03)], 1); W = np.stack([r.normal(0, 1.2, n), r.normal(0, .8, n), r.uniform(.4, 2.5, n)], 1)
    def onde(f): t = (f - g) / 30; p = P0 + W * t[:, None] * np.exp(-t.clip(0) * 1.2)[:, None] - np.array([0, 0, 2.6]) * (t ** 2)[:, None]; return np.where(((t > 0) & (p[:, 2] > 0))[:, None], p, np.nan)
    particulas('puf', n, m_neve(), onde, .011, 3); neve_caindo((0, 0), 2200, 5, 3.4, 1.0, (.8, .2), .0055)
    K.luz('lua_f', 'area', (2.6, 1.6, 2.6), 60, (.62, .78, 1), (0, 0, .5), 1.6, reflete=False)
    camera(N8, lambda u: V(lerp(-.55, 1.75, sm(u * 1.05)), lerp(2.95, .55, sm(u * 1.1)), lerp(2.25, .55, sm(u))), lambda u: V(lerp(0, .02, u), lerp(-.6, yf - .85, sm(u * 1.3)), lerp(1.25, .16, sm(u * 1.25))), lambda u: lerp(28, 34, u), ab=9, inclina=lambda u: lerp(-6, 9, sm(u)))
N9 = n_('c9')
@E.cena('c9', N9)
def c9(cache):
    """seis horas em segundos: a lua corre, a neve cobre, os olhos continuam abertos; amanhece"""
    s = varanda(forca=.35, fc=.55); A = moca(tex='degelo', neve=True, colado=True); A.gravar(0, N9 - 1, lambda t: deitada(A, 1, 0), pre=0, segura=0); A.cara(0, eye_left_opened_up=.4, eye_right_opened_up=.4, mouth_open=.12, eyebrows_left_inner_up=.35, eyebrows_right_inner_up=.35); ab = pal('c9', 'abertos'); A.estado(0, 1, 0); A.estado(4, .85, 0); A.estado(int(N9 * .5), 0, 0); A.olhar(0, V(3.5, -.7, .75)); A.ligar(); bpy.context.scene.frame_set(0); ol = (D.objects['olhoE_piv'].matrix_world.translation + D.objects['olhoD_piv'].matrix_world.translation) / 2; print('OLHO9', ol)
    a = set(D.objects); geada(A, forca=1.0); fios_gelo(A); [K.some(o, [(0, 0), (12 + 9 * i, 1)]) for i, o in enumerate(o for o in D.objects if o not in a)]
    # a neve cresce em cima dela, hora por hora
    from mathutils.bvhtree import BVHTree; dg = bpy.context.evaluated_depsgraph_get(); BV = []
    for n_o in ('corpo', 'jaqueta', 'calca', 'sapatos'): o = A.O[n_o]; e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); BV.append(BVHTree.FromPolygons([e.matrix_world @ v.co for v in m.vertices], [tuple(t.vertices) for t in m.loop_triangles])); e.to_mesh_clear()
    r = np.random.default_rng(12); pts, nn = [], []
    for _ in range(46000):
        x, y = r.uniform(-.45, .45), r.uniform(-1.75, .25); h = max(((b.ray_cast(V(x, y, 1.5), V(0, 0, -1))) for b in BV), key=lambda h: h[0].z if h[0] else -9)
        if h[0] and h[1].z > .25 and h[0].z > .05 and ((V(*h[0]) - ol).length > .115 or r.random() < .05): pts.append(h[0][:]); nn.append(h[1][:])
    pts, nn = np.array(pts), np.array(nn); mn = m_neve(); H = 6
    for i in range(H): k = np.arange(len(pts)) % H == i; o = cristais(f'coberta{i}', pts[k] + np.array([0, 0, .0016 * i]), nn[k], .0027, mn, r, .9); K.some(o, [(0, 0), (int((i + .6) * N9 / H * .9), 1)])
    olho_cam = lambda u: ol + V(lerp(1.15, .30, sai(u, 1.5)), lerp(.62, .07, sm(u)), lerp(.42, .07, sm(u)))
    neve_caindo((ol.x + .3, ol.y), 1700, 2.6, 1.5, 3.4, (1.6, .4), .0034, livre=lambda f: (olho_cam(min(1, f / (N9 - 1))), ol), quadros=N9)
    L = K.luz('lua_m', 'area', (3, 3, 3), 150, (.60, .77, 1), tuple(ol), 1.0, reflete=False); Lq = K.luz('aurora', 'area', (3.4, 1.2, .9), 0, (1, .76, .62), tuple(ol), 1.6, reflete=False)
    for f in range(N9): u = f / (N9 - 1); a_ = math.radians(lerp(80, -38, u)); p = ol + V(1.4 + 1.2 * math.cos(a_), 3.4 * math.sin(a_), 1.0 + 2.2 * math.cos(a_)); L.location = p; L.rotation_mode = 'QUATERNION'; L.rotation_quaternion = (ol - p).to_track_quat('-Z', 'Y'); L.keyframe_insert('location', frame=f); L.keyframe_insert('rotation_quaternion', frame=f)
    K.energia(Lq, [(0, 0), (int(N9 * .62), 0), (N9 - 1, 100)]); K.energia(L, [(0, 150), (int(N9 * .7), 160), (N9 - 1, 200)])
    camera(N9, olho_cam, lambda u: ol + V(0, lerp(.16, .0, sm(u)), lerp(-.02, -.012, u)), lambda u: lerp(34, 50, sm(u)), ab=9, inclina=lambda u: lerp(4, -22, sm(u)))
