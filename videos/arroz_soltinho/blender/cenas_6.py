"""b30 a b41: alho, óleo, cheiro, arroz na panela, mexer dois minutos e a nuvem de vapor."""
from corte import *
from cenas_3 import F8, ILZ, arroz_na_xicara
C_ALHO = dict(cru=(246, 236, 206), dourado=(226, 168, 74), queimado=(74, 42, 22))
def m_picado(c='cru'): f_ = dict(cru=(.7, .14), dourado=(.45, .25)).get(c, (.10, .5)); return C.verniz(D.materials.get('grao_al_' + c) or q.mat('grao_al_' + c, C_ALHO[c], .35 if c == 'cru' else .55 if c == 'dourado' else .8), *f_)
def panela_fogo(N, k=lambda t: .75, quem=0): P = boca(quem); panela('panela', tuple(P)); chama(P + [0, 0, -.0155], N, k, r0=.034); luz_panela(P); return P
def pau_mexe(N, P, t0=0, pose=None):
    o = colher_pau(); pose = pose or FI.pose_pau
    for f in range(N): p, M = pose(f / 24 + t0); segue_um(o, P + p, M[:, 0], f, tuple(M[:, 2]))
    return o
def mae_mexe(N, P, t0=0, **k):
    """mãe no fogão com a mão direita na colher de pau"""
    L = L_FOGAO; M = mae(L.pos, 180); poe_avental(M)
    def pm(t): p, W = FI.pose_pau(t + t0); X = W[:, 0]; M.em_pe(t, L.pos, 180, frente=k.get('frente', 9), cabeca=k.get('cabeca', (24, 0, 0))); punho(M, L, 'r', P + p + X * .205, X, L.E * .9 + L.F * .35, .0075); pousa(M, L, 'l', L(.24, .30, BA + .016), L.F * .9 + L.E * .2)
    M.gravar(0, N - 1, pm); return M
@E.cena('b30', dur(30))
def b30(cache):
    N = dur(30); s = cozinha(N); P = F8(-.02, -.18); tabua(tuple(P), 4); z = P[2] + .0262; c0 = np.array([P[0] - .01, P[1] - .012, z]); cabeca('cab', (P[0] + .10, P[1] + .075, z), 40); g = np.random.default_rng(7); n = 210; FR = 5.2; x_ = lambda t: .024 - .052 * sv(t, .3, 3.4) if t < 3.55 else .026 - .054 * sv(t, 3.7, 6.0); al = lambda t: .0004 + .016 * abs(math.sin(math.pi * FR * t)) ** .8
    d1, d2 = dente('d1', 1.5, False, 1), dente('d2', 1.4, False, 4)
    for k, (o, y) in enumerate(((d1, -.006), (d2, .012))):                                      # os dentes vão encurtando na frente da faca
        for f in range(N): t = f / 24; r = 1 - sv(t, .25, 3.35); r = max(.03, (x_(t) + .026) / .052) if t < 3.5 else .0; o.location = V(*c0) + V(-.026 + .024 * r, y, .0095 * (1 if r > .03 else -9)); o.scale = (max(.02, r), 1, 1); o.rotation_euler = (0, 0, .08 * (1 - 2 * k)); [o.keyframe_insert(c, frame=f) for c in ('location', 'scale')]
    px = np.sort(g.uniform(-.027, .027, n))[::-1]; pt = np.stack([px + g.normal(0, .002, n), g.normal(.003, .0115, n), g.uniform(.0006, .0042, n)], 1); sh = np.array_split(np.arange(n), 14)
    for k, ix in enumerate(sh):
        L_ = cubinhos(f'pk{k}', pt[ix] + c0, .0052, m_picado(), k, .8)[:1]; xm = px[ix].mean()
        for o in L_:
            for f in range(N): o.hide_render = not (f / 24 > 3.5 or x_(f / 24) < xm + .001); o.keyframe_insert('hide_render', frame=f)
    fa = faca(); M = mae(L_ILHA.pos, 0); poe_avental(M); L = L_ILHA; pf = lambda t: c0 + [x_(t), 0, al(t)]; dire = np.array([0., 1, 0]); inc = lambda t: un([.0, 1, .02 + .55 * al(t) / .016 * .25])
    def pm(t): M.em_pe(t, L.pos, 0, frente=12, cabeca=(32, 0, 0)); q0 = pf(t) + inc(t) * .115 + Z * .026; punho(M, L, 'r', q0, -inc(t), (1, 0, -.25), .012, cot=-L.E * .8 - Z * .5); pousa(M, L, 'l', c0 + [min(-.028, x_(t) - .034) - .040, .020, .030], (.72, -.55, -.42), pa=(.35, 0, -1), pose='solta', cot=L.E * .9 - Z * .3)
    M.gravar(0, N - 1, pm); MAE_.rosto(M, [(0, .3)], [(0, .05)], [(0, .02)], (2.6,))
    for f in range(N): t = f / 24; segue_um(fa, pf(t) + inc(t) * .055, inc(t), f, (0, 0, 1))
    luz_comida(P + [0, 0, .04], .9, -.05); luz_rosto((.5, -1.0, 1.9), (0, .3, 1.35), 7); m = c0 + [0, 0, .012]; cam(N, [(0, 3.5, m + [.17, -.19, .055], m + [.10, -.20, .050], m + [.006, 0, 0], m + [-.008, 0, 0], 50, m, 5), (3.5, 20, m + [.10, -.16, .17], m + [.03, -.17, .14], m, m, 46, m, 5)])
