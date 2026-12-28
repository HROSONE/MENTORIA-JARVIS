#!/usr/bin/env python3
"""MONTAGEM: quadros do RAIO + raio X que entra e sai + clarão + borrão nos cortes + legenda de 1 ou 2 palavras que pula com a voz.
uso: monta.py pasta_quadros som.wav saida.mp4 [larg alt] [q0 q1]      (legenda e tempos saem de linha.json: trocar a voz não mexe aqui)"""
import sys, os, json, math, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AQ = os.path.dirname(os.path.abspath(__file__)); F, SOM, SAI = sys.argv[1:4]; W, H = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1080, 1920); K = W / 1080; DIV = int(os.environ.get('DIV', 1)); FPS = 30 * DIV      # DIV=2: 60 quadros por segundo; os tempos do código continuam em 30 avos de segundo
J = json.load(open(AQ + '/linha.json')); C = J['cenas']; ORD = list(C); TOT = J['total']; Q0, Q1 = (int(sys.argv[6]) * DIV, int(sys.argv[7]) * DIV) if len(sys.argv) > 7 else (0, TOT * DIV); FT = AQ + '/../biblioteca3d/fontes/Anton.ttf'; NAVY, VERM = (18, 48, 102), (214, 28, 40)
CORTE = dict(s2='x', s3='zoom', s4='y', s5='d', s6='zoom', s8='giro', s9='x', s10='y', s11='zoom', s12='d', s13='x')                    # s6 -> s7: o corte é o clarão. Nunca o mesmo borrão duas vezes seguidas
FORTE = {'raio', 'cabeça', 'trabalhar', 'cientista', 'gigante', 'ligada', 'clarão', 'sóis', 'dor', 'nuca', 'cérebro', 'nariz', 'morrer', 'ninguém', 'inchou', 'irreconhecível', 'metade', 'sobreviveu', 'ruga', 'nunca'}; COLA = {'a', 'e', 'o', 'os', 'um', 'uma', 'do', 'de', 'da', 'que', 'pela', 'pelo', 'pra', 'não', 'só', 'mas', 'mil', 'E', 'O', 'Os', 'De', 'Um', 'Só', 'ele', 'Ele', 'foi', 'era', 'mais', 'desse'}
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
    im = Image.open(f'{F}/{c}/f{round(f * DIV):05d}.jpg').convert('RGB'); return np.asarray(im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)).astype(np.float32)
def brilho(a, k):
    """só o que está estourado (raio, clarão) espalha luz em volta"""
    p = Image.fromarray(np.clip((a.min(2) - 247) * 32, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR); g = sum(np.asarray(p.filter(ImageFilter.GaussianBlur(r * K)).resize((W, H), Image.BICUBIC)).astype(np.float32) * w for r, w in ((5, .55), (18, .45))) / 255; return a + (255 - a) * np.clip(g[..., None] * np.array([1.0, .93, .82]) * k, 0, 1)
def quadro(i):
    i = i / DIV
    c = next(n for n in reversed(ORD) if C[n]['q0'] <= i); f = i - C[c]['q0']; n = C[c]['n']; mix = None
    if c == 's1': mix = ('s1x', sm((f - 7) / 6) * (1 - sm((f - n + 20) / 7)))
    if c == 's10': mix = ('s10r', sm((f - next(q for w, q in C['s10']['w'] if w == 'inchou') + 5) / 36))
    if mix and mix[1] > 0: a = le(mix[0], f) if mix[1] >= 1 else le(c, f) * (1 - mix[1]) + le(mix[0], f) * mix[1]
    else: a = le(c, f)
    if c in ('s1', 's5', 's6', 's8'): a = brilho(a, {'s1': .9, 's5': .8, 's6': .5, 's8': .9}[c])
    if c == 's6': a = a + (255 - a) * sm((f - n + 26) / 24) ** 1.3
    if c == 's7': a = a + (255 - a) * (1 - sm(f / 13))
    for s, tp in CORTE.items():
        q = C[s]['q0']; d = i - q if i >= q else q - 1 / DIV - i
        if d < 3: a = borra(a, tp, np.interp(d, (0, 1, 2, 3), (170, 85, 34, 0)))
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
