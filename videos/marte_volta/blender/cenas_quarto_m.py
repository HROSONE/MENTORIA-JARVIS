"""CENA 2 DE MARTE: o dia de ir, no quarto do Henrizinho"""
import bpy, math, os, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, atuar
from poses import *
from poses import _D
from cenas_dia1 import chaves
import mala as ML
D = bpy.data; V = lambda *a: Vector(a)
curva = atuar.curva; MX, MY = .93, 2.87; TOPO = .612                                             # centro da mala e altura onde ela assenta na cama
def su(L): return lambda t: float(curva(t, L))
def quarto_mala(N, tampa=((0, -104),)):
    s = E.abre_quarto(); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = E.luz('manha', sol=8.5) - .02; q.relogio('07:10'); [setattr(o, 'hide_render', True) for o in D.objects if o.name.startswith(('Object_', 'cd_'))]; bpy.context.view_layer.update()
    R, T = ML.mala(); R.location = (MX, MY, TOPO); ML.afunda(('cama_colcha', 'cama_manta', 'cama_azul', 'cama_branco', 'cama_colchao'), MX, MY, TOPO)
    for f, g in tampa: T.rotation_euler.x = math.radians(g); T.keyframe_insert('rotation_euler', frame=f)
    return s, R, T
@E.cena('mm3', 3)
def mm3(cache):
    """prova do lugar"""
    s, R, T = quarto_mala(3); ML.arruma(R); p = ML.pote(); p.parent = R; p.location = (.018, -.02, .036)
    E.cam(0, V(2.15, 3.45, 1.42), V(.85, 2.55, .88), 28, 1.6, 5); E.cam(1, V(1.75, 3.15, 1.15), V(.95, 2.80, .74), 40, .9, 5); E.cam(2, V(.93, 4.15, 1.30), V(.85, 2.4, 1.0), 30, 1.7, 5)
@E.cena('mm2', 4)
def mm2(cache):
    """prova dos objetos"""
    s = K.novo(.08, ceu='kloofendal_48d_partly_cloudy_puresky', forca=1.4, sol=2.2, sol_dir=(-.5, .5, -.8)); s.frame_start, s.frame_end = 0, 3; q.caixa('chao', (0, 0, -.05), (6, 6, .1), K.cor('ch', (170, 176, 180), .8), bisel=0); R, T = ML.mala(); T.rotation_euler.x = math.radians(-104); ML.arruma(R); p = ML.pote(); p.location = (.018, -.002, .036); R2, T2 = ML.mala('mala2'); R2.location = (1.05, 0, 0); p2 = ML.pote('pote2'); p2.location = (.56, -.42, 0); p2.rotation_euler.z = -.25
    K.luz('fr', 'area', (-1.2, -2, 2.2), 26, (1, .97, .93), (.3, 0, .1), 1.4, reflete=True)
    E.cam(0, V(.3, -1.9, 1.35), V(.42, -.02, .12), 42, 2.2, 8); E.cam(1, V(.05, -.75, .75), V(0, -.02, .10), 40, .95, 6); E.cam(2, V(.50, -1.02, .22), V(.56, -.40, .065), 62, .6, 7); E.cam(3, V(1.05, -.75, .85), V(1.05, -.02, .18), 42, 1, 8)
# ---------------------------------------------------------------- b13 + b14: "Mas imagina que tinha uma vaga. E que ela era sua. Você faz a mala. Sua mãe enfia um pote de pão de queijo no meio das roupas e fala: 'Me manda áudio, viu?'"
FC = (0, 77, 144, 228, 285, 346); CORTE = tuple(f / 24 for f in FC); QB = FC[-1]
ELE = Lugar((MX - .20, 2.235), 180); MAE = Lugar((MX + .34, 2.365), 206); FORA = (1.9, .75)                                      # antes de entrar e depois de sair, a mãe espera fora do quadro
BANDEJA = _D((-6, 6, 6), (-6, 6, 6), (-5, 6, 6), (-4, 8, 6), .55); ALISA = _D((-2, 3, 3), (-2, 4, 3), (-1, 5, 4), (0, 6, 5), .10, 3); TAMPA_ = _D((10, 26, 20), (12, 28, 22), (14, 30, 22), (17, 32, 22), .35, 3); MANSA = _D((2, 7, 5), (1, 8, 5), (2, 9, 6), (4, 10, 6), .16, 4); BORDA = _D((30, 42, 22), (32, 44, 24), (34, 46, 24), (36, 46, 26), .55)
def ponta(A, d, l): p = A.P(f'{d}_03_{l}'); return p + un(p - A.P(f'{d}_02_{l}')) * .017
def assenta(A, l, mao, cot, dd, pa, pose, topo, ombro=3, folga=.007):
    """mão aberta que descansa em cima de uma coisa: sobe o que for preciso para nenhum dedo entrar nela"""
    M0 = A.M.copy(); sobe = 0
    for _ in range(3): A.M = M0.copy(); A.braco(l, np.asarray(mao, float) + Z * sobe, cot, dd, pa, pose=pose, ombro=ombro); sobe += topo + folga - min(ponta(A, d, l)[2] for d in ('index', 'middle', 'ring', 'pinky'))
