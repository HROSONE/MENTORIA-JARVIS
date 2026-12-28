"""Texturas do rosto do Nilo para o Short: 'inchado' (metade esquerda vermelha e roxa) e 'velho' (metade DIREITA com rugas, a esquerda lisa).
Cada ruga é desenhada na posição 3D real da pele (corpo.npz, tirado do ator), não no olho sobre a imagem. uso: faz_rosto.py corpo.npz pasta_tex saida"""
import sys, os, shutil, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
Z = np.load(sys.argv[1]); A, O = sys.argv[2], sys.argv[3]; N = 2048; P, T, L, U = Z['P'], Z['T'], Z['L'], Z['U']; POS = np.full((N, N, 3), np.nan, np.float32); uv = U * N; uv[:, 1] = N - uv[:, 1]
ok = P[L[T]][:, :, 2].min(1) > 1.50
for t in T[ok]:
    a, b, c = uv[t]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int) - 1; x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(N, x1), min(N, y1); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(d) < 1e-9: continue
    w0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d; w1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d; w2 = 1 - w0 - w1; m = (w0 > -.04) & (w1 > -.04) & (w2 > -.04); p = P[L[t]]; POS[y0:y1, x0:x1][m] = (w0[..., None] * p[0] + w1[..., None] * p[1] + w2[..., None] * p[2])[m]
