# Som do Short "O banjo do drywall": só gravações reais do BigSoundBank (CC0), mixadas na mesa do canal. Sem música e sem narração.
# Os instantes seguem js/tempo.js (planos, passadas, MONT, CORTE).   python3 sfx.py [saida.wav] [duração]
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'biblioteca3d', 'sons'))
from mesa import Mesa

saida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'som.wav')
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 45.0
m = Mesa(DUR)
_por = m.por
m.por = lambda som, t, *a, **k: _por(som, t, *a, **k) if t < DUR - 0.05 else None   # versão curta (teste) ignora o resto
CICLO, PUXA = 1.1, 0.5

def passadas(t_ini, t0, t1, db=0):
    """ciclos do banjo na parede: puxa a fita (0298, papel desenrolando) e desliza a espátula na massa (0623)"""
    i = 0
    while True:
        c = t_ini + i * CICLO
        if c >= t1: break
        if c + PUXA > t0:
            m.por('0298', max(c, t0), db=-16 + db, ini=0.35 + 0.4 * (i % 3), dur=PUXA, hp=300, lp=6500, ataque=0.03, soltura=0.1)
        if c + CICLO > t0 and c + PUXA < t1:
            m.por('0623', max(c + PUXA, t0), db=-19 + db - (i % 2), ini=[0.25, 0.95, 1.6, 2.25][i % 4], dur=min(0.55, t1 - c - PUXA), lp=3000, hp=120, ataque=0.03, soltura=0.12)
        i += 1

# ---------------------------------------------------------------- ar da sala: obra vazia com a janela aberta (cidade ao longe)
m.por('0081', 0, db=-31, ini=30, ate=DUR, lp=5000, laco=True, ataque=0.1, soltura=0.5)
# ---------------------------------------------------------------- gancho e revelação (0–6,5 s): primeiro trecho da junta
passadas(-0.2, 0.0, 6.5, db=3)
m.por('1796', 2.9, db=-18, hp=250, ataque=0.01, soltura=0.15)                       # a câmera recua
# ---------------------------------------------------------------- montagem (6,5–20,5 s): peça por peça, depois por dentro
M0 = 6.5
m.por('1800', M0 - 0.05, db=-15, hp=200)                                             # corte para o banjo no ar
peca = lambda i: M0 + 0.3 + i * 0.62 + 0.5                                           # instante em que cada peça assenta
m.por('0246', peca(0), db=-15, ini=0.03, dur=0.3, hp=200, soltura=0.15)              # costas (chapa)
m.por('0246', peca(1), db=-17, ini=0.47, dur=0.3, hp=200, soltura=0.15)              # aro
m.por('2414', peca(2), db=-14, ini=1.74, dur=0.22, hp=400, soltura=0.08)             # eixo e porca
m.por('0613', peca(3), db=-12, ini=2.0, dur=0.15, hp=600)                            # bocal
m.por('2414', peca(4), db=-15, ini=2.01, dur=0.2, hp=500, soltura=0.08)              # lâmina serrilhada
m.por('0613', peca(5), db=-13, ini=2.93, dur=0.15, hp=600)                           # lâmina dosadora
m.por('0322', peca(6) - 0.45, db=-20, ini=0.1, dur=0.45, hp=900, ataque=0.03, soltura=0.08)   # parafuso entrando girando
m.por('1735', peca(6), db=-11, hp=400)
m.por('1796', peca(7) - 0.45, db=-24, hp=300, ataque=0.02, soltura=0.1)              # rolo de fita
m.por('0246', peca(7), db=-21, ini=0.87, dur=0.25, hp=300, soltura=0.1)
m.por('0298', M0 + 5.35, db=-15, ini=0.4, dur=1.0, hp=300, ataque=0.05, soltura=0.15)       # a fita passa pela fenda
m.por('0623', M0 + 6.45, db=-15, ini=0.2, dur=1.0, lp=2600, ataque=0.05, soltura=0.2)       # massa enchendo o compartimento
m.por('0495', M0 + 6.6, db=-21, ini=2.4, dur=0.8, lp=2200, hp=100, ataque=0.05, soltura=0.2)
m.por('0298', M0 + 7.7, db=-14, ini=0.5, dur=1.8, hp=300, lp=6500, ataque=0.06, soltura=0.2)  # puxa a fita: sai com massa
m.por('0623', M0 + 7.8, db=-22, ini=1.6, dur=1.6, lp=2400, ataque=0.1, soltura=0.2)
for k, t in enumerate((9.6, 9.95, 10.3)):                                            # duas voltas no parafuso de regulagem
    m.por('0613', M0 + t, db=-16 - k, ini=[3.6, 4.6, 5.21][k], dur=0.12, hp=700)
