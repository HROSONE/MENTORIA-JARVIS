# Som da apresentação da arena: só gravações reais (BigSoundBank). uso: python3 som_apresenta.py saida.wav
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'biblioteca3d', 'sons'))
from mesa import Mesa
T = [0, 4.2, 7.0, 9.6, 12.2, 14.8, 17.4, 21.4, 23.2]          # início de cada plano (js/apresenta.js)
m = Mesa(T[-1])
m.por('0146', 0, db=-20, ate=T[-1]); m.por('3322', 0, db=-13, ate=18.8)                      # vento no deserto e tochas estalando
m.por('2363', 0, db=-15, ate=4.4, espaco='vale'); m.por('0237', 0.3, db=-18, ate=4.4, espaco='vale')   # plateia
m.evento(0.05, [('1483', -5)], espaco='vale')
for t in T[1:7]: m.evento(t, [('1796', -14), ('2338', -8)], espaco='vale', grave_=True)         # corte de cada round
m.por('1880', 9.6, db=-9, ate=18.6)                                                         # noite: insetos
m.evento(T[6], [('1485', -5)], espaco='vale'); m.por('0459', 19.6, db=-12, ate=21.4, espaco='vale')      # gongo da final e o guincho do rato
m.evento(T[7] + 0.80, [('1808', -4), ('1796', -8)], espaco='vale', grave_=True); m.por('2363', T[7] + 0.9, db=-14, ate=T[-1], espaco='vale')
m.finalizar(sys.argv[1])
