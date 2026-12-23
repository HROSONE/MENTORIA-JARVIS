"""SUV de Luxo Hryz. Medidas da classe: 5,05 m x 2,00 m x 1,87 m, entre-eixos 3,00 m. Uso igual ao esportivo.py."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
C.L = 5.05; SD, ST, R = .93, 3.93, .405
TINTA, TINTA2, DET = cor('#1c7f8f'), cor('#0c3f52'), cor('#d9a860')
def larg(s): return suave(s, [(0, .86), (.15, .945), (.5, .985), (1.0, 1.0), (2.4, .985), (4.0, 1.0), (4.8, .97), (5.05, .92)], .1)
def fundo(s): return itp(s, [(0, .36), (.06, .30), (.18, .26), (4.75, .28), (5.0, .42), (5.05, .55)])
def lateral(s, q): return .07 * (1 - q) ** 2.5 + .022 * math.exp(-((q - .40) / .16) ** 2) + .045 * max(0, q - .72) ** 1.2 * 3
def altura(s, x):
    x = np.abs(x); b = suave(s, [(0, .985), (.05, 1.035), (.16, 1.07), (.6, 1.11), (1.4, 1.165), (2.5, 1.18), (4.6, 1.20), (4.98, 1.18), (5.05, 1.05)], .04); return b + .022 * np.exp(-((x - .60) / .10) ** 2) * itp(s, [(.1, 0), (.4, 1), (1.3, 1), (1.6, 0)]) - .05 * np.clip((x - .72) / .25, 0, 1) ** 2
corpo = casca(altura, larg, lateral, fundo, recuo=lambda x: .22 * abs(x) ** 3, recuo_t=lambda x: .12 * abs(x) ** 3, ns=80, nx=36, arred=.05, c=lambda s, x, z: np.array(TINTA2) * .6 * (1 - np.clip((z - .3) / .75, 0, 1)[:, None]) + np.array(TINTA) * np.clip((z - .3) / .75 + .18, 0, 1)[:, None])
# cabine
def teto(s, x): return suave(s, [(1.28, 1.10), (1.42, 1.17), (2.12, 1.70), (2.45, 1.815), (3.0, 1.85), (4.2, 1.82), (4.62, 1.76), (4.80, 1.60), (4.98, 1.15)], .05) - .06 * np.clip(np.abs(x) / .80, 0, 1.2) ** 3
cab = casca(teto, lambda s: suave(s, [(1.28, .80), (1.6, .90), (2.2, .935), (4.2, .93), (4.98, .85)]), lambda s, q: .215 * q ** 1.25, lambda s: 1.08, 1.28, 4.98, ns=44, nx=20, nz=8, arred=.05, c=cor('#10151c'), conc=.5)
P, Q = Pele(corpo), Pele(corpo, cab); caixas_de_roda(corpo, (SD, ST), .405, .62, .045)
# vidros laterais em fita, para-brisa, vigia, teto panorâmico, friso
P.linha('L', [(1.50, 1.165), (4.86, 1.20)], .001, PRETO)
Q.recorte('L', [(1.72, 1.235), (2.22, 1.62), (2.42, 1.69), (2.60, 1.70), (2.60, 1.225)], PRETO, VIDRO, .006, .06, r=.03); Q.recorte('L', [(2.68, 1.225), (2.68, 1.70), (3.66, 1.69), (3.66, 1.23)], PRETO, VIDRO, .006, .07, r=.03); Q.recorte('L', [(3.74, 1.23), (3.74, 1.685), (4.36, 1.65), (4.64, 1.27)], PRETO, VIDRO, .006, .06, r=.04)
Q.linha('L', [(1.60, 1.205), (4.72, 1.235), (4.40, 1.70), (3.4, 1.745), (2.5, 1.745), (2.15, 1.63)], .022, METAL, CROMO, .008)
Q.recorte('T', [(-.70, 1.52), (0, 1.44), (.70, 1.52), (.62, 2.14), (0, 2.20), (-.62, 2.14)], PRETO, VIDRO, .006, r=.05); Q.recorte('T', [(-.50, 2.42), (.50, 2.42), (.50, 3.95), (-.50, 3.95)], PRETO, VIDRO, .004, .12, r=.08)
Q.recorte('R', [(-.66, 1.27), (.66, 1.27), (.58, 1.66), (-.58, 1.66)], PRETO, VIDRO, .008, r=.06)
dois(lambda sg: tubo([(2.38, sg * .62, 1.79), (2.46, sg * .625, 1.848), (4.33, sg * .625, 1.838), (4.42, sg * .62, 1.77)], .016, METAL, CROMO))
asa(4.60, 1.775, .28, -.10, .12, -.60, .60, TINTA, PINT, 8)
Q.linha('R', [(-.22, 1.735), (.22, 1.735)], .018, (1, .05, .05), FREIO, .03)
# frente: grade alta com lâminas verticais e moldura, faróis finos em "L", tomada inferior
G = [(-.46, .60), (.46, .60), (.55, .72), (.52, .96), (-.52, .96), (-.55, .72)]
P.recorte('F', G, PRETO, PECA, .012, .05, r=.05); P.linha('F', arred(G, .05), .026, METAL, CROMO, .016, fecha=True)
for k in range(-9, 10): h = .012 if abs(k) < 9 else .07; P.linha('F', [(k * .053, .615 + h), (k * .053, .945 - h * .6)], .015, METAL, CROMO, .020, .12)
P.recorte('F', [(-.17, .735), (.17, .735), (.17, .825), (-.17, .825)], PRETO, PECA, .032, .05, r=.02); P.texto('F', 'HRYZ', 0, .78, .062, DET, CROMO, .036, 1.15)
for v, sg, ms in (('E', 1, SETAE), ('D', -1, SETAD)):
    P.recorte('F', [(sg * .58, .84), (sg * .90, .87), (sg * .90, .98), (sg * .57, .965)], PRETO, VIDRO, .005, .05, r=.02); P.linha('F', [(sg * .60, .945), (sg * .885, .962)], .020, (1, 1, 1), FAROL, .014); P.linha('F', [(sg * .60, .945), (sg * .61, .86)], .020, (1, 1, 1), FAROL, .014)
    for k in range(3): P.recorte('F', [(sg * (.65 + k * .078), .868 + k * .006), (sg * (.71 + k * .078), .872 + k * .006), (sg * (.71 + k * .078), .925 + k * .006), (sg * (.65 + k * .078), .921 + k * .006)], (1, 1, 1), FAROL, .012, r=.015)
    P.linha('F', [(sg * .60, .79), (sg * .86, .81)], .018, cor('#ff8a00'), ms, .008)
    P.recorte('F', [(sg * .60, .47), (sg * .84, .50), (sg * .84, .70), (sg * .72, .68)], PRETO, PECA, .005, r=.03); P.linha('F', [(sg * .60, .485), (sg * .83, .515), (sg * .83, .69)], .014, METAL, CROMO, .012)
    # lanternas verticais finas
    P.linha('R', [(sg * .84, .74), (sg * .855, 1.12)], .030, (1, .05, .05), FREIO, .012); P.linha('R', [(sg * .775, .82), (sg * .785, 1.12)], .014, (1, .05, .05), FREIO, .012); P.linha('R', [(sg * .815, .74), (sg * .82, .90)], .018, cor('#ff8a00'), ms, .013); P.linha('R', [(sg * .735, .82), (sg * .74, .92)], .018, (1, 1, 1), RE, .013)
P.recorte('F', [(-.52, .42), (.52, .42), (.50, .54), (-.50, .54)], PRETO, PECA, .005, r=.03); P.recorte('F', [(-.40, .345), (.40, .345), (.44, .385), (-.44, .385)], METAL, CROMO, .010, r=.01)
P.recorte('R', [(-.70, .92), (.70, .92), (.70, 1.06), (-.70, 1.06)], PRETO, VIDRO, .006, r=.02); P.texto('R', 'HRYZ', 0, .99, .070, METAL, CROMO, .014, 1.9, 0)
P.recorte('R', [(-.25, .68), (.25, .68), (.25, .80), (-.25, .80)], cor('#e8ecef'), PECA, .010, r=.01); P.texto('R', 'HRYZ 02', 0, .74, .07, PRETO, PECA, .014, 1, 0)
P.recorte('R', [(-.80, .38), (.80, .38), (.84, .58), (-.84, .58)], CARB, PECA, .006, r=.03); dois(lambda sg: P.recorte('R', [(sg * .46, .43), (sg * .74, .43), (sg * .74, .52), (sg * .46, .52)], METAL, CROMO, .014, r=.03)); dois(lambda sg: P.recorte('R', [(sg * .48, .445), (sg * .72, .445), (sg * .72, .505), (sg * .48, .505)], PRETO, PECA, .019, r=.025))
# laterais: portas, vincos, maçanetas, saída de ar, estribo
P.linha('L', [(1.56, 1.15), (1.50, .98), (1.50, .42), (2.62, .42), (2.63, 1.16)], .008); P.linha('L', [(2.63, .42), (3.40, .42), (3.52, .62), (3.70, .86), (3.72, 1.16)], .008); P.linha('L', [(.42, .93), (1.4, .985), (3.4, .995), (4.86, .98)], .010, TINTA2, PINT, .003); P.linha('T', [(-.72, .30), (-.74, 1.36)], .007); P.linha('T', [(.72, .30), (.74, 1.36)], .007)
for s in (2.40, 3.48): P.linha('L', [(s - .10, 1.06), (s + .10, 1.063)], .026, METAL, CROMO, .018)
P.recorte('L', [(1.40, .74), (1.47, .74), (1.47, .95), (1.36, .95)], CARB, PECA, .005, r=.015); P.linha('L', [(1.435, .75), (1.41, .94)], .012, METAL, CROMO, .014)
P.recorte('L', [(1.44, .30), (3.42, .30), (3.44, .40), (1.42, .40)], CARB, PECA, .010, r=.02); P.linha('L', [(1.50, .415), (3.36, .415)], .014, METAL, CROMO, .018); P.texto('L', 'HRYZ ANIMATION', 2.06, .565, .060, DET, CROMO, .006)
dois(lambda sg: caixa(1.40, 3.46, *sorted((sg * .90, sg * 1.03)), .285, .325, CARB, PECA, .01))
for s in (SD, ST): P.flare(s, R + .01, .455, .045, .014, 4, 176, CARB)
dois(lambda sg: (tubo([(1.78, sg * .90, 1.18), (1.76, sg * .99, 1.21)], .022, CARB), fuso([(1.68, sg * 1.06, 1.26, .03, .03, .03, 2.4), (1.75, sg * 1.06, 1.26, .115, .080, .070, 2.8), (1.85, sg * 1.06, 1.26, .12, .085, .075, 3.4)], TINTA, PINT, 18, 8, .01), caixa(1.852, 1.858, *sorted((sg * .955, sg * 1.165)), 1.195, 1.335, METAL, CROMO, 0)))
rd = roda('roda', R, .285, .74, 'luxo', METAL, cor('#5a626d'))
fecha('suv', [(n, rd, s, sg * .855, R) for n, s, sg in (('rodaDE', SD, 1), ('rodaDD', SD, -1), ('rodaTE', ST, 1), ('rodaTD', ST, -1))])
