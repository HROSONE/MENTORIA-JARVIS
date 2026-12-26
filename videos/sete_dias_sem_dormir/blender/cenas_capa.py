"""CAPA do vídeo (miniatura do YouTube): o susto do dia 3 refeito para foto, com a cara do dia 7. Cada quadro é uma variação.
A pose e a camiseta são as da cena 'teste' (quadros 158 a 163, corpo parado); aqui mudam rosto, luz e câmera."""
import math, os, numpy as np
import estudio as E, quarto as q, cenarios as K, cenas_teste as T
from mathutils import Vector
D = E.D; Q0 = 158
@E.cena('capa', 168)
def capa(cache):
    guarda = {}; real = T.E.ator
    def ator(*a): guarda['A'] = real(*a); return guarda['A']
    T.E.ator = ator; T.teste(cache); T.E.ator = real; A = guarda['A']; A.estado(0, 1.0, 1.0)
    K.luz('capa_rosto', 'area', (3.05, 1.75, 1.42), 2.4, (1, .93, .86), (2.33, 2.48, 1.05), .30, reflete=False)
    K.luz('capa_contra', 'area', (1.75, 3.05, 1.55), 12, (1, .16, .08), (2.30, 2.50, 1.10), .35, reflete=False)
    # só a SILHUETA do gorila do dia 7 no vão da porta (pedido do dono): corpo preto que não reflete nada, luz vermelha batendo na parede atrás dele
    for o in D.objects['presenca'].children: o.animation_data_clear(); o.hide_render = o.hide_viewport = True
    from cenas_dia7 import gorila2
    C = Vector((2.96, 1.63, 1.065)); a = math.radians(112.5); G = C + Vector((math.cos(a), math.sin(a), 0)) * 3.5; piv, M = gorila2(1.50, (G.x, G.y, 0), 14); preto = K.cor('gor_preto', (0, 0, 0), 1.0)
    for o in M: o.data.materials.clear(); o.data.materials.append(preto); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
    F = (C - G).normalized(); F.z = 0
    K.luz('capa_fundo', 'area', G - F * .22 + Vector((0, 0, 1.22)), 30, (1, .07, .03), G - F * 2 + Vector((0, 0, 1.30)), .5, reflete=False)
    # expressão: a do susto do filme (quadro 158 em diante da cena 'teste'), olhos virados para trás; variações: (olho aberto, para onde olha)
    for i, (ab, alvo) in enumerate(((.7, (3.08, 2.525, 1.05)),)):
        f = Q0 + i; [A.cara(f, **{n: ab}) for n in ('eye_left_opened_up', 'eye_right_opened_up')]
        c = Vector((2.96, 1.63, 1.065)); n = Vector((2.31, 2.47, 1.055)); g = math.radians(119.4)
        E.cam(f, c, c + Vector((math.cos(g), math.sin(g), -.002)) * 2, 68, (n - c).length - .06, 16); A.olhar(f, np.array(alvo))
    E.exposicao([(0, .75), (167, .75)]); E.corta(*range(Q0, Q0 + 5))
