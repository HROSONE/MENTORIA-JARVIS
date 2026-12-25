"""PARTE 1: acordar no hospital (a1 a a10) e o grito sem voz (b1)"""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, atuar
from poses import *
from cenas_dia1 import chaves
from cenas_hospital import hospital, pijama, recostado, acesso, leito, glb, LEITO, BOLSA, ACESSO, TOPO, TX, PX0, PX1, JX0, JX1, JZ0, JZ1
from cenas_cidade import qs, chave, voo
from cenas_mercado import caras, suave
D = bpy.data; V = lambda *a: Vector(a); curva = atuar.curva
def po(nome, x0, x1, y0, y1, z, n, tam=(.0006, .0026), semente=3, eixo='z'):
    """grãozinhos de poeira espalhados numa superfície; com a luz rasante cada um faz a sua sombra"""
    r = np.random.default_rng(semente); a = r.uniform(x0, x1, n); b = r.uniform(y0, y1, n); t = r.uniform(*tam, n) * (1 + 2.5 * (r.random(n) < .03)); g = r.uniform(0, 6.28, n); h = r.uniform(.2, .9, n) * t
    u, w = np.cos(g) * t, np.sin(g) * t; o = np.zeros(n); P = [np.stack(p, 1) for p in ((a - u, b - w, o), (a + w * .6, b - u * .6, h), (a + u, b + w, o + h * .4), (a - w * .6, b + u * .6, h * .8))]; Q = np.stack(P, 1).reshape(-1, 3)
    if eixo == 'x': Q = np.stack([Q[:, 2] + z, Q[:, 0], Q[:, 1]], 1)
    else: Q[:, 2] += z
    me = D.meshes.new(nome); me.from_pydata(Q.tolist(), [], (np.arange(n * 4).reshape(-1, 4)).tolist()); return q.obj(nome, me, K.cor('poeira_g' if eixo == 'z' else 'poeira_t', (196, 186, 168) if eixo == 'z' else (150, 142, 128), .95))
def fiapos(x0, x1, y0, y1, n, semente=5):
    """novelos de pó no chão"""
    r = random.Random(semente); m = K.cor('fiapo', (170, 162, 148), .98)
    for i in range(n):
        x, y, s = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(.006, .017)
        for k in range(7): a = r.uniform(0, 6.3); P = [(x + s * math.cos(a + t * 1.4) * (.4 + t * .5) + r.uniform(-.002, .002), y + s * math.sin(a + t * 1.4) * (.4 + t * .5), .002 + s * .5 * math.sin(t * 1.5) * r.random()) for t in np.linspace(0, 2.2, 7)]; q.tubo('fiapo', P, .00035, m, 4)
def rosto(A, L, pose, t):
    """centro entre os olhos e os eixos do rosto (frente, esquerda dele, cima) no segundo t"""
    o = olhos(A, L, pose, t); i = A.ix['head']; R = A.M[i][:3, :3] @ np.linalg.inv(A.R0[i][:3, :3]); return V(*o), V(*(R @ L.F)), V(*(R @ L.E)), V(*(R @ Z))
def deitado(cache, nome, N, pose, expo=.35, hora='tarde', **k):
    s = hospital(hora, **k); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = expo; L = LEITO; A = E.ator((*L.pos, 0), L.giro); pijama(); A.gravar(0, N - 1, lambda t: pose(A, L, t)); A.estado(0, .45, .1); return s, A, L
def fecha(A, cache, nome, pose, L, N):
    leito(A, cache, nome); acesso(A, lambda A, t: pose(A, L, t), N)
