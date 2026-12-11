"""Texturas do Guerreiro de Marte v3 (traje HRYZ branco e azul): roda as do v2 e acrescenta
placa branca com riscos e desgaste (placa.png) e couro marrom do cinto e das bolsas (couro.png).
Uso: python3 gerar_texturas_v3.py → gerado/*.png"""
import numpy as np, os, runpy
from PIL import Image, ImageDraw, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__)); os.chdir(AQUI)
runpy.run_path(os.path.join(AQUI, 'gerar_texturas_v2.py'))
R = np.random.default_rng(11); N = 1024
# placa: branco levemente quente, manchas suaves de sujeira e riscos finos (como na folha de referência)
base = np.full((N, N, 3), (0.86, 0.865, 0.86))
ruido = np.array(Image.fromarray((R.random((64, 64)) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC)) / 255.0
base *= (0.93 + 0.07 * ruido)[..., None]
im = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
for _ in range(260):
    x, y = R.uniform(0, N, 2); a = R.uniform(0, np.pi); l = R.uniform(6, 34)
    c = int(R.uniform(95, 150)); d.line([(x, y), (x + np.cos(a) * l, y + np.sin(a) * l)], fill=(c, c - 4, c - 10), width=int(R.integers(1, 3)))
for _ in range(40):
    x, y = R.uniform(0, N, 2); r = R.uniform(2, 6); c = int(R.uniform(70, 110)); d.ellipse([x - r, y - r, x + r, y + r], fill=(c, c - 6, c - 12))
im = im.filter(ImageFilter.GaussianBlur(0.6)); im.save('gerado/placa.png')
# couro marrom: grão fino + variação
g = np.array(Image.fromarray((R.random((256, 256)) * 255).astype(np.uint8)).resize((512, 512), Image.BICUBIC)) / 255.0
f = R.random((512, 512)) * 0.06
c = np.stack([0.20 + 0.06 * g + f, 0.15 + 0.045 * g + f * 0.8, 0.10 + 0.03 * g + f * 0.6], 2)
Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save('gerado/couro.png'); print('ok v3')
