#!/usr/bin/env python3
"""Captura da CMU em BVH -> .npz com o GIRO GLOBAL de cada junta (quatérnio w,x,y,z) e a posição, em metros, y para cima, a 30 fps.
Serve ao ator de cinema do Blender (personagens/realistas/captura.py): com o giro dá para saber para onde a cabeça e a palma olham, o que o .json (só posições) não guarda.
uso: python3 -I bvh2npz.py entrada.bvh saida.npz [de ate (segundos)] [fps da captura, padrão pelo arquivo]
Dados da CMU Graphics Lab Motion Capture Database (http://mocap.cs.cmu.edu): uso livre, inclusive em produtos comerciais (não revender os dados brutos)."""
import sys, math, numpy as np
ESC = (1.0 / 0.45) * 0.0254
def le(arq):
    J, pai, off, can = [], [], [], []; pilha = []; fim = 0
    with open(arq) as f:
        for l in f:
            p = l.split()
            if not p: continue
            if p[0] in ('ROOT', 'JOINT'): J.append(p[1]); pai.append(pilha[-1] if pilha else -1); off.append(None); can.append([]); ult = len(J) - 1
            elif p[0] == 'End': J.append(J[pilha[-1]] + '_fim'); pai.append(pilha[-1]); off.append(None); can.append([]); ult = len(J) - 1
            elif p[0] == '{': pilha.append(ult)
            elif p[0] == '}': pilha.pop()
            elif p[0] == 'OFFSET': off[ult] = [float(x) for x in p[1:4]]
            elif p[0] == 'CHANNELS': can[ult] = p[2:]
            elif p[0] == 'Frame': dt = float(p[2]); break
        D = np.array([[float(x) for x in l.split()] for l in f if l.strip()], np.float64)
    return J, pai, np.array(off, float), can, D, dt
def eixo(a, g):
    c, s = np.cos(np.radians(g)), np.sin(np.radians(g)); R = np.zeros((len(g), 3, 3)); i, j, k = {'X': (0, 1, 2), 'Y': (1, 2, 0), 'Z': (2, 0, 1)}[a]; R[:, i, i] = 1; R[:, j, j] = c; R[:, k, k] = c; R[:, j, k] = -s; R[:, k, j] = s; return R
def quat(R):
    q = np.zeros((len(R), 4)); t = R[:, 0, 0] + R[:, 1, 1] + R[:, 2, 2]
    K = np.stack([1 + t, 1 + R[:, 0, 0] - R[:, 1, 1] - R[:, 2, 2], 1 - R[:, 0, 0] + R[:, 1, 1] - R[:, 2, 2], 1 - R[:, 0, 0] - R[:, 1, 1] + R[:, 2, 2]], 1); m = K.argmax(1)
    a, b, c = R[:, 2, 1] - R[:, 1, 2], R[:, 0, 2] - R[:, 2, 0], R[:, 1, 0] - R[:, 0, 1]; d, e, f = R[:, 1, 0] + R[:, 0, 1], R[:, 0, 2] + R[:, 2, 0], R[:, 2, 1] + R[:, 1, 2]
    T = [np.stack([K[:, 0], a, b, c], 1), np.stack([a, K[:, 1], d, e], 1), np.stack([b, d, K[:, 2], f], 1), np.stack([c, e, f, K[:, 3]], 1)]
    for i in range(4): q[m == i] = T[i][m == i]
    q /= np.linalg.norm(q, axis=1)[:, None]
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return q
def converte(arq, fps=None, de=None, ate=None):
    J, pai, off, can, D, dt = le(arq); fps = fps or round(1 / dt); D = D[1:]                       # o 1º quadro do espelho é a pose em T
    a, b = int((de or 0) * fps), int(ate * fps) + 1 if ate else len(D); D = D[a:b:max(1, round(fps / 30))]; n = len(D); G, P = [], []; k = 0
    for i, c in enumerate(can):
        R = np.repeat(np.eye(3)[None], n, 0); t = np.repeat(off[i][None], n, 0)
        for x in c:
            v = D[:, k]; k += 1
            if x.endswith('position'): t = t.copy(); t[:, 'XYZ'.index(x[0])] = v
            else: R = R @ eixo(x[0], v)
        if pai[i] < 0: G.append(R); P.append(t)
        else: G.append(G[pai[i]] @ R); P.append(P[pai[i]] + np.einsum('nij,nj->ni', G[pai[i]], np.repeat(off[i][None], n, 0)))
    return dict(juntas=np.array(J), pai=np.array(pai), repouso=(off * ESC).astype(np.float32), q=np.stack([quat(g) for g in G], 1).astype(np.float32), p=(np.stack(P, 1) * ESC).astype(np.float32), fps=30)
if __name__ == '__main__':
    a = sys.argv; r = converte(a[1], float(a[5]) if len(a) > 5 else None, float(a[3]) if len(a) > 3 else None, float(a[4]) if len(a) > 4 else None); np.savez_compressed(a[2], **r); print(a[2], len(r['q']), 'quadros a 30 fps', round(len(r['q']) / 30, 1), 's', len(r['juntas']), 'juntas')
