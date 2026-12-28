"""t7 (os donos de ferro-velho), t8 (fechadura), t9 (hotel chique), t10 (a proposta), t11 (sucata), t12 (ninguém pode saber), t13 (acreditou), t14 (pagou)"""
from base import *
import cenarios as K, quarto as q, poses as PO
from cenas_a import notas
ouro = lambda: D.materials.get('ouro') or q.mat('ouro', (214, 164, 78), .28, 1)
def cortina(nome, x, y, w, h, m, z0=.02, dobras=9, giro=0):
    n, k = dobras * 10, 12; VV = [((i / (n - 1) - .5) * w, .055 * math.sin(i / (n - 1) * dobras * 2 * math.pi) * (.6 + .4 * j / (k - 1)) + .012 * math.sin(i * .9 + j), z0 + h * (1 - j / (k - 1))) for j in range(k) for i in range(n)]; o = malha_(nome, VV, grade_f(n, k, False), m); o.location = (x, y, 0); o.rotation_euler = (0, 0, math.radians(giro)); return o
def salao(mesa=True, cadeiras=True, placa=True, luzf=1.0, lustre=False):
    """salão de hotel de luxo de 1925: painéis com friso dourado, cortinas, lustre de ferro dourado, mesa comprida e a placa do hotel"""
    s = K.novo(.14, ceu='hotel_room', forca=.35); cr = K.cor('creme', (238, 226, 204), .7); az = K.cor('azul_p', (54, 92, 140), .65); o_ = ouro(); H = 3.9; K.sala(-3.3, 3.3, -3.0, 3.0, H, cr, K.tx('laminate_floor_03', 1.6, 'piso_h', .35), cr, abertas=('y0',), barra=K.cor('rodape', (250, 244, 230), .5), meia=(1.0, az))
    def painel(c, w, h, eixo='x'):
        for k in (0, 1):
            for sg in (-1, 1): sz = ((w, .022, .030) if k == 0 else (.030, .022, h)); of = V(0, 0, sg * h / 2) if k == 0 else V(sg * w / 2, 0, 0); p = V(*c) + (of if eixo == 'x' else V(0, of.x, of.z)); q.caixa('friso', p, sz if eixo == 'x' else (sz[1], sz[0], sz[2]), o_, bisel=.006)
    [painel((x, 2.985, 2.30), 1.25, 1.9) for x in (-2.45, 2.45)]; [painel((sg * 3.285, y, 2.30), 1.3, 1.9, 'y') for sg in (-1, 1) for y in (-1.9, 1.9)]; [painel((x, 2.985, .52), 1.25, .56) for x in (-2.45, -.82, .82, 2.45)]; q.caixa('cornija', (0, 2.93, H - .10), (6.6, .14, .16), o_, bisel=.03)
    jm = K.tela('luz_janela', forca=2.4, cor=(226, 238, 255)); co = K.cor('veludo', (150, 26, 40), .85)
    for sg in (-1, 1): J = K.quadro('janela', 1.3, 2.5, jm, (sg * 3.27, 0, 1.75), (0, 0, 90 * -sg)); [q.caixa('trave', (sg * 3.255, y, z), sz, K.cor('branco_j', (246, 242, 232), .5), bisel=.004) for y, z, sz in ((0, 1.75, (.03, .05, 2.5)), (0, 1.30, (.03, 1.3, .05)), (0, 2.35, (.03, 1.3, .05)))]; [cortina('cort', sg * 3.17, y, .52, 3.2, co, giro=90) for y in (-.78, .78)]; K.luz(f'l_j{sg}', 'area', (sg * 3.1, 0, 1.9), 95 * luzf, (.86, .93, 1), (0, 0, 1.0), 1.4, 2.2, reflete=False)
    if placa: K.quadro('placa_h', 2.35, .617, K.foto('placa_h', TX + 'hotel.png', .4, .5), (0, 2.975, 2.50), (0, 0, 0)); [q.caixa('moldura_p', (0, 2.972, 2.50 + sg * .325), (2.43, .03, .04), o_, bisel=.008) for sg in (-1, 1)]; [q.caixa('moldura_p', (sg * 1.195, 2.972, 2.50), (.04, .03, .69), o_, bisel=.008) for sg in (-1, 1)]
    if lustre:
        v, M = importa(GL + 'lustre.glb', 'lustre'); q_ = q.mat('vela', (250, 240, 214), .5); f = K.tela('luz_vela', forca=22, cor=(255, 206, 130)); v.scale = (.42,) * 3; bpy.context.view_layer.update(); topo = -9
        for o in list(M):
            z0 = min((o.matrix_world @ V(*c)).z for c in o.bound_box); fogo = o.name.startswith('tongue')
            if any('Ceil' in m.name for m in o.data.materials) or z0 > 1.45 * .42 and not fogo or not fogo and max((o.matrix_world @ V(*c)).z for c in o.bound_box) > 1.7 * .42: D.objects.remove(o, do_unlink=True); continue      # sem o forro de madeira e sem as correntes compridas
            if fogo: topo = max(topo, max((o.matrix_world @ V(*c)).z for c in o.bound_box))
            o.data.materials.clear(); o.data.materials.append(f if fogo else q_ if o.name.startswith('Candle_body') else o_)
        v.location = (0, .1, H - .12 - topo); q.torno('haste', [(.014, -1.3), (.014, 0)], o_, 14, (0, .1, H)); q.torno('florao', [(0, -.06), (.06, -.05), (.16, -.01), (.17, 0)], o_, 32, (0, .1, H))
    K.luz('l_lustre', 'ponto', (0, .1, 2.6), 95 * luzf, (1, .80, .52), raio=.25, reflete=False); K.luz('l_frente', 'area', (.6, -2.8, 2.7), 130 * luzf, (1, .95, .88), (0, .4, 1.2), 1.6, reflete=False)
    q.caixa('tapete', (0, .2, .006), (4.2, 3.0, .012), K.cor('tapete', (132, 26, 38), .95), bisel=.004); [q.caixa('tapete_b', (0, .2 + sg * 1.36, .008), (4.0, .07, .012), K.cor('tapete2', (222, 178, 92), .95), bisel=0) for sg in (-1, 1)]
    if mesa: mg = K.tx('stained_pine', 1.4, 'mogno', .25); q.caixa('tampo', (0, .25, .76), (2.6, .95, .05), mg, bisel=.012, seg=3); q.caixa('saia_m', (0, .25, .69), (2.4, .80, .09), mg, bisel=.004); [q.torno('perna', [(0, 0), (.03, 0), (.045, .10), (.030, .16), (.045, .45), (.050, .65), (0, .65)], mg, 20, (x, y, 0)) for x in (-1.15, 1.15) for y in (-.1, .6)]; [q.caixa('filete', (0, .25, .7865), (sx, sy, .0012), o_, bisel=0) for sx, sy in ()]
    if cadeiras:
        base = importa(GL + 'cadeira.glb', 'cad')[1][0]; x_ = base.modifiers.new('d', 'DECIMATE'); x_.ratio = .25; base.location = (0, 0, -30)
        for x, y, g in ((-2.15, -.55, 60), (2.15, -.55, -60), (-1.75, 1.75, 150), (1.75, 1.75, 210)): c = D.objects.new('cadeira', base.data); bpy.context.scene.collection.objects.link(c); m = c.modifiers.new('d', 'DECIMATE'); m.ratio = .25; c.location = (x, y, .012); c.rotation_euler = (0, 0, math.radians(g))
    return s
