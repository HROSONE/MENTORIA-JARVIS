"""Do cacho na mala até a tampa bater (m01 a m07)"""
from base import *
n_ = lambda c: LI[c]['n']
def leva_cacho(A, c, ab=.25, cot=(0, .5, -.7)):
    """as duas mãos por baixo do cacho deitado (eixo em X)"""
    for l, sx in (('l', 1), ('r', -1)): A.braco(l, np.array([c[0] + sx * (ab + .04), c[1] + .115, c[2] - .165]), un(np.array([sx * .9, .35, -.7])), un(np.array([-sx * .45, -1, .12])), un(np.array([-sx * .35, .1, 1])), dict(index=(12, 16, 10), middle=(12, 16, 10), ring=(13, 17, 10), pinky=(15, 18, 10), polegar=.15), 4)
N1 = n_('m01')
@E.cena('m01', N1)
def m01(cache):
    """de dentro da mala: a penca entra enorme na tela; lá atrás, o macaco já está de olho"""
    s = sitio(); A = homem_((0, 2.62, 0), 0); c = carro(76); lampada_mala(7); B = cacho(.64, (0, 0, 0), (0, 90, 0)); fim = N3(.0, 1.90, .80); Bc = cv([(0, N3(.02, 2.36, 1.12)), (9, N3(.0, 2.20, 1.02)), (19, N3(.0, 1.97, .86)), (23, fim), (N1 - 1, fim)]); mao = cv([(0, N3(.02, 2.36, 1.12)), (9, N3(.0, 2.20, 1.02)), (19, N3(.0, 1.99, .87)), (24, N3(0, 2.05, .88)), (33, N3(0, 2.34, 1.0)), (N1 - 1, N3(0, 2.42, .98))]); fr = cv([(0, 12), (9, 20), (20, 38), (26, 34), (36, 12), (N1 - 1, 8)])
    for f in range(N1): b = Bc(f); q_ = math.exp(-max(0, f - 21) * .35) * math.sin(max(0, f - 21) * 1.1) * .02 * (f > 21); K.anima(B, f, (b[0], b[1], b[2] + q_), (12 * math.exp(-f / 9), 90, 8))
    def pose(t): f = t * 30; pose_pe(A, t, pos=(0, 2.68), giro=0, frente=fr(f), cabeca=(-fr(f) * .55 + 6, 0, 0), vivo=.6); A.solto('l'); A.solto('r'); leva_cacho(A, mao(f), .20 + .10 * sm((f - 20) / 6))
    A.gravar(0, N1 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.4, mouth_corner_puller=.7)), (22, x_(sobe=.5, mouth_corner_puller=.9)), (N1 - 1, x_(sobe=.6, mouth_corner_puller=1.0))]); A.estado(0, 0, 0); A.olhar(0, V(0, 1.6, .8)); A.olhar(24, V(0, 1.6, .8)); A.olhar(34, V(-.1, 0, 1.2)); A.ligar(); m = Macaco(); toco(XM, YC + .33, .40); m.anima(N1, lambda t, f: espia(m, t))
    K.luz('l_ros', 'area', (-.45, 1.75, 1.05), 11, (1, .95, .88), (0, 2.6, 1.45), .35, reflete=False); cam_(N1, cv([(0, V(-.24, 1.60, .93)), (20, V(-.33, 1.36, .97)), (N1 - 1, V(-.30, 1.50, 1.00))]), cv([(0, V(.03, 2.5, 1.12)), (20, V(.03, 2.4, .96)), (N1 - 1, V(.32, 3.4, 1.06))]), cv([(0, 23), (N1 - 1, 25)]), ab=11, inclina=cv([(0, -7), (N1 - 1, 3)]))
N2 = n_('m02')
@E.cena('m02', N2)
def m02(cache):
    """cara do macaco entre as travessas: a boca abre, os olhos arregalam"""
    s = sitio(); m = Macaco(); toco(XM, YC + .33, .40); m.anima(N2, lambda t, f: espia(m, t, sobe=.03 * sm((f - 3) / 7), olho=(XM - .5, 3, .80), boca=.65 * sm((f - 4) / 6), arreg=1.1, sorri=.3)); K.luz('l_m', 'area', (XM - .7, 5.3, 1.3), 14, (1, .94, .84), (XM, 6.8, .8), .6, reflete=False)
    cam_(N2, cv([(0, V(XM - .50, 5.55, .96)), (N2 - 1, V(XM - .16, 6.12, .90))]), lambda f: V(XM, 6.75, .86), cv([(0, 46), (N2 - 1, 52)]), ab=10, inclina=cv([(0, 5), (N2 - 1, -4)]))
