# quadros.json: quantos quadros cada cena 3D tem (pela duração em js/c_*.js, ou pelos arquivos já prontos)
import json, os, re, glob
Q = {m[0]: round(float(m[1]) * 30) for f in glob.glob('js/c_*.js') for m in re.findall(r'^  ([a-z0-9_]+): \{ dur: ([0-9.]+)', open(f).read(), re.M) if not m[0].startswith('teste')}
for d in glob.glob('midia/*/'):
    n = len(glob.glob(d + 'f*.jpg')); k = d.split('/')[1]
    if n and k not in Q: Q[k] = n
Q.update({f'mesa_caso{k}': 150 for k in range(1, 6)}); Q.setdefault('tribunal_eua', 180); Q.setdefault('tribunal_1935', 180)
json.dump(Q, open('quadros.json', 'w'), indent=0); print(len(Q), 'cenas', sum(Q.values()), 'quadros')
