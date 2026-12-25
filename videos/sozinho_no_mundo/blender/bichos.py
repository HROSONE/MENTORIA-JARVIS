"""Diretora (galinha) e onça-parda que andam sem escorregar: cada pé fica plantado no chão enquanto apoia. Tudo em numpy, por quadro.
g = Galinha(); g.vai([(t, (x, y))...]) ou g.lugar = f(t) -> distância; g.K['vira'] = [(t, graus)] ..."""
import bpy, os, math, numpy as np, cenarios as K
from mathutils import Vector
D = bpy.data; ARQ = os.path.dirname(os.path.abspath(__file__)) + '/bichos.blend'
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def rx(g): c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(g): c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(g): c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
class Trilho:
    """caminho: pontos (x, y) ligados por curva; andado = [(t, metros)]; parado = um ponto só e o giro"""
    def __init__(s, pts, andado=None, giro=0):
        P = np.array(pts, float).reshape(-1, 2); s.giro = giro; s.fixo = len(P) == 1
        if s.fixo: s.P = P; s.S = np.array([0.]); s.total = 0; s.andado = [(0, 0)]; return
        Q = np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]); r = []
        for i in range(1, len(Q) - 2):
            for u in np.linspace(0, 1, 40, endpoint=False): a, b, c, d = Q[i - 1:i + 3]; r.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
        s.P = np.array(r + [P[-1]]); s.S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))]; s.total = s.S[-1]; s.andado = andado or [(0, 0), (1, s.total)]
    def d(s, t): return float(np.interp(t, *zip(*s.andado)))
    def em(s, d):
        """posição e giro (graus; 0 = de frente para -Y) a tantos metros do começo; antes e depois segue reto"""
        if s.fixo: g = math.radians(s.giro); return s.P[0] + np.array([math.sin(g), -math.cos(g)]) * d, s.giro
        f = lambda e: np.array([np.interp(e, s.S, s.P[:, 0]), np.interp(e, s.S, s.P[:, 1])]); e = np.clip(d, 0, s.total); a, b = f(max(0, e - .04)), f(min(s.total, e + .04)); v = (b - a) / (np.linalg.norm(b - a) + 1e-9); return f(e) + v * (d - e), math.degrees(math.atan2(v[0], -v[1]))
def chave(L, t):
    """curva suave entre chaves [(t, valor)]"""
    if t <= L[0][0]: return L[0][1]
    for (a, x), (b, y) in zip(L, L[1:]):
        if t <= b: return x + (y - x) * float(sm(a, b, t)) if b > a else y
    return L[-1][1]
