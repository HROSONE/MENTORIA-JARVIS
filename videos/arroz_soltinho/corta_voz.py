#!/usr/bin/env python3
"""Divide a narração em blocos (mp3 da voz de IA) nas falas do roteiro: python3 corta_voz.py pasta_nar voz.wav falas.json
Acha cada fala pelas palavras ouvidas (nN.w.json), corta no ponto mais quieto entre elas, apara o silêncio das pontas, encurta respiro interno maior que 0,42 s e só ajusta o ganho."""
import sys, json, re, difflib, unicodedata, subprocess, numpy as np
D, SAI, FAL = sys.argv[1:4]; SR = 48000; H = 240                                               # passo de 5 ms
lim = lambda t: [q for q in (re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', w.lower()).encode('ascii', 'ignore').decode()) for w in t.replace('-', ' ').split()) if q]
BL = json.load(open(D + '/blocos.json')); F, V, t = {}, [], 0.
for n, L in BL.items():
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/{n}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy()
    e = np.sqrt([np.mean(x[i:i + 2 * H] ** 2) + 1e-12 for i in range(0, len(x) - H, H)]); alto = np.sqrt(np.mean(np.sort(e)[len(e) // 2:] ** 2)); x *= 10 ** (-17 / 20) / alto; e *= 10 ** (-17 / 20) / alto
    W = [(q, w[1], w[2]) for w in json.load(open(f'{D}/{n}.w.json')) for q in lim(w[0])]; R = [(q, k) for k, f in L for q in lim(f)]; m = {}
    for a, b, c in difflib.SequenceMatcher(None, [r[0] for r in R], [w[0] for w in W], False).get_matching_blocks():
        for i in range(c): m[a + i] = b + i
    ini, fim = {}, {}
    for i, (q, k) in enumerate(R):
        if i in m: ini.setdefault(k, (W[m[i]][1], sum(r[1] == k for r in R[:i]))); fim[k] = (W[m[i]][2], sum(r[1] == k for r in R[i + 1:]))
    C = [0.]
    for (k, _), (p, _) in zip(L, L[1:]):                                                       # fronteira: a pausa mais comprida perto do lugar previsto
        a, b = fim[k][0] + fim[k][1] * .3 - .35, ini[p][0] - ini[p][1] * .3 + .35; i0, i1 = int(a * SR / H), max(int(b * SR / H), int(a * SR / H) + 40); q = e[i0:i1] < .012; best, j = (0, 0), 0
        while j < len(q):
            if q[j]:
                s = j
                while j < len(q) and q[j]: j += 1
                best = max(best, (j - s, s))
            j += 1
        C.append((i0 + best[1] + best[0] / 2) * H / SR if best[0] else (i0 + int(np.argmin(e[i0:i1]))) * H / SR)
        if best[0] * H / SR < .08: print('CONFERIR', n, k, 'pausa', round(best[0] * H / SR, 2))
    C.append(len(x) / SR)
    for (k, f), a, b in zip(L, C, C[1:]):
        i0, i1 = int(a * SR / H), int(b * SR / H); on = np.where(e[i0:i1] > .010)[0]; y = x[max(0, (i0 + on[0]) * H - 1200):(i0 + on[-1] + 2) * H + 2900].copy(); g = np.array([np.sqrt(np.mean(y[i:i + 2 * H] ** 2)) for i in range(0, len(y), H)]); fora, j = np.zeros(len(y), bool), 0
        while j < len(g):
            if g[j] < .010:
                s = j
                while j < len(g) and g[j] < .010: j += 1
                if s and j < len(g) and (j - s) * H / SR > .42: c = ((s + j) * H) // 2; r = int((j - s) * H - .30 * SR) // 2; fora[c - r:c + r] = True
            j += 1
        y = y[~fora]; n2 = np.sort(np.array([np.mean(y[i:i + 480] ** 2) for i in range(0, len(y) - 480, 480)])); y *= 10 ** (.6 * (-17 - 10 * np.log10(n2[len(n2) // 2:].mean())) / 20); r = 240; y[:r] *= np.linspace(0, 1, r); y[-r:] *= np.linspace(1, 0, r); F[f'b{k:02d}'] = [round(t, 4), round(t + len(y) / SR, 4)]; V += [y, np.zeros(SR // 5)]; t += len(y) / SR + .2
V = np.concatenate(V)
# a voz sai do serviço baixa e com estalos altos: segura só os picos e sobe tudo junto
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.'); from limite import segura
V, q = segura(V); V *= 1.33; print('picos segurados em', round(q, 1), '% do tempo')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_s24le', SAI], input=V.astype(np.float32).tobytes(), check=True); json.dump(F, open(FAL, 'w'))
print(len(F), 'falas,', round(sum(b - a for a, b in F.values()), 1), 's de voz, pico', round(20 * np.log10(abs(V).max()), 1))
