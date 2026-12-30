"""quintal visto do tamanho da formiga: terra com grãos de verdade, pedrinhas, capim, folhas secas e o fundo desfocado. 1 unidade = 1 cm"""
import numpy as np, math
from raio_ import *; from formiga import grade, normais, un, ss, rot, cano, pele as casca
_r = np.random.default_rng(11)
def ruido(n, k0, k1, s, exp=1.6):
    """ruído que emenda, n x n, entre as frequências k0 e k1, desvio 1"""
    r = np.random.default_rng(s); f = np.fft.fftfreq(n) * n; k = np.hypot(f[:, None], f[None]); w = np.where((k >= k0) & (k <= k1), 1 / np.maximum(k, 1) ** exp, 0); a = np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * w)); return a / a.std()
def am(M, x, y):
    n = M.shape[0]; x = np.asarray(x, float) % 1 * n; y = np.asarray(y, float) % 1 * n; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - i, y - j; i %= n; j %= n; I, J = (i + 1) % n, (j + 1) % n; return M[j, i] * (1 - a) * (1 - b) + M[j, I] * a * (1 - b) + M[J, i] * (1 - a) * b + M[J, I] * a * b
G1 = ruido(256, 1, 9, 1, 1.2); G2 = ruido(512, 2, 60, 2, 1.4); G3 = ruido(1024, 6, 500, 3, 1.05)
xc = lambda y: .55 * np.sin(np.asarray(y, float) * .19 + .4) - .2          # eixo da trilha
def h(x, y):
    """chão onde o pé encosta"""
    x, y = np.asarray(x, float), np.asarray(y, float); d = np.abs(x - xc(y)); k = ss(1.0, 5., d); return .30 * am(G1, x / 46 + .2, y / 46) * (.25 + .75 * k) + .055 * am(G2, x / 17, y / 17) * (.35 + .65 * k) + .22 * k
def pedra(s, nv=1, dur=.32):
    """pedrinha: icosfera com ruído e cortes chatos"""
    r = np.random.default_rng(s); p = (1 + 5 ** .5) / 2; V = un(np.array([[-1, p, 0], [1, p, 0], [-1, -p, 0], [1, -p, 0], [0, -1, p], [0, 1, p], [0, -1, -p], [0, 1, -p], [p, 0, -1], [p, 0, 1], [-p, 0, -1], [-p, 0, 1]], float)); I = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]])
    for _ in range(nv):
        E = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); u, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel(); n = len(V); V = np.concatenate([V, un(V[u[:, 0]] + V[u[:, 1]])]); q = len(I); a, b, c = n + inv[:q], n + inv[q:2 * q], n + inv[2 * q:]; I = np.concatenate([np.stack([I[:, 0], a, c], 1), np.stack([I[:, 1], b, a], 1), np.stack([I[:, 2], c, b], 1), np.stack([a, b, c], 1)])
    D = V.copy(); k = np.ones(len(V))
    for j in range(9): d = un(r.normal(size=3)); c = r.uniform(.62, .95); k = np.minimum(k, np.where(D @ d > 1e-3, c / np.maximum(D @ d, 1e-3), 9))
    for j in range(5): d = r.normal(size=3) * (1.5 + j); k = k * (1 + .05 * np.sin(D @ d + r.uniform(0, 6)))
    V = D * k[:, None] * r.uniform([.8, .7, .5], [1.2, 1.0, .85]); N = normais(V, I); return V, N, D[:, :2] * .5 + .5, I
def giros(n, r):
    q = un(r.normal(size=(n, 4))); w, x, y, z = q.T; return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
