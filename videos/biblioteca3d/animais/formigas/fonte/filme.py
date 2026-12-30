"""o Short inteiro, por cena (quadros a 30 fps, seguindo a narração). python3 filme.py <cena> [w h passo amostras]"""
from cenas_teste import *
CENAS = dict(D1=(119, 159), D2=(159, 187), E1=(187, 240), E2=(240, 297), F1=(297, 332), F2=(332, 366), G1=(402, 437), G2=(437, 475), H1=(475, 521), H2=(521, 561), I=(561, 622), J1=(622, 656), J2=(656, 688), K1=(688, 736), K2=(736, 795))
fs = lambda x, y: sulco(np.asarray(x, float), np.asarray(y, float), h(x, y))
sai = lambda u: 1 - (1 - np.clip(u, 0, 1)) ** 3
def vis(c, al, l, g, foc, f, sois, ceu, expo, **k):
    cm = camera(c, al, g); return dict(cam=cm, lente=l, luzes=sois, ceu=ceu, foco=float(-(np.linalg.inv(cm) @ np.r_[foc, 1])[2]), f=f, expo=expo, **k)
DIA = ([SOL(7., 222, 47)], (1.25, (1, 1, 1)), .35); CHE = ([SOL(5.2, 215, 40, (1., .84, .66)), SOL(2.2, 50, 28, (.7, .88, 1.))], (.72, (.72, .92, 1.15)), .55); SON = ([SOL(5., 222, 40, (1, .74, .66)), SOL(1.6, 20, 40, (.55, .45, 1))], (.95, (.94, .78, 1.15)), .45)
def meio(u):
    """luz indo do dia comum para a visão do cheiro"""
    a, b = DIA, CHE; m = lambda x, y: tuple(np.asarray(x, float) * (1 - u) + np.asarray(y, float) * u); return ([SOL(7. * (1 - u) + 5.2 * u, 222 - 7 * u, 47 - 7 * u, m((1, .88, .70), (1., .84, .66))), SOL(.02 + 2.2 * u, 50, 28, (.7, .88, 1.))], (a[1][0] * (1 - u) + b[1][0] * u, m(a[1][1], b[1][1])), a[2] * (1 - u) + b[2] * u)
class Cheiro:
    """gotinhas do cheiro; cada uma acende no seu tempo t0"""
    def __init__(s, C, x, y, ra, t0, chao, nome='gota', seed=4, forca=1.):
        C.mat('cheiro', (.02, .10, .08), .3, emi=(.02 * forca, .95 * forca, .66 * forca), tipo=8); r = np.random.default_rng(seed); F_ = pedra(5, 1); n = len(x); R = giros(n, r) * np.array([1, 1, .6])[None, :, None]; s.P = np.stack([x, y, chao(x, y) + ra * .3 + .016], 1); s.t0 = np.broadcast_to(t0, n); V, s.N, U, I = copias(F_, np.zeros((n, 3)), R, ra); s.D = V.reshape(n, -1, 3); C.vivo(nome, 'cheiro', len(V), U, I)
    def quadro(s, t): u = np.clip((t - s.t0) / .16, 0, 1); k = np.where(u < 1, u * (1 + 1.6 * u * (1 - u) * 2), 1.); k = np.maximum(k, 1e-4); return [((s.D * k[:, None, None] + s.P[:, None]).reshape(-1, 3), s.N)]
def risca(n, eixo, y0, y1, esp=.15, seed=4, tam=.011, corta=True):
    """pontos do rastro ao longo do eixo"""
    r = np.random.default_rng(seed); y = r.uniform(y0, y1, n); x = eixo(y) + r.normal(0, esp, n) * (1 + .4 * np.sin(y * 2.1)); ra = tam * 3.4 ** (r.random(n) ** 2.2); k = livre(x, y) if corta else np.ones(n, bool); return x[k], y[k], ra[k]
def solta(T, X, Y, A, n, tam=1.15, esp=.05, seed=3, rt=.012, atras=.5):
    """gotas que a formiga deixa: nascem quando a ponta do abdome passa"""
    r = np.random.default_rng(seed); k = r.uniform(0, len(T) - 1, n); q = np.arange(len(T)); f = lambda a: np.interp(k, q, a); a = f(np.unwrap(A)); return f(X) + np.sin(a) * atras * tam + r.normal(0, esp, n), f(Y) - np.cos(a) * atras * tam + r.normal(0, esp, n), rt * 3.2 ** (r.random(n) ** 2), f(T) + r.uniform(0, .05, n)
