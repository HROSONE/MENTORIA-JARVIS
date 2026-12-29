#!/usr/bin/env python3
"""Texturas da cozinha: python3 faz_texturas.py -> blender/tex/*.webp (azulejo + relevo, quartzo, relógio, timer, ímãs, rótulos)"""
import numpy as np, os, glob, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AQ = os.path.dirname(os.path.abspath(__file__)); T = AQ + '/blender/tex/'; os.makedirs(T, exist_ok=True); FO = glob.glob(AQ + '/../biblioteca3d/fontes/**/*.ttf', recursive=True); R = np.random.default_rng(7)
def fonte(n, t): return ImageFont.truetype(next(f for f in FO if n.lower() in os.path.basename(f).lower()), t)
def salva(a, n, q=92): (a if isinstance(a, Image.Image) else Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))).convert('RGB').save(T + n + '.webp', quality=q)
def ruido(h, w, c, oit=4):
    s = np.zeros((h, w), np.float32)
    for o in range(oit): n = max(2, c * 2 ** o); g = R.random((n, n)).astype(np.float32); g = np.pad(g, ((0, 1), (0, 1)), 'wrap'); s += np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC)) / 2 ** o
    return (s - s.min()) / (s.max() - s.min())
def azulejo():
    """tijolinho 20 x 6,5 cm feito à mão: cada peça num azul, um pouco torta (relevo próprio), rejunte claro. A folha tem 80 x 78 cm e repete"""
    W, H = 2048, 1996; nx, ny = 4, 12; lw, lh = W / nx, H / ny; cor = np.zeros((H, W, 3), np.float32); alt = np.zeros((H, W), np.float32); nor = np.zeros((H, W, 3), np.float32); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); tons = np.array([[186, 204, 210], [206, 217, 219], [174, 195, 203], [220, 227, 226], [197, 211, 215], [164, 187, 197], [228, 231, 228]], np.float32); on = ruido(H, W, 9, 4)
    for j in range(ny):
        for i in range(-1, nx + 1):
            x0 = (i + .5 * (j % 2)) * lw; y0 = j * lh; a, b = int(max(0, x0)), int(min(W, x0 + lw))
            if a >= b: continue
            k = (j * 7 + (i % nx) * 3 + (j * (i % nx)) % 5) % 7; g = np.random.default_rng(j * 31 + (i % nx)); s = np.s_[int(y0):int(y0 + lh), a:b]; X, Y = xx[s] - x0, yy[s] - y0; d = np.minimum(np.minimum(X, lw - X), np.minimum(Y, lh - Y)) - 4.5; tz = 1 / (1 + np.exp(-(d - 3) / 1.6)); fio = np.clip(1 - d / 16, 0, 1) ** 2
            c = tons[k] * (.97 + .06 * g.random()) * (1 + .10 * (on[s] - .5))[..., None] * (1 + .05 * fio[..., None]); cor[s] = c * tz[..., None] + (np.array([188, 183, 173]) * (.9 + .16 * on[s][..., None])) * (1 - tz[..., None]); alt[s] = tz * 7 - fio * 2.0 + g.normal(0, .010) * X + g.normal(0, .022) * Y + 3.2 * on[s]
    gy, gx = np.gradient(alt); n = np.stack([-gx * .55, gy * .55, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); salva(cor, 'azulejo'); Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8)).save(T + 'azulejo_n.webp', quality=95)
def quartzo():
    N = 2048; a = ruido(N, N, 3, 6); b = ruido(N, N, 5, 6); v = np.exp(-np.abs(a - .5 - .12 * (b - .5)) / .010) * np.clip(ruido(N, N, 2, 3) * 1.6 - .5, 0, 1); f = ruido(N, N, 200, 2); c = np.array([226, 222, 214]) * (.975 + .035 * f)[..., None]; c = c * (1 - .26 * v[..., None]) + np.array([128, 120, 108]) * .26 * v[..., None] - 6 * (b[..., None] - .5); salva(c, 'quartzo')
