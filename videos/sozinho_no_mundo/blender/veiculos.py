"""O Henrizinho na cadeira de rodas e na bicicleta: rodas giram pela distância, mãos no aro ou no guidão, pés no apoio ou no pedal.
Uso: C = Cadeira(A, Trilho(pts, andado)); A.gravar(0, n, C.pose) ; B = Bicicleta(A, Trilho(...), galinha=True)"""
import bpy, os, math, numpy as np, cenarios as K, quarto as q, atuar
from mathutils import Matrix, Vector
from poses import *
from bichos import Trilho, chave
D = bpy.data; AQ = os.path.dirname(os.path.abspath(__file__)); rz = lambda g: rot(Z, g)
def pega(*nomes):
    with D.libraries.load(AQ + '/veiculos.blend') as (f, t): t.collections = list(nomes)
    O = {}
    for c in t.collections:
        v = q.vazio('v_' + c.name); O[c.name] = v; p = c.objects[0].location.copy(); v['piv'] = p
        for o in list(c.objects): bpy.context.scene.collection.objects.link(o); o.parent = v; o.location = (0, 0, 0)
    return O
class Veiculo:
    def __init__(s, A, trilho): s.A, s.tr = A, trilho; s.K = {}; s.mao, s.leva_junto = [], []; s.L0 = Lugar((0, 0), 0); s.raiz = q.vazio('veiculo')
    def k(s, n, t, pad=0): return chave(s.K[n], t) if n in s.K else pad
    def onde(s, t): d = s.tr.d(t); p, g = s.tr.em(d); return d, p, g
    def leva(s, t):
        """leva a pose (feita na origem) para o lugar do caminho"""
        _, p, g = s.onde(t); T = np.eye(4); T[:3, :3] = rz(g); T[:2, 3] = p; T[2, 3] = s.k('altura', t); s.T = T; s.A.M = np.einsum('ij,njk->nik', T, s.A.M)
    def anima(s, f0, f1):
        for f in range(f0, f1 + 1):
            t = f / 24; d, p, g = s.onde(t); v = s.raiz; v.location = (*p, s.k('altura', t)); v.rotation_euler = (0, 0, math.radians(g)); v.keyframe_insert('location', frame=f); v.keyframe_insert('rotation_euler', frame=f)
            for o, e in s.gira(t, d): o.rotation_euler = e; o.keyframe_insert('rotation_euler', frame=f)
            for o, l in s.move(t, d): o.location = l; o.keyframe_insert('location', frame=f)
    def move(s, t, d): return ()
    def rosto(s, t):
        A = s.A; A.zera(); s.pose(A, t); i = A.ix['head']; p0 = np.append(rz(A.giro) @ np.asarray(A.D['olho'], float), 1.0); return (A.M[i] @ np.linalg.inv(A.R0[i]) @ p0)[:3]
class Cadeira(Veiculo):
    """K: olha (graus, + = esquerda dele), baixa, frente, torce. braços = 'aro' (empurra), 'colo'"""
    RODA, ARO, BY = .300, .253, .10                                                # raio da roda, raio do aro, quanto a bacia fica para trás da origem da cadeira
    def __init__(s, A, trilho, ritmo=1.15):
        super().__init__(A, trilho); s.O = pega('cad_corpo', 'cad_roda_e', 'cad_roda_d'); s.ritmo = ritmo; s.maos = 'aro'
        for n, o in s.O.items(): o.parent = s.raiz; p = Vector(o['piv']); o.location = p
    def gira(s, t, d):
        r = math.degrees(d / s.RODA); return ((s.O['cad_roda_e'], (math.radians(r), 0, 0)), (s.O['cad_roda_d'], (math.radians(r), 0, 0)))
    def pose(s, A, t):
        L = Lugar((0, 0), 0); d = s.tr.d(t); vel = max(0, (s.tr.d(t + .1) - s.tr.d(t - .1)) / .2); c = (t / s.ritmo) % 1 if vel > .05 else 0; emp = min(1, vel / .3) if s.maos == 'aro' else 0                      # 0..0,5 empurra; o resto volta solto
        u = c / .5 if c < .5 else 1 - (c - .5) / .5; u = u * u * (3 - 2 * u); solto = 0 if c < .5 else math.sin((c - .5) / .5 * math.pi); r = corpo(A, L, t, .535, frente=s.k('frente', t, 1) + emp * (2 + 9 * u), torce=s.k('torce', t), baixa=s.k('baixa', t, 2), vira=s.k('olha', t), inclina=s.k('inclina', t), desloca=(-s.BY, 0))
        for l, e in LADOS: A.perna(l, L(.415, e * .150, .186), L.F * .55 + Z + L.E * e * .10, L.F + L.E * e * .12)
        if s.maos == 'aro':
            for l, e in LADOS:
                g = math.radians(-14 + 66 * u * emp); ra = s.ARO + .018 + .055 * solto * emp; p = L(-.221 + math.sin(g) * ra, e * (.352 + .035 * solto * emp), .300 + math.cos(g) * ra); tg = L.F * math.cos(g) - Z * math.sin(g); ra_ = L.F * math.sin(g) + Z * math.cos(g)
                A.braco(l, p + ra_ * .02, L.E * e * .75 - L.F * .55 + Z * .10, un(tg * .55 - ra_ * .55 + L.E * e * .10), un(-L.E * e * .55 - ra_ * .6), pose='segura', ombro=4 + 1.0 * r)
        else: nas_coxas(A, L, .535, r, t, frente=.12, abre=.12)
        for m in s.mao: m(A, L, t)                                                  # gestos: função(A, L, t) no espaço da cadeira, antes de ir para o lugar
        s.leva(t)
        for m in s.leva_junto: m(A, t)                                              # objetos na mão: função(A, t) já no mundo
