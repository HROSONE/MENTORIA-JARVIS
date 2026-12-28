"""t1 (vendeu a torre), t2 (nem era dele), t3 (1925), t4 (o jornal), t5 (velha e cara), t6 (papéis falsos)"""
from base import *
import cenarios as K, quarto as q, poses as PO
TW = V(-.62, .55, 0); TG = V(-.56, .06, 1.50)                                                # torre de 3,1 m e o furo da etiqueta nas cenas de "loja"
def swing(f, amp=7, f0=0): return amp * math.sin((f - f0) * .17)
def vitrine(N, arq='vendida', balanco=lambda f: swing(f), tag=True, tam=.60):
    """a torre com a etiqueta pendurada no pescoço: cenário da abertura e do final (que emendam)"""
    s = azul(1.05, (0, 0, 1.5)); K.luz('l_tag', 'area', (-.9, -1.6, 2.2), 26, (1, .96, .90), TG, .8, reflete=False); torre(3.1, TW)
    if not tag: return s, None
    m = K.cor('corda_t', (226, 206, 160), .8); ps = V(TG.x, TG.y + .10, TG.z + .26); v = etiqueta(arq, tam); a = q.tubo('laco_t', [(TW.x + math.sin(k) * .145, TW.y + math.cos(k) * .145, TG.z + .27 + .02 * math.cos(k)) for k in np.linspace(0, 2 * math.pi, 41)[:-1]], .006, m, 8, True)
    L = .30
    def onde(f): g = math.radians(balanco(f)); return V(ps.x + math.sin(g) * L, TG.y - .02, ps.z + .01 - math.cos(g) * L), balanco(f)
    for f in range(N): p, g = onde(f); K.anima(v, f, p + V(0, 0, .030), (0, -g, 5 * math.sin(f * .11)))
    cordao('fio_t', lambda f: bez(V(ps.x, TW.y - .14, TG.z + .27), V(ps.x, TG.y + .10, TG.z + .34), onde(f)[0] + V(0, 0, .10), onde(f)[0] + V(0, -.004, .004), 12), .004, m); return s, onde
N1 = n_('t1')
def cam_laco(f): return TG + V(.0, -.62, -.155), TG + V(.0, 0, -.165), 45, -7                 # primeiro quadro do vídeo e último do t25
@E.cena('t1', N1)
def t1(cache):
    """etiqueta VENDIDA colada na lente; a câmera recua e mostra a torre e o dono da ideia"""
    s, on = vitrine(N1); A = terno('conde', (.30, -.02, 0), -8); e = A.OLHO.z; ve, to = pal('t1', 'vendeu'), pal('t1', 'torre')
    def br(t): f = t * 30; k = sm((f - 14) / 14); A.solto('l', abre=13, frente=5, dobra=24, afasta=6); A.solto('r', abre=13, frente=6, dobra=24, afasta=6); Ma = A.M.copy(); A.braco('r', np.array([-.05, -.30, 1.24 + .02 * math.sin(t * 3)]), un(np.array([-.75, .1, -.7])), un(np.array([-.80, -.42, .30])), un(np.array([-.25, -.35, .92])), pose=PO.ABERTA, ombro=5); from captura import mistura; A.M = mistura(A, Ma, A.M, k)
    def pose(t): f = t * 30; pose_pe(A, t, pos=(.30, -.02), giro=-8, frente=2, cabeca=(2 + 5 * math.sin(max(0, f - to) * .28) * math.exp(-max(0, f - to) / 16) * (f > to), -4 - 14 * sm((f - 18) / 10) + 18 * sm((f - to + 2) / 9), 4 * sm((f - to) / 9)), vivo=.7); br(t)
    A.gravar(0, N1 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.4, mouth_corner_puller=.6)), (to, x_(sobe=.5, mouth_corner_puller=.8)), (N1 - 1, x_(sobe=.8, mouth_corner_puller=1.1, mouth_open=.08))]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(-.5, 0, 1.4)), (to - 2, V(-.5, 0, 1.6)), (to + 3, V(.2, -3, 1.55)), (N1 - 1, V(.2, -3, 1.55)))]; A.ligar(); c0, a0, l0, i0 = cam_laco(0)
    cam_(N1, cv([(0, c0), (6, c0 + V(0, -.05, 0)), (24, V(-.42, -1.85, 1.22)), (N1 - 1, V(.36, -2.20, 1.12))]), cv([(0, a0), (6, a0), (26, V(-.20, 0, 1.40)), (N1 - 1, V(-.10, 0, 1.44))]), cv([(0, l0), (26, 32), (N1 - 1, 31)]), ab=9, inclina=cv([(0, i0), (24, 4), (N1 - 1, -2)]), foco=cv([(0, a0), (12, a0), (30, V(.1, -.1, 1.5)), (N1 - 1, V(.1, -.1, 1.5))]))