@E.cena('b31', dur(31))
def b31(cache):
    N = dur(31); s = cozinha(N); T = 2.7
    for f in range(N): hora_em(s['relogio'], 11, 32, f / 24, f)
    P = panela_fogo(N); ol = OLEO(); a, b = T + .35, T + 2.3; R_ = lambda t: .0745 * sv(t, a + .1, b + 1.6) ** .72; poca('ol', N, P + [0, 0, FP + .0002], R_, ol); fio('fo', N, P + [.012, .01, .24], (-.03, 0, -.3), lambda t: P[2] + FP + .001, ol, .0032, a - .25, b, 2); r = np.array(REL); luz_comida(P + [0, 0, .04], .9, -.05); m = P + [0, 0, FP]; liquido_calmo(); cam(N, [(0, T, r + [-.20, -.95, -.12], r + [-.04, -.70, -.03], r, r, 45, r, 5), (T, 30, m + [.05, -.16, .33], m + [-.03, -.10, .24], m + [0, .005, 0], m + [0, .004, 0], 40, m, 5)])
def alho_na_panela(N, P, cor='cru', t0=None, n=64, semente=5, k=lambda t: .9):
    """pedacinhos de alho no óleo, com borbulhas; t0 = quando caem (None = já estão lá)"""
    g = np.random.default_rng(semente); a = g.uniform(0, 6.28, n); d = .058 * np.sqrt(g.random(n)); pt = np.stack([d * np.cos(a), d * np.sin(a), np.full(n, .0014)], 1); te = np.full(n, -9.) if t0 is None else t0 + np.sort(g.uniform(0, .55, n)); ob_ = cubinhos('picado', np.zeros((n, 3)), .0056, m_picado(cor), semente, .8)
    return pt, te
@E.cena('b32', dur(32))
def b32(cache):
    N = dur(32); s = cozinha(N); P = panela_fogo(N); B0 = P + [0, 0, FP + .0004]; ol = OLEO(); poca('ol', N, B0, lambda t: .0745, ol); g = np.random.default_rng(5); n = 70; a = g.uniform(0, 6.28, n); d = .046 * np.sqrt(g.random(n)); pt = np.stack([d * np.cos(a) - .004, d * np.sin(a) - .008, np.full(n, .0016)], 1); te = np.sort(g.uniform(.28, .85, n)); m_ = m_picado()
    for i in range(n):
        o = cubinhos(f'p{i}', np.zeros((1, 3)), .0058 * g.uniform(.75, 1.2), m_, i, .8)[0]; sp = g.uniform(-12, 12, 3)
        for f in range(N): t = f / 24 - te[i]; q_ = max(0, -t); z = min(.20, 1.2 * q_ + 4.9 * q_ * q_) if t < 0 else 0; vi = .00035 * math.sin(t * 34 + i) if t > 0 else 0; o.location = V(*B0) + V(*pt[i]) + V(vi, vi * .7, z); o.rotation_euler = [c * -q_ for c in sp]; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    chiado('chi', N, B0, pt, te, ol, 11); gotas('res', N, [(float(te[i % n] + g.uniform(0, 1.2)), B0 + pt[i % n], (g.uniform(-.12, .12), g.uniform(-.12, .12), g.uniform(.25, .7)), g.uniform(.0003, .0007)) for i in range(120)], ol, chao=B0[2] + .001); luz_comida(P + [0, 0, .02], .9, -.05); m = B0 + [0, 0, .003]; liquido_calmo(); cam(N, [(0, 30, m + [.075, -.085, .16], m + [.030, -.070, .115], m, m + [0, -.004, 0], 50, m, 4)])