N3_ = n_('m03')
@E.cena('m03', N3_)
def m03(cache):
    """por cima do ombro dele: o homem ajeita a penca; ele vira para a câmera, lambe os beiços e volta a olhar"""
    s = sitio(); A = homem_((.42, 2.86, 0), 12); c = carro(76); lampada_mala(7); cacho(.64, (-.08, 1.92, .80), (0, 90, 8))
    def pose(t): f = t * 30; pose_pe(A, t, pos=(.42, 2.84), giro=14, frente=20 + 3 * math.sin(f * .2), cabeca=(4, 0, 0), vivo=.7); [A.braco(l, np.array([.20 + sx * .17 + .03 * math.sin(f * .35 + sx), 2.24, .98 + .03 * math.sin(f * .4 + sx * 2)]), un(np.array([sx * .9, .4, -.7])), un(np.array([-.15 * sx, -1, -.25])), un(np.array([-sx * .5, 0, -1])), 'solta', 4) for l, sx in (('l', 1), ('r', -1))]
    A.gravar(0, N3_ - 1, pose, pre=0, segura=0); A.estado(0, 0, 0); A.olhar(0, V(0, 1.9, .8)); A.ligar(); m = Macaco(); toco(XM, YC + .33, .40); v_ = cv([(0, 0), (12, 0), (19, 1), (30, 1), (37, 0), (N3_ - 1, 0)])
    C = cv([(0, V(XM + .50, 7.62, 1.16)), (N3_ - 1, V(XM + .32, 7.36, 1.05))]); m.anima(N3_, lambda t, f: espia(m, t, olho=tuple(N3(0, 2.3, 1.0) * (1 - v_(f)) + (N3(XM + 1.3, 7.05, 1.0)) * v_(f)), boca=.45 * max(0, math.sin(f * .9)) * v_(f), sorri=v_(f), arreg=.8, sobe=.02 * sm((f - 38) / 5), giro=30 * v_(f)))
    cam_(N3_, C, cv([(0, V(.85, 3.5, .52)), (N3_ - 1, V(.72, 3.5, .60))]), cv([(0, 34), (N3_ - 1, 40)]), ab=11, inclina=cv([(0, -5), (N3_ - 1, 4)]), foco=cv([(0, V(0, 2.6, 1)), (12, V(0, 2.6, 1)), (19, V(XM, 6.8, .85)), (31, V(XM, 6.8, .85)), (38, V(0, 2.6, 1)), (N3_ - 1, V(0, 2.6, 1))]))