N2 = n_('t2')
def maos_pra_cima(A, t, k, pos=(0, 0), z=1.16, abre=.27):
    """dá de ombros: as duas palmas para cima"""
    from captura import mistura
    for l, sg in (('l', 1), ('r', -1)):
        A.solto(l, abre=13, frente=5, dobra=24, afasta=6); Ma = A.M.copy(); A.braco(l, np.array([pos[0] + sg * abre, pos[1] - .26, z + .015 * math.sin(t * 5 + sg)]), un(np.array([sg * .75, .35, -.6])), un(np.array([sg * .72, -.68, .10])), un(np.array([sg * .05, -.30, .95])), pose=PO.ABERTA, ombro=9); A.M = mistura(A, Ma, A.M, k)
@E.cena('t2', N2)
def t2(cache):
    """dá de ombros, com cara de quem não deve nada"""
    s, on = vitrine(N2, tag=False); A = terno('conde', (0, -.55, 0), 0); e = A.OLHO.z; ne = pal('t2', 'nem')
    def pose(t): f = t * 30; k = sm((f - ne + 7) / 8); pose_pe(A, t, pos=(0, -.55), frente=2 - 4 * k, cabeca=(3 - 5 * k, 8 - 12 * k, -9 * k), vivo=.7); maos_pra_cima(A, t, k, (0, -.55), 1.20)
    A.gravar(0, N2 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.4, mouth_corner_puller=.8)), (ne + 2, x_(sobe=1, dentro=.3, mouth_corner_depressor=.35)), (N2 - 1, x_(sobe=.95, mouth_corner_puller=1.1))]); A.estado(0, 0, 0); A.olhar(0, V(0, -3, 1.6)); A.ligar(); cam_(N2, cv([(0, V(-.62, -1.95, e - .02)), (N2 - 1, V(.22, -1.62, e - .10))]), cv([(0, V(0, -.6, e - .17)), (N2 - 1, V(0, -.6, e - .15))]), 38, ab=9, inclina=cv([(0, 7), (N2 - 1, -4)]), foco=lambda f: V(0, -.68, e))
