#!/usr/bin/env python3
"""Corte da narração: python3 corte.py <bruto.wav 48k mono float> <segs.json> <voz.wav> <cortes.json>
Cada item é um trecho falado (número em segs.json) da MELHOR tentativa + a pausa até o próximo. Voz sem limpeza e sem acelerar.
(trecho, pausa) ou (trecho, pausa, [(ini, fim), ...]): só esses pedaços, emendados com 12 ms de cruzamento."""
import sys, json, subprocess, numpy as np
SR = 48000
v, f, p, a = .20, .38, .62, 1.15      # pausas: vírgula, frase, parágrafo, troca de caso
# 7: começa na segunda tentativa (a primeira para em "até o final do ví..."); 134: tira 1 s de respiração
L = [(0, f), (1, p), (2, p), (3, p), (4, f), (5, p), (6, f), (7, p, [(32.50, 35.34)]), (14, p), (17, p), (20, p), (21, p), (22, v), (23, p), (25, a, [(99.52, 102.90)]),
     # 5 cobra
     (27, p), (32, f), (36, p), (40, f), (41, p), (42, p), (44, f), (45, p), (46, p), (47, f), (50, p), (51, f), (52, f), (53, f), (54, v), (56, p), (59, p), (61, p),
     (65, p), (66, p), (67, f), (68, f), (69, p, [(257.24, 258.90)]), (70, f), (74, p), (75, p),
     (77, f, [(288.70, 291.612), (291.858, 292.98)]),                                     # "duas buscas": foram várias, tirado o "duas"
     (78, p), (81, p), (82, p), (83, f), (84, p), (86, f), (88, a, [(331.10, 332.852)]),   # corta "que fez isso": não foi o papagaio
     # 4 papagaio
     (89, p), (93, f), (96, p), (97, f), (98, f), (99, p), (100, p), (101, f), (102, .75), (103, 1.0), (104, p), (106, v), (107, p), (108, p), (110, f), (111, v), (112, f), (113, v), (114, p),
     (115, f), (116, p), (117, f), (118, p), (121, f), (122, f), (123, p), (125, f), (126, p), (128, p), (129, f), (130, p, [(454.60, 455.92)]), (131, p), (133, f), (134, a, [(472.93, 474.85)]),
     # 3 dingo
     (139, p), (140, f), (144, p), (145, f), (148, f), (149, f), (150, p), (154, p), (156, f), (157, p, [(535.85, 538.08)]), (157, p, [(546.13, 548.48)]), (158, f), (159, p), (160, f), (161, p), (163, f), (164, p),
     (165, f), (166, f), (167, f), (168, p), (169, f), (170, f), (171, f), (172, p), (173, f), (174, f), (175, p), (179, p), (182, .8), (183, p), (184, v), (185, p), (186, f), (189, p),
     (190, f, [(668.40, 670.27)]),                                                         # corta "em 85": foi em 1988
     (192, p), (193, f), (195, p), (196, p), (198, f), (201, a),
     # 2 Besta
     (203, p), (204, f, [(719.60, 720.62), (834.675, 835.035), (720.935, 722.30)]),         # "seiscentos" vira "setecentos" com a palavra dita em (235)
     (205, f), (206, p), (207, p), (208, f), (209, f), (210, v), (211, p), (212, f), (213, f), (215, f), (216, p), (217, f), (219, v), (221, p), (222, f), (224, f), (225, p),
     (226, p), (228, f), (229, p), (230, p), (231, f), (233, p), (235, v), (236, 1.0), (237, p), (238, f), (239, f), (240, p), (242, f), (243, f), (244, p), (247, v), (248, f), (249, f), (250, p), (251, f), (253, a),
     # 1 tubarão
     (6, f, 'numero_um'), (257, p), (261, f), (262, f), (263, v), (264, p), (265, p), (266, v), (267, v), (268, p), (269, f), (270, f), (271, p),
     (274, f), (275, p), (276, f), (277, v), (278, p), (280, f), (281, p, [(982.75, 988.215), (995.725, 997.05)]),   # nome do Holmes da regravação (283)
     (284, f), (285, v), (286, f), (287, p), (288, f), (289, p, [(1012.65, 1014.30)]), (291, v), (292, p), (294, f), (295, p), (296, v), (297, v), (298, f), (299, p),
     (301, p), (302, f), (303, .10), (304, p), (306, v), (307, p), (308, v), (309, v), (310, f), (312, 2.0), (313, v), (314, f), (315, 1.0),
     (316, f), (317, p),                                                                  # fora (318): disse "estava vivo" no lugar de "estava morto"
     (319, v), (320, p), (321, v), (322, p), (324, f), (325, f), (327, p), (329, f), (330, p), (331, f), (332, p), (333, f), (334, v), (335, p), (336, f), (337, a),
     (338, f), (344, v), (345, f), (348, v), (349, p), (351, p), (352, 2.6)]
