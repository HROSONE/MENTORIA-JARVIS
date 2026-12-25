"""TERCEIRO DIA (d2 a d9): trava-língua na parede, batidas no corredor, letras que caem, vertigem, cadeira gigante, toque, mochila que muda, gato-casaco."""
import bpy, math, os, random, numpy as np
import estudio as E, quarto as q, objetos as ob, cenarios as K
from atuar import curva, un, rot, suave
from captura import mistura
from poses import *
from poses import _D
from cenas_dia1 import CASA, CAMARA, CAMA, TOPO, chaves, pano, filma
from cenas_dia1b import sobrancelhas
from cenas_dia1c import noite, piscadas, solta_objeto, CADEIRA, COPO, SALA, olhos_agora
from mathutils import Vector, Matrix
D = E.D; V = lambda *a: np.array(a, float); SK = os.environ.get('SK_GLB', '/tmp/claude-0/s/667494073717/scratchpad/sete_sk/glb/'); PY0 = -.75
def gato(nome='gato', alt=None, loc=(0, 0, 0), rot_=(0, 0, 0), comp=.42):
    """"gato" (Alben Tan) e "gato2" (Léonard_Doye), Sketchfab, CC BY: tamanho = maior lado em metros"""
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=SK + nome + '.glb'); n = [o for o in D.objects if o not in a]; m = next(o for o in n if o.type == 'MESH'); bpy.context.view_layer.update(); P = np.array([m.matrix_world @ v.co for v in m.data.vertices]); lo, hi = P.min(0), P.max(0); e = comp / max(hi - lo); P = (P - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * e
    m.parent = None; m.matrix_world = Matrix(); m.data.vertices.foreach_set('co', P.ravel()); m.data.update(); [D.objects.remove(o) for o in n if o != m]; m.name = 'bicho_' + nome; m.location = loc; m.rotation_euler = [math.radians(x) for x in rot_]; return m
@E.cena('_gatos', 3)
def _gatos(cache):
    s = K.novo(.05); q.ATUAL[0] = 'x'; q.caixa('chao', (0, 0, -.02), (4, 4, .04), K.cor('ch', (120, 130, 140), .6), bisel=0)
    for i, n in enumerate(('gato', 'gato2')): gato(n, loc=(-.35 + .7 * i, 0, 0))
    K.luz('a', 'area', (-1, -1.5, 1.6), 60, (1, .95, .9), (0, 0, 0), .8); K.luz('b', 'area', (1.5, 1, 1.2), 25, (.8, .9, 1), (0, 0, 0), .8)
    for f, c in enumerate(((0, -1.5, .5), (0, -.01, 1.7), (1.5, 0, .5))): E.cam(f, c, (0, 0, .1), 36, 1.5, 8)
    E.corta(1, 2)
# ---------------------------------------------------------------- d2 e d4: o trava-língua na parede (letras de verdade, com volume)
LINHAS = (('O', 'RATO', 'ROEU'), ('A', 'ROUPA', 'DO'), ('REI', 'DE', 'ROMA')); TAM = .27; CX, CZ, DZ = 1.02, 1.78, .33
def letra(nome, ch, m, tam=TAM):
    c = D.curves.new(nome, 'FONT'); c.body = ch; c.size = tam; c.extrude = .010; c.bevel_depth = .0022; c.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', check_existing=True); o = D.objects.new(nome + '_c', c); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = D.meshes.new_from_object(o.evaluated_get(dg)); D.objects.remove(o)
    P = np.array([v.co for v in me.vertices]); w = P[:, 0].max() - P[:, 0].min(); P -= [(P[:, 0].max() + P[:, 0].min()) / 2, tam * .36, 0]; me.vertices.foreach_set('co', P.ravel()); me.materials.clear(); me.materials.append(m); x = D.objects.new(nome, me); bpy.context.scene.collection.objects.link(x); return x, w
def trava():
    """[(palavra, linha, [(letra apagada, letra acesa, x, z)])] presa na parede de y = -0,75, para ler de dentro do quarto"""
    ap = K.tela('luz_ltr', None, .55, (150, 190, 235)); ac = K.tela('tela_ltr', None, 3.4, (255, 226, 150)); R = []; k = 0
    for l, ps in enumerate(LINHAS):
        T = []; x = 0
        for p in ps:
            L_ = []
            for ch in p: a, w = letra(f'ltr{k}', ch, ap); b, _ = letra(f'tela_ltr{k}', ch, ac); L_.append([a, b, x + w / 2]); x += w + TAM * .10; k += 1
            T.append(L_); x += TAM * .30
        for p, L_ in zip(ps, T):
            g = []
            for a, b, cx in L_:
                X, Zz = CX + (x - TAM * .4) / 2 - cx, CZ - l * DZ
                for o, d in ((a, 0), (b, .003)): o.location = (X, PY0 + .013 + d, Zz); o.rotation_euler = (math.pi / 2, 0, math.pi)
                g.append((a, b, X, Zz))
            R.append((p, l, g))
    return R
def acende(R, tempos, fim=99):
    for (p, l, g), (t0, t1) in zip(R, tempos):
        f0, f1 = round(t0 * 24), round(t1 * 24)
        for a, b, *_ in g: K.liga(b, [(0, 0), (max(1, f0), 1), (f1, .45)]); K.some(b, [(0, 0), (max(1, f0), 1)])
LEITOR = Lugar((1.12, .38), 0)
def leitor(A, L, t, alvo, erro=0, olha=0):
    r = corpo(A, L, t, .722, frente=3 + 2 * erro, lado=2 * math.sin(t * .9), baixa=curva(t, [(0, -14), (2.5, -2)]) + 10 * erro, vira=2, inclina=3 * math.sin(t * 1.3) + 5 * erro, resp=.8); pes_em_pe(A, L, abre=.09); A.solto('l', abre=14, frente=5, dobra=20); o = V(*L(0, -.12, 1.05)); d = un(alvo - o); p = o + d * .40; A.braco('r', p, -L.E * .8 - Z * .9, d, un(-Z * .6 + L.E * .8), pose=APONTA, ombro=10)
@E.cena('d2', 164)
def d2(cache):
    N = 164; noite(N, '64:10', mesa=10, reb=((2.6, .9, 1.9), (1.1, .2, 1.1), 12, .9, (1, .88, .76))); L = LEITOR; A = E.ator((*L.pos, 0), L.giro); R = trava(); T = [(1.22, 1.33), (1.33, 1.6), (1.6, 1.8), (1.85, 1.96), (1.96, 2.2), (2.2, 2.28), (2.28, 2.45), (2.45, 2.55), (2.55, 2.95)]; acende(R, T); c = [(t, V(np.mean([g_[2] for g_ in g]), PY0, g[0][3])) for (_, _, g), (t, _) in zip(R, T)]; tx = [(0, V(CX + .5, PY0, CZ + .1))] + c + [(3.6, V(CX - .3, PY0, CZ - .8)), (6.8, V(CX - .2, PY0, CZ - .9))]
    al = lambda t: np.array([float(curva(t, [(a, b[i]) for a, b in tx])) for i in range(3)]); K.luz('luz_ltr', 'area', (CX, PY0 + .10, CZ - .3), 5, (.75, .86, 1), (1.1, .4, 1.1), 1.4, .8, reflete=False)
    pose = lambda A, t: leitor(A, L, t, al(t), olha=0); A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .30), (3, .35), (6.5, .45)], .9, 3.1, 5.0); chaves(A, 'dia3', [(0, .8)]); chaves(A, 'boca', [(0, .04)] + [(t + d, v) for t, _ in T for d, v in ((0, .10), (.09, .34))] + [(3.0, .06), (6.8, .08)]); sobrancelhas(A, [(3.2, 0), (4.2, .5)], [(0, .3), (3, .5), (4, .1)])
    for t, p in tx: A.olhar(round(t * 24), Vector(p))
    A.estado(0, .5, .5); pano(A, cache, 'd2'); m = Vector(olhos(A, L, pose, 1))
    for f in range(N): k = suave(f / (N - 1)); c = Vector((2.62 - .22 * k, 1.42 - .30 * k, 1.42)); E.cam(f, c, (.92, -.55, 1.27 - .02 * k), 25 + 2 * k, (m - c).length, 4.5)