ZT = .785                                                                                    # tampo da mesa
def oficio(nome='ofc', larg=.21): return K.quadro(nome, larg, larg * 4 / 3, K.foto(nome + '_m', TX + 'oficio_c.png', .85, .15), curva=.006, n=12)
def maco(nome='maco', m=None):
    v = q.vazio(nome); a = q.caixa('mc', (0, 0, .019), (.19, .106, .036), D.materials.get('bloco') or K.cor('bloco', (206, 220, 196), .9), bisel=.001); b = K.quadro('mt', .19, .106, D.materials.get('nota_m') or K.foto('nota_m', TX + 'nota.png', .8, .2), (0, 0, .0376), (-90, 0, 0)); c = q.caixa('cinta', (0, 0, .019), (.034, .1075, .0384), D.materials.get('cinta_m') or K.cor('cinta_m', (190, 36, 44), .7), bisel=.001); [setattr(o, 'parent', v) for o in (a, b, c)]; return v
def lado(quem, nome, pos, giro, N, cab=lambda t: (4, 0, 0), roupa='roupa', rosto=None, frente=4, br=None, **k):
    """figurante de terno, parado e vivo"""
    A = terno(quem, pos, giro, **k)
    def pose(t): pose_pe(A, t, pos=pos[:2], giro=giro, frente=frente, cabeca=cab(t), vivo=.9); [A.solto(l, abre=12, frente=6, dobra=22, afasta=5) for l in 'lr'] if br is None else br(A, t)
    A.gravar(0, N - 1, pose, pre=0, segura=0); return vira_malha(A, nome, roupa, rosto)
