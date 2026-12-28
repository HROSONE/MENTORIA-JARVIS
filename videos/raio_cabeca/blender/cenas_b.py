"""s2 a s7: volta ao trabalho, cientista, máquina gigante, ligada, clarão, sem dor"""
from base import *
from cenas_a import gap, em_pe, CAM1
def chave_inglesa(nome='chave'):
    """chave de boca feita à mão: cabo em -Y..+Y, boca em +Y"""
    a = q.mat('aco', (206, 210, 214), .22, 1); r = q.vazio(nome); v = q.PAI[0]; q.PAI[0] = r; q.caixa('cabo', (0, 0, 0), (.022, .20, .010), a, bisel=.004, seg=3); q.torno('cab', [(0, -.007), (.026, -.007), (.029, -.004), (.029, .004), (.026, .007), (0, .007)], a, 40, (0, .118, 0)); q.caixa('dente1', (.0165, .148, 0), (.014, .038, .013), a, bisel=.003); q.caixa('dente2', (-.0165, .148, 0), (.014, .038, .013), a, bisel=.003); q.PAI[0] = v; return r
N2 = n_('s2')
@E.cena('s2', N2)
def s2(cache):
    """pisca, balança a cabeça, dá de ombros e vira de volta para a máquina"""
    s, M = gap(frente=(.3, -1), lados=(1,)); A = homem(); tb = pal('s2', 'voltou')
    def pose(t): f = t * 30; sac = 9 * math.sin(max(0, min(1, (f - 1) / 9)) * 2 * math.pi) * (f < 10); pose_pe(A, t, frente=2 + 2 * em(f, 18, 32), cabeca=(2 + 6 * sm(em(f, tb + 6, N2 - 3)), sac + 46 * sm(em(f, tb + 5, N2 - 3)), 3 * math.sin(em(f, 1, 10) * 3.1)), vivo=.4); k = sm(em(f, 6, 11)) * (1 - sm(em(f, 15, 22))); [A.solto(l, abre=6 + 6 * k, frente=5 + 8 * k, dobra=20 + 52 * k, afasta=4 + 10 * k, ombro=14 * k) for l in 'lr']
    A.gravar(0, N2 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(aperta=.3, dentro=.4)), (3, x_(fecha=1, aperta=.4)), (7, x_(sobe=.5, abre=.2)), (15, x_(sobe=.75, abre=.1)), (22, x_(sobe=.1)), (N2 - 1, x_())]); A.estado(0, .1, .1); [A.olhar(f, p) for f, p in ((0, V(0, -3, 1.7)), (15, V(.2, -2, 1.7)), (22, V(1.4, -.9, 1.5)), (N2 - 1, V(1.4, -.6, 1.4)))]; A.ligar()
    camera(N2, lambda u: orb((0, -.05, 0), lerp(-10, 24, sm(u)), lerp(.62, 1.45, sai(u)), OLHO + lerp(-.02, -.10, u)), lambda u: V(0, -.03, OLHO - lerp(.05, .20, sai(u))), 42, ab=8, inclina=lambda u: lerp(-7, 3, sai(u)))
N3 = n_('s3')
@E.cena('s3', N3)
def s3(cache):
    """de baixo para cima: ele vem andando de jaleco com o anel atrás"""
    s = estudio(34, 11); M = mats(); anel(M, 11, V(0, 14, 0), 150, 210); A = homem((0, .9, 0)); A.gravar(0, N3 - 1, lambda t: anda(A, t, [(0, 1.1), (0, -4)], vel=1.25, passo=.66, cabeca=(-2, 6 * math.sin(t * 2), 0)), pre=0, segura=0); caras(A, [(0, x_(sobe=.1)), (14, x_(sobe=.35)), (N3 - 1, x_(sobe=.2, **{'mouth_corner_puller': .25}))]); A.estado(0, 0, .1); [A.olhar(f, V(.2, -5, 1.6)) for f in (0, N3 - 1)]; A.ligar(); y = lambda u: 1.1 - 1.25 * u * N3 / 30
    luzes(V(0, .3, 1.5), 1.7, (.4, -1)); camera(N3, lambda u: V(lerp(-.95, .55, sm(u)), y(u) - lerp(2.0, 1.55, u), lerp(.42, .95, sm(u))), lambda u: V(0, y(u), lerp(1.12, 1.38, sm(u))), 27, ab=8, inclina=lambda u: lerp(9, -3, sm(u)))
