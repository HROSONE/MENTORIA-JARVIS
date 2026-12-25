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
