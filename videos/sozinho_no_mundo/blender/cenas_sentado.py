"""ESTÚDIO DA ROUPA SENTADO: o menino no chão, câmera em volta (0 lado esq, 1 frente 3/4, 2 frente, 3 lado dir, 4 costas, 5 perto da cintura). Só para conferir."""
from cenas_bib import *
import pano, json, os


def zs(cache, v={}):
    X = I.biblioteca('dia', regras=True); X['s'].frame_start, X['s'].frame_end = 0, 5; A, L = garoto((-.25, .55), 90, chao=True)
    def pose(A, t):
        no_chao(A, L, 0, frente=-6, alt=.016, joelho=.43, abre=.19)
        for l, e in LADOS: A.braco(l, L(.30, e * .16, .42), un(L.E * e * 1.0 - Z * .9 - L.F * .45), un(L.F * .6 + Z * .3 - L.E * e * .25), un(-L.E * e * .5 + Z * .55 + L.F * .1), pose=ABERTA, ombro=3)
    A.gravar(0, 5, lambda t: pose(A, t), pre=0, segura=0); pano.veste(A, 'zs', 5, **v); A.olhar(0, L(3, 0, .8)); A.ligar(); c = V(-.35, .55, .30)
    for f, (dx, dy, z, l) in enumerate([(0, -1.9, .45, 42), (-1.5, -1.3, .55, 42), (-1.9, 0.05, .5, 42), (0, 1.9, .45, 42), (1.5, -1.2, .5, 42), (-.35, -1.1, .32, 60)]): E.cam(f, V(c.x + dx, c.y + dy, z), c if f < 5 else V(-.25, .55, .17), l, 1.6, 11)


for n_, v_ in dict(zs={}, zs1=dict(solto=.04, preso=.30)).items(): E.cena(n_, 6)(lambda cache, v_=v_: zs(cache, v_))
