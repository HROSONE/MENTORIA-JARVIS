"""Cenas b01 a b09: o parque, a equipe de TV e o braço que quebrou"""
from base import *
from lugares import *
import atuar
S_ = dict(mouth_open=.95, eyebrows_left_inner_up=.6, eyebrows_right_inner_up=.6)
moca = BB.BG.moca if hasattr(BB, 'BG') and hasattr(BB.BG, 'moca') else BE.BG.moca
def balanca(N, amp=5):
    """os fantasmas do teto balançam"""
    for k, o in enumerate([o for o in D.objects if o.name.startswith('fant') and o.type == 'EMPTY']):
        g = math.degrees(o.rotation_euler.z); [K.anima(o, f, None, (amp * math.sin(f * .16 + k), amp * .7 * math.cos(f * .13 + 2 * k), g)) for f in range(N)]
def doido(quem='elmer_neon', **k): return boneco(quem, (0, .15, .22), 0, **{**dict(br=bracos_susto, cab=(4, -6, 10), rosto=S_, manga=('r', .15)), **k})
def junta(B, piv, nome='pivo'):
    """todas as peças do boneco num eixo só (para balançar inteiro)"""
    v = q.vazio(nome, tuple(piv)); bpy.context.view_layer.update()
    for o in [o for k, o in B.items() if isinstance(o, bpy.types.Object)] + [x for x in B.get('ossos', []) + B.get('extra', [])]:
        if o.parent is None: o.parent = v; o.matrix_parent_inverse = v.matrix_world.inverted()
    return v
N1 = n_('b01')
@E.cena('b01', N1)
def b01(cache):
    """gancho: o rosto do boneco colado na câmera, que foge para trás e mostra o trem fantasma"""
    s, L = tunel(); pisca(L, N1); balanca(N1); B = doido(); h = B['W']['head']; K.luz('l_ros', 'area', (.45, -1.0, 2.35), 7, (1, .9, .78), h + V(0, -.05, .05), .35, reflete=False)
    cam_(N1, cv([(0, h + V(.16, -.50, .02)), (10, h + V(.10, -.80, .0)), (24, V(-.25, -2.25, 1.45)), (N1 - 1, V(-.42, -2.65, 1.25))]), cv([(0, h + V(0, -.04, .08)), (10, h + V(0, -.04, .04)), (N1 - 1, V(.02, 0, 1.58))]), cv([(0, 34), (N1 - 1, 27)]), ab=7, inclina=cv([(0, -9), (16, 4), (N1 - 1, -2)]))
N2 = n_('b02')
@E.cena('b02', N2)
def b02(cache):
    """raio X: dentro do boneco tem um esqueleto de verdade"""
    s, L = tunel(luzf=.8); pisca(L, N2); B = boneco('elmer_neon', (0, .15, .22), 0, br=bracos_susto, cab=(4, -6, 10)); esqueleto(B); v, w = cristal('pele', (170, 214, 250)), cristal('pano', (150, 196, 246))
    for k in ('corpo', 'jaleco'): B[k].data.materials.clear(); B[k].data.materials.append(v if k == 'corpo' else w)
    [D.objects.remove(o, do_unlink=True) for o in list(D.objects) if o.name.startswith(('boneco_pelo', 'fio_elmer', 'boneco_olho', 'boneco_dentes', 'boneco_ling', 'boneco_muc'))]
    K.luz('l_x', 'area', (0, -1.5, 1.7), 40, (.7, .88, 1), (0, .1, 1.45), .9, reflete=False)
    cam_(N2, cv([(0, V(.95, -2.1, 1.30)), (N2 - 1, V(-.30, -1.15, 1.75))]), cv([(0, V(0, 0, 1.35)), (N2 - 1, V(0, 0, 1.72))]), cv([(0, 30), (N2 - 1, 34)]), ab=9, inclina=cv([(0, 8), (N2 - 1, -5)]))
