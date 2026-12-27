"""Pinturas da mala e do pote. uso: python3 tex_mala.py  -> tex/*.webp"""
import os, numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = os.path.dirname(os.path.abspath(__file__)); F = A + '/../../biblioteca3d/fontes/'; f = lambda n, t: ImageFont.truetype(F + n, t); R = np.random.default_rng(4)
def ruido(w, h, celulas, forca):
    o = np.zeros((h, w))
    for c, k in celulas: o += np.asarray(Image.fromarray((R.random((max(2, h // c), max(2, w // c))) * 255).astype('u1')).resize((w, h), Image.BICUBIC), float) / 255 * k
    return (o - o.mean()) * forca
def gasta(im, k=.10):
    a = np.asarray(im.convert('RGB'), float); n = ruido(im.width, im.height, ((3, .5), (24, 1), (90, 1)), k * 255); return Image.fromarray(np.clip(a + n[..., None], 0, 255).astype('u1'))
# couro sintético azul-claro da mala (1 m = 1 imagem)
n = 1024; g = ruido(n, n, ((2, .7), (5, .6), (60, .5), (240, .8)), .10); Image.fromarray(np.clip(np.array([150, 194, 214]) * (1 + g[..., None]), 0, 255).astype('u1')).save(A + '/tex/mala_azul.webp', quality=88)
g = ruido(n, n, ((2, .8), (7, .7), (40, .8), (200, .6)), .22); Image.fromarray(np.clip(np.array([150, 92, 52]) * (1 + g[..., None]), 0, 255).astype('u1')).save(A + '/tex/couro.webp', quality=88)
# forro: listras finas
x = np.arange(n); li = ((x % 64) < 6) * -.12 + ((x % 64) == 32) * -.05; Image.fromarray(np.clip(np.array([238, 228, 206]) * (1 + li[None, :, None] + ruido(n, n, ((2, 1), (120, .6)), .05)[..., None]), 0, 255).astype('u1')).save(A + '/tex/forro.webp', quality=88)
# placa da marca (grande, na tampa)
im = Image.new('RGB', (1400, 520), (244, 240, 230)); d = ImageDraw.Draw(im); d.rounded_rectangle((14, 14, 1385, 505), 50, outline=(22, 58, 92), width=14); d.text((700, 205), 'HRYZ', font=f('Anton.ttf', 300), fill=(20, 52, 84), anchor='mm'); d.text((700, 418), 'A N I M A T I O N', font=f('Oswald.ttf', 92), fill=(28, 116, 190), anchor='mm'); gasta(im, .05).save(A + '/tex/placa.webp', quality=88)
# adesivo redondo de Marte
im = Image.new('RGB', (800, 800), (20, 40, 66)); d = ImageDraw.Draw(im); d.ellipse((20, 20, 780, 780), fill=(226, 120, 62)); d.ellipse((52, 52, 748, 748), fill=(18, 36, 60))
for a, b, r in ((130, 190, 5), (640, 220, 7), (590, 120, 4), (200, 560, 5), (660, 520, 5), (380, 100, 4)): d.ellipse((a - r, b - r, a + r, b + r), fill=(250, 244, 226))
d.ellipse((230, 190, 570, 530), fill=(206, 96, 50)); [d.ellipse(c, fill=(178, 76, 40)) for c in ((280, 260, 350, 320), (420, 230, 470, 270), (390, 380, 500, 460), (290, 410, 330, 445))]; d.text((400, 632), 'MARTE', font=f('Anton.ttf', 130), fill=(250, 238, 214), anchor='mm'); gasta(im, .05).save(A + '/tex/marte.webp', quality=88)
# etiqueta do pote: fita crepe escrita à mão pela mãe
im = Image.new('RGB', (1200, 420), (238, 226, 188)); d = ImageDraw.Draw(im); d.text((600, 150), 'pão de queijo', font=f('Kalam.ttf', 190), fill=(28, 40, 92), anchor='mm'); d.text((560, 330), 'p/ Marte', font=f('Kalam.ttf', 130), fill=(28, 40, 92), anchor='mm'); x, y, r = 850, 312, 30; d.ellipse((x - 2 * r, y - r, x, y + r), fill=(204, 38, 48)); d.ellipse((x, y - r, x + 2 * r, y + r), fill=(204, 38, 48)); d.polygon([(x - 2 * r + 5, y + 14), (x + 2 * r - 5, y + 14), (x, y + 82)], fill=(204, 38, 48)); gasta(im, .07).save(A + '/tex/etiqueta.webp', quality=88)
# marca pequena da tampa do pote
im = Image.new('RGB', (600, 600), (62, 134, 190)); d = ImageDraw.Draw(im); d.text((300, 265), 'HRYZ', font=f('Anton.ttf', 200), fill=(236, 244, 250), anchor='mm'); d.text((300, 420), 'ANIMATION', font=f('Oswald.ttf', 78), fill=(236, 244, 250), anchor='mm'); im.save(A + '/tex/tampa.webp', quality=88)
# casca do pão de queijo: dourada, com pintas de queijo tostado e rachadinhos
n = 1024; g = ruido(n, n, ((6, .5), (22, 1), (80, 1.4)), 1.0); b = np.array([238, 196, 122.]) * (1 + .20 * g[..., None]); p = ruido(n, n, ((10, 1), (26, 1.2)), 1.0); k = np.clip((p - .10) / .55, 0, 1)[..., None] * .85; b = b * (1 - k) + np.array([184, 108, 44]) * k; c = np.clip((-p - .62) / .3, 0, 1)[..., None] * .8; b = b * (1 - c) + np.array([253, 238, 196]) * c; Image.fromarray(np.clip(b, 0, 255).astype('u1')).save(A + '/tex/pao.webp', quality=88)
