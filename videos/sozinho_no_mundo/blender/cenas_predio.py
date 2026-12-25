"""CORREDOR e ESCADA do hospital. O corredor corre em X (22 m, janela clara no fim, x = 11); a escada é em U, com um vão no meio por onde o som sobe."""
import bpy, math, random, numpy as np
from mathutils import Vector
import estudio as E, quarto as q, cenarios as K, atuar
from poses import *
from cenas_dia1 import chaves, pano, filma
from cenas_hospital import glb, pijama, GLB, TX
D = bpy.data; curva = atuar.curva
def tintas():
    return dict(par=K.cor('parede_h', (212, 220, 218), .82), faixa=K.cor('faixa_h', (118, 160, 176), .5), teto=K.cor('teto_h', (214, 216, 212), .92), rod=K.cor('rodape_h', (96, 116, 124), .5), al=K.cor('aluminio_h', (188, 192, 194), .35, 1), br=K.cor('branco_h', (222, 224, 220), .5), pr=K.cor('preto_h', (18, 19, 21), .22), mp=K.cor('porta_h', (150, 176, 184), .5), chao=q.mat('piso_h', (150, 156, 154), .30, tex=K.TEX + 'piso_lab.jpg', escala=.61, spec=.5), deg=K.cor('degrau_h', (168, 172, 168), .6), fr=K.cor('friso_degrau', (52, 60, 64), .7), am=K.cor('corrimao_h', (70, 120, 146), .4))
def porta(M, x, y, lado, aberta=0, num=None, papel=False):
    """porta na parede do corredor; lado +1 = parede y+, -1 = y-"""
    q.PAI[0] = q.vazio('porta_c', (x - .46, y, 0), (0, 0, math.radians(aberta * lado))); q.caixa('porta_folha', (.46, 0, 1.04), (.90, .045, 2.06), M['mp']); q.caixa('chapa', (.46, -lado * .025, .22), (.80, .004, .30), M['al']); q.tubo('puxador', [(.84, -lado * .03, 1.02), (.84, -lado * .07, 1.02), (.72, -lado * .07, 1.02)], .010, M['al'])
    if papel: K.quadro('papel_porta', .21, .297, M['br'], (.46, -lado * .026, 1.42), (0, 0, 0 if lado > 0 else 180))
    q.PAI[0] = None
    for d in (-.5, .5): q.caixa('batente', (x + d, y - lado * .01, 1.06), (.07, .10, 2.14), M['rod'])
    q.caixa('batente_c', (x, y - lado * .01, 2.13), (1.07, .10, .07), M['rod'])
