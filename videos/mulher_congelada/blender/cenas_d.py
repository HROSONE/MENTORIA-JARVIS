"""c15 e c16: de volta em casa e o final que emenda no começo"""
from inverno import *
from base import *
from cenas_c import some_malha, pes, bata, leito, arvore_bv
import cenas_hospital as HO, cama as BR
from poses import LADOS, Z as Z3, pinca, prende, PINCA
N15 = n_('c15')
def sala():
    """sala azul-clara quentinha: sofá comprido, janela com neve lá fora, abajur"""
    s = K.novo(.15); s['expo'] = .50; pa = K.cor('parede_s', (138, 186, 218), .9); br = K.cor('branco_s', (232, 236, 238), .5); tec = K.cor('sofa_s', (226, 214, 196), .95); ma = K.cor('madeira_s', (142, 92, 58), .5); X = 2.62; jy, jz, jl, jh = -.62, 1.92, .92, 1.10
    q.caixa('piso', (.9, 0, .30), (6, 6, .06), ma, bisel=0); [q.caixa('par', c, t, pa, bisel=0) for c, t in (((X, (jy - jl / 2 - 3) / 2, 1.8), (.1, 3 + jy - jl / 2, 3.2)), ((X, (jy + jl / 2 + 3) / 2, 1.8), (.1, 3 - jy - jl / 2, 3.2)), ((X, jy, (jz - jh / 2 + .2) / 2), (.1, jl, jz - jh / 2 - .2)), ((X, jy, (jz + jh / 2 + 3.4) / 2), (.1, jl, 3.4 - jz - jh / 2)))]
    [q.caixa('par_l', (.9, sy * 2.6, 1.8), (6, .1, 3.2), pa, bisel=0) for sy in (-1, 1)]; q.caixa('par_f', (-2.0, 0, 1.8), (.1, 6, 3.2), pa, bisel=0); q.caixa('teto', (.9, 0, 3.4), (6, 6, .08), br, bisel=0)
    q.caixa('fora', (X + .5, jy, jz), (.02, 2.6, 2.6), K.tela('luz_fora', None, 2.6, (206, 226, 250)), bisel=0); r = np.random.default_rng(3); m = K.cor('floco_s', (255, 255, 255), .8)
    for a in (-1, 0, 1): q.caixa('mold', (X - .05, jy + a * jl / 2, jz), (.06, .06 if a else .035, jh + .06), br, bisel=.005); q.caixa('mold', (X - .05, jy, jz + a * jh / 2), (.06, jl + .06, .06 if a else .035), br, bisel=.005)
    q.caixa('peitoril', (X - .10, jy, jz - jh / 2 - .04), (.20, jl + .16, .04), br, bisel=.008); [q.caixa('neve_j', (X + .10, jy, jz - jh / 2 + .03), (.12, jl, .10), m_neve(), bisel=.04, seg=4)]
    q.caixa('assento', (1.05, 0, .60), (1.75, 1.16, .29), tec, bisel=.07, seg=5); e = q.caixa('encosto', (2.12, 0, .98), (.30, 1.30, .86), tec, bisel=.11, seg=6); e.rotation_euler = (0, math.radians(20), 0); [q.caixa('braco_s', (1.55, sy * .69, .76), (1.0, .22, .52), tec, bisel=.09, seg=5) for sy in (-1, 1)]
    al = q.caixa('almofada', (1.90, 0, 1.12), (.16, .62, .48), K.cor('almof', (96, 154, 196), .95), bisel=.075, seg=6); al.rotation_euler = (0, math.radians(24), 0)
    v = q.vazio('ab', (2.25, .98, .33)); q.PAI[0] = v; q.torno('ab_pe', [(0, .02), (.15, .02), (.16, 0), (.018, .03), (.014, 1.18), (0, 1.18)], ma, 40); q.torno('ab_cup', [(.20, 1.10), (.13, 1.40), (.125, 1.40), (.195, 1.10)], K.tela('luz_cupula', None, 3.2, (255, 206, 140)), 48); q.PAI[0] = None; K.luz('l_ab', 'ponto', (2.1, .90, 1.62), 20, (1, .72, .42), raio=.10)
    K.quadro('foto_p', .46, .34, K.foto('foto_p', TX + 'quadro_neve.png', .5), (X - .065, .55, 2.12), (0, 0, -90)); q.caixa('mold_f', (X - .056, .55, 2.12), (.016, .52, .40), ma, bisel=.006); K.luz('l_jan15', 'area', (2.4, jy, 2.0), 22, (.86, .94, 1), (.9, 0, .9), .9, reflete=False); K.luz('l_ench', 'area', (-.6, -1.3, 2.4), 46, (1, .93, .84), (1.0, 0, .95), 1.2, reflete=False); return s
