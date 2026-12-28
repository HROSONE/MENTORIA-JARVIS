"""e4 (o tiro), e5 e e6 (a comida cai pelo buraco, em vidro), e9 (o barbante), e10 (dentro), e11 (puxa), e12 (238 experiências)"""
from base import *
import cenarios as K, quarto as q, poses as PO
from cenas_a import madeira, loja_azul, ele, bracos_vivos
N4 = n_('e4')
def tora(nome, x0, x1, y, z, r, m, eixo='x'): o = q.torno(nome, [(0, 0), (r * .96, 0), (r, .01), (r, abs(x1 - x0) - .01), (r * .96, abs(x1 - x0)), (0, abs(x1 - x0))], m, 20, (x0, y, z) if eixo == 'x' else (y, x0, z), (0, math.pi / 2, 0) if eixo == 'x' else (-math.pi / 2, 0, 0)); return o
def barril(p, h=.72, r=.27, k=0):
    m = K.tx('stained_pine', .6, 'barril', .6) if 'barril' not in D.materials else D.materials['barril']; fe = D.materials.get('arco') or q.mat('arco', (74, 70, 68), .5, 1); v = q.vazio(f'barril{k}', p); ve = q.PAI[0]; q.PAI[0] = v; q.torno('aduela', [(0, 0), (r * .82, 0)] + [(r * (.82 + .18 * math.sin(math.pi * i / 12)), h * i / 12) for i in range(13)] + [(r * .78, h), (r * .78, h - .03), (0, h - .03)], m, 40); [q.torno('arco', [(r * k_ + .002, -.02), (r * k_ + .007, -.018), (r * k_ + .007, .018), (r * k_ + .002, .02)], fe, 40, (0, 0, h * z)) for z, k_ in ((.12, .885), (.32, .972), (.68, .972), (.88, .885))]; q.PAI[0] = ve; return v
def pele_bicho(p, s=1, k=0, giro=0):
    """pele de castor esticada na parede"""
    m = D.materials.get(f'pelo{k % 2}') or K.cor(f'pelo{k % 2}', ((116, 76, 46), (82, 56, 38))[k % 2], .95); n = 48; VV = [(0, 0, 0)]
    for j in range(1, 9): VV += [(math.sin(a) * .24 * s * j / 8 * (1 + .16 * math.cos(4 * a + .6) + .06 * math.sin(9 * a + k)), -.02 * (1 - (j / 8) ** 2) - .003 * math.sin(a * 13 + j), math.cos(a) * .34 * s * j / 8 * (1 + .10 * math.cos(3 * a))) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    F_ = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in range(1, 8) for i in range(n)]; o = malha_('pele_b', VV, F_, m); o.location = p; o.rotation_euler = (0, 0, math.radians(giro)); return o
