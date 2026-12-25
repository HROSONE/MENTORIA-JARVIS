"""Céus nossos -> polyhaven/hdri/*_2k.hdr (fora do GitHub: refazer com  blender -b --python ceus.py -- star4k.exr).
temporal: nuvens carregadas, luz cinza que vem do alto. vialactea: mapa da NASA (Deep Star Maps 2020) girado para o horizonte de São Paulo, com a Via Láctea subindo do lado da rua (-y)."""
import bpy, sys, math, os, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); H = AQUI + '/../../biblioteca3d/polyhaven/hdri/'
def direcoes(w, h):
    a = (.5 - (np.arange(w) + .5) / w) * 2 * np.pi; e = (.5 - (np.arange(h) + .5) / h) * np.pi; A, E = np.meshgrid(a, e); return np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)
def salva(nome, I):
    h, w = I.shape[:2]; im = bpy.data.images.new(nome, w, h, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.dstack([I, np.ones((h, w))])[::-1].astype('f4').ravel()); im.filepath_raw = H + nome + '_2k.hdr'; im.file_format = 'HDR'; im.save(); print('CEU', nome, I.shape, 'media', I.reshape(-1, 3).mean(0).round(3), 'max', I.max().round(2))
def ruido(x, y, sem):
    r = np.random.default_rng(sem); G = r.random((256, 256)); i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = lambda a, b: G[a % 256, b % 256]; return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v
def fbm(x, y, sem, n=6): return sum(ruido(x * 2 ** k, y * 2 ** k, sem + k) * .5 ** (k + 1) for k in range(n))
def temporal():
    X, Y, Z = direcoes(2048, 1024); z = np.maximum(Z, 0) + .16; x, y = X / z, Y / z; q = fbm(x * .7, y * .7, 3); n = fbm(x * 1.1 + 2.2 * q, y * 1.1 + 1.7 * q, 11); n = np.clip((n - .30) / .42, 0, 1); alto = np.clip(Z, 0, 1); L = (.30 + .62 * n ** 1.4) * (.62 + .75 * alto ** .7); L = np.where(Z < 0, .20, L * (1 - np.exp(-np.maximum(Z, 0) * 30)) + .52 * np.exp(-np.maximum(Z, 0) * 30)); c = np.stack([L * (.90 + .06 * n), L * (.97 + .01 * n), L * (1.06 - .05 * n)], -1); salva('temporal', c)
def vialactea(arq, lst=21.4, lat=-23.55, rumo=0.0):
    im = bpy.data.images.load(arq); w, h = im.size; P = np.empty(w * h * im.channels, 'f4'); im.pixels.foreach_get(P); P = P.reshape(h, w, im.channels)[::-1, :, :3]; X, Y, Z = direcoes(4096, 2048)
    # mundo: a rua fica em -y; oeste do céu = -y (a faixa sobe de trás dos prédios); norte = +x
    N, O = X, -Y; E_ = -O; la = math.radians(lat); sd = Z * math.sin(la) + N * math.cos(la); dec = np.arcsin(np.clip(sd, -1, 1)); ha = np.arctan2(-E_, Z * math.cos(la) - N * math.sin(la)); ra = (math.radians(lst * 15) - ha) % (2 * np.pi)
    u = (.5 - ra / (2 * np.pi)) % 1 * w - .5; v = (.5 - dec / np.pi) * h - .5; x0, y0 = np.floor(u).astype(int), np.floor(v).astype(int); a, b = (u - x0)[..., None], (v - y0)[..., None]; g = lambda i, j: P[np.clip(j, 0, h - 1), i % w]; C = (g(x0, y0) * (1 - a) + g(x0 + 1, y0) * a) * (1 - b) + (g(x0, y0 + 1) * (1 - a) + g(x0 + 1, y0 + 1) * a) * b
    print('mapa', w, h, 'percentis', np.percentile(C.mean(-1), [5, 50, 90, 99, 99.9]).round(4)); gal = lambda R, D: (math.degrees(math.asin(math.sin(la) * math.sin(math.radians(D)) + math.cos(la) * math.cos(math.radians(D)) * math.cos(math.radians((lst - R) * 15))))); print('altura do centro da galaxia', round(gal(17.76, -29), 1))
    m = C.mean(-1, keepdims=True); C = m + (C - m) * 1.25; C = np.clip(C, 0, None); med = np.percentile(m, 50); C = np.clip(C - med * .55, 0, 8 * 1.0) ; C = C / np.percentile(m, 99) * .55; C = np.where(C > .5, .5 + (C - .5) * .8, C); C = np.minimum(C, 7)
    s = np.clip(Z, 0, 1)[..., None]; ar = np.exp(-s * 5.0); ext = np.clip((np.degrees(np.arcsin(s)) - 3) / 20, 0, 1); C = C * (.03 + .97 * ext * ext * (3 - 2 * ext)) * (Z[..., None] > -.02) + np.array([.030, .044, .078]) * (.35 + .9 * ar) ; C[Z < -.02] = (.010, .014, .024); salva('vialactea', C.astype('f4'))
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
temporal(); a and vialactea(a[0])