N3 = n_('t3')
@E.cena('t3', N3)
def t3(cache):
    """1925 em ferro da torre cai no estúdio, número por número; a câmera entra pelo furo do 9"""
    s = estudio(14, 7); luzes(V(0, 0, 1.0), 2.4, (.5, -1)); K.luz('l_n', 'area', (-2.2, -2.6, 3.2), 200, (1, .93, .82), (0, 0, .7), 1.2); letreiro((0, 6.94, 3.3), 0, 4.2); m = ferro(); reb = q.mat('rebite', (196, 150, 96), .4, .7); h = 1.5; X = 0; G = []
    for k, c in enumerate('1925'): o, w = solta_no(c, h, m, f'num{k}', .30); G.append([o, X + w / 2, w]); X += w + .07
    cen = (X - .07) / 2; p9 = V(G[1][1] - cen, 0, h * .715); rb = q.torno('reb', [(0, .016), (.010, .014), (.017, .006), (.019, 0)], reb, 12); rb.location = (0, 0, -20)
    for k, (o, x, w) in enumerate(G):                                                     # rebites na frente, seguindo o miolo do traço
        P = np.array([v.co[:] for v in o.data.vertices]); y0 = P[:, 1].min(); bv = BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); g = .085; pts = [V(a, 0, b) for a in np.arange(-w / 2 + .05, w / 2, g) for b in np.arange(.06, h, g)]
        for p in pts:
            ok = all((lambda r_: r_[0] is not None and abs(r_[0].y - y0) < .02)(bv.ray_cast(p + V(dx, -1, dz), V(0, 1, 0))) for dx, dz in ((0, 0), (.035, 0), (-.035, 0), (0, .035), (0, -.035)))
            if ok: r = D.objects.new('rb', rb.data); bpy.context.scene.collection.objects.link(r); r.parent = o; r.location = (p.x, y0, p.z); r.rotation_euler = (math.pi / 2, 0, 0)
        for f in range(N3): f0 = 6 + 5 * k; z = quica(f, f0, 2.6, 7); u = f - f0; K.anima(o, f, (x - cen, 0, z), (0, (5 * math.exp(-u / 4) * math.cos(u * 1.1) * (-1) ** k) if u >= 0 else 9 * (-1) ** k, 0))
    r = np.random.default_rng(2); n = 420; k = r.integers(0, 4, n); a = r.uniform(0, 6.28, n); ve = r.uniform(.5, 1.9, n); vz = r.uniform(.2, 1.0, n); X0 = np.array([g[1] - cen for g in G]); L0 = np.array([g[2] for g in G]); sx = r.uniform(-.5, .5, n)
    def onde(f): u = (f - (6 + 5 * k)) / 30; p = np.stack([X0[k] + sx * L0[k] + np.cos(a) * ve * (1 - np.exp(-2.6 * u)) * .55, np.sin(a) * ve * (1 - np.exp(-2.6 * u)) * .55, np.maximum(.004, vz * u - 2.2 * u * u)], 1); p[(u < 0) | (u > .9)] = np.nan; return p
    BB.particulas('po', n, K.cor('poeira_m', (196, 120, 70), .9), onde, .007, 5) if hasattr(BB, 'particulas') else None
    cam_(N3, cv([(0, V(1.3, -3.2, .30)), (18, V(.30, -4.3, .95)), (28, V(.10, -3.9, .90)), (35, V(p9.x, -1.8, p9.z + .02)), (N3 - 1, V(p9.x, -.02, p9.z))]), cv([(0, V(.25, 0, 1.0)), (22, V(0, 0, .78)), (33, V(p9.x, 0, p9.z)), (N3 - 1, V(p9.x, 1.0, p9.z))]), cv([(0, 30), (26, 34), (N3 - 1, 26)]), ab=9, inclina=cv([(0, -10), (24, 0), (34, 0), (N3 - 1, 12)]), foco=lambda f: V(0 if f < 26 else p9.x, 0 if f < 33 else .6, .7))
N4 = n_('t4')
def segura_jornal(A, L, t, C, giro, incl, larg=.50, alt=.667, k=1.0, z_mao=-.02, diz='jor'):
    """as duas mãos pegam as bordas do jornal aberto (C = centro, incl = quanto a folha deita)"""
    R = np.array(Matrix.Rotation(math.radians(giro), 3, 'Z') @ Matrix.Rotation(math.radians(incl), 3, 'X')); X, N, U = R @ [1, 0, 0], R @ [0, 1, 0], R @ [0, 0, 1]                          # N aponta para quem lê
    for l, sg in (('l', 1), ('r', -1)): PO.pinca(A, L, l, np.array(C) + X * sg * (larg / 2 - .018) + U * z_mao, un(U * .60 - X * sg * .80), un(X * -sg * .3 + N * .9), eixo=N * -1.0 if False else N, cot=.62, ombro=3, diz=diz + l)
