#!/usr/bin/env python3
"""CÉREBRO CORTADO AO MEIO, inteiro e com dobras. O do BodyParts3D tem poucos pontos e peças soltas: cortado, vira papel amassado.
Contorno, corpo caloso, tálamo, tronco e cerebelo seguem o corte do meio do modelo real; as dobras da casca são desenhadas (ruído em faixa), não medidas.
uso: faz_cerebro.py bruto.npz pasta_saida   (bruto.npz: p, f = malha do cérebro nas medidas da cabeça do ator)  ->  cerebro.npz (v, f, uv) + cerebro.png"""
import sys, numpy as np
from scipy import ndimage as nd
from scipy.interpolate import splprep, splev
from skimage import measure
from PIL import Image, ImageDraw
d = np.load(sys.argv[1]); SA = sys.argv[2]; p, f = d['p'], d['f']; h = .00072; lo = p.min(0) - .010; hi = p.max(0) + .010; n = np.ceil((hi - lo) / h).astype(int); r = np.random.default_rng(5); XC = .0005
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1)); mistura = lambda a, b, k: a + (b - a) * k[..., None]
def casca():
    a, b, c = p[f[:, 0]], p[f[:, 1]], p[f[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); k = r.choice(len(f), 3_500_000, p=ar / ar.sum()); u = r.random((len(k), 2)); m = u.sum(1) > 1; u[m] = 1 - u[m]; q = ((a[k] + (b[k] - a[k]) * u[:, :1] + (c[k] - a[k]) * u[:, 1:] - lo) / h).astype(int); G = np.zeros(n, bool); G[q[:, 0], q[:, 1], q[:, 2]] = 1
    X = nd.binary_fill_holes(nd.distance_transform_edt(~G) < 6); return nd.distance_transform_edt(X) > 5
Y, Z = lo[1] + (np.arange(n[1]) + .5) * h, lo[2] + (np.arange(n[2]) + .5) * h; ESC = 4                       # tudo em 2D: eixo 0 = y, eixo 1 = z
def curva(L, fecha=True, s=6):
    q = np.array(L, float); q = np.vstack([q, q[:1]]) if fecha else q; t, _ = splprep(q.T, s=s, per=fecha, k=3); return np.array(splev(np.linspace(0, 1, 500), t)).T
def px(q): return [((y / 1e3 - lo[1]) / h * ESC, (z / 1e3 - lo[2]) / h * ESC) for y, z in q]
def area(L, s=6): im = Image.new('L', (n[1] * ESC, n[2] * ESC)); ImageDraw.Draw(im).polygon(px(curva(L, True, s)), fill=255); return np.asarray(im).T > 127
def risco(q, w): im = Image.new('L', (n[1] * ESC, n[2] * ESC)); ImageDraw.Draw(im).line(px(q), fill=255, width=int(w / h / 1e3 * ESC), joint='curve'); return np.asarray(im).T > 127
CB = area([(-163, 1747), (-159, 1735), (-147, 1731), (-133, 1732), (-117, 1729), (-104, 1727), (-97, 1721), (-86, 1722), (-62, 1722), (-46, 1724), (-35, 1721), (-27, 1721), (-8, 1704), (5, 1703), (12, 1709), (14, 1722), (13, 1740), (7, 1759), (0, 1773), (-10, 1782), (-24, 1791), (-40, 1797), (-58, 1801), (-78, 1801), (-100, 1796), (-120, 1789), (-140, 1777), (-154, 1764), (-160, 1756)])
CC = area([(-113, 1734), (-118, 1737), (-121, 1744), (-117, 1753), (-104, 1759), (-84, 1761), (-62, 1758), (-46, 1751), (-37, 1742), (-37, 1736), (-43, 1735), (-50, 1741), (-61, 1747), (-80, 1751), (-98, 1750), (-108, 1746), (-112, 1741), (-110, 1736)], 3)
SEP = area([(-108, 1746), (-98, 1750), (-80, 1751), (-61, 1747), (-50, 1741), (-58, 1737), (-72, 1741), (-90, 1739), (-102, 1732), (-111, 1735)], 2); TAL = area([(-98, 1729), (-90, 1738), (-76, 1740), (-62, 1735), (-57, 1729), (-64, 1724), (-82, 1723), (-95, 1723)], 3)
TR = area([(-87, 1725), (-60, 1725), (-60, 1711), (-55, 1703), (-56, 1692), (-51, 1680), (-52, 1672), (-46, 1652), (-55, 1652), (-61, 1662), (-66, 1673), (-74, 1682), (-83, 1688), (-89, 1698), (-88, 1708), (-84, 1714)], 3); CE = area([(-55, 1699), (-52, 1710), (-41, 1719), (-29, 1716), (-15, 1705), (-6, 1697), (-6, 1689), (-13, 1683), (-28, 1677), (-46, 1676), (-53, 1684), (-52, 1691)], 3)
red = lambda M: M.reshape(n[1], ESC, n[2], ESC).mean((1, 3)); dist = lambda M: (nd.distance_transform_edt(M) - nd.distance_transform_edt(~M)) * h / ESC * 1e3                     # mm, positivo dentro
dCB, dCC, dTR, dCE, dSEP, dTAL = map(dist, (CB, CC, TR, CE, SEP, TAL)); miolo = CC | SEP | TAL
W = r.standard_normal(n).astype(np.float32); W = nd.gaussian_filter(W, 2.9e-3 / h) - 1.0 * nd.gaussian_filter(W, 4.4e-3 / h); W /= W.std(); iX = int((XC - lo[0]) / h)
F2 = nd.zoom(W[iX], ESC, order=3)[:n[1] * ESC, :n[2] * ESC]; dentro = np.where(miolo, 0, 1) * ss(1.5, 5, -np.maximum(np.maximum(dCC, dSEP), dTAL)) * ss(0, 1, dCB); cing = np.exp(-((-dCC - 13) / 1.5) ** 2) * ss(-6, 8, dist(area([(-150, 1735), (-150, 1770), (-90, 1785), (-30, 1770), (-25, 1745), (-60, 1757), (-90, 1762), (-122, 1752), (-126, 1735)], 2)))
sulco = np.maximum(1 - ss(.0, .42, np.abs(F2)), cing) * dentro; ce_f = np.abs(np.sin((dCE + F2 * .35) * np.pi))
# relevo (mm para dentro) da face do meio
rel = 4.6 * nd.gaussian_filter(sulco, ESC * .9) + 2.2 * (miolo & ~CC) + np.where(CE & ~CB, .9 * (1 - ss(0, .55, ce_f)), 0) + 1.6 * np.exp(-(np.minimum(np.abs(dCC), 9) / 1.1) ** 2) + 2.4 * np.exp(-(dTAL / 1.0) ** 2) * (TAL | SEP)
tudo = CB | TR | CE; dT = dist(tudo); rel += 5 * (1 - ss(0, 5, dT)) ** 2                                       # a quina arredonda
X = casca(); xs = lo[0] + (np.arange(n[0]) + .5) * h; larg = np.where(red(TR | miolo) > .5, .012, .022)
S = np.where(X, 1, 0).astype(np.float32); g = red(tudo) > .5
for i, x in enumerate(xs):
    if x < XC and x > XC - .022: S[i] = np.maximum(S[i], g & (x > XC - larg))
    if x >= XC - .030: S[i] = np.where(g, S[i], 0) if x > XC - .004 else S[i]
sd = (nd.distance_transform_edt(S > .5) - nd.distance_transform_edt(S <= .5)) * h * 1e3; sd = nd.gaussian_filter(sd, 1.1e-3 / h); lado = 3.4 * (1 - ss(0, .42, np.abs(W))); lado[:, :, :int((1.712 - lo[2]) / h)] *= .25; sd -= nd.gaussian_filter(lado, 1.0)
face = nd.gaussian_filter(red(rel), .8); fx = ((XC - xs) * 1e3)[:, None, None] - face[None]; sd = -np.logaddexp(-sd * 2.2, -fx * 2.2) / 2.2           # corte suave
v, t, nn, _ = measure.marching_cubes(np.pad(sd, 1, constant_values=-5), 0); v = (v - 1 + .5) * h + lo
uv = np.stack([(v[:, 1] - lo[1]) / (n[1] * h), (v[:, 2] - lo[2]) / (n[2] * h)], 1)
# pintura
C = np.zeros(CB.shape + (3,), np.float32); c = lambda *a: np.array(a, np.float32); big = nd.zoom(nd.gaussian_filter(r.standard_normal((90, 90)), 2), (CB.shape[0] / 90, CB.shape[1] / 90), order=3); big = big[:CB.shape[0], :CB.shape[1]]; big /= big.std()
C[:] = c(236, 164, 156); C = mistura(C, c(222, 138, 136), .5 + .22 * big); s2 = nd.gaussian_filter(sulco, ESC * .8); C = mistura(C, c(150, 54, 62), np.clip(s2 * 1.1, 0, .92)); C = mistura(C, c(246, 190, 178), .35 * dentro * ss(.7, 1.6, np.abs(F2)))
fi = nd.gaussian_filter(r.standard_normal(CB.shape), (2, 9)); fi /= fi.std(); C = np.where(CC[..., None], c(250, 234, 212) + fi[..., None] * 3, C); C = np.where((SEP & ~CC)[..., None], c(206, 128, 122), C); C = np.where((TAL & ~CC)[..., None], c(226, 160, 146) + big[..., None] * 5, C)
C = np.where((TR & ~CB)[..., None] | (TR & (dCB < 2))[..., None], c(240, 206, 184) + fi[..., None] * 4, C); ceb = mistura(np.full_like(C, 214) * c(1, .58, .55), c(136, 52, 56), .75 * (1 - ss(0, .5, ce_f))); C = np.where((CE & ~TR)[..., None], ceb, C)
def ramo(y, z, a, L, w, k):                                                                              # árvore branca do cerebelo
    if k == 0 or L < 2.0: return []
    y1, z1 = y + L * np.cos(a), z + L * np.sin(a); o = [([(y, z), ((y + y1) / 2 + r.normal(0, .3), (z + z1) / 2 + r.normal(0, .3)), (y1, z1)], w)]
    for da in ((-.62, .05, .66) if k > 1 else (-.5, .5)): o += ramo(y1, z1, a + da + r.normal(0, .1), L * (.66 if da != .05 else .8), w * .66, k - 1)
    return o
arv = np.zeros(CB.shape, np.float32)
for a in (1.25, .55, -.12, -.75): 
    for q, w in ramo(-49, 1696, a, 13.5, 2.0, 5): arv = np.maximum(arv, risco(q, max(.35, w)))
arv = nd.gaussian_filter(arv, 1.2) * ss(1.2, 2.6, dCE) * (CE & ~TR); C = mistura(C, c(252, 230, 208), np.clip(arv, 0, 1))
vas = (1 - ss(.0, .10, np.abs(F2 + .10))) * dentro * ss(-.2, .8, big); C = mistura(C, c(176, 26, 34), .55 * nd.gaussian_filter(vas, 1.0))                                         # vasos finos dentro dos sulcos
C = 255 * (np.clip(C, 0, 255) / 255) ** 1.55                                                           # a luz do estúdio lava a cor: a pintura sai mais funda
Image.fromarray(np.clip(C, 0, 255).astype(np.uint8).transpose(1, 0, 2)[::-1]).resize((n[1] * ESC, n[2] * ESC)).save(SA + '/cerebro.png'); np.savez_compressed(SA + '/cerebro.npz', v=v.astype(np.float32).round(5), f=t[:, ::-1].astype(np.int32), uv=uv.astype(np.float32).round(4)); print('malha', len(v), len(t), 'x', v[:, 0].min().round(4), v[:, 0].max().round(4))