def relogio():
    N = 1024; i = Image.new('RGB', (N, N), (247, 246, 240)); d = ImageDraw.Draw(i); az = (24, 74, 112)
    for k in range(60):
        a = k * math.pi / 30; r0, r1 = (446, 480) if k % 5 else (424, 480); d.line([(512 + math.sin(a) * r0, 512 - math.cos(a) * r0), (512 + math.sin(a) * r1, 512 - math.cos(a) * r1)], fill=az, width=5 if k % 5 else 12)
    f = fonte('BarlowCondensed-Bold', 128) if any('BarlowCondensed-Bold' in x for x in FO) else fonte('Anton', 104)
    for k in range(1, 13): a = k * math.pi / 6; d.text((512 + math.sin(a) * 356, 512 - math.cos(a) * 356), str(k), font=f, fill=(30, 40, 52), anchor='mm')
    d.text((690, 474), 'HRYZ', font=fonte('Anton', 74), fill=(44, 140, 190), anchor='mm'); d.text((690, 533), 'ANIMATION', font=fonte('Anton', 30), fill=(44, 140, 190), anchor='mm'); salva(i, 'relogio', 95)
def timer():
    """faixa que dá a volta no timer (0 a 60) e o visor da frente"""
    W, H = 2048, 200; i = Image.new('RGB', (W, H), (250, 250, 247)); d = ImageDraw.Draw(i); f = fonte('Anton', 92)
    for k in range(60):
        x = (1 - k / 60) * W % W; d.line([(x, 0), (x, 44 if k % 5 else 72)], fill=(24, 60, 90), width=5 if k % 5 else 10)
        if k % 5 == 0: [d.text((x + s, 128), str(k), font=f, fill=(24, 60, 90) if k else (214, 60, 44), anchor='mm') for s in (-W, 0, W)]
    salva(i, 'timer_faixa', 95); i = Image.new('RGB', (512, 256), (70, 164, 206)); d = ImageDraw.Draw(i); d.text((256, 112), 'HRYZ', font=fonte('Anton', 130), fill=(255, 255, 255), anchor='mm'); d.text((256, 212), 'ANIMATION', font=fonte('Anton', 44), fill=(255, 255, 255), anchor='mm'); salva(i, 'marca_az', 95)
