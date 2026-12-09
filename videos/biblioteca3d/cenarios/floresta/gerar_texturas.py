"""Texturas da FLORESTA, pintadas por código (numpy + Pillow), sem foto nenhuma.
Saída em gerado/:
  folhagem.png   atlas 2048 RGBA (4 quadrantes de 1024): Q0 ramo de folhas de carvalho, Q1 hera,
                 Q2 fronde de samambaia, Q3 barba-de-velho (musgo pendurado)
  casca.jpg / casca_normal.jpg   casca de carvalho com fissuras (repete; a cor vem da cor de vértice)
  pedra.jpg / pedra_normal.jpg   pedra granulada
  solo.jpg       folhiço, terra e pedrisco (a cor vem da cor de vértice do terreno)
Uso: python3 gerar_texturas.py"""
import os, math
import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(AQUI, 'gerado'); os.makedirs(G, exist_ok=True)
rng = np.random.default_rng(11)


# ----------------------------------------------------------------------------- ruído que repete
def ruido(n, fx, fy=None, r=rng):
    """ruído de valor periódico n×n com fx×fy células (repete nas bordas)"""
    fy = fy or fx; g = r.random((fy, fx))
    def eixo(f):
        x = np.arange(n) * f / n; i0 = np.floor(x).astype(int); t = x - i0; t = t * t * (3 - 2 * t)
        return i0 % f, (i0 + 1) % f, t
    ax0, ax1, tx = eixo(fx); ay0, ay1, ty = eixo(fy)
    a = g[np.ix_(ay0, ax0)]; b = g[np.ix_(ay0, ax1)]; c = g[np.ix_(ay1, ax0)]; d = g[np.ix_(ay1, ax1)]
    tx = tx[None, :]; ty = ty[:, None]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def fbm(n, fx, fy=None, oit=5, ganho=0.5):
    fy = fy or fx; s = np.zeros((n, n)); amp = 1; tot = 0
    for k in range(oit):
        s += amp * ruido(n, fx * 2 ** k, fy * 2 ** k); tot += amp; amp *= ganho
    return s / tot


def normal_de(h, forca):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * forca; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * forca
    n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    return (n * 0.5 + 0.5)


