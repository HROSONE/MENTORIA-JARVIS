"""Desenha as imagens usadas nos cenários (telas, papéis, calendário, pisos): python3 tex_cenas.py [nome ...]. Saem em blender/tex/ (fora do git)."""
import os, sys, math, random, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T = os.path.dirname(os.path.abspath(__file__)) + '/tex/'; os.makedirs(T, exist_ok=True); F = {}
def desenha(f): F[f.__name__] = f; return f
def fonte(px, n='serif'):
    P = dict(serif=['DejaVuSerif.ttf', 'LiberationSerif-Regular.ttf'], serifb=['DejaVuSerif-Bold.ttf', 'LiberationSerif-Bold.ttf'], mono=['DejaVuSansMono.ttf', 'LiberationMono-Regular.ttf'], sansb=['DejaVuSans-Bold.ttf', 'LiberationSans-Bold.ttf'], sans=['DejaVuSans.ttf', 'LiberationSans-Regular.ttf'])[n]
    for p in P:
        g = glob.glob('/usr/share/fonts/**/' + p, recursive=True)
        if g: return ImageFont.truetype(g[0], px)
    return ImageFont.load_default(px)
def ruido(w, h, e, s): r = np.random.default_rng(s); a = np.zeros((h, w)); k = e; am = 1
def papel(w, h, cor, s=1, forca=7):
    r = np.random.default_rng(s); a = np.zeros((h, w), np.float32)
    for e, m in ((240, 1.0), (60, .5), (12, .3), (2, .25)): b = Image.fromarray((r.random((h // e + 3, w // e + 3)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC); a += (np.asarray(b, np.float32) / 255 - .5) * m
    return Image.fromarray(np.clip(np.array(cor, np.float32) + a[..., None] * forca * np.array([1, 1.05, 1.25]), 0, 255).astype(np.uint8))
@desenha
def piso_lab():
    im = Image.new('RGB', (1024, 1024)); r = random.Random(4); d = ImageDraw.Draw(im)
    for i in range(2):
        for j in range(2):
            c = (176, 186, 184) if (i + j) % 2 else (92, 118, 126); d.rectangle((i * 512, j * 512, i * 512 + 511, j * 512 + 511), fill=c)
            for _ in range(900): x, y = i * 512 + r.random() * 512, j * 512 + r.random() * 512; k = r.uniform(-16, 16); l = r.uniform(3, 26); a = r.uniform(-.4, .4); d.line((x, y, x + l * math.cos(a), y + l * math.sin(a)), fill=tuple(int(v + k) for v in c), width=r.choice((1, 1, 2)))
            d.rectangle((i * 512, j * 512, i * 512 + 511, j * 512 + 511), outline=(70, 82, 84), width=2)
    im.save(T + 'piso_lab.jpg', quality=92)
@desenha
def radar():
    n = 1024; y, x = np.mgrid[0:n, 0:n]; r = np.hypot(x - n / 2, y - n / 2) / (n / 2); v = np.clip(1 - r, 0, 1) ** .7; im = np.zeros((n, n, 3), np.float32); im[..., 1] = 26 + 40 * v; im[..., 0] = 4 + 8 * v; im[..., 2] = 16 + 24 * v; im = Image.fromarray(im.astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    for k in range(1, 8): p = k * n // 8; d.line((p, 0, p, n), fill=(120, 255, 170, 26 if k != 4 else 60), width=2); d.line((0, p, n, p), fill=(120, 255, 170, 26 if k != 4 else 60), width=2)
    for k in (1, 2, 3): d.ellipse((n / 2 - k * 150, n / 2 - k * 150, n / 2 + k * 150, n / 2 + k * 150), outline=(120, 255, 170, 34), width=2)
    im.save(T + 'radar.jpg', quality=94)
def batimentos(n, bpm, px_s, s=1):
    """traço de coração (px por segundo) com frequência que muda: bpm = função do tempo em segundos"""
    y = np.zeros(n); t = .3; r = random.Random(s); x = np.arange(n) / px_s
    while t < n / px_s:
        k = 60 / bpm(t)
        for c, w, h in ((-.16, .030, .13), (-.03, .008, -.12), (0, .011, 1.0), (.032, .010, -.28), (.20, .045, .24)): y += h * np.exp(-((x - t - c * min(1, k / .7)) / w) ** 2) * r.uniform(.93, 1.07)
        t += k * r.uniform(.97, 1.03)
    return y + np.convolve(np.random.default_rng(s).normal(0, .03, n), np.ones(4) / 4, 'same')
@desenha
def papel_coracao():
    w, h = 8192, 512; im = papel(w, h, (236, 228, 206), 3); d = ImageDraw.Draw(im)
    for x in range(0, w, 32): d.line((x, 0, x, h), fill=(224, 170, 158) if x % 160 else (212, 138, 128), width=1 if x % 160 else 2)
    for y in range(0, h, 32): d.line((0, y, w, y), fill=(224, 170, 158) if y % 160 else (212, 138, 128), width=1 if y % 160 else 2)
    f = lambda t: 94 if t < 21 else 160 if t < 34 else 118; y = batimentos(w, f, 170); u = np.arange(w) / 170; amp = 120 + 55 * ((u > 21) & (u < 34)); des = np.where((u > 22) & (u < 27), 22 * np.sin(u * 9) * np.exp(-(u - 22) * .5), 0); P = [(i, 300 - y[i] * amp[i] + des[i]) for i in range(w)]; d.line(P, fill=(22, 26, 60), width=4, joint='curve')
    y2 = np.convolve(np.random.default_rng(5).normal(0, 1, w), np.ones(26) / 26, 'same') * (9 + 60 * np.exp(-np.clip(u - 21.3, 0, 99) * .35) * (u > 21.3)); d.line([(i, 440 + y2[i]) for i in range(w)], fill=(30, 34, 66), width=3); im.save(T + 'papel_coracao.jpg', quality=93); np.save(T + 'papel_coracao.npy', np.array([p[1] for p in P], np.float32))
@desenha
def papel_mapa():
    w, h = 1400, 1000; im = papel(w, h, (226, 214, 184), 8); d = ImageDraw.Draw(im); r = random.Random(2)
    for k in range(26): y = 120 + k * 30; d.line((90, y, 90 + r.uniform(.5, 1) * 1100, y), fill=(120, 110, 100), width=5)
    d.rectangle((60, 60, w - 60, h - 60), outline=(90, 84, 80), width=4); im.save(T + 'papel_mapa.jpg', quality=92)
@desenha
def papel_parede():
    n = 1024; im = papel(n, n, (196, 200, 168), 21, 5); d = ImageDraw.Draw(im, 'RGBA'); r = random.Random(6)
    for x in range(0, n, 128): d.rectangle((x, 0, x + 60, n), fill=(150, 168, 132, 60)); d.line((x + 62, 0, x + 62, n), fill=(116, 132, 96, 120), width=3)
    def ramo(cx, cy, e):
        for a in np.linspace(-1.0, 1.0, 7):
            x, y = cx + math.sin(a * 1.5) * 34 * e, cy - math.cos(a * 1.1) * 60 * e; d.line((cx, cy + 34 * e, x, y), fill=(84, 104, 66, 220), width=3); d.ellipse((x - 9 * e, y - 17 * e, x + 9 * e, y + 17 * e), fill=(98, 126, 78, 235))
        for k in range(5): t = k * 1.2566; d.ellipse((cx + 13 * math.cos(t) - 10, cy + 13 * math.sin(t) - 10, cx + 13 * math.cos(t) + 10, cy + 13 * math.sin(t) + 10), fill=(198, 128, 104, 240))
        d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=(232, 204, 130, 255))
    for i in range(4):
        for j in range(4): ramo(128 + i * 256, 100 + j * 256 + (128 if i % 2 else 0), 1.0)
    im.save(T + 'papel_parede.jpg', quality=92)
@desenha
def quadro_dias():
    w, h = 1200, 860; im = papel(w, h, (236, 228, 206), 31, 6); d = ImageDraw.Draw(im); d.text((w / 2, 88), '11 DIAS SEM DORMIR', font=fonte(82, 'serifb'), fill=(48, 44, 52), anchor='mm'); d.line((90, 146, w - 90, 146), fill=(150, 60, 46), width=6); d.text((w / 2, 806), 'FEIRA DE CIÊNCIAS', font=fonte(40, 'serif'), fill=(90, 80, 74), anchor='mm')
    for k in range(11):
        x, y = CASA(k); d.rectangle((x - 78, y - 78, x + 78, y + 78), outline=(60, 56, 62), width=5); d.text((x - 58, y - 56), str(k + 1), font=fonte(34, 'serifb'), fill=(110, 98, 88), anchor='mm')
    im.save(T + 'quadro_dias.jpg', quality=93)
def CASA(k): l = k // 6; n = 6 if l == 0 else 5; return 600 + (k % 6 - (n - 1) / 2) * 176, 280 + l * 210
@desenha
def tv_desenho():
    """o que passa na TV (desenho próprio): boneco azul-claro acenando, em preto e branco, com linhas de varredura; e a mesma imagem dobrada"""
    w, h = 960, 720; Y, X = np.mgrid[0:h, 0:w]
    def cena(k):
        im = Image.new('L', (w, h), 176); d = ImageDraw.Draw(im); d.rectangle((0, 500, w, h), fill=112); d.ellipse((690, 60, 830, 200), fill=232); [d.ellipse((x, 90 + (x * 7) % 60, x + 190, 160 + (x * 7) % 60), fill=214) for x in (60, 330)]; d.polygon([(120, 500), (120, 330), (230, 250), (340, 330), (340, 500)], fill=88); d.rectangle((200, 400, 262, 500), fill=44)
        cx = 560; d.ellipse((cx - 80, 220, cx + 80, 380), fill=236, outline=30, width=7); d.ellipse((cx - 40, 270, cx - 18, 304), fill=20); d.ellipse((cx + 18, 270, cx + 40, 304), fill=20); d.arc((cx - 42, 290, cx + 42, 354), 20, 160, fill=20, width=8); d.rounded_rectangle((cx - 60, 380, cx + 60, 540), 26, fill=70, outline=20, width=6); a = -.9 + .5 * k; d.line((cx + 56, 410, cx + 56 + 120 * math.cos(a), 410 + 120 * math.sin(a)), fill=70, width=30); d.line((cx - 56, 410, cx - 118, 500), fill=70, width=30); d.line((cx - 28, 540, cx - 34, 630), fill=50, width=30); d.line((cx + 28, 540, cx + 34, 630), fill=50, width=30); return im
    for k in range(4):
        b = cena((0, 1, 2, 1)[k] / 2)
        for nome, desl, bl in (('n', 0, 1.2), ('d', 46, 7)):
            A = np.asarray(b.filter(ImageFilter.GaussianBlur(bl)), np.float32); A = (A * .55 + np.roll(A, desl, 1) * .45) if desl else A; A = A * (.90 + .10 * np.sin(Y * math.pi / 2.0)) + np.random.default_rng(k).normal(0, 9, A.shape); v = 1 - .35 * (((X - w / 2) / (w / 2)) ** 2 + ((Y - h / 2) / (h / 2)) ** 2) / 2; A = (A * v).clip(0, 255); Image.fromarray(np.stack([A * .88, A * .97, A], 2).astype(np.uint8)).save(T + f'tv_{nome}{k}.jpg', quality=90)
@desenha
def fotos_velhas():
    for f in glob.glob(T + 'fonte_foto_*.png'):
        im = Image.open(f).convert('L'); g = np.asarray(im, np.float32); g = 26 + g * .84; g += np.random.default_rng(1).normal(0, 7, g.shape); A = np.stack([g * 1.03, g * .97, g * .84], 2).clip(0, 255); Image.fromarray(A.astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)).save(f.replace('fonte_foto_', 'foto_').replace('.png', '.jpg'), quality=93)
if __name__ == '__main__':
    for n in (sys.argv[1:] or F): F[n](); print(n)
