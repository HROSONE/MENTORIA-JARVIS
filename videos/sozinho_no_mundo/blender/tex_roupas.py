"""Roupas do Henrizinho pintadas nas texturas do ator: pijama de hospital (camisa, calça) e pantufa. uso: python3 tex_roupas.py"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
A = os.path.dirname(os.path.abspath(__file__)); T = A + '/../../sete_dias_sem_dormir/three/ator/'; S = A + '/tex/'
def le(f): return np.asarray(Image.open(T + f).convert('RGB'), np.float32)
def estampa(n, passo=46):
    """losanguinhos azuis bem pequenos, alternados, como nos pijamas de hospital"""
    im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im); r = passo * .11
    for j, y in enumerate(range(0, n + passo, passo // 2)):
        for x in range((j % 2) * passo // 2, n + passo, passo): d.polygon([(x, y - r * 1.5), (x + r, y), (x, y + r * 1.5), (x - r, y)], fill=255)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), np.float32)[..., None] / 255
FUNDO, AZUL = np.array([176, 205, 216], np.float32), np.array([74, 122, 158], np.float32)
def camisa():
    a = le('camiseta.webp'); n = a.shape[0]; fora = a.sum(2) < 30; lum = (a[..., 0] / 176); lum[a[..., 1] > 70] = 1; e = n / 700; lum[int(250 * e):int(310 * e), int(130 * e):int(220 * e)] = 1; lum = lum.clip(.5, 1.15)[..., None]; k = estampa(n)
    o = FUNDO * (1 - k) + AZUL * k; im = Image.fromarray((o * lum).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); cx = 175 * e                      # carcela com botões na frente
    d.line((cx - 9 * e, 172 * e, cx - 9 * e, 690 * e), fill=(120, 152, 170), width=3); d.line((cx + 9 * e, 172 * e, cx + 9 * e, 690 * e), fill=(134, 166, 182), width=2)
    for y in range(200, 690, 70): d.ellipse((cx - 4 * e, (y - 4) * e, cx + 4 * e, (y + 4) * e), fill=(232, 236, 236), outline=(104, 128, 142), width=2); d.ellipse((cx - 1.1 * e, (y - 1.1) * e, cx + 1.1 * e, (y + 1.1) * e), fill=(90, 110, 124))
    o = np.asarray(im).copy(); o[fora] = FUNDO * .8; Image.fromarray(o).save(S + 'pijama_camisa.png')
def calca():
    a = le('roupa.webp'); n = a.shape[0]; g = a.mean(2); b = np.asarray(Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32); lum = (1 + (g - b) / 255 * .35).clip(.8, 1.1)[..., None]; k = estampa(n); Image.fromarray(((FUNDO * (1 - k) + AZUL * k) * lum).clip(0, 255).astype(np.uint8)).save(S + 'pijama_calca.png')
def pantufa():
    r = np.random.default_rng(2); n = 512; m = np.asarray(Image.fromarray((r.random((128, 128)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), np.float32)[..., None] / 255; Image.fromarray((np.array([112, 158, 190], np.float32) * (.88 + .2 * m)).clip(0, 255).astype(np.uint8)).save(S + 'pantufa.png')
camisa(); calca(); pantufa(); print('ok', os.listdir(S))
def moletom():
    """malha roxa mesclada com HRYZ no peito (frente na metade esquerda da imagem, costas na direita)"""
    from PIL import ImageFont
    import glob
    n = 2048; r = np.random.default_rng(5); b = lambda k, s: np.asarray(Image.fromarray((np.random.default_rng(s).random((k, k)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), np.float32) / 255
    lum = .90 + .16 * b(24, 1) + .10 * (b(400, 2) - .5) + .16 * (r.random((n, n)) - .5); lum *= 1 + .05 * np.sin(np.arange(n) * 2 * np.pi / 7)[None, :]; o = np.array([92, 52, 138], np.float32) * lum[..., None]; im = Image.fromarray(o.clip(0, 255).astype(np.uint8)); m = Image.new('L', (n, n), 0)
    f = sorted(glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf', recursive=True))[0]; q = Image.new('L', (1200, 400), 0); ImageDraw.Draw(q).text((600, 200), 'HRYZ', font=ImageFont.truetype(f, 260), fill=255, anchor='mm'); q = q.crop(q.getbbox()); z0, z1 = np.load(A + '/moletom.npz')['z']; w = int(.135 * .55 * n); h = int(.042 / (z1 - z0) * n); cy = int((1 - (.992 - z0) / (z1 - z0)) * n); m.paste(q.resize((w, h), Image.LANCZOS), (int(.25 * n - w / 2), cy - h // 2))
    k = np.asarray(m, np.float32)[..., None] / 255 * .94; o = np.asarray(im, np.float32) * (1 - k) + np.array([236, 232, 240], np.float32) * k; Image.fromarray(o.clip(0, 255).astype(np.uint8)).save(S + 'moletom.png')
moletom()
