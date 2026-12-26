"""Segunda mão no rosto do ator (Blender): blender -b cinema/davi_ator.blend --python rosto_fino.py -- entrada.npz saida.blend
1. preenche a vala entre a maçã do rosto e a orelha (embaixo da costeleta) e dá um pouco de volume à bochecha
2. sobrancelha cheia; costeleta que termina desfiada; cílios presos na borda certa da pálpebra
3. expressões com campo largo e macio (testa, sobrancelha e bochecha andam juntas), no lugar das que mexiam 30 pontos
Roda uma vez sobre o ator montado pelo ator.py. Guarda tudo no .blend e no .npz de mesmo nome."""
import bpy, sys, os, numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree; from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]; G = dict(np.load(a[0])); D = bpy.data; cp = D.objects['corpo']; me = cp.data; assert 'bochecha' not in me.shape_keys.key_blocks, 'este arquivo já passou por aqui'
W = np.array(cp.matrix_world); K = me.shape_keys.key_blocks; nv = len(me.vertices); rng = np.random.default_rng(7)
def le(k): v = np.empty(nv * 3, np.float32); k.data.foreach_get('co', v); return v.reshape(-1, 3).astype(float)
def poe(k, v): k.data.foreach_set('co', v.astype(np.float32).ravel())
L0 = le(K[0]); P = L0 @ W[:3, :3].T + W[:3, 3]; iW = np.linalg.inv(W[:3, :3]); T = np.array([(t[0], t[i], t[i + 1]) for t in (tuple(p.vertices) for p in me.polygons) for i in range(1, len(t) - 1)])
kd = KDTree(nv); [kd.insert(p, i) for i, p in enumerate(P)]; kd.balance(); r = [kd.find(b) for b in G['B']]; us = np.array([x[1] for x in r]); dist = np.array([x[2] for x in r]); usa = np.zeros(len(us), bool); [usa.__setitem__(G[n + '_i'].ravel(), True) for n in ('sobrancelha', 'cilio', 'penugem', 'mucosa')]; print('casamento malha x pelos: longe', int((dist > 2e-4).sum()), 'de', len(us), 'maior', round(dist.max() * 1000, 2), 'mm em', G['B'][dist.argmax()].round(3))
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); ax, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; E = G['mucosa_c'].astype(float); R = float(G['mucosa_r'][0]); dE = np.min([np.linalg.norm(P - e, axis=1) for e in E], 0)
ar = {tuple(sorted((t[i], t[(i + 1) % 3]))) for t in T for i in range(3)}; ar = np.array(list(ar)); viz = [[] for _ in range(nv)]; [(viz[i].append(j), viz[j].append(i)) for i, j in ar]
# ---- 1. vala na frente da orelha: a pele vira a curva mais lisa possível que liga a maçã do rosto à orelha (bilaplaciano com a borda presa)
pat = np.where((ax > .052) & (y > -.128) & (y < -.069) & (z > 1.226) & (z < 1.352))[0]; anel = set(pat); [anel.update(viz[i]) for i in pat]; [anel.update(viz[i]) for i in list(anel)]; S = np.array(sorted(anel)); lo = {v: i for i, v in enumerate(S)}; n = len(S); La = np.zeros((n, n))
for i, v in enumerate(S):
    q = [lo[u] for u in viz[v] if u in lo]; w = np.array([1 / (np.linalg.norm(P[S[j]] - P[v]) + 1e-5) for j in q]); La[i, q] = w / w.sum(); La[i, i] = -1
