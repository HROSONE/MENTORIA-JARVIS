#!/usr/bin/env python3
"""MONTAGEM: quadros do RAIO + borrão nos cortes + legenda de 1 ou 2 palavras que pula com a voz.
uso: monta.py pasta_quadros som.wav saida.mp4 [larg alt] [q0 q1]      (legenda e tempos saem de linha.json: trocar a voz não mexe aqui)"""
import sys, os, json, math, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AQ = os.path.dirname(os.path.abspath(__file__)); F, SOM, SAI = sys.argv[1:4]; W, H = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1080, 1920); K = W / 1080; FPS = 30
J = json.load(open(AQ + '/linha.json')); C = J['cenas']; ORD = list(C); TOT = J['total']; Q0, Q1 = (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (0, TOT); FT = AQ + '/../biblioteca3d/fontes/Anton.ttf'; NAVY, VERM = (18, 48, 102), (214, 28, 40)
CORTE = dict(e2='zoom', e3='y', e4='x', e5='giro', e6='y', e7='x', e8='d', e9='zoom', e10='y', e11='x', e12='zoom', e13='giro', e14='y', e15='x', e16='d', e17='zoom', e18='y', e19='x', e20='giro')          # nunca o mesmo borrão duas vezes seguidas
FORTE = {'buraco', 'barriga', 'comida', '1822', 'tiro', 'pertinho', 'engolia', 'sobreviveu', 'nunca', 'fechou', 'barbante', 'estômago', '200', 'experiências', 'lambeu', 'dentro', '6', 'filhos', '78', 'anos', 'morreu', 'apodrecer', 'digestão'}; COLA = {'a', 'e', 'o', 'os', 'um', 'uma', 'de', 'da', 'do', 'dos', 'no', 'na', 'num', 'pra', 'só', 'com', 'ele', 'lá', 'em', 'aí', 'por', 'sem', 'até', 'teve', '6', 'que'}
sm = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, x)))
def legendas():
    L = []
    for c, v in C.items():
        w = v['w']; i = 0
        while i < len(w):
            g = [w[i]]; p = w[i][0]
            if i + 1 < len(w) and p in COLA and not p.endswith((',', '.')) and len(p) + len(w[i + 1][0]) <= 13: g.append(w[i + 1])
            i += len(g); L.append([' '.join(x[0] for x in g), v['q0'] + g[0][1], any(x[0].strip('.,').lower() in FORTE for x in g)])
    return [(t.replace('...', '§').strip('.,').replace('§', '...'), a, min(b, a + 40), k) for (t, a, k), b in zip(L, [x[1] for x in L[1:]] + [TOT])]
LEG = legendas()
def letra(t, cor):
    f = ImageFont.truetype(FT, int(150 * K)); t = t.upper(); e = int(15 * K); m = int(45 * K); b = f.getbbox(t, stroke_width=e); I = Image.new('RGBA', (b[2] - b[0] + 2 * m, b[3] - b[1] + 2 * m)); s = I.copy(); p = (m - b[0], m - b[1])
    ImageDraw.Draw(s).text((p[0], p[1] + 10 * K), t, font=f, fill=(10, 30, 70, 120), stroke_width=e, stroke_fill=(10, 30, 70, 120)); I = Image.alpha_composite(I, s.filter(ImageFilter.GaussianBlur(9 * K))); ImageDraw.Draw(I).text(p, t, font=f, fill=cor + (255,), stroke_width=e, stroke_fill=(255, 255, 255, 255)); return I