def imas():
    """5 ímãs redondos de geladeira: verso igual (interrogação) e frente com o desenho do erro"""
    N = 640; bg = [(238, 170, 60), (70, 150, 206), (222, 92, 74), (110, 176, 110), (54, 52, 60)]; br = (252, 250, 244); esc = (40, 44, 54)
    def base(c): i = Image.new('RGB', (N, N), c); d = ImageDraw.Draw(i); d.ellipse((26, 26, N - 26, N - 26), outline=br, width=14); return i, d
    i, d = base((92, 172, 210)); d.text((320, 300), '?', font=fonte('Anton', 380), fill=br, anchor='mm'); d.text((320, 540), 'HRYZ', font=fonte('Anton', 60), fill=br, anchor='mm'); salva(i, 'ima_verso', 95)
    def xicara(d, x, y, k, c): d.polygon([(x - 95 * k, y - 80 * k), (x + 95 * k, y - 80 * k), (x + 70 * k, y + 80 * k), (x - 70 * k, y + 80 * k)], fill=c); d.arc((x + 60 * k, y - 60 * k, x + 150 * k, y + 40 * k), -90, 110, fill=c, width=int(22 * k))
    def panela(d, x, y, k, c): d.rounded_rectangle((x - 150 * k, y - 60 * k, x + 150 * k, y + 90 * k), int(26 * k), fill=c); [d.rounded_rectangle((x + s * 150 * k - 36 * k, y - 36 * k, x + s * 150 * k + 36 * k, y - 8 * k), int(12 * k), fill=c) for s in (-1, 1)]
    for n, c in enumerate(bg):
        i, d = base(c)
        if n == 0: d.ellipse((150, 215, 490, 425), fill=br); d.ellipse((245, 245, 395, 395), fill=(66, 140, 190)); d.ellipse((286, 286, 354, 354), fill=esc); xicara(d, 470, 470, .72, br); d.line((420, 540, 560, 410), fill=(222, 60, 44), width=26)
        if n == 1: panela(d, 320, 410, 1.0, br); d.polygon([(320, 130), (262, 250), (378, 250)], fill=br); d.ellipse((255, 205, 385, 330), fill=br); d.text((490, 210), '!', font=fonte('Anton', 190), fill=br, anchor='mm')
        if n == 2: panela(d, 320, 430, 1.0, br); d.line((330, 380, 470, 130), fill=(120, 74, 40), width=30); d.ellipse((436, 84, 516, 170), fill=(120, 74, 40)); d.arc((190, 190, 420, 330), 170, 350, fill=br, width=20); d.polygon([(405, 235), (450, 270), (392, 292)], fill=br)
        if n == 3: d.ellipse((120, 330, 520, 470), fill=br); d.ellipse((180, 350, 460, 430), fill=(224, 222, 214)); [d.line((200 + 60 * k, 180, 160 + 60 * k, 300), fill=br, width=18) for k in range(5)]; d.pieslice((240, 250, 400, 440), 180, 360, fill=br)
        if n == 4: panela(d, 320, 420, 1.0, (24, 22, 24)); [d.polygon([(x - 34, 560), (x, 560 - h), (x + 34, 560)], fill=(246, 140, 40)) for x, h in ((230, 60), (290, 84), (350, 84), (410, 60))]; [d.line([(240 + 80 * k + 18 * math.sin(y / 26), y) for y in range(130, 332, 4)], fill=(170, 168, 172), width=18) for k in range(3)]
        if n == 4: a = np.asarray(i).astype(np.float32); yy, xx = np.mgrid[0:N, 0:N]; r = np.hypot(xx - 320, yy - 320); q = np.clip((r + 60 * ruido(N, N, 8, 4) - 285) / 60, 0, 1)[..., None]; i = Image.fromarray((a * (1 - .86 * q) + np.array([16, 10, 6]) * .86 * q).astype(np.uint8))
        d = ImageDraw.Draw(i); d.ellipse((60, 60, 170, 170), fill=br); d.text((115, 113), str(n + 1), font=fonte('Anton', 80), fill=esc, anchor='mm'); salva(i, f'ima_{n + 1}', 95)
def rotulos():
    """pacote de arroz, garrafa de óleo e pote de sal HRYZ"""
    i = Image.new('RGB', (1024, 1400), (92, 172, 210)); d = ImageDraw.Draw(i); d.rectangle((0, 120, 1024, 170), fill=(255, 255, 255)); d.text((512, 330), 'HRYZ', font=fonte('Anton', 300), fill=(255, 255, 255), anchor='mm'); d.text((512, 530), 'ARROZ BRANCO', font=fonte('Anton', 120), fill=(20, 60, 92), anchor='mm'); d.rounded_rectangle((150, 640, 874, 800), 60, fill=(250, 214, 90)); d.text((512, 716), 'AGULHINHA', font=fonte('Anton', 120), fill=(20, 60, 92), anchor='mm'); g = np.random.default_rng(3)
    for k in range(420): x, y, a = g.uniform(60, 964), g.uniform(900, 1290), g.uniform(0, 3.14); d.line((x - 26 * math.cos(a), y - 26 * math.sin(a), x + 26 * math.cos(a), y + 26 * math.sin(a)), fill=tuple(int(v) for v in np.array([250, 248, 238]) - g.uniform(0, 26)), width=12)
    d.text((512, 1345), '1 kg', font=fonte('Anton', 76), fill=(255, 255, 255), anchor='mm'); salva(i, 'pacote', 95)
    for n, a, c, t in (('oleo', 'ÓLEO', (250, 214, 90), (20, 60, 92)), ('sal', 'SAL', (92, 172, 210), (255, 255, 255))):
        i = Image.new('RGB', (1024, 420), c); d = ImageDraw.Draw(i)
        for x in (256, 768): d.text((x, 150), 'HRYZ', font=fonte('Anton', 130), fill=t, anchor='mm'); d.text((x, 300), a, font=fonte('Anton', 110), fill=t, anchor='mm')
        salva(i, 'rot_' + n, 95)
    i = Image.new('RGB', (900, 900), (92, 172, 210)); d = ImageDraw.Draw(i); d.text((450, 400), 'HRYZ', font=fonte('Anton', 300), fill=(255, 255, 255), anchor='mm'); d.text((450, 620), 'ANIMATION', font=fonte('Anton', 100), fill=(255, 255, 255), anchor='mm'); salva(i, 'quadro', 95)
