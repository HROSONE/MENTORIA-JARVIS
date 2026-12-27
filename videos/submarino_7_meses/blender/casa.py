"""CASAS da história (modelo + luz assada): blender -b --python casa.py -- saida.blend sala|mae|portao|banheiro
sala: sala e cozinha da família (x -2,6..2,6, y 0..5). mae: sala da mãe com a poltrona vazia. portao: muro, portão e fachada no fim da tarde. banheiro: o par do chuveiro do submarino.
Luzes: 'sol' = céu e sol pela janela, 'abajur', 'tv'. Folha do portão, chinelo e gente são do Three.js."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
limpa(); m = materiais(); R = random.Random(5); QUAL = sys.argv[sys.argv.index('--') + 2]
par = mat('parede_a', (226, 206, 172), .85); parv = mat('parede_v', (150, 178, 160), .85); parm = mat('parede_m', (214, 176, 150), .85); teto = mat('teto', (236, 232, 222), .9); ripa = mat('tabua', (134, 84, 48), .5); sofa = mat('sofa', (60, 98, 122), .92); sofam = mat('sofam', (150, 84, 66), .92); polt = mat('poltrona', (110, 116, 62), .92); tapete = mat('tapete', (170, 70, 58), .95); folha = mat('folha', (62, 118, 52), .8); barro = mat('barro', (168, 88, 56), .85); papelp = mat('foto', (196, 184, 160), .6); linho = mat('linho', (222, 214, 198), .9)
sol, abaj, tv = mat('sol', (255, 226, 178), .5, 0, 22.), mat('abajur', (255, 190, 116), .6, 0, 13.), mat('tv', (150, 196, 255), .4, 0, 5.)
def almofada(c, t, mt, r=.08): return caixa(c, t, mt, min(r, min(t) * .45), 4)
def sofa_(x, y, l, mt, ang=0):
    L = [caixa((0, 0, .20), (l, .82, .22), mt, .05, 3), caixa((0, .33, .56), (l, .22, .62), mt, .09, 4)] + [almofada((s * (l / 2 - .09), -.02, .42), (.20, .84, .48), mt, .09) for s in (-1, 1)]
    n = max(1, round((l - .4) / .62)); w = (l - .40) / n; L += [almofada((-l / 2 + .2 + (k + .5) * w, -.07, .38), (w - .015, .62, .17), mt, .06) for k in range(n)] + [almofada((-l / 2 + .2 + (k + .5) * w, .18, .66), (w - .02, .17, .44), mt, .07) for k in range(n)]
    L += [cano([(sx * (l / 2 - .1), sy * .32, 0), (sx * (l / 2 - .1), sy * .32, .12)], .025, ripa, 10) for sx in (-1, 1) for sy in (-1, 1)]; return poe(L, x, y, ang)
def poe(L, x, y, ang=0):
    from mathutils import Matrix
    C.view_layer.update()   # sem isto a posição de cada peça ainda vale zero e o sofá desaba
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(ang, 4, 'Z')
    for o in L: o.matrix_world = M @ o.matrix_world
    return L
def janela(x, z, l, h, y, cort=True):
    caixa((x, y - .02, z), (l, .02, h), sol, 0); [caixa((x + a, y - .05, z), (.06, .07, h + .06), teto, .01) for a in (-l / 2, 0, l / 2)]; [caixa((x, y - .05, z + a), (l + .1, .07, .06), teto, .01) for a in (-h / 2, h / 2)]
    if cort:
        cano([(x - l * .78, y - .13, z + h / 2 + .16), (x + l * .78, y - .13, z + h / 2 + .16)], .014, ripa, 10)
        for s in (-1, 1): pano(x + s * l * .60, y - .13, z - h / 2 - .25, z + h / 2 + .15, .46, linho)
def pano(x, y, z0, z1, l, mt, n=46):
    v = [(x - l / 2 + l * k / n, y + .035 * math.sin(k / n * 2 * math.pi * 5) * (1.1 - .3 * j), z0 + (z1 - z0) * j) for j in (0, 1) for k in range(n + 1)]; novo('pano', v + [(a, b + .004, c) for a, b, c in v], [(k, k + 1, n + 2 + k, n + 1 + k) for k in range(n)] + [(2 * (n + 1) + n + 1 + k, 2 * (n + 1) + n + 2 + k, 2 * (n + 1) + k + 1, 2 * (n + 1) + k) for k in range(n)], mt, True)
def planta(x, y, h, z=0, n=16):
    roda((x, y, z), [(0, 0), (.10, 0), (.14, .22), (.15, .22), (.15, .25), (.12, .25), (.12, .20), (0, .20)], (0, 0, 1), barro, 24)
    for k in range(n):
        a = k * 2.4; r = h * R.uniform(.25, .5); t = Vector((x + math.cos(a) * r, y + math.sin(a) * r, z + .25 + h * R.uniform(.5, 1))); b = Vector((x, y, z + .2)); d = Vector((-math.sin(a), math.cos(a), 0)) * .055; c = b.lerp(t, .55) + Vector((0, 0, .12)); novo('folha', [tuple(b), tuple(c + d), tuple(t), tuple(c - d)], [(0, 1, 2, 3), (3, 2, 1, 0)], folha, True)
def quadro(x, y, z, l, h, n=(0, -1, 0), mt=None):
    if n[1]: caixa((x, y - .012, z), (l, .025, h), ripa, .004); caixa((x, y - .027, z), (l - .05, .006, h - .05), mt or papelp, 0)
    else: caixa((x + n[0] * .012, y, z), (.025, l, h), ripa, .004); caixa((x + n[0] * .027, y, z), (.006, l - .05, h - .05), mt or papelp, 0)
def abajur(x, y, z, a=False):
    roda((x, y, z), [(0, 0), (.10, 0), (.10, .02), (.03, .05), (.045, .14), (.02, .24), (0, .24)], (0, 0, 1), m.latao, 24); roda((x, y, z + .24), [(.15, 0), (.10, .20)], (0, 0, 1), abaj, 32); roda((x, y, z + .24), [(.155, 0), (.15, 0), (.10, .20), (.105, .20)], (0, 0, 1), linho, 32)
def sala_(X, P, H, p1, p2, piso):
    caixa((0, P / 2, -.03), (2 * X, P, .06), piso, 0); caixa((0, P / 2, H + .03), (2 * X, P, .06), teto, 0); caixa((0, P + .03, H / 2), (2 * X, .06, H), p1, 0); [caixa((s * (X + .03), P / 2, H / 2), (.06, P, H), p2, 0) for s in (-1, 1)]; caixa((0, -.03, H / 2), (2 * X, .06, H), p2, 0); caixa((0, P - .012, .05), (2 * X, .024, .10), teto, .004); [caixa((s * (X - .012), P / 2, .05), (.024, P, .10), teto, .004) for s in (-1, 1)]
    if piso is ripa: [caixa((-X + .07 + k * .14, P / 2, .002), (.134, P, .006), ripa, .002) for k in range(int(2 * X / .14))]
def rack_tv(x, y):
    caixa((x, y, .25), (1.7, .42, .40), ripa, .015); [caixa((x + a, y - .215, .25), (.52, .012, .30), mat('rackp', (92, 56, 32), .5), .006) for a in (-.55, 0, .55)]; caixa((x, y + .05, .88), (1.16, .05, .68), m.preto, .01); caixa((x, y + .02, .89), (1.10, .012, .62), tv, 0); caixa((x, y + .05, .48), (.34, .2, .03), m.preto, .01)
if QUAL == 'sala':
    X, P, H = 2.6, 5.0, 2.65; sala_(X, P, H, parv, par, ripa); janela(1.45, 1.55, 1.35, 1.15, P)
    # sofá olha para a TV (parede esquerda do quadro); cozinha no fundo à direita
    caixa((-.7, 2.35, .006), (2.3, 1.6, .012), tapete, .004); sofa_(-.7, 3.25, 2.0, sofa); rack_tv(-.7, .50); caixa((-.7, 2.2, .34), (.95, .5, .04), ripa, .01); [cano([(-.7 + a * .4, 2.2 + b * .18, 0), (-.7 + a * .4, 2.2 + b * .18, .33)], .02, ripa, 8) for a in (-1, 1) for b in (-1, 1)]
    abajur(-2.15, 3.3, .55); caixa((-2.15, 3.3, .53), (.42, .42, .03), ripa, .01); [cano([(-2.15 + a * .17, 3.3 + b * .17, 0), (-2.15 + a * .17, 3.3 + b * .17, .52)], .015, ripa, 8) for a in (-1, 1) for b in (-1, 1)]
    quadro(-1.1, P, 1.65, .52, .40); quadro(-.45, P, 1.72, .34, .44, mt=m.verde); quadro(-1.75, P, 1.60, .32, .40); planta(-2.25, 4.55, .8); planta(2.2, .5, .7)
    # cozinha: mesa posta e bancada embaixo da janela
    caixa((1.45, P - .31, .44), (2.0, .58, .88), linho, .01); caixa((1.45, P - .32, .90), (2.06, .62, .04), m.escuro, .008); [caixa((.72 + k * .49, P - .605, .45), (.46, .015, .74), parv, .006) for k in range(4)]; [caixa((.72 + k * .49, P - .62, .68), (.12, .012, .015), m.aco, .003) for k in range(4)]
    roda((1.75, 2.9, .72), [(0, .03), (.56, .03), (.57, .01), (.56, 0)], (0, 0, 1), ripa, 44); roda((1.75, 2.9, 0), [(.26, 0), (.24, .03), (.05, .06), (.05, .72)], (0, 0, 1), ripa, 24)
    for a in (.5, 2.2, 3.9, 5.4): cx, cy = 1.75 + .62 * math.cos(a), 2.9 + .62 * math.sin(a); poe([almofada((0, 0, .45), (.40, .40, .05), sofam, .02), caixa((0, .19, .72), (.38, .03, .42), ripa, .012)] + [cano([(u * .17, w * .17, 0), (u * .17, w * .17, .44)], .016, ripa, 8) for u in (-1, 1) for w in (-1, 1)], cx, cy, a - math.pi / 2)
    roda((1.75, 2.9, .75), [(0, .01), (.10, .01), (.15, .07), (.155, .07), (.11, 0), (0, 0)], (0, 0, 1), m.porcelana, 32); [roda((1.75 + .06 * math.cos(k * 2.1), 2.9 + .06 * math.sin(k * 2.1), .80), [(0, .04), (.028, .028), (.04, 0), (.028, -.028), (0, -.04)], (0, 0, 1), (m.vermelho, m.amarelo, folha)[k % 3], 18) for k in range(4)]
elif QUAL == 'mae':
    X, P, H = 2.3, 4.4, 2.6; sala_(X, P, H, parm, par, ripa); caixa((0, 2.2, .006), (2.4, 1.7, .012), mat('tapetem', (86, 104, 128), .95), .004); sofa_(-.55, 3.45, 1.95, sofam); caixa((-.55, 2.35, .36), (.9, .48, .04), ripa, .01); [cano([(-.55 + a * .38, 2.35 + b * .18, 0), (-.55 + a * .38, 2.35 + b * .18, .35)], .02, ripa, 8) for a in (-1, 1) for b in (-1, 1)]
    # a poltrona do pai: vazia, no canto, com manta e o jornal dobrado
    sofa_(1.55, 3.05, .98, polt, -.62); almofada((1.50, 3.00, .52), (.40, .30, .10), linho, .04)
    caixa((.72, 3.75, .50), (.40, .40, .03), ripa, .01); [cano([(.72 + a * .16, 3.75 + b * .16, 0), (.72 + a * .16, 3.75 + b * .16, .49)], .015, ripa, 8) for a in (-1, 1) for b in (-1, 1)]; abajur(.72, 3.75, .515); caixa((-1.55, .55, .92), (.3, .3, .04), ripa, .01); abajur(-1.55, .55, .94); roda((0, 2.0, 2.52), [(0, .05), (.20, .05), (.24, -.02), (.22, -.06), (0, -.07)], (0, 0, 1), abaj, 40); quadro(-1.0, P, 1.62, .42, .34); quadro(-.4, P, 1.70, .34, .46, mt=mat('foto2', (150, 130, 110), .6)); quadro(.2, P, 1.60, .30, .36); quadro(1.55, P, 1.62, .50, .38); planta(-2.0, 4.0, .7)
    caixa((-1.55, 1.0, .45), (.42, 1.3, .90), ripa, .015); planta(-1.6, 1.0, .35, .90, 10); caixa((-X + .02, 2.6, 1.5), (.03, 1.1, 1.1), mat('noite', (18, 26, 48), .3), 0); [caixa((-X + .04, 2.6 + a, 1.5), (.05, .05, 1.15), teto, .008) for a in (-.55, 0, .55)]; [caixa((-X + .04, 2.6, 1.5 + a), (.05, 1.15, .05), teto, .008) for a in (-.55, .55)]
elif QUAL == 'predio':   # casa de bonecas de 4 andares, frente aberta em y=0: trabalha, viaja, aniversário, problema (de baixo para cima). Gente, mala, bolo e balões são do Three.js
    X, P, H, PASSO = 2.15, 2.8, 2.6, 2.9; tij = mat('tijolo', (150, 82, 62), .9); laje = mat('laje', (206, 198, 182), .85); parf = mat('parede_f', (120, 142, 170), .85); para_ = mat('parede_n', (206, 170, 92), .85); lua = tv
    for i, (p1, p2, ps) in enumerate(((parv, par, ripa), (para_, par, ripa), (parm, par, ripa), (parf, parf, ripa))):
        z = i * PASSO; caixa((0, P / 2, z - .03), (2 * X, P, .06), ps, 0); [caixa((-X + .07 + k * .14, P / 2, z + .002), (.134, P, .006), ripa, .002) for k in range(int(2 * X / .14))]; caixa((0, P / 2, z + H + .02), (2 * X, P, .04), teto, 0); caixa((0, P + .03, z + H / 2), (2 * X, .06, H), p1, 0); [caixa((s * (X + .03), P / 2, z + H / 2), (.06, P, H), p2, 0) for s in (-1, 1)]; caixa((0, P - .012, z + .05), (2 * X, .024, .10), teto, .004); [caixa((s * (X - .012), P / 2, z + .05), (.024, P, .10), teto, .004) for s in (-1, 1)]
        caixa((0, .05, z - .15), (2 * X + .3, .22, .30), laje, .02); roda((0, 1.2, z + H), [(0, -.10), (.17, -.10), (.20, -.04), (.20, 0)], (0, 0, 1), abaj if i < 3 else linho, 32)
    ZT = 4 * PASSO; caixa((0, .05, ZT - .15), (2 * X + .3, .22, .30), laje, .02); caixa((0, 1.4, ZT + .10), (2 * X + 2.0, 3.0, .20), laje, .02)
    for s in (-1, 1):
        caixa((s * (X + .56), .10, ZT / 2 - .3), (.96, .24, ZT + 1.2), tij, .006); caixa((s * (X + 1.03), 1.4, ZT / 2 - .3), (.06, 2.9, ZT + 1.2), tij, 0); [caixa((s * (X + .56), -.024, .06 + k * .16), (.97, .012, .010), laje, 0) for k in range(int(ZT / .16))]; caixa((s * (X + .02), .02, ZT / 2), (.12, .30, ZT), laje, .012)
    # 1 trabalha: mesa com computador, estante, cadeira
    caixa((.45, 1.55, .73), (1.35, .66, .04), ripa, .008); [cano([(.45 + a * .60, 1.55 + b * .27, 0), (.45 + a * .60, 1.55 + b * .27, .72)], .022, m.aco, 10) for a in (-1, 1) for b in (-1, 1)]; poe([caixa((0, 0, .98), (.58, .035, .36), m.preto, .01), caixa((0, -.02, .98), (.54, .006, .32), tv, 0), caixa((0, .06, .80), (.05, .05, .10), m.preto, .006), caixa((0, .04, .755), (.24, .18, .012), m.preto, .004)], .72, 1.55, -math.pi / 2); caixa((.30, 1.50, .758), (.15, .40, .016), m.preto, .004); caixa((-.38, 1.55, .45), (.44, .44, .05), sofam, .02); caixa((-.62, 1.55, .78), (.04, .42, .42), sofam, .02); cano([(-.38, 1.55, .05), (-.38, 1.55, .43)], .03, m.aco, 12); [cano([(-.38, 1.55, .06), (-.38 + math.cos(a) * .26, 1.55 + math.sin(a) * .26, .03)], .016, m.aco, 8) for a in (.3, 1.56, 2.8, 4.1, 5.3)]
    for k in range(4): caixa((-1.55, P - .16, .35 + k * .46), (1.0, .28, .03), ripa, .004); [caixa((-1.98 + j * .062, P - .16, .365 + k * .46 + (.13 + .02 * ((j * 7 + k) % 4))), (.046, .20, .26 + .04 * ((j * 7 + k) % 4)), (m.vermelho, m.azul, m.verde, linho, m.latao, m.amarelo)[(j * 5 + k * 3) % 6], .003) for j in range(14) if (j + k * 3) % 9]
    abajur(.98, 1.78, .75); planta(1.75, 2.3, .8); quadro(.45, P, 1.70, .60, .44); quadro(1.25, P, 1.75, .36, .46, mt=m.azul)
    # 2 viaja: hall com mapa na parede, porta, cabide
    z = PASSO; caixa((1.35, P - .02, z + 1.02), (.92, .05, 2.04), sofam, .01); roda((1.02, P - .06, z + 1.0), [(0, .05), (.028, .04), (.03, .02), (.012, 0)], (0, -1, 0), m.latao, 16); caixa((-.75, P - .02, z + 1.55), (1.7, .03, 1.0), ripa, .006); caixa((-.75, P - .04, z + 1.55), (1.62, .01, .92), mat('mapa', (120, 172, 196), .6), 0)
    for a, b, l, h in ((-1.28, 1.72, .34, .24), (-1.12, 1.38, .16, .30), (-.72, 1.78, .22, .16), (-.66, 1.45, .24, .34), (-.30, 1.74, .50, .30), (-.10, 1.30, .22, .16)): caixa((a, P - .048, z + b), (l, .006, h), mat('terra', (206, 176, 104), .7), min(l, h) * .0)
    caixa((-1.75, 1.7, z + .40), (.42, .95, .80), ripa, .012); abajur(-1.75, 1.45, z + .80); planta(-1.72, 2.05, .3, z + .80, 9); caixa((0, 1.3, z + .008), (2.4, 1.1, .012), tapete, .004)
    # 3 aniversário: mesa de festa e bandeirinhas
    z = 2 * PASSO; caixa((0, 1.15, z + .74), (1.7, .76, .04), linho, .01); pano(0, .76, z + .42, z + .75, 1.70, linho); [cano([(a * .75, 1.15 + b * .30, z), (a * .75, 1.15 + b * .30, z + .72)], .025, ripa, 10) for a in (-1, 1) for b in (-1, 1)]; cano([(-2.0 + k * .2, P - .10, z + 2.32 - .22 * math.sin(math.pi * k / 20)) for k in range(21)], .006, linho, 6)
    for k in range(1, 20): x_ = -2.0 + k * .2; zb = z + 2.32 - .22 * math.sin(math.pi * k / 20); novo('bandeira', [(x_ - .075, P - .10, zb), (x_ + .075, P - .10, zb), (x_, P - .11, zb - .20), (x_ - .075, P - .092, zb), (x_ + .075, P - .092, zb), (x_, P - .102, zb - .20)], [(0, 2, 1), (3, 4, 5)], (m.vermelho, m.amarelo, m.azul, m.verde)[k % 4])
    abajur(-1.72, 2.35, z + .62); caixa((-1.72, 2.35, z + .60), (.40, .40, .03), ripa, .006); cano([(-1.72, 2.35, z), (-1.72, 2.35, z + .60)], .03, ripa, 12); quadro(1.35, P, z + 1.45, .42, .52)
    # 4 problema: janela com chuva, poltrona, abajur fraco
    z = 3 * PASSO; caixa((-.95, P - .02, z + 1.55), (1.30, .02, 1.10), lua, 0); [caixa((-.95 + a, P - .05, z + 1.55), (.06, .07, 1.16), teto, .01) for a in (-.65, 0, .65)]; [caixa((-.95, P - .05, z + 1.55 + a), (1.40, .07, .06), teto, .01) for a in (-.55, .55)]; [pano(-.95 + s * .80, P - .13, z + .75, z + 2.25, .42, sofa) for s in (-1, 1)]
    L = sofa_(.55, 1.55, .98, polt, 0); [setattr(o, 'location', o.location + Vector((0, 0, z))) for o in L]; caixa((1.45, 1.75, z + .50), (.40, .40, .03), ripa, .01); cano([(1.45, 1.75, z), (1.45, 1.75, z + .50)], .025, ripa, 12); abajur(1.45, 1.75, z + .515); caixa((0, 1.2, z + .008), (2.6, 1.3, .012), tapete, .004); quadro(.75, P, z + 1.65, .46, .36)
elif QUAL == 'banheiro':
    X, P, H = 1.15, 2.4, 2.5; azul = mat('azulejo', (178, 212, 220), .18); sala_(X, P, H, azul, azul, mat('pisob', (206, 198, 184), .4))
    for k in range(1, 16): [caixa((0, P - .001, k * .16), (2 * X, .003, .004), teto, 0)]; [caixa((s * (X - .001), P / 2, k * .16), (.003, P, .004), teto, 0) for s in (-1, 1)]
    for k in range(1, 15): caixa((-X + k * .16, P - .001, H / 2), (.004, .003, H), teto, 0)
    janela(.2, 1.85, .7, .5, P, False); cano([(-.35, P, 2.12), (-.35, P - .30, 2.16)], .013, m.inox, 12); roda((-.35, P - .34, 2.12), [(0, .03), (.02, .03), (.10, 0), (.10, -.012), (0, -.012)], (0, 0, 1), m.inox, 30); caixa((-.35, P - .02, 1.15), (.16, .04, .08), m.inox, .01); caixa((0, 1.35, .04), (2 * X, .05, .08), teto, .01); caixa((.72, P - .10, 1.12), (.40, .14, .02), m.porcelana, .005); [roda((.60 + k * .10, P - .10, 1.13), [(0, .17), (.012, .17), (.014, .14), (.032, .12), (.032, 0)], (0, 0, 1), (m.verde, m.porcelana, m.latao)[k], 18) for k in range(3)]
    cano([(X - .06, .5, 1.2), (X - .06, 1.1, 1.2)], .012, m.inox, 10); almofada((X - .06, .8, .92), (.05, .46, .60), sofa, .02)
else:   # portão: muro, calçada, jardim e a frente da casa. Câmera na rua (y<0) ou no jardim
    grama = mat('grama', (84, 116, 48), .95); muro = mat('muro', (222, 200, 164), .9); telha = mat('telha', (172, 86, 56), .85); piso = mat('cimento', (166, 158, 146), .9)
    caixa((0, 4, -.06), (16, 16, .10), grama, 0); caixa((0, -1.5, -.01), (16, 2.6, .06), piso, 0); caixa((0, 3.2, .005), (1.3, 6.6, .03), piso, .01)
    for s in (-1, 1): caixa((s * 4.4, 0, .62), (7.2, .16, 1.24), muro, .01); caixa((s * 4.4, 0, 1.27), (7.3, .24, .06), telha, .01); caixa((s * .78, 0, .80), (.26, .26, 1.60), muro, .01); caixa((s * .78, 0, 1.63), (.34, .34, .06), telha, .01)
    caixa((0, 9.0, 1.5), (9.0, 5.0, 3.0), par, .01); caixa((-2.4, 6.48, 1.05), (.95, .05, 2.1), ripa, .01)
    for x in (.2, 2.8): caixa((x, 6.48, 1.55), (1.3, .05, 1.1), mat('vidroj', (70, 92, 108), .12), .005); [caixa((x + a, 6.45, 1.55), (.06, .06, 1.16), teto, .008) for a in (-.65, 0, .65)]; [caixa((x, 6.45, 1.55 + a), (1.36, .06, .06), teto, .008) for a in (-.55, .55)]
    novo('telhado', [(-5, 5.8, 2.95), (5, 5.8, 2.95), (5, 9, 4.6), (-5, 9, 4.6), (-5, 5.8, 2.88), (5, 5.8, 2.88)], [(0, 1, 2, 3), (4, 5, 1, 0), (5, 4, 3, 2)], telha); [cano([(-5 + k * .25, 5.78, 2.97), (-5 + k * .25, 9, 4.62)], .055, telha, 8) for k in range(41)]
    for k in range(9): x = (-1) ** k * R.uniform(1.2, 5); planta(x, R.uniform(.8, 5.4), R.uniform(.6, 1.2), -.15, 26)
    for x, y in ((-4.2, 3.6), (4.6, 2.6)):
        cano([(x, y, 0), (x + .1, y, 1.2), (x - .05, y + .1, 2.2)], .11, ripa, 14, .3)
        for k in range(420): a, u, r = R.uniform(0, 6.28), R.uniform(-1, 1), 1.25 * R.uniform(.55, 1); q = math.sqrt(1 - u * u); c = Vector((x + r * q * math.cos(a), y + r * q * math.sin(a), 2.95 + r * u * .8)); d, e = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized() * .15, Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized() * .10; novo('fl', [tuple(c - d), tuple(c + e), tuple(c + d), tuple(c - e)], [(0, 1, 2, 3), (3, 2, 1, 0)], folha)
    ceu = mat('ceu', (255, 214, 168), .5, 0, .42); roda((0, 4, -2), [(14, 0), (14, 9), (9, 13), (0, 14.5)][::-1], (0, 0, 1), ceu, 40); caixa((-10.5, -5.0, 6.5), (2.6, .1, 2.6), sol, 0, rot=(-.5, 0, -1.1)); mat('sol', (255, 226, 178), .5, 0, 90.)
salva()
