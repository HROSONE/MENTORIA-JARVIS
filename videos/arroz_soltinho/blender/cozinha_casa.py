"""COZINHA DA CASA (Arroz soltinho). Metros; x para a direita, y para o fundo, z para cima.
Fundo (y = 1.9): bancada azul-clara, fogão embaixo da janela (x = .25), geladeira à direita (ímãs), relógio entre a janela e a geladeira.
Meio: ilha com tampo de madeira (y = -.05). Esquerda, na frente: mesa do Henrizinho."""
import bpy, math, os, random, numpy as np, bmesh
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, objetos as ob, cidade3d as C
D = bpy.data; V = lambda *a: Vector(a); AQ = os.path.dirname(os.path.abspath(__file__)); TX = AQ + '/tex/'; rad = math.radians
PL = next((K.PH + 'textura/white_plaster_02/' + f for f in os.listdir(K.PH + 'textura/white_plaster_02') if 'nor_gl' in f), None); BA = .90; YF = 1.90; FOG = (.25, 1.585); ILHA = (.05, -.10, 1.90, .80); GEL = (1.98, 1.52); MESA = (-1.62, -1.55, .74); JAN = (-.62, 1.12, 1.16, 2.12); X_QR = 2.408; REL = (1.36, YF - .012, 1.98)
BOCAS = [(FOG[0] + i * .145, FOG[1] + j * .125) for j in (-1, 1) for i in (-1, 1)]; BOCA = BOCAS[0]; ZG = BA + .043          # boca da frente, à esquerda; ZG = onde a panela assenta
def M_(n, *a, **k): return D.materials.get(n) or K.cor(n, *a, **k)
def F_(n, arq, rug=.5, **k): return D.materials.get(n) or K.foto(n, arq if os.path.isabs(arq) else TX + arq + '.webp', rug, **k)
def cristal(n, ior=100, cor=(250, 252, 252)): return M_(f'cristal_{ior}_{n}', cor, .02)
def esmalte(n, cor, rug=.32, v=.7): m = D.materials.get(n); return m or C.verniz(K.cor(n, cor, rug), v, .06)
def materiais():
    if 'piso_z' in D.materials: return MATS[0]
    cx = lambda *a, **k: q.mat(*a, **k); T_ = TX; tinta = lambda n, c: tingido(n, T_ + 'tinta.webp', c, dict(rug=.42, normal=T_ + 'tinta_n.webp', trugo=T_ + 'tinta_r.webp', escala=.7, relevo=.5, spec=.45)); aco = lambda n, c, r: cx('metal_' + n, c, r, 1, trugo=T_ + 'dedos.webp', escala=.45)
    MATS[0] = dict(azul=tinta('az_mov', (1, 1, 1)), azul2=tinta('az_mov2', (.80, .82, .84)), branco=tinta('br_mov', (1.92, 1.60, 1.46)), par=cx('par_z', (250, 243, 230), .86, normal=PL, escala=1.6, relevo=.5, spec=.3), azj=C.verniz(cx('azj', rug=.22, tex=TX + 'azulejo.webp', normal=TX + 'azulejo_n.webp', escala=(.80, .78), relevo=.9, spec=.6), .8, .05), pedra=C.verniz(cx('pedra', rug=.34, tex=TX + 'quartzo.webp', trugo=T_ + 'dedos.webp', escala=1.1, spec=.5), .35, .10), mad=K.tx('oak_veneer_01', .9, 'mad_i', .55, cor=(150, 100, 60)), bloco=cx('bloco', rug=.46, tex=TX + 'bloco.webp', trugo=TX + 'bloco_r.webp', escala=(1.90, .80), spec=.42), mad2=K.tx('dark_wood', 1.0, 'mad_e', .5), piso=K.tx('wood_floor_worn', 2.0, 'piso_z', .5), teto=M_('teto_z', (246, 243, 236), .9), latao=aco('latao_z', (188, 146, 86), .30), inox=aco('inox_z', (190, 190, 189), .30), inox2=aco('inox_z2', (124, 126, 128), .40), ferro=cx('ferro_z', (27, 27, 29), .62, trugo=T_ + 'tinta_r.webp', escala=.3), preto=M_('preto_z', (15, 15, 17), .24), rod=M_('rod_z', (240, 238, 230), .45)); return MATS[0]
MATS = [None]
def tingido(n, arq, c, k):
    """mesma imagem com outra cor (multiplica e grava ao lado)"""
    f = arq[:-5] + '_%d_%d_%d.png' % tuple(int(x * 100) for x in c)
    if not os.path.exists(f): im = D.images.load(arq); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4); a[:, :3] = np.clip(a[:, :3] * np.array(c, np.float32), 0, 1); o = D.images.new('t_', w, h); o.pixels.foreach_set(a.ravel()); o.filepath_raw = f; o.file_format = 'PNG'; o.save()
    return q.mat(n, tex=f, **k)