def posto(cor_luz=(1, .86, .66)):
    """armazém de peles de 1822: paredes de tora, balcão, barris, peles, lampião e a placa com a marca"""
    s = K.novo(.12, ceu='kloofendal_48d_partly_cloudy_puresky', forca=.6); m = K.tx('coated_pine', .8, 'tora', .7); [tora('t', -3.2, 3.2, 2.0, .11 + .215 * i, .112, m) for i in range(14)]; [tora('t', -3.6, 2.1, x, .11 + .215 * i, .112, m, 'y') for i in range(14) for x in (-3.1, 3.1)]; ch = K.tx('wood_floor_worn', 1.6, 'chao_p', .6); q.caixa('chao', (0, -1, -.05), (7, 7, .1), ch, bisel=0); q.caixa('teto', (0, -1, 3.12), (7, 7, .1), D.materials['chao_p'], bisel=0); [tora('viga', -3.6, 2.1, x, 2.86, .10, m, 'y') for x in (-1.6, 0, 1.6)]
    b = K.tx('stained_pine', 1.0, 'balcao', .5); q.caixa('balcao', (.35, .95, .98), (3.0, .60, .07), b, bisel=.01); q.caixa('frente_b', (.35, .72, .48), (2.9, .05, .94), b, bisel=.004); q.caixa('prat', (.6, 1.78, 1.62), (2.6, .28, .05), b, bisel=.006); q.caixa('prat', (.6, 1.78, 2.10), (2.6, .28, .05), b, bisel=.006); r = np.random.default_rng(3)
    for z in (1.645, 2.125):
        for i in range(9):
            x = -.55 + i * .29; k = int(r.integers(0, 3)); c = [(196, 58, 48), (62, 116, 172), (226, 206, 160), (92, 130, 84)][int(r.integers(0, 4))]
            if k == 0: q.torno('pote', [(0, 0), (.055, 0), (.075, .05), (.072, .13), (.05, .165), (.055, .18), (0, .18)], K.cor(f'pt{z}{i}', c, .35, spec=.5), 24, (x, 1.76, z))
            elif k == 1: q.caixa('fardo', (x, 1.76, z + .075), (.20, .20, .15), K.cor(f'fd{z}{i}', c, .9), bisel=.02, seg=3)
            else: q.torno('garrafa', [(0, 0), (.036, 0), (.038, .02), (.038, .12), (.014, .16), (.014, .21), (0, .21)], K.cor(f'gr{z}{i}', (40, 84, 58), .15, spec=.7), 24, (x, 1.76, z))
    barril((-1.55, 1.35, 0), k=1); barril((-2.2, 1.0, 0), .66, .25, 2); barril((-1.9, .35, 0), .60, .24, 3); barril((2.3, .2, 0), k=4); [pele_bicho(p, e, k) for k, (p, e) in enumerate((((-2.35, 1.86, 1.75), 1.15), ((-1.6, 1.86, 1.95), 1.0), ((-2.85, 1.86, 2.35), .9)))]; K.quadro('placa_l', 1.75, .46, K.foto('placa_l', TX + 'loja.png', .7, .2), (.15, 1.82, 2.62), (0, 0, 0)); K.modelo('Lantern_01', (.95, .95, 1.015), 20, 1.0); K.luz('l_lamp', 'ponto', (.95, .80, 1.35), 8, (1, .70, .40), raio=.05); K.luz('l_jan', 'area', (-2.2, -2.6, 2.4), 330, (.96, .97, 1), (0, .2, 1.2), 1.4); K.luz('l_jan2', 'area', (2.4, -2.0, 1.9), 150, (.80, .90, 1), (0, 0, 1.2), 1.4, reflete=False); K.luz('l_fundo', 'area', (0, .3, 2.7), 90, (1, .95, .88), (0, 1.8, 1.4), 1.6, reflete=False); return s
@E.cena('e4', N4)
def e4(cache):
    """o cano descuidado entra em quadro, dispara a um palmo dele; ele se dobra; a câmera corre para o cano fumegando"""
    s = posto(); ti = pal('e4', 'tiro'); A = canoeiro(camisa=True, furo=False, faixa_=True); A.O['camiseta'].name = 'camiseta'
    def pose(t):
        f = t * 30; u = f - ti; w = sm(u / 4) if u > 0 else 0; v2 = sm((u - 8) / 20); pose_pe(A, t, pos=(0, .15 * w), frente=2 + 20 * w - 5 * v2, cabeca=(-6 + 22 * w - 10 * v2, 14 - 14 * w, 0), vivo=.7)
        for k, l in enumerate('lr'):
            sg = 1 if l == 'l' else -1; A.solto(l, abre=15, frente=6, dobra=24, afasta=7); Ma = A.M.copy(); x = .15 * w; A.braco(l, np.array([sg * .185 + .01, -.235 + x - .05 * w * v2, 1.175 + .02 * (k == 0)]), un(np.array([sg * .9, .25, -.35])), un(np.array([-sg * .92, -.05, -.25])), un(np.array([-sg * .12, 1., .12])), pose='solta', ombro=5)
            from captura import mistura; A.M = mistura(A, Ma, A.M, sm((u - 1) / 7))
    A.gravar(0, N4 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(mouth_corner_puller=.4, sobe=.2)), (ti, x_(mouth_corner_puller=.3, sobe=.2)), (ti + 3, x_(sobe=1, dentro=.6, abre=1, mouth_open=.55)), (ti + 18, x_(sobe=.8, dentro=1, abre=.6, mouth_open=.35)), (N4 - 1, x_(sobe=.6, dentro=1, aperta=.3, mouth_open=.25))]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(1.2, -1.6, 1.55)), (ti, V(1.2, -1.6, 1.55)), (ti + 5, V(-.1, -.5, 1.15)), (N4 - 1, V(-.1, -.5, 1.05)))]; A.ligar()
    g = mosquete(); bo = cv([(0, V(-.60, -.86, 1.16)), (8, V(-.36, -.60, 1.21)), (ti - 2, V(-.17, -.47, 1.235)), (ti, V(-.17, -.47, 1.235))]); di = V(.66, .74, -.13).normalized()
    for f in range(N4): u = f - ti; k = 0 if u < 0 else .13 * math.exp(-u / 5) * min(1, u / 1.5 + .4); sb = 0 if u < 0 else 12 * math.exp(-u / 7); d = Vector(bo(min(f, ti))) - di * k + V(0, 0, .02 * k); dd = (Matrix.Rotation(math.radians(-sb), 3, V(-di.y, di.x, 0)) @ di); g.location = d + V(.004 * math.sin(f * .21), 0, .006 * math.sin(f * .27)); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = dd.to_track_quat('X', 'Z'); g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_quaternion', frame=f)
    L = K.luz('tela_tiro', 'ponto', Vector(bo(ti)) + di * .10 + V(0, 0, .03), 0, (1, .74, .36), raio=.04); K.energia(L, [(0, 0), (ti - 1, 0), (ti, 260), (ti + 1, 190), (ti + 2, 40), (ti + 4, 0)])
    cam_(N4, cv([(0, V(-.62, -1.60, 1.52)), (ti - 2, V(-.40, -1.42, 1.50)), (ti + 6, V(.22, -1.45, 1.44)), (ti + 26, V(.55, -1.18, 1.40)), (N4 - 1, V(.46, -1.08, 1.36))]), cv([(0, V(-.06, 0, 1.34)), (ti + 4, V(-.03, .05, 1.33)), (ti + 28, V(-.03, -.08, 1.32)), (N4 - 1, V(-.07, -.28, 1.29))]), cv([(0, 32), (N4 - 1, 42)]), ab=9, inclina=cv([(0, 4), (ti, -2), (ti + 5, 8), (N4 - 1, -5)]), foco=cv([(0, V(0, -.1, 1.4)), (ti + 26, V(0, -.05, 1.35)), (N4 - 1, V(-.10, -.40, 1.24))]))
