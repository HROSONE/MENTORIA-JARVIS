"""Cenas b20 a b30: a estrada, o tempo passando, o museu, o enterro, o concreto e o convite"""
from base import *
from lugares import *
import atuar
from cenas_a import S_, balanca, doido, moca
from cenas_b import deitado, figurante, poeira, calmo, junta_
from captura import mistura
QN = n_('b20') + n_('b21') + n_('b22')
def gira_mundo(c, N, q0):
    """a mesma câmera contínua nas três paradas: ele fica no lugar e o mundo troca"""
    k = lambda f: (f + q0) / QN; an = lambda f: rad(lerp(24, -30, k(f))); R = lambda f: 2.15 - .35 * math.sin(k(f) * math.pi); cam_(N, lambda f: V(math.sin(an(f)) * R(f), -math.cos(an(f)) * R(f), lerp(1.25, 1.62, k(f))), lambda f: V(0, 0, 1.60), lambda f: 27 + 2 * k(f), ab=10, inclina=lambda f: 7 * math.sin(k(f) * 5))
def exposto(quem, **k): return boneco(quem, (0, 0, .30), 0, **{**dict(cab=(4, 0, 3), frente=1, br=lambda A: [A.solto(l, abre=7, frente=4, dobra=16, afasta=3) for l in 'lr']), **k})
N20 = n_('b20')
@E.cena('b20', N20)
def b20(cache):
    """na feira"""
    s = feira(N20); L = estrado(); pisca_(L, N20); exposto('elmer_cera'); K.luz('l_r', 'area', (-1.2, -2.2, 2.6), 60, (1, .90, .74), (0, 0, 1.6), .8, reflete=False); gira_mundo('b20', N20, 0)