def sucata(c, n=70, semente=3, raio=1.2, alt=.9):
    """monte de ferro-velho: vigas, canos, engrenagens e rodas"""
    r = np.random.default_rng(semente); ms = [q.mat('fer1', (140, 82, 50), .85, .2, tex=TX + 'ferrugem.png', escala=.5), q.mat('fer2', (96, 100, 106), .5, .7), q.mat('fer3', (72, 76, 84), .6, .5)]
    def eng(R, k): w = 2 * math.pi; P = [(math.cos(a) * R * (1 if (i // 2) % 2 else .84), math.sin(a) * R * (1 if (i // 2) % 2 else .84)) for i, a in enumerate(np.linspace(0, w, 56, endpoint=False))]; n_ = 56; h = R * .16; VV = [(x, y, z) for z in (0, h) for x, y in P] + [(x * .38, y * .38, z) for z in (0, h) for x, y in P]; F_ = [(i, (i + 1) % n_, n_ + (i + 1) % n_, n_ + i) for i in range(n_)] + [(2 * n_ + i, 3 * n_ + i, 3 * n_ + (i + 1) % n_, 2 * n_ + (i + 1) % n_) for i in range(n_)] + [(n_ + i, n_ + (i + 1) % n_, 3 * n_ + (i + 1) % n_, 3 * n_ + i) for i in range(n_)] + [((i + 1) % n_, i, 2 * n_ + i, 2 * n_ + (i + 1) % n_) for i in range(n_)]; return malha_('eng', VV, F_, ms[k], liso=False)
    for i in range(n):
        u = r.random() ** .6; a = r.uniform(0, 6.28); z = alt * (1 - u) * r.uniform(.4, 1); p = V(c[0] + math.cos(a) * raio * u, c[1] + math.sin(a) * raio * u * .8, c[2] + z + .06); k = int(r.integers(0, 3)); t = r.random(); g = (r.uniform(-40, 40), r.uniform(-40, 40), r.uniform(0, 360))
        if t < .45: L = r.uniform(.5, 1.3); o = q.caixa('viga', (0, 0, 0), (L, .09, .012), ms[k], bisel=.002); o2 = q.caixa('viga2', (0, 0, .04), (L, .012, .08), ms[k], bisel=.002); o2.parent = o
        elif t < .72: o = q.torno('cano', [(.030, 0), (.040, 0), (.040, 1.0 * r.uniform(.5, 1.1)), (.030, .9)], ms[k], 18)
        else: o = eng(r.uniform(.10, .26), k)
        o.location = p; o.rotation_euler = [math.radians(x) for x in g]
N7 = n_('t7')
@E.cena('t7', N7)
def t7(cache):
    """três donos de ferro-velho na frente da sucata; o convite lacrado cruza o estúdio e a câmera voa atrás dele até a mão do último"""
    s = azul(1.15, (-.4, -.3, 1.5)); K.luz('l_s', 'area', (1.8, -1.6, 2.6), 90, (1, .95, .88), (.9, 0, 1.2), 1.2, reflete=False); sucata((.35, 1.9, 0)); do, fe = pal('t7', 'donos'), pal('t7', 'ferro-velho'); olha = lambda f0, a, b: (lambda t: (-6 + 8 * sm((t * 30 - f0) / 8), a + (b - a) * sm((t * 30 - f0 + 5) / 10), 0))
    lado('chefao', 'dono1', (1.35, .30, 0), -14, N7, olha(5, 30, -25), 'roupa_b', x_(sobe=.8, abre=.4), cor=(84, 78, 66), fita=(40, 34, 28)); lado('conde', 'dono2', (.42, .45, 0), -4, N7, olha(12, 40, -30), 'roupa_b', x_(sobe=.8, abre=.5), cor=(70, 62, 54), fita=(30, 26, 24), tipo='coco'); A = terno('comprador', (-.55, -.05, 0), 8); e = A.OLHO.z; L = PO.Lugar((-.55, -.05, 0), 8); fim = V(-.68, -.44, 1.36); qp = fe - 1
    cam_e = cv([(-8, V(2.9, -1.9, 2.5)), (4, V(1.45, -.85, 1.80)), (12, V(.50, -.62, 1.72)), (qp - 2, fim + V(.05, -.03, .03)), (qp, fim), (N7 - 1, fim + V(0, 0, .02))]); v = K.quadro('convite', .24, .149, K.foto('convite_m', TX + 'envelope.png', .8, .2), curva=.002)
    for f in range(N7): p = Vector(cam_e(f)); d = Vector(cam_e(f + 1)) - Vector(cam_e(f - 1)); k = sm((f - qp + 6) / 6); K.anima(v, f, p + V(0, 0, .075) * k, (lerp(18 * math.sin(f * .7), 8, k), lerp(28 * math.sin(f * .5) - 25, 3, k), lerp(math.degrees(math.atan2(d.y, d.x)) + 200 if f < qp - 2 else 20, 12, k)))
    def pose(t):
        f = t * 30; k = sm((f - qp + 13) / 11); pose_pe(A, t, pos=(-.55, -.05), giro=8, frente=2 + 4 * k, cabeca=(-4 + 16 * sm((f - qp) / 7), 34 - 40 * sm((f - qp + 9) / 9), 0), vivo=.8); [A.solto(l, abre=13, frente=6, dobra=24, afasta=6) for l in 'lr']; from captura import mistura; Ma = A.M.copy(); p = Vector(cam_e(max(f, qp))) + V(.0, .0, .008); PO.pinca(A, L, 'r', np.array(p[:]), un(np.array([.25, -.45, .85])), un(np.array([.3, -.9, -.1])), eixo=(.1, 1, 0), cot=.7, ombro=4, diz='conv'); A.M = mistura(A, Ma, A.M, k)
    A.gravar(0, N7 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.6)), (qp, x_(sobe=1, abre=.6, mouth_open=.2)), (N7 - 1, x_(sobe=.8, abre=.2, mouth_corner_puller=.35))]); A.estado(0, .1, 0); [A.olhar(f, Vector(cam_e(f))) for f in range(0, N7, 3)]; A.ligar()
    cam_(N7, lambda f: Vector(cam_e(f - 7)) + V(.12, -.95, .10) + V(.5, -.1, -.05) * sm((f - qp + 4) / 10), lambda f: Vector(cam_e(f)).lerp(V(-.52, -.18, e - .12), .75 * sm((f - qp + 6) / 9) + .15), cv([(0, 28), (N7 - 1, 40)]), ab=9, inclina=cv([(0, 12), (qp, -5), (N7 - 1, 2)]), foco=lambda f: Vector(cam_e(f)).lerp(V(-.52, -.18, e), sm((f - qp) / 8)))
def conversa(N, forca=.8, f0=0, extras=True):
    """o golpista atrás da mesa; dois compradores de costas para a câmera"""
    if extras: lado('comprador', 'comp', (-.98, -.72, 0), 160, N, lambda t: (6, -10 + 3 * math.sin(t * 1.3), 0), frente=8); lado('chefao', 'dono1', (1.02, -.70, 0), 200, N, lambda t: (5, 12 + 3 * math.sin(t * 1.1 + 1), 0), 'roupa_b', frente=7, cor=(84, 78, 66), fita=(40, 34, 28))
N8 = n_('t8')
@E.cena('t8', N8)
def t8(cache):
    """buraco da fechadura: a câmera entra por ele e cai na reunião"""
    s = salao(cadeiras=False); conversa(N8); A = terno('conde', (0, 1.05, 0), 0); e = A.OLHO.z; torre(.42, (.0, .30, ZT)); se = pal('t8', 'secreta')
    def pose(t): pose_pe(A, t, pos=(0, 1.05), frente=8, cabeca=(8, 18 * math.sin(t * 3.2), 0), vivo=.7); [A.solto(l, abre=14, frente=12, dobra=34, afasta=6) for l in 'lr']
    A.gravar(0, N8 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(desce=.3, mouth_corner_puller=.5))]); A.estado(0, 0, 0); [A.olhar(f, V(1.4 * math.sin(f / 30 * 3.2), -1.5, 1.6)) for f in range(0, N8, 4)]; A.ligar()
    zf, yp = 1.32, -2.72; n = 96; P = []                                                      # contorno da fechadura: círculo em cima, saia embaixo
    for i in range(n): a = 2 * math.pi * i / n; x, z = math.sin(a), math.cos(a); P.append((x * .030, z * .030 + .018) if z > -.62 else (x * .030 / .784 * (1 + .55 * (-z - .62) / .38 * 1.0) * .80, .018 - .0186 - (-z - .62) / .38 * .062))
    aro = lambda k, y: [(x * k, y, z * k + zf) for x, z in P]; ret = lambda w, h, y: [((lambda c, s_: (c / max(abs(c) / w, abs(s_) / h), y, s_ / max(abs(c) / w, abs(s_) / h) + zf))(math.sin(2 * math.pi * i / n) or 1e-6, math.cos(2 * math.pi * i / n) or 1e-6)) for i in range(n)]
    ov = [(math.sin(2 * math.pi * i / n) * .085, yp - .012, math.cos(2 * math.pi * i / n) * .150 + zf - .015) for i in range(n)]; malha_('espelho', aro(1, yp + .05) + aro(1, yp - .012) + aro(1.12, yp - .016) + ov + [(x, yp, z) for x, y, z in ov], grade_f(n, 5), ouro()); pt = K.tx('stained_pine', 1.2, 'porta', .5); malha_('porta', [(x, yp, z) for x, y, z in ov] + ret(1.6, 2.2, yp), grade_f(n, 2), pt, [((x + 2) / 1.2, z / 1.2) for x, y, z in [(x, yp, z) for x, y, z in ov] + ret(1.6, 2.2, yp)], liso=False); malha_('porta_t', [(x, y + .05, z) for x, y, z in aro(1, yp)] + ret(1.6, 2.2, yp + .05), grade_f(n, 2), pt, liso=False); [q.torno('paraf', [(0, .004), (.006, .003), (.008, 0)], ouro(), 16, (0, yp - .013, zf - .015 + sg * .128), (math.pi / 2, 0, 0)) for sg in (-1, 1)]; [q.caixa('friso_pt', (sx * .55, yp - .01, zf), (.05, .03, 2.6), pt, bisel=.01) for sx in (-1, 1)]
    K.luz('l_porta', 'area', (.7, -3.7, 1.9), 46, (1, .93, .84), (0, yp, zf), .8, reflete=True); c = V(0, yp, zf + .016)
    cam_(N8, cv([(0, c + V(.26, -.62, .05)), (10, c + V(.05, -.30, .01)), (18, c + V(0, -.10, 0)), (23, c + V(0, .10, 0)), (N8 - 1, V(0, -1.75, 1.45))]), cv([(0, c), (12, c + V(0, .4, 0)), (20, V(0, .8, 1.42)), (N8 - 1, V(0, .9, 1.48))]), cv([(0, 34), (20, 26), (N8 - 1, 28)]), ab=10, inclina=cv([(0, -8), (18, 0), (N8 - 1, 3)]), foco=cv([(0, c), (10, c), (18, V(0, .9, 1.5)), (N8 - 1, V(0, .9, 1.5))]))