N3 = n_('b03')
@E.cena('b03', N3)
def b03(cache):
    """a moça passa rindo no carrinho e nem desconfia"""
    s, L = tunel(); pisca(L, N3); balanca(N3); B = doido(); X = cv([(0, -1.75), (N3 - 1, 1.05)]); Y = -1.75; carro_tf(N3, lambda f: ((X(f), Y, .0), (1.1 * math.sin(f * .9), 0, 0))); A = moca((0, 0, 0), 90, casaco=False); Lz = np.array([0, 0, 1.]); PG = {}

    for l in 'lr': PG[l] = pega(A, l, .019)[0]
    def pose(t):
        f = t * 30; x = X(f); A.zera(); hq = np.array([x - .36, Y, .60]); A.gira('pelvis', atuar.rot([0, 0, 1], 90 - A.giro)); A.anda('pelvis', hq - A.P('pelvis')); k = sm((f - 6) / 9); A.tronco(6 + 2 * math.sin(f * .8), 0, 6 * k); A.cabeca(-6 + 5 * math.sin(f * .75), 26 * k - 10, 6 * math.sin(f * .4))
        for l, s_ in (('l', 1), ('r', -1)): A.perna(l, np.array([x + .22, Y + s_ * .13, .40]), un(np.array([1, s_ * .1, .6])), un(np.array([1., 0, 0])), (0, 0, 1))
        for l, s_ in (('l', 1), ('r', -1)): mao_cabo(A, l, np.array([x + .30, Y + s_ * .20, .92]), np.array([0, -s_ * 1., 0]), np.array([0, 0, -1.]), .019, PG[l], np.array([-.5, s_ * .8, -.5]))
    A.gravar(0, N3 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.6, mouth_corner_puller=1.0, mouth_open=.30)), (12, x_(sobe=.8, abre=.4, mouth_corner_puller=1.1, mouth_open=.55)), (20, x_(sobe=.5, aperta=.3, mouth_corner_puller=1.2, mouth_open=.30)), (N3 - 1, x_(sobe=.8, mouth_corner_puller=1.1, mouth_open=.55))]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(2, -2.2, 1.4)), (10, V(X(10) + 1.4, -2.6, 1.4)), (N3 - 1, V(X(N3) + 1.6, -2.6, 1.35)))]; A.ligar(); K.luz('l_moca', 'area', (1.2, -3.4, 2.3), 70, (1, .90, .80), (0, Y, 1.2), .9, reflete=False)
    cam_(N3, cv([(0, V(.95, -3.45, 1.45)), (N3 - 1, V(1.85, -2.95, 1.50))]), cv([(0, V(-.75, -1.2, 1.28)), (N3 - 1, V(.62, -1.35, 1.28))]), cv([(0, 28), (N3 - 1, 31)]), ab=10, inclina=cv([(0, 6), (N3 - 1, -4)]))
PT = {'1': ('00100', '01100', '00100', '00100', '00100', '00100', '01110'), '9': ('01110', '10001', '10001', '01111', '00001', '00001', '01110'), '7': ('11111', '00001', '00010', '00100', '00100', '01000', '01000'), '6': ('01110', '10000', '10000', '11110', '10001', '10001', '01110')}
N4 = n_('b04')
@E.cena('b04', N4)
def b04(cache):
    """1976 aceso em lâmpadas, algarismo por algarismo"""
    s = parque(N4, luzf=.8); f0 = [q_ for t, q_ in LI['b04']['w'] if t.startswith('1976')][0]; C = V(0, 2.4, 2.9); q.caixa('painel', C + V(0, .10, 0), (4.3, .14, 1.75), cor('painel', (104, 18, 38), .45), bisel=.03, seg=3); q.caixa('painel2', C + V(0, .13, 0), (4.5, .10, 1.95), cor('painel_o', (240, 190, 80), .35), bisel=.03, seg=3); [q.torno('perna_p', [(.06, 0), (.06, 2.1), (0, 2.1)], cor('painel_o', (240, 190, 80), .35), 20, (x, 2.5, 0)) for x in (-1.7, 1.7)]; ap = cor('lamp_ap', (88, 60, 50), .4)
    for d, c in enumerate('1976'):
        ac = f0 + d * 5
        for j, li in enumerate(PT[c]):
            for i, b in enumerate(li):
                p = C + V(-1.94 + d * 1.0 + i * .19 + .06, .015, .57 - j * .19); r_ = .058
                if b == '0': continue
                o = lampada(p, (255, 206, 120), r_, 13); a = elips('ap', p, (.05, .05, .05), ap, 12); [(K.anima(o, f, None, None, r_ * v_), K.anima(a, f, None, None, 0.01 if v_ > .5 else 1)) for f, v_ in ((0, .01), (max(1, ac - 1), .01), (ac, 1.35), (ac + 3, 1), (N4 - 1, 1))]
    K.luz('l_pn', 'area', (0, .2, 3.0), 60, (1, .76, .42), (0, 2.4, 2.9), 1.6, reflete=False); cam_(N4, cv([(0, V(-2.6, -4.6, .7)), (14, V(-.6, -2.0, 1.7)), (N4 - 1, V(.40, -.75, 2.6))]), cv([(0, V(.6, 2.4, 4.4)), (14, C + V(.1, 0, .7)), (N4 - 1, C + V(0, 0, .12))]), cv([(0, 24), (N4 - 1, 25)]), ab=10, inclina=cv([(0, 10), (N4 - 1, -3)]))
