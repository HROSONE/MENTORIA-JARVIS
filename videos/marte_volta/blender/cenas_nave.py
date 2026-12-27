"""CENAS DA NAVE DE MARTE com o Henrizinho (24 quadros por segundo; os tempos são da narração final, palavras.json)
n1 janela: lata, Terra enorme, dedão, pontinho · n2 café de ontem · n3 banho, café, xícara, chega o áudio · n4 Marte cresce na janela · n5 manhã, almoço, noite · n6 botão e AGORA NÃO · n7 PODE IR e decolagem de Marte"""
import bpy, math, os, random, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, atuar, objetos as ob
from poses import *
from poses import _D
from captura import mistura
from cenas_dia1 import chaves
import mala as ML, cabine as CB
from cenas_cabine import mistura_, area, dedo, su
D = bpy.data; V = lambda *a: Vector(a); NV = os.path.dirname(os.path.abspath(__file__)) + '/tex/nv_'
def _tela(nome, arq, forca):
    n = 'tela_' + nome; m = D.materials.get(n)
    if m: return m
    m = q.emissor(n, (255, 255, 255), forca); nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = q.img(NV + arq + '.webp'); nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs['Emission Color']); return m
JAN = V(1.345, -.72, 1.42); LADO = 1
def fora(): [D.objects.remove(o) for o in list(D.objects) if o.name.startswith('vista_')]
def redonda(nome, arq, larg=.44, meio=(0, 0), x=1, forca=1.0):
    """vista da janela redonda: a imagem quadrada inteira tem `larg` metros; meio = ponto da imagem que cai no centro (m)"""
    n = 72; r = .212; P = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0) for k in range(n)]; me = D.meshes.new(nome); me.from_pydata(P, [], [tuple(range(n))]); u = me.uv_layers.new(name='UV')
    for l in me.loops: p = P[l.vertex_index]; u.data[l.index].uv = (.5 + (p[0] + meio[0]) / larg, .5 + (p[1] + meio[1]) / larg)
    o = q.obj(nome, me, _tela(nome, arq, forca)); c = V(x * 1.345, -.72, 1.42); CB.poe(o, c + V(-x * .030, 0, 0), V(0, x, 0) * 1, V(0, 0, 1)); return o
def frente(nome, arq, forca=1.0):
    o = q.plano(nome, [(-1.12, -.55, 0), (1.12, -.55, 0), (1.12, .55, 0), (-1.12, .55, 0)], _tela(nome, arq, forca), uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); CB.poe(o, V(0, CB.Y0 + .08, 1.60), V(1, 0, 0), V(0, 0, 1)); return o
def so_entre(o, a, b, N):
    """a peça só existe entre os segundos a e b (fora disso fica longe, embaixo do chão)"""
    p = o.location.copy(); L = [(0, a <= 0)] + [(int(round(x * 24)) + d, v) for x, d, v in ((a, -1, False), (a, 0, True), (b, -1, True), (b, 0, False)) if 0 < x < N / 24 + 1]
    for f, v in L: o.location = p if v else p + V(0, 0, -6); o.keyframe_insert('location', frame=f)
    for c in o.animation_data.action.fcurves:
        for k in c.keyframe_points: k.interpolation = 'CONSTANT'
def nave(N, gravidade=False, banco=False):
    s = K.novo(cubinho=.08, forca=0); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = 0; CB.monta(); banco and CB.banco(); fora(); s.gravity = (0, 0, -9.81 if gravidade else -1.2); q.ATUAL[0] = 'cabine'; q.PAI[0] = None; return s
def celular(nome, arqs, pos, giro, inclina=14, pe=True):
    """celular num suporte; arqs = [(imagem, de, até)]. Tela olhando para -Y antes do giro"""
    R = ob.raiz(nome); pr = CB.m_('cab_preto'); q.caixa(nome + '_c', (0, 0, 0), (.078, .009, .158), pr, 'z', .0035); T = []
    for k, (a, i, f) in enumerate(arqs): o = K.quadro(f'{nome}_t{k}', .071, .150, _tela(f'{nome}{k}', a, 1.15), (0, -.0049, 0)); T.append((o, i, f))
    if pe: q.caixa(nome + '_p', (0, .012, -.070), (.05, .03, .03), CB.m_('cab_laranja'), 'x', .004)
    ob.fim(R); R.location = pos; R.rotation_euler = (math.radians(-inclina), 0, math.radians(giro)); return R, T
def pisca_entre(T, N):
    for o, i, f in T: so_entre(o, i, f, N)
def corpo_solto(A, L, t, alt=.90, frente=4, pernas=(.10, .20), **k):
    """flutuando: sobe e desce devagar, pernas soltas e dobradas"""
    b = .010 * math.sin(t * .9) + .005 * math.sin(t * 1.7 + 1); r = corpo(A, L, t, alt + b, frente=frente, **k)
    for l, s in LADOS: d = .015 * math.sin(t * 1.0 + s); A.perna(l, L(-pernas[0] + d - .05 * (s > 0), s * .075, pernas[1] + (alt - .90) + b + .04 * (s > 0)), L.F * 1.0 + L.E * s * .18 - Z * .1, un(L.F * .45 - Z * .9 + L.E * s * .1), un(-L.F * .9 - Z * .45) if False else None)
    return r
def mola(A, l, p, L, F=(.6, .1, .7), pa=None, pose='solta', ombro=2, cot=(1, .2, .7)):
    s = 1 if l == 'l' else -1; A.braco(l, np.array(p, float), L.E * s * cot[0] - L.F * cot[1] - Z * cot[2], un(L.F * F[0] + L.E * s * F[1] + Z * F[2]), un(pa if pa is not None else L.F * .6 - L.E * s * .7), pose=pose, ombro=ombro)
def rosto(A, sorri=((0, .1),), boca=((0, .05),), pisca=(), ergue=((0, .1),), dentro=((0, .05),)):
    chaves(A, 'mouth-corner-puller', sorri); chaves(A, 'bochecha', [(t, .7 * v) for t, v in sorri]); chaves(A, 'boca', boca); P = [(0, .05)]
    for t in pisca: P += [(t - .08, .05), (t, 1), (t + .12, .05)]
    chaves(A, 'pisca', P)
    for l in ('left', 'right'): chaves(A, f'eyebrows-{l}-up', ergue); chaves(A, f'eyebrows-{l}-inner-up', dentro)
