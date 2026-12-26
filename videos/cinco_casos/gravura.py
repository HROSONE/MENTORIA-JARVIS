# Gravura antiga (traço de metal em papel) a partir de uma imagem nossa: python3 gravura.py <entrada.jpg> <saida.jpg> "TEXTO"
import sys, numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageDraw, ImageFont
a = Image.open(sys.argv[1]).convert('L'); W, H = 2304, 1296
a = ImageOps.fit(a, (1960, 1000), Image.LANCZOS); a = ImageOps.autocontrast(a.filter(ImageFilter.GaussianBlur(1.2)), cutoff=1); g = np.asarray(a, np.float32) / 255; g = g ** 0.80
y, x = np.mgrid[0:g.shape[0], 0:g.shape[1]].astype(np.float32); gx = np.asarray(a.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
def tr(ang, passo, curva): u = x * np.cos(ang) + y * np.sin(ang) + curva * gx * 22; return 0.5 + 0.5 * np.cos(2 * np.pi * u / passo)
L = np.zeros_like(g)                                    # linha engrossa onde é escuro; no escuro de verdade, cruza
for ang, lim, p in ((1.35, .92, 7.5), (0.55, .52, 8.0), (2.2, .28, 7.0)): L = np.maximum(L, np.clip((np.clip((lim - g) / lim, 0, 1) * 1.15 - (1 - tr(ang, p, 1))) * 5, 0, 1))
e = np.asarray(a.filter(ImageFilter.FIND_EDGES), np.float32) / 255; L = np.maximum(L, np.clip(e * 2.2 - .35, 0, 1))
r = np.random.default_rng(3); pap = np.asarray(Image.fromarray((r.random((82, 145)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
P = np.array([232, 214, 176], np.float32) * (0.90 + 0.12 * pap[..., None]); T = np.array([44, 30, 18], np.float32); o = P.copy(); ox, oy = (W - 1960) // 2, 90
o[oy:oy + 1000, ox:ox + 1960] = o[oy:oy + 1000, ox:ox + 1960] * (1 - .92 * L[..., None]) + T * .92 * L[..., None]
im = Image.fromarray(o.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im); d.rectangle((ox - 10, oy - 10, ox + 1970, oy + 1010), outline=(44, 30, 18), width=6)
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 58); d.text((W / 2, 1172), sys.argv[3], font=f, fill=(44, 30, 18), anchor='mm'); im.save(sys.argv[2], quality=92)
