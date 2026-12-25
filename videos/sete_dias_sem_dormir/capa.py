#!/usr/bin/env python3
"""Acabamento da miniatura: capa.py <base 1920x1080> <saida.jpg>. A base sai da cena 'capa' (blender/cenas_capa.py, quadro 158)."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1920, 1080; FT = os.path.dirname(os.path.abspath(__file__)) + '/../biblioteca3d/fontes/'
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32) / 255; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); passo = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def luz(cx, cy, r, cor, f, mole=1.0):                                                      # soma de luz redonda
    d = np.hypot(X - cx, Y - cy) / r; im[:] = 1 - (1 - np.clip(im, 0, 1)) * (1 - np.exp(-(d ** 2) * mole)[..., None] * np.array(cor, np.float32) * f)
gris = lambda a, r: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
vao = passo(938, 950, X) * (1 - passo(1640, 1652, X)); corpo = vao * (1 - passo(.035, .085, gris(im[..., 0], 1.2))); corpo[900:, 1085:1400] = 1.0                 # máscara da silhueta: preta contra a parede vermelha
rosto = np.exp(-(((X - 360) / 420) ** 2 + ((Y - 560) / 560) ** 2) ** 2)[..., None]; im = im * (1 + .22 * rosto); g = im.mean(2, keepdims=True); im = g + (im - g) * 1.14
parede = passo(690, 940, X)[..., None] * (1 - vao[..., None]); im = im * (1 - .30 * (1 - rosto)) * (1 - parede * .55) * (1 - .5 * passo(1640, 1920, X)[..., None])   # quarto escuro, rosto legível
# luz vermelha difusa ATRÁS dele, sem contorno (pedido do dono): uma mancha que nasce atrás da cabeça e dos ombros e morre no preto, com névoa irregular
rd = np.random.default_rng(7); nev = sum(p * np.asarray(Image.fromarray((rd.random((n, int(n * 1.78))) * 255).astype('uint8')).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255 for n, p in ((4, .5), (9, .3), (20, .2)))
bola = np.exp(-(((X - 1360) / 235) ** 2 + ((Y - 270) / 270) ** 2)) * .62 + np.exp(-(((X - 1330) / 420) ** 2 + ((Y - 380) / 430) ** 2)) * .20; bola = bola * (.62 + .76 * nev)
corpo = gris(corpo, 3.2); fora = (vao * (1 - corpo))[..., None]; im = im * (1 - vao[..., None]) + fora * bola[..., None] * np.array([1.0, .075, .035], np.float32)
dente = (np.exp(-(((X - 443) / 72) ** 2 + ((Y - 777) / 17) ** 2) ** 3) * np.clip((im[..., 2] - im[..., 0]) * 9 + .5, 0, 1))[..., None]; c = im.max(2, keepdims=True); im = im * (1 - dente) + dente * c * np.array([1.0, .94, .87], np.float32)            # dentes sem o azul do quarto
for x, y in ((375, 501), (588, 514)): luz(x, y, 4.6, (1, .97, .92), 1.0, 1.6)                                                                                                # brilho nos olhos do menino
CX, OY, SEP, R = 1375, 288, 54, 15                                                                                                                                          # os olhos na silhueta
for k in (-1, 1):
    cx, cy = CX - 6 + k * SEP, OY; luz(cx, cy, 58, (1, .20, .02), .34); luz(cx, cy, 28, (1, .50, .10), .55); d = np.hypot(X - cx, (Y - cy) * 1.15); m = (1 - passo(R - 3, R + 3, d))[..., None]; im = im * (1 - m) + m * (np.array([1, .72, .20]) + (1 - np.clip(d / R, 0, 1))[..., None] ** .8 * np.array([0, .24, .45]))
o = Image.fromarray((np.clip(im, 0, 1) ** .94 * 255).astype('uint8'))
VERM, CREME, AMAR = (226, 26, 22), (250, 244, 228), (255, 205, 40); LARG = 790; X0, X1 = CX - LARG // 2, CX + LARG // 2                                                        # tudo entre X0 e X1, centrado no gorila
def linha(o, t, y, cor):
    """a tinta da linha começa exatamente em X0 e acaba em X1 (sem as folgas da fonte)"""
    f = ImageFont.truetype(FT + 'Anton.ttf', 600); c = Image.new('L', (4200, 1000)); ImageDraw.Draw(c).text((100, 60), t, font=f, fill=255); c = c.crop(c.getbbox()); c = c.resize((LARG, round(c.height * LARG / c.width)), Image.LANCZOS); m = Image.new('L', (W, H)); m.paste(c, (X0, y))
    s = Image.new('L', (W, H)); s.paste(m, (8, 12)); o.paste((0, 0, 0), (0, 0), s.filter(ImageFilter.GaussianBlur(9))); o.paste((5, 5, 9), (0, 0), m.filter(ImageFilter.MaxFilter(13))); o.paste(cor, (0, 0), m); return y + c.height
y = linha(o, '7 DIAS', 462, CREME); y = linha(o, 'SEM DORMIR', y + 30, AMAR); y += 36
f = ImageFont.truetype(FT + 'BarlowCondensed-Bold.ttf', 46); t = 'HRYZ ANIMATION'; esp = 8; w = sum(f.getlength(l) + esp for l in t) - esp; x = CX - w / 2; d = ImageDraw.Draw(o); b = f.getbbox('H'); meio = y + (b[3] - b[1]) / 2
for a, z in ((X0, x - 24), (x + w + 24, X1)): d.rectangle((a, meio - 3, z, meio + 3), fill=VERM)
for l in t: d.text((x, y - b[1]), l, font=f, fill=CREME); x += f.getlength(l) + esp
print('colunas', X0, X1, 'texto acaba em', y + b[3] - b[1]); o = o.filter(ImageFilter.UnsharpMask(1.6, 55, 2)); o.resize((1280, 720), Image.LANCZOS).save(sys.argv[2], quality=95, subsampling=0)