def corredor(dia=True, abertas=(3,), papel=None):
    s = K.novo(.14, ceu='kloofendal_misty_morning_puresky', forca=1.5 if dia else .02, cor=(.72, .87, 1) if dia else (.4, .6, 1)); M = tintas(); X0, X1, Y, H = -11, 11, 1.25, 2.7
    q.caixa('chao', (0, 0, -.05), (22.4, 9, .1), M['chao'], bisel=0); q.caixa('teto', (0, 0, H + .05), (22.4, 9, .1), M['teto'], bisel=0); q.caixa('parede_x0', (X0 - .06, 0, H / 2), (.12, 2.6, H), M['par'], bisel=0); xs = [-9 + 3 * i for i in range(7)]
    for sd in (1, -1):
        c = X0
        for i, x in enumerate(xs + [None]):
            f = X1 if x is None else x - .46; q.caixa('parede_c', ((c + f) / 2, sd * (Y + .06), H / 2), (f - c, .12, H), M['par'], bisel=0); q.caixa('faixa', ((c + f) / 2, sd * (Y - .006), 1.02), (f - c, .012, .16), M['faixa'], bisel=0); q.caixa('rodape', ((c + f) / 2, sd * (Y - .01), .05), (f - c, .02, .10), M['rod']); q.tubo('corrimao', [(c + .1, sd * (Y - .07), .86), (f - .1, sd * (Y - .07), .86)], .018, M['am'])
            if x is None: break
            q.caixa('verga', (x, sd * (Y + .06), (2.1 + H) / 2), (.92, .12, H - 2.1), M['par'], bisel=0); k = i * 2 + (sd < 0); porta(M, x, sd * (Y + .05), sd, 62 if k in abertas else 0, papel=k == papel); c = x + .46
            if k in abertas:
                q.caixa('quarto_f', (x, sd * 4.2, H / 2), (2.8, .1, H), M['par'], bisel=0); [q.caixa('quarto_l', (x + d, sd * 2.8, H / 2), (.1, 2.9, H), M['par'], bisel=0) for d in (-1.45, 1.45)]
                if dia: K.luz(f'luz_q{k}', 'area', (x, sd * 4.05, 1.6), 60, (.92, .96, 1), (x, 0, .3), 1.8, 1.2, reflete=False)
            else: q.caixa('quarto_x', (x, sd * (Y + .30), 1.05), (1.0, .05, 2.2), M['pr'], bisel=0)
    for a, b, c0, c1 in ((-1.25, -.8, 0, H), (.8, 1.25, 0, H), (-.8, .8, 0, .9), (-.8, .8, 2.3, H)): q.caixa('parede_x1', (X1 + .06, (a + b) / 2, (c0 + c1) / 2), (.12, b - a, c1 - c0), M['par'], bisel=0)
    for y in (-.8, 0, .8): q.caixa('esquadria', (X1 + .05, y, 1.6), (.06, .04, 1.4), M['al'])
    for i in range(6): q.caixa('luminaria_c', (-9 + 3.6 * i, 0, H - .02), (1.2, .26, .05), M['br'])
    r = random.Random(7); glb('cadeira', None, (4.2, -.82, .50), 115, .5) if False else None
    for i in range(14): K.quadro('papel_chao', .21, .297, M['br'], (r.uniform(-7, 9), r.uniform(-1.0, 1.0), .004 + i * .0006), (-90, 0, r.uniform(0, 360)))
    q.caixa('maca', (6.6, .72, .78), (1.95, .62, .10), K.cor('colchao_maca', (64, 104, 128), .7), bisel=.03); q.caixa('maca_q', (6.6, .72, .70), (1.98, .64, .04), M['al'])
    for x in (5.75, 7.45):
        for y in (.46, .98): q.tubo('maca_p', [(x, y, .69), (x, y, .10)], .016, M['al']); q.torno('roda', [(0, -.015), (.05, -.012), (.055, 0), (.05, .012), (0, .015)], M['pr'], 20, (x, y, .055), (math.pi / 2, 0, 0))
    if dia: [K.luz(f'luz_pre{i}', 'area', (x, 0, H - .06), 9, (.84, .92, 1), (x, 0, 0), 1.6, reflete=False) for i, x in enumerate((-8, -3, 2))]
    if dia: K.luz('luz_fim', 'area', (X1 - .05, 0, 1.6), 150, (.90, .95, 1), (0, 0, .6), 1.5, 1.3, reflete=False)
    return s