BL = La @ La; liv = np.isin(S, pat); X = P[S].copy(); X[liv] = np.linalg.solve(BL[np.ix_(liv, liv)] + np.eye(liv.sum()) * 1e-9, -BL[np.ix_(liv, ~liv)] @ P[S][~liv]); d = np.zeros_like(P); d[S] = X - P[S]
Ng = np.zeros_like(P); f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); [np.add.at(Ng, T[:, i], f) for i in range(3)]; Ng /= np.linalg.norm(Ng, axis=1)[:, None] + 1e-12
so = np.maximum((d * Ng).sum(1), 0); print('vala: enche até', round(so.max() * 1000, 1), 'mm em', (so > .0005).sum(), 'pontos'); FI = Ng * so[:, None]
ga = lambda c, s: np.exp(-(((ax - c[0]) / s[0]) ** 2 + ((y - c[1]) / s[1]) ** 2 + ((z - c[2]) / s[2]) ** 2)); vol = .0034 * ga((.068, -.099, 1.270), (.03, .015, .034)) + .0016 * ga((.056, -.128, 1.252), (.022, .022, .018)) + .0009 * ga((.036, -.155, 1.284), (.016, .03, .010)); vol *= sm(.021, .031, dE); FI += Ng * vol[:, None]
for _ in range(3): FI = np.array([FI[i] * .5 + FI[viz[i]].mean(0) * .5 if so[i] > 0 or vol[i] > 2e-5 else FI[i] for i in range(nv)])
FI[dE < R + .004] = 0; [poe(k, le(k) + FI @ iW.T) for k in K]; P2 = P + FI
# ---- 2. fios
Bv = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(int(j) for j in t) for t in T])
def desloca(X):                                                                                 # quanto a pele andou embaixo de cada raiz
    o = np.zeros_like(X)
    for i, p in enumerate(X):
        h = Bv.find_nearest(Vector(p)); t = T[h[2]]; w = 1 / (np.linalg.norm(P[t] - np.array(h[0]), axis=1) + 1e-6); o[i] = (FI[t] * (w / w.sum())[:, None]).sum(0)
    return o
B0 = G['B'].astype(float); G['B'] = P2[us].astype(np.float32)
for nm in ('sobrancelha', 'cilio', 'penugem', 'mucosa'): dl = (FI[us][G[nm + '_i']] * G[nm + '_w'][..., None]).sum(1); G[nm + '_p'] = (G[nm + '_p'] + dl[:, None]).astype(np.float32)
o = D.objects['cabelo']; cv = o.data; k = len(cv.points) // len(cv.curves); H = np.empty(len(cv.points) * 3, np.float32); cv.position_data.foreach_get('vector', H); H = H.reshape(-1, k, 3).astype(float); Mh = np.array(o.matrix_world); Hw = H @ Mh[:3, :3].T + Mh[:3, 3]; rz = Hw[:, 0]; lat = (np.abs(rz[:, 0]) > .045) & (rz[:, 1] < -.055) & (rz[:, 2] < 1.372); q = np.where(lat)[0]; Hw[q] += desloca(rz[q])[:, None]
ponta = Hw[q, -1, 2]; b = ponta.min(); f_ = np.clip((ponta - b) / .034, 0, 1); c = 1 - (1 - f_) ** .7 * rng.beta(1.5, .9, len(q)) * .97; u = np.linspace(0, 1, k); w = c[:, None] * u[None]; j = np.minimum((w * (k - 1)).astype(int), k - 2); t = (w * (k - 1) - j)[..., None]; A = Hw[q]; ii = np.arange(len(q))[:, None]; Hw[q] = A[ii, j] * (1 - t) + A[ii, j + 1] * t; print('costeleta: fios', len(q), 'encurtados, média', round(float(c.mean()), 2))
iM = np.linalg.inv(Mh); cv.position_data.foreach_set('vector', (Hw @ iM[:3, :3].T + iM[:3, 3]).astype(np.float32).ravel())
def troca(nm, Pw, raio, pt):                                                                    # refaz o objeto de fios com outra quantidade
    o = D.objects[nm]; v = o.data; n, k = Pw.shape[:2]; c = D.hair_curves.new(nm + '_f'); c.add_curves([k] * n); c.position_data.foreach_set('vector', Pw.astype(np.float32).ravel()); ra = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.tile(np.linspace(1, pt, k) ** .7 * raio, n).astype(np.float32)); [c.materials.append(m) for m in v.materials]; o.data = c