def ph(id_, loc=(0, 0, 0), giro=0, esc=1.0, so=None, centro=True, deita=None, nome=None):
    """peça escaneada do Poly Haven: so = nomes que ficam; centro = põe o meio da base na origem"""
    a = set(D.objects); v = K.modelo(id_, nome=nome); nv = [o for o in D.objects if o not in a and o.type == 'MESH']; fica = [o for o in nv if so is None or any(x in o.name for x in so)]; [D.objects.remove(o, do_unlink=True) for o in nv if o not in fica]; bpy.context.view_layer.update()
    for o in fica: o.data = o.data.copy(); W = o.matrix_world.copy(); o.parent = None; o.data.transform(W); o.matrix_world = Matrix.Identity(4)
    if deita is not None: [o.data.transform(deita) for o in fica]
    P = np.concatenate([np.array([x.co[:] for x in o.data.vertices]) for o in fica]); lo, hi = P.min(0), P.max(0); T_ = Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])) if centro else Matrix.Identity(4)
    for o in fica: o.data.transform(T_); o.parent = v
    v.location = loc; v.rotation_euler = (0, 0, rad(giro)); v.scale = (esc,) * 3; return v
def porta(M, x, z, w, h, y, m='azul', pux='v', dy=-1, eixo='x'):
    """porta de armário com moldura (olha para -y; eixo='y' olha para -x)"""
    f = lambda c, s, mt, b=.003: q.caixa('pt_arm', c, s, mt, bisel=b); mt = M[m]; e = .020; r = .058
    f((x, y, z), (w - .006, e, h - .006), mt, .003); y2 = y - e / 2 - .004
    for c, s in (((x - w / 2 + r / 2 + .003, y2, z), (r, .009, h - .006)), ((x + w / 2 - r / 2 - .003, y2, z), (r, .009, h - .006)), ((x, y2, z + h / 2 - r / 2 - .003), (w - .006, .009, r)), ((x, y2, z - h / 2 + r / 2 + .003), (w - .006, .009, r))): f(c, s, mt, .003)
    if pux == 'g': c = V(x, y2 - .028, z); a, b = c - V(.07, 0, 0), c + V(.07, 0, 0)
    elif pux: c = V(x + (w / 2 - .03) * (1 if pux == 'v' else -1), y2 - .028, z + (h * .5 - .13)); a, b = c - V(0, 0, .06), c + V(0, 0, .06)
    else: return
    q.tubo('pux', [a, b], .0052, M['latao'], 6); [q.tubo('pux_p', [p.lerp(c, .16), p.lerp(c, .16) + V(0, .028, 0)], .0040, M['latao'], 4) for p in (a, b)]
def vaso_folhas(loc, r=.05, h=.085, cor=(236, 234, 226), n=46, alto=.20, semente=1, verde=(70, 128, 58)):
    """vasinho de erva (manjericão, salsinha): folhas curvas de verdade"""
    g = random.Random(semente); q.torno('vaso', [(0, 0), (r * .72, 0), (r * .78, .006), (r, h - .008), (r * 1.05, h - .006), (r * 1.05, h), (r * .92, h), (r * .90, h - .012), (0, h - .012)], esmalte('vaso_%d%d%d' % cor, cor), 40, loc); P, F = [], []
    for k in range(n):
        a = g.uniform(0, 6.28); d = r * .7 * math.sqrt(g.random()); b = V(loc[0] + d * math.cos(a), loc[1] + d * math.sin(a), loc[2] + h - .01); al = alto * g.uniform(.45, 1); fo = g.uniform(.2, .75); u = V(math.cos(a) * fo, math.sin(a) * fo, 1).normalized(); top = b + u * al; ca = top.lerp(b, .5)
        l = V(-math.sin(a), math.cos(a), 0); i = len(P); P += [b - l * .0009, b + l * .0009, ca + l * .0009 + V(0, 0, .004), ca - l * .0009 + V(0, 0, .004), top - l * .0007, top + l * .0007]; F += [(i, i + 1, i + 2, i + 3), (i + 3, i + 2, i + 5, i + 4)]
        for fl in range(3):
            o = top.lerp(b, fl * .24); a2 = a + fl * 2.2 + g.uniform(-.6, .6); w = V(math.cos(a2), math.sin(a2), g.uniform(.05, .6)).normalized(); s = V(-math.sin(a2), math.cos(a2), 0); L = r * g.uniform(.55, .95); up = w.cross(s) * -1; j = len(P)
            for t, lw in ((0, .05), (.3, .85), (.6, .95), (.85, .5), (1, .04)): c = o + w * L * t + V(0, 0, -.35 * L * t * t); P += [c - s * L * .30 * lw + V(0, 0, .10 * L * lw), c, c + s * L * .30 * lw + V(0, 0, .10 * L * lw)]
            F += [(j + 3 * m, j + 3 * m + 1, j + 3 * m + 4, j + 3 * m + 3) for m in range(4)] + [(j + 3 * m + 1, j + 3 * m + 2, j + 3 * m + 5, j + 3 * m + 4) for m in range(4)]
    me = D.meshes.new('folhas'); me.from_pydata([tuple(p) for p in P], [], F); return q.obj('folhas', me, M_('folha_%d%d%d' % verde, verde, .5), liso=True)
