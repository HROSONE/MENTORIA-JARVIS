"""PARTE 5: o mercado cheio, a prateleira do café vazia e o jornal"""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, cidade3d as C, atuar, mercado as ME
from cenas_cidade import menino, mira, voo, qs, chave
from cenas_dia1 import chaves
from poses import *
D = bpy.data; V = lambda *a: Vector(a)
@E.cena('me', 6)
def me_(cache):
    """prova do mercado, sem ninguém"""
    s, M, p = ME.mercado(); s.frame_start, s.frame_end = 0, 5
    for f, (p, a, l) in enumerate((((0, -7.5, 1.5), (0, 4, 1.2), 24), ((-.6, -.5, 1.25), (-1.3, 3.5, 1.0), 26), ((-.7, 1.2, 1.2), (1.3, 3.0, 1.5), 22), ((3.1, 3.5, 1.5), (0, 8.4, 1.2), 26), ((4.5, -3.2, 1.7), (-3, -9, 1.0), 24), ((-1.55, -1.5, 1.13), (1.5, -1.2, 1.0), 22))): p, a = V(*p), V(*a); E.cam(f, p, a, l, (a - p).length, 9)
NEUTRO = 0
def caras(A, **k):
    """expressão por chaves: nome=[(t, valor)]; 'sobe' = as duas sobrancelhas do lado de dentro, 'junta' = testa franzida"""
    for n, L in k.items():
        if n == 'sorriso': chaves(A, 'mouth-corner-puller', L); chaves(A, 'bochecha', [(t, .7 * x) for t, x in L]); continue
        for m in dict(sobe=('eyebrows-left-inner-up', 'eyebrows-right-inner-up')).get(n, (n,)): chaves(A, m, L)
def na_mao(v, o, l, t0, M0):
    """objeto parado em M0 até t0; daí em diante preso na mão l"""
    est = {}; o.rotation_mode = 'QUATERNION'
    def j(A, t):
        f = round(t * 24)
        if est.get('fim', -1) >= f: return
        est['fim'] = f; H = A.M[A.ix['hand_' + l]].copy()
        if t < t0: M = np.array(M0)
        else: est.setdefault('r', np.linalg.inv(H) @ np.array(M0)); M = H @ est['r']
        p, qt, _ = Matrix(M.tolist()).decompose()
        if 'q' in est and est['q'].dot(qt) < 0: qt.negate()
        est['q'] = qt; o.location = p; o.rotation_quaternion = qt; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    v.leva_junto.append(j)
def suave(L): return lambda t: chave(L, t)
def cadeira(pts, andado, N, prep, **k):
    """como o menino() da avenida, mas prep(v) põe os gestos antes de gravar"""
    import roupas, veiculos as W
    from cenas_hospital import pijama
    A = E.ator((0, 0, 0), 0); pijama(); roupas.moletom(A, (0, 0, 0), 0); v = W.Cadeira(A, W.Trilho(pts, andado)) if len(pts) > 1 else W.Cadeira(A, W.Trilho(pts, giro=k.pop('giro', 0))); v.K.update(k.pop('K', {})); [setattr(v, a, b) for a, b in k.items()]; prep(v); v.anima(0, N - 1); A.gravar(0, N - 1, lambda t: v.pose(A, t), pre=0, segura=0); atuar.piscadas(A, 0, N - 1, semente=N); return A, v
