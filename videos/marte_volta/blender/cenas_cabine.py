"""CENA 3 DE MARTE: a decolagem por dentro (c2) e o motor que desliga (c3)"""
import bpy, math, os, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, atuar
from poses import *
from poses import _D
from captura import mistura
from cenas_dia1 import chaves
import mala as ML, cabine as CB
D = bpy.data; V = lambda *a: Vector(a); curva = atuar.curva
def su(L): return lambda t: float(curva(t, L))
def nave(N):
    s = K.novo(cubinho=.08, forca=0); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = 0; CB.monta(); CB.banco(); return s
def mistura_(A, f, w):
    """faz a pose f por cima da que já estava, com peso w"""
    if w <= 0: return
    Ma = A.M.copy(); f(); A.M = mistura(A, Ma, A.M, min(1, w))
def area(nome, p, alvo, w, tam, cor=(1, 1, 1)): return E.preenche(nome, p, alvo, w, tam, cor)
BANCO = Lugar((0, 0), 0); ALT = .56
def sentado(A, L, t, **k):
    r = corpo(A, L, t, ALT, frente=-9, desloca=(-.055, 0), **k)
    for l, s in LADOS: A.perna(l, L(.43, s * .13, .10), L.F + L.E * s * .16 + Z * .5, L.F + L.E * s * .12)
    return r
# ---------------------------------------------------------------- c2 + c3: "a mala voa, o pão de queijo voa... E desliga. Silêncio."
QC = 360; FC = (0, 62, 90, 176, 262, 360); CO = [f / 24 for f in FC]; SOLTOU, BATE, DESLIGA, TOQUE = 2.90, 4.72, 5.60, 12.70; RACK = (.80, -1.12, .52)
forca = su([(0, 1), (DESLIGA, 1), (DESLIGA + .16, 0)])
def treme(t, k, a=1.0):
    """vibração do motor: rápida, pequena, some quando ele desliga"""
    return a * forca(t) * (math.sin(t * 61 + k * 2.1) * .5 + math.sin(t * 97 + k * 4.7) * .32 + math.sin(t * 37 + k) * .4)
def braco_(l, s, p, F=.97, sobe=-.2, pose='segura', ombro=0, cot=(1, .5, .3), pa=None): return (l, BANCO(*p), BANCO.E * s * cot[0] - BANCO.F * cot[1] - Z * cot[2], un(BANCO.F * F + Z * sobe), un(-Z if pa is None else pa)), dict(pose=pose, ombro=ombro)
def pote_c(t):
    """CENTRO do pote e giro (x, y, z em graus)"""
    if t < CO[2]:
        u = max(0, t - SOLTOU - .05); return V(RACK[0] - .06 - .30 * u, RACK[1] - .02 + 4.4 * u * u, RACK[2] + .272 + .004 * treme(t, 3) + 1.15 * u), (-170 * u, 60 * u, 30)
    if t < CO[3]:
        a, b, c = V(.80, -1.75, 1.80), HIT, V(.85, .30, 1.95); k = (t - 4.22) / (BATE - 4.22)
        if k < 1: p = a.lerp(b, k)
        else: p = b.lerp(c, (t - BATE) / .75)
        return p, (50 + 210 * (t - 4.4), 40 * (t - 4.4) * (1 if k < 1 else -4), 20)
    if t < CO[4]: k = (t - CO[3]) / (CO[4] - CO[3]); return V(.70, -.22, 1.42).lerp(V(.44, -.50, 1.27), k), (14 + 60 * k, 24 - 40 * k, 20 + 100 * k)
    k = su([(CO[4], 0), (12.3, 1)])(t); u = max(0, t - TOQUE); s = 1 - math.exp(-u * 1.6); return V(.215, -.42, 1.110).lerp(V(.150, -.385, 1.082), k) + V(-.016 * u, -.004 * u, -.004 * u), (8 - 6 * k + 6 * s, 6 - 4 * k - 8 * s, -30 + 8 * k - 26 * u)
def mala_c(t):
    if t < CO[3]:
        u = max(0, t - SOLTOU); return V(RACK[0] - .10 * u, RACK[1] + 3.6 * u * u, RACK[2] + .003 * treme(t, 1) + .85 * u), (-95 * u, 16 * u, 6 * u), 0
    k = (t - CO[3]) / (CO[4] - CO[3]); return V(-.70, .72, 1.16).lerp(V(-.58, .34, 1.27), k), (30 + 30 * k, -26 + 24 * k, 14 + 40 * k), -52 - 34 * k
