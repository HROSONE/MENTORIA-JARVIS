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
    K.luz('capa_rosto', 'area', (3.05, 1.75, 1.42), 6.5, (1, .93, .86), (2.33, 2.48, 1.05), .30, reflete=False)
    K.luz('capa_contra', 'area', (1.75, 3.05, 1.55), 9, (1, .16, .08), (2.30, 2.50, 1.10), .35, reflete=False)
    # só a SILHUETA do gorila do dia 7 no vão da porta (pedido do dono): corpo preto que não reflete nada, luz fria batendo na parede atrás dele
    for o in D.objects['presenca'].children: o.animation_data_clear(); o.hide_render = o.hide_viewport = True
    from cenas_dia7 import gorila2
    C = Vector((2.96, 1.63, 1.065)); a = math.radians(112.5); G = C + Vector((math.cos(a), math.sin(a), 0)) * 3.5; piv, M = gorila2(1.50, (G.x, G.y, 0), 14); preto = K.cor('gor_preto', (0, 0, 0), 1.0)
    for o in M: o.data.materials.clear(); o.data.materials.append(preto); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
    F = (C - G).normalized(); F.z = 0
    K.luz('capa_fundo', 'area', G - F * .22 + Vector((0, 0, 1.22)), 34, (.42, .66, 1), G - F * 2 + Vector((0, 0, 1.30)), .5, reflete=False)
    # expressão: (olho aberto, cansaço, boca, sobrancelha, olhar para a direita da câmera em m)
    for i, (ab, d7, bo, so, lado) in enumerate(((.62, .08, .15, 1.0, 1.15),)):
        f = Q0 + i
        for n in ('dia3', 'dia7', 'pisca', 'boca', 'eye_left_opened_up', 'eye_right_opened_up', 'eyebrows_left_inner_up', 'eyebrows_right_inner_up'):
            A.cara(f, **{n: {'dia3': 0, 'dia7': d7, 'pisca': 0, 'boca': bo}.get(n, ab if 'eye_' in n else so)})
        c = Vector((2.96, 1.63, 1.065)); n = Vector((2.31, 2.47, 1.055)); g = math.radians(119.4)
        E.cam(f, c, c + Vector((math.cos(g), math.sin(g), -.002)) * 2, 68, (n - c).length - .06, 16); A.olhar(f, c + Vector((math.sin(g), -math.cos(g), .02)) * lado)
    E.exposicao([(0, 1.0), (167, 1.0)]); E.corta(*range(Q0, Q0 + 5))
