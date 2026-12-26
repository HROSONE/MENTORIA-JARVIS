"""PRIMEIRO DIA, segunda parte (a9, a11, b1 e b2). A dança, o espreguiçar e a risada são capturas de gente de verdade; as horas passam na janela a cada corte."""
import math, numpy as np
import estudio as E, quarto as q, objetos as ob
from atuar import curva, un, rot, suave
from captura import Captura, mistura
from poses import *
from cenas_dia1 import CASA, CAMARA, CAMA, TOPO, chaves, pano, filma
from mathutils import Vector
D = E.D
def abre(n, hora, relogio='00:00', reb=None, **k):
    s = E.abre_quarto(); s.frame_start, s.frame_end = 0, n - 1; s['expo'] = E.luz(hora, **k); q.relogio(relogio)
    if reb: E.preenche('reb', *reb)
    return s
def sobrancelhas(A, dentro=(), cima=(), baixo=()):
    for suf, p in (('inner-up', dentro), ('up', cima), ('down', baixo)):
        for l in ('left', 'right'):
            if p: chaves(A, f'eyebrows-{l}-{suf}', p)
# ---------------------------------------------------------------- a9: "Deixa que o Henryzinho da simulação sofre por todo mundo." Ele ouve "sofre", engole seco e olha para o lado
@E.cena('a9', 82)
def a9(cache):
    N = 82; abre(N, 'manha', reb=((1.5, 1.0, 1.7), (1.4, 3.0, .95), 6, 1.0)); L = CAMA; A = E.ator((*L.pos, 0), L.giro)
    def pose(A, t):
        eng = float(curva(t, [(2.18, 0), (2.38, 1), (2.52, 1), (2.80, 0)]))                                                                                     # engole: queixo desce, ombros sobem um pouco
        r = corpo(A, L, t, .605, frente=curva(t, [(0, 9), (1.9, 8), (2.2, 5), (3.4, 7)]), baixa=curva(t, [(0, -3), (1.9, -2), (2.15, -5)]) + 5 * eng, vira=curva(t, [(0, 12), (2.0, 13), (2.2, 15), (3.0, 11), (3.4, 12)]), inclina=curva(t, [(0, 5), (1.9, 3), (2.2, -1), (3.4, 2)]), resp=1.0)
        pes_sentado(A, L, frente=.37); nas_coxas(A, L, TOPO + .035, r, t, frente=.225, ombro=2 + 7 * float(curva(t, [(2.02, 0), (2.25, 1), (3.4, .7)])))
    A.gravar(0, N - 1, lambda t: pose(A, t)); m = Vector(olhos(A, L, pose, 0)); C0 = Vector(em_volta(m, L, 20, 1, .92))
    chaves(A, 'pisca', [(0, 0), (.9, 0), (.98, 1), (1.12, 0), (2.24, 0), (2.34, .75), (2.52, 0), (2.98, 0), (3.06, 1), (3.18, 0), (3.4, 0)]); chaves(A, 'boca', [(0, .04), (1.9, .05), (2.05, .14), (2.24, .02), (3.4, .03)]); chaves(A, 'mouth-compression', [(0, 0), (2.15, 0), (2.36, .75), (2.6, .5), (3.4, .25)]); chaves(A, 'mouth-corner-puller', [(0, .35), (1.85, .32), (2.1, 0)]); chaves(A, 'mouth-depression', [(2.2, 0), (2.6, .35), (3.4, .45)])
    sobrancelhas(A, [(0, .05), (2.0, .1), (2.22, .75), (3.4, .8)], [(0, .25), (1.95, .2), (2.15, .8), (2.7, .35), (3.4, .3)]); lado = m + Vector(L.F.tolist()) * 1.0 - Vector(L.E.tolist()) * .55
    for t, o in ((0, C0), (2.5, C0), (2.60, lado), (3.05, lado), (3.15, C0), (3.4, C0)): A.olhar(int(round(t * 24)), o)
    A.estado(0, 0, .1); pano(A, cache, 'a9', [(o, .004) for o in D.objects if o.name.startswith('cama_')])
    filma(A, L, pose, N, lambda k, r, R: (C0 + (m - C0) * .10 * k, Vector(R[0]) * .45 + r * .55 + Vector((0, 0, -.030)), 68, 2.8, 0))