@E.cena('a1', qs('a1'))
def a1(cache):
    """acorda: primeiro o que ele vê (teto e janela, as pálpebras entram na edição), depois o macro dos olhos"""
    N = qs('a1'); T = N / 24; c1 = 58; E.CORTES.append(c1); pose = lambda A, L, t: recostado(A, L, t, 0, baixa=-4, vira=curva(t, [(0, 0), (3.2, 0), (4.0, 7)])); s, A, L = deitado(cache, 'a1', N, pose, .35)
    chaves(A, 'pisca', [(0, .1), (2.35, .55), (2.6, .30), (2.95, .10), (3.12, .1), (3.2, .9), (3.32, .08), (T, .10)]); caras(A, sobe=[(0, 0), (2.4, 0), (3.1, .45)], boca=[(0, .1)])
    for f, a, b in ((0, 0, .1), (76, 0, .1), (86, -.75, .12), (96, .55, .05)): c, F, Es, U = rosto(A, L, lambda A, t: pose(A, L, t), f / 24); A.olhar(f, c + F * 2 + Es * a + U * b)
    fecha(A, cache, 'a1', pose, L, N)
    for f in range(N):
        t = f / 24; c, F, Es, U = rosto(A, L, lambda A, t: pose(A, L, t), t)
        if f < c1: k = f / c1; p = c + F * .16 + U * .06; E.cam(f, p, V(-.95 - .3 * k, .35 + .75 * k, 2.55 - .75 * k), 24, .5 + 2.0 * k, 1.6 + 5 * k, 5 - 5 * k)
        else: k = (f - c1) / (N - c1); o = c + Es * .031 + F * .008; a = c + Es * (.020 - .018 * k) - U * .004 * k; p = a + F * (.34 + .10 * k) + Es * (.08 - .04 * k) - U * .012; E.cam(f, p, a, 74 - 8 * k, (o - p).length, 5.6)
@E.cena('a2', qs('a2'))
def a2(cache):
    """de cima, ele pequeno no meio do quarto cinza; a câmera desce"""
    N = qs('a2'); T = N / 24; pose = lambda A, L, t: recostado(A, L, t, 0, baixa=-2, vira=curva(t, [(0, -14), (1.2, -10), (3, 24)])); s, A, L = deitado(cache, 'a2', N, pose, .22, ventilador=False); po('po', -1.8, .4, -1.6, 1.6, .001, 9000)
    chaves(A, 'pisca', [(0, .1), (1.5, .1), (1.6, 1), (1.72, .1)]); A.olhar(0, V(-1.0, 1.9, 1.5)); A.olhar(28, V(-1.0, 1.9, 1.5)); A.olhar(40, V(-1.5, -2, 1.3)); fecha(A, cache, 'a2', pose, L, N)
    voo(N, [(0, (-1.55, -.55, 2.62)), (T, (-1.15, -.50, 2.10))], [(0, (.70, .10, .55)), (T, (.95, .08, .70))], [(0, 17), (T, 19)], 8)
@E.cena('a3', qs('a3'))
def a3(cache):
    """poeira no chão, na cadeira e na televisão: um corte por palavra"""
    N = qs('a3'); T = N / 24; s = hospital(); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .35; c1, c2 = int(2.15 * 24), int(3.75 * 24); E.CORTES.extend([c1, c2])
    po('po_chao', -.9, .6, -.6, 1.2, .0008, 60000, (.0003, .0011)); fiapos(-.55, .25, -.15, .8, 34); dg = bpy.context.evaluated_depsgraph_get()
    ca = [o for o in D.objects if o.name.startswith('painted_wooden_chair')]; from mathutils.bvhtree import BVHTree
    r = np.random.default_rng(2); Q, F = [], []                                               # pó no assento: cai de cima, por raio
    for x, y in zip(r.uniform(-2.02, -1.48, 15000), r.uniform(.88, 1.42, 15000)):
        ok, p, n, _, o, _ = s.ray_cast(dg, V(x, y, 1.6), V(0, 0, -1))
        if ok and p.z > .30 and n.z > .75: t = r.uniform(.0005, .0019); g = r.uniform(0, 6.28); u, w = math.cos(g) * t, math.sin(g) * t; i = len(Q); Q += [(p.x - u, p.y - w, p.z + .0003), (p.x + w * .6, p.y - u * .6, p.z + t * .7), (p.x + u, p.y + w, p.z + .0005), (p.x - w * .6, p.y + u * .6, p.z + t * .6)]; F.append((i, i + 1, i + 2, i + 3))
    me = D.meshes.new('po_cad'); me.from_pydata(Q, [], F); q.obj('po_cad', me, K.cor('poeira_g', (196, 186, 168), .95)); po('po_tv', -.30, .60, 1.72, 2.24, -2.45 + .1603, 90000, (.0002, .0006), 6, 'x'); print('CADEIRA', [tuple(round(v, 2) for v in o.location) for o in ca], len(F))
    K.luz('luz_tv', 'area', (-1.6, 1.5, 2.1), 9, (.9, .95, 1), (-2.3, .1, 1.98), .5, reflete=False)
    for f in range(N):
        t = f / 24
        if f < c1: k = f / c1; p = V(-.62 + .16 * k, -.28 + .05 * k, .075); a = p + V(.62, .72, -.075)
        elif f < c2: k = (f - c1) / (c2 - c1); p = V(-1.08 - .06 * k, .72 + .03 * k, .78); a = V(-1.74, 1.14, .47)
        else: k = (f - c2) / (N - c2); p = V(-1.25 - .06 * k, .98 - .10 * k, 1.80); a = V(-2.29, .16, 1.97)
        s['expo'] = .35; E.cam(f, p, a, (30, 40, 42)[(f >= c1) + (f >= c2)], (.55, (a - p).length, (a - p).length)[(f >= c1) + (f >= c2)], (2.4, 3.5, 5)[(f >= c1) + (f >= c2)])