M = np.isfinite(POS[..., 0]); x, y, z = [np.nan_to_num(POS[..., i]) for i in range(3)]; E = 1.7177; r = np.random.default_rng(5); g = lambda d, s: np.exp(-(d / s) ** 2); st = lambda v, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((v - a) / (b - a), 0, 1))
def ruido(f, s): i = Image.fromarray((np.random.default_rng(s).random((f, f)) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC); return np.asarray(i, np.float32) / 255
n1, n2, n3 = ruido(60, 1), ruido(170, 2), ruido(420, 3); ax = np.abs(x); lado_d = st(-x, -.0015, .006); frente = st(-y, .02, .06)                                    # lado_d = 1 na metade direita dele
def linha(pts, larg, a=1.0):
    pts = np.array(pts, float); D = np.full((N, N), 1e3, np.float32); K = np.zeros((N, N), np.float32); n = len(pts) - 1
    for i in range(n): p, q = pts[i], pts[i + 1]; v = q - p; k = np.clip(((ax - p[0]) * v[0] + (z - p[1]) * v[1]) / (v @ v), 0, 1); d = np.hypot(ax - p[0] - v[0] * k, z - p[1] - v[1] * k); m = d < D; D[m] = d[m]; K[m] = (i + k[m]) / n
    return a * g(D + (n2 - .5) * .0006, larg) * (np.sin(np.pi * np.clip(K * .9 + .05, 0, 1)) ** .5)
s = np.zeros((N, N), np.float32); f = (z + .0022 * np.sin(ax * 95 + .6) + .0010 * np.sin(ax * 260) + (n1 - .5) * .0030 - 1.7475) / .0082; s += g((f - np.round(f)) * .0082, .0010) * (np.round(f) >= 0) * (np.round(f) <= 4) * (1 - st(ax, .040, .062)) * (.75 + .5 * n2)      # testa
u = ax + np.maximum(0, y + .128) * .95; du, dz = u - .0455, z - (E - .001); rr, th = np.hypot(du, dz), np.arctan2(dz, du)
for k, (a, c) in enumerate(((-46, .7), (-30, .9), (-14, 1), (2, 1), (17, .9), (33, .7))): s += c * g((th - np.radians(a) - .25 * (rr / .03) * np.sign(a + 8) * .5) * rr + (n2 - .5) * .0008, .00095) * .9 * st(rr, .005, .010) * (1 - st(rr, .024, .036)) * (du > 0)      # pé de galinha
re = np.hypot((ax - .0303) / 1.35, z - E)
for a, c in ((.0145, .75), (.0190, .9), (.0240, .6)): s += c * g(re - a + (n2 - .5) * .0010, .0009) * (1 - st(z, E - .013, E - .006)) * frente      # olheiras
s += 1.45 * linha([(.0165, 1.690), (.0215, 1.678), (.0265, 1.664), (.0305, 1.650), (.0315, 1.638)], .0016) + 1.0 * linha([(.0265, 1.648), (.0280, 1.636), (.0275, 1.622)], .0012) + .9 * linha([(.0060, 1.722), (.0070, 1.732), (.0060, 1.745)], .0011)
for i, (a, b) in enumerate(((.038, .036), (.0445, .042), (.0515, .0475), (.0585, .053))): s += .22 * linha([(a + .004, 1.692 - i * .002), (a + .001, 1.676), (b, 1.655), (b - .003, 1.634 + i * .003)], .0010)
for i in range(6): s += .55 * linha([(.0025 + i * .0036, 1.6735 - i * .0009), (.0028 + i * .0037, 1.6655 - i * .0009)], .0007)
for a in (1.553, 1.568, 1.582, 1.594): s += .8 * g(z - a - .006 * np.cos(x * 22) + .006 - (n1 - .5) * .004, .0012) * (z < 1.603)
fina = (g(np.mod((ax + z * .7 + (n2 - .5) * .004) / .0031, 1) - .5, .16) + g(np.mod((ax - z * .8 + (n1 - .5) * .006) / .0037, 1) - .5, .16)) * .035 * frente
s = gaussian_filter(s, 1.6) * 1.25; s = np.clip(s, 0, 1.6) * M; H = -(s + fina) * lado_d; volta = gaussian_filter(s * lado_d, 9); H = H + volta * 1.1      # a pele ao lado da ruga estufa um pouco
def limpa(c):
    """tira a manchinha escura que sobrou na pálpebra direita (cílio carimbado na foto da pele) com a cor em volta"""
    e = (np.hypot((x + .0303) / 1.4, z - E - .002) < .0135) & M & (y < -.10); v = c.mean(2); b = np.stack([gaussian_filter(np.where(e, c[..., i], 0), 22) for i in range(3)], 2) / np.maximum(gaussian_filter(e.astype(np.float32), 22), 1e-3)[..., None]; k = gaussian_filter(((v < b.mean(2) * .86) & e).astype(np.float32), 3.5); k = np.clip(k * 3, 0, 1)[..., None]; bom = e & (k[..., 0] < .05); b = np.stack([gaussian_filter(np.where(bom, c[..., i], 0), 16) for i in range(3)], 2) / np.maximum(gaussian_filter(bom.astype(np.float32), 16), 1e-3)[..., None]; print('MANCHA', int((k > .5).sum()), v[e].min(), v[e].mean()); return c * (1 - k) + b * k
from scipy.spatial import cKDTree
_q = cKDTree(Z['R']).query(POS[M], distance_upper_bound=.02)[0]; CAB = np.zeros((N, N), np.float32); CAB[M] = 1 - st(np.minimum(_q, .02), .0030, .0075); CAB = CAB[..., None] * .88      # couro cabeludo da cor do cabelo: sem isto a pele clara aparece entre os fios
def salva(nome, cor=None, ruga=None, cabelo=(.150, .105, .078)):
    d = f'{O}/{nome}'; os.makedirs(d, exist_ok=True); [shutil.copy(f'{A}/{f}', d) for f in os.listdir(A)]
    for p in ('pele0', 'pele1'): c = limpa(np.asarray(Image.open(f'{A}/{p}.webp').convert('RGB'), np.float32) / 255); c = cor(c); c = c * (1 - CAB) + np.array(cabelo) * (.8 + .4 * n3[..., None]) * CAB; Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(f'{d}/{p}.webp', quality=95)
    if ruga is not None: w = np.asarray(Image.open(f'{A}/rugas.webp').convert('RGBA')).copy(); w[..., 3] = np.clip(128 + ruga * 74, 1, 255); Image.fromarray(w).save(f'{d}/rugas.webp', lossless=True, exact=True)
def velho(c):
    k = (lado_d * M)[..., None]; cz = c.mean(2, keepdims=True); o = c + (cz - c) * .22; o = o * np.array([.98, .95, .92]) ; o = o * (1 - .24 * np.clip(s, 0, 1.2)[..., None] * np.array([.75, 1, 1])); man = st(n3 * .6 + n2 * .4, .70, .78)[..., None] * .03; o = o * (1 - man * np.array([.6, 1, 1.2])); return c + (o - c) * k
def inchado(c):
    e = st(x, .002, .016) * M; d = np.sqrt((x - .046) ** 2 + ((y + .100) * .8) ** 2 + (z - 1.685) ** 2); k = e * (1 - st(d, .030, .078)); ro = e * g(np.hypot((x - .031) / 1.3, z - E + .003), .017); n = .75 + .5 * n1; o = c * (1 - (k * n)[..., None] * np.array([.04, .27, .24])); return o * (1 - (ro * n)[..., None] * np.array([.26, .36, .16]))
salva('normal', lambda c: c); salva('velho', velho, H, (.36, .345, .335)); salva('inchado', inchado); print('PRONTO', M.sum(), 'ruga', H.min(), H.max()); Image.fromarray(((H * .4 + .5).clip(0, 1) * 255).astype(np.uint8)).save(O + '/ver.png')