def jarro(nome, loc, r, h, dentro=None, tampa='mad'):
    """pote de vidro com mantimento e tampa de madeira"""
    q.torno(nome, [(0, .003), (r * .9, .001), (r, .010), (r, h - .012), (r * .94, h - .002), (r * .94, h)], cristal('pote', 100, (244, 250, 250)), 48, loc)
    if dentro: q.torno(nome + '_d', [(0, .004), (r * .88, .004), (r * .955, .012), (r * .955, h * dentro[1]), (r * .5, h * dentro[1] + .006), (0, h * dentro[1] + .004)], dentro[0], 40, loc)
    q.torno(nome + '_t', [(0, h + .020), (r * .96, h + .020), (r * .99, h + .016), (r * .99, h + .001), (0, h + .001)], tampa, 40, loc)
# ------------------------------------------------------------ fogão, geladeira
def fogao(M):
    fx, fy = FOG; w, p = .60, .60; q.caixa('fg_c', (fx, fy, .45), (w, p, .86), M['branco'], bisel=.008); q.caixa('fg_m', (fx, fy, BA - .010), (w + .006, p + .01, .022), M['inox'], bisel=.006); fr = fy - p / 2; q.caixa('fg_v', (fx, fr - .012, .42), (w - .05, .022, .46), M['preto'], bisel=.006); q.caixa('fg_v2', (fx, fr - .0235, .41), (w - .16, .002, .30), C.verniz(M_('vd_forno', (24, 26, 30), .1), 1, .02), bisel=0); q.tubo('fg_p', [(fx - .22, fr - .052, .70), (fx + .22, fr - .052, .70)], .009, M['inox'], 6); [q.tubo('fg_pp', [(fx + s * .20, fr - .052, .70), (fx + s * .20, fr, .70)], .006, M['inox'], 4) for s in (-1, 1)]; q.caixa('fg_pn', (fx, fr - .006, .795), (w - .01, .020, .090), M['inox'], bisel=.005); q.caixa('fg_g', (fx, fr - .012, .13), (w - .05, .022, .12), M['branco'], bisel=.005); BT = []
    for k in range(5):
        R = ob.raiz(f'botao{k}'); q.torno('bt', [(0, 0), (.023, 0), (.023, .004), (.0185, .008), (.0170, .026), (.0155, .028), (0, .028)], M['preto'], 40); q.caixa('bt_r', (0, .010, .0285), (.0026, .012, .0012), M_('br_puro', (250, 250, 250), .5), bisel=0); ob.fim(R); R.location = (fx - .20 + .10 * k, fr - .016, .797); R.rotation_euler = (rad(90), 0, 0); BT.append(R)
    q.ATUAL[0] = 'cena'
    for b, (x, y) in enumerate(BOCAS):
        rb = .042 if b in (0, 3) else .034; q.torno('bc_b', [(0, BA + .002), (rb + .030, BA + .002), (rb + .034, BA + .0045), (0, BA + .0045)], M['inox2'], 48, (x, y, 0)); q.torno('bc_a', [(0, BA + .004), (rb - .004, BA + .004), (rb, BA + .008), (rb, BA + .018), (rb - .004, BA + .020), (0, BA + .020)], M['inox2'], 56, (x, y, 0)); q.torno('bc_t', [(0, BA + .020), (rb - .002, BA + .020), (rb, BA + .0225), (rb - .005, BA + .027), (0, BA + .028)], M['preto'], 56, (x, y, 0))
    for y0 in (-1, 1):                                                                         # trempes de ferro
        y = fy + y0 * .125; zz = ZG - .0055; [q.caixa('tr', (fx + s * .283, y, zz - .004), (.011, .236, .014), M['ferro'], bisel=.004) for s in (-1, 1)]; [q.caixa('tr', (fx, y + s * .112, zz - .004), (.566, .011, .014), M['ferro'], bisel=.004) for s in (-1, 1)]; q.caixa('tr', (fx, y, zz - .004), (.011, .224, .014), M['ferro'], bisel=.004); [q.caixa('tr_p', (fx + s * .283, y + t * .112, BA + .014), (.014, .014, .034), M['ferro'], bisel=.003) for s in (-1, 1) for t in (-1, 1)]
        for i in (-1, 1):
            c = V(fx + i * .145, y, zz - .001)
            for g in range(4): a = g * math.pi / 2; u = V(math.cos(a), math.sin(a), 0); l = .138 if g % 2 == 0 else .112; q.caixa('tr_d', c + u * (l + .030) / 2, (l - .030, .009, .013), M['ferro'], bisel=.0035, giro=(0, 0, a))
    return BT
