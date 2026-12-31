"""ORQUESTRA: motor de música da HRYZ. Piano, violino, viola, violoncelo e contrabaixo calculados do zero (sem amostra gravada, sem licença de terceiros). Só precisa de numpy; o ffmpeg grava o m4a.
Partitura em texto: "D5:1 F#5:.5 -:1 D3+A3:2" = nota(s):tempos, "-" é pausa. Exemplo de uso em mare_viva.py."""
import numpy as np, subprocess, wave
SR = 44100
SEMI = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def midi(n):
    a = SEMI[n[0]]; i = 1
    while n[i] in '#b': a += 1 if n[i] == '#' else -1; i += 1
    return a + 12 * (int(n[i:]) + 1)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def ler(txt, compasso=None):
    """texto -> [(início, duração, [midis])] em tempos; compasso confere cada trecho entre barras |"""
    L, t = [], 0.
    for bar in txt.split('|'):
        t0 = t
        for p in bar.split():
            n, d = p.split(':'); d = float(d)
            if n != '-': L.append((t, d, [midi(x) for x in n.split('+')]))
            t += d
        if compasso and bar.strip(): assert abs((t - t0) % compasso) < 1e-6, f'compasso errado: {bar}'
    return L, t
def menor(L): return [(t, d, [m - 1 if m % 12 in (6, 1, 11) else m for m in ms]) for t, d, ms in L]      # ré maior -> ré menor
def sobe(L, k): return [(t, d, [m + k for m in ms]) for t, d, ms in L]
ACO = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'maj7': (0, 4, 7, 11), 'sus': (0, 5, 7), 'dim': (0, 3, 6), 'add9': (0, 4, 7, 14)}
def acorde(nome, oit=3):
    """'Bm7' ou 'A/C#' -> (baixo, [notas]) perto da oitava pedida"""
    c, _, b = nome.partition('/'); k = 2 if len(c) > 1 and c[1] in '#b' else 1; r = midi(c[:k] + str(oit)); L = [r + x for x in ACO[c[k:]]]; bx = midi((b or c[:k]) + str(oit - 1)); return bx, L
_rnd = np.random.default_rng(11)

# ---------------------------------------------------------------- piano: cordas rígidas (parciais um pouco esticados), 2 cordas por nota, queda em dois tempos, martelo
_pc = {}
def piano(m, v, dur):
    q = round(v * 8) / 8; ch = (m, q); T = 7.0 if m < 60 else 5.0
    if ch not in _pc:
        n = int(T * SR); t = np.arange(n, dtype=np.float32) / SR; f = hz(m); B = 2.4e-4 * 2 ** ((m - 60) / 14); y = np.zeros((n, 2), np.float32); tau = 2.6 * 2 ** (-(m - 48) / 20); g = np.random.default_rng(m)
        for k in range(1, 34):
            fk = k * f * np.sqrt(1 + B * k * k)
            if fk > 9500: break
            a = (abs(np.sin(np.pi * k * .121)) + .04) / k ** (.75 + 1.25 * (1 - q)) * np.exp(-fk / (2600 + 5200 * q)); tk = tau / (1 + .16 * k + (fk / 5200) ** 2); e = .78 * np.exp(-t / tk) + .22 * np.exp(-t / (tk * 3.6)); ph = g.uniform(0, 6.28, 2)
            for s, (dt, l, r) in enumerate(((-.35, .75, .5), (.4, .5, .75))): w = np.sin(2 * np.pi * fk * 2 ** (dt / 1200) * t + ph[s], dtype=np.float32) * e * a; y[:, 0] += w * l; y[:, 1] += w * r
        h = int(.045 * SR); z = np.convolve(g.normal(0, 1, h), np.ones(22) / 22, 'same') * np.exp(-np.arange(h) / (.009 * SR)); y[:h] += (z * .10 * q)[:, None]
        at = int((.0015 + .004 * (1 - q)) * SR); y[:at] *= np.linspace(0, 1, at)[:, None]; p = np.clip((m - 62) / 60, -.35, .35); y[:, 0] *= 1 - max(0, p); y[:, 1] *= 1 + min(0, p); fi = int(.4 * SR); y[-fi:] *= np.linspace(1, 0, fi)[:, None] ** 2; _pc[ch] = y / (np.abs(y).max() + 1e-9)
    y = _pc[ch]; n = min(len(y), int((dur + .9) * SR)); o = y[:n].copy(); k = int(dur * SR)
    if k < n: o[k:] *= np.exp(-np.arange(n - k) / (.16 * SR))[:, None]; o[-200:] *= np.linspace(1, 0, 200)[:, None]
    return o * (.22 + .78 * v) ** 1.6