def mapa(nome='mapa'): v = q.vazio(nome); m = K.foto('mapa_m', TX + 'mapa.png', .75, .2); [(lambda o: (setattr(o, 'parent', v), setattr(o, 'rotation_euler', (0, 0, rad(12 * x))), setattr(o, 'location', (x * .105, 0, 0))))(K.quadro(f'mp{x}', .21, .30, m if x < 0 else (D.materials.get('mapa_m2') or K.foto('mapa_m2', TX + 'mapa2.png', .75, .2)))) for x in (-1, 1)]; return v
N4 = n_('m04')
@E.cena('m04', N4)
def m04(cache):
    """o turista perdido chega acenando; o homem larga a mala aberta e vai"""
    s = sitio(); T = turista_((3.0, -.9, 0), 160); c = carro(76); cacho(.64, (0, 1.92, .80), (0, 90, 8)); g = 158; DR = N3(math.sin(rad(g)), -math.cos(rad(g)), 0); M_ = mapa()
    def pt(t):
        f = t * 30; anda_(T, t, [(3.55, -2.3, 0), (2.75, -.35, 0)], vel=1.5, passo=.62, frente=5, cabeca=(-2, 6 * math.sin(t * 3), 4 * math.sin(t * 4)), bracos=False); w = 1.0; o = T.P('upperarm_r'); T.braco('r', o + DR * .16 + N3(-DR[1], DR[0], 0) * -(.24 + .07 * math.sin(t * 13)) + N3(0, 0, .36), un(N3(-DR[1], DR[0], 0) * -.9 + N3(0, 0, -.6)), un(N3(-DR[1], DR[0], 0) * -(.35 * math.sin(t * 13 + .5)) + N3(0, 0, 1)), DR, dict(index=(3, 5, 3), middle=(2, 4, 3), ring=(4, 6, 4), pinky=(6, 8, 5), polegar=.05, leque=6), 5)
        o = T.P('upperarm_l'); T.braco('l', o + DR * .30 + N3(0, 0, -.18), un(N3(-DR[1], DR[0], 0) * .8 + N3(0, 0, -.8)), un(DR * .7 + N3(-DR[1], DR[0], 0) * -.5 + N3(0, 0, .3)), un(N3(-DR[1], DR[0], 0) * -1 + N3(0, 0, .3)), PO.PAPEL, 4)
    T.gravar(0, N4 - 1, pt, pre=0, segura=0); caras(T, [(0, x_(sobe=.9, dentro=.4, mouth_open=.35, mouth_corner_puller=.8)), (12, x_(sobe=1, dentro=.5, mouth_open=.7, mouth_corner_puller=.7)), (20, x_(sobe=.8, mouth_open=.2, mouth_corner_puller=1)), (30, x_(sobe=1, dentro=.4, mouth_open=.6, mouth_corner_puller=.8)), (N4 - 1, x_(sobe=.8, mouth_open=.15, mouth_corner_puller=1.1))]); T.estado(0, 0, 0); T.olhar(0, V(1.2, 3.4, 1.6)); T.ligar(); H = homem_((1.2, 2.9, 0), 160); H.gravar(0, N4 - 1, lambda t: anda_(H, t, [(.55, 3.05, 0), (1.25, 2.35, 0), (1.95, 1.0, 0)], vel=1.25, passo=.62, frente=5, t0=.30), pre=0, segura=0); H.ligar(); segundo(H, 'hom')
    for f in range(N4): bpy.context.scene.frame_set(f); a = np.array(T.arm.matrix_world @ T.arm.pose.bones['thumb_03_l'].tail); K.anima(M_, f, tuple(a + N3(0, 0, .10) + DR * .01), (14, -6, g))
    K.linear(M_); K.luz('l_t', 'area', (1.9, 1.2, 1.9), 60, (1, .93, .82), (2.9, -.6, 1.5), .9, reflete=False)
    cam_(N4, cv([(0, V(2.75, -.15, 1.40)), (15, V(2.15, 1.35, 1.52)), (N4 - 1, V(1.75, 3.55, 1.72))]), cv([(0, V(3.42, -2.2, 1.42)), (N4 - 1, V(2.15, -.6, 1.12))]), cv([(0, 32), (N4 - 1, 31)]), ab=9, inclina=cv([(0, 6), (N4 - 1, -4)]))
