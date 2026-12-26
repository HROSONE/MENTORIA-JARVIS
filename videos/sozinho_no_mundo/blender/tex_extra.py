"""texturas das cenas de rua à noite, quartel e shopping: roda no python com PIL"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os
T = os.path.dirname(os.path.abspath(__file__)) + '/tex/'; FO = os.path.abspath(T + '../../../biblioteca3d/fontes'); r = np.random.default_rng(4)
def cortina(nome, cor, seed):
    r = np.random.default_rng(seed); W, H = 700, 520; x = np.linspace(0, 1, W); y = np.linspace(0, 1, H)[:, None]; d = .5 + .5 * np.sin(x * 2 * np.pi * (11 + r.random() * 3) + 1.4 * np.sin(x * 9 + r.random() * 6)); d = d ** 1.6; g = np.exp(-((x - .5) / .55) ** 2 - ((y - .32) / .75) ** 2); v = (.38 + .62 * d) * (.35 + .75 * g); v = v * (1 + r.normal(0, .012, (H, W))); im = np.clip(v[..., None] * np.array(cor), 0, 255).astype('uint8'); Image.fromarray(im).filter(ImageFilter.GaussianBlur(1)).save(T + nome)
for i, c in enumerate(((255, 190, 104), (255, 208, 140), (255, 168, 86), (236, 214, 176))): cortina(f'cort_luz{i}.png', c, i)
def letreiro(nome, txt, W, H, cor, fundo, fonte, tam):
    im = Image.new('RGB', (W, H), fundo); d = ImageDraw.Draw(im); f = ImageFont.truetype(fonte, tam); b = d.textbbox((0, 0), txt, font=f); d.text(((W - b[2] - b[0]) / 2, (H - b[3] - b[1]) / 2), txt, font=f, fill=cor); im.save(T + nome)
F = [os.path.join(FO, f) for f in sorted(os.listdir(FO)) if f.lower().endswith(('ttf', 'otf'))]; print([os.path.basename(f) for f in F]); a = next((f for f in F if 'anton' in f.lower() or 'bebas' in f.lower() or 'oswald' in f.lower()), F[0]); letreiro('bombeiros.png', 'BOMBEIROS', 1400, 260, (245, 240, 230), (150, 16, 14), a, 200); letreiro('shopping.png', 'HRYZ SHOPPING', 1600, 240, (236, 240, 244), (30, 36, 48), a, 170)
