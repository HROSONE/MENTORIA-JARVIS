"""QUARTO DE NOVE CAMAS: três beliches de três andares em U, corredor de 0,74 m no meio. blender -b --python quarto9.py -- quarto9.blend
Entrada em y=0. Esquerda e direita: camas ao longo de y (0,42 a 2,40). Fundo: atravessada (y 2,46 a 3,10). A cama do protagonista é a do MEIO da ESQUERDA (sem cortina aqui: a dele se mexe no Three.js)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pecas import *
limpa(); R = random.Random(11); FONTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../biblioteca3d/fontes/BarlowCondensed-Bold.ttf')
creme, branco, cinza, escuro = mat('creme', (222, 217, 200), .42), mat('branco', (226, 225, 216), .38), mat('cinza', (120, 126, 128), .45), mat('escuro', (38, 41, 44), .5)
aco, latao, verm, azul, preto = mat('aco', (150, 152, 152), .33, .9), mat('latao', (176, 138, 74), .34, .9), mat('vermelho', (168, 26, 20), .38), mat('azul', (52, 84, 122), .45), mat('borracha', (24, 24, 25), .7)
luz, vermL, chao, tinta = mat('luz', (255, 236, 206), .4, 0, 9.), mat('luzverm', (255, 34, 18), .4, 0, 7.), mat('linoleo', (92, 100, 104), .5), mat('tinta', (28, 34, 44), .6)
leito, lencol, madeira = mat('luzcama', (255, 206, 140), .4, 0, 16.), mat('lencol', (212, 214, 214), .9), mat('madeira', (150, 112, 74), .5)
manta = [mat('manta_azul', (44, 66, 104), .95), mat('manta_verde', (72, 96, 84), .95), mat('manta_cinza', (112, 114, 116), .95)]; cort = mat('cortina', (40, 62, 100), .92)
AND = [.20, .82, 1.44]; LARG, COMP = .64, 1.96
caixa((0, 1.6, -.03), (2.6, 3.5, .06), chao, 0); caixa((0, 1.6, 2.27), (2.6, 3.5, .06), creme, 0)
for s in (-1, 1): caixa((s * 1.06, 1.6, 1.1), (.06, 3.5, 2.3), creme, 0)
caixa((0, 3.17, 1.1), (2.6, .06, 2.3), creme, 0)
for s in (-1, 1): caixa((s * .72, .02, 1.1), (.72, .08, 2.3), creme, .01)
caixa((0, .02, 2.13), (.74, .08, .26), creme, .01)
def tecido(P, m, onda=.0, n=(10, 26), nome='pano'):
    """pano retangular P(u,v)->xyz com dobras suaves"""
    v = [P(i / n[0], j / n[1]) for j in range(n[1] + 1) for i in range(n[0] + 1)]; w = n[0] + 1; f = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(n[1]) for i in range(n[0])]; o = novo(nome, v, f, m, True); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .004; return o
def beliche(org, U, Vv, k0, aberta=None):
    """org = canto da cabeceira; U = comprimento; Vv = para fora (corredor). Tudo é montado nesse par de eixos."""
    org, U, Vv = Vector(org), Vector(U), Vector(Vv); Z = Vector((0, 0, 1)); T = lambda u, v, z: org + U * u + Vv * v + Z * z
    def cx(u, v, z, tu, tv, tz, m, b=.008, nome='cx'): p = T(u, v, z); t = U * tu + Vv * tv; return caixa(p, (abs(t.x), abs(t.y), tz), m, b, nome=nome)
    for u in (0, COMP): cx(u, LARG / 2, 1.08, .035, LARG, 2.16, creme, .008)
    cx(COMP / 2, .012, 1.08, COMP, .024, 2.16, creme, 0)
    for a, z in enumerate(AND):
        k = k0 + a; cx(COMP / 2, LARG / 2, z, COMP - .04, LARG, .04, cinza, .008); cx(COMP / 2, LARG - .012, z + .05, COMP - .04, .024, .14, creme, .01); cx(COMP / 2, LARG / 2 - .01, z + .075, COMP - .07, LARG - .06, .10, lencol, .03, 'colchao')
        rng = random.Random(40 + k); m = manta[k % 3]; f1, f2 = rng.uniform(0, 6), rng.uniform(0, 6)
        if aberta != a:
            tecido(lambda u, v: T(.52 + v * 1.38, .035 + u * (LARG - .075), z + .146 + .009 * math.sin(v * 9 + f1) * math.sin(u * 5 + f2) + .006 * math.sin(v * 31 + u * 9) + .018 * (1 - v) * math.exp(-((v) * 12) ** 2)), m)
            p = cx(.25, LARG / 2 - .01, z + .165, .30, .44, .10, lencol, .045, 'fronha')
        cx(COMP - .15, .10, z + .43, .24, .16, .012, madeira, .004); [cx(COMP - .20 + j * .034, .09, z + .50, rng.uniform(.018, .03), .11, rng.uniform(.11, .15), R.choice([verm, azul, branco, manta[1], latao]), .003) for j in range(4)]
        cx(.20, .06, z + .47, .15, .06, .045, branco, .012); cx(.20, .062, z + .443, .12, .045, .010, leito, .003, 'lampcama')
        cx(COMP / 2, LARG - .02, z + .565, COMP - .04, .018, .022, aco, .003)
        # cortina: aberta (franzida num canto) ou fechada
        fe = aberta != a and rng.random() < .62
        if not fe: cano([T(.34, LARG + .012, z + .15), T(.34, LARG + .012, z + .20), T(1.20, LARG + .012, z + .20), T(1.20, LARG + .012, z + .15)], .009, aco, 10, .03)
        if aberta != a:
            L = (COMP - .10) if fe else .34; n = 42 if fe else 12; amp = .014 if fe else .026
            tecido(lambda u, v: T(.05 + u * L, LARG + .012 + amp * math.sin(u * L * (52 if fe else 150) + f1) * (.55 + .45 * v) + .004 * math.sin(v * 7 + u * 5), z + .555 - v * .50), cort, n=(n * 4, 6), nome='cortina')
    for q in (.42, .74, 1.06, 1.38, 1.70): cano([T(COMP + .03, LARG - .16, q), T(COMP + .055, LARG - .16, q), T(COMP + .055, LARG - .02, q), T(COMP + .03, LARG - .02, q)], .008, aco, 8, .015) if Vv.y == 0 else None
beliche((-1.02, .42, 0), (0, 1, 0), (1, 0, 0), 0, aberta=1); beliche((1.02, .42, 0), (0, 1, 0), (-1, 0, 0), 3); beliche((-.98, 3.13, 0), (1, 0, 0), (0, -1, 0), 6)
# teto: luminária fraca, lâmpada vermelha de noite, canos e saída de ar
caixa((0, 1.35, 2.215), (.20, .62, .05), branco, .012); caixa((0, 1.35, 2.185), (.15, .56, .02), luz, .008, nome='lampada')
roda((0, 2.25, 2.17), [(.05, .06), (.05, .03), (.038, .02), (.036, -.03), (.022, -.05), (0, -.055)], (0, 0, 1), vermL, 18)
for x, r, m in ((-.26, .034, creme), (-.17, .02, latao), (.24, .028, branco)): cano([(x, .06, 2.18), (x, 2.42, 2.18), (x, 2.42, 2.24)], r, m, 14); [caixa((x, y, 2.18), (r * 2 + .012, .02, r * 2 + .012), aco, .005) for y in (.5, 1.5, 2.3)]
# frente das camas de baixo: gavetas; gancho com roupa; placa
for s in (-1, 1): [caixa((s * .385, .42 + .33 + k * .65, .085), (.02, .60, .13), creme, .006) for k in range(3)]; [caixa((s * .372, .75 + k * .65, .10), (.012, .10, .014), aco, .003) for k in range(3)]
caixa((0, .066, 2.12), (.40, .010, .11), azul, .004); texto('HRYZ ANIMATION', (0, .072, 2.137), (-1, 0, 0), (0, 0, 1), .045, branco, FONTE); texto('ALOJAMENTO 4  ·  9 LEITOS', (0, .072, 2.093), (-1, 0, 0), (0, 0, 1), .024, branco, FONTE)
sai = sys.argv[sys.argv.index('--') + 1]; print('OBJETOS', len(D.objects)); bpy.ops.wm.save_as_mainfile(filepath=sai)
