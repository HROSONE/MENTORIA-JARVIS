"""RUA ÀS 3 DA MANHÃ (dia 4). e1, e2 e e4 = relato real do Randy Gardner, sempre de costas ou em sombra; e5 = estádio imaginado; e6 e e7 = Henrizinho.
Calçada larga ao longo de Y (a rua foge para -Y); muro de tijolo em x = 2,3 (esquerda da imagem), asfalto em x < -1,7."""
import bpy, math, numpy as np
from mathutils import Vector
import estudio as E, quarto as q, cenarios as K, atuar, objetos as ob
from atuar import curva, un, rot, suave
from poses import *
from poses import _D
from cenas_dia1 import chaves, pano, filma
from cenas_dia1b import sobrancelhas
from cenas_1963 import ESTUDANTE
V = lambda *a: np.array(a, float); D = bpy.data
POSTES = [(-1.42, .6), (-1.42, -10.2), (-1.42, -21), (-1.42, -32)]; ALT = 3.42
def esconde(A, z=-40): A.M[:, 2, 3] += z                                              # figurante fora de cena: some para debaixo do chão
def rua(neblina=.036, muro=2.30, placa=True, postes=POSTES, forca=(300, 460, 460, 460)):
    s = K.novo(.22, neblina=neblina, cor_neblina=(.016, .022, .034), ceu='qwantani_night_puresky', forca=.05, cor=(.5, .7, 1)); asf = q.mat('asfalto', (60, 60, 64), .62, tex=K.TEX + 'asfalto.jpg', escala=2.2, spec=.5); cal = q.mat('calcada', (140, 138, 132), .82, tex=K.TEX + 'calcada.jpg', escala=1.35); tij = q.mat('tijolo', (142, 84, 68), .85, tex=K.TEX + 'tijolo.jpg', escala=1.05); cm = K.cor('concreto', (128, 126, 120), .85)
    q.caixa('asfalto', (-6.2, -16, -.19), (9, 56, .1), asf, bisel=0); q.caixa('calcada', (.32, -16, -.07), (4.0, 56, .14), cal, bisel=0); q.caixa('meio_fio', (-1.72, -16, -.065), (.14, 56, .15), cm, bisel=.012); q.caixa('calcada2', (-10.4, -16, -.07), (2.6, 56, .14), cal, bisel=0); [q.caixa('faixa_rua', (-5.4, 6 - i * 5, -.138), (.14, 2.4, .004), K.cor('tinta_rua', (196, 178, 96), .7), bisel=0) for i in range(8)]
    if muro:
        q.caixa('muro', (2.44, -16, muro / 2), (.24, 56, muro), tij, grao='y', bisel=0); q.caixa('muro_topo', (2.44, -16, muro + .04), (.36, 56, .09), cm, bisel=.01)
    r = np.random.default_rng(5); es = K.cor('casa_longe', (38, 42, 50), .9)
    for i in range(7):
        y = 2 - i * 7.4; h = r.uniform(3.2, 5.2); q.caixa('casa', (-14.6, y, h / 2), (5, 6.0, h), es, bisel=0); q.caixa('telhado', (-14.6, y, h + .35), (5.6, 6.5, .7), es, bisel=.3)
        if i in (1, 4): K.quadro('tela_janela%d' % i, 1.0, 1.2, K.tela('luz_janela_%d' % i, None, 1.2, (255, 190, 110)), (-12.05, y - 1, 1.9), (0, 0, 90))
    for i, (x, y) in enumerate(postes):
        K.modelo('street_lamp_01', (x, y, 0), 90, 1.0, f'poste{i}'); g = q.torno(f'tela_lamp{i}', [(0, -.075), (.055, -.05), (.075, 0), (.055, .05), (0, .075)], K.tela(f'luz_lamp{i}', None, 26, (255, 196, 120)), 24, (x, y, ALT)); g['on'] = 1.0; K.luz(f'luz_poste{i}', 'ponto', (x + .0, y, ALT - .16), forca[i], (1, .74, .44), raio=.10)
    K.luz('luz_lua', 'area', (3, 6, 7), 330, (.50, .66, 1), (0, -4, 0), 4, reflete=False)
    if placa: parada((-.95, -7.6), 0)
    return s