def geladeira(M):
    x, y = GEL; w, p, h = .70, .68, 1.80; br = esmalte('gel_br', (244, 245, 243), .30, .5); fr = y - p / 2; q.caixa('gl_c', (x, y + .02, h / 2 + .03), (w, p - .04, h), br, bisel=.012); q.caixa('gl_p1', (x, fr - .018, 1.485), (w, .055, .66), br, bisel=.016, seg=4); q.caixa('gl_p2', (x, fr - .018, .60), (w, .055, 1.08), br, bisel=.016, seg=4); q.caixa('gl_b', (x, y, .03), (w - .04, p - .08, .06), M['ferro'])
    for z0, z1 in ((1.22, 1.52), (.78, 1.10)): q.tubo('gl_x', [(x - w / 2 + .05, fr - .085, z0), (x - w / 2 + .05, fr - .085, z1)], .010, M['inox'], 8); [q.tubo('gl_y', [(x - w / 2 + .05, fr - .085, z), (x - w / 2 + .05, fr - .04, z)], .007, M['inox'], 5) for z in (z0 + .03, z1 - .03)]
    K.quadro('gl_m', .16, .08, F_('marca_m', 'marca_az', .4), (x + .20, fr - .0462, 1.72)); return fr - .0458
ZIMA = 1.47; YIMA = GEL[1] - .34 - .0458
def ima_pos(k): return V(GEL[0] - .175 + .108 * k, YIMA, ZIMA + (.012, -.010, .014, -.006, .008)[k])
def ja_virados():
    """ímãs que já foram virados antes desta cena (cada erro revelado continua à mostra até o fim)"""
    import sys; n = next((int(x[1:]) for x in sys.argv[sys.argv.index('--') + 1:] if x[:1] == 'b' and x[1:].isdigit()), 0) if '--' in sys.argv else 0
    return [k for k, c in enumerate((17, 36, 44, 59, 76)) if n > c]
def imas(d=.092, virados=()):
    """5 ímãs redondos; frente (o erro) escondida: giro z = 180 mostra a frente. Origem no centro, espessura 7 mm"""
    L = []
    for k in range(5):
        R = ob.raiz(f'ima{k + 1}'); q.torno('im_a', [(0, -.0033), (d / 2 - .002, -.0033), (d / 2, -.0018), (d / 2, .0018), (d / 2 - .002, .0033), (0, .0033)], esmalte('im_b', (250, 249, 245), .35), 64, rot=(rad(90), 0, 0))
        for s, a in ((-1, 'ima_verso'), (1, f'ima_{k + 1}')): o = K.disco('im_f', d / 2 - .0022, C.verniz(F_(a + '_m', a, .35), .6, .08) if a + '_m' not in D.materials else D.materials[a + '_m'], (0, s * .00345, 0), (0, 0, 0 if s < 0 else 180), seg=72)
        ob.fim(R); R.location = ima_pos(k) + V(0, -.0042, 0); R.rotation_euler = (0, 0, rad(180 if k in virados else 0)); L.append(R)
    q.ATUAL[0] = 'cena'; return L
def relogio(h=11, m=20, loc=REL, r=.165):
    """relógio de parede; devolve (hora, minuto, segundo) = raízes que giram em y. hora_em(R, h, m, s, f) põe a hora"""
    q.torno('rl_a', [(0, 0), (r + .012, 0), (r + .014, .006), (r + .012, .030), (r + .002, .036), (r - .002, .026), (r - .002, .012), (0, .012)], M_('rl_az', (70, 148, 188), .3), 96, loc, (rad(90), 0, 0)); K.disco('rl_f', r - .002, F_('rl_m', 'relogio', .5), tuple(V(*loc) + V(0, -.0135, 0)), seg=96); P = []
    for n, l, w, y, c in (('h', .082, .0085, .017, (30, 38, 50)), ('m', .125, .0060, .020, (30, 38, 50)), ('s', .132, .0020, .0225, (214, 66, 44))):
        R = ob.raiz('pont_' + n); q.caixa('pt_' + n, (0, 0, l / 2 - .012), (w, .0016, l + .024), M_('pt_m' + n, c, .4), bisel=.0007); n == 's' and q.torno('pt_e', [(0, 0), (.0065, 0), (.0065, .002), (0, .002)], M_('pt_ms', c, .4), 28, (0, .001, 0), (rad(90), 0, 0)); ob.fim(R); R.location = V(*loc) + V(0, -y, 0); P.append(R)
    q.ATUAL[0] = 'cena'; hora_em(P, h, m); return P
def hora_em(P, h, m, s=0, f=None):
    t = h * 3600 + m * 60 + s
    for R, per in zip(P, (43200, 3600, 60)):
        R.rotation_euler = (0, 2 * math.pi * t / per, 0)
        if f is not None: R.keyframe_insert('rotation_euler', frame=f)
