"""cenários do Short. python3 cenas.py <nome> [w h]"""
import sys, glob; from pele_tex import *; from anda import *; from p1 import fila; import mao
from PIL import ImageFilter
SULCO = dict(x0=-1.5, x1=2.0, y=0., w=.80, f=.26)
def sulco(X, Y, Z, S=SULCO):
    """risco do dedo na terra: fundo liso e beirada empurrada"""
    x = np.clip(X, S['x0'], S['x1']); d = np.hypot(X - x, Y - S['y'] - .10 * np.sin(X * 1.3)) / S['w']; n = am(G2, X / 9, Y / 9); n2 = am(G2, X / 13 + .3, Y / 13)
    return Z - S['f'] * ss(1.10, .25, d + .04 * n2) + .085 * np.exp(-((d - 1.20 - .05 * n2) / .28) ** 2) * (1 + .35 * np.clip(n2, -1, 1)) * (1 + .2 * np.clip(n, -1, 1)) + .02 * n * np.exp(-((d - 1.2) / .4) ** 2)
def livre(x, y): d = np.hypot(x - np.clip(x, SULCO['x0'], SULCO['x1']), y - SULCO['y']); return d > SULCO['w'] * 1.02
def chao(C, corte, jan=(-9, 9, -11, 17), **k):
    if corte: C.obj('chao', 'terra', *malha_chao(*jan, .035, mexe=sulco)); C.obj('longe', 'terra', *malha_chao(-90, 90, -40, 140, .7, .32)); monta(C, livre=livre, chao=False, jan=jan, **k); beirada(C)
    else: monta(C, jan=jan, **k)
def beirada(C, n=1500):
    """grãos amontoados na beira do risco"""
    r = np.random.default_rng(8); S = SULCO; F_ = [pedra(60 + i, 2) for i in range(6)]; a = r.random(n); per = r.uniform(S['x0'], S['x1'], n); lado = r.choice([-1, 1], n); d = S['w'] * r.normal(1.2, .13, n); x, y = per, S['y'] + lado * d + .10 * np.sin(per * 1.3); po = r.random(n) < .3; g = r.uniform(-1.4, 1.4, n) + np.where(r.random(n) < .5, 0, np.pi); x = np.where(po, np.where(np.cos(g) > 0, S['x1'], S['x0']) + np.cos(g) * d, x); y = np.where(po, S['y'] + np.sin(g) * d, y); ra = .018 * (.095 / .018) ** (r.random(n) ** 2.2); z = sulco(x, y, h(x, y)) + ra * .35; P = np.stack([x, y, z], -1); co = r.choice(6, n, p=[.3, .26, .16, .1, .06, .12]); f = r.integers(0, 6, n); R = giros(n, r)
    for c in range(6): L = [copias(F_[k], P[q], R[q], ra[q]) for k in range(6) for q in [(co == c) & (f == k)] if q.any()]; L and C.obj(f'beira{c}', f'grao{c}', *junta(L))
class Dedo:
    """mão posta na cena pela ponta do indicador"""
    def __init__(s, C, mat=('dedo', 'palma')):
        s.m = mao.Mao(); s.V, s.M, s.I, s.R, s.ix = mao.veste(s.m, 3); s.C = C; s.k = [C.vivo('mao_' + n, mat[n == 'palma'], len(s.ix), U, J) for n, J, U in s.R]
    def em(s, ponta, az, incl, giro=0., curva=0.):
        """ponta = onde a polpa encosta; az = de onde o braço vem (graus, 0 = +x); incl = inclinação da mão"""
        P = s.m.pose(mao.aponta(curva), s.V, s.M); N = normais(P, s.I); b = s.m.b['index_03']; p = s.m.R[b] @ s.m.ponta('index') + s.m.T[b]; R = rot(0, 0, az + 90) @ rot(-incl, 0, 0) @ rot(0, giro, 0); Q = (P - p) @ R.T; perto = Q[np.linalg.norm(Q, axis=1) < 1.6]; Q = Q - [0, 0, perto[:, 2].min()] + np.asarray(ponta); N = N @ R.T; return [(Q[s.ix], N[s.ix])] * len(s.k)
