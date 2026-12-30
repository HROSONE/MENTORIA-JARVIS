"""b07 a b13: os cinco ingredientes e a cebola penetra."""
from base_a import *
from liquido import *
ILZ = BA + .001; F8 = lambda x, y: np.array([x, y, ILZ])
def rz_xic(z): return float(np.interp(z, [.006, .015, .036, .078], [.0265, .0318, .0384, .0399]))
def arroz_na_xicara(P, nome='ax', giro_=0):
    """a xícara cheia e nivelada (último quadro da física), parada"""
    x = xicara(nome + '_x', tuple(P), giro_); Q = fisica('xicara'); d = np.hypot(Q['c'][-1][:, 0], Q['c'][-1][:, 1]); ix = np.where((d < .0405) & (Q['c'][-1][:, 2] > .060) & (Q['c'][-1][:, 2] < .0815))[0]; return x, graos(nome, dict(c=Q['c'][-1:, ix], u=Q['u'][-1:, ix], L=Q['L'][ix]), 'cru', 'cru', desloca=P)
@E.cena('b07', dur(7))
def b07(cache):
    N = dur(7); s = cozinha(N); L = [F8(-.44, -.12), F8(-.22, -.16), F8(0, -.12), F8(.22, -.16), F8(.44, -.12)]
    for k, p in enumerate(L):                                                                  # cinco pires vazios chegam deslizando, um por vez
        o = prato(f'pi{k}', tuple(p), k=.62); t0 = .25 + .34 * k
        for f in range(N): t = f / 24; u = min(1, max(0, (t - t0) / .55)); e = 1 - (1 - u) ** 3; o.location = V(*p) + V(0, -.95 * (1 - e), 0); o.rotation_euler = (0, 0, 2.2 * (1 - e)); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    luz_comida(F8(0, -.14), 1.1, .02)
    cam(N, [(0, 2.3, (.05, -.55, 2.06), (.02, -.42, 1.95), (0, -.13, .90), (0, -.13, .90), (32, 31), (0, -.14, .9), 8), (2.3, 9, (.66, -.86, 1.30), (.44, -.90, 1.24), (.10, -.14, .92), (.07, -.14, .92), 32, (0, -.14, .9), 6)])
@E.cena('b08', dur(8))
def b08(cache):
    N = dur(8); s = cozinha(N); P = F8(-.10, -.18); xicara('xic', tuple(P), 30); graos('cr', fisica('xicara'), 'cru', 'cru', desloca=P); pc = pacote(tuple(P + [.175, .16, 0]), -8); fa = faca()
    for f in range(N): t = f / 24; p, _ = FI.pose_faca_x(t); fora = sv(t, 4.0, 4.5) * (1 - sv(t, 6.1, 6.7)); segue_um(fa, P + p + [0, .085, .0002 + .16 * (1 - fora)], (0, -1, 0) if False else (0, 1, .02), f, (0, 0, 1))
    luz_comida(P + [0, 0, .07], .9, -.18); m = P + [0, 0, .072]; cam(N, [(0, 2.5, m + [-.10, -.30, .06], m + [-.04, -.27, .05], m + [.02, 0, .018], m + [.015, 0, .012], 46, m + [0, -.02, .01], 4.5), (2.5, 4.3, m + [.03, -.26, .155], m + [0, -.24, .14], m, m + [0, 0, .004], 52, m + [0, -.01, .01], 4), (4.3, 20, m + [-.05, -.25, .040], m + [.03, -.23, .034], m + [0, 0, .006], m + [0, 0, .004], 50, m + [0, -.02, .008], 4.5)])
