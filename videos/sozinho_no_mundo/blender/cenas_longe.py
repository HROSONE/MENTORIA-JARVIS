"""lugares longe do menino: a avenida vista do alto (a10), a onça na câmera do mato (i4b), a usina de Angra (j5a, j5b, j5c) e os sinais de luz na montanha (l5, l6)"""
import bpy, math, numpy as np, random
from mathutils import Vector
import estudio as E, quarto as q, cenarios as K, cidade3d as C, atuar, bichos as B
from poses import *
from cenas_cidade import qs, chave, voo, avenida
from cenas_mercado import suave
from cenas_hospital import Lugar
from cenas_onca import Lanterna
from cenas_explica import grade, malha, disco
D = bpy.data; V = lambda *a: Vector(a); un = atuar.un; curva = atuar.curva
def onda(x, y, sem=1, n=5):
    """ruído suave para o relevo, entre -1 e 1"""
    r = np.random.default_rng(sem); t = 0
    for k in range(n):
        for _ in range(4): a = r.uniform(0, 6.28); t = t + np.sin((x * math.cos(a) + y * math.sin(a)) * 2 ** k + r.uniform(0, 6.28)) * .5 ** (k * 1.05) / 4
    return t
def relevo(nome, x0, x1, y0, y1, n, alt, m):
    X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, n), indexing='ij'); o = grade(nome, np.stack([X, Y, alt(X, Y)], 2), m); uv = o.data.uv_layers[0].data; XY = np.stack([X, Y], 2).reshape(-1, 2); [setattr(uv[l.index], 'uv', tuple(XY[l.vertex_index])) for l in o.data.loops]; return o   # UV em metros
def arvores(P, r, esc=(.7, 1.2), longe=True):
    C.carrega_rua(); [C.copia('arvore_longe' if longe else 'arvore', p, r.uniform(0, 360), r.uniform(*esc)) for p in P]
@E.cena('a10', qs('a10'))
def a10(cache):
    """a câmera sobe da avenida vazia: a cidade inteira parada (o título entra na edição)"""
    N = qs('a10'); T = N / 24; s, M, _ = avenida('dia', perto=-20, raio=30); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .45; voo(N, [(0, (.8, -52, 7)), (T, (0, -74, 27))], [(0, (0, 10, 5)), (T, (0, 30, 5))], [(0, 24), (T, 24)], 11, lambda t: V(0, 0, 4))
