"""t20 (vender a torre de novo), t21 (a polícia), t22 (Estados Unidos), t23 (o gângster), t24 (tem gente que chama), t25 (o maior golpista; emenda com o t1)"""
import os
from base import *
import cenarios as K, quarto as q, poses as PO
from cenas_a import notas, vitrine, swing, TW, TG, cam_laco, maos_pra_cima
from cenas_b import maco, lado, ouro
from cenas_c import anda_
from captura import mistura
sys.path.append(AQ + '/../../bolha_de_ar/blender') if AQ + '/../../bolha_de_ar/blender' not in sys.path else 0
N20 = n_('t20')
@E.cena('t20', N20)
def t20(cache):
    """ele volta andando; a etiqueta VENDIDA rodopia e vira VENDE-SE"""
    s, on = vitrine(N20, tag=False); vo, te, no = pal('t20', 'voltou'), pal('t20', 'tentou'), pal('t20', 'novo'); A = terno('conde', (1.9, -.35, 0), 0); e = A.OLHO.z; tam = .60; h = tam * 520 / 900
    m = K.cor('corda_t', (226, 206, 160), .8); ps = V(TG.x, TG.y + .10, TG.z + .26); q.tubo('laco_t', [(TW.x + math.sin(k) * .145, TW.y + math.cos(k) * .145, TG.z + .27 + .02 * math.cos(k)) for k in np.linspace(0, 2 * math.pi, 41)[:-1]], .006, m, ciclico=True); v = etiqueta('vendida', tam); [D.objects.remove(o, do_unlink=True) for o in list(v.children) if o.name.startswith('etq_v')]; b = K.quadro('etq_v', tam, h, K.foto('et_vendese', TX + 'vendese.png', .7, .25), rot=(0, 0, 180), curva=-.012); b.parent = v; b.location = (0, .004, -h / 2 - .012)
    giro = lambda f: 540 * sm((f - no + 11) / 13) + (16 * math.exp(-(f - no - 2) / 6) * math.sin((f - no - 2) * .8) if f > no + 2 else 0); on = lambda f: V(ps.x + .035 * math.sin(f * .17), TG.y - .02, ps.z - .29)
    for f in range(N20): K.anima(v, f, on(f) + V(0, 0, .030), (0, -swing(f, 5), giro(f)))
    cordao('fio_t', lambda f: bez(V(ps.x, TW.y - .14, TG.z + .27), V(ps.x, TG.y + .10, TG.z + .34), on(f) + V(0, 0, .10), on(f) + V(0, -.004, .004), 12), .004, m); P = [(1.95, -.30), (.34, -.12)]; Tp = 1.61 / 1.35
    def pose(t):
        f = t * 30
        if t < Tp: anda_(A, t, P, 1.35, .62, frente=4, cab=(3, 18, 0), amp=20)
        else: pose_pe(A, t, pos=(.34, -.12), giro=lerp(-94, -14, sm((t - Tp) / .33)), frente=3, cabeca=(3, 14 * math.sin(f * .2), 4), vivo=.8); [A.solto(l, abre=11, frente=4, dobra=24, afasta=4) for l in 'lr']
        k = sm((f - no + 14) / 9) * (t >= Tp)
        if k > 0: Ma = A.M.copy(); A.braco('r', np.array([.00, -.42, 1.26 + .02 * math.sin(f * .3)]), un(np.array([-.75, .3, -.6])), un(np.array([-.75, -.25, .45])), un(np.array([-.2, -.8, .5])), pose=PO.ABERTA, ombro=8); A.M = mistura(A, Ma, A.M, k)
    A.gravar(0, N20 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.4, mouth_corner_puller=.8)), (no - 6, x_(sobe=.5, mouth_corner_puller=.8)), (no + 3, x_(sobe=1, mouth_corner_puller=1.2, mouth_open=.12)), (N20 - 1, x_(sobe=.8, mouth_corner_puller=1.2))]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(-1, -.3, 1.4)), (no - 10, TG), (no + 2, V(.2, -2.4, 1.5)), (N20 - 1, V(.2, -2.4, 1.5)))]; A.ligar()
    cam_(N20, cv([(0, V(-1.15, -2.45, .55)), (30, V(-.10, -2.75, 1.05)), (no - 4, V(-.35, -1.75, 1.36)), (N20 - 1, V(-.30, -1.62, 1.42))]), cv([(0, V(.45, 0, 1.25)), (28, V(.10, 0, 1.28)), (no - 2, V(-.24, 0, 1.44)), (N20 - 1, V(-.12, 0, 1.45))]), cv([(0, 30), (N20 - 1, 34)]), ab=9, inclina=cv([(0, 9), (30, -4), (N20 - 1, 5)]))