class Bicho:
    OBJ = (); ARQ_ = None; PASSO = 1; APOIO = .6; FASE = {}; ALTO = .03
    def __init__(s, pts=((0, 0),), andado=None, giro=0, nome=''):
        if s.OBJ[0] not in D.objects:
            with D.libraries.load(s.ARQ_ or ARQ) as (f, t): t.objects = list(s.OBJ)
            for o in t.objects: bpy.context.scene.collection.objects.link(o)
        s.O = [D.objects[n] for n in s.OBJ]; s.K = {}; s.trilho = Trilho(pts, andado, giro); s.P = []
        for o in s.O: o['viva'] = 1; s.P.append(np.array([v.co for v in o.data.vertices], float))
        s.W = [s.pesos(p) for p in s.P]; s.t0 = 0; K.por_quadro(s.quadro)
    def k(s, n, t, pad=0): return chave(s.K[n], t) if n in s.K else pad
    def pe(s, n, d, vel):
        """onde está o pé: (x, y, altura) no mundo, giro e quanto do balanço já passou (0 = apoiado)"""
        c = d / s.PASSO + s.FASE[n]; i = math.floor(c); u = c - i; ox, oy = s.PES[n]; D_ = lambda j: (j - s.FASE[n] + s.APOIO / 2) * s.PASSO; b = 0 if u < s.APOIO else (u - s.APOIO) / (1 - s.APOIO); k = float(sm(0, 1, b))
        def ponto(dd): p, g = s.trilho.em(dd); return p + (rz(g) @ [ox, oy, 0])[:2], g
        (p0, g0), (p1, g1) = ponto(D_(i)), ponto(D_(i + 1)); pa, ga = p0 * (1 - k) + p1 * k, g0 + ((g1 - g0 + 180) % 360 - 180) * k; pr, gr = ponto(d); w = min(1, vel / (.25 * s.PASSO)) if s.trilho.total else 0
        return np.array([*(pa * w + pr * (1 - w)), s.ALTO * math.sin(math.pi * b) * w]), ga if w > .5 else gr, b * w
    def perna(s, n, alvo, M, pata, dobra):
        """dois ossos até o tornozelo: devolve as transformações (coxa, canela, pata) no espaço do bicho; M = corpo (3x4), pata = inclinação do pé em graus"""
        A, B, C, F = [np.array(x, float) for x in s.JUNTA[n]]; R, o = M; h = R @ A + o; pe_ = alvo + rx(pata) @ (C - F); v = pe_ - h; a, b = np.linalg.norm((B - A)[1:]), np.linalg.norm((C - B)[1:]); lat = math.degrees(math.atan2(v[0] - (R @ (C - A))[0], -v[2])); l = np.clip(math.hypot(v[1], v[2]), abs(a - b) + 1e-3, (a + b) * .9995)
        base = math.atan2(v[2], v[1]); ang = math.acos(np.clip((a * a + l * l - b * b) / (2 * a * l), -1, 1)) * dobra; q1 = base + ang; k = np.array([math.cos(q1), math.sin(q1)]) * a; w = np.array([math.cos(base), math.sin(base)]) * l - k; q2 = math.atan2(w[1], w[0]); r1 = math.degrees(q1 - math.atan2((B - A)[2], (B - A)[1])); r2 = math.degrees(q2 - math.atan2((C - B)[2], (C - B)[1]))
        L = ry(-lat); R1 = L @ rx(r1); j = h + R1 @ (B - A); R2 = L @ rx(r2); c = j + R2 @ (C - B); return (R1, h - R1 @ A), (R2, j - R2 @ B), (rx(pata), c - rx(pata) @ C)
    def quadro(s, f):
        t = f / 24 + s.t0; d = s.trilho.d(t); vel = (s.trilho.d(t + .05) - s.trilho.d(t - .05)) / .1; p, g = s.trilho.em(d); s.lugar = (p, g); T = s.pose(t, d, vel, p, g); Rg = rz(g); z = s.k('altura', t)
        for o, P, W in zip(s.O, s.P, s.W):
            v = np.zeros_like(P)
            for n, w in W.items():
                R, tr = T[n]; m = w > 1e-4; v[m] += (P[m] @ R.T + tr) * w[m, None]
            o.data.vertices.foreach_set('co', (v @ Rg.T + [p[0], p[1], z]).astype('f4').ravel()); o.data.update()
    def local(s, x, p, g): y = rz(-g) @ np.array([x[0] - p[0], x[1] - p[1], 0]); return np.array([y[0], y[1], x[2]])