Tu = np.unique(np.concatenate([G['penugem_i'], G['sobrancelha_i']]), axis=0); Bn = G['B'].astype(float); bt = BVHTree.FromPolygons([Vector(p) for p in Bn], [tuple(int(j) for j in t) for t in Tu])
def bari(p, t): A_, b_, c_ = Bn[t]; v0, v1, v2 = b_ - A_, c_ - A_, p - A_; a00, a01, a11, a20, a21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; de = a00 * a11 - a01 * a01 + 1e-18; v = (a11 * a20 - a01 * a21) / de; w = (a00 * a21 - a01 * a20) / de; return np.array([1 - v - w, v, w])
S0 = G['sobrancelha_p'].astype(float); rz = S0[:, 0]; den = np.array([np.exp(-(np.linalg.norm(rz - p, axis=1) / .0016) ** 2).sum() for p in rz]); w = 1 / np.maximum(den, np.percentile(den, 12)); fica = np.sort(rng.choice(len(S0), 1500, replace=False, p=w / w.sum())); S0 = S0[fica]          # tira as falhas: escolhe mais fio onde tem menos
novos, I, Wb = [S0], [G['sobrancelha_i'][fica]], [G['sobrancelha_w'][fica]]
for rep, esc in ((0, .0012),):                                                                  # cada fio ganha um vizinho, com leve mudança de rumo
    dv = rng.normal(0, 1, (len(S0), 3)) * [esc, .0002, esc * .75]; ds = rng.normal(0, .16, (len(S0), 3)); cr = rng.uniform(.75, 1.12, len(S0)); L = S0 - S0[:, :1]; le_ = np.linalg.norm(L[:, -1], axis=1); N = np.zeros_like(S0); Ii = np.zeros((len(S0), 3), int); Wi = np.zeros((len(S0), 3))
    for i, p in enumerate(S0[:, 0] + dv): h = bt.find_nearest(Vector(p)); Ii[i] = Tu[h[2]]; Wi[i] = bari(np.array(h[0]), Ii[i]); N[i] = np.array(h[0]) - np.array(h[1]) * .0005 * np.sign(np.array(h[1])[1] * -1 or 1) + L[i] * cr[i] + ds[i] * le_[i] * (np.linspace(0, 1, S0.shape[1]) ** 1.3)[:, None]
    novos.append(N); I.append(Ii); Wb.append(Wi)
G['sobrancelha_p'], G['sobrancelha_i'], G['sobrancelha_w'] = np.concatenate(novos).astype(np.float32), np.concatenate(I).astype(np.int32), np.concatenate(Wb).astype(np.float32); troca('sobrancelha', G['sobrancelha_p'], .000030, .10)
# ---- 3. expressões
QK = {k.name: k for k in K}; ax, y, z = np.abs(P2[:, 0]), P2[:, 1], P2[:, 2]; fr = sm(-.085, -.115, y); pal = sm(R + .0045, R + .0165, dE); novo = {}
gx = lambda c, s: np.exp(-((ax - c) / s) ** 2); gz = lambda c, cima, baixo: np.exp(-((z - c) / np.where(z > c, cima, baixo)) ** 2); gp = lambda c, meio, cima, baixo: np.exp(-(np.maximum(np.abs(z - c) - meio, 0) / np.where(z > c, cima, baixo)) ** 2); lado = {'left': sm(-.005, .005, P2[:, 0]), 'right': sm(.005, -.005, P2[:, 0])}; sx = np.sign(P2[:, 0])
for l, m in lado.items():
    v = lambda dx, dy, dz: np.stack([sx * dx, dy, dz], 1) * (m * fr * pal)[:, None]
    p = gx(.012, .015) * gp(1.339, .008, .018, .008); novo[f'eyebrows-{l}-inner-up'] = v(-.0011 * p, -.0004 * p, .0066 * p - .0011 * gx(.044, .014) * gz(1.334, .018, .014))
    p = gx(.015, .019) * gp(1.338, .008, .016, .010); q = gx(.004, .010) * gz(1.330, .016, .012); novo[f'eyebrows-{l}-down'] = v(-.0040 * p, -.0016 * q, -.0072 * p - .0022 * gx(.040, .016) * gz(1.336, .018, .014))
    p = gx(.034, .022) * gp(1.340, .008, .018, .008); novo[f'eyebrows-{l}-up'] = v(0 * p, -.0003 * p, .0066 * p)
