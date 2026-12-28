"""s9 a s13: segredo, inchaço, hospital, acorda, metade do rosto sem ruga"""
from base import *
from cenas_a import gap, em_pe, CAM1
MPUX = lambda v: {'mouth_corner_puller': v}
N9 = n_('s9')
@E.cena('s9', N9)
def s9(cache):
    """close preocupado; a câmera recua e o colega está logo ali; ele disfarça"""
    s = estudio(16, 7); M = mats(); r = ima(M, 1, 1.7); r.location = (-1.5, 2.6, OLHO); r.rotation_euler = (0, 0, math.radians(64)); r2 = ima(M, 2, 1.7); r2.location = (1.4, 3.3, OLHO); r2.rotation_euler = (0, 0, math.radians(82)); luzes(V(0, -.02, OLHO), 1.0, (-.4, -1)); A = homem(); B = K.Gente('colega_a', (.78, .30, 0), -28, 1.76); mo, nc, ni = pal('s9', 'morrer'), pal('s9', 'contou'), pal('s9', 'ninguém')
    c = lambda f: (atuar.curva(f, [(0, 8), (mo - 6, 12), (mo + 6, 10), (nc, 2), (ni, 0), (N9, 0)]), atuar.curva(f, [(0, -8), (mo + 4, -6), (nc - 4, 30), (nc + 8, 34), (ni + 2, 4), (N9, 2)]), 0)
    em_pe(A, N9, cab=lambda t: c(t * 30), vivo=.5); caras(A, [(0, x_(dentro=.8, desce=.1)), (12, x_(dentro=.9, desce=.1)), (15, x_(fecha=1, dentro=.9)), (19, x_(dentro=1)), (mo, x_(dentro=1.1, abre=.2)), (nc - 6, x_(dentro=.7, abre=.4)), (nc + 4, x_(sobe=.3)), (ni - 2, x_(sobe=.5, **MPUX(.35))), (ni + 6, x_(sobe=.6, aperta=.2, **MPUX(.6))), (N9 - 1, x_(sobe=.6, aperta=.2, **MPUX(.6)))]); A.estado(0, .1, .2)
    [A.olhar(f, p) for f, p in ((0, V(-.3, -1.6, 1.35)), (mo - 4, V(-.3, -1.6, 1.35)), (mo + 4, V(0, -2, 1.55)), (nc - 6, V(.78, .1, 1.62)), (nc + 8, V(.78, .1, 1.62)), (ni, V(.05, -2.4, 1.66)), (N9 - 1, V(.05, -2.4, 1.66)))]; A.ligar()
    def pb(t): f = t * 30; B.em_pe(t, (.78, .30), -28, frente=2, cabeca=(10 - 8 * sm(em(f, nc - 8, nc)), -34 * sm(em(f, nc - 8, nc + 2)), 0), vivo=.6); B.solto('l', abre=9, frente=5, dobra=16); B.solto('r', abre=9, frente=5, dobra=16)
    B.gravar(0, N9 - 1, pb); k = lambda u: sm(em(u * N9, mo - 6, nc + 8)); camera(N9, lambda u: orb((lerp(0, .32, k(u)), -.04, 0), lerp(-26, -8, k(u)) + 5 * u, lerp(.46, 1.75, k(u)), OLHO + lerp(-.06, -.04, k(u))), lambda u: V(lerp(0, .32, k(u)), -.04, OLHO - lerp(.03, .16, k(u))), lambda u: lerp(50, 44, k(u)), foco=lambda u: lerp(.38, 1.66, k(u)), ab=lambda u: 9 if False else 9, inclina=lambda u: lerp(-4, 3, k(u))) if False else camera(N9, lambda u: orb((lerp(0, .32, k(u)), -.04, 0), lerp(-26, -8, k(u)) + 5 * u, lerp(.46, 1.75, k(u)), OLHO + lerp(-.06, -.04, k(u))), lambda u: V(lerp(0, .32, k(u)), -.04, OLHO - lerp(.03, .16, k(u))), lambda u: lerp(50, 44, k(u)), foco=lambda u: lerp(.38, 1.66, k(u)), ab=9, inclina=lambda u: lerp(-4, 3, k(u)))
