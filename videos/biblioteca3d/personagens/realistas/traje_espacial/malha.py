"""Traje espacial do Henrizinho, parte 1: a forma do tecido como soma lisa de cápsulas em volta dos ossos (campo de distância -> malha fechada, sem furo).
uso: python3 malha.py saida.npz        (numpy, scipy e scikit-image). Medidas em metros, z para cima, frente = -y, pose de repouso do davi.glb"""
import sys, numpy as np
from skimage.measure import marching_cubes
OS = dict(ombro=(.150,-.010,1.080), cot=(.301,-.015,.919), pulso=(.402,-.160,.821), quadril=(.086,.0,.745), joe=(.120,-.042,.405), torn=(.158,-.014,.105))
OS = {k: np.array(v) for k, v in OS.items()}; H = .0048
def eixo(P, a, b):
    d = b - a; L = np.linalg.norm(d); d = d / L; s = (P - a) @ d; sc = np.clip(s, 0, L); q = P - a - sc[..., None] * d
    u = np.cross(d, [0, 1, .001]); u /= np.linalg.norm(u); v = np.cross(d, u); return s, L, np.linalg.norm(q, axis=-1), np.arctan2(q @ v, q @ u)
def jan(s, c, w): return np.exp(-((s - c) / w) ** 2)
def ondas(s, ang, sem, f=1.):
    r = np.random.default_rng(sem); o = 0
    for _ in range(5):
        k = r.uniform(95, 210) * f; o = o + r.uniform(.5, 1) * np.sin(k * s + r.uniform(1.2, 3.2) * np.sin(ang + r.uniform(0, 6.3)) + r.uniform(.4, 1.3) * np.sin(2 * ang + r.uniform(0, 6.3)) + r.uniform(0, 6.3))
    return o / 3.2
def gomos(s, c, w, passo=.0215): return np.abs(np.sin(np.pi * (s - c) / passo)) ** .7 * (np.abs(s - c) < w) * np.clip((w - np.abs(s - c)) / .008, 0, 1)
def membro(P, a, b, r0, r1, sem, g0, g1):
    s, L, d, an = eixo(P, a, b); t = np.clip(s / L, 0, 1); r = r0 + (r1 - r0) * t + .006 * np.sin(np.pi * t)
    r = r + .0032 * ondas(s, an, sem) * (.25 + jan(s, .02, .07) + jan(s, L - .02, .07)); return d - r - .0068 * (gomos(s, 0, g0) + gomos(s, L, g1))