# ------------------------------------------------------------ a sala
def cozinha(N=2, hora='manha', gel=True, mesa=True, cad=True, enfeite=True, h=11, m=20):
    LUZ = dict(manha=dict(forca=2.6, sol=46.0, sol_cor=(1, .76, .50), sol_dir=(.34, -1, -.47), giro=30), meio=dict(forca=2.8, sol=46.0, sol_cor=(1, .84, .62), sol_dir=(.06, -1, -.56), giro=30), tarde=dict(forca=2.4, sol=22, sol_cor=(1, .66, .38), sol_dir=(-.5, -1, -.42), giro=30))[hora]
    s = K.novo(.10, ceu='suburban_garden', **LUZ); s.render.fps = 24; s.frame_start, s.frame_end = 0, N - 1; s['expo'] = 0.0; C.carrega_rua() if False else None; M = materiais(); q.PAI[0] = None; a, b, c, d = JAN; X0, X1, Y0, H = -2.62, 2.42, -2.7, 2.65; g = lambda *z, **k: q.caixa('par_c', *z, bisel=0, **k)
    q.caixa('chao', (0, -.4, -.05), (5.4, 5.0, .1), M['piso'], grao='x', bisel=0); g((0, -.4, H + .05), (5.4, 5.0, .1), M['teto']); g((X0 - .06, -.4, H / 2), (.12, 4.9, H), M['par']); g((X1 + .06, -.4, H / 2), (.12, 4.9, H), M['par']); g((0, Y0 - .06, H / 2), (5.4, .12, H), M['par'])
    for x0, x1, z0, z1 in ((X0, a, 0, H), (b, X1, 0, H), (a, b, 0, c), (a, b, d, H)):          # parede do fundo com o vão da janela: azulejo até 2,12
        zc = 2.12; z0 < zc and q.caixa('azj_p', ((x0 + x1) / 2, YF + .06, (z0 + min(z1, zc)) / 2), (x1 - x0, .12, min(z1, zc) - z0), M['azj'], 'x', 0); z1 > zc and g(((x0 + x1) / 2, YF + .06, (max(z0, zc) + z1) / 2), (x1 - x0, .12, z1 - max(z0, zc)), M['par'])
    for o in [o for o in D.objects if o.name.startswith('azj_p')]:                              # UV contínua entre os pedaços
        uv = o.data.uv_layers['UV'].data; ve = o.data.vertices
        for l in o.data.loops: p = o.matrix_basis @ ve[l.vertex_index].co; uv[l.index].uv = (p.x + p.y, p.z)
    # janela: moldura branca, travessas, peitoril de pedra
    br = M['branco']
    for x in (a + .022, b - .022): q.caixa('jn', (x, YF + .07, (c + d) / 2), (.044, .07, d - c), br, 'z', .005)
    for z in (c + .022, d - .022): q.caixa('jn', ((a + b) / 2, YF + .07, z), (b - a, .07, .044), br, bisel=.005)
    q.caixa('jn', ((a + b) / 2, YF + .07, (c + d) / 2), (.050, .06, d - c), br, 'z', .005); q.caixa('jn', ((a + b) / 2, YF + .075, c + (d - c) * .66), (b - a, .04, .026), br, bisel=.005); [q.caixa('jn_v', (x, YF + .06, (c + d) / 2), (.006, .125, d - c), M['branco'], bisel=0) for x in (a - .002, b + .002)]; q.caixa('peit', ((a + b) / 2, YF + .03, c - .012), (b - a + .10, .17, .026), M['pedra'], bisel=.006); q.caixa('guar', ((a + b) / 2, YF - .008, d + .035), (b - a + .14, .022, .07), br, bisel=.005); [q.caixa('guar', (x, YF - .008, (c + d) / 2 + .01), (.065, .022, d - c + .02), br, 'z', .005) for x in (a - .033, b + .033)]
    # bancadas dos lados do fogão
    fx = FOG[0]
    for x0, x1, np_ in ((X0, fx - .31, 4), (fx + .31, GEL[0] - .37, 2)):
        q.caixa('mv', ((x0 + x1) / 2, YF - .29, .49), (x1 - x0, .56, .78), M['azul'], bisel=.002); q.caixa('mv_r', ((x0 + x1) / 2, YF - .26, .05), (x1 - x0, .50, .10), M['ferro'], bisel=0); q.caixa('tampo', ((x0 + x1) / 2, YF - .305, BA - .015), (x1 - x0, .63, .032), M['pedra'], bisel=.006, seg=3); w = (x1 - x0) / np_
        for k in range(np_): x = x0 + w * (k + .5); porta(M, x, .775, w, .20, YF - .582, pux='g'); porta(M, x, .385, w, .56, YF - .582, pux='v' if k % 2 == 0 else 'e')
    # pia
    px = -1.42; q.caixa('cuba', (px, YF - .30, BA + .0012), (.52, .38, .0024), M['inox2'], bisel=0); q.caixa('cuba_b', (px, YF - .30, BA + .002), (.56, .42, .002), M['inox'], bisel=.001); q.tubo('torn', [(px, YF - .075, BA), (px, YF - .075, BA + .30), (px, YF - .115, BA + .365), (px, YF - .20, BA + .36), (px, YF - .235, BA + .28)], .0125, M['latao'], 16); q.torno('torn_b', [(0, 0), (.026, 0), (.026, .008), (.016, .014), (.0145, .05)], M['latao'], 32, (px, YF - .075, BA)); q.tubo('torn_r', [(px + .015, YF - .075, BA + .06), (px + .075, YF - .085, BA + .085)], .006, M['latao'], 6)
    BT = fogao(M); folhagem()
    for n, c_, l, g_ in (('x0', (X0 + .008, -1.0), 3.4, 0), ('x1', (X1 - .008, -1.1), 3.2, 0), ('y0', (0, Y0 + .008), 5.1, 1)):     # lambri azul até 1,02 com friso
        k_ = int(l / .115); q.caixa('lb', (*c_, .51), (.014, l, 1.0) if not g_ else (l, .014, 1.0), M['azul'], 'z', 0); [q.caixa('lb_f', (c_[0] + (0 if g_ else (.009 if n == 'x0' else -.009)), c_[1] + (.009 if g_ else 0), .51) if False else ((c_[0] + (.009 if n == 'x0' else -.009), c_[1] - l / 2 + .115 * (i + .5), .54) if not g_ else (c_[0] - l / 2 + .115 * (i + .5), c_[1] + .009, .54)), (.008, .104, .92) if not g_ else (.104, .008, .92), M['azul'], 'z', .003) for i in range(k_)]; q.caixa('lb_t', ((c_[0] + (.014 if n == 'x0' else -.014), c_[1], 1.03) if not g_ else (c_[0], c_[1] + .014, 1.03)), (.040, l, .035) if not g_ else (l, .040, .035), M['branco'], bisel=.006); q.caixa('lb_r', ((c_[0] + (.012 if n == 'x0' else -.012), c_[1], .05) if not g_ else (c_[0], c_[1] + .012, .05)), (.030, l, .10) if not g_ else (l, .030, .10), M['branco'], bisel=.006)
    # prateleiras de madeira
    for z in (1.42, 1.80): q.caixa('prt', (-1.66, YF - .115, z), (1.70, .23, .030), M['mad'], bisel=.005); [q.caixa('prt_s', (x, YF - .09, z - .045), (.014, .16, .012), M['latao'], bisel=.003) for x in (-2.30, -1.02)]
    # ilha
    ix, iy, iw, ip = ILHA; q.caixa('il_c', (ix, iy, .47), (iw - .16, ip - .16, .74), M['azul2'], bisel=.003); q.caixa('il_r', (ix, iy, .05), (iw - .24, ip - .24, .10), M['ferro'], bisel=0); q.caixa('il_t', (ix, iy, BA - .022), (iw, ip, .044), M['bloco'], bisel=.008, seg=4); w = (iw - .16) / 4
    for k in range(4): porta(M, ix - (iw - .16) / 2 + w * (k + .5), .47, w, .72, iy - (ip - .16) / 2 - .011, m='azul2', pux='v' if k % 2 == 0 else 'e')
    BL = []
    if gel: geladeira(M); BL = imas(virados=ja_virados())
    R = relogio(h, m)
    if mesa:
        mx, my, mz = MESA; q.torno('ms_t', [(0, mz - .030), (.48, mz - .030), (.495, mz - .022), (.50, mz - .008), (.492, mz), (0, mz)], M['mad'], 96, (mx, my, 0)); uv = D.objects['ms_t'].data
        for l in uv.loops: p = uv.vertices[l.vertex_index].co; uv.uv_layers['UV'].data[l.index].uv = (p.x, p.y)
        q.torno('ms_p', [(0, .02), (.24, .02), (.25, .035), (.20, .05), (.055, .10), (.045, .35), (.06, mz - .10), (.20, mz - .035), (0, mz - .03)], M['branco'], 64, (mx, my, 0))
    if cad: [K.modelo('painted_wooden_chair_01', p, g, 1.0, nome=f'cad{i}') for i, (p, g) in enumerate((((mx - .56, my + .02, 0), 90), ((mx + .10, my - .60, 0), 184)))]
    if mesa:                                                                                   # o canto da mesa: luminária, planta e gravuras
        ph('hanging_industrial_lamp', (mx, my, H - 1.36 * .62 + .02), 0, .62).name = 'lum_mesa'; K.luz('l_mesa', 'ponto', (mx, my, H - 1.36 * .62 + .05), 7, (1, .84, .62), raio=.06, reflete=False); K.modelo('potted_plant_01', (-2.22, -2.34, 0), 120, 1.02, nome='planta_mesa')
        for k, (x_, n_) in enumerate(((-1.32, 'gravura_a'), (-.72, 'gravura_b'))): q.caixa(f'gv_f{k}', (x_, Y0 + .012, 1.62), (.44, .022, .56), M['mad'], 'z', .004); K.quadro(f'gv_i{k}', .385, .505, F_(n_ + '_m', n_, .6), (x_, Y0 + .0245, 1.62), (0, 0, 180))
    if enfeite: decora(M)
    # quadro azul da marca na parede da esquerda e luminárias da ilha
    q.caixa('qd_f', (X0 + .012, -1.30, 1.72), (.022, .74, .74), M['mad'], 'z', .004); K.quadro('qd_i', .68, .68, F_('quadro_m', 'quadro', .55), (X0 + .0245, -1.30, 1.72), (0, 0, 90))
    for x in (ix - .50, ix + .50): ph('modern_ceiling_lamp_01', (x, iy, 0), 0, .72, centro=False).location.z = H - 1.173 * .72; K.luz(f'l_lu{x:.1f}', 'ponto', (x, iy, H - .64), 5, (1, .80, .56), raio=.09, reflete=False)
    # luz: janela grande + rebatedores macios (nunca escuro)
    K.luz('l_jan', 'area', ((a + b) / 2, YF + .16, (c + d) / 2 + .1), 30, (.84, .93, 1), ((a + b) / 2, -.6, .7), 1.6, .95, reflete=False); K.luz('l_teto', 'area', (0, -.6, H - .05), 17, (1, .93, .84), (0, -.5, 0), 3.0, 3.0, reflete=False); K.luz('l_canto', 'area', (-.70, -.75, 2.25), 21, (1, .92, .82), (-1.85, -1.75, .95), 1.1, 1.1, reflete=False); K.luz('l_fr', 'area', (.9, -2.45, 2.0), 11, (.90, .95, 1), (0, .6, .9), 1.7, 1.2, reflete=False)
    s['expo'] = .32; return dict(s=s, M=M, botoes=BT, imas=BL, relogio=R)
