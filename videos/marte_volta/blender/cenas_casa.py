"""CENAS EM CASA: k0 círculo no calendário (24.9–29.2) · k1 porta de casa com o pote vazio (467.5–475.3) · k2 a porta abre (fim da viagem de volta) · k3 a mãe na cozinha (277.9–283.7)"""
from cenas_nave import *
import mae as MAE_
from cenas_nave import _tela
from poses import _D
import sys; sys.path.append(os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../../sozinho_no_mundo/blender'))
from cenas_quarto_m import MANSA, ABRACA, abraca, ponta
FT = lambda n, a, r=.7: D.materials.get(n) or K.foto(n, NV + a + '.webp', r)
# ---------------------------------------------------------------- k0
Q0 = 104; LK = Lugar((0, 0), 180); CAL = V(.02, .56, 1.30); CW, CH = .42, .56; PTA = np.load(NV + 'cal_ponta.npy')
def cal_p(k): i = min(99, max(0, k * 99)); u, v = PTA[int(i)]; return CAL + V((u - .5) * CW, -.003, (v - .5) * CH)
def risco(t): return su([(1.05, 0), (2.35, 1)])(t)
PENA = _D((30, 40, 18), (42, 50, 26), (54, 58, 32), (60, 60, 34), .72); PENA['pol'] = [(.45, .35, .82), (.75, -.10, .65), (.80, -.58, .10)]
def pose_k0(A, t):
    L = LK; r = corpo(A, L, t, .727, frente=su([(0, 4), (1.0, 8), (2.4, 8), (3.0, 2), (4.4, 1)])(t), baixa=su([(0, -3), (2.4, 2), (3.0, -3), (4.4, -2)])(t), vira=su([(0, -6), (2.4, -4), (2.7, 6), (3.1, 30), (4.4, 34)])(t), inclina=su([(0, 4), (2.4, 6), (3.2, -4)])(t)); pes_em_pe(A, L)
    A.solto('l', abre=13, frente=8, dobra=22, afasta=5); A.solto('r', abre=13, frente=8, dobra=24, afasta=5); w = su([(0, .55), (.9, 1), (2.45, 1), (3.1, .12), (4.4, .05)])(t); rec = su([(.6, .05), (1.02, 0), (2.38, 0), (2.7, .07)])(t)
    def f():
        M0 = A.M.copy(); alvo = np.array(cal_p(risco(t))) - L.F * rec; eixo = un(L.F * .72 + Z * .30 - L.E * -.42); base = alvo - eixo * .062; m = base - np.array([.02, .09, .06])
        for _ in range(5): A.M = M0.copy(); A.braco('r', m, -L.E * .9 - Z * .9, un(L.F * .70 + L.E * .45 + Z * .30), un(-Z * .7 + L.E * .55 - L.F * .1), pose=PENA, ombro=3); c = (A.P('thumb_03_r') + A.P('index_03_r')) / 2; c = c + un(A.P('index_03_r') - A.P('index_02_r')) * .012; m = m + (base - c)
    mistura_(A, f, w)
@E.cena('k0', Q0)
def k0(cache):
    N = Q0; s = K.novo(.09, ceu='kloofendal_48d_partly_cloudy_puresky', forca=1.0); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = 0; pa = K.tx('painted_plaster_wall', 2.0, 'par_c', .85, cor=(150, 194, 214)) if False else K.cor('par_c', (158, 200, 220), .85); K.sala(-2.2, 2.2, -3.0, .60, 2.7, pa, K.tx('oak_veneer_01', 1.4, 'chao_c', .45), K.cor('teto_c', (236, 236, 230), .9), barra=K.cor('rod_c', (236, 238, 238), .5)); q.PAI[0] = None
    for k in range(13):
        ts = 0 if k == 0 else next(t / 48 for t in range(0, 300) if risco(t / 48) * 12 >= k - .02); tf = 99 if k == 12 else next(t / 48 for t in range(0, 300) if risco(t / 48) * 12 >= k + .98); o = K.quadro(f'cal{k}', CW, CH, FT(f'cal_{k}', f'cal{k:02d}', .55), tuple(CAL + V(0, .0, 0))); so_entre(o, ts, tf, N)
    q.caixa('cal_f', tuple(CAL + V(0, .008, 0)), (CW + .012, .010, CH + .012), K.cor('cal_pp', (238, 238, 232), .7), bisel=.002); q.caixa('cal_t', tuple(CAL + V(0, .0, CH / 2 + .006)), (CW + .02, .022, .018), K.cor('cal_m', (60, 66, 76), .35, 1), bisel=.004)
    K.quadro('cartaz', .50, .70, K.foto('cartaz_m', NV + 'marte_inteiro.webp', .5), (-.72, .592, 1.42)); q.caixa('prat', (.95, .50, 1.18), (.70, .20, .025), K.tx('oak_veneer_01', 1.2, 'mad_c', .5), bisel=.004); [q.caixa(f'lv{k}', (.72 + .046 * k, .50, 1.19 + h / 2), (.036, .15, h), K.cor(f'lv{k}', c, .6), 'z', .003) for k, (h, c) in enumerate(((.22, (196, 60, 52)), (.25, (240, 190, 70)), (.20, (60, 120, 180)), (.24, (90, 150, 110)), (.21, (230, 230, 224))))]
    A = E.ator((0, 0, 0), 180); A.gravar(0, N - 1, lambda t: pose_k0(A, t)); RO = [Vector(olhos(A, LK, pose_k0, f / 24)) for f in range(N)]
    R = ob.raiz('caneta'); ve = K.cor('cn_v', (206, 34, 30), .35); q.torno('cn_c', [(0, .0), (.0014, .001), (.0026, .010), (.0062, .022), (.0066, .026), (.0066, .125), (.005, .130), (0, .130)], ve, 32); ob.fim(R)
    for f in range(N):
        A.zera(); pose_k0(A, f / 24); c = (A.P('thumb_03_r') + A.P('index_03_r')) / 2 + un(A.P('index_03_r') - A.P('index_02_r')) * .012; e = un(LK.F * .72 + Z * .30 + LK.E * .42); w = su([(2.5, 0), (3.1, 1)])(f / 24)
        if w > 0: h = A.P('hand_r'); e = un(e * (1 - w) + un(c - h) * w)
        prende(R, c + e * .062, np.cross(e, Z), -e, f)
    ML.viva(('cn_',)); rosto(A, [(0, .3), (1.0, .25), (2.4, .4), (3.1, .8), (4.4, .85)], [(0, .03), (2.4, .04), (3.1, .20), (4.4, .14)], (.7, 2.7, 3.9), [(0, .15), (2.8, .5), (4.4, .3)], [(0, .0)])
    for t in np.arange(0, 2.5, .15): A.olhar(round(t * 24), cal_p(risco(t)))
    [A.olhar(round(t * 24), p) for t, p in ((2.7, cal_p(1)), (3.1, (-.62, .42, 1.37)), (4.4, (-.62, .42, 1.37)))]
    veste(A, cache, 'k0'); area('jan', (-1.9, -1.5, 1.9), (0, .3, 1.2), 70, 1.1, (1, .95, .86)); area('ench', (1.6, -1.8, 1.8), (0, .2, 1.2), 26, 1.3, (.88, .94, 1)); area('par', (.3, -.9, 2.5), (0, .6, 1.3), 14, .8)
    for f in range(N):
        r = RO[f]; m = media(RO, f, 0, N); k = f / N
        if f < 66: k = f / 66; p, a, l, fo, ab = V(-.38 + .05 * k, -.30 + .10 * k, 1.40), CAL + V(.0, 0, -.03 - .03 * k), 34 + 6 * k, CAL, 5
        else: k = (f - 66) / (N - 66); p, a, l, fo, ab = V(-.66 + .03 * k, .40, 1.36), m + V(0, 0, -.05), 34, r, 4
        E.cam(f, p, a, l, (Vector(fo) - p).length, ab)
    E.corta(66)
# ---------------------------------------------------------------- casa: porta no plano y = 0; ele chega por -y
def casa(N, hora='tarde'):
    s = K.novo(.10, ceu='suburban_garden', forca=1.25, giro=30, sol=6.5, sol_cor=(1, .80, .56), sol_dir=(.62, .72, -.46)); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .1; pa = q.mat('par_casa', rug=.9, tex=__import__('cidade3d').tinge('painted_plaster_wall', (160, 198, 214), 'par_casa'), escala=2.2) if True else None; br = K.cor('br_casa', (238, 238, 232), .6); md = K.tx('oak_veneer_01', 1.1, 'mad_porta', .42); q.PAI[0] = None
    for c, t in (((-2.55, .10, 1.5), (4.2, .2, 3.0)), ((2.55, .10, 1.5), (4.2, .2, 3.0)), ((0, .10, 2.58), (.92, .2, .84))): q.caixa('par', c, t, pa, bisel=0)
    q.caixa('chao_v', (0, -1.6, -.06), (9, 3.2, .12), K.tx('brown_floor_tiles', 1.2, 'piso_v', .55), grao='y', bisel=.01); q.caixa('quintal', (0, -14, -.16), (40, 22, .1), q.mat('grama', rug=.95, tex=__import__('cidade3d').tinge('sparse_grass', (112, 150, 72), 'grama_casa'), escala=2.5), bisel=0); q.caixa('chao_d', (0, 2.0, -.05), (5, 3.8, .1), K.tx('wood_floor', 1.6, 'chao_d', .45), grao='y', bisel=0)
    for x in (-.50, .50): q.caixa('bat', (x, .03, 1.09), (.09, .30, 2.18), br, 'z', .008)
    q.caixa('bat_t', (0, .03, 2.21), (1.09, .30, .09), br, bisel=.008); q.caixa('soleira', (0, .0, .006), (.92, .30, .03), K.cor('sol_p', (150, 148, 144), .5), bisel=.004)
    P = ob.raiz('porta'); q.caixa('pt_f', (.45, 0, 1.075), (.895, .042, 2.13), md, 'z', .006); [q.caixa('pt_a', (.45 + sx * .20, sy * .023, z), (.30, .012, h), md, 'z', .010) for sx in (-1, 1) for sy in (-1, 1) for z, h in ((.52, .70), (1.38, .80))]; la = K.cor('latao', (206, 170, 96), .25, 1)
    for sy in (-1, 1): q.torno('pt_m', [(0, 0), (.026, 0), (.026, .006), (.011, .010), (.010, .040), (.024, .048), (.030, .062), (.026, .078), (0, .084)], la, 36, (.83, sy * .021, 1.0), (math.radians(90 * sy), 0, 0))
    K.quadro('pt_num', .10, .07, K.foto('num_c', NV + 'capacho.webp', .5), (.45, -.0225, 1.90)) if False else None; ob.fim(P); P.location = (-.448, .02, 0); q.PAI[0] = None
    q.caixa('capacho', (0, -.42, .010), (.78, .47, .020), K.cor('cap_b', (92, 68, 46), .95), bisel=.006); cp = K.quadro('capacho_i', .76, .45, FT('cap_i', 'capacho', .95), (0, -.42, .0206), (-90, 0, 0)); q.torno('lamp', [(0, .16), (.05, .15), (.075, .02), (.07, .0), (0, .0)], q.emissor('luz_porta', (255, 206, 140), 2.2), 32, (.82, -.10, 1.78)); q.caixa('lamp_b', (.82, -.02, 1.86), (.05, .08, .16), K.cor('ferro_c', (40, 42, 46), .5, 1), bisel=.006)
    for x, y, e, g in ((-1.02, -.36, 1.0, 20), (1.24, -.42, .8, 130)): K.modelo('potted_plant_01', (x, y, 0), g, e, nome=f'vaso{x}')
    # janela acesa
    q.caixa('jn_m', (1.95, -.005, 1.45), (1.24, .06, 1.10), br, bisel=.01); q.plano('jn_l', [(1.40, -.038, .96), (2.50, -.038, .96), (2.50, -.038, 1.94), (1.40, -.038, 1.94)], q.emissor('luz_jan', (255, 214, 150), .9)); [q.caixa('jn_x', p, t, br, bisel=.006) for p, t in (((1.95, -.045, 1.45), (.05, .03, 1.0)), ((1.95, -.045, 1.45), (1.12, .03, .05)))]
    # dentro
    iv = K.cor('int_p', (240, 222, 190), .85); q.caixa('int_f', (0, 3.6, 1.5), (5, .1, 3.0), iv, bisel=0); [q.caixa('int_l', (x, 1.9, 1.5), (.1, 3.5, 3.0), iv, bisel=0) for x in (-1.7, 1.7)]; q.caixa('int_t', (0, 1.9, 2.75), (3.6, 3.6, .1), iv, bisel=0); K.modelo('painted_wooden_nightstand', (.85, 3.25, 0), 0, 1.0); K.quadro('qd', .60, .60, K.foto('qd_m', NV + 'terra_inteira.webp', .5), (.1, 3.545, 1.55)); K.luz('int_z', 'area', (0, 2.3, 2.6), 60, (1, .82, .58), (0, 1.6, 0), 1.6, reflete=False); [K.modelo('shrub_02', (x, y, -.12), g, e, nome=f'arb{x}') for x, y, g, e in ((-4.2, -12.2, 10, 1.5), (3.6, -13.0, 100, 1.8), (.4, -14.5, 200, 1.7), (7.4, -12.0, 60, 1.6), (-8.2, -13.5, 150, 2.0))]; return s, P
LP = Lugar((.0, -.66), 180); SOCO = _D((66, 92, 48), (68, 94, 50), (70, 94, 50), (70, 92, 48), .92); SOCO['pol'] = [(.62, .28, .70), (.42, -.70, .50), (.10, -.95, -.10)]
CK1 = (0, 2.35, 4.15, 6.05, 7.9); FK1 = [round(x * 24) for x in CK1]; QK1 = FK1[-1]; BATIDAS = (2.62, 2.92, 3.22)
def pote_k(A, L, t, alto=0.0, sobe=0.0):
    """pote na palma da mão esquerda, na frente do peito; devolve o centro do fundo"""
    return L(.245 + .06 * sobe, .125 - .06 * sobe, .945 + .16 * sobe + .003 * math.sin(t * 1.7) + alto)
def pose_k1(A, t, mostra=lambda t: 0.0, bate=True, P=pote_k):
    L = LP; me = mostra(t); ol = su([(3.9, 0), (4.4, 1), (5.6, 1), (6.1, 0)])(t) if bate else 0; r = corpo(A, L, t, .727, frente=3 + 4 * ol, baixa=(su([(0, 4), (4.2, 8), (4.6, 20), (5.6, 20), (6.2, 0), (7.9, -9)])(t) if bate else su([(0, -10), (1.6, -11), (2.4, -9), (8, -10)])(t)), vira=-10 * ol, inclina=(0 if bate else su([(0, 0), (2.6, 6), (8, 7)])(t)), ombro=0) if False else corpo(A, L, t, .727, frente=3 + 4 * ol, baixa=(su([(0, 4), (4.2, 8), (4.6, 20), (5.6, 20), (6.2, 0), (7.9, -9)])(t) if bate else su([(0, -10), (1.6, -11), (2.4, -9), (8, -10)])(t)), vira=-10 * ol, inclina=(0 if bate else su([(0, 0), (2.6, 6), (8, 7)])(t))); pes_em_pe(A, L)
    A.solto('r', abre=13, frente=9, dobra=26, afasta=5); p = np.array(P(A, L, t, sobe=me)); M0 = A.M.copy(); A.braco('l', p - L.F * .055 + L.E * .035 - Z * .030, L.E * .8 - Z * .9 - L.F * .2, un(L.F * .75 - L.E * .62 + Z * .05), un(Z * .98 - L.F * .1), pose=MANSA, ombro=2); sob = max(ponta(A, d, 'l')[2] for d in ('index', 'middle', 'ring', 'pinky')); A.M = M0; A.braco('l', p - L.F * .055 + L.E * .035 - Z * (.030 + max(0, sob - p[2] + .008)), L.E * .8 - Z * .9 - L.F * .2, un(L.F * .75 - L.E * .62 + Z * .05), un(Z * .98 - L.F * .1), pose=MANSA, ombro=2)
    if bate:
        w = su([(1.9, 0), (2.5, 1), (3.4, 1), (4.1, 0)])(t); g = sum(max(0, 1 - abs(t - b) / .11) ** 2 for b in BATIDAS)
        def f():
            M1 = A.M.copy(); alvo = np.array([.16, -.0005 - .055 * (1 - g), 1.30]); m = alvo - L.F * .1
            for _ in range(5): A.M = M1.copy(); A.braco('r', m, -L.E * .8 - Z * .9, un(L.F * .55 + Z * .80), un(L.E * .9 + L.F * .1), pose=SOCO, ombro=2); n = max((A.P(f'{d}_02_r') for d in ('index', 'middle')), key=lambda q_: q_ @ L.F) + L.F * .011; m = m + (alvo - n)
        mistura_(A, f, w)
    elif CK2[1] < t < CK2[2] - 1e-6: pass                                                     # de perto: o pote na palma e o outro braço solto (a mão erguida ficava curta e escura)
    elif me > 0:
        mistura_(A, lambda: A.braco('r', L(.24, -.20, 1.02 + .10 * me), -L.E * .9 - Z * .7, un(L.F * .5 - L.E * .1 + Z * .8), un(L.E * .75 + L.F * .2 + Z * .3), pose=CONVERSA, ombro=5), me)
    return r
def migalhas(R):
    mi = K.cor('migalha', (222, 172, 92), .8); rd = random.Random(3); q.PAI[0] = R
    for k in range(9): a, d = rd.uniform(0, 6.28), rd.uniform(0, .055); o = bolha(f'pt_mg{k}', rd.uniform(.0010, .0026), mi, 2); o.location = (d * math.cos(a), d * math.sin(a), .008)
    q.PAI[0] = None
def pote_na_mao(R, A, N, pose, P=pote_k, mostra=lambda t: 0.0):
    for f in range(N): t = f / 24; R.location = P(A, LP, t, sobe=mostra(t)); R.rotation_euler = (math.radians(2 * math.sin(t * 1.3)), 0, math.radians(188)); [R.keyframe_insert(c, frame=f) for c in ('location', 'rotation_euler')]
@E.cena('k1', QK1)
def k1(cache):
    N = QK1; s, P = casa(N); R = ML.pote(cheio=False); migalhas(R); MA, T = ML.mala(); MA.location = (-.52, -.80, .215 + .012); MA.rotation_euler = (math.radians(90), 0, math.radians(14)); q.PAI[0] = None; A = E.ator((*LP.pos, 0), 180); A.gravar(0, N - 1, lambda t: pose_k1(A, t)); RO = [Vector(olhos(A, LP, pose_k1, f / 24)) for f in range(N)]; pote_na_mao(R, A, N, pose_k1); ML.viva(('pt_f', 'pt_v', 'pt_t', 'pt_mg'))
    for f in range(N): P.rotation_euler.z = math.radians(-16 * su([(6.75, 0), (7.9, 1)])(f / 24)); P.rotation_euler.z *= -1; P.keyframe_insert('rotation_euler', frame=f)
    rosto(A, [(0, .15), (4.2, .2), (5.2, .55), (6.1, .3), (6.8, .35), (7.9, .85)], [(0, .04), (6.4, .05), (6.9, .16), (7.9, .14)], (.8, 2.2, 4.3, 5.7, 7.2), [(0, .1), (6.0, .15), (6.8, .7), (7.9, .55)], [(0, .2), (5, .3), (6.8, .6), (7.9, .6)])
    for t, p in ((0, (0, 0, 1.4)), (3.9, (0, 0, 1.35)), (4.3, tuple(pote_k(A, LP, 4.3) + Z * .06)), (5.7, tuple(pote_k(A, LP, 5) + Z * .06)), (6.1, (0, .1, 1.45)), (7.9, (.05, .3, 1.58))): A.olhar(round(t * 24), p)
    veste(A, cache, 'k1'); ro = area('rosto_l', (.75, -.20, 1.7), (0, -.66, 1.25), 7, .8, (1, .93, .84)); fe = area('fresta', (.32, .12, 1.35), (.0, -.66, 1.25), 0, .25, (1, .80, .52)); area('costas', (-1.4, -2.6, 2.0), (0, -.6, 1.0), 20, 1.0, (1, .86, .66))
    for t, w in ((0, 0), (6.7, 0), (7.9, 7)): fe.data.energy = w; fe.data.keyframe_insert('energy', frame=round(t * 24))
    for f in range(N):
        i = max(k for k in range(4) if f >= FK1[k]); k = (f - FK1[i]) / (FK1[i + 1] - FK1[i]); r = RO[f]; m = media(RO, f, FK1[i], FK1[i + 1])
        if i == 0: p, a, l, fo, ab = V(-1.28 + .16 * k, -2.75 + .22 * k, 1.42), V(.10, -.2, 1.02), 27, r, 8
        elif i == 1: p, a, l, fo, ab = V(-.52 + .03 * k, -.72, 1.50), V(.10, -.06, 1.27), 40, V(.14, -.05, 1.3), 5
        elif i == 2: c = V(*pote_k(A, LP, 5)); p, a, l, fo, ab = V(-.10, -.05 + .03 * k, 1.29), c + V(0, -.02, .06), 40, c + V(0, .05, .06), 5
        else: p, a, l, fo, ab = V(.45 - .04 * k, -.17, 1.36), m + V(0, 0, -.03), 46, r, 4
        E.cam(f, p, a, l, (Vector(fo) - p).length, ab)
    E.corta(*FK1[1:-1])
# ---------------------------------------------------------------- k2: a porta abre de verdade (última cena da viagem de volta)
CK2 = (0, 2.3, 4.9, 10.8); FK2 = [round(x * 24) for x in CK2]; QK2 = FK2[-1]; mostra2 = su([(2.5, 0), (3.2, 1), (4.7, 1), (4.9, .25), (9.5, .15)])
def pose_mae2(g, t):
    i = 0 if t < CK2[2] - 1e-6 else 1; u = t - CK2[2]; F = np.array([0, -1., 0]); Ex = np.array([1., 0, 0]); y = (.42 - .10 * su([(.9, 0), (2.0, 1)])(t) if t < CK2[1] - 1e-6 else 1.6) if i == 0 else .06
    g.em_pe(t, (0, y), 0, frente=su([(0, 2), (1.0, 4), (2.3, 8), (4.9, 12)])(t) if i == 0 else su([(0, 20), (.8, 27), (4.6, 25)])(u), cabeca=(18, 0, su([(2, 0), (3, 7)])(t)) if i == 0 else (12, 0, 9), vivo=.8)
    if i == 0:                                                                                 # a mão direita vai ao peito; a esquerda abre para ele
        w = su([(.80, 0), (1.45, 1)])(t); w2 = su([(1.25, 0), (2.2, 1)])(t)
        for l, s in LADOS:
            g.solto(l); M0 = g.M.copy(); h = g.P('head')
            if l == 'r': g.braco(l, h + F * .150 + Ex * s * .085 - Z * .335, Ex * s * .85 - Z * .75, un(-Ex * s * .86 + Z * .42 - F * .10), un(-F * .95 + Z * .15), pose=MANSA, ombro=4); g.M = mistura(g, M0, g.M.copy(), w)
            else: g.braco(l, h + F * .30 + Ex * s * .30 - Z * .50, Ex * s * .7 - Z * .8, un(F * .80 + Ex * s * .30 + Z * .22), un(Z * .75 - Ex * s * .55), pose=MANSA, ombro=5); g.M = mistura(g, M0, g.M.copy(), w2)
    else:
        for l, s in LADOS: c = np.array([s * .175, LP.pos[1] + .045, 1.075 + .006 * math.sin(u * 1.5)]); g.braco(l, c - F * .055 + Z * .030 + Ex * s * .012, Ex * s * .9 - Z * .5, un(F * .85 - Ex * s * .25 - Z * .35), un(-Z * .85 - Ex * s * .45), pose=ABRACA, ombro=4)
@E.cena('k2', QK2)
def k2(cache):
    N = QK2; s, P = casa(N); P0_ = lambda A, t: pose_k1(A, t, mostra2, False); R = ML.pote(cheio=False); migalhas(R); q.PAI[0] = None; A = E.ator((*LP.pos, 0), 180); A.gravar(0, N - 1, lambda t: P0_(A, t)); RO = [Vector(olhos(A, LP, P0_, f / 24)) for f in range(N)]; pote_na_mao(R, A, N, P0_, mostra=mostra2); ML.viva(('pt_f', 'pt_v', 'pt_t', 'pt_mg'))
    M = MAE_.mae(K, (0, .42, 0), 0); M.gravar(0, N - 1, lambda t: pose_mae2(M, t)); MAE_.rosto(M, [(0, 0), (.7, .05), (1.5, .75), (2.3, .95), (9.5, .9)], [(0, .1), (.7, .8), (2.3, 1.0), (4.9, .8), (9.5, .6)], [(0, 0), (.6, .06), (.95, .22), (1.5, .08), (2.3, .05), (4.9, .02)], (.35, 1.75, 6.2), [(0, 0), (4.8, .3), (4.95, .85), (9.5, .85)])
    for f in range(N): P.rotation_euler.z = math.radians(16 + 72 * su([(.1, 0), (1.2, 1)])(f / 24)); P.keyframe_insert('rotation_euler', frame=f)
    rosto(A, [(0, .6), (1.5, .8), (2.4, .7), (3.2, .95), (9.5, .9)], [(0, .1), (1.2, .22), (3.0, .16), (3.4, .24), (9.5, .12)], (.9, 2.7, 4.1, 5.6, 7.0, 8.6), [(0, .5), (3, .3), (9.5, .2)], [(0, .6), (2.4, .7), (3.4, .5), (9.5, .45)])
    for t, p in ((0, (.0, .4, 1.5)), (2.4, (.0, .3, 1.5)), (2.8, tuple(pote_k(A, LP, 3, sobe=1) + Z * .08)), (3.3, tuple(pote_k(A, LP, 3, sobe=1) + Z * .08)), (3.6, (0, .3, 1.5)), (9.5, (0, -.1, 1.45))): A.olhar(round(t * 24), p)
    veste(A, cache, 'k2'); area('rosto_l', (.9, .10, 1.9), (0, -.66, 1.25), 9, .7, (1, .86, .66)); area('costas', (-1.4, -2.6, 2.0), (0, -.4, 1.0), 34, 1.0, (1, .88, .70)); area('mae_l', (-.9, -1.3, 1.9), (0, .4, 1.4), 10, .8, (1, .90, .76))
    for f in range(N):
        i = max(k for k in range(3) if f >= FK2[k]); k = (f - FK2[i]) / ((FK2[i + 1] if i < 2 else 228) - FK2[i]); r = RO[f]; m = media(RO, f, FK2[i], FK2[i + 1])
        if i == 0: p, a, l, fo, ab = V(-.62 + .04 * k, -1.95 + .10 * k, 1.46), V(.06, .2, 1.20), 32, V(0, .35, 1.4), 7
        elif i == 1: p, a, l, fo, ab = V(-.36 + .02 * k, .22, 1.44), V(.02, -.62, 1.15), 34, r, 5
        else: p, a, l, fo, ab = V(-1.55 - .45 * k, -2.05 - .85 * k, 1.34 + .10 * k), V(.12, -.20, 1.08 + .05 * k), 32, V(0, -.4, 1.1), 7
        E.cam(f, p, a, l, (Vector(fo) - p).length, ab)
    E.corta(*FK2[1:-1])
# ---------------------------------------------------------------- k3: a mãe na cozinha, o celular calado
QK3 = 140
@E.cena('k3', QK3)
def k3(cache):
    N = QK3; s = K.novo(.09, ceu='kloofendal_48d_partly_cloudy_puresky', forca=1.0); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = 0; q.PAI[0] = None; K.sala(-2.0, 2.0, -1.5, 2.2, 2.7, K.cor('coz_p', (238, 226, 200), .85), K.tx('brown_floor_tiles', 1.2, 'coz_c', .5), K.cor('coz_t', (238, 238, 232), .9), meia=(1.62, q.mat('azul_c', rug=.18, tex=__import__('cidade3d').T + 'c_azulejo.png', escala=1.1, spec=.55))); q.PAI[0] = None
    tm = K.tx('oak_veneer_01', 1.2, 'mesa_c', .4); q.caixa('ms', (0, -.72, .725), (1.30, .74, .035), tm, bisel=.008); [q.caixa('ms_p', (x, -.72 + y, .355), (.055, .055, .71), tm, 'z', .006) for x in (-.58, .58) for y in (-.31, .31)]; K.modelo('painted_wooden_chair_01', (0, .06, 0), 0, 1.0) if False else None
    q.caixa('prat', (0, -1.42, 1.02), (1.5, .16, .025), tm, bisel=.005); [q.torno(f'pt{k}', ob.apoio([(0, 0), (.045, 0), (.05, .01), (.05, h), (.04, h + .012), (0, h + .012)], .002), K.cor(f'lata{k}', c, .4), 40, (x, -1.42, 1.033)) for k, (x, h, c) in enumerate(((-.60, .16, (196, 70, 60)), (-.46, .13, (240, 196, 80)), (-.32, .10, (90, 150, 180)), (.42, .15, (236, 234, 226)), (.56, .12, (110, 160, 110))))]; K.modelo('potted_plant_01', (.05, -1.42, 1.033), 40, .30); K.quadro('ima', .34, .34, K.foto('ima_m', NV + 'marte_inteiro.webp', .5), (.72, -1.485, 1.42), (0, 0, 180))
    cel, T = celular('cel', [('cel_nada', 0, 99)], (-.02, -.80, .826), 180, 14); pisca_entre(T, N); q.PAI[0] = None; X = ob.raiz('xic'); lo = K.cor('xic_b', (240, 240, 234), .2, spec=.6); q.torno('xic_c', ob.apoio([(0, 0), (.030, 0), (.036, .006), (.040, .078), (.0385, .080), (.037, .078), (.033, .012), (0, .010)], .0012), lo, 64); q.torno('xic_l', [(0, .062), (.036, .062)], K.cor('cafe_q', (40, 20, 10), .08), 48); ob.fim(X); X.location = (.0, -.555, .7425)
    G = Lugar((0, -.05), 0); M = MAE_.mae(K, (0, -.05, 0), 0); XC = np.array([0, -.555, .7425])
    def pose(t):
        M.sentado(t, (0, .02, .52), 0, frente=su([(0, 14), (3.4, 17), (5.8, 21)])(t), cabeca=(su([(0, 16), (3.4, 19), (5.8, 24)])(t), 0, su([(0, 3), (5.8, 8)])(t)), vivo=.9)
        for l, s in LADOS: e = np.array([s, 0, 0]); abraca(M, l, XC, e, np.array([0, -1., 0]), .042, .040, ombro=1)
    M.gravar(0, N - 1, pose); MAE_.rosto(M, [(0, 0)], [(0, .5), (5.8, .9)], [(0, 0)], (1.6, 4.3), [(0, .15)]); q.caixa('banq', (0, .06, .40), (.40, .38, .05), tm, bisel=.012); [q.caixa('banq_p', (x, .06 + y, .19), (.04, .04, .38), tm, 'z', .004) for x in (-.16, .16) for y in (-.15, .15)]
    area('jan', (-1.8, -.6, 1.9), (0, -.4, .9), 46, 1.0, (1, .94, .84)); area('ench', (1.7, .4, 2.0), (0, -.4, 1.0), 20, 1.2, (.86, .93, 1)); area('fundo', (0, -.5, 2.6), (0, -1.4, 1.2), 14, 1.0)
    for f in range(N): k = f / (N - 1); p = V(.46 - .10 * k, .62 - .16 * k, 1.56 - .04 * k); a = V(-.05, -.76, .90); E.cam(f, p, a, 36 + 5 * k, (V(-.02, -.80, .85) - p).length, 4)