def casa():
    """pano de prato listrado e quadro com os três tipos de arroz"""
    i = Image.new('RGB', (600, 1200), (246, 245, 240)); d = ImageDraw.Draw(i)
    for y in list(range(40, 260, 44)) + list(range(960, 1180, 44)): d.rectangle((0, y, 600, y + 18), fill=(84, 152, 188))
    a = np.asarray(i).astype(np.float32); a *= (.96 + .08 * R.random((1200, 600, 1))); salva(a, 'pano'); i = Image.new('RGB', (920, 1280), (247, 244, 234)); d = ImageDraw.Draw(i)
    for k, (n, l, g, c) in enumerate((('CURTO', 60, 50, (236, 226, 200)), ('MÉDIO', 92, 46, (232, 220, 190)), ('AGULHINHA', 150, 34, (240, 232, 210)))):
        x = 170 + 290 * k
        for j in range(5): b = Image.new('RGBA', (400, 400)); q = ImageDraw.Draw(b); q.ellipse((200 - g, 200 - l, 200 + g, 200 + l), fill=c + (255,), outline=(120, 104, 80, 255), width=6); b = b.rotate((j * 47 + k * 20) % 60 - 30, Image.BICUBIC); i.paste(b, (x - 200 + (j % 2) * 60 - 30, 70 + j * 160), b)
        d.text((x, 1080), n, font=fonte('Anton', 58), fill=(24, 74, 112), anchor='mm')
    d.text((460, 1200), 'HRYZ ANIMATION', font=fonte('Anton', 44), fill=(84, 152, 188), anchor='mm'); salva(i, 'graos', 95)