@E.cena('d4', 209)
def d4(cache):
    N = 209; C = 138; noite(N, '64:12', mesa=10, reb=((1.9, -.35, 1.75), (1.1, .4, 1.15), 9, .8, (1, .90, .80))); L = LEITOR; A = E.ator((*L.pos, 0), L.giro); R = trava(); acende(R, [(1.42, 1.6), (1.6, 1.95), (1.95, 2.3), (2.3, 3.5), (3.5, 3.85), (3.85, 4.1), (90, 91), (90, 91), (90, 91)]); K.luz('luz_ltr', 'area', (CX, PY0 + .10, CZ - .3), 6, (.75, .86, 1), (1.1, .4, 1.1), 1.4, .8, reflete=False); TQ = 6.05
    def pose(A, t):
        s_ = float(curva(t, [(TQ + .1, 0), (TQ + .42, 1), (8.0, 1), (8.7, .75)])); leitor(A, L, t, V(CX - .1, PY0, CZ - .5 - .2 * min(1, t / 5)), erro=float(curva(t, [(2.3, 0), (3.0, .8), (3.6, .2), (5.0, .6), (5.5, 1)]))); Mb = A.M.copy()
        if s_ > 0:                                                                                          # encolhe e cobre a cabeça com os braços
            corpo(A, L, t, .722 - .10 * s_, frente=16, baixa=34, torce=8, vira=-10, inclina=-6, resp=1.3); pes_em_pe(A, L, abre=.12); h = olhos_agora(A, L)
            for l, s in LADOS: A.braco(l, h + L.F * .10 + L.E * s * .075 + Z * (.10 + .02 * s), L.E * s * .8 + L.F * .7 - Z * .1, un(-L.E * s * .55 + Z * .55 - L.F * .45), un(L.F * .6 + Z * .7), pose='solta', ombro=22)
            A.M = mistura(A, Mb, A.M, s_)
    A.gravar(0, N - 1, lambda t: pose(A, t)); fala = [.02, .42, .85, 1.02, 1.45, 1.62, 1.95, 2.32, 3.55, 3.85, 4.15, 4.25, 4.55, 4.92, 5.02, 5.25, 5.55, 5.75, 6.02]
    chaves(A, 'boca', [(0, .1)] + [(t + d, v) for t in fala for d, v in ((0, .10), (.10, .36), (.22, .14))]); chaves(A, 'mouth-pursing', [(1.5, 0), (1.7, .5), (2.0, .6), (2.5, .1), (3.6, .6), (3.9, .1), (4.6, .7), (4.9, .1)]); piscadas(A, [(0, .25), (2.6, .5), (3.4, .25), (5.2, .4), (TQ + .1, 0), (TQ + .4, .85), (8.7, .5)], 1.2, 4.4); chaves(A, 'dia3', [(0, .8)]); sobrancelhas(A, [(0, .2), (2.6, .7), (5.3, .9)], [(2.4, .0), (2.8, .3), (TQ, .2), (TQ + .2, .9)]); [A.olhar(f, Vector(p)) for f, p in ((0, (CX + .3, PY0, CZ)), (60, (CX, PY0, CZ - .3)), (120, (CX, PY0, CZ - .5)), (round(TQ * 24), (CX, PY0, CZ - .3)), (208, tuple(L(.5, 0, 0))))]
    A.estado(0, .5, .5); pano(A, cache, 'd4'); rd = random.Random(7); n = 0; B = V(L.pos[0], L.pos[1])
    for p, l, g in R:                                                                                       # cada letra se solta, gira, quica e deita no chão
        for a, b, X, Zz in g:
            f0 = round((TQ + rd.uniform(0, 1.15) * (.35 + .3 * l)) * 24); v0 = V(rd.uniform(-.35, .35), rd.uniform(.55, 1.35), rd.uniform(-.2, .7)); w = [rd.uniform(-7, 7) for _ in range(3)]; P = V(X, PY0 + .03, Zz); vel = v0.copy(); R_ = V(math.pi / 2, 0, math.pi); deita = V(0, 0, rd.uniform(0, 6)); n += 1
            for f in range(f0, N):
                for _ in range(4):
                    if P[2] > .016 or abs(vel[2]) > .25: vel[2] -= 9.8 / 96; P += vel / 96; R_ += V(*w) / 96
                    d = P[:2] - B; r_ = np.hypot(*d)
                    if r_ < .27: nn = d / r_; vn = vel[:2] @ nn; vel[:2] -= nn * min(0, 1.4 * vn); P[:2] = B + nn * .27                      # bate nele e escorre
                    if P[2] < .014: P[2] = .014; vel = V(vel[0] * .55, vel[1] * .55, -vel[2] * .32); w = [x * .4 for x in w]
                z = min(1, max(0, (.22 - P[2]) / .20)); alvo = np.round((R_ - deita) / math.pi) * math.pi; alvo[2] = R_[2]; Rf = R_ * (1 - z) + alvo * z
                for o in (a, b): o.location = P + (V(0, 0, .0002) if o is b else 0); o.rotation_euler = Rf; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
            for o in (a, b): o.location = (X, PY0 + .013, Zz); o.rotation_euler = (math.pi / 2, 0, math.pi); [o.keyframe_insert(c, frame=x) for c in ('location', 'rotation_euler') for x in (0, f0 - 1)]
    m = Vector(olhos(A, L, pose, 2))
    for f in range(N):
        if f < C: k = f / (C - 1); c = Vector((1.62 - .06 * k, -.42 + .05 * k, 1.28)); E.cam(f, c, m + Vector((.0, 0, -.07)), 42, (m - c).length, 2.8)
        else: k = (f - C) / (N - 1 - C); c = Vector((2.70 - .08 * k, 1.15 - .05 * k, 1.05)); E.cam(f, c, (.95, .02, .92 - .18 * suave(k)), 24, 1.7, 5)
    E.corta(C)
