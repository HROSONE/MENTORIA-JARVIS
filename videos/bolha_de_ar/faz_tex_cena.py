"""aço pintado com ferrugem, marca do capacete, régua de profundidade: faz_tex_cena.py -> blender/tex"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); O = AQ + '/blender/tex/'; os.makedirs(O, exist_ok=True); F = lambda n, t: ImageFont.truetype(AQ + f'/../biblioteca3d/fontes/{n}.ttf', int(t))
def ruido(f, s, n): r = np.random.default_rng(s).random((f, f)); r = np.pad(r, ((0, 1), (0, 1)), 'wrap'); i = Image.fromarray((r * 255).astype(np.uint8)).resize((n + n // f, n + n // f), Image.BICUBIC).crop((0, 0, n, n)); return np.asarray(i, np.float32) / 255
def aco(nome, tinta, N=1024, fer=.56, s=1):
    n = sum(ruido(f, s + k, N) * a for k, (f, a) in enumerate(((6, .34), (16, .28), (48, .2), (160, .12), (400, .06)))); m = np.clip((n - fer) * 16, 0, 1)[..., None]; b = np.clip((n - fer + .045) * 22, 0, 1)[..., None] - m; g = ruido(300, s + 9, N)[..., None]
    c = np.array(tinta) / 255 * (.90 + .14 * ruido(9, s + 7, N)[..., None] + .05 * (g - .5)); fe = np.array([.34, .165, .085]) * (.55 + .8 * ruido(120, s + 8, N)[..., None]); c = c * (1 - m) + fe * m; c = c * (1 - .45 * b.clip(0, 1)); Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)).save(O + nome + '.png')
aco('aco_azul', (74, 128, 164), fer=.62, s=3); aco('aco_branco', (222, 230, 234), fer=.70, s=20); aco('aco_verm', (150, 44, 34), fer=.57, s=40); aco('aco_escuro', (44, 62, 78), fer=.60, s=60)
im = Image.new('RGB', (1024, 256), (248, 192, 24)); d = ImageDraw.Draw(im); d.text((512, 128), 'HRYZ', font=F('Anton', 230), fill=(18, 40, 84), anchor='mm'); im.save(O + 'marca_cap.png')
im = Image.new('RGB', (512, 512), (24, 26, 30)); d = ImageDraw.Draw(im); [d.ellipse([256 - r, 256 - r, 256 + r, 256 + r], outline=(58, 62, 70), width=6) for r in (246, 214, 60)]; d.text((256, 200), 'HRYZ', font=F('Anton', 120), fill=(240, 244, 248), anchor='mm'); d.text((256, 300), 'ANIMATION', font=F('Anton', 62), fill=(110, 190, 240), anchor='mm'); im.save(O + 'marca_reg.png')
im = Image.new('RGB', (370, 2048), (250, 251, 252)); d = ImageDraw.Draw(im)
for k in range(0, 31):
    y = 60 + k * (1928 / 30); g_ = k % 10 == 0; d.line([0, y, 130 if g_ else 90 if k % 5 == 0 else 54, y], fill=(200, 30, 36) if k == 30 else (20, 50, 104), width=12 if g_ else 6)
    if g_ and k: d.text((248, y if k < 30 else y - 86), str(k), font=F('Anton', 190), fill=(200, 30, 36) if k == 30 else (20, 50, 104), anchor='mm')
im.save(O + 'regua.png'); im = Image.new('RGB', (1024, 384), (24, 84, 156)); d = ImageDraw.Draw(im); d.rectangle([10, 10, 1013, 373], outline=(240, 246, 250), width=10); d.text((512, 150), 'HRYZ', font=F('Anton', 210), fill=(250, 252, 255), anchor='mm'); d.text((512, 300), 'ANIMATION', font=F('Anton', 88), fill=(150, 214, 250), anchor='mm'); im.save(O + 'placa.png')
for f in ('grade', 'grade_noite'): Image.open(AQ + f'/../raio_cabeca/blender/tex/{f}.png').save(O + f + '.png')
# relógio de parede do navio, rótulo da garrafa, azulejo do banheiro
im = Image.new('RGB', (1024, 1024), (240, 244, 246)); d = ImageDraw.Draw(im)
for k in range(60): a = np.radians(k * 6); r0 = 420 if k % 5 == 0 else 446; d.line([512 + r0 * np.sin(a), 512 - r0 * np.cos(a), 512 + 476 * np.sin(a), 512 - 476 * np.cos(a)], fill=(20, 40, 80), width=16 if k % 5 == 0 else 6)
for k in range(1, 13): a = np.radians(k * 30); d.text((512 + 352 * np.sin(a), 512 - 352 * np.cos(a)), str(k), font=F('Anton', 110), fill=(20, 40, 80), anchor='mm')
d.text((512, 660), 'HRYZ', font=F('Anton', 90), fill=(30, 110, 200), anchor='mm'); im.save(O + 'relogio.png')
im = Image.new('RGB', (2048, 512), (196, 22, 30)); d = ImageDraw.Draw(im); d.rectangle([0, 40, 2048, 62], fill=(250, 250, 250)); d.rectangle([0, 450, 2048, 472], fill=(250, 250, 250)); [(d.text((x, 225), 'HRYZ', font=F('Anton', 230), fill=(255, 255, 255), anchor='mm'), d.text((x, 385), 'COLA', font=F('Anton', 96), fill=(255, 226, 130), anchor='mm')) for x in (512, 1536)]; im.save(O + 'rotulo.png')
N = 1024; n = ruido(40, 5, N)[..., None] * .06 + .94; a = np.full((N, N, 3), (214, 232, 240), np.float32) / 255 * n; g = np.zeros((N, N), bool); [g.__setitem__((slice(None), slice(k * 256, k * 256 + 8)), True) for k in range(4)]; [g.__setitem__((slice(k * 256, k * 256 + 8), slice(None)), True) for k in range(4)]; a[g] = (.42, .52, .58); Image.fromarray((a * 255).clip(0, 255).astype(np.uint8)).save(O + 'azulejo.png')
# Terra da cena 16: foto da NASA (marte_volta/midia) com o mar mais azul e as nuvens por cima
_M = os.path.dirname(os.path.abspath(__file__)) + '/../marte_volta/midia/'
if os.path.exists(_M + 'terra_cor.jpg'):
    a = np.asarray(Image.open(_M + 'terra_cor.jpg').resize((4096, 2048), Image.LANCZOS), np.float32) / 255; n = np.asarray(Image.open(_M + 'terra_nuvens.jpg').convert('L').resize((4096, 2048), Image.LANCZOS), np.float32) / 255
    mar = np.clip((a[..., 2] - a[..., 0]) * 6 - .1, 0, 1) * np.clip((.35 - a.mean(2)) * 8, 0, 1); a = np.clip(a * 1.25, 0, 1); a = a * (1 - mar[..., None]) + (a * .5 + np.array([.02, .20, .42]) * .8) * mar[..., None]; c = np.clip((n - .25) * 1.1, 0, .85)[..., None]; a = a * (1 - c) + c * .95
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(os.path.dirname(os.path.abspath(__file__)) + '/blender/tex/terra.jpg', quality=93)
