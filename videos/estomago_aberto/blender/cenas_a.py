"""e1 (o buraco), e2 (o olho do médico visto de dentro), e3 (1822), e7 e e8 (sobreviveu; o curativo cai)"""
from base import *
import cenarios as K, quarto as q
N1 = n_('e1'); CAM1 = lambda C, Nn: (C + Nn * .125 + V(-.004, 0, .004), C)                      # primeiro e último quadro do vídeo
def loja_azul(f=1.0): s = estudio(14, 7); luzes(V(0, 0, 1.45), f, (.5, -1)); letreiro((-2.6, 6.94, 4.1), 0, 3.4); return s
def ele(N, cab=None, vivo=.7, br=None, **k): A = canoeiro(**k); luz_furo(A) if not k.get('camisa') and k.get('furo', True) else None; em_pe(A, N, cab or (lambda t: (0, 0, 0)), vivo=vivo, br=br); return A
def bracos_vivos(A, abre=17):
    v = A.vivo
    def f(t): [A.solto(l, abre=abre + 1.6 * v(7 + k, t), frente=5 + 2 * v(9 + k, t), dobra=26 + 3 * v(5 + k, t * .8), afasta=9) for k, l in enumerate('lr')]
    return f
@E.cena('e1', N1)
def e1(cache):
    """colado no buraco; a câmera recua num arco e mostra que é a barriga de um homem, que olha para baixo e depois para nós"""
    s = loja_azul(); A = canoeiro(); luz_furo(A); ho = pal('e1', 'homem'); ba = pal('e1', 'barriga'); C, Nn = A.furo[:2]
    c0, a0 = CAM1(C, Nn); cp = cv([(0, c0), (4, c0), (20, C + Nn * .62 + V(.10, 0, .12)), (38, V(.38, -1.02, 1.36)), (N1 - 1, V(.20, -1.14, 1.40))]); ca = cv([(0, a0), (4, a0), (22, V(.045, -.05, 1.24)), (40, V(.012, -.03, 1.325)), (N1 - 1, V(.005, -.03, 1.335))])
    em_pe(A, N1, lambda t: (22 - 24 * sm((t * 30 - 24) / 12), 8 - 4 * sm((t * 30 - 24) / 12), 0), frente=lambda t: 5 - 3 * sm((t * 30 - 24) / 12), br=bracos_vivos(A)); caras(A, [(0, x_(sobe=.1, dentro=.3)), (26, x_(sobe=.1, dentro=.3)), (36, x_(sobe=.55, dentro=.5, mouth_corner_puller=.25)), (N1 - 1, x_(sobe=.5, dentro=.4, mouth_corner_puller=.3))]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(.06, -.5, 1.0)), (26, V(.06, -.5, 1.0)), (33, V(.25, -1.6, 1.5)), (N1 - 1, V(.22, -1.6, 1.5)))]; A.ligar(); cam_(N1, cp, ca, cv([(0, 45), (N1 - 1, 40)]), ab=9, inclina=cv([(0, -9), (30, 3), (N1 - 1, 0)]), foco=lambda f: Vector(ca(f)) + V(0, -.07 * sm((f - 8) / 14), 0))
N2 = n_('e2')
@E.cena('e2', N2)
def e2(cache):
    """de dentro do estômago: comida na frente, e o olho do médico enche o buraco"""
    s = estudio(14, 7); estomago_dentro(); luzes_dentro(.85); ol, co = pal('e2', 'olhava'), pal('e2', 'comida'); K.luz('l_med', 'area', (.35, -.42, HF + .30), 15, (1, .95, .88), (0, -.16, HF), .35); A = doutor((.032, 0, HF - 1.718), 180); yb = cv([(0, .62), (ol - 4, .36), (ol + 8, .205), (N2 - 1, .185)])
    def pose(t): f = t * 30; pose_pe(A, t, pos=(.032 + .006 * A.vivo(1, t), -yb(f) - 0), giro=180, frente=0, cabeca=(0, 5 * math.sin(t * 2.2), 7 * math.sin(t * 1.6)), vivo=.4)
    A.gravar(0, N2 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(desce=.3, aperta=.2)), (ol, x_(sobe=.4, abre=.3)), (ol + 12, x_(sobe=.7, abre=.6)), (ol + 17, x_(fecha=1)), (ol + 21, x_(sobe=.7, abre=.7)), (N2 - 1, x_(sobe=.8, abre=.7))]); A.estado(0, 0, .1); [A.olhar(f, p) for f, p in ((0, V(0, .1, HF)), (ol + 12, V(0, .15, HF)), (co, V(.01, .08, HF - .05)), (co + 8, V(-.03, .10, HF - .06)), (N2 - 1, V(.02, .10, HF - .04)))]; A.ligar()
    L = [(carne(.016), (-.024, .062, -.045), 1), (pao(.018), (.030, .072, -.045), 2), (repolho(.022), (.004, .100, -.040), 3), (ovo(.011), (-.045, .095, -.047), 4), (cenoura(.018), (.048, .110, -.044), 5)]
    for o, p, k in L:
        for f in range(N2): t = f / 30; anima_(o, f, (p[0] + .003 * math.sin(t * 2 + k), p[1] + .002 * math.sin(t * 1.7 + k), HF + p[2] + .0025 * math.sin(t * 3 + k * 2)), (20 * k + 8 * math.sin(t * 1.8 + k), 35 * k + 8 * math.sin(t * 2.1 + k), 60 * k + 6 * t))
    o = pao(.013, 9)
    for f in range(N2): u = f - (co - 10); z = .108 - .5 * 9.8 * (max(0, u) / 30) ** 2 * .45; zf = -.047 + .006 * math.exp(-max(0, u - 12) / 5) * math.cos(max(0, u - 12) * .9); anima_(o, f, (-.004, .078, HF + max(z, zf)) if u >= 0 else (0, .1, HF - 30), (f * 11 if z > zf else 100 + 3 * f, 40, 20))
    cam_(N2, cv([(0, V(.030, .168, HF + .030)), (ol, V(.012, .150, HF + .012)), (N2 - 1, V(-.030, .128, HF + .004))]), cv([(0, V(0, 0, HF - .012)), (N2 - 1, V(.002, 0, HF - .012))]), cv([(0, 26), (N2 - 1, 29)]), ab=16, inclina=cv([(0, 8), (N2 - 1, -6)]), foco=lambda f: V(0, -.03, HF))
