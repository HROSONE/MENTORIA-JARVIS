"""t15 (fugiu com o dinheiro), t16 (todo dia o jornal), t17 (nada), t18 (vergonha), t19 (sabe o que ele fez?)"""
from base import *
import cenarios as K, quarto as q, poses as PO
from cenas_a import notas, segura_jornal
from cenas_b import sucata, lado
from captura import mistura
def anda_(A, t, P, vel, passo, P_=None, l_mala='r', frente=5, cab=(2, 0, 0), t0=0.0, amp=30):
    """caminhada com braços próprios: a mão da mala balança pouco"""
    d = anda(A, t, P, vel=vel, passo=passo, frente=frente, cabeca=cab, t0=t0, bracos=False); w = math.sin(math.pi * d / passo)
    for l, s in (('l', 1), ('r', -1)):
        if P_ is not None and l == l_mala: A.solto(l, abre=15, frente=3 - s * 9 * w, dobra=7, afasta=2, pose=P_)
        else: A.solto(l, abre=11, frente=4 - s * amp * w, dobra=15 + 10 * abs(w), afasta=3)
    return d
N15 = n_('t15')
@E.cena('t15', N15)
def t15(cache):
    """alameda de Paris: ele vem depressa com a mala, olhando para trás; notas escapam"""
    s = paris(); A = terno('conde', (.25, 0, 0), 0); e = A.OLHO.z; P_, m = leva_maleta(A, 'r'); fu, pa = pal('t15', 'fugiu'), pal('t15', 'país'); VEL = 2.0; y = lambda f: -VEL * f / 30
    def cab(f): k = sm((f - fu + 2) / 7) * (1 - sm((f - fu - 13) / 7)); return (3 - 2 * k, 58 * k, 0), k
    def pose(t): f = t * 30; anda_(A, t, [(.25, 0), (.18, -3), (.25, -12)], VEL, .78, P_, frente=9, cab=cab(f)[0], amp=24)
    A.gravar(0, N15 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.5)), (fu + 4, x_(sobe=.9, dentro=.5, abre=.4)), (pa, x_(sobe=.6, mouth_corner_puller=1.1, mouth_open=.12)), (N15 - 1, x_(sobe=.7, mouth_corner_puller=1.2, mouth_open=.10))]); A.estado(0, 0, 0)
    for f in range(0, N15, 3): k = cab(f)[1]; A.olhar(f, V(.2 + 2.5 * k, y(f) - 3 + 5 * k, 1.6))
    A.ligar()
    def tr(k, f, R): f0 = R[0] * (N15 - 6); u = (f - f0) / 30; return None if u < 0 else V(-.20 + (R[7] - .5) * 1.8 * u, y(f0) + .05 - (.7 + 1.5 * R[6]) * u, max(.02, .60 + (1.3 + 1.1 * R[5]) * u - 1.0 * u * u))
    notas(N15, 44, tr, .24, 6, 'nv'); cam_(N15, lambda f: V(cv([(0, -.75), (30, .55), (N15 - 1, .95)])(f), y(f) + cv([(0, -3.4), (24, -2.4), (40, -2.0), (N15 - 1, -2.9)])(f), cv([(0, .45), (28, .95), (N15 - 1, .70)])(f)), lambda f: V(cv([(0, 0), (30, .22), (N15 - 1, .15)])(f), y(f), cv([(0, 1.65), (30, 1.42), (N15 - 1, 1.62)])(f)), cv([(0, 27), (30, 30), (N15 - 1, 27)]), ab=9, inclina=cv([(0, -8), (26, 5), (N15 - 1, -3)]), foco=lambda f: V(.22, y(f), 1.5))
