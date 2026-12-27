"""CAMARIM DO COMANDANTE + trecho de corredor com a porta. Sala x -1,2..1,2, y 0..2,3. Porta em y=0 (folha no Three.js); corredor de y -3,2 a 0."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
limpa(); m = materiais(); R = random.Random(8); H = 2.15; mad = mat('mogno', (112, 66, 40), .38); caixa_sala(m, -1.2, 1.2, 0, 2.3, H, piso=mat('carpete', (44, 58, 84), .95), parede=m.creme, fecha='EFT', teto=m.branco)
for s in (-1, 1): caixa((s * .83, -.03, H / 2), (.80, .08, H), m.creme, .006); caixa((s * .40, -.03, 1.0), (.05, .13, 2.0), m.aco, .008); caixa((s * .60, -1.7, H / 2), (.06, 3.2, H), m.creme, 0); [caixa((s * .565, -.55 - k * .75, 1.05), (.02, .70, 1.95), m.azul if (k + (s > 0)) % 3 == 0 else m.branco, .012) for k in range(4)]
caixa((0, -.03, 2.08), (.86, .08, .15), m.creme, .006); caixa((0, -1.7, H + .03), (1.3, 3.3, .06), m.cinza, 0); caixa((0, -1.7, -.03), (1.3, 3.3, .06), m.linoleo, 0); canos_teto(m, -3.2, 0, [(-.42, .04, m.creme), (-.30, .02, m.vermelho), (.40, .035, m.branco), (.28, .02, m.latao)], H - .01, 'y')
luminaria(m, 0, -2.3, H - .04, .18, .6)
for x in (-1.19, 1.19): caixa((x, 1.15, .52), (.02, 2.28, 1.0), mad, .004); caixa((x, 1.15, 1.04), (.036, 2.28, .04), mad, .008)
caixa((0, 2.29, .52), (2.36, .02, 1.0), mad, .004); caixa((0, 2.285, 1.04), (2.36, .036, .04), mad, .008)
# escrivaninha com gavetas de verdade (a da direita, de cima, é do Three.js)
caixa((0, 1.30, .745), (1.30, .62, .035), mad, .008); caixa((0, 1.02, .55), (1.24, .02, .36), mad, .004)
for s in (-1, 1): caixa((s * .60, 1.30, .37), (.03, .56, .72), mad, .004); caixa((s * .27, 1.30, .37), (.03, .56, .72), mad, .004); caixa((s * .435, 1.30, .05), (.32, .56, .03), mad, 0)
for s in (-1, 1):
    for k, z in enumerate((.20, .40, .61)):
        if s > 0 and k == 2: continue
        caixa((s * .435, 1.575, z), (.29, .02, .18), mad, .005); cano([(s * .435 - .05, 1.585, z), (s * .435 - .05, 1.605, z), (s * .435 + .05, 1.605, z), (s * .435 + .05, 1.585, z)], .005, m.latao, 8, .01)
# luminária de mesa (cúpula verde), livros, cadeira, foto de barco
roda((-.42, 1.22, .763), [(0, .02), (.07, .018), (.08, 0)], (0, 0, 1), m.latao, 28); cano([(-.42, 1.22, .77), (-.42, 1.22, 1.06), (-.42, 1.30, 1.12)], .008, m.latao, 10, .05); cano([(-.55, 1.31, 1.10), (-.29, 1.31, 1.10)], .058, mat('cupula', (28, 86, 58), .25), 20); cano([(-.53, 1.31, 1.052), (-.31, 1.31, 1.052)], .016, m.luzq, 10)
[caixa((-1.08, .55 + k * .045, 1.45 + R.uniform(-.01, .01)), (.16, .036, R.uniform(.20, .26)), R.choice([m.vermelho, m.azul, m.verde, mad, m.latao]), .004) for k in range(14)]; caixa((-1.08, .85, 1.315), (.20, .72, .02), mad, .004)
for s in (-1, 1): caixa((s * .24, 1.98, .24), (.04, .04, .46), mad, .006); caixa((s * .24, 2.16, .52), (.04, .04, 1.02), mad, .006)
caixa((0, 1.98, .48), (.54, .50, .08), m.couro, .03); caixa((0, 2.17, .84), (.50, .07, .46), m.couro, .03)
caixa((.55, 2.27, 1.50), (.52, .02, .36), mad, .006); caixa((.55, 2.258, 1.50), (.46, .004, .30), mat('quadro', (96, 132, 156), .6), 0); relogio(m, (-.45, 2.285, 1.60), (0, -1, 0), .12)
caixa((1.02, 1.6, .62), (.34, .9, 1.2), mad, .008); caixa((1.02, 1.6, 1.23), (.36, .94, .03), mad, .006); luminaria(m, 0, 1.0, H - .02, .5, .16)
salva()