def copias(M, P, R, s): V, N, U, I = M; k = len(P); return (np.einsum('kij,nj->kni', R, V) * np.asarray(s)[:, None, None] + P[:, None]).reshape(-1, 3), np.einsum('kij,nj->kni', R, N).reshape(-1, 3), np.tile(U, (k, 1)), (I[None] + np.arange(k)[:, None, None] * len(V)).reshape(-1, 3)
import os, pickle
def guardado(nome, f):
    p = f'/home/user/w/cache_{nome}.pkl'
    if os.path.exists(p) and os.path.getmtime(p) > os.path.getmtime(__file__): return pickle.load(open(p, 'rb'))
    o = f(); q = p + str(os.getpid()); pickle.dump(o, open(q, 'wb')); os.replace(q, p); return o
def tex_terra(n=2048):
    a = ruido(n, 3, 900, 21, 1.0); b = ruido(n, 2, 30, 22, 1.4); c = ruido(n, 80, 1000, 23, .3); g = np.clip(.5 + .17 * a + .10 * c, 0, 1)[..., None]; q = np.clip(.5 + .28 * b, 0, 1)[..., None]
    A, B, C_ = lin(0x5c4128), lin(0xb28c5e), lin(0x8a5a35); col = (A * (1 - g) + B * g) * (1 - .35 * q) + C_ * .35 * q; r = np.random.default_rng(5)
    alt = a * .9 + c * .5; gx = (np.roll(alt, -1, 1) - np.roll(alt, 1, 1)); gy = (np.roll(alt, -1, 0) - np.roll(alt, 1, 0)); v = np.stack([-gx * .9, gy * .9, np.ones_like(gx)], -1); v /= np.linalg.norm(v, axis=2, keepdims=True); return srgb8(col), ((v * .5 + .5) * 255).astype(np.uint8)
def tex_capim(n=512):
    x = np.linspace(-1, 1, n)[None]; y = np.linspace(0, 1, n)[:, None]; f = ruido(n, 1, 200, 31, 1.1); f = f[:1] * .7 + .3 * f; k = .5 + .12 * np.sin(x * 60) + .10 * f; ner = np.exp(-(x / .06) ** 2); A, B, S = lin(0x3f6d18), lin(0x9cc23c), lin(0xc9b96a); m = np.clip(k, 0, 1)[..., None]; c = A * (1 - m) + B * m; c = c * (1 - .0 * ner[..., None]) + ner[..., None] * .06; p = ss(.86, 1., y + .02 * f)[..., None]; c = c * (1 - p) + S * p; return srgb8(c)
def lamina(L, W, cai, r, nv=14):
    """folha de capim: fita que curva"""
    v = np.linspace(0, 1, nv); a = 1.45 - cai * v ** 1.5; ds = L / (nv - 1); y = np.r_[0, np.cumsum(np.cos(a[1:]) * ds)]; z = np.r_[0, np.cumsum(np.sin(a[1:]) * ds)]; w = W / 2 * np.clip(1.05 - v ** 2.2, .01, 1) * (.75 + .25 * ss(0, .15, v)); u = np.linspace(-1, 1, 5); X = u[None] * w[:, None]; dob = np.abs(u)[None] * w[:, None] * .45; tw = r.uniform(-.8, .8) * v; Yq = y[:, None] - np.sin(a)[:, None] * dob; Z = z[:, None] + np.cos(a)[:, None] * dob; V = np.stack([X * np.cos(tw)[:, None], Yq + X * np.sin(tw)[:, None], Z], -1).reshape(-1, 3); I = grade(nv, 5); N = normais(V, I); U = np.stack(np.broadcast_arrays(u[None] * .5 + .5, v[:, None]), -1).reshape(-1, 2); return V, N, U, I
def junta(L):
    k = 0; O = [[], [], [], []]
    for V, N, U, I in L: O[0].append(V); O[1].append(N); O[2].append(U); O[3].append(I + k); k += len(V)
    return tuple(np.concatenate(o) for o in O)
