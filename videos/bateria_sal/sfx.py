# Som do Short "Bateria de sal grosso": só gravações reais do BigSoundBank (CC0), mixadas na mesa do canal. Sem música e sem narração.
# Os instantes seguem js/tempo.js.   python3 sfx.py [saida.wav] [duração]
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'biblioteca3d', 'sons'))
from mesa import Mesa

saida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'som.wav')
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 45.0
m = Mesa(DUR)
u1 = lambda clip: (clip - 0.45) / 0.45                       # plano 1: instante do clipe CMU -> tempo do vídeo

# ---------------------------------------------------------------- praia (0–5 s): mar, vento e a respiração pelos filtros
m.por('1446', 0, db=-21, ini=20, ate=min(DUR, 8), lp=3200, laco=True, ataque=0.05, soltura=0.4)        # ondas pequenas ao fundo
m.por('0146', 0, db=-38, ini=8, ate=min(DUR, 8), hp=250, lp=1800, laco=True, ataque=0.05, soltura=0.4)  # vento leve
# respiração DENTRO da máscara: perto e abafada (banda estreita, sala minúscula); no plano 2 fica mais longe
m.por('2195', 0, db=-9, ini=0.0, ate=2.5, hp=320, lp=2600, espaco='carro', ataque=0.02, soltura=0.15)
m.por('2195', 2.5, db=-22, ini=2.5, ate=min(DUR, 5), hp=320, lp=1500, espaco='carro', ataque=0.1, soltura=0.3)
# a pá entra no monte de sal (fundo do gesto) e sai cheia
m.por('1305', u1(0.98) - 0.05, db=-6, ini=1.15, dur=0.45, hp=500, ataque=0.005, soltura=0.12)
m.por('1305', u1(1.25) - 0.05, db=-12, ini=3.3, dur=0.35, hp=700, ataque=0.005, soltura=0.1)
# ---------------------------------------------------------------- plano 2: cristais caindo no pote de vidro
m.por('0201', 2.8, db=-10, ini=1.02, ate=4.35, hp=1100, ataque=0.03, soltura=0.35)                     # grãos crus despejados (corpo)
for k, t in enumerate([2.86, 2.95, 3.12, 3.4, 3.7, 4.05]):
    m.por('1335', t, db=-30 - 2 * k, hp=2500)                                                           # tilintar dos primeiros cristais no vidro
m.finalizar(saida)