def decora(M):
    y = YF - .115; z = 1.435; mt = lambda n, c, r=.8: M_('mt_' + n, c, r)
    for k, (x, r, h, m, c) in enumerate(((-2.41, .050, .17, mt('fub', (206, 162, 84)), .7), (-2.29, .048, .205, mt('fei', (58, 30, 24), .5), .8), (-2.17, .050, .15, mt('arr', (226, 220, 204), .7), .75))): jarro(f'jr{k}', (x, y, z), r, h, (m, c), M['mad2'])
    ph('tea_set_01', (-1.93, y, z), 20, .95, so=['plate_large_circular']); ph('tea_set_01', (-1.93, y, z + .015), 70, .95, so=['plate_large_circular']); ph('tea_set_01', (-1.93, y, z + .030), 140, .95, so=['saucer_circular_03']); [ph('tea_set_01', (x, y + .01, z), g_, 1.0, so=['cup_small_01']) for x, g_ in ((-1.66, 30), (-1.52, -50))]; ph('tea_set_01', (-1.22, y, z), 60, 1.0, so=['teapot'])
    z = 1.815; ph('wooden_bowl_01', (-2.33, y, z), 30, .66); [q.caixa('liv', (-2.10 + .036 * k, y + .01, z + h / 2), (.030, .15, h), M_(f'liv{k}', c, .7), 'z', .002, giro=(0, rad(g_), 0)) for k, (h, c, g_) in enumerate(((.22, (66, 98, 116), 0), (.20, (176, 140, 84), 0), (.235, (206, 200, 186), 0), (.21, (138, 70, 56), 1), (.225, (50, 66, 78), 5)))]; ph('ceramic_vase_03', (-1.72, y, z), 0, .52); K.quadro('cz_q', .18, .18, F_('quadro_m', 'quadro', .55), (-1.50, y + .06, z + .095), (-8, 0, 0)); ph('potted_plant_04', (-1.18, y, z), 20, 1.0)
    ph('potted_plant_04', (JAN[0] + .15, YF + .035, JAN[2] + .001), 200, .72); vaso_folhas((JAN[1] - .13, YF + .035, JAN[2] + .001), .042, .076, (222, 218, 206), 60, .15, 2, (74, 110, 48))
    ph('wooden_bowl_01', (.70, .02, BA), 0, 1.0); g = random.Random(4)
    for n, x, y_, z_, e, gi in (('lemon', .635, .01, .030, 1.0, 20), ('lemon', .74, .075, .034, .95, 130), ('food_lime_01', .695, -.055, .022, .8, 40), ('lemon', .765, -.02, .030, 1.02, 250), ('food_lime_01', .70, .05, .052, .82, 300)): o = ph(n, (x, y_, BA + z_), gi, e, deita=Matrix.Rotation(rad(82), 4, 'X') if n == 'food_lime_01' else None)
    pano_forno(M); K.modelo('potted_plant_01', (2.10, .52, 0), 40, 1.05, nome='planta_ch'); q.torno('tapete', [(0, .001), (.86, .001), (.88, .005), (.86, .008), (0, .008)], q.mat('tap', (182, 186, 184), .98, normal=K.PH + 'textura/rough_linen/' + next(f for f in os.listdir(K.PH + 'textura/rough_linen') if 'nor_gl' in f), escala=.3, relevo=1.0), 96, (MESA[0], MESA[1], 0)); q.caixa('qr_f', (X_QR, .60, 1.62), (.022, .52, .70), M['mad'], 'z', .004); K.quadro('qr_i', .46, .64, F_('graos_m', 'graos', .6), (X_QR - .0125, .60, 1.62), (0, 0, -90))
    x, y = .80, YF - .12; ph('ceramic_vase_01', (x, y, BA + .001), 0, .42) if False else q.torno('ut', [(0, 0), (.046, 0), (.050, .008), (.052, .13), (.050, .135), (.047, .133), (.046, .012), (0, .012)], esmalte('louca_r', (214, 208, 194), .35), 72, (x, y, BA + .001))
    for a_, b_, gz in ((-.020, .012, 0), (.022, .016, 60), (.004, -.018, 200)):
        v = ph('wooden_spoon', (0, 0, 0), 0, .98, deita=Matrix.Rotation(rad(-90), 4, 'X')); v.location = (x + a_, y + b_, BA + .02); v.rotation_euler = (rad(-6 if b_ > 0 else 9), rad(a_ * 420), rad(gz * 0 + 4))
    ph('wooden_cutting_board', (1.13, YF - .045, BA + .001), 0, .78, deita=Matrix.Rotation(rad(90), 4, 'Y') @ Matrix.Rotation(rad(90), 4, 'X') if False else Matrix.Rotation(rad(82), 4, 'X') @ Matrix.Rotation(rad(90), 4, 'Z')); ph('metal_jug', (-.78, YF - .16, BA + .001), 30, .72)
