"""Som do Short "A chave quebrou dentro" (sem narração, sem música), só com gravações reais CC0 (BigSoundBank e OpenGameArt):
- chave girando na fechadura: 0037 (fechadura de porta interna); força: 0616 (metal rangendo) baixo; a quebra: 1409 (estalo seco)
  + qubodupImpactMetal agudo + 1807 curtinho + grave curto; a cabeça saindo: 2425 (chaves e fechadura);
- pinça raspando: qubodupImpactMetal bem agudo e 0322 (metal arranhando) curto;
- buchas na caixa: 0445 (chaves na mão) abafado, que soa como pecinhas chacoalhando;
- maçarico: 0930 (maçarico de cartucho acendendo e chiando, Campingaz Soudogaz); plástico chiando: 0043 (spray) abafado e baixo;
- plástico mole encostando: impactsplat (OpenGameArt, CC0); relógio correndo: tiques metálicos agudos;
- os pinos caindo um a um quando o pedaço sai (tempos calculados do movimento em js/cena.js).
Uso: python3 sfx.py [saida.wav]"""
import sys
sys.path.insert(0, '../biblioteca3d/sons'); from mesa import Mesa, grave
O = '../biblioteca3d/sons/oga/'
METAL = O + 'qubodupImpactMetal.ogg'
DUR = 34.0
T_QUEBRA, T_ACENDE, T_ENCOSTA = 5.4, 14.35, 20.25
m = Mesa(DUR)

def tic(t, db=-22, vel=1.8, pan=0.0):
    m.por(METAL, t, db, vel=vel, hp=2200, lp=10000, pan=pan, espaco='quarto', seco=0.85)

# gancho: a bucha saindo, arrastando o pedaço de chave
m.por('0322', 0.05, -24, dur=2.0, lp=3500, ataque=0.3, soltura=0.5, espaco='quarto')
tic(0.9, -26); tic(1.6, -27)
m.passagem('1800', 2.3, dur=0.35, db=-24)
# a chave gira para o lado errado, força e quebra
m.por('0037', 2.9, -14, ini=0.12, dur=0.75, espaco='quarto')
m.por('0616', 3.9, -22, ini=3.0, dur=1.5, lp=4500, ataque=0.25, soltura=0.2, espaco='quarto')
m.silencio(T_QUEBRA - 0.12, T_QUEBRA)
m.evento(T_QUEBRA, [('1409', -9), (METAL, -12, {'vel': 1.5, 'hp': 1500}), ('1807', -16), ], espaco='quarto')
m.por(grave(70, 0.25, 12), T_QUEBRA, -14)
m.por('2425', 5.85, -20, ini=0.45, dur=0.9, ataque=0.05, soltura=0.3, espaco='quarto')
m.passagem('1796', 6.75, dur=0.4, db=-24)
# a pinça tenta duas vezes e escorrega
for a in (8.6, 9.95):
    tic(a + 0.55, -20, 2.2); tic(a + 0.8, -19, 2.4)
    m.por('0322', a + 0.85, -22, ini=0.4, dur=0.25, lp=8000, hp=800, espaco='quarto')
m.passagem('1800', 11.15, dur=0.4, db=-24)
# a mão pega uma bucha na caixinha
m.por('0445', 11.9, -22, ini=4.0, dur=0.9, lp=3200, hp=300, ataque=0.05, soltura=0.3, espaco='quarto')
m.por('0445', 13.1, -26, ini=9.0, dur=0.5, lp=3000, hp=300, ataque=0.03, soltura=0.2, espaco='quarto')
# o maçarico acende e chia; o plástico amolece
m.por('0930', T_ACENDE - 0.32, -10, ini=2.45, dur=4.9, ataque=0.005, soltura=0.4, espaco='quarto')
m.por('0043', 15.4, -30, ini=1.0, dur=3.4, lp=2600, hp=400, ataque=0.8, soltura=0.6)
m.passagem('1796', 18.95, dur=0.4, db=-24)
# a ponta mole encosta e é apertada no buraco
m.por(O + 'impactsplat03.ogg', T_ENCOSTA, -16, lp=5000, espaco='quarto')
m.por(O + 'squish_02.ogg', T_ENCOSTA + 0.2, -22, vel=0.8, lp=4000, espaco='quarto')
# raio X: o plástico entrando devagar no rasgo
m.por(O + 'squish_04.ogg', 22.0, -24, vel=0.6, lp=3500, espaco='quarto')
m.por(O + 'squish_05.ogg', 23.4, -25, vel=0.55, lp=3500, espaco='quarto')
# espera: chiado sumindo; o relógio corre
m.por('0043', 25.4, -32, ini=2.0, dur=1.3, lp=2000, hp=400, ataque=0.05, soltura=1.0)
t = 26.65
while t < 28.1: tic(t, -30, 3.0, 0.1); t += 0.11
# puxa: o pedaço desliza e os pinos caem um a um
m.por('0322', 28.95, -20, ini=0.1, dur=1.9, lp=4000, ataque=0.2, soltura=0.4, espaco='quarto')
for i, t in enumerate((29.57, 29.74, 29.9, 30.06, 30.23)): tic(t, -15, 1.6 + 0.1 * i)
m.passagem('1800', 30.95, dur=0.35, db=-24)
# sai (volta ao começo)
m.por('0322', 31.4, -26, dur=2.4, lp=3500, ataque=0.4, soltura=0.4, espaco='quarto')

m.finalizar(sys.argv[1] if len(sys.argv) > 1 else 'som.wav')