def veste(A, cache, nome): A.estado(0, 0, .1); os.environ.get('SEM_PANO') or A.vestir(cache + f'/{nome}.pc2'); A.ligar()
def media(RO, f, a, b, n=9): S = RO[max(a, f - n):min(b, f + n + 1)]; return sum(S, Vector()) / len(S)
JOIA = _D((58, 84, 40), (62, 88, 44), (64, 90, 44), (62, 88, 42), 0); JOIA['pol'] = [(.42, .86, .28), (.16, .98, .10), (.02, 1.0, -.06)]; JOIA['junta'] = dict(pinky=8, ring=3)
SEGURA_ = _D((30, 44, 24), (34, 48, 26), (38, 50, 28), (42, 52, 28), .62, 1)
def luzes(teto=46, frente_=18, azul=12, cor_f=(1, .94, .86)): return area('teto', (0, -.3, 2.2), (0, -.3, 0), teto, 1.6, (.94, .97, 1)), area('frente', (-.8, -1.5, 1.8), (.3, -.5, 1.2), frente_, .8, cor_f)
# ---------------------------------------------------------------- n1 (169.7–183.1): lata sem abrir a janela; Terra enorme; dedão; igual estrela
C1 = (0, 3.15, 5.45, 8.15, 11.1, 13.4); F1 = [round(x * 24) for x in C1]; Q1 = F1[-1]; L1 = Lugar((.60, -.74), 90)
def olho1(t): return V(.70, -.74, 1.42)
POL = V(1.02, -.7405, 1.434)                                                                     # onde a ponta do dedão tapa a Terra
def pose1(A, t):
    L = L1; per = su([(0, 0), (.5, 1), (1.2, .4), (1.7, 1), (2.4, .2), (3.1, 0)])(t); perto = su([(0, .02), (3.1, .02), (3.15, -.06), (5.4, .03), (5.45, -.05), (8.1, -.05), (8.15, .10), (13.4, .14)])(t)
    r = corpo_solto(A, L, t, .935, frente=4 + 5 * per, desloca=(perto, 0), baixa=su([(0, 2), (3.1, 0), (8.15, 0), (9.2, -8), (10, 7), (11, 2), (13.4, 4)])(t), vira=su([(0, 8), (3.1, 2), (8.15, 6), (9, -12), (10, 14), (11, 2), (13.4, 0)])(t), inclina=su([(0, 0), (3.2, 5), (5.4, -3), (8.2, 0), (12, 4), (13.4, 8)])(t))
    borda = lambda l, a, k=0: V(1.262 + .012 * k * (l == 'r'), -.72 + (.292) * math.cos(math.radians(a)) * (1 if l == 'l' else 1), 1.42 + .292 * math.sin(math.radians(a)))
    for l, s, a in (('l', 1, 12), ('r', -1, 168)):                                              # mãos na beirada da janela
        p = borda(l, a); d = un(L.F * .55 - L.E * s * .30 + Z * .75); mola(A, l, np.array(p) - d * .115 + L.E * s * .012 - L.F * .035, L, F=(.55, -.30, .75), pa=L.F, pose='mesa', cot=(.8, .15, .9), ombro=2 + 2 * per)
    v = su([(5.45, 0), (5.7, .1), (6.35, 1), (8.1, 1), (8.15, 0)])(t)
    if 5.4 <= t < 8.15:
        def joia():
            M0 = A.M.copy(); alvo = np.array(POL) + np.array([-.10 * (1 - v), .05 * (1 - v), -.30 * (1 - v)]); m = alvo - np.array([.03, 0, .10])
            for _ in range(5): A.M = M0.copy(); A.braco('r', m, -L.E * .75 - Z * .8, un(L.E * .92 + L.F * .38), un(-L.F * .92 + L.E * .38), pose=JOIA, ombro=2); p = A.P('thumb_03_r'); p = p + un(p - A.P('thumb_02_r')) * .012; m = m + (alvo - p)
        joia()
    return r
@E.cena('n1', Q1)
def n1(cache):
    N = Q1; s = nave(N); frente('fx', 'so_estrelas', .7); redonda('fxe', 'so_estrelas', x=-1); so_entre(redonda('jt', 'terra_inteira', .92, (-.06, .31), forca=1.7), 0, C1[2], N); so_entre(redonda('jl', 'terra_longe', .36, (0, 0), forca=1.8), C1[2], C1[3], N); so_entre(redonda('js', 'so_estrelas', .44, (0, 0), forca=1.2), C1[3], 99, N)
    A = E.ator((*L1.pos, 0), L1.giro); A.gravar(0, N - 1, lambda t: pose1(A, t)); RO = [Vector(olhos(A, L1, pose1, f / 24)) for f in range(N)]
    rosto(A, [(0, .02), (3.1, .05), (3.2, .35), (5.4, .6), (8.1, .4), (8.2, .10), (11, .02), (13.4, .0)], [(0, .03), (3.2, .14), (4.5, .22), (5.4, .1), (8.3, .04), (13.4, .06)], (1.1, 4.4, 9.4, 10.6, 12.4), [(0, .0), (3.2, .55), (5.4, .5), (8.2, .1), (9, .35), (13.4, .1)], [(0, .5), (3.1, .4), (3.2, .1), (8.2, .3), (11, .7), (13.4, .85)])
    for t, p in ((0, (1.34, -.60, 1.30)), (1.2, (1.34, -.90, 1.45)), (2.2, (1.34, -.7, 1.4)), (3.1, (1.8, -.7, 1.5)), (8.1, (1.9, -.72, 1.42)), (8.4, (2.6, -.2, 1.8)), (9.2, (2.6, -1.3, 1.2)), (10.1, (2.6, -.6, 1.6)), (10.9, (2.6, -.80, 1.46)), (13.4, (2.6, -.80, 1.46))): A.olhar(round(t * 24), p)
    veste(A, cache, 'n1'); te, fr = luzes(); jz = area('jz', (1.26, -.72, 1.42), (.6, -.72, 1.3), 1, .40, (.55, .75, 1)); la = area('lateral', (.35, .9, 1.9), (.7, -.7, 1.2), 14, .9, (1, .95, .88)); contra = area('contra', (.95, -1.75, 1.55), (.7, -.74, 1.3), 5, .5, (1, .9, .8))
    for a, b, w, tt, l_ in ((0, F1[1], 8, 46, 12), (F1[1], F1[2], 26, 30, 9), (F1[2], F1[3], 4, 44, 22), (F1[3], N, 1.6, 26, 7)):
        for f in (a, b - 1):
            for o, x in ((jz, w), (te, tt), (la, l_)): o.data.energy = x; o.data.keyframe_insert('energy', frame=f)
    for f in range(N):
        i = max(k for k in range(5) if f >= F1[k]); k = (f - F1[i]) / (F1[i + 1] - F1[i]); r = RO[f]; m = media(RO, f, F1[i], F1[i + 1])
        if i == 0: p, a, l, fo, ab = V(-.95 + .10 * k, .62 - .08 * k, 1.62), V(.86, -.74, 1.20), 25, r, 7
        elif i == 1: p, a, l, fo, ab = V(.16 + .06 * k, -.36, 1.60), V(1.20, -.74, 1.42), 34, V(1.34, -.72, 1.42), 5
        elif i == 2: p, a, l, fo, ab = V(.785, -.735, 1.425), V(1.34, -.722, 1.422), 27, POL, 8
        elif i == 3: p, a, l, fo, ab = V(1.20, -1.40, 1.47), V(.80, -.74, 1.42) * .4 + m * .6, 46, r, 4
        else: p, a, l, fo, ab = V(.30 + .22 * k, -.42 - .10 * k, 1.56 - .04 * k), V(1.32, -.73, 1.43), 38 + 6 * k, V(1.34, -.72, 1.42), 4
        E.cam(f, p, a, l, (Vector(fo) - p).length, ab)
    E.corta(*F1[1:-1])
