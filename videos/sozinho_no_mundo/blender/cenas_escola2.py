"""A Diretora inspeciona o corredor (h3), a CAIXA-D'ÁGUA por dentro (g5, g6) e a escada do telhado (f8)"""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, cidade3d as C, escola as ES, cozinha as Z_, bichos as B
from cenas_cidade import voo, qs, chave
from cenas_mercado import caras, suave
from cenas_escola import garoto, fecha_
from cenas_onca import Lanterna
from cenas_cozinha import agarra
from poses import *
D = bpy.data; V = lambda *a: Vector(a); np3 = lambda v: np.asarray(v, float)
@E.cena('h3', qs('h3'))
def h3(cache):
    """altura da galinha: ela anda pelo corredor, para em cada porta aberta, entra com a cabeça, segue; no fim encara quem chegou tarde"""
    N = qs('h3'); T = N / 24; X = ES.escola('dia', salas=(3, 5, 6)); s = X['s']; s.frame_start, s.frame_end = 0, N - 1; w = 30 / 9; P3, P5, P6 = [-15 + w * (v + .5) for v in (3, 5, 6)]; y = 28.55
    s['expo'] = .5; pts = [(P3 - 2.4, y), (P3 - .05, y + .15), (P3 + .9, y + .05), (P5 - .1, y + .15), (P5 + 1.0, y), (P6 + .1, y + .15), (P6 + 1.7, y - .2)]; g = B.Galinha(pts, [(0, 0)]); tr = g.trilho; em = lambda x: float(np.interp(x, tr.P[:, 0], tr.S)); a, b, c, fim = em(P3), em(P5), em(P6), tr.total
    tr.andado = [(0, 0), (2.4, a), (3.7, a), (6.4, b), (7.5, b), (8.9, c), (9.7, c), (10.7, fim), (T, fim)]
    g.K.update(vira=[(2.3, 0), (2.5, 62), (3.0, 62), (3.1, 40), (3.5, 40), (3.65, 0), (6.35, 0), (6.5, 62), (7.2, 62), (7.35, 0), (8.85, 0), (9.0, 60), (9.5, 60), (9.65, 0), (10.8, 0), (10.95, -70), (T, -70)], olha=[(0, -6), (2.5, -10), (2.8, 6), (3.5, -8)], inclina=[(6.6, 0), (6.7, 26), (7.1, 26), (7.2, 0), (11.2, 0), (11.3, -22)], corpo=[(0, -7)], asas=[(10.9, 0), (11.05, .45), (11.35, 0)])
    pos = lambda t: V(*tr.em(tr.d(t))[0], 0); su = lambda t: sum((pos(max(0, t + d)) for d in (-.5, -.25, 0, .25, .5)), V(0, 0, 0)) / 5; c1 = int(7.35 * 24); E.CORTES.append(c1)
    for f in range(N):
        t = f / 24; p = su(t)
        if f < c1: k = f / c1; ca, al, l = p + V(-1.28 + .25 * k, -.62 + .20 * k, .30), p + V(.55, .30, .33), 25
        else: k = (f - c1) / (N - c1); ca, al, l = V(P6 + 3.2 - .35 * k, y - .75, .27), p + V(.1, .05, .24), 34
        E.cam(f, ca, al, l, (pos(t) + V(0, 0, .2) - ca).length, 5)
# ------------------------------------------------------------- caixa-d'água por dentro
RC, HC, BO = 1.30, 1.55, .46                                                     # raio, altura do teto e raio da boca
def caixa_dagua(s, sujo=0):
    """o piso de dentro é z = 0; a boca aberta fica no meio do teto"""
    az = q.mat('cx_dentro', (92, 156, 206), .42, tex=None) if False else K.cor('cx_dentro', (104, 164, 208), .45); q.torno('cx', [(0, 0), (1.10, 0), (1.16, .03), (RC, 1.30), (RC, 1.38), (BO + .06, HC - .02), (BO, HC), (BO, HC + .05), (BO + .05, HC + .06)], az, 72)
    [q.torno('cx_anel', [(1.165 + (RC - 1.165) * z / 1.3 - .001, z - .012), (1.165 + (RC - 1.165) * z / 1.3 - .014, z), (1.165 + (RC - 1.165) * z / 1.3 - .001, z + .012)], az, 72) for z in (.33, .66, .99)]; br = K.cor('cano', (206, 200, 186), .4); q.tubo('ladrao', [(RC - .02, .1, 1.22), (RC - .12, .1, 1.22), (RC - .12, .1, 1.14)], .028, br); q.torno('ralo', [(0, .004), (.045, .004), (.05, 0)], K.cor('ralo_', (60, 66, 72), .5), 24, (.62, -.40, .002))
    ma = K.cor('marca_d', (176, 190, 186), .7)
    for z in (1.12, .78, .60, .40): r = 1.165 + (RC - 1.165) * z / 1.3; q.torno('marca', [(r - .0012, z - .004), (r - .0022, z), (r - .0012, z + .004)], ma, 72)
