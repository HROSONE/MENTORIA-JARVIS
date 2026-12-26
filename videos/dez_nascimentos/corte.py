#!/usr/bin/env python3
"""Corte da narração: python3 corte.py <bruto.wav 48k mono float> <segs.json> <voz.wav> <cortes.json>
Cada item da lista é um trecho falado (número em segs.json) da MELHOR tentativa, seguido da pausa até o próximo.
Nada é acelerado nem limpo: só escolha de tentativa, pausa e volume."""
import sys, json, subprocess, numpy as np
SR = 48000
v, f, p, a = .20, .38, .62, 1.15      # pausas: vírgula, frase, parágrafo, troca de animal
# (trecho, pausa depois[, início, fim]) — início/fim só quando a repetição está grudada no mesmo trecho
L = [(0, f), (1, p), (3, f), (5, p),
     (7, f), (8, f), (9, p), (11, f), (13, p), (15, f), (17, a),
     # 10 girafa
     (18, v), (19, f), (20, p), (21, f), (24, p), (25, p), (27, f), (29, p), (30, f), (31, v), (32, p), (33, f), (36, p), (37, f), (38, a),
     # 9 cavalo-marinho
     (39, f), (41, p), (42, f), (43, p), (44, f), (45, f), (46, p), (47, p), (48, f), (51, p), (54, f), (55, f), (56, a),
     # 8 kiwi
     (57, p), (58, f), (59, p), (60, f), (61, p), (63, f), (64, f), (65, f), (66, p), (69, f), (70, f), (72, f), (73, p), (74, a),
     # 7 canguru
     (75, f), (76, f), (78, f), (81, p), (82, f), (83, v), (84, p), (86, p), (88, f), (91, f), (92, p), (94, f), (95, p), (100, f), (102, f), (103, p, 385.02, None), (105, v), (106, a),
     # 6 tatu
     (107, p), (108, f), (109, p), (111, f), (113, f), (114, v), (115, p), (118, f), (119, v), (120, p), (121, f), (124, f), (128, p), (129, f), (130, f), (132, f), (134, p), (135, f), (136, a),
     # 5 rã de incubação gástrica
     (139, p), (141, f), (143, p), (144, p), (145, f), (146, f), (147, f), (148, p), (149, f), (150, p), (152, f), (153, p), (154, f), (155, p), (157, f), (160, f), (163, p), (166, f), (167, a),
     # 4 tsé-tsé
     (169, p), (170, f), (171, f), (172, p), (173, p), (179, p), (180, f), (182, p), (184, v), (185, f), (187, p, 669.03, 673.10), (187, a, 675.55, 680.20),
     # 3 mangona
     (188, p), (189, f), (191, p), (192, f), (193, p), (194, f), (195, p), (196, f), (197, p), (200, f), (201, f), (203, p, 732.80, 735.32), (205, f), (206, p), (207, f), (212, p), (213, f), (214, f), (217, p), (218, f), (219, a),
     # 2 rã de Suriname
     (220, p), (221, f), (224, p), (227, f), (228, p), (229, f), (230, f), (231, f), (232, p), (233, p), (234, f), (235, f), (237, v), (238, p), (242, 1.3), (243, f), (244, f), (245, p), (246, 2.6),
     (247, .55), (248, .55), (249, f), (253, p), (255, f), (256, p), (257, p), (259, a),
     # 1 pulgão
     (261, f), (264, p), (266, f), (267, f), (269, p), (270, f), (271, p), (272, p), (275, p), (276, f), (277, p), (281, f), (282, p), (283, f), (284, p), (287, p), (291, f), (292, 1.2)]
def ler(q): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', q, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
if __name__ == '__main__':
    x = ler(sys.argv[1]); S = json.load(open(sys.argv[2]))['S']; PRE, POS = .10, .17
    # som da sala: o trecho parado mais quieto, para a pausa não virar silêncio digital
    vaos = [(S[k][1] + .4, S[k + 1][0] - .4) for k in range(len(S) - 1) if S[k + 1][0] - S[k][1] > 2.2]
    ta, tb = min(vaos, key=lambda q: float(np.sqrt((x[int(q[0] * SR):int(q[1] * SR)] ** 2).mean()))); sala = x[int(ta * SR):int(tb * SR)]
    pecas, C, t = [], [], .35
    for it in L:
        k, pausa = it[0], it[1]; i0 = it[2] if len(it) > 2 and it[2] else S[k][0]; i1 = it[3] if len(it) > 3 and it[3] else S[k][1]
        ant = S[k - 1][1] if k and i0 == S[k][0] else i0 - .05; prox = S[k + 1][0] if k + 1 < len(S) and i1 == S[k][1] else i1 + .2
        pre = min(PRE, max(.02, (i0 - ant) * .6)); pos = min(POS, max(.03, (prox - i1) * .6))
        y = x[int((i0 - pre) * SR):int((i1 + pos) * SR)].copy(); fi, fo = int(min(pre, .03) * SR), int(min(pos, .09) * SR)
        y[:fi] *= np.sin(np.linspace(0, np.pi / 2, fi)) ** 2; y[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
        pecas.append((t - pre, y)); C.append({'trecho': k, 'de': round(i0, 3), 'ate': round(i1, 3), 't0': round(t, 3), 't1': round(t + i1 - i0, 3)}); t += i1 - i0 + pausa
    n = int(t * SR); o = np.zeros(n, np.float32); m = np.zeros(n, np.float32)
    for q, y in pecas: i = int(q * SR); o[i:i + len(y)] += y[:n - i]; m[i:i + len(y)] = 1
    r = np.zeros(n + len(sala), np.float32); c = int(.25 * SR); w = np.ones(len(sala), np.float32); w[:c] = np.sin(np.linspace(0, np.pi / 2, c)); w[-c:] = np.cos(np.linspace(0, np.pi / 2, c)); i = 0
    while i < n: r[i:i + len(sala)] += sala * w; i += len(sala) - c
    m = np.convolve(m, np.ones(960) / 960, 'same'); o += r[:n] * (1 - np.clip(m, 0, 1))
    g = .84 / np.abs(o).max(); o *= g   # só abaixa, por igual: tira os picos do limite sem apertar a voz
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', sys.argv[3]], input=o.astype(np.float32).tobytes()); json.dump({'fim': round(t, 3), 'ganho': float(g), 'C': C}, open(sys.argv[4], 'w'))
    print(f'{len(L)} trechos, {t:.1f} s ({int(t // 60)}min{int(t % 60):02d}), sala {ta:.1f}-{tb:.1f}, ganho {20 * np.log10(g):.1f} dB')
