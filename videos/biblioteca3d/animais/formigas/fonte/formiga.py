"""Formiga operária em numpy, peça por peça (rígidas), pronta para andar. Comprimento do corpo ~1.0. Frente = +y, cima = +z.
pecas(nivel) -> {peca: [(material, V, N, U, I)]}; nivel 0 = close (pelos, malha fina), 1 = perto, 2 = multidão"""
import numpy as np, math
from PIL import Image
un = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
ss = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def grade(n, m): i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel(); return np.concatenate([np.stack([i, i + 1, i + m + 1], 1), np.stack([i, i + m + 1, i + m], 1)])
def normais(V, I, solda=None):
    a, b, c = V[I[:, 0]], V[I[:, 1]], V[I[:, 2]]; f = np.cross(b - a, c - a); J = I if solda is None else solda[I]
    N = np.stack([np.bincount(J.ravel(), np.repeat(f[:, k], 3), len(V)) for k in range(3)], 1); N = N if solda is None else N[solda]; return un(N)
def pele(P):
    """P[n, m+1, 3], a coluna final repete a primeira; pontas podem fechar num ponto só. normal para fora"""
    n, m, _ = P.shape; V = P.reshape(-1, 3); I = grade(n, m); so = np.arange(n * m).reshape(n, m); so[:, -1] = so[:, 0]
    for e in (0, -1):
        if np.ptp(P[e], axis=0).max() < 1e-9: so[e] = so[e, 0]
    N = normais(V, I, so.ravel()); c = P.mean((0, 1)); 
    if ((V - np.repeat(P.mean(1), m, 0)) * N).sum() < 0: N = -N; I = I[:, ::-1]
    u, v = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n)); return V, N, np.stack([u, v], -1).reshape(-1, 2), I
def lofa(C, A, B, m=32, exp=2.0, giro=0, topo=None):
    """tubo por centros C[n,3] no plano yz (ou quase), meia largura A (x) e meia altura B; exp = superelipse"""
    C = np.asarray(C, float); n = len(C); t = un(np.gradient(C, axis=0)); X = np.array([1., 0, 0]); X = un(X - t * (t @ X)[:, None]); Z = np.cross(X, t); g = np.linspace(0, 2 * np.pi, m + 1) - np.pi / 2; c, s = np.cos(g), np.sin(g); c = np.sign(c) * np.abs(c) ** (2 / exp); s = np.sign(s) * np.abs(s) ** (2 / exp)
    if topo is not None: s = np.where(s > 0, s * topo, s)
    return C[:, None] + X[:, None] * (np.asarray(A)[:, None] * c)[..., None] + Z[:, None] * (np.asarray(B)[:, None] * s)[..., None]
def curva(xs, ys, n):
    """interpola suave (hermite monótono simples)"""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float); x = np.linspace(xs[0], xs[-1], n); return hermite(xs, ys, x)
def hermite(xs, ys, x):
    d = np.diff(ys) / np.diff(xs); m = np.r_[d[0], (d[1:] + d[:-1]) / 2 * (d[1:] * d[:-1] > 0), d[-1]]; i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2); h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h; return (2 * t**3 - 3 * t**2 + 1) * ys[i] + (t**3 - 2 * t**2 + t) * h * m[i] + (-2 * t**3 + 3 * t**2) * ys[i + 1] + (t**3 - t**2) * h * m[i + 1]
def corpo(y, a, b, z, n, m, exp=2.0, pontas=True, topo=None):
    """sólido ao longo de y: tabelas de y, meia largura, meia altura, altura do centro"""
    t = np.linspace(0, 1, n); t = (1 - np.cos(np.pi * t)) / 2 if pontas else t; Y = y[0] + (y[-1] - y[0]) * t; f = lambda q: hermite(np.asarray(y, float), np.asarray(q, float), Y)
    A, B = np.maximum(f(a), 0), np.maximum(f(b), 0)
    if pontas: e = np.sqrt(np.clip(1 - np.clip(1 - t / .10, 0, 1) ** 2, 0, 1)) * np.sqrt(np.clip(1 - np.clip(1 - (1 - t) / .10, 0, 1) ** 2, 0, 1)); A, B = A * e, B * e
    P = lofa(np.stack([Y * 0, Y, f(z)], 1), A, B, m, exp, topo=topo); return P
