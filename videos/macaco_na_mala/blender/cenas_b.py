"""Da despedida até a última banana (m08 a m15)"""
from base import *
from cenas_a import mapa, tampa_m07, borda, poeira, leva_cacho
n_ = lambda c: LI[c]['n']
N8 = n_('m08')
@E.cena('m08', N8)
def m08(cache):
    """BAM: o homem vira o rosto, vê a mala fechada, dá de ombros"""
    s = sitio(); g = 105; A = homem_((1.72, -1.75, 0), g); c = carro(0); F = N3(math.sin(rad(g)), -math.cos(rad(g)), 0); L_ = N3(math.cos(rad(g)), math.sin(rad(g)), 0); vi = cv([(0, 0), (2, 5), (8, 74), (17, 76), (N8 - 1, 46)]); om = cv([(0, 0), (14, 0), (20, 1), (N8 - 1, .85)])
    def pose(t):
        f = t * 30; v = vi(f); k = om(f); pose_pe(A, t, pos=(1.72, -1.75), giro=g, frente=3 - 3 * k, cabeca=(2 - 5 * k, v * .72, 9 * k), vivo=.8); A.gira('spine_02', rot(Z, v * .22)); A.gira('spine_03', rot(Z, v * .22))
        for l, sx in (('l', 1), ('r', -1)): M0 = A.M.copy(); A.solto(l, abre=13, frente=8, dobra=26, afasta=6); M1 = A.M.copy(); A.M = M0; o = A.P('upperarm_' + l); R = rot(Z, v * .44); f_, l_ = R @ F, R @ L_; A.braco(l, o + l_ * sx * .20 + f_ * .24 + N3(0, 0, -.13), un(l_ * sx * .5 - f_ * .2 + N3(0, 0, -.9)), un(l_ * sx * .75 + f_ * .5 + N3(0, 0, .15)), un(N3(0, 0, 1) + f_ * .25), PO.CONVERSA, 14); from captura import mistura; A.M = mistura(A, M1, A.M, k) if k > .01 else M1
    A.gravar(0, N8 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.5, mouth_corner_puller=.5)), (3, x_(sobe=1.1, dentro=.4, abre=.9, mouth_open=.35)), (12, x_(sobe=.9, dentro=.5, abre=.5, mouth_open=.1)), (18, x_(sobe=.9, mouth_corner_puller=-.0, mouth_retraction=.5)), (N8 - 1, x_(sobe=.7, mouth_corner_puller=.5, mouth_retraction=.3))]); A.estado(0, 0, 0); A.olhar(0, V(3.4, -2.6, 1.5)); A.olhar(5, V(.5, 2.4, 1.3)); A.olhar(N8 - 1, V(.5, 2.4, 1.3)); A.ligar(); T = turista_((2.78, -2.18, 0), -115); T.gravar(0, N8 - 1, lambda t: (pose_pe(T, t, pos=(2.78, -2.18), giro=-115, frente=4, cabeca=(4, 0, 0)), [T.solto(l, abre=13, frente=10, dobra=50, afasta=6) for l in 'lr']), pre=0, segura=0); T.ligar(); segundo(T, 'tur'); K.luz('l_h', 'area', (1.0, .6, 2.1), 55, (1, .94, .84), (1.7, -1.7, 1.5), .9, reflete=False)
    cam_(N8, cv([(0, V(1.50, .45, 1.62)), (8, V(1.18, -.25, 1.56)), (N8 - 1, V(1.02, -.38, 1.54))]), cv([(0, V(2.0, -1.8, 1.70)), (N8 - 1, V(1.93, -1.82, 1.73))]), cv([(0, 86), (N8 - 1, 74)]), ab=8, inclina=cv([(0, -8), (8, 5), (N8 - 1, 2)]))
def no_vidro(m, t, x=.30, y=1.86, z=.70, giro=130, boca=.3, olho=(2.6, 1.2, 1.3), cara=None):
    """macaco sentado na mala com as mãos no vidro de trás"""
    m.poe(m.amostra('SITTING_IDLE', .5 + t * .7), pos=(x, y, z), giro=giro, incl=4, quadril=True); m.olha(olho, 1, 80); m.rosto(**(cara or dict(boca=boca, arregala=1, sorri=.4)))