N5 = n_('b05')
@E.cena('b05', N5)
def b05(cache):
    """a câmera de TV vira e a lente enche a tela"""
    s = fachada(N5); Cx = V(1.7, -5.4, 0); v, M = peca('camera_tv', 1.62, 'z', loc=tuple(Cx), giro=0); d = v['dim']; print('CAMERA', d); [K.anima(v, f, None, (0, 0, lerp(-42, 0, sm(f / 15)))) for f in range(N5)]; A = homem((0, 0, 0), 0, jaleco=False)
    A.gravar(0, N5 - 1, lambda t: (pose_pe(A, t, pos=(2.14, -4.55), giro=0, frente=9, cabeca=(6, -8 + 6 * math.sin(t * 2), 5), vivo=.7), [A.solto(l, abre=14, frente=10, dobra=30, afasta=6) for l in 'lr']), pre=0, segura=0); caras(A, [(0, x_(dentro=.2, aperta=.4)), (16, x_(sobe=.5, mouth_corner_puller=.7))]); A.estado(0, 0, 0); A.olhar(0, V(1.7, -9, 1.5)); A.ligar(); K.luz('l_cv', 'area', (3.5, -8.2, 2.6), 120, (1, .9, .78), (1.7, -5.2, 1.3), 1.0, reflete=False)
    cam_(N5, cv([(0, V(-.2, -8.4, .95)), (13, V(1.2, -8.3, 1.35)), (N5 - 1, V(1.66, -6.62, 1.45))]), cv([(0, V(1.6, -5.0, 1.55)), (N5 - 1, V(1.71, -5.4, 1.45))]), 30, ab=9, inclina=cv([(0, 10), (N5 - 1, -4)]))
N6 = n_('b06')
@E.cena('b06', N6)
def b06(cache):
    """o carrinho entra na boca do fantasma e a câmera vai atrás"""
    s = fachada(N6); Yc = cv([(0, -4.4), (N6 - 1, 2.6)]); carro_tf(N6, lambda f: ((0, Yc(f), .0), (0, 0, 90)), 'carro'); cam_(N6, cv([(0, V(2.0, -8.9, .8)), (15, V(.9, -6.8, 1.5)), (N6 - 1, V(0, -1.9, 1.55))]), cv([(0, V(-.3, 0, 4.1)), (15, V(0, 0, 3.4)), (N6 - 1, V(0, 5, 1.25))]), cv([(0, 23), (N6 - 1, 24)]), ab=11, inclina=cv([(0, -8), (N6 - 1, 5)]))
def tecnico():
    """a calça recolhe 2,5 cm debaixo da camiseta: sem isso o bolso jeans furava o tecido e parecia um remendo"""
    A = homem((0, 0, 0), 90, jaleco=False); o, c = A.O['calca'], A.O['camiseta']; me = o.data; W = o.matrix_world; barra = min((c.matrix_world @ v.co).z for v in c.data.vertices); N_ = [v.normal.copy() for v in me.vertices]; w = [sm(((W @ v.co).z - barra - .035) / .04) * .025 for v in me.vertices]; print('CALCA barra', round(barra, 3), 'recolhidos', sum(x > 0 for x in w), 'de', len(w))
    for X in ([k.data for k in me.shape_keys.key_blocks] if me.shape_keys else [me.vertices]): [setattr(X[i], 'co', X[i].co - N_[i] * w[i]) for i in range(len(w)) if w[i] > 0]
    if me.shape_keys: [setattr(v, 'co', me.shape_keys.key_blocks[0].data[i].co) for i, v in enumerate(me.vertices)]
    return A
