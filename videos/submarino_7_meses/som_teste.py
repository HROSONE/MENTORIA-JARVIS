#!/usr/bin/env python3
# som do teste de 5 s: convés inferior de navio de verdade, ventilação e passos em piso de madeira (BigSoundBank, CC0)
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'biblioteca3d', 'sons'))
from mesa import Mesa
m = Mesa(5); m.por('0696', 0, -19, ini=12, dur=5, lp=1400, ataque=.25, soltura=.5); m.por('0032', 0, -25, ini=1, dur=5, lp=5200, ataque=.25, soltura=.5)
for i, t in enumerate([.37, 1.08, 1.79, 2.50, 3.21, 3.92, 4.63]):
    g = [1.12, 1.75, 2.37, 2.97, 3.59, 4.22, 4.86][i]; perto = t / 5; m.por('0165', t - .05, -15 + 8 * perto, ini=g - .05, dur=.42, vel=.94, espaco='corredor', soltura=.14, lp=2600 + 4200 * perto, pan=.06 * (-1) ** i)
m.finalizar(sys.argv[1], media=-23.0)
