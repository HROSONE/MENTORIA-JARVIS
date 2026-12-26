#!/usr/bin/env python3
# PELE A PARTIR DA REFERÊNCIA: projeta o rosto da imagem na cabeça já moldada (rosto_ref.py), tira a luz da foto (harmônicos esféricos), completa o que a foto
# não vê com a pele do MakeHuman na mesma cor e grava uma textura por dia (pele_ref_<dia>.png). O dia de base vira a pele do corpo todo.
# uso: python3 pele_ref.py fichas/davi.json --dados D --assets A --foto m3.png(.json) --imagem dias.jpg --ref dias.json --painel 6 --dias 2,6,7 --base 2 --mm 0.43 --saida <tex> [--lado 4096]
import json, sys, os, numpy as np
os.environ['SEM_ESCALA'] = '1'                                                                    # a foto do modelo é tirada sem a escala da cabeça
from PIL import Image
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates, binary_erosion, binary_dilation, distance_transform_edt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mh import corpo
def arg(n, d=None): return sys.argv[sys.argv.index('--' + n) + 1] if '--' + n in sys.argv else d
FI = json.load(open(sys.argv[1])); T = int(arg('lado', 4096)); MM = float(arg('mm', .43)); V, VT, F, G, gr = corpo(arg('dados'), FI['corpo'], os.path.dirname(os.path.abspath(sys.argv[1])))
B = np.stack([V[:, 0] * .1, -V[:, 2] * .1, V[:, 1] * .1], -1); B[:, 2] -= B[sorted(gr['body'])][:, 2].min()
K = json.load(open(arg('foto') + '.json')); cam, f, dep0 = np.array(K['cam']), K['f'], None; RJ = json.load(open(arg('ref'))); P6 = np.array(RJ[arg('painel', '6')]['P']); IMG = Image.open(arg('imagem')).convert('RGB')
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055)
# ---- a mesma câmera do rosto_ref.py (ponto 3D -> pixel da referência)
PM = np.array(json.load(open(arg('foto').replace('.png', '.pts.json')))['P']); e = P6[473, :2] - P6[468, :2]; ang = np.arctan2(e[1], e[0]) if e[0] > 0 else np.arctan2(-e[1], -e[0]); rot = np.array([[np.cos(-ang), -np.sin(-ang)], [np.sin(-ang), np.cos(-ang)]])
ie = (P6[468, :2] + P6[473, :2]) / 2
def acha_escala():                                                              # ajusta px = c + k*(projeção) pelos próprios pontos já casados
    X_, Y_ = PM[:468, :2], P6[:468, :2]; mx, my = X_.mean(0), Y_.mean(0); U, S, Vt = np.linalg.svd((X_ - mx).T @ (Y_ - my)); R = (U @ Vt).T; k = S.sum() / ((X_ - mx) ** 2).sum(); return k, R, my - k * R @ mx
