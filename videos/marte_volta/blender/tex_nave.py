"""Texturas das cenas da nave (cenas_nave.py): planetas da janela, telas do painel, celular, embalagem do café e o deserto de Marte pela janela."""
import os, math, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = os.path.dirname(os.path.abspath(__file__)); T = A + '/tex/nv_'; F = A + '/../../biblioteca3d/fontes/'; M = A + '/../midia/'; Image.MAX_IMAGE_PIXELS = None; rng = np.random.default_rng(3)
def fonte(t, n='Anton'): c = [f for f in glob.glob(F + '**/*.ttf', recursive=True) if n.lower() in os.path.basename(f).lower()]; return ImageFont.truetype(c[0], t)
def salva(i, n, q=90): i.convert('RGB').save(T + n + '.webp', quality=q)
def esfera(arq, r, lon, lat, sol, ar=None, nuvem=None):
    """disco de planeta iluminado, com serrilhado resolvido (4x)"""
    n = r * 2 + 40; y, x = np.mgrid[0:n, 0:n]; x = (x - n / 2 + .5) / r; y = -(y - n / 2 + .5) / r; d = x * x + y * y; z = np.sqrt(np.clip(1 - d, 0, 1)); la, lo = math.radians(lat), math.radians(lon)
    Y = y * math.cos(la) + z * math.sin(la); Zz = -y * math.sin(la) + z * math.cos(la); u = (np.arctan2(x, Zz) + lo) / (2 * np.pi) % 1; v = .5 - np.arcsin(np.clip(Y, -1, 1)) / np.pi
    def pega(f): t = Image.open(M + f).convert('RGB'); t = np.asarray(t.resize((min(t.width, 4096), min(t.height, 2048)), Image.LANCZOS), np.float32) / 255; return t[np.clip((v * t.shape[0]).astype(int), 0, t.shape[0] - 1), np.clip((u * t.shape[1]).astype(int), 0, t.shape[1] - 1)]
    c = pega(arq) ** 1.1
    if nuvem: k = np.clip((pega(nuvem)[..., :1] - .15) / .7, 0, 1); c = c * (1 - k) + k * .95
    s = np.array(sol, float); s /= np.linalg.norm(s); l = np.clip(x * s[0] + y * s[1] + z * s[2], 0, 1)[..., None]; c = c * (.02 + 1.25 * l)
    if ar: b = np.clip(1 - z, 0, 1)[..., None] ** 2.6; c = c + np.array(ar) * b * (.1 + l) * 1.3
    a = np.clip((1 - np.sqrt(d)) * r + .5, 0, 1); return np.clip(c, 0, 1), a
def ceu(w, h, n, forca=1.0):
    i = np.zeros((h, w, 3), np.float32) + np.array([.006, .008, .014]); a = Image.new('L', (w * 2, h * 2)); d = ImageDraw.Draw(a)
    for _ in range(n): x, y, r = rng.random() * w * 2, rng.random() * h * 2, .7 + 2.2 * rng.random() ** 5; d.ellipse((x - r, y - r, x + r, y + r), fill=int(70 + 180 * rng.random() ** 2))
    return np.clip(i + np.asarray(a.resize((w, h), Image.LANCZOS), np.float32)[..., None] / 255 * forca, 0, 1)
def cola(c, d, a, x, y):
    n = a.shape[0]; h, w = c.shape[:2]; x0, y0 = int(x - n / 2), int(y - n / 2); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(w, x0 + n), min(h, y0 + n); s = np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; k = a[s][..., None]; c[Y0:Y1, X0:X1] = c[Y0:Y1, X0:X1] * (1 - k) + d[s] * k; return c