PH = AQ + '/../biblioteca3d/polyhaven/textura/'
def abre(n, k='diff'): d = PH + n + '/'; return Image.open(d + next(f for f in os.listdir(d) if f'_{k}_' in f and f.endswith('.jpg')))
def real():
    """superfícies com cara de usadas: bancada de ripas, tinta de armário, manchas de dedo no aço"""
    W, H = 2850, 1200; b = Image.new('RGB', (W, H)); r = Image.new('L', (W, H)); v = abre('oak_veneer_01').convert('RGB'); vr = abre('oak_veneer_01', 'rough').convert('L'); g = np.random.default_rng(5); lr = 63; d = ImageDraw.Draw(b); v90, r90 = (v, vr)
    if np.asarray(v.convert('L')).astype(float).std(0).mean() > np.asarray(v.convert('L')).astype(float).std(1).mean(): v90, r90 = v, vr
    else: v90, r90 = v.rotate(90, expand=True), vr.rotate(90, expand=True)
    for j in range(H // lr + 1):
        x = -int(g.integers(0, 700))
        while x < W:
            l = int(g.integers(500, 1150)); ox, oy = int(g.integers(0, max(1, v90.width - min(l, v90.width - 1)))), int(g.integers(0, v90.height - lr)); l = min(l, v90.width); t = v90.crop((ox, oy, ox + l, oy + lr)); a = np.asarray(t).astype(np.float32) * np.array([.86, .74, .62]) * g.uniform(.74, 1.06) * np.array([1, g.uniform(.96, 1.02), g.uniform(.90, 1.04)]); b.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x, j * lr)); r.paste(r90.crop((ox, oy, ox + l, oy + lr)), (x, j * lr)); d.line((x, j * lr, x, j * lr + lr), fill=(52, 32, 20), width=2); x += l
        d.line((0, j * lr, W, j * lr), fill=(56, 35, 22), width=2)
    a = np.asarray(b).astype(np.float32); m = ruido(H, W, 4, 5); a *= (.90 + .16 * m)[..., None]; i = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(i, 'RGBA')
    for _ in range(120): x, y, an, l = g.uniform(0, W), g.uniform(0, H), g.normal(.2, .5), g.uniform(20, 130); d.line((x, y, x + l * math.cos(an), y + l * math.sin(an)), fill=(40, 24, 14, int(g.uniform(20, 70))), width=1)
    salva(i, 'bloco', 93); q = np.asarray(r).astype(np.float32) * .55 + 70 + 70 * (ruido(H, W, 5, 5) - .5); salva(np.repeat(q[..., None], 3, 2), 'bloco_r', 90)
    N = 1024; risco = np.asarray(Image.fromarray(R.random((N, 40)).astype(np.float32)).resize((N, N), Image.BICUBIC)); risco = ruido(N, N, 180, 1) * .3 + np.asarray(Image.fromarray(R.random((16, N)).astype(np.float32)).resize((N, N), Image.BICUBIC)) * .7; n1 = ruido(N, N, 3, 5); c = np.array([116, 141, 152]) * (.93 + .10 * n1 + .05 * (risco - .5))[..., None]; salva(c, 'tinta', 94); al = (risco * 5 + ruido(N, N, 60, 2) * 2); gy, gx = np.gradient(al); n = np.stack([-gx * .25, gy * .25, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); salva((n * .5 + .5) * 255, 'tinta_n', 95); salva(np.repeat((110 + 60 * n1 + 26 * (risco - .5))[..., None], 3, 2), 'tinta_r', 90)
    a = 92 + 74 * ruido(N, N, 5, 6) + 14 * (R.random((1, N)) - .5); i = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(i)
    for _ in range(26):
        x, y, s_ = g.uniform(0, N), g.uniform(0, N), g.uniform(14, 24); [d.arc((x - s_ * k / 6, y - s_ * 1.4 * k / 6, x + s_ * k / 6, y + s_ * 1.4 * k / 6), 0, 360, fill=int(150 + 20 * (k % 2)), width=1) for k in range(1, 7)]
    salva(np.repeat(np.asarray(i.filter(ImageFilter.GaussianBlur(.7)))[..., None], 3, 2), 'dedos', 92)
def comida():
    N = 512; yy, xx = np.mgrid[0:N, 0:N] / N - .5; r = np.hypot(xx, yy) * 2 * .065 / .052; a = np.arctan2(yy, xx); g = ruido(N, N, 14, 4); bo = np.clip((r - .86 + .10 * (g - .5)) / .16, 0, 1); br, do, es = np.array([250, 248, 240.]), np.array([214, 158, 84.]), np.array([122, 70, 30.]); c = br * (1 - bo[..., None]) + do * bo[..., None]; k = np.clip((r - .98 + .16 * (g - .5)) / .10, 0, 1)[..., None]; c = c * (1 - k) + es * k; c *= (.97 + .05 * ruido(N, N, 8, 3))[..., None]; salva(c, 'ovo', 94)
    H, W = 512, 768; g1, g2 = ruido(H, W, 9, 5), ruido(H, W, 40, 3); c = np.array([92, 47, 26.]) * (.55 + .75 * g1 + .25 * g2)[..., None]; yy, xx = np.mgrid[0:H, 0:W]; l = np.clip((np.sin((xx * .5 + yy) / 19.) - .72) / .28, 0, 1) * np.clip(g1 * 2.2 - .4, 0, 1); c *= (1 - .72 * l)[..., None]; salva(c, 'bife', 93)
    N = 1024; g1, g2, g3 = ruido(N, N, 6, 5), ruido(N, N, 30, 4), ruido(N, N, 90, 2); c = np.array([176, 100, 38.]) * (.62 + .50 * g1 + .28 * g2)[..., None]; m = np.clip((g2 * .6 + g3 * .5 - .62) * 5, 0, 1)[..., None]; c = c * (1 - m * .55) + np.array([108, 56, 22.]) * m * .55; v = np.clip((ruido(N, N, 50, 2) - .72) * 9, 0, 1)[..., None]; c = c * (1 - v) + np.array([64, 104, 42.]) * v; salva(c, 'frito', 92)
def avental():
    W, H = 1100, 1400; g = np.random.default_rng(9); yy, xx = np.mgrid[0:H, 0:W]; tr = 1 + .035 * np.sin(xx * 2.1) * np.sin(yy * 2.1) + g.normal(0, .022, (H, W)) + .05 * (ruido(H, W, 5, 4) - .5) + .03 * (np.asarray(Image.fromarray(g.random((H, 1)).astype(np.float32)).resize((W, H)))-.5); c = np.array([126, 176, 200.]) * tr[..., None]; i = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(i, 'RGBA'); br = (247, 245, 238, 238)
    d.text((550, 318), 'HRYZ', font=fonte('Anton', 118), fill=br, anchor='mm'); d.text((550, 402), 'ANIMATION', font=fonte('Anton', 40), fill=br, anchor='mm'); lin = (70, 112, 134, 255); d.rounded_rectangle((372, 800, 728, 1060), 26, outline=lin, width=4); d.line((372, 836, 728, 836), fill=lin, width=3); d.line((550, 800, 550, 1060), fill=lin, width=3)
    for k in range(0, 356, 12): d.line((372 + k, 845, 378 + k, 845), fill=br, width=2)
    salva(i, 'avental', 94)
if __name__ == '__main__': real(); comida(); avental(); casa(); azulejo(); quartzo(); relogio(); timer(); imas(); rotulos()
def calor(n=8, t=700):
    """fundo da panela visto por baixo com calor em cores: fina (mancha no meio) e grossa (por igual)"""
    import numpy as np; from PIL import Image
    y, x = np.mgrid[0:t, 0:t] / (t - 1) * 2 - 1; r = np.hypot(x, y); a = np.arctan2(y, x); g = np.random.default_rng(3); C = np.array([(16, 24, 90), (30, 96, 190), (40, 178, 190), (96, 200, 96), (246, 214, 60), (250, 130, 36), (232, 40, 24), (255, 226, 190)], float); P = np.array([0, .16, .30, .44, .58, .72, .88, 1.0])
    for k in range(n):
        u = (k + 1) / n; o = .012 * np.sin(3 * a + 1) + .006 * np.sin(7 * a)
        for nome, v in (('fina', u * (1.06 * np.exp(-((r + o) / (.20 + .16 * u)) ** 2) + .13)), ('grossa', u * (.60 - .10 * r ** 4 + .03 * np.sin(3 * a) * r))): v = np.clip(v, 0, 1); im = np.stack([np.interp(v, P, C[:, c]) for c in range(3)], -1); im *= (.93 + .07 * (np.sin(r * 90) > -.3))[..., None]; Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(f'{T}calor_{nome}{k}.webp', quality=90)
def salmao(w=700, h=320):
    """fatia de salmão: faixas claras de gordura em V"""
    import numpy as np; from PIL import Image, ImageFilter
    y, x = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]; g = np.random.default_rng(2); f = x * 7.5 + 1.1 * np.abs(y - .5) * 2 + .10 * np.sin(y * 9 + 2) + .06 * np.sin(x * 23); v = np.clip(1 - np.abs((f % 1) - .5) / .085, 0, 1) ** .7; b = np.array([238, 112, 66]) + (y[..., None] - .5) * [10, 24, 20] + g.normal(0, 2.5, (h, w, 1)); im = b * (1 - .72 * v[..., None]) + np.array([252, 214, 186]) * .72 * v[..., None]; Image.fromarray(im.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)).save(T + 'salmao.webp', quality=92)