def borra(a, tipo, f):
    f *= K; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); N = 31 if tipo in 'xyd' else 17; ac = np.zeros_like(a); p = int(f) + 1
    if tipo in ('x', 'y', 'd'): b = np.pad(a, ((p, p), (p, p), (0, 0)), 'edge')
    for i in range(N):
        u = i / (N - 1) - .5
        if tipo in ('x', 'y', 'd'): dx = int(u * f) if tipo != 'y' else 0; dy = int(u * f) if tipo != 'x' else 0; ac += b[p + dy:p + dy + H, p + dx:p + dx + W]
        elif tipo == 'zoom': s = 1 + abs(u) * 2 * f / 900 / K; w, h = W / s, H / s; ac += np.asarray(im.resize((W, H), Image.BILINEAR, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2)))
        else:
            if i == 0: mx, my = int(100 * K), int(178 * K); g = im.resize((W + 2 * mx, H + 2 * my), Image.BILINEAR)
            ac += np.asarray(g.rotate(u * f / 22 / K, Image.BILINEAR).crop((mx, my, mx + W, my + H)))
    return ac / N
def le(c, f):
    im = Image.open(f'{F}/{c}/f{f:05d}.jpg').convert('RGB'); return np.asarray(im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)).astype(np.float32)
CLARO = {}
ESCURO = {}
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
LAVADA = {}
def contraste(a, ini, fim, ate, u):
    k = ini + (fim - ini) * min(1, u / ate); x = np.clip(a / 255, 0, 1); y = x ** (1 + .75 * k); m = y.mean(2, keepdims=True); y = m + (y - m) * (1 + .28 * k); return 255 * np.clip(y * np.array([1 - .06 * k, 1.0, 1 + .04 * k], np.float32), 0, 1)
def penumbra(a, lo, hi, dias, cen, f, n):
    k = lo + (hi - lo) * (.5 - .5 * math.cos(2 * math.pi * dias * f / (n - 1))) if dias else hi; r = np.hypot((XX / W - cen[0]) / .75, (YY / H - cen[1]) / .55); v = np.clip(1.10 - .62 * np.clip(r - .25, 0, 1) ** 1.2, 0, 1.1)[..., None] * k; t = np.array([.78 + .22 * k, .90 + .10 * k, 1.06], np.float32)
    return 255 * np.clip(a / 255 * v * t, 0, 1) ** .94
def mistura_(a, b, k): return a * (1 - k) + b * k
RU = np.random.default_rng(7)
def nuvem(cx, cy, r, sem, f):
    """fumaça macia feita de bolotas borradas"""
    g = np.random.default_rng(sem); o = np.zeros((H, W), np.float32)
    for k in range(26): a, d = g.uniform(0, 6.28), r * g.uniform(0, .8) ** .7; x, y, q = cx + d * math.cos(a), cy + d * math.sin(a) * .8 - f * 2.2 * K * g.uniform(.4, 1.4), r * g.uniform(.25, .5); o += np.exp(-((XX - x) ** 2 + (YY - y) ** 2) / (q * q)) * g.uniform(.3, .6)
    return 1 - np.exp(-o)