SOLTAS = [('sl_a', (176, 30, 32), (.00, 1.05, 1.52), (.18, .70, 1.70), (10, 10, -20), (110, 60, 50)), ('sl_b', (224, 170, 62), (.46, 1.05, 1.48), (.62, .66, 1.64), (-60, 0, 40), (20, 60, 150)), ('sl_c', (122, 176, 206), (-.92, .70, 1.56), (-.80, .28, 1.76), (40, -10, 0), (110, 50, 80))]
HIT = V(.1, -.3, 1.3)
def pose_c(A, t):
    e = forca(t); L = BANCO; w = 1 - e; fl = su([(5.9, 0), (7.4, 1)])(t); r = corpo(A, L, t, ALT + .012 * fl, frente=-10 + 5 * fl + .25 * treme(t, 5), desloca=(-.055 + .02 * fl, 0), baixa=-8 + 2 * su([(5.7, 0), (6.4, 1)])(t) + .5 * treme(t, 6) + su([(6.2, 0), (6.8, 3), (7.3, 3), (8.2, -6), (9.4, -8), (10.6, 6), (10.9, 12), (12.5, 13), (13.3, 5), (15, 1)])(t), vira=.5 * treme(t, 7) + su([(4.35, 0), (4.6, 6), (4.72, 4), (4.80, -7), (5.3, -2), (6.2, 0), (6.7, 12), (7.2, 12), (7.6, -16), (8.6, -20), (9.6, 16), (10.6, 18), (10.95, 8), (15, 4)])(t), inclina=su([(4.70, 0), (4.80, -6), (5.2, 0), (11, 0), (13.4, 4), (15, 5)])(t), resp=.4 + .8 * w, vida=.4 + .6 * w)
    for l, s in LADOS:
        b = 1.0 * fl; A.perna(l, L(.43 + .03 * b, s * .13, .10 + .05 * b + .012 * b * math.sin(t * 1.1 + s)), L.F + L.E * s * .16 + Z * .5, L.F + L.E * s * .12)
    for l, s in LADOS:
        a, k = braco_(l, s, (.115, s * .305, .716 + .001 * treme(t, 8)), sobe=-.12, ombro=2); A.braco(*a, **k)
        if fl > 0:
            on = .018 * math.sin(t * 1.25 + s * 1.7); mistura_(A, lambda: (lambda a, k: A.braco(*a, **k))(*braco_(l, s, (.225, s * (.31 + on), .90 + on * 1.4), sobe=.38, pose='solta', ombro=1, cot=(1, .1, .9), pa=-Z * .7 - L.E * s * .7)), fl)
    v = su([(11.2, 0), (12.25, .92), (TOQUE - .12, .92), (TOQUE, 1), (TOQUE + .15, 1), (13.7, .35), (15, .30)])(t)
    if t > 11.1 and v > 0: mistura_(A, lambda: dedo(A, 'l', V(*DEDO), v), su([(11.1, 0), (12.0, 1), (13.0, 1), (14.4, .55)])(t))
DEDO = [.2, -.5, 1.1]; APONTA_ = _D((6, 8, 5), (58, 70, 40), (62, 72, 42), (64, 72, 44), .7, 2)
def dedo(A, l, alvo, v):
    """indicador com a PONTA no alvo (recuada quando v < 1)"""
    M0 = A.M.copy(); d = un(-BANCO.F * .10 - BANCO.E * .97 + Z * .16); m = np.array(alvo) - d * .16
    for _ in range(4): A.M = M0.copy(); A.braco(l, m, BANCO.E * .8 + BANCO.F * .1 - Z * .7, d, un(-Z * .5 - BANCO.F * .85), pose=APONTA_, ombro=1); p = A.P(f'index_03_{l}'); p = p + un(p - A.P(f'index_02_{l}')) * .026; m = m + (np.array(alvo) - d * .075 * (1 - v) - p)
