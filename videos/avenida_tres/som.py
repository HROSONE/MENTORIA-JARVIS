#!/usr/bin/env python3
# som ambiente da avenida vazia: vento, cidade sem gente, passarinhos longe e os passos no instante em que cada pé apoia
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'biblioteca3d', 'sons'))
from mesa import Mesa
PES = sorted([.57, 1.43, 2.33, 3.2, 4.07, 4.97, 5.83, 6.73, 7.6, 8.5, 9.37, .1, 1.0, 1.87, 2.77, 3.63, 4.53, 5.4, 6.3, 7.17, 8.07, 8.93, 9.83]); m = Mesa(10)
m.por('0146', 0, -21, ini=5, dur=10, lp=900, ataque=.6, soltura=.8); m.por('3576', 0, -25, ini=4, dur=10, hp=900, ataque=.6, soltura=.8); m.por('0081', 0, -27, ini=20, dur=10, lp=1600, ataque=.5, soltura=.8)
for i, t in enumerate(PES):
    longe = max(0, (t - 4) / 6); m.por('1836', t, -10 - 2 * (i % 2) - 9 * longe, ini=.36, dur=.4, vel=1.25 + .07 * (i % 3), espaco='rua', soltura=.12, lp=4600 - 1800 * longe, pan=.08 * (-1) ** i)
m.finalizar(sys.argv[1], media=-24.0)
