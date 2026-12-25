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
@desenha
def trilha():
    """vista reta tirada do panorama rainforest_trail (Poly Haven, CC0): o caminho no meio da floresta. Precisa de OpenCV"""
    import cv2
    h = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../biblioteca3d/polyhaven/hdri/rainforest_trail_4k.hdr'), cv2.IMREAD_ANYDEPTH | cv2.IMREAD_COLOR); H, W = h.shape[:2]; w, a = 2048, 1365; f = w / 2 / math.tan(math.radians(43)); X, Y = np.meshgrid(np.arange(w) - w / 2, np.arange(a) - a / 2); ab = math.radians(9); d = np.stack([X / f, -Y / f, np.ones_like(X, float)], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True); y = d[..., 1] * math.cos(ab) - d[..., 2] * math.sin(ab); z = d[..., 1] * math.sin(ab) + d[..., 2] * math.cos(ab)
    u = (.865 + np.arctan2(d[..., 0], z) / (2 * math.pi)) % 1; v = .5 - np.arcsin(y.clip(-1, 1)) / math.pi; r = cv2.remap(h, (u * W).astype(np.float32), (v * H).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); r = r / np.percentile(r, 72) * .40; r = r * (1 + r / 9) / (1 + r); r = 1.28 * r ** 1.22 * np.array([.80, 1.04, .98]); cv2.imwrite(T + 'trilha.jpg', (255 * r.clip(0, 1) ** (1 / 2.2)).astype(np.uint8), [1, 92])
@desenha
def placa_hryz():
    im = Image.new('RGB', (420, 90), (20, 21, 23)); d = ImageDraw.Draw(im); d.text((210, 45), 'HRYZ', font=fonte(62, 'sansb'), fill=(214, 216, 214), anchor='mm'); im.save(T + 'placa_hryz.png')