def mistura_(A, f, w):
    """faz a pose f por cima da que já estava, com peso w"""
    from captura import mistura
    if w <= 0: return
    Ma = A.M.copy(); f(); A.M = mistura(A, Ma, A.M, min(1, w))
CAM_ALT = .119                                                                                 # altura da pilha da esquerda, onde a camisa pousa
def camisa_em(t):
    """centro e inclinação da camisa vermelha: nas mãos, descendo, a beirada de cá cai por último"""
    k = su([(3.2, 0), (4.05, 1)])(t); solta = su([(4.25, 0), (4.42, 1)])(t); ba = .004 * math.sin(t * 1.9) * (1 - k)
    a = np.array([ELE.pos[0], ELE.pos[1] + .355, .965 + ba]) if t < 3.2 else np.array([ELE.pos[0], ELE.pos[1] + .42, .985]); b = np.array([MX - .192, MY - .004, TOPO + CAM_ALT + .022])
    p = a * (1 - k) + b * k + Z * (.020 * k * (1 - solta) + .03 * math.sin(math.pi * k)); g = 6 * (1 - k) + 8.5 * k * (1 - solta); return p, -g
def pote_em(t):
    k1, k2, k3 = su([(5.6, 0), (6.9, 1)])(t), su([(6.95, 0), (7.65, 1)])(t), su([(7.82, 0), (8.08, 1)])(t); a, b = np.array([MX + .16, MY - .19, TOPO + .40]), np.array([MX + .012, MY - .060, TOPO + .036])
    return a * (1 - k1) + (b + Z * .24) * k1 - Z * (.205 * k2 + .035 * k3) + Z * .02 * math.sin(math.pi * k1), 9 * (1 - k2) * math.sin(t * 2.2)
