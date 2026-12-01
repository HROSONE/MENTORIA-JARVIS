"""Som do Short "Triângulo impossível" (sem narração, sem música), só com gravações reais CC0 (BigSoundBank e OpenGameArt):
- a linha vermelha passando por cada canto: qubodupImpactMetal bem baixo, agudo e mais rápido (um "tic" metálico);
- cada tentativa que falha (✗): qubodupImpactMetal forte + 1808 + grave curto, com reverberação de sala;
- a barra que entorta (curva) e a peça achatando: 0322 (metal rangendo); a barra tombando: 0616 (porta metálica rangendo), curto;
- movimentos de câmera e cortes: woosh 1796/1800 baixos; a revelação: 1023 (explosão distante) abafado como um estrondo grave.
Tempos dos cantos calculados do caminho da linha (js/cena.js). Sem tremor e sem bipes.
Uso: python3 sfx.py [saida.wav]"""
import sys
sys.path.insert(0, '../biblioteca3d/sons'); from mesa import Mesa, grave
O = '../biblioteca3d/sons/oga/'
METAL = O + 'qubodupImpactMetal.ogg'
DUR = 34.0
T_X = [11.9, 16.9, 21.4]
m = Mesa(DUR)

def tic(t, db=-14, pan=0.0):
    """a cabeça da linha virando um canto do tubo de aço"""
    m.por(METAL, t, db, vel=1.6, hp=1800, lp=9000, pan=pan, espaco='sala', seco=0.8)

def falhou(t):
    """o ✗: pancada metálica seca com corpo grave"""
    m.por(METAL, t, -6, espaco='sala')
    m.por('1808', t + 0.004, -12, lp=4000, espaco='sala')
    m.por(grave(52, 0.45, 7), t, -12)

# gancho: a linha dá a volta e parece fechar
m.por(METAL, 0.12, -30, vel=1.3, hp=1200, espaco='sala')
for t, p in zip((1.0, 1.44, 1.86), (0.15, 0.1, -0.15)): tic(t, pan=p)
m.passagem('1800', 2.85, dur=0.6, db=-20, de=0.4, para=-0.4)
# premissa: a câmera acompanha a linha de perto
for t in (4.86, 5.88): tic(t, -13)
tic(7.55, -11)
m.passagem('1796', 7.9, dur=0.5, db=-20)
# tentativa 1: a barra de cima vira uma curva
m.por('0322', 8.5, -22, dur=1.1, lp=5000, ataque=0.2, soltura=0.4, espaco='sala')
tic(9.95, -15); tic(10.4, -15)
m.passagem('1800', 10.5, dur=1.0, db=-19, de=-0.5, para=0.5)
falhou(T_X[0])
m.passagem('1796', 13.3, dur=0.5, db=-20)
# tentativa 2: a barra tomba no canto
m.por('0616', 14.0, -20, ini=3.0, dur=1.5, lp=6000, ataque=0.15, soltura=0.4, espaco='sala')
for t in (15.62, 15.98): tic(t, -15)
m.passagem('1800', 15.5, dur=1.0, db=-20, de=0.4, para=-0.4)
falhou(T_X[1])
m.por('0616', 17.8, -24, ini=6.0, dur=0.7, lp=5000, ataque=0.1, soltura=0.3, espaco='sala')
m.passagem('1796', 18.3, dur=0.5, db=-20)
# tentativa 3: a peça achata como uma folha
m.por('0322', 18.8, -21, ini=0.3, dur=0.9, lp=5000, ataque=0.1, soltura=0.4, espaco='sala')
m.passagem('1800', 19.8, dur=1.2, db=-20, de=-0.5, para=0.5)
falhou(T_X[2])
m.passagem('1796', 22.6, dur=0.5, db=-20)
# revelação: a câmera sai do ponto mágico em arco; o raio liga o olho às duas pontas
m.por('1796', 23.3, -14, vel=0.45, pan=(0.6, -0.6), ataque=0.4, soltura=0.6, espaco='sala')
m.riser('1800', ate=26.8, dur=1.0, db=-20)
m.por('1023', 26.8, -14, lp=900, soltura=1.5, espaco='sala')
m.por(grave(40, 1.6, 2.2), 26.8, -10)
m.por(METAL, 26.8, -20, vel=0.7, lp=2500, espaco='sala')
# loop: volta ao ponto mágico e a linha recomeça
m.passagem('1800', 30.9, dur=0.8, db=-20, de=-0.4, para=0.4)
for t in (31.96, 32.41, 32.84): tic(t)

m.finalizar(sys.argv[1] if len(sys.argv) > 1 else 'som.wav')