def _ruido(h, w, esc, seed):
    g = np.random.default_rng(seed).random((max(2, h // esc), max(2, w // esc))).astype(np.float32); g = np.pad(g, ((0, 1), (0, 1)), 'wrap'); return np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC))
@desenha
def asfalto():
    n = 1024; r = np.random.default_rng(3); g = 58 + 26 * (_ruido(n, n, 128, 1) - .5) + 20 * (_ruido(n, n, 24, 2) - .5) + r.normal(0, 11, (n, n)) + 60 * (r.random((n, n)) > .992); im = np.stack([g, g * 1.01, g * 1.05], 2).clip(8, 200).astype(np.uint8); im = Image.fromarray(im).filter(ImageFilter.GaussianBlur(.7)); im.save(T + 'asfalto.jpg', quality=92)
@desenha
def calcada():
    n = 1024; r = np.random.default_rng(8); g = 142 + 30 * (_ruido(n, n, 90, 4) - .5) + 18 * (_ruido(n, n, 12, 5) - .5) + r.normal(0, 6, (n, n)); im = Image.fromarray(np.stack([g, g * .985, g * .95], 2).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); [d.line(l, fill=(74, 72, 70), width=9) for l in ((0, 4, n, 4), (4, 0, 4, n))]; d.line([(610, 0), (640, 210), (590, 380), (660, 600), (630, 800), (690, 1023)], fill=(92, 90, 86), width=3); im.filter(ImageFilter.GaussianBlur(.8)).save(T + 'calcada.jpg', quality=92)
@desenha
def tijolo():
    n = 1024; r = np.random.default_rng(12); im = Image.new('RGB', (n, n), (120, 112, 102)); d = ImageDraw.Draw(im)
    for j in range(16):
        for i in range(-1, 5): c = r.normal(0, 12); x = i * 256 + (128 if j % 2 else 0); d.rounded_rectangle((x + 5, j * 64 + 5, x + 251, j * 64 + 59), 5, fill=tuple(int(max(0, min(255, v + c + r.normal(0, 4)))) for v in (142, 84, 68)))
    A = np.asarray(im, np.float32) * (.86 + .28 * _ruido(n, n, 16, 6))[..., None] + r.normal(0, 5, (n, n, 1)); Image.fromarray(A.clip(0, 255).astype(np.uint8)).save(T + 'tijolo.jpg', quality=92)
@desenha
def torcida():
    """arquibancada cheia à noite: milhares de cabecinhas e camisas, com flashes"""
    w, h = 4096, 1024; r = np.random.default_rng(7); im = Image.new('RGB', (w, h), (10, 12, 18)); d = ImageDraw.Draw(im); C = [(214, 176, 34), (226, 196, 60), (40, 120, 60), (210, 210, 206), (60, 90, 160), (170, 50, 46), (90, 84, 80)]
    for l in range(15):
        y = 40 + l * 66; e = .62 + .38 * l / 14
        for x in range(0, w, 58):
            if r.random() < .05: continue
            q = x + r.uniform(-14, 14); z = y + r.uniform(-12, 12); k = e * r.uniform(.6, 1.05); c = C[r.choice(7, p=[.32, .20, .16, .14, .06, .05, .07])]; f = lambda v: tuple(int(a * k) for a in v); pe = f((190, 142, 110) if r.random() < .55 else (112, 76, 56))
            if r.random() < .28: d.line((q - 20, z + 34, q - 30, z - 26), fill=pe, width=9); d.line((q + 20, z + 34, q + 30, z - 26), fill=pe, width=9)
            d.rounded_rectangle((q - 27, z + 18, q + 27, z + 92), 14, fill=f(c)); d.ellipse((q - 14, z - 18, q + 14, z + 20), fill=pe); d.chord((q - 15, z - 21, q + 15, z + 13), 180, 360, fill=f((44, 32, 26)))
    for _ in range(26): x, y = r.uniform(0, w), r.uniform(40, h - 60); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 255, 255))
    im.save(T + 'torcida.jpg', quality=92)
@desenha
def gramado():
    n = 1024; r = np.random.default_rng(9); g = .72 + .3 * _ruido(n, n, 60, 1) + .5 * (_ruido(n, n, 5, 2) - .5) + r.normal(0, .10, (n, n)); fx = np.where((np.arange(n) // 512) % 2 == 0, 1.10, .84)[None, :]; A = np.array([58, 122, 44], np.float32) * (g * fx)[..., None]; Image.fromarray(A.clip(0, 255).astype(np.uint8)).save(T + 'gramado.jpg', quality=92)
@desenha
def camisa10():
    """a camiseta dele pintada de amarelo com gola e barras verdes e o 10 nas costas (frente à esquerda da textura, costas à direita)"""
    A = np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../three/ator/camiseta.webp')).convert('RGB'), np.float32); lum = A[..., 0] / 176; bra = (A[..., 1] > 90)[..., None]; lum = np.where(bra[..., 0], 1, lum).clip(0, 1.25); fora = A.sum(2) < 30; n = A.shape[0]; e = n / 700; lum[int(255 * e):int(306 * e), int(134 * e):int(216 * e)] = 1; am, ve = np.array([238, 188, 22], np.float32), np.array([22, 110, 58], np.float32); m = Image.new('L', (n, n), 0); d = ImageDraw.Draw(m)
    for ox in (0, 350): d.polygon([(int((ox + x) * e), int(y * e)) for x, y in ((-6, 352), (48, 430), (56, 414), (6, 338))], fill=255); d.polygon([(int((ox + x) * e), int(y * e)) for x, y in ((356, 352), (302, 430), (294, 414), (344, 338))], fill=255)
    d.arc([int(v * e) for v in (131, 60, 219, 178)], 0, 180, fill=255, width=int(13 * e)); d.rectangle([int(v * e) for v in (480, 80, 575, 113)], fill=255)
    def letras(t, f, cx, cy, sx): q = Image.new('L', (1400, 900), 0); ImageDraw.Draw(q).text((700, 450), t, font=fonte(f, 'sansb'), fill=255, anchor='mm'); q = q.crop(q.getbbox()); q = q.resize((max(1, int(q.width * sx * e)), max(1, int(q.height * e)))); m.paste(255, (int(cx * e - q.width / 2), int(cy * e - q.height / 2)), q)
    letras('HRYZ', 46, 175, 281, .62); letras('10', 190, 525, 300, .66); k = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255; O = (am * (1 - k) + ve * k) * lum[..., None]; O[fora] = am * .8; Image.fromarray(O.clip(0, 255).astype(np.uint8)).save(T + 'camisa10.png')
def _colunas(d, x, y, w, h, r, cor=(70, 64, 60)):
    while h > 0: d.line((x, y, x + w * (1 if h > 24 else .6) - r.uniform(0, 8), y), fill=cor, width=5); y += 15; h -= 15
@desenha
def revista():
    """páginas da revista antiga: esquerda (texto), direita (a foto do estudante), capa e verso"""
    r = random.Random(4); w, h = 1050, 1400; ft = Image.open(T + 'foto_c2.jpg')
    def pg(n, faz): im = papel(w, h, (232, 220, 192), n, 6); d = ImageDraw.Draw(im); faz(im, d); im.save(T + f'rev_{n}.jpg', quality=93)
    def dir_(im, d): d.text((60, 50), 'CIÊNCIA', font=fonte(40, 'sansb'), fill=(170, 46, 34)); d.text((990, 50), '1964', font=fonte(40, 'serif'), fill=(60, 54, 50), anchor='ra'); d.text((60, 110), '11 dias acordado', font=fonte(98, 'serifb'), fill=(36, 32, 34)); q = ft.resize((930, 523)); im.paste(q, (60, 262)); d.rectangle((60, 262, 990, 785), outline=(60, 54, 50), width=3); d.text((60, 798), 'O estudante marca cada dia no quadro.', font=fonte(27, 'serif'), fill=(96, 86, 80)); [_colunas(d, 60 + k * 318, 870, 288, 450, r) for k in range(3)]
    def esq(im, d): d.text((60, 60), 'Feira de ciências', font=fonte(80, 'serifb'), fill=(36, 32, 34)); [_colunas(d, 60 + k * 318, 200, 288, 500 if k else 1100, r) for k in range(3)]; d.rectangle((378, 740, 990, 1300), fill=(196, 172, 128)); d.ellipse((560, 860, 810, 1110), outline=(70, 58, 46), width=10); d.line((685, 985, 685, 890), fill=(70, 58, 46), width=9); d.line((685, 985, 750, 1015), fill=(70, 58, 46), width=9)
    def mei(im, d): d.rectangle((60, 60, 990, 620), fill=(118, 146, 150)); [d.ellipse((x, 200 + 40 * (x % 3), x + 150, 350 + 40 * (x % 3)), outline=(232, 220, 192), width=8) for x in (140, 380, 640)]; d.text((60, 660), 'O sono', font=fonte(90, 'serifb'), fill=(36, 32, 34)); [_colunas(d, 60 + k * 318, 800, 288, 500, r) for k in range(3)]
    def cap(im, d): d.rectangle((0, 0, w, h), fill=(176, 54, 40)); d.text((w / 2, 170), 'HRYZ', font=fonte(270, 'serifb'), fill=(240, 226, 196), anchor='mm'); d.rectangle((90, 340, 960, 1250), fill=(232, 216, 180)); d.ellipse((300, 560, 750, 1010), fill=(40, 52, 78)); d.ellipse((380, 520, 810, 950), fill=(232, 216, 180)); d.text((w / 2, 1140), 'O QUE É O SONO?', font=fonte(64, 'sansb'), fill=(40, 52, 78), anchor='mm')
    for n, f in (('1', esq), ('2', dir_), ('3', mei), ('4', cap)): globals()['_seed'] = n; im = None; pg(int(n), f)
if __name__ == '__main__':
    for n in (sys.argv[1:] or F): F[n](); print(n)
