"""FIM DO PRIMEIRO DIA (b3, b4, b6, b7, b8): 17 horas acordado. A noite cai, o corpo dá os primeiros sinais e o jardim ganha dois pontos de luz."""
import math, numpy as np
import estudio as E, quarto as q, objetos as ob
from atuar import curva, un, rot, suave
from captura import mistura
from poses import *
from poses import _D
from cenas_dia1 import CASA, CAMARA, CAMA, TOPO, chaves, pano, filma
from cenas_dia1b import sobrancelhas
from mathutils import Vector
D = E.D; NOITE = dict(mesa=15, cabeceira=5)
COPO = _D((22, 40, 22), (28, 42, 22), (32, 44, 24), (36, 44, 26), .55)                              # em volta de um copo
CADEIRA = lambda L, giro: E.move('cadeira_piv', (L.pos[0] - L.F[0] * .045, L.pos[1] - L.F[1] * .045, 0), giro)
def noite(n, relogio, reb=None, **k):
    s = E.abre_quarto(); s.frame_start, s.frame_end = 0, n - 1; s['expo'] = E.luz('noite', **{**NOITE, **k}); relogio and q.relogio(relogio)
    if reb: E.preenche('reb', *reb)
    return s
def piscadas(A, base, *ts, rapido=.09):
    """base = pálpebra ao longo do tempo [(t, 0..1)]; ts = instantes de piscar"""
    b = lambda t: float(np.interp(t, [p[0] for p in base], [p[1] for p in base])); P = [(t, v) for t, v in base if all(abs(t - x) > rapido * 2 for x in ts)]
    for x in ts: P += [(x - rapido, b(x - rapido)), (x, 1), (x + rapido * 1.5, b(x + rapido * 1.5))]
    chaves(A, 'pisca', sorted(P))
def com_controle(A, L, w=0, grava=None, frente=.285, desce=.115):
    X, Y = A._eixos(); c = A.P('spine_03') + Y * frente - Z * desce + X * .055 * w; e = un(L.E + Z * .30 * w); fr = un(L.F * .62 + Z * .55); fr = un(fr - e * (fr @ e)); cima = np.cross(e, fr); cima = cima if cima @ Z > 0 else -cima
    for l, s in LADOS: A.braco(l, c + e * s * .098 - fr * .050 - cima * .028, L.E * s * .75 - Z * .85 - L.F * .15, un(fr * .80 - e * s * .42 + cima * .10), un(-e * s * .78 + cima * .50), pose=CONTROLE, ombro=5)
    if grava is not None: grava.append((c, -e, cima))
