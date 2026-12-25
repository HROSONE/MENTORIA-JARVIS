"""COZINHA DA ESCOLA: a geladeira proibida (g1), o que salva (g3), as quatro latas (g4), coar e ferver (g8), garrafas (g9)"""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, cidade3d as C, cozinha as Z_, mercado as ME, atuar
from cenas_cidade import voo, qs, chave
from cenas_mercado import caras, suave, cadeira, na_mao
from cenas_escola import garoto, fecha_
from poses import *
D = bpy.data; V = lambda *a: Vector(a); BA = Z_.BA
def cena_(X, N): X['s'].frame_start, X['s'].frame_end = 0, N - 1; return N / 24
def anima_(o, N, f):
    """f(t) -> (posição, euler)"""
    for k in range(N): p, r = f(k / 24); o.location = p; o.rotation_euler = r; o.keyframe_insert('location', frame=k); o.keyframe_insert('rotation_euler', frame=k)
@E.cena('ci', 5)
def ci(cache):
    """prova da cozinha, sem ninguém"""
    X = Z_.cozinha(); cena_(X, 5); Z_.enche_despensa(); [Z_.lata(f'l{i}', t, 'molho' if t == 'vaza' else 'milho', (-.15 + .12 * i, -.55, .868), 0) for i, t in enumerate(('boa', 'estufada', 'vaza', 'amassada'))]; Z_.garrafa('ga', (.55, 1.62, BA), lambda t: .8); Z_.garrafa('gb', (.67, 1.62, BA), lambda t: .5, tampa=False); Z_.garrafa('gc', (.79, 1.62, BA), None, tampa=False); Z_.panela('pan', (-1.57, 1.45, .908)); Z_.chama((-1.57, 1.45, .876)); Z_.jato('jt', lambda u, t: (.67, 1.62, 1.40 - .33 * u))
    for f, (p, a, l) in enumerate((((-2.1, -1.8, 1.6), (.8, 1.4, .95), 20), ((-1.6, -.4, 1.2), (2.4, -.4, 1.0), 24), ((.03, -1.02, 1.02), (.03, -.55, .92), 50), ((.55, 1.05, 1.12), (.68, 1.62, 1.03), 45), ((-1.35, .80, 1.10), (-1.57, 1.45, .92), 50))): p, a = V(*p), V(*a); E.cam(f, p, a, l, (a - p).length, 8)
def cristal_v(): return Z_.cristal('prat', 100, (225, 240, 236))
def geladeira(M, c, giro):
    """geladeira aberta por dentro: caixa branca, prateleiras, porta que gira (devolve o vazio da porta). Frente em -y; c = meio do fundo do vão"""
    r = q.vazio('gela'); L_, P_, A_ = .62, .56, 1.45; br = K.cor('gela_i', (176, 184, 190), .38); bo = C.verniz(K.cor('gela_o', (150, 172, 180), .35), .6, .1); bor = K.cor('gela_b', (120, 124, 126), .6); O = []
    for p, t in (((0, P_ / 2 + .02, A_ / 2), (L_ + .06, .04, A_ + .06)), ((-L_ / 2 - .015, 0, A_ / 2), (.03, P_, A_ + .06)), ((L_ / 2 + .015, 0, A_ / 2), (.03, P_, A_ + .06)), ((0, 0, A_ + .015), (L_, P_, .03)), ((0, 0, -.015), (L_, P_, .03))): O.append(q.caixa('gela_i', p, t, br, bisel=.006))
    for x in (-L_ / 2 - .04, L_ / 2 + .04): O.append(q.caixa('gela_l', (x, .0, A_ / 2 + .04), (.02, P_ + .04, A_ + .30), bo))
    O.append(q.caixa('gela_t', (0, 0, A_ + .19), (L_ + .10, P_ + .04, .30), bo)); O.append(q.caixa('gela_f', (0, .33, A_ / 2 + .04), (L_ + .10, .02, A_ + .30), bo)); O.append(q.caixa('gela_p', (0, 0, -.09), (L_ + .08, P_, .12), bor))
    for z in (.36, .70, 1.06):
        for y in np.linspace(-.22, .24, 12): O.append(q.tubo('fio_g', [(-L_ / 2, y, z), (L_ / 2, y, z)], .0022, D.materials.get('fio_g') or K.cor('fio_g', (196, 200, 202), .3, .6), 2))
        O.append(q.tubo('fio_g', [(-L_ / 2, -.235, z), (L_ / 2, -.235, z)], .004, D.materials['fio_g'], 2))
    for o in O: o.parent = r
    po = q.vazio('gela_porta'); po.parent = r; po.location = (-L_ / 2 - .045, -P_ / 2 - .015, 0); w = L_ + .09; Q_ = [q.caixa('porta_o', (w / 2, -.035, A_ / 2 + .02), (w, .045, A_ + .08), bo, bisel=.012), q.caixa('porta_i', (w / 2, -.004, A_ / 2 + .02), (w - .05, .018, A_ + .02), br, bisel=.006), q.caixa('puxa', (w - .04, -.080, A_ * .60), (.022, .030, .34), bor, bisel=.008)]
    for z in (.18, .62, 1.05): Q_ += [q.caixa('bolso', (w / 2, .055, z), (w - .10, .008, .09), br), q.caixa('bolso', (w / 2, .030, z - .045), (w - .10, .055, .008), br)]
    for o in Q_: o.parent = po
    r.location = c; r.rotation_euler = (0, 0, math.radians(giro)); return r, po