# ---------------------------------------------------------------- n2 (195.6–198.2): "O café de hoje é o café de ontem"
Q2 = 66; L2 = Lugar((0, .10), 0); BOCA2 = V(0, -.075, 1.375)
def cafe_p(t):
    k = su([(0, 0), (1.55, .22), (2.12, 1)])(t); return V(.185, -.27, 1.455).lerp(BOCA2, k) + V(0, 0, .010 * math.sin(t * 2.4) * (1 - k))
def pose2(A, t):
    L = L2; r = corpo_solto(A, L, t, .90, frente=3 + 6 * su([(1.5, 0), (2.0, 1), (2.75, .3)])(t), baixa=su([(0, -6), (1.4, -4), (2.0, 2), (2.75, -2)])(t), vira=su([(0, 10), (1.5, 7), (2.0, 0)])(t), inclina=su([(0, 8), (1.4, 6), (2, 0)])(t))
    A.braco('r', L(.24 + .008 * math.sin(t * 1.6), -.20, 1.235), -L.E * .9 - Z * .7, un(L.F * .45 + Z * .75 + L.E * .25), un(L.E * .85 + L.F * .1), pose=SEGURA_, ombro=2); mola(A, 'l', L(.16, .30, 1.10 + .012 * math.sin(t * 1.3)), L, F=(.75, .25, .35), pa=-Z * .7 + L.F * .3 - L.E * .5); return r
def bolha(nome, r, m, sub=4):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); [setattr(f, 'smooth', True) for f in bm.faces]; uv = bm.loops.layers.uv.new('UV'); me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); return q.obj(nome, me, m)
def na_mao(A, l, afasta=.034):
    """centro de uma coisa segurada: no meio da palma, um pouco para fora dela"""
    c, d, n, la = palma(A, l); return c + n * afasta + d * .012, d, n, la
def sache(nome, tampa=True):
    R = ob.raiz(nome); K.quadro(nome + '_f', .085, .125, K.foto(nome + '_m', NV + 'cafe.webp', .30, .6), (0, -.0145, 0), curva=.010); K.quadro(nome + '_v', .085, .125, CB.m_('cab_metal'), (0, .0145, 0), (0, 0, 180), curva=.010)
    for x in (-.0425, .0425): q.caixa(nome + '_l', (x, 0, 0), (.004, .029, .125), CB.m_('cab_metal'), 'z', .0015)
    q.caixa(nome + '_b', (0, 0, .062), (.088, .029, .004), CB.m_('cab_metal'), 'x', .0015); q.caixa(nome + '_c', (0, 0, -.062), (.088, .029, .004), CB.m_('cab_metal'), 'x', .0015); q.tubo(nome + '_t', [(0, 0, .06), (0, 0, .085), (.004, -.004, .108)], .0042, CB.m_('cab_laranja'), 8); return ob.fim(R)
@E.cena('n2', Q2)
def n2(cache):
    N = Q2; s = nave(N); frente('fx', 'so_estrelas', .8); redonda('f1', 'so_estrelas'); redonda('f2', 'so_estrelas', x=-1); A = E.ator((*L2.pos, 0), L2.giro); A.gravar(0, N - 1, lambda t: pose2(A, t)); RO = [Vector(olhos(A, L2, pose2, f / 24)) for f in range(N)]
    A.zera(); pose2(A, 2.12); ih = A.ix['head']; BOCA2[:] = list(RO[51] + V(0, -.030, -.066)); R = sache('sc'); cf = K.cor('cafe_liq', (46, 22, 9), .05, spec=.8); b = bolha('bolha', .027, cf); go = [bolha(f'gota{k}', .0035 + .003 * (k % 3), cf, 3) for k in range(5)]; rd = random.Random(4); PG = [V(rd.uniform(-.02, .24), rd.uniform(-.42, -.26), rd.uniform(1.34, 1.6)) for _ in go]
    for f in range(N):
        t = f / 24; A.zera(); pose2(A, t); c, d, n, la = na_mao(A, 'r', .036); prende(R, c + la * .025, np.cross(la, -n) * -1, la, f); p = cafe_p(t); k = su([(1.95, 1), (2.14, .12)])(t); w = .10 * math.sin(t * 5.2); b.location = p if t < 2.16 else (0, 0, -4); b.scale = ((1 + w) * k, (1 - .06 * math.sin(t * 4.1)) * k, (1 - w) * k); b.rotation_euler = (t * .7, t * .5, 0); [b.keyframe_insert(x, frame=f) for x in ('location', 'scale', 'rotation_euler')]
        for o, g in zip(go, PG): o.location = g + V(.012 * math.sin(t + g.x * 40), 0, .012 * t); o.keyframe_insert('location', frame=f)
    for o in [b] + go: o['viva'] = 1
    ML.viva(('sc_',)); rosto(A, [(0, .0), (1.4, .05), (2.0, 0), (2.3, .1), (2.75, .55)], [(0, .03), (1.5, .06), (1.85, .55), (2.1, .55), (2.22, .02), (2.75, .02)], (.55, 2.45), [(0, .75), (1.4, .6), (2.0, .1), (2.75, .5)], [(0, .1), (1.4, .4), (2.3, .7), (2.75, .3)]); chaves(A, 'nariz-franze', [(0, .1), (1.3, .5), (2.0, .1), (2.35, .8), (2.75, .3)])
    for f in range(0, N, 4): A.olhar(f, cafe_p(f / 24) if f < 48 else (.2, -1.6, 1.45))
    veste(A, cache, 'n2'); luzes(44, 17); area('contra', (.9, .9, 1.9), (0, 0, 1.3), 14, .7, (.7, .85, 1))
    for f in range(N): k = f / (N - 1); r = RO[f]; m = media(RO, f, 0, N); p = V(.34 - .06 * k, -1.02 + .06 * k, 1.44); E.cam(f, p, m * .75 + V(.10, -.12, 1.38) * .25, 43, (r.lerp(cafe_p(f / 24), .5 if f < 50 else 0) - p).length, 6)