def bracado(N, B, A, traj, quebrado=None):
    """o técnico segura o antebraço do boneco com a mão direita"""

    W = B['W']; a, b = np.array(W['lowerarm_r']), np.array(W['hand_r']); ax = un(b - a); return pega(A, 'r', .031)[0], a, b, ax
N7 = n_('b07')
@E.cena('b07', N7)
def b07(cache):
    """o técnico segura o braço e puxa; o boneco inteiro balança"""
    s, L = tunel(enf=True); pisca(L, N7); B = doido(); A = tecnico(); PG, a, b, ax = bracado(N7, B, A, None); piv = junta(B, (0, .15, .22)); px = pal('b07', 'puxou'); pega0 = a + (b - a) * .84
    def puxa(f): return sm((f - px) / 5) * (1 + .22 * math.sin(max(0, f - px - 4) * .9))
    for f in range(N7): K.anima(piv, f, None, (0, -2.6 * puxa(f), 1.5 * puxa(f)))
    def no_piv(p, f): e = math.radians(-2.6 * puxa(f)); g = math.radians(1.5 * puxa(f)); d = np.array(p) - np.array([0, .15, .22]); R = np.array((Matrix.Rotation(g, 3, 'Z') @ Matrix.Rotation(e, 3, 'Y'))); return R @ d + np.array([0, .15, .22]), R @ ax
    def pose(t):
        f = t * 30; k = puxa(f); pose_pe(A, t, pos=(-.90 - .05 * k, -.56), giro=88, frente=14 - 12 * k, cabeca=(8 - 4 * k, 0, 0), vivo=.7); A.solto('l', abre=14, frente=8, dobra=34, afasta=6); M0 = A.M.copy(); c, e = no_piv(pega0, f); mao_cabo(A, 'r', c, -e, np.array([0, 0, -1.]), .031, PG, np.array([-.5, -.5, -.6])); w = sm((f + 1) / 6)
        if w < 1: from captura import mistura; A.M = mistura(A, M0, A.M, w)
    A.gravar(0, N7 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.4)), (px - 2, x_(desce=.5, aperta=.3)), (px + 6, x_(desce=.8, aperta=.5, mouth_retraction=.6)), (N7 - 1, x_(desce=.5, aperta=.3, mouth_retraction=.4))]); A.estado(0, 0, 0); A.olhar(0, V(*b)); A.ligar(); K.luz('l_tec', 'area', (-1.5, -2.2, 2.3), 48, (1, .90, .78), (-.8, -.5, 1.5), .6, reflete=False)
    cam_(N7, cv([(0, V(.95, -2.6, 1.95)), (px + 4, V(-.15, -2.35, 1.6)), (N7 - 1, V(-.55, -1.75, 1.45))]), cv([(0, V(-.45, -.2, 1.55)), (N7 - 1, V(-.52, -.32, 1.52))]), cv([(0, 27), (N7 - 1, 29)]), ab=9, inclina=cv([(0, -7), (N7 - 1, 5)]))
