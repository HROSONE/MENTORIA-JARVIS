"""linha do tempo presa à voz: cada cena começa numa palavra (índice em voz/palavras.json). Trocou a voz? rode de novo e tudo se ajusta"""
import json
P = json.load(open('voz/palavras.json')); W = P['P']; FPS = 30
def acha(frase, k=0):
    f = frase.lower().split(); L = [w[0].lower().strip('.,') for w in W]; return [i for i in range(len(L)) if L[i:i + len(f)] == f][k]
C = [('t1', 0)] + [(f't{k + 2}', acha(f)) for k, f in enumerate(('e ela nem', 'em 1925', 'ele leu', 'que a torre', 'aí ele mandou', 'chamou os', 'pra uma', 'num hotel', 'e falou:', 'como sucata', 'mas ninguém', 'um deles', 'e pagou', 'o golpista', 'todo dia', 'e nada', 'porque o', 'sabe o', 'voltou e', 'dessa vez', 'e ele fugiu', 'lá ele', 'tem gente', 'de o maior'))]
ini = [max(0, W[i][1] - .06) if i else 0 for _, i in C]; q = [round(t * FPS) for t in ini] + [round(P['dur'] * FPS)]
out = {c: dict(q0=q[k], n=q[k + 1] - q[k], t0=q[k] / FPS, w={}) for k, (c, _) in enumerate(C)}
for k, (c, i) in enumerate(C):
    j = C[k + 1][1] if k + 1 < len(C) else len(W); out[c]['w'] = [(w[0], round((w[1] - out[c]['t0']) * FPS)) for w in W[i:j]]
json.dump(dict(cenas=out, total=q[-1]), open('linha.json', 'w'), ensure_ascii=False, indent=0); [print(c, v['n'], v['w']) for c, v in out.items()]; print(q[-1])