# ---------------------------------------------------------------- a11: "Relógio zerado, valendo." 00:00 vira 00:01; ele puxa a cordinha, a persiana sobe e o sol toma o quarto
@E.cena('a11', 96)
def a11(cache):
    N = 96; CORTE = 34; s = abre(N, 'manha', reb=((2.2, .1, 1.6), (2.62, 1.6, 1.2), 3.5, .8)); q.relogio('00:00', 0); q.relogio('00:01', 27); E.persiana([(0, 1), (CORTE + 9, 1), (CORTE + 13, .93), (CORTE + 19, .55), (CORTE + 26, .12), (CORTE + 31, 0), (N - 1, 0)]); E.exposicao([(0, .9), (CORTE - 1, .9), (CORTE, 2.1), (CORTE + 13, 2.1), (CORTE + 19, .9), (CORTE + 26, -.25), (CORTE + 31, -.70), (N - 1, -.80)])
    L = Lugar((2.60, 1.60), 90); A = E.ator((*L.pos, 0), L.giro); T = CORTE / 24
    def pose(A, t):
        u = t - T; puxa = float(curva(u, [(.38, 0), (1.20, 1)])); r = corpo(A, L, t, .727, frente=curva(u, [(0, 2), (.35, -3), (1.1, 5), (1.7, -1), (2.6, -4)]), lado=curva(u, [(0, 0), (.35, -5), (1.2, 4), (1.9, 0)]), torce=curva(u, [(0, 5), (.4, 12), (1.2, -4), (2.0, 0)]), baixa=curva(u, [(0, -10), (.4, -16), (1.15, 2), (1.5, 8), (2.0, -6), (2.6, -9)]), vira=curva(u, [(0, 18), (.45, 20), (1.2, 4), (2.0, -8), (2.6, -10)]), inclina=curva(u, [(0, 0), (1.4, 5), (2.6, 2)]))
        pes_em_pe(A, L, dif=.05); A.solto('r', abre=15, frente=curva(u, [(0, 4), (.5, 14), (1.2, -6), (2.0, 5)]), dobra=22, afasta=5)
        z = 1.52 - .50 * puxa; mao = np.array([3.035 - .035 * puxa, 1.935 - .02 * puxa, z]); Ma = None; A.braco('l', mao - np.array([.050, .035, .055]), L.E * .8 - Z * .7 - L.F * .15, L.F * .62 + Z * (.75 - .35 * puxa) + L.E * .10, -L.E * .85 + L.F * .35, pose=PINCA, ombro=8 - 9 * puxa)
        solta = float(curva(u, [(1.38, 0), (2.05, 1)]))
        if solta > 0: Ma = A.M.copy(); A.solto('l', abre=17, frente=8, dobra=24, afasta=6); A.M = mistura(A, Ma, A.M, solta)
    A.gravar(0, N - 1, lambda t: pose(A, t)); K = lambda n, p: chaves(A, n, [(T + a, b) for a, b in p]); K('pisca', [(0, 0), (.85, .05), (1.02, .95), (1.45, 1), (1.75, .45), (2.1, .25), (2.6, .2)]); K('mouth-corner-puller', [(0, .1), (.9, .1), (1.5, .5), (2.6, .55)]); K('boca', [(0, .05), (.4, .10), (1.1, .02), (2.6, .06)]); sobrancelhas(A, cima=[(T, .3), (T + .85, .2), (T + 1.05, 0)], baixo=[(T + .85, 0), (T + 1.05, .55), (T + 1.7, .1)])
    cord = (3.06, 1.94, 1.55)
    for t, o in ((0, cord), (.6, cord), (1.0, (3.1, 1.6, 1.25)), (2.6, (6, 1.2, 1.9))): A.olhar(int(round((T + t) * 24)), o)
    A.estado(0, 0, .1); pano(A, cache, 'a11'); R = [Vector(olhos(A, L, pose, f / 24)) for f in range(CORTE, N)]
    for f in range(CORTE): k = f / (CORTE - 1); c = Vector((2.02 + .16 * suave(k), 2.62 + .03 * k, 1.80)); E.cam(f, c, (3.03, 2.77, 1.845), 40, 3.01 - c.x, 2.8, 0)
    for f in range(CORTE, N): k = (f - CORTE) / (N - 1 - CORTE); r = R[f - CORTE]; c = Vector((2.30 - .06 * k, .42 + .05 * k, 1.22)); E.cam(f, c, Vector((2.72, 1.62, 1.235)), 32, (r - c).length, 3.2, 0)
    E.corta(CORTE)
