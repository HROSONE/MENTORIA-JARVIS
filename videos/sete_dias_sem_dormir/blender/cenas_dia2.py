"""SEGUNDO DIA (c1, c6, c7, c9, c10, c11): a revista de 1964, o pão que cai, o microssono."""
import bpy, math, numpy as np
import estudio as E, quarto as q, objetos as ob, cenarios as K
from atuar import curva, un, rot, suave
from captura import mistura
from poses import *
from poses import _D
from cenas_dia1 import CASA, CAMARA, CAMA, TOPO, chaves, pano, filma
from cenas_dia1b import sobrancelhas
from cenas_dia1c import noite, piscadas, solta_objeto, CADEIRA, COPO, SALA, olhos_agora, lagrima
from mathutils import Vector, Matrix
D = E.D; V = lambda *a: np.array(a, float); cama_ = lambda: [(o, .004) for o in D.objects if o.name.startswith('cama_')]
# ---------------------------------------------------------------- c1: folheia a revista; a câmera mergulha na foto
def pagina(nome, arq, larg, alt, lado):
    """folha presa na lombada (x = 0), deitada em XY; lado +1 = para a direita de quem lê. UV certo para quem olha de cima"""
    n = 16; Vt, F, U = [], [], []
    for j in range(2):
        for i in range(n + 1): u = i / n; Vt.append((lado * u * larg, (j - .5) * alt, .010 * math.sin(math.pi * min(1, u * 1.15)) * (1 - .3 * u))); U.append((u if lado > 0 else 1 - u, j))
    for i in range(n): a, b, c, d = i, i + 1, n + 2 + i, n + 1 + i; F.append((a, b, c, d) if lado > 0 else (d, c, b, a))
    me = D.meshes.new(nome); me.from_pydata(Vt, [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; return q.obj(nome, me, K.foto('m_' + nome, arq, .55, .3), liso=True)
@E.cena('c1', 118)
def c1(cache):
    N = 118; s = E.abre_quarto(); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = E.luz('manha', cabeceira=0) - .1; q.relogio('24:01'); E.preenche('reb', (2.2, 1.9, 1.9), (1.2, 3.0, .9), 12, 1.0); L = CAMA; A = E.ator((*L.pos, 0), L.giro); W, H = .205, .273; T1 = 1.05
    r = ob.raiz('revista'); pagina('rv_esq', 'rev_1.jpg', W, H, -1); pagina('rv_dir', 'rev_2.jpg', W, H, 1); [q.caixa('rv_miolo', (sx * W / 2, 0, -.004), (W, H, .004), K.cor('papel_rev', (222, 210, 182), .8), bisel=0) for sx in (-1, 1)]; [q.caixa('rv_capa', (sx * W / 2, 0, -.0075), (W * 1.01, H * 1.01, .002), K.cor('capa_rev', (176, 54, 40), .4), bisel=0) for sx in (-1, 1)]
    vira = q.vazio('rv_vira', (0, 0, .0015)); vira.parent = r; q.PAI[0] = vira; pagina('rv_v1', 'rev_3.jpg', W, H, 1); f2 = pagina('rv_v2', 'rev_1.jpg', W, H, -1); f2.rotation_euler = (0, math.pi, 0); f2.location.z = -.0004; ob.fim(r); g = lambda t: 180 * float(curva(t, [(.25, .0), (.55, .22), (.95, .80), (T1 + .05, 1)]))
    for f in range(N): vira.rotation_euler = (0, -math.radians(g(f / 24)), 0); vira.keyframe_insert('rotation_euler', frame=f)
    cz = V(*L(.30, .0, TOPO + .205)); n = un(Z * .95 - L.F * .30); yc = un(L.F * 1 - n * (L.F @ n)); xd = np.cross(yc, n); xd = xd if xd @ L.E < 0 else -xd; y2 = np.cross(n, xd); r.matrix_world = Matrix(np.vstack([np.column_stack([xd, y2, n, cz]), [0, 0, 0, 1]]).tolist())
    def pose(A, t):
        r_ = corpo(A, L, t, .605, frente=16 + curva(t, [(0, 0), (1.5, 2), (4.9, 3)]), baixa=curva(t, [(0, 32), (1.3, 34), (4.9, 36)]), vira=curva(t, [(0, 4), (.9, -5), (2, -4)]), inclina=3, resp=.8); pes_sentado(A, L, frente=.37)
        A.braco('l', cz - xd * (W * 1.0) - n * .056 - y2 * .100, L.E * .9 - L.F * .5 - Z * .6, un(-L.E * .75 + L.F * .5 + Z * .15), un(n), pose='segura', ombro=4)
        a = math.radians(g(t)); w = float(curva(t, [(.0, .6), (.25, 1), (T1, 1), (T1 + .45, 0)])); borda = cz + xd * (W * .86 * math.cos(a)) + n * (W * .86 * math.sin(a) + .012); des = cz + xd * (W * 1.0) - n * .056 - y2 * .100
        A.braco('r', des, -L.E * .9 - L.F * .5 - Z * .6, un(L.E * .75 + L.F * .5 + Z * .15), un(n), pose='segura', ombro=4); Mb = A.M.copy(); A.braco('r', borda - un(L.F * .7 + L.E * .5) * .10 + n * .02, -L.E * .8 - Z * .8, un(L.F * .7 + L.E * .5 - Z * .1), un(-n * .7 + xd * .5), pose=PINCA, ombro=6); A.M = mistura(A, Mb, A.M, w)
    A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .45), (5, .5)], 1.3, 3.4); chaves(A, 'boca', [(0, .05)]); chaves(A, 'dia2', [(0, .7)]); sobrancelhas(A, [(0, .2)], [(0, .1), (1.4, .4), (3, .2)]); A.olhar(0, Vector(cz - xd * .05)); A.olhar(24, Vector(cz + xd * .1)); A.estado(0, .3, .3); pano(A, cache, 'c1', cama_()); m = Vector(olhos(A, L, pose, 0)); foto = Vector(cz + xd * (W * .5) + y2 * (H * (.5 - .374)) + n * .009)
    C = 38; c0 = Vector(L(1.30, .55, 1.12)); a0 = Vector(L(.12, .02, .985)); fw = W * .886                                           # a foto ocupa 88,6% da largura da página
    for f in range(N):
        if f < C: k = f / (C - 1); E.cam(f, c0 + (a0 - c0) * .07 * k, a0, 40, (m - c0).length, 2.8)
        else:
            k = suave((f - C) / (N - 1 - C)) ** 1.0; d1 = fw * 30 / 36; ini = Vector(cz + Z * .40 + L.F * .20 - xd * .05); fim_ = foto + Vector(n) * d1; p = ini.lerp(fim_, k); al = Vector(cz + xd * .03).lerp(foto, min(1, k * 1.25)); c = E.cam(f, p, al, 30, (p - foto).length, 5.6 + 6 * k)
            z = (p - al).normalized(); x = Vector(xd); x = (x - z * x.dot(z)).normalized(); y = z.cross(x); c.rotation_euler = Matrix((x, y, z)).transposed().to_euler(); c.keyframe_insert('rotation_euler', frame=f)
    E.corta(C)
