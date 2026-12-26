#!/usr/bin/env python3
"""LINHA DO TEMPO com a narração de verdade (14min24). Cada cena: id, segundo da narração limpa em que a fala dela começa e as pausas ATUADAS
(a voz para, a cena continua): [(segundo da narração em que a pausa entra, duração)]. Sem lista = pausa no fim da fala.
python3 tempos.py -> linha.json (cenas no tempo do filme) e pausas.json (para o som)"""
import json, os
AQ = os.path.dirname(os.path.abspath(__file__)); FIM = 864.5
P = [('a1', 0.0, [(0.0, 1.0)]), ('a2', 3.4), ('a3', 6.5), ('a4', 11.7), ('a5', 14.95, .9), ('a6', 16.7, 1.6), ('a8', 21.6, .5), ('a9', 26.9), ('a10', 30.3),
 ('b1', 33.3, 1.6), ('b2', 38.9), ('b3', 41.1), ('b4', 49.3), ('b5', 54.9, 2.2), ('b6', 56.7), ('b7', 65.7), ('b8', 78.3), ('b9', 82.7), ('b10', 86.6), ('b11', 93.2), ('b12', 97.9), ('b13', 105.9), ('b14', 112.1, [(114.3, 1.5)]), ('b15', 117.6), ('b16', 121.2), ('b17', 128.4, 1.6),
 ('c1', 133.0, .6), ('c4', 137.5), ('c5', 141.8), ('c6', 151.7), ('c7', 161.6), ('c8', 166.6), ('c9', 174.9, 1.8), ('c10', 181.0), ('c11', 184.7), ('c12', 186.6, .8),
 ('d1', 192.3), ('d2', 201.8), ('d3', 205.6), ('d4', 209.6), ('d5', 214.7, [(223.6, 1.8)]), ('d6', 225.0, 3.0), ('d7', 230.7, [(230.7, 2.2)]),
 ('e1', 230.7, 1.5), ('e2', 232.9), ('e3', 241.3, .8), ('e4', 248.5), ('e5', 257.1, .8), ('e6', 262.4), ('e7', 269.4, 1.3), ('e8', 274.6), ('e9', 285.1, 1.2), ('e10', 291.9), ('e11', 294.2, 1.0),
 ('f1', 299.4), ('f2', 306.1), ('f3', 311.1), ('f4', 315.1), ('f5', 322.9, .8), ('f6', 326.9), ('f7a', 340.9), ('f7b', 344.4), ('f8', 346.2), ('f9', 351.5, 2.8), ('f10', 357.3),
 ('g1', 365.2, .8), ('g2', 368.7), ('g3', 377.0), ('g4', 382.4), ('g5', 392.2), ('g6', 401.9), ('g7', 404.6, 4.5), ('g8', 408.5), ('g9', 420.0), ('g10', 426.0),
 ('h1', 432.6), ('h2', 440.3, 2.4), ('h3', 444.6), ('h4', 453.1), ('h5', 463.0, .6), ('h6', 467.3, 1.5), ('h7', 475.2, 1.3),
 ('i1', 479.35, 1.0), ('i2', 484.0), ('i3', 486.9, 1.5), ('i4', 489.8), ('i5', 506.2), ('i6', 508.5), ('i7', 514.0), ('i8', 522.8, 2.4), ('i9', 530.0, 3.0), ('i10', 536.9, .8),
 ('j1', 545.4), ('j2', 550.1), ('j3', 561.2), ('j4', 566.7), ('j5', 571.1), ('j6', 589.7), ('j7', 595.8, 1.0),
 ('k1', 603.0, 1.0), ('k2', 607.8), ('k3', 611.9), ('k4', 614.3, 1.2), ('k5', 619.5, .5), ('k6', 625.9, 1.0), ('k7', 630.2), ('k8', 633.7), ('k9', 640.7), ('k10', 649.0), ('k11', 661.2), ('k12', 668.6, 1.0), ('k13', 672.8, 1.5), ('k14', 682.2, 1.0), ('k15', 683.6), ('k16', 692.6), ('k17', 699.8, 1.5),
 ('l1', 708.9), ('l2', 712.4), ('l3', 717.9, .8), ('l4', 723.2), ('l5', 726.6), ('l6', 735.9), ('l7', 742.8, .8), ('l8a', 751.3), ('l8b', 753.9), ('l8c', 755.2), ('l8d', 756.45, 1.2), ('l9', 758.4, .6), ('l10', 765.6), ('l11', 774.3, 1.5), ('l12', 775.9, 2.4),
 ('m1', 778.2, 1.5), ('m2', 782.5, 1.0), ('m3', 789.1), ('m4', 792.2), ('m5', 796.0, 3.0), ('m6', 798.7, .5), ('m7', 810.1), ('m8', 822.7, 1.0), ('m9', 828.4, 8.0),
 ('n1', 829.9), ('n2', 830.8), ('n2b', 836.0), ('n3', 842.2, .8), ('n4', 850.7), ('n5', 853.3), ('n6', 862.9, 8.0)]
def monta():
    pausas, C, desl = [], [], 0.0; ini = [p[1] for p in P] + [FIM]
    for i, p in enumerate(P):
        v0, v1 = ini[i], ini[i + 1]; pa = p[2] if len(p) > 2 else []; pa = [(v1, pa)] if not isinstance(pa, list) else pa; d = sum(x[1] for x in pa); t0 = v0 + desl
        for v, k in pa: pausas.append([round(v, 3), k])
        desl += d; C.append(dict(id=p[0], t0=round(t0, 3), t1=round(v1 + desl, 3), v0=v0, v1=v1, fala=round(v1 - v0, 2), extra=d, pausa=[[round(v - v0 + sum(k2 for v2, k2 in pa if v2 < v), 2), k] for v, k in pa]))
    return C, pausas, FIM + desl
if __name__ == '__main__':
    C, pausas, fim = monta(); ant = json.load(open(AQ + '/quadros_v1.json'))                      # cena já montada guarda o comprimento em que foi atuada; a edição ajusta a velocidade
    for c in C: k = round((c['t1'] - c['t0'] + .4) * 24); c['precisa'] = k; c['n'] = max(k, ant.get(c['id'], 0))
    json.dump(dict(fim=round(fim, 2), cenas=C), open(AQ + '/linha.json', 'w'), indent=0); json.dump(pausas, open(AQ + '/pausas.json', 'w')); print(len(C), 'cenas', f'{int(fim // 60)}:{fim % 60:04.1f}', 'pausas', round(sum(p[1] for p in pausas), 1))
    print('mais curtas agora:', [(c['id'], c['precisa'], c['n'], round(c['n'] / c['precisa'], 2)) for c in C if c['n'] > c['precisa'] * 1.15]); print('esticadas:', [(c['id'], ant[c['id']], c['n']) for c in C if c['id'] in ant and c['n'] > ant[c['id']]]); print('faltam:', [(c['id'], c['n']) for c in C if c['id'] not in ant])
