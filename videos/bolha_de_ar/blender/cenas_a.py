"""c1, c2: o gancho no estúdio. O mergulhador ilumina a escotilha, vê uma mão, e a mão agarra a dele"""
from base import *
import mar
HZ = 1.36; HY = .55; RB = .33                                                              # centro da escotilha (x = 0), face da chapa em y = HY; ele olha para +Y
def _D(i, m, r, p, t): return dict(index=i, middle=m, ring=r, pinky=p, polegar=t)
MOLE = _D((14, 24, 14), (20, 30, 18), (26, 34, 20), (30, 36, 22), .30); ABERTA = _D((2, 8, 5), (3, 10, 6), (5, 12, 8), (8, 14, 9), .05); RETA = _D((0, 4, 2), (0, 4, 2), (0, 4, 2), (0, 4, 2), .35)
C_ = np.array([0, HY - .27, HZ]); G_ = .017                                                # meio do aperto; metade da distância entre as palmas
XM, XH = -.20, .20                                                                         # os dois usam a mão DIREITA: o ombro direito de cada um fica em x = 0
def mao_h(H, p, w, d=(0, -1, -.10), pa=(1, 0, .05), pose=MOLE): H.braco('r', np.asarray(p, float), un(np.array([-.5, .3, -.8])), un(np.array(d, float)), un(np.array(pa, float)), pose=pose, ombro=4)
def mao_m(M, p, d=(0, 1, -.10), pa=(-1, 0, .05), pose=ABERTA): M.braco('r', np.asarray(p, float), un(np.array([.6, -.3, -.75])), un(np.array(d, float)), un(np.array(pa, float)), pose=pose, ombro=3)
def busca(M, H, C):
    """testa muitos encaixes das duas mãos abertas (inclinação, giro, folga, avanço) e fica com o que encosta palma com palma sem atravessar"""
    f_ = TX + 'aperto.json'
    if os.path.exists(f_): return json.load(open(f_))
    M.zera(); H.zera(); corpo_m(M, 0); M0 = M.M.copy(); H0 = H.M.copy(); L = []; POL = {**RETA, 'polegar': -.10}
    for inc in (.3, .45, .6, .75):
        for rol in (-.2, 0, .2):
            for g in (.018, .021, .024, .027):
                for av in (.035, .045, .055, .065):
                    for z in (0, .02, .04):
                        M.M = M0.copy(); H.M = H0.copy(); mao_m(M, C + [g, -av, z], (0, 1, -inc), (-1, 0, rol), POL); mao_h(H, C + [-g, av, z], 0, (0, -1, -inc), (1, 0, rol), POL); a, b = capsulas(M, 'r', .001), capsulas(H, 'r'); pen = sum(max(0, r1 + r2 - dist_seg(p, q_, u, v)) for p, q_, r1 in a[:-1] for u, v, r2 in b[:-1]); palma = min(dist_seg(p, q_, u, v) - r1 - r2 for p, q_, r1 in a[15:19] for u, v, r2 in b[15:19]); L.append((pen + .8 * abs(palma) + .02 * g, pen, palma, dict(inc=inc, rol=rol, g=g, av=av, z=z)))
    L.sort(key=lambda x: x[0]); print('APERTO', [(round(a, 4), round(b, 4), round(c, 4), d) for a, b, c, d in L[:4]], flush=True); json.dump(L[0][3], open(f_, 'w')); return L[0][3]
def aperto(M, H, C):
    """acha, uma vez só, a pose dos dedos das duas mãos no aperto"""
    e = busca(M, H, C); POL = {**RETA, 'polegar': -.10}; M.zera(); H.zera(); corpo_m(M, 0); mao_m(M, C + [e['g'], -e['av'], e['z']], (0, 1, -e['inc']), (-1, 0, e['rol']), POL); mao_h(H, C + [-e['g'], e['av'], e['z']], 0, (0, -1, -e['inc']), (1, 0, e['rol']), POL)
    PH = fecha_em(H, 'r', capsulas(M, 'r', .0012), POL, limites=((62, 80, 50),) * 4); PH['index'], PH['middle'] = [18, 50, 42], [18, 52, 50]; H.dedos('r', PH); PM = fecha_em(M, 'r', capsulas(H, 'r'), POL, limites=((60, 70, 45),) * 4, extra=.0012); return PM, PH, e
