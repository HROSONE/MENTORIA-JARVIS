"""c7 a c10: os capacetes que se apagam, a bolha de ar, três dias no escuro, a garrafa"""
from barco import *
N7 = n_('c7')
@E.cena('c7', N7)
def c7(cache):
    s = mar.dentro(sup=9, claro=.62, sol=9, nev=.05, fundo=-3.4, expo=.1); m = K.cor('cap_obra', (246, 176, 26), .35, spec=.5); mi = K.cor('cap_dentro', (40, 44, 50), .8); mo = traz('obra'); fi = [o for o in D.objects if o.type == 'MESH' and o.data.materials and len(o.data.polygons) > 60 and o.name.startswith('Object_')]; bpy.context.view_layer.update(); P = [(o.data, o.matrix_world.copy()) for o in fi]; [D.objects.remove(o, do_unlink=True) for o in fi]
    for me, _ in P: me.materials.clear(); me.materials.append(m if len(me.polygons) > 500 else mi)
    a, b = pal('c7', 'outros'), pal('c7', 'morreram'); ordem = [0, 7, 5, 11, 2, 9, 3, 8, 1, 10, 6]; cr = q.mat('cromo_l', (210, 214, 218), .25, 1); r = np.random.default_rng(4)
    for k in range(12):
        li, co = divmod(k, 3); v = q.vazio(f'h{k}'); q.PAI[0] = v
        for me, W in P: o = q.obj(f'h{k}', me, None, liso=True); o.parent = v; o.matrix_local = Matrix.Translation((0, 0, -.155)) @ Matrix.Scale(.0066, 4) @ W
        q.torno('farol', [(0, 0), (.030, 0), (.034, .012), (.034, .034), (.029, .036)], cr, 28, (0, -.135, .035), (math.radians(78), 0, 0)); t = K.tela(f'tela_f{k}', None, 14, (255, 236, 190)); d = K.disco(f'tela_f{k}', .029, t, (0, -.171, .042), (-12, 0, 0)); q.PAI[0] = None
        x0, z0 = (co - 1) * .46, (1.5 - li) * .50; f0, a0 = r.uniform(0, 6, 3), r.uniform(.6, 1.3, 3); some_f = 999 if k == 4 else round(lerp(a, b + 7, ordem.index(k) / 10))
        for f in range(N7): u = f / 30; K.anima(v, f, (x0 + .05 * math.sin(u * a0[0] * 2 + f0[0]), .05 * math.sin(u * 2 + f0[1]) + (0 if k == 4 else 2.2 * sm((f - some_f) / 20)), 1.6 + z0 + .10 - .16 * u + .03 * math.sin(u * 2.4 * a0[1] + f0[2]) - (0 if k == 4 else .35 * sm((f - some_f) / 18))), (12 * math.sin(u * 1.7 * a0[2] + f0[0]) - 6 + (0 if k == 4 else 40 * sm((f - some_f) / 16)), 8 * math.sin(u * 1.9 + f0[1]), 16 * math.sin(u * 1.5 + f0[2])))
        K.linear(v); K.liga(d, [(0, 14.0)] + ([] if k == 4 else [(some_f, 2.0), (some_f + 1, 10.0), (some_f + 2, 0.0)]))
    mar.luz_agua(V(0, 0, 1.6), 1.2); marinha(700, (0, -.4, 1.6), 2.6); bolhas('bol', 60, lambda f, R=np.random.default_rng(2).uniform(-1, 1, (60, 3)): np.stack([R[:, 0] * .9, R[:, 1] * .5, .4 + (R[:, 2] + 1 + f / 30 * .7) % 2.6], 1), np.random.default_rng(3).uniform(.004, .014, 60))
    camera(N7, lambda u: V(lerp(-.55, .12, sm(u)), lerp(-2.45, -1.25, sm((u - .35) / .65)), lerp(1.75, 1.72, u)), lambda u: V(lerp(0, .02, u), 0, lerp(1.62, 1.72, sm(u))), lambda u: lerp(38, 44, u), ab=12, inclina=lambda u: lerp(7, -5, sm(u)))
