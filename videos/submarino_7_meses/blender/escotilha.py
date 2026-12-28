"""POÇO DA ESCOTILHA: tubo de 0,46 m de raio e 3,4 m de altura com escada de ferro, base com sala pequena. A tampa e o volante são do Three.js (z=3,4)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
limpa(); m = materiais(); R0, Z0, Z1 = .46, 2.1, 5.5
caixa((0, 0, -.03), (3.2, 3.2, .06), m.linoleo, 0)
n = 48; v, f = [], []  # teto da sala com furo redondo
for i in range(n): a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); k = 1.6 / max(abs(c), abs(s)); v += [(R0 * c, R0 * s, Z0), (k * c, k * s, Z0)]
f = [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(n)]; novo('teto', v, f, m.creme)
for s in (-1, 1): caixa((s * 1.63, 0, Z0 / 2), (.06, 3.3, Z0), m.creme, 0)
caixa((0, 1.63, Z0 / 2), (3.3, .06, Z0), m.creme, 0); caixa((-1.05, -1.63, Z0 / 2), (1.16, .06, Z0), m.creme, 0); caixa((1.05, -1.63, Z0 / 2), (1.16, .06, Z0), m.creme, 0); caixa((0, -1.63, 2.02), (.94, .06, .16), m.creme, 0)
roda((0, 0, 0), [(R0, Z0 - .001), (R0, Z1), (R0 + .03, Z1), (R0 + .03, Z0)], (0, 0, 1), m.branco, 56, 'tubo'); roda((0, 0, Z0), [(R0 - .002, .05), (R0 - .03, .03), (R0 - .03, -.05), (R0 + .10, -.05), (R0 + .10, .0)], (0, 0, 1), m.aco, 56)
for z in (2.9, 3.7, 4.5): roda((0, 0, z), [(R0, .03), (R0 - .022, .02), (R0 - .022, -.02), (R0, -.03)], (0, 0, 1), m.cinza, 56)
roda((0, 0, Z1), [(R0 - .03, -.06), (R0 - .05, -.02), (R0 - .05, .03), (R0 + .06, .03), (R0 + .06, -.06)], (0, 0, 1), m.aco, 56, 'gola'); [parafuso((math.cos(a) * (R0 - .005), math.sin(a) * (R0 - .005), Z1 + .03), (0, 0, 1), m.inox, .014) for a in [2 * math.pi * k / 16 for k in range(16)]]
for s in (-1, 1): cano([(s * .20, .30, .0), (s * .20, .30, Z1 - .15)], .017, m.aco, 12); [cano([(s * .20, .30, z), (s * .20, math.sqrt(R0 ** 2 - .04), z)], .010, m.aco, 8) for z in (2.5, 3.3, 4.1, 4.9)]
k = .28
while k < Z1 - .2: cano([(-.20, .30, k), (.20, .30, k)], .013, m.aco, 10); k += .28
for a, r, q in ((2.3, .018, m.vermelho), (2.5, .012, m.latao), (.9, .022, m.azul)): cano([(math.cos(a) * (R0 - .03), math.sin(a) * (R0 - .03), Z0), (math.cos(a) * (R0 - .03), math.sin(a) * (R0 - .03), Z1 - .1)], r, q, 10)
lampverm(m, .80, .60, Z0 - .06); luminaria(m, -1.0, .2, Z0 - .04, .2, .62); caixa((-.40, -.12, 3.3), (.03, .10, .16), m.luzverm, .008, nome='lampada'); canos_teto(m, -1.55, 1.55, [(1.35, .045, m.creme), (1.20, .022, m.latao)], Z0 - .02)
ceu = mat('ceu', (205, 224, 240), .5, 0, 14.); caixa((0, 0, Z1 + 1.2), (1.6, 1.6, .02), ceu, 0, nome='ceu')
caixa((1.35, 1.0, .9), (.45, .9, 1.8), m.verde, .012); valvula((1.10, 1.0, 1.2), (-1, 0, 0), .10, m.vermelho, m.aco)
salva()
