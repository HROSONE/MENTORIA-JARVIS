from cenario import *
import cenario as _c
def rel(alt, f): gx, gy = np.roll(alt, -1, 1) - np.roll(alt, 1, 1), np.roll(alt, -1, 0) - np.roll(alt, 1, 0); v = np.stack([-gx * f, gy * f, np.ones_like(gx)], -1); v /= np.linalg.norm(v, axis=2, keepdims=True); return ((v * .5 + .5) * 255).astype(np.uint8)
def losangos(n, k, s):
    """pele de perto: risquinhos cruzados"""
    a = ruido(n, k * .55, k * 1.5, s, 0); b = ruido(n, k * .55, k * 1.5, s + 1, 0); return -np.exp(-(a / .28) ** 2) - np.exp(-(b / .28) ** 2) + .25 * ruido(n, k * 2, n / 2.2, s + 2, .3)
def largo(a, k=2.83):
    n = a.shape[1]; return np.asarray(Image.fromarray(a[:, :int(n / k)].astype(np.float32)).resize((n, a.shape[0]), Image.BICUBIC))
def dedo(n=2048):
    """u: 0 dorso .. 1 polpa; v: 0 base, 1/3 e 2/3 juntas, 1 ponta (v cresce para baixo na imagem? o motor usa v direto)"""
    u_ = (np.arange(n) + .5)[None] / n; u = np.abs(u_ - .5) * 2; v = (np.arange(n) + .5)[:, None] / n; base_ = largo(losangos(n, 170, 51)); z = largo(ruido(n, 4, 60, 55, 1.4)); w = largo(ruido(n, 5, 80, 56, 1.4)); alt = base_ * .55; dors = ss(.62, .30, u); palm = 1 - dors
    for vj, larg, kk in ((1 / 3, .050, 9), (2 / 3, .030, 6)):                        # dobras das juntas em cima
        d = v - vj + .0015 * w; e = np.exp(-(d / larg) ** 2) * dors; ond = np.abs(np.sin(d * np.pi * kk / larg / 3.2 + .22 * z + np.sign(d) * (u * 5) ** 2 * .10)); alt = alt - 3.0 * e * (1 - ond) ** 4 * (.6 + .4 * np.clip(w + .5, 0, 1)); alt = alt - 7 * np.exp(-((d - .002) / .0035) ** 2) * palm - 4 * np.exp(-((d + .016) / .003) ** 2) * palm * (vj < .5)
    dig = np.sin(2 * np.pi * (np.hypot((u - 1.0) * 1.5, (v - .86) * 1.0) * 78 + .35 * z)); alt = alt + 0.40 * dig * ss(.55, .72, u) * ss(.70, .76, v)             # digital
    sv = v * 3 - 2; topo = np.interp(u, [0, .20, .33, .40, .45, .48, .5], [.425, .43, .445, .475, .55, .68, .85]); dn = np.minimum((.5 - u) * 6.0, np.minimum((sv - topo) * 3.0, (.925 - sv) * 3.0)); nail = ss(-.004, .012, dn); cut = np.exp(-((dn + .012) / .028) ** 2) * (sv < .9)       # unha
    A, B, Vm = lin(0xe0ab88), lin(0xc98662), lin(0xd9785e); q = np.clip(.42 + .11 * w + .06 * z, 0, 1)[..., None]; c = A * (1 - q) + B * q; ver = np.clip(np.exp(-((v - 1 / 3) / .05) ** 2) * dors * .55 + np.exp(-((v - 2 / 3) / .035) ** 2) * dors * .5 + ss(.80, 1., v) * .55 + palm * .30 * ss(.7, .8, v), 0, .8)[..., None]; c = c * (1 - ver) + Vm * ver; c = c * (1 + .05 * np.clip(base_, -2, 1)[..., None]) * (1 - .35 * np.clip(-alt / 9, 0, 1)[..., None])
    c = c * (1 - .16 * cut[..., None]); lun = ss(.075, .045, np.hypot(u * .55, (sv - .40)))[..., None] * .45 + 0; un_ = lin(0xeaa892) * (1 - lun) + lin(0xf0c3b2) * lun; bor = ss(.885, .900, sv)[..., None]; un_ = un_ * (1 - bor) + lin(0xf0d9c8) * bor; est = np.sin(u_ * 620 + 2 * np.sin(u_ * 90)); un_ = un_ * (1 + .02 * est[..., None]); c = c * (1 - nail[..., None]) + un_ * nail[..., None]; alt = alt * (1 - nail) + nail * .22 * est
    asp = np.clip(1 - .62 * nail, 0, 1); R_ = (np.stack([asp] * 3, -1) * 255).astype(np.uint8); return srgb8(c), rel(alt, .42), R_
def palma(n=1024):
    b = losangos(n, 95, 71); w = ruido(n, 2, 40, 72, 1.3); q = np.clip(.42 + .12 * w, 0, 1)[..., None]; c = (lin(0xe0ab88) * (1 - q) + lin(0xcb8a67) * q) * (1 + .05 * np.clip(b, -2, 1)[..., None]); return srgb8(c), rel(b * .55, .40)
def poe_pele(C, tipo=0, tom=1.):
    a, b, r = guardado('dedo', dedo); C.textura('dedo', a); C.textura('dedo_n', b, 0); C.textura('dedo_r', r, 0); a, b = guardado('palma', palma); C.textura('palma', a); C.textura('palma_n', b, 0); k = dict(tipo=tipo, espec=.42, vern=.10, vasp=.28); t = tuple(np.array([1.02, .98, .95]) * tom); C.mat('dedo', t, .50, tc=C.it['dedo'], tn=C.it['dedo_n'], ta=C.it['dedo_r'], fn=.62, **k); C.mat('palma', t, .52, tc=C.it['palma'], tn=C.it['palma_n'], fn=.6, **k)
