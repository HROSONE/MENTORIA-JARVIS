"""Fórmula Hryz: monoposto de efeito solo com asas, halo e rodas de 18 polegadas. Cerca de 5,5 m x 2,0 m x 0,96 m, entre-eixos 3,55 m."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
C.L = 5.5; SD, ST, R = 1.05, 4.60, .36
AZ, AZ2, BR, AM = cor('#1597f0'), cor('#0a3f9c'), cor('#f3f7fb'), cor('#ffc21a')
def degr(a, b, s0, s1): return lambda s, x, z: np.array(a) * (1 - np.clip((s - s0) / (s1 - s0), 0, 1)[:, None]) + np.array(b) * np.clip((s - s0) / (s1 - s0), 0, 1)[:, None]
chassi = fuso([(.07, 0, .175, .070, .024, .030, 2.6), (.3, 0, .245, .085, .036, .038, 2.6), (.6, 0, .30, .105, .055, .055, 2.8), (1.0, 0, .40, .150, .085, .10, 3), (1.5, 0, .47, .215, .115, .17, 3.2), (2.0, 0, .48, .30, .145, .26, 3.4), (2.4, 0, .48, .345, .155, .34, 3.6), (3.0, 0, .48, .35, .155, .34, 3.4), (3.6, 0, .44, .28, .15, .30, 3), (4.4, 0, .40, .16, .12, .20, 2.6), (4.95, 0, .40, .09, .08, .08, 2.4)], degr(BR, AZ, .75, 1.7), n=36, ns=60)
corta(chassi, fuso([(2.20, 0, .66, .12, .10, .26, 2.6), (2.36, 0, .66, .225, .16, .36, 3), (2.92, 0, .66, .235, .16, .36, 3), (3.02, 0, .66, .18, .12, .26, 3)], PRETO, PECA, 24, 14, .02))
motor = fuso([(3.00, 0, .80, .115, .145, .20, 2.4), (3.2, 0, .775, .165, .185, .26, 2.3), (3.6, 0, .69, .19, .215, .26, 2.1), (4.2, 0, .55, .15, .17, .20, 2), (4.95, 0, .46, .07, .07, .08, 2)], degr(AZ, AZ2, 3.4, 4.9), n=28, ns=34)
pods = [fuso([(2.12, sg * .53, .49, .215, .125, .155, 3.6), (2.5, sg * .565, .475, .255, .145, .26, 3.4), (3.1, sg * .54, .43, .245, .155, .27, 3), (3.7, sg * .42, .36, .20, .13, .22, 2.8), (4.45, sg * .23, .28, .10, .08, .14, 2.4)], degr(AZ, AZ2, 2.9, 4.4), n=28, ns=30) for sg in (1, -1)]
P, M, S = Pele(chassi), Pele(motor), Pele(*pods)
# tomadas de ar
bola(3.012, 0, .835, .085, .035, .088, PRETO, PECA, 18); anel(3.0, 0, .835, .094, .012, 'y', BR, PINT)
dois(lambda sg: S.recorte('F', [(sg * .345, .385), (sg * .70, .385), (sg * .72, .58), (sg * .345, .585)], PRETO, PECA, .004, r=.05))
# assoalho, bordas, difusor
met = [(.24, 1.90), (.55, 1.95), (.80, 2.22), (.80, 3.72), (.60, 3.98), (.56, 4.95), (.36, 5.02)]
lamina(met + [(-x, s) for x, s in met[::-1]], lambda x, s: .045 + max(0, s - 4.35) * .22, .020, CARB)
for sg in (1, -1):
    chapa([(2.24, .062), (3.70, .062), (3.62, .135), (3.0, .095), (2.5, .125), (2.30, .11)], sg * .80, .014, AZ2, PINT); chapa([(2.24, .062), (3.70, .062), (3.70, .078), (2.24, .078)], sg * .809, .006, AM)
    for x in (.34, .44): chapa([(1.86, .05), (2.28, .05), (2.28, .20), (1.98, .24)], sg * x, .010, CARB)
    for x in (.16, .34, .52): chapa([(4.45, .05), (5.04, .06), (5.04, .24), (4.7, .16)], sg * x, .010, CARB)
# asa dianteira de quatro elementos com placas
for sg in (1, -1):
    for k in range(4): asa(.04 + k * .125, .085 + k * .040, .165 - k * .006, .14 + k * .13, .10, sg * (.0 if k < 1 else .09), sg * .955, (CARB, AZ, BR, AM)[k], PINT if k else PECA, 7, sobe=.02 + k * .012, recua=.17 - k * .012, nx=8, fz=lambda u, k=k: (.028 + .012 * k) * math.sin(math.pi * u) * (1 - .3 * u))
    chapa([(.14, .055), (.80, .055), (.80, .27), (.62, .31), (.40, .22), (.20, .13)], sg * .965, .012, AZ2, PINT); P_ = [(sg * .95, .20), (sg * 1.005, .22), (sg * 1.005, .80), (sg * .95, .80)]; lamina(P_, .050, .012, CARB)
# asa traseira
for k, (s0, z0, cd, inc) in enumerate(((4.93, .80, .32, .20), (5.205, .895, .20, .62))): asa(s0, z0, cd, inc, .11, -.485, .485, (AZ, AM)[k], PINT, 9, nx=12, fz=lambda u: .035 * math.sin(math.pi * u) ** .6)
asa(4.98, .52, .17, .35, .12, -.44, .44, CARB, PECA, 7, nx=6); chapa([(4.62, .44), (4.82, .44), (5.10, .83), (5.00, .83)], 0, .016, CARB)
for sg in (1, -1): chapa(arred([(4.84, .40), (5.36, .36), (5.42, .70), (5.46, .985), (5.02, .985), (4.86, .82)], .06), sg * .50, .014, AZ2, PINT); chapa([(4.98, .955), (5.45, .955), (5.45, .985), (5.0, .985)], sg * .509, .006, AM)
for sg, v in ((1, 'E'), (-1, 'D')): Pele(objeto([(sg * .508, Y(4.8), .3), (sg * .508, Y(5.5), .3), (sg * .508, Y(5.5), 1), (sg * .508, Y(4.8), 1)], [(0, 1, 2, 3)], PECA, PRETO, False, False)).texto(v, 'HRYZ', 5.15, .72, .095, BR, PECA, .004)
[bpy.data.objects.remove(o) for o in list(COL.objects) if len(o.data.vertices) == 4 and o.name.startswith('o') and all(o not in g for g in GRUPOS.values())]
caixa(4.90, 5.16, -.055, .055, .30, .43, CARB, PECA, .02); caixa(5.161, 5.172, -.035, .035, .32, .41, (1, .05, .05), FREIO, 0); dois(lambda sg: caixa(5.462, 5.470, *sorted((sg * .493, sg * .507)), .50, .92, (1, .05, .05), FREIO, 0)); disco(4.97, 0, .50, .045, 'y', METAL, CROMO, .16, 16)
# barbatana, halo, cockpit, espelhos, câmera
fin = chapa([(3.35, .88), (3.9, .885), (4.78, .82), (4.80, .56), (4.2, .66), (3.6, .84)], 0, .014, AZ2, PINT); Pele(fin).texto('L', 'HRYZ', 4.34, .765, .085, BR, PECA, .003)
halo(2.12, .885, CARB); dois(lambda sg: caixa(2.72, 3.02, *sorted((sg * .15, sg * .24)), .60, .70, AZ2, PECA, .03, 2)); caixa(2.90, 3.02, -.20, .20, .60, .76, PRETO, PECA, .03, 2)
caixa(2.33, 2.36, -.12, .12, .60, .70, PRETO, PECA, .02); caixa(2.361, 2.365, -.05, .05, .635, .675, (.2, .8, 1), FAROL, 0)
dois(lambda sg: (tubo([(2.22, sg * .33, .60), (2.20, sg * .50, .74)], .010, CARB, PECA, 8, .5), caixa(2.15, 2.24, *sorted((sg * .48, sg * .64)), .715, .785, AZ, PINT, .02, 2), caixa(2.241, 2.246, *sorted((sg * .49, sg * .63)), .725, .775, METAL, CROMO, 0)))
caixa(3.10, 3.24, -.10, .10, .985, 1.01, AM, PECA, .008); tubo([(1.72, 0, .58), (1.76, 0, .70)], [.006, .002], PRETO)
# luzes finas (farol e setas para a cidade)
dois(lambda sg: P.linha('L', [(1.05, .425), (1.42, .50)], .020, (1, 1, 1), FAROL, .006) if sg > 0 else None); caixa(.655, .70, -.045, .045, .352, .366, (1, 1, 1), FAROL, .004)
for sg, ms in ((1, SETAE), (-1, SETAD)): caixa(2.128, 2.134, *sorted((sg * .60, sg * .70)), .60, .615, cor('#ff8a00'), ms, 0); caixa(5.462, 5.470, *sorted((sg * .488, sg * .512)), .93, .975, cor('#ff8a00'), ms, 0)
caixa(5.161, 5.170, -.045, .045, .295, .308, (1, 1, 1), RE, 0)
# pintura
S.recorte('L', [(2.30, .30), (3.35, .24), (3.75, .33), (2.60, .43)], BR, PINT, .010, .035); S.linha('L', [(2.30, .285), (3.36, .225), (3.78, .315)], .020, AM, PINT, .012); S.texto('L', 'HRYZ ANIMATION', 2.86, .52, .068, BR, PECA, .005); S.texto('L', '01', 2.72, .345, .10, AZ2, PECA, .016)
P.texto('T', '01', 0, 1.12, .13, AZ2, PECA, .004); P.linha('T', [(-.055, .5), (-.12, 1.2), (-.20, 1.9)], .020, AM, PINT, .003); P.linha('T', [(.055, .5), (.12, 1.2), (.20, 1.9)], .020, AM, PINT, .003); P.texto('L', 'HRYZ', 1.75, .50, .10, BR, PECA, .005)
M.linha('L', [(3.12, .90), (3.7, .80), (4.5, .56)], .022, AM, PINT, .004); [M.linha('L', [(3.75 + k * .10, .60), (3.82 + k * .10, .68 - k * .02)], .026, PRETO, PECA, .004) for k in range(5)]
bracos(SD, .15, .66, (.24, .48), .02); bracos(ST - .10, .13, .56, (.24, .46), -.02)
rd = roda('roda_d', R, .305, .64, 'capa', cor('#20242b'), AM, AM, 40); rt = roda('roda_t', R, .405, .64, 'capa', cor('#20242b'), AM, AM, 40)
fecha('formula', [('rodaDE', rd, SD, .835, R), ('rodaDD', rd, SD, -.835, R), ('rodaTE', rt, ST, .775, R), ('rodaTD', rt, ST, -.775, R)], (piloto(2.70, .80, BR, AZ),))
