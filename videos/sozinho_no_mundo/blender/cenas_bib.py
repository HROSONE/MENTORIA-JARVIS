"""BIBLIOTECA: a casa nova (f7), a voz volta (h4), o ovo (h5), o mapa (j1, j3, j4, j6), o bilhete (j7) e o livro de montanha (l4)"""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import pano
import estudio as E, quarto as q, cenarios as K, cidade3d as C, interior as I, bichos as B, atuar
from cenas_cidade import voo, qs, chave
from cenas_mercado import caras, suave, cadeira, na_mao
from cenas_escola import garoto, fecha_
from cenas_onca import no_chao
from cenas_dia1c import olhos_agora
from poses import *
D = bpy.data; V = lambda *a: Vector(a)
@E.cena('bi', 5)
def bi(cache):
    """prova da biblioteca, sem ninguém"""
    X = I.biblioteca('dia', mapa=True, regras=True); X['s'].frame_start, X['s'].frame_end = 0, 4
    for f, (p, a, l) in enumerate((((3.9, -3.1, 1.6), (-1.6, 1.6, .9), 20), ((-3.1, -2.6, 1.0), (-3.0, 2.2, .7), 24), ((-1.2, 2.9, 1.5), (2.2, -3.0, 1.0), 20), ((1.25, .0, 3.0), (1.25, .15, 0), 38), ((-3.6, -.4, 1.35), (-4.4, .3, 1.2), 35))): p, a = V(*p), V(*a); E.cam(f, p, a, l, (a - p).length, 8)
def tomba(A, L, t, k, alt=.232, resp=1.0, vira=0, baixa=0, estica=0):
    """sentado no colchonete (k = 0) que se joga de costas (k = 1); estica 0..1 = pernas"""
    r = corpo(A, L, t, alt, frente=4 * (1 - k), resp=resp * .6, vida=.6, ritmo=3.0); X, _ = A._eixos(); A.gira('pelvis', rot(X, -84 * k)); A.cabeca(baixa=22 * k + baixa, vira=vira)
    for l, e in LADOS: A.perna(l, L(.42 + .32 * estica + e * .02, e * (.12 + .05 * estica), .155), un(Z * (1 - .4 * estica) + L.F * .30 + L.E * e * (.12 + .3 * estica)), un(L.F + Z * .9 * estica + L.E * e * .2))
    return r
@E.cena('f7a', 80)
def f7a(cache):
    """de ré na cadeira, arrastando o colchonete"""
    N = 80; X = I.biblioteca('tarde', colchonete=False); X['s'].frame_start, X['s'].frame_end = 0, N - 1; pts = [(-1.5, .35), (.6, .1), (3.4, -.5)]; tr = [(0, 3.6), (.9, 3.0), (1.2, 2.95), (2.1, 2.1), (2.4, 2.05), (3.4, 1.2)]
    def prep(v):
        v.maos = 'nada'; o = I.colchao((0, 0, 0), 0); o.parent = v.raiz; g = math.asin(.56 / 1.88); o.rotation_euler = (0, g, -math.pi / 2); o.location = (0, -(.30 + .94 * math.cos(g)), .70 - .94 * math.sin(g))
        def m(A, L, t):
            pux = .5 + .5 * math.sin((t - .1) * 2 * math.pi / 1.2)
            for l, e in LADOS: A.braco(l, L(.36, e * .27, .775), un(L.E * e * .9 - L.F * .55 - Z * .1), un(L.F * .85 - L.E * e * .35 - Z * .30), un(-Z - L.E * e * .2), pose='segura', ombro=4 + 5 * pux)
        v.mao.append(m)
    A, v = cadeira(pts, tr, N, prep, K=dict(olha=[(0, 0), (.9, -28), (1.5, 0), (2.4, 22)], baixa=[(0, 12), (.9, 2), (1.5, 14), (3, 8)], frente=[(0, 10), (.5, -6), (1.1, 8), (1.7, -6), (2.3, 8), (2.9, -4)])); caras(A, sorriso=[(0, .1), (2.6, .5)], boca=[(0, .15), (.6, .05), (1.2, .2)]); A.ligar()
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.vertices and o.name.split('.')[0] not in ('colchao',)]:   # móveis entre a câmera e ele
        B_ = [o.matrix_world @ V(*b) for b in o.bound_box]; x0, x1, y0, y1, z1 = min(b.x for b in B_), max(b.x for b in B_), min(b.y for b in B_), max(b.y for b in B_), max(b.z for b in B_)
        if y1 < -.62 and y0 > -3.2 and x1 > -1.5 and x0 < 5.2 and .05 < z1 < 1.3 and x1 - x0 < 3: print('TIRA', o.name, round(x0, 1), round(y0, 1)); o.hide_render = True; o.hide_viewport = True; bpy.data.objects.remove(o, do_unlink=True)
    tt = np.linspace(0, N / 24, 18); p = lambda t: v.onde(t)[1]; voo(N, [(t, (p(t)[0] + 1.55, -2.55, 1.02)) for t in tt], [(t, (p(t)[0] + .55, p(t)[1], .72)) for t in tt], 27, 4, lambda t: V(*p(t), .9))
