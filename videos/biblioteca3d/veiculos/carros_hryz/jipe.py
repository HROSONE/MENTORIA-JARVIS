"""Jipe da Selva Hryz: fora de estrada curto e quadrado, com bagageiro, guincho, snorkel e estepe.
Medidas da classe (utilitário de 2 portas): cerca de 4,3 m x 1,95 m x 1,97 m, entre-eixos 2,59 m."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
C.L = 4.20; SD, ST, R = .82, 3.41, .435
TINTA, TINTA2, DET, AREIA = cor('#5d8f2f'), cor('#33551c'), cor('#ff8a1f'), cor('#d8c79a')
def larg(s): return itp(s, [(0, .74), (.06, .77), (1.2, .80), (1.45, .86), (3.9, .87), (4.12, .86), (4.20, .82)])
def fundo(s): return itp(s, [(0, .72), (.05, .62), (.5, .52), (3.7, .52), (4.15, .62), (4.20, .70)])
def lateral(s, q): return .012 * (1 - q) + .020 * q ** 8
def altura(s, x): x = np.abs(x); return suave(s, [(0, 1.06), (.05, 1.145), (.2, 1.17), (1.25, 1.205), (1.5, 1.215), (4.1, 1.22), (4.2, 1.15)], .03) + .030 * np.clip(1 - (x / .46) ** 6, 0, 1) * itp(s, [(.15, 0), (.30, 1), (1.15, 1), (1.3, 0)]) - .03 * np.clip((x - .6) / .25, 0, 1) ** 2
corpo = casca(altura, larg, lateral, fundo, recuo=lambda x: .05 * abs(x) ** 2, ns=64, nx=34, arred=.035, c=lambda s, x, z: np.array(TINTA2) * (1 - np.clip((z - .5) / .5, 0, 1)[:, None]) + np.array(TINTA) * np.clip((z - .5) / .5, 0, 1)[:, None])
def teto(s, x): return suave(s, [(1.30, 1.18), (1.40, 1.25), (1.74, 1.80), (1.86, 1.865), (2.4, 1.885), (3.95, 1.87), (4.08, 1.80), (4.16, 1.20)], .025) - .03 * np.clip(np.abs(x) / .76, 0, 1.2) ** 4
cab = casca(teto, lambda s: .845, lambda s, q: .085 * q, lambda s: 1.17, 1.30, 4.16, ns=44, nx=18, nz=7, arred=.045, c=TINTA, conc=.6)
P, Q = Pele(corpo), Pele(corpo, cab); caixas_de_roda(corpo, (SD, ST), .45, .52, .075)
Q.recorte('T', [(-.70, 1.86), (.70, 1.86), (.70, 4.02), (-.70, 4.02)], AREIA, PECA, .003, .14, r=.04)
Q.recorte('T', [(-.67, 1.43), (.67, 1.43), (.63, 1.76), (-.63, 1.76)], PRETO, VIDRO, .016, .06, r=.04); Q.linha('T', [(0, 1.44), (0, 1.77)], .022, TINTA2, PINT, .022)
Q.recorte('L', [(1.60, 1.29), (1.85, 1.72), (2.44, 1.735), (2.44, 1.29)], PRETO, VIDRO, .006, .06, r=.03); Q.recorte('L', [(2.56, 1.29), (2.56, 1.735), (3.86, 1.72), (3.90, 1.29)], PRETO, VIDRO, .006, .07, r=.05); Q.recorte('R', [(-.60, 1.32), (.60, 1.32), (.57, 1.70), (-.57, 1.70)], PRETO, VIDRO, .008, .07, r=.05)
# para-lamas largos e quadrados
def paralama(s0, s1, c_s):
    for sg in (1, -1):
        cont = [(s0, .60), (s0 + .06, .93), (c_s - .28, 1.045), (c_s + .30, 1.045), (s1 - .04, .86), (s1, .56), (s1 - .07, .56), (s1 - .11, .82), (c_s + .26, .975), (c_s - .25, .975), (s0 + .13, .88), (s0 + .07, .60)]
        chapa(cont, sg * .865, .235, CARB); chapa([(s0 + .05, .935), (c_s - .27, 1.05), (c_s + .30, 1.05), (s1 - .05, .87), (s1 - .05, .885), (c_s + .31, 1.066), (c_s - .28, 1.066), (s0 + .05, .95)], sg * .865, .215, DET)
paralama(.24, 1.44, SD); paralama(2.82, 4.00, ST)
# frente: grade de barras horizontais, faróis redondos com anel, guincho, para-choque de aço, ganchos
P.recorte('F', [(-.68, .74), (.68, .74), (.68, 1.10), (-.68, 1.10)], CARB, PECA, .006, .08, r=.05)
for k in range(5): P.linha('F', [(-.36, .80 + k * .062), (.36, .80 + k * .062)], .026, cor('#2a2f36'), PECA, .022, .12)
P.recorte('F', [(-.24, .895), (.24, .895), (.24, .995), (-.24, .995)], CARB, PECA, .034, r=.02); P.texto('F', 'HRYZ', 0, .945, .078, DET, PECA, .040, 1.2)
for sg, ms in ((1, SETAE), (-1, SETAD)):
    disco(-.012, sg * .525, .955, .105, 'y', PRETO, PECA, .05, 28); disco(-.040, sg * .525, .955, .070, 'y', (1, 1, 1), FAROL, .012, 24); anel(-.040, sg * .525, .955, .093, .009, 'y', (1, 1, 1), FAROL); P.linha('F', [(sg * .44, .795), (sg * .61, .795)], .034, cor('#ff8a00'), ms, .020)
    caixa(4.16, 4.225, *sorted((sg * .68, sg * .82)), .80, 1.10, PRETO, PECA, .01); caixa(4.226, 4.234, *sorted((sg * .70, sg * .80)), .96, 1.08, (1, .05, .05), FREIO, 0); caixa(4.226, 4.234, *sorted((sg * .70, sg * .80)), .895, .945, cor('#ff8a00'), ms, 0); caixa(4.226, 4.234, *sorted((sg * .70, sg * .80)), .82, .88, (1, 1, 1), RE, 0)
    anel(-.27, sg * .50, .575, .040, .013, 'x', cor('#e33a12'), PECA, 18); anel(4.44, sg * .60, .575, .040, .013, 'x', cor('#e33a12'), PECA, 18)
chapa([(-.22, .50), (-.22, .66), (-.02, .70), (.10, .70), (.10, .50)], 0, 1.30, CARB); dois(lambda sg: chapa([(-.12, .56), (-.12, .67), (.18, .69), (.18, .56)], sg * .80, .32, CARB))
tubo([(-.10, -.52, .66), (-.16, -.50, .84), (-.16, -.36, .90), (-.16, .36, .90), (-.16, .50, .84), (-.10, .52, .66)], .026, CARB)
disco(-.12, 0, .735, .060, 'x', METAL, CROMO, .34, 18); dois(lambda sg: caixa(-.20, -.04, *sorted((sg * .17, sg * .27)), .67, .81, PRETO, PECA, .015)); caixa(-.245, -.21, -.09, .09, .56, .64, DET, PECA, .008)
dois(lambda sg: (disco(-.235, sg * .34, .60, .045, 'y', PRETO, PECA, .03), disco(-.252, sg * .34, .60, .036, 'y', (1, 1, 1), FAROL, .006)))
# capô: saídas de ar, dobradiças; portas, estribo tubular, marca
dois(lambda sg: P.recorte('T', [(sg * .18, .62), (sg * .36, .62), (sg * .36, .98), (sg * .18, .98)], PRETO, PECA, .004, r=.03)); [dois(lambda sg: P.linha('T', [(sg * .19, .67 + k * .065), (sg * .35, .67 + k * .065)], .026, CARB, off=.014)) for k in range(5)]
P.linha('T', [(-.60, .16), (-.66, 1.28)], .009); P.linha('T', [(.60, .16), (.66, 1.28)], .009); P.texto('T', 'HRYZ', 0, .38, .11, AREIA)
Q.linha('L', [(1.53, 1.20), (1.50, .66), (1.58, .58), (2.50, .58), (2.50, 1.76), (1.82, 1.75), (1.56, 1.25)], .011); P.linha('L', [(2.26, 1.09), (2.42, 1.09)], .035, PRETO, off=.022)
dois(lambda sg: [caixa(1.50, 1.58, *sorted((sg * .85, sg * .885)), z, z + .05, PRETO, PECA, .006) for z in (.70, 1.08)])
P.recorte('L', [(1.56, .84), (2.46, .84), (2.46, 1.00), (1.62, 1.00)], DET, PECA, .005, r=.02); P.texto('L', 'HRYZ ANIMATION', 2.03, .92, .066, cor('#1c2413'), PECA, .009)
dois(lambda sg: (tubo([(1.42, sg * .80, .50), (1.52, sg * .97, .46), (2.74, sg * .97, .46), (2.84, sg * .80, .50)], .034, CARB), [caixa(1.75 + k * .5, 1.85 + k * .5, *sorted((sg * .93, sg * 1.01)), .488, .497, DET, PECA, 0) for k in range(2)]))
dois(lambda sg: (tubo([(1.60, sg * .84, 1.24), (1.58, sg * .98, 1.30)], .018, CARB), caixa(1.53, 1.61, *sorted((sg * .94, sg * 1.12)), 1.25, 1.43, CARB, PECA, .025, 2), caixa(1.612, 1.617, *sorted((sg * .955, sg * 1.105)), 1.27, 1.41, METAL, CROMO, 0)))
# snorkel, bagageiro com carga, barra de luz, escada, estepe
tubo(curva([(1.02, .83, 1.10), (1.24, .845, 1.16), (1.40, .835, 1.30), (1.72, .80, 1.78), (1.76, .80, 1.98)], 14), .036, PRETO); caixa(1.68, 1.80, .74, .86, 1.96, 2.06, PRETO, PECA, .02)
Z = 1.985
for sg in (1, -1):
    tubo([(1.92, sg * .68, Z), (3.96, sg * .68, Z)], .017, CARB); tubo([(1.92, sg * .68, Z + .12), (3.96, sg * .68, Z + .12)], .017, CARB)
    for s in (1.92, 2.6, 3.28, 3.96): tubo([(s, sg * .68, Z + .12), (s, sg * .68, Z - .10)], .015, CARB)
for s in np.linspace(1.92, 3.96, 8): tubo([(s, -.68, Z), (s, .68, Z)], .013, CARB)
for s in (1.92, 3.96): tubo([(s, -.68, Z + .12), (s, .68, Z + .12)], .017, CARB)
caixa(2.95, 3.80, -.58, -.02, Z + .015, Z + .30, cor('#2f3b2a'), PECA, .035, 2); [caixa(s, s + .05, -.59, -.01, Z + .012, Z + .306, DET, PECA, .004) for s in (3.12, 3.58)]
caixa(3.30, 3.86, .10, .58, Z + .015, Z + .22, cor('#8a5a2b'), PECA, .03, 2); disco(2.78, .30, Z + .11, .10, 'x', cor('#c9b27c'), PECA, .55, 18); [disco(2.78, x, Z + .11, .103, 'x', cor('#7a3f1d'), PECA, .035, 18) for x in (.14, .46)]
[caixa(2.10 + k * .20, 2.27 + k * .20, -.56, -.16, Z + .015, Z + .30, cor('#c22a18'), PECA, .025, 2) for k in range(2)]
caixa(1.80, 1.87, -.60, .60, 1.935, 2.035, PRETO, PECA, .012); [caixa(1.788, 1.80, -.57 + k * .145, -.445 + k * .145, 1.953, 2.017, (1, 1, 1), FAROL, 0) for k in range(8)]
[tubo([(4.20, x, 1.10), (4.21, x, 1.80), (4.0, x, 2.0)], .013, CARB) for x in (-.72, -.50)]; [tubo([(4.21, -.72, z), (4.21, -.50, z)], .012, CARB) for z in (1.22, 1.40, 1.58, 1.76)]
caixa(4.16, 4.42, -.85, .85, .50, .64, CARB, PECA, .02); caixa(4.18, 4.26, .02, .22, .86, 1.06, CARB, PECA, .01); P.recorte('R', [(-.62, .70), (-.22, .70), (-.22, .81), (-.62, .81)], cor('#e8ecef'), PECA, .012, r=.01); P.texto('R', 'HRYZ 4X4', -.42, .755, .055, PRETO, PECA, .017, 1, 0)
P.linha('R', [(-.68, .68), (-.68, 1.16)], .009); P.linha('R', [(.68, .68), (.68, 1.16)], .009)
rd = roda('roda', R, .300, .56, 'jipe', cor('#aab2bb'), DET, None, 36, 22)
est = bpy.data.objects.new('estepe', rd.data.copy()); COL.objects.link(est); est.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Scale(.94, 4)); est.data.transform(Matrix.Translation((.12, Y(4.40), .98)))
fecha('jipe', [(n, rd, s, sg * .83, R) for n, s, sg in (('rodaDE', SD, 1), ('rodaDD', SD, -1), ('rodaTE', ST, 1), ('rodaTD', ST, -1))], (est,))