@E.cena('b33', dur(33))
def b33(cache):
    N = dur(33); s = cozinha(N); P = panela_fogo(N); B0 = P + [0, 0, FP + .0004]; ol = OLEO(); poca('ol', N, B0, lambda t: .0745, ol); g = np.random.default_rng(5); n = 90; a = g.uniform(0, 6.28, n); d = .058 * np.sqrt(g.random(n)); pt = np.stack([d * np.cos(a), d * np.sin(a), np.full(n, .0018)], 1); cubinhos('al', pt + B0, .0058, m_picado(), 5, .8); chiado('chi', N, B0, pt, np.full(n, -9.), ol, 6); T = 2.6; A = menino(CAD, 180); LM = L_MESA; nar = LM(.16, 0, 1.13); cam_ = [P + [0, -.10, .16], np.array([.25, .95, 1.55]), np.array([-.10, .10, 1.52]), nar + [.10, .70, .16], nar + [.02, .10, -.02]]; tk = [0, 1.6, 3.4, 5.4, 6.6]; ce = lambda t: np.array([np.interp(t, tk, [c[j] for c in cam_]) for j in range(3)]) + [.05 * math.sin(t * 3.1), 0, .035 * math.sin(t * 4.3)]
    vapor(N, lambda f: tuple(ce(f / 24 + 1.0)) if f / 24 < 3.7 else (0, 0, -9), k=.040, sig=3.2, larg=.018, dura=30); vapor(N, lambda f: tuple(P + [0, 0, .06]) if f / 24 < 2.5 else (0, 0, -9), k=.045, sig=1.3, larg=.05, dura=40, semente=3); TC = 5.2
    def ex(A, t): pass
    co = colher('colh', .0225, .0165); Q_ = LM(.33, -.10, MESA[2] + .060)
    def pm(A, t): u = sv(t, TC, TC + .28); senta(A, LM, t, frente=8 + 3 * sv(t, 6.3, 7.2), baixa=-4 + 6 * (1 - u), cabeca=(0, 0, 0)) if False else senta(A, LM, t, frente=8 + 4 * sv(t, 6.3, 7.2), baixa=8 - 14 * u); punho(A, LM, 'r', Q_, Z, LM.F * .2 + LM.E * .9, .0045); pousa(A, LM, 'l', LM(.30, .13, MESA[2] + .012), LM.F * .9 - LM.E * .3)
    A.gravar(0, N - 1, lambda t: pm(A, t)); [segue_um(co, Q_ + Z * .080, -Z, f, (0, 1, 0)) for f in (0, N - 1)]; rosto(A, [(0, .05), (TC + .3, .1), (TC + 1.2, .85)], [(0, .03), (99, .03)], (4.6, 7.3), [(0, .05), (TC + .1, .6)]); A.olhar(0, (.25, -1.05, .75)); A.olhar(int(24 * TC), (.25, -1.05, .75)); A.olhar(int(24 * TC) + 4, (0, 1.2, 1.4)); veste(A, cache, 'b33'); luz_rosto((-.6, -.9, 1.7), (CAD[0], CAD[1], 1.1), 8, nome='r2'); luz_comida(P + [0, 0, .04], .7, .0); m = P + [0, 0, FP]; h_ = LM(.05, 0, 1.17); luz_panela(P, 1.0); liquido_calmo(); cam(N, [(0, T, m + [.03, -.10, .19], m + [.05, -.17, .30], m + [0, .006, 0], m + [0, 0, .02], 44, m, 5), (T, 5.0, (.28, .95, 1.60), (.02, -.35, 1.45), tuple(h_), tuple(h_), 32, lambda t: h_, 6), (5.0, 30, h_ + [.26, .90, .06], h_ + [.14, .72, .02], h_ + [0, 0, -.02], h_ + [0, 0, 0], 44, h_ + [0, .08, 0], 4.5)])