def solta_objeto(G, o, d=0): [prende(o, p, x, z, f) for f, (p, x, z) in enumerate(G[1:])]
# ---------------------------------------------------------------- b3: "Só que aí o relógio bate 17 horas acordado." Joga virado para o quarto; o número vira atrás dele, o foco vem para o rosto e ele trava
SALA = Lugar((2.02, 2.36), 262)
@E.cena('b3', 78)
def b3(cache):
    N = 78; noite(N, '16:59', reb=((.35, 1.7, 1.75), (2.0, 2.36, 1.0), 5.5, .8, (1, .90, .80))); q.relogio('16:59', 0); q.relogio('17:00', 33); L = SALA; CADEIRA(L, 172); A = E.ator((*L.pos, 0), L.giro); ct = ob.controle(); G = []; T = 1.42
    def pose(A, t, grava=None):
        j = float(curva(t, [(0, 1), (T, 1), (T + .28, 0)])); w = j * math.sin((t + .1) * 2 * math.pi / .85); r = corpo(A, L, t, .500, frente=curva(t, [(0, 15), (T, 14), (T + .5, 7), (3.25, 8)]) + 2 * w, lado=7 * w, torce=6 * w, baixa=curva(t, [(0, 3), (T, 3), (T + .35, -5), (2.6, -2), (3.25, 2)]), vira=4 * w + curva(t, [(0, 0), (T, 0), (T + .4, -3), (3.25, -5)]), inclina=5 * w + curva(t, [(0, 0), (T, 0), (2.4, 4), (3.25, 5)]), resp=1.0)
        pes_sentado(A, L, frente=.35, abre=.13); com_controle(A, L, w, grava, desce=.115 + .03 * (1 - j))
    A.gravar(0, N - 1, lambda t: pose(A, t, G)); solta_objeto(G, ct); piscadas(A, [(0, .05), (T, .05), (T + .1, 0), (2.3, .05), (2.9, .32), (3.25, .36)], .55, 2.15)
    chaves(A, 'boca', [(0, .16), (.6, .10), (T, .14), (T + .2, .20), (2.4, .10), (3.25, .07)]); chaves(A, 'mouth-corner-puller', [(0, .45), (T, .45), (T + .35, .05), (3.25, 0)]); sobrancelhas(A, [(T, 0), (T + .3, .5), (3.25, .6)], [(0, .35), (T, .35), (T + .15, .75), (2.4, .3), (3.25, .15)]); chaves(A, 'dia3', [(0, 0), (T, 0), (3.25, .35)])
    TV = Vector((.55, 2.0, .78)); CA = Vector((.50, 2.10, 1.20))
    for t, o in ((0, TV), (T + .02, TV), (T + .10, CA), (3.25, CA)): A.olhar(int(round(t * 24)), o)
    A.estado(0, .12, .15); pano(A, cache, 'b3', [(o, .004) for o in D.objects if o.name.startswith('cd_')]); R = [Vector(olhos(A, L, pose, f / 24)) for f in range(N)]
    for f in range(N): k = f / (N - 1); c = CA + Vector((.16 * suave(k), .01, .02 * k)); al = Vector((2.35, 2.46, 1.165 - .015 * suave(k))); foco = float(curva(f / 24, [(0, 2.50), (T + .02, 2.50), (T + .50, (R[f] - c).length), (3.25, (R[f] - c).length)])); E.cam(f, c, al, 27 + 1.5 * suave(k), foco, 2.0)