def corpo_m(M, t, dy=0.0, frente=12, cab=(4, -8, 0)):
    """ele flutua inclinado para a escotilha: pernas soltas para trás, braço esquerdo aberto"""
    v = M.vivo; M.anda('pelvis', np.array([0, dy + .012 * v(6, t), .02 * math.sin(t * 2.1)])); M.gira('pelvis', atuar.rot(M._eixos()[0], frente)); M.tronco(4 + v(0, t), v(1, t), 0); M.cabeca(cab[0] - frente * .8 + 1.2 * v(3, t), cab[1] + 1.2 * v(4, t), cab[2] + v(5, t)); X, Y = M._eixos(); p0 = M.P('pelvis')
    for l, s, k in (('l', 1, 0.), ('r', -1, 2.)): q_ = 6 * math.sin(t * 2.4 + k); f = p0 + X * s * .13 - Y * (.16 + .004 * q_) + np.array([0, 0, -.86]); M.perna(l, f, un(Y + X * s * .12), un(Y * .75 - np.array([0, 0, .65])), un(Y * .6 + np.array([0, 0, .8])))
    M.solto('l', abre=34 + 3 * math.sin(t * 1.7), frente=16, dobra=34, afasta=14)
def dupla(tex_h='harrison_frio', noite=False, tinta='aco_azul'):
    """mergulhador = ator de pele completa (olha para +Y); do Harrison só entra o braço, que sai da escotilha escura"""
    s = mar.dentro(cen=(-1, -1)); parede_casco(y=HY, z=HZ, r=RB, tinta=tinta, porta=True, larg=9, alt=5.6); mar.placa((-1.25, HY - .012, HZ + .62), 0); M = pessoa('mergulhador', (XM, -.46, 0), 180, roupa='mergulho'); H = pessoa('harrison', (XH, HY + .44, 0), 0, tex=tex_h, roupa='cueca'); so_braco(H); bpy.context.scene['ator_tex'] = PELE('mergulhador'); return s, M, H
def cano_boca(M): b = M.arm.pose.bones['head']; W = lambda: M.arm.matrix_world @ b.matrix @ b.bone.matrix_local.inverted() @ M.arm.matrix_world.inverted() @ ossoT(M); return lambda f: W() @ V(-.17, -.02, 1.70)
N1 = n_('c1')
@E.cena('c1', N1)
def c1(cache):
    """a mão mole no escuro; a câmera recua girando e mostra o mergulhador chegando nela"""
    s, M, H = dupla(); mar.luz_agua(V(-.1, -.1, 1.55), 1.0, (-.9, .35)); mar.peixes(34, lambda t: (-2.6 + .7 * t, -3.4 + .3 * t, 1.9 + .12 * t)); a = pal('c1', 'achou'); m = pal('c1', 'morto')
    def ph(t): mao_h(H, C_ + [-G_ - .004 + .006 * math.sin(t * 1.7), .080 + .008 * math.sin(t * 1.3), .012 + .012 * math.sin(t * 2.0)], 0, d=(.06 * math.sin(t * 1.5), -1, -.34 + .06 * math.sin(t * 1.9)), pa=(1, .1, .25), pose=MOLE)
    def pm(t):
        u = sm((t * 30 - 4) / (m - 2)); corpo_m(M, t, dy=lerp(-.30, 0, u), cab=(6, -10, 0)); mao_m(M, C_ + [lerp(.10, G_ + .030, u), lerp(-.30, -.095, u), lerp(-.10, .010, u)], d=(-.05, 1, .10), pa=(-1, .1, -.25), pose=mistura_d(MOLE, ABERTA, u))
    H.gravar(0, N1 - 1, ph, pre=0, segura=0); M.gravar(0, N1 - 1, pm, pre=0, segura=0); so_malha(H, 'har', 'harrison_frio'); caras(M, [(0, x_(desce=.25, aperta=.2)), (a, x_(desce=.25, aperta=.2)), (a + 6, x_(sobe=.6, abre=.35)), (N1 - 1, x_(sobe=.5, abre=.3))]); M.estado(0, 0, 0); [M.olhar(f, V(.0, .40, 1.36)) for f in (0, N1 - 1)]; M.ligar(); umbilical(M, lambda f: V(-.9, -2.2, 3.6)); marinha(500, (-.3, -.1, 1.5), 2.2)
    on, ra = sopro(cano_boca(M), 46, cada=.9, semente=4); bolhas('bol', 46, on, ra)
    camera(N1, lambda u: V(lerp(-.30, -1.22, sai(u, 2.6)), lerp(.14, .24, sai(u)), lerp(1.40, 1.64, sai(u))), lambda u: V(lerp(.0, -.05, sai(u)), lerp(.27, -.06, sai(u, 2.6)), lerp(1.36, 1.50, sai(u))), lambda u: lerp(38, 33, sai(u)), ab=9, inclina=lambda u: lerp(-15, 5, sm(u)))
