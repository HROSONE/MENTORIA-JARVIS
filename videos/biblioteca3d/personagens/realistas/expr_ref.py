#!/usr/bin/env python3
# EXPRESSÕES A PARTIR DA REFERÊNCIA: cada rosto da imagem vira um alvo de forma próprio (dia1, dia2...). O deslocamento dos 468 pontos entre o rosto neutro e cada rosto
# vira um campo suave (RBF) com lábio de cima e de baixo SEPARADOS (a boca abre sem rasgar) e pálpebras deslizando sobre o globo do olho.
# uso: python3 expr_ref.py fichas/davi.json --dados D --foto m4.png --ref dias.json --painel 6 --mm 0.43 --pontos fichas/davi_pontos.npz --saida fichas/davi_dias.npz
import json, sys, os, numpy as np
os.environ['SEM_ESCALA'] = '1'                                                                    # a foto do modelo é tirada sem a escala da cabeça
from scipy.interpolate import RBFInterpolator
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mh import corpo
def arg(n, d=None): return sys.argv[sys.argv.index('--' + n) + 1] if '--' + n in sys.argv else d
FI = json.load(open(sys.argv[1])); V, VT, F, G, gr = corpo(arg('dados'), FI['corpo'], os.path.dirname(os.path.abspath(sys.argv[1]))); B = np.stack([V[:, 0] * .1, -V[:, 2] * .1, V[:, 1] * .1], -1); B[:, 2] -= B[sorted(gr['body'])][:, 2].min()
z = np.load(arg('pontos')); BI, BW, ok = z['i'], z['w'], z['ok'].copy(); ok[468:] = False; Q = (B[BI] * BW[..., None]).sum(1); RJ = json.load(open(arg('ref'))); P6 = np.array(RJ[arg('painel', '6')]['P']); MM = float(arg('mm', .43)) / 1000; cam = np.array(json.load(open(arg('foto') + '.json'))['cam']); dep = Q[168, 1] - cam[1]
firmes = [168, 6, 197, 195, 133, 362, 127, 356, 234, 454, 162, 389]; cs = [61, 291]; dentro_sup, dentro_inf = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308], [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308]
x0, x1 = Q[61, 0], Q[291, 0]; xm, meia = (x0 + x1) / 2, abs(x1 - x0) / 2; o = np.argsort(Q[dentro_sup, 0]); o2 = np.argsort(Q[dentro_inf, 0]); costura = lambda x: (np.interp(x, Q[dentro_sup, 0][o], Q[dentro_sup, 2][o]) + np.interp(x, Q[dentro_inf, 0][o2], Q[dentro_inf, 2][o2])) / 2
corpo_i = np.array(sorted(gr['body'])); P = B[corpo_i]; qz = Q[152, 2]; ez = Q[168, 2]; yc = Q[234, 1]; rng = np.random.default_rng(2)
anc = np.concatenate([P[rng.choice(np.where((P[:, 2] > qz) & (P[:, 1] > yc + .012) | (P[:, 2] > ez + .062))[0], 200, replace=False)], P[rng.choice(np.where((P[:, 2] < qz - .035) & (P[:, 2] > qz - .12) & (np.abs(P[:, 0]) < .1))[0], 90, replace=False)]])
testa = [10, 338, 297, 332, 284, 251, 109, 67, 103, 54, 21]; ok[testa] = False; perto = np.where((B[:, 2] > qz - .06) & (B[:, 2] < ez + .10) & (np.abs(B[:, 0]) < .10))[0]; baixo_v = B[perto, 2] < costura(B[perto, 0]); lig = np.clip((np.abs(B[perto, 0] - xm) - meia) / .007, 0, 1); lig = (lig * lig * (3 - 2 * lig))[:, None]
SI = {i for i in range(468) if abs(Q[i, 0] - xm) < meia + .002 and Q[i, 2] < costura(Q[i, 0]) - .0002 or i in dentro_inf[1:-1]}; SS = {i for i in range(468) if abs(Q[i, 0] - xm) < meia + .002 and Q[i, 2] >= costura(Q[i, 0]) - .0002} - SI - {61, 291, 78, 308}; SI -= {61, 291, 78, 308}
OL = []
for l in 'lr': g = np.array(sorted(gr[f'helper-{l}-eye'])); c = (B[g].max(0) + B[g].min(0)) / 2; R = (B[g][:, 2].max() - B[g][:, 2].min()) / 2; OL.append((c, R))
viz = {}
for (vs, _), g in zip(F, G):
    if g == 'body':
        for i, v in enumerate(vs): viz.setdefault(v, set()).add(vs[i - 1]); viz[v].add(vs[(i + 1) % len(vs)])
