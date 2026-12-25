#!/usr/bin/env python3
"""Acabamento da miniatura: capa.py <base 1920x1080> <saida.jpg> <gorila.png> <gorila_rosto.png> [fonte]. A base sai da cena 'capa' (blender/cenas_capa.py, quadro 158)."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1920, 1080; FT = os.path.dirname(os.path.abspath(__file__)) + '/../biblioteca3d/fontes/'
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32) / 255; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); passo = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def luz(cx, cy, r, cor, f, mole=1.0):                                                      # soma de luz redonda
    d = np.hypot(X - cx, Y - cy) / r; im[:] = 1 - (1 - np.clip(im, 0, 1)) * (1 - np.exp(-(d ** 2) * mole)[..., None] * np.array(cor, np.float32) * f)
gris = lambda a, r: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
vao = passo(938, 950, X) * (1 - passo(1640, 1652, X));                # máscara da silhueta: preta contra a parede vermelha
rosto = np.exp(-(((X - 360) / 420) ** 2 + ((Y - 560) / 560) ** 2) ** 2)[..., None]; im = im * (1 + .22 * rosto); g = im.mean(2, keepdims=True); im = g + (im - g) * 1.14
parede = passo(690, 940, X)[..., None] * (1 - vao[..., None]); im = im * (1 - .30 * (1 - rosto)) * (1 - parede * .55) * (1 - .5 * passo(1640, 1920, X)[..., None])   # quarto escuro, rosto legível
# o gorila com pelo de verdade e luz vermelha só no pelo (blender/capa_gorila.py) entra no vão escuro, sem brilho na parede
gor = Image.open(sys.argv[3]).convert('RGBA').resize((W, H), Image.LANCZOS); gor = np.asarray(gor).astype(np.float32) / 255; ag = gor[..., 3:] * vao[..., None]; escuro = np.array([.014, .010, .016], np.float32); im = im * (1 - vao[..., None]) + vao[..., None] * escuro; ros = np.asarray(Image.open(sys.argv[4]).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32) / 255; im = im * (1 - ag) + ag * np.clip(gor[..., :3] + ros * .85, 0, 1)
dente = (np.exp(-(((X - 443) / 72) ** 2 + ((Y - 777) / 17) ** 2) ** 3) * np.clip((im[..., 2] - im[..., 0]) * 9 + .5, 0, 1))[..., None]; c = im.max(2, keepdims=True); im = im * (1 - dente) + dente * c * np.array([1.0, .94, .87], np.float32)            # dentes sem o azul do quarto
for x, y in ((375, 501), (588, 514)): luz(x, y, 4.6, (1, .97, .92), 1.0, 1.6)                                                                                                # brilho nos olhos do menino
CX, OY, SEP, R = 1365, 296, 54, 13                                                                                                                                          # os olhos na silhueta
for k in (-1, 1):
    cx, cy = CX - 6 + k * SEP, OY; luz(cx, cy, 58, (1, .20, .02), .34); luz(cx, cy, 28, (1, .50, .10), .55); d = np.hypot(X - cx, (Y - cy) * 1.15); m = (1 - passo(R - 3, R + 3, d))[..., None]; im = im * (1 - m) + m * (np.array([1, .72, .20]) + (1 - np.clip(d / R, 0, 1))[..., None] ** .8 * np.array([0, .24, .45]))
o = Image.fromarray((np.clip(im, 0, 1) ** .94 * 255).astype('uint8'))
VERM, CREME, AMAR = (226, 26, 22), (250, 244, 228), (255, 205, 40); LARG = 790; CX = 1375; X0, X1 = CX - LARG // 2, CX + LARG // 2; FONTE = sys.argv[5] if len(sys.argv) > 5 else 'Creepster'                                                        # tudo entre X0 e X1, centrado no gorila
def tinta(t):
    """só a tinta da linha, com a largura exata das colunas (sem as folgas da fonte)"""
    f = ImageFont.truetype(FT + FONTE + '.ttf', 600); c = Image.new('L', (5200, 1300)); ImageDraw.Draw(c).text((200, 200), t, font=f, fill=255); c = c.crop(c.getbbox()); return c.resize((LARG, round(c.height * LARG / c.width)), Image.LANCZOS)
L = [(tinta('7 DIAS'), CREME), (tinta('SEM DORMIR'), AMAR)]; VAO = 24; y = 946 - sum(c.height for c, _ in L) - VAO
for c, cor in L:
    m = Image.new('L', (W, H)); m.paste(c, (X0, y)); so = Image.new('L', (W, H)); so.paste(m, (8, 12)); o.paste((0, 0, 0), (0, 0), so.filter(ImageFilter.GaussianBlur(9))); o.paste((5, 5, 9), (0, 0), m.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1))); o.paste(cor, (0, 0), m); y += c.height + VAO
y = 972
f = ImageFont.truetype(FT + 'BarlowCondensed-Bold.ttf', 46); t = 'HRYZ ANIMATION'; esp = 8; w = sum(f.getlength(l) + esp for l in t) - esp; x = CX - w / 2; d = ImageDraw.Draw(o); b = f.getbbox('H'); meio = y + (b[3] - b[1]) / 2
for a, z in ((X0, x - 24), (x + w + 24, X1)): d.rectangle((a, meio - 3, z, meio + 3), fill=VERM)
for l in t: d.text((x, y - b[1]), l, font=f, fill=CREME); x += f.getlength(l) + esp
print('colunas', X0, X1, 'texto acaba em', y + b[3] - b[1]); o = o.filter(ImageFilter.UnsharpMask(1.6, 55, 2)); o.resize((1280, 720), Image.LANCZOS).save(sys.argv[2], quality=95, subsampling=0)
