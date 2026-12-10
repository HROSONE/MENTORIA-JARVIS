"""Som do Short "O que sobra de você" (58 s, sem narração, sem música), só com gravações reais (BigSoundBank e OpenGameArt) na mesa do canal.
- superfície (3-13 s): chuva com trovões (0740, 3115), grilos (1880), motor da retroescavadeira em marcha lenta (0291, mais lento),
  hidráulico chiando na descida (1486 filtrado), cintas rangendo (0616), baque do caixão no fundo (madeira + queda de corpo 2452 + grave curto);
- terra caindo na tampa (13-17 s): pisadas na lama (0495) e cascalho (1284) abafados, torrões batendo na madeira;
- debaixo da terra (17-58 s): chuva abafada lá em cima, estalos de brasa muito baixos (3322) quando as partes se desfazem,
  ossos estalando (0596, 1408, 1409) quando o esqueleto se desfaz, madeira do caixão cedendo (0616 lento), dentes assentando (pedra aguda);
- final: a chuva e o vento voltam quando a câmera sobe até a lápide.
Uso: python3 sfx.py [saida.wav]"""
import sys
sys.path.insert(0, '../biblioteca3d/sons')
from mesa import Mesa
O = '../biblioteca3d/sons/oga/'
MADEIRA, PEDRA = O + 'qubodupImpactWood.ogg', O + 'qubodupImpactStone.ogg'
DUR = 58.0
m = Mesa(DUR)

# ---------------------------------------------------------------- 0-3 s: gancho (debaixo da terra, tudo acelerado) e o rebobinar
m.por('3322', 0.0, -6, ini=8.0, dur=2.7, lp=5000, hp=300, ataque=0.3, soltura=0.3, espaco='sala')
m.por('0596', 0.2, -5, ini=10.0, dur=2.4, vel=1.3, lp=6000, soltura=0.3, espaco='sala')
m.por('0740', 0.0, -10, ini=22.0, dur=2.8, lp=800, soltura=0.4)                                   # chuva lá em cima, abafada
m.riser('0146', ate=2.95, dur=1.1, db=-10, vel=1.8)
m.por('1796', 2.65, -14, vel=0.8, espaco='vale')

# ---------------------------------------------------------------- 3-13 s: o enterro na chuva
m.por('0740', 2.95, -12, ini=20.0, ate=13.0, ataque=0.05, soltura=0.6, espaco='vale', laco=True)
m.por('1880', 2.95, -24, ini=30.0, ate=13.0, ataque=0.4, soltura=0.6, hp=900)
m.por('3115', 3.0, -6, ini=0.0, dur=9.0, soltura=2.0, espaco='vale')                 # trovão no clarão do corte
m.por('0291', 3.2, -19, vel=0.72, ate=13.0, lp=2500, ataque=1.0, soltura=0.8, laco=True, pan=-0.2, espaco='rua')
m.por('1486', 5.0, -27, ini=2.0, ate=12.6, lp=3000, hp=400, ataque=0.6, soltura=0.3, laco=True, pan=-0.15)
for t, ini in [(5.3, 10.0), (7.9, 25.0), (10.6, 40.0)]:
    m.por('0616', t, -24, ini=ini, dur=1.3, vel=0.9, lp=4000, ataque=0.15, soltura=0.4, espaco='rua')
m.evento(12.6, [(MADEIRA, -6, {'vel': 0.55}), ('2452', -8, {'vel': 0.8}), (PEDRA, -16, {'vel': 0.6})], espaco='sala', grave_=True)
m.por('0740', 8.0, -16, ini=60.0, ate=13.0, lp=1400, soltura=0.4, laco=True)            # dentro da cova a chuva soa abafada

# ---------------------------------------------------------------- 13-17 s: terra caindo na tampa
m.por('0740', 13.0, -20, ini=80.0, ate=17.2, lp=900, soltura=0.6, laco=True)
m.por('0495', 13.15, -12, ini=0.5, dur=3.8, lp=2200, ataque=0.1, soltura=0.6, espaco='sala')
m.por('1284', 13.3, -18, ini=3.0, dur=3.4, lp=1800, ataque=0.2, soltura=0.6)
for i, t in enumerate([13.35, 13.6, 13.82, 14.1, 14.32, 14.7, 15.05, 15.4, 15.9]):
    m.por(MADEIRA, t, -14 - i * 1.4, vel=0.8 + 0.05 * (i % 3), lp=2500, espaco='sala', pan=(i % 3 - 1) * 0.2)

# ---------------------------------------------------------------- 17-53 s: debaixo da terra, o tempo passando
m.por('0740', 17.0, -13, ini=22.0, ate=55.75, lp=750, ataque=0.8, soltura=0.8, laco=True)   # chuva distante lá em cima
m.por('0146', 17.0, -18, ini=20.0, ate=55.75, lp=380, ataque=1.0, soltura=0.8, laco=True)     # vento sobre a cova, ouvido pela terra
m.por('3322', 17.5, -27, ini=3.0, ate=53.0, lp=3000, hp=300, ataque=2.0, soltura=1.0, laco=True)   # brasa contínua, bem baixa
for t in [19.0, 24.0, 30.5, 33.5, 44.5]:
    m.por('3113', t, -16, lp=420, soltura=1.0)                                            # trovão abafado pela terra
for t0, t1 in [(21.5, 27), (27.5, 32), (32.5, 37), (37.5, 43)]:                           # estalos de brasa onde as partes somem
    m.por('3322', t0, -18, ini=(t0 * 3) % 25, ate=t1, lp=4500, hp=400, ataque=0.8, soltura=0.8)
for t in [21.0, 27.0, 32.0, 37.0, 43.0, 48.0]:                                           # passagem de tempo em cada corte
    m.por('1800', t - 0.25, -20, vel=0.7, lp=3000, espaco='sala')
m.por('0616', 44.0, -26, ini=55.0, dur=3.5, vel=0.6, lp=1500, ataque=0.5, soltura=0.8, espaco='sala')   # madeira cedendo
m.por('0596', 48.3, -17, ini=5.0, dur=4.4, vel=0.9, lp=5000, ataque=0.2, soltura=0.6, espaco='sala')    # ossos se desfazendo
for i, t in enumerate([48.8, 49.6, 50.5, 51.2]):
    m.por('1408' if i % 2 else '1409', t, -18 - i, vel=0.9, lp=6000, espaco='sala')
m.por('0616', 50.0, -24, ini=12.0, dur=2.5, vel=0.5, lp=1200, ataque=0.3, soltura=0.6, espaco='sala')   # tampa cedendo
for i, t in enumerate([52.1, 52.45, 52.7]):                                               # dentes assentando no fundo
    m.por(PEDRA, t, -20 - 3 * i, vel=2.2, hp=1500, lp=10000, espaco='sala')

# ---------------------------------------------------------------- 53-58 s: só os dentes; a câmera sobe até a lápide
m.por('1880', 55.75, -24, ini=120.0, ate=58.0, ataque=0.3, soltura=0.3, hp=900)
m.por('0740', 55.75, -12, ini=130.0, ate=58.0, ataque=0.05, soltura=0.3, espaco='vale', laco=True)
m.por('0146', 55.75, -24, ini=10.0, ate=58.0, ataque=0.3, soltura=0.3, lp=2500)
m.por('3115', 55.75, -7, ini=0.0, dur=2.25, lp=2000, soltura=0.4, espaco='vale')

m.finalizar(sys.argv[1] if len(sys.argv) > 1 else 'som.wav')