# lábio de cima ou de baixo: pelo caminho na malha até sementes claras (3 mm acima/abaixo da costura). Pela altura não serve: a parte de dentro do lábio de baixo sobe acima da costura e vira uma película na frente dos dentes
from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import dijkstra
loc = {v: i for i, v in enumerate(perto)}; ar = [(loc[v], loc[u]) for v in perto if v in viz for u in viz[v] if u in loc]; ii, jj = np.array(ar).T; g_ = csr_matrix((np.linalg.norm(B[perto][ii] - B[perto][jj], axis=1) + 1e-7, (ii, jj)), shape=(len(perto),) * 2); dzc = B[perto, 2] - costura(B[perto, 0]); fr = (B[perto, 1] < Q[13, 1] + .004)
dU = dijkstra(g_, indices=np.where((dzc > .003) & fr)[0], min_only=True); dL = dijkstra(g_, indices=np.where((dzc < -.003) & fr)[0], min_only=True); na_malha = np.array([v in viz for v in perto]); baixo_v = np.where(na_malha, dL < dU, baixo_v)
SAI = {}
for k in RJ:
    if k == arg('painel', '6'): continue
    A = np.array(RJ[k]['P']); a, b = A[firmes, :2], P6[firmes, :2]; ma, mb = a.mean(0), b.mean(0); U, s, Vt = np.linalg.svd((a - ma).T @ (b - mb)); R = (U @ Vt).T; A2 = (A[:, :2] - ma) @ R.T + mb; d = A2 - P6[:, :2]; dz = A[:, 2] - P6[:, 2]; dz -= dz[firmes].mean()
    es = (Q[:, 1] - cam[1]) / dep; D = np.stack([d[:, 0] * MM * es, dz * MM * float(arg('fundo', .55)), -d[:, 1] * MM * es], 1)
    def campo(tira):
        us = np.array([i for i in range(468) if ok[i] and i not in tira]); X = np.concatenate([Q[us], anc]); Y = np.concatenate([D[us], np.zeros_like(anc)]); _, u = np.unique(np.round(X, 4), axis=0, return_index=True); return RBFInterpolator(X[u] * 10, Y[u], kernel='linear', smoothing=.008, degree=0)(B[perto] * 10)
    CU, CL = campo(SI), campo(SS); M = (CU + CL) / 2; C = np.where(baixo_v[:, None], CL, CU) * (1 - lig) + M * lig; DV = np.zeros_like(B); DV[perto] = C
    lado = np.zeros(len(B), int); lado[perto] = np.where(lig[:, 0] < .5, np.where(baixo_v, 1, 2), 0); li = [i for i in perto if i in viz]
    for _ in range(2):                                                                            # alisa sem misturar os dois lábios
        N_ = DV.copy()
        for i in li:
            vz = [j for j in viz[i] if lado[i] == lado[j] or 0 in (lado[i], lado[j])]
            if vz: N_[i] = DV[i] * .5 + DV[vz].mean(0) * .5
        DV = N_
    N = B + DV
    for c, R_ in OL:                                                                              # pálpebra desliza no globo
        d0 = np.linalg.norm(B[corpo_i] - c, axis=1); w = np.clip((R_ + .0085 - d0) / .0055, 0, 1) * (B[corpo_i][:, 1] < c[1] + .004); v = N[corpo_i] - c; d1 = np.linalg.norm(v, axis=1); N[corpo_i] = c + v / d1[:, None] * (d1 + (d0 - d1) * w)[:, None]
    for h in gr:
        if h.startswith('helper-') and ('eye' in h and 'lash' not in h or h in ('helper-upper-teeth',)): N[sorted(gr[h])] = B[sorted(gr[h])]
    q = sorted(gr.get('helper-lower-teeth', [])); jaw = D[[152, 175, 199]].mean(0); N[q] = B[q] + jaw * .9; q = sorted(gr.get('helper-tongue', [])); N[q] = B[q] + jaw * .7
    DN = N - B; mu = np.where(np.abs(DN).max(1) > 2e-6)[0]; SAI[f'dia{k}_i'] = mu.astype(np.int32); SAI[f'dia{k}_d'] = np.stack([DN[mu, 0], DN[mu, 2], -DN[mu, 1]], 1).astype(np.float32) * 10; Qn = (N[BI] * BW[..., None]).sum(1); er = np.linalg.norm((Qn - Q - D)[ok][:, [0, 2]], axis=1) * 1000; print('dia', k, 'movimento máx', round(float(np.linalg.norm(DN, axis=1).max() * 1000), 1), 'mm; sobra média', round(float(er.mean()), 2), 'mm; abertura da boca', round(float((Qn[13, 2] - Qn[14, 2]) * 1000), 1), 'mm')
np.savez_compressed(arg('saida'), **SAI)