# ---------------------------------------------------------------- d5: vertigem (a câmera chega perto e a lente abre: o rosto não muda de tamanho e o quarto foge)
@E.cena('d5', 151)
def d5(cache):
    N = 151; s = noite(N, '66:30', mesa=12, reb=((.6, -.3, 1.8), (1.3, 1.6, 1.1), 11, .9, (1, .90, .80))); E.porta([(0, 78)]); E.move('cadeira_piv', (2.2, 3.0, 0), 20); K.luz('luz_corr', 'area', (1.55, 6.6, 2.2), 26, (.62, .76, 1), (1.5, 4.6, .4), .8, reflete=False); L = Lugar((1.42, 1.62), 0); A = E.ator((*L.pos, 0), L.giro)
    pose = lambda A, t: (corpo(A, L, t, .722, frente=2 + 2 * math.sin(t * .8), lado=3.5 * math.sin(t * 1.05), baixa=4, vira=5 * math.sin(t * .7), inclina=7 * math.sin(t * 1.05 + .6), resp=.7), pes_em_pe(A, L, abre=.10), [A.solto(l, abre=20, frente=7 + 4 * math.sin(t * 1.05 + s), dobra=24) for l, s in LADOS])
    A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .4), (3, .25), (6.2, .10)], 1.1, 3.4); chaves(A, 'dia3', [(0, .9)]); chaves(A, 'boca', [(0, .05), (4, .14)]); sobrancelhas(A, [(0, .3), (4, .7)], [(2, 0), (5, .4)]); [A.olhar(f, Vector((1.42 + x, -.7, 1.1))) for f, x in ((0, 0), (40, -.4), (80, .35), (120, 0))]; A.estado(0, .5, .5); pano(A, cache, 'd5'); H = [Vector(olhos(A, L, pose, f / 24)) for f in range(N)]; D0 = 2.20; F0 = 50
    for f in range(N): k = suave(f / (N - 1)); d = D0 - 1.52 * k; c = Vector((1.42 - .02 * k, 1.62 - .1 - d, 1.17)); E.cam(f, c, (1.42 + .3 * (H[f].x - 1.42), 1.62, 1.07 + .03 * k), F0 * d / D0, (H[f] - c).length, 5, 5 * k * math.sin(f / 24 * 1.05))
# ---------------------------------------------------------------- andar de verdade: pés plantados no chão, um passo de cada vez
def passos(A, L, t, cam, passo=.34, alt=.055, abre=.085, atras=0.):
    """cam(t) = metros andados para a frente (e um desvio de lado). O pé de apoio fica parado; o outro voa por cima. Devolve (frente, lado, fase)"""
    d, e = cam(t); fase = d / passo
    for l, s, o in (('l', 1, 0.), ('r', -1, 1.)):
        u = (fase + o) / 2; n = math.floor(u); w = u - n; p0 = (2 * n - o) * passo + atras; m = max(0, min(1, (w - .5) / .5)); k = suave(m); v = min(1, 4 * m * (1 - m)); y = s * abre + e; A.perna(l, L(p0 + passo * .5 + 2 * passo * k, y, .057 + alt * v), L.F + L.E * s * .16 + Z * .2, un(L.F - Z * (.75 * math.sin(math.pi * m) * (1 - m) * 1.6) + L.E * s * .16))
    return d + passo * .5, e, fase