# ---------------------------------------------------------------- b1: "Dia 1, as primeiras 24 horas. De manhã o Henryzinho tá ótimo." Quarto cheio de sol, ele se espreguiça; a câmera desce como uma grua
@E.cena('b1', 109)
def b1(cache):
    N = 109; abre(N, 'manha', '00:20', reb=((-.3, -.2, 1.9), (2.0, 1.6, 1.0), 16, 1.3)); L = Lugar((1.88, 1.52), 262); A = E.ator((*L.pos, 0), L.giro); c = Captura('113_23', .95, 6.6, vel=1.05); c.prepara(A, L, N)
    def pose(A, t): c.aplica(A, min(t, c.dura - .05), cabeca=.7, tronco=.85); A.cabeca(baixa=curva(t, [(0, 0), (1.5, -8), (3.4, -6), (4.5, 0)]))
    A.gravar(0, N - 1, lambda t: pose(A, t)); chaves(A, 'pisca', [(0, 0), (.6, .2), (1.2, .95), (3.0, 1), (3.5, .2), (4.0, 0), (4.5, 0)]); chaves(A, 'boca', [(0, .02), (1.2, .10), (2.4, .16), (3.3, .03), (4.5, .04)]); chaves(A, 'mouth-corner-puller', [(0, .2), (1.2, .1), (2.8, .15), (3.6, .5), (4.5, .5)]); sobrancelhas(A, cima=[(0, .1), (1.4, .5), (3.0, .4), (3.8, .3)])
    A.olhar(0, tuple(CAMARA)); A.estado(0, 0, .1); pano(A, cache, 'b1'); a0 = Vector((2.05, 1.72, .98))
    for f in range(N): k = suave(f / (N - 1)); p = Vector((-.52 + .50 * k, -.52 + .42 * k, 2.20 - .92 * k)); E.cam(f, p, a0 + Vector((0, 0, .12 * k)), 23 + 7 * k, (Vector((1.88, 1.52, 1.25)) - p).length, 5.6, 0)
# ---------------------------------------------------------------- b2: "Come, joga, ri da minha cara, dormir pra quê, né?" Três planos rápidos e a dança, com as horas correndo
MESA = Lugar((2.165, 2.50), 90)
COLHER = dict(index=(40, 42, 20), middle=(52, 52, 28), ring=(62, 60, 34), pinky=(66, 60, 34), polegar=.70)
@E.cena('b2a', 18)
def b2a(cache):
    N = 18; abre(N, 'dia', '02:00', reb=((2.2, 1.5, 1.5), (2.3, 2.5, 1.0), 4, .7)); L = MESA; E.move('cadeira_piv', (L.pos[0] - .045, L.pos[1], 0), 0); E.move('caderno', (2.80, 2.92, .715), -78); A = E.ator((*L.pos, 0), L.giro); tg, cl = ob.tigela(), ob.colher(); tg.location = (2.585, 2.515, .715)
    def pose(A, t, grava=None):
        t = t + .10; vai = float(curva(t, [(0, .35), (.28, 1), (.46, 1), (.86, .1)])); r = corpo(A, L, t, .500, frente=curva(t, [(0, 21), (.3, 25), (.9, 17)]), baixa=curva(t, [(0, 12), (.28, 9), (.5, 4), (.9, 8)]), vira=-4, inclina=3); pes_sentado(A, L, frente=.335)
        A.braco('l', (2.49, 2.655, .765), L.E * .8 - L.F * .5 - Z * .4, L.F * .45 - L.E * .85, -Z * .35 + L.F * .8, pose='mesa', ombro=3); h, R0 = A.ix['head'], A.R0
        b = (A.M[h] @ np.linalg.inv(R0[h]) @ np.append(L.o + rot(Z, L.giro) @ np.array([0, -.150, 1.226]), 1))[:3]; F = A.M[h][:3, :3] @ np.linalg.inv(R0[h][:3, :3]) @ L.F                                                      # a boca, e para onde o rosto aponta
        prato = np.array([2.575, 2.505, .775]); ponta = prato + (b + F * .004 - Z * .006 - prato) * vai + Z * .045 * math.sin(math.pi * vai) * .5; dc = un((-F) * vai + (-L.F * .5 - Z * .75 + L.E * .3) * (1 - vai)); e = un(dc * .92 + (L.E * .30) * vai + L.E * .15); pega = ponta - e * .105          # o cabo vem da direita dele
        for _ in range(3): A.braco('r', pega - un(-L.E * .1 + e * .55 + Z * .32) * .085, -L.E * .85 - Z * .45 - L.F * .1, un(e * .75 + Z * .38), un(L.E * .55 - Z * .75), pose=COLHER, ombro=4)
        if grava is not None: grava.append((pega, e))
    G = []; A.gravar(0, N - 1, lambda t: pose(A, t, G)); [prende(cl, p, e, Z - e * (Z @ e), f) for f, (p, e) in enumerate(G[1:])]
    chaves(A, 'boca', [(0, .30), (.16, .42), (.30, .10), (.75, .05)]); chaves(A, 'pisca', [(0, .25), (.3, .15), (.75, .1)]); chaves(A, 'mouth-corner-puller', [(0, .05), (.3, .1), (.75, .45)]); sobrancelhas(A, cima=[(0, .5), (.3, .3), (.75, .4)]); A.olhar(0, (3.05, 2.22, .92)); A.olhar(8, (3.05, 2.22, .92)); A.olhar(12, (3.02, 1.92, 1.03)); pano(A, cache, 'b2a', [(o, .004) for o in D.objects if o.name.startswith('cd_assento')])
    filma(A, L, pose, N, lambda k, r, R: ((3.02 - .03 * k, 1.90 + .02 * k, 1.02), Vector((2.40, 2.52, .945)), 40, 2.8, 0))