@E.cena('b34', dur(34))
def b34(cache):
    N = dur(34); s = cozinha(N); L = [F8(-.135, -.15), F8(0, -.16), F8(.135, -.15)]; T = 1.6; g = np.random.default_rng(3)
    for k, (p, c) in enumerate(zip(L, ('cru', 'dourado', 'queimado'))): prato(f'pi{k}', tuple(p), cor=(58, 108, 136), k=.52); n = 330; d = .027 * np.sqrt(g.random(n)); a = g.uniform(0, 6.28, n); pt_ = np.stack([d * np.cos(a), d * np.sin(a), .0040 + g.uniform(0, 1, n) * .012 * (1 - (d / .029) ** 2)], 1) + p; mm_ = [m_picado(c)] * 3 if c == 'cru' else [m_picado(c), C.verniz(q.mat('grao_al_%s2' % c, {'dourado': (226, 160, 70), 'queimado': (30, 18, 12)}[c], .6), .2, .4), C.verniz(q.mat('grao_al_%s3' % c, {'dourado': (244, 206, 128), 'queimado': (92, 50, 24)}[c], .6), .2, .4)]; [cubinhos(f'al{k}_{w}', pt_[w::3], .0043, mm_[w], k * 3 + w, .7) for w in range(3)]
    l = brilha(E.preenche('meio', tuple(L[1] + [.0, -.12, .34]), tuple(L[1]), .1, .06, (1, .86, .55)))
    for f in range(N): t = f / 24; l.data.energy = .1 + 3.4 * sv(t, T, T + .5) * (1 - .7 * sv(t, 3.6, 4.4)); l.data.keyframe_insert('energy', frame=f)
    vapor(N, lambda f: tuple(L[2] + [0, 0, .016]), k=.020, sig=.35, larg=.010, dura=40); luz_comida(L[1] + [0, 0, .02], .9, -.08); z = np.array([0, 0, .012]); cam(N, [(0, 3.6, L[0] + [.02, -.19, .10], L[1] + [.02, -.17, .085], L[0] + z, L[1] + z, 50, None, 5), (3.6, 30, L[1] + [.10, -.20, .09], L[2] + [.01, -.15, .075], L[2] + z + [-.03, 0, 0], L[2] + z, 50, None, 5)])
@E.cena('b35', dur(35))
def b35(cache):
    N = dur(35); s = cozinha(N); P = panela_fogo(N); Q = fisica('cascata'); graos('ar', Q, 'cru', 'cru', desloca=P, t0=6); x = xicara('xic'); T = .25; B0 = P + [0, 0, FP + .0002]; poca('ol', N, B0, lambda t: .0745, OLEO(), esp=.0008); g = np.random.default_rng(6); n = 80; a = g.uniform(0, 6.28, n); d = .066 * np.sqrt(g.random(n)); cubinhos('al', np.stack([d * np.cos(a), d * np.sin(a), np.full(n, .0018)], 1) + B0, .0056, m_picado('dourado'), 5, .8)
    for f in range(N): t = f / 24; th = 70 + 52 * sv(t, .0, 1.6) - 60 * sv(t, 3.0, 3.6); w = giro((0, 1, 0), -th); o_ = P + [.020, 0, .262] - w @ np.array([-.040, 0, .078]) + [.10 * sv(t, 3.1, 3.7), 0, 0]; o_, x_ = o_, w; x.rotation_mode = 'QUATERNION'; x.rotation_quaternion = Matrix(x_.tolist()).to_quaternion(); x.location = o_; x.keyframe_insert('location', frame=f); x.keyframe_insert('rotation_quaternion', frame=f)
    vapor(N, lambda f: tuple(P + [0, 0, .03]) if f > 14 else (0, 0, -9), k=.045, sig=.5, larg=.05, dura=34); luz_comida(P + [0, 0, .06], .9, -.12); m = P + [0, 0, .02]; cam(N, [(0, 2.1, m + [-.14, -.30, .32], m + [-.10, -.26, .17], m + [.01, 0, .20], m + [0, 0, .03], 42, m + [0, 0, .06], 5), (2.1, 30, m + [.075, -.115, .215], m + [.045, -.100, .170], m, m, 40, m, 5)])
