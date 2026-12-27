#!/usr/bin/env python3
"""RITMO de um vídeo longo: python3 core/ritmo.py pasta [pasta2 ...]   (lê pasta/linha.json)
Mede cortes por minuto e plano parado, e reprova o que passar dos limites de ESTILO.md ("Ritmo que prende").
Roda ANTES do render: consertar plano comprido na linha do tempo custa segundos, depois do render custa horas.
O corte é só metade do ritmo: a outra metade é a NOVIDADE (algo que muda a história), que nenhum script mede. Ver a tabela de batidas em ESTILO.md."""
import json, sys, os, statistics as st
LIM = [(0, 30, 2.5, 4.0), (30, 60, 3.0, 5.0), (60, 1e9, 4.0, 7.0)]   # de, até, média máxima do plano (s), plano mais longo permitido (s)
def planos(p):
    J = json.load(open(os.path.join(p, 'linha.json'))); C = (J.get('cenas') or J.get('planos')) if isinstance(J, dict) else J; O = []
    for i, c in enumerate(C):
        a, b = (c['f0'] / 24, (c['f0'] + c['nq']) / 24) if 'f0' in c else (c['t0'], c.get('t1') or C[i + 1]['t0'])
        O.append((c.get('n') or c.get('id') or c.get('src') or str(i), a, b))
    return O
def tempo(t): return f'{int(t // 60)}:{int(t % 60):02d}'
ruim = 0
for p in sys.argv[1:]:
    O = planos(p); fim = max(b for _, _, b in O); d = [b - a for _, a, b in O]; m = lambda a, b: sum(a <= x < b for _, x, _ in O)
    print(f"\n{os.path.basename(p.rstrip('/'))}: {tempo(fim)}, {len(O)} planos, {len(O) / fim * 60:.0f} cortes/min, mediana {st.median(d):.1f} s | cortes em 0-30 s: {m(0, 30)}, em 30-60 s: {m(30, 60)}, de 1 a 3 min: {m(60, 180) / 2:.0f}/min")
    for de, ate, med, mx in LIM:
        T = [(n, a, b) for n, a, b in O if de <= a < min(ate, fim)]
        if not T: continue
        x = st.mean(b - a for _, a, b in T); L = [f'{n} {tempo(a)} ({b - a:.1f} s)' for n, a, b in T if b - a > mx + .05]
        if x > med or L: ruim = 1
        print(f"  {tempo(de)} a {tempo(min(ate, fim))}: média {x:.1f} s {'ok' if x <= med else f'LENTO (máx. {med})'}" + (f' | compridos: {", ".join(L[:9])}{" ..." if len(L) > 9 else ""}' if L else ''))
sys.exit(ruim)