def extra(c, f, n):
    """o que entra na edição: clarão e fumaça do tiro, o envelhecer, o fedor em volta do caixão, o corpo de vidro que vira pele"""
    if c == 'e17': q = next(x[1] for x in C[c]['w'] if x[0] == '78'); k = sm((f - q + 3) / 9); return le(c, f) if k <= 0 else le('e17b', f) if k >= 1 else mistura_(le(c, f), le('e17b', f), k)
    if c == 'e20':
        k = sm((f - 62) / 16); a = le(c, f) if k <= 0 else le('e20x', f) if k >= 1 else mistura_(le(c, f), le('e20x', f), k); u = sm((f - 70) / 22)          # a emenda com a cena 1 pede 48 px para a esquerda e 50 para baixo (medido)
        if u > 0: m = int(56 * K); b = np.pad(a, ((m, m), (m, m), (0, 0)), 'edge'); a = np.asarray(Image.fromarray(b.astype(np.uint8)).transform((W, H), Image.AFFINE, (1, 0, m + 48 * K * u, 0, 1, m - 50 * K * u), Image.BICUBIC)).astype(np.float32)
        return a
    a = le(c, f)
    if c == 'e4':
        q = next(x[1] for x in C[c]['w'] if x[0] == 'tiro'); u = f - q
        if 0 <= u < 26:
            x, y = BOCA[0] * W, BOCA[1] * H
            if u < 3: r = np.hypot(XX - x, YY - y); g = np.exp(-(r / (190 * K * (1 - .22 * u))) ** 1.3)[..., None]; a = np.clip(a + g * np.array([255, 214, 130], np.float32) * (1.25, .85, .4)[u], 0, 255)
            if u >= 1: v = nuvem(x + 40 * K + u * 9 * K, y - 20 * K, (90 + 26 * u ** .8) * K, 3, u)[..., None] * .80 * (1 - sm((u - 6) / 19)); a = mistura_(a, np.array([232, 226, 218], np.float32), v)
    if c in ('e18', 'e19'):
        u = f / 30; k = (sm((f - 34) / 22) if c == 'e18' else 1); x0, y0 = CHEIRO[c]
        if k > 0:
            v = YY / H; alto = np.clip((y0 - v) / .55, 0, 1); b = 0
            for j in (-1.5, -.5, .5, 1.5): x = x0 + .085 * j + (.012 + .035 * alto) * np.sin(v * 24 + u * 6 + j * 2.1) + .02 * np.sin(v * 9 - u * 3 + j); g = .010 + .020 * alto; b = b + np.exp(-((XX / W - x) / g) ** 2) * np.clip((y0 - v) / .03, 0, 1) * np.clip((1 - alto) * 1.5, 0, 1) * (.65 + .35 * np.sin(v * 40 + u * 11 + j * 3))
            a = mistura_(a, np.array([176, 214, 84], np.float32), (.66 * k * np.clip(b, 0, 1))[..., None])
    return a
BOCA = (.31, .585); CHEIRO = dict(e18=(.47, .52), e19=(.50, .84))
def quadro(i):
    c = next(n for n in reversed(ORD) if C[n]['q0'] <= i); f = i - C[c]['q0']; n = C[c]['n']
    a = extra(c, f, n)
    if c in CLARO: a = 255 * (a / 255) ** (1 / (1 + (CLARO[c] - 1) * min(1, f / (n * .6))))          # clareia aos poucos uma cena escura
    if c in LAVADA: a = contraste(a, *LAVADA[c], f / (n - 1))
    if c in ESCURO: a = penumbra(a, *ESCURO[c], f, n)
    for s, tp in CORTE.items():
        q = C[s]['q0']; d = i - q if i >= q else q - 1 - i
        if d < 3: a = borra(a, tp, (170, 85, 34)[d])
    if i >= TOT - 4: k = (i - TOT + 5) / 5; a = a * (1 - k) + le(ORD[0], 0) * k                          # emenda: a tela que chega vira o primeiro quadro
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    for j, (t, x, y, forte) in enumerate(LEG):
        if x <= i < y:
            k = min(1, (i - x + 1) / 3); s = .62 + .44 * k if k < 1 else 1 + .06 * max(0, 1 - (i - x - 2) / 3) + .02 * min(1, (i - x) / 12); I = letra(t, VERM if forte else NAVY); s = min(s, s * W * .88 / I.width); I = I.resize((int(I.width * s), int(I.height * s)), Image.LANCZOS).rotate((-2.2 if j % 2 else 2.2) * (1 - k * .6), Image.BICUBIC, expand=True); im.paste(I, ((W - I.width) // 2, int(1370 * K) - I.height // 2), I); break
    return im.tobytes()
if __name__ == '__main__':
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-ss', str(Q0 / FPS), '-i', SOM, '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:a', 'aac', '-b:a', '256k', '-t', str((Q1 - Q0) / FPS), '-movflags', '+faststart', SAI], stdin=subprocess.PIPE)
    with Pool(int(os.environ.get('NP', 3))) as P:
        for b in P.imap(quadro, range(Q0, Q1), 2): p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0; print('PRONTO', SAI, Q1 - Q0, 'quadros')