def travesseiro(nome, l, h, e, m, n=40):
    """almofada fofa: barriga no meio, quinas em ponta e costura fina na borda (em pé no plano YZ)"""
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing='ij'); g = np.clip((1 - u ** 4) * (1 - v ** 4), 0, 1) ** .55; r = np.random.default_rng(4); du, dv = 1 - .10 * (1 - v ** 2) * abs(u), 1 - .10 * (1 - u ** 2) * abs(v); Y_, Z_ = u * l / 2 * du, v * h / 2 * dv; ru = .006 * np.sin(u * 7 + v * 3) * g; i = np.arange(n * n).reshape(n, n); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    me = D.meshes.new(nome); me.from_pydata(np.concatenate([np.stack([-g * e - ru, Y_, Z_], -1).reshape(-1, 3), np.stack([g * e, Y_, Z_], -1).reshape(-1, 3)]).tolist(), [], F[:, ::-1].tolist() + (F + n * n).tolist()); return q.obj(nome, me, m, liso=True)
@E.cena('c15', N15)
def c15(cache):
    """dedos dos pés mexendo, só com bolhinhas; o foco sobe até o sorriso dela"""
    s = sala(); A = moca((1.36, 0, 0), -90, tex='normal', casaco=False); bata(A, 'malha_v.webp'); some_malha(A, 'calca', 'sapatos'); pe = pes(A, cor=(1.50, 1.03, .82, 1)); bo = pal('c15', 'bolhas')
    def mexe(L, t):
        for l, s_ in LADOS: a = math.radians(9 * math.sin(t * 9 + (s_ < 0) * .9) + 5 * math.sin(t * 5.3 + s_)); c, k = math.cos(a), math.sin(a); A.gira('ball_' + l, np.array([[c, 0, k], [0, 1, 0], [-k, 0, c]])); b = math.radians(3.5 * math.sin(t * 2.6 + s_)); c, k = math.cos(b), math.sin(b); A.gira('foot_' + l, np.array([[1, 0, 0], [0, c, -k], [0, k, c]]))
    leito(A, N15, sobe=.72, baixa=lambda f: 6 + 2 * math.sin(f * .16), vira=lambda f: 5 * math.sin(f * .10), extra=mexe); caras(A, [(0, x_(sobe=.12, dentro=.25, aperta=.12, mouth_corner_puller=.5)), (int(N15 * .6), x_(sobe=.12, dentro=.28, aperta=.18, mouth_corner_puller=.62)), (N15 - 6, x_(sobe=.18, dentro=.30, aperta=.24, mouth_corner_puller=.72, mouth_open=.03))]); A.olhar(0, V(.5, 0, .85)); A.olhar(int(N15 * .62), V(.5, 0, .85)); A.olhar(int(N15 * .72), V(.55, .08, 1.58)); A.estado(0, 0, 0); A.ligar(); bpy.context.scene.frame_set(0)
    bv, = arvore_bv(pe); mb = K.cor('bolha', (244, 196, 170), .10, spec=.8); mv = K.cor('bolha_borda', (232, 158, 142), .5); r = np.random.default_rng(8); Mb = lambda l: A.arm.matrix_world @ A.arm.pose.bones['ball_' + l].matrix; tot = 0
    for l, s_ in LADOS:
        b = A.arm.matrix_world @ A.arm.pose.bones['ball_' + l].head; M0 = Mb(l).inverted(); pts = []
        for i, dy in enumerate(np.linspace(-.036, .036, 5)):
            zz = [h for z in np.linspace(b.z + .02, b.z + .095, 26) for h in [bv.ray_cast(V(b.x - .3, b.y + dy, z), V(1, 0, 0))] if h[0] and h[0].x < b.x + .05]
            if zz: h = zz[int(len(zz) * .80)]; pts.append((h[0], h[1]))
        for i, (p, n) in enumerate(pts):
            if (i + (s_ < 0)) % 5 == 3: continue
            rb = r.uniform(.0038, .0054); o = q.torno('bolha', [(0, rb * .62), (rb * .45, rb * .55), (rb * .80, rb * .30), (rb, 0), (rb * .9, -rb * .3)], mb, 24); o2 = q.torno('borda', [(0, rb * .10), (rb * 1.30, rb * .05), (rb * 1.5, -rb * .05), (0, -rb * .1)], mv, 24); tot += 1
            o['p'] = o2['p'] = (M0 @ p)[:]; o['n'] = o2['n'] = (M0.to_3x3() @ n)[:]; o['l'] = o2['l'] = l
    BO = [o for o in D.objects if o.name.startswith(('bolha', 'borda')) and 'p' in o]; print('BOLHAS', tot)
    for f in range(N15):
        bpy.context.scene.frame_set(f)
        for o in BO: m = Mb(o['l']); o.rotation_mode = 'QUATERNION'; o.location = m @ V(*o['p']); o.rotation_quaternion = (m.to_3x3() @ V(*o['n'])).to_track_quat('Z', 'Y'); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    bpy.context.scene.frame_set(0); lc = BR.lencol(A, x0=.84, x1=1.34, y=.50, folga=.020, teto=1.03); colo = travesseiro('almofada_colo', .44, .34, .090, K.cor('almof_c', (222, 158, 62), .95)); colo.location = (1.10, 0, .965); colo.rotation_euler = (0, math.radians(26), 0); lc.data.materials[0] = K.cor('manta', (92, 146, 188), .95); cab = A.arm.matrix_world @ A.arm.pose.bones['head'].head; dd = V(.50, 0, .87); w = lambda u: sm((u - .52) / .34)
    camera(N15, lambda u: V(lerp(.14, .58, w(u)) + .05 * u, lerp(lerp(.16, -.05, u), .10, w(u)), lerp(lerp(.90, .96, u), 1.60, w(u))), lambda u: V(lerp(dd.x, cab.x, w(u)), lerp(lerp(.07, -.03, u), 0, w(u)), lerp(dd.z, cab.z - .07, w(u))), lambda u: lerp(44, 54, w(u)), foco=lambda u: lerp(.36, cab.x - .60, w(u)), ab=10, inclina=lambda u: lerp(-9, 3, sm(u)))