N9 = n_('t9')
@E.cena('t9', N9)
def t9(cache):
    """desce do lustre até a placa do hotel e a mesa"""
    s = salao(lustre=True); torre(.42, (.0, .30, ZT)); A = terno('conde', (0, 1.05, 0), 0); A.gravar(0, N9 - 1, lambda t: (pose_pe(A, t, pos=(0, 1.05), frente=6, cabeca=(6, 0, 0), vivo=.7), [A.solto(l, abre=16, frente=14, dobra=34, afasta=7) for l in 'lr']), pre=0, segura=0); caras(A, [(0, x_(sobe=.4, mouth_corner_puller=.9))]); A.estado(0, 0, 0); A.olhar(0, V(0, -2, 1.5)); A.ligar(); cam_(N9, cv([(0, V(-1.05, -1.20, 3.05)), (N9 - 1, V(.50, -2.45, 1.45))]), cv([(0, V(.05, .4, 2.95)), (N9 - 1, V(0, .9, 1.70))]), cv([(0, 26), (N9 - 1, 27)]), ab=9, inclina=cv([(0, 14), (N9 - 1, -3)]))
N10 = n_('t10')
@E.cena('t10', N10)
def t10(cache):
    """a proposta: ele mostra o papel carimbado e apresenta a torrinha em cima da mesa"""
    s = salao(cadeiras=False); conversa(N10); T0 = V(-.20, .34, ZT); torre(.42, T0); A = terno('conde', (.12, 1.02, 0), -4); e = A.OLHO.z; L = PO.Lugar((.12, 1.02, 0), -4); go, ve, to = pal('t10', 'governo'), pal('t10', 'vender'), pal('t10', 'torre'); P = oficio(); C0 = V(.36, .62, 1.40)
    pf = lambda f: C0 + V(0, .10, -.32) * (1 - sm((f - go + 9) / 9)) + V(.004 * math.sin(f * .2), 0, .008 * math.sin(f * .16))
    for f in range(N10): K.anima(P, f, pf(f), (-6, 2 * math.sin(f * .13), 10))
    def pose(t):
        f = t * 30; k = sm((f - ve + 6) / 10); pose_pe(A, t, pos=(.12, 1.02), giro=-4, frente=9 + 4 * k, cabeca=(6 + 4 * math.sin(f * .33), -14 + 20 * sm((f - go) / 8) - 4 * k, 3 * math.sin(f * .21)), vivo=.8); PO.pinca(A, L, 'l', np.array((pf(f) + V(.084, .015, -.035))[:]), un(np.array([-.80, -.14, .45])), un(np.array([-.2, .95, .1])), eixo=(.17, -.98, 0), cot=.75, ombro=4, diz='of'); from captura import mistura; A.solto('r', abre=14, frente=10, dobra=30, afasta=6); Ma = A.M.copy(); A.braco('r', np.array([-.34, .62, 1.10 + .015 * math.sin(f * .3)]), un(np.array([-.9, .3, -.2])), un(np.array([.35, -.85, -.25])), un(np.array([.35, .1, .92])), pose=PO.ABERTA, ombro=5); A.M = mistura(A, Ma, A.M, k)
    A.gravar(0, N10 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.3)), (go, x_(sobe=.8, dentro=.2)), (ve, x_(desce=.3)), (to, x_(sobe=.9)), (N10 - 1, x_(sobe=.7))]); BB.BG.fala(A, 3, N10 - 2, 4, .8, 6, .45); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(-1, -.8, 1.5)), (go, V(1.0, -.8, 1.6)), (ve, V(-1, -.8, 1.5)), (N10 - 1, V(-.9, -.8, 1.5)))]; A.ligar()
    cam_(N10, cv([(0, V(.10, -2.35, 1.66)), (go + 6, V(.30, -.62, 1.55)), (ve + 4, V(-.05, -.75, 1.38)), (N10 - 1, V(-.42, -.62, 1.02))]), cv([(0, V(0, .8, 1.36)), (go + 4, V(.18, .85, 1.42)), (ve + 2, V(-.02, .75, 1.28)), (N10 - 1, V(-.10, .55, 1.16))]), cv([(0, 30), (go + 6, 36), (N10 - 1, 27)]), ab=8, inclina=cv([(0, -7), (go + 4, 4), (N10 - 1, -5)]), foco=cv([(0, V(.1, .9, 1.6)), (ve, V(.1, .9, 1.6)), (N10 - 1, V(-.1, .55, 1.2))]))