ZA = 1.43                                                                                   # altura da água na cabine
def preso(A, t, cab=(0, 0, 0), frio=.6, maos=True, giro=0, k=1.0):
    """com água no peito: braços abertos boiando, respira forte e treme"""
    tr = frio * .004 * math.sin(t * 61) * (1 + .5 * math.sin(t * 7)); pose_pe(A, t, (0, .10), giro, frente=2 + 1.4 * math.sin(t * 4.2), cabeca=(cab[0] + frio * 1.0 * math.sin(t * 57), cab[1], cab[2])); A.anda('pelvis', np.array([tr, 0, .012 * math.sin(t * 2.2)]))
    if maos:
        for l, s_ in (('l', 1), ('r', -1)): w = .03 * math.sin(t * 2.3 + s_); A.braco(l, [s_ * (.50 + w), -.16 - .02 * math.sin(t * 1.9 + s_), ZA + .035 + .012 * math.sin(t * 2.6 + s_)], un(np.array([s_ * .5, .5, -.75])), un(np.array([s_ * .55, -.85, -.06])), un(np.array([0, -.10, -1.])), pose='solta', ombro=5)
def cabine(claro=1.0, relogio=False, nev=.05, fora=False):
    s = mar.dentro(sup=6.5 if fora else None, areia=fora, fundo=-.16, claro=claro * .85, sol=16 if fora else 0, nev=nev, expo=.12); banheiro(virado=True, relogio=relogio); [D.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].__setattr__('default_value', v) for n, v in (('luz_banho', 0.0), ('tela_vigia', 1.6 * claro))]; agua_dentro(ZA, ior=100 if fora else 133); K.luz('sub', 'area', (.15, -.95, .75), 16, (.72, .95, 1), (0, .1, 1.15), .7, reflete=False); K.luz('cima_c', 'area', (0, -.1, BH - .10), 26 * claro, (.80, .93, 1), None, .9, reflete=False).rotation_euler = (0, 0, 0); K.luz('frente_c', 'area', (-.6, -1.9, 1.95), 22 * claro, (.90, .97, 1), (0, .1, 1.6), .8, reflete=False); K.luz('baixo_c', 'area', (.5, -1.7, .7), 14 * claro, (.35, .80, 1), (0, .1, .9), .9, reflete=False); return s
N8 = n_('c8')
@E.cena('c8', N8)
def c8(cache):
    s = cabine(fora=True); mar.peixes(30, lambda t: (-2.6 + 1.5 * t, 1.9, 2.55 + .1 * t), .10, .4); A = pessoa('harrison', (0, .10, 0), 0); so = pal('c8', 'sobrou')
    A.gravar(0, N8 - 1, lambda t: preso(A, t, cab=(-6 + 3 * math.sin(t * 2), lerp(26, -18, sm((t * 30 - so) / 16)), 3 * math.sin(t * 1.7))), pre=0, segura=0); caras(A, [(0, x_(sobe=.8, dentro=.7, abre=.7, mouth_open=.35)), (N8 - 1, x_(sobe=.9, dentro=.8, abre=.7, mouth_open=.25))]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(1.2, -1, 2.0)), (so, V(1.2, -1, 2.0)), (so + 10, V(-1.0, -1.4, 1.9)), (N8 - 1, V(-.9, -1.6, 1.8)))]; A.ligar(); r = np.random.default_rng(3); R = r.uniform(-1, 1, (70, 3)); bolhas('bol', 70, lambda f: np.where(((.05 + (R[:, 2] + 1) * .6 + f / 30 * .45) % 1.25)[:, None] > 0, np.stack([R[:, 0] * .85, R[:, 1] * .8, .05 + ((R[:, 2] + 1) * .6 + f / 30 * .45) % 1.22], 1), 0), r.uniform(.003, .010, 70))
    camera(N8, lambda u: orb((0, 0, lerp(.95, 2.0, sm(u))), lerp(-24, 17, sm(u)), lerp(2.95, 2.15, sm(u))), lambda u: V(0, .05, lerp(1.05, 1.45, sm(u))), lambda u: 40, ab=11, inclina=lambda u: lerp(-12, 4, sm(u)))