@E.cena('g1', qs('g1'))
def g1(cache):
    """de dentro da geladeira: a porta abre, a cara desmonta, a porta fecha; por fora, ele segura a porta com as duas mãos"""
    N = qs('g1'); X = Z_.cozinha(mesa=False, despensa=False); X['s']['expo'] = .15; T = cena_(X, N); c1 = int(3.15 * 24); G_ = V(-1.55, -.75, .16); r, po = geladeira(X['M'], G_, 90)
    ab = suave([(.25, 0), (.55, 14), (1.15, 100), (2.45, 104), (2.95, 0)])                # a frente olha para +x; a dobradiça fica do lado de y+... a porta abre para fora
    for f in range(N): po.rotation_euler = (0, 0, -math.radians(ab(f / 24))); po.keyframe_insert('rotation_euler', frame=f)
    verde = K.cor('mofo', (92, 112, 62), .95); leite = K.cor('leite_v', (214, 206, 168), .35); al = K.cor('alface_v', (74, 62, 32), .5); re = lambda x, y, z: G_ + V(-y, x, z)
    q.torno('pote', [(0, 0), (.060, 0), (.066, .065), (.064, .065), (.058, .004), (0, .004)], K.cor('pote_v', (60, 120, 170), .4), 40, re(.17, -.13, .865)); q.torno('mofo', [(0, .060)] + [(.062 * math.sin(a), .046 + .022 * math.cos(a) * (1 + .2 * math.sin(9 * a))) for a in np.linspace(.2, 1.57, 9)], verde, 40, re(.17, -.13, .865))
    P = ME.produtos()['leite']; o = ME.malha('leite_g', P.P, P.F, P.U.reshape(-1, 2), ME.tex('leite', .4)); o.location = re(-.21, -.10, .865); o.rotation_euler = (0, 0, math.radians(110)); g = np.random.default_rng(2)
    for i in range(9): a = g.uniform(0, 6.28); K.quadro('alface', .075, .06, al, re(.05 + .035 * math.cos(a), -.17 + .03 * math.sin(a), .866 + .004 * i), (g.uniform(60, 110), g.uniform(-30, 30), g.uniform(0, 360)), .03, 8)
    A_ = np.array(re(0, -.36, 0)); eu = V(-1.55 + .28 + .62, -.75, 0)
    def prep(v):
        v.maos = 'nada'; pu = lambda t: ab(t)
        def m(A, L, t):
            k = suave([(1.0, 0), (1.35, 1), (2.35, 1), (2.6, 0)])(t); f_ = t > 3.0; n_ = suave([(1.85, 0), (2.2, 1), (2.4, 1), (2.6, 0)])(t)
            for l, e in LADOS:
                if f_: A.braco(l, L(.476, e * .16, 1.02 + .02 * e), un(L.E * e * .9 - Z * .5 - L.F * .3), un(Z * .85 + L.F * .35 + L.E * e * .1), un(L.F), pose='ABERTA' if False else ABERTA, ombro=8)
                elif l == 'l': A.braco(l, L(.40, .22 + .10 * min(1, ab(t) / 60), .93), un(L.E * .9 - Z * .5 - L.F * .3), un(L.F * .8 + Z * .2 + L.E * .3), un(-L.E * .7 - Z * .5), pose='segura', ombro=5)
                else: A.braco(l, L(.20 + .10 * n_, -.16 + .10 * n_, .70 + .27 * n_), un(-L.E * .9 - Z * .5 - L.F * .2), un(L.F * (.8 - .8 * n_) + Z * .75 * n_ + L.E * (.1 + .7 * n_)), un(-Z * (1 - n_) - L.F * n_), pose='solta' if n_ < .4 else ABERTA, ombro=4 + 4 * n_)
        v.mao.append(m)
    A, v = cadeira([(eu.x, eu.y)], [], N, prep, giro=-90, K=dict(frente=[(0, 6), (.4, 2), (.8, -9), (1.05, -6), (1.35, 10), (1.6, 12), (2.0, -4), (2.6, 0), (3.1, 11), (3.6, 13), (T, 10)], baixa=[(0, 4), (1.2, 6), (1.9, -6), (2.6, 0), (3.2, 10), (4.4, 2)], olha=[(0, 0), (1.8, 0), (2.1, 24), (2.5, 16), (3.1, 0), (3.5, -44), (T, -40)], inclina=[(1.8, 0), (2.2, -8), (2.7, 0)]))
    A.olhar(0, G_ + V(0, 0, .8)); A.olhar(46, G_ + V(0, 0, .6)); A.olhar(80, V(-.2, 1.4, 1.2)); fz = lambda *L_: list(L_)
    caras(A, **{'nariz-franze': [(1.6, 0), (1.9, 1), (T, .7)], 'mouth-depression': [(1.6, 0), (1.95, 1.0), (T, .6)], 'mouth-retraction': [(1.6, 0), (2.0, .6), (T, .2)], 'eye-left-slit': [(1.6, 0), (1.95, .9), (3.2, .7), (4.4, .2)], 'eye-right-slit': [(1.6, 0), (1.95, .9), (3.2, .7), (4.4, .2)], 'queixo': [(1.6, 0), (2, .7), (T, .3)]}, sobe=[(.8, .5), (1.4, .6), (1.8, .1), (3.8, .6)], boca=[(.9, .08), (1.4, .14), (1.8, .05), (2.05, .30), (3.6, .1), (4.2, .32), (T, .18)], sorriso=[(.6, .25), (1.3, .35), (1.65, 0)]); A.ligar()
    K.luz('dentro', 'area', G_ + V(.02, 0, 1.40), 5, (.95, 1, .92), G_ + V(.1, 0, .4), .4, reflete=False); K.luz('rosto', 'area', (-.55, -1.3, 1.9), 16, (1, .95, .88), (-.7, -.75, 1.1), .8, reflete=False)
    E.CORTES.append(c1); q.caixa('prat_v', G_ + V(.04, 0, .861), (.42, .61, .006), cristal_v()); p = G_ + V(-.20, .02, .955); al_ = V(-.72, -.75, 1.085)
    for f in range(c1): k = f / c1; E.cam(f, p + V(.03 * k, 0, 0), al_, 21, .85, 4)
    for f in range(c1, N): k = (f - c1) / (N - c1); pp = V(-.35 + .06 * k, .95 - .10 * k, 1.22); aa = V(-.98, -.72, 1.00); E.cam(f, pp, aa, 32 + 3 * k, (V(-.72, -.75, 1.1) - pp).length, 5)