@E.cena('e4', qs('e4'))
def e4(cache):
    """de dentro da prateleira: ele passa por arroz, feijão, água e pega o chocolate"""
    alvo = V(-1.1425, 2.94, .891); fora = lambda n, x, y, k, j: n == 'choco' and k == 0 and j < 5 and abs(y - alvo.y) < .04 and abs(x - alvo.x) < .07
    N = qs('e4'); s, M, P = ME.mercado(tira=fora); s.frame_start, s.frame_end = 0, N - 1; T = N / 24; tp = T - 2.0; ba = P['choco']; b = ME.malha('barra', ba.P - [0, 0, .079], ba.F, ba.U.reshape(-1, 2), D.materials['m_choco']); M0 = Matrix.Translation(alvo) @ Matrix.Rotation(math.radians(90), 4, 'Z')
    def prep(v):
        w = suave([(tp - .9, 0), (tp - .1, 1), (T, 1)]); vai = suave([(tp + .15, 0), (tp + 1.1, 1)])
        Ti = np.eye(4); _, p_, g_ = v.onde(tp); c_, s_ = math.cos(math.radians(g_)), math.sin(math.radians(g_)); Ti[:2, :2] = [[c_, -s_], [s_, c_]]; Ti[:2, 3] = p_; topo = (np.linalg.inv(Ti) @ np.array([alvo.x, alvo.y, alvo.z + .058, 1]))[:3]
        def m(A, L, t): k = vai(t); fim = L(.31, .06, 1.02); arco = Z * .05 * math.sin(math.pi * k) + L.F * .04 * math.sin(math.pi * k); d0, d1 = -Z * .72 + L.E * .62 + L.F * .20, L.F * .45 - L.E * .62 + Z * .62; p0, p1 = -L.E * .85 - Z * .45, -L.F * .75 - Z * .15 - L.E * .30; pinca(A, L, 'l', topo * (1 - k) + fim * k + arco, un(d0 * (1 - k) + d1 * k + L.F * .8 * math.sin(math.pi * k)), un(p0 * (1 - k) + p1 * k), pose=PAPEL, eixo=un(L.E * (1 - k) + (L.F * .95 + Z * .30) * k), w=w(t), cot=.55, diz='choco')
        v.mao.append(m); na_mao(v, b, 'l', tp, M0)
    A, v = cadeira([(-.60, -2.9), (-.62, 0), (-.62, 2.72)], [(0, 0), (tp - 1.0, 5.55), (tp - .5, 5.62)], N, prep, K=dict(olha=[(.2, 30), (1.0, 50), (tp - 1.4, 50), (tp - .6, 46), (tp + .3, 44), (tp + 1.0, 26)], baixa=[(0, 4), (tp - .6, 10), (tp + 1.1, 24)]))
    for f in range(0, N, 6): t = f / 24; y = v.onde(t)[1][1]; A.olhar(f, V(-1.2, y + .25, .95) if t < tp - .8 else (alvo if t < tp + .5 else V(-.72, 3.0, 1.0)))
    caras(A, sobe=[(0, .1), (2.5, .4), (tp, .3)], boca=[(0, .05), (2.4, .22), (tp + .4, .1)], sorriso=[(tp, 0), (tp + 1.0, .5)]); A.ligar(); y = lambda t: v.onde(t)[1][1]; tt = np.linspace(0, T, 40)
    voo(N, [(t, (-1.62, y(t) + .42 - .28 * chave([(tp - 1, 0), (tp + .5, 1)], t), 1.235)) for t in tt], [(t, (-.66, y(t) + .06, 1.07)) for t in tt], 21, 3.2, lambda t: V(-.66, y(t), 1.12))
@E.cena('e5', qs('e5'))
def e5(cache):
    """a única prateleira vazia; a câmera sobe até a placa CAFÉ"""
    N = qs('e5'); s, M, _ = ME.mercado(); s.frame_start, s.frame_end = 0, N - 1; T = N / 24
    A, v = cadeira([(-.62, .9), (-.55, 1.7), (-.20, 2.42), (.18, 2.5)], [(0, .35), (1.7, 1.86)], N, lambda v: setattr(v, 'maos', 'aro'), K=dict(olha=[(0, -20), (1.4, 0), (2.4, 18), (4.2, -16)], baixa=[(1.2, 0), (2.2, 8), (3.4, -20)])); mira(A, v, N, [(0, (1.3, 2.6, 1.0)), (2.4, (1.3, 1.6, .9)), (3.3, (1.1, 2.5, 2.4))]); A.ligar()
    voo(N, [(0, (-1.02, 3.75, .95)), (1.5, (-1.0, 3.55, 1.05)), (T, (-.98, 2.4, 2.02))], [(0, (1.2, 2.75, .90)), (1.5, (1.2, 2.75, 1.0)), (T - .7, (1.05, 2.5, 2.30)), (T, (1.05, 2.5, 2.33))], [(0, 21), (T, 27)], 6)