# ---------------------------------------------------------------- b4: "É um órgão da saúde dos Estados Unidos que compara isso com ter álcool no sangue, 0,05%." O quarto balança; no detalhe da mão a janela se abre um palmo
APOIO = Lugar((2.06, 1.74), 222)
@E.cena('b4', 157)
def b4(cache):
    N = 157; B, C = 58, 92; noite(N, '17:20', reb=((.75, 2.35, 1.95), (2.06, 1.74, 1.2), 7, .9, (1, .90, .80))); L = APOIO; A = E.ator((*L.pos, 0), L.giro); E.janela_abre([(0, 0), (B, 0), (B + 1, .17), (N - 1, .17)]); mao = L(.04, -.435, .757)
    def pose(A, t):
        b = float(curva(t, [(0, .5), (.8, 1), (2.6, 1), (3.6, .35), (6.5, .22)])); w = math.sin(t * 2 * math.pi / 1.9) * b; u = float(curva(t, [(1.55, 0), (2.15, 1)]))
        r = corpo(A, L, t, .722 - .008 * u, frente=curva(t, [(0, 2), (1.7, 8), (2.4, 12), (3.8, 9), (6.5, 6)]) + 2 * w, lado=7.5 * w * (1 - .55 * u) - 6 * u, torce=4 * w - 4 * u, baixa=curva(t, [(0, 2), (1.6, 6), (2.3, 13), (3.7, 10), (4.6, 0), (6.5, 1)]), vira=curva(t, [(0, 4), (1.7, -10), (2.4, -14), (3.8, -6), (4.7, 0), (6.5, 2)]), inclina=8 * w + curva(t, [(0, 0), (4.6, 4), (6.5, 6)]), desloca=(.02 * w, .035 * w), resp=1.2, ritmo=2.9)
        pes_em_pe(A, L, abre=.125, dif=.05); A.solto('l', abre=19 + 7 * w, frente=8 - 5 * w, dobra=26, afasta=6); A.solto('r', abre=19 - 6 * w, frente=10 + 5 * w, dobra=28, afasta=6)
        if u > 0: Ma = A.M.copy(); A.braco('r', mao, -L.E * .55 + Z * .15 - L.F * .75, un(-L.E * .92 + L.F * .38 - Z * .10), -Z, pose='mesa', ombro=6); A.M = mistura(A, Ma, A.M, u)
        z = float(curva(t, [(3.7, 0), (4.35, 1), (5.35, 1), (6.05, 0)]))                                      # esfrega a testa com a outra mão
        if z > 0: p = olhos_agora(A, L) + L.F * .040 + L.E * (.035 + .012 * math.sin(t * 7)) + Z * .045; Ma = A.M.copy(); A.braco('l', p - un(-L.E * .75 + Z * .55) * .085, L.E * .75 - Z * .75 + L.F * .25, un(-L.E * .75 + Z * .55), -L.F, pose='mesa', ombro=6); A.M = mistura(A, Ma, A.M, z)
    A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .12), (1.7, .25), (2.4, .45), (3.8, .40), (4.4, .85), (5.2, .85), (5.7, .15), (6.5, .22)], 1.0, 3.2, 6.1, rapido=.12); chaves(A, 'boca', [(0, .05), (1.8, .16), (2.6, .12), (4.6, .04), (6.5, .07)]); sobrancelhas(A, [(0, .3), (1.8, .9), (3.8, .6), (6.5, .7)], [(1.6, .1), (2.0, .5), (3.6, .1)]); chaves(A, 'dia3', [(0, .35), (6.5, .5)]); chaves(A, 'mouth-depression', [(0, 0), (4, .3), (6.5, .4)])
    CA = Vector((.86, 2.93, 1.30))
    for t, o in ((0, (1.0, 2.6, .9)), (1.4, (1.3, 2.8, .3)), (1.9, tuple(mao)), (3.7, tuple(mao)), (4.5, CA), (6.5, CA)): A.olhar(int(round(t * 24)), Vector(o))
    A.estado(0, .2, .2); pano(A, cache, 'b4'); R = [Vector(olhos(A, L, pose, f / 24)) for f in range(N)]; m0 = Vector(mao)
    for f in range(N):
        t = f / 24; g = 5.5 * math.sin(t * 2 * math.pi / 3.1 + .4)
        if f < B: c = CA + Vector((.03 * math.sin(t * 2), .03 * math.cos(t * 1.7), 0)); E.cam(f, c, Vector((2.16, 1.66, 1.10)), 31, (R[f] - c).length, 2.8, g)
        elif f < C: k = (f - B) / (C - 1 - B); c = m0 + Vector((-.44 + .05 * k, .30, .26)); E.cam(f, c, m0 + Vector((.02, .0, -.005)), 50, (m0 - c).length, 2.8, g * .7)
        else: k = suave((f - C) / (N - 1 - C)); c = CA + Vector((.20 * k, -.18 * k, .0)); E.cam(f, c, Vector((2.26, 1.62, 1.16)), 33, (R[f] - c).length, 2.8, g * (1 - k) * .7)
    E.corta(B, C)