def parada(xy, giro):
    """placa de rua octogonal (sem texto de marca): poste e chapa vermelha com borda branca"""
    v = q.vazio('placa', (*xy, 0)); q.PAI[0] = v; me = K.cor('ferro_placa', (112, 116, 118), .4, 1); q.caixa('pl_poste', (0, .03, 1.02), (.05, .04, 2.04), me); m1, m2 = K.cor('pl_verm', (168, 26, 24), .35), K.cor('pl_bra', (232, 232, 226), .4)
    for rr, y, m in ((.36, 0, m2), (.33, -.004, m1), (.36, .012, me)): o = K.disco('pl_chapa', rr, m, (0, y, 2.02), (0, 0, 180 if y > .01 else 0), seg=8, aneis=1); o.rotation_euler.y = math.radians(22.5)
    q.PAI[0] = None; v.rotation_euler.z = math.radians(giro); return v
# ------------------------------------------------------------ e1: a placa vira uma pessoa; a pessoa vira só a cabeça; ele pisca: é a placa
@E.cena('e1', 247)
def e1(cache):
    s = rua(); D.objects['placa'].rotation_euler.z = math.radians(180); PL = [o for o in D.objects['placa'].children]; TR, VO = 130, 224; A = K.Gente(ESTUDANTE['arq'], (1.0, .1, 0), 0, ESTUDANTE['altura'], ESTUDANTE['cores']); P = K.Gente('homem_1935', (-.95, -7.6, 0), 90, 1.92, dict(roupa=(.10, .10, .11, .8), corpo=(.55, .55, .55, .5), cabelo=(.2, .2, .2, .9)))
    [K.some(o, [(0, 1), (TR, 0), (VO, 1)]) for o in PL]
    def pa(t):
        w = 1.0 - suave(min(1, t / 2.2)); A.em_pe(t, (1.0, -.05 + .34 * w), 0, frente=2, cabeca=(float(curva(t, [(0, 10), (2.6, 8), (3.6, -3), (10, -3)])), float(curva(t, [(0, 12), (2.8, 10), (3.8, -9), (10, -9)])), float(curva(t, [(0, 0), (5.6, 0), (6.6, 7), (10, 6)])))); [A.solto(l, abre=10, frente=5 + 3 * w, dobra=18) for l in 'lr']
        z = float(curva(t, [(8.75, 0), (9.15, 1), (9.55, 1), (10.1, 0)]))                        # esfrega os olhos na hora em que ela some
        if z > 0:
            from captura import mistura
            Ma = A.M.copy(); h = A.P('head') + V(-.03, -.13, .075); A.braco('r', h - un(V(.45, -.15, .85)) * .10, un(V(-.9, -.2, -.6)), un(V(.45, -.15, .85)), un(V(0, 1, .1)), 'mesa'); A.M = mistura(A, Ma, A.M, z)
    A.gravar(0, 246, pa); P.gravar(0, 246, lambda t: (P.em_pe(0, (-.95, -7.6), 82, frente=0, cabeca=(4, 0, 0), vivo=.0), P.cabeca(float(curva(t, [(6.0, 2), (8.9, 6)])), float(curva(t, [(6.35, 0), (9.1, 78)])), float(curva(t, [(7.0, 0), (9.1, -14)]))), [P.solto(l, abre=6, frente=0, dobra=4) for l in 'lr'], None if TR <= round(t * 24) < VO else esconde(P)))
    for i in (0, 1):                                                                                                # o poste pisca na troca
        o, l = D.objects[f'tela_lamp{i}'], D.objects[f'luz_poste{i}']; w0 = l.data.energy; Fk = [(0, 1), (TR - 9, .15), (TR - 7, 1), (TR - 3, .05), (TR + 3, 1), (VO - 3, .05), (VO + 3, 1)] if i else [(0, 1), (TR - 3, .4), (TR + 3, 1), (VO - 3, .4), (VO + 3, 1)]
        K.liga(o, Fk); K.energia(l, [(f, w0 * v) for f, v in Fk]); [setattr(k, 'interpolation', 'CONSTANT') for fc in l.data.animation_data.action.fcurves for k in fc.keyframe_points]
    for f in range(247): k = suave(f / 246); E.cam(f, (.12 - .06 * k, 4.4 - 1.25 * k, 1.50 + .04 * k), (-.18 - .22 * k, -7, 1.50), 48 + 5 * k, float(curva(f / 24, [(0, 4.6), (2.6, 4.5), (3.6, 12), (10.3, 11)])), 2.4)
    E.EXPO[:] = [(0, 1.0), (246, 1.1)]