@E.cena('f7b', 84)
def f7b(cache):
    """Pronto. Casa nova: ele se joga de costas no colchonete, entre as estantes"""
    N = 84; T = N / 24; X = I.biblioteca('tarde'); X['s'].frame_start, X['s'].frame_end = 0, N - 1; A, L = garoto((-3.05, 1.45), 0); k = suave([(.35, 0), (.62, .35), (.86, 1.0), (1.0, .955), (1.16, 1.0)]); es = suave([(1.5, 0), (2.3, 1)]); ab = suave([(.40, 0), (.85, 1)])
    def pose(A, t):
        u, w = k(t), ab(t); r = tomba(A, L, t, u, estica=.7 * es(t), vira=16 * es(t), baixa=-4 * (1 - u))
        for l, e in LADOS: A.braco(l, L(.16 * (1 - w) - .42 * w, e * (.20 + .36 * w), .46 * (1 - w) + .165 * w + .12 * math.sin(math.pi * w)), un(L.E * e * .8 - Z * .5 - L.F * .3), un((L.F * .6 - Z * .3) * (1 - w) + (L.E * e * .75 - L.F * .55) * w), un(-Z * (1 - w) + Z * w + L.F * .1), pose='mesa' if w < .5 else 'solta', ombro=4 + 8 * w)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(-3.0, -1, 1.2)); A.olhar(24, V(-2.6, .6, 3.0)); K.luz('rosto', 'area', (-2.5, 1.2, 2.3), 26, (1, .90, .78), (-3.05, 2.0, .3), .9, reflete=False); caras(A, sorriso=[(0, .4), (.9, .95), (T, .9)], boca=[(.4, .05), (.75, .45), (1.3, .22), (T, .14)]); fecha_(A, N, 5)
    voo(N, [(0, (-2.42, .10, 1.62)), (T, (-2.50, .42, 1.98))], [(0, (-3.02, 1.40, .42)), (1.0, (-3.02, 1.52, .22)), (T, (-3.02, 1.56, .20))], [(0, 25), (T, 27)], 5, lambda t: V(-3.05, 1.7, .3))
def dedo(A, L, l, alvo, dd, pa, w=1.0, pose=None, ombro=3):
    """a ponta do indicador encosta exatamente em alvo"""
    m = np.asarray(alvo, float) - un(dd) * .12; pose = pose or APONTA; M0 = A.M.copy(); e = 1 if l == 'l' else -1
    for _ in range(4): A.M = M0.copy(); A.braco(l, m, L.E * e * .55 - Z * .5 - L.F * .30, dd, pa, pose=pose, ombro=ombro); p = A.P('index_03_' + l); p = p + un(p - A.P('index_02_' + l)) * .018; m = m + (np.asarray(alvo) + Z * .006 - p)
    if w < 1:
        from captura import mistura
        A.M = mistura(A, M0, A.M, w)
ELE = (1.12, -.93)
def no_mapa_(A, L, t, frente=34, baixa=40, **k):
    """ajoelhado na beira do mapa, debruçado"""
    from cenas_dia2 import ajoelha
    return ajoelha(A, L, t, frente=frente, baixa=baixa, **k)