def junta_em(M, R, piv): R0, t0 = M; piv = np.array(piv, float); N = R0 @ R; return N, R0 @ piv + t0 - N @ piv
def normaliza(W): s = sum(W.values()) + 1e-9; return {k: v / s for k, v in W.items()}
class Galinha(Bicho):
    """K: 'bica' 0..1 (abaixa até o chão), 'vira','inclina','olha' (cabeça, graus), 'corpo' (inclina o tronco), 'agacha' (m), 'asas' 0..1, 'altura'"""
    OBJ = ('diretora',); PASSO = .25; APOIO = .6; FASE = dict(l=0, r=.5); ALTO = .045; PES = dict(l=(.046, 0), r=(-.046, 0))
    JUNTA = {k: ((x, .035, .135), (x, .062, .084), (x, .010, .024), (x, -.004, .004)) for k, x in (('l', .048), ('r', -.048))}
    def pesos(s, p):
        x, y, z = p.T; W = {}; perna = sm(.112, .086, z) * (np.abs(y - .03) < .11); frente = sm(-.015, -.085, y) * sm(.20, .27, z)
        for k, q in (('l', x > 0), ('r', x <= 0)): c = sm(.092, .074, z); f = sm(.034, .020, z); W['c' + k] = perna * q * (1 - c); W['s' + k] = perna * q * c * (1 - f); W['f' + k] = perna * q * c * f
        h = sm(.300, .325, z) * (y < -.03); n2 = sm(.262, .300, z) * (y < 0); W['cab'] = h; W['n2'] = n2 * (1 - h); W['n1'] = frente * (1 - n2) * (1 - h); rab = sm(.11, .19, y) * sm(.17, .24, z); W['rabo'] = rab
        for k, sg in (('al', 1), ('ar', -1)): W[k] = sm(.070, .092, x * sg) * sm(-.10, -.04, y) * sm(.135, .165, z) * sm(.255, .235, z) * .9
        W['corpo'] = np.clip(1 - sum(W.values()), 0, 1); return normaliza(W)
    def pose(s, t, d, vel, p, g):
        b = s.k('bica', t); w = min(1, vel / .12); u = d / (s.PASSO / 2); i = math.floor(u); h = (i + float(sm(0, .42, u - i)) - u - .29) * s.PASSO / 2 * w * .8; ag = s.k('agacha', t); vento = .8 * math.sin(t * 5.1) + .5 * math.sin(t * 8.7 + 1)
        R = rz(2.2 * math.sin(2 * math.pi * d / s.PASSO) * w) @ ry(3 * math.sin(2 * math.pi * d / s.PASSO) * w) @ rx(s.k('corpo', t) + 36 * b); piv = np.array([0, .03, .15]); C = (R, piv - R @ piv + [0, 0, .004 * math.cos(4 * math.pi * d / s.PASSO) * w - ag - .020 * b]); T = dict(corpo=C)
        for k in 'lr':
            q, gp, bal = s.pe(k, d, vel); T['c' + k], T['s' + k], T['f' + k] = s.perna(k, s.local(q, p, g) + [0, 0, .004], C, 38 * math.sin(math.pi * min(1, bal * 1.15)) if bal else 0, 1)
        n1 = junta_em(C, rx(62 * b), (0, -.055, .215)); n1 = (n1[0], n1[1] + [0, -h * .45, 0]); n2 = junta_em(n1, rx(44 * b) @ rz(s.k('vira', t) * .4), (0, -.085, .270)); n2 = (n2[0], n2[1] + [0, -h * .35, 0]); T['n1'], T['n2'] = n1, n2
        # a cabeça fica nivelada (a galinha estabiliza o olhar): desfaz a inclinação do corpo menos quando bica
        cab = junta_em(n2, np.linalg.inv(n2[0]) @ rz(s.k('vira', t)) @ ry(s.k('inclina', t)) @ rx(s.k('olha', t) + 74 * b), (0, -.092, .312)); T['cab'] = (cab[0], cab[1] + [0, -h * .2, 0]); T['rabo'] = junta_em(C, rx(-3 * w * math.sin(4 * math.pi * d / s.PASSO) + vento * .8 - 14 * b) @ rz(vento), (0, .12, .23)); a = s.k('asas', t)
        for k, sg in (('al', 1), ('ar', -1)): T[k] = junta_em(C, ry(-sg * a * (13 + 11 * math.sin(t * 2 * math.pi * 7))), (.066 * sg, -.05, .235))
        return T
