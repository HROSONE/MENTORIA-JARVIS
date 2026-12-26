"""MINIATURA do YouTube, duas fotos: mini = ele de costas na janela do hospital, a cidade inteira apagada e o rótulo vermelho do soro; minif = de frente, assustado, com a rua vazia atrás."""
import math, numpy as np
from mathutils import Vector
import cenas_hospital as H, cenas_fachadas as F
from cenas_fachadas import *
from cenas_dia1 import chaves
def base(bolsa, expo): H.BOLSA = Vector(bolsa); s = F.quarto_noite(1, 'cidade_noite'); s['expo'] = expo; return s
@E.cena('mini', 1)
def mini(cache):
    base((1.02, 1.30, 1.88), 2.3); pos = (-.22, 1.22); A = E.ator((*pos, 0), 180); L = Lugar(pos, 180); H.pijama()
    def pose(A, t): corpo(A, L, 3.0, .735, frente=4, baixa=-4, vira=-12, resp=1.2); pes_em_pe(A, L); [A.braco(l, np.array([pos[0] - e * .21, 1.91, 1.02]), un(L.E * e * .5 - Z), un(L.F * .9 + Z * .05), -Z, pose='mesa', ombro=3) for l, e in LADOS]
    A.gravar(0, 0, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(1, 12, 3)); A.ligar()
    K.luz('contra', 'area', (.5, 2.6, 2.1), 30, (.34, .54, 1), (-.3, .6, 1.1), 1.9, 1.2, reflete=False); K.luz('bolsa_l', 'area', (.75, .75, 1.95), .55, (1, .93, .86), (1.02, 1.3, 1.77), .2, reflete=False); K.luz('enche', 'area', (1.2, -.6, 1.9), 1.5, (.6, .78, 1), (-.22, 1.2, 1.3), .7, reflete=False)
    E.cam(0, V(.22, .02, 1.36), V(.20, 2.0, 1.50), 24, 1.25, 4)
@E.cena('minif', 1)
def minif(cache):
    base((.62, 1.62, 1.66), 1.75); pos = (-.30, .98); g = 12; A = E.ator((*pos, 0), g); L = Lugar(pos, g); H.pijama()
    def pose(A, t):
        corpo(A, L, 3.0, .735, frente=3, baixa=2, vira=-5, resp=1.4); pes_em_pe(A, L); [A.braco(l, np.array(L(.06, e * .20, .70)), un(L.E * e * .35 - L.F * .8), un(-Z + L.F * .15), un(-L.E * e), pose='solta', ombro=3) for l, e in LADOS]
    A.gravar(0, 0, lambda t: pose(A, t), pre=0, segura=0); caras(A, boca=[(0, .22)], sobe=[(0, 1.0)], junta=[(0, .5)]); chaves(A, 'pisca', [(0, 0)]); A.cara(0, eye_left_opened_up=.55, eye_right_opened_up=.55); A.olhar(0, V(.14, -.5, 1.36)); A.ligar()
    K.luz('contra', 'area', (.7, 2.6, 2.1), 34, (.34, .54, 1), (-.3, .6, 1.2), 1.9, 1.2, reflete=False); K.luz('rosto_l', 'area', (.55, -.10, 1.60), 4.6, (1, .92, .84), (-.30, .98, 1.32), .32, reflete=False)
    E.cam(0, V(.05, .02, 1.36), V(.03, 2.0, 1.325), 34, .98, 2.8)