m.por('0322', M0 + 9.55, db=-24, ini=0.6, dur=1.0, hp=1000, ataque=0.05, soltura=0.1)
m.por('1800', M0 + 10.85, db=-22, hp=250, ataque=0.02, soltura=0.1)                  # a tampa chega aberta
m.por('0809', M0 + 11.8, db=-14, ini=3.28, dur=0.7, hp=150, ataque=0.005, soltura=0.15)   # a tampa fecha
m.por('1735', M0 + 12.35, db=-10, hp=400)                                            # trava
m.por('0246', M0 + 12.75, db=-22, ini=0.03, dur=0.2, hp=400, soltura=0.1)            # alça
m.por('0613', M0 + 13.15, db=-15, ini=6.21, dur=0.12, hp=700)                        # placa da marca
m.por('1796', M0 + 13.25, db=-20, hp=200, ataque=0.02, soltura=0.1)                  # desce para a tábua
m.por('0246', M0 + 13.98, db=-18, ini=0.03, dur=0.3, lp=2500, soltura=0.15)          # assenta na tábua
# ---------------------------------------------------------------- sacode (20,5–22,5 s): a frente para baixo, duas vezes
for t in (21.15, 21.7):
    m.por('1796', t, db=-16, hp=250, ataque=0.01, soltura=0.1)
    m.por('0495', t + 0.12, db=-21, ini=1.1, dur=0.3, lp=2200, hp=100, ataque=0.02, soltura=0.1)   # massa correndo para a ponta
# ---------------------------------------------------------------- começo do trecho 2 (22,5–26 s): ponta encostada e espátula
m.por('0298', 23.6, db=-19, ini=0.4, dur=0.5, hp=300, ataque=0.03, soltura=0.1)
m.por('0623', 24.3, db=-15, ini=0.95, dur=0.6, lp=3000, hp=120, ataque=0.02, soltura=0.15)
# ---------------------------------------------------------------- puxa e raio X (26–34,2 s)
passadas(26.0, 26.0, 30.0, db=2)
m.por('1800', 29.97, db=-21, hp=250, ataque=0.02, soltura=0.1)                       # entra o raio X
passadas(26.0, 30.0, 34.2, db=-3)
m.por('0322', 30.1, db=-30, ini=0.2, dur=4.0, laco=True, hp=1200, lp=6000, ataque=0.3, soltura=0.3)   # o rolo girando no eixo
# ---------------------------------------------------------------- corte (34,2–37,2 s): segura, torce, a lâmina rasga a fita
m.por('0018', 35.45, db=-9, ini=3.62, dur=0.32, hp=500, ataque=0.005, soltura=0.08)
m.por('1796', 35.85, db=-22, hp=300, ataque=0.02, soltura=0.1)                       # afasta o banjo
m.por('0623', 36.3, db=-15, ini=1.6, dur=0.8, lp=3200, hp=120, ataque=0.03, soltura=0.15)   # espátula no rabo da fita
# ---------------------------------------------------------------- tira o excesso (37,2–41,5 s)
for k, t in enumerate((37.55, 38.2, 38.85, 39.5, 40.15, 40.8)):
    m.por('0623', t, db=-14 - (k % 3), ini=[0.9, 1.6, 2.2, 0.25][k % 4], dur=0.62, lp=4000, hp=150, ataque=0.03, soltura=0.15)
# ---------------------------------------------------------------- fecho (41,5–45 s): sala pronta, mergulho e volta ao quadro 0
m.por('1800', 41.55, db=-15, hp=200)
m.por('0081', 41.5, db=-22, ini=125, ate=DUR, lp=6000, ataque=0.3, soltura=0.3)
m.por('1796', 44.55, db=-13, hp=200, ataque=0.005, soltura=0.1)
m.finalizar(saida)
print('ok', saida)