# ------------------------------------------------------------ e2: no muro, a sombra dele usa capacete e ombreiras
def armadura(A, F):
    """capacete com grade e ombreiras que só existem na sombra"""
    m = K.cor('sombra_cap', (0, 0, 0)); r = q.vazio('sombra_cabeca'); q.PAI[0] = r; ob.funde('sombra_casco', [((0, .005, .085), (.148, .172, .165), 0)], m, voxel=.012, alisa=2); [q.tubo('sombra_grade', [(-.10, -.09, z), (-.075, -.20, z - .01), (0, -.235, z - .012), (.075, -.20, z - .01), (.10, -.09, z)], .008, m) for z in (.03, -.015, -.06)]; q.tubo('sombra_grade', [(0, -.215, .06), (0, -.238, .0), (0, -.21, -.08)], .008, m); q.PAI[0] = None
    r2 = q.vazio('sombra_ombros'); q.PAI[0] = r2; ob.funde('sombra_pads', [((s * x, 0, z), (a, .15, b), 0) for s in (-1, 1) for x, z, a, b in ((.10, .02, .14, .10), (.22, .03, .14, .105), (.315, -.005, .115, .10))] + [((0, .0, -.08), (.20, .16, .16), 0)], m, voxel=.014, alisa=3); q.PAI[0] = None
    for f, (h, hq, o) in enumerate(F): prende(r, h, hq[0], hq[2], f); prende(r2, o[0], o[1], o[2], f)
@E.cena('e2', 175)
def e2(cache):
    s = rua(neblina=.022, muro=3.5, placa=False, postes=POSTES[1:3], forca=(260, 260)); A = K.Gente(ESTUDANTE['arq'], (.35, -.9, 0), 62, ESTUDANTE['altura'], ESTUDANTE['cores']); G = []; K.luz('luz_farol', 'foco', (-2.3, .15, .50), 620, (1, .86, .66), (2.3, -1.7, 1.75), cone=80, borda=.35, raio=.05)
    def pose(t):
        a = float(curva(t, [(0, .1), (1.2, .1), (2.2, 1), (4.6, .8), (5.1, 1), (7.3, .75)])); b = math.sin(t * 5.2) * (.4 + .6 * a); ind = float(curva(t, [(4.6, 0), (5.1, 1), (6.6, 1), (7.1, 0)])); A.em_pe(t, (.35, -.9), 62, frente=2 + 3 * ind, cabeca=(-2 - 3 * a + 3 * b * .3, 38 * math.sin(t * 1.25 + .5) + (22 * math.sin(t * 7.5) if t > 5.4 else 0) * ind, 3 * b)); L = A.E; F = A.F
        A.solto('l', abre=22 + 14 * a, frente=22 + 18 * a + 8 * b, dobra=52 + 26 * a + 10 * b, afasta=8); A.solto('r', abre=22 + 14 * a, frente=22 + 18 * a - 8 * b, dobra=52 + 26 * a - 10 * b, afasta=8)
        if ind > 0:                                                                                               # bate com a mão no peito: "eu?!"
            from captura import mistura
            Ma = A.M.copy(); p = A.P('spine_03') + F * (.155 + .05 * abs(math.sin(t * 6))) - V(0, 0, .04) - L * .03; A.braco('r', p - un(L * .85 + V(0, 0, .35)) * .08, un(-L * .9 - V(0, 0, .7)), un(L * .85 + V(0, 0, .35)), -F, 'mesa'); A.M = mistura(A, Ma, A.M, ind)
        i = A.ix['head']; H = A.M[i] @ np.linalg.inv(A.R0[i]); R = H[:3, :3] @ rot([0, 0, 1], 62); oe, od = A.P('upperarm_l'), A.P('upperarm_r'); c = (oe + od) / 2 + V(0, 0, .045); x = un(oe - od); G.append((A.P('head') + R[:, 2] * .035 - R[:, 1] * .015, R.T, (c, x, un(np.cross(np.cross(x, V(0, 0, 1)), x)))))
    A.gravar(0, 174, pose); armadura(A, G)
    for f in range(175): k = suave(f / 174); E.cam(f, (-1.55 + .15 * k, 1.85 - .25 * k, .46 + .06 * k), (1.95, -1.75, 1.62), 25 + 2 * k, 4.8, 4)
    E.EXPO[:] = [(0, .8)]