NUM1 = (27.915, 28.46)               # "número um", tirado de "Esse caso é o número um"
def ler(q): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', q, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
if __name__ == '__main__':
    x = ler(sys.argv[1]); S = json.load(open(sys.argv[2]))['S']; PRE, POS, X = .10, .17, int(.012 * SR)
    vaos = [(S[k][1] + .4, S[k + 1][0] - .4) for k in range(len(S) - 1) if S[k + 1][0] - S[k][1] > 2.2]   # som da sala para as pausas
    ta, tb = min(vaos, key=lambda q: float(np.sqrt((x[int(q[0] * SR):int(q[1] * SR)] ** 2).mean()))); sala = x[int(ta * SR):int(tb * SR)]
    pecas, C, t = [], [], .35
    for it in L:
        k, pausa = it[0], it[1]; J = it[2] if len(it) > 2 else [tuple(S[k])]; J = [NUM1] if J == 'numero_um' else J; i0, i1 = J[0][0], J[-1][1]; livre = len(it) == 2
        pre = min(PRE, max(.02, (i0 - (S[k - 1][1] if k else 0)) * .6)) if livre else .015; pos = min(POS, max(.03, ((S[k + 1][0] if k + 1 < len(S) else i1 + .2) - i1) * .6)) if livre else .05
        y = None
        for n, (q0, q1) in enumerate(J):
            z = x[int((q0 - (pre if n == 0 else 0)) * SR):int((q1 + (pos if n == len(J) - 1 else 0)) * SR)].copy()
            if y is None: y = z
            else: r = np.linspace(0, 1, X); y[-X:] = y[-X:] * np.cos(r * np.pi / 2) + z[:X] * np.sin(r * np.pi / 2); y = np.concatenate([y, z[X:]])
        fi, fo = int(min(pre, .03) * SR), int(min(pos, .09) * SR); y[:fi] *= np.sin(np.linspace(0, np.pi / 2, fi)) ** 2; y[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
        d = len(y) / SR - pre - pos; pecas.append((t - pre, y)); C.append({'trecho': k, 'de': round(i0, 3), 'ate': round(i1, 3), 't0': round(t, 3), 't1': round(t + d, 3)}); t += d + pausa
    n = int(t * SR); o = np.zeros(n, np.float32); m = np.zeros(n, np.float32)
    for q, y in pecas: i = int(q * SR); o[i:i + len(y)] += y[:n - i]; m[i:i + len(y)] = 1
    r = np.zeros(n + len(sala), np.float32); c = int(.25 * SR); w = np.ones(len(sala), np.float32); w[:c] = np.sin(np.linspace(0, np.pi / 2, c)); w[-c:] = np.cos(np.linspace(0, np.pi / 2, c)); i = 0
    while i < n: r[i:i + len(sala)] += sala * w; i += len(sala) - c
    m = np.convolve(m, np.ones(960) / 960, 'same'); o += r[:n] * (1 - np.clip(m, 0, 1))
    g = .84 / np.abs(o).max(); o *= g   # só abaixa, por igual
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', sys.argv[3]], input=o.astype(np.float32).tobytes()); json.dump({'fim': round(t, 3), 'ganho': float(g), 'C': C}, open(sys.argv[4], 'w'))
    print(f'{len(L)} trechos, {t:.1f} s ({int(t // 60)}min{int(t % 60):02d}), sala {ta:.1f}-{tb:.1f}, ganho {20 * np.log10(g):.1f} dB')
