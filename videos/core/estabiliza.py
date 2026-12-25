#!/usr/bin/env python3
"""Tira o "tremelique" de render 3D: a limpeza de ruído do Blender trabalha quadro por quadro e inventa a pele, o cabelo e a parede um pouco diferentes a cada vez (parece que pisca).
Aqui cada quadro é somado com os vizinhos DEPOIS de alinhar o movimento (fluxo óptico): o ruído, que é sorteado, se cancela; o que se mexe de verdade fica no lugar.
uso: python3 estabiliza.py 'pasta/cena_%04d.jpg' saida_pasta [--de 0 --ate 167] [--cortes 72,120] [--vizinhos 3] [--forca 1.5] [--passes 1] [--sem 98-112] [--processos 0]
--cortes = primeiro quadro de cada plano novo (nunca mistura planos; cortes fortes também são achados sozinhos). --sem = trechos que ficam como estão (luz que falha).
Precisa de opencv (pip install opencv-python-headless; no Colab já vem)."""
import sys, os, argparse, multiprocessing, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
ALT = 360                                                                       # altura em que o movimento é medido: mais que isso só gasta tempo
def le(p): return cv2.imread(p, cv2.IMREAD_COLOR).astype(np.float32) / 255
def pequeno(a, s): h, w = a.shape[:2]; b = cv2.GaussianBlur(a, (0, 0), s) if s > 0 else a; return b if h <= ALT else cv2.resize(b, (round(w * ALT / h), ALT), interpolation=cv2.INTER_AREA)
def cinza(a, s): return (np.clip(np.maximum(cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (0, 0), s), 0) ** .8, 0, 1) * 255).astype(np.uint8)
def puxa(img, fl, modo=cv2.INTER_LINEAR):
    h, w = fl.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); return cv2.remap(img, x + fl[..., 0], y + fl[..., 1], modo, borderMode=cv2.BORDER_REPLICATE)
def ruido_medio(P): return max(.0010, float(np.median([np.median(np.abs(a - b)) for a, b in zip(P, P[1:])])) * 1.4826) if len(P) > 1 else .002
def bloco(arg):
    ent, sai, N, plano, u, v, i0, i1, K, forca, sem, passes = arg; cv2.setNumThreads(1); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setUseSpatialPropagation(True)
    I = [le(ent % f) for f in N[u:v]]; pl = plano[u:v]; n = len(I); h, w = I[0].shape[:2]; base = I; sig = ruido_medio([pequeno(a, 0) for a in I])
    for p in range(passes):                                                     # no 2º passe o alinhamento e a comparação usam o resultado do 1º; a soma usa sempre os originais
        P = [pequeno(a, 0) for a in base]; e = P[0].shape[0] / 360; G = [cinza(a, (1.3 if p == 0 else .8) * e) for a in P]; F = {}; S = []
        def fluxo(a, b):
            if (a, b) not in F: F[a, b] = D.calc(G[a], G[b], None)
            return F[a, b]
        for f in range(n):
            if N[u + f] in sem or (p == passes - 1 and not i0 <= u + f < i1): S.append(I[f]); continue
            som, pes = I[f].copy(), np.ones((h, w), np.float32)
            for k in range(-K, K + 1):
                j = f + k
                if k == 0 or j < 0 or j >= n or pl[j] != pl[f] or N[u + j] in sem: continue
                fl, vo = fluxo(f, j), fluxo(j, f); ida = np.linalg.norm(fl + puxa(vo, fl), axis=2)                                  # ida e volta: se não fecha, ali apareceu ou sumiu coisa
                d = cv2.GaussianBlur(np.abs(puxa(P[j], fl) - P[f]).mean(2), (0, 0), (2.0 if p == 0 else 1.4) * e); t = sig * (2.2 if p == 0 else 1.5) * forca + .004
                m = np.exp(-(d / t) ** 2) * np.exp(-(ida / (.8 * e)) ** 2) * (1 - .10 * (abs(k) - 1)); m = m.astype(np.float32)
                if m.shape != (h, w): q = h / m.shape[0]; m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR); fl = cv2.resize(fl, (w, h), interpolation=cv2.INTER_CUBIC) * q
                som += puxa(I[j], fl, cv2.INTER_CUBIC) * m[..., None]; pes += m
            S.append(som / pes[..., None])
        base = S
    for k in range(i0, i1): cv2.imwrite(os.path.join(sai, os.path.basename(ent) % N[k]), np.clip(base[k - u] * 255 + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97])
    return N[i0], round(sig * 255, 2)
def principal():
    q = argparse.ArgumentParser(); q.add_argument('entrada'); q.add_argument('saida'); q.add_argument('--de', type=int, default=0); q.add_argument('--ate', type=int, default=-1); q.add_argument('--cortes', default=''); q.add_argument('--vizinhos', type=int, default=3); q.add_argument('--forca', type=float, default=1.5); q.add_argument('--passes', type=int, default=1); q.add_argument('--sem', default=''); q.add_argument('--bloco', type=int, default=16); q.add_argument('--processos', type=int, default=0); a = q.parse_args(); ate = a.ate
    if ate < 0:
        ate = a.de
        while os.path.exists(a.entrada % (ate + 1)): ate += 1
    N = list(range(a.de, ate + 1)); cortes = {int(x) for x in a.cortes.split(',') if x}; sem = set()
    for x in a.sem.split(','):
        if x: u, v = (x.split('-') + [x])[:2]; sem |= set(range(int(u), int(v) + 1))
    os.makedirs(a.saida, exist_ok=True); K = a.vizinhos; T = a.bloco; peq = [cv2.resize(cv2.cvtColor(le(a.entrada % f), cv2.COLOR_BGR2GRAY), (64, 36), interpolation=cv2.INTER_AREA) for f in N]; plano = [0]
    for k in range(1, len(N)): plano.append(plano[-1] + int(N[k] in cortes or np.abs(peq[k] - peq[k - 1]).mean() > .16))
    L = [(a.entrada, a.saida, N, plano, max(0, i - a.passes * K), min(len(N), i + T + a.passes * K), i, min(len(N), i + T), K, a.forca, sem, a.passes) for i in range(0, len(N), T)]; print('planos', max(plano) + 1, 'quadros', len(N), flush=True)
    with ProcessPoolExecutor(a.processos or max(1, (os.cpu_count() or 2) - 1), mp_context=multiprocessing.get_context('spawn')) as ex:      # 'spawn': com 'fork' o OpenCV trava
        for r in ex.map(bloco, L): print('bloco', *r, flush=True)
if __name__ == '__main__': principal()