im = lambda c: Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))
B = 'BarlowCondensed-Bold'
if __name__ == '__main__':
    # janela redonda: 1024 = .44 m
    c = ceu(1024, 1024, 420, .8); D, a = esfera('terra_cor.jpg', 250, .33 * 360, 8, (-.55, .35, .8), (.25, .5, 1.0), 'terra_nuvens.jpg'); b = im(D * a[..., None]).resize((86, 86), Image.LANCZOS); al = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((86, 86), Image.LANCZOS), np.float32) / 255; salva(im(cola(c, np.asarray(b, np.float32) / 255 / np.maximum(al, .02)[..., None], al, 512, 512)), 'terra_longe', 95)
    c = ceu(1024, 1024, 520, .95); i = im(c); g = Image.new('RGB', (1024, 1024)); d = ImageDraw.Draw(g); d.ellipse((600 - 4, 470 - 4, 604 + 4, 474 + 4), fill=(190, 222, 255)); g2 = g.filter(ImageFilter.GaussianBlur(9)); salva(Image.fromarray(np.clip(np.asarray(i, int) + np.asarray(g, int) + np.asarray(g2, int) * 3, 0, 255).astype(np.uint8)), 'so_estrelas', 96)
    # janelao: Marte chegando (2048x1006 = 2.24 x 1.10 m) e a Terra voltando
    c = ceu(2048, 1006, 700, .7); D, a = esfera('marte_cor.jpg', 1500, 285, 6, (-.62, .30, .72), (.55, .32, .18))
    for k, r in enumerate((300, 520)): z = np.dstack([D, a]); q = Image.fromarray((z * 255).astype(np.uint8), 'RGBA').resize((2 * r, 2 * r), Image.LANCZOS); q = np.asarray(q, np.float32) / 255; salva(im(cola(c.copy(), q[..., :3], q[..., 3], 1024, 640)), f'marte_{k}', 93)
    q = Image.fromarray((np.dstack([D, a]) * 255).astype(np.uint8), 'RGBA'); fundo = Image.new('RGB', (3040, 3040), (2, 3, 5)); fundo.paste(q, (0, 0), q); salva(fundo.resize((2600, 2600), Image.LANCZOS), 'marte_inteiro', 93)
    D, a = esfera('terra_cor.jpg', 1100, .36 * 360, -6, (-.35, .30, .9), (.25, .5, 1.0), 'terra_nuvens.jpg'); q = Image.fromarray((np.dstack([D, a]) * 255).astype(np.uint8), 'RGBA'); fundo = Image.new('RGB', q.size, (2, 3, 5)); fundo.paste(q, (0, 0), q); salva(fundo.resize((2048, 2048), Image.LANCZOS), 'terra_inteira', 93)
    # deserto de Marte pela janela
    P = Image.open('/tmp/claude-0/s/667494073717/scratchpad/marte/nasa/img/PIA24663.jpg').convert('RGB'); w, h = P.size; print('panorama', w, h); k = w / 2000; j = P.crop((int(960 * k), 0, int(1580 * k), int(304 * k))).resize((2048, 1006), Image.LANCZOS); salva(j, 'deserto', 92)
    salva(Image.fromarray(np.clip(np.asarray(j, np.float32) * np.array([.10, .14, .27]) + 3, 0, 255).astype(np.uint8)), 'deserto_noite', 92)
    # telas do painel
    az, la, br, ve, vm = (70, 180, 255), (255, 140, 50), (228, 242, 250), (80, 232, 150), (255, 72, 56)
    def base(w=1280, h=720):
        i = Image.new('RGB', (w, h), (6, 16, 30)); d = ImageDraw.Draw(i); [d.line((a, 0, a, h), fill=(12, 30, 50), width=2) for a in range(0, w, 80)]; [d.line((0, a, w, a), fill=(12, 30, 50), width=2) for a in range(0, h, 80)]; return i, d
    def meio(d, y, s, f, c, w=1280): b = d.textbbox((0, 0), s, font=f); d.text(((w - b[2] + b[0]) / 2 - b[0], y), s, font=f, fill=c)
    i, d = base(); meio(d, 60, 'VOLTAR PRA TERRA', fonte(120), br); meio(d, 250, 'aperte o botão', fonte(70, B), az); d.rounded_rectangle((150, 420, 1130, 480), 28, outline=az, width=4); meio(d, 530, 'nave pronta · tanque cheio', fonte(60, B), ve); salva(i, 'tela_voltar')
    i, d = base(); d.rectangle((0, 0, 1280, 720), outline=vm, width=22); meio(d, 120, 'AGORA NÃO', fonte(250), vm); meio(d, 470, 'a Terra não está no lugar', fonte(82, B), br); meio(d, 575, 'próxima janela: daqui a 1 ano e meio', fonte(66, B), la); salva(i, 'tela_agora_nao')
    i, d = base(); d.rectangle((0, 0, 1280, 720), outline=ve, width=22); meio(d, 120, 'PODE IR', fonte(250), ve); meio(d, 470, 'a janela abriu', fonte(90, B), br); meio(d, 580, 'boa viagem, Henrizinho', fonte(70, B), az); salva(i, 'tela_pode_ir')
    # celular (540x1130)
    def cel(msgs, hora, aviso=None):
        i = Image.new('RGB', (540, 1130), (12, 22, 32)); d = ImageDraw.Draw(i); d.rectangle((0, 0, 540, 130), fill=(24, 58, 84)); d.ellipse((24, 42, 96, 114), fill=(226, 160, 120)); d.text((44, 52), 'M', font=fonte(46), fill=(255, 255, 255)); d.text((116, 46), 'Mãe', font=fonte(52, B), fill=br); d.text((420, 60), hora, font=fonte(38, B), fill=(170, 200, 220)); y = 170
        for lado, s in msgs:
            c = (30, 92, 78) if lado else (38, 52, 66); w = 360; x = 540 - w - 24 if lado else 24; d.rounded_rectangle((x, y, x + w, y + 96), 26, fill=c); d.polygon([(x + 26, y + 28), (x + 26, y + 68), (x + 60, y + 48)], fill=br); [d.line((x + 84 + 13 * k, y + 48 - h_, x + 84 + 13 * k, y + 48 + h_), fill=(150, 190, 210), width=5) for k, h_ in enumerate((rng.random(20) * 22 + 4).astype(int))]; y += 124
        if aviso: d.rounded_rectangle((40, 480, 500, 720), 34, fill=aviso[1]); [d.text((270 - d.textlength(s, font=fonte(t, B)) / 2, yy), s, font=fonte(t, B), fill=(255, 255, 255)) for s, t, yy in aviso[0]]
        return i
    salva(cel([(1, ''), (0, ''), (1, '')], '09:40'), 'cel_espera'); salva(cel([(1, ''), (0, ''), (1, ''), (0, '')], '10:24', ([('ÁUDIO NOVO', 72, 510), ('da mãe', 60, 600)], (36, 150, 96))), 'cel_chegou'); salva(cel([(1, '')], '06:10', ([('nenhum áudio', 66, 540), ('novo', 66, 610)], (52, 66, 82))), 'cel_nada')
    n = cel([(1, '')], '22:15'); a = np.asarray(n, np.float32); a = a * .35 + (rng.random((1130, 540, 1)) * 170); a[300:760] *= .55; n = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(n); [d.text((270 - d.textlength(s, font=fonte(t)) / 2, y), s, font=fonte(t), fill=(255, 255, 255)) for s, t, y in (('SEM', 110, 390), ('SINAL', 110, 520))]; salva(n, 'cel_chiado')
    # embalagem do café
    i = Image.new('RGB', (700, 900), (196, 206, 212)); d = ImageDraw.Draw(i); d.rectangle((0, 90, 700, 420), fill=(92, 54, 34)); d.text((350 - d.textlength('CAFÉ', font=fonte(200)) / 2, 120), 'CAFÉ', font=fonte(200), fill=(250, 240, 224)); d.text((350 - d.textlength('de ontem', font=fonte(90, B)) / 2, 470), 'de ontem', font=fonte(90, B), fill=(60, 66, 74)); d.text((350 - d.textlength('HRYZ', font=fonte(110)) / 2, 640), 'HRYZ', font=fonte(110), fill=(27, 90, 160)); salva(i, 'cafe')
    print('ok')