p = gx(.040, .017) * gz(1.281, .015, .016); q = np.exp(-(((dE - R - .006) / .006) ** 2)) * (z < E[0, 2] - .004) * gx(.034, .018); boch = np.stack([sx * .0014 * p, -.0024 * p, .0042 * p * pal + .0011 * q], 1) * fr[:, None]; novo['bochecha'] = boch
p = gx(.0125, .009) * gz(1.290, .016, .012); novo['nariz-franze'] = np.stack([0 * p, -.0008 * p, .0028 * p], 1) * (fr * pal)[:, None]
p = gx(0, .015) * np.exp(-((z - 1.205) / .011) ** 2); novo['queixo'] = np.stack([0 * p, -.0012 * p, .0022 * p], 1) * fr[:, None]
b0 = le(K[0])
for nm, dl in novo.items():
    k = QK.get(nm) or cp.shape_key_add(name=nm, from_mix=False); poe(k, b0 + dl @ iW.T)
for nm, f in (('mouth-corner-puller', .85), ('dia1', .55)): k = QK[nm]; poe(k, le(k) + boch @ iW.T * f)          # sorriso de verdade levanta a bochecha
# pálpebra: a beirada de dentro acompanha a de fora (senão o cílio e a borda úmida ficam parados quando ele pisca)
for e, c in enumerate(E):
    r_ = np.linalg.norm(P2 - c, axis=1); dentro = [i for i in range(nv) if r_[i] < R + .00245 and abs(P2[i, 0] - c[0]) < .018]; par = {}
    for i in dentro:
        q = [u for u in viz[i] if R + .00245 <= r_[u] < R + .0050]
        if q: par[i] = min(q, key=lambda u: abs(P2[u, 0] - P2[i, 0]) + abs(P2[u, 2] - P2[i, 2]))
    for _ in range(4):
        for i in dentro:
            if i not in par: q = [u for u in viz[i] if u in par]; par.update({i: par[q[0]]} if q else {})
    if e == 0: print('pálpebra: pontos de dentro', len(dentro), 'com par', len(par))
    b0 = le(K[0]); I_ = np.array(list(par)); J_ = np.array([par[i] for i in I_])
    for l in ('left', 'right'):
        for nm in ('closure', 'opened-up', 'slit'):
            k = QK[f'eye-{l}-{nm}']; v = le(k); dl = (v - b0) @ W[:3, :3].T
            if nm == 'closure':                                                                 # fecha até encostar na pálpebra de baixo, sem fresta
                q = np.where((np.linalg.norm(dl, axis=1) > .0025) & (r_ < R + .0050))[0]
                if len(q): lw = G['mucosa_l'].astype(float); lw = lw[(np.sign(lw[:, 0]) == np.sign(c[0])) & (lw[:, 2] < c[2] - .001)]; o_ = np.argsort(lw[:, 0]); zb = np.interp(P2[q, 0], lw[o_, 0], lw[o_, 2]) - .0007; X = P2[q] + dl[q]; X[:, 2] = np.minimum(X[:, 2], zb); f = X - c; n_ = np.linalg.norm(f[:, 1:], axis=1); alvo = np.sqrt(np.maximum(r_[q] ** 2 - f[:, 0] ** 2, 1e-9)); f[:, 1] = -np.sqrt(np.maximum(alvo ** 2 - f[:, 2] ** 2, 1e-9)); dl[q] = c + f - P2[q]
            m = np.linalg.norm(dl[J_], axis=1) > np.linalg.norm(dl[I_], axis=1); dl[I_[m]] = dl[J_[m]]; X = P2 + dl; q = I_[m]; f = X[q] - c; n_ = np.linalg.norm(f, axis=1); mn = np.minimum(R + .0006, r_[q]); f *= (np.maximum(n_, mn) / n_)[:, None]; dl[q] = c + f - P2[q]; 
            if nm == 'opened-up':                                                               # ao arregalar, a pálpebra corre por cima do globo (sobe e recua)
                q = np.where((np.linalg.norm(dl, axis=1) > .0004) & (r_ < R + .0050))[0]; f = P2[q] + dl[q] - c; f[:, 1] = -np.sqrt(np.maximum((r_[q] - .0004) ** 2 - f[:, 0] ** 2 - f[:, 2] ** 2, 1e-6)); dl[q] = c + f - P2[q]
            poe(k, b0 + dl @ iW.T)
