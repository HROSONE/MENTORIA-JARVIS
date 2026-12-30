#!/usr/bin/env python3
"""Texturas de FOTO para a fase das formigas, a partir dos assets CC0 do Poly Haven (https://polyhaven.com/license).
Uso: python3 forja_real.py PASTA_TEXTURAS PASTA_MODELOS PASTA_CEUS  ->  jogo/real/*.webp
  mat_*.webp     cor em RGB e altura do relevo no alfa (0,5 a 1), repetem sem emenda; nm_*.webp é o relevo fino; mat_*_p.webp é a versão de metade para o nível Leve
  folhas.webp    8 células 256 x 512 (4 x 2): folha verde A, B, C, amarela, laranja, folha larga com furinhos, pétala, folha larga lisa. Cada linha da foto é esticada até a borda:
                 a malha geoFolha já tem o contorno, então não precisa de transparência
  m_*.webp       cor dos modelos escaneados (alfa = recorte, quando é planta); n_*.webp relevo
  ceu.webp       jardim real, girado para o sol bater com a luz do jogo"""
import sys, os, glob, cv2, numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
TX, MD, CE = sys.argv[1:4]; SAI = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jogo', 'real'); os.makedirs(SAI, exist_ok=True)
abre = lambda f: np.asarray(Image.open(f).convert('RGB'), np.float32) / 255
def cinza(f):
    i = Image.open(f); a = np.asarray(i, np.float32); a = a if a.ndim == 2 else a[..., 0]; a = a - np.percentile(a, 1); return np.clip(a / max(1e-6, np.percentile(a, 99)), 0, 1)
def grava(c, nome, a=None, q=80, tam=None, alfa=90):
    x = np.clip(c if a is None else np.dstack([c, a]), 0, 1); i = Image.fromarray((x * 255 + .5).astype(np.uint8)); i = i.resize(tam, Image.LANCZOS) if tam else i; i.save(os.path.join(SAI, nome + '.webp'), quality=q, method=4, alpha_quality=alfa, exact=a is not None)
# material: [foto, brilho médio desejado, saturação, contraste, quanto tirar das manchas grandes]
M = {'casca': ('bark_brown_02', .34, .75, 1.1, .75), 'madeira': ('wood_table_worn', .46, .72, 1.05, .3), 'veio': ('wood_table_001', .42, .6, .9, .3), 'cimento': ('granular_concrete', .5, .6, 1.15, .3), 'calcada': ('concrete_floor_worn_001', .56, .5, 1.5, .4),
     'reboco': ('plastered_wall', .72, .8, 1.25, .4), 'parede': ('painted_plaster_wall', .8, .35, .8, .5), 'piso': ('floor_tiles_06', .62, .7, 1.05, 0), 'pedra': ('rock_boulder_dry', .5, .8, 1, .4), 'grama': ('leafy_grass', .36, .9, 1.1, .5), 'musgo': ('moss_wood', .33, .8, 1, .5), 'tijolo': ('red_brick_03', .4, .8, 1, .3), 'solo': ('dry_ground_rocks', .42, .72, 1.1, .5)}
def borra(a, s):
    f = np.fft.fft2(a, axes=(0, 1)); y = np.fft.fftfreq(a.shape[0])[:, None, None]; x = np.fft.fftfreq(a.shape[1])[None, :, None]; return np.real(np.fft.ifft2(f * np.exp(-2 * (np.pi * s) ** 2 * (x * x + y * y)), axes=(0, 1)))