# ---------------------------------------------------------------- arco: uma linha cantada inteira, com ligaduras, vibrato que nasce depois do ataque e a ressonância da caixa
CAIXA = {'violino': ((280, 70, 1.0), (460, 90, 1.1), (560, 110, .9), (1050, 260, .55), (2700, 900, .62)), 'viola': ((225, 60, 1.), (380, 90, 1.), (640, 160, .7), (1900, 800, .45)), 'cello': ((102, 30, .9), (190, 50, 1.), (310, 90, .8), (640, 220, .45), (1700, 700, .28)), 'baixo': ((62, 25, 1.), (110, 40, 1.), (240, 90, .6), (800, 400, .18))}
def arco(notas, total, inst='violino', vel=.6, vozes=1, vib=1.0, tremolo=0, ataque=.09, semente=0):
    """notas = [(início s, duração s, midi)] sem sobrepor; devolve estéreo de `total` segundos"""
    n = int(total * SR); out = np.zeros((n, 2), np.float32); eixo = np.linspace(20, 14000, 4000); corpo = .16 + sum(g * np.exp(-((eixo - f) / l) ** 2) for f, l, g in CAIXA[inst]); corpo *= 1 / (1 + (eixo / 5200) ** 3)
    for V in range(vozes):
        g = np.random.default_rng(semente * 97 + V); p = np.zeros(n, np.float32); e = np.zeros(n, np.float32); vb = np.zeros(n, np.float32); des = 0 if vozes == 1 else g.uniform(-7, 7); ult = None
        for i, (t0, d, m) in enumerate(notas):
            t0 = max(0, t0 + (0 if vozes == 1 else g.uniform(-.018, .018))); a = int(t0 * SR); lig = ult is not None and t0 - ult[1] < .06; seg = notas[i + 1][0] - (t0 + d) < .06 if i + 1 < len(notas) else False; b = min(n, int((t0 + d) * SR)); fim = min(n, b + (0 if seg else int(.28 * SR)))
            if fim <= a: continue
            x = np.arange(fim - a) / SR; p[a:] = m
            if lig: k = min(int(.055 * SR), fim - a); p[a:a + k] = ult[0] + (m - ult[0]) * (.5 - .5 * np.cos(np.linspace(0, np.pi, k)))
            en = 1 - np.exp(-x / (ataque * (.35 if lig else 1))) * (.38 if lig else 1); en *= .86 + .14 * np.sin(np.pi * np.clip(x / max(d, .1), 0, 1))
            if not seg: k = b - a; en[k:] *= np.exp(-np.arange(len(en) - k) / (.075 * SR))
            e[a:fim] = en; vb[a:fim] = np.clip((x - .16) / .35, 0, 1) * min(1, d / .5); ult = (m, t0 + d)
        t = np.arange(n) / SR; fv = 5.5 + g.uniform(-.4, .4); vibr = np.sin(2 * np.pi * fv * t + g.uniform(0, 6) + .5 * np.sin(2 * np.pi * .31 * t)) * vb * .17 * vib; deriva = np.interp(t, np.arange(0, total + 1, .4), g.normal(0, .025, len(np.arange(0, total + 1, .4)))); f = hz(p + vibr + deriva + des / 100) * (p > 0); fase = 2 * np.pi * np.cumsum(f, dtype=np.float64) / SR
        if tremolo: e = e * (.55 + .45 * np.abs(np.sin(np.pi * tremolo * t + g.uniform(0, 3))))
        s = np.zeros(n, np.float32); fm = f[f > 0].min() if (f > 0).any() else 200
        for k in range(1, 30):
            if k * fm > 11000: break
            s += (np.interp(k * f, eixo, corpo) * (k * f < 12500) * np.sin(k * fase + g.uniform(0, 6.28)) / k ** (1.18 - .28 * vel)).astype(np.float32)
        r = g.normal(0, 1, n).astype(np.float32); r = r - np.convolve(r, np.ones(9) / 9, 'same'); r = np.convolve(r, np.ones(5) / 5, 'same'); s = (s + r * .035) * e; pan = 0 if vozes == 1 else g.uniform(-.55, .55); out[:, 0] += s * np.sqrt(.5 - pan / 2); out[:, 1] += s * np.sqrt(.5 + pan / 2)
    return out * vel / (np.sqrt(vozes) * 2.2)

