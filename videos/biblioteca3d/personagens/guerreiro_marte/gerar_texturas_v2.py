"""Texturas que repetem do Guerreiro de Marte (v2): fibra de carbono, tecido tático (ripstop), metal escovado e a tela do pulso.
Uso: python3 gerar_texturas_v2.py → gerado/*.png"""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
os.makedirs('gerado', exist_ok=True)
R = np.random.default_rng(5)
N = 512
y, x = np.mgrid[0:N, 0:N] / N
# fibra de carbono 2x2 (sarja): faixas que alternam a direção, brilho anisotrópico simulado na cor
k = 16; cx, cy = (x * k) % 1, (y * k) % 1; cel = (np.floor(x * k) + np.floor(y * k)) % 2
fio = np.where(cel == 0, np.sin(cy * np.pi), np.sin(cx * np.pi)) ** 0.6
c = 0.10 + 0.10 * fio + 0.015 * R.standard_normal((N, N))
Image.fromarray((np.clip(np.stack([c, c, c * 1.04], 2), 0, 1) * 255).astype(np.uint8)).save('gerado/carbono.png')
# relevo do carbono (para o normal map)
gz, gx = np.gradient(fio * 0.5)
nrm = np.dstack([-gx * 6, gz * 6, np.ones_like(fio)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
Image.fromarray(((nrm * 0.5 + 0.5) * 255).astype(np.uint8)).save('gerado/carbono_n.png')
# tecido tático ripstop: trama fina + grade de reforço a cada 1/8
tr = 0.5 + 0.5 * np.sin(x * 2 * np.pi * 96) * np.sin(y * 2 * np.pi * 96)
grade = ((x * 8) % 1 < 0.03) | ((y * 8) % 1 < 0.03)
t = 0.09 + 0.025 * tr + 0.03 * grade + 0.01 * R.standard_normal((N, N))
Image.fromarray((np.clip(np.stack([t, t * 1.02, t * 1.06], 2), 0, 1) * 255).astype(np.uint8)).save('gerado/tecido.png')
h = 0.6 * tr + 1.2 * grade
gz, gx = np.gradient(h)
nrm = np.dstack([-gx * 2, gz * 2, np.ones_like(h)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
Image.fromarray(((nrm * 0.5 + 0.5) * 255).astype(np.uint8)).save('gerado/tecido_n.png')
# lona verde-oliva das bolsas
o = 0.5 + 0.5 * np.sin(x * 2 * np.pi * 120) * np.sin(y * 2 * np.pi * 120)
ol = np.stack([0.20 + 0.03 * o, 0.22 + 0.03 * o, 0.14 + 0.02 * o], 2) + 0.012 * R.standard_normal((N, N, 1))
Image.fromarray((np.clip(ol, 0, 1) * 255).astype(np.uint8)).save('gerado/oliva.png')
# tela holográfica do pulso (azul-ciano), com a marca
im = Image.new('RGB', (512, 320), (4, 18, 26)); d = ImageDraw.Draw(im)
f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 34); f2 = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 22)
d.text((24, 16), 'HRYZ · MARS', font=f, fill=(90, 230, 255))
for i, (r, g, b) in enumerate(((255, 120, 60), (90, 230, 255), (90, 230, 255))): d.rectangle([24, 80 + i * 52, 110, 120 + i * 52], outline=(r, g, b), width=4)
for i in range(6): d.rectangle([140, 84 + i * 34, 140 + int(R.uniform(80, 330)), 100 + i * 34], fill=(40, 170, 210))
d.text((24, 270), 'O2 98%  ·  TEMP -63°C', font=f2, fill=(160, 240, 255))
im.save('gerado/tela_pulso.png'); print('ok')