def apoio_(A, L, l, f, s, t): A.braco(l, L(f, s, .058), un(L.E * np.sign(s) * .7 - L.F * .4 + Z * .1), un(L.F * .9 + L.E * np.sign(s) * .12), -Z, pose='mesa', ombro=5)
def mapa_(N, hora='dia', ELE=ELE, **k): X = I.biblioteca(hora, mapa=True, regras=True, **k); X['s'].frame_start, X['s'].frame_end = 0, N - 1; A, L = garoto(ELE, 180); return X, A, L, N / 24
@E.cena('j1', qs('j1'))
def j1(cache):
    """de cima: o Brasil inteiro no chão, a Diretora passeando em cima do Nordeste"""
    N = qs('j1'); X, A, L, T = mapa_(N); w = suave([(3.3, 0), (4.2, 1), (5.4, 1), (6.2, .4)])
    def pose(A, t): no_mapa_(A, L, t, frente=30 + 5 * w(t), baixa=44, vira=-14 * w(t)); apoio_(A, L, 'l', .36, .20, t); apoio_(A, L, 'r', .34 + .16 * w(t), -.20 - .10 * w(t), t)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(1.2, .1, 0)); A.olhar(80, V(1.7, .3, .2)); fecha_(A, N, 3); m = I.no_mapa
    g = B.Galinha([(2.75, 1.05), (m(-36.6, -4.6).x, m(0, -4.6).y), (m(-40, -8.4).x, m(0, -8.4).y), (m(-42.5, -13).x, m(0, -13).y)], [(0, .1), (1.9, 1.05), (2.6, 1.12), (4.6, 1.45), (T, 1.62)]); g.K.update(altura=[(0, .006)], bica=[(2.7, 0), (2.95, 1), (3.1, .2), (3.3, 1), (3.55, 0), (5.2, 0), (5.45, 1), (5.7, 0)], vira=[(0, 0), (1.4, 24), (2.4, 0), (3.8, -26), (4.6, 0)])
    voo(N, [(0, (1.22, -.32, 3.02)), (T, (1.26, -.21, 2.62))], [(0, (1.22, .00, 0)), (T, (1.26, .07, 0))], [(0, 40), (T, 40)], 7)
@E.cena('j3', qs('j3'))
def j3(cache):
    """o dedo desce o litoral do Rio e para em Angra"""
    N = qs('j3'); X, A, L, T = mapa_(N, ELE=(1.08, -.60)); m = I.no_mapa; cam = [(-40.9, -21.6), (-41.0, -22.2), (-42.0, -23.0), (-43.2, -23.05), (-44.32, -23.02)]; P = [np.array(m(*c, .006)) for c in cam]; ts = [1.7, 2.3, 3.1, 3.9, 4.8]; al = lambda t: np.array([chave([(a, p[i]) for a, p in zip(ts, P)], t) for i in range(3)]); w = suave([(.6, 0), (1.6, 1)]); bate = suave([(5.2, 0), (5.35, 1), (5.5, 0), (5.7, 1), (5.85, 0)])
    def pose(A, t): no_mapa_(A, L, t, frente=42, baixa=44, vira=-10, desloca=(.06, 0)); apoio_(A, L, 'r', .34, -.24, t); apoio_(A, L, 'l', .36, .22, t); dedo(A, L, 'r', al(t) + Z * (.10 * (1 - w(t)) + .012 * bate(t)), un(V(.80, .34, -.50)), un(V(.30, -.10, -.95)), w=w(t))
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); fecha_(A, N, 3); a = m(-44.32, -23.0)
    voo(N, [(0, a + V(.10, -.13, .60)), (4.8, a + V(.05, -.15, .44)), (T, a + V(.045, -.15, .38))], [(0, a + V(.08, .035, 0)), (4.8, a + V(.03, -.012, 0)), (T, a + V(.026, -.014, 0))], [(0, 50), (T, 54)], 5, lambda t: a)
@E.cena('j4', qs('j4'))
def j4(cache):
    """ele levanta o olho do mapa e olha para a gente"""
    N = qs('j4'); X, A, L, T = mapa_(N); u = suave([(.5, 0), (1.3, 1)]); du = suave([(3.4, 0), (4.0, 1)])
    def pose(A, t): no_mapa_(A, L, t, frente=26 - 8 * u(t), baixa=38 - 40 * u(t), vira=-4 * u(t), inclina=7 * du(t)); apoio_(A, L, 'l', .34, .20, t); apoio_(A, L, 'r', .33, -.20, t)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); o = V(*olhos(A, L, pose, 3)); c = o + V(.16, .92, .02); A.olhar(0, V(1.3, .1, 0)); A.olhar(20, c); caras(A, sobe=[(0, .1), (1.4, .35), (3.6, .85)], sorriso=[(0, 0), (2, .12)], boca=[(3.4, .02), (4.0, .16)]); fecha_(A, N, 9)
    voo(N, [(0, c + V(0, .12, .0)), (T, c)], [(0, o + V(0, 0, -.06)), (T, o + V(0, 0, -.035))], [(0, 46), (T, 52)], 2.6, lambda t: V(*olhos_agora(A, L)))
def caneta():
    r = q.vazio('caneta'); v = K.cor('caneta_v', (186, 30, 34), .35); pr = K.cor('caneta_p', (24, 24, 28), .5); O = [q.torno('caneta_c', [(0, 0), (.0016, .001), (.0036, .010), (.0062, .016), (.0062, .118), (.0052, .122), (0, .122)], v, 20), q.torno('caneta_b', [(0, -.001), (.0014, 0), (.0018, .006), (.0036, .0095), (0, .0095)], pr, 16)]
    for o in O: o.parent = r
    return r
