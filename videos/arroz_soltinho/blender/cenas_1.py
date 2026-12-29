"""PARTE 1: o arroz perfeito, a papa e o prazo (batidas 1 a 6)"""
from arroz import *
@E.cena('b01', 140)
def b01(cache):
    N = 140; s = cozinha(N, gel=False, mesa=False, cad=False); P = boca(0); panela('panela', tuple(P)); chaleira('chaleira', (*BOCAS[3], ZG), 205); Q = fisica('abertura'); graos('arr', Q, desloca=P); miolo(P); G = garfo(); segue(G, FI.pose_garfo1, N, P, 1 / 3); vapor(N, tuple(P + [0, 0, FO.NIVEL]), k=.030, sig=.34, larg=.05); s['s']['expo'] = -.30; brilha(E.preenche('contra', tuple(P + [-.30, .55, .50]), tuple(P + [0, 0, .09]), 17, .16, (1, .95, .86))); brilha(E.preenche('frente_l', tuple(P + [.50, -.35, .62]), tuple(P + [0, 0, .09]), 3.0, .22, (1, .93, .84))); D.objects['l_fr'].data.energy *= .35; D.objects['l_teto'].data.energy *= .5
    a = P + [0, 0, FO.NIVEL + .030]; b = P + [0, 0, FO.NIVEL + .088]; cam(N, [(0, 9, P + [.035, -.245, .235], P + [-.02, -.250, .225], a, b, 58, lambda t: P + FI.pose_garfo1(t / 3)[0] + [-.02, 0, 0], 4.5)])
