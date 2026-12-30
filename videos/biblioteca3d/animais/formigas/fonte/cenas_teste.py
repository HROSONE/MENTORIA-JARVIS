"""teste de 4 s: A (dedo bate e esfrega), B (de perto, a trilha quebra), C (o que se imagina). python3 cenas_teste.py <AB|C> [w h passo]"""
from cenas import *
FPS = 30.; cl = lambda a, b, x: float(np.clip((x - a) / (b - a), 0, 1)); s3 = lambda u: u * u * (3 - 2 * u)
def chave(t, K):
    """valores com chegada e saída macias; K = [(quadro, v), ...]"""
    f = t * FPS; q = [k[0] for k in K]; i = int(np.clip(np.searchsorted(q, f, 'right') - 1, 0, len(K) - 2)); u = s3(cl(q[i], q[i + 1], f)); return np.asarray(K[i][1], float) * (1 - u) + np.asarray(K[i + 1][1], float) * u
# caminho da ponta do dedo: x, y, altura acima do chão
CAM = [(-4, (1.9, 1.0, 6.0)), (0, (.95, .5, 2.7)), (5, (.08, .05, -.27)), (10, (.05, .05, -.29)), (27, (1.95, .10, -.27)), (31, (1.95, .10, -.27)), (50, (-1.45, -.02, -.28)), (54, (-1.42, 0., -.25)), (72, (3.2, 3.6, 7.5)), (90, (6, 7, 14))]
def ponta(t):
    f = t * FPS; p = chave(t, CAM)
    if 0 <= f < 5: u = (f / 5) ** 1.5; p = np.array(CAM[1][1]) * (1 - u) + np.array(CAM[2][1]) * u
    if 54 <= f < 72: u = cl(54, 72, f); a = s3(u); p = np.array(CAM[7][1]) * (1 - a) + np.array(CAM[8][1]) * a; p[2] = -.25 + 7.75 * u ** 1.25
    return p
TT = np.arange(0, 100) / 30 * .5; PX = np.array([ponta(t) for t in TT]); TOCA = PX[:, 2] < .05
def risco(t):
    """até onde o dedo já passou; None antes de encostar"""
    k = TOCA & (TT <= t + 1e-6)
    if not k.any(): return None
    p = ponta(t); x = np.r_[PX[k, 0], p[0] if p[2] < .05 else PX[k, 0][-1]]; f = .26 * float(np.clip((t * FPS - 3.2) / 1.8, .15, 1)); return dict(x0=max(x.min(), SULCO['x0']), x1=min(x.max(), SULCO['x1']), y=0., w=.80, f=f)
def funda(X, Y, Z, S):
    if S is None: return Z
    k = S['f'] / .26; return Z + (sulco(X, Y, Z, S) - Z) * (1 if k > .99 else k if False else 1)