N5 = n_('m05')
@E.cena('m05', N5)
def m05(cache):
    """o homem aponta o caminho no mapa; atrás dos dois, o macaco passa correndo"""
    s = sitio(); A = homem_((1.62, -1.75, 0), 72); c = carro(76); lampada_mala(7); cacho(.64, (0, 1.92, .80), (0, 90, 8)); M_ = mapa(); PM = N3(2.28, -2.08, 1.22); g = 72; F = N3(math.sin(rad(g)), -math.cos(rad(g)), 0); L_ = N3(math.cos(rad(g)), math.sin(rad(g)), 0); ap = cv([(0, .15), (8, 1), (18, 1), (24, .4), (30, 1), (N5 - 1, .8)])
    def pose(t):
        f = t * 30; pose_pe(A, t, pos=(1.62, -1.75), giro=g, frente=6, cabeca=(10 - 14 * ap(f), -4, 3 * math.sin(t * 5)), vivo=.8); o = A.P('upperarm_r'); k = ap(f); d = un(F * .75 - L_ * .75 + N3(0, 0, .12)); A.braco('r', o + (F * .26 - L_ * .10 + N3(0, 0, -.12)) * (1 - k) + d * .50 * k, un(-L_ * .7 + N3(0, 0, -.8)), un(d * k + (F * .8 + L_ * .5) * (1 - k)), un(N3(0, 0, -1) * .5 + L_ * .9), dict(index=(0, 2, 1), middle=(66, 88, 40), ring=(70, 90, 42), pinky=(72, 90, 42), polegar=.8), 4)
        c_ = PM - L_ * -.0 + N3(0, 0, -.12) - F * .10; A.braco('l', c_ + L_ * .10 - F * .10, un(L_ * .8 + N3(0, 0, -.8)), un(F * .8 - L_ * .35 + N3(0, 0, .3)), un(-L_ * .9 + N3(0, 0, .4)), PO.PAPEL, 4)
    A.gravar(0, N5 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.5, mouth_open=.2, mouth_corner_puller=.4)), (8, x_(sobe=.8, mouth_open=.55, mouth_corner_puller=.3)), (15, x_(sobe=.5, mouth_open=.15, mouth_corner_puller=.6)), (22, x_(sobe=.8, mouth_open=.5, mouth_corner_puller=.3)), (N5 - 1, x_(sobe=.6, mouth_open=.25, mouth_corner_puller=.7))]); A.estado(0, 0, 0); A.olhar(0, V(2.7, -2.1, 1.5)); A.olhar(12, V(1.6, -9, 1.6)); A.olhar(24, V(2.8, -2.1, 1.6)); A.ligar(); T = turista_((2.86, -2.12, 0), -105)
    T.gravar(0, N5 - 1, lambda t: (pose_pe(T, t, pos=(2.86, -2.12), giro=-105, frente=8, cabeca=(12 + 5 * math.sin(t * 6), 0, 4), vivo=.8), [T.solto(l, abre=14, frente=10, dobra=62, afasta=6) for l in 'lr']), pre=0, segura=0); T.ligar(); segundo(T, 'tur')
    for f in range(N5): bpy.context.scene.frame_set(f); a = np.array(A.arm.matrix_world @ A.arm.pose.bones['thumb_03_l'].tail); K.anima(M_, f, tuple(a + N3(0, 0, .09) - L_ * .10 + F * .01), (-38, 0, g + 12))
    K.linear(M_); m = Macaco()
    def pm(t, f): u = min(1, f / (N5 - 3)); x, y = 2.55 - 1.25 * u, 5.7 - 2.1 * u; m.poe(m.amostra('RUN_FORWARD', t * 1.35), pos=(x, y, .02), giro=-44); m.rabo(t, 16)
    m.anima(N5, pm); K.luz('l_h', 'area', (3.4, -4.6, 2.1), 70, (1, .93, .82), (1.8, -1.8, 1.4), .9, reflete=False)
    # do peito para cima (pedido do dono): por cima do ombro do turista, e a lente chicoteia até o macaco
    cam_(N5, cv([(0, V(3.34, -2.80, 1.74)), (20, V(3.22, -2.85, 1.76)), (28, V(2.46, -3.20, 1.98)), (N5 - 1, V(2.42, -3.15, 2.10))]), cv([(0, V(1.74, -1.78, 1.73)), (20, V(1.72, -1.70, 1.72)), (28, V(1.60, 4.05, .46)), (N5 - 1, V(1.36, 3.6, .46))]), cv([(0, 88), (20, 96), (28, 128), (N5 - 1, 150)]), ab=11, inclina=cv([(0, 4), (N5 - 1, -3)]))
N6 = n_('m06')
@E.cena('m06', N6)
def m06(cache):
    """câmera rente ao chão correndo atrás dele até a mala aberta"""
    s = sitio(); c = carro(76); lampada_mala(9); cacho(.64, (0, 1.92, .80), (0, 90, 8)); m = Macaco(); Y = cv([(0, 6.0), (N6 - 1, 3.25)]); X = cv([(0, .75), (N6 - 1, .08)])
    m.anima(N6, lambda t, f: (m.poe(m.amostra('RUN_FORWARD', t * 1.45), pos=(X(f), Y(f), .02), giro=-14), m.olha((0, 1.5, 1.1), .7), m.rosto(boca=.4, sorri=.6), m.rabo(t, 18))); poeira(N6, lambda f: (X(f), Y(f) + .22, .03))
    cam_(N6, lambda f: V(X(f) + lerp(1.05, .42, f / N6), Y(f) + lerp(.35, 1.35, f / N6), lerp(.26, .52, f / N6)), lambda f: V(X(f) * lerp(1, .3, f / N6), Y(f) - lerp(.15, 1.0, f / N6), lerp(.30, .72, f / N6)), cv([(0, 26), (N6 - 1, 24)]), ab=9, inclina=cv([(0, 10), (N6 - 1, -5)]))
def poeira(N, onde, f0=0, k=.16, sig=2.4, **o):
    sys.path.append(AQ + '/../../biblioteca3d/raio'); from fumaca import fumaca; fumaca(N, onde, (0, 0), n=20, f0=f0, dura=o.pop('dura', 14), k=k, vento=(0, .004), bufa=.5, sig=sig, albedo=o.pop('albedo', (.92, .80, .64)), sub=.25, **o)