N9 = n_('c9')
@E.cena('c9', N9)
def c9(cache):
    s = cabine(claro=.45, relogio=(0, .47)); s['expo'] = -.42; A = pessoa('harrison', (0, .10, 0), 0); T = N9 / 30
    dia = lambda f: .5 - .5 * math.cos(2 * math.pi * 3 * f / (N9 - 1)); l = K.luz('dia', 'area', (.75, -.9, 2.05), 1, (.62, .90, 1), (0, 0, 1.7), .5, reflete=False); K.energia(l, [(f, 2 + 24 * dia(f)) for f in range(N9)])
    for f in range(N9): h = 60 * f / (N9 - 1); [setattr(D.objects[n], 'rotation_euler', (0, math.radians(g), 0)) or D.objects[n].keyframe_insert('rotation_euler', frame=f) for n, g in (('pont_h', h * 30), ('pont_m', h * 30 * 1.0 + h * 97))]
    [K.linear(D.objects[n]) for n in ('pont_h', 'pont_m')]
    A.gravar(0, N9 - 1, lambda t: preso(A, t, cab=(lerp(2, 9, t / T) + 3 * math.sin(t * 1.6), 10 + 14 * math.sin(t * 2.2), 4 * math.sin(t * 1.4)), frio=1.0, giro=8), pre=0, segura=0); caras(A, [(0, x_(sobe=.5, dentro=.7, abre=.4, mouth_open=.15)), (24, x_(sobe=.2, dentro=.9, aperta=.4, mouth_open=.05)), (N9 - 1, x_(sobe=.3, dentro=1.0, aperta=.3, mouth_open=.22))]); A.estado(0, .5, 0); [A.olhar(f, p) for f, p in ((0, V(.9, -1.2, 1.9)), (18, V(-.6, -1.2, 1.7)), (40, V(.7, -1.2, 1.55)), (N9 - 1, V(.45, -1.4, 1.72)))]; A.ligar()
    camera(N9, lambda u: V(lerp(.62, .42, sai(u, 1.4)), lerp(-1.75, -1.02, sai(u, 1.4)), lerp(1.80, 1.70, u)), lambda u: V(.03, .05, lerp(1.70, 1.70, u)), lambda u: lerp(62, 74, u), ab=9, inclina=lambda u: lerp(8, -6, u))
N10 = n_('c10')
@E.cena('c10', N10)
def c10(cache):
    s = cabine(claro=.95); A = pessoa('harrison', (0, .10, 0), 0); R_ = .0325; P, Mc = pega(A, 'r', R_, ao_longo=.082); g = garrafa(); no_osso(A, g, 'hand_r', Mc); co = pal('c10', 'Coca'.lower()) if False else pal('c10', 'garrafa'); BO = V(0, -.128, 1.690)
    def pose(t):
        k = sm((t * 30 - co - 5) / 10); preso(A, t, cab=(lerp(4, -15, k), 0, 0), frio=.3, maos=False); w = .03 * math.sin(t * 2.3); A.braco('l', [.50 + w, -.12, ZA + .035], un(np.array([.5, .5, -.75])), un(np.array([.55, -.85, -.06])), un(np.array([0, -.10, -1.])), pose='solta', ombro=5)
        b = ponto(A, 'head', BO); a1 = un(np.array([.05, .93, -.24 - .16 * math.sin(max(0, t * 30 - co - 14) / 9)])); c1_ = b - a1 * .189 + np.array([0, -.004, 0]); a0 = un(np.array([.10, .18, 1.])); c0 = np.array([-.13, -.40, 1.60 + .01 * math.sin(t * 3)]); a_ = un(a0 * (1 - k) + a1 * k); mao_cabo(A, 'r', c0 * (1 - k) + c1_ * k + np.array([-.05, -.05, 0]) * math.sin(math.pi * k), a_, [1, .1 * (1 - k), .05], R_, P, [-.75, .1, -.65], ao_longo=.082)
    A.gravar(0, N10 - 1, pose, pre=0, segura=0); f1 = co + 14; caras(A, [(0, x_(sobe=.4, dentro=.3)), (co + 6, x_(sobe=.3, mouth_open=.1)), (f1, x_(sobe=.5, dentro=.4, mouth_open=.18, fecha=.35)), (N10 - 1, x_(sobe=.5, dentro=.4, mouth_open=.18, fecha=.7))]); A.estado(0, .3, 0); A.olhar(0, V(-.13, -.5, 1.66)); A.olhar(N10 - 1, V(-.05, -.5, 1.9)); A.ligar(); liquido(g, lambda f: lerp(.30, .16, sm((f - f1) / 12)))
    camera(N10, lambda u: V(lerp(-.62, -.95, sm(u)), lerp(-1.02, -.86, sm(u)), lerp(1.56, 1.74, u)), lambda u: V(-.05, -.20, lerp(1.62, 1.69, u)), lambda u: lerp(70, 80, u), ab=9, inclina=lambda u: lerp(-9, 6, sm(u)))
