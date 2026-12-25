#!/usr/bin/env python3
"""Mapa das dobras da pele: python3 rugas.py ruv.npz saida.webp. Um canal por grupo: R testa, G entre as sobrancelhas, B canto do olho, A lado da boca.
0,5 = pele lisa; menor = vinco; maior = dobra que salta. O motor multiplica cada canal pela força da expressão no quadro."""
import sys, numpy as np
from PIL import Image
z = np.load(sys.argv[1]); P, U = z['P'], z['U']; H = 2048; f = (P[:, :, 1].mean(1) < -.06) & (P[:, :, 2].mean(1) > 1.17); P, U = P[f], U[f]; pos = np.zeros((H, H, 3), np.float32); tem = np.zeros((H, H), bool)
for p, u in zip(P, U):
    x, y = u[:, 0] * H - .5, (1 - u[:, 1]) * H - .5; x0, x1, y0, y1 = max(0, int(x.min()) - 1), min(H - 1, int(x.max()) + 2), max(0, int(y.min()) - 1), min(H - 1, int(y.max()) + 2); X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
    if abs(d) < 1e-9: continue
    a = ((y[1] - y[2]) * (X - x[2]) + (x[2] - x[1]) * (Y - y[2])) / d; b = ((y[2] - y[0]) * (X - x[2]) + (x[0] - x[2]) * (Y - y[2])) / d; c = 1 - a - b; m = (a > -.03) & (b > -.03) & (c > -.03); pos[Y[m], X[m]] = a[m][:, None] * p[0] + b[m][:, None] * p[1] + c[m][:, None] * p[2]; tem[Y[m], X[m]] = True
x, y, zz = pos[..., 0], pos[..., 1], pos[..., 2]; ax = np.abs(x); rng = np.random.default_rng(3); on = lambda s, a, b: a * np.sin(x * b[0] + zz * b[1] + s)
def vinco(d, larg):                                                                             # perfil: fundo estreito com beirada que salta
    t = d / larg; return -np.exp(-t * t) + .55 * np.exp(-((np.abs(t) - 1.9) / .9) ** 2)
sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); torto = .0006 * np.sin(x * 170 + 1.3) + .0004 * np.sin(x * 390 + .4); h = np.zeros((H, H, 4), np.float32)
for zc, w, meia in ((1.354, .8, .036), (1.3625, 1, .040), (1.3715, .75, .034)): h[..., 0] += w * vinco(zz - (zc + torto * (1 + zc * 0) + .9 * ax ** 2 * 3), .00115) * sm(meia, meia - .016, ax)
for lado, xc in ((1, .0062), (-1, .0055)): d = lado * x - (xc + (zz - 1.338) * .20 + .0003 * np.sin(zz * 900)); h[..., 1] += vinco(d, .0011) * sm(1.325, 1.332, zz) * sm(1.354, 1.345, zz) * (lado * x > -.004)
h[..., 1] += .6 * vinco(zz - 1.3165 - ax * .1, .0012) * sm(.011, .005, ax)                      # ponte do nariz
E = np.array([.0326, 1.3137]); dx, dz = ax - E[0], zz - E[1]; r = np.hypot(dx, dz * 1.12); ang = np.degrees(np.arctan2(dz, dx))
for a0, w in ((16, .7), (-4, 1), (-23, .8)): h[..., 2] += w * vinco((ang - a0) * np.pi / 180 * r, .0009) * sm(.0205, .0235, r) * sm(.0360, .0280, r)
for r0, w in ((.0195, .9), (.0235, .6)): h[..., 2] += w * vinco(r - r0, .0010) * sm(-10, -35, ang) * sm(-172, -145, ang)
t = np.clip((1.280 - zz) / (1.280 - 1.236), 0, 1.15); nx = .0185 + .0150 * t ** .85; h[..., 3] = 1.7 * vinco(ax - nx, .0026) * sm(1.284, 1.274, zz) * sm(1.226, 1.240, zz); h *= (tem & (y < -.075))[..., None]
im = np.clip(128 + h * 62, 0, 255).round().astype(np.uint8); Image.fromarray(im, 'RGBA').save(sys.argv[2], lossless=True, exact=True); print('rugas', [(round(float(h[..., i].min()), 2), int((np.abs(h[..., i]) > .1).sum())) for i in range(4)])
