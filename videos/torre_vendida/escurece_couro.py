"""pinta o couro cabeludo da cor do cabelo onde nascem os fios (sem isto o redemoinho da nuca mostra a pele): escurece_couro.py pasta_ator nome...
antes: blender -b nome_ator.blend --python ../bolha_de_ar/tira_corpo.py -- pasta_ator/corpo_nome.npz"""
import sys, os, numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
A = sys.argv[1]; COR = dict(conde=(98, 82, 73), comprador=(100, 82, 70), chefao=(78, 68, 63)); st = lambda v, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((v - a) / (b - a), 0, 1))
for nome in sys.argv[2:]:
    Z = np.load(f'{A}/corpo_{nome}.npz'); P, T, L, R = Z['P'], Z['T'], Z['L'], Z['R']; d = f'{A}/tex_{nome}'; org = f'{d}/pele0_sem.webp'
    if not os.path.exists(org): Image.open(d + '/pele0.webp').save(org, quality=97)
    im = np.asarray(Image.open(org).convert('RGB'), np.float32); N = im.shape[0]; uv = Z['U'] * N; uv[:, 1] = N - uv[:, 1]; kd = cKDTree(R); dv = kd.query(P)[0]; K = np.zeros((N, N), np.float32)
    for t in T[(dv[L[T]] < .03).any(1)]:
        a, b, c = uv[t]; x0, y0 = np.maximum(0, np.floor(uv[t].min(0)).astype(int) - 1); x1, y1 = np.minimum(N, np.ceil(uv[t].max(0)).astype(int) + 2); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); D = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(D) < 1e-9: continue
        w0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / D; w1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / D; w2 = 1 - w0 - w1; m = (w0 > -.05) & (w1 > -.05) & (w2 > -.05)
        if m.any(): p = P[L[t]]; q = w0[m][:, None] * p[0] + w1[m][:, None] * p[1] + w2[m][:, None] * p[2]; K[y0:y1, x0:x1][m] = 1 - st(np.minimum(kd.query(q)[0], .02), .0030, .0080)
    g = np.random.default_rng(3).random((N, N)).astype(np.float32); g = gaussian_filter(g, 1.2); g = (g - g.mean()) / g.std() * .12 + 1; k = K[..., None] * .92; o = im * (1 - k) + np.array(COR[nome], np.float32) * g[..., None] * k; o = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))
    for f in ('pele0', 'pele1'): o.save(f'{d}/{f}.novo.webp', quality=95); os.replace(f'{d}/{f}.novo.webp', f'{d}/{f}.webp')
    print(nome, 'área pintada', round(float((K > .5).mean() * 100), 2), '%')
