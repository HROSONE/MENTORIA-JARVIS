"""Calendário (com o círculo sendo desenhado em 12 passos) e capacho da casa"""
import math, numpy as np
from PIL import Image, ImageDraw
from tex_nave import fonte, B, T
az, vm, br = (27, 90, 160), (214, 40, 34), (250, 249, 244); i = Image.new('RGB', (900, 1200), br); d = ImageDraw.Draw(i); d.rectangle((0, 0, 900, 400), fill=(150, 200, 226)); d.ellipse((560, 60, 820, 320), fill=(206, 104, 58)); d.ellipse((630, 120, 690, 180), fill=(176, 80, 44)); d.ellipse((720, 200, 760, 240), fill=(180, 84, 46)); d.text((60, 70), 'HRYZ', font=fonte(150), fill=(18, 40, 63)); d.text((64, 262), 'ANIMATION', font=fonte(62, B), fill=(18, 40, 63)); d.text((60, 430), 'NOVEMBRO 2026', font=fonte(84), fill=vm)
for k, s in enumerate('DSTQQSS'): d.text((88 + 114 * k, 560), s, font=fonte(56, B), fill=(120, 128, 138))
C = None
for n in range(1, 31):
    c, l = (n - 1) % 7, (n - 1) // 7; x, y = 104 + 114 * c, 640 + 106 * l; w = d.textlength(str(n), font=fonte(66, B)); d.text((x - w / 2, y), str(n), font=fonte(66, B), fill=vm if c == 0 else (40, 48, 58)); C = (x, y + 40) if n == 17 else C
rng = np.random.default_rng(2)
for k in range(13):
    j = i.copy(); e = ImageDraw.Draw(j); P = [(C[0] + (58 + 5 * math.sin(a * 1.7)) * math.cos(a) * 1.08, C[1] + (54 + 5 * math.cos(a * 1.3)) * math.sin(a)) for a in np.linspace(-1.9, -1.9 + 6.9 * k / 12, max(2, k * 14))]
    if k:
        for a, b in zip(P, P[1:]): e.line((*a, *b), fill=vm, width=12)
        for p in P: e.ellipse((p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6), fill=vm)
    j.save(T + f'cal{k:02d}.webp', quality=88)
np.save(T + 'cal_ponta.npy', np.array([[(C[0] + (58 + 5 * math.sin(a * 1.7)) * math.cos(a) * 1.08) / 900, 1 - (C[1] + (54 + 5 * math.cos(a * 1.3)) * math.sin(a)) / 1200] for a in np.linspace(-1.9, -1.9 + 6.9, 100)]))
i = Image.new('RGB', (1200, 720), (122, 92, 62)); d = ImageDraw.Draw(i); d.rectangle((40, 40, 1160, 680), outline=(54, 40, 28), width=16); d.text((600 - d.textlength('HRYZ', font=fonte(260)) / 2, 90), 'HRYZ', font=fonte(260), fill=(44, 32, 24)); d.text((600 - d.textlength('ANIMATION', font=fonte(110)) / 2, 440), 'ANIMATION', font=fonte(110), fill=(44, 32, 24)); a = np.asarray(i, np.float32) + rng.normal(0, 26, (720, 1200, 1)); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(T + 'capacho.webp', quality=88)
