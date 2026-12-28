"""repinta a gravata com contorno liso, medido na malha (largura por altura), em vez de triângulo por triângulo. uso: pinta_gravata.py roupa.npz roupa.jpg"""
import sys, numpy as np
from PIL import Image
z = np.load(sys.argv[1]); P, T, L, U = z['P'], z['T'], z['L'], z['U']; im = Image.open(sys.argv[2]).convert('RGB'); K = 2; W = im.size[0] * K; A = np.asarray(im.resize((W, W), Image.LANCZOS), np.float32).copy(); uv = U * W; uv[:, 1] = W - uv[:, 1]
yp = np.array([400, 412, 470, 520, 640, 850, 872, 920, 1010, 1130, 1280, 1440, 1640, 2600]); wp = np.array([0, 58, 82, 104, 131, 133, 121, 140, 168, 176, 180, 172, 150, 140]) / 7000; zp = 1.60 - yp / 7000; V = P[L[T]]; c = V.mean(1); n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); azul = np.array([129, 174, 214.]); verm = np.array([150, 34, 44.])
S0 = np.asarray(im.resize((W, W), Image.LANCZOS), np.float32); feitos = 0
for i in np.where((np.abs(c[:, 0]) < .06) & (c[:, 2] > 1.22) & (c[:, 2] < 1.56) & (c[:, 1] < -.02))[0]:
    a, b, d = uv[T[i]]; m = S0[int(np.clip((a[1] + b[1] + d[1]) / 3, 0, W - 1)), int(np.clip((a[0] + b[0] + d[0]) / 3, 0, W - 1))]
    if m.min() > 185: continue                                                          # branco: é o jaleco
    x0, y0 = np.floor(np.minimum(np.minimum(a, b), d)).astype(int) - 2; x1, y1 = np.ceil(np.maximum(np.maximum(a, b), d)).astype(int) + 3; x0, y0 = max(0, x0), max(0, y0); X, Y = np.meshgrid(np.arange(x0, min(W, x1)) + .5, np.arange(y0, min(W, y1)) + .5); e = (b[1] - d[1]) * (a[0] - d[0]) + (d[0] - b[0]) * (a[1] - d[1])
    if abs(e) < 1e-9: continue
    w0 = ((b[1] - d[1]) * (X - d[0]) + (d[0] - b[0]) * (Y - d[1])) / e; w1 = ((d[1] - a[1]) * (X - d[0]) + (a[0] - d[0]) * (Y - d[1])) / e; w2 = 1 - w0 - w1; f = 1.5 / max(1, np.sqrt(abs(e))); k = (w0 > -f) & (w1 > -f) & (w2 > -f); q = w0[..., None] * V[i, 0] + w1[..., None] * V[i, 1] + w2[..., None] * V[i, 2]; lar = np.interp(-q[..., 2], -zp, wp); g = np.clip((lar - np.abs(q[..., 0] + .0003)) / .0006 + .5, 0, 1)[..., None]
    A[y0:y0 + X.shape[0], x0:x0 + X.shape[1]][k] = (azul * (1 - g) + verm * g)[k]; feitos += 1
Image.fromarray(A.clip(0, 255).astype(np.uint8)).resize(im.size, Image.LANCZOS).save(sys.argv[2], quality=95); print('GRAVATA', feitos, 'triângulos')