def segura_chaleira(M, L, l, ch_pose, solta=False):
    """mão na alça: a alça corre na direção do bico; palma para baixo"""
    o, w = ch_pose; punho(M, L, l, o + w @ np.array([0, 0, .200]), w @ np.array([1., 0, 0]), -(w @ np.array([0, 0, 1.])), .0115, cot=L.E * (-.9 if l == 'r' else .9) - Z * .5)
@E.cena('b36', dur(36))
def b36(cache):
    N = dur(36); s = cozinha(N); vira_ima(s['imas'], 1, .6, N, .42); luz_gel(); T = 3.0; P = panela_fogo(N); Q = fisica('mexe'); graos('ar', dict(c=Q['c'][-1:], u=Q['u'][-1:], L=Q['L']), 'cru', 'oleo', desloca=P); ch = chaleira('chaleira'); bico = np.array([.160, 0, .124]); L = L_FOGAO; M = mae(L.pos, 180); poe_avental(M); TF = T + 1.45
    def pose(t): v = sv(t, T + .1, TF); r = t - TF; tr = .012 * math.exp(-r * 6) * math.sin(r * 30) if r > 0 else 0; w = giro(Z, 180 - 8) @ giro((0, 1, 0), 26 * v * (1 - .72 * sv(t, TF + .02, TF + .30)) + tr * 300); return P + [.26 * (1 - v) + .012 + tr + .05 * sv(t, TF + .4, TF + 1.6), .0, .235] - w @ bico, w
    segue(ch, pose, N)
    def pm(t): M.em_pe(t, L.pos, 180, frente=6 - 5 * sv(t, TF, TF + .25), cabeca=(18, 0, 0)); segura_chaleira(M, L, 'r', pose(t)); pousa(M, L, 'l', L(.24, .30, BA + .016), L.F * .9 + L.E * .2)
    M.gravar(0, N - 1, pm); MAE_.rosto(M, [(0, .1)], [(0, .1), (TF, .9)], [(0, .03), (TF, .25)], (T + .4,)); luz_comida(P + [0, 0, .10], .8, -.05); i_ = np.array(ima_pos(1)); m = P + [.06, 0, .17]; cam(N, [(0, T, i_ + [.12, -.52, .03], i_ + [0, -.27, 0], i_ + [-.04, 0, 0], i_, 46, i_, 4), (T, 30, m + [-.34, -.46, .16], m + [-.17, -.34, .10], m, m + [-.02, 0, 0], 42, m + [0, 0, .02], 5)])
@E.cena('b37', dur(37))
def b37(cache):
    N = dur(37); s = cozinha(N); T = 3.0; tp = np.array([-.20, 1.36, BA + .003]); R, B = timer(tuple(tp), 0, 1.0)
    for f in range(N): t = f / 24; gira(B, 12 * sv(t, .35, 1.2) - 10 * sv(t, 1.35, 2.1), f)
    P = panela_fogo(N, lambda t: .7); graos('ar', fisica('mexe'), 'cru', 'oleo', desloca=P); pau_mexe(N, P); M = mae_mexe(N, P); MAE_.rosto(M, [(0, .35)], [(0, .05)], [(0, .02)], (4.0,)); vapor(N, lambda f: tuple(P + [0, 0, .03]), k=.04, sig=.35, larg=.05, dura=40); luz_comida(P + [0, 0, .06], .9, -.08); tm = tp + [0, 0, .035]; brilha(E.preenche('tim', tuple(tm + [-.3, -.5, .4]), tuple(tm), 4, .3, (1, .95, .88))); m = P + [0, 0, .02]; an = lambda t: .9 + t * .30; cam(N, [(0, T, tm + [-.10, -.27, .10], tm + [.02, -.24, .07], tm, tm, 46, tm, 5), (T, 30, m + [-.20, -.12, .27], m + [-.06, -.21, .22], m, m, 40, m, 5)])
