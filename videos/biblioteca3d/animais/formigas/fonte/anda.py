"""formigas que andam: corpo rígido por peças, pés plantados por distância andada. 1 unidade = 1 cm"""
import numpy as np, math, formiga as F
un = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def Rz(a): c, s = np.cos(a), np.sin(a); o, u = np.zeros_like(c), np.ones_like(c); return np.stack([np.stack([c, -s, o], -1), np.stack([s, c, o], -1), np.stack([o, o, u], -1)], -2)
def Rx(a): c, s = np.cos(a), np.sin(a); o, u = np.zeros_like(c), np.ones_like(c); return np.stack([np.stack([u, o, o], -1), np.stack([o, c, -s], -1), np.stack([o, s, c], -1)], -2)
def Ry(a): c, s = np.cos(a), np.sin(a); o, u = np.zeros_like(c), np.ones_like(c); return np.stack([np.stack([c, o, s], -1), np.stack([o, u, o], -1), np.stack([-s, o, c], -1)], -2)
def base(d, cima):
    """matriz com y = d e z perto de cima"""
    y = un(d); x = un(np.cross(y, cima)); z = np.cross(x, y); return np.stack([x, y, z], -1)
NOMES = ['cabeca', 'mandD', 'mandE', 'torax', 'peciolo', 'gaster'] + [f'{p}{i}{l}' for i in range(3) for l in 'DE' for p in ('coxa', 'femur', 'tibia', 'tarso')] + [f'{p}{l}' for l in 'DE' for p in ('escapo', 'fun0', 'fun1', 'fun2')]
IX = {n: i for i, n in enumerate(NOMES)}
class Modelo:
    """malha de um nível já junta por material, com a peça de cada vértice"""
    def __init__(s, nivel):
        P = F.pecas(nivel); d = {}
        for n in NOMES:
            esp = n[-1] == 'E' and n != 'mandE'; q = n if n in P else n[:-1]
            for m, V, N, U, I in P[q]:
                if esp: V, N, U, I = F.espelha((V, N, U, I))
                L = d.setdefault(m, [[], [], [], [], [], 0]); L[0].append(V); L[1].append(N); L[2].append(U); L[3].append(I + L[5]); L[4].append(np.full(len(V), IX[n])); L[5] += len(V)
        s.m = {m: [np.concatenate(L[i]) for i in range(5)] for m, L in d.items()}