# ---------------------------------------------------------------- n3 (243.5–251): tomar banho, tomar café, lavar a xícara... "aí chega". "Tá sim, e você?"
C3 = (0, 1.75, 2.95, 4.75, 5.55, 7.6); F3 = [round(x * 24) for x in C3]; Q3 = F3[-1]; L3 = Lugar((.04, .30), 0)
def pose3(A, t):
    i = max(k for k in range(5) if t >= C3[k] - 1e-6); L = L3; u = t - C3[i]; g = 2 * math.pi
    r = corpo_solto(A, L, t, .90, frente=(5, 3, 8, 4, 4)[i], baixa=(4, -8, 12, 0, su([(0, 6), (.5, -2), (2, -4)])(u))[i] + (2 * math.sin(u * g * 2.6) if i == 0 else 0), vira=(-10, -6, 4, 0, su([(0, -18), (.45, 0), (2, 3)])(u))[i], inclina=(8 + 4 * math.sin(u * g * 2.6), 0, 4, 0, su([(0, 0), (1.2, 6), (2, 7)])(u))[i])
    if i == 0:                                                                                 # toalha esfregando a bochecha
        k = math.sin(u * g * 2.6); A.braco('r', L(.115 + .006 * k, -.150, 1.315 + .022 * k), -L.E * .9 - Z * .5 + L.F * .2, un(Z * .80 + L.E * .22 - L.F * .15), un(L.E * .85 - L.F * .45), pose='mesa', ombro=4); mola(A, 'l', L(.20, .26, 1.16), L, F=(.6, .1, .6), pa=-L.E * .8 + L.F * .2)
    elif i == 1: A.braco('r', L(.165, -.045, 1.235 + .006 * math.sin(u * 5)), -L.E * .8 - Z * .7, un(L.F * .15 + Z * .80 + L.E * .35), un(L.E * .5 - L.F * .55), pose=SEGURA_, ombro=3); mola(A, 'l', L(.16, .30, 1.06), L, pa=-L.E * .8)
    elif i == 2:                                                                               # xícara numa mão, paninho na outra
        k = u * g * 1.9; A.braco('l', L(.255, .100, 1.09), L.E * .9 - Z * .7, un(L.F * .55 - L.E * .55 + Z * .35), un(-L.E * .75 - L.F * .3 + Z * .1), pose=SEGURA_, ombro=2); A.braco('r', L(.235 + .012 * math.cos(k), -.150 + .012 * math.sin(k), 1.155 + .018 * math.sin(k)), -L.E * .9 - Z * .6, un(L.E * .80 + L.F * .35 - Z * .10), un(-Z * .55 + L.E * .3 + L.F * .5), pose='mesa', ombro=3)
    else: [mola(A, l, L(.20, s * .27, 1.10 + .012 * math.sin(t * 1.4 + s)), L, F=(.7, .0, .5), pa=-L.E * s * .7 - Z * .3) for l, s in LADOS]
    return r
@E.cena('n3', Q3)
def n3(cache):
    N = Q3; s = nave(N); frente('fx', 'so_estrelas', .8); redonda('f1', 'so_estrelas'); redonda('f2', 'so_estrelas', x=-1); A = E.ator((*L3.pos, 0), L3.giro); A.gravar(0, N - 1, lambda t: pose3(A, t)); RO = [Vector(olhos(A, L3, pose3, f / 24)) for f in range(N)]
    P0 = V(.47, -.14, 1.36); NC = V(-.75, -.66, 0); cel, T = celular('cel', [('cel_espera', 0, C3[3] + .22), ('cel_chegou', C3[3] + .22, 99)], P0, -math.degrees(math.atan2(.75, .66)), 0); pisca_entre(T, N); q.PAI[0] = None; q.tubo('haste', [P0 + V(.012, .012, -.05), P0 + V(.05, .05, -.09), (.80, .05, 1.20), (1.22, .10, 1.15)], .009, CB.m_('cab_trilho'), 10)
    R = sache('sc'); to = ML.dobrada('toalha', .15, .12, .020, (150, 200, 226), 1, 11); pa = ML.dobrada('pano', .11, .10, .014, (244, 200, 80), 1, 12); lo = CB.m_('cab_metal'); X = ob.raiz('xic'); az = K.cor('xic_azul', (60, 130, 190), .22, spec=.6); q.torno('xic_c', ob.apoio([(0, -.040), (.030, -.040), (.034, -.034), (.036, .038), (.0345, .040), (.033, .038), (.031, -.030), (0, -.031)], .0012), az, 64); q.tubo('xic_a', [(.034, 0, .024), (.056, 0, .020), (.058, 0, -.012), (.035, 0, -.022)], .0050, az, 12); ob.fim(X); ag = D.materials.get('cristal_133_gota') or K.cor('cristal_133_gota', (240, 249, 252), .02); rd = random.Random(8); go = [(bolha(f'gt{k}', .0025 + .0075 * rd.random() ** 2, ag, 3), V(rd.uniform(-.30, .34), rd.uniform(-.42, .16), rd.uniform(1.12, 1.62)), rd.uniform(0, 6), rd.uniform(-.05, .05), rd.uniform(.0, .06)) for k in range(34)]
    longe = (0, 0, -5)
    for f in range(N):
        t = f / 24; i = max(k for k in range(5) if f >= F3[k]); A.zera(); pose3(A, t)
        for o, k in ((to, 0), (R, 1), (X, 2), (pa, 2)):
            if i != k: o.location = longe; o.keyframe_insert('location', frame=f)
        if i == 0: c, d, n, la = na_mao(A, 'r', .020); prende(to, c + d * .02 + n * .004, d, n, f)
        if i == 1: c, d, n, la = na_mao(A, 'r', .036); prende(R, c + la * .025, np.cross(la, -n) * -1, la, f)
        if i == 2: c, d, n, la = na_mao(A, 'l', .043); prende(X, c, n, la, f); c, d, n, la = na_mao(A, 'r', .016); prende(pa, c + d * .02, d, n, f)
        for o, p, a, vx, vz in go: o.location = p + V(vx * t * .5 + .01 * math.sin(t * 2 + a), .01 * math.cos(t * 1.7 + a), vz * t * .5) if i in (0, 2) else longe; o.keyframe_insert('location', frame=f)
    for o, *_ in go: o['viva'] = 1
    ML.viva(('sc_', 'toalha', 'pano', 'xic_')); rosto(A, [(0, .35), (1.7, .4), (1.75, .1), (2.95, .15), (4.7, .1), (5.55, .05), (6.0, .55), (7.6, .75)], [(0, .05), (1.7, .04), (1.75, .16), (2.95, .16), (3.0, .03), (5.55, .10), (6.0, .22), (6.6, .08), (7.6, .10)], (.2, .75, 1.3, 2.3, 3.6, 5.8, 6.9), [(0, .1), (2.0, .3), (4.7, .1), (5.55, .75), (6.6, .35), (7.6, .25)], [(0, .1), (4.7, .3), (5.6, .8), (6.4, .45), (7.6, .35)])
    for t, p in ((0, (-.3, -1.2, 1.4)), (1.7, (-.3, -1.2, 1.4)), (1.75, tuple(P0)), (2.9, tuple(P0)), (2.96, (.1, -.10, 1.15)), (4.1, (.1, -.10, 1.15)), (4.3, tuple(P0)), (5.55, tuple(P0)), (7.6, tuple(P0))): A.olhar(round(t * 24), p)
    veste(A, cache, 'n3'); te, fr = luzes(44, 16); area('contra', (-.9, 1.3, 1.9), (0, .3, 1.3), 14, .7, (.7, .85, 1)); vd = area('verde', P0 + NC * .06, (0, .2, 1.4), 0, .16, (.45, 1, .72))
    for t, w in ((0, 0), (C3[3] + .2, 0), (C3[3] + .3, 1.6), (7.6, 1.6)): vd.data.energy = w; vd.data.keyframe_insert('energy', frame=round(t * 24))
    for f in range(N):
        i = max(k for k in range(5) if f >= F3[k]); k = (f - F3[i]) / (F3[i + 1] - F3[i]); r = RO[f]; m = media(RO, f, F3[i], F3[i + 1])
        if i < 3: p, a, l, fo, ab = V(.26 - .012 * k, -1.17, 1.38), V(.185, .10, 1.315), 31, r, 9
        elif i == 3: p, a, l, fo, ab = P0 + NC * (.40 - .02 * k) + V(.02, -.05, .02), P0, 42, P0, 4
        else: p, a, l, fo, ab = V(.36 - .04 * k, -.70 + .05 * k, 1.42), m + V(0, 0, -.03), 50, r, 4
        E.cam(f, p, a, l, (Vector(fo) - p).length, ab)
    E.corta(*F3[1:-1])