def liso(P, n=14):
    """curva suave que passa por todos os pontos"""
    P = [np.array(p, float) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; O = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; O += [.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) for u in np.linspace(0, 1, n, endpoint=False)]
    return O + [P[-1]]
def risco(P, larg, anda, m):
    """traço de caneta que cresce: P = pontos no chão, anda(t) = 0..1 do comprimento"""
    P = np.array(P); s = np.append(0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))); n = 160; u = np.linspace(0, s[-1], n); Q = np.stack([np.interp(u, s, P[:, i]) for i in range(3)], 1); T_ = np.gradient(Q, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9; nn = np.stack([-T_[:, 1], T_[:, 0], 0 * T_[:, 0]], 1); la = larg * (1 + .22 * np.sin(u * 190) + .12 * np.sin(u * 77)); A_, B_ = Q - nn * la[:, None] / 2, Q + nn * la[:, None] / 2
    F = np.array([(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); import mercado as ME; o = ME.malha('risco', np.concatenate([A_, B_]), F, np.zeros((len(F), 4, 2)), m); o['viva'] = 1
    ponta = lambda k: np.array([np.interp(k * s[-1], s, P[:, i]) for i in range(3)])
    def f(fr): k = anda(fr / 24) * s[-1]; c = ponta(anda(fr / 24)); ok = (u <= k)[:, None]; o.data.vertices.foreach_set('co', np.concatenate([np.where(ok, A_, c), np.where(ok, B_, c)]).astype(np.float32).ravel()); o.data.update()
    K.por_quadro(f); return ponta
@E.cena('j6', qs('j6'))
def j6(cache):
    """um risco vermelho no litoral; a Diretora bica a tampa da caneta"""
    N = qs('j6'); X, A, L, T = mapa_(N, ELE=(1.62, -.66)); m = I.no_mapa; pts = [(-40.6, -21.3), (-41.2, -22.2), (-42.2, -23.05), (-43.3, -23.10), (-44.4, -23.22), (-45.4, -23.75), (-46.4, -24.2), (-47.2, -24.7)]; anda = suave([(1.3, 0), (1.7, .10), (2.6, .55), (3.5, 1)]); ponta = risco(liso([m(*p, .0085) for p in pts]), .0042, anda, K.cor('tinta_v', (190, 24, 30), .45)); c = caneta(); ei = un(V(.42, -.46, .78)); sai = suave([(3.6, 0), (4.5, 1)]); ch = suave([(.2, 1), (1.2, 0)])
    def alvo(t): return ponta(anda(t)) + Z * .001 + np.array([.25, -.24, .22]) * sai(t) + np.array([.05, -.06, .07]) * ch(t)
    def pose(A, t): no_mapa_(A, L, t, frente=44 - 14 * sai(t), baixa=44, vira=6, desloca=(.08 - .06 * sai(t), 0)); apoio_(A, L, 'l', .32, .24, t); a = alvo(t) + ei * PEGA; pinca(A, L, 'r', a, un(V(-.50, .78, -.38)), un(V(-.80, -.42, -.42)), pose=ESCREVE, cot=.45, voltas=7)
    PEGA = .047
    for _ in range(4):                                                                    # a mão escolhe a caneta: ela passa pela pinça e descansa na curva entre o polegar e o indicador
        A.zera(); pose(A, 2.6); P = A.P; pt = lambda n: P(n) + un(P(n) - P(n.replace('_03_', '_02_'))) * (.019 if 'thumb' in n else .016); a_, b_ = pt('thumb_03_r'), pt('index_03_r'); w_ = P('index_01_r') + un(P('thumb_01_r') - P('index_01_r')) * .020 + Z * .008; ei = un(w_ - (a_ + b_) / 2)
    print('CANETA', np.round(ei, 2), 'pinça', np.round((a_ + b_) / 2 - alvo(2.6), 3), 'mindinho', np.round(P('pinky_02_r'), 3), np.round(P('pinky_03_r'), 3), 'punho', np.round(P('hand_r'), 3))
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0)
    for f in range(N): prende(c, Vector(alvo(f / 24)), un(np.cross(V(0, 1, 0), ei)), ei, f)
    t0 = m(-37.4, -26.2, .012); tp = q.torno('tampa', [(0, 0), (.0070, 0), (.0072, .046), (.0060, .050), (0, .050)], D.materials['caneta_v'], 20); gp = suave([(4.95, 0), (5.15, 1)]); gq = suave([(5.55, 0), (5.8, 1)])
    for f in range(N): k, k2 = gp(f / 24), gq(f / 24); tp.location = t0 + V(.030 * k + .05 * k2, .012 * k + .035 * k2, 0); tp.rotation_euler = (math.pi / 2, 5.0 * k + 6 * k2, .5 + .5 * k - .9 * k2); tp.keyframe_insert('location', frame=f); tp.keyframe_insert('rotation_euler', frame=f)
    g = B.Galinha([(t0.x - .45, t0.y + 1.14), (t0.x - .045, t0.y + .17)], [(0, 0), (2.6, 0), (4.4, 1.07), (T, 1.075)]); g.K.update(altura=[(0, .006)], bica=[(4.6, 0), (4.95, 1), (5.15, .3), (5.55, 1), (5.8, 0)], vira=[(0, 0), (6.1, 0), (6.25, 28)], inclina=[(6.0, 0), (6.2, 14)]); fecha_(A, N, 3); a = m(-43.2, -23.6)
    c1 = int(4.0 * 24); E.CORTES.append(c1); voo(N, [(0, a + V(-.24, -.16, .46)), (T, a + V(-.25, -.18, .42))], [(0, a + V(-.03, .0, .0)), (T, a + V(-.05, -.01, .01))], [(0, 38), (T, 38)], 6, lambda t: a)
    for f in range(c1, N): k = (f - c1) / (N - c1); p = V(*t0) + V(.74 - .05 * k, -.22, .27); al_ = V(*t0) + V(-.02, .085, .125); E.cam(f, p, al_, 44, (p - V(*t0)).length, 4)
ESCREVE = dict(PINCA, index=(30, 38, 14), middle=(46, 52, 24), ring=(64, 62, 34), pinky=(70, 62, 34))                       # caneta: polegar e indicador na frente, médio por baixo, os outros dois recolhidos no papel
def folga_perna(A, pose, N, raio=(.074, .052)):
    """quanto sobra (m) entre mão/antebraço e coxa/canela em cada quadro; negativo = atravessou"""
    def seg(p, a, b): u = b - a; k = np.clip((p - a) @ u / (u @ u), 0, 1); return k, np.linalg.norm(p - a - u * k)
    pior = {}
    for f in range(0, N, 3):
        A.zera(); pose(f / 24)
        for l in 'lr':
            C_, M_ = A.P('lowerarm_' + l), A.P('hand_' + l); D_ = A.P('middle_02_' + l); pts = [(C_ * (1 - k) + M_ * k, .036 - .010 * k) for k in np.linspace(0, 1, 9)] + [(M_ * (1 - k) + D_ * k, .016) for k in np.linspace(.2, 1, 5)]
            for c in 'lr':
                q_, j_, t_ = A.P('thigh_' + c), A.P('calf_' + c), A.P('foot_' + c)
                for p, r in pts:
                    k1, d1 = seg(p, q_, j_); k2, d2 = seg(p, j_, t_); d = min(d1 - r - (raio[0] * (1 - k1) + raio[1] * k1), d2 - r - .048)
                    if d < pior.get((l, c), (9, 0))[0]: pior[(l, c)] = (round(float(d), 3), f)
    A.zera(); print('FOLGA PERNA', pior)
def bilhete():
    r = q.vazio('bilhete'); a = K.quadro('bilhete_f', .150, .114, K.foto('m_bilhete', C.T + 'i_bilhete.png', .85, .2), (0, 0, 0), (0, 0, 0), .006, 10); b = K.quadro('bilhete_v', .150, .114, K.cor('papel_v', (232, 222, 192), .85), (0, .0009, 0), (0, 0, 0), .006, 10); a.parent = r; b.parent = r; return r
@E.cena('j7', qs('j7'))
def j7(cache):
    """ele tira o bilhete do bolso do moletom; no fim, a letra L"""
    N = qs('j7'); T = N / 24; X = I.biblioteca('tarde', mapa=True, regras=True); s = X['s']; s.frame_start, s.frame_end = 0, N - 1; A, L = garoto((.55, .55), 25); c1 = int((T - 3.6) * 24); b = bilhete(); tira = suave([(3.0, 0), (4.1, 1)]); poe = suave([(1.4, 0), (2.4, 1)]); junta_ = suave([(4.2, 0), (5.0, 1)]); alt = .125
    B0, B1 = L(.150, -.035, .295), L(.35, 0, .545); up = un(Z * .72 + L.F * .52); no = un(L.F * .72 - Z * .52)
    def meio(t): k = tira(t); return B0 * (1 - k) + B1 * k + L.F * .10 * math.sin(math.pi * k) + Z * .02 * math.sin(math.pi * k)
    def pose(A, t):
        k, w = tira(t), poe(t); no_chao(A, L, t, alt=alt, frente=-2 + 10 * w, baixa=6 + 24 * w, vira=-16 * (1 - w), joelho=.42, abre=.15); A.braco('l', L(.33, .185, .455), un(L.E * .55 - Z * .8 - L.F * .3), un(L.F * .80 - L.E * .10 - Z * .50), un(-Z * .80 - L.F * .5), pose='solta', ombro=3); A.perna('r', L(.70, -.20, .150), un(Z * .75 + L.F * .30 - L.E * .30), un(L.F * .35 + Z * .95 - L.E * .15)); A.braco('r', L(.235, -.165, .300), un(-L.E * .8 - Z * .35 - L.F * .5), un(L.F * .93 + L.E * .22 - Z * .12), un(-Z - L.F * .1), pose='solta', ombro=2)
        p = meio(t) - L.E * .062 * k - up * .030 * k; pinca(A, L, 'r', p, un((L.E * .72 - Z * .62 + L.F * .10) * (1 - k) + (up * .8 + L.E * .55) * k + L.F * 1.2 * k * (1 - k)), un((L.E * .45 - L.F * .85) * (1 - k) + (L.E * .6 - no * .7) * k), pose=PAPEL, eixo=no * 1.0 if k > .5 else None, cot=.7 + .7 * (1 - k), w=w, diz='bil_r')
        if junta_(t) > 0: pinca(A, L, 'l', meio(t) + L.E * .062 - up * .030, un(up * .8 - L.E * .55), un(-L.E * .6 - no * .7), pose=PAPEL, eixo=no, cot=.7, w=junta_(t), diz='bil_l')
    folga_perna(A, lambda t: pose(A, t), N)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0)
    for f in range(N): t = f / 24; p = meio(t); prende(b, Vector(p) if t > 2.75 else Vector((0, 0, -9)), -L.E, up, f)
    A.olhar(0, V(1.4, .2, 0)); A.olhar(40, Vector(B0)); A.olhar(84, Vector(B1)); caras(A, sobe=[(0, .2), (4.5, .7)], junta=[(0, 0)], boca=[(5, .02), (6, .10)]); fecha_(A, N, 4); E.CORTES.append(c1); o = V(*olhos(A, L, pose, 5)); ce = V(*(B1 - L.E * .036 - up * .026)); io = o + (V(*B1) - o).normalized() * .055
    voo(N, [(0, Vector(L(1.75, .55, .78))), (c1 / 24, Vector(L(1.20, .36, .76)))], [(0, Vector(L(.05, 0, .56))), (c1 / 24, Vector(L(.08, 0, .60)))], [(0, 34), (c1 / 24, 38)], 3, lambda t: V(*olhos_agora(A, L)))
    for f in range(c1, N): k = (f - c1) / (N - c1); k = k * k * (3 - 2 * k); p = io.lerp(ce + (io - ce).normalized() * .13, k); al_ = Vector(B1) * (1 - k) + ce * k; E.cam(f, p, al_, 23 + 21 * k, (p - al_).length, 5)
def livro_aberto(nome='aberto', larg=.44, alt=.30):
    """livro aberto deitado: miolo com as duas páginas curvas e a capa por baixo; origem no meio da lombada"""
    import mercado as ME
    n, k = 60, 8; u = np.linspace(-1, 1, n + 1); z = .020 * (1 - np.abs(u) ** 1.6) ** .8 * (1 - np.exp(-(np.abs(u) / .07) ** 1.2)) + .0115; v = np.linspace(0, 1, k + 1); P = np.array([(a * larg / 2, (b - .5) * alt, c) for a, c in zip(u, z) for b in v]); i = np.arange((n + 1) * (k + 1)).reshape(n + 1, k + 1); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); U = np.array([((a + 1) / 2, b) for a in u for b in v])[F]
    r = q.vazio(nome); o = ME.malha('ab_f', P, F, U, K.foto('m_montanha', C.T + 'i_montanha.png', .7, .25)); c = q.caixa('ab_c', (0, 0, .002), (larg + .014, alt + .012, .004), K.cor('capa_mont', (40, 84, 96), .5)); m = q.caixa('ab_m', (0, 0, .007), (larg - .006, alt - .004, .007), K.cor('miolo', (214, 202, 174), .9))
    for x in (o, c, m): x.parent = r
    return r
