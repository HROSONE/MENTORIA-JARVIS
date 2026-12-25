"""azulejo, relógio e pano da cozinha da escola. uso: python tex_cozinha.py -> tex/c_*.png"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os, math
A = os.path.dirname(os.path.abspath(__file__)); FO = A + '/../../biblioteca3d/fontes/'; T = A + '/tex/'; r = np.random.default_rng(7); F = lambda n, t: ImageFont.truetype(FO + n + '.ttf', t)
def azulejo():                                                                            # 1,2 m = 8 x 8 peças de 15 cm
    N = 2048; c = N // 8; im = Image.new('RGB', (N, N), (150, 150, 142)); d = ImageDraw.Draw(im)
    for i in range(8):
        for j in range(8): k = int(r.integers(-5, 6)); az = j == 0; b = (52, 112, 170) if az else (222, 224, 218); d.rounded_rectangle((i * c + 4, j * c + 4, (i + 1) * c - 5, (j + 1) * c - 5), 5, fill=tuple(int(v) + k for v in b))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(.8))).astype(float); m = np.asarray(Image.fromarray((r.random((24, 24)) * 255).astype('u1')).resize((N, N), Image.BICUBIC)).astype(float) / 255; Image.fromarray(np.clip(a * (.95 + .06 * m[..., None]), 0, 255).astype('u1')).save(T + 'c_azulejo.png')
def relogio():
    N = 1024; im = Image.new('RGB', (N, N), (240, 238, 230)); d = ImageDraw.Draw(im); o = N / 2
    for k in range(60): a = math.radians(6 * k); g = k % 5 == 0; r0 = 430 if g else 450; d.line([(o + math.sin(a) * r0, o - math.cos(a) * r0), (o + math.sin(a) * 474, o - math.cos(a) * 474)], fill=(30, 32, 36), width=14 if g else 5)
    for k in range(1, 13): a = math.radians(30 * k); d.text((o + math.sin(a) * 366, o - math.cos(a) * 366), str(k), font=F('BarlowCondensed-Bold', 108), fill=(30, 32, 36), anchor='mm')
    d.text((o, o - 170), 'HRYZ', font=F('Anton', 74), fill=(30, 96, 170), anchor='mm'); im.save(T + 'c_relogio.png')
def pano():
    N = 1024; a = np.full((N, N, 3), (236, 234, 226), float); x = np.arange(N); t = (np.sin(x * 1.1) * .5 + .5)[None, :] * .05 + (np.sin(x * 1.1) * .5 + .5)[:, None] * .05; a *= (1 - t)[..., None]
    k = lambda v: ((v // 64) % 2 == 0).astype(float); f = np.maximum(k(x)[None, :] * .5, 0) + k(x)[:, None] * .5; a = a * (1 - .55 * f[..., None]) + np.array((70, 128, 186)) * .55 * f[..., None]                                    # xadrez azul: mostra a barriga do pano
    for p in (110, 150, N - 150, N - 110)[:0]: a[p - 9:p + 9, :] = a[p - 9:p + 9, :] * .35 + np.array((64, 120, 178)) * .65; a[:, p - 9:p + 9] = a[:, p - 9:p + 9] * .35 + np.array((64, 120, 178)) * .65
    Image.fromarray(np.clip(a, 0, 255).astype('u1')).save(T + 'c_pano.png')
def rotulo(nome, prod, c1, c2, tinta, faixa, desenho):                                    # volta inteira da lata: a frente fica no meio (u = .5)
    W, H = 2304, 1070; y = np.linspace(0, 1, H)[:, None, None]; im = Image.fromarray(np.broadcast_to(np.array(c1) * (1 - y) + np.array(c2) * y, (H, W, 3)).astype('u1').copy()); d = ImageDraw.Draw(im); o = W // 2
    d.rectangle((0, 40, W, 62), fill=faixa); d.rectangle((0, H - 62, W, H - 40), fill=faixa); d.text((o, 180), 'HRYZ', font=F('Anton', 170), fill=tinta, anchor='mm'); d.rounded_rectangle((o - 300, 292, o + 300, 440), 30, fill=faixa); f = 118
    while d.textlength(prod, font=F('Anton', f)) > 540: f -= 4
    d.text((o, 364), prod, font=F('Anton', f), fill=(255, 255, 255), anchor='mm'); desenho(d, o, 700)
    d.rectangle((60, 130, 640, 930), fill=(246, 244, 236)); d.text((350, 190), 'INFORMAÇÃO NUTRICIONAL', font=F('BarlowCondensed-Bold', 50), fill=(30, 30, 30), anchor='mm'); [d.line((90, 250 + 58 * i, 610, 250 + 58 * i), fill=(90, 90, 90), width=4) for i in range(12)]
    for i in range(46): w = int(r.integers(3, 9)); d.rectangle((1760 + i * 9, 420, 1760 + i * 9 + w // 2 + 1, 640), fill=(20, 20, 20)) if i else d.rectangle((1730, 390, 2210, 670), fill=(246, 244, 236))
    Image.fromarray(np.roll(np.asarray(im), -W // 4, 1)).save(T + f'c_rot_{nome}.png')                    # na lata a frente (-y) cai em u = .25
def milho(d, x, y):
    d.polygon([(x - 150, y + 190), (x - 60, y - 60), (x - 10, y + 210)], fill=(46, 120, 52)); d.polygon([(x + 150, y + 190), (x + 60, y - 60), (x + 10, y + 210)], fill=(60, 140, 60)); d.ellipse((x - 86, y - 220, x + 86, y + 180), fill=(236, 170, 30))
    for j in range(13):
        for i in range(5): w = 78 * math.sqrt(max(0, 1 - ((j - 6) / 7) ** 2)); a = x + (i - 2) / 2.5 * w; b = y - 190 + 29 * j; d.ellipse((a - 15, b - 13, a + 15, b + 13), fill=(255, 212, 66))
    d.polygon([(x - 120, y + 230), (x - 96, y + 10), (x + 10, y + 230)], fill=(64, 148, 66)); d.polygon([(x + 120, y + 230), (x + 96, y + 10), (x - 10, y + 230)], fill=(46, 124, 54))
def tomate(d, x, y): d.ellipse((x - 190, y - 150, x + 190, y + 200), fill=(206, 34, 24)); d.ellipse((x - 130, y - 110, x - 40, y - 30), fill=(238, 110, 90)); [d.polygon([(x, y - 130), (x + math.cos(a) * 130, y - 120 + math.sin(a) * 60), (x + math.cos(a + .5) * 40, y - 124 + math.sin(a + .5) * 30)], fill=(52, 128, 50)) for a in np.linspace(0, 6.28, 6)[:-1]]
if __name__ == '__main__': azulejo(); relogio(); pano(); rotulo('milho', 'MILHO VERDE', (252, 236, 150), (236, 206, 70), (30, 96, 60), (34, 116, 70), milho); rotulo('molho', 'MOLHO DE TOMATE', (250, 232, 206), (240, 204, 160), (170, 30, 24), (176, 34, 26), tomate)