def gotas(C, n=5200, y0=-11, y1=17, buraco=True, esp=.17, seed=4, x=None, y=None, nome='gota', forca=1., tam=.014):
    """o cheiro: gotinhas que brilham no chão da trilha"""
    C.mat('cheiro', (.02, .10, .08), .3, emi=(.02 * forca, .95 * forca, .66 * forca), tipo=8); r = np.random.default_rng(seed); F_ = pedra(5, 1)
    if y is None: y = r.uniform(y0, y1, n); x = xc(y) + r.normal(0, esp, n) * (1 + .4 * np.sin(y * 2.1))
    k = livre(x, y) if buraco else np.ones(len(x), bool); x, y = x[k], y[k]; ra = tam * (3.4) ** (r.random(len(x)) ** 2.2); C.obj(nome, 'cheiro', *copias(F_, np.stack([x, y, (sulco(x, y, h(x, y)) if buraco else h(x, y)) + ra * .3 + .016], -1), giros(len(x), r) * np.array([1, 1, .6])[None, :, None], ra))
def parado(b, X, Y, A, chao=None): T = np.array([-9., 9.]); f = lambda a: np.repeat(np.asarray(a, float)[:, None], 2, 1); b.trilho(T, f(X), f(Y), f(A))
def brilho(im, k=.55, r=(6, 22, 60), lim=.55):
    a = np.asarray(im).astype(np.float32) / 255; g = np.clip(a[..., 1] - a[..., 0] * 1.0 - .10, 0, 1)[..., None]; m = a * np.clip(g * 3, 0, 1); e = im.width / 1080; o = a.copy()
    for q in r: b = np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(q * e))).astype(np.float32) / 255; o = 1 - (1 - o) * (1 - np.clip(b * k * 1.5, 0, 1))
    return Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8))
def interrog(C, P, tam, giro):
    """? gordinho em 3D"""
    C.mat('duvida', (1., .62, .03), .22, espec=.6, vern=1., emi=(.55, .28, .01)); t = np.linspace(0, 1, 40); a = np.radians(200 - 285 * t); X = .30 * np.cos(a); Z = .62 + .30 * np.sin(a); x1, z1 = X[-1], Z[-1]; Qx = np.r_[X, x1 * .45, 0, 0, 0]; Qz = np.r_[Z, z1 - .10, z1 - .20, z1 - .28, z1 - .34]; L_ = np.r_[0, np.cumsum(np.hypot(np.diff(Qx), np.diff(Qz)))]; q = np.linspace(0, L_[-1], 60); X = np.interp(q, L_, Qx); Z = np.interp(q, L_, Qz); g = np.linspace(0, 1, 60); ra = .092 * np.sqrt(np.clip(1 - np.maximum(np.abs(g - .5) * 2 - .9, 0) ** 2 / .0101, .002, 1)); tx, tz = np.gradient(X), np.gradient(Z); l_ = np.hypot(tx, tz); w_ = np.linspace(0, 2 * np.pi, 21); P3 = np.stack([X, 0 * X, Z], 1)[:, None] + ra[:, None, None] * (np.cos(w_)[None, :, None] * np.stack([-tz / l_, 0 * tx, tx / l_], 1)[:, None] + np.sin(w_)[None, :, None] * np.array([0, 1., 0])); V, N, U, I = casca(P3); F_ = pedra_lisa(); L = [(V, N, U, I), (F_[0] * .105 + [0, 0, -.08], *F_[1:])]; M = rot(0, 0, giro); V, N, U, I = junta(L); C.obj('duvida', 'duvida', V * tam @ M.T + P, N @ M.T, U, I)
def pedra_lisa():
    V, _, U, I = pedra(1, 3); E = un(V); return E, E, U, I
def borra(a, g=2.6):
    h_, w, _ = a.shape; fy = np.fft.fftfreq(h_)[:, None]; fx = np.fft.fftfreq(w)[None]; s = g / 360 * w; k = np.exp(-2 * (np.pi * s) ** 2 * (fx ** 2 + fy ** 2))[..., None]; return np.maximum(np.real(np.fft.ifft2(np.fft.fft2(a, axes=(0, 1)) * k, axes=(0, 1))), 0)