@E.cena('e6', qs('e6'))
def e6(cache):
    """de dentro da prateleira vazia: as peças se juntam no rosto dele (os flashes entram na edição)"""
    N = qs('e6'); s, M, _ = ME.mercado(); s.frame_start, s.frame_end = 0, N - 1; T = N / 24
    A, v = cadeira([(.12, 2.5)], None, N, lambda v: setattr(v, 'maos', 'colo'), giro=90, K=dict(olha=[(0, 0), (2.0, 10), (3.4, -12), (5.4, 8), (7.0, 0)], baixa=[(0, 4), (3, 10), (6, 4), (8, -2)], frente=[(5, 2), (8, 7)]))
    mira(A, v, N, [(0, (1.4, 2.5, 1.0)), (2.2, (1.3, 2.9, .8)), (3.6, (1.3, 2.1, .9)), (5.6, (1.3, 2.7, 1.3)), (7.2, (1.4, 2.5, 1.12))]); caras(A, sobe=[(0, .15), (3, .3), (7, .85), (T, .9)], boca=[(0, .04), (6, .08), (7.6, .30), (T, .26)]); A.ligar()
    voo(N, [(0, (1.50, 2.56, 1.13)), (T, (1.24, 2.50, 1.15))], [(0, (0, 2.5, 1.10)), (T, (0, 2.5, 1.17))], [(0, 26), (T, 34)], 3)
def folha_jornal():
    r_ = q.vazio('jornal'); a = K.quadro('jornal_f', .29, .406, K.foto('m_jornal', C.T + 'm_jornal.png', .85, .2), (0, 0, 0), (0, 0, 0), .012, 14); b = K.quadro('jornal_v', .29, .406, K.foto('m_jornal2', C.T + 'm_jornal2.png', .85, .2), (0, .0016, 0), (0, 0, 180), -.012, 14)
    for o in (a, b): o.parent = r_
    return r_