@E.cena('i4b', 108)
def i4b(cache):
    """câmera presa no tronco, à noite: a onça-parda passa, olha e some no mato (o preto e branco entra na edição)"""
    N = 108; T = N / 24; s = K.novo(.12, neblina=.012, cor_neblina=(.03, .04, .05), ceu='qwantani_night_puresky', forca=.5); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .75; r = np.random.default_rng(6); te = K.tx('forest_leaves_03', 2.2, 'folhas_ch', .9) if 'forest_leaves_03' in TEX else K.cor('terra', (70, 56, 40), .95); alt = lambda x, y: .10 * onda(x * .7, y * .7, 3) + .10 * np.clip(y - 1.6, 0, 9) ** 1.2 * .6; relevo('mato_ch', -14, 14, -5, 16, 120, alt, te); C.materiais() if False else None; F = C.Malha(); M = {}
    M['mato1'] = K.cor('mato1', (62, 92, 34), .75); M['mato2'] = K.cor('mato2', (110, 112, 58), .8); P = np.stack([r.uniform(-9, 9, 900), r.uniform(-1.4, 11, 900), np.zeros(900)], 1); P = P[(np.abs(P[:, 1] - .9) > .75) | (r.random(900) < .10)]; P[:, 2] = alt(P[:, 0], P[:, 1]); C.capim(F, P, r, (.10, .42), 12); F.cria('capim', M); ca = K.tx('bark_willow', .8, 'casca', .9) if 'bark_willow' in TEX else K.cor('casca', (74, 60, 46), .95)
    for x, y, R0 in ((-2.9, 2.6, .17), (2.2, 3.1, .22), (.3, 4.6, .15), (-5.2, 4.2, .24), (4.9, 5.0, .20), (-1.4, 6.4, .2), (3.4, 7.4, .22), (6.8, 3.4, .16), (-3.6, 8, .25), (1.4, 9, .2), (-7.5, 6.8, .2)): z = float(alt(np.array(x), np.array(y))); q.torno('tronco', [(R0 * 1.55, -.1), (R0 * 1.15, .16), (R0, .5), (R0 * .93, 2.4), (R0 * .82, 6)], ca, 20, (x, y, z), (r.normal(0, .04), r.normal(0, .04), 0))
    arvores([(-4.6, 9.5, .6), (3.2, 10.5, .7), (8.5, 9, .6), (-9.5, 8, .5)], r, (.8, 1.1)); g = B.Onca([(4.6, 1.0), (1.2, .85), (-.2, .9), (-2.4, 1.0), (-5.5, 1.6)], [(0, .9), (1.75, 3.75), (2.2, 4.1), (2.9, 4.12), (3.5, 5.0), (T, 7.6)]); g.K.update(cabeca=[(0, 14), (1.8, 10), (2.2, 4), (2.9, 4), (3.5, 12)], vira=[(1.6, 0), (2.15, 66), (2.9, 62), (3.4, 0)], orelha=[(2.8, .1), (3.1, .8), (T, .6)], chicote=[(0, .2), (3, .7)], abaixa=[(2.7, .01), (3.2, .07), (T, .06)]); K.luz('infra', 'area', (.25, -3.3, 1.0), 170, (.95, .98, 1), (0, 1.4, .5), .16, reflete=False); K.luz('ceu_m', 'area', (-3, 6, 6), 160, (.6, .75, 1), (0, 1, 0), 3, reflete=False)
    for f in range(N): E.cam(f, V(.05, -3.4, .82), V(0, 1.0, .50), 26, 4.3, 11)