@E.cena('g3', qs('g3'))
def g3(cache):
    """a despensa passa de perto: arroz, feijão, macarrão, lata"""
    N = qs('g3'); X = Z_.cozinha(); T = cena_(X, N); Z_.enche_despensa(); K.luz('desp', 'area', (.9, -.4, 1.9), 24, (1, .95, .86), (2.2, -.4, 1.1), 1.6, reflete=False)
    voo(N, [(0, (1.36, -1.85, 1.30)), (T * .5, (1.34, -.55, 1.24)), (T, (1.32, .66, 1.20))], [(0, (2.12, -1.55, 1.14)), (T * .5, (2.12, -.36, 1.12)), (T, (2.12, .76, 1.12))], [(0, 27), (T, 30)], 4)
@E.cena('g4', qs('g4'))
def g4(cache):
    """quatro latas: a boa fica; a estufada, a que vaza e a amassada vão para o lixo"""
    N = qs('g4'); X = Z_.cozinha(despensa=True); T = cena_(X, N); Z_.enche_despensa(); z = .868; xs = (-.20, .02, .24, .46); y = -.60; tp = ('boa', 'estufada', 'vaza', 'amassada'); Lt = [Z_.lata(f'lt{i}', t, 'molho' if t == 'vaza' else 'milho', (x, y, z), (8, -10, 4, 6)[i]) for i, (t, x) in enumerate(zip(tp, xs))]
    pc = Z_.poca('molho_p', (xs[2] + .012, y - .040, z), .046, (96, 16, 8), semente=4, est=(1.25, .8))
    c1, c2 = int(5.6 * 24), int(8.0 * 24); E.CORTES += [c1, c2]; bx, by = -1.25, -.80; li = K.cor('lixeira', (46, 104, 168), .4); q.torno('lixeira', [(0, .01), (.135, .01), (.165, .42), (.172, .425), (.172, .44), (.160, .44), (.130, .02), (0, .02)], li, 56, (bx, by, 0)); sa = K.cor('saco_l', (26, 27, 30), .3); q.torno('saco_l', [(.176, .40), (.178, .438), (.166, .448), (.150, .40), (.125, .05), (0, .04)], sa, 40, (bx, by, 0))
    ta = q.vazio('tampa_l', (bx, by + .172, .447)); o = q.torno('tampa_o', [(.176, -.004), (.178, .010), (.150, .040), (.05, .056), (0, .058)], li, 56, (0, -.172, 0)); o.parent = ta; tf = c1 / 24 + 1.62; tq = suave([(tf, -105), (tf + .20, 4), (tf + .28, -5), (tf + .36, 0)]); anima_(ta, N, lambda t: ((bx, by + .172, .447), (math.radians(tq(t)), 0, 0)))
    for i, t0 in ((1, .10), (2, .58), (3, 1.06)):
        t0 += c1 / 24; ox, gz = Lt[i].location.copy(), Lt[i].rotation_euler.z
        def f(t, i=i, t0=t0, ox=ox, gz=gz):
            if t < c1 / 24: return ox, (0, 0, gz)
            u = t - t0; zc = 1.04 - 1.0 * max(0, u) - 2.6 * max(0, u) ** 2 if u > 0 else 3; dx = (-.045, .035, -.01)[i - 1]; return (bx + dx, by + .02 * (i - 2), max(zc, .10 + .05 * i)), (2.2 * min(u, .5) * (3, -4, 3.5)[i - 1] + .6, .9 * i + 3 * min(u, .5), gz)
        anima_(Lt[i], N, f)
    X['s']['expo'] = .4
    for o in (pc,):
        for f_, h in ((0, 0), (c1 - 1, 0), (c1, -40), (c2 - 1, -40), (c2, 0 if o is pc else -40)): o.location.z = h; o.keyframe_insert('location', frame=f_)
        [setattr(k, 'interpolation', 'CONSTANT') for fc in o.animation_data.action.fcurves for k in fc.keyframe_points]
    K.luz('mesa_l', 'area', (-.4, -1.5, 1.8), 15, (1, .95, .88), (.15, -.6, .9), .9, reflete=False); K.luz('lixo_l', 'area', (-.9, -1.8, 1.5), 13, (1, .95, .88), (bx, by, .4), .7, reflete=False)
    tt = c1 / 24; x_ = suave([(0, xs[0]), (1.25, xs[0] + .01), (2.0, xs[1]), (2.7, xs[1] + .01), (3.3, xs[2]), (4.0, xs[2] + .01), (4.6, xs[3]), (tt, xs[3] + .01)])
    for f in range(c1): x = x_(f / 24); p = V(x - .05, y - .40, z + .135); a = V(x + .010, y, z + .054); E.cam(f, p, a, 52, (a - p).length - .036, 5)
    for f in range(c1, c2): k = (f - c1) / (c2 - c1); p = V(bx + .40 - .04 * k, by - 1.05, .76); a = V(bx, by, .42); E.cam(f, p, a + V(0, 0, .10), 31, (a - p).length, 6)
    for f in range(c2, N): k = (f - c2) / (N - c2); p = V(xs[0] - .10 + .05 * k, y - .56 + .13 * k, z + .22 - .05 * k); a = V(xs[0] + .10 - .07 * k, y, z + .052); E.cam(f, p, a, 48, (V(xs[0], y - .036, z + .054) - p).length, 5)