def sala(y, seg=2.4, molhado=.25, brilho=5200):
    """reverberação de sala: chuva de reflexos que perde agudo com o tempo"""
    n = int(seg * SR); g = np.random.default_rng(5); t = np.arange(n) / SR; ir = np.zeros((n, 2))
    for c in range(2):
        for lo, hi, k in ((60, 500, 1.0), (500, 2000, .8), (2000, brilho, .42), (brilho, 11000, .2)):
            F = np.fft.rfft(g.normal(0, 1, n)); q = np.fft.rfftfreq(n, 1 / SR); F[(q < lo) | (q >= hi)] = 0; ir[:, c] += np.fft.irfft(F, n) * np.exp(-6.9 * t / (seg * k))
    ir *= np.clip((t - .012) / .02, 0, 1)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); N = len(y) + n; M = 1 << int(np.ceil(np.log2(N))); w = np.stack([np.fft.irfft(np.fft.rfft(y[:, c], M) * np.fft.rfft(ir[:, c], M), M)[:len(y)] for c in range(2)], 1); return y * (1 - molhado * .4) + w * molhado

class Peca:
    """mesa: soma instrumentos em tempos musicais e grava"""
    def __init__(s, bpm, tempos, cauda=3.5, semente=1): s.b = 60 / bpm; s.T = tempos * s.b + cauda; s.y = np.zeros((int(s.T * SR), 2), np.float64); s.g = np.random.default_rng(semente); s.n = 0
    def _por(s, a, t, k): i = max(0, int(t * SR)); a = a[:len(s.y) - i]; s.y[i:i + len(a)] += a * k
    def piano(s, L, vel=.55, k=1., t0=0, pedal=.35, solto=.012, curva=.12):
        for t, d, ms in L:
            t += t0; v = vel + curva * np.sin(np.pi * ((t % 16) / 16)) + (.05 if t % 4 < .01 else 0) + s.g.normal(0, .025)
            for j, m in enumerate(ms): s._por(piano(m, float(np.clip(v, .08, 1)), d * s.b + pedal), max(0, t * s.b + abs(s.g.normal(0, solto)) + j * .009), .26 * k); s.n += 1
    def arco(s, L, inst='violino', vel=.6, k=1., t0=0, **o): N = [((t + t0) * s.b, d * s.b * .985, ms[-1]) for t, d, ms in L]; s.n += len(N); s.y += arco(N, s.T, inst, vel, **o)[:len(s.y)] * k * .5
    def cordas(s, ac, tempos, oit=4, vel=.45, k=.6, t0=0, vozes=3, **o):
        """naipe: segura cada acorde com violinos, viola, cello e baixo, andando o mínimo entre um e outro"""
        base = [midi('A' + str(oit)), midi('D' + str(oit)), midi('A' + str(oit - 1))]; V = [[], [], []]; C = []; ant = base
        for i, a in enumerate(ac):
            bx, ns = acorde(a, 3); pc = [x % 12 for x in ns[:3]]; novo = []
            for q in ant: c = min((x for x in range(q - 9, q + 10) if x % 12 in pc and x not in novo), key=lambda x: abs(x - q)); novo.append(c); pc = [z for z in pc if z != c % 12] or [x % 12 for x in ns[:3]]
            ant = [int(round(.75 * n + .25 * b)) for n, b in zip(novo, base)]; [v.append((i * tempos, tempos, [n])) for v, n in zip(V, novo)]; C.append((i * tempos, tempos, [bx]))
        s.arco(V[0], 'violino', vel, k, t0, vozes=vozes, ataque=.35, semente=1, **o); s.arco(V[1], 'violino', vel, k * .8, t0, vozes=vozes, ataque=.35, semente=2, **o); s.arco(V[2], 'viola', vel, k * .9, t0, vozes=2, ataque=.35, semente=3, **o); s.arco(C, 'cello', vel, k * 1.1, t0, vozes=2, ataque=.3, semente=4, **o)
    def arpejo(s, ac, tempos=4, passo=.5, des=(0, 2, 3, 4, 5, 4, 3, 2), vel=.36, k=1., t0=0, oit=3, **o):
        """mão esquerda: baixo e depois o acorde aberto; des = degraus (0 baixo, 1.. notas do acorde empilhadas)"""
        for i, a in enumerate(ac):
            bx, ns = acorde(a, oit); P = [bx] + ns + [x + 12 for x in ns]; q = int(tempos / passo); s.piano([(i * tempos + j * passo, passo * (2.4 if des[j % len(des)] else tempos / passo * .9), [P[des[j % len(des)]]]) for j in range(q) if des[j % len(des)] is not None], vel, k, t0, **o)
    def grava(s, saida, alvo=-17, sala_seg=2.4, molhado=.25, brilho=5200):
        y = sala(s.y, sala_seg, molhado, brilho); f = int(2.2 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; r = np.sqrt((y ** 2).mean()); y *= 10 ** (alvo / 20) / r; y = np.tanh(y * .9) / .9; y *= min(1, .89 / np.abs(y).max())
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-'] + (['-c:a', 'aac', '-b:a', '112k', '-movflags', '+faststart'] if saida.endswith('m4a') else []) + [saida], input=y.astype(np.float32).tobytes(), check=True); return y
