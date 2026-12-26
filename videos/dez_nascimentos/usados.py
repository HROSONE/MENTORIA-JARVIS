# usados.json: quais quadros de cada cena 3D a edição realmente mostra (mesma conta do editor); render.js pula os outros
import json, math
L = json.load(open('linha.json')); NQ = json.load(open('quadros.json')); U = {}
for i, p in enumerate(L['planos']):
    if p['k'] != 'seq': continue
    n = NQ[p['src']]; disp = n - p['ini'] - 1; prec = (p['t1'] - p['t0']) * 30; v = min(p['vel'], disp / prec) if p.get('vel') else min(1, disp / prec); s = U.setdefault(p['src'], set())
    for f in range(math.floor(p['t0'] * 30) - 7, math.ceil(p['t1'] * 30) + 7):
        t = min(max(f / 30, p['t0']), p['t1'] - 1e-3); q = p['ini'] + math.floor((t - p['t0']) * 30 * max(0, v) + 1e-3); s.update(x for x in (q,) if 0 <= x < n); s.add(max(0, min(q, n - 1)))
U['ra_c'].add(20); U.setdefault('ra_a', set()).add(4)
json.dump({k: sorted(v) for k, v in U.items()}, open('usados.json', 'w'))
tot = sum(NQ[k] for k in U if not k.startswith('v_')); us = sum(len(v) for k, v in U.items() if not k.startswith('v_')); print('usa', us, 'de', tot); print({k: (len(v), NQ[k]) for k, v in U.items() if len(v) < NQ[k] * .9})
