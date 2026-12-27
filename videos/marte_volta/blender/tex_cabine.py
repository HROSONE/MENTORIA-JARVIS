"""Texturas da cabine: painéis, colcha (normal), telas do painel, etiquetas, marcas do traje e a Terra da janela."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = os.path.dirname(os.path.abspath(__file__)); T = A + '/tex/'; F = A + '/../../biblioteca3d/fontes/'; rng = np.random.default_rng(5); Image.MAX_IMAGE_PIXELS = None
def fonte(t, n='Anton'):
    import glob
    c = [f for f in glob.glob(F + '**/*.ttf', recursive=True) if n.lower() in os.path.basename(f).lower()] or glob.glob(F + '**/*.ttf', recursive=True); return ImageFont.truetype(c[0], t)
def salva(i, n, q=90): i.save(T + n + '.webp', quality=q)
def ruido(w, h, e): return np.asarray(Image.fromarray((rng.random((max(2, h // e), max(2, w // e))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255 - .5
def suja(i, f=10):
    a = np.asarray(i.convert('RGB'), np.float32); h, w = a.shape[:2]; n = ruido(w, h, 90) * .9 + ruido(w, h, 24) * .5 + ruido(w, h, 3) * .35; return Image.fromarray(np.clip(a + n[..., None] * f, 0, 255).astype(np.uint8))
def painel(k, cor=(226, 228, 226)):
    i = Image.new('RGB', (1024, 1024), cor); d = ImageDraw.Draw(i); e = tuple(int(c * .80) for c in cor); d.rounded_rectangle((60, 60, 964, 964), 40, outline=e, width=7); d.rounded_rectangle((67, 67, 971, 971), 40, outline=tuple(min(255, int(c * 1.05)) for c in cor), width=3)
    for x in (30, 512, 994):
        for y in (30, 512, 994):
            if x != 512 or y != 512: d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(168, 172, 176), outline=(110, 114, 120), width=3); d.line((x - 7, y - 7, x + 7, y + 7), fill=(80, 84, 90), width=4)
    f, g = fonte(46, 'Anton'), fonte(64, 'BarlowCondensed-Bold')
    if k == 0: d.text((120, 120), 'ÁGUA', font=f, fill=(27, 90, 160)); d.text((120, 184), 'ARMÁRIO 04', font=g, fill=(90, 96, 104)); [d.rounded_rectangle((120, 420 + 110 * j, 904, 490 + 110 * j), 30, fill=e) for j in range(4)]
    if k == 1: d.text((120, 120), 'COMIDA', font=f, fill=(200, 84, 30)); d.text((120, 184), 'ARMÁRIO 07', font=g, fill=(90, 96, 104)); d.rectangle((60, 880, 964, 900), fill=(230, 120, 40)); d.rounded_rectangle((400, 480, 624, 560), 26, fill=(60, 66, 76))
    if k == 2: d.text((120, 120), 'AR', font=f, fill=(27, 90, 160)); d.text((190, 136), 'NÃO TAMPAR', font=g, fill=(90, 96, 104)); [d.ellipse((150 + 76 * a, 300 + 76 * b, 190 + 76 * a, 340 + 76 * b), fill=(52, 58, 66)) for a in range(10) for b in range(8)]
    if k == 3: d.line((60, 512, 964, 512), fill=e, width=8); d.text((120, 820), 'HRYZ ANIMATION', font=fonte(74), fill=(18, 40, 63))
    return suja(i)
for k in range(4): salva(painel(k), f'cab_painel{k}')
salva(suja(Image.new('RGB', (512, 512), (118, 168, 200)), 16), 'cab_azul')
# colcha: almofada em losangos (normal)
n = 1024; y, x = np.mgrid[0:n, 0:n] / n; u, v = (x + y) * 4, (x - y) * 4; h = np.abs(np.sin(np.pi * u) * np.sin(np.pi * v)) ** .45; b = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)); h *= np.clip(b / .04, 0, 1) ** .5
gx, gy = np.gradient(h, axis=1) * 34, np.gradient(h, axis=0) * 34; nn = np.stack([-gx, gy, np.ones_like(h)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)).save(T + 'cab_colcha_n.webp', quality=92)
# telas
def tela(k):
    i = Image.new('RGB', (1280, 800), (6, 16, 30)); d = ImageDraw.Draw(i); az, la, br, ve = (70, 180, 255), (255, 140, 50), (225, 240, 250), (90, 230, 150)
    for a in range(0, 1280, 80): d.line((a, 0, a, 800), fill=(12, 30, 50), width=2)
    for a in range(0, 800, 80): d.line((0, a, 1280, a), fill=(12, 30, 50), width=2)
    f, g = fonte(66), fonte(64, 'BarlowCondensed-Bold')
    if k == 0:
        d.text((40, 24), 'TERRA → MARTE', font=f, fill=br); c = (640, 460); d.ellipse((c[0] - 34, c[1] - 34, c[0] + 34, c[1] + 34), fill=(255, 200, 80))
        for r, co in ((180, az), (300, la)): d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), outline=co, width=4)
        P = [(c[0] + (240 - 60 * math.cos(a)) * math.cos(a + 2.6), c[1] - (240 - 60 * math.cos(a)) * math.sin(a + 2.6)) for a in np.linspace(0, math.pi, 60)]; d.line(P, fill=br, width=7); d.ellipse((P[0][0] - 18, P[0][1] - 18, P[0][0] + 18, P[0][1] + 18), fill=az); d.ellipse((P[-1][0] - 14, P[-1][1] - 14, P[-1][0] + 14, P[-1][1] + 14), fill=la)
    if k == 1:
        d.text((40, 24), 'MOTOR', font=f, fill=br)
        for j in range(4): d.rounded_rectangle((90 + 290 * j, 170, 290 + 290 * j, 640), 20, outline=az, width=5); q = .86 - .07 * (j % 2); d.rounded_rectangle((102 + 290 * j, 640 - 458 * q, 278 + 290 * j, 628), 14, fill=la); d.text((120 + 290 * j, 670), f'{int(q * 100)}%', font=g, fill=br)
    if k == 2:
        d.text((640, 300), 'HRYZ', font=fonte(300), fill=br, anchor='mm'); d.text((640, 540), 'A N I M A T I O N', font=fonte(84), fill=az, anchor='mm'); d.rectangle((240, 640, 1040, 652), fill=la)
    if k == 3:
        d.text((40, 24), 'CABINE', font=f, fill=br)
        for j, (t_, v_) in enumerate((('AR', '100%'), ('PRESSÃO', 'OK'), ('ÁGUA', 'OK'), ('MALA', 'SOLTA!'))): d.text((90, 180 + 140 * j), t_, font=g, fill=az); d.text((700, 180 + 140 * j), v_, font=g, fill=la if j == 3 else ve)
    return i
for k in range(4): salva(tela(k), f'cab_tela{k}', 92)
# teclado do painel
i = Image.new('RGB', (1536, 512), (44, 50, 60)); d = ImageDraw.Draw(i)
for a in range(16):
    for b in range(5):
        x0, y0 = 40 + a * 92, 36 + b * 92; c = [(196, 200, 204), (120, 126, 136), (230, 130, 50), (70, 160, 220), (90, 200, 130)][int(rng.choice(5, p=[.45, .35, .07, .08, .05]))]; d.rounded_rectangle((x0, y0, x0 + 68, y0 + 62), 12, fill=c, outline=(20, 24, 30), width=4)
salva(suja(i, 6), 'cab_teclas')
# marcas do traje
def marca(w, h, f): i = Image.new('RGB', (w, h), (233, 232, 228)); f(ImageDraw.Draw(i)); return i
def peito(d): d.text((275, 150), 'HRYZ', font=fonte(190), fill=(18, 40, 63), anchor='mm'); d.text((720, 155), 'ANIMATION', font=fonte(96), fill=(18, 40, 63), anchor='mm'); d.rectangle((0, 262, 1024, 295), fill=(27, 115, 196))
salva(marca(1024, 295, peito), 'cab_marca_peito', 94)
# a Terra vista da janela: globo grande com ar azul, nuvens e luz do Sol, contra o preto
M = A + '/../midia/'
if os.path.exists(M + 'terra_cor.jpg'):
    W, H = 2048, 1280; lin = lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); cor, nuv, mar = [np.asarray(Image.open(M + f'terra_{k}.jpg').convert('RGB').resize((8192, 4096), Image.LANCZOS), np.float32) / 255 for k in ('cor', 'nuvens', 'mar')]
    px, py = np.meshgrid((np.arange(W) + .5) / H - W / H / 2, .5 - (np.arange(H) + .5) / H); R = 1.02; cx, cy = .30, -.80; X, Y = (px - cx) / R, (py - cy) / R; r2 = X * X + Y * Y; z = np.sqrt(np.clip(1 - r2, 0, 1)); N = np.stack([X, Y, z], -1); la, lo = math.radians(-4), math.radians(-52)
    a = math.radians(38); Y2, Z2 = Y * math.cos(a) - z * math.sin(a), Y * math.sin(a) + z * math.cos(a); lat = np.arcsin(np.clip(Y2 * math.cos(la) + Z2 * math.sin(la), -1, 1)); lon = np.arctan2(X, Z2 * math.cos(la) - Y2 * math.sin(la)) + lo
    ui, vi = ((lon / 2 / math.pi + .5) * 8192).astype(int) % 8192, np.clip(((.5 - lat / math.pi) * 4096).astype(int), 0, 4095); c = lin(cor[vi, ui]) * 1.15 + mar[vi, ui] * np.array([.004, .018, .05]); nu = np.clip((nuv[vi, ui] - .16) / .72, 0, 1); c = c * (1 - nu) + .86 * nu
    s = np.array([-.55, .62, .56]); s /= np.linalg.norm(s); dif = np.clip((N @ s + .06) / 1.06, 0, 1)[..., None]; bor = (1 - z)[..., None] ** 2.2; im = (c * dif * 1.5 + np.array([.10, .26, .66]) * bor * dif * 1.5) * (r2 < 1)[..., None]
    fora = np.clip(np.sqrt(r2) - 1, 0, 1); ar = np.exp(-fora / .010)[..., None] * (r2 >= 1)[..., None] * np.clip(((np.stack([X, Y, 0 * X], -1) @ s) + .25), 0, 1)[..., None]; im += ar * np.array([.16, .42, 1.0]) * .9
    st = np.zeros((H, W)); ys, xs = rng.integers(0, H, 900), rng.integers(0, W, 900); st[ys, xs] = rng.random(900) ** 5; st = np.asarray(Image.fromarray((st * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)), np.float32) / 90; im += (st * (r2 > 1.03))[..., None]
    im = np.clip(im, 0, 1); Image.fromarray((np.where(im < .0031308, im * 12.92, 1.055 * im ** (1 / 2.4) - .055) * 255).astype(np.uint8)).save(T + 'cab_terra.webp', quality=93)