@E.cena('b09', dur(9))
def b09(cache):
    N = dur(9); s = cozinha(N); A, B, C_ = F8(-.17, -.14), F8(.02, -.17), F8(.19, -.13); arroz_na_xicara(A, 'ax', 150); xicara('x2', tuple(B), -60); xicara('x3', tuple(C_), -30); ag = AGUA(); T = ((.7, 3.1), (4.3, 6.7)); ch = chaleira('chaleira', (0, 0, 0)); bico = np.array([.160, 0, .124])
    niv = lambda a, b: (lambda t: .0075 + .0635 * sv(t, a + .12, b + .1) if t > a else -.05)
    def onde(t): u = sv(t, 3.25, 4.15); return B * (1 - u) + C_ * u
    inc = SO([(0, 0), (.35, 6), (.75, 24), (3.0, 27), (3.35, 8), (4.0, 8), (4.35, 25), (6.6, 28), (7.0, 4), (20, 0)])
    def pose(t): th = rad(float(inc(t))); w = giro((0, 0, 1), -84) @ giro((0, 1, 0), math.degrees(th)); sobe = .10 * sv(t, 7.0, 7.8); return onde(t) + [-.002, .018, .146 + sobe] - w @ bico, w
    segue(ch, lambda t: pose(t), N)
    for k, (P, (a, b)) in enumerate(zip((B, C_), T)): tampo(f'ag{k}', N, P, rz_xic, niv(a, b), ag, onda=lambda t, a=a, b=b: .0010 * sv(t, a, a + .3) * (1 - sv(t, b, b + .8)) + .00012, foco=(-.002, 0)); fio(f'fi{k}', N, lambda t: onde(t) + [-.002, .018, .146], (.012, -.12, -.10), lambda t, P=P, a=a, b=b: P[2] + max(.008, niv(a, b)(t)), ag, .0052, a, b, k); gotas(f'go{k}', N, respinga(np.random.default_rng(k), a + .1, b, 46, P + [0, 0, .052], .55, .0010), ag, chao=P[2] + .02)
    luz_comida(B + [0, 0, .07], 1.0, -.10); m = B + [.0, 0, .060]; cam(N, [(0, 3.7, m + [-.30, -.42, .26], m + [-.05, -.46, .24], m + [-.03, 0, 0], m + [0, 0, .01], 42, m + [0, -.02, .02], 6), (3.7, 6.9, m + [.36, -.30, .20], m + [.24, -.40, .22], m + [.12, 0, .01], m + [.10, 0, .01], 44, C_ + [0, 0, .08], 5), (6.9, 20, m + [.10, -.52, .28], m + [-.06, -.50, .24], m, m, 40, m, 7)])
@E.cena('b10', dur(10))
def b10(cache):
    N = dur(10); s = cozinha(N); P = F8(0, -.16) + [0, 0, .085]; co = colher('sopa'); ol = OLEO(); segue_um(co, P, (1, -.12, .10), 0); segue_um(co, P + [0, 0, .001], (1, -.12, .10), N - 1); a, b = .35, 2.6; nv = lambda t: -.0070 + .0072 * sv(t, a + .1, b) if t > a + .08 else -.05
    o = tampo('ol', N, P, lambda z: .0222 * math.sqrt(max(.02, min(1, 1 - (min(0, z) / -.0078) ** 1.2))), nv, ol, onda=lambda t: .00035 * sv(t, a, a + .3) * (1 - sv(t, b, b + .7)), oval=.735); o.rotation_euler = (0, rad(-5.7), rad(-6.8)); fio('fo', N, P + [-.002, 0, .20], (0, 0, -.25), lambda t: P[2] + max(-.007, nv(t)), ol, .0030, a - .25, b, 2); oleo(tuple(F8(.17, .06)), 200)
    luz_comida(P, .9, -.12); cam(N, [(0, 1.7, P + [-.06, -.150, .075], P + [-.03, -.135, .060], P + [.004, 0, .004], P + [.004, 0, .002], 55, P + [0, -.008, 0], 5), (1.7, 20, P + [.07, -.140, .030], P + [.02, -.150, .038], P + [.004, 0, .002], P + [.004, 0, 0], 60, P + [0, -.012, 0], 5)])