SUBIDA, PISADA, N9 = 3.0 / 18, .28, 9
def escada(dia=True, de=-2, ate=2):
    """andar 0 no patamar da porta (y < 0). Lance A sobe para +y (x < 0), patamar com janela em y = 2,52, lance B volta (x > 0)."""
    s = K.novo(.14, ceu='kloofendal_misty_morning_puresky', forca=1.5 if dia else .02, cor=(.72, .87, 1) if dia else (.4, .6, 1), sol=5 if dia else 0, sol_cor=(1, .84, .62), sol_dir=(-.45, -1, -.75)); M = tintas(); R = N9 * PISADA; X0, X1, Y0, Y1 = -1.45, 1.45, -1.5, R + 1.3; z0, z1 = de * 3 - .3, ate * 3 + 2.9
    q.caixa('parede_x0', (X0 - .06, (Y0 + Y1) / 2, (z0 + z1) / 2), (.12, Y1 - Y0 + .3, z1 - z0), M['par'], bisel=0); q.caixa('parede_x1', (X1 + .06, (Y0 + Y1) / 2, (z0 + z1) / 2), (.12, Y1 - Y0 + .3, z1 - z0), M['par'], bisel=0); q.caixa('parede_y0', (0, Y0 - .06, (z0 + z1) / 2), (X1 - X0, .12, z1 - z0), M['par'], bisel=0); q.caixa('teto', (0, (Y0 + Y1) / 2, z1 + .05), (3.1, Y1 - Y0 + .3, .1), M['teto'], bisel=0)
    for n in range(de, ate + 1):
        z = n * 3.0; q.caixa('patamar', (0, Y0 / 2, z - .08), (X1 - X0, -Y0, .16), M['deg'], bisel=0); porta(M, .55, Y0 + .0, -1); K.quadro('andar', .34, .34, M['faixa'], (-.55, Y0 + .012, z + 1.62), (0, 0, 180)); D.objects[-1]
        for o in [o for o in D.objects if o.name.startswith(('porta_c', 'batente')) and not o.get('posto')]: o.location.z += z; o['posto'] = 1
        if n < ate or True:
            q.caixa('patamar_m', (0, R + .65, z + 1.5 - .08), (X1 - X0, 1.3, .16), M['deg'], bisel=0)
            for k, (x0, x1, dy, zb) in enumerate(((-1.45, -.16, 1, z), (.16, 1.45, -1, z + 1.5))):
                for i in range(N9 - 1): y = (i + .5) * PISADA if dy > 0 else R - (i + .5) * PISADA; h = zb + (i + 1) * SUBIDA; q.caixa('degrau', ((x0 + x1) / 2, y, h - .11), (x1 - x0, PISADA + .02, .22), M['deg'], bisel=.004); q.caixa('friso', ((x0 + x1) / 2, y - dy * (PISADA / 2 - .012), h + .001), (x1 - x0 - .04, .035, .004), M['fr'])
                ye = R - PISADA / 2 if dy > 0 else PISADA / 2; q.caixa('patamar_e', ((x0 + x1) / 2, ye, zb + N9 * SUBIDA - .08), (x1 - x0, PISADA + .01, .16), M['deg'], bisel=.004); q.caixa('friso', ((x0 + x1) / 2, ye - dy * (PISADA / 2 - .012), zb + N9 * SUBIDA + .001), (x1 - x0 - .04, .035, .004), M['fr'])                      # o último degrau é a beira do patamar
                xc = -.20 if k == 0 else .20; a, b = (0, R) if dy > 0 else (R, 0); P = [(xc, a - dy * .05, zb + .92), (xc, b + dy * .02, zb + 1.5 + .92)]; q.tubo('corrimao', P, .022, M['am'])
                for i in range(N9 + 1): t = i / N9; y = a + (b - a) * t; q.tubo('balaustre', [(xc, y, zb + 1.5 * t + .02), (xc, y, zb + 1.5 * t + .90)], .008, M['am'])
            for a, b, c0, c1 in ((X0, -.7, 0, 3), (.7, X1, 0, 3), (-.7, .7, 0, 2.3), (-.7, .7, 2.95, 3)): q.caixa('parede_y1', ((a + b) / 2, Y1 + .06, z + (c0 + c1) / 2), (b - a, .12, c1 - c0), M['par'], bisel=0)
            q.caixa('esquadria', (0, Y1 + .05, z + 2.62), (.04, .05, .66), M['al']); [q.caixa('esquadria', (0, Y1 + .05, z + h), (1.4, .05, .04), M['al']) for h in (2.32, 2.93)]
            if dia: K.luz(f'luz_e{n - de}', 'area', (0, Y1 - .02, z + 2.62), 42, (.90, .95, 1), (0, 0, z + .8), 1.3, .6, reflete=False)
    q.caixa('parede_y1', (0, Y1 + .06, z0 + .15), (X1 - X0, .12, .3), M['par'], bisel=0); return s
@E.cena('cq', 4)
def cq(cache):
    s = corredor(); s.frame_start, s.frame_end = 0, 3; s['expo'] = .35
    for f, (p, a, l) in enumerate((((-9.5, .1, 1.25), (6, 0, 1.15), 28), ((9, -.6, .5), (-4, .1, 1.1), 24), ((-2.4, .5, 1.5), (0, -1.2, 1.2), 26), ((3.4, -.7, 1.4), (6.8, .5, .8), 30))): p, a = Vector(p), Vector(a); E.cam(f, p, a, l, (a - p).length, 8)
@E.cena('eq', 4)
def eq(cache):
    s = escada(); s.frame_start, s.frame_end = 0, 3; s['expo'] = .35
    for f, (p, a, l) in enumerate((((-.7, -1.2, 4.7), (-.75, 1.4, .8), 20), ((0, 1.26, -4.6), (0, 1.27, 6), 18), ((-.8, -1.3, 1.5), (-.6, 2.5, 1.9), 20), ((1.2, 3.5, 2.7), (.6, .2, 3.0), 20))): p, a = Vector(p), Vector(a); E.cam(f, p, a, l, (a - p).length, 8)