@E.cena('b2b', 17)
def b2b(cache):
    N = 17; abre(N, 'dia', '04:00', reb=((2.3, 1.7, 1.3), (1.4, 3.0, .95), 9, .9)); L = CAMA; A = E.ator((*L.pos, 0), L.giro); ct = ob.controle(); G = []
    def pose(A, t, grava=None):
        w = math.sin((t + .12) * 2 * math.pi / .62); r = corpo(A, L, t, .605, frente=17 + 3 * w, lado=17 * w, torce=15 * w, baixa=6, vira=9 * w, inclina=13 * w, resp=.5); pes_sentado(A, L, frente=.37, abre=.14); X, Y = A._eixos(); c = A.P('spine_03') + Y * .285 - Z * .115 + X * .055 * w; e = un(L.E + Z * .38 * w); n = un(np.cross(e, -L.F * .55 + Z * .25) * -1)
        fr = un(L.F * .62 + Z * .55); fr = un(fr - e * (fr @ e)); cima = np.cross(e, fr); cima = cima if cima @ Z > 0 else -cima                    # e = direita->esquerda dele; fr = gatilhos (longe dele); cima = botões, virados para o rosto
        for l, s in LADOS: A.braco(l, c + e * s * .098 - fr * .050 - cima * .028, L.E * s * .75 - Z * .85 - L.F * .15, un(fr * .80 - e * s * .42 + cima * .10), un(-e * s * .78 + cima * .50), pose=CONTROLE, ombro=5)
        if grava is not None: grava.append((c, -e, cima))
    A.gravar(0, N - 1, lambda t: pose(A, t, G)); [prende(ct, p, x, z, f) for f, (p, x, z) in enumerate(G[1:])]
    chaves(A, 'boca', [(0, .18), (.35, .30), (.7, .16)]); chaves(A, 'mouth-corner-puller', [(0, .35), (.7, .45)]); chaves(A, 'pisca', [(0, 0), (.7, .05)]); sobrancelhas(A, cima=[(0, .5), (.35, .75), (.7, .5)]); C0 = Vector((*(L.o + L.F * 1.02 - L.E * .10)[:2], .86)); A.olhar(0, C0 + Vector((0, 0, .1))); pano(A, cache, 'b2b', [(o, .004) for o in D.objects if o.name.startswith('cama_')])
    filma(A, L, pose, N, lambda k, r, R: (C0 + Vector((0, 0, .02 * k)), Vector((*(L.o + L.F * .12)[:2], .955)), 27, 3.2, 0))
