"""QUINTO DIA (f1, f4, f5, f8, f9): acorda ótimo... e desaba."""
import bpy, math, os, random, numpy as np
import estudio as E, quarto as q, objetos as ob, cenarios as K
from atuar import curva, un, rot, suave
from captura import mistura
from poses import *
from poses import _D
from cenas_dia1 import CAMA, TOPO, chaves, pano, filma
from cenas_dia1b import sobrancelhas
from cenas_dia1c import noite, piscadas, olhos_agora
from mathutils import Vector, Matrix
D = E.D; V = lambda *a: np.array(a, float)
# ---------------------------------------------------------------- f1: levanta da cama no sol, se espreguiça e abre o sorriso
@E.cena('f1', 211)
def f1(cache):
    N = 211; s = E.abre_quarto(); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = E.luz('manha', cabeceira=0) - .05; q.relogio('98:10'); E.move('cadeira_piv', (2.62, 2.42, 0), 0); E.move('mochila', (2.19, 3.40, 0)); so = K.luz('luz_solf', 'area', (2.92, 1.35, 1.75), 0, (1, .86, .62), (1.45, 3.0, 1.1), .9, 1.0, reflete=False); K.energia(so, [(0, 8), (50, 30), (N, 40)]); L = CAMA; A = E.ator((*L.pos, 0), L.giro); T0 = 1.0
    def pose(A, t):
        k = float(curva(t, [(T0, 0), (T0 + 1.25, 1)])); a = float(curva(t, [(T0 - .25, 0), (T0 + .45, 1), (T0 + 1.35, 0)])); est = float(curva(t, [(5.15, 0), (6.0, 1), (6.9, 1), (7.55, 0)])); dx = .40 * suave(min(1, max(0, (t - T0) / 1.0))); al = .605 + .117 * suave(min(1, max(0, (t - T0 - .35) / .95))); r = corpo(A, L, t, al + .010 * est, frente=9 * (1 - k) + 34 * a + 2 * k - 9 * est, lado=3 * est * math.sin(t * 3), baixa=curva(t, [(0, 24), (T0, 12), (T0 + .5, 20), (2.6, 0), (5.1, 2), (6.0, -26), (6.9, -22), (7.6, 0), (8.8, -2)]), vira=curva(t, [(0, 0), (2.6, -14), (5.1, -20), (7.5, -26), (8.8, -28)]), inclina=curva(t, [(0, 5), (3, 0), (7.6, 0), (8.6, 5)]), desloca=(dx, 0), resp=.9)
        pes_sentado(A, L, frente=.40, abre=.105)
        for l, s in LADOS:
            A.solto(l, abre=20, frente=8, dobra=24, afasta=4); Ms = A.M.copy()
            if k < 1: A.braco(l, L(.215, s * .15, TOPO + .115), L.E * s * .6 - L.F * .55 - Z * .2, un(L.F * .95 - L.E * s * .2 - Z * .2), -Z, pose='mesa', ombro=2); A.M = mistura(A, A.M, Ms, float(curva(t, [(T0 + .25, 0), (T0 + .95, 1)])))
            if est > 0: Mb = A.M.copy(); h = olhos_agora(A, L); A.braco(l, h + L.E * s * (.13 + .02 * math.sin(t * 2)) + Z * (.27 + .02 * s) - L.F * .06, un(L.E * s * 1.0 + L.F * .1), un(Z * .9 + L.E * s * (-.25)), un(L.F * .8 - L.E * s * .3), pose='punho' if s < 0 else 'solta', ombro=26); A.M = mistura(A, Mb, A.M, est)
    A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .85), (.9, .55), (2.6, .18), (5.1, .12), (5.7, .95), (6.8, .9), (7.4, .15), (8.8, .22)], 1.6, 3.6, 4.6); chaves(A, 'dia5', [(0, .7), (3, .35), (8.8, .25)]); chaves(A, 'boca', [(0, .04), (5.3, .08), (6.1, .42), (6.8, .34), (7.5, .06), (8.8, .10)]); chaves(A, 'mouth-corner-puller', [(0, 0), (3.6, .1), (4.7, .45), (5.3, .3), (7.3, .5), (8.1, .85)]); chaves(A, 'bochecha', [(4.4, 0), (5, .2), (7.4, .2), (8.1, .5)]); sobrancelhas(A, [(0, .2), (3, 0)], [(2.4, 0), (4.6, .5), (8.2, .5)]); c1 = Vector((2.62, 1.55, 1.16)); [A.olhar(f, Vector(p)) for f, p in ((0, tuple(L(.5, 0, .2))), (50, (3.1, 1.5, 1.5)), (120, (3.1, 1.5, 1.5)), (180, tuple(c1)), (N - 1, tuple(c1)))]; A.estado(0, .3, .3); pano(A, cache, 'f1', [(o, .004) for o in D.objects if o.name.startswith('cama_')]); H = [Vector(olhos(A, L, pose, f / 24)) for f in range(N)]
    for f in range(N): k = suave(f / (N - 1)); c = Vector((2.36, .30, 1.30)).lerp(c1, k); al = Vector(L(.22, .0, .82)).lerp(H[f] - Vector((0, 0, .06)), .85 * k); E.cam(f, c, al + Vector((0, 0, .16 * float(curva(f / 24, [(5, 0), (6, 1), (6.9, 1), (7.8, 0)])))), 25 + 13 * k - 9 * float(curva(f / 24, [(4.6, 0), (6, 1), (6.9, 1), (7.9, 0)])), (H[f] - c).length, 3.5)