N9 = n_('m09')
@E.cena('m09', N9)
def m09(cache):
    """tchau para o turista na porta do carro; no vidro de trás, o passageiro"""
    s = sitio(); g = 66; A = homem_((1.42, -.62, 0), g); c = carro(0); F = N3(math.sin(rad(g)), -math.cos(rad(g)), 0); L_ = N3(math.cos(rad(g)), math.sin(rad(g)), 0)
    def pose(t):
        f = t * 30; pose_pe(A, t, pos=(1.42, -.62), giro=g, frente=2, cabeca=(-2, 6 * math.sin(t * 4), 5 * math.sin(t * 6)), vivo=.8); o = A.P('upperarm_l'); w = math.sin(t * 15); A.braco('l', o + F * .20 + L_ * (.22 + .05 * w) + N3(0, 0, .22), un(L_ * .9 + N3(0, 0, -.7)), un(L_ * .38 * w + N3(0, 0, 1)), F, dict(index=(3, 5, 3), middle=(2, 4, 3), ring=(4, 6, 4), pinky=(6, 8, 5), polegar=.05, leque=6), 5); A.solto('r', abre=16, frente=4, dobra=26, afasta=6)
    A.gravar(0, N9 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.6, mouth_corner_puller=.9)), (8, x_(sobe=.9, mouth_open=.45, mouth_corner_puller=.8)), (16, x_(sobe=.7, mouth_open=.1, mouth_corner_puller=1.1)), (N9 - 1, x_(sobe=.8, mouth_open=.4, mouth_corner_puller=.9))]); A.estado(0, 0, 0); A.olhar(0, V(3.3, -2.6, 1.5)); A.ligar(); m = Macaco(); up = cv([(0, -.30), (7, -.28), (13, .02), (N9 - 1, .02)]); m.anima(N9, lambda t, f: no_vidro(m, t, .25, 1.62, .68 + up(f), 80, olho=(3.0, -1.6, 1.5))); cacho(.60, (-.22, 1.66, .78), (0, 90, 80)); lampada_mala(12); K.luz('l_jan', 'area', (.60, 1.10, 1.24), 16, (1, .96, .9), (.38, 1.6, 1.08), .2, reflete=False)
    K.luz('l_h', 'area', (3.1, -2.2, 2.2), 60, (1, .94, .84), (1.4, -.4, 1.5), .9, reflete=False)
    cam_(N9, cv([(0, V(3.15, -1.55, 1.60)), (9, V(2.95, -1.05, 1.55)), (16, V(2.2, .55, 1.36)), (N9 - 1, V(1.85, .92, 1.28))]), cv([(0, V(1.25, -.35, 1.28)), (8, V(1.15, .0, 1.24)), (16, V(.66, 1.45, 1.12)), (N9 - 1, V(.55, 1.60, 1.12))]), cv([(0, 30), (12, 34), (N9 - 1, 62)]), ab=11, inclina=cv([(0, 6), (N9 - 1, -3)]), foco=cv([(0, V(1.36, -.42, 1.5)), (9, V(1.42, -.62, 1.5)), (16, V(.5, 1.6, 1.1)), (N9 - 1, V(.5, 1.6, 1.1))]))
XR = 5.0
def viaja(N, c, Y, x=XR, bal=1.0):
    """o carro anda pela rua: rodas girando e carroceria balançando de leve"""
    for f in range(N):
        y = Y(f); K.anima(c['v'], f, (x, y, .02 + .006 * bal * math.sin(f * 1.3)), (.25 * bal * math.sin(f * .9), .3 * bal * math.sin(f * .7 + 1), 0)); [K.anima(r, f, None, (math.degrees((Y(0) - y) / .33), 0, 0)) for r in c['rodas']]
    [K.linear(o) for o in [c['v']] + c['rodas']]
N10 = n_('m10')
@E.cena('m10', N10)
def m10(cache):
    """o carro arranca e o macaco vai no vidro de trás olhando para a gente"""
    s = sitio(); c = carro(0); Y = cv([(0, 0), (4, -.5), (10, -3.6), (N10 - 1, -13.5)]); viaja(N10, c, Y, bal=1.6); m = Macaco(); lampada_mala(0.01)
    def pose(t, f):
        m.poe(m.amostra('SITTING_IDLE', .5 + t), pos=(XR, Y(f) + 1.65, .70), giro=180, incl=4, quadril=True); m.olha((XR, Y(f) + 5, 1.2)); m.rosto(boca=.55 + .3 * math.sin(f * 1.1), sorri=.9, arregala=.8); m.mao('R', N3(XR + .17 + .03 * math.sin(f * 1.5), Y(f) + 1.895, 1.08), (1, 0, -.6), (0, .15, 1), (0, 1, 0), 0)
    m.anima(N10, pose); poeira(N10, lambda f: (XR + .6 * (1 if f % 2 else -1), Y(f) + 1.6, .08), k=.05, sig=.9, dura=10, albedo=(.86, .87, .90))
    cam_(N10, cv([(0, V(XR + .35, 4.15, 1.30)), (N10 - 1, V(XR + .10, 3.2, 1.75))]), lambda f: V(XR, Y(f) + 2.2, 1.02 if f < 6 else 1.02), cv([(0, 30), (N10 - 1, 46)]), ab=11, inclina=cv([(0, -5), (N10 - 1, 6)]))