def olhos_agora(A, L): i = A.ix['head']; p0 = np.append(L.o + rot(Z, L.giro) @ np.asarray(A.D['olho'], float), 1.0); return (A.M[i] @ np.linalg.inv(A.R0[i]) @ p0)[:3]
# ---------------------------------------------------------------- b6: "E ele não bebeu nada, só não dormiu." Olha o copo de leite, olha para você, dá de ombros
@E.cena('b6', 49)
def b6(cache):
    N = 49; noite(N, '18:30', reb=((2.25, 1.75, 1.75), (1.25, 3.0, 1.0), 6, .9, (1, .90, .80))); L = CAMA; A = E.ator((*L.pos, 0), L.giro); cp = ob.copo(.62); G = []
    def pose(A, t, grava=None):
        d = float(curva(t, [(1.00, 0), (1.28, 1), (1.66, 1), (2.0, .25)])); r = corpo(A, L, t, .605, frente=curva(t, [(0, 11), (.7, 9), (1.3, 5), (2, 6)]), baixa=curva(t, [(0, 20), (.42, 20), (.75, 1), (1.3, -2), (2, 0)]), vira=curva(t, [(0, -9), (.42, -9), (.78, 9), (2, 10)]), inclina=curva(t, [(0, -3), (.8, 2), (1.28, 11), (2, 7)]), resp=1.0); pes_sentado(A, L, frente=.37)
        A.braco('r', L(.285, -.150 - .03 * d, .845 + .025 * d), -L.E * .9 - Z * .8 - L.F * .2, un(L.F * .72 + L.E * .62 + Z * .05), un(L.E * .72 - L.F * .55 + Z * .02), pose=COPO, ombro=3 + 13 * d)
        nas_coxas(A, L, TOPO + .035, r, t, frente=.20, so='l')
        if d > 0: Ma = A.M.copy(); A.braco('l', L(.285, .265, .815), L.E * .7 - Z * .9 - L.F * .3, un(L.F * .75 + L.E * .55 + Z * .20), un(Z * .92 - L.F * .15), pose=CONVERSA, ombro=16 * d); A.M = mistura(A, Ma, A.M, d)
        if grava is not None: c, dd, n, la = palma(A, 'r'); z = un(la * .35 + Z); grava.append((c + n * .040 + dd * .006, dd, z))
    A.gravar(0, N - 1, lambda t: pose(A, t, G)); solta_objeto(G, cp); m = Vector(olhos(A, L, pose, .9)); C0 = Vector(em_volta(m, L, 14, 1, 1.18)); piscadas(A, [(0, .35), (.45, .35), (.75, .10), (2, .15)], .60, 1.85); chaves(A, 'boca', [(0, .04), (1.0, .05), (1.3, .10), (2, .05)]); chaves(A, 'mouth-depression', [(.9, 0), (1.3, .75), (1.7, .7), (2, .3)]); sobrancelhas(A, [(.9, 0), (1.3, .35), (2, .2)], [(0, .1), (.8, .2), (1.28, 1), (1.7, .9), (2, .35)]); chaves(A, 'dia3', [(0, .4), (2, .4)])
    for t, o in ((0, L(.32, -.10, .93)), (.45, L(.32, -.10, .93)), (.58, C0), (2, C0)): A.olhar(int(round(t * 24)), Vector(o))
    A.estado(0, .2, .2); pano(A, cache, 'b6', [(o, .004) for o in D.objects if o.name.startswith('cama_')]); filma(A, L, pose, N, lambda k, r, R: (C0 + (m - C0) * .06 * k + Vector((0, 0, -.06)), m + Vector((0, 0, -.13)), 42, 2.8, 0))