@E.cena('t4', N4)
def t4(cache):
    """por cima do ombro dele: a manchete e a foto da torre; a câmera mergulha na foto"""
    s = azul(1.0, (0, -.3, 1.5), (0, 1)); K.luz('l_j', 'area', (.5, .5, 2.3), 40, (1, .96, .9), (0, -.45, 1.35), .7); A = terno('conde'); e = A.OLHO.z; L = PO.Lugar((0, 0, 0), 0); C = V(0, -.43, e - .33); inc = 28
    J = K.quadro('jornal', .50, .667, K.foto('jornal_m', TX + 'jornal.png', .85, .15), curva=.012, n=16); J2 = K.quadro('jornal_v', .50, .667, K.foto('jornal_n', TX + 'jornal_nada.png', .85, .15), curva=-.010, n=16)
    def onde(t): return C + V(0, 0, .006 * math.sin(t * 2.4)), 180 + 1.5 * math.sin(t * 1.7), -inc
    for f in range(N4): p, g, i = onde(f / 30); [K.anima(o, f, p, (i, 0, g + d)) for o, d in ((J, 0),)]; Rz = Matrix.Rotation(math.radians(g), 4, 'Z') @ Matrix.Rotation(math.radians(i), 4, 'X') @ Matrix.Translation(V(0, .0015, 0)) @ Matrix.Rotation(math.pi, 4, 'Z'); J2.rotation_mode = 'QUATERNION'; J2.location = p + Rz.to_translation(); J2.rotation_quaternion = Rz.to_quaternion(); J2.keyframe_insert('location', frame=f); J2.keyframe_insert('rotation_quaternion', frame=f)
    def pose(t): pose_pe(A, t, frente=6, cabeca=(20, 0, 3), vivo=.5); p, g, i = onde(t); segura_jornal(A, L, t, p[:], 0, inc)
    A.gravar(0, N4 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.5))]); A.estado(0, 0, 0); A.olhar(0, C); A.ligar(); nrm = Matrix.Rotation(math.radians(inc), 3, 'X') @ V(0, 1, 0); foto_ = C + Matrix.Rotation(math.radians(inc), 3, 'X') @ V(0, 0, -.10)
    cam_(N4, cv([(0, V(.46, .56, e + .14)), (8, V(.32, .20, e + .10)), (13, V(.25, -.08, e - .02)), (N4 - 1, foto_ + nrm * .16)]), cv([(0, C + V(0, 0, .06)), (9, C + V(0, 0, .03)), (N4 - 1, foto_)]), cv([(0, 32), (N4 - 1, 40)]), ab=11, inclina=cv([(0, -8), (N4 - 1, 6)]))
N5 = n_('t5')
def notas(N, n, traj, larg=.19, semente=4, nome='nota_d'):
    """notas de dinheiro voando: traj(k, f, r) -> posição ou None; cada uma dobra e gira do seu jeito"""
    m = K.foto('nota_m', TX + 'nota.png', .8, .2); rr = np.random.default_rng(semente); R = rr.uniform(0, 1, (n, 8)); O = [K.quadro(f'{nome}{k}', larg, larg * .56, m, curva=.012 + .02 * R[k, 0]) for k in range(n)]
    for k, o in enumerate(O):
        for f in range(N):
            p = traj(k, f, R[k]); t = f / 30; K.anima(o, f, p if p is not None else (0, 0, -30), (360 * R[k, 1] + 150 * t * (R[k, 2] - .3), 360 * R[k, 3] + 60 * math.sin(t * 5 + 6 * R[k, 4]), 360 * R[k, 5] + 220 * t * (R[k, 6] - .5)), (1, 1, 1))
    return O
