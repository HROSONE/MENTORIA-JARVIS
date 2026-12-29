#!/usr/bin/env python3
"""Acabamento de filme: python3 acaba.py entrada.jpg... pasta_saida. Brilho suave nas luzes fortes, sombras com cor, canto mais escuro, grão fino.
Também é importado pela montagem: filme(imagem_bgr_uint8, n) -> uint8."""
import sys, os, numpy as np, cv2
_c = {}
def filme(i, n=0, brilho=.30, grao=1.5, canto=.16, sat=1.05):
    h, w = i.shape[:2]; f = i.astype(np.float32) / 255
    p = cv2.resize(f, (w // 4, h // 4), interpolation=cv2.INTER_AREA); l = p.max(2, keepdims=True); q = p * np.clip((l - .74) / .26, 0, 1) ** 1.5; b = cv2.GaussianBlur(q, (0, 0), w / 4 * .008) * .55 + cv2.GaussianBlur(q, (0, 0), w / 4 * .032) * .45; b[..., 0] *= .80; b[..., 1] *= .93; b = cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR); f = 1 - (1 - f) * (1 - np.clip(b * brilho, 0, 1))
    Y = f @ np.array([.114, .587, .299], np.float32); f = Y[..., None] + (f - Y[..., None]) * sat; s = np.clip(1 - Y * 2.4, 0, 1)[..., None]; a = np.clip((Y - .55) * 2, 0, 1)[..., None]; f = f + s * np.array([.010, .002, -.006], np.float32) + a * np.array([-.018, .002, .012], np.float32); f = f + .10 * (f - .5) * (1 - np.abs(2 * np.clip(f, 0, 1) - 1))
    if (h, w) not in _c: yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) / 1.414; _c[(h, w)] = (np.clip((r - .35) / .65, 0, 1) ** 2)[..., None]
    f *= 1 - canto * _c[(h, w)]
    if grao: g = np.random.default_rng(n).normal(0, 1, (h, w)).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), .7) * 1.6; f += (g * grao / 255 * (1.1 - Y))[..., None]
    return np.clip(f * 255 + .5, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    for k, a in enumerate(sys.argv[1:-1]): cv2.imwrite(os.path.join(sys.argv[-1], os.path.basename(a)), filme(cv2.imread(a), k), [1, 95])