def segura_jornal(v, chaves_):
    """as duas mãos nas beiradas do jornal: chaves_ = [(t, (frente, altura, inclinação em graus: 0 = em pé, 90 = deitado))]"""
    J = folha_jornal(); J.rotation_mode = 'QUATERNION'; k = lambda t: [chave([(a, b[i]) for a, b in chaves_], t) for i in range(3)]; feito = {}
    def m(A, L, t):
        f, z, g = k(t); g = math.radians(g); up = Z * math.cos(g) + L.F * math.sin(g); no = L.F * math.cos(g) - Z * math.sin(g)       # no = costas do papel
        for l, e in LADOS: p = L(f, e * .128, z) - up * .085; pinca(A, L, l, p, un(up * .80 - L.E * e * .60), un(-no * .80 - L.E * e * .50), pose=PAPEL, eixo=no, cot=.75, diz='jornal_' + l)
    def j(A, t):
        fr = round(t * 24)
        if fr in feito: return
        feito[fr] = 1; f, z, g = k(t); M = Matrix(v.T.tolist()) @ Matrix.Translation((0, -f, z)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(math.radians(-g), 4, 'X'); p, qt, _ = M.decompose(); J.location = p; J.rotation_quaternion = qt; J.keyframe_insert('location', frame=fr); J.keyframe_insert('rotation_quaternion', frame=fr)
    v.mao.append(m); v.leva_junto.append(j); return J
PEGA = dict(index=(6, 16, 10), middle=(10, 20, 12), ring=(14, 24, 14), pinky=(18, 26, 16), polegar=.62, leque=2)
@E.cena('e7', qs('e7'))
def e7(cache):
    """NÃO DURMAM: primeiro por cima do ombro, chegando na manchete; depois de frente, o jornal desce e mostra o rosto"""
    N = qs('e7'); s, M, _ = ME.mercado(); s.frame_start, s.frame_end = 0, N - 1; T = N / 24; c = int(N * .60); tc = c / 24
    A, v = cadeira([(.9, -5.6)], None, N, lambda v: (setattr(v, 'maos', 'colo'), segura_jornal(v, [(0, (.36, .985, 28)), (tc - .05, (.35, .995, 26)), (tc, (.35, 1.115, 12)), (tc + .8, (.35, 1.115, 12)), (T - .3, (.31, .76, 58))])), giro=20, K=dict(baixa=[(0, 20), (tc, 16), (tc + 1, 16), (T - .4, 4)], frente=[(0, 3)]))
    L = lambda f, e, z: V(*(v.T @ np.array([e, -f, z, 1]))[:3]); mira(A, v, N, [(0, tuple(L(.36, 0, 1.0))), (T - 1.0, tuple(L(3, .2, 1.1)))]); caras(A, sobe=[(0, .3), (T - 1.2, .5), (T - .4, .95)], boca=[(0, .05), (T - 1, .1), (T - .3, .28)]); A.ligar(); E.CORTES.append(c)
    for f in range(N):
        t = f / 24
        if f < c: k = chave([(0, 0), (tc - .3, 1)], t); p, a, l = L(-.34 + .28 * k, -.44 + .20 * k, 1.44 + .03 * k), L(.36, -.03 * (1 - k), 1.0 + .03 * k), 34 + 18 * k
        else: k = (t - tc) / (T - tc); p, a, l = L(1.35 - .28 * k, .10, 1.20), L(.05, 0, 1.13 + .03 * k), 50
        E.cam(f, p, a, l, (a - p).length if f < c else (L(.03, 0, 1.18) - p).length, 4.5)
@E.cena('e10', qs('e10'))
def e10(cache):
    """parado um tempão, pequeno no corredor cheio"""
    N = qs('e10', 1.2); s, M, _ = ME.mercado(); s.frame_start, s.frame_end = 0, N - 1; T = N / 24
    A, v = cadeira([(0, .8)], None, N, lambda v: (setattr(v, 'maos', 'colo'), segura_jornal(v, [(0, (.27, .70, 74))])), giro=0, K=dict(baixa=[(0, 22)], frente=[(0, 5)])); mira(A, v, N, [(0, (0, .3, .7))]); caras(A, sobe=[(0, .7)]); A.ligar(); voo(N, [(0, (.12, -6.6, 1.55)), (T, (.05, -7.4, 1.62))], [(0, (0, 1, 1.15)), (T, (0, 1, 1.15))], 30, 7, lambda t: V(0, .8, 1))
@E.cena('e11', qs('e11'))
def e11(cache):
    """o arrepio: ele dormiu e acordou. Olha para a própria mão"""
    N = qs('e11'); s, M, _ = ME.mercado(); s.frame_start, s.frame_end = 0, N - 1; T = N / 24
    def prep(v):
        v.maos = 'colo'; w = suave([(4.6, 0), (6.0, 1)])
        def m(A, L, t): g = math.radians(14 * math.sin(max(0, t - 6.0) * 1.1)); mao_alta(A, L, 'r', (.30, -.105 + .004 * math.sin(t * 7), .955), un(Z * .93 + L.E * .22 + L.F * .20), un(-L.F * math.cos(g) + L.E * math.sin(g)), dict(ABERTA, leque=5), w(t), cot=.62)
        v.mao.append(m)
    A, v = cadeira([(0, .8)], None, N, prep, giro=0, K=dict(baixa=[(0, 12), (2, 0), (4.8, 0), (6.0, 15)], olha=[(0, 0), (1.6, 10), (3.4, -8), (5.0, -2), (6.2, -10)], frente=[(0, 3)])); mira(A, v, N, [(0, (0, .3, .7)), (1.2, (.8, -3, 1.3)), (3.2, (-.6, -3, 1.2)), (5.0, (-.11, .46, 1.02))]); caras(A, sobe=[(0, .5), (3, .8), (6.4, 1)], boca=[(0, .05), (2, .18), (6.4, .32)], olhos=[(0, 0)]); A.ligar()
    voo(N, [(0, (.42, -1.35, 1.12)), (T, (.20, -.16, 1.17))], [(0, (0, .8, 1.10)), (T, (-.02, .8, 1.165))], [(0, 38), (T, 44)], 3.2, lambda t: V(0, .72, 1.18))
@E.cena('f4', qs('f4'))
def f4(cache):
    """de dentro do freezer apagado: ele abre, faz cara de nojo e fecha"""
    N = qs('f4'); s, M, _ = ME.mercado(); s.frame_start, s.frame_end = 0, N - 1; T = N / 24; HX, HY = .435, 8.195
    for o in [o for o in D.objects if str(o.get('porta', '')).startswith('1Cube_whi')]: D.objects.remove(o)
    q.caixa('fundo_f', (.1, 8.93, 1.1), (3.4, .04, 1.5), K.cor('interior_f', (150, 156, 158), .5)); P_ = [o for o in D.objects if str(o.get('porta', '')) == '1Cube.003']; piv = q.vazio('piv', (HX, HY, 0)); ang = suave([(1.1, 0), (2.3, 58), (4.3, 60), (5.0, 0)])
    for o in P_: w = o.matrix_world.copy(); o.parent = piv; o.matrix_parent_inverse = Matrix.Translation((-HX, -HY, 0)); o.matrix_basis = w
    for f in range(N): piv.rotation_euler = (0, 0, math.radians(ang(f / 24))); piv.keyframe_insert('rotation_euler', frame=f)
    def prep(v):
        v.maos = 'colo'; w = suave([(.1, 0), (.9, 1), (5.05, 1), (5.8, 0)])
        def m(A, L, t): a = math.radians(ang(t)); hx, hy = HX - .60 * math.cos(a) , HY - .60 * math.sin(a) - .065; f_, e_ = hy - 7.64, -(hx + .40); mao_alta(A, L, 'r', (f_ - .085, e_ - .03 * math.sin(a), 1.06), un(L.F * .9 - L.E * .35 + Z * .12), un(-L.E * -.55 - Z * .55), 'segura', w(t), cot=.5)
        def nariz(A, L, t): i = A.ix['head']; p0 = np.append(np.asarray(A.D['olho'], float) + [0, -.024, -.036], 1); n = (A.M[i] @ np.linalg.inv(A.R0[i]) @ p0)[:3]; pinca(A, L, 'l', n, un(Z * .62 - L.F * .55 - L.E * .45), un(-L.F * .6 - L.E * .5), pose=PAPEL, eixo=-L.E, w=suave([(2.7, 0), (3.2, 1), (5.4, 1), (6.4, 0)])(t), cot=.8, diz='nariz')
        v.mao += [m, nariz]
    A, v = cadeira([(-.40, 7.64)], None, N, prep, giro=180, K=dict(frente=[(0, 6), (.9, 22), (2.2, 12), (2.9, -4), (4.2, 4), (5, 14), (6, 2)], olha=[(0, -18), (2, -22), (2.8, 12), (3.6, 20), (4.2, -14)], baixa=[(0, 6), (2, 10), (3, 4)])); mira(A, v, N, [(0, (.1, 8.4, 1.0)), (4.9, (-.5, 9, 1.2))])
    caras(A, sobe=[(0, .2), (2.4, .1)], pisca=[(2.5, 0), (2.8, .55), (4.8, .5), (5.4, 0)], boca=[(0, .05), (2.6, .1), (3, 0)]); A.ligar(); K.luz('luz_f4', 'area', (.05, 8.55, 1.55), 9, (.86, .94, 1), (-.4, 7.6, 1.1), .5, .3, reflete=False); ca = ME.tex('carne', .35); r = np.random.default_rng(3); q.caixa('grade', (.10, 8.40, .985), (.66, .30, .010), M['br'])
    for i, (x, y, z) in enumerate(((-.13, 8.38, .99), (.09, 8.40, .99), (.31, 8.38, .99), (-.12, 8.38, 1.035))): q.caixa('bandeja', (x, y, z + .012), (.20, .15, .024), M['br'], bisel=.006); 1; K.quadro('carne', .18, .13, ca, (x, y, z + .027), (-90, 0, r.uniform(-8, 8)))
    mo = q.vazio('mosca'); pr = K.cor('mosca_c', (22, 24, 26), .35); az = K.cor('mosca_a', (150, 160, 170), .3); q.PAI[0] = mo; q.torno('corpo', [(0, -.0035), (.0016, -.002), (.0019, 0), (.0014, .0025), (0, .0036)], pr, 12); [q.caixa('asa', (e * .0026, .0008, .0012), (.0040, .0050, .0002), az, bisel=0) for e in (-1, 1)]; q.PAI[0] = None
    for f in range(N): t = f / 24; mo.location = (.12 + .16 * math.sin(t * 2.9) + .03 * math.sin(t * 11), 8.34 + .05 * math.sin(t * 3.7 + 1), 1.12 + .07 * math.sin(t * 4.3) + .02 * math.sin(t * 13)); mo.rotation_euler = (1.2, 0, t * 5); [mo.keyframe_insert(k, frame=f) for k in ('location', 'rotation_euler')]
    voo(N, [(0, (.27, 8.78, 1.20)), (T, (.25, 8.74, 1.19))], [(0, (-.20, 7.6, 1.09)), (T, (-.22, 7.6, 1.10))], 23, 5, lambda t: V(-.4, 7.75, 1.15))