@E.cena('c2', QC)
def c2(cache):
    global HIT
    N = QC; T = N / 24; s = nave(N); CB.solta(RACK); A = E.ator((0, 0, 0), 0); ped = CB.traje(A); CB.cintos(ped)
    A.zera(); pose_c(A, BATE); vd = ped['traje_vidro'].data.vertices; mw = ped['traje_vidro'].matrix_world; c0 = V(0, -.05, .53); RV = .172; c0 = mw @ c0; ih = A.ix['head']; H = Vector((A.M[ih] @ np.linalg.inv(A.R0[ih]) @ np.append(np.array(c0), 1))[:3]); d = V(.62, -.66, .42).normalized(); HIT = H + d * (RV + .078); p, g = pote_c(TOQUE); DEDO[:] = list(p + V(.082, -.018, -.004)); print('CAB', H, RV, 'HIT', HIT, 'DEDO', DEDO)
    R, TP = ML.mala(); ML.arruma(R, vao=False) if False else None; q.PAI[0] = None; pt = ML.pote(); q.PAI[0] = None; roupa = []
    for i, (n, cor, a, b, ga, gb) in enumerate(SOLTAS): o = ML.dobrada(n, .30, .36, .022, cor, 2, 5 + i); x = o.modifiers.new('sub', 'SUBSURF'); x.levels = x.render_levels = 1; x = o.modifiers.new('dob', 'SIMPLE_DEFORM'); x.deform_method = 'BEND'; x.deform_axis = 'X'; x.angle = math.radians(38); x.keyframe_insert('angle', frame=FC[3]); x.angle = math.radians(74); x.keyframe_insert('angle', frame=FC[5]); roupa.append(o)
    dentro = [ML.dobrada('mz_a', .27, .33, .045, ML.CREME, 3, 9), ML.dobrada('mz_b', .27, .33, .05, ML.AZUL, 3, 10)]
    for o, x in zip(dentro, (-.155, .155)): o.parent = R; o.location = (x, 0, .012)
    fita = [q.caixa('ft', (RACK[0] + x, RACK[1], RACK[2] + .105), (.035, .47, .215), CB.m_('cab_cinto', (226, 112, 36), .7), bisel=.012) for x in (-.21, .21)]
    for f in range(N):
        t = f / 24; p, g = pote_c(t); pt.rotation_euler = [math.radians(x) for x in g]; pt.location = p - pt.rotation_euler.to_matrix() @ V(0, 0, .062); p, g, a = mala_c(t); R.location = p; R.rotation_euler = [math.radians(x) for x in g]; TP.rotation_euler.x = math.radians(a); k = max(0, min(1, (t - CO[3]) / (T - CO[3])))
        for o in (pt, R): o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        TP.keyframe_insert('rotation_euler', frame=f)
        for o, (n, cor, a, b, ga, gb) in zip(roupa, SOLTAS): o.location = V(*a).lerp(V(*b), k) if t >= CO[3] else (0, 0, -3); o.rotation_euler = [math.radians(x + (y - x) * k) for x, y in zip(ga, gb)]; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        for i, o in enumerate(fita): u = max(0, t - SOLTOU); o.location = (RACK[0] + (-.21, .21)[i], RACK[1] + 6 * u * u, RACK[2] + .105 + .9 * u) if t < CO[3] else (0, 0, -3); o.rotation_euler = (-2.2 * u, .6 * u * (i * 2 - 1), 1.1 * u); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    ML.viva(('pt_', 'ml_', 'sl_', 'mz_', 'ft'))
    A.gravar(0, N - 1, lambda t: pose_c(A, t), pre=0, segura=0); RO = [Vector(olhos(A, BANCO, pose_c, f / 24)) for f in range(N)]
    chaves(A, 'pisca', [(0, .10), (.7, .05), (.95, .85), (1.15, .80), (1.45, .10), (2.2, .05), (2.6, 0), (4.3, .08), (4.62, .15), (4.72, 1), (4.95, 1), (5.12, .25), (5.6, .5), (5.75, .15), (6.1, .0), (6.62, 0), (6.70, 1), (6.82, 0), (8.2, 0), (8.28, 1), (8.4, 0), (10.2, 0), (10.28, 1), (10.4, .1), (11.6, .18), (13.2, .2), (13.28, 1), (13.4, .2), (15, .25)])
    chaves(A, 'boca', [(0, .22), (.7, .34), (1.1, .12), (1.7, .30), (2.4, .26), (3.0, .34), (4.4, .3), (4.74, .42), (5.1, .16), (5.7, .10), (6.2, .14), (7.4, .16), (9, .20), (10.6, .08), (11.8, .05), (15, .06)])
    chaves(A, 'mouth-corner-puller', [(0, 0), (5.8, 0), (6.6, .08), (8.0, .30), (10.4, .40), (12.4, .46), (13.0, .80), (15, .76)]); chaves(A, 'bochecha', [(0, .25), (5.6, .25), (5.9, 0), (8.0, .2), (12.4, .3), (13.0, .62), (15, .58)]); chaves(A, 'nariz-franze', [(0, .30), (1.2, .45), (2.4, .2), (4.6, .2), (4.74, .6), (5.2, .2), (5.7, 0)])
    for l in ('left', 'right'): chaves(A, f'eyebrows-{l}-inner-up', [(0, .45), (2.4, .7), (4.6, .6), (5.4, .4), (6.0, .35), (7.2, .15), (15, .05)]); chaves(A, f'eyebrows-{l}-up', [(0, 0), (2.5, .3), (5.6, .1), (6.2, .45), (8.6, .55), (10.5, .3), (12.4, .2), (15, .22)])
    for t, p in [(0, (0, -2.2, 1.35)), (2.3, (0, -2.2, 1.35)), (2.6, (.75, -1.1, .9)), (3.2, (.6, -.6, 1.2)), (4.3, (.45, -1.3, 1.6)), (4.62, tuple(HIT)), (4.75, tuple(HIT + V(.1, 0, .1))), (5.15, (.5, -.8, 1.6)), (5.6, (0, -2, 1.3)), (6.3, (0, -2, 1.3)), (6.6, (.6, -1.4, 1.15)), (7.2, (.6, -1.4, 1.15)), (7.6, (-.9, -.9, 1.65)), (8.8, (-.8, -.7, 1.7)), (9.5, tuple(pote_c(9.5)[0])), (10.8, tuple(pote_c(10.8)[0]))] + [(x, tuple(pote_c(x)[0])) for x in (10.95, 11.6, 12.4, 13, 14, 15)]: A.olhar(int(t * 24), p)
    A.estado(0, 0, .1); A.ligar(); rng = np.random.default_rng(2)
    te, fr, fo, az = area('teto', (0, -.3, 2.2), (0, -.3, 0), 1, 1.6, (.93, .97, 1)), area('frente', (.75, -1.55, 1.75), (0, 0, 1.1), 1, .7, (1, .93, .84)), area('fogo', (-1.2, -.72, 1.42), (0, 0, 1.0), 1, .45, (1, .56, .30)), area('terra', (0, -2.0, 1.65), (0, 0, 1.0), 1, 1.3, (.62, .80, 1))
    for f in range(N):
        t = f / 24; e = forca(t); c = .90; u = su([(DESLIGA, 0), (DESLIGA + .5, 1)])(t)
        for o, w in ((te, 30 * e + 52 * u), (fr, (15 + 5 * c) * e + 15 * u), (fo, 40 * c * e + .01), (az, 5 * e + 30 * u)): o.data.energy = w; o.data.keyframe_insert('energy', frame=f)
    for f in range(N):
        t = f / 24; i = max(k for k in range(5) if f >= FC[k]); k = (t - CO[i]) / (CO[i + 1] - CO[i]); r = RO[f]; mx = sum(RO[max(FC[i], f - 8):min(FC[i + 1], f + 9)], Vector()) / len(RO[max(FC[i], f - 8):min(FC[i + 1], f + 9)]); j = V(treme(t, 11), treme(t, 12), treme(t, 13)) * .0045; ab = 6
        if i == 0: p, a, l, fo = V(-.34 + .05 * k, -1.28 + .16 * k, 1.34), V(0, 0, 1.10), 34, r
        elif i == 1: p, a, l, fo = V(.26, 1.62, 1.74), V(.34, -1.2, 1.02), 21, V(.6, -.6, .9); ab = 9
        elif i == 2: p, a, l, fo = V(-.16, -.97 - .05 * k, 1.33), mx * .5 + V(0, -.03, 1.165) * .5, 42, r
        elif i == 3: p, a, l, fo = V(-1.02 + .20 * k, -1.52 + .10 * k, 1.64 - .10 * k), V(.33, .10, 1.17), 20.5, V(0, 0, 1.1); ab = 9
        else: p, a, l, fo = V(-.22 + .06 * k, -1.24 + .08 * k, 1.36), V(.080, -.18, 1.105), 42, r.lerp(pote_c(t)[0], .55)
        p = p + j; E.cam(f, p, a + j * 2.2, l, (Vector(fo) - p).length, ab)
    E.corta(*FC[1:-1])