def prato(p, r=.13): q.torno('prato', [(0, .004), (r * .62, .004), (r * .70, .012), (r, .024), (r * 1.01, .026), (r, .029), (r * .69, .017), (r * .60, .009), (0, .009)], q.mat('estanho', (176, 180, 184), .32, 1), 64, p)
def cena_vidro(luzf=1.0):
    s = estudio(14, 7); luzes(V(0, 0, 1.35), luzf, (.5, -1)); letreiro((-2.6, 6.94, 4.1), 0, 3.4); A = canoeiro(); em_pe(A, 2, lambda t: (0, 0, 0), vivo=0, br=lambda t: [A.solto(l, abre=20, frente=6, dobra=26, afasta=9) for l in 'lr']); A.estado(0, 0, 0); agora(A); C, Nn = [Vector(v) for v in A.furo[:2]]; o, P, est = vidro_corpo(A); K.luz('l_est', 'ponto', (C - Nn * .06)[:], .5, (1, .70, .60), raio=.02); return s, C, Nn, P, est
def cai(L, C, Nn, P, N, t0, passo, v=.030, prato_z=.93, semente=1, gira=9):
    """as comidas descem pelo esôfago, atravessam o estômago, saem pelo buraco e caem no prato; t0 = quando a primeira sai da boca"""
    r = np.random.default_rng(semente); T = [Vector(p) for p in P] + [C - Nn * .060 + V(-.02, 0, .035), C - Nn * .045, C + Nn * .004]; S_ = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(T, T[1:])])]); tot = S_[-1]; ar = np.array([p[:] for p in T])
    for k, (o, t) in enumerate(L):
        a = r.uniform(-.075, .075); b = r.uniform(-.045, .060); f1 = t0 + k * passo + tot / v; ch = prato_z + .012 + t * .7 + .010 * (k // 3)
        for f in range(N):
            d = (f - t0 - k * passo) * v
            if d < 0: p = V(0, -.105, 1.592); e = .001 if d < -.02 else 1; e = max(.02, 1 + d * 40)
            elif d < tot: p = V(*[np.interp(d, S_, ar[:, i]) for i in range(3)]); e = 1
            else: u = (f - f1) / 30; e = 1; z = C.z - 4.2 * u * u + .10 * u; h = Nn * (.55 * u); p = C + V(h.x + a * u * 3, h.y - b * u * 3, 0); p.z = z; ub = math.sqrt(max(0, (C.z - ch)) / 4.2); (setattr(p, 'z', ch + (.030 * max(0, math.sin((u - ub) * 14)) if u - ub < .224 else 0)), setattr(p, 'x', C.x + (Nn.x * .55 + a * 3) * ub + a * .3), setattr(p, 'y', C.y + (Nn.y * .55 - b * 3) * ub)) if z < ch else None
            g = f * gira * (1 if d < tot + .5 else 0); anima_(o, f, p, (g + 40 * k, g * .7 + 25 * k, 70 * k), (e, e, e))
def pedacos(n, s=0): return [((carne(.0150, k + s, f'ca{k}'), .0150) if k % 3 == 0 else (pao(.0165, k + s, f'pa{k}'), .0165) if k % 3 == 1 else (cenoura(.0155, k, f'ce{k}'), .0155)) for k in range(n)]
N5, N6 = n_('e5'), n_('e6')
@E.cena('e5', N5)
def e5(cache):
    """corpo de vidro: a comida desce da boca; a câmera desce junto"""
    s, C, Nn, P, est = cena_vidro(); cai(pedacos(6), C, Nn, P, N5, -4, 5, v=.0165); cam_(N5, cv([(0, V(.34, -.66, 1.60)), (N5 - 1, V(-.26, -.66, 1.28))]), cv([(0, V(0, -.03, 1.50)), (N5 - 1, V(.02, 0, 1.26))]), 45, ab=10, inclina=cv([(0, -7), (N5 - 1, 6)]))
@E.cena('e6', N6)
def e6(cache):
    """e sai pelo buraco, direto no prato"""
    s, C, Nn, P, est = cena_vidro(); q.torno('banco', [(0, 0), (.17, 0), (.175, .01), (.175, .035), (.17, .045), (0, .045)], madeira(), 128, (C.x + .06, C.y - .17, .885)); q.torno('banco_p', [(0, 0), (.05, 0), (.05, .9), (0, .9)], madeira(), 24, (C.x + .06, C.y - .17, 0)); prato((C.x + .06, C.y - .17, .93), .15); cai(pedacos(9, 3), C, Nn, P, N6, -46, 5.2, v=.0185, prato_z=.934, semente=4); cam_(N6, cv([(0, C + V(.42, -.50, .14)), (N6 - 1, C + V(-.12, -.66, .06))]), cv([(0, C + V(.0, -.02, .0)), (N6 - 1, C + V(.03, -.06, -.075))]), 42, ab=11, inclina=cv([(0, 8), (N6 - 1, -4)]), foco=lambda f: C)
N9 = n_('e9')
@E.cena('e9', N9)
def e9(cache):
    """o barbante aperta a carne; a câmera recua e mostra quem está segurando"""
    s = estudio(14, 7); luzes(V(0, -.25, 1.5), 1.0, (.5, -1)); letreiro((-2.6, 6.94, 4.1), 0, 3.4); A = doutor(); L = PO.Lugar((0, 0, 0), 0); am, nu, ba = pal('e9', 'amarrava'), pal('e9', 'num'), pal('e9', 'barbante'); X0 = V(-.060, -.43, 1.52); comp = .20; tc = .030
    top = lambda t: X0 + V(.006 * math.sin(t * 2.1), .004 * math.sin(t * 1.6), .006 * math.sin(t * 2.7) + .030 * sm((t * 30 - ba) / 8))
    def pose(t): pose_pe(A, t, frente=5, cabeca=(9, -5 + 3 * math.sin(t * 1.4), 5 * math.sin(t * 1.1)), vivo=.6); A.solto('l', abre=15, frente=8, dobra=26, afasta=8); PO.pinca(A, L, 'r', np.array(top(t)[:]), un(np.array([.80, -.42, .10])), un(np.array([-.1, -.35, -1.])), fio=(0, 0, 1), cot=.75, ombro=5, diz='fio')
    A.gravar(0, N9 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(desce=.35, aperta=.25)), (nu, x_(desce=.35, aperta=.25)), (ba + 6, x_(sobe=.7, abre=.2, mouth_corner_puller=.5)), (N9 - 1, x_(sobe=.6, mouth_corner_puller=.6))]); A.estado(0, 0, .1); [A.olhar(f, p) for f, p in ((0, V(-.06, -.43, 1.32)), (ba + 2, V(-.06, -.43, 1.33)), (ba + 9, V(.3, -1.6, 1.6)), (N9 - 1, V(.3, -1.6, 1.6)))]; A.ligar()
    c = carne(tc, 0); ap = amarra(c, (tc, tc * .72, tc * .80), 0)
    def lugar(f): t = f / 30; a = 5 * math.sin(t * 3.1) * math.exp(-max(0, t - .1) * .5) + 7 * math.exp(-max(0, f - ba) / 9) * math.sin(max(0, f - ba) * .5); return top(t) + V(math.sin(math.radians(a)) * comp, .4 * math.sin(math.radians(a * .7)) * comp, -math.cos(math.radians(a)) * comp), a
    for f in range(N9):
        p, a = lugar(f); ch = sm(f / 7) if False else 1; anima_(c, f, p, (0, a, 40 + 90 * sm(f / 60)), (1, 1, 1))
        for k, o in enumerate(ap): ap_ = sm((f - am + 5 - 5 * k) / 9); e = 1 + (1 - ap_) * (.75 if k < 2 else 0) + .05 * math.exp(-max(0, f - am - 5 * k - 4) / 2.5) * math.sin(max(0, f - am - 5 * k - 4) * 1.4); anima_(o, f, (0, 0, (1 - ap_) * .030 if k < 2 else 0), ((1 - ap_) * 50, (1 - ap_) * 40 * (-1) ** k, 0), (e, e, e))
    cordao('linha', lambda f: (lambda p, a: bez(p + V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) * tc * .82, p + V(0, 0, .05), top(f / 30) - V(0, 0, .05), top(f / 30) + V(0, 0, .004)))(*lugar(f)), .0013); cordao('linha2', lambda f: bez(top(f / 30), top(f / 30) + V(-.010, -.006, .04), top(f / 30) + V(-.050, -.020, .01), top(f / 30) + V(-.060 + .01 * math.sin(f * .15), -.010, -.07)), .0013)
    m0 = X0 - V(0, 0, comp); cam_(N9, cv([(0, m0 + V(.09, -.22, .07)), (am + 6, m0 + V(-.05, -.25, .07)), (ba + 4, V(.24, -1.10, 1.52)), (N9 - 1, V(.16, -1.16, 1.55))]), cv([(0, m0 - V(0, 0, .012)), (am + 6, m0 - V(0, 0, .012)), (ba + 5, V(-.01, -.20, 1.50)), (N9 - 1, V(-.01, -.20, 1.51))]), cv([(0, 45), (N9 - 1, 48)]), ab=8, inclina=cv([(0, -8), (am + 6, 5), (N9 - 1, 0)]), foco=cv([(0, m0), (am + 8, m0), (ba + 3, V(-.02, -.30, 1.5)), (N9 - 1, V(0, -.15, 1.7))]))
