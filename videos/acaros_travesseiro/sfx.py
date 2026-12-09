"""Som do Short "Tem bicho vivo dentro do teu travesseiro?" — o dono grava a narração por cima, então aqui só vai efeito real, BAIXO
(média -32 dB), sem música e sem cama sintetizada. Gravações CC0/domínio público da biblioteca (BigSoundBank em bsb/, Commons):
- mundo micro: ar quase parado (0146 vento, só o grave) e passinhos secos (0137 folhas, só o agudo, acelerado) — bem no fundo;
- quarto à noite: grilos de longe (1880) e respiração de quem dorme (2195), tique do relógio (qubodupImpactMetal agudo);
- balança: bipe real de relógio (2254) quando chega em 1,00 g; colchão: o ar sobe (0146) quando os pontos acendem;
- nariz por dentro: a mesma respiração abafada (2195, lp); espirro: duas puxadas de ar (2195) + Sneeze.ogg (Commons, CC0);
- máquina: motor (0856 compressor, só o grave) + água batendo no tambor (1519/1520 abafados) + bipe do painel;
- zíper da capa: 0322 (metal arranhando) agudo e mais lento; varal: mata com passarinhos (2749); dia: rua de longe (1286);
- troca do travesseiro: o velho voa (1800 whoosh) e o novo cai na cama (0576 lona caindo, abafado).
Tempos dos planos: PLANOS em js/cena.js. Uso: python3 sfx.py [saida.wav]"""
import sys
sys.path.insert(0, '../biblioteca3d/sons'); from mesa import Mesa
C = '../biblioteca3d/sons/commons/'; O = '../biblioteca3d/sons/oga/'
METAL = O + 'qubodupImpactMetal.ogg'
DUR = 91.0
m = Mesa(DUR)

MICRO = [(0, 12.0), (17.5, 22.5), (33.8, 35.5), (45.5, 55.0), (89.0, 91.0)]
for a, b in MICRO:                                                         # o "ar" do mundo micro e os passinhos dos ácaros
    m.por('0146', a, -17, ini=(10 + a) % 60, ate=b, lp=240, ataque=0.25, soltura=0.3, laco=True)
    m.por('0137', a, -29, ini=(a * 0.7) % 50, ate=b, vel=1.7, hp=2600, lp=9000, ataque=0.3, soltura=0.3, laco=True)

def tic(t, db=-34):
    m.por(METAL, t, db, vel=2.6, hp=3000, lp=11000, espaco='quarto', seco=0.8)

# quarto à noite: o menino dormindo (12-17.5), o higrômetro (22.5-31.5), a poeira subindo (55-57)
for a, b in [(12.0, 17.5), (22.5, 31.5), (55.0, 57.0)]:
    m.por('1880', a, -30, ini=20 + a, ate=b, lp=6000, hp=600, ataque=0.2, soltura=0.3, laco=True)
    m.por('2195', a, -27, ini=3.6, ate=b, vel=0.85, lp=2200, ataque=0.3, soltura=0.3, espaco='quarto', laco=True)
for t in range(23, 31): tic(t + 0.4)
m.por('0576', 55.2, -30, ini=0.95, dur=0.4, lp=1400, espaco='quarto')   # a cabeça vira no travesseiro e levanta poeira
# passagens suaves nos cortes de escala
for t in (12.0, 17.5, 33.8, 45.5):
    m.passagem('1800', t, dur=0.5, db=-30)

# estúdio (balança, colchão, travesseiro velho e corte): ar de sala bem baixo, para não ficar silêncio digital
for a, b in [(31.5, 33.8), (35.5, 45.5)]:
    m.por('0146', a, -27, ini=(50 + a) % 60, ate=b, lp=300, ataque=0.2, soltura=0.2, espaco='sala', laco=True)
# balança: chega a 1,00 g e bipa (32,3 s)
m.por('2254', 32.3, -22, espaco='quarto')
# colchão: os pontos acendem e o ar sobe
m.por('0146', 35.6, -26, ini=30, ate=38.8, lp=900, ataque=1.6, soltura=0.4)
# travesseiro velho / corte
m.passagem('1796', 41.4, dur=0.5, db=-28)

# nariz por dentro: respiração abafada que vai ficando mais pesada
m.por('2195', 57.0, -21, ini=0.2, ate=65.0, vel=0.9, lp=650, ataque=0.4, soltura=0.4, laco=True)

# espirro (65-69.5): duas puxadas de ar, um instante de silêncio e o ATCHIM com sala
m.por('2195', 66.05, -22, ini=3.9, dur=0.6, vel=1.3, lp=5000, espaco='quarto')
m.por('2195', 66.65, -20, ini=3.9, dur=0.5, vel=1.45, lp=5000, espaco='quarto')
m.por(C + 'Sneeze.ogg', 67.14, -15, espaco='quarto', seco=0.9)
m.por('2195', 68.3, -28, ini=5.2, dur=1.0, lp=3000, espaco='quarto')

# máquina de lavar (69.5-75.5): bipe do painel, motor e água batendo a cada volta
m.por('2254', 69.6, -26, espaco='sala'); m.por('2254', 69.85, -26, espaco='sala')
m.por('0856', 69.7, -28, ini=4, ate=75.5, lp=260, ataque=0.6, soltura=0.4, laco=True)
for k, t in enumerate([70.3, 71.5, 72.7, 73.9, 75.0]):
    m.por('1520' if k % 2 else '1519', t, -27, ini=0.05, dur=1.0, lp=1300, ataque=0.03, soltura=0.4, espaco='sala')

# capa com zíper (75.5-79): o cursor corre de 75,8 a 78,7 e trava no fim
m.por('0322', 75.8, -26, ini=0.15, ate=78.7, vel=0.68, hp=1800, lp=10000, ataque=0.15, soltura=0.15, espaco='quarto', laco=True)
m.por(METAL, 78.7, -30, vel=2.2, hp=2500, espaco='quarto')

# varal ao sol (79-82.5)
m.por('2749', 79.0, -29, ini=40, ate=82.5, hp=300, ataque=0.3, soltura=0.3)
# troca do travesseiro (82.5-85): o velho voa, o novo cai
m.passagem('1800', 82.95, dur=0.5, db=-26)
m.por('0576', 84.4, -24, ini=0.95, dur=0.45, lp=2400, espaco='quarto')
# quarto de dia, umidade baixando (85-89): rua de longe atrás da janela
m.por('1286', 82.5, -34, ini=10, ate=89.0, lp=1200, ataque=0.4, soltura=0.5)
m.passagem('1800', 89.0, dur=0.5, db=-30)

m.finalizar(sys.argv[1] if len(sys.argv) > 1 else 'som.wav', media=-32.0)