def elips(c, r, R=np.eye(3), n=24, m=32):
    th = np.linspace(0, np.pi, n); g = np.linspace(0, 2 * np.pi, m + 1); P = np.stack([np.sin(th)[:, None] * np.cos(g), np.sin(th)[:, None] * np.sin(g), np.cos(th)[:, None] * np.ones(m + 1)], -1) * r; return P @ np.asarray(R).T + c
def rot(x=0, y=0, z=0):
    x, y, z = map(math.radians, (x, y, z)); c, s = math.cos, math.sin; X = np.array([[1, 0, 0], [0, c(x), -s(x)], [0, s(x), c(x)]]); Y = np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]); Z = np.array([[c(z), -s(z), 0], [s(z), c(z), 0], [0, 0, 1]]); return Z @ Y @ X
def cano(P, r, m=10):
    """tubo por pontos quaisquer"""
    P = np.asarray(P, float); r = np.asarray(r, float); t = un(np.gradient(P, axis=0)); ref = np.array([0, 0, 1.]) if abs(t[:, 2]).mean() < .8 else np.array([1., 0, 0]); a = un(np.cross(t, ref)); b = np.cross(t, a); g = np.linspace(0, 2 * np.pi, m + 1); return P[:, None] + (np.cos(g)[None, :, None] * a[:, None] + np.sin(g)[None, :, None] * b[:, None]) * r[:, None, None]
def seg(L, r, n, m, rz=None, dobra=0.):
    """membro ao longo de +y, de 0 a L: r = tabela [(t, raio)]"""
    t = np.linspace(0, 1, n); T, Rr = np.array(r).T; R_ = hermite(T, Rr, t); e = np.sqrt(np.clip(1 - np.clip(1 - t * L / R_[0], 0, 1) ** 2, 0, 1)) * np.sqrt(np.clip(1 - np.clip(1 - (1 - t) * L / R_[-1], 0, 1) ** 2, 0, 1)); C = np.stack([t * 0, t * L, dobra * np.sin(np.pi * t) * L], 1); return lofa(C, R_ * e, R_ * e * (rz or 1), m)