# ------------------------------------------------------------ e4: a faixa invisível aperta a cabeça; as luzes da rua ganham halo
@E.cena('e4', 132)
def e4(cache):
    C = 78; s = rua(neblina=.062, placa=False, postes=[(-1.42, -4.4), (-1.42, -12), (-1.42, -20), (-1.42, -28)]); A = K.Gente(ESTUDANTE['arq'], (.35, 0, 0), 0, ESTUDANTE['altura'], ESTUDANTE['cores'])
    def pose(t):
        w = float(curva(t, [(.0, 0), (.75, 1), (5.5, 1)])); ap = .006 * math.sin(t * 5.2); A.em_pe(t, (.35, 0), 0, frente=2 + 7 * w, cabeca=(6 + 15 * w + 1.5 * math.sin(t * 5.2), 0, 5 * math.sin(t * 1.4) * w)); i = A.ix['head']; H = A.M[i] @ np.linalg.inv(A.R0[i]); R = H[:3, :3]; h = A.P('head'); Ma = A.M.copy(); [A.solto(l, abre=11, frente=6, dobra=20) for l in 'lr']; Mb = A.M.copy()
        for l, sx in (('l', 1), ('r', -1)): c = h + R @ V(sx * (.096 - ap), .012, .098); e = R @ un(V(-sx * .30, .32, .90)); A.braco(l, c - e * .085, un(V(sx * 1, -.25, -.35)), e, R @ un(V(-sx * 1, 0, -.2)), dict(index=(8, 16, 10), middle=(10, 16, 10), ring=(12, 18, 12), pinky=(14, 20, 14), polegar=.15, leque=9))
        from captura import mistura; A.M = mistura(A, Mb, A.M, w)
    A.gravar(0, 131, lambda t: (pose(t), None if t * 24 < C - .5 else esconde(A)))
    for f in range(132):
        t = f / 24
        if f < C: k = f / (C - 1); E.cam(f, (.52 - .05 * k, 1.42 - .30 * k, 1.66), (.31, -.2, 1.56), 48, 1.42 - .27 * k, 2.2)
        else: k = (f - C) / (131 - C); g = .5 + .5 * math.sin((t - 3.3) * 4.4); E.cam(f, (.25 + .03 * math.sin(t * 2.3), -.6, 1.62 + .02 * math.sin(t * 1.7)), (-.98, -4.4, 2.95), 34 + 3 * k, .55 + 1.1 * g, 1.6, 2.5 * math.sin(t * 1.9))
    E.corta(C); E.EXPO[:] = [(0, .9), (C - 1, .9), (C, .75)]
# ------------------------------------------------------------ e6: assina o poste, devolve a caneta, agradece à rua vazia
def caneta():
    r = ob.raiz('caneta'); q.torno('cn_corpo', [(0, -.062), (.0012, -.060), (.0040, -.048), (.0044, .058), (.003, .066), (0, .066)], K.cor('caneta', (18, 26, 74), .3), 20); q.caixa('cn_clipe', (.0052, 0, .045), (.0014, .003, .034), K.cor('cromo', (210, 212, 214), .2, 1)); return ob.fim(r)