class Bicicleta(Veiculo):
    RODA, PED, C = .313, .137, None
    def __init__(s, A, trilho, relacao=2.1):
        super().__init__(A, trilho); s.O = pega('bic_quadro', 'bic_roda_f', 'bic_roda_t', 'bic_pedivela', 'bic_pedal_e', 'bic_pedal_d'); s.rel = relacao
        for n, o in s.O.items(): o.parent = s.raiz; o.location = Vector(o['piv'])
        s.c = np.array(s.O['bic_pedivela']['piv']); s.pe = {l: np.array(s.O['bic_pedal_' + x]['piv']) for l, x in (('l', 'e'), ('r', 'd'))}
    def ang(s, t): return s.tr.d(t) / s.RODA / s.rel
    def pedal(s, l, t): v = s.pe[l] - s.c; a = s.ang(t); R = rot([1, 0, 0], math.degrees(a)); return s.c + R @ v
    def gira(s, t, d): w = d / s.RODA; return ((s.O['bic_roda_f'], (w, 0, 0)), (s.O['bic_roda_t'], (w, 0, 0)), (s.O['bic_pedivela'], (s.ang(t), 0, 0)))
    def move(s, t, d): return tuple((s.O['bic_pedal_' + x], s.pedal(l, t)) for l, x in (('l', 'e'), ('r', 'd')))
    def pose(s, A, t):
        L = Lugar((0, 0), 0); a = s.ang(t); em = s.k('empe', t); g = math.sin(a) * (1.2 + 5 * em); f = s.k('frente', t, 13) + 14 * em; sel = np.array([0, .058, .842]); r = corpo(A, L, t, sel[2] + .10 * em, frente=f, lado=g, baixa=s.k('baixa', t, 0), vira=s.k('olha', t), desloca=(-sel[1] + .13 * em, math.sin(a) * .02 * em))
        for l, e in LADOS: p = s.pedal(l, t); A.perna(l, np.array([e * .118, p[1] + .055, p[2] + .082]), L.F + Z * .55 + L.E * e * .10, L.F - Z * (.10 + .12 * math.sin(a + (0 if l == 'l' else math.pi))) + L.E * e * .06)
        for l, e in LADOS:                                                          # a manopla aponta para trás e para fora; a palma vem por cima e os dedos dão a volta
            eixo = un(L.F * -.79 + L.E * e * .61 - Z * .08); g_ = L(.427, e * .226, .960); pa = un(-Z * .80 - L.E * e * .42 - L.F * .20); pa = un(pa - eixo * (pa @ eixo)); dd = un(np.cross(eixo, pa) * (1 if l == 'l' else -1)); dd = dd if dd @ (L.F + L.E * e * .6) > 0 else -dd
            A.braco(l, g_ - dd * .070 - pa * .026, L.E * e * .60 - Z * .85 - L.F * .10, dd, pa, pose='segura', ombro=3 + r)
        s.leva(t)
def passageira(b, N, alto=.72, frente=.62):
    """a Diretora agachada na cestinha: acompanha a bicicleta, equilibra a cabeça e deixa o vento mexer nas penas"""
    import bichos as B
    g = B.Galinha([(0, 0)]); g.K.update(agacha=[(0, .055)], altura=[(0, alto)], vira=[(0, 0), (1.2, 30), (2.4, -20), (3.8, 0), (5.2, 24), (6.6, 0)], asas=[(0, .06), (1.5, .18), (1.9, .05), (4.4, .05), (4.8, .3), (5.4, .05)], corpo=[(0, -4)]); base = g.quadro
    class Segue:
        fixo, total = False, 0
        def d(s, t): return 0
        def em(s, d): _, p, a = b.onde(s.t); r = math.radians(a); return p + np.array([math.sin(r), -math.cos(r)]) * (frente + d), a
    t = g.trilho = Segue(); t.t = 0
    def q_(f): t.t = f / 24; base(f)
    H = bpy.app.handlers.frame_change_pre; K.por_quadro(q_); return g