# ---------------------------------------------------------------- f4: pose de vitória; o sorriso congela, a luz esfria, os braços caem
VIT = Lugar((1.70, 1.82), 268)
@E.cena('f4', 132)
def f4(cache):
    N = 132; T = 2.45; s = E.abre_quarto(); s.frame_start, s.frame_end = 0, N - 1; E.luz('dia'); E.luz_anima([(0, 'dia'), (round(T * 24), 'dia'), (round((T + 1.1) * 24), 'frio'), (N, 'frio')]); q.relogio('100:40'); s['expo'] = .1; L = VIT; E.move('cadeira_piv', (2.62, 2.42, 0), 0); K.energia(K.luz('luz_quente', 'area', (.75, .75, 1.95), 30, (1, .84, .60), (1.7, 1.8, 1.1), 1.0, reflete=False), [(0, 30), (round(T * 24), 30), (round((T + .9) * 24), 1.5), (N, 1.0)]); K.energia(K.luz('luz_amb', 'area', (2.7, .6, 2.2), 22, (1, .88, .7), (1.7, 2.4, .8), 1.4, reflete=False), [(0, 22), (round(T * 24), 22), (round((T + 1.0) * 24), 1.5), (N, 1.2)]); K.energia(K.luz('luz_fria', 'area', (.55, 1.0, 1.7), 0, (.52, .72, 1), (1.7, 1.8, 1.1), .9, reflete=False), [(0, 0), (round(T * 24), 0), (round((T + 1.0) * 24), 10), (N, 11)])
    A = E.ator((*L.pos, 0), L.giro)
    def pose(A, t):
        c = float(curva(t, [(T + .35, 0), (4.6, 1), (5.5, 1)])); p = .010 * abs(math.sin(t * 5.2)) * (1 - float(curva(t, [(1.8, 0), (T, 1)]))); r = corpo(A, L, t, .722 + p - .02 * c, frente=-5 + 17 * c, baixa=curva(t, [(0, -9), (T, -9), (4.6, 17), (5.5, 20)]), vira=curva(t, [(0, 5), (1.5, -5), (T, -3), (5, 2)]), inclina=curva(t, [(0, 4), (T, 3), (4.8, 9)]), resp=.8 + .5 * c); pes_em_pe(A, L, abre=.13)
        for l, s in LADOS:
            A.solto(l, abre=17, frente=8, dobra=20, afasta=3); Mb = A.M.copy(); b = .012 * math.sin(t * 10.4) * (1 - float(curva(t, [(1.8, 0), (T, 1)]))); A.braco(l, L(.055, s * .345, 1.215 + b), un(L.E * s + Z * .10), un(Z * .94 - L.E * s * .30), un(L.E * s * -.25 - L.F * .8), pose='punho', ombro=13); q_ = float(curva(t, [(T + .30 + .12 * s, 0), (4.35 + .15 * s, 1)])); A.M = mistura(A, A.M, Mb, q_)
    A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .0), (T, .0), (4.4, .58), (5.5, .66)], 1.3, 3.5, 4.4); chaves(A, 'mouth-corner-puller', [(0, .85), (T + .5, .85), (4.0, .35), (4.8, 0)]); chaves(A, 'bochecha', [(0, .22), (T + .3, .2), (4.2, 0)]); chaves(A, 'boca', [(0, .10), (T + .4, .10), (4.4, .05)]); chaves(A, 'mouth-depression', [(3.8, 0), (4.8, .6)]); chaves(A, 'dia5', [(0, .25), (T, .3), (4.4, 1)]); sobrancelhas(A, [(T, 0), (3.6, .7), (5.5, .8)], [(0, .55), (T, .5), (3.6, .2)]); C = Vector((.42, 1.40, 1.22)); [A.olhar(f, Vector(p)) for f, p in ((0, tuple(C)), (round((T + .7) * 24), tuple(C)), (round((T + 1.2) * 24), (.6, 1.8, .5)), (N - 1, (.7, 1.8, .4)))]; A.estado(0, .4, .4); pano(A, cache, 'f4'); H = [Vector(olhos(A, L, pose, f / 24)) for f in range(N)]
    for f in range(N): k = suave(f / (N - 1)); c = C.lerp(Vector((.70, 1.50, 1.16)), k); E.cam(f, c, H[0].lerp(H[f], .8) + Vector((0, 0, -.045)), 30 + 4 * k, (H[f] - c).length, 2.8)