@E.cena('e6', 168)
def e6(cache):
    N = 168; s = rua(neblina=.035, placa=False); PX = V(-1.42, .6, 0); L = Lugar((-1.06, .71), 288); A = E.ator((*L.pos, 0), L.giro); cn = caneta(); G = []; K.luz('luz_reb', 'area', (-3.0, 3.0, 2.3), 34, (1, .90, .78), (-1, .7, 1.1), 1.2, reflete=False); K.luz('luz_reb2', 'area', (1.1, 2.9, 2.2), 18, (.86, .90, 1), (-1, .6, 1), 1.4, reflete=False); T1, T2 = 2.5, 4.55
    from captura import mistura
    def pose(A, t, grava=None):
        k = float(curva(t, [(T2 - .15, 0), (T2 + .65, 1)])); of = float(curva(t, [(T1, 0), (T1 + .55, 1), (T2 - .55, 1), (T2, 0)])); rv = float(curva(t, [(T2 + .75, 0), (T2 + 1.15, 1), (T2 + 1.75, 1), (T2 + 2.3, 0)])); esc = 1 - float(curva(t, [(T1 - .3, 0), (T1, 1)]))
        r = corpo(A, L, t, .722, frente=curva(t, [(0, 9), (T1, 8), (T1 + .5, 3), (T2, 2)]) + 20 * rv, lado=2 * math.sin(t * 1.3), torce=70 * k * .45, baixa=curva(t, [(0, 12), (T1 - .2, 10), (T1 + .4, -9), (T2, -6), (T2 + .7, 0)]) + 24 * rv, vira=curva(t, [(0, -6), (T1, -4), (T2 - .1, -2), (T2 + .6, 34), (7, 32)]), inclina=curva(t, [(0, 8), (T1, 6), (T1 + .7, -5), (T2 + .8, 4)]), resp=1.0); pes_em_pe(A, L, abre=.10, dif=.03)
        b = PX + V(.045, .02, 1.12 - .012 * t); u = t * 7.0; p = b + V(0, .020 * math.sin(u) + .012 * (t - 1), .014 * math.sin(u * 1.9)) * esc; ofe = L(.31, -.10, 1.19)
        A.solto('r', abre=20, frente=8, dobra=26, afasta=6); Mb = A.M.copy(); al = p * (1 - of) + ofe * of; e = un(L.F * .80 + L.E * .42 + Z * .25); A.braco('r', al - e * .085 - L.E * .01, -L.E * .85 - Z * .85, e, un(L.E * .70 - L.F * .40 - Z * .5), pose=PINCA, ombro=5 + 5 * of); A.M = mistura(A, Mb, A.M, 1 - float(curva(t, [(T2 + .2, 0), (T2 + .9, 1)])))
        A.solto('l', abre=18, frente=8, dobra=24, afasta=6); Mb = A.M.copy(); ap = PX + V(.06, .06, 1.02); A.braco('l', ap - un(L.F * .7 - L.E * .3 + Z * .5) * .07, L.E * .9 - Z * .8, un(L.F * .7 - L.E * .3 + Z * .5), un(-L.E * .8 - L.F * .3), pose='mesa', ombro=4); A.M = mistura(A, Mb, A.M, float(curva(t, [(0, 1), (T1 - .1, 1), (T1 + .4, 0)])))
        ac = float(curva(t, [(T2 + 1.9, 0), (T2 + 2.3, 1)]))
        if ac > 0: mao_alta(A, L, 'l', (.10, .36, 1.34), un(Z + L.E * .25 * math.sin(t * 11)), un(L.E * .8 + L.F * .2), ABERTA, w=ac)
        if grava is not None: c, d, n, la = palma(A, 'r'); grava.append((A.P('index_03_r') * .5 + A.P('thumb_03_r') * .5, un(la), un(Z * .75 - L.F * .55 - L.E * .25)))
    A.gravar(0, N - 1, lambda t: pose(A, t, G)); [prende(cn, p + z * .028, x, z, f) for f, (p, x, z) in enumerate(G)]; piscadas = [(0, .15), (1.2, .15), (1.3, 1), (1.42, .15), (3.4, .1), (3.5, 1), (3.62, .1), (5.6, .2), (5.8, .6), (6.4, .15), (7, .1)]; chaves(A, 'pisca', piscadas); chaves(A, 'mouth-corner-puller', [(0, .35), (T1, .3), (T1 + .5, .75), (7, .8)]); chaves(A, 'boca', [(0, .04), (T1 + .5, .12), (T2, .06), (T2 + 1, .14), (7, .10)]); sobrancelhas(A, [(0, .1), (T1 + .5, .5), (7, .4)], []); chaves(A, 'dia4', [(0, .8)])
    for t, o in ((0, PX + V(.05, .02, 1.12)), (T1 - .1, PX + V(.05, .02, 1.12)), (T1 + .35, PX + V(0, 0, 1.75)), (T2, PX + V(0, 0, 1.7)), (T2 + .5, V(.6, 3.0, 1.3)), (7, V(.4, 3.2, 1.25))): A.olhar(int(round(t * 24)), Vector(o))
    A.estado(0, .5, .5); pano(A, cache, 'e6')
    C = round((T2 + .35) * 24)
    for f in range(N):
        if f < C: k = suave(f / (C - 1)); E.cam(f, (-3.55 + .22 * k, 2.75 - .15 * k, 1.22), (-1.10, .62, 1.16), 38, 3.1 - .25 * k, 2.8)
        else: k = (f - C) / (N - 1 - C); E.cam(f, (.95 - .06 * k, 4.6 - .22 * k, 1.05), (-1.0, .0, 1.22), 33, 4.2 - .2 * k, 2.8)
    E.corta(C); E.EXPO[:] = [(0, .85)]