N3 = n_('e3')
def madeira(n='madeira', e=1.0, rug=.6): return D.materials.get(n) or K.tx('stained_pine', e, n, rug)
@E.cena('e3', N3)
def e3(cache):
    """1822 em madeira cai no estúdio, número por número; a câmera entra pelo furo do 8"""
    s = estudio(14, 7); luzes(V(0, 0, 1.0), 2.4, (.5, -1)); K.luz('l_n', 'area', (-2.2, -2.6, 3.2), 200, (1, .93, .82), (0, 0, .7), 1.2); m = K.tx('stained_pine', .9, 'num', .55); h = 1.5; X = -1.05; G = []
    for k, c in enumerate('1822'): o, w = solta_no(c, h, m, f'num{k}', .34); G.append([o, X + w / 2, w]); X += w + .07
    cen = (G[0][1] - G[0][2] / 2 + X - .07) / 2; p8 = V(G[1][1] - cen, 0, h * .272)
    for k, (o, x, w) in enumerate(G):
        for f in range(N3): f0 = 6 + 5 * k; z = quica(f, f0, 2.6, 7); u = f - f0; anima_(o, f, (x - cen, 0, z), (0, (5 * math.exp(-u / 4) * math.cos(u * 1.1) * (-1) ** k) if u >= 0 else 9 * (-1) ** k, 0))
    r = np.random.default_rng(2); po = K.cor('poeira_m', (236, 226, 206), .9); n = 420; k = r.integers(0, 4, n); a = r.uniform(0, 6.28, n); ve = r.uniform(.5, 1.9, n); vz = r.uniform(.2, 1.0, n); X0 = np.array([g[1] - cen for g in G]); L0 = np.array([g[2] for g in G]); sx = r.uniform(-.5, .5, n)
    def onde(f): u = (f - (6 + 5 * k)) / 30; p = np.stack([X0[k] + sx * L0[k] + np.cos(a) * ve * (1 - np.exp(-2.6 * u)) * .55, np.sin(a) * ve * (1 - np.exp(-2.6 * u)) * .55, np.maximum(.004, vz * u - 2.2 * u * u)], 1); p[(u < 0) | (u > .9)] = np.nan; return p
    particulas('po', n, po, onde, .007, 5)
    cam_(N3, cv([(0, V(-1.3, -3.0, .35)), (20, V(-.30, -4.2, .85)), (28, V(-.10, -3.9, .80)), (36, V(p8.x, -1.9, p8.z + .02)), (N3 - 1, V(p8.x, .02, p8.z))]), cv([(0, V(-.25, 0, 1.0)), (22, V(0, 0, .74)), (34, V(p8.x, 0, p8.z)), (N3 - 1, V(p8.x, 1.0, p8.z))]), cv([(0, 30), (26, 34), (N3 - 1, 26)]), ab=9, inclina=cv([(0, 10), (24, 0), (36, 0), (N3 - 1, -10)]), foco=lambda f: V(0 if f < 26 else p8.x, 0 if f < 34 else .6, .7))