# ---------------------------------------------------------------- f5: as sombras crescem; uma tem ombros largos e não imita ele
@E.cena('f5', 206)
def f5(cache):
    N = 206; noite(N, '112:00', mesa=0, cabeceira=0, reb=((2.7, 2.6, 2.2), (1.2, .2, 1.2), .8, 1.4, (.62, .76, 1))); D.objects['luz_janela'].data.energy *= .15; L = Lugar((1.42, .30), 176); A = E.ator((*L.pos, 0), L.giro)
    for nome, p0, p1, w, c in (('luz_f1', (2.05, 2.15, .92), (1.98, 1.62, .50), (150, 95), (.74, .85, 1)), ('luz_f2', (.55, 2.1, .7), (.72, 1.5, .40), (26, 14), (1, .72, .52))): l = K.luz(nome, 'ponto', p0, w[0], c, raio=.035, reflete=False); [K.anima(l, f, loc=p) for f, p in ((0, p0), (150, p1), (N, p1))]; K.energia(l, [(0, w[0]), (150, w[1]), (N, w[1])])
    m = K.cor('sombra_vulto', (0, 0, 0), 1); pr = D.objects['presenca']; pr.location = (.62, .42, 0); pr.rotation_euler.z = math.radians(8)
    for o in pr.children: o.hide_viewport = False; o.hide_render = o.name.startswith('pr_olho'); o.type == 'MESH' and (o.data.materials.clear(), o.data.materials.append(m))
    for f, p, g in ((0, (-.9, .55, -.2), 8), (84, (-.85, .55, -.1), 8), (128, (.78, .10, -.02), 10), (168, (.78, .10, 0), 10), (186, (.80, .10, .0), -16), (N, (.81, .10, .0), -18)): pr.location = p; pr.rotation_euler.z = math.radians(g); pr.keyframe_insert('location', frame=f); pr.keyframe_insert('rotation_euler', frame=f)
    pose = lambda A, t: (corpo(A, L, t, .722, frente=curva(t, [(0, 4), (4, 9), (8.6, 12)]), lado=2 * math.sin(t * .8), baixa=curva(t, [(0, 6), (4, 14), (7.0, 12), (7.6, 2), (8.6, 2)]), vira=curva(t, [(0, 4), (3, -6), (6.9, -4), (7.6, 24), (8.6, 26)]), inclina=curva(t, [(0, 3), (5, 8), (8, 2)]), resp=1.1), pes_em_pe(A, L, abre=.10), A.solto('l', abre=15, frente=8, dobra=24), A.braco('r', L(.12 , .10, .86 + .004 * math.sin(t)), -L.E - Z * .6, un(L.E * .9 + Z * .25), un(-L.F), pose='solta', ombro=9))
    A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .42), (5, .5), (7.2, .15), (8.6, .06)], 1.2, 3.5, 5.8); chaves(A, 'dia5', [(0, 1)]); chaves(A, 'mouth-depression', [(0, .6), (6, .7)]); chaves(A, 'boca', [(0, .05), (7.4, .16)]); sobrancelhas(A, [(0, .5), (7.5, .9)], [(7, 0), (7.6, .5)]); [A.olhar(f, Vector(p)) for f, p in ((0, (1.3, 1.6, .7)), (166, (1.3, 1.6, .7)), (182, (.3, -.2, 1.3)), (N - 1, (.3, -.3, 1.35)))]; A.estado(0, .6, .6); pano(A, cache, 'f5'); m_ = Vector(olhos(A, L, pose, 3))
    for f in range(N): k = suave(f / (N - 1)); c = Vector((1.40 - .14 * k, 2.32 - .20 * k, 1.02 + .02 * k)); E.cam(f, c, (1.08 - .08 * k, -.2, 1.10 + .10 * k), 25, (m_ - c).length, 5, 7 * k)