# ------------------------------------------------------------ e7: o sorriso de quem tem certeza; o riso perde a graça
@E.cena('e7', 74)
def e7(cache):
    N = 74; s = rua(neblina=.035, placa=False); L = Lugar((-.62, .9), 190); A = E.ator((*L.pos, 0), L.giro); K.luz('luz_rosto', 'area', (.35, 2.6, 1.9), 13, (1, .86, .70), (-.6, .9, 1.25), .7, reflete=False)
    def pose(A, t): r = corpo(A, L, t, .722, frente=2, baixa=curva(t, [(0, 2), (1.2, 0), (3, 3)]), vira=curva(t, [(0, -4), (1.5, 0), (3, 1)]), inclina=curva(t, [(0, 7), (1.6, 5), (3, 1)]), resp=1.0); pes_em_pe(A, L); [A.solto(l, abre=17, frente=8, dobra=24, afasta=6) for l in 'lr']
    A.gravar(0, N - 1, lambda t: pose(A, t)); m = Vector(olhos(A, L, pose, .5)); C0 = Vector(em_volta(m, L, 6, 0, .95)); chaves(A, 'mouth-corner-puller', [(0, .85), (1.3, .8), (2.4, .18), (3.05, .02)]); chaves(A, 'bochecha', [(0, .35), (1.3, .3), (2.5, .02)]); chaves(A, 'boca', [(0, .14), (1.3, .10), (2.5, .05), (3.05, .07)]); chaves(A, 'pisca', [(0, .18), (.7, .18), (.8, 1), (.93, .16), (2.2, .10), (3.05, .12)]); sobrancelhas(A, [(0, .15), (1.6, .3), (2.8, .75)], [(0, .35), (1.4, .3), (2.6, .05)]); chaves(A, 'dia4', [(0, .85)]); chaves(A, 'mouth-depression', [(1.6, 0), (3.05, .22)]); A.olhar(0, C0); A.olhar(40, C0); A.olhar(56, C0 + Vector((.10, 0, -.02))); A.olhar(73, C0 + Vector((.12, 0, -.03)))
    A.estado(0, .5, .5); pano(A, cache, 'e7'); filma(A, L, pose, N, lambda k, r, R: (C0 + (m - C0) * .24 * suave(k), m + Vector((0, 0, -.05)), 58, 2.2, 0)); E.EXPO[:] = [(0, .65)]