N10 = n_('e10')
@E.cena('e10', N10)
def e10(cache):
    """dentro: a carne amarrada passa pelo buraco e desce no suco"""
    s = estudio(14, 7); estomago_dentro(); luzes_dentro(.9); tc = .0145; c = carne(tc, 0); amarra(c, (tc, tc * .72, tc * .8), 0); en = pal('e10', 'enfiava'); pt = cv([(0, V(0, -.045, HF + .001)), (en + 5, V(0, .010, HF)), (en + 11, V(.002, .042, HF - .004)), (en + 18, V(.004, .056, HF - .030)), (N10 - 1, V(.006, .060, HF - .046))]); W_ = lambda f: Vector(pt(f)) + V(.003 * math.sin(f * .45), 0, .003 * math.sin(f * .38) * sm((f - 20) / 6))
    for f in range(N10): anima_(c, f, W_(f), (12 * math.sin(f * .3), 14 * math.sin(f * .24), f * 5), (1, 1, 1))
    borda = V(.002, .004, HF + .0205)
    def lin(f): p = W_(f) + V(0, 0, tc * .8); b = borda if p.y > .012 else V(.002, p.y - .012, HF + .012 + .008 * sm((p.y + .04) / .05)); a = bez(V(.01, -.20, HF + .10), V(.006, -.10, HF + .05), b + V(0, -.03, .006), b, 14); return np.vstack([a, bez(b, b + V(0, .012, .001), p + V(0, -.004, .02), p, 14)[1:]])
    cordao('linha', lin, .0009); L = [(pao(.016), (.036, .085, -.045), 2), (repolho(.018), (-.036, .100, -.042), 3)]
    for o, p, k in L:
        for f in range(N10): t = f / 30; anima_(o, f, (p[0], p[1], HF + p[2] + .0025 * math.sin(t * 3 + k * 2)), (20 * k + 8 * math.sin(t * 1.8 + k), 35 * k, 60 * k + 6 * t))
    cam_(N10, cv([(0, V(-.036, .150, HF + .020)), (N10 - 1, V(.030, .165, HF + .004))]), cv([(0, V(0, 0, HF)), (en + 10, V(0, .02, HF - .006)), (N10 - 1, V(.003, .05, HF - .024))]), cv([(0, 28), (N10 - 1, 32)]), ab=14, inclina=cv([(0, 7), (N10 - 1, -7)]), foco=lambda f: W_(f))
