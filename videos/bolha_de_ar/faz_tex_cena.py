"""aço pintado com ferrugem, marca do capacete, régua de profundidade: faz_tex_cena.py -> blender/tex"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); O = AQ + '/blender/tex/'; os.makedirs(O, exist_ok=True); F = lambda n, t: ImageFont.truetype(AQ + f'/../biblioteca3d/fontes/{n}.ttf', int(t))
def ruido(f, s, n): r = np.random.default_rng(s).random((f, f)); r = np.pad(r, ((0, 1), (0, 1)), 'wrap'); i = Image.fromarray((r * 255).astype(np.uint8)).resize((n + n // f, n + n // f), Image.BICUBIC).crop((0, 0, n, n)); return np.asarray(i, np.float32) / 255
def aco(nome, tinta, N=1024, fer=.56, s=1):
    n = sum(ruido(f, s + k, N) * a for k, (f, a) in enumerate(((6, .34), (16, .28), (48, .2), (160, .12), (400, .06)))); m = np.clip((n - fer) * 16, 0, 1)[..., None]; b = np.clip((n - fer + .045) * 22, 0, 1)[..., None] - m; g = ruido(300, s + 9, N)[..., None]
    c = np.array(tinta) / 255 * (.90 + .14 * ruido(9, s + 7, N)[..., None] + .05 * (g - .5)); fe = np.array([.34, .165, .085]) * (.55 + .8 * ruido(120, s + 8, N)[..., None]); c = c * (1 - m) + fe * m; c = c * (1 - .45 * b.clip(0, 1)); Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)).save(O + nome + '.png')
aco('aco_azul', (74, 128, 164), fer=.62, s=3); aco('aco_branco', (222, 230, 234), fer=.60, s=20); aco('aco_verm', (150, 44, 34), fer=.57, s=40); aco('aco_escuro', (44, 62, 78), fer=.60, s=60)
im = Image.new('RGB', (1024, 256), (248, 192, 24)); d = ImageDraw.Draw(im); d.text((512, 128), 'HRYZ', font=F('Anton', 230), fill=(18, 40, 84), anchor='mm'); im.save(O + 'marca_cap.png')
im = Image.new('RGB', (512, 512), (24, 26, 30)); d = ImageDraw.Draw(im); [d.ellipse([256 - r, 256 - r, 256 + r, 256 + r], outline=(58, 62, 70), width=6) for r in (246, 214, 60)]; d.text((256, 200), 'HRYZ', font=F('Anton', 120), fill=(240, 244, 248), anchor='mm'); d.text((256, 300), 'ANIMATION', font=F('Anton', 62), fill=(110, 190, 240), anchor='mm'); im.save(O + 'marca_reg.png')
im = Image.new('RGB', (256, 2048), (250, 251, 252)); d = ImageDraw.Draw(im)
for k in range(0, 31):
    y = 60 + k * (1928 / 30); g_ = k % 10 == 0; d.line([0, y, 130 if g_ else 90 if k % 5 == 0 else 54, y], fill=(200, 30, 36) if k == 30 else (20, 50, 104), width=12 if g_ else 6)
    if g_ and k: d.text((190, y), str(k), font=F('Anton', 96), fill=(200, 30, 36) if k == 30 else (20, 50, 104), anchor='mm')
im.save(O + 'regua.png'); im = Image.new('RGB', (1024, 384), (24, 84, 156)); d = ImageDraw.Draw(im); d.rectangle([10, 10, 1013, 373], outline=(240, 246, 250), width=10); d.text((512, 150), 'HRYZ', font=F('Anton', 210), fill=(250, 252, 255), anchor='mm'); d.text((512, 300), 'ANIMATION', font=F('Anton', 88), fill=(150, 214, 250), anchor='mm'); im.save(O + 'placa.png')
for f in ('grade', 'grade_noite'): Image.open(AQ + f'/../raio_cabeca/blender/tex/{f}.png').save(O + f + '.png')