N10 = n_('s10')
def _s10(cache, tex):
    """noite azul: a metade esquerda do rosto incha na frente da câmera"""
    s = estudio(14, 7, noite=1, forca=5.0); c = V(0, -.03, OLHO); K.luz('lua', 'area', c + V(-1.1, -1.3, .7), 30, (.60, .76, 1), c, .8); K.luz('abajur', 'area', c + V(1.3, -1.0, .1), 26, (1, .74, .46), c, .55); K.luz('contra', 'area', c + V(.5, 1.4, .8), 34, (.45, .66, 1), c, .5); A = homem(tex=tex, jaleco=True); incha(A); i0, i1, i2 = pal('s10', 'dele'), pal('s10', 'inchou'), pal('s10', 'irreconhecível'); me_ = pal('s10', 'metade')
    pul = lambda f: .035 * math.sin(f * .42) * em(f, i1, i1 + 10); L = [(0, 0), (me_, 0), (i0, .10), (i1 + 4, .55), (i1 + 14, .78), (i2, 1.05), (i2 + 12, 1.12), (N10 - 1, 1.15)]; fala_forma(A, 'incha', [(f, atuar.curva(f, L) + pul(f)) for f in range(0, N10, 2)])
    em_pe(A, N10, cab=lambda t: (atuar.curva(t * 30, [(0, 4), (i0, 2), (i1 + 10, -3), (N10, 0)]), atuar.curva(t * 30, [(0, 6), (i1, 0), (i2, 8), (N10, 12)]), atuar.curva(t * 30, [(0, 0), (i1 + 8, 5), (N10, 3)])), vivo=.5)
    ol = lambda e, d, **k: {**x_(**k), 'eye_left_closure': e, 'eye_right_closure': d}; pis = 'pisca'
    for f, e, d in ((0, .1, .1), (14, .1, .1), (17, 1, 1), (21, .1, .1), (i0, .15, .1), (i1 + 6, .45, .0), (i1 + 16, .62, .0), (i2, .86, .0), (i2 + 8, .90, .05), (N10 - 14, .9, .05), (N10 - 10, 1, 1), (N10 - 6, .9, .05), (N10 - 1, .9, .05)): A.cara(f, eye_left_closure=e, eye_right_closure=d)
    caras(A, [(0, {'eyebrows_left_inner_up': .1, 'eyebrows_right_inner_up': .1}), (i0, {'eyebrows_left_inner_up': .3, 'eyebrows_right_inner_up': .4}), (i1 + 8, {'eyebrows_left_inner_up': .6, 'eyebrows_right_inner_up': 1.0, 'eyebrows_right_up': .4}), (N10 - 1, {'eyebrows_left_inner_up': .5, 'eyebrows_right_inner_up': 1.0, 'eyebrows_right_up': .5})]); A.estado(0, .35, .5); [A.olhar(f, V(x, -2, z)) for f, x, z in ((0, -.4, 1.6), (i0, -.1, 1.7), (i1 + 10, .2, 1.72), (N10 - 1, .5, 1.72))]; A.ligar()
    k = lambda u: sm(em(u * N10, 6, i2 + 4)); camera(N10, lambda u: orb((0, -.05, 0), lerp(-52, 34, k(u)), lerp(.62, .46, k(u)) + .05 * u, OLHO + lerp(.06, -.03, k(u))), lambda u: V(.004, -.055, OLHO - .035), 48, ab=10, inclina=lambda u: lerp(4, -4, k(u)))
@E.cena('s10', N10)
def s10(cache): _s10(cache, None)
@E.cena('s10r', N10)
def s10r(cache): _s10(cache, ROSTOS + '/inchado')
N13 = n_('s13')
@E.cena('s13', N13)
def s13(cache):
    """anos depois: a metade direita envelheceu, a esquerda ficou lisa. A câmera dá a volta e para no enquadramento do começo"""
    s, M = gap(frente=(.0, -1)); s['ruga_lado'] = 1.0; A = homem(tex=ROSTOS + '/velho'); envelhece(A); fala_forma(A, 'velho', [(0, 1.0)]); la, nu, ru = pal('s13', 'lado'), pal('s13', 'nunca'), pal('s13', 'ruga'); em_pe(A, N13, cab=lambda t: (0, atuar.curva(t * 30, [(0, -18), (la, -8), (nu, 6), (ru, 12), (N13 - 12, 0), (N13, 0)]), 0), vivo=0)
    caras(A, [(0, x_()), (9, x_()), (12, x_(fecha=1)), (16, x_(sobe=.2)), (nu, x_(sobe=.55, **MPUX(.2))), (ru, x_(sobe=.7, **MPUX(.35))), (ru + 6, x_(fecha=1, sobe=.4)), (ru + 10, x_(sobe=.2)), (N13 - 1, x_())]); A.estado(0, .1, .1); [A.olhar(f, V(x, -3, OLHO)) for f, x in ((0, -1.6), (la, -.6), (nu, .5), (ru, 1.0), (N13 - 1, 0))]; A.ligar()
    k = lambda u: sm(em(u * N13, 0, N13 - 1)); g = lambda u, L: atuar.curva(u * N13, L)
    camera(N13, lambda u: orb((0, -.012 - .035 * (1 - sm(em(u, .7, 1))), 0), g(u, [(0, -64), (la, -44), (nu, -8), (ru, 24), (N13 - 1, CAM1[0])]), g(u, [(0, .52), (la, .50), (nu, .54), (ru, .56), (N13 - 1, CAM1[1])]), OLHO + CAM1[2] * sm(em(u, .7, 1))), lambda u: V(0, -.012 - .035 * (1 - sm(em(u, .7, 1))), OLHO - .02 - .025 * sm(em(u, .7, 1))), 50, ab=9, inclina=lambda u: -5 * (1 - sm(em(u, .3, .95))))