# ---------------------------------------------------------------- c6 e c7: o pão escorrega, cai com a manteiga para baixo... e acabou o mundo
def segura_pao(A, L, t, solta, G=None):
    c = L(.30, -.075, .895 + .006 * math.sin(t * 1.7)); e = un(L.F * .55 + L.E * .80 + Z * .12); n = un(Z * .85 - L.F * .50 - L.E * .12 + L.F * .9 * solta); A.braco('r', c - e * .075, -L.E * .85 - Z * .75 - L.F * .3, e, n, pose=dict(index=(4 - 14 * solta, 16, 10), middle=(6 - 14 * solta, 18, 12), ring=(8 - 12 * solta, 20, 12), pinky=(10 - 10 * solta, 22, 14), polegar=.45 - .4 * solta), ombro=4); p, d, n2, la = palma(A, 'r'); G is not None and G.append((p + d * .042 + n2 * .036, d, n2))
@E.cena('c6', 55)
def c6(cache):
    N = 55; noite(N, '37:10', reb=((.45, 1.6, 1.75), (2.0, 2.36, 1.0), 6.5, .8, (1, .90, .80))); L = SALA; CADEIRA(L, 172); A = E.ator((*L.pos, 0), L.giro); po = ob.pao(); G = []; T = 2.02
    def pose(A, t, G=None):
        so = float(curva(t, [(T - .25, 0), (T + .15, 1)])); r = corpo(A, L, t, .500, frente=curva(t, [(0, 12), (1.5, 15), (T, 16), (2.3, 12)]), lado=2, baixa=curva(t, [(0, 12), (1.0, 14), (1.7, 24), (T, 22), (2.3, 26)]), vira=curva(t, [(0, 4), (2, -6)]), inclina=curva(t, [(0, 6), (1.8, 11), (2.3, 4)]), resp=1.0); pes_sentado(A, L, frente=.35, abre=.13); nas_coxas(A, L, .52, r, t, frente=.19, so='l'); segura_pao(A, L, t, so, G)
    A.gravar(0, N - 1, lambda t: pose(A, t, G)); f0 = round(T * 24)
    for f, (p, x, z) in enumerate(G):
        if f <= f0: prende(po, p, x, z, f)
        else: u = (f - f0) / 24; prende(po, G[f0][0] + L.F * .10 * u * 3 - Z * (4.9 * u * u) + V(0, 0, 0), un(G[f0][1] - Z * 3 * u), un(G[f0][2] + L.F * 4.5 * u), f)
    piscadas(A, [(0, .42), (1.2, .55), (1.8, .72), (T + .05, .60), (2.28, .15)], .7); chaves(A, 'boca', [(0, .05), (1.4, .12), (2.0, .10), (2.28, .18)]); chaves(A, 'mouth-depression', [(0, .35)]); sobrancelhas(A, [(0, .5), (2, .5), (2.28, .8)], [(0, 0), (2, 0), (2.28, .5)]); chaves(A, 'dia2', [(0, .9)]); m = Vector(olhos(A, L, pose, 1)); C0 = Vector((.62, 2.02, 1.12)); A.olhar(0, Vector(G[0][0])); A.olhar(f0, Vector(G[0][0])); A.olhar(54, Vector(L(.42, -.05, .3)))
    A.estado(0, .4, .4); pano(A, cache, 'c6', [(o, .004) for o in D.objects if o.name.startswith('cd_')]); al = Vector(L(.12, -.02, 1.03))
    for f in range(N): k = f / (N - 1); c = C0 + (al - C0) * .10 * k; E.cam(f, c, al, 40, (m - c).length, 2.8)
