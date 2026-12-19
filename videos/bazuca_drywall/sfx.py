# Som do Short "A bazuca do drywall": só gravações reais do BigSoundBank (CC0), mixadas na mesa do canal. Sem música e sem narração.
# Os instantes seguem js/tempo.js.   python3 sfx.py [saida.wav] [duração]
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'biblioteca3d', 'sons'))
from mesa import Mesa

saida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'som.wav')
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 41.0
m = Mesa(DUR)
_por = m.por
m.por = lambda som, t, *a, **k: _por(som, t, *a, **k) if t < DUR - 0.05 else None   # versão curta (teste) ignora o resto
A = lambda t: min(DUR, t)

def passada(t0, t1, db_fita=-17, db_massa=-23, perto=False):
    """a bazuca rolando na parede: fita desenrolando (0298 em laço) + massa molhada saindo (0623, pedaços)"""
    m.por('0298', t0, db=db_fita + (3 if perto else 0), ini=0.3, ate=A(t1), laco=True, hp=300, lp=6500, ataque=0.08, soltura=0.2)
    t, k = t0 + 0.1, 0
    while t < t1 - 0.2:
        m.por('0623', t, db=db_massa + (4 if perto else 0) - 2 * (k % 2), ini=[0.25, 0.95, 1.6, 2.25][k % 4], dur=0.32, lp=2600, hp=120, ataque=0.03, soltura=0.12)
        t += 0.62; k += 1

# ---------------------------------------------------------------- ar da sala: obra vazia com a janela aberta (cidade ao longe)
m.por('0081', 0, db=-31, ini=30, ate=DUR, lp=5000, laco=True, ataque=0.1, soltura=0.5)
# ---------------------------------------------------------------- gancho e revelação (0–7 s): junta 1 subindo
passada(0.0, 6.7, perto=True)
m.por('1796', 2.85, db=-17, hp=250, ataque=0.01, soltura=0.15)                      # a câmera recua
# ---------------------------------------------------------------- encher (7–13 s): 9 bombadas, massa entrando no tubo
for k in range(9):
    t = 7 + 0.6 + (k + 0.25) * (5.0 / 9)
    m.por('0542', t, db=-12, ini=2.35, dur=0.42, hp=150, ataque=0.01, soltura=0.1)   # alavanca da bomba
    m.por('0495', t + 0.12, db=-20, ini=[1.1, 2.4, 3.6, 5.0][k % 4], dur=0.35, lp=2200, hp=100, ataque=0.02, soltura=0.12)  # massa entrando
# ---------------------------------------------------------------- rolo de fita (13–16.5 s)
m.por('0613', 14.45, db=-12, ini=2.0, dur=0.15, hp=600)                             # rolo encaixa no eixo
m.por('0298', 14.95, db=-14, ini=0.4, dur=1.05, hp=300, ataque=0.03, soltura=0.15)  # puxa a ponta da fita
# ---------------------------------------------------------------- junta 2 (16,5–28,5 s)
m.por('1735', 16.86, db=-9, hp=400)                                                 # empurra o tubo de controle: a fita avança
m.por('0298', 16.9, db=-18, ini=0.5, dur=0.45, hp=300, ataque=0.02, soltura=0.1)
passada(17.6, 20.0)
passada(20.0, 25.85, db_fita=-15, db_massa=-19, perto=True)                         # câmera rente à roda
m.por('1735', 26.05, db=-8, hp=400)                                                 # puxa o tubo de controle
m.por('0018', 26.12, db=-9, ini=3.62, dur=0.32, hp=500, ataque=0.005, soltura=0.08)  # a lâmina corta a fita
passada(26.9, 27.75, db_fita=-20)
# ---------------------------------------------------------------- canto (28,5–32,5 s): roda vincadora dobrando a fita
m.por('0613', 28.75, db=-14, ini=4.0, dur=0.15, hp=600)                             # a vincadora sai
passada(28.9, 32.3)
# ---------------------------------------------------------------- acabamento (32,5–37,5 s): rolo de canto e espátula
m.por('0322', 32.6, db=-17, ini=0.1, dur=2.3, hp=800, lp=7000, ataque=0.1, soltura=0.2)    # rodinhas do rolo de canto
m.por('0623', 32.7, db=-17, ini=0.2, dur=2.2, lp=2000, ataque=0.1, soltura=0.2)
for k, t in enumerate((35.1, 35.75, 36.4, 37.0)):
    m.por('0623', t, db=-13 - k, ini=[0.9, 1.6, 2.2, 0.25][k], dur=0.4, lp=4000, hp=150, ataque=0.02, soltura=0.15)  # espátula puxando a massa
# ---------------------------------------------------------------- fecho (37,5–41 s): sala pronta, mergulho e volta ao quadro 0
m.por('1800', 37.55, db=-15, hp=200)
m.por('0081', 37.5, db=-22, ini=125, ate=DUR, lp=6000, ataque=0.3, soltura=0.3)   # a sala inteira: a cidade entra pela janela
m.por('1796', 40.55, db=-13, hp=200, ataque=0.005, soltura=0.1)
m.finalizar(saida)
print('ok', saida)
