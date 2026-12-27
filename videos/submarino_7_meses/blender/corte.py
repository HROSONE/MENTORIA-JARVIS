"""SUBMARINO EM CORTE (casa de bonecas): 12 salas em três andares, abertas para -y. Proa em +x, raio 5,2, cilindro x -21..20. Cada sala tem a sua lâmpada; o botão de cada uma é do Three.js (SALAS em js/corte.js)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import bmesh
limpa(); m = materiais(); R = random.Random(12); RR, Y = 5.2, 3.3; ZT, ZM, ZB = 1.25, -1.05, -3.35; H = 2.3
casco, borda, lastro = mat('casco', (40, 44, 48), .6), mat('borda', (196, 44, 34), .5), mat('lastro', (58, 66, 72), .6)
def rx(x): return RR * (max(0, 1 - ((x - 20) / 11.) ** 2.2) ** (1 / 2.05)) if x > 20 else (RR * (1 - .86 * ((-21 - x) / 17.) ** 1.6) if x < -21 else RR)
xs = [-38 + k * .7 for k in range(25)] + [-21 + k * 1.025 for k in range(1, 41)] + [20 + 11 * math.sin(k / 22 * math.pi / 2) for k in range(1, 23)]; NA = 40
def casca(d, mt, inv=False):
    v = [(x, max(0, rx(x) - d) * math.sin(math.pi * k / NA), max(0, rx(x) - d) * math.cos(math.pi * k / NA)) for x in xs for k in range(NA + 1)]; w = NA + 1; f = [(i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k) for i in range(len(xs) - 1) for k in range(NA)]; novo('casca', v, [q[::-1] for q in f] if inv else f, mt, True)
casca(0, casco, True); casca(.26, lastro)
v, f = [], []  # borda do corte, vermelha como em desenho técnico
for x in xs: r = rx(x); [v.extend([(x, 0, s * r), (x, 0, s * max(0, r - .27))]) for s in (1, -1)]
for i in range(len(xs) - 1): a, b = 4 * i, 4 * (i + 1); f += [(a, a + 1, b + 1, b), (a + 2, b + 2, b + 3, a + 3)]
novo('borda', v, f, borda)
# vela e lemes (meio cortados)
caixa((14, .8, RR + 1.5), (6.4, 1.5, 3.4), casco, .35, 4); caixa((14, .0, RR + 1.5), (6.5, .06, 3.5), borda, .3, 4); caixa((14, -.02, RR + 1.5), (6.1, .06, 3.1), lastro, .25, 4); [cano([(x, .7, RR + 3), (x, .7, RR + h)], .12, m.escuro, 12) for x, h in ((15.5, 5.0), (14.6, 4.2), (13.8, 5.4))]
caixa((-33.5, .1, 3.0), (3.0, .3, 5.2), casco, .1); caixa((-33.5, .1, -3.0), (3.0, .3, 4.8), casco, .1); caixa((-33.5, 2.2, 0), (2.8, 4.2, .3), casco, .1); roda((-38.4, 0, 0), [(1.5, -1.4), (1.6, 1.2), (1.4, 1.2), (1.35, -1.4), (1.5, -1.4)], (1, 0, 0), m.escuro, 40); [caixa((-38.3, math.cos(a) * .85, math.sin(a) * .85), (.5, .12 + abs(math.cos(a)) * .9, .12 + abs(math.sin(a)) * .9), m.latao, .03) for a in (0, .8, 1.57, 2.36, 3.14, 4.7)]
FEITAS = set()
def meia(o):   # tira a metade da frente (y < 0) dos anéis
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=True); b.to_mesh(o.data); b.free()
def sala(x0, x1, z, h=H, parede=None, luz=None, piso=None, lamp=2, cost=True):
    p = parede or m.creme; cx, l = (x0 + x1) / 2, x1 - x0
    caixa((cx, Y / 2 + .02, z - .05), (l, Y, .10), piso or m.linoleo, 0); caixa((cx, Y / 2 + .02, z + h - .06), (l, Y, .06), m.cinza, 0); caixa((cx, Y, z + h / 2), (l, .06, h), p, 0)
    for x in (x0, x1):   # cada pedaço de parede uma vez só (parede dupla no mesmo lugar sai preta)
        for q in range(round(h / H)):
            k = (round(x, 2), round(z + q * H, 2))
            if k in FEITAS: continue
            FEITAS.add(k); caixa((x, Y / 2 + .02, z + (q + .5) * H), (.09, Y, H), p, 0)
    caixa((cx, .015, z - .06), (l + .09, .05, .13), borda, 0); [caixa((x, .015, z + h / 2), (.12, .05, h), borda, 0) for x in (x0, x1)]
    for k in range(lamp): x = x0 + (k + .5) * l / lamp; caixa((x, 1.5, z + h - .13), (1.0, .26, .07), m.branco, .01); caixa((x, 1.5, z + h - .175), (.92, .20, .02), luz or m.luz, .006, nome='lampada')
    for y, r, q in ((2.9, .06, m.creme), (2.7, .035, m.latao), (.6, .05, m.branco)): cano([(x0, y, z + h - .22), (x1, y, z + h - .22)], r, q, 10)
def porta(x, z): caixa((x, Y - .05, z + .95), (.78, .05, 1.9), m.azul, .05)
def armario(x, z, l, hh=1.8, q=None, d=.5): caixa((x, Y - d / 2 - .03, z + hh / 2), (l - .03, d, hh), q or m.verde, .02); caixa((x + l * .3, Y - d - .04, z + hh * .55), (.03, .03, .16), m.aco, .005)
def painel(x, z, l): armario(x, z, l, 1.95, m.verde, .45); caixa((x, Y - .52, z + 1.45), (l * .6, .03, .42), m.tela, .01); [roda((x - l * .36 + k * l * .12, Y - .50, z + .98 + .14 * j), [(0, .03), (.028, .03), (.03, 0)], (0, -1, 0), R.choice([m.ledverde, m.ledambar, m.preto, m.vermelho]), 8) for k in range(7) for j in range(2)]
def banco(x, y, z): cano([(x, y, z), (x, y, z + .42)], .04, m.aco, 10); caixa((x, y, z + .46), (.42, .42, .09), m.couro, .03); caixa((x, y - .20, z + .76), (.42, .07, .46), m.couro, .03)
# TOPO
sala(13, 20, ZT, luz=m.luz); [painel(13.9 + k * 1.3, ZT, 1.25) for k in range(5)]; [banco(14.2 + k * 1.75, 2.1, ZT) for k in range(4)]; roda((16.6, 1.0, ZT), [(.28, 0), (.13, .04), (.13, H - .1)], (0, 0, 1), m.inox, 24); caixa((16.6, .92, ZT + 1.42), (.34, .34, .30), m.escuro, .05); lampverm(m, 17.6, 1.2, ZT + H - .2)
sala(7.5, 13, ZT); caixa((10.2, Y - .06, ZT + .55), (5.3, .04, 1.05), m.madeira, 0)
for x in (8.9, 11.6): caixa((x, 1.9, ZT + .73), (1.9, .75, .05), m.branco, .01); cano([(x, 1.9, ZT), (x, 1.9, ZT + .72)], .05, m.aco, 12); [caixa((x, 1.9 + s * .62, ZT + .44), (1.9, .32, .09), m.couro, .03) for s in (-1, 1)]; [cano([(x + a, 1.9 + s * .62, ZT), (x + a, 1.9 + s * .62, ZT + .42)], .03, m.aco, 8) for a in (-.7, .7) for s in (-1, 1)]
sala(2, 7.5, ZT, luz=m.luzq, piso=mat('ladrilho', (138, 66, 48), .45)); caixa((4.6, Y - .36, ZT + .45), (4.4, .62, .90), m.inox, .02); caixa((3.0, Y - .36, ZT + 1.0), (1.0, .64, 1.95), m.inox, .02); brasa = mat('brasa', (255, 128, 44), .5, 0, 9.); caixa((3.0, Y - .69, ZT + 1.05), (.70, .02, .36), brasa, .01); caixa((5.4, Y - .4, ZT + 1.85), (1.4, .6, .3), m.inox, .02)
for x, r, h in ((4.6, .19, .30), (5.2, .15, .24), (5.9, .21, .34)): roda((x, Y - .4, ZT + .91), [(0, 0), (r, 0), (r, h), (r - .02, h), (r - .02, .02), (0, .02)], (0, 0, 1), m.inox, 24)
[roda((4.2 + k * .28, Y - .12, ZT + 1.55), [(0, .16), (.08, .16), (.08, 0)], (0, 0, 1), R.choice([m.vermelho, m.amarelo, m.verde, m.porcelana]), 14) for k in range(10)]; caixa((5.4, Y - .14, ZT + 1.53), (3.2, .22, .03), m.inox, .005)
# MEIO
sala(13, 20, ZM, lamp=1, luz=m.luzq)
for x in (14.15, 16.5, 18.85):
    for a in range(3): z = ZM + .30 + a * .66; caixa((x, Y - .50, z), (2.05, .80, .06), m.cinza, .01); caixa((x, Y - .50, z + .08), (1.98, .74, .11), m.porcelana, .04); caixa((x + .3, Y - .50, z + .15), (1.35, .76, .05), R.choice([m.azul, m.verde, m.couro]), .02); caixa((x - .78, Y - .5, z + .17), (.34, .5, .10), m.porcelana, .04)
    for s in (-1, 1): caixa((x + s * 1.05, Y - .5, ZM + 1.05), (.05, .84, 2.1), m.creme, .01)
    for a in range(3): caixa((x + (.62 if a % 2 else -.62), Y - .92, ZM + .62 + a * .66), (.70, .04, .56), mat('cortina', (40, 62, 100), .92), .015)
sala(7.5, 13, ZM, parede=m.branco); caixa((10.2, 1.7, ZM + .72), (1.95, .70, .10), m.porcelana, .04); cano([(10.2, 1.7, ZM), (10.2, 1.7, ZM + .7)], .09, m.inox, 14); roda((10.2, 1.7, ZM + 1.86), [(0, .06), (.34, .02), (.36, -.03), (0, -.03)], (0, 0, 1), m.inox, 28); caixa((10.2, 1.7, ZM + 1.82), (.44, .44, .02), m.luz, .01); [armario(x, ZM, 1.2, 1.9, m.branco) for x in (8.3, 12.2)]; [caixa((x, Y - .56, ZM + 1.5), a, m.vermelho, 0) for x in (8.3,) for a in ((.30, .02, .09), (.09, .02, .30))]
sala(2, 7.5, ZM); caixa((4.75, Y - .45, ZM + .84), (4.6, .75, .07), m.madeira, .01); [caixa((x, Y - .45, ZM + .4), (.08, .7, .8), m.cinza, .01) for x in (2.7, 4.75, 6.8)]; caixa((4.75, Y - .05, ZM + 1.45), (4.4, .03, .85), m.azul, .01); [caixa((2.9 + k * .32, Y - .09, ZM + 1.45 + R.uniform(-.1, .15)), (.05, .03, R.uniform(.22, .5)), R.choice([m.aco, m.latao, m.vermelho]), .01) for k in range(12)]; valvula((6.3, Y - .5, ZM + 1.05), (0, -1, 0), .16, m.vermelho, m.aco); caixa((3.3, Y - .5, ZM + 1.0), (.5, .3, .26), m.verde, .02)
# BAIXO
sala(13, 20, ZB); 
for x in (14.2, 16.5, 18.8):
    for a in range(4): caixa((x, Y - .5, ZB + .06 + a * .52), (2.0, .85, .03), m.aco, .005); [cano([(x + s * 1.0, Y - .5 + t * .4, ZB), (x + s * 1.0, Y - .5 + t * .4, ZB + 1.85)], .02, m.aco, 8) for s in (-1, 1) for t in (-1, 1)]; [roda((x - .88 + k * .16, Y - .82 + j * .17, ZB + .08 + a * .52 + e * .15), [(0, .14), (.068, .14), (.068, 0)], (0, 0, 1), R.choice([m.vermelho, m.amarelo, m.verde, m.porcelana, m.latao]), 12) for k in range(12) for j in range(1) for e in range(2) if a < 3]
sala(7.5, 13, ZB, parede=m.branco); [ (caixa((8.4 + k * 1.05, Y - .05, ZB + 1.0), (.98, .05, 1.95), m.porcelana, .01), caixa((7.9 + k * 1.05, Y - .55, ZB + 1.0), (.05, 1.0, 1.95), m.porcelana, .01), cano([(8.4 + k * 1.05, Y - .1, ZB + 1.0), (8.4 + k * 1.05, Y - .1, ZB + 1.85), (8.4 + k * 1.05, Y - .4, ZB + 1.88)], .02, m.inox, 8, .06)) for k in range(3)]; [ (caixa((11.75 + k * .8, Y - .4, ZB + .5), (.74, .72, 1.0), m.branco, .03), roda((11.75 + k * .8, Y - .77, ZB + .52), [(0, .01), (.22, .01), (.28, .04), (.28, 0)], (0, -1, 0), m.inox, 24)) for k in range(2)]
sala(2, 7.5, ZB); caixa((3.6, 1.9, ZB + .16), (1.6, .7, .16), m.escuro, .03); cano([(4.3, 1.6, ZB + .2), (4.4, 1.6, ZB + 1.1), (4.0, 1.6, ZB + 1.15)], .035, m.aco, 10, .06); cano([(4.3, 2.2, ZB + .2), (4.4, 2.2, ZB + 1.1), (4.0, 2.2, ZB + 1.15)], .035, m.aco, 10, .06); caixa((6.3, 1.9, ZB + .45), (1.3, .36, .08), m.couro, .03); [cano([(6.3 + s * .5, 1.9, ZB), (6.3 + s * .5, 1.9, ZB + .42)], .035, m.aco, 8) for s in (-1, 1)]; cano([(6.0, 1.0, ZB + 1.05), (6.0, 2.8, ZB + 1.05)], .02, m.aco, 10); [roda((6.0, y, ZB + 1.05), [(0, .05), (.22, .05), (.22, -.05), (0, -.05)], (0, 1, 0), m.preto, 24) for y in (1.15, 2.65)]; [cano([(6.0, y, ZB), (6.0, y, ZB + 1.02)], .025, m.aco, 8) for y in (1.4, 2.4)]
# TUBOS: sala inteira
sala(-7, 2, ZB, 3 * H, lamp=3); tub = mat('tubo', (196, 180, 150), .42)
for k in range(4): x = -5.75 + k * 2.15; roda((x, 2.1, ZB), [(.92, 0), (.92, 3 * H - .3)], (0, 0, 1), tub, 36); [roda((x, 2.1, ZB + z), [(.92, .06), (.97, .05), (.97, -.05), (.92, -.06)], (0, 0, 1), m.cinza, 36) for z in (.5, 2.4, 4.4, 6.0)]; roda((x, 1.19, ZB + 3.6), [(0, .03), (.30, .03), (.33, 0)], (0, -1, 0), m.aco, 28); toro((x, 1.12, ZB + 3.6), .13, .018, (0, -1, 0), m.vermelho, 20, 6)
for z in (ZM, ZT): caixa((-2.5, .65, z - .03), (8.8, .7, .05), m.chapa, .005); [cano([(-6.9, .34, z + h), (1.9, .34, z + h)], .02, m.amarelo, 8) for h in (.5, 1.0)]; [cano([(-6.8 + k * 1.09, .34, z), (-6.8 + k * 1.09, .34, z + 1.0)], .016, m.amarelo, 8) for k in range(9)]
# MÁQUINAS: dois andares
sala(-20, -7, ZM, 2 * H, lamp=4, parede=m.creme)
roda((-10.2, 1.9, ZM + 1.35), [(0, -1.9), (.75, -1.9), (.8, -1.8), (1.1, -.9), (1.15, .6), (.8, 1.6), (.35, 1.75), (.35, 2.1), (0, 2.1)], (1, 0, 0), m.verde, 40); roda((-15.0, 1.9, ZM + 1.35), [(0, -2.3), (1.0, -2.3), (1.05, -2.2), (1.05, 1.2), (.7, 1.5), (0, 1.5)], (1, 0, 0), m.azul, 40); cano([(-20, 1.9, ZM + 1.35), (-7.5, 1.9, ZM + 1.35)], .20, m.inox, 24); [roda((x, 1.9, ZM + 1.35), [(1.16 if x > -12 else 1.06, .07), (1.24 if x > -12 else 1.14, .06), (1.24 if x > -12 else 1.14, -.06), (1.16 if x > -12 else 1.06, -.07)], (1, 0, 0), m.cinza, 40) for x in (-9.6, -10.9, -13.9, -15.0, -16.2)]
for x in (-10.2, -15.2): caixa((x, 1.9, ZM + .16), (2.8, 1.5, .32), m.cinza, .03)
cano([(-9.4, 1.9, ZM + 2.4), (-9.4, 1.9, ZM + 3.5), (-7.2, 1.9, ZM + 3.5)], .22, m.creme, 18, .3); cano([(-11.2, 2.4, ZM + 2.2), (-11.2, 2.4, ZM + 3.9), (-19.8, 2.4, ZM + 3.9)], .16, m.vermelho, 16, .3); [cano([(-19.8, y, ZM + z), (-7.2, y, ZM + z)], r, q, 10) for y, z, r, q in ((3.0, 2.9, .08, m.latao), (3.0, 3.2, .06, m.branco), (.5, 4.0, .07, m.azul))]; [painel(-18.6 + k * 1.3, ZM, 1.25) for k in range(2)]
caixa((-13.5, 2.85, ZM + 2.28), (12.6, .8, .05), m.chapa, .005); [cano([(-19.8, 2.46, ZM + 2.28 + h), (-7.2, 2.46, ZM + 2.28 + h)], .02, m.amarelo, 8) for h in (.5, 1.0)]
# AR e ÁGUA
vidro = mat('agua', (70, 170, 214), .12, 0, 1.1); sala(-13, -7, ZB); sala(-20, -13, ZB)
for k in range(3): x = -8.3 - k * 1.5; roda((x, 2.2, ZB + .15), [(0, 0), (.50, 0), (.52, .05), (.52, 1.35), (.42, 1.55), (0, 1.6)], (0, 0, 1), m.branco, 32); roda((x, 2.2, ZB + .6), [(.53, 0), (.54, 0), (.54, .5), (.53, .5)], (0, 0, 1), vidro, 32); cano([(x, 2.2, ZB + 1.7), (x, 2.2, ZB + 2.05)], .06, m.latao, 12)
painel(-12.3, ZB, 1.1); [ (cano([(-19.4, 2.0 + j * .42, ZB + .4 + k * .42), (-15.6, 2.0 + j * .42, ZB + .4 + k * .42)], .15, m.azul if (j + k) % 2 else m.branco, 18), ) for j in range(2) for k in range(4)]; cano([(-15.4, 2.2, ZB + .5), (-14.6, 2.2, ZB + .5), (-14.6, 2.2, ZB + 2.0)], .08, vidro, 14, .1); painel(-13.8, ZB, 1.1)
# proa e popa: tanques com nervuras
for x in (21.5, 23.5, 25.5, 27.3): r = rx(x) - .3; meia_ = roda((x, 0, 0), [(r, .05), (r - .35, .05), (r - .35, -.05), (r, -.05)], (1, 0, 0), m.cinza, 48); meia(meia_)
roda((26.4, .0, 0), [(0, 1.9), (1.0, 1.65), (1.7, .9), (1.9, 0), (1.7, -.9), (0, -1.2)], (1, 0, 0), m.latao, 40)
for x in (-23, -25.5, -28): r = rx(x) - .3; meia_ = roda((x, 0, 0), [(r, .05), (r - .3, .05), (r - .3, -.05), (r, -.05)], (1, 0, 0), m.cinza, 48); meia(meia_)
cano([(-20, .6, .3), (-37.5, .3, .1)], .20, m.inox, 24); salva()