# dentes de baixo: a raiz não fura o queixo quando a boca abre
de = D.objects['dentes']; Kd = de.data.shape_keys.key_blocks; nd = len(de.data.vertices); Wd = np.array(de.matrix_world)
def led(k): v = np.empty(nd * 3, np.float32); k.data.foreach_get('co', v); return v.reshape(-1, 3) @ Wd[:3, :3].T + Wd[:3, 3]
T0 = led(Kd[0]); ab = led(Kd['mouth-open']) - T0; baixo = np.linalg.norm(ab, axis=1) > .5 * np.linalg.norm(ab, axis=1).max(); X = T0 + ab; pele_ = P2 + (le(QK['mouth-open']) - le(K[0])) @ W[:3, :3].T; bo = BVHTree.FromPolygons([Vector(p) for p in pele_], [tuple(int(j) for j in t) for t in T]); topo = np.percentile(X[baixo, 2], 97); fal = np.zeros(nd)
for i in np.where(baixo)[0]:
    h = bo.ray_cast(Vector((X[i, 0], -.3, X[i, 2])), Vector((0, 1, 0)))
    if h[0] is not None: f_ = h[0].y + .0030 - X[i, 1]; fal[i] = f_ if 0 < f_ < .010 else 0
nivel = topo - X[:, 2]; gr = np.linspace(0, nivel[baixo].max(), 24); mx = np.maximum.accumulate([fal[baixo & (np.abs(nivel - g) < .0015)].max(initial=0) if g > .004 else 0 for g in gr]); em = np.interp(nivel, gr, mx) * baixo; print('dentes: raiz recua até', round(float(em.max()) * 1000, 1), 'mm'); iD = np.linalg.inv(Wd[:3, :3])
for k in list(Kd)[1:]:
    v = led(k); q = np.linalg.norm((v - T0)[baixo], axis=1).max() / (np.linalg.norm(ab, axis=1).max() + 1e-9)
    if q > .1: v[:, 1] += em * min(1, q); k.data.foreach_set('co', ((v - Wd[:3, 3]) @ iD.T).astype(np.float32).ravel())
for k in list(K)[1:]: k.slider_max = 2
G['nomes'] = np.array([k.name for k in list(K)[1:]]); b0 = le(K[0]); G['DE'] = np.stack([((le(k) - b0) @ W[:3, :3].T)[us] for k in list(K)[1:]]).astype(np.float32)
troca('cilio', G['cilio_p'].astype(float), .000050, .08)
c = D.objects['penugem'].data; c.position_data.foreach_set('vector', G['penugem_p'].ravel()); me.vertices.foreach_set('co', le(K[0]).astype(np.float32).ravel()); r = me.attributes.get('rest')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[1]), compress=True); np.savez_compressed(os.path.splitext(a[1])[0] + '.npz', **G); print('PRONTO', a[1])