class Bando:
    """n formigas do mesmo nível"""
    def __init__(s, nivel, n, chao, seed=0):
        s.mod = Modelo(nivel); s.n = n; s.h = chao; s.nivel = nivel; r = np.random.default_rng(seed); s.fase = r.random(n); s.rs = r.random((n, 12)) * 6.283; s.tam = np.full(n, 1.15)
    def poe(s, C, pref='f'):
        for m, (V, N, U, I, J) in s.mod.m.items():
            k = len(V); C.vivo(f'{pref}{s.nivel}_{m}', m, k * s.n, np.tile(U, (s.n, 1)), (I[None] + np.arange(s.n)[:, None, None] * k).reshape(-1, 3))
    def trilho(s, T, X, Y, A):
        """T[k]; X, Y, A[n,k] = posição do tórax e rumo (rad, 0 = +y) no tempo"""
        s.T, s.X, s.Y, s.A = T, X, Y, np.unwrap(A, axis=1); d = np.hypot(np.diff(X, axis=1), np.diff(Y, axis=1)) / s.tam[:, None] + np.abs(np.diff(s.A, axis=1)) * .34; s.S = np.concatenate([np.zeros((s.n, 1)), np.cumsum(d + 1e-7, axis=1)], 1)
    def em(s, t): return tuple(np.array([np.interp(t, s.T, a) for a in Q]) for Q in (s.X, s.Y, s.A, s.S))
    def em_s(s, q):
        """corpo quando tinha andado q (n, ...)"""
        o = []
        for Q in (s.X, s.Y, s.A): o.append(np.stack([np.interp(q[i], s.S[i], Q[i]) for i in range(s.n)]))
        return o
    PASSO = .62; APOIO = .60; REPOUSO = np.array([[.285, .400], [.425, -.030], [.375, -.480]])
    def quadro(s, t, cab=None, alt=None, mand=None, ant=None, tomba=None, gas=None):
        """-> lista [(V, N)] por material. cab (n,2) = cabeça sobe/vira (rad); alt (n) = altura; mand (n) = abre; ant = (n,4) extra; tomba (n) = arfagem"""
        n = s.n; tam = s.tam; X, Y, A, S = s.em(t); z0 = np.zeros(n); cab = np.zeros((n, 2)) if cab is None else cab; mand = z0 if mand is None else mand; ant = np.zeros((n, 4)) if ant is None else ant; alt = z0 if alt is None else alt; tomba = z0 if tomba is None else tomba; gas = z0 if gas is None else gas
        vel = np.array([np.interp(t + .02, s.T, q) - np.interp(t - .02, s.T, q) for q in s.S]) / .04; anda = np.clip(vel / .6, 0, 1)
        e = .30 * tam; dx, dy = -np.sin(A), np.cos(A); inc = np.arctan2(s.h(X + dx * e, Y + dy * e) - s.h(X - dx * e, Y - dy * e), 2 * e); lad = np.arctan2(s.h(X + dy * e, Y - dx * e) - s.h(X - dy * e, Y + dx * e), 2 * e)
        c0 = S / s.PASSO + s.fase; RB = Rz(A + .035 * np.sin(c0 * 6.283) * anda) @ Rx(inc + .02 * np.sin(c0 * 12.57 + 1) * anda + tomba) @ Ry(-lad + .03 * np.cos(c0 * 6.283) * anda); O = np.stack([X, Y, s.h(X, Y) + tam * (.262 + alt + .008 * np.sin(c0 * 12.57) * anda + .004 * np.sin(t * 5 + s.rs[:, 0]))], -1)
        R = np.zeros((n, len(NOMES), 3, 3)); P = np.zeros((n, len(NOMES), 3)); W = lambda M, v: np.einsum('nij,nj->ni', M, np.broadcast_to(v, (n, 3))); t1 = tam[:, None]
        def bota(k, M, p): R[:, IX[k]] = M; P[:, IX[k]] = p
        bota('torax', RB, O); r = s.rs
        RC = RB @ Rz(cab[:, 1] + .06 * np.sin(t * 2.3 + r[:, 1])) @ Rx(cab[:, 0] - .24 + .04 * np.sin(t * 3.1 + r[:, 2])); pc = O + W(RB, F.PESC) * t1; bota('cabeca', RC, pc)
        for l, sg in (('D', 1), ('E', -1)): bota('mand' + l, RC @ Rz(-sg * (mand + .05 + .05 * np.sin(t * 4 + r[:, 3])) * np.ones(n)), pc + W(RC, np.array([sg * .045, .150, -.034])) * t1)
        RP = RB @ Rx(.05 + gas * .3); pp = O + W(RB, F.PEC) * t1; bota('peciolo', RP, pp); RG = RP @ Rx(.03 + gas + .03 * np.sin(t * 2.7 + r[:, 4])) @ Rz(.05 * np.sin(t * 1.9 + r[:, 5]) - .05 * np.sin(c0 * 6.283) * anda); bota('gaster', RG, pp + W(RP, F.GAS) * t1)
        # pernas
        for i in range(3):
            for l, sg in (('D', 1), ('E', -1)):
                f0 = ((i + (sg < 0)) % 2) * .5 + [0, .03, -.02][i]; c = c0 + f0; k = np.floor(c); f = c - k; q = np.stack([(k + j + s.APOIO / 2 - s.fase - f0) * s.PASSO for j in (0, 1)], 1); xs, ys, as_ = s.em_s(q); rp = s.REPOUSO[i] * tam[:, None]; jit = .03 * np.sin(np.stack([k, k + 1], 1) * 2.4 + r[:, 6 + i][:, None] + sg)
                fx = xs + np.cos(as_) * (sg * rp[:, :1] * (1 + jit)) - np.sin(as_) * rp[:, 1:] ; fy = ys + np.sin(as_) * (sg * rp[:, :1] * (1 + jit)) + np.cos(as_) * rp[:, 1:]; g = np.clip((f - s.APOIO) / (1 - s.APOIO), 0, 1); g2 = g * g * (3 - 2 * g); x = fx[:, 0] * (1 - g2) + fx[:, 1] * g2; y = fy[:, 0] * (1 - g2) + fy[:, 1] * g2; pe = np.stack([x, y, s.h(x, y) + tam * (.006 + .085 * np.sin(np.pi * g) * np.clip(vel / .25, .0, 1))], -1)
                qd = O + W(RB, F.COXA[i] * [sg, 1, 1]) * t1; hz = pe - qd; hz[:, 2] = 0; D = np.linalg.norm(hz, axis=1, keepdims=True); hz = hz / (D + 1e-9); up = np.array([0, 0, 1.]); lado = W(RB, np.array([sg, 0, 0.])); dc = un(hz * .55 + lado * .25 - up * .62); bota(f'coxa{i}{l}', base(dc, un(lado + up * .5)), qd); p1 = qd + dc * .058 * t1
                Lf, Lt, La = F.FEM[i] * t1[:, 0], F.TIB[i] * t1[:, 0], F.TAR[i] * t1[:, 0]; an = np.radians(26) + .5 * np.clip((.30 * tam - D[:, 0]) / (.3 * tam), 0, 1) + .35 * np.sin(np.pi * g) * anda; tz = pe - hz * (La * np.cos(an))[:, None] + up * (La * np.sin(an))[:, None]; v = tz - p1; d = np.linalg.norm(v, axis=1); dm = (Lf + Lt) * .985; far = d > dm
                if far.any(): # esticada: o tornozelo recua para perto e o tarso liga ao pé
                    tz = np.where(far[:, None], p1 + v / d[:, None] * dm[:, None], tz); v = tz - p1; d = np.linalg.norm(v, axis=1)
                ca = np.clip((Lf**2 + d**2 - Lt**2) / (2 * Lf * np.maximum(d, 1e-6)), -1, 1); w = v / np.maximum(d, 1e-6)[:, None]; pol = un(up * 1.0 + hz * .15 - w * (w @ up)[:, None]); pol = un(pol - w * np.sum(pol * w, 1, keepdims=True)); jo = p1 + (w * ca[:, None] + pol * np.sqrt(1 - ca**2)[:, None]) * Lf[:, None]
                bota(f'femur{i}{l}', base(jo - p1, up + hz * .01), p1); bota(f'tibia{i}{l}', base(tz - jo, un(hz + up * .3)), jo); bota(f'tarso{i}{l}', base(pe - tz, up), tz)
        # antenas: varrem o chão na frente, alternadas
        for l, sg in (('D', 1), ('E', -1)):
            a1 = t * (5.5 + 1.2 * np.sin(r[:, 9])) + r[:, 10] + (sg > 0) * 2.6; esc = .95 + .16 * np.sin(a1) + ant[:, 0]; ele = .34 + .12 * np.sin(a1 * .83 + 1) + ant[:, 1]; M = RC @ Rz(-sg * esc) @ Rx(ele); b = pc + W(RC, F.ANT * [sg, 1, 1]) * t1; bota('escapo' + l, M, b); b = b + W(M, np.array([0, F.ESC, 0])) * t1
            dob = .86 + .22 * np.sin(a1 + .6) + ant[:, 2]; ba = .62 + .16 * np.sin(a1 * 1.31 + 2) + ant[:, 3]; M = RC @ Rz(-sg * (esc - dob)) @ Rx(ele * .2 - ba)
            for j in range(3): bota(f'fun{j}{l}', M, b); b = b + W(M, np.array([0, F.FL[j], 0])) * t1; M = M @ Rx(.10 + .05 * np.sin(a1 + j)) @ Rz(sg * .05)
        s.R, s.P = R, P; return s.pele(R, P)
    def pele(s, R, P):
        O = []
        for m, (V, N, U, I, J) in s.mod.m.items():
            RJ = R[:, J]; O.append(((np.einsum('avij,vj->avi', RJ, V) * s.tam[:, None, None] + P[:, J]).reshape(-1, 3), np.einsum('avij,vj->avi', RJ, N).reshape(-1, 3)))
        return O