N11 = n_('e11')
@E.cena('e11', N11)
def e11(cache):
    """por fora: o médico puxa o barbante, a carne sai gasta, e ele examina de perto"""
    s = estudio(14, 7); luzes(V(.1, -.35, 1.2), 1.1, (1, -.25)); pu, vo, ve = pal('e11', 'puxava'), pal('e11', 'volta'), pal('e11', 'ver'); B = canoeiro(); C, Nn = [Vector(v) for v in B.furo[:2]]; luz_furo(B)
    def pb(t): pose_pe(B, t, frente=0, cabeca=(10, 0, 0), vivo=.7); B.solto('r', abre=16, frente=6, dobra=22, afasta=8); B.braco('l', np.array([.40, .10, 1.72]), un(np.array([1, .3, .1])), un(np.array([-.8, .3, .5])), un(np.array([0, .4, -1])), pose='solta', ombro=14)
    B.gravar(0, N11 - 1, pb, pre=0, segura=0); resto(B, 'cano'); zo = -.45; A = doutor((-.02, -.78, zo), 180); L = PO.Lugar((-.02, -.78), 180)
    mao = cv([(0, C + Nn * .050 + V(.004, 0, .012)), (pu, C + Nn * .055 + V(.004, 0, .014)), (pu + 10, C + Nn * .19 + V(.01, 0, .060)), (vo + 4, C + V(-.030, -.290, .090)), (N11 - 1, C + V(-.055, -.315, .115))])
    def pose(t): f = t * 30; k = sm((f - vo) / 10); pose_pe(A, t, pos=(-.02, -.78), giro=180, frente=17 - 5 * k, cabeca=(6 - 8 * k, 6 + 4 * k, 0), vivo=.5); A.solto('r', abre=16, frente=10, dobra=28, afasta=8); PO.pinca(A, L, 'l', mao(f), un(np.array([.45, .84, .05])), un(np.array([.35, -.05, -1.])), fio=(0, 0, 1), cot=.8, ombro=4, diz='puxa')
    A.gravar(0, N11 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(desce=.4, aperta=.3)), (vo, x_(desce=.4, aperta=.3)), (vo + 8, x_(sobe=.9, abre=.7, mouth_open=.22)), (N11 - 1, x_(sobe=.8, abre=.6, mouth_open=.14))]); A.estado(0, 0, .1); tc = .013; comp = .085; c = carne(tc, 5); D.materials['carne_m'].name = 'carne_g'; amarra(c, (tc, tc * .72, tc * .8), 0); c.data.materials.clear(); c.data.materials.append(q.mat('carne_gasta', (214, 168, 140), .28, tex=TX + 'carne.png', escala=1, spec=.6) if False else K.cor('carne_gasta', (206, 158, 130), .25, spec=.6))
    def lug(f):
        m = Vector(mao(f)); d = (m - C).length
        if d < comp + .012: return C + Nn * (d - comp - .012 + .004), 0
        k = sm((d - comp - .012) / .10); u = max(0, f - vo - 2); a = 22 * math.exp(-u / 9) * math.sin(u * .55); fora = (C + Nn * .02).lerp(m, 0) + (m - C).normalized() * 0; return (m + (C - m).normalized() * comp).lerp(m + V(0, math.sin(math.radians(a)) * comp, -math.cos(math.radians(a)) * comp), k), a * k
    for f in range(N11): p, a = lug(f); anima_(c, f, p, (-a, 0, 30 + 4 * f), (1, 1, 1))
    cordao('linha', lambda f: (lambda p, m: bez(p + (m - p).normalized() * tc * .8, p.lerp(m, .35), p.lerp(m, .7), m))(lug(f)[0], Vector(mao(f))), .0011); cordao('linha2', lambda f: (lambda m: bez(m, m + V(.01, -.01, .03), m + V(.03, -.04, .0), m + V(.03, -.05, -.10)))(Vector(mao(f))), .0011); [A.olhar(f, lug(f)[0]) for f in range(0, N11, 3)]; A.ligar()
    cam_(N11, cv([(0, C + V(.44, -.26, .10)), (vo, C + V(.50, -.26, .02)), (N11 - 1, C + V(.60, -.16, .04))]), cv([(0, C + V(0, -.05, .015)), (vo, C + V(0, -.27, .010)), (N11 - 1, C + V(-.02, -.46, .055))]), 42, ab=9, inclina=cv([(0, 6), (N11 - 1, -5)]), foco=lambda f: lug(f)[0])