def anel(M, R, C, a0, a1, passo=None, comp=2.6):
    """anel de ímãs em volta do centro C (ângulos em graus, 180 = perto da câmera), com o cano curvo no meio"""
    pr = q.vazio('molde_anel'); base = ima(M, 77, comp, True); F = [o for o in D.objects if o.parent == base]; n = max(1, round(R * math.radians(a1 - a0) / (comp + .55))); g = (a1 - a0) / n
    for i in range(n):
        a = math.radians(a0 + (i + .5) * g); e = q.vazio(f'im{i}', (C.x + math.sin(a) * R, C.y + math.cos(a) * R, OLHO), (0, 0, -a + math.pi / 2)); cp = []
        for o in F: c = o.copy(); q.colecao('anel').objects.link(c) if False else bpy.context.scene.collection.objects.link(c); c.parent = e; c.matrix_parent_inverse = Matrix()
    P = [(C.x + math.sin(math.radians(a)) * R, C.y + math.cos(math.radians(a)) * R, OLHO) for a in np.linspace(a0, a1, max(8, int((a1 - a0) / 3)))]; q.tubo('cano_anel', P, .056, M['aco']); base.location = (0, 0, -60)
N4 = n_('s4')
@E.cena('s4', N4)
def s4(cache):
    """das costas dele até o alto: a máquina enche a sala"""
    s = estudio(60, 16, forca=.8); M = mats(); R = 13.; anel(M, R, V(0, R, 0), 186.5, 533.5, comp=3.0); y0 = -.0; e = q.vazio('v'); A = homem((0, -1.05, 0), 180)
    for sx in (-1, 1): pass
    def pose(t): f = t * 30; pose_pe(A, t, (0, -1.05), 180, frente=6, cabeca=(8 - 16 * sm(em(f, 14, 40)), 14 * math.sin(t * 1.6), 0), vivo=.6); A.solto('l', abre=6, frente=8, dobra=26, afasta=4, pose='segura'); A.solto('r', abre=6, frente=4, dobra=20, afasta=4)
    A.gravar(0, N4 - 1, pose, pre=0, segura=0); A.estado(0, 0, .1); A.olhar(0, V(0, 3, 1.6)); A.ligar(); luzes(V(0, -1.0, 1.5), 1.6, (-.5, -1)); letreiro((0, 29.9, 9.5), 0, 17)
    camera(N4, lambda u: V(lerp(.45, -3.2, sm(u)), lerp(-2.05, -12.5, u ** 1.7 * .5 + sm(u) * .5), lerp(1.75, 8.8, u ** 1.4 * .6 + sm(u) * .4)), lambda u: V(0, lerp(-.6, 7.5, sm(u)), lerp(1.62, 1.0, sm(u))), 28, foco=lambda u: 6, ab=16, inclina=lambda u: lerp(-5, 2, u))
N5 = n_('s5')
@E.cena('s5', N5)
def s5(cache):
    """a placa acende, a câmera mergulha: a boca do cano atrás dele começa a brilhar"""
    s, M = gap(frente=(.9, -.6)); A = homem(); lg = pal('s5', 'ligada') - 17; m1, m0 = K.tela('luz_ligada', TX + 'ligada.png', 1.15), K.foto('desligada', TX + 'desligada.png', .4, .4); C = V(.80, 1.20, 2.34); q.caixa('cx_placa', C + V(-.03, 0, 0), (.06, .92, .36), M['escuro'], bisel=.015); a = K.quadro('pl0', .84, .28, m0, C + V(.004, 0, 0), (0, 0, 90)); b = K.quadro('pl1', .84, .28, m1, C + V(.006, 0, 0), (0, 0, 90)); K.some(b, [(0, 0), (lg, 1), (lg + 2, 0), (lg + 4, 1)]); K.some(a, [(0, 1), (lg, 0), (lg + 2, 1), (lg + 4, 0)])
    L = K.luz('verm', 'area', C + V(.25, 0, 0), 12, (1, .10, .06), C + V(1.5, 0, -.4), .5); K.energia(L, [(0, 0), (lg - 1, 0), (lg, 12), (lg + 2, 3), (lg + 4, 12)])
    em_pe(A, N5, cab=lambda t: (6, 0, 0)); caras(A, [(0, x_(aperta=.3, desce=.2)), (N5 - 1, x_(aperta=.3, desce=.2))]); A.estado(0, 0, .1); [A.olhar(f, V(0, -1, 1.68)) for f in (0, N5 - 1)]; A.ligar()
    g = K.luz('brilho_cano', 'ponto', V(.02, .56, OLHO), 1, (1, .66, .30), raio=.03); K.energia(g, [(0, 0), (lg + 5, 0), (N5 - 8, 7), (N5 - 1, 26)]); d = K.disco('boca', .046, K.tela('luz_boca', None, 40, (255, 214, 150)), (0, .60, OLHO), (0, 0, 0)); K.some(d, [(0, 0), (lg + 8, 1)])
    k = lambda u: sm(em(u * N5, 25, N5 - 1)); camera(N5, lambda u: V(lerp(2.45, 1.98, sm(em(u * N5, 0, 27))), 1.15, 2.42).lerp(V(.56, -.30, OLHO + .05), k(u)) + V(.10 * math.sin(k(u) * math.pi), 0, 0), lambda u: C.lerp(V(0, .16, OLHO - .02), k(u)), lambda u: lerp(46, 34, k(u)), foco=lambda u: lerp(1.4, .58, k(u)), ab=8, inclina=lambda u: lerp(8, -8, k(u)))
