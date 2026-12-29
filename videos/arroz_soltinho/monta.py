#!/usr/bin/env python3
"""MONTADOR do Arroz soltinho: cenas prontas + efeitos por cena (som.py) + trilha por parte + voz, sem renderizar nada de novo.
uso: python3 monta.py pasta_seg pasta_sfx pasta_musicas saida.mp4 [--cenas b01-b07] [--voz falas.json voz.wav]
falas.json (quando a narração chegar) = {"b01": [inicio, fim], ...} em segundos dentro da voz.wav já limpa. A cena passa a durar fala + folga:
sobra é cortada no fim dos planos (nunca em cima de um golpe marcado em FICA) e falta é coberta com câmera lenta suave (até 12%)."""
import numpy as np, subprocess, sys, os, json, argparse
from scipy.signal import butter, sosfilt
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import roteiro
ap = argparse.ArgumentParser(); [ap.add_argument(x) for x in ('seg', 'sfx', 'mus', 'saida')]; ap.add_argument('--cenas', default='b01-b77'); ap.add_argument('--voz', nargs=2); ap.add_argument('--musica', type=float, default=-31.); ap.add_argument('--so-som', action='store_true', help='grava só o .wav (para trocar a trilha sem mexer na imagem)'); a = ap.parse_args(); SR = 48000
N = {}
for p in json.load(open(AQUI + '/linha.json'))['cenas']: N[p['n'][:3]] = N.get(p['n'][:3], 0) + p['nq']
i, j = [int(x[1:]) for x in a.cenas.split('-')]; LISTA = [f'b{k:02d}' for k in range(i, j + 1)]
def le(f, ini=0, dur=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ini)] + (['-t', str(dur)] if dur else []) + ['-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
# até que segundo a ação da cena precisa continuar na tela (o resto é folga)
FICA = dict(b01=3.6, b02=3.4, b03=5.2, b06=1.8, b11=3.0, b14=4.2, b19=3.0, b20=6.4, b29=7.0, b32=2.4, b35=3.2, b36=4.6, b40=5.0, b42=9.0, b43=5.4, b46=5.2, b52=7.4, b54=6.6, b57=9.2, b63=6.8, b65=3.6, b66=5.8, b68=9.6, b70=2.6, b72=11, b73=4.4, b74=3.6, b75=2.7, b77=4.0)
# relances: trecho de outra cena por cima desta, com o som dela: cena -> [(em que segundo entra, duração, cena de origem, segundo dela)]
RELANCE = dict(b04=[(1.10, .92, 'b17', 2.6), (2.02, .92, 'b40', 2.55), (2.94, .92, 'b45', 2.3), (3.86, .92, 'b59', 2.0)],
               b06=[(2.88, .95, 'b08', .9), (3.83, 1.1, 'b67', 1.4)])                             # "do pacote até o prato"
DUR, FAT = {}, {}
F = json.load(open(a.voz[0])) if a.voz else {}
for k, c in enumerate(LISTA, i - 1):
    n = N[c] / 24
    if c in F: q = max(F[c][1] - F[c][0] + roteiro.B[k][2] * .55, FICA.get(c, 0)); FAT[c] = min(1.12, max(1, q / n)); n = min(q, n * FAT[c])
    DUR[c] = round(n * 24) / 24
T, t = {}, 0
for c in LISTA: T[c] = t; t += DUR[c]
TOT = t; nn = int(TOT * SR) + SR; fx, mu, vz = (np.zeros((nn, 2)) for _ in range(3))
def soma(o, t, x): p = int(t * SR); n = min(len(x), len(o) - p); o[p:p + n] += x[:n]
for c in LISTA:
    x = le(f'{a.sfx}/{c}.wav'); m = int((DUR[c] + .35) * SR); x = x[:m]
    for em, d, de, ss in RELANCE.get(c, []):
        y = le(f'{a.sfx}/{de}.wav', ss, d + .15); k0 = int(em * SR); y = y[:len(x) - k0]; h = min(480, len(y)); y[:h] *= np.linspace(0, 1, h)[:, None]; y[-7200:] *= np.linspace(1, 0, len(y[-7200:]))[:, None]; x[k0:k0 + int(d * SR)] *= .0; x[k0:k0 + len(y)] += y * min(1.2, .28 / (np.abs(y).max() + 1e-9))
    r = min(len(x), int(.35 * SR)); x[-r:] *= np.linspace(1, 0, r)[:, None]; soma(fx, T[c], x)
    if c in F: soma(vz, T[c] + .10, le(a.voz[1], F[c][0], F[c][1] - F[c][0]))
# trilha: (primeira cena, última, música, começo na música, ganho, passa-baixa)
TR = [('b01', 'b02', 'Arroz Con Pollo', 0, 0, 0), ('b03', 'b06', 'Arroz Con Pollo', 24, 0, 0), ('b07', 'b16', 'Nouvelle Noel', 0, 0, 0), ('b17', 'b20', 'Goblin', 0, 0, 0), ('b21', 'b38', 'On My Way', 0, 0, 0), ('b40', 'b43', 'On My Way', 118, 0, 0),
      ('b44', 'b45', 'Goblin', 50, 0, 0), ('b46', 'b48', 'On My Way', 150, 0, 0), ('b49', 'b51', 'Nouvelle Noel', 90, 1, 900), ('b52', 'b57', 'On My Way', 180, 0, 0), ('b58', 'b63', 'Nouvelle Noel', 110, 0, 0), ('b65', 'b70', 'Arroz Con Pollo', 0, 2, 0), ('b71', 'b72', 'Fluffing', 0, 0, 0), ('b74', 'b77', 'Fluffing', 28, 2, 0)]      # opção C, animada (escolha do dono, 29/12)
CALA = [('b02', 2.30, 99), ('b32', 0, 1.6)]                                                    # a música cai para o efeito mandar
AB = {os.path.splitext(f)[0].replace('_', ' '): f for f in os.listdir(a.mus) if f.endswith('.mp3')}
for c0, c1, nome, ini, g, lp in TR:
    v = [c for c in LISTA if c0 <= c <= c1]
    if not v: continue
    f = next(AB[k] for k in AB if k.lower().startswith(nome.lower())); t0, t1 = T[v[0]], T[v[-1]] + DUR[v[-1]]; x = le(f'{a.mus}/{f}', ini + (T[v[0]] - T.get(c0, T[v[0]])), t1 - t0 + .5)
    e = np.abs(x).max(1); w0 = int(np.argmax(e > .02 * e.max())) if ini == 0 else 0; x = x[w0:]
    if lp: x = sosfilt(butter(2, lp, 'low', fs=SR, output='sos'), x, 0)
    x *= 10 ** ((a.musica + g) / 20) / np.sqrt(np.mean(x ** 2)); r0, r1 = int((.02 if ini == 0 else .25) * SR), int(.5 * SR); x[:r0] *= np.linspace(0, 1, r0)[:, None]; x[-r1:] *= np.linspace(1, 0, r1)[:, None]; soma(mu, t0, x)
tt = np.arange(nn) / SR; G = np.ones(nn)
for c, x, y in CALA:
    if c in T: p, q = T[c] + x, T[c] + min(y, DUR[c]); G = np.minimum(G, np.interp(tt, [p - .05, p, q, q + .4], [1, 0 if y > 50 else .35, 0 if y > 50 else .35, 1]))
mu *= G[:, None]
if a.voz:                                                                                      # os efeitos abrem espaço para a fala
    e = np.sqrt(np.convolve((vz ** 2).mean(1), np.ones(4800) / 4800, 'same')); fx *= (1 - .45 * np.clip(e / .03, 0, 1))[:, None]
o = fx + mu + vz; m = np.abs(o).max(); o = np.tanh(o / .92) * .92 if m > .92 else o
print(f'{int(TOT // 60)}:{TOT % 60:04.1f}', 'pico', round(20 * np.log10(m), 1), 'música', round(20 * np.log10(np.sqrt(np.mean(mu ** 2)) + 1e-9), 1))
tmp = a.saida + '.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', tmp], input=o[:int(TOT * SR)].astype(np.float32).tobytes(), check=True)
a.so_som and sys.exit()
PEC = []                                                                                       # (cena de origem, primeiro quadro, quantos, fator de lentidão)
for c in LISTA:
    k, n = 0, round(DUR[c] * 24)
    for em, d, de, ss in RELANCE.get(c, []): q0, q1 = round(em * 24), round((em + d) * 24); (q0 > k) and PEC.append((c, k, q0 - k, FAT.get(c, 1))); PEC.append((de, round(ss * 24), q1 - q0, 1)); k = q1
    PEC.append((c, k, n - k, FAT.get(c, 1)))
falta = sorted({p[0] for p in PEC if not os.path.exists(f'{a.seg}/{p[0]}.mp4')})
if not falta:
    E = sum([['-i', f'{a.seg}/{p[0]}.mp4'] for p in PEC], []); flt = ';'.join(f'[{k}:v]setpts={fa:.5f}*(PTS-STARTPTS),fps=24,trim=start_frame={q}:end_frame={q + n},setpts=PTS-STARTPTS[v{k}]' for k, (c, q, n, fa) in enumerate(PEC)) + ';' + ''.join(f'[v{k}]' for k in range(len(PEC))) + f'concat=n={len(PEC)}:v=1[v]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + E + ['-i', tmp, '-filter_complex', flt, '-map', '[v]', '-map', f'{len(PEC)}:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', a.saida], check=True); print('VIDEO', a.saida)
else: print('só o áudio:', tmp, '| faltam', len(falta), falta)
