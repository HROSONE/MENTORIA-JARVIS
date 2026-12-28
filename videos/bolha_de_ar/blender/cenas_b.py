"""c3 a c6: o cozinheiro no convés, o banheiro, o barco vira, o fundo do mar"""
from barco import *
N3 = n_('c3')
@E.cena('c3', N3)
def c3(cache):
    s = ar_livre(); convés(); oceano(-2.1, (0, -6)); A = pessoa('cozinheiro', roupa='camisa'); a = pal('c3', 'cozinheiro'); R_ = .009; P, Mc = pega(A, 'r', R_); c = concha(); no_osso(A, c, 'hand_r', Mc); gorro(A)
    def pose(t): u = sm((t * 30 - a + 9) / 9); g = math.sin(max(0, t - a / 30) * 9) * math.exp(-max(0, t - a / 30) * 1.6); pose_pe(A, t, frente=2, cabeca=(-2, 5 - 9 * u, 4 * u)); A.solto('l', abre=17, frente=8, dobra=26, afasta=10); mao_cabo(A, 'r', [lerp(-.34, -.33, u), lerp(-.24, -.34, u), lerp(1.12, 1.50, u) + .02 * g], [lerp(-.2, -.18 + .22 * g, u), -.25, 1], [1, .1, .1], R_, P, [-.75, .25, -.7])
    A.gravar(0, N3 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.1)), (8, x_(sobe=.25, mouth_corner_puller=.5)), (a, x_(sobe=.5, mouth_corner_puller=.75, mouth_open=.10)), (N3 - 1, x_(sobe=.3, mouth_corner_puller=.7, mouth_open=.08))]); A.estado(0, 0, 0); [A.olhar(f, V(-.3, -3, 1.75)) for f in (0, N3 - 1)]; A.ligar(); K.luz('enche_c', 'area', (1.4, -2.2, 1.9), 40, (1, .97, .92), (0, 0, 1.5), 1.6, reflete=False)
    b = pal('c3', 'barco') / N3; k = lambda u: sm((u - b + .30) / .42)
    camera(N3, lambda u: V(lerp(.55, -.95, sai(u, 1.5)) - 3.5 * k(u), lerp(-1.35, -1.75, u) - 7.5 * k(u), lerp(1.62, 1.72, u) + 2.6 * k(u)), lambda u: V(-.02, .6 * k(u), lerp(1.63, 1.50, u) + .5 * k(u)), lambda u: lerp(42, 34, k(u)), ab=9, inclina=lambda u: lerp(9, -4, sm(u)))
N4 = n_('c4')
@E.cena('c4', N4)
def c4(cache):
    s = K.novo(.12, forca=.05); s['expo'] = .15; banheiro(); K.luz('teto_l', 'ponto', (0, 0, 2.02), 60, (1, .95, .86), raio=.05); K.luz('frente_l', 'area', (.3, -2.3, 1.75), 62, (.92, .96, 1), (0, .2, 1.2), 1.4, reflete=False); K.luz('vig_l', 'area', (-.42, .98, 1.62), 14, (.6, .86, 1), (-.2, 0, 1.4), .25, reflete=False); A = pessoa('harrison', (.05, .10, 0), 0); cu = pal('c4', 'cueca'); so = pal('c4', 'só')
    bal = lambda t: 5.5 * math.sin(t * 2.6 + .4)
    def pose(t): v = sm((t * 30 - so + 6) / 8); pose_pe(A, t, (.05, .10), 6, frente=2 + 2 * v, cabeca=(2 + 14 * v, -4, 3 * math.sin(t * 2.6))); A.tronco(0, -bal(t) * .5, 0); A.solto('l', abre=20, frente=8, dobra=30, afasta=12); A.solto('r', abre=20, frente=6 + 6 * v, dobra=26, afasta=12)
    A.gravar(0, N4 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.1)), (so - 4, x_(sobe=.2)), (so + 3, x_(sobe=.9, dentro=.3, abre=.5, mouth_open=.15)), (N4 - 1, x_(sobe=.8, dentro=.3, abre=.4, mouth_open=.2))]); A.estado(0, 0, 0); A.olhar(0, V(.2, -2, 1.7)); A.olhar(so - 4, V(.2, -2, 1.7)); A.olhar(so + 4, V(.05, -.5, .9)); A.olhar(N4 - 1, V(.05, -.5, .9)); A.ligar()
    camera(N4, lambda u: V(lerp(-.50, .30, sm(u)), lerp(-1.05, -1.62, sai(u, 1.7)), lerp(1.88, 1.10, sm(u))), lambda u: V(.05, .1, lerp(1.68, 1.28, sm(u * 1.1))), lambda u: lerp(30, 33, u), ab=9, inclina=lambda u: 1.6 * bal(u * N4 / 30))