# ---------------------------------------------------------------- n4 (260.6–265.5): "Marte cresce na janela, e a nave vem rápido demais"
from cenas_cabine import BANCO, ALT, braco_
C4 = (0, 2.55, 4.95); F4 = [round(x * 24) for x in C4]; Q4 = F4[-1]
def tr4(t, k): return (math.sin(t * 61 + k * 2.1) * .5 + math.sin(t * 97 + k * 4.7) * .32 + math.sin(t * 37 + k) * .4) * su([(0, .0), (2.5, .35), (4.95, 1)])(t)
def pose4(A, t):
    L = BANCO; r = corpo(A, L, t, ALT, frente=-9 + .25 * tr4(t, 5), desloca=(-.055, 0), baixa=su([(0, -5), (2.5, -8), (4.95, -10)])(t) + .5 * tr4(t, 6), vira=.4 * tr4(t, 7) + su([(0, 6), (1.5, 0)])(t), resp=1.5, ritmo=2.1)
    for l, s in LADOS: A.perna(l, L(.43, s * .13, .10), L.F + L.E * s * .16 + Z * .5, L.F + L.E * s * .12); a, k = braco_(l, s, (.115, s * .305, .716 + .001 * tr4(t, 8)), sobe=-.12, ombro=3); A.braco(*a, **k)
    return r
def marte(N, r0, r1, c=(0, 1.60)):
    """Marte crescendo no janelão"""
    m = _tela('marte_g', 'marte_inteiro', 1.35); o = K.disco('marte_g', 1.0, m, (c[0], CB.Y0 + .086, c[1]), (0, 0, 180), seg=128); u = o.data.uv_layers.active.data
    for l in u: l.uv = (.5 + (l.uv[0] - .5) * .9868, .5 + (l.uv[1] - .5) * .9868)
    for f in range(N): k = f / (N - 1); r = r0 * (r1 / r0) ** k; o.scale = (r, 1, r); o.keyframe_insert('scale', frame=f)
    return o
@E.cena('n4', Q4)
def n4(cache):
    N = Q4; s = nave(N, banco=True); frente('fx', 'so_estrelas', .7); redonda('f1', 'so_estrelas'); redonda('f2', 'so_estrelas', x=-1); marte(N, .20, .62, (-.50, 1.62)); CB.solta((.80, -1.12, .52)); R, T = ML.mala(); R.location = (.80, -1.12, .52); q.PAI[0] = None; A = E.ator((0, 0, 0), 0); ped = CB.traje(A); CB.cintos(ped)
    A.gravar(0, N - 1, lambda t: pose4(A, t), pre=0, segura=0); RO = [Vector(olhos(A, BANCO, pose4, f / 24)) for f in range(N)]
    rosto(A, [(0, .05), (4.95, .0)], [(0, .06), (2.5, .16), (4.95, .28)], (1.1, 3.1), [(0, .5), (2.5, .75), (4.95, .85)], [(0, .3), (2.5, .5), (4.95, .8)])
    for t, p in ((0, (0, -2.2, 1.6)), (4.95, (0, -2.2, 1.55))): A.olhar(round(t * 24), p)
    A.estado(0, 0, .1); A.ligar(); te, fr = luzes(34, 17); mm = area('marte_l', (0, -2.0, 1.6), (0, 0, 1.0), 10, 1.1, (1, .60, .36))
    for f in range(N): t = f / 24; mm.data.energy = 14 + 70 * (t / 4.95) ** 1.5; mm.data.keyframe_insert('energy', frame=f); te.data.energy = 30 - 8 * t / 4.95; te.data.keyframe_insert('energy', frame=f)
    for f in range(N):
        t = f / 24; j = V(tr4(t, 11), tr4(t, 12), tr4(t, 13)) * .004
        if f < F4[1]: k = f / F4[1]; p, a, l, fo, ab = V(-.36 + .03 * k, .66 - .12 * k, 1.40), V(-.30, -2.2, 1.46), 25, V(0, -2.2, 1.6), 8
        else: k = (f - F4[1]) / (N - F4[1]); r = RO[f]; p, a, l, fo, ab = V(-.24, -1.16 + .10 * k, 1.30), V(0, -.03, 1.155), 44, r, 5
        E.cam(f, p + j, a + j * 2, l, (Vector(fo) - p).length, ab)
    E.corta(F4[1])