def usina(hora):
    """Angra 1 (cilindro de aço) e Angra 2 (cúpula branca), entre o morro e o mar"""
    f = dict(tarde=('qwantani_dusk_2_puresky', 1.5, 3.0, (1, .80, .60), (.75, .45, -.36), (.34, .40, .50), .85), noite=('vialactea', .8, 1.3, (.55, .70, 1), (-.45, .55, -.6), (.020, .034, .060), 1.3))[hora]; s = K.novo(1.4, neblina=.0009, cor_neblina=f[5], ceu=f[0], forca=f[1], sol=f[2], sol_cor=f[3], sol_dir=f[4]); s['expo'] = f[6]; br = K.cor('conc_u', (214, 214, 208), .7); cz = K.cor('conc_c', (150, 154, 158), .75); az = K.cor('faixa_u', (70, 140, 190), .5); te = K.cor('patio_u', (128, 126, 118), .95); mt = K.cor('mata_u', (38, 66, 34), .95); ar = K.cor('areia_u', (206, 188, 150), .95)
    mar = K.cor('mar_u', (10, 36, 48), .12, spec=.7); r = np.random.default_rng(8); X, Y = np.meshgrid(np.linspace(-260, 260, 220), np.linspace(-240, -24, 220), indexing='ij'); grade('mar', np.stack([X, Y, .28 * onda(X * .16, Y * .30, 5, 6)], 2), mar); alt = lambda x, y: np.clip((y - 34) / 90, 0, 1) ** .8 * (74 + 34 * onda(x * .022, y * .022, 11)) + np.clip((np.abs(x) - 78) / 60, 0, 1) ** .9 * (36 + 16 * onda(x * .03, y * .03, 12)) + 1.6; relevo('morro', -260, 260, -26, 210, 200, lambda x, y: np.where((np.abs(x) < 76) & (y < 34), 2.2, alt(x, y) + .9 * onda(x * .5, y * .5, 13, 3)), mt); q.caixa('patio', (0, 3, 1.6), (150, 62, 2.4), te, bisel=0); q.caixa('praia', (0, -29, .3), (150, 6, 1.6), ar, bisel=.4)
    PA = []                                                                           # copas da mata: bolas achatadas
    for _ in range(1500):
        x, y = r.uniform(-170, 170), r.uniform(-10, 130)
        if abs(x) < 80 and y < 37: continue
        PA.append((x, y, float(alt(np.array(x), np.array(y)))))
    vd = [K.cor(f'copa{i}', c, .95) for i, c in enumerate(((44, 78, 38), (60, 96, 44), (34, 62, 34)))]
    for i, (x, y, z) in enumerate(PA): R0 = r.uniform(2.0, 4.2); q.torno('copa', [(0, R0 * 1.25), (R0 * .55, R0 * 1.08), (R0 * .95, R0 * .55), (R0 * .85, .1), (R0 * .3, -.6)], vd[i % 3], 8, (x, y, z - .4))
    Z0 = 2.8; q.torno('angra2', [(0, 60 * .72), (8, 41.6), (15, 37.4), (20, 30.4), (22.4, 21), (22.4, 0)], br, 96, (26, 6, Z0)); q.torno('faixa', [(22.5, 21.6), (22.62, 21.4), (22.62, 20.2), (22.5, 20)], az, 96, (26, 6, Z0)); q.torno('angra1', [(0, 40), (7, 38.6), (12, 34.6), (14, 30), (14, 0)], cz, 72, (-32, 8, Z0)); [q.caixa('predio', p, t, m, bisel=.25) for p, t, m in (((-4, 6, Z0 + 11), (18, 26, 22), br), ((54, 2, Z0 + 8), (13, 34, 16), cz), ((-52, 2, Z0 + 7), (15, 30, 14), br), ((26, -17, Z0 + 4.5), (30, 8, 9), br), ((-28, -13, Z0 + 5), (24, 9, 10), cz), ((62, -16, Z0 + 3), (18, 8, 6), br))]; q.torno('chamine', [(0, 58), (1.7, 58), (2.4, 0)], br, 36, (2, 20, Z0)); [q.torno('anel_ch', [(1.95, h), (2.15, h), (2.15, h + 3), (1.95, h + 3)], K.cor('verm_u', (180, 44, 36), .6), 36, (2, 20, Z0)) for h in (45, 52)]
    jan = K.quadro('tela_janelas', 1, 1, K.tela('tela_mjan', None, 5.0, (255, 214, 150)), (0, 0, -20)); J = [jan]
    if True:
        P, F_ = [], []
        for cx, y, z0, n, m_, w, dz in ((-4, -7.05, Z0 + 4, 5, 5, 3.2, 3.6), (26, -21.05, Z0 + 3, 9, 2, 3.1, 3.2), (-28, -17.55, Z0 + 3, 7, 2, 3.2, 3.6), (54, -15.05, Z0 + 3, 4, 3, 3, 4), (-52, -13.05, Z0 + 3, 4, 3, 3.4, 3.6), (62, -20.05, Z0 + 3, 5, 1, 3.2, 3)):
            for i in range(n):
                for j in range(m_):
                    if r.random() < .22: continue
                    x, z = cx + (i - (n - 1) / 2) * w, z0 + j * dz; k = len(P); P += [(x - .8, y, z - .6), (x + .8, y, z - .6), (x + .8, y, z + .6), (x - .8, y, z + .6)]; F_.append((k, k + 1, k + 2, k + 3))
        me = D.meshes.new('tela_janelas'); me.from_pydata(P, [], F_); me.materials.append(jan.data.materials[0]); jan.data = me; jan.location = (0, 0, 0)
    p_ = q.torno('luz_topo', [(0, .9), (.8, .4), (.8, 0), (0, 0)], q.emissor('luz_topo_m', (255, 40, 24), 9), 16, (2, 20, Z0 + 58)); return s, J