def respingo(nome, n, t0, onde, forca, m, tam=(.05, .28), semente=1, g=9.8, z0=0):
    """água que voa: onde(k) -> origem de cada gota"""
    r = np.random.default_rng(semente); O = np.array([onde(k, r) for k in range(n)]); v = r.normal(0, 1, (n, 3)) * (.35, .35, .30) * forca; v[:, 2] = np.abs(v[:, 2]) + forca * r.uniform(.3, 1, n); T0 = t0 + r.uniform(0, .5, n); R_ = r.uniform(*tam, n)
    def p(f): t = f / 30 - T0; x = O + v * t[:, None]; x[:, 2] -= g / 2 * t * t; x[(t < 0) | (x[:, 2] < z0 - 1)] = np.nan; return x
    return bolhas(nome, n, p, R_, m, semente)
def espuma(n, onde, quando, m, semente=8, K1=9, tam=(.03, .26)):
    """renda de espuma em cima da onda: placas brancas irregulares que nascem, abrem e somem, subindo e descendo com o mar"""
    r = np.random.default_rng(semente); X, Y = onde(r, n); T0 = r.uniform(*quando, n); R_ = tam[0] + (tam[1] - tam[0]) * r.random(n) ** 3 * np.clip((Y + 24) / 16, .25, 1); th = np.linspace(0, 2 * np.pi, K1, endpoint=False) + r.uniform(0, 6, n)[:, None]; rr = r.uniform(.45, 1.0, (n, K1)); al = r.uniform(.5, 1.9, n)[:, None]
    def P(f):
        t = f / 30; k = np.clip((t - T0) / .22, 0, 1) * np.clip(1.25 - (t - T0) / 2.2, 0, 1); q_ = (R_ * k)[:, None] * rr; x = X[:, None] + np.cos(th) * q_ * al; y = Y[:, None] + np.sin(th) * q_ / al; return np.stack([x, y, ondas(x, y, t, 1.7) + .025], -1).reshape(-1, 3)
    o = viva('espuma_p', m, P(0), [(i * K1, i * K1 + k, i * K1 + k + 1) for i in range(n) for k in range(1, K1 - 1)]); K.por_quadro(lambda f: (o.data.vertices.foreach_set('co', P(f).astype(np.float32).ravel()), o.data.update())); return o
N5 = n_('c5')
@E.cena('c5', N5)
def c5(cache):
    s = ar_livre(sol=5.0, expo=-.05); oceano(0, (6, -20), 1.7, r0=3); b = traz('rebocador'); vi, af = pal('c5', 'virou'), pal('c5', 'afundou'); b.rotation_mode = 'XYZ'
    for f in range(N5): t = f / 30; k = sm((f - 6) / (vi + 7 - 6)); ro = lerp(10 * math.sin(t * 3.2), 176, k ** 1.25); z = -.6 + .35 * math.sin(t * 2.4) * (1 - k) - 2.2 * k - 13 * sm((f - vi - 5) / (N5 - vi + 4)); K.anima(b, f, (3 * k, 0, z), (4 * math.sin(t * 2) + 9 * sm((f - vi) / 20), ro, 14))
    K.linear(b); esp = K.cor('espuma', (244, 250, 252), .7, spec=.2); respingo('esp1', 4200, (vi - 3) / 30, lambda k, r: (r.uniform(4, 9), r.uniform(-15, 16), .2), 9.5, esp, (.010, .045), 3); respingo('esp2', 5200, (af - 4) / 30, lambda k, r: (r.uniform(-6, 9), r.uniform(-16, 17), 0), 7.5, esp, (.010, .050), 5); espuma(12000, lambda r, n: (r.normal(1.5, 4.2, n), np.abs(r.normal(0, 9, n)) * np.where(r.random(n) < .5, 1, -.9)), ((vi - 2) / 30, (N5 - 3) / 30), esp)
    camera(N5, lambda u: V(lerp(24, 13, sai(u)), lerp(-31, -26, u), lerp(12, 5.0, sai(u, 1.6))), lambda u: V(1.5, 0, lerp(4.0, -.4, u)), lambda u: lerp(34, 30, u), ab=16, inclina=lambda u: lerp(-8, 12, sm(u)))
