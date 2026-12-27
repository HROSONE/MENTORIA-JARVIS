#!/usr/bin/env python3
# LINHA DO TEMPO: tempos da voz (palavras.json) + respiros (a ação continua sem fala) -> linha.json com início, fim e consulta de cada plano.
import json
J = json.load(open('palavras.json')); L = {i: (a, b) for i, a, b in J['L']}; P = J['P']; FPS = 24
RESPIRO = {0: .8, 4: .9, 8: .9}          # segundos de silêncio depois da fala i
def desl(t): return sum(v for i, v in RESPIRO.items() if L[i][1] <= t + .02)
def T(t): return t + desl(t)              # tempo da voz -> tempo do vídeo
def pal(i, texto, n=0):                   # início da n-ésima palavra que começa com o texto, dentro da fala i
    a, b = L[i]; c = [w for w in P if a - .02 <= w[1] < b and w[0].lower().strip(" ,.?'").startswith(texto)]; return T(c[n][1])
ini = lambda i: T(L[i][0])
C = [  # nome, cena, início
 ('a1', 'a1', 0), ('a2', 'a2', pal(0, 'sem') - .05),
 ('a3_1', 'a3&n=1', ini(1)), ('a3_2', 'a3&n=2', pal(1, 'tomar') - .08), ('a3_3', 'a3&n=3', pal(1, 'trabalhar') - .08), ('a3_4', 'a3&n=4', pal(1, 'almoçar') - .08), ('a3_5', 'a3&n=5', pal(1, 'dormir') - .10),
 ('a4', 'a4', pal(1, 'sem') - .05), ('a5', 'a5', pal(1, 'sem', 3) - .05), ('a6', 'a6', ini(2)), ('a7', 'a7', ini(3)), ('a9', 'a9', ini(5) - .02), ('a11', 'a11', ini(8) - .02), ('b1', 'b1', ini(9)),
 ('b2', 'b2', ini(10) - .02), ('b3', 'b3', ini(11) - .02), ('b4', 'b4', ini(12) - .02), ('b5', 'b5', ini(14) - .02), ('b6', 'b6', pal(16, 'outra') - .30), ('b7', 'b7', ini(17) - .02), ('b8', 'b8', ini(18) - .02), ('c1', 'c1', ini(19) - .02)]
q = lambda t: round(t * FPS)
O = []
for k, (n, c, a) in enumerate(C[:-1]):
    f0, f1 = q(a), q(C[k + 1][2]); d = (f1 - f0) / FPS; x = f'cena={c}&dur={d:.4f}'
    if n == 'a9': x += '&m=' + ','.join(f'{z - f0 / FPS:.2f}' for z in [pal(6, 'ar'), pal(6, 'água'), pal(6, 'comida'), pal(6, 'dia'), pal(6, 'canto'), pal(6, 'lugar'), pal(7, 'perde')])
    if n == 'a7': x += f'&bate={pal(4, "cabeça") - f0 / FPS + .15:.2f}'
    m = lambda *P: '&m=' + ','.join(f'{z - f0 / FPS:.2f}' for z in P)
    if n == 'b1': x += m(pal(9, 'cidade'), pal(9, 'cozinha'), pal(9, 'conserta'), pal(9, 'doentes'), pal(9, 'motor'), pal(9, 'ninguém'), pal(9, 'torneira'))
    if n == 'b5': x += m(ini(15), ini(16), pal(16, 'eletricidade'), pal(16, 'oxigênio'))
    if n == 'b8': x += m(pal(18, 'praia'), pal(18, 'muita'), pal(18, 'pesado'), pal(18, 'sabe'), pal(18, 'nariz'), pal(18, 'acostuma'))
    if n == 'b4': x += f'&abre={ini(12) - f0 / FPS + .55:.2f}&fecha={pal(13, "ideia") - f0 / FPS:.2f}'
    O.append({'n': n, 'f0': f0, 'nq': f1 - f0, 'q': x})
json.dump({'respiro': RESPIRO, 'cenas': O}, open('linha.json', 'w'), indent=0)
for o in O: print(o['n'], f"{o['f0']/FPS:.2f}", f"{o['nq']/FPS:.2f}s", o['q'])
print('fim', f"{(O[-1]['f0']+O[-1]['nq'])/FPS:.2f}")