def pisca_(L, N, passo=4):
    for i, o in enumerate(L): r = o.scale.x; [K.anima(o, f, None, None, r * (1 if (f // passo + i) % 3 else .55)) for f in range(0, N, passo)]
N21 = n_('b21')
@E.cena('b21', N21)
def b21(cache):
    """no museu do crime"""
    s = museu(); L = estrado((40, 44, 70)); pisca_(L, N21); exposto('elmer_cera'); gira_mundo('b21', N21, N20)
N22 = n_('b22')
@E.cena('b22', N22)
def b22(cache):
    """no parque, já pintado"""
    s = parque(N22); L = estrado(); pisca_(L, N22); exposto('elmer_neon'); gira_mundo('b22', N22, N20 + N21)
N23 = n_('b23')
@E.cena('b23', N23)
def b23(cache):
    """o depósito: os anos correm, as teias crescem e o dia vira noite sem parar"""
    s = K.novo(.12, neblina=.03, cor_neblina=(.16, .12, .10), ceu='lythwood_room', forca=.05); s['expo'] = .30; E.AJUSTE[:] = [.12, 0, .03, .16, .12, .10, .55]; mad = K.tx('stained_pine', 1.6, 'tabua', .8, cor=(120, 88, 70)); K.sala(-1.7, 1.7, -3.2, 1.1, 2.9, mad, K.tx('wood_floor_worn', 1.8, 'piso_d', .6), K.cor('teto_d', (50, 38, 32), .9), abertas=('y0',)); B = boneco('elmer_cera', (0, .25, 0), 0, cab=(9, -5, 7), frente=2, rosto=dict(eyebrows_left_inner_up=.3)); h = B['W']['head']
    [K.modelo('cardboard_box_01', (x, y, z), g, k) for x, y, z, g, k in ((-1.15, .55, 0, 12, 1.2), (-1.2, .6, .42, -20, 1.0), (1.2, .5, 0, 30, 1.2))]; K.modelo('vintage_oil_lamp', (1.15, .45, .44), 20, 1.2); pt = [((-.44, .02, 2.12), .40, (0, 0, 20)), ((.40, .05, 1.95), .34, (0, 25, -24)), ((-.75, .3, 1.5), .5, (0, 10, 35)), ((.85, .4, 2.3), .55, (0, 0, -20))]
    for k, (c, r, g) in enumerate(pt): v = teia(c, r, rot=g, s=20 + k); f0 = 2 + 6 * k; [K.anima(v, f, None, tuple(g), max(.001, sm((f - f0) / 9))) for f in range(N23)]
    N_ = {}; m = q.mat('ano_m', (246, 196, 96), .35, .6)
    def alg(i, c):
        if (i, c) not in N_: o, w = solta_no(c, .30, m, 'ano', .05); N_[i, c] = o; [K.anima(o, f, (0, 0, -30)) for f in (0,)]
        return N_[i, c]
    PX = (-.255, -.085, .085, .255); visto = {}
    for f in range(N23):
        a = str(int(round(1916 + 60 * min(1, f / (N23 - 5)))))
        for i, c in enumerate(a): visto.setdefault((i, c), set()).add(f)
    for (i, c), fs in visto.items():
        o = alg(i, c)
        for f in range(N23): K.anima(o, f, (PX[i], -.42, 2.02 + (.012 if f + 1 not in fs else 0)) if f in fs else (0, 0, -30))
    g = K.luz('l_dia', 'area', (-1.4, -1.6, 2.5), 60, (1, .86, .62), (0, .1, 1.5), .5, reflete=False); n_l = K.luz('l_noite', 'area', (1.4, -1.4, 2.5), 26, (.45, .6, 1), (0, .1, 1.6), .7, reflete=False); K.luz('l_ano', 'area', (0, -1.6, 2.3), 10, (1, .9, .7), (0, -.4, 2.15), .4, reflete=False)
    for f in range(N23): d = .5 + .5 * math.cos(2 * math.pi * f / 11); g.location = V(-1.4 + 2.2 * (f % 11) / 11, -1.6, 2.5); g.rotation_euler = (V(0, .1, 1.5) - g.location).to_track_quat('-Z', 'Y').to_euler(); g.data.energy = 10 + 62 * d; [g.keyframe_insert(x, frame=f) for x in ('location', 'rotation_euler')]; g.data.keyframe_insert('energy', frame=f)
    cam_(N23, cv([(0, V(-.42, -1.65, 1.75)), (N23 - 1, V(.20, -.98, 1.92))]), cv([(0, V(0, 0, 1.78)), (N23 - 1, V(0, 0, 1.88))]), cv([(0, 27), (N23 - 1, 29)]), ab=9, inclina=cv([(0, -7), (N23 - 1, 4)]))
N24 = n_('b24')
@E.cena('b24', N24)
def b24(cache):
    """a visitante olha de pertinho e se convence: é de cera"""
    s = museu(); L = estrado((40, 44, 70)); pisca_(L, N24); exposto('elmer_neon', cab=(3, -16, 0)); placa('cera', .62, .40, (.52, -1.06, .92), -10, prof=.02); q.torno('pe_pl', [(0, 0), (.13, 0), (.13, .02), (.014, .04), (.014, .80), (0, .80)], D.materials['latao_m'], 24, (.52, -1.02, 0)); A = recolhe_calca(moca((0, 0, 0), 0, casaco=False)); ce = pal('b24', 'era'); P0, P1 = np.array([-1.12, -1.18]), np.array([-.86, -.98])
    def pose(t):
        f = t * 30; k = sm((f - 3) / 11) * (1 - .85 * sm((f - 26) / 9)); p = P0 + (P1 - P0) * k; pose_pe(A, t, pos=tuple(p), giro=lerp(118, 66, sm((f - 25) / 10)), frente=3 + 11 * k, cabeca=(-9 * k + 3 * sm((f - ce) / 8), 10 * (1 - k) * (f > 20), 7 * k - 5 * sm((f - ce) / 7)), vivo=.8); d = sm((f - ce + 2) / 7) * (1 - .6 * sm((f - ce - 9) / 6)); [A.solto(l, abre=13 + 13 * d, frente=6 + 10 * d, dobra=24 + 46 * d, afasta=6, ombro=9 * d) for l in 'lr']
    A.gravar(0, N24 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.5)), (12, x_(desce=.4, aperta=.5)), (24, x_(desce=.3, aperta=.4)), (ce + 3, x_(sobe=1, mouth_depression=.5, mouth_compression=.5)), (N24 - 1, x_(sobe=.6, mouth_corner_puller=1.0))]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(0, 0, 1.95)), (24, V(0, 0, 1.95)), (32, V(.35, -3.2, 1.5)), (N24 - 1, V(.35, -3.2, 1.5)))]; A.ligar(); K.luz('l_mc', 'area', (.4, -3.0, 2.2), 60, (1, .90, .80), (-.85, -1.0, 1.45), .8, reflete=False)
    cam_(N24, cv([(0, V(.85, -2.35, 1.40)), (N24 - 1, V(.30, -1.95, 1.60))]), cv([(0, V(-.25, -.4, 1.42)), (N24 - 1, V(-.26, -.6, 1.42))]), cv([(0, 27), (N24 - 1, 29)]), ab=10, inclina=cv([(0, 6), (N24 - 1, -4)]))
