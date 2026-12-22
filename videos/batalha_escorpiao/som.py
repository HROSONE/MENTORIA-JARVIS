"""Som da batalha do escorpião: a voz do dono sem limpeza nem corte (só mais baixa) + efeitos de cada bicho no instante do golpe
+ tambores (série Epical Drums, Mixkit) ~20 dB abaixo da voz.
Uso: python3 som.py <narracao.mp4|wav> <pasta com 676.mp3 ... 686.mp3> <saida.wav> [--musica -37] [--fx 0]
Efeitos: gravações do BigSoundBank (os estalos de osso e chicote viram pinça e ferrão; os grãos curtos viram patas).
Único som recriado: o assobio do uivo do rato, uma oitava abaixo do real para não furar o ouvido."""
import sys, os, subprocess, argparse
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '..', 'biblioteca3d', 'sons'))
from mesa import Mesa, ler, filtro, grave, SR
ap = argparse.ArgumentParser(); ap.add_argument('voz'); ap.add_argument('musicas'); ap.add_argument('saida'); ap.add_argument('--musica', type=float, default=-37); ap.add_argument('--fx', type=float, default=0)
A = ap.parse_args(); FIM = 316.4; m = Mesa(FIM); R = np.random.default_rng(5); N = len(m.mix)

def pico(a, db=-3): return a * (10 ** (db / 20) / (np.abs(a).max() + 1e-9))
def grao(i, ini, dur, vel=1.0, hp=None, lp=None):
    """recorte curto a partir do ataque mais forte do trecho, com pico em -3 dB"""
    a = filtro(ler(i, ini, dur * 3 * vel + 0.4, vel), lp, hp); k = max(0, int(np.argmax(np.abs(a).max(1))) - int(0.006 * SR)); a = a[k:k + int(dur * SR)].copy()
    a[-len(a) // 3:] *= np.linspace(1, 0, len(a[-len(a) // 3:]))[:, None]; return pico(a).astype(np.float32)
# ---- paleta
PINCA = [grao('2949', 0, 0.16, v, hp=300) for v in (1.0, 1.25)]; OSSO = [grao('1408', 0, 0.30, v) for v in (0.8, 1.0, 1.3)] + [grao('1409', 0, 0.28, 1.0)]
PATA = [filtro(grao(i, 0, 0.045, v), hp=500) for i in ('1408', '1409') for v in (1.7, 2.1, 2.6)]; FINA = [filtro(grao('1409', 0, 0.022, v), hp=1500) for v in (2.6, 3.2, 3.8)]
AREIA = [grao('3216', q, 0.13, 1.5) for q in (0.8, 2.0, 3.1, 4.1)]; PASSO = [grao('0137', q, 0.10, 1.6) for q in (0.9, 2.6, 4.3)]
SOCO, BUMBO, TERRA = pico(ler('1808')), pico(ler('2338', dur=1.6)), pico(ler('1837'))
WH = [pico(filtro(ler(i), hp=180)) for i in ('1796', '1800')]; WHR = pico(filtro(ler('1796', vel=1.7), hp=300)); GONGO = [pico(ler(i, dur=6)) for i in ('1485', '1483')]
BIPE = grao('2254', 0, 0.12, hp=300); CLIQUE = grao('0321', 0, 0.2); GUINCHO = [grao('0459', q, 0.35) for q in (0.45, 1.95)]; CROC = [grao('0407', 5.0, 0.28), grao('1114', 0.3, 0.3), grao('1114', 1.9, 0.25)]
LAMBE = [grao('0352', q, 0.16) for q in (0.2, 1.2, 1.7)]; RONCO = pico(filtro(ler('3113', dur=4.5), lp=600)); BOMBAPE = pico(ler('1808', vel=0.55))
esc = lambda l: l[int(R.integers(len(l)))]
# ---- gestos
def pinca(t, db=-15): m.por(esc(PINCA), t, db); m.por(esc(OSSO), t + 0.01, db - 6)
def ferrao(t, db=-10): m.por(WHR, t - 0.30, db - 6); m.por(esc(PINCA), t, db - 3); m.por(SOCO, t, db + 1); m.por(grave(), t, db - 6)
def golpe(t, db=-11): m.por(WHR, t - 0.24, db - 6); m.por(esc(OSSO), t, db); m.por(SOCO, t, db)
def queda(t, db=-10): m.por(TERRA, t - 0.45, db); m.por(SOCO, t, db); m.por(esc(AREIA), t + 0.05, db - 6); m.por(grave(45), t, db - 4)
def graos(l, t0, t1, taxa, db, var=5):
    t = t0
    while t < t1: m.por(esc(l), t, db - R.random() * var, pan=float(R.uniform(-0.25, 0.25))); t += (0.6 + 0.8 * R.random()) / taxa
def patas(t0, t1, db=-27): graos(PATA, t0, t1, 13, db)
def lacraia(t0, t1, db=-25): graos(FINA, t0, t1, 34, db, 8); graos(AREIA, t0, t1, 5, db - 6)
def solifugo(t0, t1, db=-26): graos(PATA, t0, t1, 24, db); graos(AREIA, t0, t1, 9, db - 2)
def serra(t0, t1, db=-24): m.por('0318', t0, db + 8, ini=0.1, vel=1.45, hp=700, ate=t1, ataque=0.05, soltura=0.12)
def rato(t0, t1, db=-23): graos(PASSO, t0, t1, 11, db)
def come(t0, t1, db=-20): graos(CROC, t0, t1, 3.2, db)
def leito(i, t0, t1, db, **k): m.por(i, t0, db, ate=t1, laco=True, ataque=0.35, soltura=0.35, **k)
def plateia(t0, t1, db=-24): m.por('0021', t0, db, ini=4.5, ate=t1, ataque=0.12, soltura=0.7, espaco='vale')
def gongo(t, db=-13, q=0): m.por(GONGO[q], t, db, soltura=2.5); m.por(BUMBO, t, db + 1)
def ponto(t0): gongo(t0, -14, 1); plateia(t0, t0 + 1.9, -21); [pinca(t0 + 0.35 + k * 0.22, -18) for k in range(3)]
# ---- lugares (leitos baixinhos)
for a, b in [(0, 22.4), (25.3, 29), (33.8, 37.8), (40.45, 98.45), (123.5, 151.6), (158, 161.1), (165.4, 190.4), (198.1, 218.9), (228.4, 236.1), (244, 246.7), (250.6, 259.3), (266.9, 268.7), (275.3, 283.8), (298.1, 304.2), (312.95, FIM)]: leito('3322', a, b, -21)
for a, b in [(29, 31.85), (154.55, 158.05), (240.8, 244), (287.9, 298.1)]: leito('1880', a, b, -17, hp=500); leito('0146', a, b, -6)
for a, b in [(37.8, 40.45), (104.6, 105.75), (151.6, 152.75), (190.4, 191.5), (246.75, 248.8)]: leito('0146', a, b, -1, vel=1.3); m.por(WH[1], a - 0.05, -17); m.por(WH[0], b - 0.45, -17)
for a, b in [(105.75, 107.9), (152.75, 154.55), (191.5, 193)]: leito('0146', a, b, 2, vel=1.6)
for a, b in [(107.35, 111.45), (161.1, 165.4), (193, 198.1)]: leito('0146', a, b, -4); leito('1020', a, b, -31)
for a, b in [(98.45, 104.6), (111.45, 120.3)]: leito('0146', a, b, 0, vel=0.6, lp=500)
for a, b in [(31.85, 33.8), (218.9, 228.4), (259.35, 266.9), (283.8, 287.9)]: leito('2118', a, b, -34, lp=900)
# ---- gancho
m.por(CLIQUE, 1.12, -12); leito('2118', 1.15, 3.9, -26, hp=200); m.por(BUMBO, 1.2, -9); m.por(grave(), 1.2, -14)
[pinca(t, d) for t, d in [(4.6, -20), (6.35, -13), (7.35, -13), (8.4, -23), (9.2, -23)]]; m.por(WHR, 9.75, -16); m.por(BIPE, 11.3, -34)
m.por(WH[0], 11.95, -14); plateia(12.1, 15.5, -25); gongo(12.1, -17, 1); graos(PATA, 13, 18, 9, -29)
ferrao(19.42, -10); m.por(esc(GUINCHO), 19.5, -17); m.por(BUMBO, 20.05, -11); m.por(RONCO, 20.1, -20); come(21.1, 22.3, -19); m.por(GUINCHO[1], 23.3, -24); graos(LAMBE, 22.7, 25, 4, -27)
plateia(25.3, 29, -28); m.por(WH[1], 25.2, -17); patas(29.4, 31.8); m.por(CLIQUE, 29.5, -16); [m.por(BIPE, t, -29) for t in (32.1, 32.7, 33.3)]; [pinca(t, -20) for t in (34.1, 34.9, 35.7)]
[pinca(t, -18) for t in (41.0, 41.8, 42.6)]; patas(43.85, 44.5); pinca(44.55, -10); m.por(SOCO, 44.55, -15); m.por(WHR, 45.9, -17); m.por(WHR, 46.9, -19); ferrao(48.62, -8)
[pinca(t, -20) for t in (50.2, 51.4)]; pinca(53.12, -8); m.por(CROC[0], 53.14, -9); m.por(SOCO, 53.12, -8); m.por(grave(), 53.12, -13); queda(53.2, -16)
m.riser('1483', 56.15, dur=1.6, db=-16); plateia(54.2, 58, -23); gongo(56.15)
# ---- round 1
graos(FINA, 58, 61, 5, -32); leito('1000', 61.5, 64.08, -27, hp=250); m.por(WH[0], 63.75, -10); golpe(64.09, -10); m.por(WH[1], 65.0, -13, vel=1); m.por(pico(ler('1796', vel=0.35)), 65.4, -17); leito('0218', 65.4, 69.3, -15, vel=0.7, lp=300)
leito('1000', 69.45, 73.0, -29, hp=250); m.por(WHR, 71.0, -11); m.por(CLIQUE, 71.15, -13); golpe(73.04, -11); plateia(73.75, 78.2, -31)
patas(78.3, 79.2); golpe(79.41, -9); [golpe(t + 0.06, -8) for t in (81.0, 82.1, 83.75)]; golpe(85.01, -9); patas(85.7, 86.2, -23); pinca(86.28, -8); m.por(SOCO, 86.3, -12); graos(PATA, 86.4, 88.6, 14, -26)
m.por(WHR, 87.2, -15); ferrao(89.12, -6); m.por(CROC[1], 89.14, -14); queda(90.9, -8); ponto(91.4)
# ---- round 2
m.por(RONCO, 92.6, -19); leito('0146', 92.65, 96.35, 2, vel=0.7, lp=600); gongo(92.7, -17, 1); m.por(TERRA, 96.1, -12); patas(96.4, 97.0, -19); serra(97.0, 97.9, -25); m.por(WH[0], 96.35, -13)
graos(FINA, 98.6, 104, 6, -30); graos(PATA, 99.8, 102.9, 6, -31); m.por(WHR, 102.85, -9); golpe(103.2, -9); queda(103.25, -13); graos(PATA, 103.5, 104.3, 20, -23)
patas(107.35, 109.5, -23); patas(111.5, 112.6, -20); graos(AREIA, 111.5, 112.6, 6, -21); serra(112.0, 112.7, -24); pinca(112.75, -8); m.por(SOCO, 112.75, -10); ferrao(113.22, -6); graos(PATA, 113.3, 114.0, 15, -25); patas(114.3, 117.4, -25); [pinca(t, -20) for t in (118.1, 119.3)]
m.por('1703', 120.45, -9, dur=1.0); m.por(BOMBAPE, 120.98, -8); [m.por(BOMBAPE, t, -9) for t in np.arange(121.0, 122.2, 0.2)]; pinca(122.2, -8); m.por(CROC[0], 122.32, -7); m.por(SOCO, 122.35, -8); [pinca(t, -18) for t in (122.8, 123.2)]; ponto(123.5)
# ---- round 3
gongo(124.7, -16, 1); m.por(RONCO, 126.2, -17); serra(126.4, 128.8, -29); m.por(WH[0], 128.75, -11); solifugo(128.9, 129.8, -19); queda(129.7, -15); serra(129.8, 130.7, -24); [m.por(WH[1], t, -19) for t in (131.0, 132.4)]
for t in (134.0, 134.95): m.por(RONCO, t - 0.8, -10); m.por(SOCO, t, -11)
serra(134.1, 135.7, -21); [m.por(CLIQUE, t, -23) for t in np.linspace(136.4, 137.1, 6)]; solifugo(138.0, 139.85, -15); m.por(WH[0], 138.0, -12); m.por(WH[1], 139.2, -14); [pinca(t, -13) for t in (140.25, 141.05, 141.8)]; serra(140, 142.1, -24)
solifugo(143.7, 144.45, -18); golpe(144.5, -8); come(144.6, 145.4, -12); serra(145.4, 147.0, -26); [pinca(t, -16) for t in (147.3, 147.9)]; gongo(148.3, -15, 1); solifugo(149.4, 151.6, -25)
come(154.8, 158, -20); solifugo(159.3, 159.8, -18); m.por(esc(PINCA), 159.86, -8); golpe(159.86, -9); come(161.2, 163, -21); come(163.1, 165.3, -17); serra(163, 165.3, -28)
solifugo(165.6, 166.2, -14); golpe(166.27, -8); pinca(166.35, -10); serra(166.3, 167.5, -20); ferrao(166.92, -5); queda(168.05, -7); ponto(168.65)
# ---- round 4
gongo(169.6, -15, 0); m.por(RONCO, 169.8, -14); lacraia(170.2, 172.7, -26); m.por(WH[0], 172.6, -11); lacraia(172.75, 178.1, -21); [pinca(t, -20) for t in (179.0, 179.6)]; m.por(WHR, 180.0, -18); m.por(WHR, 182.95, -16); [m.por(esc(PINCA), t, -14) for t in (184.0, 185.2)]; lacraia(181.8, 186.4, -30)
lacraia(186.9, 188.1, -14); golpe(188.05, -7); m.por(CROC[1], 188.4, -12); lacraia(188.1, 190.3, -20); m.por(SOCO, 189.2, -11); graos(OSSO, 188.6, 190.2, 3, -18); come(193.1, 195.5, -21)
[m.por(BOMBAPE, t, -10) for t in (195.65, 196.6, 197.5)]; m.por(WH[1], 195.5, -13); graos(AREIA, 195.8, 198, 4, -22); [m.por(CLIQUE, 200.6 + k * 0.114, -21) for k in range(14)]; m.por(BUMBO, 202.2, -12); lacraia(203.9, 207.2, -24); come(204.2, 207.2, -21)
for t in (207.5, 208.3, 209.1, 209.9, 210.7, 211.4): golpe(t, -12); pinca(t + 0.2, -16)
lacraia(207.3, 211.9, -19); serra(211.95, 212.3, -25); ferrao(212.5, -5); m.por(CROC[2], 212.53, -12); lacraia(212.6, 213.5, -18); queda(213.65, -7); ponto(214.15)
# ---- tarântula
m.por(CLIQUE, 215.9, -14); [m.por(BOMBAPE, t, -14) for t in np.arange(216.6, 218.2, 0.24)]; m.por(RONCO, 216.6, -14); serra(218.2, 218.9, -26)
[m.por(CLIQUE, t, -25) for t in np.arange(221.8, 224.2, 0.1)]; m.por(BUMBO, 224.25, -12); [m.por(CLIQUE, t, -25) for t in np.arange(225.1, 227.4, 0.09)]; golpe(227.45, -8); m.por(BUMBO, 227.55, -7); gongo(227.6, -18, 1); m.por(RONCO, 228.4, -16); serra(228.6, 230.6, -27)
# ---- final
gongo(230.8, -11); plateia(230.8, 233.2, -21); graos(LAMBE, 233.2, 234.7, 5, -25); m.por(GUINCHO[1], 233.9, -21); m.por(WH[0], 234.65, -11); rato(234.8, 235.7, -18); m.por(BUMBO, 234.9, -10); [m.por(CLIQUE, t, -23) for t in np.linspace(236.4, 237.1, 6)]; m.por(GUINCHO[0], 239.0, -23); come(240.9, 243.9, -17)
gongo(244.0, -15, 1); patas(244, 245, -20); m.por(CLIQUE, 245.05, -12); leito('2118', 245.1, 246.7, -27, hp=200); pinca(246.2, -15); ferrao(249.55, -5); m.por(CLIQUE, 249.55, -12); m.por(grave(60, 0.9, 3), 249.6, -10)
rato(250.7, 252.3, -13); m.riser('1796', 252.85, dur=1.0, db=-14); pinca(252.4, -13); ferrao(252.85, -3); m.por(GUINCHO[0], 252.95, -11); m.por(GUINCHO[1], 253.15, -14); queda(252.98, -13)
leito('0218', 253.5, 256.0, -9, lp=400); graos(LAMBE, 256.3, 258.1, 9, -15); rato(258.35, 259.2, -13); m.por(WH[0], 258.3, -12)
graos(LAMBE, 261.2, 264.8, 8, -23); [m.por(CLIQUE, t, -27) for t in np.arange(261.6, 264.0, 0.15)]; m.por(BIPE, 264.1, -20); graos(LAMBE, 264.8, 266.0, 9, -18); [m.por(BIPE, t, -17) for t in (266.0, 266.15)]; m.por(WH[1], 268.3, -11); m.riser('1796', 268.7, dur=1.0, db=-15)
leito('0218', 268.7, 275.3, -14, lp=260)
for t in (268.75, 269.65): m.por(pico(ler('0952', 2.7, 0.7)), t, -20)
m.por(SOCO, 270.6, -10); m.por(CLIQUE, 270.6, -13); m.por(pico(ler('0952', 2.7, 0.9)), 272.6, -18); m.por(BUMBO, 273.55, -7); m.por(pico(ler('0952', 2.7, 0.6)), 274.1, -23); m.por(BUMBO, 275.0, -11); m.por(BIPE, 276.0, -30)
rato(277.7, 278.7, -14); golpe(278.85, -6); m.por(TERRA, 278.4, -9); pinca(279.4, -13); m.por(CROC[0], 280.45, -4); golpe(280.45, -8); come(280.6, 282.2, -11); m.por(esc(OSSO), 281.7, -7); queda(282.25, -11); m.por(GUINCHO[1], 283.0, -19)
[m.por(BIPE, t, -28) for t in (284.4, 285.4, 286.4)]; rato(284, 287.4, -28); rato(287.9, 290, -23)
def uivo(t, dur, db):
    x = np.arange(int(dur * SR)) / SR; f = 5600 * (1 + 0.05 * np.minimum(1, x / 0.25) - 0.02 * x / dur + 0.004 * np.sin(2 * np.pi * 6 * x)); e = np.minimum(1, x / 0.09) * np.minimum(1, (dur - x) / 0.3)
    s = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.35 * np.sin(np.pi * np.cumsum(f) / SR)) * e; m.por(np.stack([s, s], 1).astype(np.float32), t, db, espaco='vale')