# ---------------------------------------------------------------- d3: anda torto, enjoado, bate no guarda-roupa; do corredor, duas batidas respondem
@E.cena('d3', 132)
def d3(cache):
    N = 132; noite(N, '65:20', mesa=11, reb=((.55, 1.4, 1.9), (2.0, 2.9, 1.0), 13, .9, (1, .90, .80))); E.move('cadeira_piv', (2.62, 2.42, 0), 0); E.move('mochila', (.9, 1.9, 0)); L = Lugar((1.98, 1.02), 180); A = E.ator((*L.pos, 0), L.giro); TB = 2.72
    cm = lambda t: (float(curva(t, [(0, 0), (.6, .42), (1.4, 1.05), (2.2, 1.68), (TB, 2.02), (3.0, 1.98), (5.5, 1.98)])), float(curva(t, [(0, 0), (.6, .10), (1.2, .02), (1.8, -.16), (TB, -.25), (3.1, -.20), (5.5, -.20)])))
    def pose(A, t):
        bt = float(curva(t, [(TB - .05, 0), (TB + .08, 1), (TB + .5, .3), (3.5, 0)])); esc = float(curva(t, [(3.45, 0), (3.85, 1), (5.5, 1)])); d, e = cm(t); fa = d / .34; on = 1 - float(curva(t, [(TB, 0), (TB + .3, 1)])); al = .712 + .014 * math.cos(2 * math.pi * fa) * on - .02 * bt; r = corpo(A, L, t, al, frente=curva(t, [(0, 14), (TB, 17), (3.4, 9), (3.9, 5)]), lado=(7 * math.sin(math.pi * fa) * on) - 7 * bt, torce=5 * math.sin(math.pi * fa) * on, baixa=curva(t, [(0, 26), (TB, 24), (TB + .3, 34), (3.4, 14), (3.85, -2)]), vira=curva(t, [(0, 6), (1.4, -8), (TB, 5), (3.4, 0), (3.85, 46), (4.35, 46), (4.6, 40), (5.5, 38)]), inclina=8 * math.sin(math.pi * fa + .5) * on + 6 * esc, desloca=(d + .17, e), resp=1.0 - .7 * esc)
        passos(A, L, t, cm); G2 = Lugar((L(d + .17, e, 0)[0], L(d + .17, e, 0)[1]), L.giro); bar = G2(.15 + .05 * float(curva(t, [(0, 1), (TB, 1.4), (3.4, 1)])), .02, .82); A.braco('l', bar, L.E * .9 - Z * .5 - L.F * .3, un(-L.E * .95 + L.F * .12), un(-L.F), pose='solta', ombro=6)
        A.solto('r', abre=22 + 10 * math.sin(math.pi * fa + 1) * on, frente=8 + 12 * math.sin(math.pi * fa) * on, dobra=26); Mb = A.M.copy(); w = float(curva(t, [(TB - .35, 0), (TB, 1), (5.5, 1)]))
        if w > 0: A.braco('r', V(2.485, 3.30 + .10, 1.20), un(L.E * -.3 - Z - L.F * .5), un(Z * .75 + L.F * .65), V(1, 0, 0), pose=ABERTA, ombro=10); A.M = mistura(A, Mb, A.M, w)
    A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .55), (TB, .5), (TB + .1, .8), (3.4, .35), (3.8, .0), (5.5, .0)], .8, 2.0, 4.75); chaves(A, 'dia3', [(0, 1), (3.6, .8), (4, .5)]); chaves(A, 'boca', [(0, .10), (TB, .3), (3.4, .12), (4.0, .22)]); chaves(A, 'bochecha', [(0, .3), (3, 0)]); chaves(A, 'mouth-depression', [(0, .7), (3.6, .4)]); sobrancelhas(A, [(0, .6), (3.8, .9)], [(3.5, 0), (3.85, .8)]); A.olhar(0, Vector(L(1.4, 0, .3))); A.olhar(round(3.4 * 24), Vector((1.9, 4.6, 1.0))); A.olhar(round(3.7 * 24), Vector((1.35, 4.7, 1.15))); A.estado(0, .5, .5); pano(A, cache, 'd3', [(o, .004) for o in D.objects if o.name.startswith(('gr_lat', 'gr_porta'))])
    E.porta([(0, 0), (99, 0), (100, 1.6), (103, 0), (110, 1.8), (113, 0), (131, 0)])                              # a porta treme nas duas batidas
    for f in range(N): t = f / 24; d, e = cm(t); P = L(d + .17, e, 1.0); k = suave(min(1, t / TB)); j = suave(max(0, min(1, (t - 3.5) / 1.6))); c = Vector((.62 - .10 * k + .16 * j, P[1] * .72 + .02 - .42 * j, 1.18)); E.cam(f, c, (P[0] - .10 - .16 * j, P[1] + .06 + .14 * j, 1.02 + .05 * j), 27, (Vector(P) - c).length, 3.2, 2.2 * math.sin(t * 1.4))
