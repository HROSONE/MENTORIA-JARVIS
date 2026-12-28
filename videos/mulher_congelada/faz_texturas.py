"""Texturas da Lia: 'normal' (descansada, corada) e 'gelo' (pele pálida e azulada, geada nas sobrancelhas, no nariz, nas bochechas e na boca), jaqueta vermelha (limpa e com neve).
uso: faz_texturas.py assados(png) tex_lia nina_tex corpo.npz saida"""
import sys, os, shutil, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter
A, X, NI, Z, O = sys.argv[1:6]; N = 2048; st = lambda v, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((v - a) / (b - a), 0, 1)); g = lambda d, s: np.exp(-(d / s) ** 2)
def ruido(f, s, n=N): i = Image.fromarray((np.random.default_rng(s).random((f, f)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC); return np.asarray(i, np.float32) / 255
abre = lambda f: np.asarray(Image.open(f).convert('RGB'), np.float32) / 255; salva = lambda c, f: Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(f, quality=95)
if os.path.exists(Z):
    Z = np.load(Z); P, T, L, U = Z['P'], Z['T'], Z['L'], Z['U']; EY = Z['olho']; POS = np.full((N, N, 3), np.nan, np.float32); uv = U * N; uv[:, 1] = N - uv[:, 1]; ok = P[L[T]][:, :, 2].min(1) > EY[2] - .22
    for t in T[ok]:
        a, b, c = uv[t]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int) - 1; x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(N, x1), min(N, y1); XX, YY = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9: continue
        w0 = ((b[1] - c[1]) * (XX - c[0]) + (c[0] - b[0]) * (YY - c[1])) / d; w1 = ((c[1] - a[1]) * (XX - c[0]) + (a[0] - c[0]) * (YY - c[1])) / d; w2 = 1 - w0 - w1; m = (w0 > -.04) & (w1 > -.04) & (w2 > -.04); p = P[L[t]]; POS[y0:y1, x0:x1][m] = (w0[..., None] * p[0] + w1[..., None] * p[1] + w2[..., None] * p[2])[m]
    M = np.isfinite(POS[..., 0]); x, y, z = [np.nan_to_num(POS[..., i]) for i in range(3)]; ax = np.abs(x); dx, dz = ax - EY[0], z - EY[2]
    from scipy.spatial import cKDTree
    q_ = cKDTree(Z['R']).query(POS[M], distance_upper_bound=.02)[0]; CAB = np.zeros((N, N), np.float32); CAB[M] = 1 - st(np.minimum(q_, .02), .0015, .0085); CAB = gaussian_filter(CAB, 9)[..., None] * .80
else: sys.exit('falta corpo.npz')
n1, n2, n3, n4 = ruido(50, 1), ruido(160, 2), ruido(460, 3), ruido(1100, 4); fr = st(-y, .02, .06)
BO, NA = Z['boca'], Z['nariz']
def couro(c, cor): return c * (1 - CAB) + np.array(cor) * (.8 + .4 * n3[..., None]) * CAB
def corada(c):
    k = M * .22 * g(np.hypot((ax - .046) / 1.2, z - (EY[2] - .036)), .020) + .10 * M * g(np.hypot(x, z - NA[2]), .011) * fr; o = c * (1 - k[..., None] * np.array([.0, .42, .34])); la = M * fr * g(np.hypot(x / .024, (z - BO[2]) / .0085), 1.0) * .30; return o * (1 - la[..., None] * np.array([.02, .38, .30]))
def gelo(c):
    cz = c.mean(2, keepdims=True); o = c * .55 + cz * .45; o = o * np.array([.86, .94, 1.04]) * .93; la = M * fr * g(np.hypot(x / .026, (z - BO[2]) / .010), 1.0); o = o * (1 - .55 * la[..., None]) + np.array([.44, .50, .66]) * .55 * la[..., None]
    ro = M * g(np.hypot(dx / 1.5, dz + .010), .013) * .35; o = o * (1 - ro[..., None] * np.array([.42, .34, .16])); ro = M * .22 * g(np.hypot((ax - .048) / 1.1, z - EY[2] + .040), .018); o = o * (1 - ro[..., None] * np.array([.05, .26, .16]))
    # geada: cristais que crescem dos pelos, do nariz, das bochechas, do queixo e das orelhas
    f = .95 * g(np.hypot((ax - EY[0]) / .030, (dz - .021) / .0075), 1) + .70 * g(np.hypot((ax - EY[0]) / 1.9, dz - .001) - .0125, .0042) * (np.abs(dz) > .001) + .60 * g(np.hypot(x, z - NA[2] - .004) , .013) * fr + .50 * g(np.hypot((ax - .050) / 1.3, z - EY[2] + .034), .017) + .55 * g(np.hypot(x / 1.6, z - BO[2] - .0125), .0075) * fr + .40 * g(np.hypot(x / 1.5, z - BO[2] + .032), .012) * fr + .45 * st(ax, .062, .074) + .75 * st(z, EY[2] + .045, EY[2] + .066)
    f = np.clip(f * .86, 0, 1) * M; gr = np.clip((n4 * .55 + n3 * .30 + n2 * .15 - .5) * 6.5 + (f - .56) * 2.7, 0, 1); gr = gr * st(f, .10, .42); return o * (1 - .82 * gr[..., None]) + np.array([.90, .955, 1.0]) * .82 * gr[..., None], gr
for nome in ('normal', 'gelo', 'degelo'):
    d = f'{O}/{nome}'; os.makedirs(d, exist_ok=True); [shutil.copy(f'{NI}/{f}', d) for f in os.listdir(NI) if f.split('.')[0] in ('rugas',) or 'normal' in f]
    for f in ('camiseta', 'camiseta_n', 'pele_n'): Image.open(f'{A}/{f}.png').convert('RGB').save(f'{d}/{f}.webp', quality=96)
    shutil.copy(f'{A}/camiseta_uv.bin', d)
    Image.new('RGB', (64, 64), (118, 172, 212)).save(f'{d}/bata.webp', quality=96); Image.new('RGB', (64, 64), (176, 40, 38)).save(f'{d}/malha_v.webp', quality=96)      # roupa lisa de hospital e malha vermelha de casa
    for f in os.listdir(X):
        if f.rsplit('.', 1)[0] in ('roupa', 'sapatos', 'olho_descansado', 'olho_cansado'): Image.open(f'{X}/{f}').convert('RGB').save(f"{d}/{f.rsplit('.', 1)[0]}.webp", quality=95)
    for f in ('olho_descansado', 'olho_cansado'):
        i = abre(f'{NI}/{f}.webp'); v = i.mean(2, keepdims=True); k = st(i[..., 0] - i[..., 2], .05, .14)[..., None] * (v < .62); salva(i * (1 - k) + np.clip(v * 1.45, 0, 1) * np.array([.62, .92, 1.16]) * k, f'{d}/{f}.webp')      # íris castanha -> azul-acinzentada
    for p in ('pele0', 'pele1'):
        c = abre(f'{A}/{p}.png'); bom = nome == 'normal' or (nome == 'degelo' and p == 'pele1'); c = corada(c) if bom else gelo(c)[0]; salva(couro(c, (.34, .235, .145) if bom else (.46, .42, .37)), f'{d}/{p}.webp')
# jaqueta: vermelho com costura, zíper, bolsos e a marca no peito. UV: frente em 0..,5 e costas em ,5..1
ee, lo = Z['uvc']; W = 2048; px = lambda X_, Z_, c=0: ((.25 + .5 * c + X_ / ee * .49 * (1 if c == 0 else -1)) * W, (1 - (.02 + (Z_ - lo) / ee * .96)) * W)
def jaqueta(neve):
    n = [ruido(f, 10 + i, W) for i, f in enumerate((26, 170, 700, 1500))]; c = np.ones((W, W, 3), np.float32) * np.array([.74, .085, .075]); c *= (.90 + .10 * n[0] + .07 * (n[2] - .5) + .05 * (n[3] - .5))[..., None]; im = Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); k = W * .49 / ee
    a, b = px(0, Z['gola_z'] + .06), px(0, Z['hem']); d.line([a, b], fill=(34, 34, 40), width=int(.011 * k)); [d.line([(a[0] - .0028 * k, yy), (a[0] + .0028 * k, yy)], fill=(196, 200, 206), width=2) for yy in np.arange(min(a[1], b[1]), max(a[1], b[1]), 5)]
    for s in (-1, 1): p, q = px(s * .115, Z['hem'] + .185), px(s * .145, Z['hem'] + .075); d.line([p, q], fill=(60, 10, 12), width=int(.006 * k))
    f = ImageFont.truetype(sorted(x for x in __import__('glob').glob(os.path.dirname(os.path.abspath(__file__)) + '/../biblioteca3d/fontes/**/*.ttf', recursive=True) if 'nton' in x)[0], int(.017 * k)); q = px(.090, Z['hem'] + .43); d.text(q, 'HRYZ', font=f, fill=(244, 246, 250), anchor='mm'); c = np.asarray(im, np.float32) / 255
    if neve: m = np.clip((n[3] * .5 + n[2] * .3 + n[1] * .2 - .5) * 6 + (n[0] - .62) * 5, 0, 1)[..., None] * .85; c = c * (1 - m) * np.array([.92, 1.0, 1.05]) + np.array([.90, .95, 1.0]) * m
    return c
salva(jaqueta(0), O + '/jaqueta.png'); salva(jaqueta(1), O + '/jaqueta_neve.png'); print('TEXTURAS', M.sum())
# gelo_h: a mesma pele congelada, mais azulada, para a luz quente do hospital
import numpy as np
d0, d = f'{sys.argv[5]}/gelo', f'{sys.argv[5]}/gelo_h'; shutil.copytree(d0, d, dirs_exist_ok=True)
for f in ('pele0', 'pele1'): a = np.asarray(Image.open(f'{d0}/{f}.webp').convert('RGB')).astype(np.float32) * (.80, .95, 1.10); Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(f'{d}/{f}.webp', quality=95)
