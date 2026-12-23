"""Pele da rã de Suriname pintada por código a partir do que as fotos mostram: manchas de borda recortada (areia/marrom-escuro), grânulos claros e rugas.
Saída: midia/tex/pipa_cor.jpg e midia/tex/pipa_rel.jpg (4096 px para 16 cm)."""
import numpy as np, os
from PIL import Image
from scipy import ndimage as nd
AQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'midia', 'tex'); os.makedirs(AQ, exist_ok=True)
N = 4096; R = np.random.default_rng(7)
def camada(c): a = R.random((c + 4, c + 4)).astype(np.float32); z = nd.zoom(a, (N + 200) / (c + 1) , order=3)[100:100 + N, 100:100 + N]; return z
def fbm(c, n, p=0.55): s = 0; t = 0; w = 1.0
def soma(c, n, p=0.55):
    s = np.zeros((N, N), np.float32); w = 1.0; t = 0
    for _ in range(n):
        if c > 1400: a = R.random((N, N)).astype(np.float32); a = nd.gaussian_filter(a, N / c / 2.2); a = (a - a.mean()) / (a.std() * 5) + 0.5
        else: a = camada(c)
        s += w * a; t += w; w *= p; c *= 2
    return s / t
norm = lambda a: (a - a.mean()) / a.std()
m = norm(soma(9, 8, 0.72)); m2 = norm(soma(30, 6, 0.65)); fino = norm(soma(500, 3, 0.7)); grao = norm(soma(1700, 1))
claro, medio, escuro = np.array([176, 134, 88.]), np.array([128, 86, 52.]), np.array([66, 44, 32.])
k1 = np.clip((m + 0.25) * 3.2, 0, 1)[..., None]; k2 = np.clip((m2 - 0.75) * 3.0, 0, 1)[..., None]
cor = escuro * (1 - k1) + medio * k1; cor = cor * (1 - k2) + claro * k2
cor *= (1 + 0.09 * fino + 0.05 * grao)[..., None]
# grânulos: pontos sorteados com distância mínima aproximada (grade tremida)
def granulos(passo, r, forca):
    q = np.zeros((N, N), np.float32); g = np.arange(passo / 2, N, passo); y, x = np.meshgrid(g, g, indexing='ij'); y = (y + R.normal(0, passo * 0.26, y.shape)).astype(int) % N; x = (x + R.normal(0, passo * 0.26, x.shape)).astype(int) % N
    q[y, x] = R.uniform(0.35, 1, y.shape); q = nd.gaussian_filter(q, r); return q / q.max() * forca
g1 = np.minimum(1, granulos(30, 3.6, 1.7)); g2 = np.minimum(1, granulos(13, 1.8, 1.4)) * 0.45
cor = cor * (1 - 0.55 * g1[..., None]) + np.array([214, 186, 142.]) * 0.55 * g1[..., None]
rug = np.abs(norm(soma(60, 4, 0.6))); rug = np.exp(-(rug / 0.16) ** 2) * 0.35
rel = 0.42 + 0.42 * g1 + 0.30 * g2 - rug * 0.5 + 0.045 * fino + 0.02 * grao
cor *= (1 - 0.28 * rug)[..., None]
Image.fromarray(np.clip(cor, 0, 255).astype(np.uint8)).save(AQ + '/pipa_cor.jpg', quality=92)
Image.fromarray((np.clip(rel, 0, 1) * 255).astype(np.uint8)).save(AQ + '/pipa_rel.jpg', quality=94)
print('ok')