@E.cena('j5a', 94)
def j5a(cache):
    """fim de tarde visto do mar: o apagão chega e as janelas da usina apagam"""
    N = 94; T = N / 24; s, J = usina('tarde'); s.frame_start, s.frame_end = 0, N - 1; K.liga(J[0], [(0, 1), (40, 1), (41, .2), (44, .9), (47, .1), (50, .5), (53, 0), (N, 0)]); fl = [K.luz(f'holof{i}', 'spot' if False else 'area', (x, -44, 5), 9000, (1, .82, .56), (x * .8, 6, 24), 3, reflete=False) for i, x in enumerate((-30, 24))]; [K.energia(l, [(0, 9000), (40, 9000), (41, 1500), (44, 8000), (47, 400), (50, 3000), (53, 0), (N, 0)]) for l in fl]; voo(N, [(0, (-46, -150, 9)), (T, (-26, -128, 11))], [(0, (0, 0, 20)), (T, (4, 0, 21))], 34, 11)
@E.cena('j5c', 129)
def j5c(cache):
    """noite: a usina parada, só a luz vermelha no alto; a câmera se afasta"""
    N = 129; T = N / 24; s, J = usina('noite'); K.liga(J[0], [(0, 0)]); s.frame_start, s.frame_end = 0, N - 1; voo(N, [(0, (30, -112, 14)), (T, (52, -176, 30))], [(0, (6, 0, 22)), (T, (2, 0, 22))], 34, 11)