# ------------------------------------------------------------ e5: o estádio que só existe na cabeça dele: camisa 10
@E.cena('e5', 133)
def e5(cache):
    N = 133; s = K.novo(.35, neblina=.0035, cor_neblina=(.010, .014, .022), ceu='qwantani_night_puresky', forca=.05); gr = q.mat('gramado', (58, 122, 44), .95, tex=K.TEX + 'gramado.jpg', escala=7.0); q.caixa('grama', (0, -20, -.05), (110, 110, .1), gr, bisel=0); m = K.tela('tela_torcida', 'torcida.jpg', 1.5)
    for i in range(12):                                                                   # arquibancada em volta, inclinada
        a = math.radians(i * 30); c = V(math.sin(a) * 46, -math.cos(a) * 46 - 4, 9.5); o = K.quadro(f'tela_torcida{i}', 26, 17, m, tuple(c), (0, 0, 0)); o.rotation_euler = (math.radians(-28), 0, a)
        o2 = q.caixa('placar', (0, 0, 0), (25, .3, 1.0), K.cor('placa_campo%d' % (i % 2), ((24, 92, 58), (226, 190, 40))[i % 2], .5)); o2.location = (math.sin(a) * 37, -math.cos(a) * 37 - 4, .5); o2.rotation_euler = (0, 0, a)
    for i in range(6):                                                                    # torres de refletores
        a = math.radians(i * 60 + 18); c = V(math.sin(a) * 44, -math.cos(a) * 44 - 4, 24); v = q.vazio('torre%d' % i, tuple(c)); v.rotation_euler = (math.radians(24), 0, a); q.PAI[0] = v; [q.torno('tela_ref', [(0, -.02), (.62, -.02), (.62, .02), (0, .02)], D.materials.get('luz_ref') or K.tela('luz_ref', None, 60, (255, 250, 238)), 20, ((x - 2) * 1.6, 0, (z - 1) * 1.6), (math.pi / 2, 0, 0)) for x in range(5) for z in range(3)]; q.PAI[0] = None
    for i, (p, w, c) in enumerate((((-9, -8, 8), 1500, (1, .97, .90)), ((9, -9, 8), 1500, (1, .97, .92)), ((-7, 7, 6), 700, (.92, .96, 1)), ((7, 6, 6), 620, (1, .96, .88)))): K.luz(f'luz_ref{i}', 'area', p, w, c, (0, 0, 1), 2.0, reflete=False)
    L = Lugar((0, 0), 0); A = E.ator((0, 0, 0), 0); D.objects['camiseta']['camisa'] = K.TEX + 'camisa10.png'; T = 2.9
    def pose(A, t):
        u = float(curva(t, [(1.0, 0), (2.6, 1), (5.5, 1)])); r = corpo(A, L, t, .725, frente=curva(t, [(0, 4), (2.6, -5), (5.5, -6)]), baixa=curva(t, [(0, 9), (1.4, 0), (2.7, -11), (5.5, -9)]), vira=curva(t, [(0, 0), (1.2, 10), (2.6, -8), (4, 7), (5.5, 3)]), inclina=curva(t, [(0, 0), (3, 3), (5.5, -2)]), resp=2.0, ritmo=2.6); pes_em_pe(A, L, abre=.15, dif=.02)
        for l, sx in LADOS: A.solto(l, abre=19, frente=5, dobra=22, afasta=6); Mb = A.M.copy(); w = math.sin(t * 2.6 + sx); A.braco(l, L(.06 + .02 * w, sx * (.44 + .01 * w), 1.36 + .02 * w), L.E * sx * .5 - Z * .9 - L.F * .3, un(L.E * sx * .55 + Z * .85), un(L.F * .85 + Z * .25 - L.E * sx * .1), pose=ABERTA, ombro=16); from captura import mistura; A.M = mistura(A, Mb, A.M, u)
    A.gravar(0, N - 1, lambda t: pose(A, t)); chaves(A, 'mouth-corner-puller', [(0, .4), (3, .62), (5.5, .66)]); chaves(A, 'boca', [(0, .04), (3, .10), (5.5, .07)]); chaves(A, 'bochecha', [(0, .15), (3, .28)]); chaves(A, 'pisca', [(0, .1), (3.6, .12), (3.7, 1), (3.82, .12), (5.5, .15)]); sobrancelhas(A, [(3, .1)], [(0, .1), (3, .25)]); chaves(A, 'dia4', [(0, .8)]); A.olhar(0, (0, -9, 2.6)); A.olhar(80, (.6, -9, 2.8)); A.olhar(96, (.5, -3, 1.5)); A.olhar(132, (.45, -3, 1.4)); A.estado(0, .5, .5); pano(A, cache, 'e5'); R = [Vector(olhos(A, L, pose, f / 24)) for f in range(N)]
    for f in range(N):
        k = suave(f / (N - 1)); a = math.radians(172 - 158 * k); d = 1.75 - .30 * k; z = .72 + .30 * k; c = Vector((math.sin(a) * d, -math.cos(a) * d, z)); E.cam(f, c, Vector((0, 0, 1.02 + .14 * k)), 24 + 7 * k, (R[f] - c).length, 3.2)
    E.EXPO[:] = [(0, .1)]