N21 = n_('t21')
@E.cena('t21', N21)
def t21(cache):
    """dois guardas de quepe vêm marchando na alameda; um apita e aponta"""
    s = paris(torre_x=-14, torre_y=165); VEL = 1.9; ch, po = pal('t21', 'chamaram'), pal('t21', 'polícia'); y = lambda f: -VEL * f / 30
    B = terno('conde', (-.62, .55, 0), 0, chap=False, roupa='roupa_p'); quepe(B); bigode(B); B.gravar(0, N21 - 1, lambda t: anda_(B, t + .32, [(-.62, .55), (-.60, -2), (-.62, -9)], VEL, .74, frente=6, cab=(2, 6, 0), amp=20), pre=0, segura=0); vira_malha(B, 'guarda2', 'roupa_p', x_(desce=.8))
    A = terno('chefao', (.32, 0, 0), 0, chap=False, roupa='roupa_p'); quepe(A); e = A.OLHO.z
    def pose(t):
        f = t * 30; anda_(A, t, [(.32, 0), (.30, -2), (.32, -9)], VEL, .76, frente=7, cab=(3, -4, 0), amp=20); k = sm((f - ch + 2) / 7)
        if k > 0: Ma = A.M.copy(); o = A.P('upperarm_r'); A.braco('r', o + np.array([-.10, -.49 - .02 * math.sin(f), -.05 + .03 * math.sin(f * .6)]), un(np.array([-.6, .2, -.75])), un(np.array([-.06, -1, .10])), un(np.array([.5, .05, -.85])), pose=dict(index=(4, 4, 2), middle=(76, 88, 50), ring=(80, 90, 52), pinky=(80, 88, 50), polegar=.8), ombro=8); A.M = mistura(A, Ma, A.M, k)
    A.gravar(0, N21 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(desce=.6)), (ch, x_(desce=.8, aperta=.3, mouth_open=.35)), (po + 3, x_(desce=.9, aperta=.3, mouth_open=.15)), (N21 - 1, x_(desce=.9, aperta=.3))]); A.estado(0, .2, 0); [A.olhar(f, V(.45, y(f) - 3, 1.6)) for f in range(0, N21, 4)]; A.ligar()
    cam_(N21, lambda f: V(cv([(0, 1.25), (22, .55), (N21 - 1, -.25)])(f), y(f) + cv([(0, -3.0), (22, -2.1), (N21 - 1, -1.75)])(f), cv([(0, .35), (24, 1.05), (N21 - 1, 1.35)])(f)), lambda f: V(cv([(0, -.15), (N21 - 1, .12)])(f), y(f), cv([(0, 1.35), (N21 - 1, 1.46)])(f)), cv([(0, 27), (N21 - 1, 31)]), ab=9, inclina=cv([(0, 10), (N21 - 1, -6)]), foco=lambda f: V(.3, y(f) - .1, 1.6))
