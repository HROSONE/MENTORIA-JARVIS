"""Tira as pausas da narração (sobra .13 s entre frases) e leva junto o tempo de cada palavra: aperta.py v.wav palavras_brutas.json saida.wav palavras.json"""
import sys, json, wave, numpy as np
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.; P = json.load(open(sys.argv[2])); h = sr // 200
e = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(4 * h) / (4 * h), 'same')[::h]) + 1e-6); q = e < -44; FICA = .13; cortes = []; i = 0
while i < len(q):
    if q[i]:
        j = i
        while j < len(q) and q[j]: j += 1
        if (j - i) * h / sr > FICA: a, b = i * h, j * h; k = int(FICA * sr / 2); cortes.append((a + k, b - k) if j < len(q) and i else (a, b - k) if not i else (a + k, b))
        i = j
    i += 1
f = int(.008 * sr); out = np.zeros(0); a0 = 0
for a, b in cortes + [(len(x), len(x))]:
    t = x[a0:a].copy(); g = min(f, len(t)); t[:g] *= np.linspace(0, 1, g) if a0 else 1; t[len(t) - g:] *= np.linspace(1, 0, g); out = np.concatenate([out, t]); a0 = b
mapa = lambda t: t - sum(max(0, min(t, b / sr) - a / sr) for a, b in cortes); R = [(p, round(mapa(a), 3), round(mapa(b), 3)) for p, a, b in P]
out = out / abs(out).max() * .84; o = wave.open(sys.argv[3], 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((out * 32767).astype(np.int16).tobytes()); json.dump(dict(dur=len(out) / sr, P=R), open(sys.argv[4], 'w'), ensure_ascii=False); print(round(len(x) / sr, 2), '->', round(len(out) / sr, 2)); print(' '.join(f'{p}[{a}]' for p, a, b in R))