@E.cena('l4', qs('l4'))
def l4(cache):
    """livros caem um por cima do outro; o de montanha cai aberto e a câmera mergulha no desenho"""
    N = qs('l4'); T = N / 24; X = I.biblioteca('tarde', regras=True); X['s'].frame_start, X['s'].frame_end = 0, N - 1; R = np.random.default_rng(5); c = V(1.35, .75, 0); pil = []
    def cai(o, t0, p0, p1, z1, g0, g1, rola):
        """arco do arremesso, uma batida pequena e para; rola = voltas no ar"""
        td = .42
        for f in range(N):
            t = f / 24 - t0; u = min(1, max(0, t / td)); q2 = min(1, max(0, (t - td) / .16)); p = Vector(p0).lerp(Vector(p1), min(1, u * .90 + .10 * q2 * (2 - q2))); h = p0[2] + (z1 - p0[2]) * u * u + 4 * .035 * q2 * (1 - q2); p.z = max(h, z1); s_ = 1 - (1 - u) ** 1.5; o.location = p if t > 0 else Vector((0, 0, -9)); o.rotation_euler = (rola * (1 - u) + .10 * q2 * (1 - q2) * 4, .6 * (1 - s_), g0 + (g1 - g0) * s_); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    for i, (k, t0, dx, dy) in enumerate(((3, .0, -.30, .12), (30, .22, .34, .18), (17, .45, -.05, -.22), (41, .66, .26, -.24), (12, .86, -.36, -.20))):
        o = I.livro_solto(k, .032 + .006 * (i % 3), .245, .175, f'livro_s{i}', capa=i); M_ = Matrix.Translation((.12, -.0875, 0)) @ Matrix.Rotation(math.radians(-90), 4, 'Y') @ Matrix.Translation((.016 + .003 * (i % 3), 0, 0)); o.data.transform(M_); cai(o, t0 - .2 * (i == 0), (c.x + dx + 1.1, c.y + dy - .8, 1.1), (c.x + dx, c.y + dy, 0), .0365 * (.5 if i < 2 else 1.0), R.uniform(-3, 3), -math.pi / 2 + R.uniform(-.55, .55), 2 * math.pi)
    o = livro_aberto(); cai(o, 1.05, (c.x + .9, c.y - .9, 1.0), (c.x, c.y, 0), .082, 1.2, .06, 1.1); a = c + V(.105, .045, .105)
    voo(N, [(0, c + V(.02, -.55, 1.18)), (1.5, c + V(.02, -.46, 1.02)), (T, a + V(.0, -.16, .34))], [(0, c), (1.5, c + V(0, -.01, .03)), (T, a)], [(0, 32), (T, 40)], 5, lambda t: c + V(0, 0, .05) if t < 1.6 else a)
