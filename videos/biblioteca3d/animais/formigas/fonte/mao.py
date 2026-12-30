"""mão direita (malha MakeHuman, CC0) em centímetros, com pose por ossos, subdivisão e coordenadas próprias para a pele de perto"""
import numpy as np, math
from glb import abre
GL = '/home/user/w/mj/videos/biblioteca3d/personagens/realistas/'
un = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def eixo(e, g): e = un(np.asarray(e, float)); a = math.radians(g); K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def normais(V, I):
    f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); return un(np.stack([np.bincount(I.ravel(), np.repeat(f[:, k], 3), len(V)) for k in range(3)], 1))
def loop(V, I, extra=()):
    """subdivisão de Loop; extra = atributos levados junto (média simples)"""
    n = len(V); E = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); op = np.concatenate([I[:, 2], I[:, 0], I[:, 1]]); K = E[:, 0].astype(np.int64) * n + E[:, 1]; u, pr, inv, ct = np.unique(K, return_index=True, return_inverse=True, return_counts=True); a, b = E[pr, 0], E[pr, 1]; m = len(u)
    so = np.stack([np.bincount(inv, V[op, k], m) for k in range(3)], 1); bo = ct == 1; nv = (V[a] + V[b]) * .375 + so * .125; nv[bo] = (V[a] + V[b])[bo] * .5
    A = np.concatenate([a, b]); B = np.concatenate([b, a]); g = np.bincount(A, minlength=n); sv = np.stack([np.bincount(A, V[B, k], n) for k in range(3)], 1); be = np.where(g == 3, 3 / 16, 3 / (8 * np.maximum(g, 1))); O = V * (1 - g * be)[:, None] + sv * be[:, None]
    e2 = np.zeros(n, bool); e2[a[bo]] = e2[b[bo]] = True; A2 = np.concatenate([a[bo], b[bo]]); B2 = np.concatenate([b[bo], a[bo]]); s2 = np.stack([np.bincount(A2, V[B2, k], n) for k in range(3)], 1); O[e2] = V[e2] * .75 + s2[e2] * .125
    q = len(I); e01, e12, e20 = n + inv[:q], n + inv[q:2 * q], n + inv[2 * q:]; J = np.concatenate([np.stack([I[:, 0], e01, e20], 1), np.stack([I[:, 1], e12, e01], 1), np.stack([I[:, 2], e20, e12], 1), np.stack([e01, e12, e20], 1)]); return np.concatenate([O, nv]), J, [np.concatenate([x, (x[a] + x[b]) * .5]) for x in extra]
class Mao:
    def __init__(s, quem='alexo', lado='r'):
        j, ac, img = abre(GL + quem + '.glb'); no = j['nodes']; me = next(i for i, m in enumerate(j['meshes']) if m['name'] == 'corpo'); nd = next(n for n in no if n.get('mesh') == me); sk = j['skins'][nd['skin']]; p = j['meshes'][me]['primitives'][0]; a = p['attributes']; V = ac(a['POSITION']).astype(float) * 100; J = ac(a['JOINTS_0']).astype(int); W = ac(a['WEIGHTS_0']).astype(float); W = W / (255. if W.max() > 2 else 1.); I = ac(p['indices']).reshape(-1, 3).astype(int); IB = ac(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); s.nomes = [no[i]['name'] for i in sk['joints']]
        B = np.linalg.inv(IB); s.P0 = B[:, :3, 3] * 100; pai = {c: i for i, n in enumerate(no) for c in n.get('children', [])}; s.pai = [sk['joints'].index(pai[i]) if pai.get(i) in sk['joints'] else -1 for i in sk['joints']]
        _, pr, inv = np.unique(np.round(V, 4), axis=0, return_index=True, return_inverse=True); V, J, W, I = V[pr], J[pr], W[pr], inv.ravel()[I]; nb = len(s.nomes); M = np.zeros((len(V), nb)); np.add.at(M, (np.arange(len(V))[:, None], J), W); M /= M.sum(1, keepdims=True)
        ids = [i for i, n in enumerate(s.nomes) if n.endswith('_' + lado) and any(k in n for k in ('hand', 'lowerarm', 'index', 'middle', 'ring', 'pinky', 'thumb'))]; k = M[:, ids].sum(1) > .5; t = k[I].all(1); I = I[t]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 2] != I[:, 0])]; u = np.unique(I); mp = np.zeros(len(V), int); mp[u] = np.arange(len(u)); s.V, s.M, s.I = V[u], M[u], mp[I]; s.l = lado
        s.b = {n[:-2]: i for i, n in enumerate(s.nomes) if n.endswith('_' + lado)}
        # referencial: punho -> base do médio = y; dorso = z
        P = lambda n: s.P0[s.b[n]]; y = un(P('middle_01') - P('hand')); x = un(P('index_01') - P('pinky_01')); x = un(x - y * (x @ y)); x = -x; z = np.cross(x, y); R = np.stack([x, y, z]); o = P('hand'); s.V = (s.V - o) @ R.T; s.P0 = (s.P0 - o) @ R.T
        N = normais(s.V, s.I); s.z = 1
    def ponta(s, d): i = s.b[d + '_03']; k = s.M[:, i] > .5; q = s.V[k]; a = un(s.P0[i] - s.P0[s.b[d + '_02']]); return s.P0[i] + a * ((q - s.P0[i]) @ a).max()
    def pose(s, giros, V=None, M=None):
        """giros {osso: matriz 3x3 no referencial da mão}, aplicados do punho para a ponta"""
        V = s.V if V is None else V; M = s.M if M is None else M; nb = len(s.nomes); R = [None] * nb; T = [None] * nb
        def f(i):
            if R[i] is None:
                p = s.pai[i]; Rp, Tp = (np.eye(3), np.zeros(3)) if p < 0 else f(p); g = giros.get(s.nomes[i][:-2] if s.nomes[i].endswith('_' + s.l) else '', np.eye(3)); R[i] = Rp @ g; T[i] = Rp @ (s.P0[i] - g @ s.P0[i]) + Tp
            return R[i], T[i]
        O = np.zeros_like(V)
        for i in range(nb):
            w = M[:, i]
            if w.max() > 1e-6: Ri, Ti = f(i); O += w[:, None] * (V @ Ri.T + Ti)
        s.R, s.T = R, T; return O
