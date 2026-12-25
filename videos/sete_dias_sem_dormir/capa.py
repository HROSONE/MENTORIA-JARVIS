#!/usr/bin/env python3
"""Acabamento da miniatura: capa.py <base 1920x1080> <saida.jpg>. A base sai da cena 'capa' (blender/cenas_capa.py, quadro 158)."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1920, 1080; FT = os.path.dirname(os.path.abspath(__file__)) + '/../biblioteca3d/fontes/'
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32) / 255; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); passo = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def luz(cx, cy, r, cor, f, mole=1.0):                                                      # soma de luz redonda
    d = np.hypot(X - cx, Y - cy) / r; im[:] = 1 - (1 - np.clip(im, 0, 1)) * (1 - np.exp(-(d ** 2) * mole)[..., None] * np.array(cor, np.float32) * f)
# pele e camiseta mais vivas, fundo mais escuro e frio
rosto = np.exp(-(((X - 360) / 420) ** 2 + ((Y - 560) / 560) ** 2) ** 2)[..., None]; im = im * (1 + .16 * rosto); g = im.mean(2, keepdims=True); im = g + (im - g) * 1.14
fundo = passo(690, 960, X)[..., None]; im = im * (1 - fundo * np.array([.62, .60, .52], np.float32)); im[:, 950:1645] *= .35
borda = passo(1600, 1920, X)[..., None]; im *= 1 - .55 * borda
apaga = np.exp(-(((X - 1248) / 130) ** 2 + ((Y - 322) / 70) ** 2) ** 3)[..., None]; im = im * (1 - apaga)   # os dois pontos são redesenhados maiores
# brilho nos olhos dele
for x, y in ((336, 494), (556, 508)): luz(x, y, 7.5, (1, .97, .92), 1.0, 1.4); luz(x + 20, y + 24, 5, (1, .45, .3), .35)
# os olhos no escuro
ex, ey, sep, r = 1318, 200, 92, 36
for k in (-1, 1):
    cx, cy = ex + k * sep, ey - k * 5; luz(cx, cy, 120, (1, .34, .04), .22); luz(cx, cy, 58, (1, .50, .10), .50); d = np.hypot(X - cx, Y - cy); m = (1 - passo(r - 5, r + 5, d))[..., None]; im = im * (1 - m) + m * (np.array([1, .72, .22]) + (1 - np.clip(d / r, 0, 1))[..., None] ** .8 * np.array([0, .20, .30])); p = np.hypot((X - cx + 3) / 9, (Y - cy - 3) / 15); im *= 1 - (1 - passo(.72, 1.2, p))[..., None] * .96; luz(cx - 10, cy - 13, 5, (1, .98, .9), 1.0)
im = np.clip(im, 0, 1) ** .94; o = Image.fromarray((np.clip(im, 0, 1) * 255).astype('uint8'))
def texto(o, t, x, y, larg, cor, giro=0, folga=0):                                         # letra ajustada à largura, com contorno e sombra
    f = ImageFont.truetype(FT + 'Anton.ttf', 400); b = f.getbbox(t); s = int(400 * larg / (b[2] - b[0])); f = ImageFont.truetype(FT + 'Anton.ttf', s); b = f.getbbox(t); c = Image.new('L', (W, H)); ImageDraw.Draw(c).text((x - b[0], y - b[1]), t, font=f, fill=255); so = c.filter(ImageFilter.MaxFilter(15)); o.paste((6, 6, 10), (0, 0), so); so = Image.new('L', (W, H)); so.paste(c, (10, 14)); so = so.filter(ImageFilter.GaussianBlur(9)); o.paste((0, 0, 0), (0, 0), so); o.paste(cor, (0, 0), c); return y + b[3] - b[1]
VERM, CREME, AMAR = (226, 26, 22), (250, 244, 228), (255, 205, 40)
y = texto(o, '7 DIAS', 905, 372, 900, CREME); y = texto(o, 'SEM DORMIR', 905, y + 34, 900, AMAR)
m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); f = ImageFont.truetype(FT + 'BarlowCondensed-Bold.ttf', 50); x = 912
for l in 'HRYZ ANIMATION': d.text((x, 942), l, font=f, fill=235); x += d.textlength(l, font=f) + 9
o.paste(CREME, (0, 0), m); ImageDraw.Draw(o).rectangle((888, 953, 897, 990), fill=VERM)
o = o.filter(ImageFilter.UnsharpMask(1.6, 55, 2)); print('texto termina em y', y); o.resize((1280, 720), Image.LANCZOS).save(sys.argv[2], quality=95, subsampling=0); o.save(sys.argv[2].replace('.jpg', '_1080.jpg'), quality=93, subsampling=0)
