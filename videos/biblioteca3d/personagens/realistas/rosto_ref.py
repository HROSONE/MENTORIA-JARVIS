#!/usr/bin/env python3
# MOLDA A CABEÇA NUMA IMAGEM DE REFERÊNCIA (um rosto de frente): os 478 pontos do MediaPipe na referência e na foto do próprio modelo (rosto_foto.py)
# viram um campo de deslocamento suave (RBF) aplicado em TODOS os vértices da malha base do MakeHuman. Olhos andam rígidos, pálpebras continuam coladas no olho.
# uso (dentro do venv com mediapipe): python3 rosto_ref.py fichas/davi.json --dados <mpfb/data> --foto m0.png --ref dias.json --painel 6 --mm 0.43 --saida fichas/davi_rosto.npz [--somar]
#   --foto espera m0.png.json (câmera) e m0.pts.json (pontos). --somar: acumula em cima do npz que já existe (2ª volta)
import json, sys, os, numpy as np
os.environ['SEM_ESCALA'] = '1'                                                                    # a foto do modelo é tirada sem a escala da cabeça
from scipy.interpolate import RBFInterpolator
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mh import corpo, centro
def arg(n, d=None): return sys.argv[sys.argv.index('--' + n) + 1] if '--' + n in sys.argv else d
FI = json.load(open(sys.argv[1])); C_ = FI['corpo']; SOMAR = '--somar' in sys.argv; SAI = arg('saida')
if not SOMAR: C_ = {k: v for k, v in C_.items() if k != 'morfo'}
V, VT, F, G, gr = corpo(arg('dados'), C_, os.path.dirname(os.path.abspath(sys.argv[1])))
bl = lambda p: np.stack([p[..., 0] * .1, -p[..., 2] * .1, p[..., 1] * .1], -1); B = bl(V); zmin = B[sorted(gr['body'])][:, 2].min(); B[:, 2] -= zmin
foto = arg('foto'); K = json.load(open(foto + '.json')); PM = np.array(json.load(open(foto.replace('.png', '.pts.json')))['P']); R = json.load(open(arg('ref')))[arg('painel', '6')]; PR = np.array(R['P']); MM = float(arg('mm', .43))
cam, cen, f, L = np.array(K['cam']), np.array(K['centro']), K['f'], K['lado']
def proj(p): d = p[..., 1] - cam[1]; return np.stack([L / 2 + f * (p[..., 0] - cam[0]) / d, L / 2 - f * (p[..., 2] - cam[2]) / d], -1), d
# ---- 1. cada ponto da foto do modelo -> ponto 3D na pele (triângulo da frente que o contém)
tri = np.array([[vs[0], vs[i], vs[i + 1]] for (vs, _), g in zip(F, G) if g == 'body' for i in range(1, len(vs) - 1)]); n = np.cross(B[tri[:, 1]] - B[tri[:, 0]], B[tri[:, 2]] - B[tri[:, 0]]); olho_z = (K['olhos'][0][2] + K['olhos'][1][2]) / 2
tri = tri[(n[:, 1] < 0) & (B[tri][:, :, 2].min(1) > olho_z - .25)]; uv, dp = proj(B); a, b, c = uv[tri[:, 0]], uv[tri[:, 1]], uv[tri[:, 2]]; den = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); den = np.where(np.abs(den) < 1e-9, 1e-9, den)
Q, ok = np.zeros((478, 3)), np.zeros(478, bool); BI = np.zeros((478, 3), int); BW = np.zeros((478, 3))
for i, p in enumerate(PM[:, :2]):
    w0 = ((b[:, 1] - c[:, 1]) * (p[0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (p[1] - c[:, 1])) / den; w1 = ((c[:, 1] - a[:, 1]) * (p[0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (p[1] - c[:, 1])) / den; w = np.stack([w0, w1, 1 - w0 - w1], 1); de = np.where((w > -.02).all(1))[0]
    if len(de) == 0: continue
    pr = (B[tri[de]] * w[de][..., None]).sum(1); k = de[pr[:, 1].argmin()]; Q[i] = pr[:, 1].min() * 0 + (B[tri[k]] * w[k][:, None]).sum(0); BI[i], BW[i], ok[i] = tri[k], w[k], True
# ---- 2. alvo de cada ponto: tamanho real (mm por pixel da referência), queixo no mesmo lugar, inclinação da cabeça retirada
ie = lambda P: (P[468, :2] + P[473, :2]) / 2; e = PR[473, :2] - PR[468, :2]; ang = np.arctan2(e[1], e[0]) if e[0] > 0 else np.arctan2(-e[1], -e[0]); rot = np.array([[np.cos(-ang), -np.sin(-ang)], [np.sin(-ang), np.cos(-ang)]])
r2 = (PR[:, :2] - ie(PR)) @ rot.T * MM / 1000; r2[:, 1] *= -1                                   # metros, origem entre as pupilas, y para cima
meio = (r2[[10, 151, 9, 8, 168, 6, 197, 195, 5, 4, 1, 2, 164, 0, 17, 200, 199, 175, 152], 0]).mean(); r2[:, 0] -= meio * float(arg('centrar', .6))
dep = B[:, 1][BI[168]].mean() - cam[1]; k_ = f / dep                                              # px por metro na altura dos olhos
z_ref, z_me = PR[:, 2] * MM / 1000, PM[:, 2] / k_; firmes = [168, 6, 197, 133, 362, 33, 263, 127, 356, 234, 454, 10, 152, 1]
z_ref, z_me = z_ref - z_ref[firmes].mean(), z_me - z_me[firmes].mean(); dY = (z_ref - z_me) * float(arg('fundo', .6))
QUEIXO = Q[152, 2]; oz = QUEIXO + (r2[:, 1].max() * 0 - r2[152, 1]) if not SOMAR else olho_z; escala_fundo = float(arg('fundo_cranio', .93))
yc = B[BI[234]].mean(0)[1]                                                                        # plano das orelhas: a cabeça encolhe em direção a ele
alvo = Q.copy(); alvo[:, 0] = r2[:, 0]; alvo[:, 2] = oz + r2[:, 1]; Y1 = Q[:, 1] if SOMAR else yc + (Q[:, 1] - yc) * escala_fundo; alvo[:, 1] = Y1 + dY
s_ = (alvo[:, 1] - cam[1]) / dep; alvo[:, 0] *= s_; alvo[:, 2] = oz + (alvo[:, 2] - oz) * s_      # a referência também tem perspectiva: o que está mais perto parece maior
D = alvo - Q; usa = ok.copy(); usa[468:] = False
print('deslocamento médio', np.round(np.abs(D[usa]).mean(0) * 1000, 2), 'mm; máximo', np.round(np.abs(D[usa]).max(0) * 1000, 1))
if arg('pontos'): np.savez_compressed(arg('pontos'), i=BI.astype(np.int32), w=BW.astype(np.float32), ok=ok)             # onde cada ponto do MediaPipe cai na malha
if '--medir' in sys.argv: sys.exit()
# ---- 3. crânio e pescoço: âncoras com o tamanho real de uma cabeça desta idade
corpo_i = np.array(sorted(gr['body'])); P = B[corpo_i]; cab = corpo_i[P[:, 2] > QUEIXO + .03]; ch = B[cab]; topo = ch[:, 2].max(); larg = ch[np.abs(ch[:, 1] - yc) < .05]; orelha = np.abs(ch[:, 0])
if SOMAR: anc, danc = [], []
else:
    acima = B[corpo_i][(P[:, 2] > olho_z + .035)]; W0 = acima[:, 0].max() - acima[:, 0].min(); sx = float(arg('largura', .139)) / W0; ALT = float(arg('altura_cranio', .195)); sz = (QUEIXO + ALT - oz) / (topo - olho_z)
    print('crânio: largura', round(W0 * 1000), 'mm; queixo-topo', round((topo - QUEIXO) * 1000), 'mm; fundo', round((ch[:, 1].max() - ch[:, 1].min()) * 1000), 'mm; olhos-queixo novo', round((oz - QUEIXO) * 1000), 'mm; fatores', round(sx, 3), round(sz, 3))
    # contorno do crânio por altura (metros acima dos olhos -> meia largura): silhueta do cabelo da referência menos a espessura do cabelo
    CT = np.array(json.loads(arg('contorno', '[[-0.02,0.066],[0.03,0.0685],[0.047,0.0695],[0.055,0.0695],[0.064,0.0675],[0.073,0.063],[0.081,0.0565],[0.09,0.0485],[0.096,0.037],[0.100,0.021]]'))); sup = B[corpo_i][(P[:, 2] > olho_z + .012)]; hs = np.arange(.0, topo - olho_z, .004)
    MW = np.array([np.abs(sup[np.abs(sup[:, 2] - olho_z - h) < .008][:, 0]).max() if h > .035 else W0 / 2 for h in hs])
    def cranio(p):
        q = p.copy(); h = p[:, 2] - olho_z; q[:, 1] = yc + (p[:, 1] - yc) * escala_fundo; q[:, 2] = oz + h * sz; pr_ = (q[:, 1] - cam[1]) / dep      # a silhueta foi medida na escala dos olhos
        q[:, 0] *= np.interp(h * sz, CT[:, 0], CT[:, 1]) * pr_ / np.interp(h, hs, MW); return q
    tras = cab[(ch[:, 1] > yc + .012) | (ch[:, 2] > olho_z + .075)]; rng = np.random.default_rng(1); anc = [B[i] for i in rng.choice(tras, 220, replace=False)]; danc = list(cranio(np.array(anc)) - np.array(anc))
    pes = corpo_i[(P[:, 2] < QUEIXO - .012) & (P[:, 2] > QUEIXO - .16) & (np.abs(P[:, 0]) < .13)]
    for i in rng.choice(pes, 160, replace=False):
        t = np.clip((QUEIXO - .012 - B[i, 2]) / .05, 0, 1); anc.append(B[i]); danc.append(np.array([B[i, 0] * (float(arg('pescoco', .93)) - 1) * (1 - t), 0, 0]))
if SOMAR:
    rng = np.random.default_rng(1); longe = corpo_i[(P[:, 1] > yc + .02) & (P[:, 2] > QUEIXO - .1) | (P[:, 2] < QUEIXO - .03) & (P[:, 2] > QUEIXO - .15)]; anc = list(B[rng.choice(longe, 260, replace=False)]); danc = [np.zeros(3)] * len(anc)
X = np.concatenate([Q[usa], np.array(anc)]); Y = np.concatenate([D[usa], np.array(danc)]); _, u = np.unique(np.round(X, 4), axis=0, return_index=True); rbf = RBFInterpolator(X[u] * 10, Y[u], kernel='linear', smoothing=float(arg('suave', .012)), degree=1 if not SOMAR else 0)
alto = np.where(B[:, 2] > QUEIXO - .15)[0]; alto = alto[np.abs(B[alto, 0]) < .16]; DV = np.zeros_like(B); DV[alto] = rbf(B[alto] * 10); q = np.clip((B[:, 2] - (QUEIXO - .13)) / .05, 0, 1) * np.clip((.15 - np.abs(B[:, 0])) / .04, 0, 1); DV *= (q * q * (3 - 2 * q))[:, None]
viz = {}                                                                                          # alisa o campo na malha (tira biquinhos nos pontos)
for (vs, _) in F:
    for i, v in enumerate(vs): viz.setdefault(v, set()).add(vs[i - 1]); viz[v].add(vs[(i + 1) % len(vs)])
li = [i for i in alto if i in viz]; idx = np.concatenate([np.fromiter(viz[i], int) for i in li]); don = np.repeat(np.arange(len(li)), [len(viz[i]) for i in li]); cnt = np.bincount(don)[:, None]
for _ in range(3): m = np.stack([np.bincount(don, DV[idx, k]) for k in range(3)], 1) / cnt; DV[li] = DV[li] * .5 + m * .5
N = B + DV
# ---- 3b. orelhas: altura, abertura e posição medidas na referência (a máscara vem do alvo de mover a orelha)
OR = json.loads(arg('orelha', '{}'))                                                              # {"v":1.2,"h":1.1,"dz":-.0025,"dx":.002}
if OR:
    from mh import ler_alvo
    for l in 'lr':
        i_, d_ = ler_alvo(os.path.join(arg('dados'), f'targets/ears/{l}-ear-trans-up.target.gz')); m_ = np.linalg.norm(d_, axis=1); w = np.clip(m_ / m_.max() * 1.15, 0, 1)[:, None]; sx_ = np.sign(B[i_][:, 0].mean()); q = N[i_]; raiz = np.array([sx_ * np.percentile(np.abs(q[:, 0]), 12), (q[:, 1] * w[:, 0]).sum() / w.sum(), (q[:, 2] * w[:, 0]).sum() / w.sum()])
        N[i_] = q + w * ((q - raiz) * (np.array([OR.get('x', 1), OR.get('h', 1), OR.get('v', 1)]) - 1) + np.array([sx_ * OR.get('dx', 0), OR.get('dy', 0), OR.get('dz', 0)]))
# ---- 4. olhos: andam rígidos para a pupila da referência, com raio de olho de verdade; as pálpebras guardam a folga que tinham do olho
RAIO = float(arg('raio_olho', .0121)); info = {}
for l, ip in (('l', 473), ('r', 468)):
    g = np.array(sorted(gr[f'helper-{l}-eye'])); c0 = (B[g].max(0) + B[g].min(0)) / 2; R0 = (B[g][:, 2].max() - B[g][:, 2].min()) / 2; ip = ip if (B[g][:, 0].mean() > 0) == (r2[ip, 0] > 0) else (941 - ip)
    perto = corpo_i[np.linalg.norm(B[corpo_i] - c0, axis=1) < R0 + .010]; c1 = c0 + DV[perto].mean(0); s_o = (c1[1] - RAIO - cam[1]) / dep; c1[0] = r2[ip, 0] * s_o; c1[2] = oz + r2[ip, 1] * s_o + float(arg('olho_dz', 0)); R1 = RAIO if not SOMAR else R0
    if not SOMAR: c1[1] = c0[1] + DV[perto][:, 1].mean() - (R0 - R1) * .85                          # a frente do olho acompanha as pálpebras
    N[g] = c1 + (B[g] - c0) * (R1 / R0); d0 = np.linalg.norm(B[corpo_i] - c0, axis=1); w = np.clip((R0 + .0085 - d0) / .0055, 0, 1) * (B[corpo_i][:, 1] < c0[1] + .004)
    v = N[corpo_i] - c1; d1 = np.linalg.norm(v, axis=1); quer = R1 + (d0 - R0) * (R1 / R0); N[corpo_i] = c1 + v / d1[:, None] * (d1 + (quer - d1) * w)[:, None]; info[l] = [np.round(c0 * 1000, 1).tolist(), np.round(c1 * 1000, 1).tolist(), round(R0 * 1000, 2), round(R1 * 1000, 2)]
    for h in (f'helper-{l}-eyelashes-1', f'helper-{l}-eyelashes-2'):                                # cílios seguem a pálpebra mais próxima
        if h in gr:
            gi = np.array(sorted(gr[h])); j = np.array([perto[np.linalg.norm(B[perto] - B[i], axis=1).argmin()] for i in gi]); N[gi] = N[j] + (B[gi] - B[j]) * (R1 / R0)
print('olhos', info)
if 'helper-upper-teeth' in gr and not SOMAR:                                                       # dentes: a borda dos de cima fica 1 mm abaixo da costura dos lábios e 2,5 mm atrás deles
    ut = np.array(sorted(gr['helper-upper-teeth'])); boca_ = alvo[[13, 14]].mean(0); fr_ = B[ut][:, 1].min(); bz = B[ut][B[ut][:, 1] < fr_ + .006][:, 2].min(); c0 = np.array([B[ut][:, 0].mean(), fr_, bz]); esc_d = float(arg('dentes', .93)); alvo_d = np.array([boca_[0], boca_[1] + float(arg('dente_fundo', .0045)), boca_[2] - float(arg('dente_borda', .0010))]); print('dentes: movem', np.round((alvo_d - c0) * 1000, 1), 'mm')
    for h in ('helper-upper-teeth', 'helper-lower-teeth', 'helper-tongue'):
        if h in gr: gi = np.array(sorted(gr[h])); N[gi] = alvo_d + (B[gi] - c0) * esc_d
for h in () if not SOMAR else ('helper-upper-teeth', 'helper-lower-teeth', 'helper-tongue'):
    if h in gr: gi = np.array(sorted(gr[h])); c0 = B[gi].mean(0); mb = D[[61, 291, 0, 17]].mean(0) if usa[[61, 291, 0, 17]].all() else DV[gi].mean(0); N[gi] = c0 + mb + (B[gi] - c0) * (.93 if not SOMAR else 1)
DN = N - B; mu = np.where(np.abs(DN).max(1) > 1e-6)[0]; obj = np.stack([DN[mu, 0] * 10, DN[mu, 2] * 10, -DN[mu, 1] * 10], -1).astype(np.float32)
if SOMAR and os.path.exists(SAI): z = np.load(SAI); T_ = np.zeros((len(V), 3), np.float32); T_[z['i']] = z['d']; T_[mu] += obj; mu = np.where(np.abs(T_).max(1) > 1e-6)[0]; obj = T_[mu]
np.savez_compressed(SAI, i=mu.astype(np.int32), d=obj); print('SALVO', SAI, len(mu), 'vértices')