# ---------------------------------------------------------------- n5 (397.0–408.0): "Agora imagina esse dia. Você acorda esperando aquele áudio. De manhã, nada. Na hora do almoço, nada. De noite, só chiado."
C5 = (0, 1.75, 4.05, 5.45, 7.45, 11.0); F5 = [round(x * 24) for x in C5]; Q5 = F5[-1]; L5 = Lugar((0, 0), 0); P5 = V(.36, -.52, 1.02); N5 = V(-.26, -.60, .10)
def pose5(A, t):
    i = max(k for k in range(5) if t >= C5[k] - 1e-6); L = L5; u = t - C5[i]; w = su([(0, 0), (.35, 0), (.75, 1)])(u) if i == 1 else 0
    fr, ba, vi, inc = ((-12, -4, 14, 10), (-12 + 22 * w, -4 + 14 * w, 14 - 40 * w, 10 - 8 * w), (12, 12, -24, 2), (9, 13, -22, 9), (14, 19 + 6 * su([(0, 0), (2.6, 1)])(u), -18 + 8 * su([(1.0, 0), (2.4, 1)])(u), 7))[i]
    r = corpo(A, L, t, ALT, frente=fr, desloca=(-.055 + (.03 if i > 1 else .03 * w), 0), baixa=ba, vira=vi, inclina=inc, resp=(.7, 1.1, 1, 1, 1.4)[i], ritmo=3.6)
    for l, s in LADOS: A.perna(l, L(.36, s * .12, .10), L.F + L.E * s * .16 + Z * .5, L.F + L.E * s * .12)
    if i < 2: nas_coxas(A, L, ALT, r, t, frente=.20, abre=.12)
    elif i == 2: nas_coxas(A, L, ALT, r, t, frente=.27, abre=.11, ombro=4)
    elif i == 3:                                                                              # almoço: garfo parado no ar
        nas_coxas(A, L, ALT, r, t, frente=.24, abre=.12, so='l'); A.braco('r', L(.27, -.21, .925 + .010 * math.sin(u * 3)), -L.E * .9 - Z * .8, un(L.F * .45 + L.E * .55 + Z * .5), un(L.E * .5 - L.F * .7), pose=PINCA, ombro=2)
    else: nas_coxas(A, L, ALT, r, t, frente=.18, abre=.09, ombro=-2)
    return r
@E.cena('n5', Q5)
def n5(cache):
    N = Q5; s = nave(N, gravidade=True, banco=True); A = E.ator((0, 0, 0), 0); dia, noi = [], []
    for x in (1, -1): dia.append(redonda(f'd{x}', 'deserto', .62, (0, .05), x=x, forca=1.5)); noi.append(redonda(f'n{x}', 'deserto_noite', .62, (0, .05), x=x, forca=1.0))
    dia.append(frente('df', 'deserto', 1.5)); noi.append(frente('nf', 'deserto_noite')); [so_entre(o, 0, C5[4], N) for o in dia]; [so_entre(o, C5[4], 99, N) for o in noi]
    cel, T = celular('cel', [('cel_nada', 0, C5[4]), ('cel_chiado', C5[4], 99)], P5, 0, 0); cel.rotation_euler = (math.radians(-10), 0, math.atan2(N5.x, -N5.y)); pisca_entre(T, N); q.PAI[0] = None; q.tubo('haste', [P5 + V(.01, .02, -.07), P5 + V(.03, .05, -.20), (.42, -.44, .55), (.42, -.42, .02)], .012, CB.m_('cab_metal'), 10); q.caixa('hp', (.42, -.42, .012), (.24, .24, .024), CB.m_('cab_console', (62, 70, 82), .45), bisel=.008)
    A.gravar(0, N - 1, lambda t: pose5(A, t)); RO = [Vector(olhos(A, L5, pose5, f / 24)) for f in range(N)]
    G = ob.raiz('garfo'); me = CB.m_('cab_metal'); q.caixa('gf_c', (0, 0, -.03), (.006, .003, .11), me, 'z', .0012); q.caixa('gf_p', (0, 0, .035), (.020, .003, .018), me, 'z', .0012); [q.caixa('gf_d', (x, 0, .058), (.0028, .003, .032), me, 'z', .0008) for x in (-.0085, -.003, .003, .0085)]; q.caixa('gf_x', (0, -.002, .070), (.022, .018, .016), K.cor('comida', (214, 150, 70), .7), 'z', .005); ob.fim(G)
    for f in range(N):
        t = f / 24
        if F5[3] <= f < F5[4]: A.zera(); pose5(A, t); a, b = A.P('thumb_03_r'), A.P('index_03_r'); c = (a + b) / 2 + un(b - A.P('index_02_r')) * .012; prende(G, c, L5.E, un(L5.E * .45 + Z * .75 + L5.F * .1), f)
        else: G.location = (0, 0, -5); G.keyframe_insert('location', frame=f)
    ML.viva(('gf_',)); rosto(A, [(0, .0), (2.5, .1), (3.2, .45), (4.0, .30), (4.05, .25), (5.4, .02), (7.4, 0), (11, 0)], [(0, .12), (2.0, .08), (2.6, .16), (3.4, .05), (5.4, .03), (5.5, .10), (7.4, .06), (7.5, .03), (11, .02)], (3.3, 4.9, 6.3, 8.4, 9.9), [(0, .0), (2.2, .6), (3.4, .4), (4.05, .45), (5.4, .05), (7.4, .1), (11, 0)], [(0, .0), (2.2, .3), (4.05, .3), (5.4, .6), (7.4, .7), (11, .95)])
    chaves(A, 'pisca', [(0, .97), (1.80, .97), (2.0, .2), (2.1, .6), (2.25, 0)]); chaves(A, 'pisca', [(10.3, .15), (11, .30)])
    for t, p in ((0, (0, -2, 1)), (2.0, (0, -2, 1.2)), (2.3, tuple(P5)), (11, tuple(P5))): A.olhar(round(t * 24), p)
    veste(A, cache, 'n5'); te = area('teto', (0, -.3, 2.2), (0, -.3, 0), 30, 1.6, (.94, .97, 1)); fr = area('frente', (-.7, -1.6, 1.7), (0, 0, 1.0), 14, .8, (1, .9, .8)); so = area('sol_j', (-1.2, -.75, 1.45), (0, 0, 1.0), 20, .4, (1, .74, .5)); ce = area('cel_l', P5 + N5.normalized() * .05, (0, 0, 1.1), 0, .12, (.62, .82, 1)); gr = area('contra', (.8, 1.2, 1.8), (0, 0, 1.2), 9, .7, (.7, .85, 1))
    for i, (a, b, c, d, e) in enumerate(((13, 6, 26, .05, 5), (16, 8, 30, .10, 6), (24, 11, 34, .08, 8), (44, 17, 13, .05, 10), (8, 4.5, .01, 2.6, 9))):
        for f in (F5[i], F5[i + 1] - 1):
            for o, w in ((te, a), (fr, b), (so, c), (ce, d), (gr, e)): o.data.energy = w; o.data.keyframe_insert('energy', frame=f)
    for f in range(N):
        i = max(k for k in range(5) if f >= F5[k]); k = (f - F5[i]) / (F5[i + 1] - F5[i]); r = RO[f]; m = media(RO, f, F5[i], F5[i + 1])
        if i == 0: p, a, l, fo, ab = V(-1.0 + .08 * k, -1.55 + .08 * k, 1.62), V(.10, .0, .98), 24, r, 8
        elif i == 1: p, a, l, fo, ab = V(-.10, -.86, 1.26), m + V(0, 0, -.02), 48, r, 4
        else: p, a, l, fo, ab = V(-.02, -1.42 + (.05 * k if i == 4 else 0), 1.27), V(.13, -.10, 1.02), 33, r, 10
        E.cam(f, p, a, l, (Vector(fo) - p).length, ab)
    E.corta(*F5[1:-1])