k_, R_, t_ = acha_escala(); proj = lambda p: np.stack([K['lado'] / 2 + f * (p[..., 0] - cam[0]) / (p[..., 1] - cam[1]), K['lado'] / 2 - f * (p[..., 2] - cam[2]) / (p[..., 1] - cam[1])], -1) @ R_.T * k_ + t_
corr = P6[:468, :2] - (PM[:468, :2] @ R_.T * k_ + t_); print('sobra do molde: média', round(float(np.abs(corr).mean()), 2), 'px da referência')
# ---- posição e normal de cada texel da cabeça
N = np.zeros_like(B)
fb = [(vs, ts) for (vs, ts), g in zip(F, G) if g == 'body']
for vs, _ in fb: n = np.cross(B[vs[1]] - B[vs[0]], B[vs[2]] - B[vs[0]]); N[vs] += n
N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; ez = K['olhos'][0][2]; PX, NX, tem = np.zeros((T, T, 3), np.float32), np.zeros((T, T, 3), np.float32), np.zeros((T, T), bool); VI, VW, tudo = np.zeros((T, T, 3), np.int32), np.zeros((T, T, 3), np.float32), np.zeros((T, T), bool)
for vs, ts in fb:
    cab_ = B[vs][:, 2].min() >= ez - .19
    if B[vs][:, 2].min() < ez - .42: continue
    for a in range(1, len(vs) - 1):
        q = [0, a, a + 1]; uv = VT[[ts[i] for i in q]] * T; uv[:, 1] = T - uv[:, 1]; x0, y0 = np.floor(uv.min(0)).astype(int) - 1; x1, y1 = np.ceil(uv.max(0)).astype(int) + 2; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, T), min(y1, T)
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); d = (uv[1, 1] - uv[2, 1]) * (uv[0, 0] - uv[2, 0]) + (uv[2, 0] - uv[1, 0]) * (uv[0, 1] - uv[2, 1])
        if abs(d) < 1e-9: continue
        w0 = ((uv[1, 1] - uv[2, 1]) * (gx - uv[2, 0]) + (uv[2, 0] - uv[1, 0]) * (gy - uv[2, 1])) / d; w1 = ((uv[2, 1] - uv[0, 1]) * (gx - uv[2, 0]) + (uv[0, 0] - uv[2, 0]) * (gy - uv[2, 1])) / d; w = np.stack([w0, w1, 1 - w0 - w1], -1); m = (w > -.02).all(-1); vi = [vs[i] for i in q]
        VI[y0:y1, x0:x1][m] = vi; VW[y0:y1, x0:x1][m] = w[m]; tudo[y0:y1, x0:x1][m] = True
        if not cab_: continue
        PX[y0:y1, x0:x1][m] = (w[m] @ B[vi]); NX[y0:y1, x0:x1][m] = (w[m] @ N[vi]); tem[y0:y1, x0:x1][m] = True
NX /= np.linalg.norm(NX, axis=-1, keepdims=True) + 1e-9; vista = cam - PX; vista /= np.linalg.norm(vista, axis=-1, keepdims=True); cosv = (NX * vista).sum(-1); uv6 = np.zeros((T, T, 2), np.float32); uv6[tem] = proj(PX[tem]); print('texels da cabeça', int(tem.sum()))
# ---- o que está atrás de outra pele (dentro da boca, bolsa do olho, atrás da orelha) não recebe foto
Zb = np.full((1104, 372), 9., np.float32); pb = proj(B); db = np.linalg.norm(B - cam, axis=1)
for vs, _ in fb:
    if B[vs][:, 2].min() < ez - .19: continue
    for a in range(1, len(vs) - 1):
        vi = [vs[0], vs[a], vs[a + 1]]; q = pb[vi]; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0); x1, y1 = np.ceil(q.max(0)).astype(int) + 1; d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
        if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0 or x0 >= 372 or y0 >= 1104: continue
        gx, gy = np.meshgrid(np.arange(x0, min(x1, 372)) + .5, np.arange(y0, min(y1, 1104)) + .5); w0 = ((q[1, 1] - q[2, 1]) * (gx - q[2, 0]) + (q[2, 0] - q[1, 0]) * (gy - q[2, 1])) / d; w1 = ((q[2, 1] - q[0, 1]) * (gx - q[2, 0]) + (q[0, 0] - q[2, 0]) * (gy - q[2, 1])) / d; w = np.stack([w0, w1, 1 - w0 - w1], -1); m = (w > -.05).all(-1); z = w @ db[vi]; sub = Zb[y0:y0 + gx.shape[0], x0:x0 + gx.shape[1]]; sub[m] = np.minimum(sub[m], z[m])
