from base import *
@E.cena('p1', 40)
def p1(cache):
    s = estudio(14, 7); luzes(V(0, 0, 1.45), 1.0, (.5, -1)); A = canoeiro(); em_pe(A, 40); caras(A, [(0, x_(sobe=.2, mouth_corner_puller=.3))]); A.estado(0, 0, 0); A.olhar(0, V(.2, -3, 1.6)); A.ligar(); C, Nn = A.furo[:2]
    for f in range(40): c, a, l = ((V(.35, -1.75, 1.42), V(0, 0, 1.36), 42), (C + Nn * .30 + V(-.03, 0, .02), C, 50), (V(.30, -.72, 1.70), V(0, -.06, 1.64), 50), (V(-1.1, -2.0, 1.3), V(0, 0, 1.2), 42))[f // 10]; E.cam(f, c, a, l, (Vector(a) - Vector(c)).length, 9)
@E.cena('p2', 40)
def p2(cache):
    s = estudio(14, 7); luzes(V(0, 0, 1.5), 1.0, (.5, -1)); A = doutor(); em_pe(A, 40); caras(A, [(0, x_(sobe=.2))]); A.estado(0, 0, .1); A.olhar(0, V(.2, -3, 1.7)); A.ligar()
    for f in range(40): c, a, l = ((V(.35, -1.75, 1.45), V(0, 0, 1.42), 42), (V(-.9, -1.3, 1.6), V(0, 0, 1.45), 45))[f // 20]; E.cam(f, c, a, l, (Vector(a) - Vector(c)).length, 9)
@E.cena('p3', 40)
def p3(cache):
    s = estudio(14, 7); luzes(V(0, 0, 1.6), 1.0, (.5, -1)); A = canoeiro(tex='velho'); em_pe(A, 40); envelhece2(A) if 'envelhece2' in globals() else None; A.estado(0, 0, 0); A.olhar(0, V(.2, -3, 1.6)); A.ligar()
    for f in range(40): c, a, l = ((V(.30, -.72, 1.70), V(0, -.06, 1.64), 50), (V(-.6, -.55, 1.7), V(0, -.05, 1.64), 50))[f // 20]; E.cam(f, c, a, l, (Vector(a) - Vector(c)).length, 9)
@E.cena('p4', 40)
def p4(cache):
    """dentro do estômago e as comidas"""
    s = estudio(14, 7); luzes(V(0, -.4, 0), .5, (0, -1)); [setattr(o, 'location', o.location) for o in ()]; estomago_dentro(); luzes_dentro(); L = [carne(.016), pao(.017), repolho(.02), ovo(.012), cenoura(.02)]
    for o, p in zip(L, ((-.022, .045, -.018), (.032, .055, -.030), (.0, .075, -.038), (-.045, .070, -.036), (.05, .10, -.02))): o.location = p; o.rotation_euler = (.4, .3, p[0] * 40)
    amarra(L[0], (.016, .0115, .0128))
    for f in range(40): c, a, l = ((V(.012, .150, .012), V(0, 0, -.004), 30), (V(-.03, .10, .02), V(0, .0, -.01), 30), (V(0, .12, -.01), V(0, .05, -.03), 40), (V(.0, -.25, .06), V(0, 0, 0), 45))[f // 10]; E.cam(f, c, a, l, (Vector(a) - Vector(c)).length * .8, 14)