def curativo(A): m = K.cor('gaze', (240, 236, 224), .9); return cinta(A, 1.075, 1.215, .008, m, 'curativo', dobra=.0022, k=15, inclina=.006)
N7 = n_('e7')
@E.cena('e7', N7)
def e7(cache):
    """o rosto: olhos abrem, respira, sorri"""
    s = loja_azul(); so = pal('e7', 'sobreviveu'); A = ele(N7, lambda t: (16 - 18 * sm((t * 30 - 2) / 9), -6 + 8 * sm(t * 1.3), 4 - 4 * sm(t * 2)), vivo=.8, furo=False); curativo(A); caras(A, [(0, x_(fecha=1, dentro=.4)), (3, x_(fecha=1, dentro=.4)), (8, x_(sobe=.9, abre=.9, mouth_open=.32)), (14, x_(sobe=.7, abre=.6, mouth_open=.22)), (N7 - 1, x_(sobe=.4, abre=.2, mouth_corner_puller=.75, mouth_open=.10))]); A.estado(0, 0, 0); A.olhar(0, V(.1, -2.4, 1.62)); A.ligar(); cam_(N7, cv([(0, V(-.62, -.80, 1.58)), (N7 - 1, V(-.18, -.70, 1.62))]), cv([(0, V(0, -.05, 1.535)), (N7 - 1, V(.0, -.06, 1.565))]), 50, ab=10, inclina=cv([(0, -10), (N7 - 1, 2)]), foco=lambda f: V(0, -.12, 1.65))
N8 = n_('e8')
@E.cena('e8', N8)
def e8(cache):
    """o curativo afrouxa e cai: o buraco continua lá. Folhas do calendário passam voando"""
    s = loja_azul(); bu = pal('e8', 'buraco'); A = ele(N8, lambda t: (4 + 20 * sm((t * 30 - bu + 2) / 9), 6 * sm((t * 30 - bu) / 9), 0), vivo=.7, br=None); em_pe(A, N8, lambda t: (4 + 20 * sm((t * 30 - bu + 2) / 9), 6 * sm((t * 30 - bu) / 9), 0), frente=3, br=bracos_vivos(A, 30)); c = cinta(A, 1.075, 1.215, .010, K.cor('gaze', (240, 236, 224), .9), 'curativo', dobra=.0022, k=15, prende=False); c['viva'] = 1; P0 = np.array([v.co[:] for v in c.data.vertices]); n = 160; q0 = bu - 3
    [c.modifiers.remove(x) for x in list(c.modifiers)]; ang = np.arctan2(P0[:, 0], -(P0[:, 1] - .01)); hz = P0[:, 2] - 1.145
    def pano(f):
        u = max(0, f - q0) / 30; ab = 1 + .16 * sm(u / .16) + .30 * sm((u - .16) / .35); z = 1.145 - (0 if u < .10 else 3.6 * (u - .10) ** 2); z = max(z, .05); chao = sm((.30 - z) / .25); H = hz * (1 - .82 * chao); w = sm(u / .2); a = ang + .4 * u; am = .020 * w; R = 1 * ab; p = P0.copy(); p[:, 0] = P0[:, 0] * R + np.sin(a) * am * np.sin(a * 5 + u * 9 + hz * 20); p[:, 1] = .01 + (P0[:, 1] - .01) * R - np.cos(a) * am * np.sin(a * 5 + u * 9 + hz * 20); p[:, 2] = z + H + .030 * w * np.sin(a + 1 + u * 5) + .008 * w * np.sin(a * 4 + u * 7); return p
    K.por_quadro(lambda f: (c.data.vertices.foreach_set('co', pano(f).astype(np.float32).ravel()), c.data.update())); mt = [K.foto(f'fl{k}', TX + f'folha{1823 + k}.png', .8, .2) for k in range(7)]
    for k in range(7):
        o = K.quadro(f'folha{k}', .20, .257, mt[k], curva=.018); rr = np.random.default_rng(k + 3); x0 = (-.38, .46, -.62, .60, -.44, .36, -.80)[k]; y0 = (-.30, -.22, -.10, -.30, .35, .40, .20)[k]
        for f in range(N8): t = f / 30 - k * .13; anima_(o, f, (x0 + .06 * math.sin(t * 3 + k), y0, 1.98 - .10 * (k % 3) - .62 * t), (14 * math.sin(t * 5 + k), 10 * math.sin(t * 4 + 2 * k), 16 * math.sin(t * 3.4 + k)))
    caras(A, [(0, x_(sobe=.3, mouth_corner_puller=.6)), (bu - 2, x_(sobe=.3, mouth_corner_puller=.6)), (bu + 6, x_(sobe=.7, dentro=.7, abre=.4, mouth_open=.18)), (N8 - 1, x_(sobe=.6, dentro=.8, abre=.2, mouth_open=.08))]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(.2, -2.2, 1.6)), (bu - 2, V(.2, -2.2, 1.6)), (bu + 4, V(.07, -.45, 1.0)), (N8 - 1, V(.07, -.45, 1.0)))]; A.ligar(); C, Nn = A.furo[:2]
    cam_(N8, cv([(0, V(.45, -1.42, 1.62)), (bu, V(.50, -1.20, 1.42)), (N8 - 1, C + V(.19, -.52, .10))]), cv([(0, V(0, 0, 1.36)), (bu, V(.03, -.04, 1.26)), (N8 - 1, C + V(-.01, 0, .02))]), cv([(0, 38), (N8 - 1, 45)]), ab=9, inclina=cv([(0, 5), (N8 - 1, -6)]), foco=lambda f: V(.05, -.12, 1.2))