class Onca(Bicho):
    """K: 'abaixa' (m, tocaia), 'cabeca' (graus, + para baixo), 'vira','inclina', 'orelha' 0..1 (para trás), 'rabo' (graus extras), 'chicote' 0..1"""
    OBJ = ('onca', 'onca_olho'); PASSO = 1.02; APOIO = .64; FASE = dict(tl=0, dl=.25, tr=.5, dr=.75); ALTO = .075; PES = {}
    def pesos(s, p):
        x, y, z = p.T; W = {}
        for k, (sx, tras) in dict(dl=(1, 0), dr=(-1, 0), tl=(1, 1), tr=(-1, 1)).items():
            J = s.JUNTA[k]; lado = sm(-.035, .045, x * sx); reg = (sm(-.02, -.16, y) if not tras else sm(.10, .24, y)); topo = sm(J[0][2] + .08, J[0][2] - .20, z) * reg * lado; jo, to = (.33, .115) if not tras else (.36, .20); c = sm(jo + .045, jo - .045, z); f = sm(to + .03, to - .03, z); W['c' + k] = topo * (1 - c); W['s' + k] = topo * c * (1 - f); W['f' + k] = topo * c * f
        q = sm(-.40, -.55, y) * sm(.50, .60, z); c = sm(-.56, -.65, y) * sm(.52, .60, z); W['pesc'] = q * (1 - c); og = sm(.815, .835, z) * sm(.045, .06, np.abs(x)) * (y < -.6); [W.__setitem__('o' + k, c * og * (x * sg > 0)) for k, sg in (('l', 1), ('r', -1))]; W['cab'] = c * (1 - og); a = np.zeros_like(y)
        R = np.linspace(.47, 1.30, 9)
        for i in range(8): e = sm(R[i] - .05, R[i] + .05, y) - (sm(R[i + 1] - .05, R[i + 1] + .05, y) if i < 7 else 0); W[f'r{i}'] = np.clip(e, 0, 1) * (np.abs(x) < .05) * (z > .60); a += W[f'r{i}']
        W['corpo'] = np.clip(1 - sum(W.values()), 0, 1) * sm(.20, -.05, y); W['quad'] = np.clip(1 - sum(W.values()), 0, 1); return normaliza(W)
    JUNTA = {k: ((.09 * sg, -.30, .52), (.095 * sg, -.255, .335), (.10 * sg, -.265, .115), (.11 * sg, -.315, .02)) for k, sg in (('dl', 1), ('dr', -1))} | {k: ((.08 * sg, .33, .56), (.10 * sg, .265, .37), (.10 * sg, .43, .195), (.10 * sg, .40, .02)) for k, sg in (('tl', 1), ('tr', -1))}
    PES = {k: (v[3][0] * .75, v[3][1]) for k, v in JUNTA.items()}
    def pose(s, t, d, vel, p, g):
        w = min(1, vel / .5); fi = 2 * math.pi * d / s.PASSO; ab = s.k('abaixa', t); resp = .004 * math.sin(t * 2 * math.pi / 3.1); piv = np.array([0, 0, .62]); R = ry(2.0 * math.sin(fi) * w) @ rz(2.6 * math.sin(fi) * w) @ rx(.9 * math.sin(2 * fi) * w); C = (R, piv - R @ piv + [0, 0, .010 * math.cos(2 * fi) * w - ab - .02 * w + resp]); Q = junta_em(C, rz(-5.2 * math.sin(fi) * w) @ ry(-3 * math.sin(fi) * w), (0, .10, .66)); T = dict(corpo=C, quad=Q)
        for k in s.JUNTA:
            q, gp, bal = s.pe(k, d, vel); tr = k[0] == 't'; M = Q if tr else (C[0], C[1] + [0, 0, .016 * math.sin(fi + 2 * math.pi * s.FASE[k]) * w]); T['c' + k], T['s' + k], T['f' + k] = s.perna(k, s.local(q, p, g) + [0, 0, .02], M, (46 if not tr else 30) * math.sin(math.pi * min(1, bal * 1.2)) if bal else 0, -1 if tr else 1)
        c = s.k('cabeca', t, 8); T['pesc'] = junta_em(C, rx(c * .6 + 10 * w) @ rz(s.k('vira', t) * .4), (0, -.42, .68)); n = T['pesc']; T['cab'] = junta_em(n, np.linalg.inv(n[0]) @ rz(s.k('vira', t)) @ ry(s.k('inclina', t)) @ rx(c), (0, -.60, .74)); o = s.k('orelha', t)
        for k, sg in (('ol', 1), ('or', -1)): T[k] = junta_em(T['cab'], rx(-46 * o) @ ry(24 * o * sg), (.085 * sg, -.64, .82))
        M = Q; ch = s.k('chicote', t, .25); cur = (-42, -26, -8, 6, 16, 20, 18, 14)                                       # cai da garupa e sobe na ponta, como no bicho de verdade
        for i in range(8): y = .47 + i * .104; M = junta_em(M, rx(cur[i] + s.k('rabo', t) * .12) @ rz((3 + 13 * ch) * math.sin(t * 2.3 + fi * .5 - i * .55)), (0, y, .69)); T[f'r{i}'] = M
        s.ult = T; return T
    def olhos(s, f):
        """centro dos dois olhos no mundo, para o brilho verde da lanterna"""
        s.quadro(f); o = s.O[1]; P = np.array([v.co for v in o.data.vertices]); e = s.P[1][:, 0] > 0; return [Vector(P[e].mean(0)), Vector(P[~e].mean(0))]