N22 = n_('t22')
@E.cena('t22', N22)
def t22(cache):
    """o navio passa pela Estátua da Liberdade"""
    from barco import oceano
    s = K.novo(.3, neblina=.0005, cor_neblina=(.66, .78, .90), ceu='kloofendal_48d_partly_cloudy_puresky', forca=1.2, giro=70, sol=5.4, sol_cor=(1, .92, .78), sol_dir=(-.62, .50, -.50)); s['expo'] = .15; E.AJUSTE[:] = [2.0, 0, .0005, .66, .78, .90, .55, 1]; oceano(0, (0, 10), 1.7, (14, 84, 120)); pe = K.tx('large_sandstone_blocks', 9, 'pedestal', .8); X = V(34, 95, 0); q.caixa('ilha', (X.x, X.y, 1.0), (64, 64, 5), pe, bisel=.4); q.caixa('forte', (X.x, X.y, 6), (44, 44, 7), pe, bisel=.3); [q.caixa('ped', (X.x, X.y, z), (w, w, h), pe, bisel=.25) for z, w, h in ((13, 22, 8), (23, 17, 14), (31.5, 20, 4))]
    lib = fundido(GL + 'liberdade.glb', 'liberdade', q.mat('cobre', (118, 178, 158), .55, .1)); P = np.array([(lib.matrix_world @ V(*c))[:] for c in lib.bound_box]); lo, hi = P.min(0), P.max(0); k = 46 / (hi[2] - lo[2]); lib.scale = (k,) * 3; c = (lo + hi) / 2; lib.rotation_euler = (0, 0, math.radians(GL_ := -75)); lib.location = (X.x - c[0] * k, X.y - c[1] * k, 33.4 - lo[2] * k)
    v, M = importa(GL + 'navio.glb', 'navio'); [D.objects.remove(o, do_unlink=True) for o in M if o.name.startswith('Ship_Names')]; M = [o for o in D.objects if o.type == 'MESH' and any(p == v for p in (o.parent, getattr(o.parent, 'parent', None), getattr(getattr(o.parent, 'parent', None), 'parent', None)))]; Q = np.concatenate([np.array([(o.matrix_world @ V(*c))[:] for c in o.bound_box]) for o in M]); print('NAVIO', Q.min(0).round(1), Q.max(0).round(1)); cx = (Q.min(0) + Q.max(0)) / 2; comp = np.ptp(Q, axis=0); ax = 90 if comp[1] > comp[0] else 0
    for f in range(N22): t = f / 30; K.anima(v, f, (-54 + 8 * t, 226 - 18 * t, -15 + .4 * math.sin(t * 1.4)), (.6 * math.sin(t * 1.2), .5 * math.sin(t), ax - 192 + 118))
    cam_(N22, cv([(0, V(-14, 6, 5)), (N22 - 1, V(8, 14, 17))]), cv([(0, V(6, 95, 42)), (N22 - 1, V(11, 95, 40))]), cv([(0, 26), (N22 - 1, 29)]), ab=16, inclina=cv([(0, -9), (N22 - 1, 5)]))
