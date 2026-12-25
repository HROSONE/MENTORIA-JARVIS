"""Cena de teste (5 s, 120 quadros): madrugada do dia 3, Henrizinho luta contra o sono na mesa. Plano A (0-71): perto do rosto; a cabeça cai e ele acorda no susto. Plano B (72-119): aberto; ele olha o relógio virar 72:00."""
import math, os, numpy as np
import estudio as E, quarto as q, atuar
from atuar import curva, rot, un
from mathutils import Vector
D = E.D; PX, PY, PZ = 2.165, 2.50, .500                                   # bacia sentada: X, Y e altura
RELOGIO = np.array([3.03, 2.76, 1.85]); CAD = np.array([2.66, 2.50, .73])
def pose(A, t):
    v = A.vivo; resp = math.sin(t * 2 * math.pi / 3.4); acorda = curva(t, [(1.86, 0), (2.04, 1), (2.9, .35), (3.6, 0)])
    frente = curva(t, [(0, 11), (1.25, 15), (1.62, 16), (1.88, 21), (2.12, 4), (2.55, 8), (3.0, 7), (3.45, 2), (3.9, 3), (4.9, 9)]) + .5 * v(0, t) + .6 * resp
    lado = curva(t, [(0, -1), (1.4, 2.5), (1.88, 4), (2.12, -1), (3, 0), (5, 1)]) + .4 * v(1, t)
    A.anda('pelvis', np.array([0, 0, PZ - .729]) + np.array([.0, .004, 0]) * lado * .4); X, Y = A._eixos(); A.gira('pelvis', rot(X, frente * .35)); A.tronco(frente=frente * .85, lado=lado, torce=curva(t, [(0, 3), (2.2, 0), (3.4, 6), (5, 4)]))
    baixa = curva(t, [(0, 13), (.55, 19), (.95, 25), (1.12, 20), (1.42, 27), (1.62, 31), (1.87, 47), (2.06, -3), (2.22, 5), (2.62, 3), (3.02, 4), (3.42, -27), (3.95, -29), (4.55, -26), (5, -20)]); vira = curva(t, [(0, 2), (1.3, -2), (1.87, -5), (2.08, 3), (2.35, 10), (2.62, -7), (3.0, 0), (3.42, 13), (5, 12)]); inc = curva(t, [(0, 1), (1.0, 4), (1.62, 6), (1.87, 9), (2.08, -2), (2.6, 1), (5, 2)])
    A.cabeca(baixa=baixa - frente * .5 + .6 * v(2, t), vira=vira + .8 * v(3, t), inclina=inc + .5 * v(4, t))
    for l, sx in (('l', 1), ('r', -1)):                                    # esquerda dele = +Y (ele olha para +X)
        A.perna(l, (PX + .335 + (.03 if l == 'l' else -.02), PY + sx * .115, .057), (1, sx * .12, .5), (1, sx * .16, 0))
    sobe = .034 * curva(t, [(1.9, 0), (2.06, 1), (2.45, .25), (3.0, 0)]); puxa = curva(t, [(1.9, 0), (2.08, 1), (2.7, .4), (3.4, .5), (5, .2)])
    A.braco('l', (2.553 - .030 * puxa + .003 * v(5, t), PY + .150 + .012 * puxa, .758 + .35 * sobe), (-.25, 1, -.35), (.80, -.60, -.10), (0, .05, -1), pose='mesa', ombro=11 * acorda + 1.2 * resp)
    risco = curva(t, [(0, 1), (.8, .5), (1.3, 0)]); w = 2 * math.pi * 2.1 * t
    A.braco('r', (2.560 - .018 * puxa + .006 * risco * math.sin(w), PY - .128 + .004 * risco * math.sin(w * 1.7 + 1) + .02 * curva(t, [(0, 0), (1.4, 1), (2, 0)]), .763 + sobe), (-.25, -1, -.35), (.82, .52, -.16), (.05, .52, -.85), pose=LAPIS, ombro=11 * acorda + 1.2 * resp)