# ---------------------------------------------------------------- d6: a cadeira cresce; a luminária se dobra e olha para ele
@E.cena('d6', 187)
def d6(cache):
    N = 187; C = 96; noite(N, '68:40', mesa=13, reb=((.2, -.3, 1.5), (1.4, 2.1, 1.0), 14, 1.0, (1, .90, .80))); L = Lugar((.98, 1.34), 128); A = E.ator((*L.pos, 0), L.giro); cd = D.objects['cadeira_piv']; cd.rotation_euler = (0, 0, math.radians(152))
    for f, e, p in ((0, 1, (1.98, 2.05)), (14, 1, (1.98, 2.05)), (30, 1.35, (1.98, 2.08)), (38, 1.32, (1.98, 2.08)), (56, 2.05, (1.94, 2.12)), (62, 2.0, (1.94, 2.12)), (82, 2.52, (1.90, 2.14)), (95, 2.52, (1.90, 2.14)), (96, .01, (1.90, 2.14)), (186, .01, (1.90, 2.14))): K.anima(cd, f, loc=(*p, 0), esc=e)
    g = lambda t: float(curva(t, [(.5, 1), (3.5, 2.5)])); lp = float(C / 24)
    pose = lambda A, t: (corpo(A, L, t, .722, frente=curva(t, [(0, 4), (1.5, -3), (3.4, -7), (lp, -4), (6.5, -6)]), baixa=curva(t, [(0, 12), (1.3, -4), (3.4, -30), (lp, 0), (7.8, 2)]), vira=curva(t, [(0, 0), (lp - .05, 0), (lp, -20), (7.8, -20)]), inclina=curva(t, [(0, 0), (3, 5), (5.6, 4), (6.6, 11)]), resp=.9), pes_em_pe(A, L, abre=.10), A.solto('l', abre=22, frente=8, dobra=30 + 14 * float(curva(t, [(1, 0), (3, 1)]))), A.solto('r', abre=22, frente=8, dobra=34 + 14 * float(curva(t, [(1, 0), (3, 1)]))))
    A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .35), (1.4, .12), (3, 0), (7.7, .0)], .6, 5.0, 6.3); chaves(A, 'dia3', [(0, .9), (3, .6)]); chaves(A, 'boca', [(0, .05), (1.6, .14), (3.4, .36), (lp, .2), (6.8, .3)]); sobrancelhas(A, [(0, .3), (3, .8)], [(.6, 0), (2.4, .9), (7, .9)]); pl = D.objects['lum_mesa']; cp = D.objects['cupula_mesa']
    # luminária: a haste vira três juntas que se dobram de verdade
    for o in [x for x in pl.children if x.name.startswith(('lm_haste', 'lm_junta'))]: o.hide_render = o.hide_viewport = True
    pl.location = (2.60, 2.36, .715); pl.rotation_euler = (0, 0, 0); q.ATUAL[0] = 'luminarias'; aco = next(x for x in pl.children if x.name.startswith('lm_haste')).data.materials[0]; seg = [ob.raiz(f'jl{i}') for i in range(2)]; T1, T2 = .24, .22
    for s_, T in zip(seg, (T1, T2)): D.objects[s_.name]; q.PAI[0] = s_; q.tubo('lm_seg', [Vector((0, 0, 0)), Vector((0, 0, T / 2)), Vector((0, 0, T))], .0052, aco); q.torno('lm_jt', [(0, -.012), (.0115, -.012), (.0125, 0), (.0115, .012), (0, .012)], aco, 24, (0, 0, 0), (math.pi / 2, 0, 0))
    q.PAI[0] = None; cp.parent = None; f0 = C + 14; HB = V(2.60, 2.36, .745); rosto = V(*olhos(A, L, pose, 6))
    for f in range(N):
        k = float(curva(f, [(f0, 0), (f0 + 16, .30), (f0 + 22, .27), (f0 + 40, 1), (N, 1)])); tr = .5 * math.sin(f * 1.9) * (1 if f0 < f < f0 + 40 else 0); h = un(rosto - HB) * V(1, 1, 0); h = un(h); a1 = math.radians(-26 + 44 * k + tr); a2 = math.radians(26 + 34 * k - tr); d1 = Z * math.cos(a1) + h * math.sin(a1); d2 = Z * math.cos(a2) + h * math.sin(a2); p1 = HB + d1 * T1; p2 = p1 + d2 * T2
        for s_, p, d in zip(seg, (HB, p1), (d1, d2)): s_.location = p; s_.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); s_.keyframe_insert('location', frame=f); s_.keyframe_insert('rotation_euler', frame=f)
        mira = un((V(2.75, 2.75, .72) - p2) * (1 - k) * .6 + un(rosto - p2) * k); tl = math.radians(20 * float(curva(f, [(f0 + 46, 0), (f0 + 58, 1), (N, 1)]))); qt = Vector(-mira).to_track_quat('Z', 'X'); cp.location = p2; cp.rotation_mode = 'QUATERNION'; cp.rotation_quaternion = Matrix.Rotation(tl, 3, Vector(mira)).to_quaternion() @ qt; cp.keyframe_insert('location', frame=f); cp.keyframe_insert('rotation_quaternion', frame=f)
    E.falha('mesa', [(0, 13), (C + 50, 13), (C + 51, 4), (C + 53, 13), (N, 13)]); [A.olhar(f, Vector(p)) for f, p in ((0, (1.98, 2.05, .5)), (40, (1.95, 2.1, 1.3)), (90, (1.9, 2.14, 2.2)), (C, tuple(HB + V(0, 0, .3))), (N - 1, tuple(HB + V(0, 0, .3))))]; A.estado(0, .5, .5); pano(A, cache, 'd6')
    for f in range(N):
        if f < C: k = suave(f / (C - 1)); c = Vector((.42 + .04 * k, .02 + .05 * k, .16)); E.cam(f, c, (1.48 + .06 * k, 1.75, .74 + .42 * k), 21, 2.1, 5.6)
        else: k = suave((f - C) / (N - 1 - C)); c = Vector((2.94 - .06 * k, 3.02 - .06 * k, 1.16 + .02 * k)); E.cam(f, c, (1.86 - .10 * k, 1.86, 1.03), 34 + 2 * k, (Vector(rosto) - c).length if f < f0 + 10 else (Vector(rosto) - c).length * (1 - .0 * k), 4.5)
    E.corta(C)
