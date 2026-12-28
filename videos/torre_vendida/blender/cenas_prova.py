from base import *
def _p(quem):
    def f(cache):
        s = azul(); A = terno(quem); em_pe(A, 40); caras(A, [(0, x_(sobe=.2, mouth_corner_puller=.35))]); A.estado(0, 0, 0); A.olhar(0, V(.2, -3, 1.6)); A.ligar(); e = A.OLHO.z
        for f in range(40): c, a, l = ((V(.5, -2.9, 1.35), V(0, 0, .98), 40), (V(.28, -.80, e + .02), V(0, -.06, e - .01), 50), (V(-.75, -.45, e + .10), V(0, 0, e + .01), 50), (V(.1, .85, e + .1), V(0, 0, e), 50))[f // 10]; E.cam(f, c, a, l, (Vector(a) - Vector(c)).length, 9)
    return f
E.cena('p1', 40)(_p('conde')); E.cena('p2', 40)(_p('comprador')); E.cena('p3', 40)(_p('chefao'))
@E.cena('p4', 40)
def p4(cache):
    s = azul(1.2); t = torre(3.0, (0, .3, 0)); v = etiqueta('vendida'); v.location = (.0, -.9, 1.25); [setattr(o, 'location', o.location) for o in ()]
    for f in range(40): c, a, l = ((V(.8, -4.2, 1.0), V(0, 0, 1.35), 35), (V(.2, -1.9, 1.15), V(0, -.9, 1.05), 45), (V(1.2, -1.5, .3), V(0, 0, 1.2), 24), (V(-.5, -2.2, 2.7), V(0, 0, 2.0), 45))[f // 10]; E.cam(f, c, a, l, (Vector(a) - Vector(c)).length, 9)