def folha_seca(L, W, s, nv=36, nu=8):
    r = np.random.default_rng(s); v = np.linspace(0, 1, nv); w = np.sin(np.pi * v ** .72) ** .82 * W / 2 + .02; u = np.linspace(-1, 1, nu * 2 + 1); dn = 1 + .05 * np.sign(np.sin(v * 60)) * 1; X = u[None] * (w * 1.)[:, None] * np.where(np.abs(u) > .99, dn[:, None], 1); y = v * L; Z = .55 * W * .30 * np.abs(u)[None] ** 1.6 * (1 + .5 * np.sin(v * 5 + r.uniform(0, 6)))[:, None] + .05 * L * np.sin(v * 7 + r.uniform(0, 6))[:, None] * u[None] ** 2 + .03 * L * np.sin(v * 17 + 2)[:, None] * np.abs(u[None]) ** 3 * np.sign(u)[None] + .10 * L * (v[:, None] - .5) ** 2 * 2; V = np.stack([X, np.broadcast_to(y[:, None], X.shape), Z], -1).reshape(-1, 3); I = grade(nv, len(u)); N = normais(V, I); U = np.stack(np.broadcast_arrays(u[None] * .47 + .5, v[:, None]), -1).reshape(-1, 2); cb = cano(np.stack([np.zeros(8), np.linspace(-.35 * L, .02, 8), .02 * L + .06 * L * np.linspace(1, 0, 8) ** 2], 1), np.linspace(.05, .035, 8), 7); a = casca(cb); return (V, N, U, I), (a[0], a[1], a[2] * [0, 1] + [.5, 0], a[3])
def ceu_jardim(w=1024, hh=512, s=3):
    """volta desfocada: copas e capim embaixo, claridade em cima"""
    el = (90 - (np.arange(hh) + .5) / hh * 180)[:, None]; az = ((np.arange(w) + .5) / w * 360)[None]; r = np.random.default_rng(s); im = np.zeros((hh, w, 3)); top = np.array([.42, .66, 1.05]); hz = np.array([1.15, 1.12, .98]); k = ss(0, 60, el)[..., None]; im[:] = hz * (1 - k) + top * k
    for i in range(900):
        a, e, q = r.uniform(0, 360), r.uniform(-8, 1) + 26 * r.random() ** 1.6, r.uniform(1.2, 5.5); c = np.array([[.05, .115, .02], [.10, .20, .035], [.20, .34, .06], [.42, .60, .14], [.03, .06, .015]][r.choice(5, p=[.32, .30, .20, .08, .10])]); d = np.hypot(((az - a + 180) % 360 - 180) * np.cos(np.radians(e)), el - e); m = ss(q, q * .72, d)[..., None] * .8; im = im * (1 - m) + c * m
    for i in range(130):
        a, e, q = r.uniform(0, 360), r.uniform(2, 26), r.uniform(.5, 1.6); d = np.hypot(((az - a + 180) % 360 - 180) * np.cos(np.radians(e)), el - e); m = ss(q, q * .7, d)[..., None] * .55; im = im * (1 - m) + np.array([1.7, 1.75, 1.1]) * m
    ch = ss(.5, -3, el)[..., None]; return im * (1 - ch) + np.array([.30, .22, .14]) * ch
def materiais(C, escuro=1.):
    t, n = guardado('terra', tex_terra); C.textura('terra', t); C.textura('terra_n', n, 0); C.textura('capim', tex_capim()); e = escuro; T = lambda c: tuple(np.asarray(c) * e)
    C.mat('terra', T((1, 1, 1)), .92, espec=.2, tc=C.it['terra'], tn=C.it['terra_n'], fn=.55)
    for k, (c, a, v) in dict(grao0=((.42, .30, .185), .8, 0), grao1=((.29, .185, .105), .85, 0), grao2=((.58, .47, .33), .6, .15), grao3=((.17, .115, .07), .85, 0), grao4=((.70, .62, .50), .38, .35), grao5=((.36, .17, .085), .8, 0)).items(): C.mat(k, T(c), a, espec=.35, vern=v, vasp=.15)
    C.mat('capim', T((1.05, 1.05, 1.)), .42, espec=.45, vern=.1, vasp=.25, tc=C.it['capim']); C.mat('capim2', T((.75, .85, .8)), .42, espec=.45, tc=C.it['capim'])
    for i in (0, 2, 4): C.textura(f'seca{i}', f'tex/seca{i}.jpg'); C.textura(f'seca{i}_n', f'tex/seca{i}_n.png', 0); C.mat(f'seca{i}', T((1.25, 1.2, 1.15)), .62, espec=.35, tc=C.it[f'seca{i}'], tn=C.it[f'seca{i}_n'], fn=.8)
    C.mat('graveto', T((.20, .13, .08)), .8, espec=.2)