# ---------------------------------------------------------------- d7: olho, ouvido, e a manga que afunda como se dedos apertassem
@E.cena('d7', 113)
def d7(cache):
    N = 113; C1, C2 = 62, 76; noite(N, '70:05', mesa=10, reb=((.75, .55, 1.65), (1.8, 1.9, 1.2), 15, .7, (1, .90, .82))); L = MOL = Lugar((1.80, 1.92), 262); A = E.ator((*L.pos, 0), L.giro)
    pose = lambda A, t: (corpo(A, L, t, .722, frente=2, baixa=2, vira=curva(t, [(0, 0), (2.0, 0), (2.5, -10), (C2 / 24, -4), (3.5, 0), (3.8, 34), (4.7, 38)]), resp=.5, vida=.4), pes_em_pe(A, L), [A.solto(l, abre=20, frente=6, dobra=24) for l in 'lr'])
    A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .22), (1.9, .18), (2.1, 0), (4.7, 0)], .7, 1.6); chaves(A, 'dia3', [(0, .8), (2.2, .4)]); chaves(A, 'boca', [(0, .06), (2.3, .16), (4.4, .3)]); sobrancelhas(A, [(2, .3), (2.4, .9)], [(1.9, 0), (2.2, .8)]); [A.olhar(f, Vector(L(*p))) for f, p in ((0, (1.3, .1, 1.1)), (44, (1.2, .1, 1.1)), (52, (1.0, -.75, 1.15)), (C2 + 12, (.6, .5, .95)), (N - 1, (.5, .55, .9)))]; A.estado(0, .6, .6)
    A.quadro(100) if hasattr(A, 'quadro') else None; ps = A.P('upperarm_l') if hasattr(A, 'P') else None; bpy.context.scene.frame_set(100); arm = A.arm if hasattr(A, 'arm') else next(o for o in D.objects if o.type == 'ARMATURE'); b0 = V(*(arm.matrix_world @ arm.pose.bones['upperarm_l'].head)); b1 = V(*(arm.matrix_world @ arm.pose.bones['upperarm_l'].tail)); ax = un(b1 - b0); mei = b0 + (b1 - b0) * .46; fora = un(L.E - ax * (L.E @ ax)); tg = np.cross(ax, fora); ds = []
    for i in range(4):                                                                                      # quatro dedos invisíveis: empurram o tecido e ninguém os vê
        me = D.meshes.new(f'dedo{i}'); import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.0105); bm.to_mesh(me); bm.free(); me.materials.append(K.cor('dedo_nada', (9, 9, 9), 1)); o = D.objects.new(f'dedo_nada{i}', me); bpy.context.scene.collection.objects.link(o); o.hide_render = True; o.scale = (1, 1, 1); a = math.radians(-34 + 0 * i); base = mei + ax * (-.033 + i * .022); dr = un(fora * math.cos(a) + tg * math.sin(a)); ds.append((o, .001))
        for f, r in ((0, .16), (C2 - 2, .16), (C2 + 12 + i, .062), (C2 + 18 + i, .037), (N, .036)): o.location = base + dr * r; o.keyframe_insert('location', frame=f)
        o.rotation_euler = Vector(-dr).to_track_quat('Z', 'Y').to_euler(); o.scale = (1, 1, 3.2)
    pano(A, cache, 'd7', ds); h = V(*olhos(A, L, pose, 1)); oe = h + L.E * (float(A.D['olho'][0]) + .031); h2 = V(*olhos(A, L, pose, 2.8)); ou = h2 + L.E * .078 - L.F * .085 - Z * .005
    for f in range(N):
        if f < C1: k = f / (C1 - 1); c = Vector(oe + L.F * (.165 - .02 * k) + L.E * .05 - Z * .01); E.cam(f, c, oe, 58, .150, 8)
        elif f < C2: k = (f - C1) / (C2 - C1); c = Vector(ou + L.E * (.26 - .02 * k) - L.F * .05 + Z * .02); E.cam(f, c, ou, 58, (Vector(ou) - c).length, 5)
        else: k = (f - C2) / (N - 1 - C2); c = Vector(mei + fora * (.46 - .05 * k) + L.F * .24 + Z * .03); E.cam(f, c, mei + Z * .012, 50, (Vector(mei) - c).length - .045, 5)
    E.corta(C1, C2); E.EXPO[:] = [(0, .75), (C1 - 1, .75), (C1, .45), (C2 - 1, .45), (C2, .1)]
