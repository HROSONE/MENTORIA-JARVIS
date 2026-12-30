#!/usr/bin/env python3
"""SONOPLASTIA do Arroz soltinho: um arquivo de efeitos por cena, com o tempo contado dentro da cena (assim a cena pode ser cortada para caber na voz).
uso: python3 som.py pasta_das_gravacoes pasta_de_saida [b01 b02 ...]
Só gravações reais (BigSoundBank, CC0; ids em INVENTARIO/bsb; 'fs...' = Freesound, ver CREDITOS.md). (t, id, tomada, dB de pico, opções) = golpe; (t0, t1, id, dB médio, opções) = som contínuo."""
import numpy as np, subprocess, sys, os, functools
from scipy.signal import butter, sosfilt, resample_poly
SR = 48000; D, SAI = sys.argv[1], sys.argv[2]
@functools.lru_cache(None)
def le(i): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/{i}.ogg', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
@functools.lru_cache(None)
def tomadas(i, junta=.35, corte=.10):
    x = le(i); n = 480; e = np.abs(x[:len(x) // n * n]).max(1).reshape(-1, n).max(1); on = np.flatnonzero(e > np.percentile(e, 99.7) * corte); O = [[on[0], on[0]]]
    for k in on[1:]:
        if k - O[-1][1] > junta * 100: O.append([k, k])
        O[-1][1] = k
    return [(a / 100, (b + 1) / 100) for a, b in O]
def filtro(x, lp, hp):
    if lp: x = sosfilt(butter(2, lp, 'low', fs=SR, output='sos'), x, 0)
    if hp: x = sosfilt(butter(2, hp, 'high', fs=SR, output='sos'), x, 0)
    return x
def veloc(x, v): n = int(len(x) / v); p = np.arange(n) * v; i = np.minimum(p.astype(int), len(x) - 2); f = (p - i)[:, None]; return x[i] * (1 - f) + x[i + 1] * f
def rampa(x, a, b):
    a, b = min(len(x) // 2, int(a * SR)), min(len(x) // 2, int(b * SR)); x = x.copy()
    if a: x[:a] *= np.linspace(0, 1, a)[:, None]
    if b: x[-b:] *= np.linspace(1, 0, b)[:, None] ** 1.5
    return x
def pan(x, p): return x * [min(1, 1 - p), min(1, 1 + p)]
def poe(o, t, x):
    a = int(t * SR)
    if a < 0: x, a = x[-a:], 0
    n = min(len(x), len(o) - a)
    if n > 0: o[a:a + n] += x[:n]
def golpe(o, t, i, k, db, v=1.0, lp=None, hp=None, p=0, dur=None, ant=.012, cauda=.25):
    """tomada k da gravação i, com o ataque caindo exatamente em t; k pode ser (início, fim) em segundos"""
    a, b = k if isinstance(k, tuple) else tomadas(i)[k]; b = a + dur if dur else b + cauda; x = le(i)[max(0, int((a - ant) * SR)):int(b * SR)]; x = rampa(filtro(veloc(x, v) if v != 1 else x, lp, hp), .003, min(.2, (b - a) * .4)); poe(o, t - ant / v, pan(x * (10 ** (db / 20) / (np.abs(x).max() + 1e-9)), p))
def laco(o, t0, t1, i, db, ini=0.0, fim=None, v=1.0, lp=None, hp=None, p=0, a=.15, b=.25, env=None):
    """trecho contínuo, repetido com emenda macia se faltar; db = volume médio; env = [(t, ganho)]"""
    x = le(i)[int(ini * SR):int(fim * SR) if fim else None]; x = veloc(x, v) if v != 1 else x; n = int((t1 - t0) * SR); X = min(len(x) // 3, SR // 3)
    if X < 100: raise ValueError(f'gravação {i} vazia ou curta demais')
    while len(x) < n: w = np.linspace(0, 1, X)[:, None]; x = np.concatenate([x[:-X], x[-X:] * np.sqrt(1 - w) + x[:X] * np.sqrt(w), x[X:]])
    if t1 - t0 > 1.5: db -= 5; lp = min(lp or 6500, 6500)                                      # som que dura fica no fundo e sem chiado agudo (o dono odeia chiado contínuo)
    x = filtro(x[:n], lp, hp); q = np.percentile(np.abs(x), 99) + 1e-9; x = np.tanh(x / q / 1.6) * 1.6 * q      # segura os estalos do contínuo, senão o pico estoura
    x = x * (10 ** (db / 20) / (np.sqrt(np.mean(x ** 2)) + 1e-9)); m = 10 ** ((db + 15) / 20); x = np.tanh(x / m) * m
    if env: x = x * np.interp(t0 + np.arange(len(x)) / SR, *zip(*env))[:, None]
    poe(o, t0, pan(rampa(x, a, b), p))
g, l = 'g', 'l'
W = ('1795', '1796', '1800', '1801', '1798', '1799')                                          # whoosh de verdade, um diferente a cada vez
def vum(t, k=0, db=-17, v=.8, **o): return (g, t, W[k % len(W)], 0, db, dict(v=v, **o))
def ima(t, db=-15, v=1.0, p=0): return [(g, t, '0246', 0, db, dict(v=.8 * v, dur=.10, p=p)), (g, t, '0613', 5, db - 5, dict(v=.8 * v, p=p, dur=.12))]
def viraima(t): return [vum(t, 1, -20, 1.1)] + ima(t + .42, -12)
def tique(t0, t1, db=-24, passo=1.0): return [(g, t0 + k * passo, '0007', 2 + k % 6, db, dict(dur=.12)) for k in range(int((t1 - t0) / passo) + 1)]
def fogo(t0, t1, db=-40): return [(l, t0, t1, '0057', db, dict(ini=6, fim=19))]
def frita(t0, t1, db=-27, **o): return [(l, t0, t1, '0144', db, o)]
def ferve(t0, t1, db=-27, **o): return [(l, t0, t1, '0149', db, o)]
def graos(t0, t1, db=-30, ini=2.0, **o): return [(l, t0, t1, '0201', db, dict(ini=ini, fim=ini + 2.4, **o))]
PASSOS = lambda t0, n, dt, db=-20: [(g, t0 + k * dt, '0181', k % 8, db, dict(dur=.3)) for k in range(n)]
C = {
'b01': [(g, .45, '1196', 3, -22, {})] + [(g, 2.0 + k * .43, '2071', (1.0 + .13 * k, 1.1 + .13 * k), -29, dict(hp=1500)) for k in range(8)],
'b02': [(g, .4, '0623', 0, -22, dict(dur=1.2, lp=2500)), (g, 2.38, '0495', 0, -9, dict(dur=.6, lp=3000)), (g, 2.38, '3428', 0, -10, dict(v=.6)), (g, 2.39, '2338', 0, -14, dict(dur=.35))],
'b03': [(g, .1, '1190', 1, -24, {}), vum(2.65, 0)] + sum([ima(2.95 + .34 * k + .16, -12, 1 + .05 * k, -.4 + .2 * k) for k in range(5)], []),
'b04': sum([[(g, .5 + .55 * k + j * .11, '0613', (k + j) % 12, -27, dict(p=-.4 + .2 * k, dur=.1)) for j in range(9)] for k in range(4)], []) + [vum(5.5, 2, -22, .6)],
'b05': tique(.2, 3.0, -15) + [(l, 3.1, 5.9, '0013', -33, dict(ini=3.2, fim=6)), (g, 5.3, '0013', 0, -20, {})] + tique(6.2, 12.6, -30) + [(g, 9.6, '0411', 3, -27, {})],
'b06': [(g, 1.05, '2363', (5.52, 5.60), -9, dict(cauda=.02, dur=.14)), vum(1.10, 3, -20), vum(2.8, 0, -18)],
'b07': [(g, .35 + .30 * k, '1190', (1, 4, 7, 9, 12)[k], -18, dict(p=-.4 + .2 * k)) for k in range(5)],
'b08': [(l, .15, 2.9, '0201', -22, dict(ini=1.1, fim=4.6, b=.5)), (g, 4.45, '2575', 0, -20, {}), (l, 4.7, 5.9, '0510', -30, dict(ini=2.2, fim=4.2, hp=1500)), (g, 5.95, '0201', (24.2, 24.9), -20, dict(hp=800))],
'b09': [(l, .7, 3.15, '1242', -24, dict(ini=.2, v=.75)), (l, 4.3, 6.75, '1243', -24, dict(ini=.2, v=.75)), (g, 7.9, '0214', 0, -22, {})],
'b10': [(l, .15, 2.7, '1242', -33, dict(ini=.3, v=.55, lp=1800)), (g, 3.0, '1194', 2, -27, {})],
'b11': [(g, .05, '0214', 6, -24, dict(lp=3000)), (l, .1, .95, '0376', -36, dict(ini=1, lp=900)), (g, 1.55, '1598', 0, -7, dict(v=.75)), (g, 1.55, '0214', 2, -11, dict(lp=1800)), (g, 1.62, '1594', 0, -16, {}), (g, 2.5, '2575', 0, -24, {})],
'b12': [(g, .1, '1194', 0, -24, {}), (l, 2.1, 3.2, '0510', -29, dict(ini=2.2, fim=4.2, hp=2000)), (g, 1.6, '2574', 0, -24, {}), (g, 3.2, '0201', (24.2, 24.9), -26, dict(hp=2500))],
'b13': [(l, .0, 1.75, '0376', -27, dict(ini=16, fim=20, lp=500, v=.8)), (g, 1.75, '0214', 4, -18, dict(lp=1500)), (g, 4.9, '1405', 1, -24, dict(v=1.35))],
'b14': [(g, 3.3, '1183', 1, -14, dict(v=.8))] + frita(5.1, 9.6, -34, env=[(5, .2), (9, 1)]) + [vum(4.6, 1, -21)],
'b15': [vum(.2, 0, -22)] + [(g, 4.65 + .34 * k, '3427', 0, -20, dict(v=1.2 + .2 * k)) for k in range(3)] + [(g, 6.4 + .42 * k, '0613', 2, -20, dict(v=.6, dur=.2)) for k in range(3)],
'b16': [(g, .15 + 1.1 * k, '0201', (24.2, 24.9), -26, dict(hp=600)) for k in range(3)] + tique(2.6, 8, -22, .5),
'b17': viraima(.55) + [(l, 1.75, 6.5, '1155', -21, dict(ini=.4, fim=5.5))],
'b18': ferve(.6, 9.5, -27, lp=2500) + fogo(0, 9.5) + [(g, 3 + .7 * k, '3428', 0, -20, dict(v=.7 + .08 * k)) for k in range(7)] + [(g, 7.2, '0495', 1, -16, dict(dur=.6, lp=2500))],
'b19': [(g, 1.95, '0406', 6, -13, dict(dur=.35, v=1.3)), (g, 1.95, '1384', 0, -16, dict(v=1.6)), (g, 2.17, '1196', 7, -19, {}), (g, 2.30, '1196', 5, -23, {}), (g, 2.38, '1196', 4, -27, {})],
'b20': [(g, .1, '0214', 0, -22, {}), (g, 2.18, '0627', 0, -18, {}), (g, 2.98, '0627', 1, -18, {}), vum(4.95, 2), vum(5.15, 3, -19), (g, 6.1, '0214', 2, -16, {})],
'b21': [(g, .55, '0026', 1, -12, {}), (g, .62, '0058', (.34, 1.6), -13, dict(cauda=.5))] + fogo(.9, 9.8, -33) + [(l, 3.4, 9.8, '0660', -31, dict(ini=20, fim=60))],
'b22': [(g, .4 + .55 * k, '0013', k % 4, -20, dict(dur=.4)) for k in range(6)] + [(l, .3, 3.9, '0510', -34, dict(ini=6.8, fim=9.5, hp=1200)), vum(3.95, 4, -20)],
'b23': [(l, .05, 5.7, '1155', -22, dict(ini=.4, fim=5.5)), (l, 5.4, 11.7, '0651', -31, dict(ini=3, fim=20, lp=2500))],
'b24': [vum(.2, 5, -22)] + [(g, .5 + .28 * k, '1204', k, -22, {}) for k in range(8)] + [vum(4.2, 1, -20)],
'b25': [vum(.05, 2, -19), (g, .5, '1190', 8, -20, {}), (g, 2.6, '3427', 0, -19, dict(v=.8))],
'b26': [vum(2.0, 0, -12, .45), (l, 2.3, 8.0, '0155', -33, dict(ini=5, lp=700, a=.6, b=.8))] + [(g, 2.7 + .62 * k, '1204', k % 8, -25, dict(v=1.5 + .1 * (k % 4), p=(-.5, .5)[k % 2])) for k in range(8)] + [(g, 2.5, '2079', 0, -20, {})],
'b27': [(l, .2, 8.9, '0150', -34, dict(lp=600, a=.6))] + [(g, 2.6 + .5 * k, '0623', 0, -25, dict(dur=.45, v=1.3 + .1 * k, lp=2500)) for k in range(5)] + [vum(8.8, 3), (g, 9.4, '1190', 8, -18, {})],
'b28': [vum(.1, 4, -22)] + [(g, 4.35, '3427', 0, -16, dict(v=1.2)), (g, 5.15, '3427', 0, -16, dict(v=.9))],
'b29': [(g, .3 + .41 * k, '1382', k, -21, dict(v=1 + .06 * (k % 3))) for k in range(8)] + tique(3.7, 5.9, -16, .5) + ferve(6.0, 10.2, -31),
'b30': [(g, .3 + .19 * k, '1247', 1, -15 - (k % 3), dict(v=1.1 + .05 * (k % 4), dur=.15)) for k in range(33)],
'b31': tique(.2, 2.6, -15) + [(l, 3.0, 5.2, '1242', -31, dict(ini=.3, v=.6, lp=2000))] + fogo(2.7, 8.2, -34),
'b32': [(g, .10, '0143', (0.02, 1.2), -11, dict(cauda=.3))] + frita(.2, 3.3, -21),
'b33': frita(0, 2.7, -25, b=.6) + [vum(2.7, 5, -20, .55), (l, 2.8, 5.1, '0155', -36, dict(ini=5, lp=900)), (g, 5.35, '1405', 0, -19, dict(v=1.5)), (g, 5.25, '1799', 0, -20, {})],
'b34': [(g, .1 + .25 * k, '1190', (1, 4, 7)[k], -23, {}) for k in range(3)] + frita(.2, 3.6, -36) + [(g, 1.65, '2081', 0, -20, {}), (g, 3.7, '0144', (1, 2.6), -21, dict(cauda=.4))],
'b35': [(l, .0, 2.6, '0201', -18, dict(ini=10.4, fim=17.5, b=.6))] + frita(.4, 4.3, -25, a=.4),
'b36': viraima(.6) + frita(0, 7.5, -32) + [vum(3.1, 0, -17), (g, 3.75, '1799', 0, -15, dict(v=.9))] + graos(4.2, 7.4, -31, 10.6),
'b37': [(l, .35, 1.25, '0082', -25, dict(ini=.2, fim=1.6)), (l, 1.35, 2.9, '0056', -30, dict(ini=1, fim=8))] + frita(3.0, 7.0, -31) + graos(3.1, 7.0, -28, 12.0, v=.9),
'b38': frita(0, 8.8, -33) + graos(0.1, 8.7, -28, 13.0, v=.85),
'b39': graos(0, 2.35, -15, 14.0, v=.8, lp=5000) + frita(0, 2.3, -40) + tique(2.6, 4.1, -30),
'b40': [(g, 2.6, '0143', (.02, 3.4), -10, dict(cauda=.6)), (l, 2.3, 4.4, '1155', -24, dict(ini=.4, fim=5.5)), (l, 2.6, 5.0, '0202', -27, dict(ini=20, fim=60, hp=500, a=.05, b=2.5))] + ferve(4.2, 10.4, -28, a=1.0) + fogo(0, 2.6, -38),
'b41': ferve(0, 9.2, -30) + [(l, .5, 2.6, '0202', -28, dict(ini=70, fim=100, hp=900)), vum(.45, 5, -20, .6)],
'b42': [(l, .5, 1.5, '0201', -32, dict(ini=24, fim=25, hp=2500)), (l, 1.6, 3.6, '0410', -28, dict(ini=1, fim=2.6))] + ferve(0, 10.2, -31) + [(g, 5.0, '1602', 0, -17, dict(hp=300)), (g, 5.6, '1602', 0, -19, dict(hp=300)), (g, 7.4, '0352', 0, -21, dict(dur=.4)), (g, 8.8, '3427', 0, -17, dict(v=1.2))],
'b43': ferve(0, 6.1, -33) + [vum(.9, 0, -20, .4)] + [(g, 2.2 + .45 * k, '1384', k, -23, dict(v=.8)) for k in range(7)],
'b44': viraima(.5) + ferve(0, 4.9, -32) + [(g, 2.9 + .28 * k, '0613', k + 3, -30, dict(v=.5, dur=.2)) for k in range(4)],
'b45': [(l, .3, 6.0, '0623', -30, dict(ini=1, fim=12, lp=2200))] + ferve(0, 3.2, -34) + [vum(6.4, 1, -18), (g, 6.9, '1190', 5, -17, {}), (g, 8.6, '0214', 7, -21, {}), vum(8.8, 2, -16)],
'b46': [(g, 1.0, '1183', 3, -13, {}), (g, 1.35, '1183', 4, -22, {})] + ferve(0, 6.3, -33) + [(g, 4.4, '1799', 0, -14, {}), (g, 4.42, '1196', 6, -21, {})],
'b47': ferve(0, 9.6, -25, env=[(0, .6), (4, 1), (7, 1.2), (9.6, .8)]) + [(g, 3.1 + .23 * k, '1183', 2 + k % 3, -25 + k * .6, dict(dur=.16, v=1.2)) for k in range(12)] + [(l, 6.1, 9.4, '0202', -20, dict(ini=20, fim=60, hp=800, a=.05))],
'b48': ferve(0, 7.1, -24, lp=5000) + fogo(0, 7.1, -38),
'b49': [vum(1.0, 0, -12, .5), (g, 1.5, '1183', 5, -15, dict(v=.6))] + ferve(0, 5.7, -26, lp=1500) + fogo(0, 5.7, -33),
'b50': ferve(0, 13, -27, lp=1600) + [(l, 4.6, 12.8, '0150', -29, dict(lp=2000))] + fogo(0, 5, -36) + [(g, 4.8 + .9 * k, '3428', 0, -21, dict(v=.6 + .1 * (k % 5), p=(-.4, .4)[k % 2])) for k in range(8)],
'b51': [vum(3.1, 2, -13, .55), (l, 0, 3.6, '0150', -29, dict(lp=1200)), (l, 3.4, 11.2, '1161', -33, dict(ini=2, fim=40))] + [(g, 3.9 + .37 * k, '3427', 0, -27, dict(v=1.3 + .1 * (k % 4), p=(-.5, 0, .5)[k % 3])) for k in range(18)],
'b52': [(g, .8, '0026', 2, -12, {}), (g, 1.6, '0026', 0, -17, {})] + fogo(0, 2.5, -34) + [(g, 4.0, '1183', 1, -9, dict(v=.9)), (l, 6.5, 7.1, '0082', -25, dict(ini=.2, fim=1.6)), (l, 7.1, 8.6, '0056', -30, dict(ini=1, fim=8))],
'b53': [(l, 0, 6.5, '1161', -34, dict(ini=2, fim=40, b=2))],
'b54': tique(.3, 3.6, -26) + [(g, 4.0, '2949', 0, -10, dict(dur=.3, lp=4500)), (g, 4.0, '0013', 0, -13, dict(dur=.4)), (l, 6.6, 11.4, '1162', -24, dict(ini=.1, fim=5.9))],
'b55': [(g, 1.6 + .6, '1197', 0, -22, {}), (g, 3.4, '1183', 4, -24, dict(dur=.2)), (g, 9.1, '0026', 1, -12, {})] + graos(5.6, 7.4, -32, 10.6) + fogo(0, 9.15, -38),
'b56': [(g, .75, '0407', 1, -14, dict(dur=.3)), (g, 2.2, '1405', 0, -24, dict(v=1.4)), vum(3.9, 1, -20)] + [(g, 4.6 + .6 * k, '1384', k, -17, dict(v=.9)) for k in range(3)] + [(l, 4.6, 6.6, '1155', -30, dict(ini=3)), (g, 8.0, '1183', 1, -13, {})],
'b57': [(g, 1.2, '0495', 1, -19, dict(dur=.6, lp=1800, v=.8))] + frita(4.6, 7.2, -20) + [(g, 7.7, '1799', 0, -17, {}), (g, 8.6, '0407', 0, -11, dict(dur=.45)), (l, 8.9, 10.2, '0352', -32, dict(ini=1, fim=8))],
'b58': tique(.2, 2.3, -15) + [(l, 2.4, 9.4, '0155', -36, dict(ini=5, lp=900)), (g, 4.0, '1405', 0, -18, dict(v=1.5)), (g, 6.0, '1405', 0, -19, dict(v=1.6)), (g, 3.0, '2083', 0, -23, {})],
'b59': viraima(.45) + [vum(1.75, 0, -14), (g, 2.5, '1190', 5, -15, {})],
'b60': [(l, 0, 5.6, '1161', -36, dict(ini=2, fim=40)), vum(5.5, 2, -19), (g, 7.0, '1594', 0, -13, dict(v=.7)), (g, 7.05, '0407', 2, -20, {})],
'b61': [(l, 2.4, 7.4, '0150', -35, dict(lp=700, a=1, b=1)), (g, 2.4, '2085', 0, -24, {})] + tique(5.2, 9, -24),
'b62': [(g, .7 + .75 * k, '1384', k, -17, dict(v=1 + .05 * (k % 4))) for k in range(6)] + [(l, 4.8, 9.4, '0013', -31, dict(ini=3.2, fim=9.4)), (g, 5.8, '0013', 0, -18, {}), (g, 8.7, '1183', 1, -14, {})] + fogo(10, 13, -37),
'b63': [(g, .2, '1191', 2, -15, {}), (g, .9, '1191', 6, -15, {}), vum(2.5, 3), (l, 2.6, 4.9, '0202', -26, dict(ini=20, fim=60, hp=900)), vum(4.9, 4), (g, 6.05, '1631', 0, -10, {}), (g, 6.02, '0321', 0, -13, dict(dur=.2))],
'b64': tique(.2, 5.2, -17) + [(g, 2.35, 'fs217432', (.15, .55), -15, dict(cauda=.05)), (g, 3.4, 'fs426954', (.0, 1.25), -5, dict(ant=0))],        # a barriga dele ronca no silêncio: uma vez de leve, depois de verdade (fs426954 = gravação abafada em 500 Hz; crua soa como arroto)
'b65': [(g, 1.05, '1183', 3, -15, {}), (l, 1.2, 4.7, '0202', -27, dict(ini=20, fim=60, lp=3500, a=.1, b=1.5)), vum(1.2, 5, -13, .45)],
'b66': [(g, .8 + .35 * k, '2071', (1.0 + .13 * k, 1.1 + .13 * k), -26, dict(hp=1300)) for k in range(7)] + [(l, 3.4, 5.6, '2073', -27, dict(ini=.8, fim=4.4)), (g, 3.3, '1197', 0, -23, {})],
'b67': [(g, .25, '1190', 8, -15, {}), (g, 2.2, '2083', 0, -23, {})],
'b68': [(l, .6, 3.2, '0623', -29, dict(ini=1, fim=6, lp=1800)), (g, 4.6, '0495', 2, -17, dict(dur=.5, lp=2500)), (g, 4.6, '0143', (.02, 1.0), -21, dict(cauda=.5)), (g, 8.45, '3428', 0, -14, dict(v=.75)), (l, 8.7, 11.4, '1242', -37, dict(ini=.3, v=.4, lp=1200))],
'b69': [vum(.0, 0, -18), (l, .1, 1.5, '0201', -25, dict(ini=1.4, fim=3)), vum(1.45, 1, -18), (l, 1.6, 3.3, '0201', -28, dict(ini=12, v=.85)), vum(3.25, 2, -18)] + tique(3.5, 4.9, -17, .5) + [vum(4.9, 3, -18), (g, 5.3, '1183', 1, -14, {})],
'b70': [(g, .6, '1194', 0, -18, {}), (g, .85, '1799', 0, -13, {}), (l, 1.3, 2.7, '0475', -23, dict(ini=.1, fim=1.6))],
'b71': [(l, 0, 3.2, '1157', -38, dict(ini=3)), (g, 1.2, '0613', 9, -24, dict(v=.6))],
'b72': [(g, .3, '0026', 1, -12, {}), (g, .4, '0058', (.34, 1.6), -14, dict(cauda=.5))] + fogo(.7, 14.5, -35) + PASSOS(2.8, 5, .55, -22) + tique(8.7, 14.2, -21),
'b73': tique(0, 2.2, -13, .28) + fogo(2.3, 4.9, -31) + [(l, 2.3, 4.9, '0144', -33, dict(a=1.2, lp=3500))],
'b74': [(g, .15, '1194', 4, -20, {}), (g, .72, '0406', 3, -12, dict(dur=.45))] + PASSOS(1.3, 5, .21, -13) + [(g, 1.25, '0666', 14, -18, {}), (g, 3.0, '0026', 1, -10, {}), (g, 2.6, '1799', 0, -15, {})],
'b75': [(g, .15, '1183', 3, -13, {}), (l, .2, 2.9, '0202', -30, dict(ini=20, fim=60, hp=700)), (g, 1.35, '0214', 2, -8, dict(v=1.1)), (g, 1.75, '0214', 5, -8, dict(v=1.1)), (g, 2.2, '0654', 0, -19, dict(dur=.6))],
'b76': viraima(.35) + [(l, .8, 3.5, '1161', -34, dict(ini=2, fim=40))],
'b77': [(g, .8, '3427', 0, -20, dict(v=.7)), (g, 3.9, '0321', 0, -12, dict(dur=.25))],
}
def faz(c, dur):
    o = np.zeros((int((dur + 1.2) * SR), 2)); laco(o, 0, dur, '3575', -52, lp=3500, a=.05, b=.05)        # quase nada: passarinhos do lado de fora da janela
    for e in C[c]:
        try:
            if e[0] == 'g': golpe(o, *e[1:5], **e[5])
            else: laco(o, e[1], min(e[2], dur + .3), e[3], e[4], **e[5])
        except Exception as x: print('ERRO', c, e[:5], repr(x)[:120])
    return o
if __name__ == '__main__':
    AQUI = os.path.dirname(os.path.abspath(__file__)); import json; N = {}
    for p in json.load(open(AQUI + '/linha.json'))['cenas']: N[p['n'][:3]] = N.get(p['n'][:3], 0) + p['nq']
    os.makedirs(SAI, exist_ok=True)
    for c in sys.argv[3:] or sorted(C):
        o = faz(c, N[c] / 24); p = np.abs(o).max(); r = np.sqrt(np.mean(o ** 2)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', f'{SAI}/{c}.wav'], input=np.clip(o, -1, 1).astype(np.float32).tobytes()); print(c, f'{N[c] / 24:.1f} s pico {20 * np.log10(p):.0f} dB médio {20 * np.log10(r):.0f}')