def dirige(A, N, Y, olha=None, canta=0):
    """sentado ao volante, as duas mãos no aro"""
    PG = pega(A, 'l', .017)[0], pega(A, 'r', .017)[0]; C = N3(.358, -.475, .883); U = un(N3(0, -.52, .855))
    def pose(t):
        f = t * 30; o = N3(XR, Y(f), .02); senta(A, t, o + N3(.355, .02, .520), 0, [(XR + .355 + .12, Y(f) - .60), (XR + .355 - .12, Y(f) - .60)], frente=-15, cabeca=(13 + canta * 3 * math.sin(t * 9), 4 * math.sin(t * 2.2), canta * 5 * math.sin(t * 4.5)), vivo=.7); d = 5 * math.sin(t * 2.5)
        for i, (l, a, sx) in enumerate((('l', 18, 1), ('r', 162, -1))): an = rad(a + d); p = o + C + (N3(math.cos(an), 0, 0) + U * math.sin(an)) * .182; tg = un(-math.sin(an) * N3(1, 0, 0) + U * math.cos(an)) * sx; mao_cabo(A, l, p, tg, un(N3(-sx * .55, -.75, -.15)), .017, PG[i], N3(sx * .55, .15, -1))
    A.gravar(0, N - 1, pose, pre=0, segura=0)
def come(m, f, tip_k, resto, lado='R', esc=.85):
    """leva a banana (matriz devolvida) à boca: tip_k 0 = na frente do peito, 1 = na boca"""
    b = m.boca_(); F, U, S_ = m.fr(); s_ = -1 if lado == 'R' else 1; z = un(-F * (.55 + .2 * tip_k) + U * .75 - S_ * s_ * .28); h = (.165 * .22 + .165 * .72 * resto) * esc; tip = b + F * (.012 + .075 * (1 - tip_k)) - U * .085 * (1 - tip_k) + S_ * s_ * .03 * (1 - tip_k); o = tip - z * h; m.cabo(lado, o - z * .012, z, un(-S_ * s_ * .8 - F * .45), S_ * s_ * .8 - U * .8, .78, .014); return eixos(z, F, o)
RESTO = (.95, .66, .38, .06)
def bananas(BM, N, esc=.85, i0=0):
    """BM[f] = (matriz, índice do tamanho, qual banana): mostra só a certa em cada quadro"""
    usos = sorted({(b, i) for _, i, b in BM.values()})
    for j, (b, i) in enumerate(usos):
        F = [f for f in BM if BM[f][1] == i and BM[f][2] == b]; o = banana_aberta(RESTO[i], nome=f'bn{b}_{i}'); o.scale = (esc,) * 3; mostra(o, min(F), max(F) + 1, N, i0 + j, lambda f: BM[f][0])
def voa(o, f0, f1, N, p0, v0, chao, gir=(400, 300, 200), i=20):
    """casca jogada longe"""
    p0, v0 = np.array(p0, float), np.array(v0, float)
    for f in range(N):
        if f < f0: K.anima(o, f, LONGE(i), (0, 0, 0)) if f in (0, f0 - 1) else 0; continue
        u = min(f, f1) - f0; T_ = u / 30; p = p0 + v0 * T_ + N3(0, 0, -4.9 * T_ * T_); k = 1 - u / max(1, f1 - f0); p[2] = max(p[2], chao); K.anima(o, f, tuple(p), tuple(a * T_ * (k > 0 or 1) for a in gir))
    K.linear(o); [setattr(k, 'interpolation', 'CONSTANT') for fc in o.animation_data.action.fcurves for k in fc.keyframe_points if k.co[0] < f0 - .5]
