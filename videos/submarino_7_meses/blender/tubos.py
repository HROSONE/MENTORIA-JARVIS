"""SALA DOS TUBOS: duas fileiras de tubos verticais fechados, passarela no meio. Simétrico em x. y 0..11."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
limpa(); m = materiais(); tub = mat('tubo', (196, 180, 150), .40); X, Y1, H = 3.0, 11., 4.4
caixa((0, Y1 / 2, -1.03), (6.2, Y1, .06), m.escuro, 0); caixa((0, Y1 / 2, H + .03), (6.2, Y1, .06), m.cinza, 0); caixa((0, Y1 + .03, 1.7), (6.2, .06, 5.6), m.creme, 0)
for s in (-1, 1): caixa((s * 3.03, Y1 / 2, 1.7), (.06, Y1, 5.6), m.creme, 0)
caixa((0, Y1 / 2, -.02), (1.30, Y1, .04), m.chapa, .004)
for k in range(int(Y1 / .25)): caixa((0, .12 + k * .25, .003), (1.24, .012, .006), m.aco, 0)
for i in range(5):
    y = 1.3 + i * 2.15
    for s in (-1, 1):
        roda((s * 1.86, y, 0), [(1.0, -1), (1.0, H)], (0, 0, 1), tub, 56, 'tubo'); [roda((s * 1.86, y, z), [(1.0, .05), (1.035, .04), (1.035, -.04), (1.0, -.05)], (0, 0, 1), m.cinza, 56) for z in (.35, 2.45, 3.9)]
        roda((s * .845, y, 1.35), [(0, .03), (.26, .03), (.30, .015), (.30, -.05)], (-s, 0, 0), m.aco, 36); [parafuso((s * .82, y + math.cos(a) * .27, 1.35 + math.sin(a) * .27), (-s, 0, 0), m.inox, .013) for a in [2 * math.pi * k / 12 for k in range(12)]]; toro((s * .79, y, 1.35), .11, .012, (-s, 0, 0), m.vermelho, 28, 8); cano([(s * .79, y - .11, 1.35), (s * .79, y + .11, 1.35)], .008, m.vermelho, 8); texto(str(2 * i + (1 if s < 0 else 2)), (s * .852, y, 2.02), (0, s * -1, 0), (0, 0, 1), .30, m.tinta, FONTE)
        cano([(s * .74, y + 1.07, -.0), (s * .74, y + 1.07, H)], .04, m.creme, 14); cano([(s * .72, y + 1.0, 0), (s * .72, y + 1.0, H)], .016, m.latao, 10)
for s in (-1, 1): [cano([(s * .62, 0, z), (s * .62, Y1, z)], .017, m.amarelo, 12) for z in (.55, 1.02)]; [cano([(s * .62, .2 + k * 1.075, 0), (s * .62, .2 + k * 1.075, 1.02)], .015, m.amarelo, 10) for k in range(11)]
for k in range(5): luminaria(m, 0, 1.3 + k * 2.15, H - .3, .3, .7); lampverm(m, 0, 2.37 + k * 2.15, 3.0); cano([(0, 2.37 + k * 2.15, 3.05), (0, 2.37 + k * 2.15, H)], .012, m.aco, 8)
caixa((0, Y1 - .02, 1.0), (.86, .06, 2.0), m.azul, .02); canos_teto(m, 0, Y1, [(-.45, .06, m.creme), (.45, .06, m.branco), (.25, .03, m.vermelho)], H - .5, 'y'); salva()