def folhas_secas(N, n=40, semente=4, c=(0, 0)):
    r = np.random.default_rng(semente); m = [cor('folha%d' % i, k, .8) for i, k in enumerate(((186, 96, 34), (150, 70, 30), (206, 150, 60)))]
    for i in range(n):
        w = r.uniform(.025, .05); o = malha_('folha', [(-w, 0, 0), (0, -w * .5, .006), (w, 0, 0), (0, w * .5, .006), (0, 0, -.004)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m[i % 3], liso=False); p = np.array([r.uniform(-3, 2) + c[0], r.uniform(-1.5, 2.5) + c[1], r.uniform(.05, 2.4)]); v = np.array([r.uniform(1.2, 2.6), r.uniform(-.5, .2), -r.uniform(.1, .6)]); g = r.uniform(-300, 300, 3)
        for f in range(N): t = f / 30; x = p + v * t + np.array([0, .12 * math.sin(3 * t + i), .16 * math.sin(4 * t + 2 * i)]); x[2] = max(.01, x[2]); K.anima(o, f, tuple(x), tuple(g * t))
N25 = n_('b25')
@E.cena('b25', N25)
def b25(cache):
    """65 em pedra, no meio dos túmulos"""
    s = cemiterio(cova=False); m = D.materials.get('pedra_n') or K.tx('concrete_wall_006', .8, 'pedra_n', .8, cor=(206, 196, 180)); f0 = pal('b25', '65'); x = 0; L = [solta_no(c, 1.55, m, 'n65', .34) for c in '65']; tw = sum(w for _, w in L) + .10; x = -tw / 2
    for k, (o, w) in enumerate(L):
        c = V(x + w / 2, .4, -.02); x += w + .10; ff = f0 - 1 + 6 * k; [K.anima(o, f, c + V(0, 0, quica(f, ff, 3.4, 7) if f > ff - 9 else 60), (0, 3 * (-1) ** k * min(1, quica(f, ff, 3.4, 7) * 6), 0)) for f in range(N25)]; poeira((c.x, c.y - .2, .03), 40, ff, N25, (150, 140, 120), 2.4, .035, k)
    folhas_secas(N25); K.luz('l_65', 'area', (-1.6, -2.4, 1.6), 90, (1, .72, .44), (0, .4, .8), .9, reflete=False); cam_(N25, cv([(0, V(1.6, -3.1, .45)), (f0 + 6, V(.6, -2.6, .75)), (N25 - 1, V(-.95, -2.15, 1.0))]), cv([(0, V(0, 1, 1.35)), (N25 - 1, V(0, .5, .92))]), cv([(0, 25), (N25 - 1, 26)]), ab=10, inclina=cv([(0, -8), (N25 - 1, 5)]))
N26 = n_('b26')
@E.cena('b26', N26)
def b26(cache):
    """o caixão desce na cova"""
    s = cemiterio(); v = deitado(); Z = cv([(0, .02), (N26 - 1, -.86)]); [K.anima(v, f, (.008 * math.sin(f * .4), 0, Z(f)), (0, 1.0 * math.sin(f * .33), 0)) for f in range(N26)]; mt = q.mat('ferro_c', (72, 74, 80), .4, .8); fa = cor('faixa', (196, 178, 140), .9)
    for y in (-.62, .62): q.caixa('barra_d', (0, y, .09), (1.7, .07, .05), mt, bisel=.01); [q.caixa('ap_d', (sx * .78, y, .04), (.10, .22, .10), mt, bisel=.01) for sx in (-1, 1)]
    for y in (-.62, .62):
        for sx in (-1, 1): o = q.caixa('faixa', (sx * .41, y, 0), (.012, .055, 1), fa, bisel=0); [K.anima(o, f, (sx * .41, y, (.09 + Z(f)) / 2), None, (1, 1, max(.02, .09 - Z(f)))) for f in range(N26)]
    cam_(N26, cv([(0, V(.95, -2.15, 1.35)), (N26 - 1, V(.20, -1.35, 1.35))]), cv([(0, V(0, .35, .15)), (N26 - 1, V(0, .12, -.55))]), cv([(0, 25), (N26 - 1, 26)]), ab=10, inclina=cv([(0, 9), (N26 - 1, -5)]))
def cimento(): return D.materials.get('cimento') or K.tx('concrete_wall_006', .9, 'cimento', .38, cor=(176, 176, 172))
def molhado(): return D.materials.get('cim_m') or K.cor('cim_m', (142, 140, 134), .30, spec=.6)
N27 = n_('b27')
@E.cena('b27', N27)
def b27(cache):
    """o caminhão despeja concreto em cima do caixão"""
    s = cemiterio(); deitado((0, 0, -1.55)); ca, M = peca('betoneira', 9.5, 'y', loc=(0, 0, 0), giro=180); print('BET', list(ca['dim'])); ca.location = (0, 1.55 + ca['dim'][1] / 2, 0); co = pal('b27', 'concreto') - 8; m = molhado(); P0 = V(0, .98, 1.02); P1 = V(0, .02, 0); Zs = cv([(0, -1.28), (co + 6, -1.24), (N27 - 1, -.62)]); w, c, h = COVA
    cal = q.mat('ferro_cl', (110, 104, 96), .5, .7); n = 24; VV = [(math.sin(a) * .20, lerp(2.0, .92, j / 7), lerp(1.62, .98, j / 7) - math.cos(a) * .13 + .13) for j in range(8) for a in np.linspace(-1.35, 1.35, n)]; o = malha_('calha', VV, grade_f(n, 8, False), cal); x = o.modifiers.new('s', 'SOLIDIFY'); x.thickness = .012
    N_, K_ = 46, 30; gx = np.linspace(-w / 2 - .02, w / 2 + .02, K_); gy = np.linspace(-c / 2 - .02, c / 2 + .02, N_); X, Y = np.meshgrid(gx, gy); F_ = grade_f(K_, N_, False); base_ = .020 * np.sin(X * 11 + np.sin(Y * 7)) + .014 * np.sin(Y * 17 + X * 5)
    def topo(f): r = np.hypot(X, Y - .05); t = max(0, f - co - 6); mo = (.30 * min(1, t / 14)) * np.exp(-(r / .42) ** 2) + .016 * np.sin(r * 24 - f * .8) * np.exp(-r * 2.4) * min(1, t / 6); return np.stack([X, Y, Zs(f) + mo + base_ - .10 * np.clip(r - .5, 0, 1)], 2).reshape(-1, 3)
    viva('poca', m, lambda f: topo(f), F_) if False else None; su = malha_('poca', [tuple(p) for p in topo(0)], F_, m); su['viva'] = 1; ns, nk = 20, 26
    def jato(f):
        t = max(0, f - co); fim_ = min(1, t / 9); out = []; zf = Zs(f) + .26 * min(1, t / 14)
        for j in range(nk):
            u = j / (nk - 1) * fim_; y = lerp(.98, .05, 1 - (1 - u) ** 1.5); z = lerp(1.04, zf, u ** 1.7); r = (.085 + .03 * u + .016 * math.sin(j * 1.1 - f * 1.3) + .010 * math.sin(j * 2.3 - f * 2.1)) * (1 if fim_ > .02 else .01) * (1 + (.9 * max(0, u - .86) / .14 if fim_ == 1 else 0))
            for i in range(ns): a = 2 * math.pi * i / ns; k = 1 + .14 * math.sin(3 * a + j * .7 - f * .9) + .08 * math.sin(5 * a - j * .9); out.append((math.cos(a) * r * k, y + math.sin(a) * r * k * .8, z + math.sin(a) * r * .5 * (1 - u)))
        return np.array(out)
    ja = malha_('jato', [tuple(p) for p in jato(0)], grade_f(ns, nk), m); ja['viva'] = 1
    def muda(f): su.data.vertices.foreach_set('co', topo(f).astype(np.float32).ravel()); su.data.update(); ja.data.vertices.foreach_set('co', jato(f).astype(np.float32).ravel()); ja.data.update()
    K.por_quadro(muda); r = np.random.default_rng(2)
    for i in range(40):
        o = q.torno('resp', [(0, .012), (.010, .004), (.011, -.004), (0, -.011)], m, 10); o.scale = (r.uniform(.5, 1.5),) * 3; f1 = co + 9 + r.uniform(0, N27 - co - 12); a = r.uniform(0, 6.28); v = np.array([math.cos(a) * r.uniform(.3, .9), math.sin(a) * r.uniform(.3, .9), r.uniform(1.0, 2.2)])
        for f in range(N27): t = (f - f1) / 30; p = np.array([0, .05, Zs(f1) + .28]) + v * t + np.array([0, 0, -4.9]) * t * t; K.anima(o, f, tuple(p) if 0 < t < .8 and abs(p[0]) < .5 and p[2] > Zs(f) - .05 else (0, 0, -9))
    K.luz('l_be', 'area', (-1.6, -1.4, 2.6), 90, (1, .84, .66), (0, .3, .2), .9, reflete=False); K.luz('l_cv', 'area', (.2, -.9, .9), 16, (1, .92, .82), (0, .1, -1.2), .4, reflete=False)
    cam_(N27, cv([(0, V(-1.75, -3.3, 1.25)), (co + 4, V(-.75, -2.15, 1.55)), (N27 - 1, V(.42, -1.45, 1.38))]), cv([(0, V(.1, 1.4, 1.35)), (co + 4, V(0, .6, .55)), (N27 - 1, V(0, .22, -.30))]), cv([(0, 23), (N27 - 1, 25)]), ab=11, inclina=cv([(0, -8), (N27 - 1, 6)]))
N28 = n_('b28')
@E.cena('b28', N28)
def b28(cache):
    """os espertinhos olham para a laje: dessa vez não dá"""
    s = cemiterio(); w, c, h = COVA; q.caixa('laje', (0, 0, .00), (w + .10, c + .10, .16), cimento(), bisel=.025, seg=3); le = pal('b28', 'levar'); figurante('comprador', 'irmao2', (-.98, .75, 0), 62, N28, lambda t: (lerp(22, 4, sm((t * 30 - le) / 8)), lerp(0, 26, sm((t * 30 - le) / 8)), 0), x_(dentro=.8, sobe=.5, mouth_depression=.8), 8); A = terno('conde', (.0, 0, 0), 0); e = A.OLHO.z; P = (.12, 1.72)
    def pose(t): f = t * 30; k = sm((f - le) / 8); sh = k * (1 - .4 * sm((f - le - 9) / 7)); pose_pe(A, t, pos=P, giro=-8, frente=9 - 5 * k, cabeca=(22 - 17 * k, -24 * k, 6 * k), vivo=.8); [A.solto(l, abre=13 + 9 * sh, frente=6 + 8 * sh, dobra=24 + 34 * sh, afasta=6, ombro=8 * sh) for l in 'lr']
    A.gravar(0, N28 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(desce=.5, mouth_compression=.6)), (le, x_(desce=.5, mouth_compression=.6)), (le + 7, x_(dentro=.7, sobe=.7, mouth_depression=.9)), (N28 - 1, x_(dentro=.7, sobe=.7, mouth_depression=.9))]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(0, .2, .1)), (le, V(0, .2, .1)), (le + 7, V(-.98, .7, 1.6)), (N28 - 1, V(-.98, .7, 1.6)))]; A.ligar(); K.luz('l_r', 'area', (1.2, -.6, 2.0), 46, (1, .86, .68), (-.2, 1.4, 1.5), .8, reflete=False)
    cam_(N28, cv([(0, V(.45, -1.25, .50)), (N28 - 1, V(-.12, -.80, 1.10))]), cv([(0, V(-.30, 1.2, 1.10)), (N28 - 1, V(-.46, 1.4, 1.36))]), cv([(0, 23), (N28 - 1, 25)]), ab=10, inclina=cv([(0, 8), (N28 - 1, -4)]))
