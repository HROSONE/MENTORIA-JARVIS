"""Fórmula Pista Hryz: monoposto elétrico futurista em forma de delta, sem asa traseira, com aletas em V e luzes de néon.
Medidas da classe elétrica atual: 5,016 m x 1,70 m x 1,023 m, entre-eixos 2,97 m."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
C.L = 5.0; SD, ST, R = 1.12, 4.09, .345
RX, RX2, CI, BR = cor('#8a35ff'), cor('#2d0f78'), cor('#19f0ff'), cor('#f4f2ff'); NEON.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (.01, .75, 1, 1)
def degr(a, b, s0, s1): return lambda s, x, z: np.array(a) * (1 - np.clip((s - s0) / (s1 - s0), 0, 1)[:, None]) + np.array(b) * np.clip((s - s0) / (s1 - s0), 0, 1)[:, None]
chassi = fuso([(.05, 0, .22, .10, .020, .030, 2.4), (.45, 0, .27, .17, .055, .07, 2.8), (1.0, 0, .38, .20, .10, .14, 3), (1.6, 0, .47, .25, .14, .22, 3), (2.1, 0, .49, .33, .16, .34, 3.2), (2.8, 0, .49, .36, .16, .36, 3.2), (3.4, 0, .46, .32, .16, .33, 3), (4.2, 0, .40, .22, .13, .24, 2.8), (4.85, 0, .38, .14, .07, .12, 2.6)], degr(BR, RX, .5, 1.35), n=36, ns=60)
corta(chassi, fuso([(1.98, 0, .67, .12, .10, .26, 2.6), (2.14, 0, .67, .225, .16, .36, 3), (2.68, 0, .67, .235, .16, .36, 3), (2.78, 0, .67, .18, .12, .26, 3)], PRETO, PECA, 24, 14, .02))
motor = fuso([(2.76, 0, .78, .12, .15, .20, 3), (3.0, 0, .75, .17, .18, .25, 2.6), (3.5, 0, .66, .18, .18, .25, 2.4), (4.1, 0, .52, .13, .14, .2, 2.2), (4.75, 0, .43, .06, .06, .08, 2)], degr(RX, RX2, 3.0, 4.6), n=28, ns=32)
pods = [fuso([(1.92, sg * .50, .40, .16, .10, .22, 4), (2.3, sg * .55, .40, .24, .13, .28, 4), (3.0, sg * .57, .39, .26, .13, .28, 3.6), (3.45, sg * .52, .36, .22, .12, .24, 3.2), (4.1, sg * .32, .30, .12, .08, .16, 2.6)], degr(RX, RX2, 2.4, 4.0), n=28, ns=30) for sg in (1, -1)]
P, M, S = Pele(chassi), Pele(motor), Pele(*pods)
bola(2.775, 0, .82, .085, .03, .075, PRETO, PECA, 18); dois(lambda sg: S.recorte('F', [(sg * .39, .24), (sg * .61, .24), (sg * .61, .46), (sg * .39, .46)], PRETO, PECA, .004, r=.03))
# asa dianteira em delta que sobe até as lâminas externas
for sg in (1, -1):
    asa(.10, .20, .44, .02, .07, 0, sg * .80, RX, PINT, 8, sobe=-.06, recua=.42, nx=8); asa(.42, .235, .22, .30, .10, sg * .12, sg * .80, CI, PINT, 7, sobe=-.03, recua=.30, nx=8)
    chapa(arred([(.44, .10), (1.02, .08), (.98, .20), (.80, .48), (.62, .40)], .05), sg * .812, .020, RX2, PINT); chapa([(.45, .10), (.60, .39), (.635, .39), (.49, .10)], sg * .824, .008, CI, NEON)
    # carenagem parcial das rodas: arcos na frente e atrás
    def arco(sc, r, a0, a1, x, lg, c):
        A = np.radians(np.linspace(a0, a1, 14)); chapa([(sc + (r + .022) * math.cos(a), R + (r + .022) * math.sin(a)) for a in A] + [(sc + r * math.cos(a), R + r * math.sin(a)) for a in A[::-1]], x, lg, c, PINT)
    arco(SD, .385, 50, 150, sg * .70, .235, RX); arco(SD, .409, 60, 142, sg * .70, .05, CI); arco(ST, .385, 20, 128, sg * .665, .30, RX2); arco(ST, .409, 30, 122, sg * .665, .05, CI)
    tubo([(1.02, sg * .24, .54), (1.05, sg * .60, .72)], .016, CARB, PECA, 8, .5); tubo([(3.95, sg * .22, .50), (3.98, sg * .54, .74)], .016, CARB, PECA, 8, .5); tubo([(1.42, sg * .70, .62), (1.75, sg * .66, .47), (2.0, sg * .60, .42)], [.030, .022, .02], RX, PINT, 8, .5)
    # aletas em V na traseira
    a = chapa(arred([(4.10, .0), (4.62, .0), (4.96, .44), (4.70, .46), (4.36, .24)], .04), 0, .018, RX, PINT); b = chapa([(4.58, .02), (4.625, .02), (4.955, .44), (4.91, .44)], sg * .012, .010, CI, NEON)
    for o in (a, b): o.data.transform(Matrix.Translation((sg * .40, 0, .50)) @ Matrix.Rotation(sg * math.radians(28), 4, 'Y'))
    Pele(a).texto('E' if sg > 0 else 'D', 'HRYZ', 4.60, .72, .070, BR, PECA, .004)
    chapa([(3.75, .20), (4.25, .20), (4.60, .54), (4.30, .56)], sg * .37, .016, CARB)
# assoalho e difusor
met = [(.22, 1.70), (.62, 1.95), (.80, 2.20), (.80, 3.45), (.56, 3.66), (.52, 4.55), (.44, 4.86)]
lamina(met + [(-x, s) for x, s in met[::-1]], lambda x, s: .055 + max(0, s - 3.9) * .24, .022, CARB)
dois(lambda sg: (chapa([(2.20, .078), (3.45, .078), (3.45, .095), (2.20, .095)], sg * .806, .008, CI, NEON), [chapa([(4.1, .06), (4.88, .07), (4.88, .30), (4.4, .19)], sg * x, .010, CARB) for x in (.14, .30, .46)]))
# halo, cockpit, espelhos
halo(1.90, .895, RX2); dois(lambda sg: caixa(2.48, 2.78, *sorted((sg * .15, sg * .24)), .61, .71, RX2, PECA, .03, 2)); caixa(2.66, 2.78, -.20, .20, .61, .77, PRETO, PECA, .03, 2); caixa(2.09, 2.12, -.12, .12, .61, .71, PRETO, PECA, .02); caixa(2.121, 2.125, -.05, .05, .645, .685, (.2, .9, 1), FAROL, 0)
dois(lambda sg: (tubo([(1.98, sg * .33, .61), (1.96, sg * .48, .74)], .010, CARB, PECA, 8, .5), caixa(1.91, 2.0, *sorted((sg * .46, sg * .62)), .715, .785, RX, PINT, .02, 2), caixa(2.001, 2.006, *sorted((sg * .47, sg * .61)), .725, .775, METAL, CROMO, 0)))
chapa(arred([(3.10, .86), (3.7, .90), (4.55, .70), (4.55, .46), (3.9, .60), (3.4, .80)], .05), 0, .014, RX2, PINT); chapa([(3.72, .893), (4.54, .70), (4.54, .685), (3.72, .876)], 0, .020, CI, NEON)
# luzes
for sg, ms in ((1, SETAE), (-1, SETAD)):
    P.linha('T', [(sg * .10, .30), (sg * .15, .62)], .020, (1, 1, 1), FAROL, .008); caixa(.60, .625, *sorted((sg * .70, sg * .80)), .245, .262, (1, 1, 1), FAROL, 0); caixa(1.905, 1.915, *sorted((sg * .56, sg * .64)), .478, .492, cor('#ff8a00'), ms, 0); caixa(4.842, 4.85, *sorted((sg * .15, sg * .24)), .40, .415, cor('#ff8a00'), ms, 0)
caixa(4.80, 4.90, -.11, .11, .27, .43, CARB, PECA, .02); caixa(4.901, 4.91, -.085, .085, .37, .40, (1, .05, .05), FREIO, 0); caixa(4.901, 4.91, -.012, .012, .29, .37, (1, .05, .05), FREIO, 0); caixa(4.901, 4.908, .04, .08, .30, .33, (1, 1, 1), RE, 0)
# pintura e néon
S.linha('L', [(2.02, .40), (2.6, .455), (3.4, .425), (3.95, .33)], .020, CI, NEON, .006); S.recorte('L', [(2.10, .16), (3.35, .16), (3.10, .30), (2.32, .30)], BR, PINT, .010, .035, r=.02); S.texto('L', 'HRYZ ANIMATION', 2.70, .23, .062, RX2, PECA, .017); S.texto('L', '02', 2.62, .37, .085, BR, PECA, .007)
P.texto('T', '02', 0, 1.05, .14, RX2, PECA, .004); P.linha('T', [(-.10, .72), (-.17, 1.4), (-.25, 1.95)], .018, CI, NEON, .004); P.linha('T', [(.10, .72), (.17, 1.4), (.25, 1.95)], .018, CI, NEON, .004); M.texto('L', 'HRYZ', 3.18, .78, .10, BR, PECA, .005); M.linha('L', [(2.90, .70), (3.6, .62), (4.5, .44)], .016, CI, NEON, .005)
bracos(SD, .18, .58, (.24, .46), .02); bracos(ST, .18, .50, (.24, .44), .0)
rd = roda('roda_d', R, .26, .68, 'capa', cor('#241a3d'), CI, CI, 40); rt = roda('roda_t', R, .31, .68, 'capa', cor('#241a3d'), CI, CI, 40)
fecha('formula_pista', [('rodaDE', rd, SD, .71, R), ('rodaDD', rd, SD, -.71, R), ('rodaTE', rt, ST, .675, R), ('rodaTD', rt, ST, -.675, R)], (piloto(2.46, .81, RX, CI),))