# ---------------------------------------------------------------- n6 (360.4–366.8) "entra na nave e aperta o botão de voltar. Então a tela responde. Agora não." e n7 (viagem de volta): PODE IR
C6 = (0, 1.55, 3.55, 5.05, 6.6); F6 = [round(x * 24) for x in C6]; Q6 = F6[-1]; TOCA6 = 1.10; NAO = 3.8 - .0
C7 = (0, 1.35, 2.6, 4.6, 7.0); F7 = [round(x * 24) for x in C7]; Q7 = F7[-1]; TOCA7 = 1.95
CMD = V(.02, -.61, .96); INC = 38                                                              # painel de comando num braço, inclinado para ele
def comando(telas, N):
    R = ob.raiz('cmd'); q.caixa('cmd_c', (0, 0, 0), (.44, .036, .34), CB.m_('cab_console', (62, 70, 82), .45), bisel=.014); q.caixa('cmd_m', (0, .0175, .040), (.385, .006, .225), CB.m_('cab_preto'), bisel=.003); T = []
    for k, (a, i, f) in enumerate(telas): o = K.quadro(f'cmd_t{k}', .366, .206, _tela(f'cmd{k}', a, 1.25), (0, .0212, .040), (0, 0, 180)); T.append((o, i, f))
    q.torno('cmd_a', [(.022, .0), (.036, .0), (.037, .010), (.033, .013), (.024, .012), (.022, .0)], CB.m_('cab_metal'), 48, (0, .017, -.118), (-math.pi / 2, 0, 0)); [q.caixa('cmd_b', (x, .018, -.118), (.05, .008, .022), CB.m_('cab_trilho') if x < 0 else CB.m_('cab_laranja'), bisel=.003) for x in (-.16, -.09, .09, .16)]
    B = q.torno('botao', [(0, .024), (.014, .0235), (.019, .021), (.021, .016), (.021, .0), (0, .0)], q.emissor('tela_botao', (255, 60, 40), .75), 48, (0, .017, -.118), (-math.pi / 2, 0, 0)); ob.fim(R); R.location = CMD; R.rotation_euler = (math.radians(INC), 0, 0); q.PAI[0] = None
    q.tubo('cmd_h', [CMD + V(0, -.02, -.02), CMD + V(0, -.16, -.12), (0, -1.0, .55), (0, -1.45, .45)], .022, CB.m_('cab_metal'), 12); pisca_entre(T, N); return R, B
def botao_em(): return CMD + Matrix.Rotation(math.radians(INC), 3, 'X') @ V(0, .041, -.118)
def aperta(A, t, toca):
    """indicador vai ao botão, afunda e volta para o braço do banco"""
    v = su([(toca - .75, 0), (toca - .12, .86), (toca, 1), (toca + .22, 1), (toca + .75, .25), (toca + 1.0, 0)])(t); w = su([(toca - .95, 0), (toca - .45, 1), (toca + .45, 1), (toca + 1.1, 0)])(t); af = su([(toca - .04, 0), (toca + .05, 1), (toca + .2, 1), (toca + .3, 0)])(t); n = Matrix.Rotation(math.radians(INC), 3, 'X') @ V(0, 1, 0)
    if w <= 0: return
    def f():
        M0 = A.M.copy(); alvo = np.array(botao_em() - n * (.008 * af)); d = un(-np.array(n) * .80 + BANCO.F * .35 - Z * .15 + BANCO.E * .10); m = alvo - d * .16
        for _ in range(5): A.M = M0.copy(); A.braco('r', m, -BANCO.E * .9 - Z * .55, d, un(-Z * .8 - BANCO.F * .3 + BANCO.E * .2), pose=APONTA6, ombro=2); p = A.P('index_03_r'); p = p + un(p - A.P('index_02_r')) * .026; m = m + (alvo - d * .10 * (1 - v) - p)
    mistura_(A, f, w)
APONTA6 = _D((4, 6, 4), (58, 72, 40), (62, 74, 42), (64, 74, 44), .8, 2)
def pose6(A, t, toca=TOCA6, treme=lambda t, k: 0, volta=False):
    L = BANCO; q_ = su([(NAO, 0), (NAO + .9, 1)])(t) if not volta else 0; r = corpo(A, L, t, ALT, frente=su([(0, -2), (toca - .1, 6), (toca + .8, -2), (toca + 1.6, -9)])(t) + 9 * q_ + .3 * treme(t, 5), desloca=(-.04, 0), baixa=su([(0, 6), (toca, 9), (toca + .7, 6), (toca + 1.8, 5)])(t) + (2 * q_ if not volta else su([(toca + .9, 0), (toca + 1.7, -11)])(t)) + .5 * treme(t, 6), vira=.4 * treme(t, 7), inclina=6 * q_, resp=1.0, ritmo=3.0)
    for l, s in LADOS: A.perna(l, L(.43, s * .13, .10), L.F + L.E * s * .16 + Z * .5, L.F + L.E * s * .12); a, k = braco_(l, s, (.115, s * .305, .716), sobe=-.12, ombro=2 - 3 * q_); A.braco(*a, **k)
    aperta(A, t, toca); return r
def cena_botao(N, telas, toca, treme=lambda t, k: 0, volta=False):
    s = nave(N, gravidade=True, banco=True); A = E.ator((0, 0, 0), 0); ped = CB.traje(A, viseira=False); CB.cintos(ped); R, B = comando(telas, N); z0 = B.location.copy()
    for f in range(N): af = su([(toca - .04, 0), (toca + .05, 1), (toca + .2, 1), (toca + .3, 0)])(f / 24); B.location = z0 + V(0, -.008 * af, 0); B.keyframe_insert('location', frame=f)
    P = lambda A_, t: pose6(A_, t, toca, treme, volta); A.gravar(0, N - 1, lambda t: P(A, t), pre=0, segura=0); return s, A, [Vector(olhos(A, BANCO, P, f / 24)) for f in range(N)]