CHAO = V(1.02, 2.12, 0); JOELHO = Lugar((1.42, 2.20), 262)
def ajoelha(A, L, t, frente, alt=.252, k=1.0, **kw):
    """k = 0 em pé .. 1 de joelhos, sentado nos calcanhares; os pés ficam no lugar"""
    r = corpo(A, L, t, .722 + (alt - .722) * k, frente=frente, **kw); w = suave(k)
    for l, s in LADOS: A.perna(l, L(-.045 * w, s * .085, .057 + .030 * math.sin(math.pi * w)), un(L.F + L.E * s * .22 - Z * .12 * w), un((L.F + L.E * s * .15) * (1 - w) + (-L.F * .95 + L.E * s * .05 - Z * .28) * w - Z * 1.2 * math.sin(math.pi * w)), un(Z * (1 - w) + (-Z * .95 + L.F * .28) * w + L.F * 1.2 * math.sin(math.pi * w)))
    return r
@E.cena('c7', 218)
def c7(cache):
    N = 218; C = 60; TQ = 1.0; noite(N, '37:10', reb=((.3, 1.2, 2.2), (1.3, 2.1, .4), 11, 1.0, (1, .90, .80))); L = JOELHO; A = E.ator((*L.pos, 0), L.giro); po = ob.pao(); CADEIRA(SALA, 172)
    def pose(A, t):
        s_ = math.sin(t * 2 * math.pi / .62); so = float(curva(t, [(2.6, .2), (3.6, 1), (6.4, 1), (8.2, .6), (9.1, .8)])); up = float(curva(t, [(5.7, 0), (6.35, 1), (7.4, 1), (8.1, 0)])); r = ajoelha(A, L, t, k=float(curva(t, [(1.40, 0), (1.95, 1)])), frente=curva(t, [(0, 5), (1.35, 7), (1.9, 20), (2.5, 14), (3.4, 30), (5.7, 33), (6.4, 6), (7.4, 4), (8.2, 30)]) + 2.2 * s_ * so, lado=2 * math.sin(t * 1.1), baixa=curva(t, [(0, 30), (2, 38)]) - 74 * up + 3 * s_ * so, vira=6 * math.sin(t * .9), inclina=5 * math.sin(t * .8), resp=1.4, ritmo=1.24); h = olhos_agora(A, L); i = A.ix['head']; R = (A.M[i] @ np.linalg.inv(A.R0[i]))[:3, :3]; fr, lx, cz = R @ L.F, R @ L.E, R @ Z
        for l, s in LADOS:                                                                                   # mãos no rosto, esfregando os olhos; depois os braços abertos para o teto: "por quê?"
            esf = .008 * math.sin(t * 8 + s); e = un(-lx * s * .35 + cz * .92); p = h + lx * s * (.040 + esf) + fr * .036 - cz * .004; A.braco(l, p - e * .095, un(lx * s * .85 - Z * .6 + L.F * .5), e, -fr, pose=_D((26, 34, 18), (28, 36, 18), (32, 38, 20), (36, 40, 22), .4), ombro=6); Mb = A.M.copy()
            A.braco(l, L(.27, s * .34, .74 + .015 * s_), un(L.E * s * .7 - Z - L.F * .2), un(L.F * .55 + L.E * s * .45 + Z * .45), un(Z * .9 - L.F * .3), pose=CONVERSA, ombro=14); A.M = mistura(A, Mb, A.M, up); ini = float(curva(t, [(1.5, 1), (2.45, 0)]))
            if ini > 0: Mb = A.M.copy(); A.solto(l, abre=20 + 14 * float(curva(t, [(1.3, 0), (1.8, 1)])), frente=10, dobra=26, afasta=6); A.M = mistura(A, Mb, A.M, ini)
    A.gravar(0, N - 1, lambda t: pose(A, t))
    for f in range(N):                                                                                      # câmera lenta: uma volta e meia no ar
        t = f / 24; u = min(1, t / TQ); z = .60 * (1 - u * u) + .0102; g = math.radians(20 + 520 * u) if u < 1 else math.pi; r = t - TQ; z += .020 * abs(math.sin(math.pi * r / .3)) * math.exp(-5 * r) if 0 < r < .6 else 0; po.rotation_euler = (g, .25 * (1 - u), .5 + .6 * u); po.location = (CHAO[0] + .05 * (1 - u), CHAO[1], z); po.keyframe_insert('location', frame=f); po.keyframe_insert('rotation_euler', frame=f)
    chaves(A, 'pisca', [(0, .9), (5.7, .95), (6.4, .8), (9, .9)]); chaves(A, 'boca', [(0, .2), (3.4, .35), (6.2, .55), (7.4, .5), (8.4, .3)]); chaves(A, 'mouth-depression', [(0, .8)]); sobrancelhas(A, [(0, .9)], []); chaves(A, 'dia2', [(0, .9)]); A.olhar(0, Vector(CHAO)); A.estado(0, .4, .4); pano(A, cache, 'c7')
    for f in range(N):
        if f < C: k = f / (C - 1); E.cam(f, (.46 + .03 * k, 1.90, .085), (1.02, 2.12, .115 - .05 * k), 44, .60, 2.4, 3)
        else: k = suave((f - C) / (N - 1 - C)); E.cam(f, (1.02 - .12 * k, 2.16 - .04 * k, 1.62 + .74 * k), (1.22 + .0 * k, 2.18, .2), 27 - 4 * k, 1.05 + .75 * k, 3.5)
    E.corta(C)