# ---------------------------------------------------------------- d8: a mochila vira boneco, pedra, bicho... e quando volta a ser mochila está mais perto
@E.cena('d8', 115)
def d8(cache):
    N = 115; F = [60, 76, 94, 109]; noite(N, '71:15', mesa=9, reb=((.6, .7, 1.2), (1.6, 2.7, .3), 7, .7, (1, .88, .76))); E.move('cadeira_piv', (2.62, 2.42, 0), 0); P = V(1.72, 2.62, 0); mo = D.objects['mochila']; pc = [o for o in D.objects if o.type == 'MESH' and (o.parent == mo or (o.parent and o.parent.parent == mo))] or [mo]; esc = mo.scale.copy(); K.anima(mo, 0, loc=tuple(P), rot=(0, 0, 20)); K.anima(mo, F[0] - 1, loc=tuple(P)); K.anima(mo, F[3], loc=(1.38, 1.92, 0)); K.anima(mo, N - 1, loc=(1.38, 1.92, 0)); [setattr(k, 'interpolation', 'CONSTANT') for fc in mo.animation_data.action.fcurves for k in fc.keyframe_points]; [K.some(o, [(0, 1), (F[0], 0), (F[3], 1)]) for o in pc]
    G = K.Gente('menino_fr', tuple(P), 200, .62); vis = lambda f: F[0] <= f < F[1]
    def pb(t): fg = V(math.sin(math.radians(-28)), -math.cos(math.radians(-28)), 0); lg = V(-fg[1], fg[0], 0); G.sentado(t, (P[0], P[1], .052), -28, frente=0, cabeca=(6, 0, 24), vivo=.0, pes=[(P + fg * .25 + lg * .07)[:2], (P + fg * .25 - lg * .07)[:2]]); [G.solto(l, abre=20, frente=20, dobra=20) for l in 'lr']; vis(round(t * 24)) or G.M[:, 2, 3].__iadd__(-9)
    try: G.gravar(0, N - 1, pb)
    except Exception as e: print('BONECO', repr(e))
    q.ATUAL[0] = 'objetos'; pd = K.modelo('namaqualand_boulder_05', tuple(P), 40); bpy.context.view_layer.update(); mm = [o for o in pd.children_recursive if o.type == 'MESH']; bb = np.array([o.matrix_world @ Vector(c) for o in mm for c in o.bound_box]); e = .58 / max(bb.max(0) - bb.min(0)); pd.scale = (e,) * 3; pd.location = (P[0], P[1], -bb[:, 2].min() * e - .02); [K.some(o, [(0, 0), (F[1], 1), (F[2], 0)]) for o in mm]
    pelo = K.cor('pelo_bicho', (13, 13, 16), .85); cp = ob.raiz('bicho_c'); ob.funde('bi_corpo', [((0, .03, .13), (.13, .15, .15), 0), ((0, -.02, .24), (.10, .10, .12), 0), ((-.09, -.10, .035), (.035, .07, .035), 0), ((.09, -.10, .035), (.035, .07, .035), 0), ((.10, .16, .04), (.12, .03, .03), 40)], pelo, voxel=.007, alisa=4); ob.fim(cp); cp.location = tuple(P); cp.rotation_euler.z = math.radians(-70)
    cb = ob.raiz('bicho_h'); ob.funde('bi_cab', [((0, 0, 0), (.085, .080, .074), 0), ((0, -.065, -.018), (.036, .035, .028), 0), ((-.052, .012, .075), (.022, .012, .045), 0), ((.052, .012, .075), (.022, .012, .045), 0)], pelo, voxel=.005, alisa=3); mt = K.tela('tela_olho', None, 2.2, (255, 190, 90)); O = []
    for s_ in (-1, 1): o = q.torno('tela_bi%d' % s_, [(0, .011), (.0055, .0096), (.0096, .0055), (.011, 0), (.0096, -.0055), (0, -.011)], mt, 16); o.parent = cb; o.location = (s_ * .033, -.070, .016); o['on'] = 1.0; O.append(o)
    ob.fim(cb); cb.location = tuple(P + V(0, 0, .385)); CAMP = V(.95, .55, .62)
    for f, g_ in ((F[2], -76), (F[2] + 4, -76), (F[2] + 11, -22), (N, -20)): cb.rotation_euler = (math.radians(4 if g_ < -30 else -8), 0, math.radians(g_)); cb.keyframe_insert('rotation_euler', frame=f)
    [K.some(o, [(0, 0), (F[2], 1), (F[3], 0)]) for r in (cp, cb) for o in r.children_recursive if o.type in ('MESH', 'CURVE')]
    for f in range(N): k = f / (N - 1); E.cam(f, (CAMP[0] + .10 * k, CAMP[1] + .16 * k, CAMP[2] - .03 * k), (1.66, 2.50, .27), 42, 2.05 - .1 * k, 3.5)
# ---------------------------------------------------------------- d9: carinho num gato... que é um casaco
def casaco(L, nome='casaco'):
    """casaco em T jogado no colo: tecido simulado aqui mesmo caindo sobre as coxas"""
    import bmesh; bm = bmesh.new(); h = .011; ok = lambda x, y: (abs(x) < .17 and -.26 < y < .26) or (abs(x) < .43 and .11 < y < .23) or (abs(x) < .09 and .20 < y < .30); G = {}
    for i in range(-40, 41):
        for j in range(-26, 27):
            x, y = i * h, j * h
            if ok(x, y): G[i, j] = bm.verts.new((x, y, .010 * math.sin(x * 21 + y * 9) + .02 * math.exp(-(x * x + y * y) * 60)))
    for (i, j) in G:
        c = [G.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
        if all(c): fc = bm.faces.new(c); fc.material_index = 1 if (abs(i * h) > .395 or j * h > .245) else 0                       # punhos e gola mais claros
    me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); o = D.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); me.materials.append(K.cor('m_casaco', (74, 50, 34), .92)); me.materials.append(K.cor('m_forro', (150, 112, 74), .85)); return o
