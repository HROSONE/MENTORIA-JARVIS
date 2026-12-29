"""prova dos objetos (não entra no filme)"""
from louca import *
@E.cena('obj', 60)
def obj(cache):
    N = 60; s = cozinha(N, gel=False, mesa=False, cad=False, enfeite=False); z = BA; x0 = -.55
    colher('sopa').location = (x0, -.10, z + .012); colher('cha', .0155, .0115, .0048, .095).location = (x0, -.04, z + .010); garfo().location = (x0, -.16, z + .010); faca().location = (x0 + .02, .04, z + .001); D.objects['faca'].rotation_euler = (rad(88), 0, 0); p = colher_pau(); p.location = (x0, .12, z + .02)
    cabeca('cab', (x0 + .24, -.10, z), 20); dente('d1').location = (x0 + .29, -.13, z + .008); dente('d2', casca=True).location = (x0 + .30, -.09, z + .008); cubinhos('alho_p', [(x0 + .24 + .02 * random.Random(i).gauss(0, .5), -.02 + .02 * random.Random(i + 99).gauss(0, .5), z + .002) for i in range(90)], .0032, m_alho()); peneira('pen', (x0 + .33, .10, z + .06)); prato('pr', (x0 + .55, -.08, z)); prato('pf', (x0 + .55, .20, z), pf=FO.P_FUNDO); copo('copo', (x0 + .72, .06, z)); caneca('can', (x0 + .80, .12, z), -30); R, B = timer((x0 + .72, -.10, z), 0); gira(B, 8)
    ovo('ovo', (x0 + .55, -.08, z + .007)); bife('bife', (x0 + .95, -.10, z)); aneis((x0 + .95, -.10, z + .010)); fr = C.verniz(F_('frito_m', 'frito', .55), .3, .25); [setattr(bola(f'bol{i}', .019, fr, i, .09, 2.2), 'location', (x0 + .90 + .045 * i, .03, z + .017)) for i in range(3)]
    V_ = [((x0 + .06, -.42, z + .30), (x0 + .06, 0, z), 45), ((x0 + .27, -.32, z + .20), (x0 + .28, -.03, z + .01), 50), ((x0 + .55, -.45, z + .34), (x0 + .55, .02, z), 45), ((x0 + .72, -.30, z + .10), (x0 + .74, 0, z + .035), 55), ((x0 + .93, -.34, z + .20), (x0 + .94, -.05, z + .01), 50), ((x0 + .55, -.26, z + .13), (x0 + .55, -.08, z + .01), 55)]
    for i, (p, a, l) in enumerate(V_): [E.cam(f, p, a, l, (V(*a) - V(*p)).length, 9) for f in (i * 10, i * 10 + 9)]
    E.corta(*[i * 10 for i in range(1, 6)])
@E.cena('grao', 20)
def grao(cache):
    """arroz pronto parado, para comparar com foto"""
    N = 20; s = cozinha(N, gel=False, mesa=False, cad=False); P = boca(0); panela('panela', tuple(P)); Q = fisica('fofo'); graos('arr', Q, desloca=P); miolo(P); s['s']['expo'] = -.22; c = P + [0, 0, FO.NIVEL]
    for i, (p, l) in enumerate(((c + [.03, -.16, .13], 62), (c + [-.05, -.10, .19], 50))): [E.cam(f, p, c + [0, .005, 0], l, float(np.linalg.norm(p - c)), 6) for f in (i * 10, i * 10 + 9)]
    E.corta(10)