@E.cena('b2c', 25)
def b2c(cache):
    N = 25; abre(N, 'dia', '06:00', reb=((.35, .9, 1.6), (1.9, 1.9, 1.2), 8, 1.0)); L = CASA; A = E.ator((*L.pos, 0), L.giro); c = Captura('79_70', 1.0, 2.4, vel=1.05); c.prepara(A, L, N, frente=0)
    def pose(A, t):
        c.aplica(A, min(t, c.dura - .05), cabeca=.6, tronco=.8); w = 1 - .25 * float(curva(t, [(.5, 0), (1.0, 1)])); g = math.sin(t * 2 * math.pi / .24); S = A.P('upperarm_r'); alvo = np.array(CAMARA) - S; Ma = A.M.copy(); A.braco('r', S + un(alvo * [1, 1, .55]) * .375 + Z * .012 * g, -L.E * .8 - Z * .6, un(alvo), L.E * .8 - Z * .35, pose=APONTA, ombro=3 + 2 * g); A.M = mistura(A, Ma, A.M, w); A.cabeca(baixa=-3 + 2 * g, inclina=5)
    A.gravar(0, N - 1, lambda t: pose(A, t)); chaves(A, 'boca', [(0, .22), (.2, .42), (.45, .30), (.7, .45), (1.05, .30)]); chaves(A, 'mouth-corner-puller', [(0, .55), (.3, .75), (1.05, .65)]); chaves(A, 'pisca', [(0, .30), (.35, .62), (.7, .55), (1.05, .5)]); sobrancelhas(A, cima=[(0, .35), (1, .25)]); A.olhar(0, tuple(CAMARA)); pano(A, cache, 'b2c')
    filma(A, L, pose, N, lambda k, r, R: (CAMARA + np.array([.62, .22, .02]) + np.array([.05, .02, 0]) * k, Vector(R[0]) * .5 + r * .5 + Vector((0, 0, -.16)), 34, 3.2, 0))
def danca(cache, nome, n, cod, de, vel, L, hora, rel, az, dist, alvo, frente=0, luzes=None, lente=26, alt=1.12, reb=9, sorriso=.55):
    """um trecho de dança com a câmera em órbita: az = (ângulo inicial, final) em volta dele, em graus no mapa (0 = +X, 90 = +Y)"""
    abre(n, hora, rel, **(luzes or {})); A = E.ator((*L.pos, 0), L.giro); c = Captura(cod, de, de + (n + 6) / 24 * vel, vel=vel); c.prepara(A, L, n, frente=frente); g = lambda k: math.radians(az[0] + (az[1] - az[0]) * k); P = lambda k: np.array([alvo[0] + dist * math.cos(g(k)), alvo[1] + dist * math.sin(g(k)), alt]); E.preenche('reb', tuple(P(.5) + np.array([0, 0, .55])), (*alvo, .95), reb, 1.1)
    def pose(A, t): c.aplica(A, min(t, c.dura - .04), cabeca=.75)
    A.gravar(0, n - 1, lambda t: pose(A, t)); chaves(A, 'mouth-corner-puller', [(0, sorriso), (n / 24, sorriso + .1)]); chaves(A, 'boca', [(0, .10), (n / 48, .22), (n / 24, .12)]); chaves(A, 'pisca', [(0, .10), (n / 40, .15), (n / 40 + .08, 1), (n / 40 + .22, .1), (n / 24, .15)]); sobrancelhas(A, cima=[(0, .4), (n / 48, .6), (n / 24, .35)])
    for f in range(0, n, 6): A.olhar(f, tuple(P(f / n) + np.array([0, 0, .1])))
    A.estado(0, 0, .15); pano(A, cache, nome); m = Vector((*alvo, .80))
    for f in range(n): k = f / (n - 1); p = Vector(P(k)); E.cam(f, p, m, lente, (Vector((*alvo, 1.1)) - p).length, 4.5, 0)
PALCO = Lugar((1.10, 1.72), 0)
@E.cena('b2d', 62)
def b2d(cache): danca(cache, 'b2d', 62, '15_04_repolho', .8, 1.05, Lugar((1.05, 1.78), 8), 'dia', '08:00', (-97, -80), 2.32, (1.05, 1.70))
@E.cena('b2e', 62)
def b2e(cache): danca(cache, 'b2e', 62, '93_03', .45, 1.0, Lugar((1.12, 1.62), 38), 'tarde', '11:00', (-62, -42), 2.05, (1.12, 1.62), reb=8)
@E.cena('b2f', 63)
def b2f(cache): danca(cache, 'b2f', 63, '15_04_giro', .6, 1.05, Lugar((1.15, 1.55), 305), 'anoitecer', '14:00', (-150, -134), 2.05, (1.20, 1.60), luzes=dict(mesa=14, cabeceira=5), reb=8)