def lisa(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def caixa(P, c, h, r): q = np.abs(P - np.array(c)) - np.array(h) + r; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def campo(P):
    Q = P.copy(); Q[..., 0] = np.abs(Q[..., 0]); z = P[..., 2]; an = np.arctan2(P[..., 1], P[..., 0])
    tronco = caixa(P, (0, .004, .985), (.168, .128, .165), .105); tronco = lisa(tronco, caixa(P, (0, .004, 1.115), (.128, .105, .055), .05), .05)
    quad = caixa(P, (0, .0, .785), (.158, .126, .092), .088); d = lisa(tronco, quad, .045)
    d = d - .0030 * ondas(z, an, 7, .8) * (.35 + jan(z, .87, .05) + jan(z, .74, .05))
    braco = lisa(membro(Q, OS['ombro'], OS['cot'], .073, .062, 3, .0, .038), membro(Q, OS['cot'], OS['pulso'], .062, .050, 5, .038, .0), .012)
    perna = lisa(membro(Q, OS['quadril'], OS['joe'], .098, .077, 11, .0, .045), membro(Q, OS['joe'], OS['torn'], .077, .068, 13, .045, .0), .012)
    d = lisa(d, perna, .022); return lisa(d, braco, .026)
def bota(P):
    Q = P.copy(); Q[..., 0] = np.abs(Q[..., 0]); cano = eixo(Q, np.array([.157, -.012, .175]), np.array([.162, -.006, .06])); d = cano[2] - .083
    pe = lisa(caixa(Q, (.163, -.045, .046), (.054, .098, .052), .042), caixa(Q, (.162, -.145, .036), (.056, .070, .042), .038), .03); d = lisa(d, pe, .035)
    z = Q[..., 2]; d = d - .004 * (np.abs(z - .118) < .012) - .005 * (np.abs(z - .172) < .010); return np.maximum(d, .004 - z)
def sola(P):
    Q = P.copy(); Q[..., 0] = np.abs(Q[..., 0]); d = lisa(caixa(Q, (.163, -.045, .0), (.060, .104, .0165), .006), caixa(Q, (.162, -.148, .0), (.062, .076, .0165), .006), .02)
    y = Q[..., 1]; return d + .0055 * ((np.sin(y * 260) > .35) & (Q[..., 2] < -.006))
def malha(f, lo, hi, h=H):
    e = [np.arange(l, u + h, h) for l, u in zip(lo, hi)]; G = np.empty([len(x) for x in e], np.float32)
    for i in range(0, len(e[0]), 24): X, Y, Z = np.meshgrid(e[0][i:i+24], e[1], e[2], indexing='ij'); G[i:i+24] = f(np.stack([X, Y, Z], -1))
    v, t, _, _ = marching_cubes(G, 0., spacing=(h,) * 3); return v + np.array(lo), t[:, ::-1]
def pesos(V):
    """osso -> peso, por distância ao longo dos membros, com passagem suave nas juntas"""
    n = len(V); W = {}; lado = np.where(V[:, 0] > 0, 'l', 'r'); Q = V.copy(); Q[:, 0] = np.abs(Q[:, 0]); z = V[:, 2]
    su = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    sb, Lb, db, _ = eixo(Q, OS['ombro'], OS['cot']); sf, Lf, df, _ = eixo(Q, OS['cot'], OS['pulso']); sc, Lc, dc, _ = eixo(Q, OS['quadril'], OS['joe']); sp, Lp, dp, _ = eixo(Q, OS['joe'], OS['torn'])
    # braço: tudo que está além do plano do ombro e perto do eixo
    tr = np.maximum.reduce([np.abs(V[:, 0]) - .150, np.zeros(n)]); eb = su((sb + .012) / .062) * (np.minimum(db, df) < .115) * (z > .72); ep = su((.760 - z) / .085) * (Q[:, 0] > -.1) * (1 - (eb > .01))
    ae = su((sb - Lb + .034) / .068); ae = np.where(df < db, np.maximum(ae, su((sf + .034) / .068)), ae); pj = su((sc - Lc + .040) / .080); pj = np.where(dp < dc, np.maximum(pj, su((sp + .040) / .080)), pj); to = su((sp - Lp + .02) / .06)
    meio = su((Q[:, 0] - .0) / .03); r = 1 - eb - ep
    def soma(nome, w, m=None):
        w = w if m is None else w * m; W[nome] = W.get(nome, 0) + w
    for l in 'lr':
        m = (lado == l) * 1.; soma('upperarm_' + l, eb * (1 - ae), m); soma('lowerarm_' + l, eb * ae, m); soma('foot_' + l, ep * pj * to, m); soma('calf_' + l, ep * pj * (1 - to), m); soma('thigh_' + l, ep * (1 - pj) * meio, m)
    soma('pelvis', ep * (1 - pj) * (1 - meio))
    N = [('pelvis', .79), ('spine_01', .85), ('spine_02', .91), ('spine_03', 1.02)]
    for i, (o, c) in enumerate(N):
        a = 1. if i == 0 else su((z - N[i-1][1]) / (c - N[i-1][1])); b = 1. if i == 3 else 1 - su((z - c) / (N[i+1][1] - c)); soma(o, np.clip(r, 0, 1) * np.where(z < c, a, b))
    t = sum(W.values()); return {k: (v / t).astype(np.float32) for k, v in W.items()}
if __name__ == '__main__':
    o = {}; v, t = malha(campo, (-.50, -.27, .13), (.50, .22, 1.22)); k = v[:, 2] > .1315; o['tecido_v'], o['tecido_t'] = v, t
    for n, w in pesos(v).items(): o['tecido_w_' + n] = w
    v, t = malha(bota, (-.26, -.26, .0), (.26, .11, .20)); o['bota_v'], o['bota_t'] = v, t; v, t = malha(sola, (-.26, -.26, -.022), (.26, .10, .022)); o['sola_v'], o['sola_t'] = v, t
    print({k: a.shape for k, a in o.items() if k.endswith(('_v', '_t'))}); np.savez_compressed(sys.argv[1], **o)