def malha_chao(x0, x1, y0, y1, p, fundo=0., mexe=None):
    x = np.arange(x0, x1 + p / 2, p); y = np.arange(y0, y1 + p / 2, p); X, Y = np.meshgrid(x, y); Z = h(X, Y) - fundo; 
    if p < .2: Z = Z + .016 * am(G3, X / 9, Y / 9) + .010 * np.abs(am(G3, X / 3.1 + .3, Y / 3.1)) 
    if mexe is not None: Z = mexe(X, Y, Z)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); I = grade(len(y), len(x)); I = I[:, [0, 1, 2]]; N = normais(V, I); 
    if N[:, 2].mean() < 0: I = I[:, ::-1]; N = -N
    return V, N, np.stack([X / 7.3, Y / 7.3], -1).reshape(-1, 2), I
def monta(C, livre=lambda x, y: np.ones(len(x), bool), jan=(-9, 9, -11, 17), dens=1., verde=1., seed=1, chao=True):
    """livre(x, y) = onde pode ter grão"""
    r = np.random.default_rng(seed); x0, x1, y0, y1 = jan
    if chao: C.obj('chao', 'terra', *malha_chao(x0, x1, y0, y1, .035)); C.obj('longe', 'terra', *malha_chao(-90, 90, -40, 140, .7, .12))
    # grãos: miúdos, médios e pedrinhas, por cor
    forma1 = [pedra(i, 1) for i in range(8)]; forma2 = [pedra(20 + i, 2) for i in range(6)]; forma3 = [pedra(40 + i, 3) for i in range(5)]
    def solta(n, ra, rb, F_, afast, enterra, pc=(.28, .24, .16, .12, .08, .12), jj=jan):
        x, y = r.uniform(jj[0], jj[1], n), r.uniform(jj[2], jj[3], n); d = np.abs(x - xc(y)); ra_ = ra * (rb / ra) ** (r.random(n) ** 2.0); k = (r.random(n) < ss(afast - .9, afast + 1.0, d - ra_) * .85 + .15 * (ra_ < .05)) & livre(x, y); x, y, ra_ = x[k], y[k], ra_[k]; P = np.stack([x, y, h(x, y) + ra_ * enterra + .012], -1); cor = r.choice(6, len(x), p=np.array(pc) / sum(pc)); fo = r.integers(0, len(F_), len(x)); R = giros(len(x), r)
        for c in range(6):
            L = [copias(F_[f], P[q], R[q], ra_[q]) for f in range(len(F_)) for q in [(cor == c) & (fo == f)] if q.any()]
            if L: C.obj(f'graos{c}', f'grao{c}', *junta(L))
    solta(int(42000 * dens), .012, .045, forma1, -.6, .25); solta(int(5200 * dens), .04, .13, forma2, .9, .25); solta(int(240 * dens), .14, .42, forma3, 1.9, .15); solta(26, .5, 1.3, forma3, 4.6, .05, jj=(-16, 16, -6, 30))
    # capim em touceiras
    if verde:
        L = {0: [], 1: []}
        for i in range(int(150 * verde)):
            a = r.uniform(0, 1); y = 1.5 + 55 * a ** 1.1; lado = r.choice([-1, 1]); x = xc(y) + lado * (4.6 + abs(r.normal(0, 3.2 + .32 * max(y, 0))) + .05 * max(y, 0)); 
            if y > 26: x = r.uniform(-34, 34)
            for j in range(int(r.integers(5, 12))): V, N, U, I = lamina(r.uniform(3.5, 9.5), r.uniform(.22, .42), r.uniform(.35, 1.9), r); g = r.uniform(0, 6.283); M = rot(0, 0, math.degrees(g)); p = np.array([x + r.normal(0, .35), y + r.normal(0, .35), 0]); p[2] = h(p[0], p[1]) - .1; L[int(r.random() < .4)].append((V @ M.T + p, N @ M.T, U, I))
        C.obj('capim', 'capim', *junta(L[0])); C.obj('capimb', 'capim2', *junta(L[1]))
    # folhas secas e gravetos
    for i, (x, y, g, L_, W_, m) in enumerate([(-4.3, 2.6, 62, 5.2, 2.4, 2), (4.9, 7.8, -40, 6.0, 2.9, 0), (4.6, -3.2, 15, 4.4, 2.0, 4), (-6.6, 11.5, 120, 5.6, 2.6, 0), (9.5, 14, 80, 6.2, 3.0, 2)]):
        for V, N, U, I in folha_seca(L_, W_, 70 + i): M = rot(r.uniform(-7, 7), r.uniform(-9, 9), g); C.obj('seca', f'seca{m}', V @ M.T + [x, y, h(x, y) + .32], N @ M.T, U, I)
    for i in range(9): 
        x, y = r.choice([-1, 1]) * r.uniform(2.6, 7), r.uniform(-7, 15); g = r.uniform(0, 3.14); L_ = r.uniform(1.5, 5); t = np.linspace(-.5, .5, 12); X = x + np.cos(g) * L_ * t + .06 * np.sin(t * 9 + i); Y = y + np.sin(g) * L_ * t; a = casca(cano(np.stack([X, Y, h(X, Y) + .10], 1), r.uniform(.05, .11) * np.linspace(1, .7, 12), 9)); C.obj('graveto', 'graveto', *a)
