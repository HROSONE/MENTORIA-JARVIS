# Som do Short "Centrífuga: ontem e hoje": só gravações reais do BigSoundBank (CC0), mixadas na mesa do canal.
# Os instantes seguem js/tempo.js (manivela, rpm do rotor, bipes do visor). Sem música e sem narração.
#   python3 sfx.py [saida.wav]
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'biblioteca3d', 'sons'))
from mesa import Mesa, ler, filtro, SR

clamp = lambda x, a=0.0, b=1.0: np.minimum(b, np.maximum(a, x))
inv = lambda a, b, x: clamp((x - a) / (b - a))
suave = lambda x: (lambda y: y * y * (3 - 2 * y))(clamp(x))

def crank_vel(t): return 12 * suave(inv(8.3, 10.5, t))
def rotor_rpm(t):
    t = np.asarray(t, float); r = np.zeros_like(t)
    m = (t >= 21.6) & (t < 23.0); r[m] = 900 * suave(inv(21.6, 22.6, t[m]))
    m = (t >= 23.0) & (t < 24.2); r[m] = 900 * (1 - suave(inv(23.0, 24.2, t[m])))
    m = (t >= 28.0) & (t < 31.8); r[m] = 4000 * suave(inv(28.0, 29.2, t[m]))
    m = (t >= 31.8); r[m] = 4000 * (1 - suave(inv(31.8, 32.6, t[m])))
    return r

def varispeed(fonte, t0, t1, taxa, ganho, ini=0.0):
    """lê `fonte` com velocidade variável (como fita): taxa(t) e ganho(t) em função do tempo do vídeo"""
    t = t0 + np.arange(int((t1 - t0) * SR)) / SR
    r = taxa(t); pos = ini * SR + np.cumsum(r)
    a = ler(fonte, 0, None)
    while len(a) < pos[-1] + 2: a = np.concatenate([a, a])
    out = np.stack([np.interp(pos, np.arange(len(a)), a[:, c]) for c in (0, 1)], 1).astype(np.float32)
    return out * ganho(t)[:, None].astype(np.float32)

saida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'som.wav')
m = Mesa(45)

# ---------------------------------------------------------------- 1900 (0–14 s): sala de madeira, lampião, manivela de latão
m.por('3322', 0, db=-30, ini=4, ate=14, lp=2500, espaco='quarto', laco=True, ataque=0.3, soltura=0.4)   # chama do lampião, baixinha
m.por('0007', 2.5, db=-24, ate=11, espaco='quarto', laco=True, lp=5000)                                  # relógio de parede da sala
# gancho: o tubo já girando (manivela rápida + roda dentada)
m.por(varispeed('2470', 0, 2.5, lambda t: np.full_like(t, 1.25), lambda t: 1 - 0.4 * inv(2.0, 2.5, t), ini=2), 0, db=-8, espaco='quarto')
m.por('0834', 0, db=-20, ini=6, ate=2.5, hp=400, espaco='quarto', soltura=0.3)
m.passagem('1796', 1.9, dur=0.7, de=-0.6, para=0.6, db=-16)                                             # o tubo passa rente à câmera
# encaixe: o vidro desce e bate no fundo do tubo de latão
m.por('1204', 7.1, db=-14, ini=0, dur=0.45, espaco='quarto', hp=600)
m.por('1335', 7.18, db=-26, espaco='quarto')
# manivela: começa devagar e acelera (velocidade da gravação acompanha a manivela)
tx = lambda t: 0.55 + 0.75 * crank_vel(t) / 12
gk = lambda t: (0.25 + 0.75 * crank_vel(t) / 12) * (1 - 0.35 * inv(13.2, 14.0, t))
m.por(varispeed('2470', 8.3, 14.0, tx, gk, ini=4), 8.3, db=-6, espaco='quarto')
m.por(varispeed('0834', 9.0, 14.0, lambda t: 0.8 + 0.4 * crank_vel(t) / 12, lambda t: crank_vel(t) / 12 * (1 - 0.4 * inv(13.2, 14, t)), ini=10), 9.0, db=-17, hp=300, espaco='quarto')
# relógio de bolso: o tempo corre (tique-taque acelerado = dez minutos em três segundos)
m.por('2655', 11.0, db=-12, ini=3, ate=14.0, vel=2.6, espaco='quarto', ataque=0.15, soltura=0.3)