def inscreva():
    """placa do botão vermelho da mesa e o ímã 5 chamuscado"""
    import numpy as np, os; from PIL import Image, ImageDraw, ImageFont
    B = os.path.dirname(os.path.abspath(__file__)) + '/../biblioteca3d/fontes/'; f = next(B + x for x in sorted(os.listdir(B)) if 'anton' in x.lower() or 'league' in x.lower() or 'bebas' in x.lower()); i = Image.new('RGB', (900, 240), (248, 247, 243)); d = ImageDraw.Draw(i); F = ImageFont.truetype(f, 170); w = d.textlength('INSCREVA-SE', F); F = ImageFont.truetype(f, int(170 * min(1, 800 / w))); b = d.textbbox((0, 0), 'INSCREVA-SE', F); d.text((450 - (b[0] + b[2]) / 2, 120 - (b[1] + b[3]) / 2), 'INSCREVA-SE', font=F, fill=(206, 36, 30)); i.save(T + 'inscreva.webp', quality=93)
    a = np.asarray(Image.open(T + 'ima_5.webp').convert('RGB')).astype(float); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None] * 2 - 1; r = np.hypot(x, y); an = np.arctan2(y, x); g = np.random.default_rng(4); n = sum(np.sin(an * k + g.uniform(0, 6)) / k ** .6 for k in (2, 3, 5, 8, 13, 21)) * .035; q = np.clip((r + n - .66) / .26, 0, 1)[..., None]; m = np.clip((r + n - .52) / .24, 0, 1)[..., None]; a = a * (1 - .45 * m) + np.array([120, 70, 24]) * .45 * m; a = a * (1 - q) + np.array([22, 15, 11]) * q; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(T + 'ima_5q.webp', quality=93)