@E.cena('j5b', 223)
def j5b(cache):
    """o reator em corte: as barras descem, o núcleo esfria aos poucos e a água continua passando"""
    from cenas_explica import estudio
    T0 = 3.9; N = 223; T = N / 24; s = estudio(N, fundo=(70, 112, 150), expo=.35, alvo=(0, 0, 1.4), luz=.8, claro=.30); co = K.cor('conc_r', (206, 208, 204), .7); ac = K.cor('aco_r', (152, 164, 176), .32, .85); ac2 = K.cor('aco_i', (92, 102, 114), .45, .6); az = K.cor('tubo_f', (54, 122, 190), .35); ve = K.cor('tubo_q', (206, 84, 56), .35)
    def meia(nome, P, m, n=56, loc=(0, 0, 0), a0=0, a1=180):
        """peça girada só na metade de trás: aberta para a câmera"""
        A_ = np.radians(np.linspace(a0, a1, n)); G = np.array([[(r * math.cos(a), r * math.sin(a), z) for a in A_] for r, z in P]) + np.array(loc); return grade(nome, G, m)
    fora = [(2.05, 0), (2.05, 1.9)] + [(2.05 * math.cos(a), 1.9 + 1.55 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 18)[1:]]; den = [(r * .935 if r > .02 else 0, (z if z < 1.9 else 1.9 + (z - 1.9) * .92)) for r, z in fora]; meia('cupula_d', den, co); meia('cupula_f', fora, co)
    F2 = [(a[0], a[1], b[0], b[1]) for a, b in zip(fora, den)]                         # espessura do concreto no corte
    for e in (1, -1): G = np.array([[(e * a, 0, z), (e * c, 0, d)] for a, z, c, d in F2]); grade('corte', G if e > 0 else G[:, ::-1], K.cor('corte_c', (176, 180, 178), .8))
    q.caixa('piso_r', (0, .6, .03), (4.1, 3.0, .06), K.cor('piso_rm', (120, 126, 130), .8), bisel=.01); V0 = (-.55, .55); VA = [(0, .28), (.22, .31), (.36, .44), (.40, .62), (.40, 1.62), (.44, 1.64), (.44, 1.74), (.40, 1.76), (.34, 1.92), (.18, 2.03), (0, 2.06)]; meia('vaso', VA, ac, 48, (*V0, 0)); meia('vaso_i', [(r * .88, .30 + (z - .30) * .965) for r, z in VA], ac2, 48, (*V0, .01)); BAR = []; nuc = K.tela('tela_nuc', None, 4.2, (96, 190, 255)); NU = []
    for i in range(6):
        for j in range(3):
            x = V0[0] - .25 + .10 * i; y = V0[1] + .04 + .10 * j
            if math.hypot(x - V0[0], y - V0[1]) > .33: continue
            o = q.caixa('tela_nuc', (x, y, .92), (.058, .058, .74), nuc, bisel=0); NU.append(o)
            if (i + j) % 1 == 0 and i < 5: b = q.vazio('barra', (0, 0, 0)); q.PAI[0] = b; q.caixa('barra_c', (x + .05, y - .03, 1.02), (.022, .022, .86), K.cor('barra_m', (232, 190, 70), .35, .5), bisel=.002); q.PAI[0] = None; BAR.append(b)
    for (x, y), h, R0 in ((V0, .34, .20), ((.95, .62), .56, .17), ((.35, .16), .24, .13)): q.torno('saia', [(R0 * 1.35, .06), (R0 * 1.35, .10), (R0, .14), (R0, h)], K.cor('saia_m', (120, 130, 140), .5, .4), 36, (x, y, 0))
    ba = q.vazio('ponte_b', (0, 0, 0)); q.PAI[0] = ba; q.caixa('ponte', (V0[0], V0[1] + .10, 1.47), (.56, .30, .03), ac, bisel=.004); q.PAI[0] = None; cai = lambda t: float(curva(t, [(.80, .52), (1.22, .0), (1.32, .025), (1.42, 0)]))
    for f in range(N):
        z = cai(f / 24)
        for b in BAR + [ba]: b.location = (0, 0, z); b.keyframe_insert('location', frame=f)
    [K.liga(o, [(0, 1), (int(.9 * 24), 1), (int(1.5 * 24), .30), (int(4 * 24), .16), (N, .10)]) for o in NU]; brn = K.luz('luz_nuc', 'area', (V0[0], V0[1] - .5, 1.0), 14, (.4, .75, 1), (V0[0], V0[1] + .3, 1.0), .4, reflete=False); K.energia(brn, [(0, 14), (21, 14), (36, 4), (N, 1.5)])
    q.torno('gerador_v', [(0, .50), (.20, .53), (.26, .62), (.26, 1.35), (.36, 1.62), (.36, 2.15), (.26, 2.32), (0, 2.38)], ac, 48, (.95, .62, 0)); q.torno('bomba', [(0, .20), (.17, .22), (.20, .34), (.20, .52), (.12, .60), (.12, .95), (0, .97)], az, 36, (.35, .16, 0)); QU = [(-.17, .50, 1.38), (.20, .42, 1.38), (.55, .42, 1.30), (.80, .44, 1.05), (.86, .50, .72)]; FR = [(.86, .44, .66), (.72, .22, .40), (.45, .16, .36), (.25, .16, .40), (.02, .30, .70), (-.17, .46, 1.18)]; vid = lambda c, n: C.verniz(K.cor(n, c, .1, spec=.8), 1, .04)
    def caminho(P, n=200): P = [np.array(p) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; L_ = np.array([.5 * (2 * Q[i] + (Q[i + 1] - Q[i - 1]) * u + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * u * u + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * u ** 3) for i in range(1, len(Q) - 2) for u in np.linspace(0, 1, 30, endpoint=False)]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L_, axis=0), axis=1))]; return L_, d
    for P_, m, cb, nb in ((QU, ve, (255, 190, 150), 'q'), (FR, az, (190, 232, 255), 'f')):  # canos com janela: contas de água correndo por cima
        L_, d = caminho(P_); q.tubo('cano_' + nb, [tuple(p) for p in L_[::6]] + [tuple(L_[-1])], .062, m, 18); n = int(d[-1] / .085); em = q.emissor('luz_agua_' + nb, cb, 1.8)
        for i in range(n):
            o = q.torno('gota_r', [(0, .021), (.015, .015), (.021, 0), (.015, -.015), (0, -.021)], em, 12); an = 0
            for f in range(N):
                t = f / 24; an += float(curva(t, [(0, .30), (.2, .05), (2.7, .02), (3.5, .36), (T, .36)])) / 24; u = (i / n * d[-1] + an) % d[-1]; p = np.array([np.interp(u, d, L_[:, a]) for a in range(3)]); o.location = (p[0], p[1] - .058, p[2]); w = min(1, u / .05, (d[-1] - u) / .05); o.scale = (max(.001, w),) * 3; o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    am = C.verniz(K.cor('ger_a', (214, 156, 34), .4), .4, .2); pr = K.cor('ger_p', (30, 32, 36), .5)
    for i, y in enumerate((.10, .95)):                                               # dois geradores a diesel do lado de fora
        x = 3.0; mo = q.vazio(f'ger{i}', (0, 0, 0)); q.PAI[0] = mo; q.caixa('g_c', (x, y, .42), (.92, .50, .52), am, bisel=.03, seg=3); q.caixa('g_b', (x, y, .10), (1.02, .54, .12), pr, bisel=.01); [q.caixa('g_v', (x - .28 + .07 * k, y - .255, .44), (.03, .012, .30), pr, bisel=0) for k in range(5)]; q.tubo('g_e', [(x + .30, y, .66), (x + .30, y, .98)], .035, pr, 12); q.PAI[0] = None; lp = K.quadro('tela_led', .16, .10, K.tela('tela_led_m%d' % i, None, 4.0, (110, 255, 140)), (x + .26, y - .262, .50)); K.liga(lp, [(0, 0), (66 + 5 * i, 0), (68 + 5 * i, 1), (N, 1)])
        for f in range(N): t = f / 24; v = .0045 * float(curva(t, [(2.75, 0), (3.0, 1.8), (3.4, 1)])); mo.location = (v * math.sin(f * 2.2 + i), v * math.sin(f * 2.9), v * .7 * math.sin(f * 2.5 + 2)); mo.keyframe_insert('location', frame=f)
    q.tubo('cabo_g', [(2.55, .10, .16), (2.2, .1, .08), (1.4, .0, .09), (.7, .05, .10), (.40, .10, .24)], .022, pr, 10); voo(N, [(0, (-.3, -4.0, 1.7)), (2.4, (-.1, -4.2, 1.65)), (3.6, (.9, -5.4, 1.7)), (5.4, (.4, -4.2, 1.5)), (T, (.1, -3.6, 1.4))], [(0, (-.45, .5, 1.25)), (2.4, (-.35, .5, 1.25)), (3.6, (.95, .4, 1.2)), (5.4, (.35, .4, 1.1)), (T, (.2, .4, 1.05))], [(0, 38), (3.6, 36), (T, 42)], 9)