DEDOS = ('index', 'middle', 'ring', 'pinky', 'thumb')
def aponta(curva=.0):
    """indicador esticado, os outros dobrados, polegar encostado"""
    X = lambda a: eixo((1, 0, 0), -a); g = {}
    g['index_01'] = X(16 + curva); g['index_02'] = X(20 + curva); g['index_03'] = X(10 + curva * .6)
    for d, (a, b, c, l) in dict(middle=(52, 84, 48, 0), ring=(60, 88, 50, 3), pinky=(62, 86, 50, 6)).items(): g[d + '_01'] = eixo((0, 0, 1), l) @ X(a); g[d + '_02'] = X(b); g[d + '_03'] = X(c)
    g['thumb_01'] = eixo((0, 1, 0), 34) @ eixo((0, 0, 1), -14); g['thumb_02'] = eixo((0, .3, 1), -18); g['thumb_03'] = eixo((0, .2, 1), -34); return g
def veste(m, niv=3):
    """subdivide e dá uv por dedo. -> V, M (pesos), I, regiões [(nome, I da região, uv por vértice)]"""
    V, M, I = m.V, m.M, m.I; V0 = V
    for k in range(niv): V, I, (M,) = loop(V, I, (M,))
    M = M / M.sum(1, keepdims=True); b = m.b; pes = np.stack([M[:, [b[f'{d}_0{k}'] for k in (1, 2, 3)]].sum(1) for d in DEDOS] + [M[:, b['hand']] + M[:, b['lowerarm']]], 1); q = pes[I].sum(1).argmax(1); UV = []; info = {}
    for k, d in enumerate(DEDOS):
        P = np.stack([m.P0[b[f'{d}_0{j}']] for j in (1, 2, 3)] + [m.ponta(d)]); L = np.linalg.norm(np.diff(P, axis=0), axis=1); T = un(np.diff(P, axis=0)); s = np.zeros(len(V)); best = np.full(len(V), 1e9); rad = np.zeros((len(V), 3)); ei = np.zeros((len(V), 3))
        for j in range(3):
            w = V - P[j]; t = w @ T[j]; tc = np.clip(t, 0 if j else -99, L[j] if j < 2 else 99); r = w - tc[:, None] * T[j]; D = np.linalg.norm(r, axis=1); u = D < best; best = np.where(u, D, best); s = np.where(u, j + tc / L[j], s); rad[u] = r[u]; ei[u] = T[j]
        dor = np.array([0, 0, 1.]) if d != 'thumb' else un(np.array([-.75, -.25, .62])); dor = un(dor - ei * (ei @ dor)[:, None]); lad = np.cross(ei, dor); an = np.degrees(np.arctan2(np.sum(rad * lad, 1), np.sum(rad * dor, 1)))
        c, w = dict(index=(-11, 90), thumb=(-27, 88)).get(d, (-3, 77)); an = (an - c + 180) % 360 - 180; g = np.abs(an); g = np.where(g < w, g / w * 90, 90 + (g - w) / (180 - w) * 90); UV.append(np.stack([.5 + np.sign(an) * g / 360, np.clip(1 - s / 3., .004, .996)], 1))
    UV.append(np.stack([V[:, 0] / 3.6, V[:, 1] / 3.6], 1)); UV = UV
    # emenda da textura cai na palma: triângulo que cruza ganha vértices próprios
    reg = []; idx = np.arange(len(V)); tot = len(V)
    for k, d in enumerate(DEDOS + ('palma',)):
        J = I[q == k].copy(); U = UV[k]
        if k < 5:
            uu = U[J][..., 0]; cr = np.ptp(uu, axis=1) > .5; Jc = J[cr]; sob = uu[cr] < .5; orig = Jc[sob]; Jc[sob] = tot + np.arange(len(orig)); J[cr] = Jc; ex = orig
        else: ex = np.zeros(0, int)
        reg.append([d, J, U, ex, tot]); tot += len(ex)
    idx = np.concatenate([idx] + [r[3] for r in reg]); out = []
    for d, J, U, ex, t0 in reg: U2 = np.zeros((tot, 2)); U2[:len(V)] = U; U2[t0:t0 + len(ex)] = U[ex] + [1, 0]; out.append((d, J, U2))
    return V, M, I, out, idx