def deitados(n, k0, sem=4):
    """n livros deitados, um em cima do outro: (altura do meio, giro, grossura, comprimento, fundura, capa)"""
    r = random.Random(sem + k0); z = 0; o = []
    for i in range(n): w = r.uniform(.030, .046); o.append((z + w / 2, r.uniform(-.16, .16), w, r.uniform(.235, .275) - .004 * i, r.uniform(.165, .19), k0 + i * 5)); z += w + .0008
    return o
def monte(x, y, z, giro):
    """matriz de um livro deitado com a lombada virada para +y (a câmera) e o meio em (x, y)"""
    c, s_ = math.cos(giro), math.sin(giro); G = np.array([[c, -s_, 0, x], [s_, c, 0, y], [0, 0, 1, z], [0, 0, 0, 1.]]); return G @ np.array([[0, 0, 1, -.125], [0, -1, 0, .09], [1, 0, 0, 0], [0, 0, 0, 1.]])
@E.cena('h4', qs('h4'))
def h4(cache):
    """ele conta uma história com as mãos; ela inclina a cabeça"""
    N = qs('h4'); T = N / 24; X = I.biblioteca('dia', regras=True); X['s'].frame_start, X['s'].frame_end = 0, N - 1; A, L = garoto((-.25, .55), 90, chao=True); g1 = suave([(.4, 0), (1.2, 1), (2.6, 1), (3.1, .25), (3.8, 1), (4.6, 1), (5.2, .1), (6.2, .0)]); g2 = suave([(3.0, 0), (3.7, 1), (4.7, 1), (5.4, 0)])
    def pose(A, t):
        a, b_ = g1(t), g2(t); tr = .02 * math.sin(t * 9.0) * a; r = no_chao(A, L, t, frente=4 + 6 * b_, baixa=8 - 14 * b_, alt=.016, joelho=.43, abre=.19, resp=1.2, torce=6 * math.sin(t * 1.6) * a, vira=4 * math.sin(t * 1.1), inclina=5 * math.sin(t * 1.4))
        for l, e in LADOS:                                                      # conta a história com as mãos perto do peito, cotovelo dobrado, uma mão puxando a outra
            f_ = .5 + .5 * math.sin(t * 2.3 + (0 if l == 'l' else 1.1)); A.braco(l, L(.27 + .05 * f_ * a + .02 * b_, e * (.13 + .05 * a * f_ + .15 * b_), .37 + .07 * a * f_ + .13 * b_ + tr * e), un(L.E * e * 1.0 - Z * .9 - L.F * .45), un(L.F * (.62 - .2 * b_) + Z * (.30 + .30 * b_) - L.E * e * (.25 - .45 * b_)), un(-L.E * e * (.55 - .35 * b_) + Z * (.55 + .2 * b_) + L.F * .1), pose=ABERTA, ombro=3 + 3 * b_)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); pano.veste(A, 'h4', N - 1); A.olhar(0, V(.75, .55, .3)); fala = [(i * .19, .10 + .32 * abs(math.sin(i * 1.9)) * (.35 if 24 < i < 28 else 1)) for i in range(int(T / .19) + 1)]; caras(A, boca=fala, sorriso=[(0, .25), (3, .15), (5.4, .7)], sobe=[(0, .2), (3.6, .9), (5, .3)]); fecha_(A, N, 6)
    pl = I.Livros(5); al_ = lambda x, y, n, k0: [pl.põe(monte(x, y, z_, gi_), w_, h_, d_, k_) for z_, gi_, w_, h_, d_, k_ in deitados(n, k0)]; al_(-.24, .99, 8, 3); al_(.02, 1.06, 3, 21); pl.cria('pilha_h4')     # os livros que ele já leu, empilhados ao lado
    g = B.Galinha([(.78, .55)], giro=-90); g.K.update(inclina=[(0, 0), (1.5, 0), (1.62, 24), (2.7, 24), (2.82, 0), (3.8, 0), (3.92, -22), (5.0, -22), (5.1, 0), (6.0, 0), (6.15, 20)], olha=[(0, -16), (3.7, -24), (5.2, -14)], vira=[(0, 0), (2.9, 0), (3.0, 18), (3.6, 18), (3.7, 0)])
    voo(N, [(0, (.55, 2.95, .66)), (T, (.38, 2.55, .60))], [(0, (.16, .5, .42)), (T, (.16, .5, .42))], [(0, 35), (T, 36)], 4, lambda t: V(-.1, .55, .7))