for k, (f, br, sat, con, man) in M.items():
    c = abre(f'{TX}/{f}_diff.jpg'); h = cinza(f'{TX}/{f}_disp.jpg'); l = c.mean((0, 1), keepdims=True)
    if man: c = c - (borra(c, 90) - l) * man
    g = (c * [.3, .59, .11]).sum(2, keepdims=True); c = g + (c - g) * sat; m = float(g.mean()); c = ((c - m) * con + m) * br / m
    grava(abre(f'{TX}/{f}_nor_gl.jpg'), 'nm_' + k, None, 74, (512, 512))
    grande = 1024 if k in ('tijolo', 'solo', 'casca', 'madeira', 'calcada', 'parede', 'piso') else 512
    for n, t in ((grande, ''), (grande // 2, '_p')): grava(c, 'mat_' + k + t, .5 + .5 * h, 68, (n, n), 12)
# folhas de foto: acha a peça no recorte, endireita pelo eixo maior e estica cada linha até a borda
def folha(mod, caixa, gira=0, inverte=False):
    c = np.asarray(Image.open(glob.glob(f'{MD}/{mod}/textures/*diff*')[0]).convert('RGB').crop(caixa)); a = Image.open(f'{MD}/{mod}/alfa.png'); a = Image.fromarray((cinza(f'{MD}/{mod}/alfa.png') * 255).astype(np.uint8)) if a.mode not in ('L',) else a
    a = np.asarray(a.crop(caixa)).copy(); _, r, e, _ = cv2.connectedComponentsWithStats((a > 128).astype(np.uint8)); k = 1 + e[1:, 4].argmax(); m = r == k; a[cv2.dilate(m.astype(np.uint8), np.ones((3, 3))) == 0] = 0
    ys, xs = np.nonzero(m); p = np.stack([xs - xs.mean(), ys - ys.mean()]); w, v = np.linalg.eigh(p @ p.T); d = v[:, 1]; ang = np.degrees(np.arctan2(d[1], d[0]))
    q = lambda i: i.rotate(ang + 90 + gira + (180 if inverte else 0), expand=True, resample=Image.BICUBIC); im = np.asarray(q(Image.fromarray(np.dstack([c, a])).resize((c.shape[1] * 3, c.shape[0] * 3), Image.LANCZOS)), np.float32) / 255; m = im[..., 3] > .6
    n = m.sum(1); L = np.nonzero(n > n.max() * .14)[0]; y0, y1 = L[0], L[-1]; W = np.zeros((512, 256, 3), np.float32)
    for y in range(512):
        s = int(round(y0 + (y1 - y0) * y / 511)); x = np.nonzero(m[s])[0]
        if len(x) < 4: W[y] = W[y - 1]; continue
        k = x[0] + 2 + (x[-1] - x[0] - 4) * (np.arange(256) / 255); W[y] = np.stack([np.interp(k, np.arange(im.shape[1]), im[s, :, q2]) for q2 in range(3)], 1)
    return W
P = 'periwinkle_plant'; F = [folha(P, (325, 800, 630, 1010)), folha(P, (610, 800, 910, 1010)), folha(P, (145, 210, 260, 430), 0), folha(P, (145, 430, 300, 715)), folha(P, (755, 140, 990, 265)), folha('weed_plant_02', (420, 780, 890, 1024)), None, folha('weed_plant_02', (150, 480, 660, 800))]
pt = np.asarray(Image.open(glob.glob(f'{MD}/{P}/textures/*diff*')[0]).convert('RGB').crop((318, 258, 392, 352)).resize((256, 512), Image.LANCZOS), np.float32) / 255
for y in range(512): x = np.nonzero(pt[y].sum(1) > .6)[0]; pt[y] = np.stack([np.interp(np.linspace(x[0] + 4, x[-1] - 4, 256), np.arange(256), pt[y, :, q]) for q in range(3)], 1) if len(x) > 20 else pt[y - 1]
F[6] = pt
A = np.zeros((1024, 1024, 3), np.float32)
for i, f in enumerate(F): A[i // 4 * 512:i // 4 * 512 + 512, i % 4 * 256:i % 4 * 256 + 256] = f
grava(A, 'folhas', None, 84)
# modelos
for k, mod in dict(bolo='strawberry_chocolate_cake', croissant='croissant', maca='food_apple_01', lima='food_lime_01', banana='bananas', cha='tea_set_01', tabua='wooden_cutting_board', jarro='jug_01', vaso='planter_pot_clay', tufo='grass_medium_01', grama='grass_bermuda_01', dente='dandelion_01', musgo='moss_01', galho='dry_branches_medium_01').items():
    c = abre(glob.glob(f'{MD}/{mod}/textures/*diff*')[0]); al = f'{MD}/{mod}/alfa.png'; t = (1024, 1024) if k in ('bolo', 'grama', 'tufo') else (512, 512)
    grava(c, 'm_' + k, np.asarray(Image.open(al).convert('I'), np.float32) / max(1, np.asarray(Image.open(al).convert('I')).max()) if os.path.exists(al) else None, 82, t)
    if k in ('bolo', 'croissant', 'banana', 'tabua'): grava(abre(glob.glob(f'{MD}/{mod}/textures/*nor_gl*')[0]), 'n_' + k, None, 80, (512, 512))
c = Image.open(f'{CE}/symmetrical_garden_02.jpg').convert('RGB').resize((2048, 1024), Image.LANCZOS); a = np.asarray(c, np.float32) / 255; alto = a[:180].sum(2); u = np.unravel_index(borra(alto[..., None], 6)[..., 0].argmax(), alto.shape)[1]; a = np.roll(a, int(.4017 * 2048 - u), 1); grava(a, 'ceu', None, 82)
print('sol na coluna', u); print(sum(os.path.getsize(f) for f in glob.glob(SAI + '/*')) // 1024, 'KB')
