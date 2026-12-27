"""SEGUNDO CORTE (pedido do dono, itens 1 a 12): tira repetições e sobras da voz depois do filme montado, sem refazer tudo.
O filme pronto continua no tempo antigo (linha.json). Aqui ficam: CORTES = [fim do trecho tirado (s), quadros tirados, início e fim da janela em que a IMAGEM acelera de leve para alcançar a voz].
None na janela = a imagem pula no início do plano. uso: cortes2.py voz_final.wav saida.wav plano.json"""
import sys, os, json, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); Q = 24
CORTES = [(37.78, 44, 35.6, 42.4), (94.85, 44, 92.95, None), (98.01, 10, 97.75, 100.9), (102.11, 8, 101.9, 104.9), (211.8, 28, 210.6, 215.7), (274.59, 44, 270.0, 277.8), (295.64, 23, 294.7, 297.6),
          (378.97, 13, 378.75, 383.6), (388.38, 65, 385.7, 392.4), (411.81, 7, 411.3, 416.5), (426.07, 20, 422.9, 425.6), (480.91, 23, 480.0, 484.2)]
TIRA = sum(c[1] for c in CORTES) / Q
_X, _Y = [0.], [0.]                                                        # curva da imagem: tempo novo -> tempo antigo
_d = 0.
for f, n, a, b in CORTES:
    D = n / Q
    if b is None: _X += [a - _d - 1e-4, a - _d]; _Y += [a - 1e-4, a + D]
    else:
        u = np.linspace(0, 1, 60); x0, x1 = a - _d, b - _d - D; _X += list(x0 + u * (x1 - x0)); _Y += list(x0 + u * (x1 - x0) + _d + D * (3 * u ** 2 - 2 * u ** 3))
    _d += D
_X.append(1000.); _Y.append(1000. + _d)
velho = lambda t: float(np.interp(t, _X, _Y))                                # tempo novo da imagem -> antigo
novo = lambda t: float(np.interp(t, _Y, _X))                                 # tempo antigo da imagem -> novo
def voz_nova(t): return t - sum(n / Q if t >= f - .005 else max(0, t - (f - n / Q)) for f, n, *_ in CORTES)   # tempo antigo da fala -> novo (corte seco)
def palavras(W): return [[w, voz_nova(a), voz_nova(b)] for w, a, b in W if not any(f - n / Q <= (a + b) / 2 < f - .005 for f, n, *_ in CORTES)]
if __name__ == '__main__':
    from scipy.io import wavfile
    sr, x = wavfile.read(sys.argv[1]); out = []; k = 0
    for f, n, *_ in CORTES: b = round((f - .004) * sr); a = b - n * sr // Q; print(f, 'nível na emenda', round(float(np.abs(x[a - 48:a + 48]).max()), 4), round(float(np.abs(x[b - 48:b + 48]).max()), 4)); out.append(x[k:a]); k = b
    out.append(x[k:]); v = np.concatenate(out); wavfile.write(sys.argv[2], sr, v); FIM = json.load(open(AQ + '/linha.json'))['fim']; N = round(FIM * Q) - round(TIRA * Q); P = []
    for i in range(N): t = velho(i / Q); o = round(t * Q); P.append([i, o, None if abs(t * Q - o) < .01 else round(t, 5)])
    json.dump(P, open(sys.argv[3], 'w')); print('tirado', round(TIRA, 2), 's; filme novo', N, 'quadros =', f'{N / Q // 60:.0f}:{N / Q % 60:05.2f}', '; quadros a refazer', sum(p[2] is not None for p in P), '; maior salto', max(abs(b[1] - a[1]) for a, b in zip(P, P[1:])))