class Cao(Bicho):
    """vira-lata caramelo. K: 'cabeca' (graus, + para baixo), 'vira', 'rabo' (0..1 abana)"""
    OBJ = ('cao', 'cao_cara'); ARQ_ = os.path.dirname(ARQ) + '/cao.blend'; PASSO = .78; APOIO = .60; FASE = dict(tl=0, dl=.25, tr=.5, dr=.75); ALTO = .05
    JUNTA = {k: ((.055 * sg, -.17, .45), (.075 * sg, -.17, .245), (.082 * sg, -.197, .065), (.095 * sg, -.25, .012)) for k, sg in (('dl', 1), ('dr', -1))} | {k: ((.05 * sg, .215, .40), (.075 * sg, .165, .265), (.075 * sg, .335, .165), (.105 * sg, .27, .012)) for k, sg in (('tl', 1), ('tr', -1))}; PES = {k: (v[3][0] * .8, v[3][1]) for k, v in JUNTA.items()}
    G = dict(raiz='quad', coluna1='corpo', coluna2='corpo', pescoco='pesc', cabeca='cab', boca='cab', cauda0='r0', cauda1='r1', cauda2='r2', cauda3='r3') | {n + e: t + p + l for e, l in (('E', 'l'), ('D', 'r')) for n, t, p in (('ombro', 'c', 'd'), ('braco', 'c', 'd'), ('antebraco', 's', 'd'), ('mao', 'f', 'd'), ('coxa', 'c', 't'), ('perna', 's', 't'), ('meta', 'f', 't'), ('pe', 'f', 't'))}
    def pesos(s, p):
        o = next(o for o in s.O if len(o.data.vertices) == len(p)); nm = {g.index: s.G.get(g.name, 'corpo') for g in o.vertex_groups}; W = {k: np.zeros(len(p)) for k in set(s.G.values())}
        for i, v in enumerate(o.data.vertices):
            for g in v.groups: W[nm[g.group]][i] += g.weight
        return normaliza(W)
    def pose(s, t, d, vel, p, g):
        w = min(1, vel / .4); fi = 2 * math.pi * d / s.PASSO; piv = np.array([0, 0, .42]); R = ry(2.2 * math.sin(fi) * w) @ rz(2.2 * math.sin(fi) * w); C = (R, piv - R @ piv + [0, 0, .008 * math.cos(2 * fi) * w - .012 * w]); Q = junta_em(C, rz(-4 * math.sin(fi) * w), (0, .10, .42)); T = dict(corpo=C, quad=Q)
        for k in s.JUNTA: q, gp, bal = s.pe(k, d, vel); tr = k[0] == 't'; T['c' + k], T['s' + k], T['f' + k] = s.perna(k, s.local(q, p, g) + [0, 0, .012], Q if tr else C, (44 if not tr else 28) * math.sin(math.pi * min(1, bal * 1.2)) if bal else 0, -1 if tr else 1)
        c = s.k('cabeca', t, 0) + 2.5 * math.sin(2 * fi) * w; T['pesc'] = junta_em(C, rx(-14 + c * .5) @ rz(s.k('vira', t) * .4), (0, -.20, .45)); n = T['pesc']; T['cab'] = junta_em(n, rx(8 + c * .5) @ rz(s.k('vira', t) * .6), (0, -.34, .455)); M = Q; ab = s.k('rabo', t, .5)
        for i, (y, z, cu) in enumerate(((.27, .455, 34), (.35, .43, 30), (.40, .35, 26), (.43, .26, 18))): M = junta_em(M, rx(cu) @ rz(ab * 15 * math.sin(t * 9 - i * .5)), (0, y, z)); T[f'r{i}'] = M
        return T