N6 = n_('c6')
@E.cena('c6', N6)
def c6(cache):
    s = mar.dentro(sup=None, nev=.0085, areia=False, expo=.05, sol=16); mar.superficie(0, lado=130, cel=1.55, fecha=.95); mar.chao_areia(-30, 170, n=170); t3 = pal('c6', '30'); im = 19; b = traz('rebocador'); ZF = -19.9
    for f in range(N6): t = f / 30; k = min(1, f / im) ** 1.5; q_ = math.exp(-max(0, f - im) / 5) * math.sin(max(0, f - im) * .9) * (f > im); K.anima(b, f, (0, 0, lerp(-9, ZF, k) + .5 * q_), (3 + 5 * (1 - k), 177 + 9 * (1 - k) + 1.4 * q_, 24))
    K.linear(b); po = K.cor('poeira_a', (196, 186, 150), .95, spec=0); r = np.random.default_rng(3); n = 9000; a = r.uniform(0, 6.28, n); d0 = r.uniform(3, 10, n); v = r.uniform(1.5, 6, n); R_ = .02 + .08 * r.random(n) ** 2; al = r.uniform(.25, 1.25, n)
    def nuv(f): t = max(0, f - im) / 30; e = 1 - math.exp(-t * 1.6); x = np.stack([np.cos(a) * (d0 + v * e * 1.6), np.sin(a) * (d0 * 1.5 + v * e * 1.6), -30 + v * al * e * (.75 + .4 * np.sin(a * 3)) - .25 * t], 1); x[:] = np.nan if f <= im else x; return x
    bolhas('nuvem', n, nuv, R_, po, 4); on = lambda f: None; r2 = np.random.default_rng(6); nb = 420; O_ = np.stack([r2.uniform(-5, 5, nb), r2.uniform(-13, 13, nb), r2.uniform(-22, -4, nb)], 1); vb = r2.uniform(3, 6, nb); bolhas('ar_b', nb, lambda f: np.stack([O_[:, 0] + .3 * np.sin(f * .2 + O_[:, 1]), O_[:, 1], np.where(O_[:, 2] + vb * f / 30 < -.3, O_[:, 2] + vb * f / 30, np.nan)], 1), r2.uniform(.05, .28, nb))
    fi = q.vazio('fita'); q.PAI[0] = fi; K.quadro('regua', 5.2, 28.8, K.foto('regua_m', TX + 'regua.png', .6, .2), (0, 0, -15.0)); q.caixa('regua_c', (0, .06, -15.0), (5.4, .08, 29.0), K.cor('regua_v', (230, 236, 240), .6), bisel=0); q.PAI[0] = None; fi.location = (9.6, -10.5, 0); fi.rotation_euler = (0, 0, math.radians(8)); mar.peixes(40, lambda t: (-9 + 2.4 * t, -16, -20 + .5 * t), .7, 2.6)
    g = t3 / N6; k1 = lambda u: sm((u - .26) / .30); camera(N6, lambda u: V(lerp(lerp(-20, -13, u * 3 if u < .33 else 1), 5, k1(u)), lerp(-27, -52, k1(u)) + 5 * sm((u - .6) / .4), lerp(lerp(-12, -23, sm(u * 3.4)), -15.5, k1(u))), lambda u: V(lerp(0, 4.6, k1(u)), 0, lerp(lerp(-11, -21, sm(u * 3.4)), -15.2, k1(u))), lambda u: lerp(28, 38, k1(u)), ab=16, inclina=lambda u: lerp(-14, 0, k1(u)) + 4 * sm((u - .55) / .45))
