"""Esportivo Hryz: superesportivo de motor central. Medidas da classe: 4,55 m x 1,96 m x 1,19 m, entre-eixos 2,65 m.
Uso: blender -b -P esportivo.py -- [saida.glb] [--fotos pasta] [--vistas frente,tras]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
C.L = 4.55; SD, ST = .98, 3.63; RD, RT = .345, .358
TINTA, TINTA2, DET = cor('#ff4a12'), cor('#c92a06'), cor('#ffc21a')
def larg(s): return suave(s, [(0, .80), (.12, .90), (.5, .955), (1.0, .975), (1.6, .935), (2.2, .925), (2.8, .955), (3.5, .985), (4.2, .965), (4.55, .90)], .1)
def fundo(s): return itp(s, [(0, .155), (.10, .13), (3.9, .13), (4.45, .26), (4.55, .42)])
def lateral(s, q): return .075 * (1 - q) ** 2.2 - .018 * math.sin(math.pi * min(1, q * 1.15)) + .055 * math.exp(-((s - 2.35) / .62) ** 2) * math.exp(-((q - .38) / .22) ** 2) + .05 * q ** 6
def paral(s, x, xc, lg, pts): return suave(s, pts) - .30 * np.clip(np.abs(np.abs(x) - xc) / lg, 0, 3) ** 2.6
def altura(s, x):
    x = np.abs(x); base = suave(s, [(0, .425), (.05, .475), (.22, .535), (.5, .605), (1.0, .69), (1.4, .76), (2.0, .77), (3.0, .84), (3.8, .90), (4.35, .925), (4.50, .90), (4.55, .80)], .045) - .05 * np.exp(-((x - .42) / .16) ** 2) * np.exp(-((s - .85) / .40) ** 2)
    h = smax(base, paral(s, x, .76, .30, [(0, .40), (.2, .53), (.6, .735), (.98, .835), (1.35, .80), (1.8, .70), (2.4, .4)]), .05)
    h = smax(h, paral(s, x, .77, .33, [(2.5, .5), (2.9, .76), (3.3, .90), (3.7, .955), (4.1, .95), (4.45, .90), (4.55, .74)]), .06)
    topo = suave(s, [(1.05, .55), (1.25, .74), (1.55, .925), (1.95, 1.12), (2.25, 1.185), (2.55, 1.18), (3.0, 1.10), (3.6, .97), (4.2, .86), (4.55, .7)], .10); lg = suave(s, [(1.0, .74), (1.6, .70), (2.3, .655), (3.0, .56), (3.8, .36), (4.55, .26)])
    q = x / lg; return smax(h, topo * (1 - .16 * np.clip(q, 0, 1) ** 4) - np.clip(q - .86, 0, 2) * 2.1, .035)
def tinta(s, x, z): k = np.clip((z - .12) / .55, 0, 1)[:, None]; return np.array(TINTA2) * (1 - k) * .8 + np.array(TINTA) * k
corpo = casca(altura, larg, lateral, fundo, recuo=lambda x: .34 * abs(x) ** 2.6, recuo_t=lambda x: .13 * abs(x) ** 2.4, ns=96, nx=48, c=tinta, arred=.045)
P = Pele(corpo); caixas_de_roda(corpo, (SD, ST), .35, .60, .032)
# vidros
P.recorte('T', [(-.60, 1.46), (-.30, 1.31), (0, 1.27), (.30, 1.31), (.60, 1.46), (.51, 1.98), (.25, 2.05), (0, 2.07), (-.25, 2.05), (-.51, 1.98)], PRETO, VIDRO, r=.05)
P.recorte('L', [(1.72, .875), (2.02, 1.045), (2.30, 1.095), (2.62, 1.085), (2.98, .985), (3.02, .925), (2.5, .885), (2.0, .855)], PRETO, VIDRO, r=.04, off=.012, passo=.035)
P.linha('L', [(2.60, .888), (2.66, 1.082)], .028, CARB, off=.018)
P.recorte('T', [(-.42, 2.72), (0, 2.68), (.42, 2.72), (.33, 3.30), (-.33, 3.30)], CARB, VIDRO, r=.05)
for k in range(6): P.recorte('T', [(-.36 + k * .012, 2.86 + k * .13), (.36 - k * .012, 2.86 + k * .13), (.35 - k * .012, 2.925 + k * .13), (-.35 + k * .012, 2.925 + k * .13)], TINTA2 if k < 4 else CARB, PINT if k < 4 else PECA, .022, r=.01)
# teto preto e entradas do capô
P.recorte('T', [(-.40, 2.10), (.40, 2.10), (.37, 2.62), (-.37, 2.62)], CARB, PECA, .003, r=.06)
dois(lambda sg: P.recorte('T', [(sg * .20, .55), (sg * .46, .60), (sg * .50, 1.02), (sg * .30, .98)], PRETO, PECA, .003, r=.05))
dois(lambda sg: P.linha('T', [(sg * .12, .30), (sg * .16, .8), (sg * .44, 1.20), (sg * .60, 1.36)], .006))
# faróis em lâmina, setas e tomadas da frente
for v, sg, ms in (('E', 1, SETAE), ('D', -1, SETAD)):
    P.recorte('T', [(sg * .60, .37), (sg * .83, .52), (sg * .885, .92), (sg * .80, .80), (sg * .66, .52)], PRETO, VIDRO, .003, r=.03)
    P.linha('T', [(sg * .635, .42), (sg * .80, .55), (sg * .865, .84)], .022, (1, 1, 1), FAROL, .010); P.linha('T', [(sg * .66, .50), (sg * .765, .60), (sg * .81, .74)], .030, (1, 1, 1), FAROL, .010); P.linha('T', [(sg * .60, .385), (sg * .72, .455)], .014, cor('#ff8a00'), ms, .011)
    P.recorte('F', [(sg * .30, .185), (sg * .78, .20), (sg * .80, .36), (sg * .42, .315)], PRETO, PECA, .004, r=.03)
    for k in range(3): P.linha('F', [(sg * (.36 + k * .02), .215 + k * .04), (sg * .79, .235 + k * .045)], .010, CARB, off=.012)
    P.recorte('F', [(sg * .30, .345), (sg * .76, .378), (sg * .76, .392), (sg * .30, .358)], DET, PECA, .010, .05)
P.recorte('F', [(-.25, .185), (.25, .185), (.20, .285), (-.20, .285)], PRETO, PECA, .004, r=.03)
P.texto('T', 'HRYZ', 0, .43, .075, cor('#ffffff'), CROMO)
lamina([(-.88, .30), (-.60, .06), (-.25, -.035), (.25, -.035), (.60, .06), (.88, .30), (.88, .50), (-.88, .50)], .095, .018, CARB)
# portas, tomada lateral, saia, marca
P.linha('L', [(1.62, .80), (1.52, .60), (1.56, .30), (1.70, .22), (2.55, .22), (2.72, .40), (2.70, .66), (2.62, .84)], .008)
P.recorte('L', [(2.76, .74), (3.13, .70), (3.05, .50), (2.98, .42), (2.86, .44)], PRETO, PECA, .004, r=.04)
P.linha('L', [(2.80, .585), (3.05, .575)], .016, DET, off=.014); P.linha('L', [(1.62, .665), (2.2, .635), (2.74, .70)], .010, TINTA2, PINT, .003)
P.linha('L', [(2.42, .70), (2.56, .705)], .020, CARB, off=.010); P.recorte('L', [(1.42, .150), (3.16, .150), (3.10, .215), (1.50, .200)], CARB, off=.012, r=.02); P.linha('L', [(1.52, .208), (3.08, .222)], .009, DET, off=.016)
P.texto('L', 'HRYZ ANIMATION', 2.13, .315, .062, cor('#ffffff'))
dois(lambda sg: (tubo([(1.70, sg * .72, .84), (1.66, sg * .84, .90), (1.67, sg * .92, .925)], [.018, .014, .014], CARB), fuso([(1.60, sg * .97, .945, .02, .02, .02, 2.2), (1.66, sg * .97, .945, .095, .05, .045, 2.6), (1.75, sg * .97, .945, .10, .055, .045, 3)], CARB, PECA, 16, 8, .01), caixa(1.752, 1.757, *sorted((sg * .885, sg * 1.055)), .91, .985, METAL, CROMO, 0)))
# traseira
P.recorte('R', [(-.84, .60), (.84, .60), (.86, .76), (.60, .83), (-.60, .83), (-.86, .76)], PRETO, PECA, .004, r=.04)
P.linha('R', [(-.80, .735), (-.55, .775), (.55, .775), (.80, .735)], .026, (1, .05, .05), FREIO, .014); dois(lambda sg: P.linha('R', [(sg * .56, .715), (sg * .80, .675)], .022, (1, .05, .05), FREIO, .014))
P.linha('R', [(.60, .665), (.78, .640)], .016, cor('#ff8a00'), SETAE, .014); P.linha('R', [(-.60, .665), (-.78, .640)], .016, cor('#ff8a00'), SETAD, .014); P.linha('R', [(-.06, .50), (.06, .50)], .022, (1, 1, 1), RE, .012)
P.texto('R', 'HRYZ', 0, .68, .085, cor('#ffffff'), CROMO, .012, 1.35)
P.recorte('R', [(-.72, .31), (.72, .31), (.78, .54), (-.78, .54)], CARB, PECA, .003, r=.03)
dois(lambda sg: (disco(4.50, sg * .17, .56, .062, 'y', METAL, CROMO, .16), disco(4.584, sg * .17, .56, .050, 'y', PRETO, PECA, .004)))
for x in (-.60, -.36, -.12, .12, .36, .60): chapa([(4.0, .10), (4.62, .16), (4.62, .33), (4.25, .22)], x, .012, CARB)
lamina([(-.80, 3.95), (.80, 3.95), (.80, 4.60), (-.80, 4.60)], lambda x, s: .10 + max(0, s - 3.95) * .16, .014, CARB)
asa(4.22, 1.145, .30, .12, .10, -.86, .86, CARB, PECA, 10, nx=8, fz=lambda u: .03 * math.sin(math.pi * u))
dois(lambda sg: (chapa([(4.18, 1.06), (4.56, 1.13), (4.58, 1.24), (4.24, 1.20)], sg * .865, .014, TINTA, PINT), chapa([(4.12, .90), (4.26, .90), (4.42, 1.15), (4.30, 1.15)], sg * .46, .016, CARB)))
rd = roda('roda_d', RD, .245, .74, 'super', cor('#3b4048'), DET); rt = roda('roda_t', RT, .315, .74, 'super', cor('#3b4048'), DET)
fecha('esportivo', [('rodaDE', rd, SD, .835, RD), ('rodaDD', rd, SD, -.835, RD), ('rodaTE', rt, ST, .815, RT), ('rodaTD', rt, ST, -.815, RT)])