def cacos(t, nz=11, semente=2):
    """corta a torre em pedaços (por andar e por canto); devolve [(objeto, centro)]"""
    me = t.data; P = np.array([v.co[:] for v in me.vertices]); C = np.array([p.center[:] for p in me.polygons]); H = P[:, 2].max(); r = np.random.default_rng(semente); kz = np.minimum(nz - 1, ((C[:, 2] / H) ** .8 * nz).astype(int)); chave = kz * 8 + (C[:, 0] > 0) * 1 + (C[:, 1] > 0) * 2 + ((np.abs(C[:, 0]) > np.abs(C[:, 1])) & (kz < 5)) * 4; out = []; L = np.array([p.vertices[:] if len(p.vertices) == 3 else (p.vertices[0], p.vertices[1], p.vertices[2]) for p in me.polygons]); F_ = [tuple(p.vertices) for p in me.polygons]
    for c in np.unique(chave):
        ix = np.where(chave == c)[0]; vs = np.unique(np.concatenate([F_[i] for i in ix])); mp = {a: b for b, a in enumerate(vs)}; ce = P[vs].mean(0); m2 = D.meshes.new('caco'); m2.from_pydata((P[vs] - ce).tolist(), [], [tuple(mp[a] for a in F_[i]) for i in ix]); o = q.obj('caco', m2, me.materials[0]); out.append((o, ce, np.ptp(P[vs], axis=0)))
    t.hide_render = True; t.location = (0, 0, -40); return out