N23 = n_('t23')
@E.cena('t23', N23)
def t23(cache):
    """garagem de Chicago: o gângster entrega o dinheiro e o golpista olha para nós"""
    s = K.novo(.14, ceu='lythwood_room', forca=1.1); s['expo'] = .30; ti = K.tx('red_brick', 1.5, 'tijolo', .85); K.sala(-4.2, 4.2, -4, 4.2, 4.0, ti, K.tx('concrete_floor_worn_001', 2.4, 'piso_g', .45), K.cor('teto_g', (196, 190, 180), .9), abertas=('y0',)); K.quadro('placa_g', 3.4, 3.4 * GP, K.foto('placa_g', TX + 'garagem.png', .6, .3), (0, 4.17, 3.05)); v, M = importa(GL + 'carro.glb', 'carro'); bpy.context.view_layer.update(); Q = np.concatenate([np.array([(o.matrix_world @ V(*c))[:] for c in o.bound_box]) for o in M]); cx = (Q.min(0) + Q.max(0)) / 2; comp = np.ptp(Q, axis=0); print('CARRO', Q.min(0).round(2), Q.max(0).round(2)); v.rotation_euler = (0, 0, math.radians(74)); v.location = (-.75, 2.35, -Q.min(0)[2]); cr = q.mat('cromo', (196, 200, 206), .16, 1); [o.data.materials.__setitem__(i, cr) for o in M for i, x in enumerate(o.data.materials) if x and x.name.split('.')[0] in ('Metallic', 'aloominum', 'mirror', 'mesh')]; [K.modelo('hanging_industrial_lamp', (x, .8, 4.0)) for x in (-1.6, 1.6)]
    for j, (x, y_, z) in enumerate(((2.7, 3.2, 0), (3.35, 2.9, 0), (2.95, 3.1, .56))): q.caixa('caixote', (x, y_, z + .28), (.62, .52, .55), K.tx('coated_pine', .8, 'caixote', .7), bisel=.01)
    K.luz('l_t', 'area', (0, -.4, 3.7), 330, (1, .88, .70), (0, .2, 1), 1.6, reflete=False); K.luz('l_f', 'area', (-1.2, -3.2, 2.4), 210, (1, .95, .90), (0, 0, 1.3), 1.4, reflete=False); K.luz('l_c', 'area', (2.8, 1.6, 2.8), 130, (.62, .80, 1), (0, 1.0, 1.2), 1.2, reflete=False)
    en, al = pal('t23', 'enganou'), pal('t23', 'al'); pg, pc = V(-.52, 0, 0), V(.50, .02, 0); m = V(0, -.16, 1.20); LG, LC = PO.Lugar(pg, 82), PO.Lugar(pc, -72); w = maco('mg'); w.scale = (1, 1, .38)
    NW = np.array([.08, -.74, .67]); pegou = en + 10; Cm = lambda f: m + V(-.16, .02, -.02) * (1 - sm((f - 2) / 9)) + (V(.16, .03, .05) * sm((f - pegou) / 8))
    for f in range(N23): K.anima(w, f, Cm(f) - V(*NW) * .007, (48 + 4 * math.sin(f * .3), 0, 6))
    G = terno('chefao', pg, 82)
    def pg_(t):
        f = t * 30; k = 1 - sm((f - pegou - 1) / 9); pose_pe(G, t, pos=pg[:2], giro=82, frente=4 + 3 * k, cabeca=(6, 0, 0), vivo=.8); [G.solto(l, abre=13, frente=5, dobra=24, afasta=6) for l in 'lr']; Ma = G.M.copy(); PO.pinca(G, LG, 'r', np.array((Cm(min(f, pegou)) + V(-.078, 0, 0))[:]), un(np.array([1, 0, .05])), un(NW), eixo=tuple(-NW), cot=.5, ombro=4, diz='g'); G.M = mistura(G, Ma, G.M, k)
    G.gravar(0, N23 - 1, pg_, pre=0, segura=0); vira_malha(G, 'gangster', 'roupa', x_(sobe=.2, mouth_corner_puller=.7)); A = terno('conde', pc, -72); e = A.OLHO.z
    def pose(t):
        f = t * 30; k = sm((f - en + 4) / 10); z = sm((f - al - 2) / 9); pose_pe(A, t, pos=pc[:2], giro=-72, frente=4, cabeca=(6 - 2 * z, 58 * z, 5 * z), vivo=.8); [A.solto(l, abre=13, frente=6, dobra=24, afasta=6) for l in 'lr']; Ma = A.M.copy(); PO.pinca(A, LC, 'l', np.array((Cm(max(f, pegou)) + V(.078, 0, 0))[:]), un(np.array([-1, 0, .05])), un(NW), eixo=tuple(-NW), cot=.5, ombro=4, diz='c'); A.M = mistura(A, Ma, A.M, k)
    A.gravar(0, N23 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.3, mouth_corner_puller=.5)), (al, x_(sobe=.4, mouth_corner_puller=.7)), (al + 11, x_(sobe=.9, mouth_corner_puller=1.3)), (N23 - 1, {**x_(sobe=.6, mouth_corner_puller=1.3), 'eyebrows_right_up': 1.0})]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(-.5, -.05, 1.62)), (al, V(-.5, -.05, 1.62)), (al + 7, V(-.10, -2.2, 1.60)), (N23 - 1, V(-.10, -2.0, 1.60)))]; A.ligar()
    cam_(N23, cv([(0, V(-1.35, -2.30, 1.10)), (24, V(-.35, -1.95, 1.42)), (N23 - 1, V(.12, -1.15, 1.56))]), cv([(0, V(0, 0, 1.30)), (24, V(0, 0, 1.32)), (N23 - 1, V(.34, 0, 1.52))]), cv([(0, 28), (24, 32), (N23 - 1, 36)]), ab=9, inclina=cv([(0, -9), (26, 3), (N23 - 1, -4)]), foco=cv([(0, V(-.4, 0, 1.5)), (24, V(0, -.1, 1.3)), (N23 - 1, V(.42, -.05, 1.6))]))
GP = (lambda im: im[1] / im[0])(tuple(int.from_bytes(open(TX + 'garagem.png', 'rb').read(24)[a:a + 4], 'big') for a in (16, 20)))
N24 = n_('t24')
def chuva(N, n, c=(0, 0), r0=1.6, semente=8, larg=.21):
    """notas caindo devagar, balançando"""
    def tr(k, f, R): v = .55 + .35 * R[0]; z = 3.2 - ((R[1] * 3.2 + v * (f / 30 + 1)) % 3.2); a = 6.28 * R[2]; d = r0 * (.45 + .75 * R[3]); return V(c[0] + math.cos(a) * d + .10 * math.sin(f * .16 + 6 * R[4]), c[1] + math.sin(a) * d, z)
    return notas(N, n, tr, larg, semente, 'nc')