frente = np.zeros((T, T), bool); q = uv6[tem]; ii = np.clip(q[:, 1].astype(int), 0, 1103), np.clip(q[:, 0].astype(int), 0, 371); frente[tem] = np.linalg.norm(PX[tem] - cam, axis=1) < Zb[ii] + .0035
# ---- cada dia: leva os pontos do dia de painel para os do outro dia (a boca e os olhos mudam de lugar) e lê a cor
ys, xs = np.mgrid[0:1104:6, -12:372:6]; grade = np.stack([xs.ravel(), ys.ravel()], 1).astype(float); borda = np.array([[x, y] for x in (0, 90, 180, 270, 359) for y in (180, 1000)] + [[-10, y] for y in range(200, 1000, 100)] + [[369, y] for y in range(200, 1000, 100)], float)
def dia(k):
    P = np.array(RJ[k]['P'])[:468, :2]; x0 = RJ[k]['x0']; a = np.asarray(IMG.crop((x0, 0, x0 + 359, 1104)), np.float32) / 255; A_ = np.concatenate([P6[:468, :2] - corr * 0, borda]); _, u = np.unique(np.round(A_, 1), axis=0, return_index=True)
    des = RBFInterpolator(A_[u], np.concatenate([P - P6[:468, :2] + corr, np.zeros_like(borda)])[u], kernel='thin_plate_spline', smoothing=2)(grade).reshape(ys.shape + (2,))
    def leva(uv): c = [uv[:, 1] / 6, (uv[:, 0] + 12) / 6]; return uv + np.stack([map_coordinates(des[..., i], c, order=1, mode='nearest') for i in (0, 1)], 1)
    # pele de verdade na foto: tira cabelo, sobrancelha, olho aberto, narina e boca
    lum = a @ [.3, .59, .11]; verm = a[..., 0] - a[..., 2]; pele = (lum > .40) & (verm > .055) & (a[..., 0] > a[..., 1]) & ~((a[..., 0] > .55) & (a[..., 1] < .22)); yy, xx = np.mgrid[0:1104, 0:359]
    from PIL import ImageDraw
    def poli(ids, cresce=0): m = Image.new('L', (359, 1104)); ImageDraw.Draw(m).polygon([tuple(P[i]) for i in ids], fill=255); m = np.asarray(m) > 0; return binary_dilation(m, iterations=cresce) if cresce else m
    olhoD, olhoE = [33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]
    sobD, sobE = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46], [300, 293, 334, 296, 336, 285, 295, 282, 283, 276]
    fora = poli(olhoD, 4) | poli(olhoE, 4); sobr = poli(sobD, 5) | poli(sobE, 5); queixo = P[152, 1]; testa = yy < P[[70, 300], 1].min() - 6
    oval = poli([10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109], 0); rosto = oval & ~testa                                # dentro do rosto, abaixo da testa: tudo é pele (inclusive olheira escura)
    cab = binary_dilation((lum < .34) & (yy < P[[70, 300], 1].min() - 4) | (lum < .30) & ~oval, iterations=1); cab = gaussian_filter(cab.astype(np.float32), 6) > .10; cab = binary_dilation(cab, iterations=4)      # cabelo e a sombra dele na testa
    alta = yy < P[[70, 63, 105, 66, 107, 300, 293, 334, 296, 336], 1].min() - 20                                      # testa sob a franja: a foto não serve, a cor vem da vizinhança
    bom = (binary_erosion(pele, iterations=5) | rosto) & ~fora & ~sobr & ~(cab & ~rosto) & ~alta & (yy < queixo + 70); return a, leva, gaussian_filter(bom.astype(np.float32), 3.0), sobr