N11 = n_('t11')
@E.cena('t11', N11)
def t11(cache):
    """a torrinha desmonta inteira em cima da mesa e vira um monte de ferro"""
    s = salao(cadeiras=False); T0 = V(0, .22, ZT); t = torre(.46, T0); CA = cacos(t); su = pal('t11', 'sucata') - 3; r = np.random.default_rng(5); po = K.cor('po_f', (170, 110, 70), .9)
    for o, c, tam in CA:
        z0 = c[2]; f0 = su + 7 * (z0 / .46) * .55 + r.uniform(0, 1.5); a = math.atan2(c[1], c[0]) + r.uniform(-.7, .7); d = r.uniform(.02, .16) + .10 * (z0 / .46); zr = min(tam) * .5 + .012 + r.uniform(0, .05) * (1 - d / .3); g0 = r.uniform(-1, 1, 3) * 420; q0 = math.sqrt(max(.0, 2 * (z0 - zr) / 9.8)) * 30
        for f in range(N11):
            u = max(0, f - f0); k = min(1, u / max(2.5, q0)); z = z0 - (z0 - zr) * k * k; pu = u - max(2.5, q0); z += .035 * math.exp(-max(0, pu) / 3) * abs(math.sin(max(0, pu) * .75)) * (pu > 0); w = min(1, u / (max(2.5, q0) + 4)); dd = d * (1 - (1 - w) ** 2); K.anima(o, f, T0 + V(c[0] + math.cos(a) * dd, c[1] + math.sin(a) * dd, z), tuple(g0 * (1 - (1 - w) ** 2) * (1 if tam[2] < .1 else .45)))
    n = 260; a = r.uniform(0, 6.28, n); v = r.uniform(.2, .9, n); vz = r.uniform(.2, 1.1, n); q0 = su + r.uniform(1, 8, n)
    def onde(f): u = (f - q0) / 30; p = np.stack([T0.x + np.cos(a) * v * u, T0.y + np.sin(a) * v * u, T0.z + .02 + vz * u - 3.2 * u * u], 1); p[(u < 0) | (p[:, 2] < T0.z)] = np.nan; return p
    BB.particulas('po', n, po, onde, .0032, 5); cam_(N11, cv([(0, T0 + V(.42, -.75, .16)), (N11 - 1, T0 + V(-.16, -.60, .30))]), cv([(0, T0 + V(0, 0, .22)), (su + 6, T0 + V(0, 0, .14)), (N11 - 1, T0 + V(0, 0, .06))]), cv([(0, 28), (su, 30), (N11 - 1, 40)]), ab=9, inclina=cv([(0, 9), (N11 - 1, -7)]))