# ---------------------------------------------------------------- b7: "Por fora, é só um bocejo." O bocejo de quatro segundos, de muito perto, com lágrima
@E.cena('b7', 134)
def b7(cache):
    N = 134; noite(N, '19:40', reb=((2.10, 2.10, 1.70), (1.25, 3.0, 1.1), 5.0, .8, (1, .90, .80))); L = CAMA; A = E.ator((*L.pos, 0), L.giro); T = 1.05
    ab = lambda t: float(curva(t, [(T, 0), (T + .55, .28), (T + 1.35, .86), (T + 1.9, 1), (T + 2.7, 1), (T + 3.35, .22), (T + 3.75, 0)]))
    def pose(A, t):
        b = ab(t); r = corpo(A, L, t, .605, frente=7 - 4 * b, baixa=curva(t, [(0, 4), (T, 3), (T + 1.9, -11), (T + 2.7, -13), (T + 3.5, 5), (5.6, 3)]), vira=curva(t, [(0, 6), (T, 8), (T + 2, 3), (T + 2.7, 0), (5.6, 7)]), inclina=curva(t, [(0, 2), (T + 1.6, -4), (T + 2.8, -6), (T + 3.6, 3), (5.6, 5)]), resp=.8); pes_sentado(A, L, frente=.37); nas_coxas(A, L, TOPO + .035, r, t, frente=.215, ombro=2 + 9 * b)
    A.gravar(0, N - 1, lambda t: pose(A, t)); m = Vector(olhos(A, L, pose, 0)); C0 = Vector(em_volta(m, L, 13, 0, .80)); K = [T + x for x in (0, .3, .7, 1.1, 1.5, 1.9, 2.3, 2.7, 3.0, 3.35, 3.75)]
    chaves(A, 'boca', [(0, .03), (.7, .05)] + [(t, .03 + .72 * ab(t)) for t in K] + [(T + 3.95, .10), (T + 4.15, .03), (5.58, .05)]); chaves(A, 'pisca', [(0, .30), (.5, .32), (.62, 1), (.80, .30)] + [(t, .30 + .70 * min(1, ab(t) * 1.25)) for t in K] + [(T + 3.95, .55), (T + 4.1, 1), (T + 4.3, .35), (5.58, .40)]); chaves(A, 'bochecha', [(t, .62 * ab(t)) for t in K]); [chaves(A, f'eye-{l}-slit', [(t, .8 * ab(t)) for t in K]) for l in ('left', 'right')]; chaves(A, 'nariz-franze', [(t, .38 * ab(t)) for t in K]); chaves(A, 'mouth-compression', [(T + 3.7, 0), (T + 4.0, .5), (T + 4.3, .1)])
    sobrancelhas(A, [(0, .2)] + [(t, .2 + .45 * ab(t)) for t in K], [(0, .15)] + [(t, .15 + .5 * ab(t)) for t in K]); chaves(A, 'dia3', [(0, .45), (5.58, .55)]); A.olhar(0, C0)
    A.estado(0, .25, .25); lagrima(A, L, pose, N, [(T + 2.35, 0), (T + 3.3, .25), (T + 4.1, .62), (5.58, 1)]); pano(A, cache, 'b7', [(o, .004) for o in D.objects if o.name.startswith('cama_')])
    filma(A, L, pose, N, lambda k, r, R: (C0 + (m - C0) * .12 * suave(k), Vector(R[0]) * .5 + r * .5 + Vector((0, 0, -.028)), 80, 3.2, 0))
def lagrima(A, L, pose, N, desce, lado=1, x0=.036):
    """gota no canto do olho que escorre pela bochecha: desce = [(segundo, 0 na pálpebra .. 1 no queixo)]"""
    me = A.O['corpo'].data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); ol = np.asarray(A.D['olho'], float); C = []
    for k in np.linspace(0, 1, 14):                                                                  # caminho sobre a pele, do olho para a bochecha
        z = ol[2] - .0125 - .046 * k; x = lado * (x0 + .006 * k); d = (V[:, 0] - x) ** 2 + (V[:, 2] - z) ** 2; i = np.argsort(d)[:60]; i = i[V[i, 1] < V[i, 1].min() + .006][:5]; C.append(np.array([x, V[i, 1].mean() - .0006, z]))
    C = np.array(C); r = ob.raiz('lagrima'); ob.funde('lg_gota', [((0, 0, 0), (.0019, .0013, .0025), 0), ((0, .0002, .0026), (.0010, .0009, .0024), 0)], ob.vidro('agua', (240, 249, 250), .0), voxel=.0003, alisa=3); ob.fim(r); i = A.ix['head']; t0 = desce[0][0]
    for f in range(N):
        t = f / 24; u = float(curva(t, desce)) * (len(C) - 1); j = min(int(u), len(C) - 2); p = C[j] + (C[j + 1] - C[j]) * (u - j); A.zera(); pose(A, t); p = (A.M[i] @ np.linalg.inv(A.R0[i]) @ np.append(L.o + rot(Z, L.giro) @ p, 1))[:3]
        r.location = p; r.scale = (max(.001, float(curva(t, [(t0 - .05, 0), (t0 + .5, 1)]))),) * 3; r.rotation_euler = (0, 0, math.radians(L.giro)); r.keyframe_insert('location', frame=f); r.keyframe_insert('scale', frame=f)