def folhagem(n=150, semente=11):
    """galhos do lado de fora que não aparecem: só recortam o sol em manchas de folha"""
    g = random.Random(semente); P, F = [], []
    for k in range(n):
        c = V(g.uniform(-1.7, 1.1), 3.3 + g.uniform(-.25, .25), g.uniform(1.75, 3.1))
        if g.random() < .30 + .5 * (abs(c.x + .35) < .42): continue
        a = g.uniform(0, 6.28); u = V(math.cos(a), g.uniform(-.4, .4), math.sin(a)); w = u.cross(V(0, 1, 0)).normalized(); L = g.uniform(.05, .11); i = len(P); P += [c + u * L * x + w * L * y for x, y in ((-1, 0), (-.4, .42), (.35, .36), (1, 0), (.35, -.36), (-.4, -.42))]; F.append(tuple(range(i, i + 6)))
    me = D.meshes.new('galhos'); me.from_pydata([tuple(p) for p in P], [], F); return q.obj('galhos', me, M_('sombra_folha', (40, 70, 30), .9))
def pano_forno(M):
    """pano de prato dobrado na alça do forno"""
    x, y = FOG[0] + .06, FOG[1] - .30 - .052; w = .20; P, F, U = [], [], []; pf = [(-.0155, .31), (-.0125, .69), (-.009, .7085), (0, .713), (.009, .7085), (.0125, .69), (.0150, .43)]; n = 24
    for j in range(60):
        t = j / 59 * (len(pf) - 1); i = min(len(pf) - 2, int(t)); k = t - i; yy, zz = [pf[i][m] * (1 - k) + pf[i + 1][m] * k for m in (0, 1)]
        for c in range(n + 1): u = c / n; on = .0045 * math.sin(u * 15 + 1) * min(1, (.713 - zz) / .08); P.append((x + (u - .5) * w, y + yy + on, zz)); U.append((u, j / 59))
    F = [(j * (n + 1) + c, j * (n + 1) + c + 1, (j + 1) * (n + 1) + c + 1, (j + 1) * (n + 1) + c) for j in range(59) for c in range(n)]; me = D.meshes.new('pano_f'); me.from_pydata(P, [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; o = q.obj('pano_f', me, F_('pano_m', 'pano', .95), liso=True); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .0016; return o
def ob_elips(nome, c, r, m, seg=40): o = q.torno(nome, [(math.sin(t) * r[0], -math.cos(t) * r[2]) for t in np.linspace(1e-3, math.pi - 1e-3, 22)], m, seg, c); o.scale = (1, r[1] / r[0], 1); return o
def xicara_dec(c, cor, r=.040, h=.072):
    m = esmalte('xc_%d%d%d' % cor, cor); q.torno('xc', [(0, 0), (r * .70, 0), (r * .78, .004), (r, .024), (r, h - .002), (r - .0015, h), (r - .0035, h - .003), (r - .0038, .022), (r * .66, .006), (0, .006)], m, 64, c); q.tubo('xc_a', [(c[0] + r - .002, c[1], c[2] + h * .80), (c[0] + r + .020, c[1], c[2] + h * .76), (c[0] + r + .022, c[1], c[2] + h * .42), (c[0] + r - .002, c[1], c[2] + h * .28)], .0042, m, 10)