APONTA = dict(index=(6, 4, 2), middle=(72, 88, 50), ring=(76, 90, 52), pinky=(76, 88, 50), polegar=.95)
N12 = n_('t12')
@E.cena('t12', N12)
def t12(cache):
    """dedo na boca: segredo"""
    s = salao(cadeiras=False); A = terno('conde', (0, .2, 0), 0); e = A.OLHO.z; ni = pal('t12', 'ninguém'); K.luz('l_r', 'area', (-.8, -1.2, e + .3), 16, (1, .92, .82), (0, .1, e - .05), .5, reflete=False)
    def pose(t):
        f = t * 30; k = sm((f - ni + 5) / 8); pose_pe(A, t, pos=(0, .2), frente=9, cabeca=(7, 16 * (1 - k) - 10 * k + 10 * sm((f - 22) / 6), 5 * k), vivo=.5); [A.solto(l, abre=12, frente=8, dobra=26, afasta=5) for l in 'lr']; from captura import mistura; Ma = A.M.copy(); boca = np.array(ponto_c(A, V(.003, A.OLHO.y - .044, e - .074))); alvo = boca; m_ = alvo - np.array([0, 0, 1]) * .17
        for _ in range(4): A.M = Ma.copy(); A.braco('r', m_, un(np.array([-.65, .2, -.75])), un(np.array([.10, .05, 1.])), un(np.array([.35, .95, 0])), pose=APONTA, ombro=5); tip = A.P('index_03_r') + un(A.P('index_03_r') - A.P('index_02_r')) * .024; m_ = m_ + (alvo + np.array([0, 0, .010]) - tip)
        A.M = mistura(A, Ma, A.M, k)
    A.gravar(0, N12 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.3)), (ni + 2, x_(desce=.45, aperta=.35, mouth_pursing=.8)), (24, x_(desce=.4, aperta=.3, mouth_pursing=.7)), (N12 - 1, x_(sobe=.6, mouth_corner_puller=.5, mouth_pursing=.3))]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(1.2, -1.5, 1.6)), (ni, V(-1.2, -1.5, 1.6)), (18, V(-1.0, -1.5, 1.6)), (24, V(0, -1.8, 1.65)), (N12 - 1, V(0, -1.8, 1.65)))]; A.ligar()
    cam_(N12, cv([(0, V(.42, -1.05, e - .12)), (N12 - 1, V(-.10, -.62, e - .04))]), cv([(0, V(0, .02, e - .10)), (N12 - 1, V(0, .02, e - .055))]), 44, ab=9, inclina=cv([(0, 6), (N12 - 1, -4)]), foco=lambda f: V(0, -.05, e))
