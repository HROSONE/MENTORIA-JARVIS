"""PAREDE DO CASCO: chapa curva com costelas, rebites e uma tampa cega redonda onde a gente espera uma janela (cenas a4, g6). À direita, um armário aberto (a5; a porta é do Three.js).
Parede em y=0, olhando para -y. Sala: x -1,8..1,8, y -2,4..0."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
limpa(); m = materiais(); R = random.Random(4); H = 2.24
casc = mat('casco', (196, 204, 194), .46); cost = mat('costela', (176, 186, 176), .44)
caixa((0, -1.2, -.03), (3.9, 2.7, .06), m.linoleo, 0); caixa((0, -1.2, H + .03), (3.9, 2.7, .06), m.cinza, 0); caixa((0, -2.45, H / 2), (3.9, .06, H), m.creme, 0)
for s in (-1, 1): caixa((s * 1.83, -1.2, H / 2), (.06, 2.6, H), m.creme, 0)
yc = lambda z: -.17 * ((z - 1.1) / 1.1) ** 2   # o casco fecha em cima e embaixo
def chapa(x0, x1, off, q, nz=26, nome='chapa'): v = [(x, yc(k / nz * H) - off, k / nz * H) for k in range(nz + 1) for x in (x0, x1)]; novo(nome, v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(nz)], q, True)
chapa(-1.8, 1.8, 0, casc)
def reb(x, z, r=.0105): t = Vector((0, -1, .31 * (z - 1.1) / 1.1)).normalized(); roda((x, yc(z) - .001, z), [(0, r * .62), (r * .55, r * .52), (r * .9, r * .22), (r, 0)], t, casc, 12)
for x in (-1.32, -.66, .66, 1.32):
    n = 26; L = [(x + a, yc(k / n * H) - b, k / n * H) for k in range(n + 1) for a, b in ((-.012, 0), (-.012, .085), (.012, .085), (.012, 0))]; novo('costela', L, [(4 * k + i, 4 * k + i + 1, 4 * k + 5 + i, 4 * k + 4 + i) for k in range(n) for i in range(3)], cost)
    L = [(x + a, yc(k / n * H) - b, k / n * H) for k in range(n + 1) for a, b in ((-.042, .085), (-.042, .097), (.042, .097), (.042, .085))]; novo('aba', L, [(4 * k + i, 4 * k + i + 1, 4 * k + 5 + i, 4 * k + 4 + i) for k in range(n) for i in range(3)] + [(4 * k + 3, 4 * k, 4 * k + 4, 4 * k + 7) for k in range(n)], cost)
    for s in (-.055, .055): [reb(x + s, .10 + k * .085) for k in range(25)]
for z in (.62, 1.98): [reb(-1.24 + k * .078, z) for k in range(33) if min(abs(-1.24 + k * .078 - q) for q in (-1.32, -.66, .66, 1.32)) > .08]; caixa((0, yc(z) - .002, z + .022), (3.6, .003, .004), m.cinza, 0)
# tampa cega: aro grosso, disco liso e 12 parafusos. É só parede.
zs = (1.15, 1.81); inc = (yc(zs[1]) - yc(zs[0])) / (zs[1] - zs[0]); tN = Vector((0, -1, inc)).normalized(); afora = max(0, max((yc(1.48) + inc * (z - 1.48)) - yc(z) for z in (1.15, 1.3, 1.48, 1.65, 1.81))); tU = Vector((1, 0, 0)).cross(tN); tU = tU if tU.z > 0 else -tU; c = Vector((0, yc(1.48), 1.48)) + tN * (.006 + afora); print('TAMPAO inclinação', round(inc, 3), 'afora', round(afora, 4)); roda(c, [(0, .022), (.215, .022), (.222, .016), (.226, .010), (.262, .010), (.262, .040), (.270, .046), (.326, .046), (.334, .038), (.334, -.03)], tN, casc, 72, 'tampa cega')
for k in range(12): a = 2 * math.pi * (k + .5) / 12; parafuso(c + Vector((1, 0, 0)) * (math.cos(a) * .298) + tU * (math.sin(a) * .298) + tN * .046, tN, m.aco, .017)
# canos rente ao teto e um cabo; plaquinha
for z, r, q in ((2.10, .035, m.creme), (2.02, .016, m.latao)): cano([(-1.8, yc(z) - .16, z), (1.8, yc(z) - .16, z)], r, q, 16); [caixa((x, yc(z) - .10, z), (.03, .16, .03), m.aco, .004) for x in (-1.32, -.66, .66, 1.32)]
cano([(-.52, yc(.62) - .05, .0), (-.52, -.055, .62), (-.52, -.055, .90), (-1.25, -.055, .90)], .012, m.escuro, 10, .06); valvula((-.98, -.10, 1.16), (0, -1, 0), .085, m.vermelho, m.aco)
caixa((0, -.030, 1.02), (.40, .010, .11), m.azul, .004); texto('HRYZ ANIMATION', (0, -.036, 1.037), (1, 0, 0), (0, 0, 1), .045, m.branco, FONTE); texto('CASCO DE PRESSÃO', (0, -.036, .993), (1, 0, 0), (0, 0, 1), .026, m.branco, FONTE)
luminaria(m, -.35, -1.15, H - .03, .9, .20); lampverm(m, 1.1, -.9, H - .06)
# armário de metal na lateral direita: caixa vazada (x 1,15..1,75, y -1,75..-1,05, z .9..1.9), porta no Three.js em y=-1,75... olhando para -x
X0, X1, Y0, Y1, Z0, Z1 = 1.30, 1.79, -1.62, -1.12, 1.02, 1.72
caixa((X1, (Y0 + Y1) / 2, (Z0 + Z1) / 2), (.02, Y1 - Y0, Z1 - Z0), m.azul, 0)
for y in (Y0, Y1): caixa(((X0 + X1) / 2, y, (Z0 + Z1) / 2), (X1 - X0, .018, Z1 - Z0 + .018), m.azul, .003)
for z in (Z0, Z1, 1.40): caixa(((X0 + X1) / 2, (Y0 + Y1) / 2, z), (X1 - X0, Y1 - Y0, .018), m.azul, .003)
caixa((1.58, -1.42, 1.062), (.26, .22, .065), mat('toalha', (188, 196, 200), .95), .02); caixa((1.58, -1.42, 1.118), (.24, .21, .045), mat('toalha2', (60, 92, 128), .95), .018); caixa((1.63, -1.20, 1.10), (.09, .05, .15), m.verde, .01)
caixa((1.62, -1.45, 1.445), (.16, .22, .07), m.madeira, .006); caixa((1.62, -1.45, 1.49), (.15, .20, .02), m.vermelho, .004)
salva()