N16 = n_('t16')
@E.cena('t16', N16)
def t16(cache):
    """dia e noite passam correndo; a pilha de jornais cresce ao lado dele"""
    s = azul(.20, (0, 0, 1.5)); no = pal('t16', 'notícia'); A = terno('conde', (.18, 0, 0), 0); e = A.OLHO.z; L = PO.Lugar((.18, 0, 0), 0); D_ = 13; C = V(.18, -.42, e - .40); inc = 24
    a, b, c = K.luz('l_d', 'area', (-2.6, -2.2, 3.0), 1, (1, .93, .78), (.1, 0, 1.3), 1.0, reflete=False), K.luz('l_e', 'area', (2.6, -1.8, 2.6), 1, (1, .72, .46), (.1, 0, 1.3), .9, reflete=False), K.luz('l_n', 'area', (.4, -2.8, 2.6), 1, (.42, .58, 1), (.1, 0, 1.3), 1.4, reflete=False); fase = lambda f: (f / D_ * 2 * math.pi)
    K.energia(a, [(f, 300 * max(0, math.sin(fase(f) + .9)) ** 1.2) for f in range(N16)]); K.energia(b, [(f, 230 * max(0, math.sin(fase(f) - .5)) ** 1.2) for f in range(N16)]); K.energia(c, [(f, 26 + 70 * max(0, -math.sin(fase(f) + .2))) for f in range(N16)])
    mf, mv = K.foto('jornal_n', TX + 'jornal_nada.png', .85, .15), K.foto('jornal_m', TX + 'jornal.png', .85, .15); J = K.quadro('jornal_f', .50, .667, mf, curva=.010, n=16); J2 = K.quadro('jornal_d', .50, .667, mf, curva=-.012, n=16)
    troca = lambda f: math.sin(math.pi * min(1, max(0, ((f % D_) - (D_ - 5)) / 5)))                                          # a cada dia o jornal desce e volta (é outro)
    def onde(f): k = troca(f); return C + V(0, .03 * k, -.10 * k + .005 * math.sin(f * .3)), inc + 22 * k
    for f in range(N16): p, i = onde(f); K.anima(J, f, p, (-i, 0, 0)); K.anima(J2, f, p + V(0, .003, 0), (i, 0, 180))
    r = np.random.default_rng(4); X0 = V(-.62, .02, 0); q.caixa('banco', X0[:2] + (.19,), (.50, .40, .38), K.tx('stained_pine', 1.0, 'banco', .5), bisel=.012)
    for j in range(16):
        f0 = -99 if j < 2 else 4 + (j - 2) * (N16 - 12) / 14; z = .38 + .020 + j * .040; g = r.uniform(-9, 9); dx, dy = r.uniform(-.02, .02, 2); v = q.vazio(f'jp{j}'); o = q.caixa('jp', (0, 0, 0), (.36, .27, .036), K.cor('papel_j', (222, 212, 188), .9), bisel=.012, seg=2); tp = K.quadro('jpt', .335, .25, K.foto('jornal_dob', TX + 'jornal_dob.png', .85, .15), (0, 0, .0184), (-90, 0, 0)); o.parent = v; tp.parent = v
        for f in range(N16): h = quica(f, f0, 1.3, 7) if f0 > 0 else 0; vis = f >= f0 - 7; K.anima(v, f, (X0.x + dx, X0.y + dy, z + h) if vis else (0, 0, -20), (12 * min(1, h * 2), 8 * min(1, h * 2), g + 30 * min(1, h)))
    def pose(t): f = t * 30; k = troca(f); pose_pe(A, t, pos=(.18, 0), frente=4, cabeca=(17 + 5 * k - 9 * sm((f - no) / 8), 6 * math.sin(f * .45) * (1 - k), 5 * sm((f - no) / 8)), vivo=.6); p, i = onde(f); segura_jornal(A, L, t, p[:], 0, i)
    A.gravar(0, N16 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.4)), (no, x_(dentro=.6, sobe=.4)), (N16 - 1, x_(desce=.6, dentro=.4, mouth_corner_depressor=.4))]); A.estado(0, 0, 0); [A.olhar(f, C + V(.12 * math.sin(f * .45), .05, .15 - .02 * (f % D_))) for f in range(0, N16, 2)]; A.ligar()
    cam_(N16, cv([(0, V(-1.35, -1.75, 1.30)), (30, V(-.55, -2.35, 1.55)), (58, V(.85, -1.75, 1.75)), (N16 - 1, V(.45, -1.25, 1.62))]), cv([(0, V(-.22, 0, 1.0)), (32, V(-.12, 0, 1.12)), (N16 - 1, V(.10, -.1, 1.36))]), cv([(0, 31), (N16 - 1, 33)]), ab=10, inclina=cv([(0, 8), (36, -5), (N16 - 1, 5)]), foco=lambda f: V(.18, -.2, 1.4))
N17 = n_('t17')
@E.cena('t17', N17)
def t17(cache):
    """a manchete do dia: o pão subiu de preço"""
    s = azul(1.0, (0, -.3, 1.4)); J = K.quadro('jornal_f', .50, .667, K.foto('jornal_n', TX + 'jornal_nada.png', .85, .15), curva=.014, n=16); C = V(0, 0, 1.4); [K.anima(J, f, C, (-6, 4 * math.sin(f * .3), lerp(-150, 0, sm((f + 3) / 9)))) for f in range(N17)]; cam_(N17, cv([(0, C + V(-.25, -.80, -.12)), (N17 - 1, C + V(.03, -.36, .17))]), cv([(0, C), (N17 - 1, C + V(0, 0, .17))]), cv([(0, 34), (N17 - 1, 30)]), ab=11, inclina=cv([(0, 14), (N17 - 1, 3)]))
