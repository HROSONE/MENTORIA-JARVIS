"""Dois céus pintados em HDR (o do pôr do sol no oeste e o do crepúsculo no parque). faz_ceus.py -> blender/tex/ceu_*_2k.hdr"""
import os, numpy as np
from scipy.ndimage import gaussian_filter as G, zoom, map_coordinates
AQ = os.path.dirname(os.path.abspath(__file__)); W, H = 2048, 1024
def ruido(kx, ky, s):
    a = np.random.default_rng(s).normal(0, 1, (ky + 3, kx)); a = np.concatenate([a, a[:, :4]], 1); y, x = np.mgrid[0:H, 0:W]; return map_coordinates(a, [y / H * ky + 1, x / W * kx], order=3, mode='nearest')
def grava(f, a):
    m = a.max(2); e = np.ceil(np.log2(np.maximum(m, 1e-9))); k = np.exp2(-e) * 256; o = np.zeros((H, W, 4), np.uint8); o[..., :3] = np.clip(a * k[..., None], 0, 255); o[..., 3] = np.clip(e + 128, 0, 255)
    open(f, 'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n' % (H, W) + b''.join(bytes((2, 2, W >> 8, W & 255)) + b''.join(b'\x80' + o[y, x:x + 128, c].tobytes() for c in range(4) for x in range(0, W, 128)) for y in range(H)))
def ceu(nome, faixas, nuvem, sombra, qt, sem, brilho):
    el = 90 - (np.arange(H) + .5) / H * 180; X = [f[0] for f in faixas]; g = np.stack([np.interp(el, X, [f[1][c] for f in faixas]) for c in range(3)], 1)[:, None, :].repeat(W, 1); E = el[:, None]; az = (np.arange(W) / W * 2 * np.pi)[None]
    n = sum(ruido(6 * 2 ** k, int(22 * 2 ** (k * .9)), sem + k) * .55 ** k for k in range(6)); d = np.clip((n - qt) / 1.1, 0, 1) * np.clip((E - 1.5) / 7, 0, 1) * np.clip((78 - E) / 30, 0, 1); d = G(d, 1.0); s = np.clip(d - np.roll(d, 7, 0) * .9, 0, 1) * 3; cl = np.array(sombra) * (1 - np.clip(s, 0, 1))[..., None] + np.array(nuvem) * np.clip(s, 0, 1)[..., None]; a = g * (1 - .85 * d[..., None]) + cl * .85 * d[..., None]
    a = a * (1 + brilho * np.exp(-((E - 3) / 14) ** 2)[..., None] * (.5 + .5 * np.cos(az - np.pi))[..., None] ** 3); grava(f'{AQ}/blender/tex/ceu_{nome}_2k.hdr', a.astype(np.float32)); return a
if __name__ == '__main__':
    ceu('oeste', [(-90, (.30, .18, .10)), (-1, (.62, .34, .16)), (0, (1.15, .62, .22)), (6, (1.02, .46, .14)), (16, (.72, .30, .16)), (30, (.36, .24, .26)), (50, (.12, .18, .32)), (90, (.05, .11, .25))], (1.5, .62, .26), (.34, .16, .20), .15, 5, .9)
    ceu('parque', [(-90, (.05, .04, .09)), (-1, (.10, .07, .16)), (0, (.62, .24, .30)), (6, (.46, .16, .34)), (16, (.24, .10, .36)), (32, (.10, .07, .28)), (55, (.04, .045, .17)), (90, (.015, .025, .10))], (.80, .26, .42), (.10, .06, .20), .10, 21, .8)
    ceu('cemiterio', [(-90, (.10, .11, .12)), (-1, (.26, .26, .28)), (0, (.92, .52, .34)), (5, (.70, .40, .36)), (13, (.36, .32, .42)), (28, (.15, .21, .33)), (52, (.07, .12, .22)), (90, (.04, .07, .15))], (.86, .46, .40), (.13, .15, .22), -.10, 33, .7)
    ceu('feira', [(-90, (.22, .24, .14)), (-1, (.50, .50, .40)), (0, (1.05, .80, .52)), (7, (.72, .74, .72)), (18, (.34, .54, .78)), (40, (.13, .32, .68)), (90, (.05, .16, .46))], (1.55, 1.30, 1.05), (.52, .50, .58), .12, 45, .3)