def vivo_neon(N, pose, L):
    """o boneco com o rosto e os olhos soltos (ator inteiro)"""
    A = terno('elmer_neon', (0, .15, .22), 0, chap=False); A.gravar(0, N - 1, pose(A), pre=0, segura=0); caras(A, L); A.estado(0, 0, 0); return A
N29 = n_('b29')
@E.cena('b29', N29)
def b29(cache):
    """o boneco vira a cabeça e olha para VOCÊ"""
    s, L = tunel(); pisca(L, N29); balanca(N29); vo = pal('b29', 'você'); ab_ = pal('b29', 'bizarro')
    def pose(A):
        def p(t): f = t * 30; k = sm((f - vo + 6) / 7); z = sm((f - ab_ + 2) / 7); pose_pe(A, 0, pos=(0, .15), frente=2, cabeca=(12 - 10 * k, 34 - 33 * k, 9 - 9 * k - 9 * z), vivo=0); bracos_susto(A)
        return p
    A = vivo_neon(N29, pose, [(0, x_(dentro=.4)), (vo, x_(dentro=.4)), (vo + 6, x_(sobe=.5, abre=.5)), (ab_ - 2, x_(sobe=.5, abre=.5)), (ab_ + 5, {**x_(abre=.3, mouth_corner_puller=.75), 'eyebrows_left_up': .9}), (N29 - 1, {**x_(abre=.3, mouth_corner_puller=.85), 'eyebrows_left_up': .9})]); h = V(0, .13, A.OLHO.z + .22); [A.olhar(f, p) for f, p in ((0, V(1.6, -2, 1.5)), (vo - 5, V(1.6, -2, 1.5)), (vo, V(.05, -2, 1.95)), (N29 - 1, V(.02, -2, 1.95)))]; A.ligar(); K.luz('l_ros', 'area', (.45, -1.0, 2.35), 9, (1, .9, .78), h, .35, reflete=False)
    cam_(N29, cv([(0, h + V(-.55, -1.75, -.25)), (vo + 4, h + V(-.12, -1.05, -.03)), (N29 - 1, h + V(.05, -.74, .0))]), cv([(0, h + V(.05, 0, -.12)), (N29 - 1, h + V(0, 0, -.04))]), cv([(0, 30), (N29 - 1, 33)]), ab=8, inclina=cv([(0, 8), (N29 - 1, -5)]), foco=lambda f: h + V(0, -.09, 0))
