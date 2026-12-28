"""RANCHO + COZINHA: a mesma sala onde se come, se assa o pão e se opera. x para a direita, y para o fundo. blender -b --python rancho.py -- rancho.blend
Rancho: x -2,6..0,9 com duas mesas e bancos. Balcão em x=0,95 com vão de servir. Cozinha: x 1,0..3,0 com forno (vão aberto, a porta é do Three.js), fogão, pia, exaustor e estante."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
limpa(); m = materiais(); R = random.Random(3); X0, X1, Y0, Y1, H = -2.6, 3.0, 0., 3.1, 2.18
piso = mat('ladrilho', (128, 62, 46), .42); caixa_sala(m, X0, X1, Y0, Y1, H, piso=m.linoleo); caixa((2.0, 1.55, .004), (2.0, 3.1, .008), piso, 0)
cavernas(m, X0, X1, Y0, Y1, H); canos_teto(m, X0, X1, [(.35, .045, m.creme), (.50, .022, m.latao), (2.72, .05, m.branco), (2.88, .025, m.azul), (.62, .018, m.vermelho)], H - .11)
for x in (-1.75, -.15): luminaria(m, x, 1.55, H - .115, .2, .9)
luminaria(m, 1.9, 1.15, H - .115, .9, .2, m.luzq); lampverm(m, -.95, 1.55, H - .13)
# painel de madeira clara até meia altura no rancho, com friso
for y, s in ((Y0 + .012, 1), (Y1 - .012, -1)):
    for k in range(5): caixa((-2.25 + k * .70, y, .62), (.685, .024, 1.16), m.madeira, .006)
    caixa((-.85, y + s * .006, 1.23), (3.5, .036, .04), m.aco, .008)
caixa((X0 + .012, 1.55, .62), (.024, 3.0, 1.16), m.madeira, .006)
def mesa(y):
    caixa((-1.35, y, .735), (1.75, .66, .035), m.branco, .012, nome='tampo'); caixa((-1.35, y, .737), (1.77, .68, .024), m.aco, .010)
    for x in (-1.95, -.75): cano([(x, y, .02), (x, y, .72)], .035, m.aco, 18); roda((x, y, 0), [(0, .03), (.05, .03), (.13, .012), (.13, 0)], (0, 0, 1), m.aco, 24)
    for s in (-1, 1):
        caixa((-1.35, y + s * .52, .44), (1.75, .30, .09), m.couro, .035); caixa((-1.35, y + s * .52, .385), (1.72, .27, .03), m.aco, .006)
        for x in (-2.0, -.7): cano([(x, y + s * .52, .0), (x, y + s * .52, .38)], .022, m.aco, 12)
mesa(.90); mesa(2.24)
# foco cirúrgico dobrado no teto, em cima da mesa da frente (o braço e a cúpula que descem são do Three.js)
roda((-1.35, .90, H - .11), [(0, -.02), (.09, -.02), (.11, 0), (.11, .02)], (0, 0, 1), m.aco, 24)
# balcão com vão de servir
caixa((.95, 1.0, .46), (.10, 2.0, .92), m.inox, .008); caixa((.95, 1.0, .945), (.42, 2.0, .035), m.inox, .012); caixa((.95, 1.0, 1.93), (.10, 2.0, .50), m.creme, .008); caixa((.95, 1.0, 1.665), (.14, 2.0, .03), m.aco, .006)
for y in (.03, 1.98): caixa((.95, y, 1.30), (.10, .06, .72), m.creme, .006)
caixa((.95, 3.0, 1.09), (.10, .22, 2.18), m.creme, .01)
for k in range(9): cano([(.80 + (k % 3) * .012, .35 + k * .16, 1.655), (.80 + (k % 3) * .012, .35 + k * .16, 1.60)], .004, m.aco, 8); roda((.80 + (k % 3) * .012, .35 + k * .16, 1.55), [(.034, -.045), (.036, .045), (.033, .045), (.031, -.040), (0, -.040), (0, -.045), (.034, -.045)], (0, 0, 1), m.porcelana, 20) # canecas penduradas
# cozinha: bancada do fundo da direita (x=2,7) com fornos empilhados, fogão e pia
def bancada(y0, y1): caixa((2.72, (y0 + y1) / 2, .44), (.56, y1 - y0 - .01, .84), m.inox, .008); caixa((2.71, (y0 + y1) / 2, .885), (.60, y1 - y0, .035), m.inox, .010); n = max(1, round((y1 - y0) / .5)); [(caixa((2.435, y0 + (k + .5) * (y1 - y0) / n, .46), (.015, (y1 - y0) / n - .03, .70), m.inox, .006), cano([(2.415, y0 + (k + .5) * (y1 - y0) / n - .10, .74), (2.40, y0 + (k + .5) * (y1 - y0) / n - .10, .74), (2.40, y0 + (k + .5) * (y1 - y0) / n + .10, .74), (2.415, y0 + (k + .5) * (y1 - y0) / n + .10, .74)], .008, m.aco, 8, .012)) for k in range(n)]
bancada(.02, .72); bancada(1.62, 3.08)
# forno: corpo com vão aberto. boca y 0,79..1,55, z 0,78..1,30, virada para -x; 2o forno fechado em cima
fx, yb0, yb1, zb0, zb1 = 2.42, .79, 1.55, .80, 1.26
caixa((2.71, 1.17, .38), (.58, .88, .76), m.inox, .01); caixa((2.71, 1.17, 1.63), (.58, .88, .66), m.inox, .01)
for y in (.755, 1.585): caixa((2.71, y, 1.03), (.58, .05, .56), m.inox, .006)
caixa((2.71, 1.17, .778), (.58, .80, .035), m.escuro, .004); caixa((2.71, 1.17, 1.285), (.58, .80, .035), m.escuro, .004); caixa((2.985, 1.17, 1.03), (.03, .80, .50), m.escuro, 0)
for z in (.93, 1.10):
    for y in (.80, 1.54): caixa((2.70, y, z), (.50, .02, .012), m.aco, .002)
brasa = mat('brasa', (255, 128, 44), .5, 0, 9.)
for z in (.803, 1.262): [cano([(2.50, y, z), (2.95, y, z)], .007, brasa, 8) for y in (.90, 1.08, 1.26, 1.44)]
caixa((2.415, 1.17, 1.62), (.02, .74, .46), m.escuro, .01); caixa((2.402, 1.17, 1.62), (.012, .56, .28), m.preto, .01); cano([(2.40, .86, 1.79), (2.365, .86, 1.79), (2.365, 1.48, 1.79), (2.40, 1.48, 1.79)], .011, m.aco, 10, .02)
caixa((2.415, 1.17, 1.91), (.016, .80, .10), m.escuro, .004); [roda((2.405, .87 + k * .15, 1.91), [(0, .022), (.018, .020), (.022, 0)], (-1, 0, 0), m.inox, 18) for k in range(5)]
# fogão, panelas, exaustor, pia
caixa((2.70, 2.05, .912), (.50, .60, .02), m.escuro, .005); [toro((2.60 + a * .22, 1.90 + b * .30, .928), .07, .008, (0, 0, 1), m.preto, 20, 6) for a in (0, 1) for b in (0, 1)]
def panela(x, y, z, r, h): roda((x, y, z), [(0, 0), (r * .96, 0), (r, .01), (r, h), (r + .006, h), (r - .004, h - .004), (r - .006, .008), (0, .008)], (0, 0, 1), m.inox, 32); [cano([(x, y + s * r, z + h * .75), (x, y + s * (r + .045), z + h * .75)], .009, m.preto, 8) for s in (-1, 1)]
panela(2.60, 1.90, .935, .13, .20); panela(2.82, 2.20, .935, .11, .15)
caixa((2.66, 2.05, 1.74), (.66, .74, .08), m.inox, .01); caixa((2.76, 2.05, 1.95), (.40, .44, .40), m.inox, .01)
caixa((2.70, 2.75, .90), (.36, .44, .012), m.aco, .004); cano([(2.92, 2.75, .90), (2.92, 2.75, 1.18), (2.76, 2.75, 1.18), (2.76, 2.75, 1.12)], .012, m.inox, 12, .05)
# estante de mantimentos e facas no fundo da cozinha, latas empilhadas
for z in (1.25, 1.62): caixa((1.75, 3.0, z), (1.20, .20, .02), m.inox, .004); caixa((1.75, 2.90, z + .06), (1.20, .008, .012), m.aco, .002)
for k in range(16): x = 1.22 + (k % 8) * .15; z = 1.26 + (k // 8) * .37; r = R.uniform(.045, .058); h = R.uniform(.12, .20); roda((x, 3.0, z), [(0, h), (r * .92, h), (r, h - .006), (r, 0)], (0, 0, 1), R.choice([m.vermelho, m.amarelo, m.verde, m.porcelana, m.latao]), 24)
caixa((1.75, 2.80, .885), (1.35, .55, .035), m.inox, .01); caixa((1.75, 2.82, .44), (1.32, .50, .84), m.inox, .008); caixa((1.45, 2.72, .915), (.42, .28, .03), m.madeira, .006)
# quadros do rancho: placa fica no Three.js; relógio, mural e TV desligada
relogio(m, (-1.35, Y1 - .03, 1.75), (0, -1, 0), .14); caixa((-2.2, Y1 - .03, 1.65), (.50, .02, .36), mat('cortica', (170, 128, 84), .9), .004); [caixa((-2.38 + (k % 3) * .16, Y1 - .043, 1.73 - (k // 3) * .16), (.11, .004, .10 + .03 * (k % 2)), m.porcelana, .001) for k in range(6)]
caixa((X0 + .05, 1.55, 1.70), (.05, .80, .46), m.preto, .01); caixa((X0 + .077, 1.55, 1.70), (.004, .76, .42), m.escuro, .002)
salva()
