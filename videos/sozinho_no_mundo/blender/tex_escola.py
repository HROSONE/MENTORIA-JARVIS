"""Texturas da escola: letreiro, mural pintado, amarelinha, bola, placa do portão."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = os.path.dirname(os.path.abspath(__file__)); T = A + '/tex/'; F = A + '/../../biblioteca3d/fontes/'; r = np.random.default_rng(4)
def fonte(n, t): f = next(x for x in sorted(os.listdir(F)) if x.lower().startswith(n.lower())); return ImageFont.truetype(F + f, t)
def gasta(i, k=.10):
    """tinta de parede velha: manchas e descascados"""
    a = np.asarray(i.convert('RGB'), float); h, w = a.shape[:2]; g = np.asarray(Image.fromarray((r.random((h // 24 + 1, w // 24 + 1)) * 255).astype('u1')).resize((w, h), Image.BICUBIC), float) / 255; f = np.asarray(Image.fromarray((r.random((h // 3 + 1, w // 3 + 1)) * 255).astype('u1')).resize((w, h), Image.BICUBIC), float) / 255
    a *= (1 - k + k * 1.6 * g)[..., None]; m = np.clip((g * .6 + f * .4 - .78) * 14, 0, 1)[..., None]; a = a * (1 - m) + np.array([196, 190, 178]) * m; return Image.fromarray(np.clip(a, 0, 255).astype('u1'))
def meio(d, x, y, t, f, c): d.text((x, y), t, font=f, fill=c, anchor='mm')
i = Image.new('RGB', (2400, 300), (38, 84, 150)); d = ImageDraw.Draw(i); d.rectangle((14, 14, 2386, 286), outline=(238, 238, 230), width=8); meio(d, 1200, 158, 'ESCOLA MUNICIPAL HRYZ', fonte('Anton', 190), (240, 240, 232)); gasta(i, .08).save(T + 'e_letreiro.png')
i = Image.new('RGB', (1000, 420), (238, 236, 226)); d = ImageDraw.Draw(i); d.rectangle((14, 14, 986, 406), outline=(38, 84, 150), width=12); meio(d, 500, 130, 'ENTRADA DOS ALUNOS', fonte('Anton', 104), (38, 84, 150)); meio(d, 500, 290, 'HORÁRIO: 7H ÀS 17H', fonte('Anton', 78), (60, 62, 66)); gasta(i, .08).save(T + 'e_placa.png')
# mural de 12 x 2,4 m: morros, sol, casinhas, pipa, árvores e mãos coloridas (formas lisas, como pintura de parede)
W, H = 3600, 720; i = Image.new('RGB', (W, H), (132, 200, 226)); d = ImageDraw.Draw(i)
d.ellipse((2850, 60, 3150, 360), fill=(250, 200, 60)); [d.line((3000 + math.cos(a) * 175, 210 + math.sin(a) * 175, 3000 + math.cos(a) * 235, 210 + math.sin(a) * 235), fill=(250, 200, 60), width=20) for a in np.arange(0, 6.28, .449)]
def morro(b, amp, fr, f0, c): d.polygon([(0, H)] + [(x, b - amp * math.sin(x / fr + f0) - amp * .3 * math.sin(x / fr * 2.3 + f0)) for x in range(0, W + 1, 12)] + [(W, H)], fill=c)
morro(420, 90, 420, .4, (112, 172, 96)); morro(500, 70, 300, 2.0, (78, 146, 84)); morro(600, 34, 520, 1.0, (222, 168, 96))
for k, x in enumerate((260, 520, 1340, 1610, 2380)):
    c = ((226, 98, 74), (244, 196, 84), (92, 132, 196), (238, 238, 226), (198, 108, 160))[k]; y = 560; d.rectangle((x, y - 130, x + 180, y), fill=c); d.polygon([(x - 24, y - 130), (x + 90, y - 220), (x + 204, y - 130)], fill=(150, 68, 52)); d.rectangle((x + 66, y - 84, x + 114, y), fill=(92, 62, 46)); [d.rectangle((x + a, y - 100, x + a + 34, y - 66), fill=(250, 246, 214)) for a in (18, 130)]
for x, e in ((880, 1.2), (1060, .9), (1950, 1.1), (2140, .85), (3300, 1.2)): d.rectangle((x - 13 * e, 590 - 190 * e, x + 13 * e, 590), fill=(112, 76, 50)); [d.ellipse((x + a * e - 74 * e, 590 + b * e - 74 * e, x + a * e + 74 * e, 590 + b * e + 74 * e), fill=(50, 122, 66)) for a, b in ((-52, -200), (52, -206), (0, -268))]
for x, y, c in ((1180, 150, (226, 70, 70)), (1780, 100, (250, 210, 70)), (2540, 170, (120, 80, 180))):
    d.polygon([(x, y - 74), (x + 56, y), (x, y + 74), (x - 56, y)], fill=c); d.line([(x + 14 * math.sin(k * .9), y + 74 + k * 18) for k in range(9)], fill=(250, 250, 240), width=6)
for k, x in enumerate(np.arange(120, W, 170)):
    c = ((226, 98, 74), (244, 196, 84), (92, 132, 196), (120, 80, 180), (60, 160, 120))[k % 5]; y = 664 + 12 * math.sin(k * 2); d.ellipse((x - 26, y - 22, x + 26, y + 30), fill=c); [d.line((x, y, x + 58 * math.sin(a), y - 58 * math.cos(a)), fill=c, width=14) for a in (-.75, -.33, 0, .33)]; d.line((x + 10, y + 8, x + 52, y - 16), fill=c, width=15)
gasta(i, .14).save(T + 'e_mural.png')
# amarelinha 1 x 3,2 m com transparência não: fundo da cor do cimento pintado
i = Image.new('RGB', (600, 1920), (128, 128, 124)); d = ImageDraw.Draw(i); f = fonte('Anton', 150); L = [(1, 1), (2, 2), (3, 1), (4, 2), (5, 1), (6, 2), (7, 1)]; y = 1880; n = 1
for k, (_, c) in enumerate(L):
    for a in range(c): x0 = 300 - 130 * c + 260 * a; cor = ((226, 98, 74), (244, 196, 84), (92, 132, 196))[n % 3]; d.rectangle((x0 + 6, y - 236, x0 + 254, y - 6), outline=(236, 236, 226), width=12, fill=tuple(int(v * .75 + 128 * .25) for v in cor)); meio(d, x0 + 130, y - 124, str(n), f, (240, 240, 232)); n += 1
    y -= 232
d.pieslice((90, 40, 510, 460), 180, 360, outline=(236, 236, 226), width=12, fill=(120, 170, 200)); meio(d, 300, 170, 'CÉU', fonte('Anton', 120), (240, 240, 232)); gasta(i, .2).save(T + 'e_amarelinha.png')
# bola de futebol (equiretangular)
h, w = 512, 1024; la, lo = np.meshgrid((.5 - (np.arange(h) + .5) / h) * np.pi, (np.arange(w) + .5) / w * 2 * np.pi, indexing='ij'); P = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1); p = (1 + 5 ** .5) / 2; V = np.array([(0, a, b * p) for a in (-1, 1) for b in (-1, 1)] + [(a, b * p, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * p, 0, a) for a in (-1, 1) for b in (-1, 1)]); V /= np.linalg.norm(V, axis=1)[:, None]
c = np.array([(V[i] + V[j] + V[k]) for i in range(12) for j in range(i) for k in range(j) if V[i] @ V[j] > .4 and V[j] @ V[k] > .4 and V[i] @ V[k] > .4]); c /= np.linalg.norm(c, axis=1)[:, None]; a12, a20 = np.sort(P @ V.T, -1)[..., ::-1], np.sort(P @ c.T, -1)[..., ::-1]; pen = a12[..., 0] * .9665 > a20[..., 0] * 1.0; img = np.full((h, w, 3), 232.); img[pen] = 30; m = np.maximum(a12[..., 0] * .9665, a20[..., 0]); seg = np.sort(np.concatenate([P @ V.T * .9665, P @ c.T], -1), -1)[..., ::-1]; img[(seg[..., 0] - seg[..., 1] < .008)] = 70; img *= (.86 + .14 * r.random((h, w)))[..., None]; Image.fromarray(img.astype('u1')).filter(ImageFilter.GaussianBlur(.8)).save(T + 'e_bola.png')

i = Image.new('RGB', (600, 800), (238, 228, 200)); d = ImageDraw.Draw(i); d.rectangle((0, 0, 600, 190), fill=(64, 128, 62)); meio(d, 300, 95, 'RABANETE', fonte('Anton', 118), (246, 242, 226))
for x, y, e in ((210, 480, 1.0), (390, 520, .9), (300, 620, .8)): [d.line((x, y - 60 * e, x + math.sin(a) * 150 * e, y - 60 * e - math.cos(a) * 190 * e), fill=(74, 140, 60), width=int(26 * e)) for a in (-.5, 0, .45)]; d.ellipse((x - 74 * e, y - 74 * e, x + 74 * e, y + 74 * e), fill=(196, 38, 82)); d.polygon([(x - 18 * e, y + 68 * e), (x + 18 * e, y + 68 * e), (x + 4, y + 130 * e)], fill=(236, 214, 214))
meio(d, 300, 760, 'COLHEITA: 25 A 30 DIAS', fonte('Barlow', 46), (60, 62, 60)); i.save(T + 'e_sementes.png')

import numpy as np
r = np.random.default_rng(4); n = 512; Y, X_ = np.mgrid[0:n, 0:n]; m = np.zeros((n, n))
for e, k in ((5, 1.0), (10, .5), (22, .25), (50, .13)): m += k * np.asarray(Image.fromarray((r.random((e, e)) * 255).astype('u1')).resize((n, n), Image.BICUBIC), float) / 255
m = (m - m.min()) / (m.max() - m.min()); g = 236 - 96 * np.clip((m - .48) / .22, 0, 1); d_ = np.hypot(X_ - n / 2, Y - n / 2) / (n / 2); g = g * (1 - .22 * np.clip(d_, 0, 1) ** 4)
for _ in range(60): x, y, q_ = *r.uniform(60, 450, 2), r.uniform(3, 13); h = np.hypot(X_ - x, Y - y); g += 16 * np.exp(-((h - q_) / 2.2) ** 2) - 10 * (h < q_)
Image.fromarray(np.stack([np.clip(g * c, 0, 255) for c in (1, .985, .94)], -1).astype('u1')).save(T + 'e_lua.png'); print('ok')
