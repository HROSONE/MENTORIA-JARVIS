"""Som da edição dos 7 animais: a voz do dono intacta + efeitos por tipo de plano + (opcional) trilha abaixada sob a voz.
Uso: python3 som.py <voz_orig.wav> <saida.wav> [--trilha faixa.mp3 [--ss 0] [--lufs -21]]
Efeitos (BigSoundBank): whoosh nas trocas de animal e nos títulos, baque grave ao entrar no perigo, coração, bipe de monitor,
tique-taque, bolhas no mar, grilos e asas no quarto, golpe seco nas picadas."""
import sys, json, os, subprocess, argparse
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'biblioteca3d', 'sons'))
from mesa import ler, filtro, SR

ap = argparse.ArgumentParser(); ap.add_argument('voz'); ap.add_argument('saida')
ap.add_argument('--trilha'); ap.add_argument('--ss', type=float, default=0); ap.add_argument('--lufs', type=float, default=-21)
A = ap.parse_args()
L = json.load(open(os.path.join(AQUI, 'linha.json'))); PL = L['planos']; fim = L['fim']
voz = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', A.voz, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
n = max(len(voz), int(fim * SR) + SR)
fx = np.zeros((n, 2), np.float32)

def somar(a, t, db, dur=None, fade=0.08):
    a = a.copy()
    if dur: a = a[:int(dur * SR)]
    f = min(len(a), int(fade * SR))
    if f > 1: a[-f:] *= np.linspace(1, 0, f)[:, None]; a[:f] *= np.linspace(0, 1, f)[:, None]
    i = int(max(0, t) * SR); a = a * (10 ** (db / 20)); j = min(n, i + len(a))
    if i < n: fx[i:j] += a[:j - i]

def tom(freq, dur, ataque=0.005):
    tt = np.arange(int(dur * SR)) / SR; s = np.sin(2 * np.pi * freq * tt) * np.minimum(1, tt / ataque)
    return np.repeat(s[:, None], 2, 1).astype(np.float32)

wh1 = filtro(ler('1796', dur=0.9), hp=250); wh2 = filtro(ler('1800', dur=0.9), hp=250)
baque = filtro(ler('1023', dur=2.5), lp=260)
coracao = filtro(ler('0218'), lp=1500)
bipe = filtro(ler('2254'), hp=300)
tique = ler('2655', ini=2, dur=20)
bolhas = filtro(ler('0150'), lp=2500)
grilos = filtro(ler('1880', ini=10, dur=40), hp=400)
asas = ler('0840')
golpe = filtro(ler('2460'), lp=3000)

k = 0
for i, p in enumerate(PL):
    t0, t1 = p['t0'], p['t1']; d = t1 - t0; ant = PL[i - 1] if i else {}
    if p.get('tr') == 'chicote': somar(wh1 if k % 2 == 0 else wh2, t0 - 0.25, -16); k += 1
    if p.get('p') and not ant.get('p'): somar(baque, t0 - 0.03, -9, dur=2.0, fade=0.6)
    g = p.get('g'); src = p.get('src')
    if g == 'coracao': somar(coracao, t0, -14, dur=d + 0.2)
    if g == 'ecg':
        for b in np.arange(t0 + 0.1, t1 - 0.3, 0.75): somar(bipe, b, -20)
        somar(tom(1000, 1.4), t1 - 1.0, -30, fade=0.4)                       # o bipe contínuo da linha reta
    if g == 'uti':
        for b in np.arange(t0 + 0.1, t1, 0.8): somar(bipe, b, -22)
    if g == 'relogio': somar(tique, t0, -18, dur=d)
    if src in ('iru', 'tub') or g in ('picada', 'pisao', 'arpao', 'espinhos'): somar(bolhas, t0, -24, dur=d, fade=0.3)
    if g == 'quarto':
        somar(grilos, t0, -24, dur=d, fade=0.4)
        if p.get('fase') in ('entra', 'voa', 'espanta'): somar(asas, t0 + 0.2, -14, dur=min(d, 2.0), fade=0.3)
    if g in ('mordida', 'cerdas') or (g == 'espinhos' and p.get('fase') == 'perfura') or (g == 'arpao' and p.get('fase') == 'disparo') or (g == 'pisao' and p.get('fase') == 'pisa'):
        somar(golpe, t0 + min(0.5, d * 0.4), -12)
for j, tt in enumerate(L.get('titulos', [])): somar(wh2 if j % 2 else wh1, tt['t0'] - 0.15, -24)

mix = np.zeros((n, 2), np.float32); mix[:len(voz)] += voz; mix += fx * 10 ** (8 / 20)          # efeitos +8 dB: medidos uns 18 dB abaixo da voz
tmp = A.saida + '.sem_trilha.wav'
pico = np.abs(mix).max()
if pico > 0.98: mix *= 0.98 / pico
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-t', f'{fim:.3f}', '-c:a', 'pcm_s16le', tmp], input=mix.astype(np.float32).tobytes(), check=True)
if not A.trilha:
    os.replace(tmp, A.saida)
else:
    # trilha em laço, nivelada bem abaixo da voz e abaixada (sidechain) quando ele fala; entra e sai em fade
    fc = (f'[1:a]aloop=loop=-1:size=2e9,atrim=0:{fim:.3f},loudnorm=I={A.lufs}:TP=-8,aresample={SR},afade=t=in:d=2,afade=t=out:st={fim - 3:.3f}:d=3[m];'
          f'[0:a]asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.05:ratio=2:attack=40:release=500[md];[v][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ss', str(A.ss), '-i', A.trilha, '-filter_complex', fc, '-map', '[a]', '-c:a', 'pcm_s16le', A.saida], check=True)
    os.remove(tmp)
print('ok: whooshes', k, 'títulos', len(L.get('titulos', [])))