def segue(b, T, s0, sent, eixo, v=2.2, lado=.33, seed=3, tr=.05):
    """fila que segue um eixo x = eixo(y), com velocidade igual ao longo da curva"""
    r = np.random.default_rng(seed); n = b.n; yy = np.linspace(-30, 40, 7001); L = np.r_[0, np.cumsum(np.hypot(np.diff(eixo(yy)), np.diff(yy)))]; se = np.broadcast_to(np.asarray(sent, float), n); of = se * lado + r.normal(0, tr, n); X, Y = [], []
    for i in range(n): l = np.interp(s0[i], yy, L) + se[i] * v * T; y = np.interp(l, L, yy); g = np.gradient(eixo(yy), yy); g = np.interp(y, yy, np.convolve(np.pad(g, 60, 'edge'), np.ones(121) / 121, 'valid')); nn = np.hypot(1, g); X.append(eixo(y) + of[i] / nn + .04 * np.sin(y * 1.4 + r.uniform(0, 6))); Y.append(y - of[i] * g / nn)
    X, Y = np.array(X), np.array(Y); b.trilho(T, X, Y, np.arctan2(-np.gradient(X, axis=1), np.gradient(Y, axis=1)))
def caminho():
    """o caminho torto da formiga sozinha, do fim do rastro de baixo ao rastro de cima; emenda com a trilha velha. por comprimento"""
    M = np.array([[float(xc(-1.75)), -1.75], [-.62, -1.28], [-1.12, -.62], [-.78, .02], [.05, -.12], [.72, -.42], [1.28, .05], [1.05, .74], [.48, 1.22], [float(xc(1.95)), 1.95]]); b = np.arange(-30, -1.95, .45); c = np.arange(2.4, 41, .45); P = np.concatenate([np.stack([xc(b), b], 1), M, np.stack([xc(c), c], 1)]); O = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]; u = np.linspace(0, 1, 24, endpoint=False)[:, None]; O.append(.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    Q = np.concatenate(O); l = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; k = np.argmin(np.abs(Q[:, 0] - xc(-1.75)) + np.abs(Q[:, 1] + 1.75)); f = np.argmin(np.abs(Q[:, 0] - xc(1.95)) + np.abs(Q[:, 1] - 1.95)); L = np.arange(l[0], l[-1], .02) ; X, Y = np.interp(L, l, Q[:, 0]), np.interp(L, l, Q[:, 1]); return L - l[k], X, Y, l[f] - l[k]
CL, CX, CY, CF = caminho(); CA = np.unwrap(np.arctan2(-np.gradient(CX), np.gradient(CY)))
def em_c(l, lado=0.):
    """ponto e rumo no caminho; l = comprimento desde o fim do rastro de baixo (0) até o de cima (CF)"""
    a = np.interp(l, CL, CA); return np.interp(l, CL, CX) + np.cos(a) * lado, np.interp(l, CL, CY) + np.sin(a) * lado, a
def segue_c(b, T, l0, sent, v=2.2, lado=0., seed=3, tr=.03):
    r = np.random.default_rng(seed); n = b.n; se = np.broadcast_to(np.asarray(sent, float), n); of = lado + r.normal(0, tr, n); l = np.asarray(l0, float)[:, None] + se[:, None] * v * T[None]; X, Y, _ = em_c(l, of[:, None]); b.trilho(T, X, Y, np.arctan2(-np.gradient(X, axis=1), np.gradient(Y, axis=1)))
def risca_c(n, l0, l1, esp, seed, tam):
    r = np.random.default_rng(seed); l = r.uniform(l0, l1, n); x, y, a = em_c(l, r.normal(0, esp, n)); return x, y, tam * 3.4 ** (r.random(n) ** 2.2), l
def cenario_(C, corte, clima, tira_=None):
    materiais(C, {'dia': 1., 'che': .80, 'son': .9}[clima]); casco(C, 1.45 if clima == 'che' else 1.); 
    if clima == 'son': poe_pele(C)
    chao(C, corte); C.ceu = borra(guardado('ceu', ceu_jardim)); tira_ and tira_(C)
def limpa(C, folha=True, pau=True):
    def fica(o): c = o[3].mean(0); return not ((folha and o[0] == 'seca' and np.hypot(c[0] - 4.6, c[1] + 1.) < 3.5) or (pau and o[0] == 'graveto' and abs(c[0]) < 5 and -9 < c[1] < 5))
    C.objs = [o for o in C.objs if fica(o)]
def colide(L, t):
    P = []; 
    for b in L: x, y, a, _ = b.em(t); u = np.linspace(-.56, .36, 7)[None] * b.tam[:, None]; P += [np.stack([x[:, None] - np.sin(a)[:, None] * u, y[:, None] + np.cos(a)[:, None] * u], -1)]
    P = np.concatenate(P); D = np.linalg.norm(P[:, None, :, None] - P[None, :, None], axis=-1).min((2, 3)) + np.eye(len(P)) * 9; i, j = np.unravel_index(D.argmin(), D.shape); return D[i, j], i, j, P[i, 3].round(1)
def busca(q, m, rs, t): return dict(cab=np.stack([m * (.30 + .16 * np.sin(t * 6 + rs)), m * .42 * np.sin(t * 4.3 + rs * 2)], 1), mand=m * .22, tomba=m * (.07 + .05 * np.sin(t * 5 + rs)), ant=np.stack([m * .16 * np.sin(t * 13 + rs), m * .22 * np.sin(t * 11 + rs), m * -.2, m * -.15], 1))
glow = lambda k: (lambda im, q: brilho(im, k))
# ---------------------------------------------------------------- imaginado
def D1():
    C = Cena(); cenario_(C, False, 'son'); C.mat('dedo_v', (1.2, .42, .34), .42, tc=C.it['dedo'], tn=C.it['dedo_n'], ta=C.it['dedo_r'], espec=.5, vern=.3, vasp=.2, emi=(.07, .004, .002)); a = Bando(0, 4, h, 1); b = Bando(1, 14, h, 2); m = Bando(0, 1, lambda x, y: 0 * np.asarray(x, float), 5); a.tam[:] = 1.3; m.tam[:] = 1.75; a.poe(C); b.poe(C); m.poe(C, 'm'); d1 = Dedo(C); d2 = Dedo(C, ('dedo_v', 'palma')); d2.s = d1; poda(C, d1.em([0, .2, -.05], 28, 42, giro=-25, curva=-13)[0][0][::23])
    t0, t1 = 119 / FPS, 163 / FPS; a.trilho(*anda_louca(4, [-1.9, 1.9, -1.0, 1.5], [-1.2, -1.2, -3.0, -3.4], t0, t1, cx=np.array([-1.9, 1.9, -1.0, 1.5]), cy=np.array([-1.2, -1.2, -3.0, -3.4]), rx=.35, ry=.35)); b.trilho(*anda_louca(14, np.linspace(-4, 4, 14), 3 + 2.4 * np.sin(np.arange(14) * 2.4), t0, t1, seed=9, cy=3.6, rx=4.6, ry=3.4)); separa([a, b], a.T); parado(m, [0], [0], [0]); BT = 143
    V0, N0 = d1.em([0, .2, -.05], 28, 42, giro=-25, curva=-13)[1]; nq = np.sum(un(np.array([-.6, -10.4, 3.7]) - V0) * un(N0), 1); z_ = (np.abs(V0[:, 2] - 1.75) < .12) & (np.hypot(V0[:, 0], V0[:, 1]) < 2.6); c_ = np.where(z_)[0][np.argmax(nq[z_])]; o = np.argsort(np.linalg.norm(V0 - V0[c_], axis=1))[:300]
    def quadro(q):
        t = q / FPS; dor = np.exp(-max(q - BT, 0) / 7.) * (q >= BT); D_ = d1.em([.10 * dor * np.sin(q * 2.4), .2, -.05 + .75 * s3(cl(BT, BT + 4, q)) * (1 - .35 * s3(cl(BT + 6, 159, q))) + .06 * dor * np.sin(q * 3.1)], 28 + 6 * dor * np.sin(q * 1.9), 42 + 3 * dor * np.sin(q * 2.2), giro=-25, curva=-13 - 4 * dor); V, N = D_[1]
        sobe = s3(cl(119, 140, q)); p = V[o].mean(0); n = un(N[o].mean(0)); y = np.array([-.42, .1, -.9]); y = un(y - n * (y @ n)); R = np.stack([np.cross(y, n), y, n], 1); ab = .95 * s3(cl(126, 138, q)) * (1 - cl(BT - 2, BT, q)) + .10; vib = np.sin(q * 2.9) * .03
        M = m.quadro(t, mand=np.array([ab]), cab=np.array([[-.40 + .28 * s3(cl(126, 138, q)) * (1 - cl(BT - 2, BT, q)), .10 * np.sin(q * .9) * (q < BT)]]), gas=np.array([-.45 + .22 * np.sin(q * .8)]), ant=np.array([[.2 * np.sin(q * .9), .2, 0, 0]])); M = [(v @ R.T + p - n * .015 + R[:, 1] * (-.10 * (1 - sobe) + .05 * (q >= BT - 1)) + R[:, 0] * vib, w @ R.T) for v, w in M]
        fora = [(v + np.array([0, 0, -400.]), n_) for v, n_ in D_]; X = a.quadro(t, cab=np.full((4, 2), .25), mand=np.full(4, .3)) + b.quadro(t) + M + (fora + D_ if q >= BT else D_ + fora)
        u = cl(119, 159, q); im = np.exp(-max(q - BT, 0) / 3.) * (q >= BT); e = s3(cl(119, 141, q)); z = sai(cl(BT, BT + 5, q)); c = np.array([-1.5 + .5 * e, -6.3 + 1.2 * e - .9 * z, 3.0 - .5 * e + .5 * z]) + [.06 * im * np.sin(q * 2.6), 0, .08 * im * np.cos(q * 3.1)]; al = np.array([.0, .0, 1.75 + .25 * z]); return X, vis(c, al, 34 + 3 * e - 6 * z, -7 + 9 * e - 8 * z, p, .55, *SON)
    return C, quadro, sonho
def D2():
    C = Cena(); cenario_(C, False, 'son'); C.mat('dedo_v', (1.2, .42, .34), .42, tc=C.it['dedo'], tn=C.it['dedo_n'], ta=C.it['dedo_r'], espec=.5, vern=.3, vasp=.2, emi=(.07, .004, .002)); a = Bando(0, 6, h, 1); b = Bando(1, 12, h, 2); a.tam[:] = 1.3; b.tam[:] = 1.3; a.poe(C); b.poe(C); d = Dedo(C, ('dedo_v', 'palma')); poda(C, d.em([0, .2, -.05], 28, 42, giro=-25, curva=-13)[0][0][::23]); T = np.linspace(-.5, 1.5, 300); ex = lambda y: xc(y) - 1.75 * np.exp(-((np.asarray(y, float) - .1) / 1.6) ** 2); y0 = 2.2 - 1.75 * np.arange(6); segue(a, T, y0, -1, ex, v=3.1, lado=0); segue(b, T, 2.2 + 1.75 * np.arange(1, 13), -1, ex, v=3.1, lado=0, seed=8)
    def quadro(q):
        t = (q - 159) / FPS; u = cl(159, 187, q); pula = np.abs(np.sin(q * .55 + np.arange(6))) * .05; X = a.quadro(t, alt=pula, cab=np.stack([np.full(6, .28), np.zeros(6)], 1), gas=np.full(6, -.2)) + b.quadro(t) + d.em([.03 * np.sin(q * 2.2), .2, -.05], 28 + 1.2 * np.sin(q * 1.7), 42, giro=-25, curva=-13 + 2 * np.sin(q * 1.3)); c = np.array([-1.7 - 2.6 * s3(u), -6.3 + .5 * u, 1.35 + .9 * u]); return X, vis(c, [-.45 + .1 * u, -.8, .75 + .1 * u], 34 - 2 * u, 7 - 12 * s3(u), [-1.2, -2.0, .4], .45, *SON)
    return C, quadro, sonho
# ---------------------------------------------------------------- antenas
def E(nome):
    C = Cena(); cenario_(C, False, 'dia', limpa); a = Bando(0, 3, h, 7); b = Bando(1, 9, h, 2); a.poe(C); b.poe(C); T = np.linspace(-.6, 4.6, 700); v = 1.15; segue(a, T, np.array([.3, 1.95, 3.6]), -1, xc, v=v, lado=0, tr=.03); segue(b, T, 5.3 + 1.6 * np.arange(9), -1, xc, v=v, lado=0, seed=9)
    def quadro(q):
        t = (q - 187) / FPS; bate = np.sin(q * .52); X = a.quadro(t, cab=np.array([[.10 + .05 * np.sin(q * .2), .16 * np.sin(q * .11)]] * 3), ant=np.array([[.14 * np.sin(q * .43), .10, .10, .18 * bate], [0, 0, 0, 0], [0, 0, 0, 0]])) + b.quadro(t); x, y, _, _ = [k[0] for k in a.em(t)]; z = float(h(x, y))
        if nome == 'E1': u = cl(187, 240, q); e = sai(cl(187, 200, q)); c = np.array([x + 1.5 - 1.1 * s3(u), y - 3.15 + .45 * e + .30 * u, z + 1.05 - .35 * u]); return X, vis(c, [x + .02, y - .30, z + .36], 37 + 9 * e + 4 * u, 8 - 14 * s3(u), [x, y - .25, z + .36], .95, *DIA)
        u = cl(240, 297, q); i = IX['fun2D']; P = a.P[0, i]; pt = P + a.R[0, i][:, 1] * .1; e = s3(u); az = np.radians(-172 + 50 * e); al = np.array([x + .06 - .10 * e, y - .52 - .10 * e, z + .22 - .04 * e]); r_ = 2.15 - .35 * e; c = al + [r_ * np.cos(az), r_ * np.sin(az), .62 - .10 * e]; return X, vis(c, al, 47 + 9 * s3(cl(250, 290, q)), -9 + 17 * e, al, 1.0, *DIA)
    return C, quadro, None
# ---------------------------------------------------------------- o cheiro
def F(nome):
    C = Cena(); cenario_(C, False, 'che', limpa); a = Bando(0, 6, h, 1); b = Bando(1, 14, h, 2); x, y, ra = risca(11000, xc, -11, 17, corta=False); q0 = CENAS[nome][0]; t0 = .10 + np.abs(y + 8.) / 26. * .62 if nome == 'F1' else -9.; ch = Cheiro(C, x, y, ra, t0, h); a.poe(C); b.poe(C); T = np.linspace(-.6, 2., 400); se = -1 if nome == 'F1' else -1; segue(a, T, 3.1 - 1.6 * np.arange(6), se, xc, lado=0, tr=.06); segue(b, T, 3.1 + 1.55 * np.arange(1, 15), se, xc, lado=0, tr=.08, seed=8)
    def quadro(q):
        t = (q - q0) / FPS; X = ch.quadro(t) + a.quadro(t) + b.quadro(t)
        if nome == 'F1': u = cl(297, 332, q); e = .55 * sai(u) + .45 * u; L = meio(s3(cl(298, 311, q))); c = np.array([1.4 + .9 * e, -7.2 - 1.6 * e, 1.9 + 2.6 * e]); return X, vis(c, [-.25, -1.6 + 1.2 * e, .1], 36 - 5 * e, -8 + 11 * e, [xc(-3.), -3., .2], .5, *L)
        u = cl(332, 366, q); y_ = -6.4 + 7.4 * s3(u) ; c = np.array([float(xc(y_)) + .95 - .3 * u, y_ - 1.2, .95 + .25 * u]); return X, vis(c, [float(xc(y_ + 2.2)) - .15, y_ + 2.4, .15], 30, 10 - 18 * s3(u), [float(xc(y_ + 1.6)), y_ + 1.6, .2], .75, *CHE)
    return C, quadro, glow(.55)
def G(nome):
    C = Cena(); cenario_(C, False, 'che', limpa); a = Bando(0, 4, h, 1); b = Bando(1, 12, h, 2); T = np.linspace(-1.2, 4.6, 900); v = 1.55; q0 = 366; segue(a, T, 1.0 + 1.75 * np.arange(4), -1, xc, v=v, lado=0, tr=.03); segue(b, T, np.r_[1.0 - 1.75 * np.arange(1, 4), 1. + 1.75 * np.arange(4, 13)], -1, xc, v=v, lado=0, tr=.05, seed=9); x, y, ra = risca(3000, xc, -11, 17, corta=False, esp=.14, tam=.0078); ch = Cheiro(C, x, y, ra, -9., h); x, y, ra, t0 = solta(T, a.X[0], a.Y[0], a.A[0], 2600, esp=.055, rt=.0130); nv = Cheiro(C, x, y, ra, t0, h, 'nova', 6); a.poe(C); b.poe(C)
    def quadro(q):
        t = (q - q0) / FPS; X = ch.quadro(t) + nv.quadro(t) + a.quadro(t, gas=np.array([-.16 + .10 * np.sin(q * .5), 0, 0, 0]) * (nome == 'G1'), ant=np.array([[0, 0, 0, 0], [.1 * np.sin(q * .5), .08, .1, .1 * np.sin(q * .6)], [0, 0, 0, 0], [0, 0, 0, 0]])) + b.quadro(t); x, y, _, _ = a.em(t)
        if nome == 'G1':
            q = 366 + (q - 402) * 70 / 34; u = cl(366, 437, q); m = s3(cl(384, 420, q)); al = np.array([x[0], y[0] + .35, .30]) * (1 - m) + np.array([x[1], y[1] - .35, .30]) * m; ang = np.radians(-28 - 34 * m + 10 * u); R = 3.5 - .55 * m - .5 * sai(cl(366, 376, q)); c = al + [R * np.cos(ang), R * np.sin(ang), .85 + .5 * m]; return X, vis(c, al, 38 + 3 * m, 7 - 12 * s3(u), al, .85, *CHE)
        u = cl(437, 475, q); e = s3(u); al = np.array([x[1] * .5 + x[0] * .5, y[1] * .45 + y[0] * .55, .15]); c = np.array([x[1] + .55 - .85 * e, y[1] + 2.3 - .35 * e, 2.1 + .75 * e]); return X, vis(c, al, 33 - 3 * e, -9 + 15 * e, [x[1], y[1], .3], .7, *CHE)
    return C, quadro, glow(.55)
# ---------------------------------------------------------------- o buraco
def Hb(nome):
    C = Cena(); cenario_(C, True, 'che', limpa); q0 = 475; T0 = 5.; ya = np.r_[-1.2, -2.9, -4.6, -6.3, -8.0]; yb = np.r_[1.3, 3.0, 4.7, 6.4, 8.1, 9.8, 11.5, 13.2]; ja = np.r_[-2.6, -5.0]; jb = np.r_[3.6, 6.2, 9.0]; y0 = np.r_[ya, yb, ja, jb]; se = np.r_[np.ones(5), -np.ones(8), -np.ones(2), np.ones(3)]; T, X, Y, A, Mo = anda_trilha(len(y0), y0 - se * 1.6, se, t1=T0 + 3.2, t0=T0 - .75, seed=5); k0 = np.searchsorted(T, T0 + 1.); o = np.argsort(np.abs(Y[:, k0]))
    pr, lo = o[:9], o[9:]; a = Bando(0, 9, fs, 1); b = Bando(1, len(lo), fs, 2); x, y, ra = risca(9500, xc, -11, 17); ch = Cheiro(C, x, y, ra, -9., fs); a.poe(C); b.poe(C); a.trilho(T, X[pr], Y[pr], A[pr]); b.trilho(T, X[lo], Y[lo], A[lo]); separa([a, b], T); rs = np.random.default_rng(4).uniform(0, 6.28, len(y0)); Mi = lambda t, k: np.array([np.interp(t, T, Mo[i]) for i in k])
    def quadro(q):
        t = T0 + (q - q0) / FPS; X_ = ch.quadro(t) + a.quadro(t, **busca(q, Mi(t, pr), rs[pr], t)) + b.quadro(t, **busca(q, Mi(t, lo), rs[lo], t))
        if nome == 'H1': u = cl(475, 521, q); e = .5 * sai(u) + .5 * u; c = np.array([-2.9 + 1.0 * e, -4.8 - 2.9 * e, 3.2 + 3.2 * e]); return X_, vis(c, [-.05, -.1 + .45 * e, 0], 35 - 2 * e, 13 - 17 * e, [0, -1.2, .2], .5, *CHE)
        u = cl(521, 561, q); e = s3(u); az = np.radians(62 + 44 * e); c = np.array([.1 + 4.2 * np.cos(az), -1.0 + 4.2 * np.sin(az), 2.3 - .25 * e]); return X_, vis(c, [.05, -1.15, .05], 36 + 5 * e, -9 + 15 * e, [0, -1.6, .3], .6, *CHE)
    return C, quadro, glow(.55)
def I_():
    C = Cena(); cenario_(C, True, 'che', lambda C: limpa(C, folha=False)); q0 = 561; T = np.linspace(-.5, 2.6, 800); dt = T[1] - T[0]; a = Bando(0, 2, fs, 1); b = Bando(1, 13, fs, 2); x, y, ra = risca(9500, xc, -11, 17); ch = Cheiro(C, x, y, ra, -9., fs); a.poe(C); b.poe(C)
    # uma se perde para o lado; a outra desiste e volta por onde veio
    w = 3.4 * np.sin(T * 4.4 + .4) + 1.6 * np.sin(T * 9.3); v = 1.7 + .7 * np.sin(T * 5.) - 1.2 * np.exp(-((T - 1.45) / .22) ** 2); A1 = -1.35 + np.cumsum(w) * dt * .9; X1 = .95 - np.cumsum(np.sin(A1) * v) * dt; Y1 = -2.15 + np.cumsum(np.cos(A1) * v) * dt - .25 * T; g = ss(.05, .75, T); A2 = 0 + g * 3.0; v2 = .9 + 1.2 * ss(.5, 1., T); X2 = -.35 - np.cumsum(np.sin(A2) * v2) * dt; Y2 = -2.35 + np.cumsum(np.cos(A2) * v2) * dt; a.trilho(T, np.stack([X1, X2]), np.stack([Y1, Y2]), np.stack([A1, A2]))
    y0 = np.r_[-1.75, -5.4, -7.2, 1.7, 2.1, 3.6, 5.2, 6.8, 8.4, 10, 11.6, 13.2, 14.8]; r = np.random.default_rng(3); xx = xc(y0) + np.r_[-.95, .1, 0, -.8, .75, 0, .1, -.1, 0, .1, 0, 0, .1]; aa = np.r_[.5, 0, 0, 2.4, 3.9, np.full(8, np.pi)]; f1, f2 = r.uniform(0, 6, 13), r.uniform(0, 6, 13); b.trilho(T, xx[:, None] + .10 * np.sin(T[None] * 2.1 + f1[:, None]), y0[:, None] + .10 * np.sin(T[None] * 1.7 + f2[:, None]), aa[:, None] + .45 * np.sin(T[None] * 2.6 + f1[:, None])); separa([a, b], T); rs = r.uniform(0, 6, 2)
    def quadro(q):
        t = (q - q0) / FPS; X_ = ch.quadro(t) + a.quadro(t, **busca(q, np.array([1., .5]), rs, t)) + b.quadro(t, **busca(q, np.full(13, .8), f1, t)); u = cl(561, 622, q); x, y, _, _ = [np.mean([k_[0] for k_ in (a.em(t + d)[j] for d in (-.12, 0, .12))]) for j in range(4)]; e = s3(u); al = np.array([x * .8 + .1 * (1 - u), y * .85 - .2, .1]); c = al + [.9 - 2.2 * e, -3.9 - .5 * e, 2.5 + 1.5 * e]; return X_, vis(c, al, 38 - 4 * e, 10 - 15 * e + 3 * np.sin(u * 6.28), [x, y, .25], .55, *CHE)
    return C, quadro, glow(.55)
VS = 3.05
def sozinha(T):
    """a que acerta sem querer: anda, hesita, vira, anda. comprimento andado em cada tempo"""
    ve = VS * (1 - .55 * np.exp(-((T - .42) / .10) ** 2) - .5 * np.exp(-((T - 1.02) / .10) ** 2)); l = np.r_[0, np.cumsum(ve[1:] * np.diff(T))]; return l - np.interp(0, T, l) + .85
def J(nome):
    C = Cena(); cenario_(C, True, 'che', limpa); q0 = 622; T = np.linspace(-.8, 3.4, 1000); a = Bando(0, 3, fs, 1); b = Bando(1, 14, fs, 2); x, y, ra = risca(9500, xc, -11, 17); ch = Cheiro(C, x, y, ra, -9., fs); l = sozinha(T); xj, yj, _ = em_c(l); aj = np.arctan2(-np.gradient(xj), np.gradient(yj))
    x, y, ra, t0 = solta(T, xj, yj, aj, 2600, esp=.06, rt=.0125); k = np.abs(y) < 2.0; nv = Cheiro(C, x[k], y[k], ra[k], t0[k], fs, 'nova', 6); a.poe(C); b.poe(C); r = np.random.default_rng(3); f = r.uniform(0, 6, 2); w = lambda s, z, f_: s[:, None] + z * np.sin(T[None] * 2.1 + f_[:, None])
    y0 = np.r_[-3.7, 3.7]; a.trilho(T, np.vstack([xj, w(xc(y0) + np.r_[.05, -.05], .05, f)]), np.vstack([yj, w(y0, .07, f)]), np.vstack([aj, w(np.r_[0, np.pi], .4, f)]))
    y1 = np.r_[-5.3, -6.9, -8.5, 5.2, 6.7, 8.2, 9.7, 11.2, 12.7, 14.2, 15.7, 17.2, 18.7, 20.]; g = r.uniform(0, 6, 14); b.trilho(T, w(xc(y1) + r.normal(0, .08, 14), .05, g), w(y1, .08, g), w(np.where(y1 < 0, 0, np.pi), .25, g)); separa([a, b], T, fixa=[0])
    suav = lambda t: [np.mean([np.interp(t + d, T, k_) for d in (-.16, -.08, 0, .08, .16)]) for k_ in (xj, yj)]
    def quadro(q):
        t = (q - q0) / FPS; X_ = ch.quadro(t) + nv.quadro(t) + a.quadro(t, **busca(q, np.array([.45, .9, .9]), np.r_[0, f], t)) + b.quadro(t, **busca(q, np.full(14, .6), g, t)); x, y = suav(t); z = float(fs(x, y))
        if nome == 'J1': u = cl(622, 656, q); e = s3(u); al = np.array([x * .75 - .12, y * .8 - .30, .05]); c = al + [-1.5 + 2.6 * e, -3.5 - .1 * e, 3.0 + .5 * e]; return X_, vis(c, al, 38 + 3 * e, -9 + 14 * e, [x, y, z + .2], .55, *CHE)
        u = cl(656, 688, q); e = .6 * sai(u) + .4 * u; al = np.array([.12 + .22 * e, .10 + .55 * e, .05]); c = np.array([1.3 - 1.5 * e, 4.9 + .2 * e, 3.3 + .9 * e]); return X_, vis(c, al, 38 - 2 * e, 11 - 16 * e, [x, y, .2], .5, *CHE)
    return C, quadro, glow(.55)
def K(nome):
    k1 = nome == 'K1'; C = Cena(); cenario_(C, True, 'che', limpa); q0 = CENAS[nome][0]; T = np.linspace(-.8, 3.2, 900); x, y, ra = risca(9500, xc, -11, 17); ch = Cheiro(C, x, y, ra, -9., fs); r = np.random.default_rng(2); v = 2.35
    x, y, ra, l = risca_c(2300, -.1, CF + .1, .065, 7, .0125); x2, y2, r2, l2 = risca_c(1700, -.1, CF + .1, .10, 8, .0125); nv = Cheiro(C, np.r_[x, x2], np.r_[y, y2], np.r_[ra, r2], np.r_[np.full(len(x), -9.), np.maximum(l2 - 1.9, 0) / v + r.uniform(.05, .7, len(x2)) if k1 else np.full(len(x2), -9.)], fs, 'nova', 6)
    if k1: # fila de uma atrás da outra, só na linha nova; a de cima ainda espera
        a = Bando(0, 5, fs, 1); b = Bando(1, 14, fs, 2); a.poe(C); b.poe(C); segue_c(a, T, 1.9 - 1.42 * np.arange(5), 1, v=v, tr=.02); segue_c(b, T, np.r_[1.9 - 1.42 * np.arange(5, 9), CF + 3.6 + 1.6 * np.arange(10)], np.r_[np.ones(4), np.ones(10)], v=v, lado=0, tr=.05, seed=8)
    else:
        a = Bando(0, 9, fs, 1); b = Bando(1, 26, fs, 2); a.poe(C); b.poe(C); l1 = CF + 4. - 1.75 * np.arange(12); l2_ = -2.2 + 1.85 * np.arange(23); s_ = np.r_[l1, l2_]; se = np.r_[np.ones(12), -np.ones(23)]; pr = np.argsort(np.abs(s_ - 1.))[:9]; lo = np.setdiff1d(np.arange(35), pr); segue_c(a, T, s_[pr], se[pr], v=v, lado=.29 * se[pr], tr=.02); segue_c(b, T, s_[lo], se[lo], v=v, lado=.29 * se[lo], tr=.03, seed=8); separa([a, b], T, minimo=.34)
    def quadro(q):
        t = (q - q0) / FPS; X_ = ch.quadro(t) + nv.quadro(t) + a.quadro(t) + b.quadro(t)
        if k1: u = cl(688, 736, q); e = .4 * sai(u) + .6 * s3(u); az = np.radians(-22 - 62 * e); c = np.array([.1 + 4.6 * np.cos(az), 4.6 * np.sin(az) - .1, 3.0 + .5 * e]); return X_, vis(c, [.12, -.15 + .30 * e, .05], 37 - 2 * e, 10 - 15 * e, [.1, -.2, .15], .5, *CHE)
        u = cl(736, 795, q); e = .45 * sai(u) + .55 * u; c = np.array([.9, -4.4, 2.9]) * (1 - e) + np.array([-1.7, -8.7, 5.6]) * e; return X_, vis(c, np.array([.25, .1, .0]) * (1 - e) + np.array([.15, .55, .25]) * e, 35 - 3 * e, -15 * (1 - e) + 5 * e, [.2, -.6, .1], .5, *CHE)
    return C, quadro, glow(.60)
FAZ = dict(D1=D1, D2=D2, E1=lambda: E('E1'), E2=lambda: E('E2'), F1=lambda: F('F1'), F2=lambda: F('F2'), G1=lambda: G('G1'), G2=lambda: G('G2'), H1=lambda: Hb('H1'), H2=lambda: Hb('H2'), I=I_, J1=lambda: J('J1'), J2=lambda: J('J2'), K1=lambda: K('K1'), K2=lambda: K('K2'))
if __name__ == '__main__':
    import time, shutil; nm = sys.argv[1]; nm[0] in 'JK' and not os.environ.get('VAI') and sys.exit('espera o final novo'); w, hh, passo, am_ = [int(v) for v in sys.argv[2:6]] if len(sys.argv) > 5 else (270, 480, 8, 1); z = time.time(); C, quadro, pos = FAZ[nm](); a0, a1 = CENAS[nm]; D = f'/home/user/w/fl_{nm}_{w}'; S = D + '/s'; os.makedirs(S, exist_ok=True); L = list(range(a0, a1, passo)); L = L + [a1 - 1] if passo > 1 and L[-1] != a1 - 1 else L
    for f in glob.glob(D + '/q*.bin') + glob.glob(S + '/f*.jpg'): os.remove(f)
    LB = [c.cell_contents for c in quadro.__closure__ if isinstance(c.cell_contents, Bando)]; tl = [c.cell_contents for n_, c in zip(quadro.__code__.co_freevars, quadro.__closure__) if n_ == 'q0']; tl = tl[0] if tl else dict(D1=0, D2=159, E1=187, E2=187)[nm]; of = 5. if nm in ('H1', 'H2') else 0.
    if nm != 'D1': W_ = sorted([(colide(LB, of + (q - tl) / FPS), q) for q in range(a0, a1, 2)], key=lambda k: k[0][0])[:4]; print(nm, 'mais perto', [(round(float(k[0][0]), 2), int(k[0][1]), int(k[0][2]), k[0][3].tolist(), k[1]) for k in W_])
    for i, q in enumerate(L): M, k = quadro(q); C.quadro(D, i, M, **k)
    C.grava(D); print(nm, 'montou', round(time.time() - z, 1), flush=True); rende(D, S, 0, len(L), w, hh, passo=am_); O = f'/home/user/w/fl_out_{w}'; os.makedirs(O, exist_ok=True)
    for i, q in enumerate(L): im = Image.open(f'{S}/f{i:05d}.jpg').convert('RGB'); im = pos(im, q) if pos else im; im.save(f'{O}/f{q:05d}.jpg', quality=95)
    for f in glob.glob(D + '/q*.bin'): os.remove(f)
    print('fim', nm, round(time.time() - z, 1))
