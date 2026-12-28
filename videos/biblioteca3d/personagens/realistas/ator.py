# ATOR DE CINEMA (Blender Cycles): monta um personagem realista que SE MEXE, a partir do GLB do criar.py. Sai <nome>_ator.blend + <nome>_ator.npz.
#   blender -b --python ator.py -- --ficha fichas/davi.json --glb davi.glb --dados <mpfb/data> --texturas <tex_davi> --saida davi_ator.blend [--fios 80000]
# O que fica pronto no .blend (em repouso, olhando para -Y): corpo com expressões, esqueleto com torção do antebraço, cabelo fio a fio, sobrancelha, cílios e penugem
# presos na pele, olhos que miram um alvo, camiseta para simular, pele com 3 estados (descansado, cansado, exausto). Quem anima é o atuar.py.
import bpy, bmesh, sys, os, json, math, time, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(n, d=None): return A[A.index('--' + n) + 1] if '--' + n in A else d
T0 = time.time(); diz = lambda *a: print(f'[{time.time()-T0:5.1f}s]', *a, flush=True)
link = lambda o: (bpy.context.scene.collection.objects.link(o), o)[1]
def nos(m): m.use_nodes = True; return m.node_tree, next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def avaliada(ob, nivel=None):
    subs = [m for m in ob.modifiers if m.type == 'SUBSURF']; antes = [m.levels for m in subs]
    if nivel is not None: [setattr(m, 'levels', nivel) for m in subs]
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(ob.matrix_world); [setattr(m, 'levels', n) for m, n in zip(subs, antes)]; return me
def co_de(me): c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', c); return c.reshape(-1, 3)
def atributo(me, nome, v): v = np.asarray(v, np.float32); at = me.attributes.new(nome, 'FLOAT' if v.ndim == 1 else 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('value' if v.ndim == 1 else 'vector', v.ravel())
suave = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))

def curvas(nome, Pts, raio, ponta=0.25, afina=0.7, mat=None):
    N, K = Pts.shape[:2]; cv = bpy.data.hair_curves.new(nome); cv.add_curves([K] * N); cv.position_data.foreach_set('vector', Pts.astype(np.float32).ravel()); ra = cv.attributes.get('radius') or cv.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.tile(np.linspace(1, ponta, K) ** afina * raio, N).astype(np.float32))
    if mat: cv.materials.append(mat)
    return link(bpy.data.objects.new(nome, cv))
