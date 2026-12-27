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
 ('b2', 'b2', ini(10) - .02), ('b3', 'b3', ini(11) - .02), ('b4', 'b4', ini(12) - .02), ('b5', 'b5', ini(14) - .02), ('b6', 'b6', pal(16, 'outra') - .30), ('b7', 'b7', ini(17) - .02), ('b8', 'b8', ini(18) - .02), ('c1_1', 'c1&n=1', ini(19) - .02), ('c1_2', 'c1&n=2', ini(20) - .02), ('c1_3', 'c1&n=3', pal(20, 'máquina') - .22),
 ('c2_1', 'c2&n=1', ini(21) - .02), ('c2_2', 'c2&n=2', ini(23) - .02), ('c2_3', 'c2&n=3', pal(23, 'fecha') - .08), ('c2_4', 'c2&n=4', pal(23, 'passa') - .04), ('c2_5', 'c2&n=5', pal(23, 'enx') - .10), ('c2_6', 'c2&n=6', pal(23, 'é') - .03),
 ('c2_8', 'c2&n=8', ini(24) - .02), ('c2_7', 'c2&n=7', pal(24, 'lá') - .05), ('c5_1', 'c5&n=1', ini(25) - .02), ('c5_2', 'c5&n=2', ini(26) - .02), ('c6', 'c6', ini(27) - .02), ('d1', 'd1', ini(28) - .02),
 ('d2_1', 'd2&n=1', ini(30) - .02), ('d2_2', 'd2&n=2', pal(30, 'olha') - .10), ('d2_3', 'd2&n=3', pal(31, 'eles') - .10), ('d3_1', 'd3&n=1', ini(32) - .04), ('d3_2', 'd3&n=2', ini(33) - .04), ('d3_3', 'd3&n=3', pal(33, 'você') - .04), ('d5', 'd5', ini(34) - .02),
 ('d6_1', 'd6&n=1', ini(35) - .04), ('d6_2', 'd6&n=2', ini(36) - .06), ('d6_3', 'd6&n=3', pal(36, 'repente') - .12), ('d6_4', 'd6&n=4', pal(36, 'pão', 1) - .08), ('d6_5', 'd6&n=5', ini(37) - .02), ('d9_1', 'd9&n=1', ini(38) - .02), ('d9_2', 'd9&n=2', ini(39) - .04), ('d9_3', 'd9&n=3', pal(39, 'mas') - .10), ('d11', 'd11', ini(40) - .06),
 ('d12_1', 'd12&n=1', ini(41) - .04), ('d12_2', 'd12&n=2', ini(42) - .04), ('e1', 'e1', ini(43) - .02),
 ('e2_1', 'e2&n=1', ini(44) - .02), ('e2_2', 'e2&n=2', pal(44, 'são') - .30), ('e2_3', 'e2&n=3', pal(44, 'seis', 1) - .06), ('e2_4', 'e2&n=4', pal(44, 'mais') - .04), ('e2_5', 'e2&n=5', pal(44, 'mais', 1) - .04), ('e2_6', 'e2&n=6', pal(44, 'sábado') - .06),
 ('e3_1', 'e3&n=1', pal(44, 'você') - .04), ('e3_2', 'e3&n=2', ini(45) - .02), ('e3_3', 'e3&n=3', ini(47) - .10), ('e3_4', 'e3&n=4', ini(48) - .02), ('e4_1', 'e4&n=1', ini(49) - .04), ('e4_2', 'e4&n=2', pal(49, 'tem', 1) - .06), ('e5', 'e5', ini(50) - .02),
 ('f1', 'f1', ini(51) - .02), ('f2_1', 'f2&n=1', ini(53) - .02), ('f2_2', 'f2&n=2', ini(54) - .02), ('f2_3', 'f2&n=3', pal(55, 'ninguém') - .06),
 ('f4_1', 'f4&n=1', ini(56) - .02), ('f4_2', 'f4&n=2', ini(57) - .02), ('f4_3', 'f4&n=3', ini(58) - .02), ('f5', 'f5', pal(58, 'porque') - .04), ('c5_3', 'c5&n=3', pal(58, 'o', 1) - .04), ('f6', 'f6', ini(59) - .02), ('f7', 'f7', ini(60) - .02),
 ('f8', 'f8', ini(61) - .02), ('f9_1', 'f9&n=1', ini(62) - .02), ('f9_2', 'f9&n=2', pal(62, 'e') - .04), ('f9_3', 'f9&n=3', ini(63) - .02),
 ('g1', 'g1', ini(64) - .02), ('g2', 'g2', ini(65) - .02), ('g3_1', '=c2_1', pal(65, 'por') - .04), ('g3_2', '=f5', pal(65, 'por', 1) - .04), ('g3_3', '=a7', pal(65, 'por', 2) - .04),
 ('g4_1', 'g4&n=1', ini(66) - .02), ('g4_2', 'g4&n=2', ini(67) - .02), ('g4_3', 'g4&n=3', pal(67, 'pergunta', 1) - .04), ('g5', 'g5', pal(67, 'só') - .04), ('g6_1', 'g6&n=1', ini(68) - .02), ('g6_2', 'g6&n=2', pal(68, 'será') - .06),
 ('g7_1', 'g7&n=1', ini(70) - .02), ('g7_2', 'g7&n=2', pal(70, 'o') - .06), ('g8_1', 'f4&n=1&p=2', ini(71) - .02), ('g8_2', 'g8&n=1', ini(72) - .02), ('g8_3', 'd12&n=1&p=2', ini(73) - .02), ('g8_4', 'g8&n=2', pal(73, 'deita') - .10), ('g9', 'g9', pal(73, 'e') - .04),
 ('FIM', 'g9', ini(75) - .02)]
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
    if n == 'c1_3': x += m(pal(20, 'tira'), pal(20, 'água', 1))
    if n == 'c2_1': x += m(pal(21, '10'), ini(22) - .05)
    if n == 'c2_7': x += f'&corta={pal(24, "não") - f0 / FPS:.2f}'
    if n == 'c5_2': x += m(pal(26, 'barulho') - .1, pal(26, 'ninguém') + .1)
    if n == 'd2_2': x += '&olha=.45'
    if n == 'd9_3': x += m(pal(39, 'responder'), pal(39, 'oi'))
    if n == 'd11': x += m(pal(40, 'mel'), pal(40, 'tudo'))
    if n == 'd12_1': x += m(pal(41, 'dobra'), pal(41, 'guarda'), pal(41, 'agora'))
    if n == 'd12_2': x += m(pal(42, 'peraí'), pal(42, 'dia'))
    if n == 'd5': x += m(pal(34, 'fruta'), pal(34, 'verdura'), pal(34, 'leite'), pal(34, 'semanas'), pal(34, 'acaba'), pal(34, 'congelado'), pal(34, 'lata'))
    if n == 'c6': x += m(pal(27, 'ar'), pal(27, 'água'), pal(27, 'motor'), pal(27, 'por'), pal(27, 'dia') - .3)
    if n == 'b4': x += f'&abre={ini(12) - f0 / FPS + .55:.2f}&fecha={pal(13, "ideia") - f0 / FPS:.2f}'
    if n == 'e1': x += m(pal(43, 'perde'))
    if n == 'e2_1': x += m(pal(44, 'sol'), pal(44, 'noite') + .15)
    if n == 'e2_6': x += m(pal(44, 'sábado'), pal(44, 'domingo'), pal(44, 'natal'))
    if n == 'e3_1': x += m(pal(44, 'café'), pal(44, 'jantar'))
    if n == 'e3_2': x += m(ini(46) + .35)
    if n == 'e3_3': x += m(pal(47, 'curry'), pal(47, 'quarta'), pal(47, 'peixe'), pal(47, 'sexta'), pal(47, 'carne'), pal(47, 'domingo'))
    if n == 'e4_1': x += m(pal(49, 'baralho'), pal(49, 'videogame'), pal(49, 'livro'))
    if n == 'e4_2': x += m(pal(49, 'corredor') - .70)
    if n == 'e5': x += m(pal(50, 'você'), pal(50, 'cansado'), pal(50, 'gente'))
    if n == 'f1': x += m(pal(52, 'nove'), pal(52, 'uma'), pal(52, 'três'))
    if n == 'f2_1': x += m(pal(53, 'colchão'), pal(53, 'cortina'))
    if n == 'f2_2': x += m(pal(54, 'só'), pal(54, 'resto'), pal(55, 'fechou'))
    if n == 'f2_3': x += m(pal(55, 'máquina'), pal(55, 'deita'), pal(55, 'fecha'), pal(55, 'acorda'))
    if n == 'f4_2': x += m(pal(57, 'ganhou'))
    if n == 'f4_3': x += m(pal(58, 'baixinho'))
    if n == 'f5': x += m(pal(58, 'derrubar'), pal(58, 'só'))
    if n == 'c5_3': x += '&m=.10,9'
    if n == 'f6': x += m(pal(59, '70'), pal(59, 'tédio'), pal(59, '30'), pal(59, 'adrenalina'), pal(59, 'pura'))
    if n == 'f7': x += m(pal(60, 'noite'), pal(60, 'acorda'), pal(60, 'gritando'))
    if n == 'f9_1': x += m(pal(62, 'umas'), pal(62, 'anestesia'))
    if n == 'f9_2': x += m(pal(62, 'mesa'), pal(62, 'almoçam'), pal(62, 'virar'), pal(62, 'operação'))
    if n == 'f9_3': x += m(pal(63, 'subir') - .15)
    if n == 'g2': x += m(pal(65, 'escondido'))
    if c[0] == '=': x = next(o['q'] for o in O if o['n'] == c[1:]) + '&limpa=1&desde=' + {'g3_1': '2.70', 'g3_2': '1.10', 'g3_3': '3.00'}[n]
    if n == 'g4_2': x += m(pal(67, 'não'))
    if n == 'g4_3': x += m(pal(67, 'também'))
    if n == 'g5': x += m(pal(67, 'sabe', 1))
    if n == 'g6_1': x += m(pal(68, 'encosta'), pal(68, 'gelado'))
    if n == 'g6_2': x += m(pal(69, 'pistas'))
    if n == 'g7_2': x += m(pal(70, 'trabalha'), pal(70, 'viaja'), pal(70, 'aniver'), pal(70, 'passa'))
    if n == 'g8_3': x += m(pal(73, 'dobra'), pal(73, 'guarda'), pal(73, 'deita') + .4)
    if n == 'g8_4': x += m(pal(73, 'puxa'))
    if n == 'g9': x += m(pal(74, 'sabem'), pal(74, 'o', 1) - .1)
    O.append({'n': n, 'f0': f0, 'nq': f1 - f0, 'q': x})
json.dump({'respiro': RESPIRO, 'cenas': O}, open('linha.json', 'w'), indent=0)
for o in O: print(o['n'], f"{o['f0']/FPS:.2f}", f"{o['nq']/FPS:.2f}s", o['q'])
print('fim', f"{(O[-1]['f0']+O[-1]['nq'])/FPS:.2f}")