def cena(nome):
    C = Cena(); k = {}; pos = None; ceu = borra(guardado('ceu', ceu_jardim))
    if nome in ('quintal', 'dedo'):
        materiais(C); casco(C); poe_pele(C); chao(C, True); C.ceu = ceu; a = Bando(0, 5, h, 1); b = Bando(1, 16, h, 2); a.poe(C); b.poe(C); d = Dedo(C)
        X = np.array([.12, -.30, .28, -.62, .95]); Y = np.array([-1.55, -3.0, -4.4, 1.75, 1.95]); A = np.array([.35, -.12, .08, 2.2, 3.9]); parado(a, X + xc(Y), Y, A); r = np.random.default_rng(3); Y = np.r_[-5.9 - np.arange(5) * 1.45, 3.5 + np.arange(11) * 1.42]; X = xc(Y) + r.normal(0, .22, 16); A = np.where(Y < 0, 0, np.pi) + r.normal(0, .15, 16); parado(b, X, Y, A)
        cab = np.array([[.55, .2], [.3, 0], [0, 0], [.4, -.2], [.35, .3]]); M = a.quadro(0., cab=cab) + b.quadro(0.) + d.em([xc(0) + .1, .05, -.27], 28, 42, giro=-25, curva=-13)
        c, al, l, f, ap = ([-1.6, -9.8, 4.9], [.30, .2, 1.45], 28, 9.4, .34) if nome == 'quintal' else ([-3.0, -5.2, 2.2], [.25, -.1, .75], 31, 5.2, .42)
        k = dict(cam=camera(c, al), lente=l, luzes=[SOL(7., 222, 47)], ceu=(1.25, (1, 1, 1)), foco=f, f=ap, expo=.35)
    if nome == 'imagina':
        materiais(C, .9); casco(C); poe_pele(C); C.mat('dedo_v', (1.2, .50, .42), .42, tc=C.it['dedo'], tn=C.it['dedo_n'], ta=C.it['dedo_r'], espec=.5, vern=.3, vasp=.2, emi=(.05, .004, .002)); chao(C, False); C.ceu = ceu
        a = Bando(0, 5, h, 1); b = Bando(1, 12, h, 2); m = Bando(0, 1, lambda x, y: 0 * np.asarray(x, float), 5); a.tam[:] = 1.3; m.tam[:] = 1.5; a.poe(C); b.poe(C); m.poe(C, 'm'); d = Dedo(C, ('dedo_v', 'palma'))
        X = np.array([-1.7, 1.55, -.9, 1.1, -2.1]); Y = np.array([-2.2, -2.5, -3.9, -4.2, .9]); A = np.array([-1.0, 1.9, .5, -2.6, -2.2]); parado(a, X, Y, A); r = np.random.default_rng(6); q = r.uniform(0, 6.28, 12); Rr = r.uniform(3., 6., 12); parado(b, np.cos(q) * Rr, 1.8 + np.sin(q) * Rr, r.uniform(0, 6.28, 12)); parado(m, [0], [0], [0]); D_ = d.em([.0, .2, -.05], 28, 42, giro=-25, curva=-13)
        ma = m.quadro(0., mand=np.array([.55]), cab=np.array([[-.35, 0]]), gas=np.array([-.5])); V, N = D_[1][0], D_[1][1]; nq = np.asarray([-.6, -10.4, 3.7]) - V; nq = np.sum(un(nq) * un(N), 1); z_ = (np.abs(V[:, 2] - 2.0) < .12) & (np.hypot(V[:, 0], V[:, 1]) < 2.6); c_ = np.where(z_)[0][np.argmax(nq[z_])]; o = np.argsort(np.linalg.norm(V - V[c_], axis=1))[:300]; p = V[o].mean(0); n = un(N[o].mean(0)); y = un(np.array([-.5, .1, -.9]) - n * (np.array([-.5, .1, -.9]) @ n)); R = np.stack([np.cross(y, n), y, n], 1); ma = [(v @ R.T + p - n * .015, w @ R.T) for v, w in ma]
        M = a.quadro(0., cab=np.array([[.6, 0]] * 5)) + b.quadro(0.) + ma + D_
        for i in (0, 1, 2): interrog(C, np.array([X[i] - .1, Y[i], .3 + 1.0]), [.85, .85, .8][i], [-8, 10, 5, -6, 0][i])
        k = dict(cam=camera([-.6, -10.4, 3.7], [.05, .1, 1.65], 5), lente=33, luzes=[SOL(5., 222, 40, (1, .70, .62)), SOL(1.6, 20, 40, (.55, .45, 1))], ceu=(.95, (.92, .74, 1.2)), foco=9.4, f=.36, expo=.45)
        def pos(im):
            a = np.asarray(im).astype(np.float32) / 255; hh, ww = a.shape[:2]; y, x = np.mgrid[0:hh, 0:ww]; X = (x / ww - .5) * 2; Y = (y / hh - .5) * 2; n = np.asarray(Image.fromarray(((ruido(256, 1, 7, 77, 1.) * .16 + .5).clip(0, 1) * 255).astype(np.uint8)).resize((ww, hh), Image.BICUBIC)) / 255. - .5; m = ss(.86, 1.10, (np.abs(X) ** 3.2 + np.abs(Y) ** 5) ** (1 / 3.6) + n * .30)[..., None]; b = np.asarray(im.filter(ImageFilter.GaussianBlur(ww / 90))).astype(np.float32) / 255; a = 1 - (1 - a) * (1 - b * .28); return Image.fromarray((np.clip(a * (1 - m) + np.array([.97, .93, 1.]) * m, 0, 1) * 255).astype(np.uint8))
    if nome == 'antena':
        materiais(C, .55); casco(C); chao(C, False, jan=(-5, 5, -6, 8)); C.ceu = ceu; a = Bando(0, 3, h, 7); b = Bando(1, 8, h, 2); a.poe(C); b.poe(C); Y = np.array([-3.0, -1.35, .2]); parado(a, xc(Y) + [0, .1, -.12], Y, [np.pi + .32, np.pi + .1, np.pi - .1]); Y = 1.7 + np.arange(8) * 1.45; parado(b, xc(Y), Y, np.full(8, np.pi)); M = a.quadro(.35, cab=np.array([[.12, .0]] * 3), ant=np.array([[-.12, .10, -.1, -.1], [0, 0, 0, 0], [0, 0, 0, 0]])) + b.quadro(.35); gotas(C, 6000, -6, 8, False, .20, forca=1., tam=.0065); x0 = float(xc(-3.0)); k = dict(cam=camera([x0 - 1.15, -5.75, 1.0], [x0 - .02, -3.35, .42], -3), lente=43, luzes=[SOL(4.6, 205, 38, (1, .86, .70)), SOL(1.6, 60, 30, (.7, .85, 1))], ceu=(.55, (.8, 1, 1)), foco=2.45, f=.75, expo=.5); pos = brilho
    if nome in ('cheiro', 'buraco'):
        cor = nome == 'buraco'; materiais(C, .80); casco(C, 1.45); chao(C, cor); C.ceu = ceu; a = Bando(0, 6, h, 1); b = Bando(1, 18, h, 2); a.poe(C); b.poe(C); T = np.linspace(-1, 6, 700); gotas(C, 9000, buraco=cor, forca=1., tam=.011, esp=.15)
        if cor:
            Y = np.array([-1.6, -1.85, -3.3, 1.65, 1.75, 3.2]); X = xc(Y) + np.array([-.62, .80, .05, -.7, .75, .0]); A = np.array([.55, -.9, -.1, 2.3, 4.2, 3.1]); parado(a, X, Y, A); r = np.random.default_rng(4); Y = np.r_[-4.8 - np.arange(6) * 1.4, 4.7 + np.arange(12) * 1.4]; parado(b, xc(Y) + r.normal(0, .14, 18), Y, np.where(Y < 0, 0, np.pi) + r.normal(0, .12, 18)); M = a.quadro(0., cab=np.array([[.45, .2], [.4, -.3], [0, 0], [.4, 0], [.4, .2], [0, 0]])) + b.quadro(0.); cm = ([-2.4, -7.4, 6.0], [-.05, .35, 0], 33, 9.3, .36)
        else: fila(a, T, y0=3.2, passo=1.5, larg=.08); fila(b, T, y0=4.7 + 17 * 1.42, passo=1.42, seed=5, larg=.08); M = a.quadro(0.) + b.quadro(0.); cm = ([1.5, -8.6, 3.5], [-.35, -1.1, .1], 33, 6.9, .52)
        c, al, l, f, ap = cm; k = dict(cam=camera(c, al, 3), lente=l, luzes=[SOL(5.2, 215, 40, (1., .84, .66)), SOL(2.2, 50, 28, (.7, .88, 1.))], ceu=(.72, (.72, .92, 1.15)), foco=f, f=ap, expo=.55); pos = lambda im: brilho(im, .40)
    return C, M, k, pos
if __name__ == '__main__':
    nm = sys.argv[1]; w, hh = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (540, 960); C, M, k, pos = cena(nm); D = f'/home/user/w/pv_{nm}'; C.quadro(D, 0, M, **k); C.grava(D)
    for f in glob.glob(D + '/s/f*.jpg'): os.remove(f)
    rende(D, D + '/s', 0, 1, w, hh); im = Image.open(D + '/s/f00000.jpg').convert('RGB'); im = pos(im) if pos else im; im.save(f'/home/user/w/pv_{nm}.jpg', quality=94)