CORES = dict(quit_cab=(.135, .036, .013), quit_tor=(.145, .040, .014), quit_gas=(.040, .014, .008), quit_perna=(.19, .058, .019), quit_mand=(.10, .026, .010), quit_ant=(.215, .070, .024), olho=(.008, .007, .007), pelo=(.72, .47, .22))
def tex_casco(n=1024):
    """pele de casco: poros e ranhuras finas"""
    a = ruido(n, 30, 420, 41, .4); b = ruido(n, 4, 60, 42, 1.2); alt = a * .5 + b * .8; gx, gy = np.roll(alt, -1, 1) - np.roll(alt, 1, 1), np.roll(alt, -1, 0) - np.roll(alt, 1, 0); v = np.stack([-gx * .5, gy * .5, np.ones_like(gx)], -1); v /= np.linalg.norm(v, axis=2, keepdims=True); c = np.clip(.82 + .13 * b + .05 * a, .3, 1)[..., None] * np.ones(3); return srgb8(c), ((v * .5 + .5) * 255).astype(np.uint8)
def casco(C, claro=1.):
    c, n = guardado('casco', tex_casco); C.textura('casco', c); C.textura('casco_n', n, 0)
    for k, q in CORES.items(): C.mat(k, tuple(np.array(q) * 1.25 * claro) if k not in ('olho', 'pelo') else q, dict(olho=.10, pelo=.45, quit_gas=.22).get(k, .27), espec=.6, vern=0 if k == 'pelo' else 1., vasp=.07, **({} if k in ('olho', 'pelo') else dict(tc=C.it['casco'], tn=C.it['casco_n'], fn=.16)))
SOL = lambda w=6., az=145, el=44, cor=(1, .88, .70): dict(t='sol', w=w, cor=cor, M=sol(az, el))