@E.cena('b38', dur(38))
def b38(cache):
    N = dur(38); s = cozinha(N); P = panela_fogo(N, lambda t: .7); graos('ar', fisica('mexe'), 'cru', 'oleo', desloca=P); pau_mexe(N, P); vapor(N, lambda f: tuple(P + [0, .03, .03]), k=.03, sig=.25, larg=.05, dura=40); luz_comida(P + [0, 0, .03], 1.0, -.05); brilha(E.preenche('den', tuple(P + [-.05, -.10, .34]), tuple(P), 2.0, .10, (1, .96, .90))); m = P + [0, 0, FP + .006]; cam(N, [(0, 3.2, m + [-.10, -.150, .27], m + [-.05, -.125, .20], m, m + [.0, .01, 0], 44, m, 5), (3.2, 6.2, m + [.115, -.050, .150], m + [.080, -.085, .125], m + [-.01, .010, .0], m + [-.01, .005, .0], 40, m, 5), (6.2, 30, m + [.02, -.12, .22], m + [-.02, -.10, .19], m, m, 42, m, 5)])
@E.cena('b39', dur(39))
def b39(cache):
    N = dur(39); s = cozinha(N); P = panela_fogo(N, lambda t: .7); graos('ar', fisica('mexe'), 'cru', 'oleo', desloca=P); pau_mexe(N, P); luz_comida(P + [0, 0, .03], .8, -.05); T = 2.3; A = menino(CAD, 180); LM = L_MESA; c_ = colher_na_mao(A, LM, N); rosto(A, [(0, .35)], [(0, .03), (99, .03)], (), [(0, .5)]); A.olhar(0, (.2, 1.2, 1.35)); [A.estado(0, 0, .1)]; veste(A, cache, 'b39')
    luz_rosto((-.6, -.9, 1.7), (CAD[0], CAD[1], 1.1), 8, nome='r2'); m = P + [0, 0, FP + .006]; h_ = LM(.05, 0, 1.17); cam(N, [(0, T, m + [.055, -.060, .060], m + [.030, -.066, .046], m + [-.01, .015, .002], m + [-.01, .01, .002], 44, m, 5), (T, 30, h_ + [-.22, .80, .05], h_ + [-.16, .66, .03], h_ + [0, 0, -.02], h_ + [0, 0, -.01], 44, h_ + [0, .08, 0], 4)])
def agua_cai(N, P, T, dur_=2.2, nivel=.052):
    """água quente cai de uma vez no arroz refogado: nível sobe, espuma de bolhas e nuvem de vapor"""
    Q = fisica('mexe'); graos('ar', dict(c=Q['c'][-1:], u=Q['u'][-1:], L=Q['L']), 'cru', 'oleo', desloca=P); ag = AGUA(); C_ = P + [.030, .0, .215]; nv = lambda t: FP + (nivel - FP) * sv(t, T, T + dur_) if t > T else -.05; tampo('ag', N, P, lambda z: float(np.interp(z, [0, .012, .022, .1], [RP * .9, RP * .965, RP - .001, RP - .001])), nv, ag, onda=lambda t: .0030 * sv(t, T, T + .3) * (1 - .5 * sv(t, T + dur_, T + dur_ + 1)), foco=(-.02, 0)); fio('f', N, C_, (-.26, 0, -.12), lambda t: P[2] + max(FP, nv(t)), ag, .0095, T - .2, T + dur_, 3); gotas('g', N, respinga(np.random.default_rng(2), T, T + dur_, 160, P + [-.02, .0, .035], 1.0, .0014), ag, chao=P[2] + .02); bolhas('bo', N, P, 60, nv, t0=T + .1, r=(.0016, .0042)); return C_, nv