def alca_tampa(t): return su([(0, -104), (11.875, -40), (12.9, -3), (12.97, 0), (14.4, 0)])(t) if t >= CORTE[4] - 1e-6 else -104.
def pose_ele(A, L, t):
    ri = su([(9.75, 0), (10.15, 1), (11.0, .9), (11.9, .35), (12.6, .15), (14.4, .3)])(t); s_ = math.sin(t * 2 * math.pi * 3.3) * ri * (1 if t < 11.7 else 0); lean = su([(0, 5), (1.9, 5), (2.8, 9), (3.2, 11), (4.05, 19), (5.7, 17), (6.4, 9), (8.9, 8), (9.5, 7), (10.2, 3), (10.9, 11), (11.7, 7), (11.875, 25), (13.0, 25), (13.6, 21), (14.4, 17)])(t)
    baixa = su([(0, -9), (1.75, -8), (2.35, 15), (3.2, 17), (4.1, 26), (5.7, 24), (6.2, 8), (6.9, 14), (7.7, 24), (8.3, 22), (8.8, -9), (9.5, -10), (10.2, -14), (10.9, 8), (11.4, -6), (11.9, 16), (13.0, 24), (14.4, 18)])(t); vira = su([(0, 13), (1.7, 11), (2.35, -4), (3.2, -2), (5.7, -3), (6.3, -30), (7.1, -16), (8.2, -14), (8.8, -36), (9.5, -34), (10.3, -27), (10.9, -12), (11.4, -30), (11.9, -8), (14.4, -5)])(t); incl = su([(0, -3), (1.8, 3), (6.0, 2), (8.8, 6), (10.3, -5), (11.0, 5), (11.9, 0), (14.4, 3)])(t)
    r = corpo(A, L, t, .716 - .010 * su([(3.2, 0), (4.05, 1), (6.2, .2), (11.9, .4), (13.0, 1)])(t) + .003 * s_, frente=lean + 1.3 * s_, baixa=baixa + 1.2 * s_, vira=vira, inclina=incl, resp=1.0, desloca=(.01 + .03 * su([(3.2, 0), (4.05, 1), (6.2, 0), (11.9, .4), (13.0, 1)])(t), 0)); pes_em_pe(A, L, abre=.105, dif=.035)
    omb = 2 + r + 2.2 * s_; [A.solto(l, abre=15 + 1.5 * r, frente=14 if l == 'l' else 11, dobra=30 if l == 'l' else 24, afasta=6, ombro=omb) for l in 'lr']
    if t < 4.6:                                                                               # carrega a camisa por baixo e tira as mãos para trás
        p, g = camisa_em(t); sai = su([(4.22, 0), (4.55, 1)])(t); e_ = un(rot([1, 0, 0], g) @ np.array([0, 1., 0])); n_ = np.cross([1, 0, 0], e_)
        def carrega():
            for l, s in LADOS: q0 = p - np.array([s * .062, 0, 0]) - e_ * (.145 + .062 + .10 * sai) - n_ * (.024 - .012 * sai); A.braco(l, q0, L.E * s * .75 - Z * .8 - L.F * .45, un(e_ - L.E * s * .06), n_, pose=BANDEJA, ombro=omb + 2)
        mistura_(A, carrega, 1 - su([(4.42, 0), (4.6, 1)])(t))
    w = su([(4.42, 0), (4.78, 1), (5.75, 1), (6.25, 0)])(t)
    if w > 0:                                                                                 # alisa a camisa: do meio para os lados, duas vezes
        x = .5 - .5 * math.cos(max(0, t - 4.75) * 2 * math.pi / .62) if t < 5.99 else 0; alto = .05 * (1 - su([(4.42, 0), (4.78, 1)])(t)) + .05 * su([(5.7, 0), (6.1, 1)])(t)
        mistura_(A, lambda: [assenta(A, l, (MX - .192 - s * (.034 + .040 * x), MY - .118 - .012 * x, TOPO + CAM_ALT + .075 + alto), L.E * s * .9 - Z * .4 - L.F * .3, un(L.F - L.E * s * -.10 - Z * .12), -Z, ALISA, TOPO + CAM_ALT + .043 + alto, ombro=omb + 3) for l, s in LADOS], w)
    if t >= CORTE[4] - 1e-6:                                                                            # fecha a tampa pela beirada da frente e descansa as mãos em cima
        a = math.radians(alca_tampa(t)); H_ = np.array([MX, MY + ML.P / 2, TOPO + ML.H + .001]); d = np.array([0, -math.cos(a), -math.sin(a)]); n = np.array([0, -math.sin(a), math.cos(a)]); de = su([(13.05, 0), (13.35, 1)])(t); tap = .5 - .5 * math.cos(max(0, min(1, (t - 13.55) / .30)) * 2 * math.pi)
        def fecha_():
            for l, s in LADOS:
                E0 = H_ + d * (ML.P + .050 - .060 * de) + n * (.034 + (.030 * tap if l == 'r' else 0)) + np.array([-s * (.150 - .012 * de), 0, 0]); M1 = A.M.copy(); sobe = 0; F_ = H_ + n * (ML.HT + .004)
                for _ in range(3): A.M = M1.copy(); A.braco(l, E0 + n * (ML.HT + sobe), L.E * s * .95 - Z * .5 - L.F * .2, un(-d * 1.0 - L.E * s * .10), un(-n), pose=ALISA, ombro=omb + 4); sobe += .007 + (.030 * tap if l == 'r' else 0) - min((ponta(A, k, l) - F_) @ n for k in ('index', 'middle', 'ring', 'pinky'))
        fecha_()
ABRACA = _D((8, 20, 14), (8, 20, 14), (8, 20, 14), (8, 20, 15), .10, 2)
def abraca(A, l, p, e, F, raio, alto, ombro=3):
    """a mão segura um pote pelo lado: palma encostada na curva, dedos acompanhando, nenhum osso dentro"""
    M0 = A.M.copy(); fora = 0
    for _ in range(5):
        A.M = M0.copy(); A.braco(l, p + e * (raio + .030 + fora) - F * .070 + Z * alto, un(e * .9 - Z * .6 - F * .4), un(F * .98 - e * .10 + Z * .04), un(-e - Z * .10), pose=ABRACA, ombro=ombro)
        J = [A.P(f'{d}_0{k}_{l}') for d in ('index', 'middle', 'ring', 'pinky') for k in (1, 2, 3)] + [ponta(A, d, l) for d in ('index', 'middle', 'ring', 'pinky')]; fora += raio + .0095 - min(np.hypot(*(j - p)[:2]) for j in J)