N11 = n_('m11')
@E.cena('m11', N11)
def m11(cache):
    """ele dirige feliz da vida; atrás do banco, o macaco aparece mastigando"""
    s = sitio(); Y = cv([(-10, 12), (0, 8), (N11 - 1, -3.6)]); A = homem_((XR + .355, Y(0), 0), 0); c = carro(0); viaja(N11, c, Y); dirige(A, N11, Y, canta=1); caras(A, [(0, x_(sobe=.5, mouth_corner_puller=.8)), (8, x_(sobe=.8, mouth_open=.4, mouth_corner_puller=.8)), (15, x_(sobe=.5, mouth_open=.05, mouth_corner_puller=1)), (22, x_(sobe=.8, mouth_open=.5, mouth_corner_puller=.8)), (N11 - 1, x_(sobe=.5, mouth_open=.1, mouth_corner_puller=1))]); A.estado(0, 0, 0); [A.olhar(f, V(XR + .3, Y(f) - 14, 1.1)) for f in (0, N11 - 1)]; A.ligar(); m = Macaco(); BM = {}; up = cv([(0, -.40), (6, -.38), (12, .02), (N11 - 1, .02)])
    def pose(t, f):
        m.poe(m.amostra('SITTING_IDLE', .5 + t), pos=(XR - .02, Y(f) + 1.60, .82 + up(f)), giro=0, incl=-6, quadril=True); m.olha((XR - .1, Y(f) - 3, 1.35)); k = .5 + .5 * math.sin((f - 14) * .75); m.rosto(boca=.75 * k, sorri=.6, arregala=.7); BM[f] = (come(m, f, k, RESTO[min(3, max(0, (f - 12) // 7))]), min(3, max(0, (f - 12) // 7)), 0)
    m.anima(N11, pose); bananas(BM, N11)
    for n, w, p, a in (('l_cab', 24, (-.05, -.75, 1.18), (.30, .1, 1.1)), ('l_cab2', 14, (.05, .80, 1.30), (0, 1.5, 1.15))):
        o = K.luz(n, 'area', (XR + p[0], Y(0) + p[1], p[2]), w, (1, .95, .88), (XR + a[0], Y(0) + a[1], a[2]), .22, reflete=False); [(setattr(o, 'location', (XR + p[0], Y(f) + p[1], p[2])), o.keyframe_insert('location', frame=f)) for f in range(N11)]; K.linear(o)
    cam_(N11, lambda f: V(XR + lerp(-.50, -.22, f / N11), Y(f) + lerp(-2.75, -2.45, f / N11), 1.27), lambda f: V(XR + lerp(.22, .12, f / N11), Y(f) + .3, 1.17), cv([(0, 66), (N11 - 1, 78)]), ab=11, inclina=cv([(0, 5), (N11 - 1, -4)]))
N12 = n_('m12')
@E.cena('m12', N12)
def m12(cache):
    """dentro da mala: uma atrás da outra, casca voando, e no fim a mão na barriga"""
    s = sitio(); Y = cv([(-10, 14), (0, 10), (N12 - 1, -9)]); c = carro(0); viaja(N12, c, Y); bpy.context.view_layer.update(); m = Macaco(); BM = {}; gm = 162; O_ = lambda f: N3(XR, Y(f), .02)
    k_ = cv([(0, .4), (2, 1), (5, .35), (7, 1), (10, .35), (12, 1), (14, .2), (19, .2), (21, 1), (24, .35), (26, 1), (29, .35), (31, 1), (34, .3), (N12 - 1, 0)]); ba = cv([(0, 0), (34, 0), (39, 1), (N12 - 1, 1)])
    def pose(t, f):
        b = ba(f); o = O_(f) + N3(-.07, 1.50, .60); m.poe(m.amostra('SITTING_IDLE', .5 + t * 1.2), pos=tuple(o), giro=gm, incl=2 + 7 * b, quadril=True); m.olha(tuple(O_(f) + N3(.36 * (1 - b) + .16 * b, 2.2, .98 - .16 * b)), .8); mast = max(0, math.sin(f * 1.25)); k = k_(f); m.rosto(boca=max(.85 * (k > .8), .28 * mast) * (1 - b) - .30 * b, sorri=.4 + .3 * b, arregala=.9 * (1 - b), fecha=.80 * b); F, U, S_ = m.fr()
        if f < 35:
            i, bn = (min(3, (0, 1, 2)[0 if f < 4 else 1 if f < 9 else 2] if f < 13 else 3), 0) if f < 16 else (0 if f < 22 else 1 if f < 27 else 2 if f < 32 else 3, 1); BM[f] = (come(m, f, k, RESTO[i]), i, bn)
        w = sm((f - 35) / 4); R = m.rlocal('Chest'); P0 = m.P('Pelvis') * .72 + m.P('Chest') * .28
        for l, sx in (('L', 1), ('R', -1)):
            if w < .05 or l == 'L': continue                       # a esquerda fica apoiada como na animação até ele ficar satisfeito
            al = P0 + R @ N3(sx * (.045 + .012 * math.sin(f * .8)), -.165, -.01 + .02 * math.sin(f * .8 + sx)); Mr = m.P('Hand.' + l); al = Mr * (1 - w) + al * w; (m.mao(l, al, S_ * sx * .45 - U * .9 - F * .35, R @ N3(-sx * .8, -.1, -.35), R @ N3(sx * .75, .55, -.6), .18)) if l == 'L' or w > .2 else 0
        m.rabo(t, 8)
    m.anima(N12, pose); bananas(BM, N12); PA = []
    r = np.random.default_rng(4)
    for i in range(9): v = casca_chao(r, f'cj{i}'); PA.append((v, (r.uniform(-.42, .40), r.uniform(1.32, 2.05)), r.uniform(0, 360)))
    for i, (v, (x, y), g) in enumerate(PA):
        f0 = (0, 0, 0, 0, 5, 10, 15, 24, 33)[i]
        for f in range(N12):
            if f < f0: f in (0, f0 - 1) and K.anima(v, f, LONGE(30 + i), (0, 0, 0)); continue
            u = min(1, (f - f0) / 8) if f0 else 1; p = O_(f) + N3(lerp(-.07 + math.copysign(.20, x), x, u), lerp(1.72, y, u), .606 + .012 * (i % 3) + .13 * 4 * u * (1 - u) + (1 - u) * .22); K.anima(v, f, tuple(p), (lerp(300, 8, u), lerp(-200, -6, u), g))
        K.linear(v); [setattr(k, 'interpolation', 'CONSTANT') for fc in v.animation_data.action.fcurves for k in fc.keyframe_points if k.co[0] < f0 - .5]
    B = cacho(.46, (0, 0, 0), (0, 90, 0)); B2 = [banana(nome=f'bs{i}') for i in range(3)]
    for f in range(N12): K.anima(B, f, tuple(O_(f) + N3(-.36, 1.42, .74)), (0, 90, 60)); [K.anima(o, f, tuple(O_(f) + N3(.20 + .07 * i, 1.40 + .05 * i, .625)), (90, 0, 40 + 50 * i)) for i, o in enumerate(B2)]
    [K.linear(o) for o in [B] + B2]
    for n, w, p, a in (('l_cab', 4.2, (.30, 1.95, 1.27), (-.07, 1.5, .85)), ('l_cab2', 2.2, (-.45, 1.9, 1.10), (-.07, 1.5, .95)), ('l_cab3', 1.3, (0, 1.75, .95), (0, 1.3, 1.4))):
        o = K.luz(n, 'area', (XR + p[0], Y(0) + p[1], p[2]), w, (1, .95, .88), (XR + a[0], Y(0) + a[1], a[2]), .25, reflete=False); [(setattr(o, 'location', (XR + p[0], Y(f) + p[1], p[2])), o.keyframe_insert('location', frame=f)) for f in range(N12)]; K.linear(o)
    cp = cv([(0, N3(.34, 2.04, .92)), (14, N3(.24, 1.98, 1.02)), (30, N3(.12, 2.00, .92)), (38, N3(.10, 1.98, .97)), (N12 - 1, N3(.05, 1.95, 1.00))]); ca = cv([(0, N3(-.10, 1.50, .92)), (30, N3(-.06, 1.50, .92)), (N12 - 1, N3(-.07, 1.50, .97))])
    cam_(N12, lambda f: V(*(O_(f) + cp(f))), lambda f: V(*(O_(f) + ca(f))), cv([(0, 28), (30, 26), (N12 - 1, 30)]), ab=11, inclina=cv([(0, 9), (20, -6), (N12 - 1, 4)]))
def lar():
    """casa dele: garagem, porta, janela, jardim e as casas dos vizinhos"""
    s = K.novo(.16, neblina=.0010, cor_neblina=(.66, .78, .90), ceu='kloofendal_48d_partly_cloudy_puresky', forca=1.5, giro=210, sol=5.0, sol_cor=(1, .90, .74), sol_dir=(.50, -.62, -.55)); s['expo'] = .22; E.AJUSTE[:] = [.18, 0, .0010, .66, .78, .90, .55, 1]
    q.caixa('grama', (0, 0, -.075), (200, 200, .1), K.tx('sparse_grass', 3.0, 'grama_m', .95, cor=(176, 226, 120)), bisel=0); q.caixa('piso', (0, 1.6, -.05), (4.4, 11.6, .1), K.tx('concrete_pavers', 1.4, 'piso_m', .85), bisel=.01); q.caixa('calc', (0, 8.2, -.045), (80, 1.8, .11), D.materials['piso_m'], bisel=0); q.caixa('rua', (0, 12.6, -.08), (80, 7, .1), K.tx('asphalt_02', 2.6, 'asf_m', .8), bisel=0)
    y0 = -4.3; pa = cor('pa_m', (244, 204, 128), .9); br = cor('mold', (240, 238, 230), .7); q.caixa('par', (2.2, y0 - 1, 1.75), (11.4, 2.0, 3.5), pa, bisel=0); po = cor('portao', (226, 230, 234), .45, .2); q.caixa('vao', (0, y0 + .02, 1.25), (3.1, .06, 2.5), cor('vao_c', (60, 62, 66), .8), bisel=0); [q.caixa('port', (0, y0 + .06, .20 + i * .40), (2.94, .05, .385), po, bisel=.012) for i in range(6)]; [q.caixa('mol', (x, y0 + .06, 1.3), (.16, .14, 2.6), br, bisel=.01) for x in (-1.6, 1.6)]; q.caixa('mol', (0, y0 + .06, 2.62), (3.5, .16, .20), br, bisel=.01)
    q.caixa('porta', (3.1, y0 + .04, 1.1), (.95, .08, 2.2), K.tx('oak_veneer_01', .9, 'porta_m', .5), bisel=.01); [q.caixa('mol', (3.1 + x, y0 + .05, 1.15), (.12, .12, 2.3), br, bisel=.01) for x in (-.55, .55)]; q.caixa('mol', (3.1, y0 + .05, 2.32), (1.25, .14, .14), br, bisel=.01); q.torno('mac', [(0, 0), (.03, .01), (.03, .04), (0, .05)], cor('mac', (220, 180, 90), .2, 1), 20, (3.45, y0 + .10, 1.05))
    vi = cor('vid_j', (70, 104, 128), .06, spec=.9); q.caixa('jan', (5.8, y0 + .02, 1.55), (1.7, .05, 1.2), vi, bisel=0); [q.caixa('mol', (5.8 + x, y0 + .06, 1.55), (.08, .10, 1.3), br, bisel=.008) for x in (-.87, 0, .87)]; [q.caixa('mol', (5.8, y0 + .06, z), (1.9, .14, .09), br, bisel=.008) for z in (.92, 2.18)]
    te = K.tx('red_brick', 1.3, 'telha', .85, cor=(236, 150, 110)); v = q.vazio('telhado', (2.2, y0 + .75, 3.42), (rad(-24), 0, 0)); ve = q.PAI[0]; q.PAI[0] = v; q.caixa('t0', (0, -2.3, .04), (12.2, 4.8, .10), te, bisel=.01); [q.tubo('tl', [(-6.0 + i * .30, .10, .11), (-6.0 + i * .30, -4.6, .11)], .075, te, 8) for i in range(41)]; q.PAI[0] = ve; q.caixa('beiral', (2.2, y0 + .82, 3.36), (12.2, .06, .20), br, bisel=.01)
    o = K.quadro('num', .62, .30, K.foto('num_m', TX + 'casa27.png', .5, .3), (2.10, y0 + .06, 1.75)); o.rotation_euler = (0, 0, rad(180)); r = np.random.default_rng(5)
    for x in (4.4, 5.2, 6.0, 6.8, -3.0, -3.7): K.modelo('shrub_02' if 0 else 'grass_medium_01', (x, y0 + .55, 0), x * 70, 1.6)
    for i in range(26): x = float(r.choice([-1, 1]) * r.uniform(2.5, 8)); K.modelo('grass_medium_01', (x, float(r.uniform(-3, 7)), -.03), x * 90, float(r.uniform(.6, 1.0)))
    for i, x, y, g in (('casas/casa-colonial', -11, -7.5, 180), ('casas/casa-sobrado', 16, -8, 180), ('casas/casa-simples', -13, 21, 0), ('casas/casa-moderna', 1, 22, 0), ('casas/casa-colonial', 14, 21, 0)): inst(f'{CI_}{i}.glb', (x, y, 0), g)
    [inst(CI_ + 'energia/poste-energia.glb', (x, 8.9, 0), 0) for x in (-18, 6)]; T = [arvore(j) for j in (1, 2)]
    for i, (x, y, e) in enumerate(((-5.2, -5.5, .8), (9.5, -9, 1.2), (-8, 3, .8), (9, 3.5, .7), (-6, 17, .8), (8, 16.6, .8), (-20, -12, 1.4), (24, -12, 1.4), (2, -16, 1.5))):
        v = q.vazio('arv', (x, y, 0), (0, 0, i * 1.7)); v.scale = (e,) * 3
        for o in T[i % 2]: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = v; c.location = (0, 0, 0)
    for o in D.objects:
        if o.type == 'MESH': [o.data.materials.__setitem__(i, cor('sem_cor', (150, 146, 140), .8)) for i, m in enumerate(o.data.materials) if m is None]
    return s
def farto(m, t, f, onde=(-.02, 1.66, .605), giro=180, olho=(0, 3.3, 1.5), k=1, i=2, boca=.3, arr=.2, sorri=.5, incl=6, BM=None, fecha=0):
    m.poe(m.amostra('SITTING_IDLE', .5 + t * .8), pos=onde, giro=giro, incl=incl, quadril=True); m.olha(olho, .9); m.rosto(boca=boca, arregala=arr, sorri=sorri, fecha=fecha)
    if BM is not None: BM[f] = (come(m, f, k, RESTO[i]), i, 0)
    F, U, S_ = m.fr(); m.rabo(t, 8)          # a mão esquerda fica como na animação de sentado (apoiada)
N13 = n_('m13')
@E.cena('m13', N13)
def m13(cache):
    """em casa: ele vem pela lateral; no vidro a cabeça do macaco some"""
    s = lar(); A = homem_((1.45, .3, 0), 180); c = carro(0); A.gravar(0, N13 - 1, lambda t: anda_(A, t, [(1.46, .15, 0), (1.42, 1.7, 0), (1.05, 2.75, 0), (.45, 2.95, 0)], vel=2.5, passo=.72, frente=6, cabeca=(0, 0, 5 * math.sin(t * 7)), t0=-.2), pre=0, segura=0); caras(A, [(0, x_(sobe=.6, mouth_corner_puller=.9)), (N13 - 1, x_(sobe=.8, mouth_corner_puller=1.1))]); A.estado(0, 0, 0); A.olhar(0, V(.4, 5, 1.3)); A.ligar(); m = Macaco(); dn = cv([(0, .74), (11, .74), (17, .36), (N13 - 1, .34)]); m.anima(N13, lambda t, f: no_vidro(m, t, -.12, 1.60, dn(f), 180, olho=(-1.0, 5, 1.2) if f < 8 else (1.6, 2.6, 1.6), cara=dict(boca=.35 * abs(math.sin(f * .9)), sorri=.3, arregala=1.2 if f > 7 else .3))); lampada_mala(6)
    K.luz('l_h', 'area', (2.6, 5.2, 2.4), 70, (1, .94, .84), (1.2, 2, 1.4), 1.0, reflete=False)
    cam_(N13, cv([(0, V(-1.35, 5.6, 1.0)), (N13 - 1, V(-.75, 5.1, 1.25))]), cv([(0, V(.45, 1.4, 1.22)), (N13 - 1, V(.45, 2.0, 1.18))]), cv([(0, 46), (N13 - 1, 50)]), ab=10, inclina=cv([(0, -8), (N13 - 1, 3)]))
N14 = n_('m14')
@E.cena('m14', N14)
def m14(cache):
    """de dentro: a tampa sobe, a luz entra, o sorriso dele cai"""
    s = lar(); A = homem_((.06, 2.74, 0), 0); c = carro(0); a_ = cv([(0, 6), (3, 14), (12, 74), (N14 - 1, 76)]); [K.anima(c['mala'], f, None, (a_(f), 0, 0)) for f in range(N14)]; K.linear(c['mala']); ch = cv([(0, 0), (12, 0), (17, 1), (N14 - 1, 1)])
    def pose(t):
        f = t * 30; k = ch(f); pose_pe(A, t, pos=(.05, 2.80 + .05 * k), giro=0, frente=12 - 8 * k + 6 * sm((f - 20) / 6), cabeca=(4 + 6 * k, 0, 4 * k), vivo=.7); ca_, sa_ = math.cos(rad(a_(f))), math.sin(rad(a_(f))); tp = lambda y, z: N3(0, y * ca_ - z * sa_, y * sa_ + z * ca_); A.braco('r', N3(-.24, 1.56, 1.365) + tp(.785, -.885), un(N3(-.8, .5, -.5)), un(tp(.22, 1)), un(tp(-1, .22)), 'solta', 4); A.solto('l', abre=14 + 12 * k, frente=8, dobra=24 + 26 * k, afasta=6)
    A.gravar(0, N14 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.6, mouth_corner_puller=1.1)), (11, x_(sobe=.6, mouth_corner_puller=1.0)), (16, x_(sobe=1.2, dentro=.8, abre=1.1, mouth_open=.75)), (22, x_(sobe=1.1, dentro=1.0, abre=1.0, mouth_open=.55)), (N14 - 1, x_(sobe=1.1, dentro=1.0, abre=1.1, mouth_open=.85))]); A.estado(0, 0, 0); A.olhar(0, V(0, 1.7, .8)); A.ligar(); cascas(17, (-.44, .44, 1.40, 2.02), .603, 7); lampada_mala(6); K.luz('l_ros', 'area', (-.35, 1.9, 1.10), 26, (1, .95, .88), (0, 2.75, 1.5), .35, reflete=False); cb = cacho(.50, (-.40, 1.36, .70), (0, 80, 60), 'talo') if 0 else None
    cam_(N14, cv([(0, V(.20, 1.34, .80)), (N14 - 1, V(.08, 1.52, .84))]), cv([(0, V(.02, 2.6, .98)), (12, V(.02, 2.7, 1.24)), (N14 - 1, V(.02, 2.7, 1.40))]), cv([(0, 23), (13, 26), (N14 - 1, 36)]), ab=11, inclina=cv([(0, 8), (N14 - 1, -4)]))
N15 = n_('m15')
@E.cena('m15', N15)
def m15(cache):
    """a última banana: ele para, encara a câmera e oferece a casca"""
    s = lar(); c = carro(76); lampada_mala(8); m = Macaco().engorda(1.35); BM = {}; of = cv([(0, 0), (33, 0), (40, 1), (N15 - 1, 1)]); fora = lambda x, y: math.hypot(x + .02, y - 1.66) < .15; cascas(24, (-.48, .48, 1.36, 2.06), .603, 9, fora); k_ = cv([(0, .3), (4, 1), (8, .4), (11, 1), (15, .5), (22, .35), (28, .3), (N15 - 1, .2)])
    def pose(t, f):
        ol = (.05, 2.2, .78) if f < 13 else (.03, 3.2, 1.45); h = sm((f - 13) / 4); ol = tuple(N3(.05, 2.25, .80) * (1 - h) + N3(.03, 3.0, 1.38) * h); i = 1 if f < 5 else 2 if f < 12 else 3; ma = .45 * max(0, math.sin(f * 1.2)) * (f < 15) + .20 * max(0, math.sin(f * .55)) * (f >= 20); w = of(f); farto(m, t, f, olho=ol, k=k_(f), i=i, boca=max(ma, .8 * (k_(f) > .85), .15 * w), arr=.2 + 1.0 * h - .3 * w, sorri=.3 + .7 * w, BM=BM)
        pb, d_ = m.barriga(.75, .15); tap = .012 * max(0, math.sin(f * .75)); F_, U_, S_ = m.fr(); m.mao('L', pb + d_ * (.022 + tap), S_ * .9 - U_ * .5 - F_ * .1, un(-S_ * .8 + F_ * .25 - U_ * .35), -d_, .16)      # tapinha no barrigão
        if w > .01: M0 = m.M.copy(); z = un(N3(.05, .55, .83)); cx = N3(.125, 1.99, .99) + N3(0, 0, .012 * math.sin(f * .6)); m.cabo('R', cx, z, (-.8, -.45, 0), (.9, -.15, -.5), .78, .014); Me = eixos(z, N3(0, 1, 0), cx + z * .012); b0 = Matrix(BM[f][0].tolist()); b1 = Matrix(Me.tolist()); q_ = b0.to_quaternion().slerp(b1.to_quaternion(), w); l_ = b0.translation.lerp(b1.translation, w); BM[f] = (np.array(Matrix.Translation(l_) @ q_.to_matrix().to_4x4()), 3, 0); Mr = m.M.copy(); m.M = M0; m.cabo('R', np.array(l_) - un(np.array(q_ @ V(0, 0, 1))) * .012, np.array(q_ @ V(0, 0, 1)), (-.8, -.45, 0), (.9, -.15, -.5), .78, .014)
    m.anima(N15, pose); bananas(BM, N15); K.luz('l_m', 'area', (.5, 2.9, 1.75), 9, (1, .95, .86), (0, 1.66, .9), .5, reflete=False)
    cam_(N15, cv([(0, V(.42, 3.45, 1.66)), (12, V(.22, 2.95, 1.36)), (18, V(.10, 2.78, 1.24)), (34, V(.08, 2.60, 1.10)), (N15 - 1, V(.05, 2.42, 1.00))]), cv([(0, V(0, 1.80, .82)), (N15 - 1, V(0, 1.70, .88))]), cv([(0, 27), (18, 34), (N15 - 1, 37)]), ab=11, inclina=cv([(0, 8), (18, -3), (N15 - 1, 0)]))
