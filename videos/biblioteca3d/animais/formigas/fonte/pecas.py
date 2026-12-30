"""peças da edição: legenda, borrão nos cortes, clarão, sons gravados (CC0) e montagem em vídeo"""
import numpy as np, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS, sr = 1080, 1920, 30, 48000; FT = '/home/user/w/mj/videos/biblioteca3d/fontes/Anton.ttf'; NAVY = (18, 48, 102); VERM = (214, 28, 40); SONS = '/root/work/filme/sons/'
def legenda(txt, cor):
    f = ImageFont.truetype(FT, 150); t = txt.upper(); b = f.getbbox(t, stroke_width=15); w, h = b[2] - b[0], b[3] - b[1]; I = Image.new('RGBA', (w + 90, h + 90), (0, 0, 0, 0)); p = (45 - b[0], 45 - b[1])
    s = Image.new('RGBA', I.size, (0, 0, 0, 0)); ImageDraw.Draw(s).text((p[0], p[1] + 10), t, font=f, fill=(10, 30, 70, 120), stroke_width=15, stroke_fill=(10, 30, 70, 120)); I = Image.alpha_composite(I, s.filter(ImageFilter.GaussianBlur(9))); ImageDraw.Draw(I).text(p, t, font=f, fill=cor + (255,), stroke_width=15, stroke_fill=(255, 255, 255, 255)); return I
def shift(a, dx, dy): p = max(abs(dx), abs(dy), 1); b = np.pad(a, ((p, p), (p, p), (0, 0)), 'edge'); return b[p + dy:p + dy + H, p + dx:p + dx + W]
def borra(a, tipo, f):
    im = Image.fromarray(a.astype(np.uint8)); N = 41 if tipo == 'x' else 21; ac = np.zeros_like(a); g = im.resize((W + 200, H + 356), Image.BILINEAR) if tipo == 'giro' else None
    for i in range(N):
        u = i / (N - 1) - .5
        if tipo in ('x', 'y', 'd'): ac += shift(a, int(u * f) if tipo in 'xd' else 0, int(u * f) if tipo in 'yd' else 0)
        elif tipo == 'zoom': s = 1 + abs(u) * 2 * f / 900; w, h = W / s, H / s; ac += np.asarray(im.resize((W, H), Image.BILINEAR, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2)))
        else: ac += np.asarray(g.rotate(u * f / 22, Image.BILINEAR).crop((100, 178, 100 + W, 178 + H)))
    return ac / N
def quadro(q, i, cortes, L, clarao, treme=()):
    a = np.asarray(Image.open(q).convert('RGB').resize((W, H), 3), 'f4'); t = i / FPS
    for c, tp in cortes.items():
        d = i - c if i >= c else c - 1 - i
        if d < 3: a = borra(a, tp, (190, 95, 38)[d])
    for tc, fo, du in treme:
        d = t - tc
        if 0 <= d < du: k = fo * (1 - d / du) ** 2; a = shift(a, int(k * math.sin(i * 2.7)), int(k * math.cos(i * 3.9)))
    for tc, g in clarao:
        d = t - tc
        if 0 <= d < .12: a = a + (255 - a) * g * (1 - d / .12)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    for n, (I, x, y, alt) in enumerate(L):
        if x <= t + 1e-6 < y:
            k = min(1, (t - x) * FPS / 3); s = min(.62 + .46 * k if k < 1 else 1 + .03 * min(1, (t - x) / .4), W * .90 / I.width); J = I.resize((int(I.width * s), int(I.height * s)), 3).rotate((-2.2 if n % 2 else 2.2) * (1 - k * .6), Image.BICUBIC, expand=True); im.paste(J, ((W - J.width) // 2, alt - J.height // 2), J); break
    return im
_a = None
def _q(j): return quadro(*j, *_a).tobytes()
def video(Q, cortes, leg, clarao, treme, wav, saida, crf=20, taxa='9M', proc=2):
    global _a; from multiprocessing import get_context
    _a = (cortes, [(legenda(t, VERM if c else NAVY), a, b, y) for t, a, b, c, y in leg], clarao, treme); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-maxrate', taxa, '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', saida], stdin=subprocess.PIPE)
    with get_context('fork').Pool(proc) as P:
        for b in P.imap(_q, [(q, i) for i, q in enumerate(Q)], chunksize=2): p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0
def som(n, vel=1., a=0., d=None, lp=None, hp=None, ent=.004, sai=.05):
    """trecho de um som do pacote: começa em a, dura d, com entrada e saída macias; pico 1"""
    f = f'aresample={sr},asetrate={int(sr * vel)},aresample={sr}' + (f',lowpass=f={lp}' if lp else '') + (f',highpass=f={hp}' if hp else ''); x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', SONS + n + '.mp3', '-ac', '1', '-af', f, '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float); x = x[int(a * sr):][:int(d * sr) if d else None].copy(); e, s = int(ent * sr), min(int(sai * sr), len(x) // 2); x[:e] *= np.linspace(0, 1, e); x[-s:] *= np.linspace(1, 0, s) ** 1.5; return x / (abs(x).max() + 1e-9)
def pico(x, w=.03): k = int(w * sr); return int(np.argmax(np.convolve(x ** 2, np.ones(k), 'same'))) / sr
def no_pico(t, x, g): """encaixa o ponto mais forte do som em t"""; return (t - pico(x), x, g)
def mistura(n, L):
    y = np.zeros(n + sr * 6)
    for t, a, g in L: i = int(t * sr); a = a[max(0, -i):]; i = max(0, i); a = a[:len(y) - i]; y[i:i + len(a)] += a * g
    return y[:n]
def grava(y, wav): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-af', 'alimiter=limit=0.91:level=disabled', '-c:a', 'pcm_s16le', wav], input=np.asarray(y, np.float32).tobytes(), check=True)
