#!/usr/bin/env python3
"""Limpeza da narração do dono: recupera picos, reconstrói o que foi cortado (declip), tira ruído, equaliza, controla o "s" e nivela.
Uso: python3 voz.py <audio ou vídeo original> <saida.wav> [--deep caminho/deep-filter] [--ruido 14] [--lufs -15]
Lição (7 animais): decodificar o AAC em FLOAT. Os picos do arquivo passam de 1.0 e a conversão para pcm_s16 corta mais um tanto.
deep-filter (DeepFilterNet, MIT/Apache): github.com/Rikorose/DeepFilterNet/releases (binário deep-filter-0.5.6-x86_64-unknown-linux-musl)."""
import argparse, os, subprocess, tempfile, shutil
import numpy as np
from scipy.io import wavfile
from scipy.linalg import solve_toeplitz, solveh_banded

ap = argparse.ArgumentParser(); ap.add_argument('entrada'); ap.add_argument('saida'); ap.add_argument('--deep'); ap.add_argument('--ruido', type=float, default=14); ap.add_argument('--lufs', type=float, default=-15); ap.add_argument('--estilo', choices=['natural', 'estudio'], default='estudio')
SR = 48000

def achar_cortes(x, piso=0.55, tol=0.022, minimo=4):
    """topos achatados: corridas de amostras quase iguais, no máximo local do meio ciclo"""
    m = np.zeros(len(x), bool); ab = np.abs(x); z = np.flatnonzero(np.diff(np.signbit(x)))
    for a, b in zip(z[:-1] + 1, z[1:] + 1):
        s = ab[a:b]
        if len(s) < 6: continue
        p = s.max()
        if p < piso: continue
        t = s > p * (1 - tol); d = np.diff(np.r_[0, t.astype(int), 0]); ini, fim = np.flatnonzero(d == 1), np.flatnonzero(d == -1); k = np.argmax(fim - ini); n = fim[k] - ini[k]
        # um pico natural desta largura ocuparia ~2*acos(1-tol)/pi do meio ciclo (13%); achatado ocupa bem mais
        if n >= minimo and n > 0.20 * (b - a) and (p > 0.9 or n > 0.30 * (b - a)): m[a + ini[k]: a + fim[k]] = True
    return m

def reconstruir(x, m, N=1536, ordem=36, voltas=2):
    """interpolação autorregressiva (Janssen) das amostras cortadas, sem nunca ficar abaixo do que já existia"""
    y = x.copy(); passo = N // 2; jan = np.hanning(N + 1)[:N]; out = np.zeros(len(x) + N); peso = np.zeros(len(x) + N); xp = np.r_[x, np.zeros(N)]; mp = np.r_[m, np.zeros(N, bool)]
    for i in range(0, len(x), passo):
        s = xp[i:i + N].copy(); u = np.flatnonzero(mp[i:i + N])
        if len(u) and len(u) < N * 0.45:
            s0 = s.copy(); s[u] *= 1.15
            for _ in range(voltas):
                w = s * jan; r = np.correlate(w, w, 'full')[N - 1:N + ordem]; r[0] *= 1 + 1e-5
                if r[0] < 1e-6: break
                a = np.r_[1, -solve_toeplitz(r[:ordem], r[1:ordem + 1])]; b = np.correlate(a, a, 'full')[ordem:]
                D = np.abs(u[:, None] - u[None, :]); B = np.where(D <= ordem, b[np.minimum(D, ordem)], 0) + np.eye(len(u)) * b[0] * 1e-3
                k = s.copy(); k[u] = 0; c = np.convolve(k, np.r_[b[:0:-1], b])[ordem:ordem + N]; s[u] = np.linalg.solve(B, -c[u] + b[0] * 1e-3 * s0[u])
            sg = np.sign(s0[u]); s[u] = sg * np.clip(sg * s[u], np.abs(s0[u]), np.abs(s0[u]) * 1.9)
        out[i:i + N] += s * jan; peso[i:i + N] += jan
    y = out[:len(x)] / np.maximum(peso[:len(x)], 1e-6); y[:passo] = np.where(peso[:passo] > 0.05, y[:passo], x[:passo]); return y

def roda(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True)

if __name__ == '__main__':
    A = ap.parse_args(); T = tempfile.mkdtemp()
    roda('-i', A.entrada, '-vn', '-ac', '1', '-ar', SR, '-c:a', 'pcm_f32le', f'{T}/0.wav'); x = wavfile.read(f'{T}/0.wav')[1].astype(np.float64)
    m = achar_cortes(x); print(f'pico {np.abs(x).max():.2f}; amostras cortadas {m.sum()} ({100 * m.mean():.2f}%)'); y = reconstruir(x, m); print(f'pico reconstruído {np.abs(y).max():.2f}; ainda achatadas {achar_cortes(y).sum()}')
    y *= 0.5 / np.abs(y).max() * 1.6; wavfile.write(f'{T}/1.wav', SR, y.astype(np.float32))
    if A.deep:
        roda('-i', f'{T}/1.wav', '-c:a', 'pcm_s16le', f'{T}/voz.wav'); os.makedirs(f'{T}/o'); subprocess.run([A.deep, '-D', '-a', str(A.ruido), '-o', f'{T}/o', f'{T}/voz.wav'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); limpo = f'{T}/o/voz.wav'
    else: limpo = f'{T}/1.wav'
    # grave de caixa e abafado para baixo, presença e ar para cima, "s" controlado
    EQ = {'natural': 'equalizer=f=190:t=q:w=0.9:g=-4,equalizer=f=400:t=q:w=1.0:g=-2,equalizer=f=3000:t=q:w=0.8:g=3.5,highshelf=f=7500:g=3',
          'estudio': 'equalizer=f=120:t=q:w=1.0:g=1.5,equalizer=f=230:t=q:w=0.9:g=-6,equalizer=f=450:t=q:w=1.0:g=-3,equalizer=f=1800:t=q:w=0.9:g=2,equalizer=f=3400:t=q:w=0.8:g=6,highshelf=f=7500:g=6'}[A.estilo]
    # sem compressor: a gravação já chega espremida (LRA 2). O expansor leve devolve o silêncio entre as frases
    fc = f'highpass=f=75:p=2,{EQ},deesser=i=0.4:m=0.5:f=0.5,agate=threshold=0.018:ratio=1.8:range=0.18:attack=4:release=180:knee=4'
    roda('-i', limpo, '-af', fc, '-c:a', 'pcm_f32le', f'{T}/2.wav')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{T}/2.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float([l for l in r.splitlines() if ' I:' in l][-1].split()[1]); g = A.lufs - I
    roda('-i', f'{T}/2.wav', '-af', f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=60:level=0:latency=1,aresample={SR}', '-c:a', 'pcm_f32le', A.saida); shutil.rmtree(T); print('ok', A.saida)