def salvar(arr, nome, q=92):
    arr = np.clip(arr, 0, 1); im = Image.fromarray((arr * 255 + 0.5).astype(np.uint8))
    caminho = os.path.join(G, nome)
    im.save(caminho, quality=q) if nome.endswith('.jpg') else im.save(caminho, optimize=True)
    print(nome, im.size, os.path.getsize(caminho) // 1024, 'KB')


def suave(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ----------------------------------------------------------------------------- pintura no atlas
class Tela:
    def __init__(s, n):
        s.n = n; s.c = np.zeros((n, n, 3)); s.a = np.zeros((n, n))

    def compor(s, y0, x0, cor, alfa):
        h, w = alfa.shape; sl = (slice(y0, y0 + h), slice(x0, x0 + w)); a = alfa[..., None]
        s.c[sl] = s.c[sl] * (1 - a) + cor * a; s.a[sl] = s.a[sl] + alfa * (1 - s.a[sl])

    def caixa(s, cx, cy, r):
        x0, x1 = int(max(0, cx - r)), int(min(s.n, cx + r + 2)); y0, y1 = int(max(0, cy - r)), int(min(s.n, cy + r + 2))
        if x1 <= x0 or y1 <= y0: return None
        yy, xx = np.mgrid[y0:y1, x0:x1]; return x0, y0, xx + 0.5 - cx, yy + 0.5 - cy

    def folha(s, cx, cy, ang, comp, larg, cor, lobos=0.0, nlob=7, ponta=0.8, nerv=0.18, luz=1.0):
        """folha com base em (cx, cy) apontando no ângulo ang (radianos, 0 = direita, y para baixo)"""
        cx_ = s.caixa(cx, cy, comp + larg)
        if cx_ is None: return
        x0, y0, dx, dy = cx_; ca, sa = math.cos(ang), math.sin(ang)
        u = (dx * ca + dy * sa) / comp; v = -dx * sa + dy * ca; uu = np.clip(u, 0, 1)
        w = larg * np.sin(np.pi * uu ** ponta) ** 0.85 * (1 + lobos * np.abs(np.sin(uu * np.pi * nlob)) - lobos * 0.5)
        m = np.clip(w - np.abs(v) + 0.7, 0, 1) * ((u > 0) & (u < 1))
        if m.max() <= 0: return
        lado = np.clip(v / (larg + 1e-6), -1, 1)
        tom = (0.86 + 0.16 * lado * luz + 0.10 * (uu - 0.5))[..., None]
        borda = np.clip(1 - (w - np.abs(v)) / 2.2, 0, 1)[..., None] * 0.18
        nerv_ = (np.exp(-(v / 1.1) ** 2) * (uu < 0.92))[..., None] * nerv
        c = np.asarray(cor) * tom * (1 - borda) + nerv_ * np.array([0.9, 0.95, 0.6])
        s.compor(y0, x0, c, m)

    def risco(s, pts, larg, cor, alfa=1.0):
        """linha grossa por carimbos de disco ao longo dos pontos (galho, nervura, fio)"""
        pts = np.asarray(pts, float)
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]; L = np.linalg.norm(b - a); k = max(1, int(L / max(0.6, larg[i] * 0.5)))
            for t in np.linspace(0, 1, k, endpoint=False):
                p = a + (b - a) * t; r = larg[i] * (1 - t) + larg[i + 1] * t
                cx_ = s.caixa(p[0], p[1], r + 1)
                if cx_ is None: continue
                x0, y0, dx, dy = cx_; d = np.sqrt(dx * dx + dy * dy)
                m = np.clip(r - d + 0.6, 0, 1) * alfa
                s.compor(y0, x0, np.asarray(cor) * (0.8 + 0.25 * np.clip(-dx / (r + 1e-6), -1, 1))[..., None], m)


def verde(r, claro=0.0):
    base = np.array([0.30, 0.50, 0.13]) * (0.85 + 0.3 * r.random()) + np.array([0.06, 0.04, -0.02]) * r.normal()
    base += claro * np.array([0.20, 0.18, 0.02])
    return np.clip(base, 0.02, 1)


def ramo_carvalho(t, r):
    n = t.n; tronco = [(n * 0.5, n * 0.99), (n * 0.49, n * 0.75), (n * 0.53, n * 0.5), (n * 0.5, n * 0.18)]
    galhos = [tronco]
    for k in range(9):
        y = n * (0.8 - 0.07 * k); lado = 1 if k % 2 else -1
        galhos.append([(n * 0.5, y), (n * 0.5 + lado * n * 0.18, y - n * 0.08), (n * 0.5 + lado * n * (0.28 + 0.1 * r.random()), y - n * 0.2)])
    for g in galhos:
        t.risco(g, [7, 5, 4, 3][:len(g)], [0.28, 0.22, 0.16])
    folhas = []
    for k in range(150):
        g = galhos[r.integers(len(galhos))]; i = r.integers(len(g) - 1); a = np.array(g[i]); b = np.array(g[i + 1])
        p = a + (b - a) * r.random(); ang = math.atan2(*(b - a)[::-1]) + r.choice([-1, 1]) * r.uniform(0.6, 1.4)
        folhas.append((p, ang))
    r.shuffle(folhas)
    for p, ang in folhas:
        comp = r.uniform(0.085, 0.15) * n; larg = comp * r.uniform(0.26, 0.34)
        t.folha(p[0], p[1], ang, comp, larg, verde(r, claro=r.random() * 0.8), lobos=0.16, nlob=r.integers(6, 9), ponta=0.75)


def ramo_hera(t, r):
    n = t.n
    for g in range(5):
        x = n * (0.15 + 0.18 * g); pts = [(x + 30 * math.sin(k * 0.7 + g), n * (0.03 + 0.095 * k)) for k in range(11)]
        t.risco(pts, [3.5] * len(pts), [0.25, 0.2, 0.12])
        for k in range(1, 11):
            for lado in (-1, 1):
                if r.random() < 0.25: continue
                cx, cy = pts[k][0] + lado * r.uniform(30, 60), pts[k][1] + r.uniform(-20, 20)
                R = r.uniform(0.05, 0.085) * n; cor = np.array([0.16, 0.32, 0.09]) * r.uniform(0.8, 1.25)
                cx_ = t.caixa(cx, cy, R * 1.4)
                if cx_ is None: continue
                x0, y0, dx, dy = cx_; th = np.arctan2(dy, dx) + r.uniform(0, 6.28); d = np.sqrt(dx * dx + dy * dy)
                Rf = R * (0.72 + 0.28 * np.abs(np.cos(th * 2.5)) ** 0.7)
                m = np.clip(Rf - d + 0.7, 0, 1)
                veia = np.exp(-((np.mod(th * 5 / (2 * np.pi), 1) - 0.5) * d / 1.6) ** 2 * 0.6) * (d < Rf * 0.8)
                c = cor * (0.85 + 0.3 * np.clip(-dy / R, -1, 1))[..., None] + veia[..., None] * np.array([0.35, 0.38, 0.22]) * 0.6
                t.compor(y0, x0, c, m)


def fronde(t, r):
    """fronde pinada: raque no meio, pinas estreitas e recortadas, maiores no terço de baixo"""
    n = t.n; base = n * 0.985; topo = n * 0.025; npar = 21
    curva = lambda f: n * 0.5 + 0.03 * n * math.sin(f * 2.4)
    raque = [(curva(k / 40), base - (base - topo) * k / 40) for k in range(41)]
    for k in range(npar):
        f = (k + 0.5) / npar; y = base - (base - topo) * (0.12 + 0.88 * f); x = curva(0.12 + 0.88 * f)
        comp = n * 0.34 * (math.sin(math.pi * min(1.0, 0.18 + 0.95 * f)) ** 1.1) * (1.2 - 0.75 * f) + 8
        cor = np.array([0.30, 0.52, 0.13]) * (0.9 + 0.2 * r.random()) + np.array([0.10, 0.07, 0.0]) * f
        for lado in (-1, 1):
            ang = -0.38 - 0.25 * f if lado > 0 else math.pi + 0.38 + 0.25 * f
            yy = y + (6 if lado > 0 else -6)
            t.folha(x, yy, ang, comp, comp * 0.085 + 4, cor * (0.93 + 0.12 * (lado > 0)), lobos=0.6, nlob=max(4, int(comp / 9)), ponta=0.9, nerv=0.2)
    t.risco(raque, np.linspace(5.5, 1.5, len(raque)), [0.34, 0.40, 0.15])


def barba_de_velho(t, r):
    n = t.n
    for k in range(260):
        x = r.uniform(0.06, 0.94) * n; comp = r.uniform(0.35, 0.97) * n; ph = r.uniform(0, 6.28)
        pts = [(x + 14 * math.sin(ph + j * 0.21) + r.normal() * 1.5 + j * r.uniform(-0.3, 0.3), 2 + comp * j / 40) for j in range(41)]
        cor = np.array([0.62, 0.66, 0.46]) * r.uniform(0.75, 1.15)
        t.risco(pts, np.linspace(2.6, 0.7, len(pts)), cor, alfa=0.85)
        for j in range(3, 40, 4):
            q = pts[j]; dx = r.uniform(-1, 1) * 22
            t.risco([q, (q[0] + dx, q[1] + abs(dx) * 0.9 + 8)], [1.2, 0.5], cor * 0.95, alfa=0.7)


def atlas():
    N = 1024; quads = []
    for k, fn in enumerate([ramo_carvalho, ramo_hera, fronde, barba_de_velho]):
        t = Tela(N); fn(t, np.random.default_rng(100 + k))
        # borda transparente com a cor média (não escurece no mipmap)
        med = (t.c * t.a[..., None]).sum((0, 1)) / max(1, t.a.sum())
        cor = t.c / np.maximum(t.a, 1e-3)[..., None]; cor = np.where(t.a[..., None] > 0.02, cor, med)
        quads.append(np.dstack([np.clip(cor, 0, 1), np.clip(t.a, 0, 1)]))
    img = np.vstack([np.hstack(quads[:2]), np.hstack(quads[2:])])
    salvar(img, 'folhagem.png')


def casca():
    """casca de carvalho velho: placas verticais separadas por fissuras finas e sinuosas, quebras horizontais"""
    n = 1024
    f1 = 1 - np.exp(-((fbm(n, 10, 2, 4) - 0.5) / 0.075) ** 2)          # fissuras longas
    f2 = 1 - 0.7 * np.exp(-((fbm(n, 18, 3, 4) - 0.5) / 0.04) ** 2)    # fissuras menores
    f3 = 1 - 0.35 * suave(fbm(n, 16, 7, 3), 0.6, 0.72)                 # quebras de través
    fin = fbm(n, 96, 48, 2); placa = fbm(n, 12, 4, 3)
    alt = f1 * f2 * f3 * (0.75 + 0.25 * placa)
    v = 0.16 + 0.62 * alt * (0.85 + 0.3 * fin)
    cor = np.dstack([v * 1.03, v * 0.97, v * 0.88])
    salvar(cor, 'casca.jpg'); salvar(normal_de(alt * 0.9 + fin * 0.1, 10), 'casca_normal.jpg')


def pedra():
    n = 1024; h = fbm(n, 6, 6, 6, 0.55); grao = ruido(n, 256, 256); manchas = fbm(n, 14, 14, 3)
    rach = np.abs(fbm(n, 4, 4, 4) - 0.5); rach = 1 - np.exp(-(rach / 0.007) ** 2) * 0.45
    liquen = suave(manchas, 0.62, 0.7)
    v = (0.6 + 0.22 * (h - 0.5) + 0.14 * (grao - 0.5)) * rach
    cor = np.dstack([v, v * 0.98, v * 0.93]) * (1 - 0.12 * liquen[..., None]) + liquen[..., None] * np.array([0.1, 0.1, 0.05])
    salvar(cor, 'pedra.jpg'); salvar(normal_de(h * 0.7 + grao * 0.06 + (rach - 1) * 0.25, 6), 'pedra_normal.jpg')


def solo():
    n = 1024; t = Tela(n); r = np.random.default_rng(5)
    base = 0.6 + 0.22 * (fbm(n, 8, 8, 5) - 0.5) + 0.1 * (ruido(n, 200) - 0.5)
    t.c[:] = base[..., None]; t.a[:] = 1
    for k in range(700):                                       # folhas secas e gravetos claros/escuros
        cx, cy = r.uniform(0, n, 2); comp = r.uniform(10, 26); tom = r.uniform(0.45, 1.05)
        ang = r.uniform(0, 6.28)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):                              # repete nas bordas (textura sem emenda)
                t.folha(cx + ox, cy + oy, ang, comp, comp * 0.38, np.array([tom, tom * 0.95, tom * 0.85]), lobos=0.1)
    for k in range(500):                                       # pedrisco
        cx, cy = r.uniform(5, n - 5, 2); R = r.uniform(1.5, 4.5); cx_ = t.caixa(cx, cy, R + 1)
        if cx_ is None: continue
        x0, y0, dx, dy = cx_; d = np.sqrt(dx * dx + dy * dy); m = np.clip(R - d + 0.6, 0, 1); tom = r.uniform(0.6, 0.95)
        t.compor(y0, x0, np.full(3, tom) * (0.85 + 0.25 * np.clip(-dy / R, -1, 1))[..., None], m)
    salvar(np.clip(t.c, 0, 1), 'solo.jpg')


if __name__ == '__main__':
    atlas(); casca(); pedra(); solo()