def balde(N, f, corda=lambda t: None):
    """balde de alça pendurado numa corda; f(t) = (posição do fundo, inclinação em graus)"""
    pl, mt = K.cor('balde_v', (196, 62, 48), .35), K.cor('alca_b', (180, 184, 188), .3, .9); v = q.vazio('balde'); P = [q.torno('balde_', [(0, .004), (.098, .004), (.104, .012), (.135, .235), (.144, .238), (.144, .246), (.131, .246), (.100, .016), (0, .014)], pl, 48), q.tubo('balde_a', [(.140 * math.cos(a), 0, .235 + .15 * math.sin(a)) for a in np.linspace(0, math.pi, 15)], .0035, mt)]
    for o in P: o.parent = v
    v.rotation_mode = 'XYZ'
    for fr in range(N): p, g = f(fr / 24); v.location = p; v.rotation_euler = (0, math.radians(g), .3); v.keyframe_insert('location', frame=fr); v.keyframe_insert('rotation_euler', frame=fr)
    K.linear(v); return v
def corda(N, f, mao, folga=lambda t: 0):
    """corda viva da alça até a mão, com barriga quando afrouxa"""
    n, sg = 26, 8; m = K.cor('corda_', (196, 172, 120), .85); me = D.meshes.new('corda'); F = [(i * sg + k, i * sg + (k + 1) % sg, (i + 1) * sg + (k + 1) % sg, (i + 1) * sg + k) for i in range(n - 1) for k in range(sg)]; me.from_pydata([(0, 0, 0)] * (n * sg), [], F); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(F)); o = q.obj('corda', me); o['viva'] = 1
    def q_(fr):
        t = fr / 24; p, g = f(t); g = math.radians(g); a = np3(p) + np.array([math.sin(g), 0, math.cos(g)]) * .385; b = np3(mao(t)); u = np.linspace(0, 1, n)[:, None]; P = a + (b - a) * u; P[:, 0] += (.16 * folga(t) * np.sin(u[:, 0] * np.pi) ** 1.0); P[:, 1] += .10 * folga(t) * np.sin(u[:, 0] * 2 * np.pi); an = np.arange(sg) * 2 * np.pi / sg
        o.data.vertices.foreach_set('co', (P[:, None] + np.stack([np.cos(an), np.sin(an), 0 * an], -1)[None] * .0052).astype('f4').ravel()); o.data.update()
    K.por_quadro(q_); return o