def cristas(x, y, sem, n=6):
    """serra de verdade: arestas finas e vales cavados pela água, de 0 a 1"""
    t, p = 0, 1.0
    for k in range(n): v = 1 - np.abs(onda(x * 2.03 ** k, y * 2.03 ** k, sem + 7 * k, 1)) * 1.6; v = np.clip(v, 0, 1) ** 2; t = t + v * p * .52 ** k; p = np.clip(v * 1.5, 0, 1)
    return t / 1.75
def rochedo(nome, pos, w, h, sem, m):
    """pedra solta com lascas"""
    A_, B_ = np.meshgrid(np.linspace(0, 2 * np.pi, 73), np.linspace(.02, np.pi - .02, 37), indexing='ij'); X, Y, Z_ = np.sin(B_) * np.cos(A_), np.sin(B_) * np.sin(A_), np.cos(B_); r = np.random.default_rng(sem); R_ = np.ones_like(X) * 1.25
    for _ in range(16): d = r.normal(0, 1, 3); d /= np.linalg.norm(d); c = X * d[0] + Y * d[1] + Z_ * d[2]; R_ = np.minimum(R_, r.uniform(.78, 1.0) / np.maximum(c, .05))
    R_ = R_ * (1 + .035 * onda(X * 5 + Z_ * 3, Y * 5 - Z_ * 4, sem, 4)); o = grade(nome, np.stack([X * R_ * w, Y * R_ * w * .85, Z_ * R_ * h], 2), m, vira=False); o.location = pos; o.rotation_euler = (0, 0, r.uniform(0, 6)); uv = o.data.uv_layers[0].data; P_ = np.stack([A_ * w * 1.2, B_ * h * 1.4], 2).reshape(-1, 2); [setattr(uv[l.index], 'uv', tuple(P_[l.vertex_index])) for l in o.data.loops]; return o