N8 = n_('b08')
@E.cena('b08', N8)
def b08(cache):
    """CRAC: o antebraço sai na mão dele"""
    s, L = tunel(); pisca(L, N8); B = doido(); quebra(B, 'r', .50); A = tecnico(); PG, a, b, ax = bracado(N8, B, A, None); O = np.array(B['quebra']); m = B['mao']; cr = pal('b08', 'quebrou') - 4; g0 = a + (b - a) * .84; piv = junta({k: v for k, v in B.items() if k != 'mao'}, (0, .15, .22)); K0 = lambda f: math.exp(-max(0, f - cr) * .16) * math.sin(max(0, f - cr) * .9) * (f >= cr)
    for f in range(N8): K.anima(piv, f, None, (0, -2.6 * (f < cr) + 3.2 * K0(f), 0))
    q0 = Matrix.Rotation(rad(-2.6), 3, 'Y'); base_ = lambda p: np.array(q0 @ V(*(np.array(p) - [0, .15, .22]))) + np.array([0, .15, .22])
    def T(f):
        k = sm((f - cr) / 6); u = max(0, f - cr); d = np.array([-.24 * k, -.16 * k, .10 * k + .012 * math.sin(u * .35)]); R = Matrix.Rotation(rad(-16 * k), 3, 'X') @ Matrix.Rotation(rad(18 * k), 3, 'Y') @ q0; return R, d
    gb = base_(g0)
    for f in range(N8):
        R, d = T(f); p = np.array(R @ V(*(O - g0))) + gb + d; e = R.to_euler(); K.anima(m, f, tuple(p), tuple(math.degrees(x) for x in e))
    def pose(t):
        f = t * 30; k = sm((f - cr) / 6); R, d = T(f); pose_pe(A, t, pos=(-.95 - .10 * k, -.56 - .05 * k), giro=88, frente=2 - 9 * k, cabeca=(4 + 6 * k, 0, 0), vivo=.7); A.solto('l', abre=14 + 16 * k, frente=8, dobra=34 + 26 * k, afasta=6); mao_cabo(A, 'r', gb + d, -np.array(R @ V(*ax)), np.array(R @ V(0, 0, -1)), .031, PG, np.array([-.5, -.5, -.6]))
    A.gravar(0, N8 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(desce=.7, aperta=.4, mouth_retraction=.5)), (cr - 1, x_(desce=.7, aperta=.4, mouth_retraction=.5)), (cr + 5, x_(sobe=1, dentro=.6, abre=1.1, mouth_open=.75)), (N8 - 1, x_(sobe=1, dentro=.8, abre=1.1, mouth_open=.55))]); A.estado(0, 0, 0); A.olhar(0, V(*b)); A.olhar(N8 - 1, V(*b) + V(-.2, 0, .1)); A.ligar(); K.luz('l_tec', 'area', (-1.5, -2.2, 2.3), 48, (1, .90, .78), (-.8, -.5, 1.5), .6, reflete=False)
    r = np.random.default_rng(3); mc = cor('casca_n', (226, 110, 40), .7)
    for i in range(26):
        o = q.caixa('casca', (0, 0, 0), (r.uniform(.006, .018), r.uniform(.005, .014), .002), mc if i % 3 else cor('po_c', (150, 116, 86), .9), bisel=0); ve = r.normal(0, .6, 3) + np.array([-.3, -.5, .9]); gi = r.uniform(-900, 900, 3)
        for f in range(N8): u = (f - cr) / 30; K.anima(o, f, tuple(O + ve * u + np.array([0, 0, -4.9]) * u * u) if u > 0 else (0, 0, -9), tuple(gi * max(0, u)))
    cam_(N8, cv([(0, V(-.95, -1.75, 1.95)), (cr, V(-.80, -1.55, 1.70)), (N8 - 1, V(-.62, -2.15, 1.55))]), cv([(0, V(-.50, -.35, 1.45)), (N8 - 1, V(-.72, -.40, 1.55))]), cv([(0, 33), (cr, 36), (N8 - 1, 30)]), ab=9, inclina=cv([(0, 8), (N8 - 1, -6)]))
N9 = n_('b09')
@E.cena('b09', N9)
def b09(cache):
    """a lanterna passa pelo toco: dentro tem osso"""
    s, L = tunel(luzf=.55, enf=False); B = doido(); quebra(B, 'r', .50); O, ax = V(*B['quebra']), V(*B['eixo']); D.objects.remove(B['mao'], do_unlink=True); lado_ = ax.cross(V(0, 0, 1)).normalized(); os_ = pal('b09', 'osso'); g = K.luz('l_lant', 'area', O + ax * .55 + V(-.3, 0, .25), 9, (1, .93, .80), O, .10, reflete=True)
    for f in range(N9): k = sm((f - 6) / 20); g.location = O + ax * .55 + lado_ * lerp(-.55, .18, k) + V(0, 0, lerp(.45, .16, k)); g.rotation_euler = (O + V(0, 0, 0) - g.location).to_track_quat('-Z', 'Y').to_euler(); g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_euler', frame=f)
    cam_(N9, cv([(0, O + ax * .62 + lado_ * .42 + V(0, 0, .22)), (os_, O + ax * .28 + lado_ * .10 + V(0, 0, .09)), (N9 - 1, O + ax * .19 + lado_ * -.03 + V(0, 0, .04))]), cv([(0, O - ax * .06), (N9 - 1, O)]), cv([(0, 42), (N9 - 1, 48)]), ab=11, inclina=cv([(0, 12), (N9 - 1, -8)]))
