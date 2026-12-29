#!/usr/bin/env python3
"""Quantos quadros de cada cena a edição usa com esta voz: python3 folgas.py falas.json voz.wav alvo_segundos saida.json [pasta_seg]"""
import sys, json, os
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); fal, voz, alvo, sai = sys.argv[1:5]; seg = sys.argv[5] if len(sys.argv) > 5 else 'x'
s = open(AQ + '/monta.py').read(); sys.argv = ['m', 'x', 'x', 'x', 'x', '--voz', fal, voz, '--alvo', alvo]; __file__ = AQ + '/monta.py'; exec(s[:s.index('T, t = {}, 0')])
C = {c: min(N[c], round(DUR[c] * 24 / FAT.get(c, 1)) + 8) for c in DUR}
for c, L in RELANCE.items():
    for em, d, de, ss in L: C[de] = min(N[de], max(C[de], round((ss + d) * 24) + 2))
json.dump(C, open(sai, 'w')); v = {c: DUR[c] - (F[c][1] - F[c][0] if c in F else 0) for c in DUR}; x = sorted(v.values())
print('total', round(sum(DUR.values()), 1), 'quadros', sum(C.values()), 'de', sum(N.values()), '| folga média', round(sum(x) / 77, 2), 'maior', round(x[-1], 1), '| câmera lenta em', [c for c in FAT if FAT[c] > 1.03], '| falta imagem', [c for c in F if DUR[c] < F[c][1] - F[c][0] + .1])