N12 = n_('e12')
@E.cena('e12', N12)
def e12(cache):
    """238 comidas penduradas em barbantes: uma para cada experiência; a câmera voa no meio"""
    s = estudio(18, 8); K.luz('l_c', 'area', (0, -7, 3.4), 420, (1, .95, .88), (0, 2, 2.0), 3.0); letreiro((0, 8.94, 3.1), 0, 5.2); e = 6.4; M_ = [carne(.017 * e, 1), pao(.020 * e, 2), repolho(.020 * e, 3), ovo(.0135 * e, 4), cenoura(.021 * e, 5), carne(.015 * e, 6)]; alt = [.8 * .017 * e, .8 * .020 * e, .020 * e, 1.28 * .0135 * e, .021 * e, .8 * .015 * e]; amarra(M_[0], (.017 * e, .017 * .72 * e, .017 * .8 * e), 0); fm = fio_m(); r = np.random.default_rng(7); n = 0
    corda = q.torno('corda_b', [(0, 0), (.0045, 0), (.0045, 1), (0, 1)], fm, 8); base = [[x for x in [m] + list(m.children)] for m in M_]
    for j in range(17):
        v = q.vazio(f'fila{j}', (0, -5.6 + j * .74, 8)); y = -5.6 + j * .74
        for i in range(14):
            x = (i - 6.5) * .60 + (.16 if j % 2 else -.16) + r.uniform(-.08, .08); z = 1.35 + 1.9 * r.random() + .35 * math.sin(i * .9 + j * .6); k = int(r.integers(0, 6)); g = r.uniform(0, 6.28); n += 1
            if abs(x) < .34: x = math.copysign(.46 + r.uniform(0, .12), x)
            for o in (M_[k],): c = D.objects.new(f'it{n}', o.data); bpy.context.scene.collection.objects.link(c); c.parent = v; c.location = (x, r.uniform(-.1, .1), z - 8); c.rotation_euler = (0 if k != 2 else .2, 0, g)
            f_ = D.objects.new(f'co{n}', corda.data); bpy.context.scene.collection.objects.link(f_); f_.parent = v; f_.location = (x, c.location.y, z - 8 + alt[k]); f_.scale = (1, 1, 8 - z - alt[k])
        for f in range(N12): t = f / 30; v.rotation_euler = (math.radians(.55 * math.sin(t * 2.6 + j * .5)), math.radians(.7 * math.sin(t * 2.2 + j * .8)), 0); v.keyframe_insert('rotation_euler', frame=f)
    for b in base:
        for o in b: o.location = (0, 0, -30) if o.parent is None else o.location
    corda.location = (0, 0, -30); print('EXPERIENCIAS', n); cam_(N12, cv([(0, V(.05, -6.9, 1.35)), (18, V(-.03, -4.4, 1.9)), (38, V(.04, -.8, 2.35)), (N12 - 1, V(0, 1.6, 2.2))]), cv([(0, V(0, -3.5, 2.3)), (20, V(.15, 0, 2.2)), (N12 - 1, V(0, 7, 2.55))]), cv([(0, 32), (N12 - 1, 30)]), ab=9, inclina=cv([(0, -9), (28, 8), (N12 - 1, 0)]), foco=lambda f: V(0, -6.9 + 8.5 * f / N12 + 1.9, 2.1))
