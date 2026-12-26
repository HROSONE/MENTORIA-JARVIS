#!/usr/bin/env python3
"""Corte da narração: python3 corte.py <bruto.wav 48k mono> <segs.json> <voz.wav> <cortes.json>
Cada item é um trecho falado (número em segs.json) da melhor tentativa; (trecho, [(ini, fim), ...]) usa só esses pedaços, emendados com 12 ms de cruzamento.
As pausas entre trechos saem depois em ../cinco_casos/sem_pausas.py. 'PRETO' = 1 s de silêncio de verdade (microssono: a fala seguinte pergunta se a pessoa percebeu que o vídeo sumiu)."""
import sys, json, subprocess, numpy as np
SR = 48000; P = .30
# o whisper escondeu dezenas de recomeços ("num laboratório quatro homens saúda..."); esta lista já é a de depois do conferidor literal (../cinco_casos/confere_literal.py)
L = [2, 4, 5, 7, 8, 13, 14,
     16, 17, 19, 20, 21, 22, 23, 24, 30, 31, 32, 33, 34,
     # dia 1
     37, 38, 42, 44, 45, (47, [(141.12, 143.12)]), 50, 51, 52, 54, 56,
     # dia 2: "o Randy tinha dezessete anos e resolveu ficar acordado por onze dias" é a 3ª tentativa inteira
     60, 61, 62, 63, (68, [(200.44, 204.50)]), 69, (72, [(213.32, 214.74)]), 75, 84, 85, 86, 87, 88, 89, 90, 91, 'PRETO', 93, 94, (96, [(292.10, 293.34)]), 97, 98, 99, 100,
     # dia 3: 111 a 113 são o Henrizinho errando o trava-língua
     101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115,
     (117, [(358.84, 360.86)]),                       # "uma revisão junta vinte e um estudos"; cortado "com mais de sessenta pessoas" (eram 760, vai na tela)
     (119, [(364.02, 364.53), (365.415, 366.92)]),     # "e o caminho | costuma ser bem parecido"
     120, 123, 126, 127, 128, 129,
     # dia 4
     130, 131, 132, 133, 134, 135, 136, 137, (138, [(425.24, 426.46), (428.54, 429.74)]), 141, 142, 144, 145, (146, [(450.28, 453.52)]), 147, 148, 149, 150, (153, [(471.00, 473.02)]), (156, [(476.18, 477.56)]), 157,
     # dia 5
     160, 161, 162, 163, 167, 168, (171, [(517.36, 518.00), (520.06, 522.72)]), 172, 173, 175, 176, (177, [(542.12, 545.86)]), 178, 179, 182, 184, 185, 187,
     # dia 6
     (189, [(582.42, 585.92)]), 190, 191, 193, 196, 199, 200, 203, (207, [(634.98, 636.90)]), 210, 211, 213, 215, 216, 217, 218, 219, (220, [(680.00, 682.32)]), 221, 223, 224,
     # dia 7
     226, 227, 228, 230, 231, 235, 236, 237, 238, 239, 240, 241, 242, 243, 244, 246, (247, [(765.60, 767.14)]), 248, 250, 252, 254, 255, 257, 258, 260, 261, 262, 263,
     # depois
     265, 274, 275, 276, 277, 278, 279, 280, 282, 283, 284, (288, [(894.40, 896.52)]), 289, 290, 291, 292, 293,
     (297, [(926.56, 927.78)]),                       # "Henrizinho, dá boa noite"
     (296, [(923.26, 925.17), (929.25, 930.12)]),     # "e você passou o vídeo inteiro vendo o que | o sono faz"
     299, (300, [(941.66, 943.00)]), (301, [(944.80, 946.00), (947.90, 950.30)]), 303, 304, 305, 306, 307, 308]
def ler(q): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', q, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
if __name__ == '__main__':
    x = ler(sys.argv[1]); S = json.load(open(sys.argv[2]))['S']; PRE, POS, X = .10, .17, int(.012 * SR); pecas, C, t, PR = [], [], .20, []
    for it in L:
        if it == 'PRETO': t += .15; PR.append([round(t, 3), round(t + 1.0, 3)]); t += 1.0; continue
        k, J = (it, [tuple(S[it])]) if isinstance(it, int) else it; livre = isinstance(it, int); i0, i1 = J[0][0], J[-1][1]
        pre = min(PRE, max(.02, (i0 - (S[k - 1][1] if k else 0)) * .6)) if livre else .015; pos = min(POS, max(.03, ((S[k + 1][0] if k + 1 < len(S) else i1 + .2) - i1) * .6)) if livre else .04
        y = None
        for n, (q0, q1) in enumerate(J):
            z = x[int((q0 - (pre if n == 0 else 0)) * SR):int((q1 + (pos if n == len(J) - 1 else 0)) * SR)].copy()
            if y is None: y = z
            else: r = np.linspace(0, np.pi / 2, X); y[-X:] = y[-X:] * np.cos(r) + z[:X] * np.sin(r); y = np.concatenate([y, z[X:]])
        fi, fo = int(min(pre, .03) * SR), int(min(pos, .09) * SR); y[:fi] *= np.sin(np.linspace(0, np.pi / 2, fi)) ** 2; y[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
        d = len(y) / SR - pre - pos; pecas.append((t - pre, y)); C.append({'trecho': k, 'J': [[round(a, 3), round(b, 3)] for a, b in J], 't0': round(t, 3), 't1': round(t + d, 3)}); t += d + P
    n = int(t * SR); o = np.zeros(n, np.float32)
    for q, y in pecas: i = int(q * SR); o[i:i + len(y)] += y[:n - i]
    g = min(1, .84 / np.abs(o).max()); o *= g    # só abaixa, por igual: voz sem limpeza
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', sys.argv[3]], input=o.astype(np.float32).tobytes()); json.dump({'fim': round(t, 3), 'ganho': float(g), 'C': C, 'preto': PR}, open(sys.argv[4], 'w'))
    print(f'{len(L)} trechos, {t:.1f} s ({int(t // 60)}min{int(t % 60):02d}), ganho {20 * np.log10(g):.1f} dB, preto {PR}')
