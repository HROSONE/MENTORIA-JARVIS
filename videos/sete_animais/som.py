"""Som da edição dos 7 animais: a voz do dono intacta + whoosh curto em cada transição chicote (troca de animal) e um baque grave no gancho.
Uso: python3 som.py <voz_orig.wav> <saida.wav>"""
import sys, json, os, subprocess
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'biblioteca3d', 'sons'))
from mesa import ler, filtro, SR

voz_arq, saida = sys.argv[1], sys.argv[2]
L = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'linha.json')))
planos = L['planos'] if isinstance(L, dict) else L
fim = L.get('fim', 512.98) if isinstance(L, dict) else 512.98
voz = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', voz_arq, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
n = max(len(voz), int(fim * SR) + SR)
fx = np.zeros((n, 2), np.float32)

def somar(a, t, db):
    i = int(t * SR); a = a * (10 ** (db / 20)); j = min(n, i + len(a))
    if i < n: fx[i:j] += a[:j - i]

wh = filtro(ler('1796', dur=0.9), hp=250)
wh2 = filtro(ler('1800', dur=0.9), hp=250)
k = 0
for p in planos:
    if p.get('tr') == 'chicote':
        somar(wh if k % 2 == 0 else wh2, p['t0'] - 0.25, -16); k += 1
mix = np.zeros((n, 2), np.float32); mix[:len(voz)] += voz; mix += fx
pico = np.abs(mix).max()
if pico > 0.98: mix *= 0.98 / pico
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-t', f'{fim:.3f}', '-c:a', 'pcm_s16le', saida], input=mix.astype(np.float32).tobytes(), check=True)
print('whooshes:', k, 'pico voz:', round(float(np.abs(voz).max()), 3))
