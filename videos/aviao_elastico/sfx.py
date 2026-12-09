"""Som do Short "Avião de cordão torcido" (sem narração, sem música), só com gravações reais CC0 (BigSoundBank e OpenGameArt):
- cordão torcido ranger/esticando: 0322 (metal rangendo pouco) e 0616 (ranger) bem baixos; ganchos de arame encaixando: qubodupImpactMetal agudo + 0445 (chaves na mão);
- mão de luva mexendo no plástico: 0576 (saco de lona no chão) abafado e curtinho; ar quando a mão lança: 1796 / 1800 (whoosh);
- hélice: a gravação de ar 1486 (vazamento de ar), filtrada e modulada na frequência das pás (2 x rotações por segundo), tudo vindo da simulação
  do voo (eventos.json, gerado por eventos.mjs): a rotação cai conforme o cordão desenrola; cai de vez quando a ponta da hélice toca o chão;
- toque no chão: qubodupImpactWood bem agudo (balsa) e deslize com 0576.
Uso: node --no-warnings eventos.mjs > eventos.json; python3 sfx.py [saida.wav]"""
import sys, json
import numpy as np
sys.path.insert(0, '../biblioteca3d/sons'); import mesa
from mesa import Mesa, ler, filtro, SR
O = '../biblioteca3d/sons/oga/'
METAL, MADEIRA = O + 'qubodupImpactMetal.ogg', O + 'qubodupImpactWood.ogg'
E = json.load(open('eventos.json')); DUR = E['total']
m = Mesa(DUR)

def tic(t, db=-22, vel=1.8, pan=0.0):
    m.por(METAL, t, db, vel=vel, hp=2500, lp=11000, pan=pan, espaco='sala', seco=0.9)
def madeira(t, db=-20, vel=1.9, pan=0.0):
    m.por(MADEIRA, t, db, vel=vel, hp=1800, lp=9000, pan=pan, espaco='sala', seco=0.9)
def roupa(t, db=-30, ini=0.3, dur=0.7, pan=0.0):                       # luva e manga mexendo
    m.por('0576', t, db, ini=ini, dur=dur, lp=4500, hp=500, ataque=0.08, soltura=0.25, pan=pan, espaco='sala')
def ranger(t, db=-28, ini=0.2, dur=0.7, vel=0.9, pan=0.0):             # cordão torcido esticando
    m.por('0322', t, db, ini=ini, dur=dur, vel=vel, lp=5000, hp=700, ataque=0.1, soltura=0.2, pan=pan, espaco='sala')

_ar = ler('1486')[:, 0]                                                # vazamento de ar (gravação real) como portadora da hélice
def helice(t0, rps, db=-30, pan=(-0.15, 0.15), passo=0.01):
    """som da hélice entre t0 e t0+len(rps)*passo, seguindo a rotação (rps) da simulação"""
    n = int(len(rps) * passo * SR); r = np.interp(np.arange(n) / SR, np.arange(len(rps)) * passo, rps)
    fase = 2 * np.pi * np.cumsum(2 * r) / SR                          # duas pás: passam 2 vezes por volta
    car = np.tile(_ar, n // len(_ar) + 1)[:n]
    mod = 0.50 + 0.42 * np.sin(fase) + 0.10 * np.sin(2 * fase + 0.7)
    amp = np.clip(r / 28.0, 0, 1.3) ** 1.1
    x = (car * mod * amp).astype(np.float32)
    x = filtro(np.stack([x, x], 1), lp=7000, hp=350)
    m.por(x, t0, db, ataque=0.05, soltura=0.04, pan=pan, espaco='sala', seco=0.9)

solta = lambda k: E['voos'][k]['solta']
# ------------------------------------------------------------------ gancho (voo 3, de 8,2 s em diante) e fecho do laço
v3 = E['voos'][2]; rps3 = v3['rps']; i82 = int(round((E['sGancho']) / v3['rpsDt']))
tCh3 = v3['tChao']                                                      # toque no chão do voo 3 (s desde a soltura)
helice(0.0, rps3[i82:int(tCh3 / v3['rpsDt'])], db=-27)                  # t = s - 8,2
t = tCh3 - E['sGancho']
madeira(t, -17, 1.7); madeira(t + 0.05, -24, 2.2); tic(t + 0.02, -26, 2.4)
m.por('0576', t + 0.04, -26, ini=0.6, dur=0.75, lp=3800, hp=400, ataque=0.02, soltura=0.2, espaco='sala')   # desliza no chão
# ------------------------------------------------------------------ cordão na mão (plano de perto)
roupa(2.75, -29, 0.4, 0.9)
m.passagem('1800', 3.05, dur=0.35, db=-30)
for k, (dt_, db_, v_) in enumerate([(3.55, -26, 2.4), (3.98, -28, 2.5), (4.4, -30, 2.6), (4.82, -32, 2.7), (5.25, -34, 2.8)]): tic(dt_, db_, v_)
ranger(3.4, -31, 0.2, 1.4, 0.8); ranger(5.4, -35, 1.0, 1.0, 0.8)
# ------------------------------------------------------------------ encaixe
roupa(7.15, -29, 1.0, 0.9)
m.passagem('1800', 7.6, dur=0.4, db=-31)
tic(8.46, -15, 1.5); m.por('0445', 8.47, -22, ini=4.0, dur=0.35, lp=7000, ataque=0.01, soltura=0.15, espaco='sala')      # argola no gancho da hélice
roupa(8.75, -33, 0.2, 0.6)
ranger(9.5, -26, 0.1, 0.55, 0.8)                                        # a mão estica o cordão
m.por('0616', 9.55, -34, ini=3.0, dur=0.7, lp=3500, ataque=0.15, soltura=0.2, espaco='sala')
tic(10.5, -14, 1.7); tic(10.53, -22, 2.5); m.por('0445', 10.52, -23, ini=9.0, dur=0.3, lp=7000, ataque=0.01, soltura=0.12, espaco='sala')   # argola no gancho da cauda
roupa(10.85, -31, 0.2, 0.8)
roupa(11.05, -33, 0.5, 0.9)                                             # o avião gira na mão
# ------------------------------------------------------------------ inserções do cordão mais torcido
for t0 in (16.4, 24.4):
    ranger(t0 + 0.05, -26, 0.1, 0.85, 0.75); tic(t0 + 0.42, -26, 2.2); tic(t0 + 0.7, -28, 2.4)
    roupa(t0 + 0.15, -34, 0.6, 0.7)
# ------------------------------------------------------------------ os três voos
for k, v in enumerate(E['voos']):
    s0 = v['solta']
    m.passagem('1800', s0 - 0.12, dur=0.5, db=-27)                        # a mão lança
    roupa(s0 - 0.6, -32, 0.3, 0.55)
    if k < 2:
        helice(s0, v['rps'][:int(v['tChao'] / v['rpsDt'])], db=-26 + k)
        tt = s0 + v['tChao']
        madeira(tt, -16, 1.6); madeira(tt + 0.04, -23, 2.1); tic(tt + 0.02, -27, 2.4)
        m.por('0576', tt + 0.03, -24, ini=0.5, dur=min(1.6, v['repouso'] - v['tChao']), lp=3800, hp=400, ataque=0.02, soltura=0.3, espaco='sala')
    else:
        # voo 3: a hélice segue do instante da soltura até o fim do vídeo (s = 0 ... 8,2); o resto está no gancho
        fim = int(round(E['sGancho'] / v['rpsDt']))
        helice(s0, v['rps'][:fim], db=-26)

m.finalizar(sys.argv[1] if len(sys.argv) > 1 else 'som.wav')