@E.cena('b40', dur(40))
def b40(cache):
    N = dur(40); s = cozinha(N); P = panela_fogo(N, lambda t: .8); T = 2.6; C_, nv = agua_cai(N, P, T); ch = chaleira('chaleira'); bico = np.array([.160, 0, .124]); pose = lambda t: ((lambda w: (C_ + [.16 * (1 - sv(t, T - .9, T - .2)) + .16 * sv(t, T + 2.4, T + 3), 0, .02 * (1 - sv(t, T - .9, T - .2))] - w @ bico, w))(giro(Z, 180) @ giro((0, 1, 0), 8 + 28 * sv(t, T - .7, T - .1) - 24 * sv(t, T + 2.3, T + 2.7)))); segue(ch, pose, N); pau_mexe(N, P, 0, lambda t: (FI.pose_pau(min(t, 1.5))[0] + [0, 0, .30 * sv(t, 1.4, 2.0) + 2.0 * sv(t, 1.9, 2.3)], FI.pose_pau(min(t, 1.5))[1]))
    L = L_FOGAO; M = mae(L.pos, 180); poe_avental(M)
    def pm(t): M.em_pe(t, L.pos, 180, frente=4 - 6 * sv(t, T, T + .5), cabeca=(14, 0, 0)); segura_chaleira(M, L, 'r', pose(t)); pousa(M, L, 'l', L(.24, .30, BA + .016), L.F * .9 + L.E * .2)
    M.gravar(0, N - 1, pm); [vapor(N, lambda f, k=k: tuple(P + [.03 * math.cos(k * 2.1), .03 * math.sin(k * 2.1), .06]) if T + .05 + .08 * k < f / 24 < T + 2.9 else (0, 0, -9), k=.13, sig=3.8, larg=.055, dura=58, semente=k + 1) for k in range(3)]; luz_comida(P + [0, 0, .08], 1.0, -.08); brilha(E.preenche('cv', tuple(P + [-.25, .30, .55]), tuple(P + [0, 0, .25]), 26, .3, (1, .98, .95))); m = P + [0, 0, .03]; cam(N, [(0, T - .3, m + [.05, -.13, .16], m + [.02, -.14, .13], m, m, 42, m, 5), (T - .3, T + 1.5, m + [-.26, -.36, .16], m + [-.20, -.36, .17], m + [0, 0, .07], m + [0, 0, .09], 40, m + [0, 0, .06], 6), (T + 1.5, 30, m + [-.58, -.16, .03], m + [-.66, -.13, .12], m + [0, 0, .15], m + [0, 0, .27], 34, m + [0, 0, .1], 7)])
@E.cena('b41', dur(41))
def b41(cache):
    N = dur(41); s = cozinha(N); P = panela_fogo(N, lambda t: .8); C_, nv = agua_cai(N, P, -1.2, 1.0); T = .5; L = L_FOGAO; M = mae(L.pos, 180); poe_avental(M); tz = .14
    def pm(t): u = sv(t, T, T + .7); M.em_pe(t, L.pos, 180, frente=6 - 17 * u, cabeca=(6 - 10 * u, 0, 20 * u)); pousa(M, L, 'r', L(.20 - .02 * u, -.32, BA + .016), L.F * .9 - L.E * .2, w=1); p = L(.16, .26, 1.18 + .06 * u + .012 * math.sin(t * 15) * sv(t, 2.6, 2.9)); M.braco('l', p, L.E * .8 - Z * .6, un(Z * .9 + L.E * .35 + L.F * .1), un(L.F * .9 + L.E * .1), pose='solta', ombro=2)
    M.gravar(0, N - 1, pm); MAE_.rosto(M, [(0, .3), (2, .55)], [(0, .2), (T + .3, .5)], [(0, .03)], (T + .25, T + .6, 3.6)); [vapor(N, lambda f, k=k: tuple(P + [.03 * math.cos(k * 2.1), .02 + .03 * math.sin(k * 2.1), .10]), k=.14, sig=(3.4, 2.8, 2.4)[k], larg=.055, dura=64, semente=k + 1) for k in range(3)]; luz_comida(P + [0, 0, .08], .8, .0); luz_rosto((-.9, .5, 1.9), tuple(L(0, 0, 1.45)), 1.8, nome='r1'); brilha(E.preenche('cv', tuple(P + [.35, .25, .75]), tuple(P + [0, 0, .4]), 14, .3, (1, .94, .82))); h_ = L(.05, 0, 1.36); cam(N, [(0, 2.6, (-1.05, 1.02, 1.36), (-.92, 1.10, 1.38), (.12, 1.22, 1.26), (.12, 1.22, 1.30), 32, tuple(h_), 6), (2.6, 30, (-.70, 1.62, 1.44), (-.52, 1.62, 1.46), tuple(h_ + [0, 0, .06]), tuple(h_ + [0, 0, .08]), 42, tuple(h_ + [0, .05, .05]), 5)])