@E.cena('d9', 218)
def d9(cache):
    N = 218; C = 80; noite(N, '71:40', mesa=8, reb=((2.7, 1.8, 1.7), (1.2, 3.0, .8), 12, .9, (1, .89, .78))); L = CAMA; A = E.ator((*L.pos, 0), L.giro); colo = V(*L(.17, .0, TOPO + .115)); dorso = colo + Z * .078
    g = gato('gato', comp=.46); P = np.array([v.co for v in g.data.vertices]); import bmesh; bm = bmesh.new(); bm.from_mesh(g.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0006); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < .026], context='VERTS'); bm.verts.ensure_lookup_table(); vis_, best = set(), []
    for v in bm.verts:
        if v in vis_: continue
        pil, comp = [v], []; vis_.add(v)
        while pil: x = pil.pop(); comp.append(x); [(vis_.add(y), pil.append(y)) for e in x.link_edges for y in [e.other_vert(x)] if y not in vis_]
        if len(comp) > len(best): best = comp
    s_ = set(best); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in s_], context='VERTS'); bm.to_mesh(g.data); bm.free(); Pg = np.array([v.co for v in g.data.vertices]); Pg -= [(Pg[:, 0].max() + Pg[:, 0].min()) / 2, (Pg[:, 1].max() + Pg[:, 1].min()) / 2, 0]; g.data.vertices.foreach_set('co', Pg.astype('f4').ravel()); g.data.update(); g.location = colo - Z * .040; g.rotation_euler = (0, 0, math.radians(L.giro + 270)); K.some(g, [(0, 1), (C, 0)])
    def pose(A, t):
        w = 2 * math.pi * t / 1.5; u = .5 - .5 * math.cos(w); ida = math.sin(w) > 0; olha = float(curva(t, [(5.75, 0), (6.35, 1), (9.1, 1)])); r = corpo(A, L, t, .605, frente=11 - 5 * olha, baixa=30 - 24 * olha, vira=curva(t, [(0, -4), (3, 3), (5.75, 0), (6.35, -24)]), inclina=curva(t, [(0, 4), (3, -3), (6.2, 0), (6.9, 9)]), resp=.8); pes_sentado(A, L, frente=.37)
        A.braco('l', L(.20, .215, TOPO + .165), L.E * .9 - L.F * .4 - Z * .3, un(-L.E * .85 + L.F * .5 - Z * .15), un(-Z - L.E * .3), pose='solta', ombro=2); p = dorso + L.E * (.115 - .21 * u) + Z * (.012 + .026 * math.sin(math.pi * u) + (0 if ida else .030 * math.sin(math.pi * u))); A.braco('r', p - un(L.E * .92 + L.F * .30) * .085 + Z * .012, -L.E * .8 - Z * .5 - L.F * .4, un(L.E * .90 + L.F * .34 - Z * .10), un(-Z + L.E * .08), pose='plana', ombro=4)
    A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .5), (5.6, .5), (6.3, .22), (9, .20)], 1.4, 4.5, 7.6); chaves(A, 'dia3', [(0, 1)]); chaves(A, 'mouth-corner-puller', [(0, .35), (6.2, .35), (7.2, .5)]); chaves(A, 'boca', [(0, .03)]); sobrancelhas(A, [(0, .2), (6.6, .5)], [(6.2, 0), (6.8, .2)]); E.move('cadeira_piv', (2.62, 2.10, 0), 0); co = Vector((2.52, 2.36, 1.10)); [A.olhar(f, Vector(p)) for f, p in ((0, tuple(dorso)), (136, tuple(dorso)), (148, tuple(co)), (N - 1, tuple(co)))]; A.estado(0, .5, .5); pano(A, cache, 'd9', [(o, .004) for o in D.objects if o.name.startswith('cama_')])
    ca = casaco(L); BASE = ca.data.copy(); ca.location = colo + Z * .10; ca.rotation_euler = (0, 0, math.radians(L.giro + 78)); bola = []
    for x, y, zz, r_ in ((.0, .0, -.055, .070), (.0, .10, -.06, .062), (0, -.10, -.06, .062)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r_, location=colo + L.E * y + L.F * x + Z * (zz + .05)); o = bpy.context.object; o.hide_render = True; bola.append(o)
    for s in (-1, 1): a, b = L(-.05, s * .085, TOPO + .05), L(.36, s * .10, TOPO + .03); bpy.ops.mesh.primitive_cylinder_add(radius=.072, depth=.44, location=(a + b) / 2, rotation=Vector(b - a).to_track_quat('Z', 'Y').to_euler()); o = bpy.context.object; o.hide_render = True; bola.append(o)
    bpy.ops.mesh.primitive_plane_add(size=2, location=(L.pos[0] - .75, L.pos[1], TOPO)); o = bpy.context.object; o.hide_render = True; bola.append(o)
    for o in bola: o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = .006; o.collision.cloth_friction = 30
    m = ca.modifiers.new('p', 'CLOTH'); m.settings.quality = 6; m.settings.mass = .4; m.settings.bending_stiffness = 1.2; m.settings.tension_stiffness = 20; m.collision_settings.use_self_collision = False; m.point_cache.frame_start = -60; m.point_cache.frame_end = -1; sc = bpy.context.scene; [sc.frame_set(f) for f in range(-60, 0)]; dg = bpy.context.evaluated_depsgraph_get(); me = D.meshes.new_from_object(ca.evaluated_get(dg)); ca.modifiers.clear(); ca.data = me; me.shade_smooth(); w = ca.modifiers.new('s', 'SOLIDIFY'); w.thickness = .006; K.some(ca, [(0, 0), (C, 1)]); bt = K.cor('botao', (214, 190, 150), .35); q.ATUAL[0] = 'objetos'; vs = {(round(v.co.x / .011), round(v.co.y / .011)): v.index for v in BASE.vertices}; mw = ca.matrix_world.copy(); me.update()
    for j in (-17, -9, -1, 7):
        v = me.vertices[vs[2, j]]; p_ = mw @ v.co; n_ = (mw.to_3x3() @ v.normal).normalized(); n_ = n_ if n_.z > 0 else -n_; b_ = q.torno('botao', [(0, .003), (.007, .003), (.0085, .0015), (.0085, 0), (0, 0)], bt, 20); b_.location = p_ + n_ * .004; b_.rotation_euler = n_.to_track_quat('Z', 'Y').to_euler(); K.some(b_, [(0, 0), (C, 1)])
    [D.objects.remove(o) for o in bola]
    m0 = Vector(olhos(A, L, pose, 1))
    for f in range(N):
        if f < C: k = f / (C - 1); c = Vector(L(.72 - .03 * k, .40 - .03 * k, 1.20)); E.cam(f, c, Vector(L(.12, -.01, TOPO + .20)), 36, (Vector(dorso) - c).length, 3.2)
        else: k = suave((f - C) / (N - 1 - C)); c = co + Vector((-.14, .06, -.02)) * k; al = Vector(L(.10, .0, .90 + .04 * k)); E.cam(f, c, al, 30, (m0 - c).length, 3.2)
    E.corta(C)