N16 = n_('c16')
@E.cena('c16', N16)
def c16(cache):
    """noite: atrás da janela, com a chave do carro na mão; o vidro congela e o rosto dela volta a ser o do começo"""
    s = noite(expo=.40); A = moca((0, 0, 0), 0, tex='degelo', casaco=False); bata(A, 'malha_v.webp'); g = pal('c16', 'gelo'); pq = pal('c16', 'porque'); w = K.cor('tabua_casa', (142, 62, 48), .7); br = K.cor('branco_casa', (226, 230, 234), .5); Y = -.40; jl, jz, jh = 1.02, 1.42, 1.18
    for i in range(30):
        z = .06 + i * .118
        [q.caixa('tabua', ((a + b) / 2, Y - .05, z), (b - a, .06, .112), w, bisel=.006) for a, b in (((-3, -jl / 2 - .05), (jl / 2 + .05, 3)) if jz - jh / 2 - .05 < z < jz + jh / 2 + .05 else ((-3, 3),))]
    [q.caixa('mold', (a * (jl / 2 + .045), Y - .09, jz), (.09, .09, jh + .18), br, bisel=.006) for a in (-1, 1)]; [q.caixa('mold', (0, Y - .09, jz + a * (jh / 2 + .045)), (jl + .18, .09, .09), br, bisel=.006) for a in (-1, 1)]; q.caixa('peit', (0, Y - .13, jz - jh / 2 - .10), (jl + .30, .18, .05), br, bisel=.008); q.caixa('neve_p', (0, Y - .14, jz - jh / 2 - .045), (jl + .24, .15, .085), m_neve(), bisel=.038, seg=4)
    pi = K.cor('interno', (168, 146, 118), .9); q.caixa('int_f', (0, 2.6, 1.4), (5, .1, 3.2), pi, bisel=0); [q.caixa('int_l', (a * 2.4, 1.1, 1.4), (.1, 3.2, 3.2), pi, bisel=0) for a in (-1, 1)]; q.caixa('int_t', (0, 1.1, 2.9), (5, 3.2, .1), pi, bisel=0); q.caixa('int_c', (0, 1.1, -.03), (5, 3.2, .06), K.cor('mad', (120, 78, 50), .6), bisel=0)
    q.caixa('porta_i', (-.85, 2.53, 1.05), (.86, .05, 2.1), K.cor('porta_i', (112, 164, 200), .5), bisel=.01); v = q.vazio('ab', (.86, 2.0, 0)); q.PAI[0] = v; q.torno('ab_pe', [(0, .02), (.15, .02), (.16, 0), (.018, .03), (.014, 1.38), (0, 1.38)], pi, 32); q.torno('ab_cup', [(.21, 1.32), (.13, 1.64), (.125, 1.64), (.205, 1.32)], K.tela('luz_cupula', None, 3.6, (255, 200, 130)), 48); q.PAI[0] = None; K.luz('l_int', 'ponto', (.80, 1.75, 1.85), 80, (1, .74, .44), raio=.12); K.luz('l_int2', 'area', (-.7, .7, 2.4), 34, (1, .80, .56), (0, 0, 1.4), .6)
    ro = K.luz('l_rosto', 'area', (-.75, -1.5, 2.1), 24, (.72, .85, 1), (0, -.05, 1.5), .5, reflete=False); malha_neve('chao_f', lambda x, y: .02 * np.sin(x * 2 + y), -4, 4, -7, -.55, .08, m_neve()); neve_caindo((0, -2.15), 1300, 2.8, 2.8, .9, (.3, .05), .0046)
    from cenas_dia1b import Lugar
    L = Lugar((0, 0), 0); ch = V(-.045, -.235, 1.30); mex = lambda f: V(.004 * math.sin(f * .35), 0, .006 * math.sin(f * .22) - .012 * em(f, g, g + 14))
    def pose(t):
        f = t * 30; d = em(f, g - 6, g + 6); pose_pe(A, t, frente=2, cabeca=(14 * (1 - d) + 1 * d, 3 * math.sin(f * .22) * d * (1 - em(f, pq - 6, pq + 4)), 3 * (1 - d)), vivo=1 - em(f, pq - 4, pq + 8)); A.solto('l', abre=10, frente=8, dobra=24)
        pinca(A, L, 'r', np.array(ch + mex(f)), atuar.un(np.array([.42, -.42, .55])), atuar.un(np.array([.55, .25, -.55])), pose=PINCA, cot=.55, diz='chave')
    A.gravar(0, N16 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(dentro=.5)), (g, x_(dentro=.9, sobe=.15, mouth_open=.06)), (pq - 2, x_(dentro=.9, sobe=.2)), (pq + 10, x_(dentro=.35, mouth_open=.12))]); [A.cara(f, eye_left_opened_up=v_, eye_right_opened_up=v_) for f, v_ in ((0, 0), (pq - 2, 0), (pq + 10, .4))]; A.estado(0, 1, 0); A.estado(pq - 8, 1, 0); A.estado(N16 - 3, 0, 0); A.olhar(0, V(*ch)); A.olhar(g - 6, V(*ch)); A.olhar(g + 2, V(.5, -4, .8)); A.olhar(pq - 6, V(-.4, -4, .9)); A.olhar(pq + 2, V(0, -3, 1.56)); A.ligar()
    pr = q.mat('prata_ch', (206, 210, 216), .22, 1); pt = K.cor('chave_p', (24, 26, 30), .4); az = K.cor('chaveiro', (60, 140, 210), .35); rz = q.vazio('chaves'); q.PAI[0] = rz; q.rosca('argola', .0135, .0011, pr, (0, 0, -.0135)) if hasattr(q, 'rosca') else q.tubo('argola', [(.0135 * math.sin(a), 0, -.0135 - .0135 * -math.cos(a) - 0) for a in np.linspace(0, 6.2832, 25)], .0011, pr)
    for k, ang in enumerate((-14, 17)): e = q.vazio('ch%d' % k, (0, 0, -.026), (0, math.radians(ang), 0)); q.PAI[0] = e; e.parent = rz; q.caixa('cabeca_ch', (0, .001 * k, -.017), (.022, .0050, .030), pt if k == 0 else az, bisel=.0022, seg=3); q.caixa('lamina', (0, .001 * k, -.050), (.0072, .0020, .040), pr, bisel=.0006); [q.caixa('dente', (.0042, .001 * k, -.044 - i * .0062), (.0028, .0020, .0034), pr, bisel=0) for i in range(4)]
    q.PAI[0] = None
    for f in range(N16): p = ch + mex(f); rz.location = p; rz.rotation_euler = (math.radians(4 * math.sin(f * .31)), math.radians(7 * math.sin(f * .27)), math.radians(12)); rz.keyframe_insert('location', frame=f); rz.keyframe_insert('rotation_euler', frame=f)
    # a geada nasce nas quinas do vidro e fecha até sobrar só o rosto
    r = np.random.default_rng(6); mg = K.cor('geada', (226, 238, 250), .4, spec=.5); n = 46000; x, z = r.uniform(-jl / 2, jl / 2, n), r.uniform(-jh / 2, jh / 2, n); bd = np.minimum(jl / 2 - abs(x), jh / 2 - abs(z)); a = np.arctan2(z, x); rf = np.hypot(x / 1.0, (z - .12) / 1.22); on = .06 * np.sin(a * 9 + 1) + .045 * np.sin(a * 17) + .03 * np.sin(a * 31 + 2) + r.normal(0, .02, n); ch_ = (rf + on); ordem = 1 - np.clip((ch_ - .125) / .52, 0, 1); ok = (ch_ > .125) & (r.random(n) < np.clip((ch_ - .125) / .10, .12, 1)); x, z, ordem = x[ok], z[ok], ordem[ok]; H = 16; F0, F1 = 6, int(N16 * .68)
    for i in range(H):
        k = (ordem >= i / H) & (ordem < (i + 1) / H + (i == H - 1))
        if k.sum(): P = np.stack([x[k], np.full(k.sum(), Y - .052), z[k] + jz], 1); o = cristais(f'vidro_gelo{i}', P, np.stack([r.normal(0, 1, k.sum()), np.full(k.sum(), -.35), r.normal(0, 1, k.sum())], 1), .0062, mg, r, .22); K.some(o, [(0, 0), (int(lerp(F0, F1, (i / H) ** .8)), 1)])
    # camada fina na frente do rosto: a câmera termina a um palmo do vidro
    n = 34000; a, rr = r.uniform(0, 6.2832, n), .20 * np.sqrt(r.random(n)); c0 = np.array([.024, 1.553]); bo = .043 * (1 + .16 * np.sin(a * 7 + 1) + .10 * np.sin(a * 13) + .07 * np.sin(a * 29 + 2)) + r.normal(0, .0022, n); e = rr / bo; ok = (e > 1) & (r.random(n) < np.clip((e - .95) / .5, .15, 1)); a, rr = a[ok], rr[ok]; fora_ = r.random(len(rr)) < np.clip((.205 - rr) / .07, 0, 1); a, rr = a[fora_], rr[fora_]; od = np.clip(1 - np.clip((rr - .04) / .16, 0, 1) + r.normal(0, .06, len(rr)), 0, .999)
    for i in range(H):
        k = (od >= i / H) & (od < (i + 1) / H + (i == H - 1))
        if k.sum(): P = np.stack([c0[0] + rr[k] * np.cos(a[k]), np.full(k.sum(), Y - .056), c0[1] + rr[k] * np.sin(a[k]) * 1.25], 1); o = cristais(f'vidro_fino{i}', P, np.stack([r.normal(0, 1, k.sum()), np.full(k.sum(), -.35), r.normal(0, 1, k.sum())], 1), .0026, mg, r, .26); K.some(o, [(0, 0), (int(lerp(N16 * .60, N16 - 5, i / H)), 1)])
    ol = V(0, -.115, 1.535); camera(N16, lambda u: V(lerp(lerp(.62, .30, u), .03, sm((u - .30) / .70)), lerp(-2.35, -.62, sm(u * 1.02)), lerp(1.28, 1.56, sm(u))), lambda u: V(0, -.1, lerp(1.36, ol.z - .012, sm(u * 1.1))), lambda u: lerp(56, 50, sm(u)), foco=lambda u: lerp(2.2, .50, sm(u * 1.02)), ab=9, inclina=lambda u: lerp(-7, 14, sm(u)))
