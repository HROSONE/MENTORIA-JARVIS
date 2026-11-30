"""Texturas do planeta Marte visto do espaço (4096 × 2048, equirretangular) a partir de dados reais (domínio público):
  - cor: mosaico colorido global da Viking (NASA/USGS MDIM 2.1);
  - relevo: modelo de elevação global MOLA/HRSC (NASA MGS + ESA Mars Express, USGS) → normal map;
  - detalhe fino (crateras pequenas e rugosidade) procedural, porque os mosaicos baixados têm 1024 px.
Os arquivos-fonte vêm da pasta do terreno (../marte_superficie/gerado/nasa, baixados por gerar_terreno_marte.py).
Uso: python3 gerar_planeta_marte_nasa.py → gerado/marte_cor.jpg e gerado/marte_normal.png; depois blender -b -P criar_planeta_marte.py"""
import os, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
AQUI = os.path.dirname(os.path.abspath(__file__)); NASA = os.path.join(AQUI, '..', 'marte_superficie', 'gerado', 'nasa')
os.makedirs(os.path.join(AQUI, 'gerado'), exist_ok=True)
W, H = 4096, 2048
R = np.random.default_rng(1976)
cor = np.asarray(Image.open(os.path.join(NASA, 'usgs_viking_mdim21_color.jpg')).convert('RGB').resize((W, H), Image.LANCZOS), np.float32) / 255
dem = np.asarray(Image.open(os.path.join(NASA, 'usgs_mola_hrsc_dem.jpg')).convert('L').resize((W, H), Image.BICUBIC), np.float32) / 255
dem = gaussian_filter(dem, 3.2)                                                    # o JPEG do MOLA tem blocos 8x8: alisa antes de derivar
# detalhe: ruído fractal periódico (FFT) e crateras pequenas na lei de potência
f = np.fft.fftfreq(W)[None, :]; g = np.fft.fftfreq(H)[:, None]; fr = np.hypot(f, g * 2) + 1e-6
det = np.fft.ifft2(np.fft.fft2(R.standard_normal((H, W))) * fr ** -1.7 * (fr > 0.004)).real; det /= det.std()
lat = (0.5 - (np.arange(H) + 0.5) / H)[:, None] * np.pi
cra = np.zeros((H, W), np.float32)
for _ in range(2600):
    D = (3 ** -2 - R.random() * (3 ** -2 - 60 ** -2)) ** -0.5          # 3 a 60 px
    cx, cy = R.uniform(0, W), R.uniform(H * 0.06, H * 0.94)
    sx = D / max(0.2, np.cos(lat[int(cy), 0]))                          # a projeção estica perto dos polos
    x0, x1, y0, y1 = int(cx - sx * 1.6), int(cx + sx * 1.6) + 1, int(max(0, cy - D * 1.6)), int(min(H, cy + D * 1.6)) + 1
    xs = np.arange(x0, x1) % W; yy, xx = np.mgrid[y0:y1, 0:len(xs)]
    r = np.hypot((xx + x0 - cx) / sx, (yy - cy) / D)
    cra[y0:y1][:, xs] += np.where(r < 1, -(1 - r ** 2), 0.25 * np.exp(-((r - 1.05) / 0.18) ** 2)) * (D / 60) ** 0.5
alt = dem * 6.0 + det * 0.018 + cra * 0.06
# normal map (tangente, OpenGL): derivadas em longitude (corrigida por cos(lat)) e latitude
gy, gx = np.gradient(alt)
gx = gx / np.maximum(np.cos(lat), 0.15)
n = np.dstack([-gx * 10, gy * 10, np.ones_like(alt)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(os.path.join(AQUI, 'gerado', 'marte_normal.png'))
# cor: Viking + leve variação do detalhe; o fundo das crateras um pouco mais escuro
cor = gaussian_filter(cor, (1.2, 1.2, 0))
# níveis e saturação: o mosaico da Viking vem desbotado (rosado); as fotos do Hubble mostram ocre-ferrugem
cinza = cor.mean(axis=2, keepdims=True); cor = np.clip(cinza + (cor - cinza) * 1.45, 0, 1); cor = np.clip((cor - 0.06) * 1.18, 0, 1) ** 1.08
cor = cor * (1 + 0.06 * np.clip(det, -2.5, 2.5)[..., None] * 0.5) * (1 + 0.18 * np.clip(cra, -1, 0.3)[..., None])
Image.fromarray((np.clip(cor, 0, 1) * 255).astype(np.uint8)).save(os.path.join(AQUI, 'gerado', 'marte_cor.jpg'), quality=92)
print('ok')