ler = lambda a, uv, o=3: np.stack([map_coordinates(a[..., i], [uv[:, 1], uv[:, 0]], order=o, mode='nearest') for i in range(3)], 1) if a.ndim == 3 else map_coordinates(a, [uv[:, 1], uv[:, 0]], order=1, mode='nearest')
if arg('pelos'):
    from PIL import ImageDraw
    a, leva, bom, sobr = dia(arg('painel', '6')); lum = lin(a) @ [.2126, .7152, .0722]; pele_b = gaussian_filter(np.where(bom > .5, lum, 0), 9) / np.maximum(gaussian_filter((bom > .5).astype(float), 9), 1e-3); esc = np.clip((1 - lum / np.maximum(pele_b, .05) - .10) / .45, 0, 1) * gaussian_filter(sobr.astype(np.float32), 1.5)
    rng = np.random.default_rng(3); q = np.where(tem.ravel() & frente.ravel())[0]; w = np.clip(ler(esc, uv6.reshape(-1, 2)[q]), 0, 1); w = w * (w > .06); esc_i = rng.choice(len(q), 2600, p=w / w.sum()); Pw = PX.reshape(-1, 3)[q[esc_i]]
    tr_ = np.array([[vs[0], vs[i], vs[i + 1]] for vs, _ in fb for i in range(1, len(vs) - 1)]); tr_ = tr_[B[tr_][:, :, 2].min(1) > ez - .03]; ce = B[tr_].mean(1); I, W3 = np.zeros((len(Pw), 3), int), np.zeros((len(Pw), 3))
    for i, p in enumerate(Pw):
        k = np.argsort(((ce - p) ** 2).sum(1))[:12]; m = np.linalg.lstsq(np.concatenate([B[tr_[k]].transpose(0, 2, 1), np.ones((12, 1, 3)) * 1.0], 1)[0], np.r_[p, 1], rcond=None)[0]; best = (9, None, None)
        for t in tr_[k]: m = np.linalg.lstsq(np.vstack([B[t].T, np.ones(3) * .1]), np.r_[p, .1], rcond=None)[0]; m = np.clip(m, 0, 1); m /= m.sum(); d = np.linalg.norm(m @ B[t] - p); best = (d, t, m) if d < best[0] else best
        I[i], W3[i] = best[1], best[2]
    np.savez_compressed(arg('pelos'), i=I.astype(np.int32), w=W3.astype(np.float32), forca=w[esc_i].astype(np.float32)); print('PELOS sobrancelha', len(I), 'esq/dir', int((Pw[:, 0] > 0).sum()), int((Pw[:, 0] < 0).sum()))