class Grao:
    """terra solta que o dedo empurra: sai do lugar quando ele passa e cai na beirada"""
    def __init__(s, C, n=1500, voa=260):
        r = np.random.default_rng(8); S = SULCO; N = n + voa; s.F = [pedra(60 + i, 1) for i in range(6)]; x = r.uniform(S['x0'] - .5, S['x1'] + .5, N); lado = r.choice([-1, 1], N); y0 = r.uniform(0, .95, N) * lado; d = S['w'] * r.normal(1.22, .14, N); y1 = lado * np.maximum(d, .86); pt = r.random(N) < .3; g = r.uniform(-1.4, 1.4, N) + np.where(r.random(N) < .5, 0, np.pi)
        x1 = np.where(pt, np.where(np.cos(g) > 0, S['x1'], S['x0']) + np.cos(g) * np.abs(d), x + r.normal(0, .2, N)); y1 = np.where(pt, np.sin(g) * np.abs(d), y1); v = np.arange(N) >= n; q = r.uniform(1.1, 2.6, N); x1 = np.where(v, x + r.normal(0, 1.0, N), x1); y1 = np.where(v, lado * q, y1); x0 = np.where(pt, np.clip(x1, S['x0'] - .3, S['x1'] + .3) * .9, x)
        s.a = np.stack([x0, y0 + .1 * np.sin(x0 * 1.3)], 1); s.b = np.stack([x1, y1 + .1 * np.sin(x1 * 1.3)], 1); s.ra = .018 * (.095 / .018) ** (r.random(N) ** 2.2); s.ra[v] = np.minimum(s.ra[v], .05); s.alto = np.where(v, r.uniform(.5, 1.7, N), r.uniform(.05, .45, N) * (.08 / (.04 + s.ra))**.5); s.dur = np.where(v, r.uniform(.28, .5, N), r.uniform(.12, .28, N)); s.R = giros(N, r); s.ex = un(r.normal(size=(N, 3))); s.gi = r.uniform(3, 14, N) * np.where(v, 1.6, .7)
        s.t0 = np.full(N, 9.)
        for i in range(len(TT)):
            if TOCA[i]: k = (np.abs(np.clip(s.a[:, 0], *[SULCO['x0'], SULCO['x1']]) - PX[i, 0]) < .62) & (s.t0 > 8); s.t0[k] = TT[i]
        s.t0 += r.uniform(-.02, .03, N); s.c = r.choice(6, N, p=[.3, .26, .16, .1, .06, .12]); s.f = r.integers(0, 6, N); s.g = [[np.where((s.c == c) & (s.f == k))[0] for k in range(6)] for c in range(6)]
        for c in range(6): V, _, U, I = s.malha(c, 0.); C.vivo(f'beira{c}', f'grao{c}', len(V), U, I)
    def malha(s, c, t):
        L = []; S = risco(t)
        for k in range(6):
            q = s.g[c][k]; u = np.clip((t - s.t0[q]) / s.dur[q], 0, 1); p = s.a[q] * (1 - u)[:, None] + s.b[q] * u[:, None]; z = h(p[:, 0], p[:, 1]); z = funda(p[:, 0], p[:, 1], z, S) if S else z; z = np.where(u <= 0, h(s.a[q, 0], s.a[q, 1]), z) + s.ra[q] * .35 + s.alto[q] * 4 * u * (1 - u); a = s.gi[q] * u; e = s.ex[q]; K = np.zeros((len(q), 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -e[:, 2], e[:, 1], e[:, 2], -e[:, 0], -e[:, 1], e[:, 0]; M = np.eye(3) + np.sin(a)[:, None, None] * K + (1 - np.cos(a))[:, None, None] * (K @ K); L.append(copias(s.F[k], np.stack([p[:, 0], p[:, 1], z], 1), M @ s.R[q], s.ra[q]))
        return junta(L)
    def quadro(s, t): return [s.malha(c, t)[:2] for c in range(6)]
class Pedaco:
    """remendo do chão que afunda"""
    def __init__(s, C, jan=(-9, 9, -11, 17), cx=(-3.6, 4.2), cy=(-2.1, 2.1)):
        V, N, U, I = malha_chao(*jan, .035); c = V[I].mean(1); k = (c[:, 0] > cx[0]) & (c[:, 0] < cx[1]) & (c[:, 1] > cy[0]) & (c[:, 1] < cy[1])
        def corta(J): u, i = np.unique(J, return_inverse=True); return u, i.reshape(J.shape)
        u, J = corta(I[~k]); C.obj('chao', 'terra', V[u], N[u], U[u], J); u, J = corta(I[k]); s.V, s.N, s.I = V[u], N[u], J; x, y = s.V[:, 0], s.V[:, 1]; s.bd = (x < x.min() + .05) | (x > x.max() - .05) | (y < y.min() + .05) | (y > y.max() - .05); C.vivo('remendo', 'terra', len(u), U[u], J); C.obj('longe', 'terra', *malha_chao(-90, 90, -40, 140, .7, .32))
    def quadro(s, t):
        S = risco(t)
        if S is None: return s.V, s.N
        V = s.V.copy(); V[:, 2] = funda(V[:, 0], V[:, 1], V[:, 2], S); N = normais(V, s.I); N = N if N[:, 2].mean() > 0 else -N; N[s.bd] = s.N[s.bd]; return V, N
def anda_trilha(n, y0, sentido, t1=2.7, dt=1 / 120, seed=2, t0=-.7):
    """formigas que seguem a trilha, fogem do dedo, param na beira e procuram. -> T, X, Y, A, modo"""
    r = np.random.default_rng(seed); T = np.arange(t0, t1, dt); y = np.array(y0, float); d = np.array(sentido, float); lane = d * .36 + r.normal(0, .07, n); x = xc(y) + lane; a = np.where(d > 0, 0., np.pi) + 0.; v = np.full(n, 2.1) * r.uniform(.94, 1.06, n); fs = r.uniform(0, 6.28, n); X, Y, A, M = [], [], [], []; susto = np.zeros(n); proc = np.zeros(n)
    for t in T:
        if t < 0: y = y; 
        p = ponta(max(t, 0)); S = risco(t); perto = np.hypot(x - p[0], y - p[1]); foge = (perto < 1.9) & (p[2] < 1.6) & (t > .03)
        alvo_y = y + d * .9; tx, ty = xc(alvo_y) + lane + .07 * np.sin(y * 1.7 + fs) - x, d * .9; ang = np.arctan2(-tx, ty); vel = np.full(n, 2.15)
        if S is not None:
            qx = np.clip(x, S['x0'], S['x1']); dx, dy = x - qx, y - .1 * np.sin(qx * 1.3); db = np.hypot(dx, dy); vindo = (dy * d < 0); chega = vindo & (db < 1.95); proc = np.where(chega | (proc > 0) & vindo, proc + dt, 0)
            fora = np.arctan2(-dx, dy); w = .95 * np.sin(t * 5.2 + fs) + .5 * np.sin(t * 9.1 + fs * 2); base_ = np.where(d > 0, 0., np.pi); ps = proc > 0; busca = base_ + w * 1.15; emp = np.clip((1.95 - db) / .45, 0, 1); dif = (fora - busca + np.pi) % (2 * np.pi) - np.pi; busca = busca + dif * emp * .55
            ang = np.where(ps, busca, ang); fr = np.exp(-proc * 9); vb = 1.25 * (.55 + .45 * np.sin(t * 7 + fs)) * np.clip((db - 1.45) / .4, -.55, 1); vel = np.where(ps, vel * fr + vb * (1 - fr), vel)
        # medo do dedo
        fg = np.arctan2(-(x - p[0]), y - p[1]); jaf = np.cos(a - fg) > -.2; ang = np.where(foge & jaf, fg, ang); vel = np.where(foge & jaf, 4.6, vel); vel = np.where(foge & ~jaf, -1.3, vel)
        # fila: não pisa na da frente
        gx, gy = x[None] - x[:, None], y[None] - y[:, None]; D = np.hypot(gx, gy) + np.eye(n) * 9; fx, fy = -np.sin(a), np.cos(a); fren = gx * fx[:, None] + gy * fy[:, None]; lt = np.abs(gx * fy[:, None] - gy * fx[:, None]); blo = np.where((fren > 0) & (lt < .5), D, 9).min(1); mesmo = np.clip((blo - 1.45) / .4, 0, 1); vel = np.where(vel > 0, vel * mesmo, vel)
        da = (ang - a + np.pi) % (2 * np.pi) - np.pi; a = a + np.clip(da * 7, -7.5, 7.5) * dt; v = v + (vel - v) * min(1, dt * 14); x = x - np.sin(a) * v * dt; y = y + np.cos(a) * v * dt
        em = np.where(D < .85, (.85 - D), 0); x = x - (em * gx / D).sum(1) * dt * 5; y = y - (em * gy / D).sum(1) * dt * 5; X.append(x.copy()); Y.append(y.copy()); A.append(a.copy()); M.append(np.clip(proc * 3, 0, 1) * np.ones(n))
    return T, np.array(X).T, np.array(Y).T, np.array(A).T, np.array(M).T
def poda(C, nuvem, v=.45):
    """tira a folha de capim que o braço atravessaria"""
    K = lambda P: (np.floor(P / v).astype(np.int64) + 500) @ np.array([1, 2000, 4000000]); D = np.array([[i, j, k] for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)]) * v; S = np.unique(np.concatenate([K(nuvem + d_) for d_ in D]))
    for i, (nm, m, X, V, N, U, I) in enumerate(C.objs):
        if nm.startswith('capim'): n = len(V) // 70; ruim = np.isin(K(V), S).reshape(n, 70).any(1); k = ~ruim[I[:, 0] // 70]; print('poda', nm, int(ruim.sum()), 'de', n); C.objs[i] = (nm, m, X, V, N, U, I[k])
def AB():
    C = Cena(); materiais(C); casco(C); poe_pele(C); ped = Pedaco(C); monta(C, livre=livre, chao=False); gr = Grao(C); C.ceu = borra(guardado('ceu', ceu_jardim))
    ya = np.r_[.30, -1.9, -3.9, -5.9, -7.9, -9.9]; yb = np.r_[-.75, -2.9, -4.9, -6.9, 1.9, 3.8, 5.7, 7.6, 9.6, 11.6, 13.6]; yc = np.r_[2.3, 4.6, 6.6, 8.6, 10.6]
    y0 = np.r_[ya, yb, yc]; se = np.r_[np.ones(len(ya)), -np.ones(len(yb)), np.ones(len(yc))]; y0 = y0 - se * 2.1 * .7
    T, X, Y, A, Mo = anda_trilha(len(y0), y0, se); y_ = Y[:, np.searchsorted(T, .8)]; o = np.argsort(np.abs(y_ + 2.6)); pr, lo = o[:10], o[10:]; a = Bando(0, len(pr), h, 1); b = Bando(1, len(lo), h, 2); a.poe(C); b.poe(C); a.trilho(T, X[pr], Y[pr], A[pr]); b.trilho(T, X[lo], Y[lo], A[lo]); separa([a, b], T); d = Dedo(C)
    def braco(t):
        p = ponta(t); v = (ponta(t + .02) - ponta(t - .02)) / .04; z = float(h(p[0], p[1])) + p[2]; ar = cl(.2, 2.5, p[2]); bal = np.clip(v[0] / 7, -1, 1) * (p[2] < .3); return d.em([p[0], p[1], z], 28 - 5 * bal, 42 + 10 * ar, giro=-25 + 5 * bal, curva=-13 + 12 * ar)
    poda(C, np.concatenate([braco(q / FPS)[0][0][::23] for q in range(0, 66, 3)])); rs = np.random.default_rng(4).uniform(0, 6.28, len(y0))
    def cab(t, k): m = np.array([np.interp(t, T, Mo[i]) for i in k]); return dict(cab=np.stack([m * (.30 + .16 * np.sin(t * 6 + rs[k])), m * .42 * np.sin(t * 4.3 + rs[k] * 2)], 1), mand=m * .22, tomba=m * (.07 + .05 * np.sin(t * 5 + rs[k])), ant=np.stack([m * .16 * np.sin(t * 13 + rs[k]), m * .22 * np.sin(t * 11 + rs[k]), m * -.2, m * -.15], 1))
    def quadro(q):
        t = q / FPS; S = risco(t); f_ = (lambda x, y: h(x, y)) if S is None else (lambda x, y: funda(np.asarray(x, float), np.asarray(y, float), h(x, y), S)); a.h = b.h = f_; p = ponta(t); v = (ponta(t + .02) - ponta(t - .02)) / .04; D_ = braco(t); M = list(ped.quadro(t)[None:]) if False else [ped.quadro(t)] + gr.quadro(t) + a.quadro(t, **cab(t, pr)) + b.quadro(t, **cab(t, lo)) + D_
        if q < 30: # A: soco de zoom com tremida na batida
            u = q / 30; e = s3(cl(0, 6, q)); im = np.exp(-max(q - 5, 0) / 3.2) * (q >= 5); c = np.array([-1.6, -9.8, 4.9]) * (1 - .11 * e - .10 * s3(u)) + [.05 * im * np.sin(q * 2.6), 0, .09 * im * np.cos(q * 3.1)]; al = np.array([.28, .15, 1.25 - .35 * e]); l = 28 + 5 * e; g = -5 + 6.5 * s3(u) + 1.3 * im * np.sin(q * 2.2); f = .34; foc = [0, -.3, .3]
        else: # B: colado no chão, rodando em volta
            u = cl(30, 74, q); e = 1 - (1 - u) ** 2.0; v_ = s3(cl(46, 70, q)); az = np.radians(-122 + 36 * e); R = 5.4 + .5 * e + 1.2 * v_; c = np.array([.1 + R * np.cos(az), -.3 + R * np.sin(az), 1.55 + .35 * e + 3.9 * v_]); al = np.array([.1 - .1 * v_, -.55 + .75 * v_, .62 - .1 * e - .5 * v_]); l = 34 - 5 * e; g = 7 - 13 * s3(u); f = .42; foc = [0, -1.6, .3]
        cm = camera(c, al, g); fz = float(-(np.linalg.inv(cm) @ np.r_[foc, 1])[2]); return M, dict(cam=cm, lente=l, luzes=[SOL(7., 222, 47)], ceu=(1.25, (1, 1, 1)), foco=fz, f=f, expo=.35)
    return C, quadro, None
def anda_louca(n, x0, y0, t0, t1, dt=1 / 120, seed=6, cx=0., cy=0., rx=2.4, ry=3., fora=1.25):
    """perdidas: correm em voltas, trombam e giram"""
    r = np.random.default_rng(seed); T = np.arange(t0 - .3, t1, dt); x, y = np.array(x0, float), np.array(y0, float); a = r.uniform(0, 6.28, n); g = r.choice([-1, 1], n) * r.uniform(3.2, 5.2, n); f = r.uniform(0, 6.28, (n, 3)); X, Y, A = [], [], []
    for t in T:
        w = g * (.55 + .75 * np.sin(t * 3.1 + f[:, 0])) + 2.5 * np.sin(t * 7.7 + f[:, 1]); k = np.clip(np.hypot((x - cx) / rx, (y - cy) / ry) - .8, 0, 1); da = (np.arctan2(-(cx - x), cy - y) - a + np.pi) % (2 * np.pi) - np.pi; w = w * (1 - k) + da * 9 * k; q = np.hypot(x, y - .1); kd = np.clip((fora + .5 - q) / .5, 0, 1); da = (np.arctan2(-x, y - .1) - a + np.pi) % (2 * np.pi) - np.pi; w = w * (1 - kd) + da * 12 * kd
        v = 3.6 + 1.3 * np.sin(t * 5 + f[:, 2]); gx, gy = x[None] - x[:, None], y[None] - y[:, None]; D = np.hypot(gx, gy) + np.eye(n) * 9; em = np.where(D < 1.05, 1.05 - D, 0); a = a + np.clip(w, -9, 9) * dt; x = x - np.sin(a) * v * dt - (em * gx / D).sum(1) * dt * 7; y = y + np.cos(a) * v * dt - (em * gy / D).sum(1) * dt * 7; X.append(x.copy()); Y.append(y.copy()); A.append(a.copy())
    return T, np.array(X).T, np.array(Y).T, np.array(A).T
Q0 = 74
def Cc(q1=119):
    C = Cena(); materiais(C, .9); casco(C); poe_pele(C); chao(C, False); C.ceu = borra(guardado('ceu', ceu_jardim)); a = Bando(0, 6, h, 1); b = Bando(1, 14, h, 2); a.tam[:] = 1.3; a.poe(C); b.poe(C); d = Dedo(C); poda(C, d.em([0, .2, -.05], 28, 42, giro=-25, curva=-13)[0][0][::23]); t0, t1 = Q0 / FPS, (q1 + 4) / FPS
    a.trilho(*anda_louca(6, [-1.4, 1.45, -.4, 1.5, -1.7, .3], [-1.4, -1.6, -3.4, -4.5, -4.8, -6.2], t0, t1, cx=np.array([-1.45, 1.5, -.35, 1.6, -1.8, .4]), cy=np.array([-1.3, -1.5, -3.5, -4.6, -4.9, -6.3]), rx=.5, ry=.5)); b.trilho(*anda_louca(14, np.linspace(-4, 4, 14), 3 + 2.4 * np.sin(np.arange(14) * 2.4), t0, t1, seed=9, cy=3.6, rx=4.6, ry=3.4))
    n0 = len(C.objs)
    for i in range(3): interrog(C, np.zeros(3), 1., 0)
    nasce = [77, 81, 86]; pos_s = {}
    def quadro(q):
        t = q / FPS; M = a.quadro(t, cab=np.stack([np.full(6, .25) + .2 * np.sin(t * 9 + np.arange(6)), .5 * np.sin(t * 8 + np.arange(6) * 2)], 1), mand=np.full(6, .3)) + b.quadro(t) + d.em([.0, .2, -.05 + .03 * np.sin(q * .5)], 28 + 1.5 * np.sin(q * .23), 42, giro=-25, curva=-13 + 2 * np.sin(q * .31)); mo = []
        for i in range(3):
            u = (q - nasce[i]) / 6.; s = 0.001 if u <= 0 else (.92 * (1 + 1.6 * (u - 1) ** 3 + .6 * (u - 1) ** 2) if u < 1 else .92 + .04 * np.sin(q * .6)); s = max(s, .001); X, Y, _, _ = a.em(t); g = -8 + 22 * np.sin(q * .33 + i * 2); G = np.eye(4); G[:3, :3] = rot(0, 0, g) @ rot(0, 12 * np.sin(q * .41 + i), 0) * s; G[:3, 3] = [X[i], Y[i], float(h(X[i], Y[i])) + 1.0 + .10 * abs(np.sin(q * .45 + i))]; mo.append((n0 + i, G))
        u = cl(Q0, q1, q); e = 1 - (1 - cl(Q0, Q0 + 13, q)) ** 3; c = np.array([-.6 + 1.3 * s3(u), -10.4 + 1.0 * u, 3.9 + .5 * u]); al = np.array([.05, -.45, 1.2]); l = 46 - 14 * e + 3 * u; cm = camera(c, al, 16 * (1 - e) - 5 * u); fz = float(-(np.linalg.inv(cm) @ np.array([0, -2.2, .4, 1]))[2]); return M, dict(cam=cm, lente=l, luzes=[SOL(5., 222, 40, (1, .74, .66)), SOL(1.6, 20, 40, (.55, .45, 1))], ceu=(.95, (.94, .78, 1.15)), foco=fz, f=.36, expo=.45, mo=mo)
    return C, quadro, sonho
_n = None
def sonho(im, q=99):
    """borda branca de sonho que fecha nos primeiros quadros"""
    global _n
    a = np.asarray(im).astype(np.float32) / 255; hh, ww = a.shape[:2]; y, x = np.mgrid[0:hh, 0:ww]; X = (x / ww - .5) * 2; Y = (y / hh - .5) * 2
    if _n is None: _n = Image.fromarray(((ruido(256, 1, 7, 77, 1.) * .16 + .5).clip(0, 1) * 255).astype(np.uint8))
    s = int((q - Q0) * ww / 540); n = np.asarray(_n.resize((ww, hh), Image.BICUBIC)) / 255. - .5; n = np.roll(n, (s, s // 2), (0, 1)); k = cl(Q0 - 1, Q0 + 6, q); r = 1 - (1 - k) ** 2; ab = .42 * (1 - r); m = ss(.90 + ab, 1.12 + ab, (np.abs(X) ** 3.2 + np.abs(Y) ** 5) ** (1 / 3.6) + n * .26)[..., None]; b = np.asarray(im.filter(ImageFilter.GaussianBlur(ww / 90))).astype(np.float32) / 255; a = 1 - (1 - a) * (1 - b * .28); return Image.fromarray((np.clip(a * (1 - m) + np.array([.97, .93, 1.]) * m, 0, 1) * 255).astype(np.uint8))
if __name__ == '__main__':
    import shutil, time; nm = sys.argv[1]; w, hh, passo = [int(v) for v in sys.argv[2:5]] if len(sys.argv) > 4 else (270, 480, 4); z = time.time(); C, quadro, pos = AB() if nm == 'AB' else Cc(); a0, a1 = (0, 74) if nm == 'AB' else (74, 119); D = f'/home/user/w/tst_{nm}_{w}'; S = D + '/s'; os.makedirs(S, exist_ok=True)
    for f in glob.glob(D + '/q*.bin') + glob.glob(S + '/f*.jpg'): os.remove(f)
    L = list(range(a0, a1, passo))
    for i, q in enumerate(L): M, k = quadro(q); C.quadro(D, i, M, **k)
    C.grava(D); print('montou', round(time.time() - z, 1), flush=True); rende(D, S, 0, len(L), w, hh, env=dict(MF='3') if passo == 1 else {}); O = f'/home/user/w/tst_out_{w}'; os.makedirs(O, exist_ok=True)
    for i, q in enumerate(L): im = Image.open(f'{S}/f{i:05d}.jpg').convert('RGB'); im = pos(im, q) if pos else im; im.save(f'{O}/f{q:05d}.jpg', quality=95)
    print('fim', round(time.time() - z, 1))