@E.cena('b11', dur(11))
def b11(cache):
    N = dur(11); s = cozinha(N); P = F8(-.02, -.18); tabua(tuple(P), 4); z = P[2] + .0262; cabeca('cab', (P[0] + .085, P[1] + .055, z), 40); T = 1.55; A = [dente('d1', 1.35, True, 1), dente('d2', 1.25, True, 4)]; al = [np.array([P[0] - .040, P[1] - .010, z + .0108]), np.array([P[0] + .050, P[1] + .030, z + .0100])]
    alt = SO([(0, .20), (1.0, .11), (1.32, .13), (T, .0112), (T + .12, .0122), (T + .5, .014), (2.4, .06), (6, .12)])   # altura da lâmina: o dente nunca passa por dentro dela
    for k, (o, p) in enumerate(zip(A, al)):                                                    # rolam até parar; na pancada o primeiro achata e abre
        bpy.context.view_layer.update(); io = o.matrix_world.inverted(); VT = np.array([(io @ c.matrix_world @ v.co)[:] for c in o.children_recursive if c.type == 'MESH' for v in c.data.vertices]); gy = lambda r: np.array([[math.cos(r), 0, math.sin(r)], [0, 1, 0], [-math.sin(r), 0, math.cos(r)]]); alto = lambda r: -(VT @ gy(r).T)[:, 2].min() + (VT @ gy(r).T)[:, 2].mean()
        ry0 = min(np.linspace(-1.2, 1.2, 97), key=alto)                                        # deitado de verdade: o giro em que o meio do dente fica mais baixo
        for f in range(N):
            t = f / 24; u = min(1, max(0, (t - .08 * k) / (.85 + .15 * k))); e = 1 - (1 - u) ** 2.4; o.location = V(*p) + V(.34 * (1 - e), (.05 if k == 0 else -.15) * (1 - e), .004 * abs(math.sin(e * 14)) * (1 - e)); sz = float(np.clip((float(alt(min(t, T))) - .001) / .027, .34, 1)) if k == 0 and t > 1.32 else 1; ac = (1 - sz) / .66; o.rotation_mode = 'XYZ'; o.rotation_euler = (0, -16 * (1 - e), rad(20 + 50 * k)); o.scale = (1 + .28 * ac, 1 + .45 * ac, sz); o.location.z -= .0108 * (1 - sz); 
            if f < 34: r_ = ry0 - 16 * (1 - e); o.rotation_euler[1] = r_; o.location.z = z + .0002 - (VT @ gy(r_).T)[:, 2].min() + .003 * abs(math.sin(e * 14)) * (1 - e)   # sempre encostado na tábua, nunca dentro dela
            [o.keyframe_insert(c, frame=f) for c in ('location', 'rotation_euler', 'scale')]
    m_, g = M_('casca_alho', (236, 218, 204), .55), np.random.default_rng(6); fl = []
    for k in range(9): a = g.uniform(0, 6.28); l = g.uniform(.004, .009); me = D.meshes.new('lasca'); me.from_pydata([(-l, -l * .5, 0), (0, -l * .6, l * .25), (l, -l * .3, 0), (l * .9, l * .5, 0), (0, l * .6, l * .22), (-l, l * .4, 0)], [], [(0, 1, 4, 5), (1, 2, 3, 4)]); o = q.obj(f'lasca{k}', me, m_, liso=True); v = V(math.cos(a) * g.uniform(.2, .5), math.sin(a) * g.uniform(.2, .5), g.uniform(.3, .8)); v.y = math.copysign(max(.07, abs(v.y) * .5), v.y); v.x *= .7; te = 2 * v.z / 9.8; w_ = g.uniform(-9, 9, 3); w_[:2] = np.round(w_[:2] * te / math.pi) * math.pi / te; fl.append((o, v, w_))
    for o, v, w in fl:
        for f in range(N): t = max(0, f / 24 - T - .02); h = max(0, v.z * t - 4.9 * t * t); x = min(t, 2 * v.z / 9.8); o.location = V(*al[0]) + V(v.x * x, v.y * x + math.copysign(.027, v.y), h - .0078 + (0 if f / 24 > T + .02 else -.4)); o.rotation_euler = [c * x for c in w]; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    gc = np.random.default_rng(3); pt = np.stack([gc.normal(0, .0085, 46), gc.normal(0, .0065, 46), gc.uniform(.0008, .0045, 46)], 1) + [al[0][0], al[0][1], z]; am = cubinhos('amassado', pt, .0064, C.verniz(q.mat('grao_alho', (246, 236, 206), .35), .6, .15), 5, .75)[0]
    for f in range(N): pos = f / 24 > T + .02; am.hide_render = not pos; am.keyframe_insert('hide_render', frame=f); [(setattr(o, 'hide_render', pos), o.keyframe_insert('hide_render', frame=f)) for o in A[0].children]
    fa = faca(); M = mae(L_ILHA.pos, 0); poe_avental(M); L = L_ILHA
    def lam(t): return al[0] + [-.004, 0, -.0108 + float(alt(t))]                             # lâmina deitada em cima do dente
    def pm(t): M.em_pe(t, L.pos, 0, frente=12, cabeca=(30, 0, 0)); c = lam(t); pousa(M, L, 'l', c + [0, .004, .0065 + .02 * (1 - sv(t, T - .25, T - .05))], (-.25, -1, -.10), pose='mesa', cot=L.E * .9 - Z * .2); punho(M, L, 'r', c + [.150, .012, .004], (-1, .02, 0), (0, -.25, -1), .012, cot=-L.E * .9 - Z * .2)
    M.gravar(0, N - 1, pm); MAE_.rosto(M, [(0, .3)], [(0, .05)], [(0, .02)], (.6,))
    for f in range(N): t = f / 24; segue_um(fa, lam(t) + [.080, .024, .001], (1, 0, 0), f, (0, -1, .02))
    luz_comida(P + [0, 0, .04], .9, -.05); luz_rosto((.5, -1.0, 1.9), (0, .3, 1.35), 7); m = P + [-.02, -.01, .03]; cam(N, [(0, T - .12, m + [-.10, -.24, .11], m + [-.07, -.20, .085], m + [.03, .01, .005], m + [.01, 0, .006], 40, m, 5), (T - .12, 9, m + [.045, -.150, .070], m + [.03, -.135, .062], m + [-.005, 0, .008], m + [-.008, 0, .006], 46, al[0], 4)])