@E.cena('a4', qs('a4'))
def a4(cache):
    """o olhar dele segue o tubinho do braço até a bolsa"""
    N = qs('a4'); T = N / 24; pose = lambda A, L, t: recostado(A, L, t, 0, baixa=4, vira=-30); s, A, L = deitado(cache, 'a4', N, pose, .35); A.olhar(0, BOLSA); fecha(A, cache, 'a4', pose, L, N)
    c, F, Es, U = rosto(A, L, lambda A, t: pose(A, L, t), 0); o = c + F * .16 + U * .05; voo(N, [(0, tuple(o)), (T, tuple(o + V(-.03, .10, .04)))], [(0, tuple(ACESSO + V(0, 0, .0))), (.5, tuple(ACESSO)), (1.25, (1.42, .68, .80)), (1.9, (1.62, 1.0, 1.05)), (2.9, tuple(BOLSA - V(0, 0, .13))), (T, tuple(BOLSA - V(0, 0, .13)))], [(0, 32), (1.2, 30), (3.0, 46)], 5)
@E.cena('a5', qs('a5'))
def a5(cache):
    """a bolsa cheia e limpa, contra a janela: a única coisa sem pó do quarto"""
    N = qs('a5'); T = N / 24; s = hospital(); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .40; K.luz('luz_bolsa', 'area', (1.1, .3, 1.9), 5, (.92, .96, 1), tuple(BOLSA - V(0, 0, .1)), .5, reflete=False)
    voo(N, [(0, (1.02, .10, 1.36)), (T, (1.12, .16, 1.42))], [(0, tuple(BOLSA + V(-.035, 0, -.10))), (T, tuple(BOLSA + V(-.03, 0, -.11)))], [(0, 62), (T, 72)], 2.8)
