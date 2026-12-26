#!/usr/bin/env python3
"""Acabamento da miniatura: miniatura.py <costas|frente> <base 1920x1080> <saida.jpg> [fonte]. Bases: cenas 'mini' e 'minif' (blender/cenas_miniatura.py)."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1920, 1080; FT = os.path.dirname(os.path.abspath(__file__)) + '/../biblioteca3d/fontes/'; modo, base, sai = sys.argv[1:4]; FONTE = sys.argv[4] if len(sys.argv) > 4 else 'ProtestRevolution'
im = np.asarray(Image.open(base).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32) / 255; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); passo = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
F = modo == 'frente'; cx, cy, rx, ry = (290, 620, 420, 560) if F else (560, 760, 420, 460); foco = np.exp(-(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2) ** 1.6)[..., None]
bolsa = np.exp(-(((X - (1630 if F else 1775)) / 150) ** 2 + ((Y - (270 if F else 215)) / 230) ** 2) ** 2)[..., None]; claro = np.maximum(foco, bolsa * .85)
im = im * ((.62 if F else .74) + (.50 if F else .34) * claro); g = im.mean(2, keepdims=True); im = g + (im - g) * 1.18
txt = passo(H * .40, H * .98, Y) * (passo(520, 860, X) if F else passo(640, 900, X)); im = im * (1 - .62 * txt[..., None]); im = im * (1 - .45 * np.clip(np.hypot((X - W / 2) / W, (Y - H / 2) / H) * 1.5 - .45, 0, 1)[..., None] * (1 - claro))
o = Image.fromarray((np.clip(im, 0, 1) ** .92 * 255).astype('uint8')); VERM, CREME = (224, 30, 26), (250, 246, 234); X0, X1 = (800, 1800) if F else (860, 1800); LARG = X1 - X0
def tinta(t, larg):
    f = ImageFont.truetype(FT + FONTE + '.ttf', 500); c = Image.new('L', (6000, 1200)); ImageDraw.Draw(c).text((200, 250), t, font=f, fill=255); c = c.crop(c.getbbox()); return c.resize((larg, round(c.height * larg / c.width)), Image.LANCZOS)
a, b = tinta('CADÊ', round(LARG * .56)), tinta('TODO MUNDO?', LARG); BX = 958; y = BX - b.height - a.height - 14
for c, cor in ((a, CREME), (b, VERM if False else CREME)):
    m = Image.new('L', (W, H)); m.paste(c, (X0, y)); so = Image.new('L', (W, H)); so.paste(m, (8, 12)); o.paste((0, 0, 0), (0, 0), so.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14))); o.paste((4, 7, 14), (0, 0), m.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(1.5))); o.paste(cor, (0, 0), m); y += c.height + 14
f = ImageFont.truetype(FT + 'BarlowCondensed-Bold.ttf', 44); d = ImageDraw.Draw(o); x = X0 + round(LARG * .56) + 40; yy = BX - b.height - 14 - 58; d.rectangle((x, yy - 14, x + 6, yy + 44), fill=VERM); x += 24
for l in 'HRYZ ANIMATION': d.text((x, yy - 10), l, font=f, fill=CREME); x += f.getlength(l) + 5
o = o.filter(ImageFilter.UnsharpMask(1.6, 55, 2)); o.resize((1280, 720), Image.LANCZOS).save(sai, quality=95, subsampling=0)