N7 = n_('m07')
def tampa_m07(f): return float(np.interp(f, [0, 7, 9, 12, 15, 17, 18, 19, 21, N7], [76, 76, 74, 58, 26, 0, 2.2, 0, 0, 0]))
def borda(a):
    """ponto de dentro da beirada da tampa (mundo) e a direção da tampa quando ela está a a graus"""
    c, s_ = math.cos(rad(a)), math.sin(rad(a)); R = lambda y, z: N3(0, 1.56 + y * c - z * s_, 1.365 + y * s_ + z * c); p = R(.655, -.70); return p, un(p - N3(0, 1.56, 1.365))
@E.cena('m07', N7)
def m07(cache):
    """pula, agarra a tampa, a tampa não aguenta e fecha com ele dentro"""
    s = sitio(); c = carro(76); lampada_mala(9); cacho(.60, (-.27, 1.62, .78), (0, 90, 80)); m = Macaco(); [K.anima(c['mala'], f, None, (tampa_m07(f), 0, 0)) for f in range(N7)]; K.linear(c['mala']); [K.anima(c['O']['carro'], f, tuple(V(*c0) + V(0, 0, -.030 * math.exp(-max(0, f - 17) * .30) * math.cos(max(0, f - 17) * 1.0) * (f >= 17)))) for c0 in (tuple(c['O']['carro'].location),) for f in range(N7)]
    PB = cv([(0, N3(.05, 3.55, .02)), (4, N3(.03, 3.05, .55)), (7, N3(0, 2.62, 1.06))])
    def pose(t, f):
        p, d = borda(tampa_m07(f)); tr = sm((f - 9) / 5); 
        if f < 7: b = PB(f); m.poe(m.mistura(m.amostra('RUN_FORWARD', .2), m.amostra('JUMP_FORWARD', .62), sm(f / 3)), pos=tuple(b), giro=0, incl=20 + 40 * sm(f / 5), quadril=True)
        else:
            ba = 10 * math.sin((f - 7) * .7) * (1 - tr); b = N3(0, p[1] + .02 - .10 * tr, p[2] - .72); b = b * (1 - tr) + N3(-.02, 1.63, .68) * tr; m.poe(m.mistura(m.amostra('JUMP_FORWARD', .62), m.amostra('SITTING_IDLE', .5), tr), pos=tuple(b), giro=180 * sm((f - 11) / 5), incl=(62 + ba) * (1 - tr), quadril=True)
        k = sm((f - 3) / 4) * (1 - sm((f - 11) / 2))
        if k > 0: M0 = m.M.copy(); [m.cabo(l, p + N3(sx * .11, 0, 0), (-sx, 0, 0), -np.cross(N3(1, 0, 0), d) * -1, (sx * .8, .6, -.4), .85, .016) for l, sx in (('L', 1), ('R', -1))]; m.M = M0 * (1 - k) + m.M * k if k < 1 else m.M
        if f >= 16: m.olha((0, 4.5, 1.1), 1); [m.mao(l, N3(sx * .15, 1.905, 1.07), (sx, 0, -.6), (0, .15, 1), (0, 1, 0), 0) for l, sx in (('L', -1), ('R', 1))]
        m.rosto(boca=.8 if 7 <= f < 16 else .3, arregala=1.2); m.rabo(t, 14)
    K.luz('l_vid', 'area', (.05, 2.02, .72), 5, (1, .96, .9), (0, 1.75, 1.05), .25, reflete=False); m.anima(N7, pose); poeira(N7, lambda f: (.6 * math.sin(f * 2.4), 2.45, .10 if f >= 17 else -9), f0=17, k=.12, sig=1.4)
    cam_(N7, cv([(0, V(1.9, 4.75, .85)), (9, V(1.45, 4.55, 1.25)), (17, V(.55, 4.15, 1.25)), (N7 - 1, V(.22, 3.42, 1.18))]), cv([(0, V(.15, 2.6, .85)), (7, V(.05, 2.45, 1.30)), (17, V(0, 2.2, 1.0)), (N7 - 1, V(0, 2.1, 1.10))]), cv([(0, 33), (9, 42), (17, 45), (N7 - 1, 52)]), ab=10, inclina=lambda f: cv([(0, -6), (N7 - 1, 0)])(f) + 2.2 * math.exp(-max(0, f - 17) * .35) * math.sin(max(0, f - 17) * 1.9) * (f >= 17))