@E.cena('a9', qs('a9'))
def a9(cache):
    """o ventilador parado (casa com a roda da bicicleta) e ele se senta com esforço"""
    N = qs('a9'); T = N / 24; c1 = 26; E.CORTES.append(c1); so = suave([(1.0, 0), (1.5, .22), (2.7, 1), (T, 1)]); pose = lambda A, L, t: recostado(A, L, t, so(t), baixa=curva(t, [(0, 0), (1.3, 14), (2.4, 10), (3.4, 0)]), vira=curva(t, [(0, 0), (2.6, 4), (3.6, 26)]), inclina=curva(t, [(0, 0), (1.8, 7), (2.8, 0)]), resp=1.5)
    s, A, L = deitado(cache, 'a9', N, pose, .35); chaves(A, 'pisca', [(0, .1), (1.2, .2), (1.6, .6), (2.4, .2), (2.9, .1), (3.0, 1), (3.12, .1)]); caras(A, junta=[(0, 0)], boca=[(1.1, .05), (1.8, .22), (2.8, .12)], sobe=[(1.1, .1), (2.8, .5)]); A.olhar(0, V(-2, 0, 1.2)); A.olhar(64, V(-2, 0, 1.4)); A.olhar(76, V(-1.4, -2, 1.3)); fecha(A, cache, 'a9', pose, L, N)
    for f in range(N):
        if f < c1: k = f / c1; p = V(-.85, .02, 1.05 + .06 * k); E.cam(f, p, V(-.85, .03, 2.7), 30, 1.45, 7, 14 * k)
        else: k = (f - c1) / (N - c1); o = V(*olhos(A, L, lambda A, t: pose(A, L, t), f / 24)); p = V(-.28 + .08 * k, -1.02 + .10 * k, 1.22); E.cam(f, p, V(o.x * .4 + 1.35 * .6, o.y * .6, o.z * .5 + .53), 33, (o - p).length, 3.2)
@E.cena('b1', qs('b1'))
def b1(cache):
    """enche o peito e grita: não sai nada; a mão vai para a garganta"""
    N = qs('b1'); T = N / 24; g = suave([(2.3, 0), (2.85, 1), (4.3, 1), (4.8, 0)]); ins = suave([(1.3, 0), (2.3, 1), (3.4, .2), (4.6, 0)]); mao = suave([(4.9, 0), (5.7, 1)])
    def pose(A, L, t):
        r = recostado(A, L, t, 1, baixa=curva(t, [(0, 4), (1.4, 2), (2.3, -10), (2.9, 4), (4.3, 8), (5.2, 14), (T, 10)]) + .8 * g(t) * math.sin(t * 40), vira=curva(t, [(0, 24), (1.2, 26), (2.0, 18), (4.6, 16), (6.4, -4)]), resp=1 + 1.5 * ins(t)); A.gira('spine_03', rot(A._eixos()[0], -5 * ins(t) + 5 * g(t)))
        o = olhos_ja(A, L); mao_alta(A, L, 'r', L_(L, o - Z * .198 + L.F * .045 - L.E * .10), un(L.E * .85 + Z * .45 + L.F * .05), un(-L.F * 1 + L.E * .1), 'mesa', mao(t), .75, 4)
    s, A, L = deitado(cache, 'b1', N, pose, .35); caras(A, boca=[(0, .06), (1.4, .1), (2.2, .30), (2.55, .5), (2.9, 1.0), (4.2, .95), (4.7, .35), (5.4, .12), (T, .10)], sobe=[(0, .3), (2.4, .2), (3, .8), (4.6, .9), (T, .9)]); chaves(A, 'pisca', [(0, .1), (1.0, .1), (1.1, 1), (1.22, .1), (2.6, .15), (3.0, .45), (4.2, .5), (4.6, .1), (5.5, .08), (6.0, .1), (6.1, 1), (6.22, .1)])
    A.olhar(0, V(-1.5, -2.0, 1.3)); A.olhar(110, V(-1.5, -2.0, 1.3)); A.olhar(126, V(-.8, -.8, .8)); A.olhar(146, V(-.8, -.8, .8)); A.olhar(156, V(-2.4, .2, 1.4)); fecha(A, cache, 'b1', pose, L, N)
    for f in range(N): t = f / 24; k = chave([(0, 0), (2.9, 1), (T, .75)], t); o = V(*olhos(A, L, lambda A, t: pose(A, L, t), t)); p = V(-.32 + .42 * k, -.44, 1.36 - .02 * k); E.cam(f, p, V(o.x, o.y + .02, o.z - .13 + .03 * k), 46, (o - p).length, 2.6)
def olhos_ja(A, L): i = A.ix['head']; p0 = np.append(L.o + rot(Z, L.giro) @ np.asarray(A.D['olho'], float), 1.0); return (A.M[i] @ np.linalg.inv(A.R0[i]) @ p0)[:3]
def L_(L, p): d = np.asarray(p, float) - L.o; return (d @ L.F, d @ L.E, d[2])