def pose_mae(g, t):
    p, _ = pote_em(t); L = MAE; dentro = CORTE[2] - 1e-6 <= t < CORTE[4] - 1e-6; sai = su([(8.95, 0), (9.6, 1)])(t); tap = sum(math.sin(math.pi * max(0, min(1, (t - a) / .22))) for a in (8.25, 8.58)) * .028; g.em_pe(t, L.pos if dentro else FORA, L.giro, frente=su([(5.5, 14), (6.9, 27), (7.9, 41), (8.9, 38), (9.7, 10)])(t), cabeca=(-20 - 14 * su([(6.9, 0), (7.9, 1), (8.9, 1), (9.7, 0)])(t), 10, 0), vivo=.7)
    if not dentro: [g.solto(l) for l in 'lr']; return
    sol = su([(8.02, 0), (8.22, 1)])(t)
    cima = su([(7.56, 0), (7.80, 1)])(t)
    for l, s in LADOS:
        e = L.E * s; M0 = g.M.copy(); tp = p[2] + .1315 + (.034 * tap if l == 'r' else 0) + .012 * sol * (l == 'l'); c = p + e * .066 - L.F * (.105 + .02 * sol + .30 * sai) + Z * (.1315 + .034 + .10 * sai) + e * .05 * sai; assenta(g, l, c + Z * (tp - p[2] - .1315), un(e * .8 - Z * .7 - L.F * .3), un(L.F * .97 - e * .10 - Z * .06), un(-Z - e * .10), MANSA, tp + .10 * sai + .035 * math.sin(math.pi * cima), folga=.009)
        if cima < 1: Mc = g.M.copy(); g.M = M0; abraca(g, l, p, e, L.F, .0885, .126); g.M = __import__('captura').mistura(g, g.M.copy(), Mc, cima)
        round(t * 24) in (150, 185, 200) and print('MAE', l, round(t, 2), 'falta', np.round(g.P('hand_' + l) - c, 3))
