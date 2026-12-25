"""ABERTURA: a1 + a2 (0:00 a 0:08,85 = 212 quadros). Sétimo dia. Primeiro o rosto dele, depois o que ele olha; no fim ele inclina a cabeça e os dois pontos copiam."""
import math, os, numpy as np
import estudio as E, quarto as q
from atuar import curva
from poses import *
from mathutils import Vector
L = Lugar((1.185, 3.05), 100); ALT, TOPO = .600, .570; CANTO = np.array([2.67, 4.90, 1.30])                      # o vão escuro ao lado da porta: só aparece entre a quina da parede (2.36, 4.66) e a do guarda-roupa (2.52, 4.48)
def pose(A, t):
    balanca = 2.2 * math.sin(t * 2 * math.pi / 5.3) + 1.1 * math.sin(t * 2 * math.pi / 3.1 + 1)                    # o corpo cansado oscila e se segura
    r = corpo(A, L, t, ALT, frente=curva(t, [(0, 25), (2.6, 23), (4.4, 17), (6.2, 15), (8.85, 17)]), lado=balanca, torce=curva(t, [(0, 11), (2.7, 13), (4.4, 15), (8.85, 15)]), resp=1.5, ritmo=2.7,
              baixa=curva(t, [(0, 3), (2.7, 0), (4.2, -5), (6.2, -6), (7.1, -4), (8.85, -5)]), vira=curva(t, [(0, 27), (3, 29), (4.4, 31), (8.85, 30)]), inclina=curva(t, [(0, -3), (2.7, 1), (6.3, 1), (7.05, 17), (8.85, 16)]))
    pes_sentado(A, L, frente=.37); na_beirada(A, L, TOPO, r, t, frente=.165, abre=.290, ombro=9, aperta=6 * curva(t, [(4.2, 0), (4.9, 1), (8.85, 1)]))
@E.cena('abertura', 212)
def abertura(cache):
    s = E.abre_quarto(); E.luz('breu'); s['expo'] = 2.25; D = E.D; D.objects['luz_janela'].data.energy = 62; E.vermelho([(0, 1.7), (66, 1.7), (67, 2.6)]); E.caderno_dia(7); q.relogio('168:00'); s.frame_start, s.frame_end = 0, 211
    A = E.ator((*L.pos, 0), L.giro); A.gravar(0, 211, lambda t: pose(A, t)); K = lambda n, pts: [A.cara(int(round(t * 24)), **{n: x}) for t, x in pts]
    K('dia7', [(0, 1), (4.0, .95), (4.6, .75), (8.85, .8)]); K('pisca', [(0, .08), (1.3, .10), (1.42, .9), (1.62, .12), (2.75, .08), (4.2, .08), (4.6, .0), (8.85, .0)]); K('boca', [(0, .05), (1.3, .09), (2.7, .05), (4.6, .13), (8.85, .11)])
    for n in ('eyebrows_left_inner_up', 'eyebrows_right_inner_up'): K(n, [(0, .15), (4.2, .3), (4.8, .8), (8.85, .8)])
    for t, o in ((0, CANTO), (8.85, CANTO)): A.olhar(int(round(t * 24)), o)
    A.estado(0, 1.0, .8); os.environ.get('SEM_PANO') or A.vestir(cache + '/abertura.pc2', extras=[(o, .004) for o in D.objects if o.name.startswith('cama_')]); A.ligar()
    E.presenca([(0, (CANTO[0], CANTO[1], 0)), (176, (CANTO[0], CANTO[1], 0)), (211, (CANTO[0], CANTO[1] - .10, 0))], 0, corpo=False, olhos=[(0, 0), (98, 0), (108, 1), (142, 1), (144, .06), (147, 1), (211, 1)], tomba=[(0, 0), (181, 0), (197, 17), (211, 17)])
    R = [Vector(olhos(A, L, pose, f / 24)) for f in range(212)]; m = sum(R[:67], Vector()) / 67; alvo = Vector(CANTO); v = (alvo - m); v.z = 0; v.normalize(); d_ = Vector((v.y, -v.x, 0)); print('ROSTO', [round(x, 3) for x in m], 'olha para', round(math.degrees(math.atan2(v.y, v.x)), 1))
    for f in range(67): k = f / 66; c = Vector(em_volta(m, L, 21 + 3 * k, 1, 1.16 - .15 * k)); E.cam(f, c, m * .55 + R[f] * .45 + Vector((0, 0, -.022)), 85, (R[f] - c).length, 3.2)
    for f in range(67, 177): k = (f - 67) / 109; c = m - v * (.80 - .20 * k) + d_ * (.30 - .02 * k); c.z = 1.20; d = (R[f] - c).length; a0 = m + v * 1.6 + d_ * (-.13 - .03 * k); a0.z = 1.10; E.cam(f, c, a0 + (alvo - a0) * .45 * k, 35 + 9 * k, float(curva(k, [(0, d), (.10, d), (.30, (alvo - c).length), (1, (alvo - c).length)])), 2.8)
    for f in range(177, 212): k = (f - 177) / 34; c = m + v * .30 + (alvo - m - v * .30) * .20 * k; E.cam(f, c, alvo + Vector((0, 0, -.03)), 85, (alvo - c).length, 4)
    E.corta(67, 177)