@E.cena('n6', Q6)
def n6(cache):
    N = Q6; s, A, RO = cena_botao(N, [('tela_voltar', 0, NAO), ('tela_agora_nao', NAO, 99)], TOCA6); frente('df', 'deserto', 1.5); [redonda(f'd{x}', 'deserto', .62, (0, .05), x=x, forca=1.5) for x in (1, -1)]
    rosto(A, [(0, .35), (1.1, .50), (3.0, .62), (3.8, .5), (4.1, .1), (4.8, .0), (6.6, 0)], [(0, .04), (3.6, .06), (4.0, .20), (4.8, .24), (5.6, .05), (6.6, .03)], (.6, 2.4, 4.9, 5.9), [(0, .2), (3.6, .45), (4.0, .7), (4.8, .3), (6.6, .0)], [(0, .1), (3.7, .2), (4.3, .7), (6.6, 1.0)])
    for t, p in ((0, tuple(botao_em())), (1.3, tuple(botao_em())), (1.7, tuple(CMD + V(0, .03, .05))), (5.4, tuple(CMD + V(0, .03, .05))), (5.9, (.3, -1.0, .8)), (6.6, (.3, -1.0, .8))): A.olhar(round(t * 24), p)
    A.estado(0, 0, .1); A.ligar(); te, fr = luzes(36, 18); so = area('sol_j', (-1.2, -.75, 1.5), (0, 0, 1.1), 22, .4, (1, .74, .5)); vm = area('verm', CMD + V(0, .12, .10), (0, 0, 1.25), 0, .30, (1, .16, .10))
    for f in range(N): t = f / 24; on = su([(NAO - .04, 0), (NAO, 1), (NAO + .35, .55), (NAO + .7, 1), (NAO + 1.1, .6), (NAO + 1.6, .9), (6.6, .7)])(t); vm.data.energy = 5.5 * on; te.data.energy = 36 - 16 * min(1, on * 1.6); [o.data.keyframe_insert('energy', frame=f) for o in (vm, te)]
    TL = CMD + Matrix.Rotation(math.radians(INC), 3, 'X') @ V(0, .02, .02)
    for f in range(N):
        i = max(k for k in range(4) if f >= F6[k]); k = (f - F6[i]) / (F6[i + 1] - F6[i]); r = RO[f]; m = media(RO, f, F6[i], F6[i + 1])
        if i == 0: p, a, l, fo, ab = V(.30 - .03 * k, -.26 - .02 * k, 1.24 - .02 * k), botao_em() + V(-.015, .02, .03), 34, botao_em(), 5
        elif i == 1: p, a, l, fo, ab = V(.18 - .04 * k, -1.12 + .05 * k, 1.36), m + V(0, 0, -.05), 50, r, 4
        elif i == 2: p, a, l, fo, ab = V(.06 - .02 * k, -.10 - .06 * k, 1.27 - .03 * k), TL, 34, TL, 6
        else: p, a, l, fo, ab = V(-.20, -1.04 + .06 * k, 1.27), m + V(0, 0, -.03), 50, r, 4
        E.cam(f, p, a, l, (Vector(fo) - p).length, ab)
    E.corta(*F6[1:-1])
def tr7(t, k): return (math.sin(t * 61 + k * 2.1) * .5 + math.sin(t * 97 + k * 4.7) * .32 + math.sin(t * 37 + k) * .4) * su([(TOCA7 + .3, 0), (TOCA7 + 1.0, 1), (7, 1)])(t)
@E.cena('n7', Q7)
def n7(cache):
    N = Q7; s, A, RO = cena_botao(N, [('tela_pode_ir', 0, 99)], TOCA7, tr7, True); [redonda(f'd{x}', 'deserto', .62, (0, .05), x=x, forca=1.5) for x in (1, -1)]; pt = ML.pote(cheio=False); pt.location = (.46, -.16, .955); q.PAI[0] = None; q.caixa('mesa_p', (.46, -.16, .938), (.24, .24, .03), CB.m_('cab_console', (62, 70, 82), .45), bisel=.008); q.tubo('mesa_h', [(.46, -.16, .93), (.46, -.16, .02)], .018, CB.m_('cab_metal'), 8)
    J = frente('df', 'deserto', 1.5); so_entre(J, 0, C7[3], N); so_entre(frente('ef', 'so_estrelas', .9), C7[3], 99, N)
    rosto(A, [(0, .25), (1.0, .55), (2.4, .6), (3.4, .85), (7, .9)], [(0, .10), (.6, .22), (1.4, .06), (2.7, .14), (3.2, .30), (5, .26), (7, .22)], (.5, 1.7, 3.0, 5.3), [(0, .75), (1.2, .4), (3.2, .5), (7, .3)], [(0, .5), (1.2, .2), (3.2, .35), (7, .25)])
    for t, p in ((0, tuple(CMD + V(0, .03, .05))), (.9, tuple(CMD + V(0, .03, .05))), (1.2, tuple(botao_em())), (2.3, tuple(botao_em())), (2.7, (0, -2.2, 1.7)), (7, (0, -2.2, 1.75))): A.olhar(round(t * 24), p)
    A.estado(0, 0, .1); A.ligar(); te, fr = luzes(36, 18); vd = area('verde', CMD + V(0, .12, .10), (0, 0, 1.25), 2.2, .30, (.45, 1, .66)); fo_ = area('fogo', (-1.2, -.72, 1.42), (0, 0, 1.0), .01, .45, (1, .56, .30))
    for f in range(N): t = f / 24; fo_.data.energy = .01 + 26 * su([(TOCA7 + .4, 0), (TOCA7 + 1.0, 1), (7, .8)])(t) * (1 + .15 * math.sin(t * 43)); fo_.data.keyframe_insert('energy', frame=f)
    TL = CMD + Matrix.Rotation(math.radians(INC), 3, 'X') @ V(0, .02, .02)
    for f in range(N):
        i = max(k for k in range(4) if f >= F7[k]); k = (f - F7[i]) / (F7[i + 1] - F7[i]); r = RO[f]; m = media(RO, f, F7[i], F7[i + 1]); t = f / 24; j = V(tr7(t, 11), tr7(t, 12), tr7(t, 13)) * .0042
        if i == 0: p, a, l, fo, ab = V(.06 - .02 * k, -.10 - .06 * k, 1.27 - .03 * k), TL, 34, TL, 6
        elif i == 1: p, a, l, fo, ab = V(.30 - .03 * k, -.26 - .02 * k, 1.24 - .02 * k), botao_em() + V(-.015, .02, .03), 34, botao_em(), 5
        elif i == 2: p, a, l, fo, ab = V(.30 - .04 * k, -1.20 + .06 * k, 1.26), V(.10, 0, 1.10), 34, r, 5
        else: p, a, l, fo, ab = V(-.16 + .03 * k, -1.02 + .05 * k, 1.28), m + V(0, 0, -.02), 46, r, 4
        E.cam(f, p + j, a + j * 2, l, (Vector(fo) - p).length, ab)
    E.corta(*F7[1:-1])