N2 = n_('c2')
@E.cena('c2', N2)
def c2(cache):
    """a mão morta fecha de repente na luva; a câmera corre da mão para a cara dele"""
    s, M, H = dupla(); mar.luz_agua(V(-.1, -.1, 1.55), 1.0, (-.9, .35)); mar.peixes(34, lambda t: (-2.6 + .7 * t, -3.4 + .3 * t, 1.9 + .12 * t)); a = pal('c2', 'apertou'); PM, PH, e = aperto(M, H, C_)
    puxa = lambda t: .055 * sm((t * 30 - a - 1) / 5) - .02 * sm((t * 30 - a - 8) / 8); fe = lambda t: sm((t * 30 - a + 3) / 5); tr = lambda t: math.sin(t * 60) * .006 * math.exp(-max(0, t * 30 - a) / 9) * (t * 30 > a)
    def ph(t): k = fe(t); mao_h(H, C_ + [lerp(-.030, -e['g'], k) + .003 * tr(t), lerp(.085, e['av'], k) + puxa(t), lerp(.012, e['z'], k) + (1 - k) * .012 * math.sin(t * 2.0 + 4) + tr(t)], 0, d=(0, -1, lerp(-.34, -e['inc'], k)), pa=(1, .1 * (1 - k), lerp(.25, e['rol'], k)), pose=mistura_d(MOLE, PH, k))
    def pm(t): k = fe(t); corpo_m(M, t + 2.3, dy=puxa(t) * .8 - .06 * sm((t * 30 - a - 10) / 12), cab=(4 - 8 * k, -10, 3 * k)); mao_m(M, C_ + [lerp(.047, e['g'], k) + .003 * tr(t), lerp(-.095, -e['av'], k) + puxa(t), lerp(.012, e['z'], k) + tr(t)], d=(-.05 * (1 - k), 1, lerp(.10, -e['inc'], k)), pa=(-1, .1 * (1 - k), lerp(-.25, e['rol'], k)), pose=mistura_d(ABERTA, PM, k))
    H.gravar(0, N2 - 1, ph, pre=0, segura=0); M.gravar(0, N2 - 1, pm, pre=0, segura=0); so_malha(H, 'har', 'harrison_frio'); caras(M, [(0, x_(sobe=.5, abre=.3)), (a, x_(sobe=.5, abre=.3)), (a + 5, x_(sobe=1.0, dentro=.5, abre=1.0, mouth_open=.7)), (N2 - 1, x_(sobe=1.0, dentro=.6, abre=1.0, mouth_open=.55))]); M.estado(0, 0, 0); M.olhar(0, V(0, .40, 1.36)); M.olhar(a + 6, V(0, .40, 1.36)); M.olhar(a + 14, V(-.35, .60, 1.60)); M.ligar(); umbilical(M, lambda f: V(-.9, -2.2, 3.6)); marinha(500, (-.3, -.1, 1.5), 2.2)
    on, ra = sopro(cano_boca(M), 90, cada=5, dura=.5, vel=.7, abre=.16, semente=7, rmin=.004, rmax=.018, t0=a / 30 + .1); bolhas('bol', 90, on, ra); g = a / (N2 - 1)
    k_ = lambda u: sm((u - g - .16) / .34); camera(N2, lambda u: V(lerp(lerp(-.62, -.40, sai(u / g)), -.40, k_(u)), lerp(lerp(.05, .20, sai(u / g)), .42, k_(u)), lerp(lerp(1.62, 1.44, sai(u / g)), 1.72, k_(u))), lambda u: V(lerp(0, -.18, k_(u)), lerp(.28, -.34, k_(u)), lerp(1.37, 1.74, k_(u))), lambda u: lerp(42, 33, k_(u)), ab=9, inclina=lambda u: lerp(lerp(10, -4, sai(u / g)), 7, k_(u)))