@E.cena('b14', QB)
def b14(cache):
    N = QB; T = N / 24; s, R, TP = quarto_mala(N, [(f, alca_tampa(f / 24)) for f in range(N)]); ML.arruma(R, camisa=False); q.PAI[0] = None; cam = ML.dobrada('rp_verm', .214, .29, .040, ML.VERM, 2, 3); pt = ML.pote(); aj = lambda f: (f / 24)
    for f in range(N):
        p, g = camisa_em(f / 24); m = Matrix.Rotation(math.radians(g), 3, 'X'); cam.location = Vector(p) - m @ Vector((0, 0, .020)); cam.rotation_euler = (math.radians(g), 0, math.radians(1.5 * su([(3.2, 0), (4.05, 1)])(f / 24))); p, g = pote_em(f / 24); pt.location = p; pt.rotation_euler = (math.radians(.5 * g), 0, math.radians(122)); f < FC[2] and setattr(pt, 'location', (MX, MY, -3));   # escondido embaixo do chão, nunca encolhido: o motor mede a nitidez da textura no 1º quadro
        [o.keyframe_insert(c, frame=f) for o in (cam, pt) for c in ('location', 'rotation_euler', 'scale')]
    ML.viva(('pt_', 'mt_', 'rp_verm'))
    M = K.Gente('mae_au', (*MAE.pos, 0), MAE.giro, altura=1.64, sem=('cabelo',)); M.gravar(0, N - 1, lambda t: pose_mae(M, t))
    for f in range(N):
        for o in M.O.values(): o.hide_render = False
    A = E.ator((*ELE.pos, 0), ELE.giro); A.gravar(0, N - 1, lambda t: pose_ele(A, ELE, t)); RO = [Vector(olhos(A, ELE, lambda A_, t: pose_ele(A_, ELE, t), f / 24)) for f in range(0, N)]
    chaves(A, 'pisca', [(0, 0), (.85, 0), (.93, 1), (1.05, 0), (2.02, 0), (2.10, 1), (2.24, .30), (3.2, .32), (4.9, .30), (4.98, 1), (5.1, .15), (6.0, .28), (6.25, .22), (7.05, .30), (7.13, 1), (7.26, .30), (8.3, .30), (8.45, .10), (8.53, 1), (8.66, 0), (9.6, 0), (10.0, .22), (10.28, .35), (10.42, .96), (11.05, .96), (11.25, .18), (11.6, .1), (12.4, .2), (14.4, .15)])
    sorri = [(0, .06), (.9, .12), (1.6, .46), (3.2, .40), (5.7, .30), (6.2, .34), (7.4, .40), (8.0, .42), (9.5, .45), (10.05, .92), (11.0, .86), (11.9, .42), (14.4, .40)]; chaves(A, 'mouth-corner-puller', sorri); chaves(A, 'bochecha', [(t, .75 * v) for t, v in sorri]); chaves(A, 'boca', [(0, .05), (1.5, .03), (6.2, .06), (6.7, .10), (7.6, .05), (9.6, .06), (10.05, .34), (10.5, .26), (10.8, .32), (11.3, .10), (12.2, .03), (14.4, .03)])
    for n in ('eyebrows-left-up', 'eyebrows-right-up'): chaves(A, n, [(0, .15), (.9, .28), (1.7, .22), (2.4, .05), (6.0, .1), (6.4, .22), (7.4, .10), (8.7, .30), (9.6, .15), (10.1, .0), (11.4, .10), (12.2, .05), (14.4, .1)])
    for t, p in [(0, (MX - 1.1, 4.4, 1.75)), (1.75, (MX - 1.0, 4.4, 1.7)), (2.1, (MX - .1, MY, TOPO + .2)), (5.7, (MX - .19, MY - .05, TOPO + .15)), (6.0, tuple(pote_em(6.05)[0] + Z * .08)), (6.9, tuple(pote_em(6.9)[0] + Z * .08)), (7.7, tuple(pote_em(7.7)[0] + Z * .1)), (8.4, tuple(pote_em(8)[0] + Z * .1)), (8.75, (MAE.pos[0] - .02, MAE.pos[1] + .18, 1.50)), (10.4, (MAE.pos[0] - .02, MAE.pos[1] + .18, 1.50)), (10.8, (MX, MY, TOPO + .3)), (11.3, (MAE.pos[0], MAE.pos[1] + .15, 1.5)), (11.9, (MX, MY, TOPO + .3)), (14.4, (MX, MY, TOPO + .2))]: A.olhar(int(t * 24), p)
    A.estado(0, 0, .1); os.environ.get('SEM_PANO') or A.vestir(cache + '/b14m.pc2'); A.ligar()
    reb = E.preenche('reb', (1.9, 3.6, 1.75), (.75, 2.3, 1.1), 7, 1.0)
    for t, w in ((0, 2.2), (.35, 2.2), (1.0, 11), (3.2, 11), (3.25, 8.5), (14.4, 8.5)): reb.data.energy = w; reb.data.keyframe_insert('energy', frame=int(t * 24))
    f0 = list(FC)
    for f in range(N):
        t = f / 24; i = max(k for k in range(5) if f >= f0[k]); k = (t - CORTE[i]) / (CORTE[i + 1] - CORTE[i]); r = RO[f]; mx = sum(RO[max(f0[i], f - 9):min(f0[i + 1], f + 10)], Vector()) / len(RO[max(f0[i], f - 9):min(f0[i + 1], f + 10)])
        if i == 0: p, a, l, ab, fo = V(MX + .12 - .05 * k, 3.46 - .10 * k, 1.33), mx * .8 + RO[0] * .2 + V(0, 0, -.075), 50, 3.2, r
        elif i == 1: p, a, l, ab, fo = V(2.12 - .08 * k, 3.30, 1.36 - .02 * k), V(MX - .10, 2.60, .93), 31, 4.5, Vector(camisa_em(t)[0])
        elif i == 2: p, a, l, ab, fo = V(1.86 - .10 * k, 3.13 - .03 * k, 1.34 - .03 * k), V(MX + .035, 2.63, .985 - .02 * k), 35, 4.5, V(MX, MY - .05, TOPO + .2)
        elif i == 3: p, a, l, ab, fo = V(MX + .36 - .03 * k, 3.18 - .06 * k, 1.17), mx + V(0, 0, -.045), 55, 3.0, r
        else: p, a, l, ab, fo = V(MX + .34 - .16 * k, 1.90 + .12 * k, 1.86 - .02 * k), V(MX + .02, MY - .03, TOPO + .20), 30 + 5 * k, 5, V(MX, MY - .05, TOPO + .22)
        E.cam(f, p, a, l, (Vector(fo) - p).length, ab)
    E.corta(*f0[1:-1])