# ---------------------------------------------------------------- c9 e c10: o copo na mão, o olho aberto... a tela some; quando volta, a água já caiu e a cadeira virou para ele
MOLHA = Lugar((1.80, 1.92), 266)
def com_copo(A, L, t, tomba, G=None, d=0):
    c = L(.235 + .03 * tomba, -.10, 1.015 - .07 * tomba - .05 * d); e = un(L.F * .74 + L.E * .62 + Z * (.05 - .62 * tomba)); n = un(L.E * .72 - L.F * .58 + Z * .02 - Z * .30 * tomba); A.braco('r', c - e * .06, -L.E * .9 - Z * .8 - L.F * .2, e, n, pose=COPO, ombro=3); p, dd, n2, la = palma(A, 'r'); z = un(la * .55 + Z * (1 - tomba) * 1.0 + (L.F * .75 - Z * .25) * tomba * 1.1); G is not None and G.append((p + n2 * .040 + dd * .006, dd, z))
def fica(A, L, t, tomba, G=None, olha=0):
    r = corpo(A, L, t, .722, frente=3 + 9 * olha, lado=1, baixa=6 + 30 * olha, vira=-3 * (1 - olha), inclina=3 * (1 - olha), resp=.6, vida=.5); pes_em_pe(A, L, abre=.10); A.solto('l', abre=17 + 8 * olha, frente=6 + 14 * olha, dobra=24 + 26 * olha, afasta=6); com_copo(A, L, t, tomba, G, olha)