def serra(N):
    """duas montanhas à noite, vale com neblina no meio; o pé da pessoa fica em (0, 0, 0)"""
    s = K.novo(.8, neblina=.0018, cor_neblina=(.022, .036, .066), ceu='vialactea', forca=1.5, sol=1.0, sol_cor=(.55, .70, 1), sol_dir=(.55, .35, -.62)); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = 1.5; pe = K.tx('rocky_terrain_02', 9, 'pedra_s', .9) if 'rocky_terrain_02' in TEX else K.cor('pedra_s', (92, 96, 98), .95); al = lambda x, y: -np.clip(np.hypot(x * .8, y) - 2.2, 0, 99) ** 1.12 * .42 + .30 * onda(x * .5, y * .5, 21) * np.clip(np.hypot(x, y) / 4 - .35, 0, 1.6); relevo('morro_p', -34, 34, -34, 34, 190, al, pe); az = K.tx('rocky_terrain_02', 60, 'serra_l', .95)
    for i, (dx, dy, h, w) in enumerate(((70, 130, 26, 60), (-60, 170, 34, 80), (10, 230, 46, 130))): relevo(f'serra{i}', dx - w, dx + w, dy - w, dy + w, 300, lambda x, y, dx=dx, dy=dy, h=h, w=w, i=i: (lambda k: -36 + (h + 30) * k * (.62 + .55 * cristas((x + 5 * onda(x * .05, y * .05, 60 + i, 3)) * .035, y * .035, 30 + i)))(np.clip(1 - np.hypot(x - dx + w * .10 * onda(x * .03, y * .03, 50 + i, 3), y - dy) / w, 0, 1) ** 1.05), az)
    A_ = np.linspace(0, 2 * np.pi, 181); H_ = 2 + 13 * onda(np.cos(A_) * 5, np.sin(A_) * 5, 44, 5); G = np.stack([np.stack([np.cos(A_) * R_, np.sin(A_) * R_, z], 1) for R_, z in ((330, H_ * 0 - 90), (330, H_ - 14), (345, H_ + 6), (400, H_ - 60))]); grade('anel_serra', G, K.cor('serra_f', (52, 70, 92), .95)); r = np.random.default_rng(2); [rochedo(f'pedra{int(w * 100)}', (x, y, float(al(np.array(x), np.array(y))) + h * .25), w, h, int(w * 100), pe) for x, y, w, h in ((1.9, .8, .5, .42), (-2.1, 1.4, .7, .55), (-1.6, -1.5, .35, .25), (2.8, -1.2, .6, .5), (.9, 2.2, .3, .2))]; return s
PISCA = lambda T_: (lambda t: 1.0 if any(a <= t < a + .17 for a in T_) else 0.0)
def montanhista(N, giro, Tp, alvo, mao=(.46, .20, 1.70), olha=(0, 0)):
    g = K.Gente('marido_mi', (0, 0, 0), 0, 1.76, cores={}); L = Lugar((0, 0), giro); fo = PISCA(Tp); lan = Lanterna(N, lambda t: L(mao[1], -mao[0], mao[2]), lambda t: alvo, fo, energia=500, cone=34)
    def pose(A, t): A.em_pe(t, (0, 0), giro, frente=3, cabeca=(-2, olha[0], 0)); A.solto('l', abre=10, frente=10, dobra=20, afasta=4); lan.pega(A, L, t, cot=.95, sobe=1.75, ombro=14)      # braço erguido, mão fechada em volta do cabo
    g.gravar(0, N - 1, lambda t: pose(g, t)); mc = K.cor('moch_s', (196, 88, 36), .7); print('MONT', g.P('spine_03')); return g, L, lan, fo
