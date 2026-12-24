# junta os tempos das palavras (whisper em partes) em palavras.json {"fim": s, "P": [[palavra, início, fim], ...]}. uso: python3 palavras.py <pasta com w*.json> <duração>
import json, glob, sys, os
W = [w for f in sorted(glob.glob(os.path.join(sys.argv[1], 'w[0-9].json'))) for w in json.load(open(f))]; o = []
for w, a, b, p in W:
    w = w.strip()
    if not w: continue
    if o and a < o[-1][1]: a = o[-1][1] + .01
    if o and o[-1][2] > a: o[-1][2] = a
    o.append([w, round(a, 3), round(max(b, a + .04), 3)])
json.dump({'fim': float(sys.argv[2]), 'P': o}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'palavras.json'), 'w'), ensure_ascii=False); print(len(o), 'palavras')