def sala_copo(N): noite(N, '41:32', reb=((.35, 1.0, 1.8), (1.8, 1.9, 1.1), 7, .9, (1, .90, .80))); q.relogio('41:32')
CAMC = (Vector((.42, 1.62, 1.16)), Vector((1.86, 2.02, 1.06)))
@E.cena('c9', 83)
def c9(cache):
    N = 83; sala_copo(N); E.move('cadeira_piv', (2.20, 2.62, 0), 0); L = MOLHA; A = E.ator((*L.pos, 0), L.giro); cp = ob.copo(.7, 'agua'); G = []; pose = lambda A, t, G=None: fica(A, L, t, 0, G); A.gravar(0, N - 1, lambda t: pose(A, t, G)); solta_objeto(G, cp); m = Vector(olhos(A, L, pose, 0)); piscadas(A, [(0, .30), (.9, .30), (2.4, .38), (3.4, .40)], .55, rapido=.12); chaves(A, 'boca', [(0, .05), (2, .10)]); chaves(A, 'dia2', [(0, 1)]); sobrancelhas(A, [(0, .3), (1.4, .1)], []); P = Vector(L(1.4, .35, 1.02)); A.olhar(0, P); A.estado(0, .4, .4); pano(A, cache, 'c9')
    for f in range(N): k = f / (N - 1); E.cam(f, CAMC[0].lerp(CAMC[1], .05 * k), CAMC[1], 36, (m - CAMC[0]).length, 3.2)
@E.cena('c10', 104)
def c10(cache):
    N = 104; TV_ = 2.75; sala_copo(N); E.move('cadeira_piv', (2.20, 2.62, 0), 168); L = MOLHA; A = E.ator((*L.pos, 0), L.giro); cp = ob.copo(.05, 'agua'); G = []; o = lambda t: float(curva(t, [(TV_, 0), (TV_ + .40, 1)])); pose = lambda A, t, G=None: fica(A, L, t, 1 - .55 * o(t), G, o(t)); A.gravar(0, N - 1, lambda t: pose(A, t, G)); solta_objeto(G, cp); m = Vector(olhos(A, L, pose, 0)); P = Vector(L(1.4, .35, 1.02))
    pc = ob.poca(.15, 5); pc.location = (*L(.30, .02, .0022)[:2], .0022); po2 = ob.poca(.07, 9); po2.location = (*L(.52, -.16, .0022)[:2], .0022); ag = ob.vidro('agua', (240, 249, 250), .0); q.ATUAL[0] = 'objetos'
    for i in range(7):                                                                                      # gotas: pingam da boca do copo a cada 0,55 s
        g = ob.funde('gota%d' % i, [((0, 0, 0), (.0042, .0042, .0058), 0), ((0, 0, .006), (.002, .002, .005), 0)], ag, voxel=.0008, alisa=3); f0 = 4 + i * 11; b = G[min(N - 1, f0)]; p0 = Vector(b[0] + un(b[2]) * .058)
        for f in range(N): u = (f - f0) / 24; z = p0.z - 4.9 * max(0, u) ** 2; g.location = (p0.x, p0.y, z if u >= 0 and z > .004 else -1); g.keyframe_insert('location', frame=f)
        [setattr(k, 'interpolation', 'CONSTANT') for fc in g.animation_data.action.fcurves for k in fc.keyframe_points]
    piscadas(A, [(0, .42), (1.9, .42), (TV_ - .1, .40), (TV_ + .2, .05), (4.3, .12)], 2.0, rapido=.2); chaves(A, 'boca', [(0, .10), (TV_, .10), (TV_ + .3, .38), (4.3, .26)]); chaves(A, 'dia2', [(0, 1)]); sobrancelhas(A, [(0, .1), (TV_, .1), (TV_ + .3, .8)], [(TV_, 0), (TV_ + .25, .9), (4.3, .6)]); A.olhar(0, P); f1 = round((TV_ - .08) * 24); A.olhar(f1, P); A.olhar(f1 + 4, Vector(L(.18, -.02, .55))); A.estado(0, .4, .4); pano(A, cache, 'c10')
    C = 80; alvo = Vector(L(.26, .0, .10))                                                                   # corte: a poça no chão, os pés e a cadeira que virou sozinha
    for f in range(N):
        k = f / (N - 1); a = Vector(CAMC[1]) - Vector((0, 0, .06 * suave(max(0, (f - f1) / 30) if f > f1 else 0)))
        if f < C: E.cam(f, CAMC[0].lerp(CAMC[1], .05 + .05 * k), a, 36, (m - CAMC[0]).length, 3.2)
        else: c = Vector((.62 + .04 * (f - C) / 24, 1.66, .20)); E.cam(f, c, alvo + Vector((.25, .10, .12)), 32, (alvo - c).length, 3.5)
    E.corta(C)