@E.cena('t5', N5)
def t5(cache):
    """a torre cheia de ferrugem: a câmera sobe em espiral; a tinta descasca e, em "cara", o dinheiro sai voando"""
    s = azul(1.0, (0, 0, 1.6)); K.luz('l_f', 'area', (1.8, -1.8, 2.6), 110, (1, .90, .76), (0, 0, 1.4), 1.0); m = q.mat('enferrujada', (150, 84, 46), .9, .0, tex=TX + 'ferrugem.png', escala=.8, spec=.15); H = 3.4; torre(H, m=m); ca, vel = pal('t5', 'cara'), pal('t5', 'velha'); rr = np.random.default_rng(6); n = 260
    larg = lambda z: .77 * H / 3.4 * (1 - min(1, z / (H * .50))) ** 1.6 + .10; z0 = rr.uniform(.3, 3.0, n); a = rr.uniform(0, 6.28, n); q0 = rr.uniform(-20, N5, n); esc = np.array([larg(z) for z in z0])
    def onde(f): u = (f - q0) / 30; p = np.stack([np.cos(a) * (esc + .10 * u) + .02 * np.sin(u * 7 + a), np.sin(a) * (esc + .10 * u), z0 - 1.1 * u * u - .1 * u], 1); p[(u < 0) | (p[:, 2] < .01)] = np.nan; return p
    BB.particulas('casca', n, K.cor('casca', (178, 92, 44), .9), onde, .014, 3)
    def tr(k, f, R):
        f0 = ca - 2 + 7 * R[0]; u = (f - f0) / 30
        if u < 0: return None
        g = 6.28 * R[7]; z = .7 + 1.6 * R[2]; d = larg(z) + (1.5 * (1 - math.exp(-2.2 * u))) * (.5 + .8 * R[4]); return V(math.cos(g) * d, math.sin(g) * d, z + 1.1 * u * (.4 + R[5]) - .5 * u * u)
    notas(N5, 60, tr, .30); g = lambda f: -65 + 150 * f / N5
    cam_(N5, lambda f: (lambda c: c)(orb((0, 0, 0), g(f), float(cv_r(f)), float(cv_z(f)))), cv([(0, V(0, 0, .55)), (30, V(0, 0, 1.35)), (N5 - 1, V(0, 0, 1.55))]), cv([(0, 26), (N5 - 1, 28)]), ab=9, inclina=cv([(0, -10), (30, 6), (N5 - 1, -3)]), foco=lambda f: V(0, 0, 1.2) + (orb((0, 0, 0), g(f), .3)))