uivo(293.4, 1.0, -27); uivo(294.55, 1.1, -31); m.por('2953', 295.9, -13, ini=2.4, dur=2.0, vel=0.72, lp=2200, espaco='vale')
gongo(298.1, -12); plateia(298.1, 302.6, -21); m.por(WHR, 299.8, -12); golpe(300.0, -13); lacraia(300.95, 301.75, -20); serra(301.75, 302.6, -22); m.por(GUINCHO[0], 303.4, -23)
patas(304.3, 306.4, -21); m.por(WHR, 306.8, -18); pinca(307.8, -13); m.por(BUMBO, 308.1, -8); m.por('1463', 309.1, -28, ate=312.7, lp=1100, ataque=0.8, soltura=0.8); gongo(312.95, -13); plateia(312.95, FIM - 0.1, -23); [m.por(BUMBO, 313.05 + k * 0.16, -17) for k in range(5)]
import re                                                                                       # passada leve em cada título
for t in re.findall(r"\[([0-9.]+), [0-9.]+, '", open(os.path.join(AQUI, 'js', 'letreiros.js')).read().split('const sai')[0]): m.por(esc(WH), max(0, float(t) - 0.12), -23)
# ---- música: (início, fim, faixa, ponto da faixa, ajuste dB); os trechos de explicação ficam mais baixos
MUS = [(0, 25.2, 680, 0, 0), (25.2, 40.4, 680, 26, -3), (40.4, 56.1, 680, 42, -1), (56.1, 92.5, 676, 0, 0), (92.5, 104.6, 679, 0, -2), (104.6, 124.6, 679, 14, 0), (124.6, 151.6, 677, 0, 0), (151.6, 169.5, 677, 28, -1),
       (169.5, 198.1, 678, 0, 0), (198.1, 215.2, 678, 48, 0), (215.2, 230.7, 679, 60, -3), (230.7, 253.35, 686, 0, 1), (256.3, 259.4, 686, 24, 0), (259.4, 277.5, 679, 80, -5), (277.5, 283.8, 686, 52, 2), (283.8, 298.0, 678, 82, -5), (298.0, 304.2, 677, 64, 1), (312.95, 316.4, 677, 72, 1)]