def agua_cx(N, nivel, ondas):
    """corpo de água fechado (entorta a luz de verdade); nivel(t) e ondas = [(t, x, y, força)]"""
    sg, an = 96, 44; A = np.linspace(0, 2 * np.pi, sg, endpoint=False); rr = np.linspace(0, 1, an); m = Z_.cristal('cx', 133, (196, 230, 240)); top = [(0, 0)] + [(r * math.cos(a), r * math.sin(a)) for r in rr[1:] for a in A]; T_ = np.array(top); nt = len(T_); F = [(0, 1 + k, 1 + (k + 1) % sg) for k in range(sg)] + [(1 + (j - 1) * sg + k, 1 + j * sg + k, 1 + j * sg + (k + 1) % sg, 1 + (j - 1) * sg + (k + 1) % sg) for j in range(1, an - 1) for k in range(sg)]; bo = 1 + (an - 2) * sg
    F += [(bo + k, nt + k, nt + (k + 1) % sg, bo + (k + 1) % sg) for k in range(sg)] + [tuple(nt + k for k in range(sg))[::-1]]; me = D.meshes.new('agua_cx'); me.from_pydata([(0, 0, 0)] * (nt + sg), [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(m); o = q.obj('agua_cx', me); o['viva'] = 1
    def q_(fr):
        t = fr / 24; h = nivel(t); R = min(1.29, 1.165 + (RC - 1.165) * h / 1.3) - .004; P = T_ * R; z = h + .0022 * np.sin(P[:, 0] * 7 + t * 1.7) + .0018 * np.sin(P[:, 1] * 9 - t * 1.3)
        for t0, x, y, k in ondas:
            u = t - t0
            if 0 < u < 4: d = np.hypot(P[:, 0] - x, P[:, 1] - y); z = z + k * np.exp(-1.0 * u) * np.sin(2 * np.pi * (d - .55 * u) / .16) * np.clip((.55 * u + .05 - d) / .12, 0, 1) * np.exp(-d * 1.2)
        b = np.stack([np.cos(A) * 1.16, np.sin(A) * 1.16, 0 * A + .004], 1); o.data.vertices.foreach_set('co', np.concatenate([np.c_[P, z], b]).astype('f4').ravel()); o.data.update()
    K.por_quadro(q_); return o
def tanque(N, dentro=True):
    s = K.novo(.06, ceu='kloofendal_48d_partly_cloudy_puresky', forca=2.6, cor=(.92, .97, 1), sol=5, sol_cor=(1, .95, .86), sol_dir=(-.22, .30, -1)); s.frame_start, s.frame_end = 0, N - 1; caixa_dagua(s); K.luz('parede_clara', 'area', (0, 0, HC - .06), 24, (.86, .95, 1), (0, 0, 0), 1.6, reflete=False); return s
def debruca(N, mao, alvo, sorriso=None):
    """o menino do lado de fora da boca, debruçado: aparecem a cabeça, os ombros e as mãos na corda"""
    A, L = garoto((.0, .80), 0)
    def pose(A, t):
        r = corpo(A, L, t, HC + .12, frente=56, baixa=58, ritmo=3.2); h = np3(mao(t)); pux = h[2]
        agarra(A, L, 'r', h - Z * .03, Z, L.F * .45 + L.E * .9, un(-L.E * .9 - Z * .2), 5); A.braco('l', L(.42, .17, HC + .085), un(L.E * .9 - L.F * .3), un(L.F * .9 - L.E * .35), -Z, pose='mesa', ombro=4)
        for l, e in LADOS: A.perna(l, L(-.62, e * .10, HC + .16), un(-Z - L.F * .2), un(-L.F - Z * .1))
    K.luz('cara', 'area', (.05, -.25, HC + .02), 7, (.80, .92, 1), (0, .35, HC + .5), .35, reflete=False)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); [A.olhar(f, V(*alvo(f / 24))) for f in range(0, N, 4)]; caras(A, boca=[(0, .06)], sorriso=[(0, .1)]); fecha_(A, N, 4); return A, L
@E.cena('g5', qs('g5'))
def g5(cache):
    """de dentro, olhando para cima: DIA 9, DIA 15, DIA 21; o balde desce, enche e sobe, e a água vai baixando"""
    N = qs('g5'); T = N / 24; s = tanque(N); c1, c2 = int(5.1 * 24), int(10.3 * 24); E.CORTES.extend([c1, c2]); NI = (1.16, .66, .20); q_ = lambda t: 0 if t < c1 / 24 else 1 if t < c2 / 24 else 2; ini = (0, c1 / 24, c2 / 24)
    def pb(t):
        i = q_(t); u = t - ini[i] + (.3, .5, .5)[i]; h = NI[i]; fundo = max(.012, h - .20); topo = HC + .12; d = float(chave([(0, topo), (1.5, h + .02), (1.75, h - .02), (2.25, fundo), (2.9, fundo + .02), (4.6, topo + .1), (6, topo + .3)], u)); g = float(chave([(0, 4), (1.5, 0), (1.9, 38), (2.4, 20), (3.0, 0)], u)) + 3 * math.sin(u * 3.1) * math.exp(-u * .2); return (.02 + .015 * math.sin(u * 2.3), -.02 + .012 * math.cos(u * 1.9), d), g
    mao = lambda t: (0, -.03, max(HC + .28, pb(t)[0][2] + .42) + .02 * math.sin(t * 5)); fo = lambda t: float(chave([(1.6, 0), (2.0, .5), (2.7, .4), (3.0, 0)], t - ini[q_(t)] + (.3, .5, .5)[q_(t)]))
    balde(N, pb); corda(N, pb, mao, fo); nv = lambda t: NI[q_(t)] - .012 * float(chave([(2.8, 0), (3.6, 1)], t - ini[q_(t)] + (.3, .5, .5)[q_(t)])); O_ = [(ini[i] + a - (.3, .5, .5)[i], .02, 0, k) for i in range(3) for a, k in ((1.5, .012), (2.0, .010), (3.25, .012), (3.7, .006), (4.1, .005))]; agua_cx(N, nv, O_); debruca(N, mao, lambda t: V(*pb(t)[0]))
    for f in range(N):
        i = 0 if f < c1 else 1 if f < c2 else 2; k = (f - (0, c1, c2)[i]) / ((c1, c2 - c1, N - c2)[i]); g = math.radians(200 + 24 * i + 7 * k); z = (.34, .30, .26)[i]; r = (.62, .80, .98)[i]; p = V(r * math.cos(g), r * math.sin(g), z); E.cam(f, p, V(0, 0, (1.55, 1.30, 1.02)[i]), (15, 15.5, 16)[i], 1.2, 16)
@E.cena('g6', qs('g6'))
def g6(cache):
    """DIA 21: o balde bate no fundo seco e tomba"""
    N = qs('g6'); s = tanque(N); b = 1.35; K.luz('balde_l', 'area', (-.6, -.2, 1.2), 9, (1, .95, .88), (0, 0, .15), .4, reflete=False)
    def pb(t):
        z = float(np.interp(t, [0, b, b + .07, b + .16, b + .26, 9], [1.15, .004, .040, .004, .004, .004])); g = 5 * math.sin(t * 3.1) * (t < b) + float(chave([(b, 0), (b + .10, 13), (b + .24, 3), (b + .40, 8), (b + .62, 0)], t)) * (t >= b); return (.02, -.02, z + .10 * math.sin(math.radians(abs(g))) * (t >= b)), g
    mao = lambda t: (0, -.03, max(HC + .28, pb(t)[0][2] + .42) - .06 * float(chave([(b, 0), (b + .3, 1)], t))); balde(N, pb); corda(N, pb, mao, suave([(b, 0), (b + .5, 1.2)])); m = Z_.cristal('resto', 133, (206, 230, 236)); Z_.poca('resto1', (.34, -.18), .13, (150, 190, 210), .004, 3) if False else None; debruca(N, mao, lambda t: V(0, 0, 0))
    voo(N, [(0, (-.78, -.62, .34)), (b, (-.70, -.56, .22)), (N / 24, (-.62, -.50, .20))], [(0, (.02, 0, .62)), (b, (.02, 0, .16)), (b + .8, (.02, 0, .16)), (N / 24, (.02, .02, .22))], [(0, 24), (N / 24, 26)], 4, lambda t: V(0, 0, .15))
# ------------------------------------------------------------- escada do telhado
ND, PI, SU = 15, .28, .168
def escadaria():
    s = K.novo(.10, ceu='kloofendal_misty_morning_puresky', forca=.05, cor=(.4, .6, 1)); T = ES.T; pr, ba, dg, fr, fe = q.mat('par_esc', rug=.9, tex=C.tinge('painted_plaster_wall', (222, 208, 172), 'par_bib'), escala=2.4, spec=.3), K.cor('barra_esc', (52, 104, 160), .55), K.tx('painted_concrete_02', 1.4, rug=.8), K.cor('friso_e', (206, 172, 70), .7), K.cor('corr_e', (52, 100, 150), .4); L_, H_ = ND * PI, ND * SU; W = .78
    for i in range(ND): q.caixa('deg', (0, (i + .5) * PI, (i + 1) * SU - .12), (2 * W, PI + .02, .24), dg, bisel=.005); q.caixa('friso', (0, i * PI + .016, (i + 1) * SU + .0012), (2 * W - .06, .03, .004), fr)
    q.caixa('chao_b', (0, -1.6, -.05), (2 * W, 3.2, .1), dg, bisel=0); q.caixa('pat', (0, L_ + .75, H_ - .06), (2 * W, 1.5, .12), dg, bisel=0)
    for e in (-1, 1):
        q.caixa('par', (e * (W + .06), 1.7, 2.6), (.12, 10, 5.6), pr, bisel=0); me = D.meshes.new('barra'); x = e * (W - .003); me.from_pydata([(x, -3.2, 0), (x, 0, 0), (x, L_, H_), (x, L_ + 1.5, H_), (x, L_ + 1.5, H_ + 1), (x, L_, H_ + 1), (x, 0, 1), (x, -3.2, 1)], [], [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)]); me.materials.append(ba); q.obj('barra', me)
        P = [(e * (W - .07), -.25, .86), (e * (W - .07), L_, H_ + .86), (e * (W - .07), L_ + .4, H_ + .86)]; q.tubo('corrimao', P, .020, fe); [q.tubo('corr_s', [(e * (W - .07), y, y / PI * SU + .86), (e * W, y, y / PI * SU + .80)], .009, fe) for y in (.3, 1.6, 2.9, 4.0)]
    y1 = L_ + 1.5; [q.caixa('par_f', c, t, pr, bisel=0) for c, t in (((-.62, y1 + .06, H_ + 1.3), (.34, .12, 2.6)), ((.62, y1 + .06, H_ + 1.3), (.34, .12, 2.6)), ((0, y1 + .06, H_ + 2.38), (.92, .12, .46)))]; q.caixa('teto', (0, y1 - 1.0, H_ + 2.6), (2 * W, 2.4, .1), pr, bisel=0); q.caixa('bat', (-.44, y1, H_ + 1.06), (.05, .16, 2.1), fe); q.caixa('bat', (.44, y1, H_ + 1.06), (.05, .16, 2.1), fe); q.caixa('bat', (0, y1, H_ + 2.13), (.92, .16, .05), fe); q.caixa('folha', (.42, y1 + .50, H_ + 1.05), (.045, .86, 2.08), K.cor('porta_e', (92, 134, 172), .55))
    q.caixa('luz_noite', (0, y1 + 2.6, H_ + 1.4), (4, .02, 4), q.emissor('luz_noite', (40, 78, 150), 1.1), bisel=0); K.luz('azul', 'area', (0, y1 + .3, H_ + 1.4), 120, (.36, .58, 1), (0, 1.4, 1.2), .9, 2.0, reflete=False); return s, L_, H_