@E.cena('h5', qs('h5'))
def h5(cache):
    """um ovo em cima do livro de chamada; ela sai de peito estufado"""
    N = qs('h5'); T = N / 24; X = I.biblioteca('manha'); X['s'].frame_start, X['s'].frame_end = 0, N - 1; c = V(1.55, .95, 0); q.caixa('cham_c', (c.x, c.y, .016), (.21, .29, .032), K.cor('cham_azul', (34, 66, 104), .5), giro=(0, 0, .28)); K.quadro('cham_f', .208, .288, K.foto('m_chamada', C.T + 'i_chamada.png', .5, .35), (c.x, c.y, .0326), (-90, 0, math.degrees(.28))); m = K.cor('ovo', (206, 150, 108), .42)
    o = q.torno('ovo', [(.0215 * math.sin(a) * (1 + .13 * math.cos(a)) * 1.02, -.0285 * math.cos(a)) for a in np.linspace(0, math.pi, 26)], m, 40); ro = suave([(0, 0), (.5, 1), (.9, .72), (1.3, .86), (1.7, .80)])
    for f in range(N): k = ro(f / 24); o.location = c + V(-.020 + .030 * k, -.045, .0326 + .0212); o.rotation_euler = (math.pi / 2 * 1.02, .030 * k / .0212, .9); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    g = B.Galinha([(c.x - .10, c.y + .30), (c.x - .5, c.y + .55), (c.x - 1.25, c.y + .85)], [(0, .0), (.9, .02), (2.6, .55), (3.2, .58), (T, 1.1)]); g.K.update(asas=[(.0, .9), (.8, .5), (1.2, 0), (3.0, 0), (3.1, .8), (3.8, .2)], olha=[(0, -14), (3.0, -30), (3.9, -12)], corpo=[(0, -8)], vira=[(0, 0), (.5, 26), (.95, 26), (1.1, 0)]); K.luz('rebate', 'area', (c.x + .4, c.y - .9, .7), 5, (1, .92, .80), c + V(0, 0, .05), .6, reflete=False)
    voo(N, [(0, c + V(.16, -.50, .22)), (T, c + V(.09, -.40, .165))], [(0, c + V(-.03, .04, .085)), (T, c + V(-.02, .02, .075))], [(0, 38), (T, 42)], 3.5, lambda t: c + V(0, -.05, .055))