def em_pe(pos, giro, N, mao, olha=None, alvo=None, **cara):
    """ele de pé, encostado na bancada; mao(A, L, t) põe os braços"""
    from cenas_dia2 import ajoelha
    A, L = garoto(pos, giro); k = dict(frente=8, baixa=22, vira=0); k.update(olha or {}); A.gravar(0, N - 1, lambda t: (ajoelha(A, L, t, alt=.252, k=0.0, **{a: (b(t) if callable(b) else b) for a, b in k.items()}), mao(A, L, t))[0], pre=0, segura=0); cara and caras(A, **cara); alvo and [A.olhar(f, V(*alvo(f / 24))) for f in range(0, N, 3)]; fecha_(A, N, 5); return A, L
GARRAFA = dict(index=(58, 56, 34), middle=(60, 58, 36), ring=(61, 59, 37), pinky=(62, 60, 38), polegar=.4)                      # mão em volta de algo grosso (raio de 3 a 4 cm), medida com os ossos dela
def agarra(A, L, l, p, eixo, pa, cot, ombro=4, raio=.012):
    """mão fechada em volta de uma alça: p = meio da alça, eixo = alça (do mindinho para o polegar), pa = para onde a palma olha"""
    eixo = un(eixo); pa = un(np.asarray(pa, float) - eixo * (np.asarray(pa, float) @ eixo)); dd = un(np.cross(eixo, pa) * (1 if l == 'l' else -1)); A.braco(l, np.asarray(p, float) - dd * (.070 if raio < .025 else .100) - pa * (.014 + raio), cot, dd, pa, pose='segura' if raio < .025 else GARRAFA, ombro=ombro)
