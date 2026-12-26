#!/usr/bin/env python3
"""Texturas próprias do quarto do Henrizinho (pinho na cor da referência, colcha xadrez, manta, tapete, pôster HRYZ, caderno e livros).
uso: python3 texturas.py --ref quarto.jpg --saida pasta        (as madeiras vêm de biblioteca3d/polyhaven, CC0; as fontes de biblioteca3d/fontes)"""
import argparse, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'biblioteca3d')); F = B + '/fontes/'
ap = argparse.ArgumentParser(); ap.add_argument('--ref', required=True); ap.add_argument('--saida', required=True); a = ap.parse_args(); O = a.saida.rstrip('/') + '/'; os.makedirs(O, exist_ok=True); R = np.random.default_rng(7)
def salva(x, n, q=92): (x if isinstance(x, Image.Image) else Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))).save(O + n, quality=q)
def ruido(h, w, esc, anis=(1, 1)):                       # ruído liso periódico 0..1
    f = np.fft.fft2(R.normal(size=(h, w))); y, x = np.fft.fftfreq(h)[:, None] * h, np.fft.fftfreq(w)[None] * w; r = np.exp(-((y * anis[0]) ** 2 + (x * anis[1]) ** 2) / (2 * esc ** 2)); g = np.real(np.fft.ifft2(f * r)); g -= g.min(); return g / g.max()
# --- madeiras na cor da referência
def recolore(orig, alvo, nome, gama=1.0, lado=2048, sat=1.0):
    x = np.asarray(Image.open(orig).convert('RGB').resize((lado, lado), Image.LANCZOS), np.float32) / 255; L = x.mean(2, keepdims=True); x = L + (x - L) * sat; m = x.reshape(-1, 3).mean(0); y = np.array(alvo) / 255 * (np.clip(x, .003, 1) / m) ** gama; salva(y * 255, nome, 88)
recolore(B + '/polyhaven/textura/coated_pine_02/coated_pine_02_diff_2k.jpg', (178, 127, 84), 'pinho.jpg', .92, sat=.62)
recolore(B + '/polyhaven/textura/laminate_floor_03/laminate_floor_03_diff_2k.jpg', (176, 130, 86), 'piso.jpg', 1.12)
# --- tecidos (uma repetição do desenho, com o fio aparecendo)
def fio(n, passo, cx, cy):                               # trama simples: urdume por cima e trama por baixo, alternando
    y, x = np.mgrid[0:n, 0:n]; px, py = x // passo, y // passo; cima = ((px + py) % 2 == 0); ux, uy = (x % passo) / passo - .5, (y % passo) / passo - .5; s = np.where(cima, 1 - 1.6 * ux ** 2, 1 - 1.6 * uy ** 2) * np.where(cima, 1 - .5 * uy ** 2, 1 - .5 * ux ** 2); return np.where(cima[..., None], cx, cy) * (s * .86 + .14)[..., None], s
