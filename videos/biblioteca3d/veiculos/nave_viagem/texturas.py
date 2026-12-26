"""Texturas da nave de viagem: casco branco com chapas, rebites e a marca; manta dourada; células solares. Uso: python3 texturas.py (gera tex/)"""
import numpy as np, cv2, os, glob
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); T = A + '/tex/'; R = np.random.default_rng(7)
def fbm(h, w, e=1.7, s=0):
    r = np.random.default_rng(s); f = np.hypot(np.fft.fftfreq(h)[:, None] * h / w, np.fft.fftfreq(w)[None]) + 1e-5; n = np.fft.ifft2(np.fft.fft2(r.standard_normal((h, w))) * f ** -e * (f > 2 / w)).real; return (n / n.std()).astype(np.float32)
def normal(a, k): gx, gy = cv2.Sobel(a, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(a, cv2.CV_32F, 0, 1, ksize=3); N = np.dstack([-gx * k, gy * k, np.ones_like(a)]); N /= np.linalg.norm(N, axis=2, keepdims=True); return Image.fromarray(((N * .5 + .5) * 255).astype(np.uint8))
fonte = lambda t: ImageFont.truetype(next(f for f in glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) if 'LiberationSans-Bold.' in f or 'DejaVuSans-Bold.' in f), t)
# casco: 4096 (volta) x 2048 (comprimento)
W, H = 4096, 2048; alt = np.ones((H, W), np.float32); tom = np.zeros((H, W), np.float32); ys = [0]
while ys[-1] < H: ys.append(ys[-1] + int(R.choice([128, 192, 256])))
for a, b in zip(ys, ys[1:]):
    n = int(R.choice([8, 12, 16])); d = R.integers(0, W // n)
    for k in range(n + 1):
        x0, x1 = k * W // n - d, (k + 1) * W // n - d; tom[a:b, max(0, x0):max(0, x1)] = R.normal(0, 1); cv2.line(alt, (x0, a), (x0, b), 0, 3)
        for q in range(a + 14, b - 8, 22): [cv2.circle(alt, (x0 + e, q), 3, 1.5, -1) for e in (-12, 12)]
    cv2.line(alt, (0, a), (W, a), 0, 4)
suj = fbm(H, W, 1.6, 3); cor = np.dstack([np.full((H, W), v, np.float32) for v in (232, 235, 238)]) + (tom * 4 + suj * 2.5)[..., None]; cor *= (.72 + .28 * np.clip(cv2.GaussianBlur(alt, (0, 0), 1.2), 0, 1))[..., None]
im = Image.fromarray(np.clip(cor, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
for y0, y1, c in ((250, 292, (84, 176, 226)), (300, 310, (40, 52, 66)), (1770, 1790, (84, 176, 226))): d.rectangle((0, y0, W, y1), fill=c)
for k in range(4):   # a marca em quatro lados, sempre de pé vista de qualquer lado
    t = Image.new('RGBA', (1350, 330), (0, 0, 0, 0)); q = ImageDraw.Draw(t); q.text((0, -30), 'HRYZ', font=fonte(270), fill=(34, 42, 54, 255)); q.text((722, 84), 'ANIMATION', font=fonte(100), fill=(52, 140, 200, 255)); t = t.rotate(-90 if k in (1, 2) else 90, expand=True); im.paste(t, (k * 1024 + 512 - 165, 375), t)
im.save(T + 'casco.jpg', quality=93); normal(np.clip(alt, 0, 1.5), 1.1).save(T + 'casco_n.jpg', quality=94); ru = np.clip(.46 + suj * .05 + tom * .03, .2, .9); Image.fromarray(np.dstack([np.full((H, W), 255), ru * 255, np.full((H, W), 20)]).astype(np.uint8)).resize((2048, 1024)).save(T + 'casco_r.jpg', quality=90)
# manta dourada amassada
n = fbm(1024, 1024, 1.35, 5); v = 1 - np.abs(n) * .5 + .3 * (1 - np.abs(fbm(1024, 1024, 1.2, 9))); normal(v.astype(np.float32), 1.5).save(T + 'manta_n.jpg', quality=92)
# painel solar: 16 x 64 células
W, H = 1024, 4096; s = np.zeros((H, W, 3), np.float32); s[:] = (12, 22, 54); 
for j in range(64):
    for i in range(16): s[j * 64:(j + 1) * 64, i * 64:(i + 1) * 64] += R.normal(0, 3) + np.array([0, 2, 7]) * R.random()
for i in range(0, W, 64): s[:, i:i + 3] = (62, 76, 108)
for i in range(0, W, 16): s[:, i:i + 1] = (24, 36, 70)
for j in range(0, H, 64): s[j:j + 3] = (62, 76, 108)
for j in range(0, H, 512): s[j:j + 8] = (84, 98, 128)
Image.fromarray(np.clip(s, 0, 255).astype(np.uint8)).save(T + 'solar.jpg', quality=92); print(os.listdir(T))