N18 = n_('t18')
@E.cena('t18', N18)
def t18(cache):
    """o comprador na frente da sucata: olha para os lados e esconde o rosto na mão"""
    s = azul(1.1, (0, -.2, 1.4)); sucata((.2, 1.9, 0), 60, 5); A = terno('comprador', (0, 0, 0), 0); e = A.OLHO.z; ve, co = pal('t18', 'vergonha'), pal('t18', 'contar'); K.luz('l_r', 'area', (-.8, -1.6, e + .3), 16, (1, .94, .86), (0, -.05, e - .06), .6, reflete=False); MP = dict(index=(14, 12, 8), middle=(12, 12, 8), ring=(16, 14, 8), pinky=(22, 18, 10), polegar=.25)
    def cab(f): k = sm((f - ve + 4) / 9); return (5 + 19 * k, (24 * math.sin(f * .24)) * (1 - k) + 7 * math.sin(f * .55) * k, 0), k
    def pose(t):
        f = t * 30; c, k = cab(f); pose_pe(A, t, pos=(0, 0), frente=4 + 8 * k, cabeca=c, vivo=.8); [A.solto(l, abre=13, frente=6, dobra=24, afasta=6) for l in 'lr']; Ma = A.M.copy(); from cenas_b import ponto_c; alvo = np.array(ponto_c(A, V(.004, A.OLHO.y - .052, e - .004))); i = A.ix['head']; Rh = A.M[i][:3, :3] @ np.linalg.inv(A.R0[i][:3, :3]); up, fr = Rh @ np.array([0, 0, 1.]), Rh @ np.array([0, -1., 0]); d = un(np.array([.42, 0, 0]) + up * .90 + fr * .10); m_ = alvo - d * .10
        for _ in range(4): A.M = Ma.copy(); A.braco('r', m_, un(np.array([-.8, -.1, -.6])), d, -fr, pose=MP, ombro=8); c_ = (A.P('middle_01_r') + A.P('ring_01_r')) / 2; m_ = m_ + (alvo - c_)
        A.M = mistura(A, Ma, A.M, sm((f - ve + 5) / 9))
    A.gravar(0, N18 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(dentro=.7, sobe=.3)), (ve - 4, x_(dentro=1, sobe=.3, mouth_corner_depressor=.5)), (ve + 4, x_(dentro=1, fecha=.9, mouth_corner_depressor=.8, mouth_retraction=.3)), (N18 - 1, x_(dentro=1, fecha=1, mouth_corner_depressor=.9))]); A.estado(0, .3, 0); [A.olhar(f, V(1.4 * math.sin(f * .24 + .5), -1.6, 1.5) if f < ve - 3 else V(0, -.8, .9)) for f in range(0, N18, 3)]; A.ligar()
    cam_(N18, cv([(0, V(.85, -1.65, e + .05)), (30, V(.15, -1.35, e - .05)), (N18 - 1, V(-.42, -1.05, e - .12))]), cv([(0, V(0, 0, e - .16)), (N18 - 1, V(-.02, -.10, e - .12))]), 40, ab=9, inclina=cv([(0, -6), (N18 - 1, 7)]), foco=lambda f: V(0, -.1, e))
N19 = n_('t19')
@E.cena('t19', N19)
def t19(cache):
    """sobrancelha para cima: ele teve uma ideia"""
    s = paris(torre_x=26, torre_y=170); A = terno('conde', (0, 0, 0), 0); e = A.OLHO.z; sa = pal('t19', 'sabe'); K.luz('l_r', 'area', (.8, -1.5, e + .2), 30, (1, .95, .88), (0, -.05, e - .06), .7, reflete=False); em_pe(A, N19, lambda t: (4 - 3 * sm((t * 30 - 5) / 8), -14 + 20 * sm((t * 30 - 5) / 8), 7 * sm((t * 30 - 5) / 8))); caras(A, [(0, x_(desce=.3)), (5, x_(desce=.3)), (12, {**x_(abre=.2, mouth_corner_puller=.9), 'eyebrows_left_up': 1.0, 'eyebrows_right_down': .4}), (N19 - 1, {**x_(abre=.2, mouth_corner_puller=1.2), 'eyebrows_left_up': 1.1, 'eyebrows_right_down': .5})]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(.9, -2, 1.7)), (6, V(0, -2.2, 1.68)), (N19 - 1, V(0, -2.2, 1.68)))]; A.ligar(); cam_(N19, cv([(0, V(-.35, -1.45, e - .16)), (N19 - 1, V(-.06, -.62, e - .05))]), cv([(0, V(.05, 0, e - .08)), (N19 - 1, V(0, 0, e - .05))]), 36, ab=9, inclina=cv([(0, -9), (N19 - 1, 4)]), foco=lambda f: V(0, -.09, e))