def xadrez(n, faixas, passo, nome):                      # faixas: [(fração, cor)] iguais nos dois sentidos
    lin = np.zeros((n, 3)); t = 0
    for f, c in faixas: b = int(round((t + f) * n)); lin[int(round(t * n)):b] = c; t += f
    lin = lin * (1 + (R.normal(size=(n // passo, 1)).repeat(passo, 0)[:n]) * .035); cor, s = fio(n, passo, np.broadcast_to(lin[None], (n, n, 3)), np.broadcast_to(lin[:, None], (n, n, 3))); cor = cor * (1 + (ruido(n, n, 60)[..., None] - .5) * .07); salva(cor, nome + '.jpg'); salva(np.repeat((s * 255)[..., None], 3, 2), nome + '_alt.jpg', 85)
az, br, mar = (70, 88, 124), (236, 233, 226), (28, 40, 88)
xadrez(2048, [(.25, (54, 65, 100)), (.25, br), (.25, (54, 65, 100)), (.25, br)], 8, 'colcha')
xadrez(1024, [(.125, az), (.125, br)] * 4, 8, 'vichy')
def manta(n=2048):
    lin = np.zeros((n, 3)) + (88, 108, 134); u = np.arange(n) / n
    for c in (.25, .75):
        for d in (-.036, -.012, .012, .036): lin[np.abs(u - c - d) < .0062] = (216, 219, 222)
    tr = np.zeros((n, n, 3)) + (94, 113, 138); cor, s = fio(n, 16, np.broadcast_to(lin[None], (n, n, 3)), tr * .35 + np.broadcast_to(lin[None], (n, n, 3)) * .65); f = ruido(n, n, 500, (1, .35)); cor = cor * (.8 + .4 * f[..., None]); salva(cor, 'manta.jpg'); salva(np.repeat(((s * .6 + f * .4) * 255)[..., None], 3, 2), 'manta_alt.jpg', 85)
manta()
def tapete(w=2048, h=1024):
    lin = h // 10; base = np.array([(196, 186, 170), (168, 158, 146), (214, 206, 192), (120, 116, 114), (182, 170, 152), (205, 196, 182)], np.float32); idx = R.choice(6, lin, p=[.3, .17, .2, .07, .14, .12]); cor = np.zeros((h, w, 3), np.float32); alt = np.zeros((h, w), np.float32); x = np.arange(w)
    for k in range(lin):
        c = base[idx[k]] * (1 + (ruido(1, w, 260)[0][:, None] - .5) * .5); y0 = k * 10; v = (np.arange(10) + .5) / 10 - .5; pt = np.sin((x / 14 + (k % 2) * .5) * 2 * np.pi) * .5 + .5; al = (1 - 3.2 * v[:, None] ** 2) * (.62 + .38 * pt[None]); cor[y0:y0 + 10] = c[None] * (al[..., None] * .55 + .5); alt[y0:y0 + 10] = al
    salva(cor, 'tapete.jpg'); salva(np.repeat((np.clip(alt, 0, 1) * 255)[..., None], 3, 2), 'tapete_alt.jpg', 85)
tapete()
# --- pôster: a arte da referência endireitada e ampliada, com o título refeito nítido
ref = Image.open(a.ref).convert('RGB'); k = ref.width / 1600
def cant(p): return (336 + p[0] * 138 / 560) * k, (246 + p[1] * 170 / 690) * k
q = [cant(p) for p in ((116, 114), (118, 584), (449, 584), (447, 131))]; W, H = 1000, 1450; art = ref.transform((W, H), Image.QUAD, [c for p in q for c in p], Image.BICUBIC); art = art.filter(ImageFilter.GaussianBlur(3)).filter(ImageFilter.UnsharpMask(9, 160, 2)); d = ImageDraw.Draw(art)
g = np.asarray(art, np.float32).copy(); x0, x1, y0, y1 = 205, 805, 52, 410                # apaga o título borrado: céu ligado de um lado ao outro
esq, dir_ = g[y0:y1, x0 - 30:x0].mean(1), g[y0:y1, x1:x1 + 30].mean(1); u = (np.linspace(0, 1, x1 - x0) ** 1)[None, :, None]; ceu = esq[:, None] * (1 - u) + dir_[:, None] * u
topo, base = g[60:70, x0:x1].mean((0, 1)), g[405:415, x0:x1].mean((0, 1)); v = np.linspace(0, 1, y1 - y0)[:, None, None]; ceu = ceu * .25 + (topo * (1 - v) + base * v) * .75; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle((x0 + 14, y0 + 14, x1 - 14, y1 - 14), fill=255); m = np.asarray(m.filter(ImageFilter.GaussianBlur(10)), np.float32)[..., None] / 255; t = np.zeros_like(g); t[y0:y1, x0:x1] = ceu; g = g * (1 - m) + t * m; art = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(art)
for t, tam, y in (('HRYZ', 190, 92), ('ANIMATION', 92, 292)):
    f = ImageFont.truetype(F + 'Anton.ttf', tam); w = d.textlength(t, font=f); x = 505 - w / 2; d.text((x + 5, y + 7), t, font=f, fill=(24, 60, 96)); d.text((x, y), t, font=f, fill=(248, 246, 240))
salva(art, 'poster.jpg')
# --- caderno: o diário da simulação (uma página dupla por dia, 0 a 7)
def caderno(dia):
    W, H = 2400, 1650; p = np.zeros((H, W, 3), np.float32) + (246, 244, 236); p *= 1 + (ruido(H, W, 90)[..., None] - .5) * .03; im = Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for y in range(190, H - 60, 62): d.line((40, y, W - 40, y), fill=(178, 200, 222), width=3)
    for x in (150, W // 2 + 150): d.line((x, 0, x, H), fill=(226, 150, 150), width=3)
    f1, f2 = ImageFont.truetype(F + 'PermanentMarker.ttf', 92), ImageFont.truetype(F + 'PermanentMarker.ttf', 60); tinta = (38, 52, 110)
    d.text((190, 74), '7 dias sem dormir', font=f1, fill=tinta); d.text((190, 230), 'diário da simulação', font=f2, fill=(60, 70, 120))
    T = ['fácil demais', 'pão no chão :(', 'a parede fala?', 'camisa 10!!', 'tô ótimo. tô?', 'cadê a chave', '...']; r = np.random.default_rng(3)
    for k in range(7):
        y = 400 + k * 150; d.rectangle((190, y, 262, y + 72), outline=tinta, width=7)
        if k < dia: d.line((200, y + 34, 224, y + 62), fill=(178, 34, 34), width=11); d.line((224, y + 62, 282, y - 18), fill=(178, 34, 34), width=11)
        d.text((300, y - 6), f'dia {k + 1}' + ('  ' + T[k] if k < dia else ''), font=f2, fill=tinta if k < dia else (120, 126, 150))
    x0 = W // 2 + 190; d.text((x0, 74), 'energia', font=f1, fill=tinta); v = [100, 90, 70, 50, 35, 45, 12, 1]
    d.line((x0, 1300, x0 + 860, 1300), fill=tinta, width=7); d.line((x0, 1300, x0, 330), fill=tinta, width=7); pts = [(x0 + 60 + i * 110, 1300 - v[i] * 9) for i in range(dia + 1)]
    for p0, p1 in zip(pts, pts[1:]): d.line((*p0, *p1), fill=(178, 34, 34), width=10)
    for i, p0 in enumerate(pts): d.ellipse((p0[0] - 14, p0[1] - 14, p0[0] + 14, p0[1] + 14), fill=(178, 34, 34)); d.text((p0[0] - 14, 1320), str(i), font=f2, fill=tinta)
    return im
for dia in (0, 1, 3, 5, 7): salva(caderno(dia), f'caderno{dia}.jpg', 90)
# --- capas e lombadas de livros
T = [('O SONO', 'Oswald.ttf', (28, 60, 104), (240, 232, 214)), ('CÉREBRO', 'Anton.ttf', (150, 36, 34), (246, 238, 222)), ('MARTE', 'Anton.ttf', (196, 92, 40), (250, 240, 224)), ('Bichos do mar', 'AbrilFatface.ttf', (30, 118, 138), (246, 244, 232)), ('A noite', 'PlayfairDisplay.ttf', (34, 36, 58), (232, 206, 130)), ('Aventuras', 'AbrilFatface.ttf', (92, 112, 62), (246, 236, 206)), ('SONHOS', 'Oswald.ttf', (226, 214, 186), (70, 52, 44)), ('Dinossauros', 'Anton.ttf', (62, 96, 70), (244, 226, 150))]
at = Image.new('RGB', (2048, 2048))                       # atlas 4x2: em cada célula 512x1024, capa (0..400) e lombada (408..508)
for k, (t, fo, c, ct) in enumerate(T):
    cel = Image.new('RGB', (512, 1024), c); d = ImageDraw.Draw(cel); f = ImageFont.truetype(F + fo, 10); tam = 10
    while d.textlength(t, font=f) < 320 and tam < 150: tam += 4; f = ImageFont.truetype(F + fo, tam)
    d.rectangle((24, 24, 376, 1000), outline=ct, width=5); d.text((200 - d.textlength(t, font=f) / 2, 150), t, font=f, fill=ct); r = np.random.default_rng(k); 
    for j in range(5): rr = 150 - j * 27; d.ellipse((200 - rr, 640 - rr, 200 + rr, 640 + rr), fill=tuple(int(c[i] + (ct[i] - c[i]) * (.18 + .15 * j)) for i in range(3)))
    fl = ImageFont.truetype(F + fo, 58); lom = Image.new('RGB', (1024, 100), tuple(int(v * .92) for v in c)); dl = ImageDraw.Draw(lom); dl.text((150, 8), t, font=fl, fill=ct); dl.line((60, 0, 60, 100), fill=ct, width=6); dl.line((964, 0, 964, 100), fill=ct, width=6); dl.text((760, 26), 'HRYZ', font=ImageFont.truetype(F + 'Oswald.ttf', 40), fill=ct); cel.paste(lom.rotate(-90, expand=True), (408, 0)); at.paste(cel, (512 * (k % 4), 1024 * (k // 4)))
x = np.asarray(at, np.float32) * (1 + (ruido(2048, 2048, 300)[..., None] - .5) * .1); salva(x, 'livros.jpg', 90)
print('texturas em', O, sorted(os.listdir(O)))