# ---------------------------------------------------------------- b8: "E esse é o dia fácil." Apaga o abajur, deita a cabeça na mesa; lá fora, no jardim, dois pontos acendem
@E.cena('b8', 92)
def b8(cache):
    N = 92; L = Lugar((2.165, 2.42), 90); s = noite(N, '23:59', reb=((.6, 1.1, 2.0), (2.3, 2.4, .9), 6, .9, (.80, .88, 1)), cabeceira=2.5); q.relogio('23:59', 0); q.relogio('24:00', 14); x0 = s['expo']; CADEIRA(L, 0); E.move('caderno', (2.86, 2.30, .715), -80); E.move('lum_mesa', (2.80, 2.98, .715), 236); A = E.ator((*L.pos, 0), L.giro)
    E.falha('mesa', [(0, 15), (20, 0)]); E.exposicao([(0, x0), (19, x0), (32, x0 + .45), (N - 1, x0 + .55)])
    def pose(A, t):
        k = float(curva(t, [(.95, 0), (1.75, .85), (2.15, 1)])); r = corpo(A, L, t, .500, frente=8 + 33 * k, lado=curva(t, [(0, 5), (.8, 6), (1.6, -2), (3.8, -3)]), torce=curva(t, [(0, 4), (.8, 8), (1.6, 0)]), baixa=curva(t, [(0, 8), (.9, 12), (2.1, 60), (3.8, 60)]), vira=curva(t, [(0, 14), (.8, 16), (1.3, 0), (2.1, -28), (3.8, -30)]), inclina=curva(t, [(0, 3), (1.3, 0), (2.1, -16), (3.8, -18)]), resp=1.1, ritmo=3.6); pes_sentado(A, L, frente=.335)
        A.braco('r', (2.60, 2.375, .768), -L.E * .9 - L.F * .15 - Z * .25, un(L.E * .85 + L.F * .50), -Z, pose='mesa', ombro=3); A.braco('l', (2.655, 2.52, .785), L.E * .9 - Z * .25 - L.F * .1, un(-L.E * .88 + L.F * .42), -Z, pose='mesa', ombro=3)
        w = float(curva(t, [(0, .6), (.35, 1), (.92, 1), (1.45, 0)]))                                         # a mão esquerda no botão do abajur
        if w > 0: Ma = A.M.copy(); A.braco('l', (2.70, 2.83, .775), L.E * .5 - Z * .8 - L.F * .2, un(L.F * .75 + L.E * .65), un(-Z * .8 - L.E * .3), pose=PINCA, ombro=5); A.M = mistura(A, Ma, A.M, w)
    A.gravar(0, N - 1, lambda t: pose(A, t)); chaves(A, 'pisca', [(0, .45), (.9, .5), (1.7, .8), (2.2, 1), (3.8, 1)]); chaves(A, 'boca', [(0, .03), (2.2, .08), (3.8, .10)]); chaves(A, 'dia3', [(0, .6)]); A.olhar(0, (2.80, 2.95, .95)); A.olhar(24, (2.80, 2.95, .95)); A.olhar(36, (2.8, 2.4, .73))
    E.presenca([(0, (7.4, 2.25, -.25))], 90, olhos=[(0, 0), (68, 0), (73, 1), (83, 1), (85, .05), (87, 1), (N - 1, 1)], corpo=False); D.objects['presenca'].scale = (1.5,) * 3
    A.estado(0, .3, .3); pano(A, cache, 'b8', [(o, .004) for o in D.objects if o.name.startswith('cd_')]); c = Vector((-.30, .55, 1.52))
    for f in range(N): k = f / (N - 1); E.cam(f, c + Vector((.10 * k, .04 * k, 0)), Vector((2.9, 2.18, 1.06)), 27, 2.95, 4.0, 0)
