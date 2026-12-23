"""Texturas da cena mar3d tiradas das fotos reais creditadas (rodar depois de placas.py): casca do caracol-cone desenrolada e pele do peixe-pedra.
Uso: python3 texturas_mar.py  -> midia/tex/concha.jpg, midia/tex/pedra.jpg"""
import os
import numpy as np
from PIL import Image, ImageEnhance, ImageOps
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('midia/tex', exist_ok=True)
im = np.asarray(Image.open('midia/placas/i_cone_10.jpg').convert('RGB')).astype(float)
A, B = np.array([1314, 250.]), np.array([962, 1150.])            # topo e ponta da concha na foto
ax = B - A; L = np.hypot(*ax); ax /= L; pe = np.array([-ax[1], ax[0]])
prof = lambda v: np.interp(v, [0, .05, .12, .3, .5, .7, .85, .95, 1], [70, 190, 292, 300, 262, 205, 150, 105, 60]) * 0.93
out = np.zeros((1024, 512, 3))
for j in range(1024):
    v = .03 + j / 1023 * .94; a = np.linspace(-.92, .92, 512); p = A + ax * v * L + np.outer(np.sin(a) * prof(v), pe)
    out[j] = im[np.clip(p[:, 1], 0, im.shape[0] - 1).astype(int), np.clip(p[:, 0], 0, im.shape[1] - 1).astype(int)]
o = Image.fromarray(out.astype('uint8')); w = Image.new('RGB', (1024, 1024)); w.paste(o, (0, 0)); w.paste(ImageOps.mirror(o), (512, 0))
ImageEnhance.Color(w).enhance(1.25).save('midia/tex/concha.jpg', quality=93)
p = Image.open('midia/placas/i_pedra_08.jpg').convert('RGB').crop((1150, 30, 2250, 1130)).resize((1024, 1024))
ImageOps.autocontrast(p, cutoff=1).save('midia/tex/pedra.jpg', quality=93)