# ---------------------------------------------------------------- hoje (14–33 s): laboratório claro, motor elétrico
m.passagem('1800', 13.7, dur=0.6, de=-0.4, para=0.4, db=-12)                                            # salto de 120 anos (com o clarão)
m.por('0078', 14.0, db=4, ate=38.0, laco=True, lp=3000, ataque=0.4, soltura=0.5)                      # ar-condicionado do laboratório
# carga: tubo tirado da estante e encaixado na caçamba
m.por('0613', 17.45, db=-22, ini=0.25, dur=0.2, pan=0.4)
m.por('0613', 19.2, db=-16, ini=4.75, dur=0.2, pan=0.15)
m.por('1204', 19.22, db=-28, ini=6.1, dur=0.3, hp=1200)
# tampa fecha e trava; botão
m.por('0809', 21.35, db=-12, ini=0, dur=0.7, espaco='quarto')
m.por('1735', 21.6, db=-14)
# desequilíbrio: sobe a ~900 rpm, a máquina chacoalha, bipes e freia
mot = lambda a, b: varispeed('0106', a, b, lambda t: 0.45 + 0.75 * rotor_rpm(t) / 4000 + 0.15 * clamp(rotor_rpm(t) / 900), lambda t: clamp(rotor_rpm(t) / 900) ** 0.8 * (0.55 + 0.45 * rotor_rpm(t) / 4000), ini=30)
m.por(mot(21.6, 24.4), 21.6, db=-6, espaco='quarto')
m.por('1757', 22.2, db=-22, ini=2, ate=23.6, vel=0.7, lp=1800, ataque=0.2, soltura=0.4)                  # vibração grave do desequilíbrio
for k in range(10):
    tb = 23.25 + k * 0.5
    if tb < 25.6: m.por('2255', tb, db=-10)                                                            # alarme do visor
# correção: tampa abre, o tubo que faltava entra na caçamba oposta, tampa fecha
m.por('0809', 25.2, db=-14, ini=6.25, dur=0.7, espaco='quarto')
m.por('0613', 26.55, db=-16, ini=4.75, dur=0.2, pan=-0.2)
m.por('1204', 26.58, db=-28, ini=6.1, dur=0.3, hp=1200)
m.por('0809', 27.85, db=-12, ini=0, dur=0.7, espaco='quarto')
m.por('1735', 28.0, db=-14)
# giro: 4000 rpm de verdade, contagem e fim
m.por(mot(28.0, 33.0), 28.0, db=-7, espaco='quarto')
m.por('1757', 28.6, db=-24, ini=4, ate=32.2, vel=1.25, hp=1500, ataque=0.5, soltura=0.6)                  # chiado agudo do rotor
for k in range(3): m.por('2254', 32.45 + k * 0.22, db=-10)                                               # bip-bip-bip: pronto
m.por('0809', 32.6, db=-15, ini=6.25, dur=0.7, espaco='quarto')

# ---------------------------------------------------------------- comparação e mergulho
m.passagem('1796', 32.85, dur=0.5, de=0.4, para=-0.4, db=-16)
m.por('1204', 33.4, db=-22, ini=0, dur=0.45, hp=600, pan=-0.3)                                            # tubo de vidro pousa
m.por('0613', 33.55, db=-22, ini=0.25, dur=0.2, pan=0.3)                                                  # tubo de plástico pousa
m.passagem('1800', 37.75, dur=0.8, de=0, para=0, db=-10)                                                 # entra no tubo
m.por('0146', 38.0, db=-18, ini=10, ate=44.3, lp=420, ataque=0.6, soltura=0.5)                           # dentro do plasma: só o grave do fluxo
m.por('0106', 38.0, db=-26, ini=60, ate=44.3, lp=300, ataque=0.8, soltura=0.4)
m.passagem('1796', 44.05, dur=0.6, de=-0.5, para=0.5, db=-12)                                            # volta ao tubo girando (laço)
m.por(varispeed('2470', 44.3, 45.0, lambda t: np.full_like(t, 1.25), lambda t: np.ones_like(t), ini=2), 44.3, db=-8, espaco='quarto')
m.finalizar(saida)