# ---------------------------------------------------------------- f8: o sussurro; ele vira, ninguém; volta para a frente, mas o reflexo continua olhando para trás
JAN = Lugar((2.42, 1.36), 92); F8A, F8B = 124, 157
def pose8(A, L, t, refl=False):
    v = [(0, 0), (4.6, 2), (5.75, 0), (6.35, 56), (7.6, 64), (8.05, 58), (8.6, 4), (10.5, 0)] if not refl else [(0, 0), (4.6, 2), (5.75, 0), (6.35, 56), (7.6, 64), (8.05, 58), (10.5, 58)]
    vi = float(curva(t, v)); corpo(A, L, t, .722, frente=4, lado=0, torce=vi * .25, baixa=curva(t, [(0, 8), (5.75, 5), (6.35, -2), (8.6, 3)]), vira=vi * .75, inclina=curva(t, [(0, 4), (5.6, -3), (6.3, 0)]), resp=float(curva(t, [(5.5, .8), (5.8, .15), (7.6, .15), (8.8, .9)])), vida=.7); pes_em_pe(A, L, abre=.10); [A.solto(l, abre=19, frente=6, dobra=24) for l in 'lr']
def rosto8(A, L):
    piscadas(A, [(0, .42), (5.6, .38), (5.85, .0), (7.6, .0), (8.6, .16), (10.5, .2)], 1.5, 3.4, 8.3); chaves(A, 'dia5', [(0, 1)]); chaves(A, 'boca', [(0, .05), (5.8, .05), (6.3, .22), (8.6, .12)]); sobrancelhas(A, [(0, .4), (6.0, .9)], [(5.6, 0), (5.95, .9), (8.4, .5)]); [A.olhar(f, Vector(p)) for f, p in ((0, tuple(L(1.5, 0, 1.0))), (134, tuple(L(1.5, 0, 1.0))), (141, tuple(L(.5, 1.6, 1.1))), (184, tuple(L(-.2, 1.6, 1.0))), (204, tuple(L(1.5, .1, 1.1))), (251, tuple(L(1.5, .1, 1.1))))]; A.estado(0, .6, .6)
def cam8(f): k = suave((f - F8B) / (251 - F8B)); return Vector((1.12 + .22 * k, 2.36 - .16 * k, 1.34 - .02 * k)), Vector((2.95, 1.30, 1.18)), 30 + 4 * k
def monta8(cache, refl=False):
    N = 252; noite(N, '117:30', mesa=6, cabeceira=3, reb=((1.35, .35, 1.9), (2.4, 1.4, 1.2), 7, .9, (1, .88, .76))); E.move('cadeira_piv', (2.55, 2.62, 0), 0); K.luz('luz_rf', 'area', (3.0, 1.05, 1.9), 1.6, (.60, .74, 1), (2.4, 1.36, 1.1), .5, reflete=False); L = JAN; A = E.ator((*L.pos, 0), L.giro); pose = lambda A, t: pose8(A, L, t, refl); A.gravar(0, N - 1, lambda t: pose(A, t)); rosto8(A, L); pano(A, cache, 'f8r' if refl else 'f8'); return N, L, A, pose
