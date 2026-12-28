#!/usr/bin/env python3
# som da abertura: casco de navio de verdade abafado pela água; quando o casco some, o abafado abre e entra a vida de dentro (BigSoundBank, CC0)
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'biblioteca3d', 'sons'))
from mesa import Mesa
m = Mesa(6); m.por('0696', 0, -15, ini=20, dur=6, lp=260, ataque=.4, soltura=.6); m.por('0150', 0, -27, ini=3, dur=3.6, lp=900, ataque=.4, soltura=1.2)
m.por('0696', 2.2, -20, ini=34, dur=3.8, lp=3200, ataque=1.9, soltura=.6); m.por('0032', 2.4, -25, ini=4, dur=3.6, lp=5200, ataque=1.8, soltura=.6)
m.finalizar(sys.argv[1], media=-23.0)
