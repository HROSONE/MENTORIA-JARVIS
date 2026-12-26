"""Abre silêncio na narração onde a AÇÃO corre sem voz (regra do dono) e grava palavras.json com o tempo final de cada palavra.
respiros.py <pasta com voz.wav, cortes.json e todas.json> <saida.wav>"""
import sys, json, re, unicodedata, numpy as np
from scipy.io import wavfile
P, O = sys.argv[1:3]; W = json.load(open(P + '/todas.json')); C = json.load(open(P + '/cortes.json')); sr, x = wavfile.read(P + '/voz.wav')
nor = lambda s: re.sub(r'[^a-z0-9]', '', ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c)))
# (fim da frase falada, segundos de ação sem voz depois dela)
R = [('mais doida do que parece', 2.6), ('manda áudio viu', .8), ('de queijo voa também', .5), ('fica aquele silêncio', 2.6), ('igual uma estrela', .8), ('dá pra ir pra marte', .5), ('lavar a xícara', .9), ('tá sim e você', .6),
     ('que você tá longe', 1.6), ('ajuda ninguém', .5), ('já acabou', .7), ('então segura firme', .5), ('pousou', 3.2), ('pra cair no chão', 1.6), ('já até fotografou isso', 3.0), ('naquele pontinho ali', 1.0), ('responde agora não', 1.4),
     ('de noite só chiado', 1.6), ('passou por isso', .9), ('parabéns pra ele mesmo', 4.6), ('queijo vazio na mão', 1.0), ('você ia voltar', .6), ('que o robô não', 3.0), ('deve ser marte', .8)]
N = [nor(w[0]) for w in W]; ins = []; k = 0
for frase, s in R:
    q = [nor(p) for p in frase.split()]; i = next((i for i in range(k, len(N) - len(q) + 1) if N[i:i + len(q)] == q), None)
    if i is None: sys.exit('não achei: ' + frase + ' | ' + ' '.join(N[k:k + 30]))
    k = i + len(q); t = W[k - 1][2]
    c = min((c[2] + c[1] - c[0] + .05 for c in C), key=lambda z: abs(z - t)); ins.append((c, s, frase, k))     # emenda mais próxima do fim da palavra
    if abs(c - t) > .35: print('CONFERIR', frase, round(t, 2), round(c, 2))
INI = .35; out = [np.zeros(int(INI * sr), np.float32)]; a = 0
for c, s, *_ in ins: b = int(c * sr); out += [x[a:b], np.zeros(int(s * sr), np.float32)]; a = b
out.append(x[a:]); v = np.concatenate(out); wavfile.write(O, sr, v)
def d(t, i, fim=0):                                   # i = número da palavra: quem vem depois do respiro anda, quem vem antes fica
    v = t + INI + sum(s for c, s, f, k in ins if k <= i); ant = max([c + INI + sum(s2 for c2, s2, f2, k2 in ins if k2 <= k) for c, s, f, k in ins if k <= i], default=0); return round(max(v, ant), 3)
PF = [[w[0].strip(), d(w[1], i), d(w[2], i)] for i, w in enumerate(W)]
json.dump(dict(P=PF, voz=round(len(v) / sr, 2), respiros=[[round(c + INI + sum(s2 for c2, s2, f2, k2 in ins if k2 < k), 3), s, f] for c, s, f, k in ins]), open('palavras.json', 'w'), ensure_ascii=False); print('voz final', round(len(v) / sr, 1), 's; respiros', round(sum(z[1] for z in ins), 1))
