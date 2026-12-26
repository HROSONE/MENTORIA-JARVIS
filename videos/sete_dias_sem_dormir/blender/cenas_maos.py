"""ESTÚDIO DAS MÃOS: não entra no filme. Cada pose de dedos vista da palma, das costas e do lado do polegar, para conferir junta, polegar e se um dedo atravessa o outro."""
import math, numpy as np
import estudio as E, poses
from poses import *
from mathutils import Vector
LISTA = [('APONTA', APONTA), ('DOIS', DOIS), ('PINCA', PINCA), ('punho', 'punho'), ('ABERTA', ABERTA), ('CONVERSA', CONVERSA), ('solta', 'solta'), ('mesa', 'mesa')]
@E.cena('maos', 3 * len(LISTA))
def maos(cache):
    n = 3 * len(LISTA); s = E.abre_quarto(); s['expo'] = E.luz('dia') - .2; L = Lugar((1.35, 1.75, 0), 60); A = E.ator((1.35, 1.75, 0), 60); s.frame_start, s.frame_end = 0, n - 1; alvo = {}
    def pose(A, t):
        f = int(round(t * 24)); f = max(0, min(n - 1, f)); corpo(A, L, 0, .729, resp=0, vida=0); mao_alta(A, L, 'r', (.36, -.20, 1.08), Z + L.F * .05, L.F, LISTA[f // 3][1], 1); alvo[f] = palma(A, 'r')
    A.gravar(0, n - 1, lambda t: pose(A, t), pre=0, segura=0)
    for f in range(n):
        pose(A, f / 24); c, d, nn, la = alvo[f]; c = c + d * .02; v = (nn, -nn * .55 - la * .85, la + nn * .45)[f % 3]; v = un(v); p = Vector(c + v * .50); E.cam(f, p, Vector(c), 105, .50, 14)
    o = Vector(alvo[0][0]); E.preenche('jan', o + Vector(L.F) * .9 + Vector(L.E) * .8 + Vector((0, 0, .7)), o, 14, .7); E.preenche('tras', o - Vector(L.F) * .5 - Vector(L.E) * .8 + Vector((0, 0, .5)), o, 8, .7)
    A.estado(0, 0, 0); A.O['corpo']['vida'] = 0.0; A.ligar()
