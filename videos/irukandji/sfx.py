# Som da animação da irukandji: só gravações reais do BigSoundBank (CC0), mixadas na mesa do canal. Sem música e sem narração.
# Ambiente submarino abafado: bolhas (0150) e vento grave (0146) com passa-baixa forte. Instantes de js/tempo.js.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'biblioteca3d', 'sons'))
from mesa import Mesa

saida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'som.wav')
DUR = 24.0
T_TOQUE = 17.45
m = Mesa(DUR)
# fundo do mar: pressão grave constante + bolhas distantes
m.por('0146', 0, db=-22, ini=8, ate=DUR, vel=0.5, lp=420, laco=True, ataque=0.3, soltura=0.8)
m.por('0150', 0, db=-27, ini=2, ate=DUR, lp=1400, hp=90, laco=True, ataque=0.3, soltura=0.8)
# cortes entre planos: passagem de água (whoosh lento e abafado)
for t in (4.75, 9.75, 14.75, 19.75):
    m.por('1800', t, db=-20, vel=0.55, lp=1800, ataque=0.02, soltura=0.3)
# mão do mergulhador entrando no quadro
m.por('1796', 10.35, db=-24, vel=0.6, lp=1500, ataque=0.05, soltura=0.4)
# larva nadando (bolhinhas leves) e o disparo dos nematocistos: estalos secos e curtos
m.por('0150', 15.6, db=-24, ini=9, dur=1.8, vel=1.4, hp=600, lp=5000, ataque=0.1, soltura=0.3)
m.por('0613', T_TOQUE - 0.01, db=-9, ini=0.2, dur=0.25, vel=1.6, hp=900, ataque=0.002, soltura=0.08)
m.por('1735', T_TOQUE + 0.02, db=-11, vel=1.3, hp=700, ataque=0.002, soltura=0.06)
m.por('1735', T_TOQUE + 0.06, db=-14, vel=1.7, hp=900, ataque=0.002, soltura=0.06)
# recuo final
m.por('1800', 20.2, db=-17, vel=0.45, lp=1500, ataque=0.1, soltura=0.6)
m.finalizar(saida)
