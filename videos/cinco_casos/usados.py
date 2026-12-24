# usados.json: quais quadros de cada cena 3D a edição realmente mostra (mesma conta do quadroSeq do editor + fotos dos gráficos); render.js pula os outros
import json, math, re
L = json.load(open('linha.json')); NQ = json.load(open('quadros.json')); U = {}
for p in L['planos']:
    if p['k'] != 'seq': continue
    n = min(p.get('fim') or 10 ** 9, NQ[p['src']]); disp = n - p['ini'] - 1; prec = (p['t1'] - p['t0']) * 30; v = min(p['vel'], disp / prec) if p.get('vel') else min(1, disp / prec); s = U.setdefault(p['src'], set())
    for f in range(math.floor(p['t0'] * 30) - 16, math.ceil(p['t1'] * 30) + 16):          # folga para as trocas de plano
        q = p['ini'] + math.floor((f / 30 - p['t0']) * 30 * max(0, v) + 1e-3); s.update(max(0, min(NQ[p['src']] - 1, x)) for x in (q - 1, q, q + 1, max(p['ini'], min(q, n - 1))))
for a, b in re.findall(r"seq:([a-z0-9_]+):(\d+)", open('js/g_casos.js').read()): U.setdefault(a, set()).add(min(int(b), NQ[a] - 1))
json.dump({k: sorted(v) for k, v in U.items()}, open('usados.json', 'w'))
tot = sum(NQ.values()); us = sum(len(v) for v in U.values()); print('usa', us, 'de', tot); print('fora da edição:', sorted(set(NQ) - set(U)))
