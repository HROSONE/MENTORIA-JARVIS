# Som do Short "Bateria de sal grosso": só gravações reais do BigSoundBank (CC0), mixadas na mesa do canal. Sem música e sem narração.
# Os instantes seguem js/tempo.js.   python3 sfx.py [saida.wav] [duração]
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'biblioteca3d', 'sons'))
from mesa import Mesa

saida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'som.wav')
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 45.0
m = Mesa(DUR)
_por = m.por
m.por = lambda som, t, *a, **k: _por(som, t, *a, **k) if t < DUR - 0.05 else None   # versão curta (teste) ignora o resto
u1 = lambda clip: (clip - 0.45) / 0.45                       # plano 1: instante do clipe CMU -> tempo do vídeo

# ---------------------------------------------------------------- praia (0–5 s): mar, vento e a respiração pelos filtros
m.por('1446', 0, db=-21, ini=20, ate=min(DUR, 8), lp=3200, laco=True, ataque=0.05, soltura=0.4)        # ondas pequenas ao fundo
m.por('0146', 0, db=-38, ini=8, ate=min(DUR, 8), hp=250, lp=1800, laco=True, ataque=0.05, soltura=0.4)  # vento leve
# respiração DENTRO da máscara: perto e abafada (banda estreita, sala minúscula); no plano 2 fica mais longe
m.por('2195', 0, db=-9, ini=0.0, ate=2.5, hp=320, lp=2600, espaco='carro', ataque=0.02, soltura=0.15)
m.por('2195', 2.5, db=-22, ini=2.5, ate=min(DUR, 5.2), hp=320, lp=1500, espaco='carro', ataque=0.1, soltura=0.3)
# a pá entra no monte de sal (fundo do gesto) e sai cheia
m.por('1305', u1(0.98) - 0.05, db=-6, ini=1.15, dur=0.45, hp=500, ataque=0.005, soltura=0.12)
m.por('1305', u1(1.25) - 0.05, db=-12, ini=3.3, dur=0.35, hp=700, ataque=0.005, soltura=0.1)
# ---------------------------------------------------------------- plano 2: cristais caindo no pote de vidro
m.por('0201', 2.8, db=-10, ini=1.02, ate=4.35, hp=1100, ataque=0.03, soltura=0.35)                     # grãos crus despejados (corpo)
for k, t in enumerate([2.86, 2.95, 3.12, 3.4, 3.7, 4.05]):
    m.por('1335', t, db=-30 - 2 * k, hp=2500)                                                           # tilintar dos primeiros cristais no vidro
# ---------------------------------------------------------------- plano 3 (5–8 s): drone sobe; chicote para o laboratório
m.por('2195', 5, db=-26, ini=5, ate=min(DUR, 7.8), hp=320, lp=1400, espaco='carro', ataque=0.2, soltura=0.3)
m.por('1796', 7.62, db=-11, hp=200, ataque=0.005, soltura=0.08)                                     # whoosh do chicote
# ---------------------------------------------------------------- laboratório (8–39 s): o ar da capela de exaustão ao fundo
m.por('1032', 7.9, db=-31, ini=2, ate=min(DUR, 39), lp=1400, hp=90, laco=True, ataque=0.25, soltura=0.4)
# plano 4: sal entrando nos copos e dissolvendo
m.por('0201', 8.75, db=-10, ini=1.2, dur=0.8, hp=1300, ataque=0.03, soltura=0.25)
m.por('0201', 10.1, db=-11, ini=2.4, dur=0.8, hp=1300, ataque=0.03, soltura=0.25)
m.por('0651', 9.3, db=-22, ini=4, dur=1.6, hp=400, lp=5000, ataque=0.2, soltura=0.4)
# plano 5: cobre e prego na água; pontas de prova; bip do multímetro (0,80 V)
m.por('0651', 11.15, db=-14, ini=12, dur=0.7, hp=500, ataque=0.02, soltura=0.2)
for t in (12.35, 12.55): m.por('1735', t, db=-11, hp=600)
m.por('2254', 13.05, db=-9, hp=300)
# plano 6: três garras jacaré; a cada uma o visor sobe (bip)
for k, t in enumerate((15.1, 16.5, 17.9)):
    m.por('1735', t - 0.03, db=-7, hp=500)
    m.por('0613', t, db=-16, ini=2.0 + k * 0.7, dur=0.2, hp=900)
    m.por('2255' if k % 2 else '2254', t + 0.05, db=-9 + k, hp=300)
# plano 7: a última garra fecha no LED; o LED acende em silêncio (o ar da sala cai junto com a luz)
m.por('1735', 19.98, db=-6, hp=500)
m.por('0613', 20.0, db=-14, ini=4.1, dur=0.2, hp=900)
# plano 8: mergulho dentro do copo (bolhas abafadas)
m.por('1800', 21.85, db=-13, hp=150, ataque=0.005, soltura=0.1)
m.por('0150', 22.0, db=-7, ini=3, ate=min(DUR, 26.9), lp=1800, hp=120, ataque=0.15, soltura=0.4)
if DUR > 27: m.abafar(22.0, 26.8, lp=900, rampa=0.2)
# plano 9: a fonte de bancada: o botão gira (catraca) e liga
for k, t in enumerate((28.15, 28.35, 28.55, 28.75, 28.9)):
    m.por('0613', t, db=-17 + k, ini=6.0 + k * 0.4, dur=0.12, hp=1500)
m.por('0321', 29.0, db=-10, hp=200)
# planos 10–11: borbulhar forte nas barras (eletrólise) até desligar; alarme do detector de cloro
m.por('0149', 30.0, db=-13, ini=2, ate=min(DUR, 35.8), hp=250, lp=7000, ataque=0.5, soltura=0.4)
t = 31.5
while t < 37.5 and t < DUR:
    m.por('2254', t, db=-13, hp=400); t += 0.5
# plano 11: respiração rápida e perto dentro da máscara; desliga a fonte; a capela suga o gás
m.por('2195', 34.0, db=-8, ini=40, ate=min(DUR, 39), vel=1.3, hp=320, lp=2600, espaco='carro', ataque=0.05, soltura=0.3)
m.por('0026', 35.6, db=-9, ini=0.0, dur=0.5, hp=200)
m.por('1032', 35.8, db=-17, ini=8, ate=min(DUR, 38.6), lp=2500, hp=90, ataque=0.6, soltura=0.8)
# ---------------------------------------------------------------- fecho (39–45 s): salina ao pôr do sol, aves; volta ao quadro 0
m.por('0267', 39.0, db=-13, ini=10, ate=min(DUR, 44.3), lp=4500, ataque=0.4, soltura=0.3)
m.por('0146', 39.0, db=-36, ini=20, ate=min(DUR, 44.3), hp=250, lp=1800, ataque=0.4, soltura=0.3)
m.por('2195', 39.0, db=-15, ini=55, ate=min(DUR, 44.3), hp=320, lp=1800, espaco='carro', ataque=0.3, soltura=0.2)
m.por('1796', 44.05, db=-13, hp=200, ataque=0.005, soltura=0.08)
m.por('1446', 44.3, db=-21, ini=20, ate=DUR, lp=3200, ataque=0.03, soltura=0.05)
m.por('2195', 44.3, db=-9, ini=0.0, ate=DUR, hp=320, lp=2600, espaco='carro', ataque=0.02, soltura=0.05)
m.finalizar(saida)