LAPIS = dict(index=(46, 34, 14), middle=(56, 46, 22), ring=(64, 56, 30), pinky=(68, 58, 32), polegar=.62)
@E.cena('teste', 120)
def teste(cache):
    s = E.abre_quarto(); s['expo'] = E.luz('noite', mesa=15, cabeceira=3.0); E.move('cadeira_piv', (PX - .045, PY, 0), 0); E.move('caderno', (CAD[0], CAD[1], .715), -90); E.move('lum_mesa', (2.80, 2.93, .715), 236); E.caderno_dia(3); q.relogio('71:59', 0); q.relogio('72:00', 88)
    A = E.ator((PX, PY, 0), 90); s.frame_start, s.frame_end = 0, 119; lap = [o for o in D.objects if o.name.startswith('lapis') and o.type == 'EMPTY'][0]; Q = []
    def p(t):
        pose(A, t); g = lambda n: A.P(n); ind = g('index_03_r') + un(g('index_03_r') - g('index_02_r')) * .016; pol = g('thumb_03_r') + un(g('thumb_03_r') - g('thumb_02_r')) * .018; Q.append(((ind + pol) / 2, g('index_01_r') + np.array([0, 0, .010])))
    A.gravar(0, 119, p)
    for f, (m, base) in enumerate(Q[1:]): e = un(base - m); E.na_mao(A, lap, 'r', m + e * .135, -e, f)      # o lápis passa entre polegar e indicador e descansa na dobra da mão
    # rosto: sono, queda, susto, relógio
    K = lambda n, pts: [A.cara(int(round(t * 24)), **{n: x}) for t, x in pts]
    K('pisca', [(0, .34), (.38, .52), (.62, .95), (.80, .50), (1.02, .62), (1.30, 1.0), (1.88, 1.0), (2.00, .0), (2.30, .0), (2.40, 1.0), (2.50, .08), (2.68, 1.0), (2.80, .12), (3.20, .18), (3.95, .20), (4.06, 1.0), (4.22, .26), (5, .34)])
    K('dia3', [(0, .85), (1.5, .95), (1.88, .8), (2.04, .15), (2.7, .45), (3.6, .7), (5, .85)]); K('eyebrows_left_inner_up', [(1.88, 0), (2.02, .9), (2.6, .4), (3.4, .45), (5, .3)]); K('eyebrows_right_inner_up', [(1.88, 0), (2.02, .9), (2.6, .4), (3.4, .45), (5, .3)]); K('eye_left_opened_up', [(1.9, 0), (2.04, .75), (2.32, .5), (2.9, .0)]); K('eye_right_opened_up', [(1.9, 0), (2.04, .75), (2.32, .5), (2.9, .0)]); K('boca', [(0, .02), (1.3, .10), (1.86, .20), (2.02, .26), (2.45, .06), (3.3, .05), (4.0, .10), (5, .03)])
    for t, o in ((0, CAD), (1.2, CAD + [-.06, .02, 0]), (1.9, CAD), (2.02, np.array([3.0, 2.45, .95])), (2.32, np.array([2.9, 3.1, .95])), (2.60, np.array([2.95, 1.9, .95])), (3.02, np.array([3.0, 2.6, 1.0])), (3.22, RELOGIO), (5, RELOGIO)): A.olhar(int(round(t * 24)), o)
    A.estado(0, .45, .35); os.environ.get('SEM_PANO') or A.vestir(cache + '/teste.pc2', extras=[(o, .004) for o in D.objects if o.name.startswith('cd_assento')]); A.ligar(); rosto = lambda t: Vector(curva(t, [(0, (2.325, 2.505, 1.015)), (1.9, (2.345, 2.50, .985)), (2.1, (2.27, 2.50, 1.05)), (3, (2.285, 2.505, 1.045))]))
    sobe = lambda t: curva(t, [(0, 0), (1.85, 0), (2.12, 1), (3.1, .92)])                         # o operador acompanha o susto: a câmera sobe junto com a cabeça
    for f in range(72): t = f / 24; k = f / 71; r = rosto(t); c = Vector((3.005 - .05 * k, 1.955 + .035 * k, 1.085)); al = Vector((2.315, 2.515, .990 + .062 * sobe(t))); E.cam(f, c, al, 40, (r - c).length - .055, 2.2)
    for f in range(72, 120): k = (f - 72) / 47; c = Vector((1.36 + .06 * k, 1.52 + .05 * k, 1.22)); foco = curva(k, [(0, 1.29), (.16, 1.29), (.42, 2.13), (1, 2.10)]); E.cam(f, c, c + Vector((.7511, .6529, .1010)) * 2, 26, foco, 2.8)       # por cima do ombro: o foco sai dele e vai para o relógio
    E.corta(72)