@E.cena('f8', 252)
def f8(cache):
    N, L, A, pose = monta8(cache); H = [Vector(olhos(A, L, pose, f / 24)) for f in range(N)]
    for f in range(N):
        if f < F8A: k = suave(f / (F8A - 1)); c = Vector((1.18 + .10 * k, .62 - .02 * k, 1.24)); E.cam(f, c, (2.52, 1.42, 1.06), 33 + 3 * k, (H[f] - c).length, 3)
        elif f < F8B: k = (f - F8A) / (F8B - F8A); o = V(*H[f]) + L.E * .080 - L.F * .085 - Z * .004; o0 = V(*H[F8A]) + L.E * .080 - L.F * .085 - Z * .004; c = Vector(o0 + L.E * (.30 - .05 * k) - L.F * .07 + Z * .02); E.cam(f, c, Vector(o0 * .7 + o * .3), 52, (Vector(o0) - c).length, 4)
        else: c, a, l = cam8(f); E.cam(f, c, a, l, (Vector((3.0, 1.35, 1.1)) - c).length if f > 205 else (H[f] - c).length, 4.5)
    E.corta(F8A, F8B)
@E.cena('f8r', 252)
def f8r(cache):
    """o reflexo da janela: a mesma sala vista pelo outro lado do vidro, sem a parede da janela; a edição espelha e soma nos vidros"""
    N, L, A, pose = monta8(cache, True); XV = 3.12
    for o in list(D.objects):
        if o.type == 'MESH' and not o.get('viva') and o.name not in ('corpo', 'camiseta', 'calca', 'sapatos', 'colisor') and o.parent is None:
            b = [(o.matrix_world @ Vector(c)).x for c in o.bound_box]
            if min(b) > 2.84 and o.name.split('.')[0] not in ('mira',): o.hide_render = True
    H = [Vector(olhos(A, L, pose, f / 24)) for f in range(N)]
    for f in range(N): c, a, l = cam8(max(f, F8B)); m = lambda v: Vector((2 * XV - v.x, v.y, v.z)); E.cam(f, m(c), m(a), l, (H[f] - m(c)).length, 8)
# ---------------------------------------------------------------- f9: "você também ouviu, né?"
@E.cena('f9', 30)
def f9(cache):
    N = 30; noite(N, '117:31', mesa=9, cabeceira=3, reb=((.7, 1.3, 1.7), (1.8, 1.9, 1.2), 7, .8, (1, .88, .76))); L = Lugar((1.72, 1.86), 264); A = E.ator((*L.pos, 0), L.giro); pose = lambda A, t: (corpo(A, L, t, .722, frente=5, baixa=2, vira=2, inclina=curva(t, [(0, 0), (1.2, 5)]), resp=.5), pes_em_pe(A, L), [A.solto(l) for l in 'lr']); A.gravar(0, N - 1, lambda t: pose(A, t)); C = Vector((.72, 1.66, 1.16)); piscadas(A, [(0, .15), (1.2, .1)]); chaves(A, 'dia5', [(0, 1)]); chaves(A, 'boca', [(0, .1), (.15, .22), (.35, .12), (.5, .28), (.7, .12), (.85, .3), (1.0, .12), (1.15, .25)]); sobrancelhas(A, [(0, .8)], [(0, .3), (1, .7)]); A.olhar(0, C); A.estado(0, .6, .6); pano(A, cache, 'f9'); H = Vector(olhos(A, L, pose, .5)); ps = [(0, 1), (13, .3), (14, 1), (15, .04), (20, .5), (21, 1)]; E.falha('mesa', [(f, 9 * v) for f, v in ps]); E.falha('cabeceira', [(f, 3 * v) for f, v in ps]); K.energia(D.objects['luz_reb'] if 'luz_reb' in D.objects else D.objects['reb'], [(0, 7), (14, 7), (15, 1.2), (19, 1.2), (21, 7), (N, 7)])
    p = V(*H) - V(*C); d = un(p * V(1, 1, 0)); b = V(*H) + d * .62 + np.cross(d, Z) * -.20; E.presenca([(0, (b[0], b[1], 0))], 264, corpo=False, olhos=[(0, 0), (14, 0), (15, 1), (19, 1), (20, 0)])
    for f in range(N): k = f / (N - 1); c = C.lerp(H, .05 * k); E.cam(f, c, H + Vector((0, 0, -.03)), 44, (H - c).length, 3)
