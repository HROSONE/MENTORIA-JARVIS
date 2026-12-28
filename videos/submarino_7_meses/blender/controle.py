"""SALA DE CONTROLE: consoles nas duas paredes, dois lugares de direção na frente (y alto), periscópio no meio. x -1,9..1,9, y 0..4,6."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
limpa(); m = materiais(); R = random.Random(5); X0, X1, Y0, Y1, H = -1.9, 1.9, 0., 4.6, 2.22
caixa_sala(m, X0, X1, Y0, Y1, H, parede=m.creme); cavernas(m, X0, X1, Y0, Y1, H, eixo='y'); canos_teto(m, Y0, Y1, [(-1.70, .05, m.creme), (-1.55, .022, m.latao), (-1.44, .018, m.vermelho), (1.70, .05, m.branco), (1.54, .026, m.azul), (.62, .03, m.creme)], H - .11, 'y')
for x in (-.85, .95):
    for y in (1.1, 3.0): luminaria(m, x, y, H - .115, .2, .62)
for y in (.55, 2.35, 4.0): lampverm(m, .28, y, H - .13)
def console(s, y, larg, telas=2):
    """armário de painel com mesa inclinada; s = lado"""
    x = s * 1.60; caixa((x, y, .36), (.56, larg - .02, .72), m.verde, .012); caixa((s * 1.74, y, 1.42), (.30, larg - .02, 1.16), m.verde, .012)
    P = lambda u, v: (s * (1.33 + v * .30), y + u, .76 + v * .20); n = novo('mesa', [P(-larg / 2 + .01, 0), P(larg / 2 - .01, 0), P(larg / 2 - .01, 1), P(-larg / 2 + .01, 1), (s * 1.33, y - larg / 2 + .01, .70), (s * 1.33, y + larg / 2 - .01, .70)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0), (4, 5, 1, 0) if s < 0 else (0, 1, 5, 4)], m.verde)
    for i in range(3):
        for j in range(int(larg / .075) - 1):
            p = P(-larg / 2 + .07 + j * .075, .22 + i * .28); q = R.choice([m.preto, m.preto, m.ledverde, m.ledambar, m.vermelho, m.branco]); roda(p, [(0, .016), (.012, .014), (.014, 0)], (s * -.55, 0, .83), q, 10)
    f = s * 1.588
    for t in range(telas): w = larg / telas; yy = y - larg / 2 + (t + .5) * w; caixa((f, yy, 1.42), (.02, w - .10, .36), m.preto, .01); caixa((f - s * .012, yy, 1.42), (.004, w - .16, .30), m.tela, .001); [roda((f, yy - w / 2 + .10 + k * (w - .2) / 3, 1.14), [(0, .02), (.016, .018), (.018, 0)], (-s, 0, 0), m.preto, 14) for k in range(4)]
    for k in range(int(larg / .2)): yy = y - larg / 2 + .12 + k * .2; roda((f, yy, 1.78), [(0, .012), (.055, .012), (.055, .022), (.066, .022), (.066, 0)], (-s, 0, 0), m.preto, 24); roda((f - s * .012, yy, 1.78), [(0, .002), (.054, .002), (.054, 0)], (-s, 0, 0), m.porcelana, 24); caixa((f - s * .016, yy + .012, 1.79), (.003, .034, .006), m.vermelho, 0, rot=None)
for y, l in ((.75, 1.3), (2.1, 1.3), (3.45, 1.3)): console(-1, y, l); console(1, y, l)
def banco(x, y, giro=0.):
    c, s = math.cos(giro), math.sin(giro); T = lambda a, b, z: (x + a * c - b * s, y + a * s + b * c, z); roda((x, y, 0), [(0, .03), (.05, .03), (.20, .012), (.20, 0)], (0, 0, 1), m.aco, 28); cano([(x, y, .02), (x, y, .42)], .035, m.aco, 16)
    caixa(T(0, 0, .46), (.44, .44, .09), m.couro, .035, rot=giro) if False else caixa((x, y, .46), (.44, .44, .09), m.couro, .035); e = .23; b = (-math.sin(giro) * -e, math.cos(giro) * -e); w = (.44, .08) if abs(c) > .7 else (.08, .44); caixa((x + b[0], y + b[1], .80), (w[0], w[1], .46), m.couro, .035); cano([(x + b[0], y + b[1], .44), (x + b[0], y + b[1], .62)], .022, m.aco, 10)
for y in (.75, 2.1, 3.45): banco(-.98, y, math.pi / 2); banco(.98, y, -math.pi / 2)
# direção: painel da frente com dois manches
caixa((0, 4.40, .52), (1.5, .34, 1.04), m.verde, .012); caixa((0, 4.47, 1.45), (1.5, .20, .78), m.verde, .012)
for x in (-.38, .38):
    banco(x, 3.70, 0.); caixa((x, 4.362, 1.45), (.56, .02, .42), m.preto, .01); caixa((x, 4.350, 1.45), (.50, .004, .36), m.tela, .001); cano([(x, 4.22, .95), (x, 4.02, .92)], .022, m.aco, 12); toro((x, 4.02, .92), .10, .013, (0, -1, .15), m.preto, 28, 8); cano([(x - .10, 4.02, .92), (x + .10, 4.02, .92)], .010, m.preto, 8)
# periscópio com poço, corrimão e mesa de carta
roda((0, 1.55, 0), [(.24, 0), (.24, .02), (.12, .03), (.105, .06), (.105, H)], (0, 0, 1), m.inox, 40); roda((0, 1.55, 1.42), [(.10, -.17), (.155, -.15), (.155, .15), (.10, .17)], (0, 0, 1), m.escuro, 32)
for s in (-1, 1): cano([(s * .15, 1.55, 1.38), (s * .36, 1.55, 1.38)], .014, m.aco, 12); cano([(s * .27, 1.55, 1.38), (s * .37, 1.55, 1.38)], .020, m.preto, 12)
caixa((0, 1.36, 1.47), (.13, .10, .09), m.preto, .02); [roda((x, 1.305, 1.47), [(.012, .03), (.026, .03), (.022, 0)], (0, -1, 0), m.preto, 18) for x in (-.033, .033)]
caixa((0, 2.55, .45), (.72, .62, .86), m.cinza, .012); caixa((0, 2.55, .90), (.78, .68, .03), m.madeira, .01); caixa((0, 2.55, .919), (.58, .46, .004), m.escuro, .001)
# parede de trás com porta
caixa((0, .02, 1.0), (.78, .05, 2.0), m.azul, .02); roda((0, .05, 1.35), [(.09, .02), (.13, .02), (.13, 0)], (0, 1, 0), m.aco, 28); cano([(.30, .05, 1.0), (.30, .10, 1.0), (.22, .10, 1.0)], .011, m.aco, 10, .02)
salva()
