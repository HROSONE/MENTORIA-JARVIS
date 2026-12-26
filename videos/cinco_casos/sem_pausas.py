#!/usr/bin/env python3
"""Tira as pausas da narração já cortada: python3 sem_pausas.py <voz.wav> <palavras.json> <saida.wav> <palavras_saida.json> [--resta 0.09] [--guarda ini:fim,...]
Pausa = trecho sem voz (silêncio ou respiração) maior que 0,15 s; sobra só `resta`, com emenda cruzada. As palavras são levadas para os tempos novos."""
import sys, json, subprocess, numpy as np
SR = 48000; a = sys.argv; RESTA = float(a[a.index('--resta') + 1]) if '--resta' in a else .09; GUARDA = [tuple(map(float, q.split(':'))) for q in a[a.index('--guarda') + 1].split(',')] if '--guarda' in a else []
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', a[1], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
H = SR // 200; n = len(x) // H                                              # quadros de 5 ms
e = 20 * np.log10(np.sqrt(np.convolve((x[:n * H].reshape(n, H) ** 2).mean(1), np.ones(3) / 3, 'same')) + 1e-6)
def voz(i0, i1):                                                            # tem vibração de voz (70 a 350 Hz)? respiração não tem
    m = 0
    for i in range(i0, max(i0 + 1, i1 - 6), 4):
        y = x[i * H:i * H + int(.04 * SR)][::6]; y = y - y.mean()
        if len(y) < 300: continue
        r = np.correlate(y, y, 'full')[len(y) - 1:]; m = max(m, r[23:114].max() / (r[0] + 1e-9))
    return m
baixo = e < -35; cor = []; i = 0
while i < n:                                                                # corridas [ini, fim, é som]
    j = i
    while j < n and baixo[j] == baixo[i]: j += 1
    cor.append([i, j, not baixo[i]]); i = j
for k in range(1, len(cor) - 1):                                            # respiração ou estalo entre dois silêncios
    i, j, s = cor[k]
    if s and (cor[k - 1][1] - cor[k - 1][0]) >= 8 and (cor[k + 1][1] - cor[k + 1][0]) >= 8 and e[i:j].max() < -24 and (j - i) < 100 and ((j - i) < 8 or voz(i, j) < .55): cor[k][2] = False
P = []
for i, j, s in cor:
    if not s:
        if P and P[-1][1] == i: P[-1][1] = j
        else: P.append([i, j])
fala = json.load(open(a[2])); fim_fala = max(w[2] for w in fala['P']); M = []; o = []; q = 0; X = int(.010 * SR); tira = 0
for i, j in P:
    t0, t1 = i * H, j * H; d = (t1 - t0) / SR
    if d <= .15 or i == 0 or j >= n - 2 or t0 / SR > fim_fala: continue
    if any(t0 / SR < q1 and t1 / SR > q0 for q0, q1 in GUARDA): continue        # silêncio de propósito
    c0, c1 = t0 + int(RESTA * .5 * SR), t1 - int(RESTA * .5 * SR); M.append((c0, c1)); tira += (c1 - c0) / SR
y = None
for c0, c1 in M + [(len(x), len(x))]:
    z = x[max(0, q - X):c0].copy() if y is not None else x[q:c0].copy()
    if y is None: y = [z]
    else: r = np.linspace(0, np.pi / 2, X); y[-1][-X:] = y[-1][-X:] * np.cos(r) + z[:X] * np.sin(r); y.append(z[X:])
    q = c1
y = np.concatenate(y)
def novo(t): s = t * SR; return (s - sum(min(max(s - c0, 0), c1 - c0) for c0, c1 in M)) / SR
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', a[3]], input=y.astype(np.float32).tobytes())
json.dump({'fim': round(len(y) / SR, 3), 'P': [[w[0], round(novo(w[1]), 3), round(max(novo(w[2]), novo(w[1]) + .04), 3)] for w in fala['P']], 'cortes': [[round(c0 / SR, 3), round(c1 / SR, 3)] for c0, c1 in M]}, open(a[4], 'w'), ensure_ascii=False)
print(f'{len(M)} pausas, {tira:.1f} s a menos: {len(x) / SR:.1f} -> {len(y) / SR:.1f} s ({int(len(y) / SR // 60)}min{int(len(y) / SR % 60):02d}); maior pausa que era {max(c1 - c0 for c0, c1 in M) / SR:.2f} s')
