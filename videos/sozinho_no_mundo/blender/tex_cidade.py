"""texturas da cidade: pastilhas, cortinas fechadas, porta de enrolar, calçada paulista e placas de loja (todas inventadas). uso: python tex_cidade.py"""
import os, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T = os.path.dirname(os.path.abspath(__file__)) + '/tex/'; os.makedirs(T, exist_ok=True); R = np.random.default_rng(4)
def ruido(h, w, e, s=1):
    a = R.normal(0, 1, (max(2, h // e), max(2, w // e))); return np.asarray(Image.fromarray(a.astype(np.float32)).resize((w, h), Image.BICUBIC)) * s
def salva(n, a): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(T + n + '.png'); print(n, a.shape)
for n, c in dict(azul=(150, 184, 200), bege=(206, 192, 166), verde=(156, 186, 172), branca=(214, 214, 206), tijolo=(168, 104, 82)).items():          # pastilha de 2 cm, ladrilho de 1,28 m
    N, p = 64, 16; t = np.array(c) * (1 + R.normal(0, .045, (N, N, 1))) + R.normal(0, 2, (N, N, 3)); a = np.repeat(np.repeat(t, p, 0), p, 1); y, x = np.mgrid[0:N * p, 0:N * p]; j = ((x % p < 1) | (y % p < 1)); a[j] = np.array(c) * .72 + 12; a *= (1 + ruido(N * p, N * p, 128, .035) + ruido(N * p, N * p, 32, .02))[..., None]; salva('past_' + n, a)
C = [(222, 216, 202), (196, 182, 158), (168, 178, 186), (206, 196, 176), (150, 120, 96), (228, 226, 220), (186, 160, 128), (132, 146, 154)]          # 8 cortinas lado a lado, fechadas
a = np.zeros((512, 2048, 3)); y, x = np.mgrid[0:512, 0:256]
for k, c in enumerate(C):
    fase = R.uniform(0, 6); d = np.sin(x / 256 * 2 * np.pi * (7 + k % 4) + fase + .5 * np.sin(y / 90 + k)) * .5 + np.sin(x / 256 * 2 * np.pi * (17 + k) + fase * 2) * .22; m = np.array(c)[None, None] * (.60 + .20 * d + .10 * (y / 512))[..., None]; m[np.abs(x - 128 - 6 * np.sin(y / 70)) < 2.0] *= .45; m[:18] *= .5          # vinco do meio, onde as duas folhas se encontram, e sombra do trilho
    a[:, k * 256:(k + 1) * 256] = m
salva('cortinas', a)
for n, c in dict(cinza=(128, 132, 134), azul=(66, 98, 124), verde=(70, 104, 88), bege=(168, 156, 132), vinho=(108, 52, 48)).items():          # porta de enrolar: 1 m x 1 m, 12 lâminas
    h = 768; y, x = np.mgrid[0:h, 0:512]; f = (y / h * 12) % 1; l = .70 + .42 * np.sin(np.pi * f) ** .7 - .38 * (f > .93); a = np.array(c)[None, None] * l[..., None] * (1 + ruido(h, 512, 96, .06) + ruido(h, 512, 12, .02))[..., None]; salva('rolo_' + n, a)
# calçada de São Paulo: ladrilhos de 20 cm preto, branco e cinza formando o contorno do estado em escadinha
M = ["BBPPBB", "BPPBBB", "PPBBBP", "PBBBPP", "BBBPPB", "BBPPBB"]; G = 6; p = 128; a = np.zeros((G * p, G * p, 3)); y, x = np.mgrid[0:G * p, 0:G * p]
for i in range(G):
    for j in range(G): a[i * p:(i + 1) * p, j * p:(j + 1) * p] = np.array((196, 194, 186) if M[i][j] == 'B' else (62, 62, 64)) * (1 + R.normal(0, .05))
a *= (1 + ruido(G * p, G * p, 64, .06) + ruido(G * p, G * p, 6, .035))[..., None]; a[(x % p < 3) | (y % p < 3)] = 92; a[((x % (p // 4) < 2) | (y % (p // 4) < 2))] *= .84; salva('calcada_sp', a)
F = sorted(glob.glob(T + '../../../biblioteca3d/fontes/*.ttf')); f_ = lambda n, t: ImageFont.truetype(next((x for x in F if n.lower() in x.lower()), '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'), t)
P = [('PADARIA ESTRELA', (150, 40, 34), (250, 236, 200)), ('CHAVEIRO 24H', (240, 196, 40), (30, 30, 30)), ('ÓTICA DO BAIRRO', (30, 84, 128), (240, 244, 246)), ('HRYZ MÓVEIS', (112, 176, 206), (18, 34, 46)), ('PAPELARIA PINGO', (236, 236, 228), (196, 52, 60)), ('BAR DO TONHO', (38, 92, 60), (250, 226, 120)), ('FARMÁCIA CENTRAL', (228, 232, 230), (24, 122, 82)), ('SALÃO DA CIDA', (120, 54, 104), (250, 238, 246)), ('LANCHES 1987', (214, 96, 30), (255, 250, 236)), ('ELETRO BRASIL', (28, 46, 86), (255, 214, 64)), ('MERCADO BOM DIA', (34, 120, 74), (255, 255, 246)), ('CAFÉ DA ESQUINA', (72, 46, 32), (240, 214, 170))]
a = Image.new('RGB', (2048, 12 * 170))
for k, (t, c, k2) in enumerate(P):
    i = Image.new('RGB', (2048, 170), c); d = ImageDraw.Draw(i); z = 128
    while d.textlength(t, font=f_('', z)) > 1700: z -= 4
    d.rectangle((10, 10, 2037, 159), outline=k2, width=5); d.text((1024, 84), t, font=f_('', z), fill=k2, anchor='mm'); a.paste(i, (0, 170 * k))
b = np.asarray(a).astype(float); b *= (1 + ruido(*b.shape[:2], 60, .05) + ruido(*b.shape[:2], 5, .02))[..., None]; salva('placas', b)