def pano_(c, R, sag=.072):
    """pano xadrez na boca da panela: barriga no meio, pregas na borda, pontas caindo para fora"""
    n = 72; L_ = .46; P, F, U = [], [], []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n * 2 - 1, j / n * 2 - 1; x, y = u * L_ / 2, v * L_ / 2; r = math.hypot(x, y); a = math.atan2(y, x); pr = .5 + .5 * math.sin(a * 13 + 1.3 * math.sin(3 * a))
            if r < R: z = -sag * (1 - (r / R) ** 2) ** 1.1 + .0042 * math.sin(a * 11 + 1.5 * math.sin(2 * a)) * (r / R) ** 2 * (1 - (r / R) ** 6); rr = r
            else: d = r - R; rr = R + .010 + .012 * min(1, d / .03) + .010 * pr * min(1, d / .06); z = .004 - max(0, d - .010) * .985
            P.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), c[2] + z)); U.append((i / n, j / n))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1))
    me = D.meshes.new('pano_c'); me.from_pydata(P, [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; o = q.obj('pano_c', me, K.foto('pano_c', C.T + 'c_pano.png', .85, .2), liso=True); m = o.modifiers.new('esp', 'SOLIDIFY'); m.thickness = .0016; return o
def ferve(c, R, forca):
    """água na panela por quadro: forca(t) 0 = lisa, 1 = fervendo com bolhas grandes; bolhas = calotas que nascem, crescem e estouram"""
    m = D.materials.get('cristal_133_f') or Z_.cristal('f', 133, (214, 232, 238)); sg, an = 60, 30; A = np.linspace(0, 2 * np.pi, sg, endpoint=False); Rr = np.linspace(0, R, an); B = np.array([[0, 0]] + [(r * math.cos(a), r * math.sin(a)) for r in Rr[1:] for a in A]); F = [(0, 1 + k, 1 + (k + 1) % sg) for k in range(sg)] + [(1 + (j - 1) * sg + k, 1 + j * sg + k, 1 + j * sg + (k + 1) % sg, 1 + (j - 1) * sg + (k + 1) % sg) for j in range(1, an - 1) for k in range(sg)]
    me = D.meshes.new('ferve'); me.from_pydata([(*p, 0) for p in B], [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(Z_.cristal('p', 133, (222, 238, 242))); o = q.obj('ferve', me); o['viva'] = 1; g = np.random.default_rng(8); nb = 150; T0 = g.uniform(0, 1, nb); VI = g.uniform(.22, .5, nb); TA = g.uniform(.004, .0135, nb); LI = g.uniform(.02, .75, nb)
    ns, na = 14, 5; th = np.linspace(0, 2 * np.pi, ns, endpoint=False); fi = np.linspace(np.pi / 2, 0, na); E_ = np.array([(math.cos(f) * math.cos(t), math.cos(f) * math.sin(t), math.sin(f)) for f in fi for t in th]); f1 = [(j * ns + k, (j + 1) * ns + k, (j + 1) * ns + (k + 1) % ns, j * ns + (k + 1) % ns) for j in range(na - 1) for k in range(ns)]; mb = D.meshes.new('bolhas'); mb.from_pydata([(0, 0, 0)] * (nb * len(E_)), [], [tuple(x + b * len(E_) for x in f) for b in range(nb) for f in f1]); mb.polygons.foreach_set('use_smooth', [True] * len(mb.polygons)); mb.materials.append(Z_.cristal('bolha', 100, (240, 248, 250))); ob = q.obj('bolhas', mb); ob['viva'] = 1
    def f(fr):
        t = fr / 24; k = forca(t); cy = (t / VI + T0); ci = np.floor(cy); u = cy - ci; h = np.modf(np.abs(np.sin(ci * 12.99 + T0 * 781)) * 43758.5)[0]; w = np.modf(np.abs(np.sin(ci * 78.2 + T0 * 331)) * 24634.6)[0]; x, y = R * .93 * np.sqrt(h) * np.cos(w * 6.283), R * .93 * np.sqrt(h) * np.sin(w * 6.283); on = LI < k * 1.05; r_ = np.where(on, TA * (.35 + .65 * k) * np.minimum(1, u * 1.6), 0)
        z = np.zeros(len(B)); z += k * .0028 * (np.sin(B[:, 0] * 70 + t * 19) * np.sin(B[:, 1] * 62 - t * 23) + .7 * np.sin((B[:, 0] + B[:, 1]) * 110 - t * 31)); dd = np.hypot(B[:, None, 0] - x[None], B[:, None, 1] - y[None]); z += (np.where(on, 1, 0)[None] * .0030 * k * np.exp(-(dd / .012) ** 2) * np.sin(u * np.pi)[None]).sum(1); z *= np.clip((R - np.hypot(B[:, 0], B[:, 1])) / .012, .15, 1); P = np.column_stack([B, z]) + np.array(c); o.data.vertices.foreach_set('co', P.astype('f4').ravel()); o.data.update()
        Q = (E_[None] * r_[:, None, None] * [1, 1, .8] + np.stack([x, y, np.where(on, .0006, -9)], 1)[:, None]) + np.array(c); ob.data.vertices.foreach_set('co', Q.astype('f4').reshape(-1)); ob.data.update()
    K.por_quadro(f)
@E.cena('g8', qs('g8'))
def g8(cache):
    """água de chuva coada num pano limpo, fervura, cinco minutos no relógio"""
    N = qs('g8'); X = Z_.cozinha(); T = cena_(X, N); Z_.enche_despensa(); c1, c2 = int(7.4 * 24), int(11.4 * 24); E.CORTES += [c1, c2]; X['s']['expo'] = .15; pc = (-.10, -.55, .868); fx, fy = Z_.FOG; pf = (fx + .22, fy - .17, .908)
    Z_.panela('pan1', pc, .145, .17); pano_((pc[0], pc[1], pc[2] + .177), .147); ce = V(pc[0], pc[1], pc[2] + .106); g = np.random.default_rng(6); fo_ = K.cor('folha_s', (112, 78, 40), .8); fv = K.cor('folha_s2', (92, 104, 48), .7)
    folhas = []                                                                         # sujeira que fica no pano
    for i in range(9): a, r = g.uniform(0, 6.28), g.uniform(.012, .062); o = K.quadro('folhinha', g.uniform(.014, .026), g.uniform(.008, .012), (fo_, fv)[i % 2], (0, 0, 0), (0, 0, 0), .003, 6); folhas.append((o, a, r, .9 + .42 * i))
    for o, a, r, t0 in folhas:
        fim = ce + V(r * math.cos(a), r * math.sin(a), .0035 + .055 * (r / .147) ** 2)
        for f in range(c1): u = min(1, max(0, (f / 24 - t0) / .45)); vis = f / 24 > t0; o.location = (ce + V(0, 0, .10 * (1 - u))).lerp(fim, u ** .7) if vis else (0, 0, -9); o.rotation_euler = (math.pi / 2 + .25 * math.sin(a) - 2 * (1 - u), .2, a + 3 * (1 - u)); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    az = K.cor('jarra', (40, 104, 168), .35); ja = q.vazio('jarra'); o = q.torno('jarra_c', [(0, 0), (.070, 0), (.076, .008), (.086, .20), (.089, .203), (.083, .20), (.072, .010), (0, .006)], az, 56); o.parent = ja; o = q.tubo('jarra_a', [(-.082, 0, .17), (-.135, 0, .165), (-.135, 0, .06), (-.077, 0, .045)], .010, az, 12); o.parent = ja; o = q.caixa('jarra_b', (.090, 0, .193), (.030, .045, .010), az, bisel=.004, giro=(0, -.35, 0)); o.parent = ja; inc = suave([(0, 62), (.8, 84), (5.6, 104), (6.2, 60), (T, 60)])
    bico = lambda t: V(ce.x - .045, ce.y, ce.z + .235)
    def fj(t): a = math.radians(inc(t)); R_ = Matrix.Rotation(a, 3, 'Y'); return bico(t) - R_ @ V(.102, 0, .197), (0, a, 0)
    anima_(ja, c1, fj)
    def mj(A, L, t):
        t = min(t, c1 / 24); o, r = fj(t); R_ = np.array(Matrix.Rotation(r[1], 3, 'Y')); p = np.array(o) + R_ @ [-.135, 0, .112]; agarra(A, L, 'r', p, R_ @ [0, 0, 1], R_ @ [.75, 0, 0] + np.array([0, .65, 0]), un(-L.E * .9 - Z * .35 - L.F * .2), 9); A.braco('l', L(.30, .16, .925), un(L.E * .9 - L.F * .4 + Z * .1), un(L.F * .9 - L.E * .2), -Z, pose='mesa', ombro=3)
    em_pe((pc[0] - .56, pc[1] + .03), 90, N, mj, alvo=lambda t: ce); Z_.jato('jato1', lambda u, t: bico(t) + V(.045 * (u ** .6) + .002 * math.sin(t * 13), .0015 * math.sin(t * 17), -.232 * (.25 * u + .75 * u * u) - .002), .0085, .0055, .55, 6.0); Z_.poca('molhado', (ce.x, ce.y, ce.z - .001), .050, (150, 160, 160))
    nv = lambda t: 1.0; Z_.panela('pan2', pf, .145, .17); q.caixa('fundo2', (0, 0, -9), (.01, .01, .01), az); fz = suave([(0, .12), (c1 / 24, .12), (c1 / 24 + 1.3, .55), (c1 / 24 + 2.2, 1), (T, 1)]); ferve((pf[0], pf[1], pf[2] + .118), .139, fz); Z_.chama((pf[0], pf[1], .876), 1.0)
    re = V(-1.10, 1.965, 1.62); q.torno('rel_a', [(0, -.01), (.160, -.01), (.168, 0), (.168, .034), (.158, .040), (.154, .034), (.154, .012), (0, .012)], K.cor('rel_aro', (40, 96, 156), .35), 64, re + V(0, .03, 0), (math.pi / 2, 0, 0)); K.disco('rel_f', .154, K.foto('rel_f', C.T + 'c_relogio.png', .5, .3), re + V(0, .017, 0)); pt = K.cor('ponteiro', (24, 26, 30), .5); vm = K.cor('ponteiro_v', (196, 34, 30), .5); H_ = [q.vazio(f'pt{i}', re + V(0, .012 - .002 * i, 0)) for i in range(3)]
    for h, (l, w, m) in zip(H_, ((.076, .010, pt), (.118, .007, pt), (.128, .003, vm))): o = q.caixa('pt', (0, 0, l / 2 - .012), (w, .0016, l + .02), m, bisel=.0004); o.parent = h
    K.disco('rel_v', .153, Z_.cristal('rel', 100, (248, 250, 250)), re + V(0, -.004, 0), curva=.006); mi = suave([(c2 / 24 + .5, 0), (c2 / 24 + 3.2, 5)])
    for f in range(N): m_ = mi(f / 24) + 10; [(setattr(h, 'rotation_euler', (0, math.radians(a), 0)), h.keyframe_insert('rotation_euler', frame=f)) for h, a in zip(H_, (300 + m_ / 2, m_ * 6, m_ * 360))]
    K.luz('mesa_l', 'area', (-.7, -1.4, 1.8), 15, (1, .95, .88), (-.1, -.55, .95), .9, reflete=False); K.luz('fogo_l', 'area', (-.6, .8, 1.8), 14, (1, .95, .88), (pf[0], pf[1], 1.0), .8, reflete=False)
    for f in range(c1): k = f / c1; p = V(ce.x + .30 - .10 * k, ce.y - .60 + .05 * k, ce.z + .42 + .02 * k); a = ce + V(-.09, 0, .185 - .04 * k); E.cam(f, p, a, 29, (ce - p).length, 5)
    for f in range(c1, c2): k = (f - c1) / (c2 - c1); s_ = k * k * (3 - 2 * k); p = V(pf[0] + .16 - .06 * s_, pf[1] - .56 + .20 * s_, 1.02 + .34 * s_); a = V(pf[0], pf[1], .93 + .09 * s_); E.cam(f, p, a, 38, (a - p).length, 6)
    for f in range(c2, N): k = (f - c2) / (N - c2); p = V(re.x + .22 - .06 * k, re.y - 1.02 + .16 * k, re.z - .10 + .03 * k); a = V(re.x, re.y, re.z - .03 + .02 * k); E.cam(f, p, a, 50, (re - p).length, 6)
@E.cena('g9', qs('g9'))
def g9(cache):
    """garrafas limpas em fila na bancada, janela aberta; a jarra enche uma por uma"""
    N = qs('g9'); X = Z_.cozinha(); T = cena_(X, N); Z_.enche_despensa(); X['s']['expo'] = .05; y = 1.60; xs = [-.12 + .105 * i for i in range(7)]; i0 = 2; dur = 2.05; ini = lambda i: .35 + (i - i0) * dur; en = lambda i: suave([(ini(i) + .12, 0), (ini(i) + 1.45, .97)])
    for i, x in enumerate(xs): Z_.garrafa(f'gf{i}', (x, y + .012 * math.sin(i * 2.1), BA), (lambda t: .97) if i < i0 else (en(i) if ini(i) < T else None), tampa=i < i0)
    ino = X['M']['inox']; ch = q.vazio('chaleira'); o = q.torno('ch_c', [(0, 0), (.080, 0), (.090, .012), (.0915, .025), (.092, .045), (.089, .07), (.082, .092), (.070, .112), (.055, .123), (.040, .128), (.038, .134), (.010, .138), (.010, .150), (0, .152)], ino, 64); o.parent = ch; o = q.tubo('ch_b', [(.078, 0, .045), (.118, 0, .080), (.142, 0, .125), (.156, 0, .136)], .011, ino, 14); o.parent = ch; o = q.tubo('ch_a', [(-.070, 0, .105), (-.085, 0, .190), (0, 0, .225), (.060, 0, .190), (.052, 0, .118)], .007, X['M']['pre'], 14); o.parent = ch
    xb = suave([(0, xs[i0] - .05)] + [q_ for i in range(i0, 6) if ini(i) < T + 1 for q_ in ((ini(i) - .12, xs[i]), (ini(i) + 1.55, xs[i]))]); inc = suave([(0, 10)] + [q_ for i in range(i0, 6) if ini(i) < T + 1 for q_ in ((ini(i) - .10, 14), (ini(i) + .10, 44), (ini(i) + 1.30, 50), (ini(i) + 1.52, 14))]); top = BA + .27; yy = lambda x: y + .012 * math.sin(2.1 * round((x + .12) / .105))
    bico = lambda t: V(xb(t), y, top + .055)
    def fc(t): a = math.radians(inc(t)); R_ = Matrix.Rotation(a, 3, 'Y'); return bico(t) - R_ @ V(.160, 0, .138) , (0, a, 0)
    anima_(ch, N, fc)
    def mc(A, L, t): o, r = fc(t); R_ = np.array(Matrix.Rotation(r[1], 3, 'Y')); p = np.array(o) + R_ @ [-.005, 0, .226]; agarra(A, L, 'r', p, R_ @ [-1, 0, 0], R_ @ [0, 0, -1] , un(-L.E * .85 - Z * .55 - L.F * .3), 10); A.braco('l', L(.33, .17, BA + .022), un(L.E * .9 - L.F * .4 + Z * .1), un(L.F * .85 - L.E * .15), -Z, pose='mesa', ombro=4)
    A, L = em_pe((-.02, 1.13), 180, N, mc, dict(frente=9, baixa=15, vira=lambda t: -4 - 10 * (xb(t) - xs[i0]) / .3), sorriso=[(0, .1), (T, .45)], boca=[(0, .05)], alvo=lambda t: V(xb(t), y, top - .02))
    for i in range(i0, 6):
        if ini(i) < T: Z_.jato(f'jg{i}', lambda u, t, i=i: V(xs[i] + .0005 * math.sin(t * 20), yy(xs[i]) * u + y * (1 - u), (top + .050) * (1 - u) + u * (BA + .012 + .23 * en(i)(t))), .0040, .0030, ini(i) + .08, ini(i) + 1.38)
    K.luz('frente', 'area', (-.9, 1.0, 2.0), 15, (1, .95, .88), (.15, 1.6, 1.0), .9, reflete=False)
    voo(N, [(0, (-.98, 1.46, 1.31)), (T, (-.88, 1.44, 1.30))], [(0, (.12, 1.50, 1.19)), (T, (.18, 1.50, 1.19))], [(0, 27), (T, 29)], 5, lambda t: V(xb(t), y, 1.1))
    c1 = int(2.9 * 24); E.CORTES.append(c1); K.luz('janela2', 'area', (.2, 1.96, 1.7), 3.5, (.92, .96, 1), (.05, 1.2, 1.15), .8, .3, reflete=False)
    for f in range(c1, N): k = (f - c1) / (N - c1); p = V(.10 + .07 * k, 1.965, 1.135 + .02 * k); a = V(.13 + .07 * k, 1.5, 1.095 + .02 * k); E.cam(f, p, a, 19, .37, 7)