@E.cena('t24', N24)
def t24(cache):
    """de baixo para cima: braços abertos na chuva de dinheiro"""
    s = azul(1.1, (0, 0, 1.5)); chuva(N24, 40); A = terno('conde', (0, 0, 0), 0); e = A.OLHO.z; ch = pal('t24', 'chama')
    def pose(t): f = t * 30; k = sm((f + 1) / 13); pose_pe(A, t, frente=1 - 5 * k, cabeca=(4 - 9 * k, 10 * math.sin(f * .2), 4 * k), vivo=.8); maos_pra_cima(A, t, k, (0, 0), 1.26, .46)
    A.gravar(0, N24 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.5, mouth_corner_puller=.9)), (12, x_(sobe=.9, mouth_corner_puller=1.3, mouth_open=.2)), (N24 - 1, x_(sobe=.8, mouth_corner_puller=1.3, mouth_open=.14))]); A.estado(0, 0, 0); A.olhar(0, V(.2, -2.4, 1.8)); A.ligar(); cam_(N24, cv([(0, V(.85, -1.55, .45)), (N24 - 1, V(-.35, -1.95, 1.05))]), cv([(0, V(0, 0, 1.45)), (N24 - 1, V(0, 0, 1.38))]), cv([(0, 27), (N24 - 1, 30)]), ab=9, inclina=cv([(0, 11), (N24 - 1, -5)]), foco=lambda f: V(0, -.1, 1.5))
N25 = n_('t25')
@E.cena('t25', N25)
def t25(cache):
    """a mesma loja do começo: ele ajeita o chapéu com o dedo, pisca, e a câmera mergulha na etiqueta (emenda no t1)"""
    s, on = vitrine(N25, balanco=lambda f: swing(f, 7, N25)); A = terno('conde', (.30, -.02, 0), -8); e = A.OLHO.z; mg, hi, po = pal('t25', 'maior'), pal('t25', 'história'), pal('t25', 'porque'); w = maco('mt'); w.scale = (1, 1, .38); L = PO.Lugar((.30, -.02, 0), -8); K.luz('l_r', 'area', (.9, -1.7, e + .2), 16, (1, .95, .88), (.3, -.1, e - .1), .7, reflete=False)
    Cw = lambda f: V(.40 + .015 * math.sin(f * .35), -.40, 1.24 + .035 * abs(math.sin(f * .30)))
    for f in range(N25): K.anima(w, f, Cw(f), (62, 0, 8 + 6 * math.sin(f * .35)))
    def pose(t):
        f = t * 30; k = sm((f - po + 14) / 11); pose_pe(A, t, pos=(.30, -.02), giro=-8, frente=2, cabeca=(3 + 3 * math.sin(f * .26), -6 + 8 * math.sin(f * .13) - 16 * k, 5 * math.sin(f * .17)), vivo=.8); n = np.array((Matrix.Rotation(math.radians(8), 3, 'Z') @ Matrix.Rotation(math.radians(62), 3, 'X') @ V(0, 0, 1))[:]); A.solto('r', abre=13, frente=6, dobra=24, afasta=6); PO.pinca(A, L, 'l', np.array(Cw(f)[:]) + n * .007 + np.array([.080, 0, 0]), un(np.array([-.85, -.25, .4])), un(np.array([-.2, .95, .1])), eixo=tuple(n), cot=.7, ombro=4, diz='t'); Ma = A.M.copy(); A.braco('r', np.array([-.05, -.30, 1.24 + .02 * math.sin(t * 3)]), un(np.array([-.75, .3, -.6])), un(np.array([-.8, -.35, .3])), un(np.array([-.2, -.75, .6])), pose=PO.ABERTA, ombro=8); A.M = mistura(A, Ma, A.M, k)
    A.gravar(0, N25 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.5, mouth_corner_puller=1.0)), (mg, x_(sobe=.9, mouth_corner_puller=1.2, mouth_open=.10)), (hi, x_(sobe=.6, mouth_corner_puller=1.2)), (N25 - 1, x_(sobe=.4, mouth_corner_puller=1.0))]); pi = hi + 3; [A.cara(f, eye_left_closure=v) for f, v in ()]; A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(.2, -2.4, 1.6)), (po - 10, V(.2, -2.4, 1.6)), (po, TG), (N25 - 1, TG))]; A.ligar(); c0, a0, l0, i0 = cam_laco(0); U = N25 - 1
    cam_(N25, cv([(0, V(1.05, -1.55, 1.25)), (24, V(.45, -1.75, 1.45)), (po - 8, V(-.05, -1.95, 1.45)), (U - 5, c0 + V(0, -.05, 0)), (U, c0)]), cv([(0, V(.22, 0, 1.40)), (24, V(.16, 0, 1.44)), (po - 8, V(-.10, 0, 1.42)), (U - 6, a0), (U, a0)]), cv([(0, 33), (po - 8, 32), (U - 3, l0), (U, l0)]), ab=9, inclina=cv([(0, 9), (26, -5), (po - 8, 3), (U - 4, i0), (U, i0)]))