@E.cena('b12', dur(12))
def b12(cache):
    N = dur(12); s = cozinha(N); P = F8(.02, -.16) + [0, 0, .075]; co = raiz('cha'); D.objects.remove(co) if False else None; co = colher('cha', .0155, .0115, .0048, .095); X = (1, .10, .08); segue_um(co, P, X, 0); segue_um(co, P, X, N - 1); fa = faca(); T0, T1 = 2.05, 3.15
    c_ = lambda t: -.024 + .050 * sv(t, T0, T1); pl = pilha_sal('sal', N, P, .0150, .0111, -.0002, .0125, .0004, c_); pl.rotation_euler = (0, rad(-4.6), rad(5.7)); saleiro(tuple(F8(-.15, .05)), 20)
    for f in range(N): t = f / 24; fora = 1 - sv(t, T0 - .5, T0 - .1) + sv(t, T1 + .1, T1 + .6); segue_um(fa, P + [c_(t) + .001, .085, -.0425 + .004 * c_(t) / .02 + .07 * fora], (.0, 1, .0), f, (0, 0, -1) if False else (0, 0, 1)); fa.location.z += 0
    g = np.random.default_rng(9); n = 420; ts = np.sort(g.uniform(T0 + .30, T1 - .05, n)); gotas('grs', N, [(t, P + [c_(t) + g.uniform(0, .004), g.uniform(-.009, .009), g.uniform(.001, .006)], (g.uniform(.01, .09), g.uniform(-.05, .05), g.uniform(-.02, .05)), g.uniform(.00022, .00042)) for t in ts], M_('grao_sal', (252, 252, 250), .5), chao=ILZ)
    luz_comida(P, .75, -.12); cam(N, [(0, 1.75, P + [-.05, -.165, .050], P + [-.02, -.150, .040], P + [.004, 0, .005], P + [.004, 0, .004], 58, P + [0, -.006, .004], 5), (1.75, 20, P + [.035, -.140, .055], P + [.005, -.150, .046], P + [.002, 0, .002], P + [.002, 0, .001], 58, P + [0, -.004, .002], 5)])
def cebola(nome='ceb'): o = ph('yellow_onion', (0, 0, 0), 0, 1.0, nome=nome); return o
def lagrima(A, N, t0):
    """uma lágrima por olho: nasce na pálpebra de baixo e desce o rosto"""
    pass
@E.cena('b13', dur(13))
def b13(cache):
    N = dur(13); s = cozinha(N); P = F8(.02, -.14); tabua(tuple(F8(-.20, -.12)), 90); saleiro(tuple(F8(.20, .04)), -21); o = cebola(); r = .036; X = SO([(0, .62), (1.5, .03), (1.75, -.012), (2.1, .004), (2.5, 0), (99, 0)])
    for f in range(N): t = f / 24; x = float(X(t)); a = x / r; o.rotation_mode = 'QUATERNION'; q_ = Matrix(giro((0, 1, 0), math.degrees(a)).tolist()).to_quaternion(); o.rotation_quaternion = q_; o.location = V(P[0] + x, P[1] - .04 * x, P[2] + r) - V(*(np.array(Matrix(giro((0, 1, 0), math.degrees(a)).tolist())) @ np.array([0, 0, r]))); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    A = menino(CAD, 180); LM = L_MESA; colher_na_mao(A, LM, N); rosto(A, [(0, 0.), (99, 0)], [(0, .03), (5.2, .10), (6, .05)], (3.9, 4.6, 5.0, 6.1), [(0, .1), (4.4, .3)], [(0, .1), (4.4, .95)]); A.olhar(0, (.2, .4, 1.1)); veste(A, cache, 'b13'); luz_comida(P + [0, 0, .04], .9, -.05); luz_rosto((-.6, -.9, 1.7), (CAD[0], CAD[1], 1.1), 8, nome='r2'); h_ = LM(.05, 0, 1.17); m = P + [0, 0, .03]
    cam(N, [(0, 3.55, m + [.16, -.46, .13], m + [-.06, -.38, .10], m + [.10, 0, 0], m, 42, lambda t: m + [float(X(t)), 0, 0], 5), (3.55, 20, h_ + [.36, .98, .06], h_ + [.20, .74, .03], h_ + [0, .02, -.03], h_ + [0, 0, .01], 44, h_ + [0, .08, 0], 4)])