def ponto_c(A, p):
    """ponto preso à cabeça (dado com ele em pé na origem), no espaço da pose que está sendo feita"""
    i = A.ix['head']; return (A.M[i] @ np.linalg.inv(A.R0[i]) @ np.append(np.array((ossoT(A) @ Vector(p))[:]), 1.0))[:3]
N13 = n_('t13')
@E.cena('t13', N13)
def t13(cache):
    """o comprador: os olhos crescem e o sorriso abre"""
    s = salao(cadeiras=False); lado('conde', 'golpista', (.62, 1.0, 0), -25, N13, lambda t: (4, 10, 0), rosto=x_(sobe=.5, mouth_corner_puller=.9)); torre(.42, (-.30, .30, ZT)); A = terno('comprador', (-.05, -.75, 0), 0); e = A.OLHO.z; ac = pal('t13', 'acreditou'); K.luz('l_r', 'area', (-.9, -2.0, e + .35), 22, (1, .94, .86), (0, -.85, e - .05), .6, reflete=False)
    def pose(t): f = t * 30; k = sm((f - ac + 3) / 8); pose_pe(A, t, pos=(-.05, -.75), frente=3 + 4 * k, cabeca=(10 - 12 * k + 5 * math.sin(max(0, f - ac - 3) * .75) * k, 14 - 16 * k, 0), vivo=.8); [A.solto(l, abre=13, frente=6, dobra=24, afasta=6) for l in 'lr']
    A.gravar(0, N13 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(desce=.5, dentro=.2)), (ac - 4, x_(desce=.4, dentro=.3)), (ac + 5, x_(sobe=1, abre=1, mouth_open=.28, mouth_corner_puller=.5)), (N13 - 1, x_(sobe=1, abre=.6, mouth_corner_puller=.8, mouth_open=.14))]); A.estado(0, .1, 0); [A.olhar(f, p) for f, p in ((0, V(.5, -2, 1.2)), (ac - 2, V(.4, -2, 1.3)), (ac + 3, V(0, -2.4, 1.7)), (N13 - 1, V(0, -2.4, 1.7)))]; A.ligar(); cam_(N13, cv([(0, V(-.62, -1.65, e + .10)), (N13 - 1, V(.04, -1.42, e - .02))]), cv([(0, V(0, -.8, e - .12)), (N13 - 1, V(-.04, -.82, e - .05))]), 42, ab=8, inclina=cv([(0, -8), (N13 - 1, 3)]), foco=lambda f: V(-.05, -.88, e))
N14 = n_('t14')
@E.cena('t14', N14)
def t14(cache):
    """maços de dinheiro batem na mesa"""
    s = salao(cadeiras=False); torre(.42, (-.30, .48, ZT)); A = terno('conde', (.05, 1.02, 0), 0); A.gravar(0, N14 - 1, lambda t: (pose_pe(A, t, pos=(.05, 1.02), frente=10, cabeca=(14, 0, 0), vivo=.7), [A.solto(l, abre=15, frente=14, dobra=34, afasta=7) for l in 'lr']), pre=0, segura=0); caras(A, [(0, x_(sobe=.7, mouth_corner_puller=1.1))]); A.estado(0, 0, 0); A.olhar(0, V(.06, .05, .9)); A.ligar(); pa = pal('t14', 'pagou'); C = V(.06, .05, ZT)
    for k, (x, y, z, g, f0) in enumerate(((-.12, .06, 0, 8, 0), (.12, .09, 0, -10, 2), (0, -.06, 0, 4, 3), (-.02, .05, .0386, -14, pa), (.05, .02, .0772, 12, pa + 3))):
        m = maco(f'mc{k}')
        for f in range(N14): h = quica(f, f0, .55, 5) if f0 else 0; K.anima(m, f, C + V(x, y, z + h), (26 * min(1, h * 3) * (-1) ** k, 18 * min(1, h * 3), g + 40 * h))
    def tr(k, f, R): u = (f - pa) / 30; return None if u < 0 else C + V((R[7] - .5) * 1.6 * u, (R[6] - .5) * 1.2 * u, .06 + (1.2 + R[5]) * u - 3.0 * u * u)
    notas(N14, 9, tr, .19, 8, 'nv'); cam_(N14, cv([(0, C + V(-.44, -.52, .20)), (N14 - 1, C + V(.10, -.50, .26))]), cv([(0, C + V(0, 0, .06)), (N14 - 1, C + V(.02, .05, .09))]), cv([(0, 32), (N14 - 1, 34)]), ab=9, inclina=cv([(0, 10), (N14 - 1, -5)]))