cv_r = lambda f: np.interp(f, [0, 28, 40, N5], [1.25, 1.55, 2.4, 2.9]); cv_z = lambda f: np.interp(f, [0, 30, N5], [.22, 1.55, 2.0])
N6 = n_('t6')
@E.cena('t6', N6)
def t6(cache):
    """mesa de madeira: ele carimba três papéis falsos, um atrás do outro, no ritmo da fala"""
    s = estudio(14, 7); ZM = .80; W, H = .30, .40; PC = V(.02, -.52, ZM); luzes(V(0, -.5, 1.0), .9, (.4, -1)); K.luz('l_m', 'area', (-.7, -.9, 1.9), 26, (1, .92, .80), PC, .5); m = K.tx('stained_pine', .9, 'mesa', .45); q.caixa('mesa', (0, -.52, ZM - .025), (1.5, .72, .05), m, bisel=.008); hits = [pal('t6', 'papéis') + 1, pal('t6', 'falsos') + 1, pal('t6', 'governo') + 2]; sel = V((910 / 1200 - .5) * W, (.5 - 1340 / 1600) * H, 0); m0, m1 = K.foto('of0', TX + 'oficio.png', .85, .15), K.foto('of1', TX + 'oficio_c.png', .85, .15); Rs = [2, -3, 1.5]
    for k in range(3):
        z = ZM + .0035 - .0010 * k; h = hits[k]; sai_ = h + 7
        for j, mt in enumerate((m0, m1)):
            o = K.quadro(f'of{k}{j}', W, H, mt, curva=.001, n=10)
            for f in range(N6): vis = (f < h) if j == 0 else (f >= h); u = sm((f - sai_) / 9) if k < 2 else 0; p = PC + V(-.62 * u * (1 if k == 0 else 1), .05 * u, z - ZM + .05 * math.sin(math.pi * u)); K.anima(o, f, p if vis else (0, 0, -20), (-90, 0, Rs[k] + 24 * u))
    q.caixa('pilha', PC[:2] + (ZM + .0004,), (W * 1.01, H * 1.01, .0008), K.cor('papelb', (236, 228, 206), .9), bisel=0); q.torno('tinta', [(0, .006), (.045, .006), (.048, .010), (.052, .010), (.052, 0), (0, 0)], K.cor('lata', (60, 62, 70), .4), 40, (.27, -.44, ZM)); q.torno('tinta2', [(0, .0085), (.046, .0085)], K.cor('tintav', (160, 22, 30), .5), 40, (.27, -.44, ZM))
    A = terno('conde', (.10, .06, 0), 0); P_, Mc = pega(A, 'r', .0135); ca = q.vazio('carimbo'); ve = q.PAI[0]; q.PAI[0] = ca; mad = K.tx('coated_pine', .3, 'cabo_c', .35); q.torno('cabo', [(0, .150), (.012, .148), (.0175, .138), (.0175, .124), (.0135, .108), (.0135, .050), (.020, .036), (.036, .028), (.038, .020)], mad, 40); q.torno('base_c', [(.038, .022), (.0385, .008), (.036, .008), (.036, 0), (0, 0)], K.cor('borr', (120, 20, 26), .6), 48); q.PAI[0] = ve; no_osso(A, ca, 'hand_r', Mc @ Matrix.Translation(V(0, 0, -.080)))
    alt = lambda f: min([1.0] + [abs(f - h) / 6.0 for h in hits])
    def pose(t):
        f = t * 30; k = alt(f); h = .115 * (k * k * (3 - 2 * k)) if k < 1 else .115; i = min(range(3), key=lambda j: abs(f - hits[j])); g = math.radians(Rs[i]); c = PC + V(sel.x * math.cos(g) - sel.y * math.sin(g), sel.x * math.sin(g) + sel.y * math.cos(g), .004 + h); pose_pe(A, t, pos=(.10, .06), frente=17, cabeca=(24, 0, 0), vivo=.4); A.solto('l', abre=16, frente=10, dobra=30, afasta=8); d, p = un(np.array([.22, -.97, 0])), un(np.array([.97, .22, 0])); m_ = np.array((c + V(0, 0, .080))[:]) - d * .080 - p * .030
        for _ in range(3): A2 = A.M.copy(); A.braco('r', m_, un(np.array([-.75, .5, .15])), d, p, pose=P_, ombro=3); at = Vector(ponto_M(A, 'hand_r', Mc)); m_ = m_ + (np.array((c + V(0, 0, .080))[:]) - np.array(at[:])); A.M = A2
        A.braco('r', m_, un(np.array([-.75, .5, .15])), d, p, pose=P_, ombro=3)
    A.gravar(0, N6 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.1, mouth_corner_puller=.4))]); A.estado(0, 0, 0); A.olhar(0, PC); A.ligar(); S_ = PC + sel
    cam_(N6, cv([(0, PC + V(-.30, -.42, .50)), (hits[0], PC + V(-.10, -.40, .36)), (hits[1], PC + V(.20, -.36, .30)), (hits[2] + 2, S_ + V(-.05, -.20, .24)), (N6 - 1, S_ + V(-.03, -.13, .22))]), cv([(0, PC + V(0, -.01, .02)), (hits[1], PC + V(.03, -.03, .02)), (hits[2] + 2, S_ + V(-.02, .02, .02)), (N6 - 1, S_ + V(0, .01, 0))]), cv([(0, 34), (N6 - 1, 44)]), ab=8, inclina=cv([(0, 9), (hits[1], -7), (N6 - 1, 4)]))
def ponto_M(A, osso, Mc):
    """onde está (no espaço da pose) o centro de uma peça presa ao osso com matriz de repouso Mc"""
    i = A.ix[osso]; R0 = A.R0[i]; M = A.M[i]; p = np.array((ossoT(A) @ Mc).to_translation()[:] + (1,)) if False else np.append(np.array((ossoT(A) @ Mc).to_translation()[:]), 1.0); return (M @ np.linalg.inv(R0) @ p)[:3]