@E.cena('l5', qs('l5'))
def l5(cache):
    """no alto da pedra, uma pessoa pequena pisca a lanterna: seis vezes, espera, mais seis"""
    N = qs('l5'); T = N / 24; s = serra(N); Tp = [2.55 + .36 * i for i in range(6)] + [5.85 + .30 * i for i in range(6)]; g, L, lan, fo = montanhista(N, 200, Tp, (-16, 21, 1.0)); pt = K.luz('clarao', 'ponto', tuple(L(.52, -.48, 1.72)), 0, (1, .88, .66), None, raio=.05, reflete=False); K.energia(pt, [(f, 14 * fo(f / 24)) for f in range(N)]); c_ = lan.luz.matrix_world.translation; ha = K.quadro('tela_halo', .1, .1, K.tela('tela_mhalo', None, 26, (255, 236, 196)), (0, 0, 0)); ha.data = q.torno('tmp_h', [(0, 0), (.042, 0)], ha.data.materials[0], 24).data; s.frame_set(10); p_ = lan.luz.location + V(-.62, .78, 0) * .03; ha.location = p_; ha.rotation_euler = V(-.62, .78, -.05).to_track_quat('Z', 'Y').to_euler(); K.liga(ha, [(f, fo(f / 24)) for f in range(N)]); K.some(ha, [(f, fo(f / 24) > .5) for f in range(N)]); K.luz('contra_l', 'area', (4, 5, 4), 260, (.55, .72, 1), (0, 0, 1), 2, reflete=False); voo(N, [(0, (-7.5, 9.5, -.6)), (T, (-4.2, 6.6, .4))], [(0, (.6, 0, 2.2)), (T, (.2, 0, 1.6))], [(0, 28), (T, 34)], 5.6, lambda t: V(0, 0, 1.2))
@E.cena('l6', qs('l6'))
def l6(cache):
    """por cima do ombro: na outra montanha, três luzes respondem"""
    N = qs('l6'); T = N / 24; s = serra(N); g, L, lan, fo = montanhista(N, 180, [], (60, 130, 0), mao=(.50, .24, 1.66), olha=(-20, 0)); fr = PISCA([1.55, 1.95, 2.35, 4.75, 5.1, 5.45]); o_ = D.objects['serra0']; bpy.context.view_layer.update(); W_ = o_.matrix_world.inverted(); olho = V(.05, -2.0, 1.68); pico = max((o_.matrix_world @ v.co for v in o_.data.vertices), key=lambda c: c.z); mira = pico + V(-3.2, 0, -3.4)   # a luz fica pousada na encosta, logo abaixo do pico
    ok, h_, n_, _ = o_.ray_cast(W_ @ olho, (W_.to_3x3() @ (mira - olho)).normalized()); al = o_.matrix_world @ h_ + (olho - mira).normalized() * 1.2; print('LUZ RESPOSTA', ok, [round(x, 1) for x in al]); o = K.quadro('tela_resp', 1.7, 1.7, K.tela('tela_mresp', None, 30, (255, 232, 186)), al); o.data = q.torno('tmp_r', [(0, 0), (.55, 0)], o.data.materials[0], 24, tuple(al)).data; o.rotation_euler = (math.pi / 2, 0, 0); K.liga(o, [(f, fr(f / 24)) for f in range(N)]); K.some(o, [(f, fr(f / 24) > .5) for f in range(N)]); pt = K.luz('clarao_r', 'ponto', tuple(al + V(-.5, -2, .8)), 0, (1, .88, .66), None, raio=.2, reflete=False); K.energia(pt, [(f, 9000 * fr(f / 24)) for f in range(N)]); K.luz('contra_l', 'area', (-3, 3.5, 3), 150, (.55, .72, 1), (0, 0, 1.3), 1.5, reflete=False); voo(N, [(0, (.10, -2.15, 1.70)), (T, (.02, -1.85, 1.67))], [(0, (34, 100, 7)), (T, (40, 100, 6))], [(0, 40), (T, 46)], 8, lambda t: V(20, 60, 0))
import os
TEX = set(os.listdir(os.path.dirname(os.path.abspath(__file__)) + '/../../biblioteca3d/polyhaven/textura'))