def separa(L, T, fixa=(), minimo=.40, voltas=14, solo=None):
    """empurra de leve quem encosta em quem: caminhos macios, sem formiga atravessando formiga. L = Bandos com o mesmo T"""
    Tg = np.arange(T[0], T[-1], 1 / 30); tam = np.concatenate([b.tam for b in L]); f = lambda Q: np.concatenate([np.stack([np.interp(Tg, T, q) for q in getattr(b, Q)]) for b in L]); X, Y, A = f('X'), f('Y'), f('A'); n = len(X); DX, DY = np.zeros_like(X), np.zeros_like(Y); u = np.linspace(-.60, .40, 6); w = np.ones(n); w[list(fixa)] = 0; g = np.exp(-(np.arange(-9, 10) / 4.) ** 2); g /= g.sum(); eye = np.eye(n, dtype=bool)[:, :, None]
    for _ in range(voltas):
        x, y = X + DX, Y + DY; px = x[:, None] - np.sin(A)[:, None] * u[None, :, None] * tam[:, None, None]; py = y[:, None] + np.cos(A)[:, None] * u[None, :, None] * tam[:, None, None]
        gx, gy = px[:, None, :, None] - px[None, :, None], py[:, None, :, None] - py[None, :, None]; D = np.hypot(gx, gy); s = D.shape; F = D.reshape(n, n, -1, s[-1]); k = F.argmin(2)[:, :, None]; d = np.take_along_axis(F, k, 2)[:, :, 0]; gx = np.take_along_axis(gx.reshape(n, n, -1, s[-1]), k, 2)[:, :, 0]; gy = np.take_along_axis(gy.reshape(n, n, -1, s[-1]), k, 2)[:, :, 0]
        cx, cy = x[:, None] - x[None], y[:, None] - y[None]; cd = np.hypot(cx, cy) + 1e-6; q = np.clip(d / .15, 0, 1); ux = q * gx / (d + 1e-6) + (1 - q) * cx / cd; uy = q * gy / (d + 1e-6) + (1 - q) * cy / cd
        e = np.where((d < minimo) & ~eye, minimo - d, 0); pw = np.where(w[None] == 0, 1., .55)[:, :, None]; ax, ay = (e * ux * pw).sum(1) * w[:, None], (e * uy * pw).sum(1) * w[:, None]
        sm = lambda a: np.stack([np.convolve(np.pad(v, 9, 'edge'), g, 'valid') for v in a]); DX += sm(ax) * 1.3; DY += sm(ay) * 1.3
    i = 0
    for b in L: k = slice(i, i + b.n); i += b.n; b.trilho(T, b.X + np.stack([np.interp(T, Tg, v) for v in DX[k]]), b.Y + np.stack([np.interp(T, Tg, v) for v in DY[k]]), b.A)