def mat_fio(nome, mel, verm, rug=0.30, radial=0.40, aleat=0.35, coat=0.0):
    m = bpy.data.materials.new('fio_' + nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o, h = nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'MELANIN'
    for n, v in (('Melanin', mel), ('Melanin Redness', verm), ('Roughness', rug), ('Radial Roughness', radial), ('Random Color', aleat), ('Random Roughness', 0.25), ('Coat', coat)):
        if n in h.inputs: h.inputs[n].default_value = v
    nt.links.new(h.outputs[0], o.inputs[0]); return m

def contorno_curto(E, OM, kk, Ch):
    """altura mínima da raiz (kk acima dos olhos) por azimute: testa -> têmpora -> fim reto na altura dos olhos (sem costeleta pontuda) -> rente à orelha -> nuca"""
    az = lambda p: np.arctan2(np.abs(p[:, 0] - Ch[0]), p[:, 2] - Ch[2]); e = np.vstack(E); a = az(e); y = (e[:, 1] - OM[1]) / kk; aF, aB, yT, yB = a.min(), a.max(), y.max(), y.min(); m = yB + (yT - yB) * 0.50; da = aB - aF
    # atrás da orelha o cabelo começa na raiz dela (não na borda, que fica solta para trás) e desce em diagonal até a nuca, sem faixa raspada
    xs = [0, 0.35, 0.62, 0.84, aF - 0.40, aF - 0.30, aF - 0.20, aF - 0.08, aF + 0.03, aF + 0.16 * da, aF + 0.34 * da, aF + 0.50 * da, aF + 0.64 * da, aF + 0.80 * da, aF + 0.95 * da, aB + 0.12, aB + 0.30, aB + 0.55, np.pi]; ys = [0.55, 0.55, 0.53, 0.38, 0.22, 0.10, 0.04, 0.02, 0.04, yT - 0.09, yT - 0.01, yT - 0.05, m + 0.10, m - 0.06, yB + 0.05, yB - 0.05, yB - 0.15, yB - 0.23, yB - 0.27]
    return lambda p: np.interp(az(p), xs, ys)

def cabelo(V, F, G, gr, dados, OM, kk, Ch, orelhas, N, rng, bagunca=0.0):
    """corte infantil texturizado: lados curtos, topo com mechas que saem do redemoinho para a frente e caem para a esquerda dele. Devolve pontos (N, K, 3) em dm (espaço do MakeHuman)"""
    from mh import vertices_orelhas, linha_cabelo
    EV = vertices_orelhas(dados, V); contorno = contorno_curto(EV, OM, kk, Ch); kdo = KDTree(sum(len(e) for e in EV)); [kdo.insert(x, n) for n, x in enumerate(np.vstack(EV))]; kdo.balance(); longe = lambda p: np.array([kdo.find(x)[2] for x in p])
    fc = [vs for (vs, _), g in zip(F, G) if g == 'body' and V[vs][:, 1].min() > OM[1] - 1.1 * kk and np.linalg.norm(V[vs].mean(0) - Ch) < 1.9 * kk]
    # mapa do crânio: raio em cada direção a partir do centro (sem as orelhas), para o fio nunca entrar na cabeça
    fs_o = set(int(i) for e in EV for i in [np.linalg.norm(V - x, axis=1).argmin() for x in e]); fc_s = [f for f in fc if not (set(f) & fs_o)]; us = sorted({i for f in fc_s for i in f}); mp = {v: i for i, v in enumerate(us)}; bv = BVHTree.FromPolygons([Vector(V[i]) for i in us], [[mp[i] for i in f] for f in fc_s])
    nT, nP = 72, 144; R_ = np.full((nT + 1, nP + 1), np.nan)
    for a in range(nT + 1):
        for b in range(nP + 1):
            th, ph = math.pi * a / nT, 2 * math.pi * b / nP - math.pi; d = Vector((math.sin(th) * math.sin(ph), math.cos(th), math.sin(th) * math.cos(ph))); h = bv.ray_cast(Vector(Ch), d, 5)
            if h[0]: R_[a, b] = h[3]
    for _ in range(60):
        nan = np.isnan(R_)
        if not nan.any(): break
        q = np.pad(R_, 1, 'edge'); viz = np.stack([q[:-2, 1:-1], q[2:, 1:-1], q[1:-1, :-2], q[1:-1, 2:]]); cont = (~np.isnan(viz)).sum(0); m = np.where(cont > 0, np.nansum(viz, 0) / np.maximum(cont, 1), np.nan); R_[nan] = m[nan]
    def raio(p):
        u = p - Ch; r = np.linalg.norm(u, axis=-1); th = np.arccos(np.clip(u[..., 1] / r, -1, 1)) / math.pi * nT; ph = (np.arctan2(u[..., 0], u[..., 2]) + math.pi) / (2 * math.pi) * nP; a, b = np.clip(th.astype(int), 0, nT - 1), np.clip(ph.astype(int), 0, nP - 1); fa, fb = th - a, ph - b
        return (R_[a, b] * (1 - fa) + R_[a + 1, b] * fa) * (1 - fb) + (R_[a, b + 1] * (1 - fa) + R_[a + 1, b + 1] * fa) * fb, r, u / r[..., None]
    T_ = np.array([(vs[0], vs[a], vs[a + 1]) for vs in fc_s for a in range(1, len(vs) - 1)]); a_, b_, c_ = V[T_[:, 0]], V[T_[:, 1]], V[T_[:, 2]]; nf = np.cross(b_ - a_, c_ - a_); ar = np.linalg.norm(nf, axis=1); nf /= ar[:, None] + 1e-12
    R0, Nn = np.zeros((0, 3)), np.zeros((0, 3)); oz = np.vstack(EV)[:, 2].mean(); W = Ch + np.array([-0.10, 0.84, -0.56]) * kk
    while len(R0) < N:
        t = rng.choice(len(T_), N * 2, p=ar / ar.sum()); u, v = rng.random(N * 2), rng.random(N * 2); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; p = a_[t] + u[:, None] * (b_[t] - a_[t]) + v[:, None] * (c_[t] - a_[t]); n = nf[t] * np.sign((nf[t] * (p - Ch)).sum(1))[:, None]
        fo = (p[:, 1] - OM[1]) / kk - contorno(p); ok = (fo > np.abs(rng.normal(0.0, 0.045, len(p)))) & ~((p[:, 2] > Ch[2] + 0.05 * kk) & (p[:, 1] < OM[1] - 0.25 * kk) & (np.abs(p[:, 0]) < 0.5 * kk)); ok[ok] = longe(p[ok]) > np.where(p[ok][:, 2] < oz, rng.normal(0.034, 0.008, int(ok.sum())), rng.normal(0.050, 0.010, int(ok.sum()))); R0 = np.vstack([R0, p[ok]]); Nn = np.vstack([Nn, n[ok]])
    # onde o penteado aponta para fora da cabeça os fios se abrem e aparece o couro: um punhado a mais nasce logo acima e cai por cima dali
    ab = Nn @ np.array([-0.79, 0.0, -0.61]) + .25 * ((R0[:, 1] - OM[1]) / kk > .30); ac = R0[ab.argmax()] + np.array([0, .10, 0]) * kk; pw = np.linalg.norm(R0 - ac, axis=1) < 0.36 * kk; X_ = np.where(pw)[0]; print('ABERTO', ac.round(2), len(X_)); nx = int(N * .05); ex = rng.choice(X_, nx); cobre = np.r_[np.zeros(N - nx, bool), np.ones(nx, bool)]; R0, Nn = np.vstack([R0[:N - nx], R0[ex] + rng.normal(0, .012 * kk, (nx, 3))]), np.vstack([Nn[:N - nx], Nn[ex]]); C_ = (R0 - Ch) / kk; az = np.arctan2(np.abs(R0[:, 0] - Ch[0]), R0[:, 2] - Ch[2]); borda = np.clip(((R0[:, 1] - OM[1]) / kk - contorno(R0)) / 0.22, 0, 1)
    alto = suave(((R0[:, 1] - OM[1]) / kk - 0.40) / 0.34); frente = np.clip(C_[:, 2] / 0.62, -1, 1); fr1 = np.clip(frente, 0, 1); nuca = suave((-frente - 0.1) / 0.6)
    def ruido(p, se, e): r = np.random.default_rng(se); w = r.normal(0, e, (6, 3)); f = r.uniform(0, 6.28, 6); return np.sin(p @ w.T + f).mean(1)
    # direção: topo varrido para a esquerda dele e para a frente, com a raiz em pé do lado direito (é o que dá volume); perto do redemoinho sai em leque; lados descem
    dx = np.clip(C_[:, 0] / 0.62, -1, 1); fl = R0 - W; fl -= Nn * (fl * Nn).sum(1)[:, None]; fl /= np.linalg.norm(fl, axis=1)[:, None] + 1e-9; giro = np.cross(Nn, fl); perto = np.exp(-(np.linalg.norm(R0 - W, axis=1) / (0.42 * kk)) ** 2)[:, None]; perto[cobre] *= .3
    topo = np.array([0.80, 0, 0.62]) + np.stack([0.10 * dx, 0 * dx, 0.35 * fr1], 1); di = topo * (1 - perto) + (fl + 0.8 * giro) * perto; bx = np.stack([0 * az, 0 * az - 1.0, 0.45 * np.cos(az) + 0.12], 1); di = di * alto[:, None] + bx * (1 - alto)[:, None]
    di += (0.42 + 0.75 * bagunca) * np.stack([ruido(R0 / kk, 20 + i, 7.5) for i in range(3)], 1) * (0.25 + 0.75 * alto)[:, None]; di -= Nn * (di * Nn).sum(1)[:, None]; di /= np.linalg.norm(di, axis=1)[:, None]
    q_c = np.array([-.15, -.75, .55]) - Nn * (Nn @ np.array([-.15, -.75, .55]))[:, None]; q_c /= np.linalg.norm(q_c, axis=1)[:, None] + 1e-9; di = np.where(cobre[:, None], q_c + .25 * di, di); di /= np.linalg.norm(di, axis=1)[:, None]
    comp = (0.14 + 0.15 * (1 - nuca) * (0.35 + 0.65 * borda) * (1 - alto) + alto * (0.35 + 0.10 * fr1 + 0.20 * fr1 * np.exp(-((dx - 0.42) / 0.30) ** 2))) * (1 + 0.26 * ruido(R0 / kk, 40, 9)) * rng.uniform(0.70, 1.06, N) * np.where(rng.random(N) < 0.28, 0.62, 1) * (0.62 + 0.38 * borda)
    comp = np.where(cobre, np.maximum(comp, .34 * rng.uniform(.8, 1.1, N)), comp)
    ergue = 0.14 + 0.20 * (1 - nuca) * (1 - alto) * (1 + 0.8 * ruido(R0 / kk, 51, 7)) + alto * (0.60 - 0.22 * dx + 0.22 * ruido(R0 / kk, 50, 6)) + 0.35 * bagunca * alto * (ruido(R0 / kk, 60, 5) > 0.15); ergue = np.clip(ergue, 0.08, 0.95); K = 14; Pt = np.zeros((N, K, 3)); Pt[:, 0] = R0 - Nn * 0.012; p = R0.copy(); d = Nn * ergue[:, None] + di * (1 - 0.70 * ergue)[:, None]; d /= np.linalg.norm(d, axis=1)[:, None]; cacho = np.stack([ruido(R0 / kk, 70 + i, 10.0) for i in range(3)], 1)
    alt0 = 0.012 + 0.020 * rng.random(N) + 0.085 * (1 - nuca) * (1 - alto) * borda * rng.random(N) ** 0.7
    for i in range(1, K):
        f = i / (K - 1); u = p - Ch; u /= np.linalg.norm(u, axis=1)[:, None]; tg = di - u * (di * u).sum(1)[:, None]; tg /= np.linalg.norm(tg, axis=1)[:, None]; al = tg + np.array([0, -1.0, 0]) * ((0.05 + 0.75 * f * f) * alto * (1 - 0.6 * bagunca))[:, None] + 0.40 * cacho * (f * alto)[:, None] - u * (0.22 * f) * (1 - 0.5 * alto)[:, None]; al /= np.linalg.norm(al, axis=1)[:, None]
        d = d * 0.80 + al * 0.20 + rng.normal(0, 0.022, (N, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = p + d * (comp / (K - 1))[:, None]; rs, r, uu = raio(p); p = p + uu * np.maximum(0, rs + alt0 * min(1, i / 4) + 0.05 * alto * min(1, i / 5) * rng.random(N) - r)[:, None]; Pt[:, i] = p
    # mechas em três tamanhos; cada mecha grande tem comprimento e rumo próprios (é isso que tira a cara de peruca)
    s = np.linspace(0, 1, K)
    for ng, forca, ex, var in ((170, 0.50, 1.5, 0.24), (900, 0.66, 1.2, 0.13), (6000, 0.55, 1.0, 0.05)):
        gi = rng.choice(N, ng, replace=False); kd = KDTree(ng); [kd.insert(R0[j], n) for n, j in enumerate(gi)]; kd.balance(); q_ = np.array([kd.find(x)[1] for x in R0]); viz = gi[q_]; Gd = Pt[gi] - Pt[gi][:, :1]; ax = rng.normal(0, var, (ng, 3)); Gd = Gd + np.cross(ax[:, None], Gd); Gd *= (1 + rng.normal(0, var * 0.9, ng))[:, None, None]; Gu = Pt[gi][:, :1] + Gd
        w = (s ** ex * forca)[None] * (0.30 + 0.70 * alto)[:, None] * np.where(rng.random(N) > 0.06, 1, 0.1)[:, None]; al_ = Gu[q_] + (Pt[:, :1] - Pt[viz][:, :1]) * (1 - s ** 0.7)[None, :, None] * 0.6; Pt = Pt + (al_ - Pt) * np.clip(w, 0, 0.92)[..., None]
    solto = rng.random(N) < 0.018 + 0.03 * bagunca; Pt[solto] += (rng.normal(0, 0.05, (int(solto.sum()), 1, 3)) + Nn[solto][:, None] * 0.05) * (s ** 1.5)[None, :, None] * alto[solto][:, None, None]
    rs, r, uu = raio(Pt.reshape(-1, 3)); falta = np.maximum(0, rs + np.repeat(alt0, K) * np.tile(np.minimum(1, np.arange(K) / 3), N) - r); falta[::K] = 0; return (Pt.reshape(-1, 3) + uu * falta[:, None]).reshape(N, K, 3), contorno

def cabelo_rabo(V, F, G, gr, dados, OM, kk, Ch, orelhas, N, rng, bagunca=0.0):
    """rabo de cavalo: cada fio acompanha o crânio da raiz até o elástico e depois cai junto com os outros; umas mechinhas soltas nas têmporas. Pontos (N, K, 3) em dm"""
    from mh import vertices_orelhas
    EV = vertices_orelhas(dados, V); OR = np.array([e.mean(0) for e in EV]); eo = np.vstack(EV); kdo = KDTree(len(eo)); [kdo.insert(x, n) for n, x in enumerate(eo)]; kdo.balance(); perto_o = lambda x: kdo.find(x)[2]
    fc = [vs for (vs, _), g in zip(F, G) if g == 'body' and V[vs][:, 1].min() > OM[1] - 1.1 * kk and np.linalg.norm(V[vs].mean(0) - Ch) < 1.9 * kk and perto_o(V[vs].mean(0)) > .045]; us = sorted({i for f in fc for i in f}); mp = {v: i for i, v in enumerate(us)}; bv = BVHTree.FromPolygons([Vector(V[i]) for i in us], [[mp[i] for i in f] for f in fc])
    nT, nP = 72, 144; R_ = np.full((nT + 1, nP + 1), np.nan)
    for a in range(nT + 1):
        for b in range(nP + 1):
            th, ph = math.pi * a / nT, 2 * math.pi * b / nP - math.pi; h = bv.ray_cast(Vector(Ch), Vector((math.sin(th) * math.sin(ph), math.cos(th), math.sin(th) * math.cos(ph))), 5)
            if h[0]: R_[a, b] = h[3]
    for _ in range(60):
        nan = np.isnan(R_)
        if not nan.any(): break
        q = np.pad(R_, 1, 'edge'); viz = np.stack([q[:-2, 1:-1], q[2:, 1:-1], q[1:-1, :-2], q[1:-1, 2:]]); cont = (~np.isnan(viz)).sum(0); m = np.where(cont > 0, np.nansum(viz, 0) / np.maximum(cont, 1), np.nan); R_[nan] = m[nan]
    def raio(u):
        th = np.arccos(np.clip(u[..., 1], -1, 1)) / math.pi * nT; ph = (np.arctan2(u[..., 0], u[..., 2]) + math.pi) / (2 * math.pi) * nP; a, b = np.clip(th.astype(int), 0, nT - 1), np.clip(ph.astype(int), 0, nP - 1); fa, fb = th - a, ph - b
        return (R_[a, b] * (1 - fa) + R_[a + 1, b] * fa) * (1 - fb) + (R_[a, b + 1] * (1 - fa) + R_[a + 1, b + 1] * fa) * fb
    T_ = np.array([(vs[0], vs[a], vs[a + 1]) for vs in fc for a in range(1, len(vs) - 1)]); a_, b_, c_ = V[T_[:, 0]], V[T_[:, 1]], V[T_[:, 2]]; nf = np.cross(b_ - a_, c_ - a_); ar = np.linalg.norm(nf, axis=1); nf /= ar[:, None] + 1e-12
    AZ = lambda p: np.arctan2(np.abs(p[:, 0] - Ch[0]), p[:, 2] - Ch[2]); aE = AZ(OR).mean(); yT = (eo[:, 1].max() - OM[1]) / kk; yB = (eo[:, 1].min() - OM[1]) / kk
    linha = lambda p: np.interp(AZ(p), [0, .30, .55, .76, aE - .72, aE - .60, aE - .50, aE - .28, aE - .10, aE + .12, aE + .30, aE + .7, np.pi], [.50, .485, .43, .31, .20, .02, -.13, -.20, yT - .16, yT - .10, yB + .10, yB - .18, yB - .24])
    R0, Nn = np.zeros((0, 3)), np.zeros((0, 3))
    while len(R0) < N:
        t = rng.choice(len(T_), N * 2, p=ar / ar.sum()); u, v = rng.random(N * 2), rng.random(N * 2); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; p = a_[t] + u[:, None] * (b_[t] - a_[t]) + v[:, None] * (c_[t] - a_[t]); n = nf[t] * np.sign((nf[t] * (p - Ch)).sum(1))[:, None]; fo = (p[:, 1] - OM[1]) / kk - linha(p); ok = fo > np.abs(rng.normal(0, .05, len(p))); ok[ok] = np.array([perto_o(x) for x in p[ok]]) > .055; R0 = np.vstack([R0, p[ok]]); Nn = np.vstack([Nn, n[ok]])
    R0, Nn = R0[:N], Nn[:N]; K1, K2 = 15, 15; K = K1 + K2; Pt = np.zeros((N, K, 3)); dT = np.array([0, .36, -.93]); dT /= np.linalg.norm(dT); u0 = R0 - Ch; r0 = np.linalg.norm(u0, axis=1); u0 /= r0[:, None]; T0 = Ch + dT * (raio(dT[None])[0] + .10)
    def ruido(p, se, e): r = np.random.default_rng(se); w = r.normal(0, e, (6, 3)); f = r.uniform(0, 6.28, 6); return np.sin(p @ w.T + f).mean(1)
    borda = np.clip(((R0[:, 1] - OM[1]) / kk - linha(R0)) / .25, 0, 1); co = np.clip(u0 @ dT, -1, 1); an = np.arccos(co); ord_ = np.argsort(np.argsort(an)) / N; alt = .012 + .030 * rng.random(N) + .055 * ord_ * np.clip(1 + .8 * ruido(R0 / kk, 11, 5), .2, 2); pe = u0 - dT * co[:, None]; pe /= np.linalg.norm(pe, axis=1)[:, None] + 1e-9; cr = rng.random(N) ** .5; cx = pe * (cr * .085)[:, None] + rng.normal(0, .008, (N, 3)); ond = .030 * ruido(R0 / kk, 13, 9) * borda
    for i in range(K1):
        f = i / (K1 - 1); g = 1 - (1 - f) ** 1.15; w = np.sin((1 - g) * an) / np.sin(an + 1e-9); z = np.sin(g * an) / np.sin(an + 1e-9); u = u0 * w[:, None] + dT * z[:, None]; lat = np.cross(u0, dT); lat /= np.linalg.norm(lat, axis=1)[:, None] + 1e-9; u = u + lat * (ond * math.sin(math.pi * f))[:, None]; u /= np.linalg.norm(u, axis=1)[:, None]; e = min(1, i / 3); r = raio(u) + alt * e * (1 + .4 * math.sin(math.pi * f)); r = r * (1 - e) + r * e if i else r0 - .012; Pt[:, i] = Ch + u * (r if i == 0 else np.maximum(r, raio(u) + .006))[:, None]
    fim = T0[None] + cx; k_ = suave(np.linspace(-.6, 1, K1))[None, :, None]; Pt[:, :K1] = Pt[:, :K1] * (1 - k_ ** 3) + fim[:, None] * k_ ** 3
    s = np.linspace(0, 1, K2 + 1)[1:]; L = 1.55 * kk * rng.uniform(.72, 1.0, N) * (1 - .12 * cr); eixo = np.stack([.05 * np.sin(s * 3), .10 * np.sin(np.clip(s * 5, 0, np.pi)) - s ** 1.15, -.34 * (1 - np.exp(-s * 6)) + .16 * s], 1); esp = 1 + 1.5 * np.sin(np.pi * np.clip(s * .95 + .05, 0, 1)) ** .8; mex = np.stack([ruido(cx * 14, 40 + i, 3.0) for i in range(3)], 1)
    Pt[:, K1:] = fim[:, None] + np.stack([eixo[:, 0] * kk + 0 * s, 0 * s, eixo[:, 2] * kk], 1)[None] + (eixo[:, 1][None] * L[:, None])[..., None] * np.array([0, 1, 0]) + cx[:, None] * (esp - 1)[None, :, None] * np.array([1, .3, 1]) + mex[:, None] * (.10 * s ** 1.4)[None, :, None] * np.array([1, .2, 1]) * kk
    so = np.where((np.abs(AZ(R0) - (aE - .42)) < .16) & (borda < .5) & (rng.random(N) < .16))[0]                           # mechinhas soltas nas têmporas
    for lado in (1, -1):
        q = so[(R0[so, 0] - Ch[0]) * lado > 0]; c_ = R0[q].mean(0) if len(q) else Ch; f = np.linspace(0, 1, K); C1 = 1.25 * kk * rng.uniform(.55, 1, len(q)); y = f[None] * C1[:, None]; fo_ = .10 * kk * np.sin(np.pi * np.clip(f * 1.1, 0, 1)); Pt[q] = R0[q][:, None] * (1 - .55 * f[None, :, None]) + (c_[None, None] * .55 * f[None, :, None]) + np.stack([lado * (fo_[None] + .02 + .05 * kk * f[None] ** 2) * np.ones_like(y), -y, (.13 * np.sin(np.pi * f[None] * .8) - .05 * f[None]) * kk * np.ones_like(y)], -1)
        for i in range(1, K): u = Pt[q, i] - Ch; r = np.linalg.norm(u, axis=1); u /= r[:, None] + 1e-9; Pt[q, i] += u * (np.maximum(0, raio(u) + .02 - r) * (Pt[q, i][:, 1] > OM[1] - 1.0 * kk))[:, None]
    solto = rng.random(N) < .014; Pt[solto] += (rng.normal(0, .035, (int(solto.sum()), 1, 3)) + Nn[solto][:, None] * .03) * np.sin(np.linspace(0, np.pi, K))[None, :, None]; return Pt, linha

def geodesica(me, sementes):
    """distância pela malha até um conjunto de vértices (Dijkstra simples)"""
    import heapq; viz = [[] for _ in me.vertices]; c = co_de(me)
    for e in me.edges: a, b = e.vertices; l = float(np.linalg.norm(c[a] - c[b])); viz[a].append((b, l)); viz[b].append((a, l))
    D = np.full(len(viz), 9.0); h = []
    for i in sementes: D[i] = 0; h.append((0.0, int(i)))
    heapq.heapify(h)
    while h:
        d, i = heapq.heappop(h)
        if d > D[i]: continue
        for j, l in viz[i]:
            if d + l < D[j] - 1e-9: D[j] = d + l; heapq.heappush(h, (d + l, j))
    return D
def lacos(bm):
    """contornos abertos da malha, cada um como lista de vértices"""
    resto = {v for e in bm.edges if e.is_boundary for v in e.verts}; r = []
    while resto:
        pilha, l = [resto.pop()], []
        while pilha:
            v = pilha.pop(); l.append(v)
            for e in v.link_edges:
                o = e.other_vert(v)
                if e.is_boundary and o in resto: resto.discard(o); pilha.append(o)
        r.append(l)
    return r

def montar():
    from mh import corpo, medidas_cabeca, ler_alvo, escalar_cabeca
    FICHA = json.load(open(arg('ficha'))); D = arg('dados'); TX = arg('texturas'); rng = np.random.default_rng(4); GUARDA = {}
    bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene; cena.render.fps = 24
    bpy.ops.import_scene.gltf(filepath=arg('glb')); arm = next(o for o in cena.objects if o.type == 'ARMATURE'); arm.name = 'esqueleto'
    for o in [o for o in cena.objects if o.type == 'MESH' and o.name.split('.')[0] in ('cabelo', 'Icosphere')]: bpy.data.objects.remove(o)
    O = {o.name.split('.')[0]: o for o in cena.objects if o.type == 'MESH'}
    V, VT, F, G, gr = corpo(D, FICHA['corpo']); base = lambda p: np.stack([p[..., 0] * .1, -p[..., 2] * .1, p[..., 1] * .1], -1); zmin = base(V)[sorted(gr['body'])][:, 2].min(); mundo = lambda p: base(p) - np.array([0, 0, zmin]); B = mundo(V)
    OM, kk, Ch, orelhas = medidas_cabeca(V, gr, F, G); OM = np.asarray(OM); Ch = np.asarray(Ch); oe = np.array(orelhas); fb = [vs for (vs, _), g in zip(F, G) if g == 'body']; tri = np.array([(vs[0], vs[i], vs[i + 1]) for vs in fb for i in range(1, len(vs) - 1)])
    # ---- esqueleto: torção do antebraço (a palma gira sem amassar o cotovelo) e uma referência presa na mão para o giro
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT'); ebs = arm.data.edit_bones
    for l in 'lr':
        for n in ('lowerarm_tw1_', 'lowerarm_tw2_', 'hand_ref_'): e = ebs.new(n + l); b0 = ebs['lowerarm_' + l]; e.head, e.tail, e.roll = b0.head, b0.tail, b0.roll; e.parent = ebs['hand_' + l] if 'ref' in n else b0; e.use_connect = False; e.use_deform = 'ref' not in n
    bpy.ops.object.mode_set(mode='OBJECT'); MA = np.array(arm.matrix_world); osso0 = lambda n: MA[:3, :3] @ np.array(arm.data.bones[n].head_local) + MA[:3, 3]
    def torcao(ob):
        r_ = co_de(ob.data) @ np.array(ob.matrix_world)[:3, :3].T + np.array(ob.matrix_world)[:3, 3]
        for l in 'lr':
            if 'lowerarm_' + l not in ob.vertex_groups: continue
            c_, h_ = osso0('lowerarm_' + l), osso0('hand_' + l); ax = h_ - c_; t_ = np.clip(((r_ - c_) @ ax / (ax @ ax) - 0.06) / 0.86, 0, 1); g0 = ob.vertex_groups['lowerarm_' + l]; g1, g2 = [ob.vertex_groups.new(name=f'lowerarm_tw{n}_{l}') for n in '12']
            for v in ob.data.vertices:
                w = next((g.weight for g in v.groups if g.group == g0.index), 0)
                if w > 0: t = t_[v.index]; g0.add([v.index], w * max(0, 1 - 2 * t), 'REPLACE'); g1.add([v.index], w * (1 - abs(2 * t - 1)), 'REPLACE'); g2.add([v.index], w * max(0, 2 * t - 1), 'REPLACE')
        for m in ob.modifiers:
            if m.type == 'ARMATURE': m.use_deform_preserve_volume = True
    cp = O['corpo']; torcao(cp)
    for b in arm.pose.bones: b.rotation_mode = 'QUATERNION'
    # ---- roupa: calça de um lado, camiseta do outro. A camiseta ganha barras retas (corte por plano + três anéis novos) e fica com o esqueleto para poder seguir a gola
    rp = O['roupa']; me = rp.data; uv = me.uv_layers[0].data; cam_f = np.array([np.mean([uv[i].uv[1] for i in p.loop_indices]) > 0.596 for p in me.polygons])
    def parte(nome, quer):
        o = rp.copy(); o.data = rp.data.copy(); o.name = nome; link(o); o.shape_key_clear() if o.data.shape_keys else None; bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if cam_f[f.index] != quer], context='FACES'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free(); return o
    CUECA = bool(FICHA['roupa'].get('cueca')); calca = parte('calca', False); bpy.data.objects.remove(rp); PESOS = json.load(open(os.path.join(D, 'rigs/standard/weights.game_engine.json')))['weights']; PW = {}
    for osso, lst in PESOS.items():
        for vi, w in lst: PW.setdefault(vi, {})[osso] = w
    # ---- camiseta feita a partir do corpo: superfície afastada da pele, alisada, com decote, mangas e barra cortados por plano
    bm = bmesh.new(); bm.from_mesh((lambda m_: (m_.from_pydata(B.tolist(), [], fb), m_)[1])(bpy.data.meshes.new('t'))); bm.verts.ensure_lookup_table(); idl = bm.verts.layers.int.new('base'); [v.__setitem__(idl, i) for i, v in enumerate(bm.verts)]; ax_ = {l: (Vector(osso0('upperarm_' + l)), Vector(osso0('lowerarm_' + l))) for l in 'lr'}; pesc, ombro_z = Vector(osso0('neck_01')), osso0('upperarm_l')[2]; quadril = osso0('thigh_l')[2]
    dono = lambda i: max(PW[i], key=PW[i].get) if i in PW else ''; TR = ('spine_01', 'spine_02', 'spine_03', 'pelvis', 'clavicle_l', 'clavicle_r', 'neck_01', 'thigh_l', 'thigh_r', 'upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r'); fora_ = [v for v in bm.verts if not v.link_faces or dono(v[idl]) not in TR or v.co.z < quadril - 0.13]; bmesh.ops.delete(bm, geom=fora_, context='VERTS'); bm.normal_update()
    alvo_f = {}
    for v in bm.verts:
        d_ = dono(v[idl]); l = d_[-1] if d_[-2:] in ('_l', '_r') else ''; h = 0.0
        if 'arm' in d_: a_, b_ = ax_[l]; h = max(0, min(1.2, (v.co - a_).dot(b_ - a_) / (b_ - a_).length_squared))
        alvo_f[v] = 0.004 + 0.013 * h if 'arm' in d_ else 0.004 + 0.014 * max(0, min(1, (ombro_z - 0.03 - v.co.z) / 0.25))
    P0_ = {v: v.co.copy() for v in bm.verts}; N0_ = {v: v.normal.copy() for v in bm.verts}
    for v in bm.verts: v.co = P0_[v] + N0_[v] * alvo_f[v]
    for q_ in range(22):                                                               # alisa (some o umbigo, a dobra da axila, os músculos), sem entrar na pele
        n_ = {v: sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) for v in bm.verts if not v.is_boundary}
        for v, c_ in n_.items():
            v.co = v.co.lerp(c_, 0.5); f_ = (v.co - P0_[v]).dot(N0_[v]) - alvo_f[v] * 0.75
            if f_ < 0: v.co -= N0_[v] * f_
    def corta(co, no): g = list(bm.verts) + list(bm.edges) + list(bm.faces); bmesh.ops.bisect_plane(bm, geom=g, dist=1e-6, plane_co=co, plane_no=no, clear_outer=True)
    MANGA = float(FICHA['roupa'].get('manga_cinema', 0.70))
    for l in 'lr':
        a_, b_ = ax_[l]; ax = (b_ - a_).normalized(); pl = a_ + (b_ - a_) * MANGA; geo = {f for f in bm.faces if all((v.co - pl).dot(ax) > -0.05 and ((v.co - a_) - ax * (v.co - a_).dot(ax)).length < 0.10 for v in f.verts)}; geo = list(geo) + list({e for f in geo for e in f.edges}) + list({v for f in geo for v in f.verts}); bmesh.ops.bisect_plane(bm, geom=geo, dist=1e-6, plane_co=pl, plane_no=ax, clear_outer=True)
    corta(Vector((0, 0, quadril - float(FICHA['roupa'].get('barra_cinema', 0.035)))), Vector((0, 0, -1))); incl = math.radians(33); corta(pesc + Vector((0, -0.020, 0.012)), Vector((0, -math.sin(incl) * 1.0, math.cos(incl))))
    ilhas, vistos = [], set()                                                          # sobra só a peça grande
    for v in bm.verts:
        if v in vistos: continue
        pilha, il = [v], []; vistos.add(v)
        while pilha: a_ = pilha.pop(); il.append(a_); [(vistos.add(o), pilha.append(o)) for e in a_.link_edges for o in [e.other_vert(a_)] if o not in vistos]
        ilhas.append(il)
    ilhas.sort(key=len); bmesh.ops.delete(bm, geom=[v for il in ilhas[:-1] for v in il], context='VERTS'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0012); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.013], cuts=1, use_grid_fill=True); LP = lacos(bm)
    for l_ in LP:                                                                      # contornos com pontos espaçados por igual
        for _ in range(8):
            nv = {v: sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary), Vector()) / 2 for v in l_ if sum(e.is_boundary for e in v.link_edges) == 2}
            for v, c_ in nv.items(): v.co = v.co.lerp(c_, 0.35)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update(); mc = bpy.data.meshes.new('camiseta'); bm.to_mesh(mc); idb = [v[idl] for v in bm.verts]; bm.free(); camisa = link(bpy.data.objects.new('camiseta', mc)); [setattr(p, 'use_smooth', True) for p in mc.polygons]; cw = co_de(mc)
    kb_ = KDTree(len(B)); [kb_.insert(Vector(B[i]), i) for i in PW]; kb_.balance(); VGc = {}
    for i, c_ in enumerate(cw):
        ps = {}
        for _, j_, d_ in kb_.find_n(Vector(c_), 4):
            for o_, w in PW[j_].items(): ps[o_] = ps.get(o_, 0) + w / (d_ + 1e-3)
        tt = sum(ps.values())
        for o_, w in ps.items():
            if w / tt > 0.01: VGc.setdefault(o_, camisa.vertex_groups.get(o_) or camisa.vertex_groups.new(name=o_)).add([i], w / tt, 'REPLACE')
    m = camisa.modifiers.new('rig', 'ARMATURE'); m.object = arm; m.use_deform_preserve_volume = True
    bm = bmesh.new(); bm.from_mesh(mc); LS = [[v.index for v in l] for l in lacos(bm)]; bm.free(); topo_ = max(LS, key=lambda l: cw[l][:, 2].mean()); barras = [i for l in LS if l is not topo_ for i in l]; diz('CAMISETA', len(mc.vertices), 'vértices; contornos', [len(l) for l in LS])
    # emendas: cava da manga (plano perpendicular ao braço), ombro (linha no alto) e lateral
    em_ = np.full(len(cw), 9.0)
    for l in 'lr':
        a_, b_ = [np.array(x) for x in ax_[l]]; ax = (b_ - a_) / np.linalg.norm(b_ - a_); h = (cw - a_) @ ax; perto_ = np.linalg.norm((cw - a_) - h[:, None] * ax, axis=1) < 0.12; em_ = np.where(perto_, np.minimum(em_, np.abs(h - 0.012)), em_); sg_ = 1 if a_[0] > 0 else -1
        tor = (h < 0.012) & (cw[:, 0] * sg_ > 0.03); yl = float(np.median(cw[tor & (cw[:, 2] < ombro_z - 0.12) & (cw[:, 0] * sg_ > 0.08)][:, 1])) if (tor & (cw[:, 2] < ombro_z - 0.12) & (cw[:, 0] * sg_ > 0.08)).any() else 0
        em_ = np.where(tor & (cw[:, 2] < ombro_z - 0.05) & (np.abs(cw[:, 0]) > 0.06), np.minimum(em_, np.abs(cw[:, 1] - yl)), em_); em_ = np.where(tor & (cw[:, 2] > ombro_z - 0.02), np.minimum(em_, np.abs(cw[:, 1] - (a_[1] - 0.006))), em_)
    if CUECA:                                                                          # cueca boxer: casca lisa em volta do quadril, com elástico na cintura (textura cueca.webp, uv em volta do corpo)
        bpy.data.objects.remove(calca); bm = bmesh.new(); bm.from_mesh((lambda m_: (m_.from_pydata(B.tolist(), [], fb), m_)[1])(bpy.data.meshes.new('t2'))); bm.verts.ensure_lookup_table(); idl = bm.verts.layers.int.new('base'); [v.__setitem__(idl, i) for i, v in enumerate(bm.verts)]
        cox = {l: (Vector(osso0('thigh_' + l)), Vector(osso0('calf_' + l))) for l in 'lr'}; bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces or dono(v[idl]).startswith(('clavicle', 'upperarm', 'lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb', 'calf', 'foot', 'ball')) or abs(v.co.x) > .27 or v.co.z > quadril + .22 or v.co.z < quadril - .34], context='VERTS'); bm.normal_update(); P0_ = {v: v.co.copy() for v in bm.verts}; N0_ = {v: v.normal.copy() for v in bm.verts}; F_ = .0045
        for v in bm.verts: v.co = P0_[v] + N0_[v] * F_
        for q_ in range(14):
            n_ = {v: sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) for v in bm.verts if not v.is_boundary}
            for v, c_ in n_.items():
                v.co = v.co.lerp(c_, .5); f_ = (v.co - P0_[v]).dot(N0_[v]) - F_ * .8
                if f_ < 0: v.co -= N0_[v] * f_
        corta(Vector((0, 0, quadril + .085)), Vector((0, .10, 1)).normalized())
        for l in 'lr':
            a_, b_ = cox[l]; ax = (b_ - a_).normalized(); pl = a_ + (b_ - a_) * .40; sg_ = 1 if a_.x > 0 else -1; geo = {f for f in bm.faces if all(v.co.x * sg_ > 0 and v.co.z < quadril - .06 for v in f.verts)}; geo = list(geo) + list({e for f in geo for e in f.edges}) + list({v for f in geo for v in f.verts}); bmesh.ops.bisect_plane(bm, geom=geo, dist=1e-6, plane_co=pl, plane_no=ax, clear_outer=True)
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .012], cuts=1, use_grid_fill=True); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); mu_ = bpy.data.meshes.new('calca'); bm.to_mesh(mu_); bm.free(); calca = link(bpy.data.objects.new('calca', mu_)); [setattr(p, 'use_smooth', True) for p in mu_.polygons]; cu = co_de(mu_); VGu = {}
        for i, c_ in enumerate(cu):
            ps = {}
            for _, j_, d_ in kb_.find_n(Vector(c_), 4):
                for o_, w in PW[j_].items(): ps[o_] = ps.get(o_, 0) + w / (d_ + 1e-3)
            tt = sum(ps.values())
            for o_, w in ps.items():
                if w / tt > .01: VGu.setdefault(o_, calca.vertex_groups.get(o_) or calca.vertex_groups.new(name=o_)).add([i], w / tt, 'REPLACE')
        m = calca.modifiers.new('rig', 'ARMATURE'); m.object = arm; m.use_deform_preserve_volume = True; uv_ = mu_.uv_layers.new(name='UV'); zt, zb = cu[:, 2].max(), cu[:, 2].min(); yc_ = float(osso0('pelvis')[1])
        for p in mu_.polygons:
            an = [math.atan2(cu[v][0], -(cu[v][1] - yc_)) / (2 * math.pi) for v in p.vertices]; an = [a_ + 1 if max(an) - min(an) > .5 and a_ < 0 else a_ for a_ in an]
            for li, v, a_ in zip(p.loop_indices, p.vertices, an): uv_.data[li].uv = (a_ + .5, (cu[v][2] - zb) / (zt - zb) * .98 + .01)
        calca.data.materials.append(bpy.data.materials.new('cueca')); diz('CUECA', len(cu), 'vértices', 'altura', round(float(zt - zb), 3))
    if 'sapatos' not in O: ms_ = bpy.data.meshes.new('sapatos'); pz_ = osso0('pelvis'); ms_.from_pydata([tuple(pz_), tuple(pz_ + [1e-4, 0, 0]), tuple(pz_ + [0, 1e-4, 0])], [], [(0, 1, 2)]); ms_.uv_layers.new(name='UV'); O['sapatos'] = link(bpy.data.objects.new('sapatos', ms_)); O['sapatos'].vertex_groups.new(name='pelvis').add([0, 1, 2], 1, 'REPLACE'); m = O['sapatos'].modifiers.new('rig', 'ARMATURE'); m.object = arm      # descalço: um triângulo escondido no lugar
    dg, db = geodesica(mc, topo_), geodesica(mc, barras); atributo(mc, 'gola_d', dg); atributo(mc, 'barra_d', db); atributo(mc, 'costura_d', em_); atributo(mc, 'rest', cw); cg = cw[topo_].mean(0); GUARDA['peito'] = np.array([0.0, osso0('spine_03')[2]]); GUARDA['peito'][1] = ombro_z - float(FICHA['roupa'].get('estampa', {}).get('desce', 0.040))
    vb = camisa.vertex_groups.new(name='bainha'); pn = camisa.vertex_groups.new(name='pino')
    for i in range(len(cw)):
        w = max(0, 1 - db[i] / 0.020, 1 - dg[i] / 0.022); w2 = max(0, 1 - dg[i] / 0.045) * (0.80 if cw[i][1] > cg[1] else 0.45)
        if w > 0: vb.add([i], min(1, w * 1.4), 'REPLACE')
        if w2 > 0.01: pn.add([i], w2, 'REPLACE')      # a gola segue o corpo (não deixa a camiseta escorrer pelo ombro)
    # ---- colisor: corpo inteiro de baixa resolução, só para o tecido
    usados = sorted(set(i for f in fb for i in f)); mapa = {v: i for i, v in enumerate(usados)}; ml = bpy.data.meshes.new('colisor'); ml.from_pydata(B[usados].tolist(), [], [[mapa[i] for i in f] for f in fb]); col = link(bpy.data.objects.new('colisor', ml)); col.hide_render = True
    for osso, lst in PESOS.items():
        vg = col.vertex_groups.new(name=osso)
        for vi, w in lst:
            if vi in mapa: vg.add([mapa[vi]], w, 'REPLACE')
    m = col.modifiers.new('rig', 'ARMATURE'); m.object = arm; torcao(col)
    # ---- presos na cabeça
    cabo = arm.data.bones['head']; PI_ = (arm.matrix_world @ cabo.matrix_local @ Matrix.Translation((0, cabo.length, 0))).inverted()
    def na_cabeca(o): o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = 'head'; o.matrix_parent_inverse = PI_; return o
    # ---- olhos: globo com íris funda e córnea, presos num pivô que mira o alvo
    W_, H_ = 2048, 2048; rr = np.random.default_rng(9); y = np.linspace(0, 1, H_)[:, None]; t = np.linspace(0, 2 * np.pi, W_, endpoint=False)[None]
    i0, i1 = 0.050, 0.158; k = np.clip((y - i0) / (i1 - i0), 0, 1); fib = sum(np.sin(t * n + rr.uniform(0, 6.28) + rr.uniform(-2, 2) * k * 1.3) * rr.uniform(0.4, 1) for n in rr.integers(14, 84, 26)) / 8
    ir = np.array(FICHA['olhos']); ir = ir / ir.max() * 0.34; dentro = np.array([0.46, 0.25, 0.095]); im = (dentro * np.exp(-((k - 0.16) / 0.26) ** 2)[..., None] + ir * np.exp(-((k - 0.62) / 0.36) ** 2)[..., None]) * (0.82 + 0.40 * fib[..., None]) * (1 - 0.80 * np.clip((k - 0.74) / 0.26, 0, 1) ** 1.8)[..., None]
    def veias(n): 
        veia = np.zeros((H_, W_))
        for _ in range(n):
            x0, yy, dx = rr.uniform(0, W_), rr.uniform(0.40, 0.5) * H_, 0.0
            while yy > rr.uniform(0.17, 0.30) * H_: yy -= 2; dx += rr.normal(0, 0.35); dx *= 0.97; x0 += dx; veia[int(yy), int(x0) % W_] = 1; veia[int(yy), int(x0 + 1) % W_] = 0.7
        return veia
    lim = suave((y - (i1 - 0.010)) / 0.022)[..., None]; pup = np.clip((y - (i0 - 0.004)) / 0.007, 0, 1)[..., None]
    def olho_tx(nome, n, cor): esc = np.array(cor) * (1 - 0.10 * np.clip((y - 0.2) / 0.2, 0, 1))[..., None]; esc = np.broadcast_to(esc, (H_, W_, 3)) * (1 - veias(n)[..., None] * np.array([0.10, 0.42, 0.42])); fim = (im * (1 - lim) + esc * lim) * pup + 0.004 * (1 - pup); tx = bpy.data.images.new(nome, W_, H_); tx.pixels.foreach_set(np.concatenate([np.clip(fim, 0, 1), np.ones((H_, W_, 1))], 2)[::-1].astype(np.float32).ravel()); tx.pack(); return tx
    mo = bpy.data.materials.new('olho_hd'); nt, b = nos(mo); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'cansaco'; ma = nt.nodes.new('ShaderNodeMath'); ma.operation = 'MULTIPLY'; ma.inputs[1].default_value = 0.5; nt.links.new(at.outputs['Fac'], ma.inputs[0]); nt.links.new(ma.outputs[0], mx.inputs['Factor'])
    for q, tx in ((6, olho_tx('olho_descansado', 40, (0.80, 0.745, 0.71))), (7, olho_tx('olho_cansado', 150, (0.78, 0.62, 0.58)))): n = nt.nodes.new('ShaderNodeTexImage'); n.image = tx; nt.links.new(n.outputs[0], mx.inputs[q])
    nt.links.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.35; b.inputs['Specular IOR Level'].default_value = 0.15; b.inputs['Subsurface Weight'].default_value = 0.25; b.inputs['Subsurface Scale'].default_value = 0.002; b.inputs['Subsurface Radius'].default_value = (1, 0.4, 0.3)
    mk = bpy.data.materials.new('cornea'); mk.use_nodes = True; nt = mk.node_tree; nt.nodes.clear(); ou, mi, tr, gl, fr = [nt.nodes.new(x) for x in ('ShaderNodeOutputMaterial', 'ShaderNodeMixShader', 'ShaderNodeBsdfTransparent', 'ShaderNodeBsdfGlossy', 'ShaderNodeFresnel')]; gl.inputs['Roughness'].default_value = 0.01; fr.inputs['IOR'].default_value = 1.40; nt.links.new(fr.outputs[0], mi.inputs[0]); nt.links.new(tr.outputs[0], mi.inputs[1]); nt.links.new(gl.outputs[0], mi.inputs[2]); nt.links.new(mi.outputs[0], ou.inputs[0])
    mira = link(bpy.data.objects.new('mira', None)); mira.empty_display_size = 0.02; CO = {}; olho_w = mundo(OM[None])[0]; mira.location = (olho_w[0], olho_w[1] - 3, olho_w[2])
    for nome in ('olhoE', 'olhoD'):
        ob = O[nome]; me = avaliada(ob); co = co_de(me); c = (co.max(0) + co.min(0)) / 2; r = np.linalg.norm(co - c, axis=1).max(); CO[nome] = (c, r); a6 = math.radians(6 if c[0] > olho_w[0] else -6); Rz = np.array(Matrix.Rotation(a6, 3, 'Z')); co = (co - c) @ Rz.T; e = Rz @ np.array([0, -1.0, 0]); cosv = co / r @ e
        ang = np.degrees(np.arccos(np.clip(cosv, -1, 1))); f = suave((27 - ang) / 10); globo = me.copy(); globo.vertices.foreach_set('co', (co - e[None] * (f * r * 0.045)[:, None]).ravel()); globo.materials.clear(); globo.materials.append(mo); f = suave((33 - ang) / 33); me.vertices.foreach_set('co', (co * (1.006 + 0.075 * f)[:, None]).ravel()); me.materials.clear(); me.materials.append(mk); bpy.data.objects.remove(ob)
        pv = link(bpy.data.objects.new(nome + '_piv', None)); pv.empty_display_size = 0.01; pv.location = c; na_cabeca(pv); dt = pv.constraints.new('DAMPED_TRACK'); dt.target = mira; dt.track_axis = 'TRACK_NEGATIVE_Y'
        for n_, m_ in ((nome + '_g', globo), (nome + '_c', me)):
            o = link(bpy.data.objects.new(n_, m_)); o.parent = pv; [setattr(p, 'use_smooth', True) for p in m_.polygons]; o['cansaco'] = 0.0
            if n_.endswith('_c'): s = o.modifiers.new('sub', 'SUBSURF'); s.levels = s.render_levels = 1
    diz('olhos')
    # ---- cabelo
    cb = FICHA.get('fio', {}); Pt, contorno = (cabelo_rabo if cb.get('corte') == 'rabo' else cabelo)(V, F, G, gr, D, OM, kk, Ch, orelhas, int(arg('fios', 80000)), rng, float(arg('bagunca', 0)))
    if cb.get('corte') == 'raspado':                                                   # máquina baixa: a mesma raiz, fio de 3 a 6 mm em pé, um pouco enrolado
        r0 = Pt[:, 0]; n0 = r0 - Ch; n0 /= np.linalg.norm(n0, axis=1)[:, None]; K_ = Pt.shape[1]; u_ = np.linspace(0, 1, K_); cp_ = rng.uniform(.030, .058, len(r0)) * float(cb.get('comp', 1)); t1 = np.cross(n0, rng.normal(size=n0.shape)); t1 /= np.linalg.norm(t1, axis=1)[:, None]; t2 = np.cross(n0, t1); g_ = rng.uniform(4, 8, len(r0))[:, None] * u_[None]; ra_ = (.010 * cp_ / .045)[:, None] * np.sin(u_ * np.pi * .8)[None]
        Pt = r0[:, None] + n0[:, None] * (u_[None, :, None] * cp_[:, None, None]) + t1[:, None] * (ra_ * np.cos(g_))[..., None] + t2[:, None] * (ra_ * np.sin(g_))[..., None]
    na_cabeca(curvas('cabelo', mundo(Pt), 0.000050, mat=mat_fio('cabelo', cb.get('melanina', 0.76), cb.get('ruivo', 0.24), 0.32, 0.42, 0.40))); diz('cabelo', len(Pt))
    # ---- pelos presos na pele: cada raiz guarda o triângulo e o fio gira junto com ele (sobrancelha, cílios, penugem)
    cz = B[tri].mean(1); rosto = tri[(cz[:, 2] > olho_w[2] - 0.17) & (cz[:, 1] < Ch[2] * -.1 + 0.02)]; ce = B[rosto].mean(1)
    def prende(Pw):
        I, W3 = np.zeros((len(Pw), 3), int), np.zeros((len(Pw), 3)); bv = BVHTree.FromPolygons([Vector(x) for x in B], [tuple(int(j) for j in t) for t in rosto])
        for n, p in enumerate(Pw):
            lo, _, q, _ = bv.find_nearest(Vector(p)); a, b_, c = B[rosto[q]]; v0, v1, v2 = b_ - a, c - a, np.array(lo) - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; den = d00 * d11 - d01 * d01 + 1e-18; v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den; I[n] = rosto[q]; W3[n] = 1 - v - w, v, w
        return I, W3
    def normal(I): a, b_, c = B[I[:, 0]], B[I[:, 1]], B[I[:, 2]]; n = np.cross(b_ - a, c - a); return n / np.linalg.norm(n, axis=1)[:, None]
    PRESOS = {}
    def guarda(nome, I, W3, P0, raio, mat, ponta): na_cabeca(curvas(nome, P0, raio, ponta, mat=mat)); PRESOS[nome] = (I, W3, P0)
    # sobrancelha: raízes medidas na foto de referência
    z = np.load(os.path.join(AQUI, 'fichas', FICHA['pelos'])); I, W3 = z['i'], z['w'].astype(float); p_ = (B[I] * W3[..., None]).sum(1); esc = []
    for sg_ in (1, -1):                                                                # a foto diz ONDE há pelo; o perfil diz QUANTO (sem borrão na ponta)
        q = np.where(p_[:, 0] * sg_ > 0)[0]; x_ = np.abs(p_[q, 0]); a_, b_ = np.percentile(x_, [1, 96]); t_ = (x_ - a_) / (b_ - a_); q, t_ = q[(t_ > 0) & (t_ < 1)], t_[(t_ > 0) & (t_ < 1)]; hist = np.histogram(t_, 14, (0, 1))[0].astype(float); dens = np.interp(t_, (np.arange(14) + 0.5) / 14, hist); perfil = np.interp(t_, [0, 0.10, 0.30, 0.70, 0.90, 1], [0.25, 0.8, 1, 0.9, 0.5, 0.15]); w = perfil / np.maximum(dens, 3); esc.append(rng.choice(q, int(arg('sobrancelha', 1150)), p=w / w.sum()))
    q = np.concatenate(esc); I, W3 = I[q], W3[q]; W3 = np.clip(W3 + rng.normal(0, 0.10, W3.shape), 0, None); W3 /= W3.sum(1)[:, None]; p_ = (B[I] * W3[..., None]).sum(1); n_ = normal(I); lado = np.sign(p_[:, 0]); xr = np.zeros(len(p_))
    for sg_ in (1, -1): m_ = lado == sg_; x_ = np.abs(p_[m_, 0]); a_, b_ = np.percentile(x_, [1, 99]); xr[m_] = np.clip((x_ - a_) / (b_ - a_), 0, 1)
    zc = np.array([np.median(p_[(np.abs(xr - x) < 0.08) & (lado == l_)][:, 2]) for x, l_ in zip(xr, lado)]); di = np.stack([lado * (0.22 + 0.78 * xr), 0 * xr, (1 - xr) * 0.90 - 0.16 - (p_[:, 2] - zc) * 110 * (0.30 + 0.2 * xr)], 1) + rng.normal(0, 0.15, (len(p_), 3)); di -= n_ * (di * n_).sum(1)[:, None]; di /= np.linalg.norm(di, axis=1)[:, None]
    cs_ = rng.uniform(0.0055, 0.0098, len(p_)) * (1 - 0.25 * xr); u_ = np.linspace(0, 1, 6); guarda('sobrancelha', I, W3, p_[:, None] - n_[:, None] * 0.0006 + di[:, None] * (u_[None, :, None] * cs_[:, None, None]) + n_[:, None] * (np.sin(u_ * 2.6)[None, :, None] * 0.0013), 0.000034, mat_fio('sobrancelha', 0.64, 0.32), 0.10)
    # contorno real da abertura do olho (raios de frente): dele saem os cílios e a mucosa, que fecha o vão entre a pálpebra e o globo
    bvp = BVHTree.FromPolygons([Vector(x) for x in B], [tuple(int(j) for j in t) for t in rosto]); Pc, Rz_, MU = [], [], []
    for nome in ('olhoE', 'olhoD'):
        c, r = CO[nome]; lado_ = 1 if c[0] > 0 else -1; frente_y = c[1] - r - 0.02
        def tapa(x, z): h = bvp.ray_cast(Vector((x, frente_y, z)), Vector((0, 1, 0)), 0.06); return h[0] if h[0] and h[0].y < c[1] + 0.004 else None
        abre = [(x, z) for x in np.linspace(c[0] - 1.4 * r, c[0] + 1.4 * r, 57) for z in np.linspace(c[2] - 0.8 * r, c[2] + 0.8 * r, 33) if tapa(x, z) is None]; ce_ = np.array(abre); ce_ = ce_[np.linalg.norm(ce_ - [c[0], c[2]], axis=1) < 1.5 * r]; cx, cz_ = ce_.mean(0); borda_ = []
        for th in np.linspace(0, 2 * np.pi, 120, endpoint=False):
            dx_, dz_ = math.cos(th) * lado_, math.sin(th); a_, b_ = 0.0, 1.9 * r                       # th = 0 aponta para o canto de fora
            for t_ in np.linspace(0.0005, 1.9 * r, 90):
                if tapa(cx + dx_ * t_, cz_ + dz_ * t_) is not None: b_ = t_; break
                a_ = t_
            for _ in range(12): m_ = (a_ + b_) / 2; a_, b_ = (a_, m_) if tapa(cx + dx_ * m_, cz_ + dz_ * m_) is not None else (m_, b_)
            h = tapa(cx + dx_ * b_, cz_ + dz_ * b_); borda_.append(np.array(h) if h is not None else np.array([cx + dx_ * b_, c[1] - r * 0.5, cz_ + dz_ * b_]))
        L_ = np.array(borda_); L_ = sum(np.roll(L_, k_, 0) * w for k_, w in ((-1, .25), (0, .5), (1, .25))); MU.append((nome, L_, np.array([cx, 0, cz_]), c, r)); esq_ = np.linalg.norm(L_ - np.roll(L_, 1, 0), axis=1); diz('abertura', nome, 'mm', np.round((L_.max(0) - L_.min(0))[[0, 2]] * 1000, 1), 'folga do canto de fora', round(float((np.linalg.norm(L_[0] - c) - r) * 1000), 1))
        for baixo, (t0, t1, n_c) in enumerate(((0.10, 2.70, 250), (-0.25, -2.55, 100))):
            th = np.linspace(t0, t1, 80); idx_ = (th / (2 * np.pi) * 120) % 120; i0_ = idx_.astype(int); f_ = (idx_ - i0_)[:, None]; cur = L_[i0_] * (1 - f_) + L_[(i0_ + 1) % 120] * f_; ac = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(cur, axis=0), axis=1))]); ac /= ac[-1]
            t_ = np.sort(rng.random(n_c)); t_ = t_ + 0.35 * (np.round(t_ * n_c / 3.2) / (n_c / 3.2) - t_); b_ = np.stack([np.interp(t_, ac, cur[:, k_]) for k_ in range(3)], 1); longe_ = b_ - [cx, 0, cz_]; longe_[:, 1] = 0; longe_ /= np.linalg.norm(longe_, axis=1)[:, None]; fora_ = b_ - c; fora_ /= np.linalg.norm(fora_, axis=1)[:, None]
            dc = np.array([0, -0.85, 0]) + longe_ * (0.30 if baixo else 0.22) + fora_ * 0.20 + rng.normal(0, 0.055, (n_c, 3)); dc[:, 0] += lado_ * 0.30 * (1 - t_); dc /= np.linalg.norm(dc, axis=1)[:, None]; cc = (0.0040 + 0.0034 * np.sin(np.pi * np.clip(0.95 - 0.75 * t_, 0, 1))) * rng.uniform(0.7, 1.1, n_c) * (0.50 if baixo else 1) * np.clip((1.05 - t_) / 0.25, 0.45, 1) * np.clip(t_ / 0.06 + 0.4, 0, 1); u_ = np.linspace(0, 1, 8)
            Pc.append(b_[:, None] - fora_[:, None] * 0.0002 + dc[:, None] * (u_[None, :, None] * cc[:, None, None]) + (longe_ * [1, 0, 1] + np.array([0, 0, -0.25 if baixo else 0.45]))[:, None] * ((u_ ** 2 * 0.55 - u_ * 0.06)[None, :, None] * cc[:, None, None])); Rz_.append(b_)
    I, W3 = prende(np.concatenate(Rz_)); guarda('cilio', I, W3, np.concatenate(Pc), 0.000046, mat_fio('cilio', 0.97, 0.1), 0.08)
    VM, FM, KM = [], [], []                                                            # mucosa: três anéis (dentro da pálpebra, borda, globo)
    for nome, L_, ce_, c, r in MU:
        lg = L_ - ce_; lg[:, 1] = 0; lg /= np.linalg.norm(lg, axis=1)[:, None]; b0 = len(VM) * 0 + sum(len(v) for v in VM); r0, r1 = L_ + lg * 0.0010 + np.array([0, 0.0010, 0]), L_ + np.array([0, 0.0004, 0]); d2 = L_ - c; d2 /= np.linalg.norm(d2, axis=1)[:, None]; r2 = c + d2 * r * 1.002; VM += [r0, r1, r2]; n_ = len(L_); medial = np.clip((ce_[0] * 0 + 1 - np.linalg.norm(L_ - L_[n_ // 2], axis=1) / 0.006), 0, 1); KM += [np.ones(n_), 0.75 + 0.25 * medial, 0.12 + 0.75 * medial]
        for k_ in range(2): FM += [(b0 + k_ * n_ + i, b0 + k_ * n_ + (i + 1) % n_, b0 + (k_ + 1) * n_ + (i + 1) % n_, b0 + (k_ + 1) * n_ + i) for i in range(n_)]
    VM = np.concatenate(VM); mm = bpy.data.meshes.new('mucosa'); mm.from_pydata(VM.tolist(), [], FM); [setattr(p, 'use_smooth', True) for p in mm.polygons]; atributo(mm, 'rosado', np.concatenate(KM)); mu = na_cabeca(link(bpy.data.objects.new('mucosa', mm))); mu.visible_shadow = False; Lr = np.concatenate([m_[1] for m_ in MU]); Im, Wm = prende(Lr); GM = dict(mucosa_l=Lr.astype(np.float32), mucosa_v=VM.astype(np.float32), mucosa_c=np.array([m_[3] for m_ in MU], np.float32), mucosa_r=np.array([m_[4] for m_ in MU], np.float32)); PRESOS['mucosa'] = (Im, Wm, Lr[:, None])
    m = bpy.data.materials.new('mucosa'); nt, b = nos(m); a_ = nt.nodes.new('ShaderNodeAttribute'); a_.attribute_name = 'rosado'; cr = nt.nodes.new('ShaderNodeMix'); cr.data_type = 'RGBA'; cr.inputs[6].default_value = (0.74, 0.62, 0.57, 1); cr.inputs[7].default_value = (0.66, 0.29, 0.24, 1); nt.links.new(a_.outputs['Fac'], cr.inputs['Factor']); nt.links.new(cr.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.12; b.inputs['Subsurface Weight'].default_value = 0.6; b.inputs['Subsurface Scale'].default_value = 0.0015; mm.materials.append(m)
    # penugem: só aparece na contraluz, mas é o que tira a cara de plástico
    q = (V - OM) / kk; ax_ = np.abs(q[:, 0]); bom = (q[:, 1] < 0.5) & (q[:, 1] > -1.5) & (q[:, 2] > -1.0) & ~((ax_ < 0.30) & (np.abs(q[:, 1] + 0.72) < 0.13)) & ~((np.abs(ax_ - 0.28) < 0.22) & (np.abs(q[:, 1]) < 0.16)); fp = rosto[bom[rosto].all(1)]; a_, b_, c_ = B[fp[:, 0]], B[fp[:, 1]], B[fp[:, 2]]; ar = np.linalg.norm(np.cross(b_ - a_, c_ - a_), axis=1); NP = int(arg('penugem', 24000)); t_ = rng.choice(len(fp), NP, p=ar / ar.sum()); W3 = rng.dirichlet((1, 1, 1), NP); I = fp[t_]; p_ = (B[I] * W3[..., None]).sum(1); n_ = normal(I)
    di = np.array([0, 0, -1.0]) + rng.normal(0, 0.35, p_.shape); di -= n_ * (di * n_).sum(1)[:, None]; di /= np.linalg.norm(di, axis=1)[:, None]; cs_ = rng.uniform(0.0010, 0.0026, NP); u_ = np.linspace(0, 1, 4); guarda('penugem', I, W3, p_[:, None] + di[:, None] * (u_[None, :, None] * cs_[:, None, None]) + n_[:, None] * (np.sin(u_ * 1.6)[None, :, None] * cs_[:, None, None] * 0.45), 0.0000065, mat_fio('penugem', 0.12, 0.4, 0.4), 0.1); diz('pelos presos', {k: len(v[0]) for k, v in PRESOS.items()})
    # deslocamentos das expressões só nos vértices usados
    us = np.unique(np.concatenate([v[0].ravel() for v in PRESOS.values()])); mp = np.full(len(B), -1); mp[us] = np.arange(len(us)); f_ = escalar_cabeca(corpo(D, {k_: v for k_, v in FICHA['corpo'].items() if k_ != 'cabeca'})[0], gr, FICHA['corpo'].get('cabeca', 1))[1]; zd = np.load(os.path.join(AQUI, 'fichas', FICHA['dias'])); nomes = [k_.name for k_ in cp.data.shape_keys.key_blocks][1:]; DE = np.zeros((len(nomes), len(us), 3), np.float32)
    for n, e in enumerate(nomes):
        X = np.zeros_like(V)
        if e + '_i' in zd: X[zd[e + '_i']] = zd[e + '_d']
        else: i_, d_ = ler_alvo(os.path.join(D, f'targets/expression/units/caucasian/{e}.target.gz')); X[i_] = d_
        DE[n] = base(X * f_[:, None])[us]
    GUARDA.update(GM); GUARDA.update(B=B[us].astype(np.float32), DE=DE, nomes=np.array(nomes), olho=olho_w, kk=kk)
    for n, (I, W3, P0) in PRESOS.items(): GUARDA.update({n + '_i': mp[I].astype(np.int32), n + '_w': W3.astype(np.float32), n + '_p': P0.astype(np.float32)})
    # ---- pele: posição de repouso (textura não escorrega), sangue (nariz, bochechas, orelhas, dedos) e couro cabeludo
    rest = co_de(cp.data) @ np.array(cp.matrix_world)[:3, :3].T + np.array(cp.matrix_world)[:3, 3]; ob_ = np.stack([rest[:, 0], rest[:, 2] + zmin, -rest[:, 1]], 1) * 10
    q = (ob_ - OM) / kk; g = lambda c, r: np.exp(-(((q - np.array(c)) / np.array(r)) ** 2).sum(1)); q2 = q.copy(); q2[:, 0] = np.abs(q[:, 0]); g2 = lambda c, r: np.exp(-(((q2 - np.array(c)) / np.array(r)) ** 2).sum(1)); tem_ref = bool(FICHA['pele'].get('ref')); fr_ = 0.4 if tem_ref else 1      # a pele da foto já traz o corado
    sang = fr_ * (0.45 * g2((0.42, -0.42, 0.0), (0.24, 0.20, 0.45)) + 0.32 * g((0, -0.42, 0.30), (0.14, 0.12, 0.2)) + 0.35 * g((0, -1.02, 0.1), (0.18, 0.12, 0.3)) + 0.35 * g2((0.31, -0.13, 0.0), (0.20, 0.06, 0.3))) + 0.45 * np.clip(1 - np.min([np.linalg.norm(ob_ - o, axis=1) for o in oe], 0) / (0.32 * kk), 0, 1)
    maos = [np.array(arm.matrix_world @ arm.data.bones[f'{d}_02_{l}'].head_local) for l in 'lr' for d in ('index', 'middle', 'ring', 'pinky')]; sang += 0.5 * np.clip(1 - np.min([np.linalg.norm(rest - m, axis=1) for m in maos], 0) / 0.02, 0, 1); atributo(cp.data, 'sangue', np.clip(sang, 0, 1)); atributo(cp.data, 'rest', rest)
    couro = np.clip(((ob_[:, 1] - OM[1]) / kk - contorno(ob_) - 0.03) / 0.20, 0, 1) * (np.linalg.norm(ob_ - Ch, axis=1) < 1.6 * kk) * np.clip((np.min([np.linalg.norm(ob_ - o, axis=1) for o in oe], 0) - 0.30 * kk) / 0.1, 0, 1); atributo(cp.data, 'couro', couro); cp['cansaco'] = 0.0; cp['oleo'] = 0.0
    for o, n in ((cp, 2), (calca, 1), (O['sapatos'], 1), (O['dentes'], 1)): s = o.modifiers.new('sub', 'SUBSURF'); s.levels = 0; s.render_levels = n
    for n in ('sobrancelhas', 'cilios'): bpy.data.objects.remove(O[n])
    for o in cena.objects:
        if o.type == 'MESH': [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    materiais(cp, camisa, FICHA, TX, cg, GUARDA['peito']); np.savez_compressed(os.path.splitext(os.path.abspath(arg('saida')))[0] + '.npz', **GUARDA)
    for im in list(bpy.data.images):
        if im.users == 0: bpy.data.images.remove(im)
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(arg('saida')), compress=True); diz('MONTADO', arg('saida'), round(os.path.getsize(arg('saida')) / 1e6, 1), 'MB')

def materiais(cp, camisa, FICHA, TX, cg, peito):
    def ferram(nt):
        lk = nt.links.new
        def no(t, **kw): n = nt.nodes.new(t); [setattr(n, k, v) for k, v in kw.items()]; return n
        def mt(op, a, b_=0.0, c_=None):
            n = no('ShaderNodeMath', operation=op)
            for i, v in enumerate((a, b_, c_)):
                if v is None: continue
                lk(v, n.inputs[i]) if not isinstance(v, (int, float)) else setattr(n.inputs[i], 'default_value', v)
            return n.outputs[0]
        def fx(s_, a, b_, c, d, tipo='LINEAR'): n = no('ShaderNodeMapRange', interpolation_type=tipo); [setattr(n.inputs[k], 'default_value', v) for k, v in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b_, c, d))]; lk(s_, n.inputs['Value']); return n.outputs[0]
        def at(nome, tipo='GEOMETRY', saida='Fac'): return no('ShaderNodeAttribute', attribute_type=tipo, attribute_name=nome).outputs[saida]
        def mist(a, b_, f, modo='MIX'):
            n = no('ShaderNodeMix', data_type='RGBA', blend_type=modo); lk(f, n.inputs['Factor']) if not isinstance(f, (int, float)) else setattr(n.inputs['Factor'], 'default_value', f)
            for i, v in ((6, a), (7, b_)): lk(v, n.inputs[i]) if not isinstance(v, tuple) else setattr(n.inputs[i], 'default_value', (*v, 1))
            return n.outputs[2]
        return lk, no, mt, fx, at, mist
    for m in list(bpy.data.materials):
        if not m.use_nodes or not any(n.type == 'BSDF_PRINCIPLED' for n in m.node_tree.nodes): continue
        n0 = m.name.split('.')[0]; nt, b = nos(m); lk, no, mt, fx, at, mist = ferram(nt)
        if n0 == 'pele':
            b.subsurface_method = 'RANDOM_WALK_SKIN'; b.inputs['Subsurface Weight'].default_value = 1; b.inputs['Subsurface Radius'].default_value = (1, 0.30, 0.16); b.inputs['Subsurface Scale'].default_value = 0.0030; b.inputs['Specular IOR Level'].default_value = 0.40
            r_ = at('rest', saida='Vector'); sg = at('sangue'); ori = b.inputs['Base Color'].links[0].from_socket; tin = ori.node; can = at('cansaco', 'OBJECT'); oleo = at('oleo', 'OBJECT')
            for q, lim in ((6, 0.0), (7, 1.0)):                                   # 0 = descansado, 1 = cansado (dia 6), 2 = exausto e pálido (dia 7)
                c_ = os.path.join(TX, f'pele_ref_{q}.png')
                if os.path.exists(c_): t2 = no('ShaderNodeTexImage'); t2.image = bpy.data.images.load(c_); [lk(l.from_socket, t2.inputs[0]) for l in tin.inputs[0].links]; ori = mist(ori, t2.outputs[0], fx(can, lim, lim + 1, 0, 1))
            def rd(esc, det=5, r=0.55): n = no('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = esc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = r; lk(r_, n.inputs['Vector']); return n.outputs['Fac']
            tinge = lambda o, cor, f: mist(o, cor, f, 'MULTIPLY')
            o = tinge(ori, (1.0, 0.62, 0.55), mt('MULTIPLY', sg, fx(rd(60), 0.3, 0.7, 0.45, 1.0))); o = tinge(o, (1.0, 0.90, 0.86), fx(rd(45), 0.45, 0.7, 0, 0.5)); o = tinge(o, (0.92, 0.86, 0.81), fx(rd(420, 6), 0.48, 0.75, 0, 0.6)); o = tinge(o, (0.74, 0.52, 0.40), fx(rd(300, 2), 0.71, 0.79, 0, 0.30)); o = tinge(o, (0.42, 0.33, 0.28), mt('MULTIPLY', at('couro'), 0.85)); lk(o, b.inputs['Base Color'])
            lk(mt('SUBTRACT', fx(rd(260), 0.3, 0.7, 0.36, 0.54), mt('MULTIPLY', oleo, 0.13)), b.inputs['Roughness']); vo = no('ShaderNodeTexVoronoi', feature='SMOOTH_F1'); vo.inputs['Scale'].default_value = 1500; vo.inputs['Smoothness'].default_value = 0.4; lk(r_, vo.inputs['Vector']); poro = fx(vo.outputs['Distance'], 0.0, 0.55, 0.0, 1.0)
            h = mt('ADD', mt('MULTIPLY', poro, 0.55), mt('MULTIPLY', rd(900, 8, 0.65), 0.9)); h = mt('ADD', h, mt('MULTIPLY', rd(230, 4), 1.1)); bp = no('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.55; bp.inputs['Distance'].default_value = 0.00055; lk(h, bp.inputs['Height']); lk(bp.outputs[0], b.inputs['Normal']); lk(mt('ADD', 0.05, mt('MULTIPLY', oleo, 0.20)), b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value = 0.24
        elif n0 == 'roupa':                                                        # jeans: trama diagonal fina
            b.inputs['Roughness'].default_value = 0.92; b.inputs['Specular IOR Level'].default_value = 0.2; b.inputs['Sheen Weight'].default_value = 0.08; tc = no('ShaderNodeTexCoord'); w = no('ShaderNodeTexWave', bands_direction='DIAGONAL'); w.inputs['Scale'].default_value = 420; w.inputs['Distortion'].default_value = 1.2; lk(tc.outputs['UV'], w.inputs['Vector']); bp = no('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.45; bp.inputs['Distance'].default_value = 0.0005; lk(w.outputs['Fac'], bp.inputs['Height']); lk(bp.outputs[0], b.inputs['Normal'])
        elif n0 == 'dentes': b.inputs['Base Color'].default_value = (0.80, 0.755, 0.66, 1); b.inputs['Subsurface Weight'].default_value = 0.5; b.inputs['Subsurface Scale'].default_value = 0.0018; b.inputs['Roughness'].default_value = 0.16
        elif n0 == 'sapatos': b.inputs['Roughness'].default_value = 0.6
    # ---- camiseta: malha de algodão, gola canelada mais grossa, pesponto duplo nas barras, emendas afundadas, estampa em alta
    m = bpy.data.materials.new('camiseta'); nt, b = nos(m); lk, no, mt, fx, at, mist = ferram(nt); r_ = at('rest', saida='Vector'); gd, bd, cd = at('gola_d'), at('barra_d'), at('costura_d')
    def rd(esc, det=4): n = no('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = esc; n.inputs['Detail'].default_value = det; lk(r_, n.inputs['Vector']); return n.outputs['Fac']
    sp = no('ShaderNodeSeparateXYZ'); lk(r_, sp.inputs[0]); ang = mt('ARCTAN2', mt('SUBTRACT', sp.outputs[0], float(cg[0])), mt('SUBTRACT', float(cg[1]), sp.outputs[1])); cor = tuple(FICHA['roupa'].get('cor_tecido', (0.46, 0.022, 0.024)))
    dentro = fx(gd, 0.0182, 0.0172, 0, 1); canal = mt('MULTIPLY', mt('SINE', mt('MULTIPLY', ang, 230.0)), 0.00028); tc = no('ShaderNodeTexCoord'); w = [no('ShaderNodeTexWave', bands_direction=x) for x in 'XZ']; [(setattr(q.inputs['Scale'], 'default_value', e), setattr(q.inputs['Distortion'], 'default_value', 0.5), lk(r_, q.inputs['Vector'])) for q, e in zip(w, (300, 230))]; malha = mt('MULTIPLY', mt('ADD', w[0].outputs['Fac'], mt('MULTIPLY', w[1].outputs['Fac'], 0.6)), 0.00016)
    h = mt('ADD', mt('MULTIPLY', malha, mt('SUBTRACT', 1.0, dentro)), mt('MULTIPLY', dentro, mt('ADD', 0.0010, canal))); dn = no('ShaderNodeTexWave', bands_direction='DIAGONAL'); dn.inputs['Scale'].default_value = 105; lk(r_, dn.inputs['Vector']); ponto = fx(dn.outputs['Fac'], 0.25, 0.40, 0, 1)
    def linha(d, x0, larg): return mt('EXPONENT', mt('MULTIPLY', mt('POWER', mt('DIVIDE', mt('SUBTRACT', d, x0), larg), 2.0), -1.0))
    fio = mt('MAXIMUM', mt('MAXIMUM', linha(bd, 0.0165, 0.00055), linha(bd, 0.0200, 0.00055)), linha(gd, 0.0205, 0.00055)); vale = mt('MAXIMUM', mt('MAXIMUM', linha(bd, 0.0165, 0.0016), linha(bd, 0.0200, 0.0016)), linha(gd, 0.0200, 0.0016)); em = linha(cd, 0.0, 0.0013)
    h = mt('ADD', h, mt('MULTIPLY', vale, -0.00045)); h = mt('ADD', h, mt('MULTIPLY', mt('MULTIPLY', fio, ponto), 0.00055)); h = mt('ADD', h, mt('MULTIPLY', em, -0.0007)); h = mt('ADD', h, mt('MULTIPLY', rd(55, 5), 0.0009))
    c = mist(cor, tuple(x * 0.80 for x in cor), fx(rd(9), 0.35, 0.7, 0, 0.45)); c = mist(c, tuple(min(1, x * 1.18 + 0.01) for x in cor), fx(rd(700, 2), 0.5, 0.8, 0, 0.35)); c = mist(c, tuple(x * 0.55 for x in cor), mt('MULTIPLY', mt('MAXIMUM', em, mt('MULTIPLY', vale, 0.5)), 0.7))
    e_ = FICHA['roupa'].get('estampa'); ce = os.path.join(TX, 'estampa.png')
    if e_ and os.path.exists(ce):
        L_ = float(e_.get('largura', 0.150)); cx = no('ShaderNodeCombineXYZ'); lk(mt('ADD', mt('DIVIDE', sp.outputs[0], L_), 0.5), cx.inputs[0]); lk(mt('ADD', mt('DIVIDE', mt('SUBTRACT', sp.outputs[2], float(peito[1])), L_ * 0.4), 0.5), cx.inputs[1]); ti = no('ShaderNodeTexImage', extension='CLIP'); ti.image = bpy.data.images.load(ce); ti.image.colorspace_settings.name = 'Non-Color'; lk(cx.outputs[0], ti.inputs[0]); al = mt('MULTIPLY', mt('MULTIPLY', ti.outputs[0], fx(sp.outputs[1], float(cg[1]) - 0.02, float(cg[1]) - 0.021, 0, 1)), fx(rd(900, 3), 0.25, 0.40, 0.80, 1.0)); c = mist(c, (0.86, 0.83, 0.79), al); h = mt('ADD', h, mt('MULTIPLY', al, 0.00018)); lk(fx(al, 0, 1, 0.92, 0.62), b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = 0.92
    lk(c, b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value = 0.22; b.inputs['Sheen Weight'].default_value = 0.16; b.inputs['Sheen Roughness'].default_value = 0.4; b.inputs['Sheen Tint'].default_value = (1, 0.55, 0.5, 1); bp = no('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = 1; lk(h, bp.inputs['Height']); lk(bp.outputs[0], b.inputs['Normal']); camisa.data.materials.clear(); camisa.data.materials.append(m)

if __name__ == '__main__' and arg('saida') and arg('glb'): montar()