SK = Image.open(os.path.join(arg('assets'), f"skins/textures/{FI['pele'].get('textura', 'young_lightskinned_male_diffuse')}.png")).convert('RGB').resize((T, T), Image.LANCZOS); mh = lin(np.asarray(SK, np.float32) / 255); os.makedirs(arg('saida'), exist_ok=True)
sh = lambda n: np.stack([np.ones(len(n)), n[:, 0], n[:, 1], n[:, 2]], 1)      # só luz ambiente + direção: mais termos inventam manchas
ix = np.where(tem.ravel())[0]; base = arg('base', '2'); luz = None; uvt = uv6.reshape(-1, 2)[ix]; Nt = NX.reshape(-1, 3)[ix]; ct = cosv.reshape(-1)[ix]; frt = gaussian_filter(frente.astype(np.float32), T / 2048).reshape(-1)[ix]; frt = np.clip(frt * 2 - 1, 0, 1)
for k in sorted(arg('dias', '2,6,7').split(','), key=lambda x: x != base):
    a, leva, bom, sobr = dia(k); uv = leva(uvt); dentro = (uv[:, 0] > 1) & (uv[:, 0] < 357) & (uv[:, 1] > 1) & (uv[:, 1] < 1102); w = np.clip((ct - .32) / .42, 0, 1) * ler(bom, uv) * dentro * frt; c = lin(np.clip(ler(a, uv), 0, 1)); Lc = c @ [.2126, .7152, .0722]
    if luz is None:                                                             # luz da foto: ajuste robusto da luminância pela normal
        s = np.where(w > .9)[0]; s = np.random.default_rng(0).choice(s, 60000); X = sh(Nt[s]); y = Lc[s]; p = np.ones(len(s))
        for _ in range(8): co = np.linalg.lstsq(X * p[:, None], y * p, rcond=None)[0]; r = y - X @ co; p = 1 / (1 + (r / (1.5 * np.median(np.abs(r)) + 1e-6)) ** 2)
        luz = co; m0 = np.median(X @ co); print('luz da foto: variação', round(float((X @ co).min() / m0), 2), 'a', round(float((X @ co).max() / m0), 2))
    sombra = np.clip(sh(Nt) @ luz / m0, .72, 1.28) ** float(arg('tirar_luz', .7)); c = c / sombra[:, None]
    W = np.zeros((T, T), np.float32); W.ravel()[ix] = w; C = np.zeros((T, T, 3), np.float32); C.reshape(-1, 3)[ix] = c
    # razão de cor foto/pele do MakeHuman, espalhada para onde a foto não alcança; longe vira a razão média
    sg = T / 160; Wb = gaussian_filter(W, sg); mhb = np.stack([gaussian_filter(mh[..., i] * W, sg) for i in range(3)], -1); fb_ = np.stack([gaussian_filter(C[..., i] * W, sg) for i in range(3)], -1); alvo_med = np.array([np.average(C[..., i][W > .8]) / np.average(mh[..., i][W > .8]) for i in range(3)]) if k == base else None
    if k == base: med = alvo_med; raz0 = None
    else: med = np.array([np.average(C[..., i][W > .8]) / np.average(mh[..., i][W > .8]) for i in range(3)])
    if k == base:                                                               # vizinhança na malha
        viz = {}
        for vs, _ in fb:
            for a_, b_ in zip(vs, vs[1:] + vs[:1] if isinstance(vs, list) else list(vs[1:]) + [vs[0]]): viz.setdefault(a_, set()).add(b_); viz.setdefault(b_, set()).add(a_)
        ar = np.array([(a_, b_) for a_, l_ in viz.items() for b_ in l_]); grau = np.bincount(ar[:, 0], minlength=len(B)).astype(float)
    num, den, pw = np.zeros((len(B), 3)), np.zeros((len(B), 3)), np.zeros(len(B)); m_ = tudo & (W > .3); fo_, mh_ = np.stack([gaussian_filter(C[..., i] * W, T / 400) for i in range(3)], -1), np.stack([gaussian_filter(mh[..., i] * W, T / 400) for i in range(3)], -1)
    for i in range(3): q_ = VI[m_][:, i]; ww = VW[m_][:, i] * W[m_]; pw += np.bincount(q_, ww, len(B)); [num.__setitem__((slice(None), j), num[:, j] + np.bincount(q_, ww * fo_[m_][:, j], len(B))) for j in range(3)]; [den.__setitem__((slice(None), j), den[:, j] + np.bincount(q_, ww * mh_[m_][:, j], len(B))) for j in range(3)]
    fixo = pw > 20 * (T / 2048) ** 2; rv = np.where(fixo[:, None], num / np.maximum(den, 1e-6), med); baixo_ = B[:, 2] < ez - .30; prende_ = np.where(baixo_, 1.0, np.where(fixo, .30, 0.0))[:, None]; r0 = np.where(baixo_[:, None], med, rv); rv = r0.copy()
    for _ in range(500): md = np.stack([np.bincount(ar[:, 0], rv[ar[:, 1], j], len(B)) for j in range(3)], 1) / np.maximum(grau, 1)[:, None]; rv = md * (1 - prende_) + r0 * prende_
    raz = np.broadcast_to(med, (T, T, 3)).copy(); raz[tudo] = (rv[VI[tudo]] * VW[tudo][..., None]).sum(1); nr = distance_transform_edt(~tudo, return_distances=False, return_indices=True); perto_ = distance_transform_edt(~tudo) < T / 100; raz[perto_] = raz[nr[0], nr[1]][perto_]
    cheio = mh * raz; det = mh / np.maximum(np.stack([gaussian_filter(mh[..., i], T / 700) for i in range(3)], -1), 1e-4); foto = C * np.clip(det, .7, 1.35) ** float(arg('detalhe', .7)); out = cheio * (1 - W[..., None]) + foto * W[..., None]
    Image.fromarray((np.clip(srgb(np.clip(out, 0, 1)), 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(arg('saida'), f'pele_ref_{k}.png')); print('dia', k, 'razão média', np.round(med, 2), 'cobertura', int((W > .5).sum()))