RP = np.random.default_rng(4)
def pelos(V, N, I, n, L, r, inclina=(0, -.6, 0), sel=None):
    n = max(4, int(n * .5)); r = r * .8
    """pelos finos: cones de 3 lados e 3 trechos, espalhados por área"""
    a, b, c = V[I[:, 0]], V[I[:, 1]], V[I[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    if sel is not None: ar = ar * sel((a + b + c) / 3)
    k = RP.choice(len(I), n, p=ar / ar.sum()); u = RP.random((n, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); p = a[k] + (b[k] - a[k]) * u[:, :1] + (c[k] - a[k]) * u[:, 1:]; q = un(N[I[k, 0]] + N[I[k, 1]] + N[I[k, 2]]); d = un(q + np.array(inclina) + RP.normal(0, .16, (n, 3))); d2 = un(d + np.array(inclina) * .7 - q * .25); l = L * RP.uniform(.55, 1.25, n)[:, None]
    e = un(np.cross(d, RP.normal(size=(n, 3)))); f = np.cross(d, e); g = np.array([0, 2.094, 4.189]); O = []
    for t, k_ in ((-.05, 1.), (.5, .62), (1., .06)): c_ = p + (d * min(t, .5) + d2 * max(0, t - .5)) * l; O.append(c_[:, None] + (np.cos(g)[None, :, None] * e[:, None] + np.sin(g)[None, :, None] * f[:, None]) * r * k_)
    W = np.stack(O, 1).reshape(-1, 3); NN = np.tile((np.cos(g)[None, :, None] * e[:, None] + np.sin(g)[None, :, None] * f[:, None])[:, None], (1, 3, 1, 1)).reshape(-1, 3); J = []
    for s in range(2):
        for j in range(3): j2 = (j + 1) % 3; J += [[s * 3 + j, s * 3 + j2, s * 3 + 3 + j2], [s * 3 + j, s * 3 + 3 + j2, s * 3 + 3 + j]]
    J = (np.array(J)[None] + np.arange(n)[:, None, None] * 9).reshape(-1, 3); return W, NN, np.tile(np.array([.5, .5]), (len(W), 1)), J
def junta(L):
    k = 0; O = [[], [], [], []]
    for V, N, U, I in L: O[0].append(V); O[1].append(N); O[2].append(U); O[3].append(I + k); k += len(V)
    return tuple(np.concatenate(o) for o in O)
def espelha(m): V, N, U, I = m; s = np.array([-1, 1, 1]); return V * s, N * s, U, I[:, ::-1]
# ------- medidas
PESC = np.array([0, .135, .010])                      # pescoço (no referencial do tórax)
PEC = np.array([0, -.185, -.030])                     # pecíolo
GAS = np.array([0, -.078, .004])                      # gáster, no referencial do pecíolo
ANT = np.array([.042, .128, .034])                    # base da antena na cabeça
COXA = [np.array([.046, .092, -.044]), np.array([.050, -.012, -.056]), np.array([.048, -.105, -.054])]
FEM = [.205, .225, .275]; TIB = [.175, .195, .255]; TAR = [.150, .175, .215]
ESC = .235; FUN = .30                                  # antena: escapo e funículo
def pecas(nivel=0):
    f = {0: 1., 1: .5, 2: .26}[nivel]; q = lambda n, mi=5: max(mi, int(round(n * f))); G = {}; H = nivel == 0
    # ---- cabeça: larga atrás, bochechas cheias, frente estreitando
    y = [-.012, .015, .05, .09, .125, .155, .178]; P = corpo(y, [.050, .092, .112, .108, .094, .076, .052], [.040, .068, .079, .076, .064, .048, .030], [.004, .004, .002, -.002, -.010, -.020, -.028], q(80, 14), q(96, 14), 2.25)
    x_, y_, z_ = P[..., 0], P[..., 1], P[..., 2]; P[..., 1] = y_ + .030 * np.exp(-(y_ / .035) ** 2) * (np.abs(x_) / .09) ** 2 * -1 * (z_ > -9) + .014 * np.exp(-(x_ / .035) ** 2) * ss(.05, -.01, y_)         # canto de trás em coração
    s = np.exp(-((np.abs(x_) - .040) / .020) ** 2 - ((y_ - .128) / .026) ** 2) * (z_ > .0); P[..., 2] = z_ - .010 * s + .007 * np.exp(-(x_ / .016) ** 2 - ((y_ - .13) / .035) ** 2) * (z_ > 0)            # fossas das antenas e testa
    cab = pele(P); L = [('quit_cab', *cab)]
    # olhos compostos
    for sg in (-1, 1): R = rot(0, sg * 62, 0) @ rot(0, 0, sg * 12); L.append(('olho', *pele(elips(np.array([sg * .0985, .066, .030]), np.array([.021, .029, .0125]), R, q(30, 8), q(40, 10)))))
    # clípeo (placa acima da boca) e boca
    L.append(('quit_cab', *pele(elips(np.array([0, .160, -.018]), np.array([.045, .026, .026]), rot(-18), q(20, 6), q(30, 8)))))
    for sg in (-1, 1): L.append(('quit_perna', *pele(elips(np.array([sg * .042, .127, .036]), np.array([.013, .013, .0085]), rot(-25), q(14, 5), q(20, 7)))))        # anel onde a antena entra
    if nivel < 2:
        for sg in (-1, 1): L.append(('quit_perna', *pele(cano(np.array([[sg * .018, .150, -.045], [sg * .024, .165, -.066], [sg * .020, .182, -.080], [sg * .013, .196, -.084]]), [.0045, .004, .0035, .002], 7))))
    if H: L.append(('pelo', *pelos(*cab[:2], cab[3], 420, .030, .00085, (0, .45, .1), lambda c: 1. * (np.abs(c[:, 0]) < .1)))); L.append(('pelo', *pelos(*cab[:2], cab[3], 60, .055, .0011, (0, .7, 0), lambda c: (c[:, 1] > .13) * 1.)))
    G['cabeca'] = L
    # ---- mandíbula direita (articula em (.045,.150,-.034)), aponta para a frente e para dentro, com dentes
    n = q(34, 9); t = np.linspace(0, 1, n); C = np.stack([.012 * np.sin(np.pi * t) - .040 * t ** 1.7, .088 * t, -.010 * t], 1); A = hermite(np.array([0, .25, .6, .85, 1]), np.array([.013, .017, .023, .018, .004]), t); B = hermite(np.array([0, .3, .7, 1]), np.array([.013, .012, .0085, .003]), t); P = lofa(C, A, B, q(26, 8), 2.0); den = P[..., 0] < C[:, :1] - A[:, None] * .35; P[..., 0] -= den * (.0060 * np.abs(np.sin(t * np.pi * 5.5)) * ss(.35, .6, t))[:, None]; mand = pele(P); G['mandD'] = [('quit_mand', *mand)]; G['mandE'] = [('quit_mand', *espelha(mand))]
    # ---- tórax (mesossoma): pronoto alto, cintura no meio, propódeo caindo
    y = [-.185, -.165, -.13, -.09, -.045, -.02, .02, .06, .10, .128, .142]; P = corpo(y, [.026, .040, .050, .052, .046, .048, .058, .067, .060, .040, .026], [.030, .044, .054, .056, .053, .056, .066, .072, .062, .040, .026], [-.028, -.022, -.012, -.004, .000, .002, .006, .008, .008, .010, .010], q(90, 14), q(72, 12), 2.3)
    Y = P[..., 1]; Z = P[..., 2]; cr = np.exp(-((Y + .032) / .008) ** 2) * .008 + np.exp(-((Y - .030) / .005) ** 2) * .0035 * (Z > 0); k = 1 - cr / .06; P[..., 0] *= k; P[..., 2] = (Z - .002) * k + .002; sul = np.exp(-((Z + .012 + .15 * (Y + .03)) / .006) ** 2) * .004 * (np.abs(P[..., 0]) > .03); P[..., 0] -= np.sign(P[..., 0]) * sul
    tor = pele(P); L = [('quit_tor', *tor), ('quit_perna', *pele(cano(np.array([[0, .115, .008], [0, .135, .010], [0, .160, .010]]), [.030, .024, .024], q(20, 7))))]
    if H: L.append(('pelo', *pelos(*tor[:2], tor[3], 420, .034, .00085, (0, -.5, .1)))); L.append(('pelo', *pelos(*tor[:2], tor[3], 26, .085, .0014, (0, -.25, .3), lambda c: (c[:, 2] > .035) * 1.)))
    G['torax'] = L
    # ---- pecíolo: escama em pé
    P = corpo([-.070, -.055, -.038, -.020, .004], [.018, .026, .036, .028, .016], [.020, .030, .050, .034, .018], [.000, .006, .020, .010, .000], q(36, 9), q(36, 8), 2.0); pc = pele(P); G['peciolo'] = [('quit_perna', *pc), ('quit_perna', *pele(cano(np.array([[0, -.05, 0], [0, -.07, .002], [0, -.095, .004]]), [.016, .014, .018], q(18, 6))))] + ([('pelo', *pelos(*pc[:2], pc[3], 40, .04, .0009, (0, -.4, .2)))] if H else [])
    # ---- gáster: gota com 5 placas que se sobrepõem
    n = q(150, 26); P = corpo([-.375, -.35, -.30, -.23, -.15, -.08, -.03, 0], [.016, .046, .092, .126, .134, .108, .062, .020], [.016, .044, .086, .116, .122, .098, .056, .018], [-.040, -.034, -.020, -.004, .004, .004, .002, 0], n, q(96, 14), 2.05); Y = P[..., 1].mean(1)
    esc = np.zeros(n); CORTES = [-.118, -.205, -.275, -.328]
    for c in CORTES: d = Y - c; esc += np.where(d < 0, -.0050 * np.exp(d / .035), .0018 * np.exp(-d / .02)); esc -= .003 * np.exp(-(d / .0028) ** 2)
    ce = P.mean(1, keepdims=True); ra = np.linalg.norm(P - ce, axis=2, keepdims=True); P = ce + (P - ce) * (1 + esc[:, None, None] / np.maximum(ra, .03)); ga = pele(P); L = [('quit_gas', *ga)]
    if H:
        L.append(('pelo', *pelos(*ga[:2], ga[3], 1500, .026, .0008, (0, -1.1, .0)))); L.append(('pelo', *pelos(*ga[:2], ga[3], 90, .070, .0013, (0, -.7, .15))))
    G['gaster'] = L
    # ---- pernas (lado direito; o esquerdo usa a peça espelhada)
    for i in range(3):
        g = [1.0, 1.0, 1.08][i]; cx = pele(seg(.062, [(0, .022 * g), (.35, .0235 * g), (1, .0125)], q(18, 6), q(24, 7))); fe = pele(seg(FEM[i], [(0, .0095), (.06, .0125), (.35, .0205 * g), (.75, .0140), (.95, .0115), (1, .0110)], q(36, 8), q(24, 7), 1.0, .035)); ti = pele(seg(TIB[i], [(0, .0095), (.05, .0105), (.5, .0118), (.9, .0125), (1, .0105)], q(30, 7), q(20, 6), 1.0, -.02))
        L = [('quit_perna', *cx)]; G[f'coxa{i}'] = L; L = [('quit_perna', *fe)]
        if H: L.append(('pelo', *pelos(*fe[:2], fe[3], 90, .022, .0007, (0, .7, 0))))
        G[f'femur{i}'] = L; L = [('quit_perna', *ti)]
        if H: L.append(('pelo', *pelos(*ti[:2], ti[3], 130, .024, .0008, (0, .9, 0)))); 
        if nivel < 2: L.append(('quit_perna', *pele(cano(np.array([[0, TIB[i] - .012, -.008], [0, TIB[i] + .012, -.020], [0, TIB[i] + .034, -.026]]), [.0040, .003, .0008], 6))))      # esporão
        G[f'tibia{i}'] = L
        # tarso: 5 gominhos e duas garras; plano xy, ponta em y=TAR
        T = TAR[i]; LT = np.array([.46, .17, .13, .10, .14]) * T; y0 = np.r_[0, np.cumsum(LT)]; L = []
        for j in range(5):
            r0 = .0088 - .0006 * j; a = seg(LT[j] * 1.06, [(0, r0 * .72), (.25, r0 * .85), (.85, r0 * 1.12), (1, r0 * .95)], q(12, 5), q(14, 5)); a[..., 1] += y0[j]; L.append(('quit_perna', *pele(a)))
        if nivel < 2:
            for sg in (-1, 1): L.append(('quit_mand', *pele(cano(np.array([[sg * .003, T - .006, .002], [sg * .010, T + .010, .004], [sg * .015, T + .022, -.002], [sg * .016, T + .027, -.009]]), [.0036, .0034, .0024, .0005], 7))))
        if H: v = junta([l[1:] for l in L if l[0] == 'quit_perna']); L.append(('pelo', *pelos(*v[:2], v[3], 120, .016, .0007, (0, 1., -.2))))
        G[f'tarso{i}'] = L
    # ---- antena: escapo e funículo (11 gominhos, em 3 trechos que dobram)
    es = pele(seg(ESC, [(0, .0085), (.05, .0075), (.5, .0092), (.95, .0115), (1, .0105)], q(34, 7), q(20, 6), 1.0, .04)); G['escapo'] = [('quit_ant', *es)] + ([('pelo', *pelos(*es[:2], es[3], 110, .016, .0006, (0, .8, 0)))] if H else [])
    LS = np.array([.032, .023, .023, .024, .025, .026, .026, .027, .028, .028, .038]); LS = LS / LS.sum() * FUN; k = 0
    for nm, ids in (('fun0', range(0, 4)), ('fun1', range(4, 8)), ('fun2', range(8, 11))):
        y0 = 0; L = []
        for j in ids:
            r0 = .0078 + .0046 * (j / 10) ** 1.3; tab = [(0, r0 * .60), (.22, r0 * .92), (.8, r0 * 1.08), (1, r0 * .80)] if j < 10 else [(0, r0 * .60), (.2, r0 * .95), (.55, r0 * 1.0), (1, r0 * .55)]; a = seg(LS[j] * 1.10, tab, q(14, 5), q(18, 6)); a[..., 1] += y0; y0 += LS[j]; L.append(('quit_ant', *pele(a)))
        if H: v = junta([l[1:] for l in L]); L.append(('pelo', *pelos(*v[:2], v[3], 260, .0085, .0005, (0, .7, 0))))
        G[nm] = L
    # junta por material
    S = {}
    for p, L in G.items():
        d = {}
        for m, *g_ in L: d.setdefault(m, []).append(g_)
        S[p] = [(m, *junta(x)) for m, x in d.items()]
    return S
FL = np.array([.032, .023, .023, .024, .025, .026, .026, .027, .028, .028, .038]); FL = FL / FL.sum() * FUN; FL = [FL[:4].sum(), FL[4:8].sum(), FL[8:].sum()]
if __name__ == '__main__':
    for n in range(3): s = pecas(n); print(n, len(s), sum(len(x[4]) for p in s.values() for x in p))
