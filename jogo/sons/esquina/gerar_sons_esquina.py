"""Sons da esquina: gravações em domínio público (CC0, FSD50K/Freesound). gerar_sons_esquina.py <pasta com NUMERO.wav>
explosao.ogg = a linha do tempo inteira a partir do estouro (estouro, vidro, entulho, carro caindo, fogo); o jogo toca na velocidade do relógio."""
import sys, os, subprocess, numpy as np
SR = 44100; P = sys.argv[1]; A = os.path.dirname(os.path.abspath(__file__))
def le(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy()
def q(n, lim=.25): x = le(f'{P}/{n}.wav'); e = np.abs(x); i = max(0, int(np.argmax(e > e.max() * lim)) - 260); return x[i:] / e.max()
Y = np.zeros(int(9.5 * SR))
def por(x, t, db, dur=None, vel=1., cauda=.3):
    if vel != 1: x = np.interp(np.arange(int(len(x) / vel)) * vel, np.arange(len(x)), x)
    if dur: x = x[:int(dur * SR)]
    x = x.copy(); k = min(len(x), int(cauda * SR)); x[-k:] *= np.linspace(1, 0, k) ** 1.6; i = int(t * SR); x = x[:len(Y) - i]; Y[i:i + len(x)] += x * 10 ** (db / 20)
por(q(353928), 0, 0, 7, cauda=2.5); por(q(182429), 0, -3, 4, .85, 1.5); por(q(162258), 0, -4, 1.2, .7, .8)
por(q(199906), .06, -5); por(q(371786), .16, -7); por(q(194682), .85, -8); por(q(194682), 1.3, -11, vel=1.2); por(q(209772), 1.60, -4, 2.4, .82, 1.2); por(q(209772), 2.04, -11, 1.5, 1.25, .8)
f = le(A + '/../bombeiro/fogo_laco.ogg'); f = np.tile(f / np.abs(f).max(), 6); por(f, .9, -3, 8.4, cauda=2.5)
Y = np.tanh(Y / np.abs(Y).max() * 2.1) * .93; c = le(f'{P}/200972.wav'); r = le(f'{P}/387991.wav'); n = int(16 * SR); c = np.resize(c / np.sqrt((c ** 2).mean()), n + SR); r = np.resize(r / np.sqrt((r ** 2).mean()), n + SR); b = c * .055 + r * .035; w = np.linspace(0, 1, SR); b[:SR] = b[:SR] * w ** .5 + b[n:] * (1 - w) ** .5; b = np.tanh(b[:n] * 1.4)
def grava(n, x, k): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', str(k), f'{A}/{n}.ogg'], input=x.astype(np.float32).tobytes())
grava('explosao', Y, 5); grava('rua', b, 4); i = [np.sqrt((Y[int(t * SR):int((t + .5) * SR)] ** 2).mean()) for t in np.arange(0, 9, 1)]; print('volume por segundo', np.round(20 * np.log10(np.array(i) + 1e-6), 1))