def folhas():
    """duas gravuras botânicas simples (ramo de louro e espiga de arroz) para a parede da mesa"""
    import math, random; from PIL import Image, ImageDraw
    for n, k in (('gravura_a', 0), ('gravura_b', 1)):
        W, H = 760, 1000; i = Image.new('RGB', (W * 2, H * 2), (243, 239, 229)); d = ImageDraw.Draw(i); g = random.Random(k + 3); P = [(W + 120 * math.sin(t * 2.2 + k) * (1 if k == 0 else 1.6), H * 2 - 260 - t * (H * 2 - 560)) for t in [j / 60 for j in range(61)]]; d.line(P, fill=(92, 104, 70) if k == 0 else (164, 130, 66), width=11, joint='curve')
        for j in range(6 if k == 0 else 14, 60, 5 if k == 0 else 2):
            for s in (-1, 1):
                x, y = P[j]; a = (-.75 if k == 0 else -1.05) + g.uniform(-.12, .12); L = ((210 - 1.6 * j) if k == 0 else 92) * g.uniform(.9, 1.1); w = L * (.22 if k == 0 else .20); e = (math.cos(a) * s, math.sin(a)); o = (-e[1], e[0]); q = [(x + e[0] * L * u + o[0] * w * math.sin(math.pi * u ** .8) * v, y + e[1] * L * u + o[1] * w * math.sin(math.pi * u ** .8) * v) for v, us in ((1, range(0, 21)), (-1, range(20, -1, -1))) for u in [z / 20 for z in us]]; c = g.choice(((98, 126, 88), (120, 146, 104), (76, 108, 82)) if k == 0 else ((214, 176, 96), (198, 156, 78), (226, 194, 120))); d.polygon(q, fill=c); d.line([(x, y), (x + e[0] * L * .94, y + e[1] * L * .94)], fill=tuple(int(v * .78) for v in c), width=4)
        i.resize((W, H), Image.LANCZOS).save(T + n + '.webp', quality=92)