N30 = n_('b30')
@E.cena('b30', N30)
def b30(cache):
    """a mão dele aperta o botão e a câmera mergulha no rosto (emenda com o começo)"""
    s, L = tunel(); pisca(L, N30); balanca(N30); q0 = pal('b30', 'inscreve') + 3; C = V(-.30, -.62, 1.36); v = q.vazio('bot', tuple(C), (rad(-14), 0, rad(-8))); ve = q.PAI[0]; q.PAI[0] = v; q.caixa('bt', (0, 0, 0), (.56, .05, .17), cor('bt_v', (214, 26, 34), .30), bisel=.03, seg=4); K.quadro('bt_q', .50, .50 * .22, K.foto('botao_m', TX + 'botao.png', .35, .4), (0, -.0262, 0)); q.PAI[0] = ve; mx = lambda f: math.exp(-((f - q0) / 1.8) ** 2); [K.anima(v, f, tuple(C + V(0, 0, -.022 * mx(f))), (-14, 0, -8), 1 - .04 * mx(f)) for f in range(N30)]
    TP = np.array(v.matrix_basis @ V(-.10, .0, .085)) if False else np.array(C) + np.array([-.04, .015, .088]); IN = dict(index=(6, 8, 6), middle=(38, 62, 36), ring=(46, 70, 40), pinky=(52, 72, 42), polegar=.55)
    def pose(A):
        def p(t):
            f = t * 30; pose_pe(A, 0, pos=(0, .15), frente=3, cabeca=(6 - 2 * sm(f / 14), -4 - 2 * sm(f / 14), 10), vivo=0); bracos_susto(A); ap = sm((f + 2) / (q0 + 1)) * (1 - sm((f - q0 - 3) / 6)); alvo = TP + np.array([.02, -.006, .13 * (1 - ap) - .022 * mx(f)]); d = un(np.array([.05, -.25, -1.0])); m_ = alvo - d * .17; M0 = A.M.copy()
            for _ in range(5): A.M = M0.copy(); A.braco('r', m_, un(np.array([-.8, .3, -.2])), d, un(np.array([.1, .95, -.25])), pose=IN, ombro=5); ti = A.P('index_03_r') + un(A.P('index_03_r') - A.P('index_02_r')) * .021; m_ = m_ + (alvo - ti)
        return p
    A = vivo_neon(N30, pose, [(0, {**x_(abre=.3, mouth_corner_puller=.85), 'eyebrows_left_up': .9}), (q0, x_(sobe=.6, abre=.4, mouth_corner_puller=1.0)), (N30 - 1, {**S_})]); h = V(0, .13, A.OLHO.z + .22); A.olhar(0, V(-.05, -2, 1.8)); A.olhar(N30 - 1, V(.1, -2, 1.95)); A.ligar(); K.luz('l_ros', 'area', (.45, -1.0, 2.35), 9, (1, .9, .78), h, .35, reflete=False); K.luz('l_bt', 'area', (-.2, -1.5, 1.9), 7, (1, .95, .88), tuple(C), .3, reflete=False)
    cam_(N30, cv([(0, V(-.30, -2.0, 1.72)), (q0 + 3, V(-.22, -1.72, 1.68)), (N30 - 1, h + V(.15, -.56, .0))]), cv([(0, V(-.17, 0, 1.58)), (q0 + 3, V(-.14, 0, 1.60)), (N30 - 1, h + V(0, 0, .02))]), cv([(0, 31), (N30 - 1, 34)]), ab=9, inclina=cv([(0, 5), (N30 - 1, -9)]))
