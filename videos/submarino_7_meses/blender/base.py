"""Materiais e peças que se repetem em todas as salas do submarino (importar depois de pecas)."""
import os
from pecas import *
FONTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../biblioteca3d/fontes/BarlowCondensed-Bold.ttf')
class M: pass
def materiais():
    m = M(); d = dict(creme=((222, 217, 200), .42), branco=((226, 225, 216), .38), cinza=((120, 126, 128), .45), escuro=((38, 41, 44), .5), verde=((142, 168, 150), .45), azul=((52, 84, 122), .45), vermelho=((168, 26, 20), .38), amarelo=((196, 150, 40), .42), preto=((24, 24, 25), .7), linoleo=((92, 100, 104), .5), madeira=((150, 112, 74), .5), couro=((44, 62, 84), .55), tinta=((28, 34, 44), .6), porcelana=((232, 230, 222), .22))
    for k, (c, r) in d.items(): setattr(m, k, mat(k, c, r))
    m.aco = mat('aco', (150, 152, 152), .33, .9); m.inox = mat('inox', (186, 188, 186), .26, .92); m.latao = mat('latao', (176, 138, 74), .34, .9); m.chapa = mat('chapa', (70, 76, 78), .5, .6)
    m.luz = mat('luz', (255, 244, 226), .4, 0, 12.); m.luzverm = mat('luzverm', (255, 34, 18), .4, 0, 7.); m.luzq = mat('luzquente', (255, 206, 146), .4, 0, 12.)
    for k, c, e in (('ledverde', (90, 255, 130), .8), ('ledambar', (255, 190, 70), .9), ('ledverm', (255, 60, 40), .7), ('tela', (70, 190, 170), .9)): setattr(m, k, mat(k, c, .4, 0, e))
    return m
def caixa_sala(m, x0, x1, y0, y1, h, piso=None, parede=None, teto=None, fecha='ESFT'):
    """piso, teto e paredes por dentro. fecha: E x0, S y0, F y1, T x1"""
    p, t = parede or m.creme, .06; cx, cy, lx, ly = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    caixa((cx, cy, -.03), (lx + .3, ly + .3, .06), piso or m.linoleo, 0); caixa((cx, cy, h + .03), (lx + .3, ly + .3, .06), teto or m.cinza, 0)
    if 'E' in fecha: caixa((x0 - .03, cy, h / 2), (t, ly + .12, h), p, 0)
    if 'T' in fecha: caixa((x1 + .03, cy, h / 2), (t, ly + .12, h), p, 0)
    if 'S' in fecha: caixa((cx, y0 - .03, h / 2), (lx + .12, t, h), p, 0)
    if 'F' in fecha: caixa((cx, y1 + .03, h / 2), (lx + .12, t, h), p, 0)
def luminaria(m, x, y, z, lx=.62, ly=.20, q=None): caixa((x, y, z), (lx, ly, .05), m.branco, .012); caixa((x, y, z - .031), (lx - .05, ly - .05, .02), q or m.luz, .008, nome='lampada')
def lampverm(m, x, y, z): roda((x, y, z), [(.05, .06), (.05, .03), (.038, .02), (.036, -.03), (.022, -.05), (0, -.055)], (0, 0, 1), m.luzverm, 18)
def canos_teto(m, x0, x1, ys, z, eixo='x', passo=1.1):
    """feixe de canos: ys = [(posição, raio, material)]"""
    for y, r, q in ys:
        P = (lambda a: (a, y, z - r)) if eixo == 'x' else (lambda a: (y, a, z - r)); cano([P(x0), P(x1)], r, q, 14)
        a = x0 + .35
        while a < x1: caixa(P(a), ((.022, r * 2 + .014, r * 2 + .014) if eixo == 'x' else (r * 2 + .014, .022, r * 2 + .014)), m.aco, .004); a += passo
def cavernas(m, x0, x1, y0, y1, h, passo=.62, eixo='x', esp=.05):
    """costelas do casco no teto"""
    a = x0 + .3 if eixo == 'x' else y0 + .3; b = x1 if eixo == 'x' else y1
    while a < b: caixa((a, (y0 + y1) / 2, h - .05), (esp, y1 - y0, .10), m.cinza, .006) if eixo == 'x' else caixa(((x0 + x1) / 2, a, h - .05), (x1 - x0, esp, .10), m.cinza, .006); a += passo
def relogio(m, p, n, r=.12):
    """aro e mostrador sem ponteiros (os ponteiros são do Three.js)"""
    roda(p, [(0, .004), (r * .90, .004), (r * .90, .018), (r, .018), (r, 0)], n, m.aco, 40); q = Vector(p) + Vector(n) * .006; roda(q, [(0, .001), (r * .89, .001), (r * .89, 0)], n, m.porcelana, 40)
def salva():
    import sys; sai = sys.argv[sys.argv.index('--') + 1]; print('OBJETOS', len(D.objects), 'TRI', sum(len(o.data.loop_triangles) or len(o.data.polygons) * 2 for o in D.objects if o.type == 'MESH')); bpy.ops.wm.save_as_mainfile(filepath=sai)