@E.cena('f8', qs('f8'))
def f8(cache):
    """sentado, de costas para a porta de luz azul, um degrau de cada vez; a cadeira ficou lá embaixo"""
    N = qs('f8'); T = N / 24; s, L_, H_ = escadaria(); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = 1.0; from veiculos import pega; P = pega('cad_corpo', 'cad_roda_e', 'cad_roda_d'); Mc = Matrix.Translation((.36, -1.25, 0)) @ Matrix.Rotation(math.radians(155), 4, 'Z')
    for o in P.values(): o.matrix_world = Mc @ Matrix.Translation(Vector(o['piv']))
    A, L = garoto((0, 0), 0); per, i0 = .98, 4
    def fase(t): n = math.floor(t / per); u = t / per - n; return i0 + n, u
    def pose(A, t):
        n, u = fase(t); s1 = float(chave([(.14, 0), (.52, 1)], u)); arc = math.sin(math.pi * s1); i = n + s1; y, z = i * PI + .15, (i + 1) * SU; inc = float(chave([(0, 0), (.14, 1), (.45, 1), (.60, 0)], u)); r = corpo(A, L, t, z + .128 + .055 * arc, frente=6 + 13 * inc, baixa=14 + 8 * inc, desloca=(-y, 0), vira=10 * math.sin(t * 1.3), resp=1.7, ritmo=2.0, lado=3 * math.sin(t * math.pi / per))
        for l, e in LADOS:
            d = .55 if l == 'l' else .70; k = float(chave([(d, 0), (d + .22, 1)], u)); j = n - 2 + k; A.perna(l, np.array([e * .12, j * PI + .10, (j + 1) * SU + .057 + .05 * math.sin(math.pi * k)]), un(Z + L.F * .2 + L.E * e * .12), L.F + L.E * e * .15)
        k = float(chave([(.78, 0), (.99, 1)], u)); j = n + 1 + k; A.braco('l', np.array([.31, j * PI + .10, (j + 1) * SU + .070 + .05 * math.sin(math.pi * k)]), un(L.E * .8 - L.F * .8), un(L.F * .5 + L.E * .75 - Z * .1), -Z, pose='mesa', ombro=4 + 7 * inc); lz.pega(A, L, t, cot=.55, sobe=.35)
    def cl(t): n, u = fase(t); i = n + float(chave([(.14, 0), (.52, 1)], u)); return V(-.27 + .01 * math.sin(t * 2), i * PI + .15 - .40, (i + 1) * SU + .37 + .02 * math.sin(t * 6.4))
    lz = Lanterna(N, cl, lambda t: cl(t) + V(.80 + .10 * math.sin(t * 1.1), -1.15, -1.15), energia=300, cone=50); A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(0, -1, .4)); caras(A, boca=[(0, .1), (1, .22), (2, .08), (3, .24), (4, .1), (5, .25), (T, .1)], sobe=[(0, .3)], franze=[(0, .3)]) if False else caras(A, boca=[(0, .1), (1, .22), (2, .08), (3, .24), (4, .1), (5, .25), (T, .1)], sobe=[(0, .3)]); fecha_(A, N, 5)
    K.luz('rosto', 'area', (-.30, -.9, 1.9), 15, (1, .88, .72), (0, 2.2, 1.6), .7, reflete=False)
    voo(N, [(0, (-.42, -1.30, .92)), (T, (-.34, -.70, 1.12))], [(0, (.04, 1.7, 1.18)), (T, (.02, 2.9, 1.95))], [(0, 31), (T, 38)], 4, lambda t: V(0, (fase(t)[0]) * PI, (fase(t)[0] + 1) * SU + .6))