cache, bed = {}, np.zeros((N, 2), np.float32)
def lufs(f, *af):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *f, '-af', ','.join([*af, 'ebur128']), '-f', 'null', '-'], capture_output=True, text=True).stderr; return float([l for l in r.splitlines() if ' I:' in l][-1].split()[1])
for a, b, f, p, g in MUS:
    if f not in cache:
        c = os.path.join(A.musicas, f'{f}.mp3'); x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', c, '-af', 'highpass=f=60,equalizer=f=320:t=q:w=0.8:g=3,equalizer=f=2600:t=q:w=0.7:g=-4', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
        cache[f] = x * 10 ** ((A.musica - lufs(['-i', c], 'highpass=f=60')) / 20)
    n = int((b - a) * SR); s = cache[f][int(p * SR):int(p * SR) + n].copy() * 10 ** (g / 20); e, d = int(0.03 * SR), int(0.45 * SR); s[:e] *= np.linspace(0, 1, e)[:, None]; s[-d:] *= np.linspace(1, 0, d)[:, None]; i = int(a * SR); bed[i:i + len(s)] += s[:N - i]
voz = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', A.voz, '-vn', '-af', 'volume=-3.6dB,alimiter=limit=0.84:level=0:latency=1', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
fx = m.mix * 10 ** (A.fx / 20); s = np.abs(fx) > 0.4; fx[s] = np.sign(fx[s]) * (0.4 + 0.3 * np.tanh((np.abs(fx[s]) - 0.4) / 0.3))
# enquanto ele fala, nenhum golpe passa de 5 dB abaixo da voz (o ganho cede só no instante do golpe)
from scipy.ndimage import uniform_filter1d as media, minimum_filter1d as piso
vz = np.pad(voz, ((0, max(0, N - len(voz))), (0, 0)))[:N]; q = 48; en = lambda x, j: np.sqrt(media((x[:N // q * q].reshape(-1, q, 2) ** 2).mean((1, 2)), j) + 1e-12)
ve, fe = en(vz, 400), en(fx, 120); g = np.where(ve > 10 ** (-32 / 20), np.minimum(1, ve * 10 ** (-5 / 20) / fe), 1.0); g = media(piso(g, 60), 60); fx *= np.interp(np.arange(N), np.arange(len(g)) * q, g).astype(np.float32)[:, None]; mix = fx + bed; mix[:len(voz)] += voz[:N]
n = int(FIM * SR)
def grava(x, f, af=()): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *af, '-c:a', 'pcm_s16le', f], input=x[:n].astype(np.float32).tobytes(), check=True)
grava(mix, A.saida, ('-af', 'alimiter=limit=0.94:level=0:latency=1')); base = A.saida[:-4]
for nome, x in (('voz', voz), ('fx', fx), ('musica', bed)): grava(x, f'{base}_{nome}.wav'); print(nome, lufs(['-i', f'{base}_{nome}.wav']), 'LUFS')
print('mistura', lufs(['-i', A.saida]), 'LUFS  pico', round(float(20 * np.log10(np.abs(mix[:n]).max())), 1), ' eventos', len(m.eventos))
w = SR // 2; r = lambda x: 20 * np.log10(np.sqrt((x[:n // w * w].reshape(-1, w, 2) ** 2).mean((1, 2))) + 1e-6)
v, q = r(np.pad(voz, ((0, max(0, N - len(voz))), (0, 0)))), r(fx + bed); alto = [(round(k / 2, 1), round(float(q[k] - v[k]))) for k in range(len(v)) if v[k] > -30 and q[k] > v[k] - 5]; print('trechos onde efeito+música chegam a menos de 5 dB da voz:', alto)