N6 = n_('s6')
@E.cena('s6', N6)
def s6(cache):
    """o rosto e o clarão: cada degrau é mais forte, até a tela ficar branca"""
    s, M = gap(frente=(.7, -1), lados=(1,)); A = homem(); c0, c1, c2 = pal('s6', 'clarão'), pal('s6', 'forte'), pal('s6', 'mil'); em_pe(A, N6, cab=lambda t: (1 - 5 * sm(em(t * 30, c0, c0 + 8)), 0, 0), vivo=.4)
    caras(A, [(0, x_(aperta=.25, desce=.15)), (c0 - 2, x_(aperta=.2)), (c0 + 3, x_(abre=1, sobe=.9)), (c1, x_(abre=1, sobe=1)), (c2 + 6, x_(abre=1.1, sobe=1, dentro=.3, **{'mouth_pursing': .15})), (N6 - 1, x_(abre=1.1, sobe=1, dentro=.3, **{'mouth_pursing': .15}))]); A.estado(0, 0, .1); [A.olhar(f, V(.0, -3, OLHO)) for f in (0, N6 - 1)]; A.ligar()
    for n, p, w in (('sol_a', V(.12, -.62, OLHO + .02), 1.0), ('sol_b', V(-.55, -.25, OLHO + .1), .5), ('sol_c', V(.1, .75, OLHO + .15), 1.4)): L = K.luz(n, 'area', p, 1, (1, .95, .84), V(0, -.05, OLHO - .02), .16, reflete=True); K.energia(L, [(0, 0), (c0 - 1, 0), (c0 + 1, 5 * w), (c1, 10 * w), (c2, 34 * w), (N6 - 1, 170 * w)])
    camera(N6, lambda u: orb((0, -.06, 0), lerp(38, 8, sm(u)), lerp(.62, .36, sm(u)), OLHO + lerp(-.03, .0, u)), lambda u: V(0, -.08, OLHO - lerp(.035, .012, u)), 50, foco=lambda u: lerp(.54, .29, sm(u)), ab=9, inclina=lambda u: lerp(0, 5, sm(u)))
N7 = n_('s7')
@E.cena('s7', N7)
def s7(cache):
    """o branco some e ele está... normal. Olha para um lado, para o outro"""
    s, M = gap(frente=(-.4, -1), lados=(1,)); A = homem(); em_pe(A, N7, br=lambda t: [A.solto(l, abre=5.5, frente=5, dobra=23, afasta=3) for l in 'lr'], cab=lambda t: (0, atuar.curva(t * 30, [(0, 0), (8, 0), (17, 24), (24, 22), (36, -20), (N7, -14)]), atuar.curva(t * 30, [(0, 0), (24, 2), (38, -6), (N7, -7)])), vivo=.4)
    caras(A, [(0, x_(abre=.9, sobe=.8)), (6, x_(abre=.5, sobe=.5)), (9, x_(fecha=1)), (13, x_(sobe=.3)), (24, x_(sobe=.5, dentro=.3)), (28, x_(fecha=1, sobe=.4)), (31, x_(sobe=.6)), (N7 - 1, x_(sobe=.9, **{'mouth_pursing': .4}))]); A.estado(0, 0, .1); [A.olhar(f, p) for f, p in ((0, V(0, -3, 1.7)), (8, V(0, -3, 1.7)), (13, V(2.4, -2, 1.65)), (24, V(2.4, -2, 1.65)), (31, V(-2.2, -2.2, 1.65)), (N7 - 1, V(-1.2, -2.6, 1.72)))]; A.ligar()
    for n, p in (('sol_a', V(.12, -.62, OLHO + .02)), ('sol_b', V(-.55, -.25, OLHO + .1))): L = K.luz(n, 'area', p, 1, (1, .95, .84), V(0, -.05, OLHO - .02), .16, reflete=False); K.energia(L, [(0, 60), (5, 10), (11, 0)])
    camera(N7, lambda u: orb((0, -.05, 0), lerp(-34, -6, sm(u)), lerp(.50, .78, sm(u)), OLHO + lerp(-.10, .02, u)), lambda u: V(0, -.05, OLHO - lerp(.03, .07, u)), 46, ab=9, inclina=lambda u: lerp(-6, 2, u))
