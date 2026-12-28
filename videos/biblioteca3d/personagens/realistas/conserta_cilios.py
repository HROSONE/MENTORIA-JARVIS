"""cílios plantados num triângulo que não desce com a pálpebra ficavam para trás com o olho fechado: passa a raiz deles para o cílio bom mais perto. uso: conserta_cilios.py cinema/<x>_ator.npz [grava]"""
import sys, numpy as np
f = sys.argv[1]; z = dict(np.load(f)); N = [str(n) for n in z['nomes']]; w = np.array([1. if n in ('eye-left-closure', 'eye-right-closure') else 0 for n in N]); B, D = z['B'], np.tensordot(w, z['DE'], 1); muda = 0
for n in ('cilio', 'sobrancelha'):
    I, W, P = z[n + '_i'], z[n + '_w'], z[n + '_p']; W = W[..., None]; d = (D[I] * W).sum(1)[:, 2]; cima = P[:, -1, 2] > P[:, 0, 2]; r = P[:, 0]
    for s in (-1, 1):
        k = np.where((r[:, 0] * s > 0) & (cima | (n != 'cilio')))[0]; k = k[np.argsort(r[k, 0])]; q = d[k] * 1000; print(n, s, len(k), 'desce mm: min/med/max', q.min().round(1), np.median(q).round(1), q.max().round(1), 'por posição', [round(float(np.median(q[i:i + max(1, len(k) // 8)])), 1) for i in range(0, len(k), max(1, len(k) // 8))])
        if n == 'cilio':
            o = (B[I[k]] * W[k]).sum(1); a = np.abs(o - r[k]).max(1) * 1000; print('   distância raiz-triângulo mm', np.percentile(a, [50, 95, 100]).round(1))
            v = -q; e = np.minimum(np.maximum.accumulate(v), np.maximum.accumulate(v[::-1])[::-1]); ruim = v < e - 1.2; bom = np.where(~ruim)[0]; print('   ficam para trás', ruim.sum(), 'de', len(k))
            for j in np.where(ruim)[0]: g = k[bom[np.abs(r[k[bom], 0] - r[k[j], 0]).argmin()]]; z['cilio_i'][k[j]] = z['cilio_i'][g]; z['cilio_w'][k[j]] = z['cilio_w'][g]; muda += 1
if len(sys.argv) > 2: np.savez(f, **z); print('GRAVADO', muda)