# ---------------------------------------------------------------- c11: macro do olho; no reflexo as luzes apagam uma a uma; quando voltam, tem alguém do outro lado do vidro
@E.cena('c11', 162)
def c11(cache):
    N = 162; noite(N, '41:32', mesa=0, cabeceira=0, reb=((1.15, 1.55, 1.45), (1.8, 1.9, 1.2), .55, .35, (1, .82, .68))); L = MOLHA; A = E.ator((*L.pos, 0), L.giro); pose = lambda A, t: (corpo(A, L, t, .722, frente=2, resp=.25, vida=.18), pes_em_pe(A, L), [A.solto(l) for l in 'lr']); A.gravar(0, N - 1, lambda t: pose(A, t)); h = V(*olhos(A, L, pose, 3)); oe = h + L.E * (float(A.D['olho'][0]) + .031) ; TL = [1.45, 1.95, 2.45, 2.95]; TB = 5.25
    W = oe + L.F * .62 + L.E * .16 - Z * .02; nw = un(h - W); xw = un(np.cross(Z, nw)); yw = np.cross(nw, xw)                                                    # janela de quatro vidros, que só existe no reflexo
    for i, (a, b) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
        p = W + xw * a * .175 + yw * b * .235; g = K.quadro(f'tela_vidro{i}', .325, .44, K.tela(f'luz_vidro{i}', None, 5.5, (206, 224, 255))); g.matrix_world = Matrix(np.vstack([np.column_stack([xw, -nw, yw, p]), [0, 0, 0, 1]]).tolist()); f0 = round(TL[(0, 2, 3, 1)[i]] * 24); K.liga(g, [(0, 1), (f0 - 5, 1), (f0 - 3, .3), (f0 - 2, .9), (f0, 0), (round(TB * 24), 1)]); lz = K.luz(f'luz_v{i}', 'area', tuple(p + nw * .02), 0, (.80, .88, 1), tuple(h), .34, .44, reflete=False); K.energia(lz, [(0, 2.4), (f0 - 1, 2.4), (f0, 0), (round(TB * 24) - 1, 0), (round(TB * 24), 2.4)])
    pr = K.cor('vulto', (3, 3, 4), .9); fm = ob.funde('vulto_forma', [((0, 0, .20), (.085, .03, .11), 0), ((0, 0, .06), (.06, .03, .08), 0), ((0, 0, -.12), (.19, .03, .17), 0), ((0, 0, -.36), (.17, .03, .24), 0)], pr, voxel=.012, alisa=4); fm.matrix_world = Matrix(np.vstack([np.column_stack([xw, -nw, yw, W + nw * .05 + yw * .04]), [0, 0, 0, 1]]).tolist()); K.some(fm, [(0, 0), (round(TB * 24), 1)])
    chaves(A, 'pisca', [(0, .0), (1.4, .04), (3.6, .12), (4.9, .16), (TB - .10, .18), (TB, 1), (TB + .08, 1), (TB + .24, .08), (6.7, .02)]); chaves(A, 'dia2', [(0, 1)]); [chaves(A, f'eye-{l}-opened-up', [(TB, 0), (TB + .35, .35), (6.7, .5)]) for l in ('left', 'right')]; P = Vector(h + L.F * 1.2 + L.E * .08 - Z * .06); A.olhar(0, P); A.olhar(round(TB * 24) + 2, P); A.olhar(round((TB + .55) * 24), Vector(W)); A.estado(0, .5, .6); pano(A, cache, 'c11')
    for f in range(N): k = suave(f / (N - 1)); al = Vector(oe); c = Vector(oe + L.F * (.118 - .026 * k) + L.E * (.040 - .01 * k) + Z * -.016); E.cam(f, c, al, 62, (al - c).length - .003, 9)
    E.EXPO[:] = [(0, .05), (round(2.9 * 24), .85), (round(TB * 24) - 1, .85), (round(TB * 24), .10)]
