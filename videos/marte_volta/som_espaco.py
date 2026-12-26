"""SOM das cenas do espaço (saída 0-5 s, trajetória 4,6-11,6 s, chegada 11,2-15,7 s). Só gravação real e música de compositor.
Fontes em midia/som/ (fora do Git): titan.mp3 = "Titan", Scott Buckley (CC BY 4.0); rs25_a/b.wav = motor RS-25 ligando de verdade no teste (NASA/Stennis, SSC_2021-12-15 e SSC_2023-03-21);
fs_376817 "Impact Cinematic" original_sound (CC BY 3.0); fs_336740 "Spaceship whoosh 1" steshystesh (CC BY 3.0); fs_209772 "Metal Boom" Johnnyfarmer (CC0); fs_77935 airlock, beerbelly38 (CC BY 3.0); números de 4 dígitos = BigSoundBank."""
import os, sys, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + '/../biblioteca3d/sons'); from mesa import Mesa, ler, filtro, SR
F = AQ + '/midia/som/'; IMP, SOBE, METAL, AR = (F + f'fs_{n}.wav' for n in (376817, 336740, 209772, 77935))
def curva(n, pts): return np.interp(np.arange(n) / SR, [p[0] for p in pts], [p[1] for p in pts]).astype(np.float32)[:, None]
def sonoriza(sai, TOT=15.7, MARTE=11.35, LIGA=2.5, musica=3.0, media=-18.5):
    m = Mesa(TOT)
    # MÚSICA ("Titan" tem um golpe de orquestra a cada 12 s: 13,7 / 25,7 / 37,7 / 49,7). O 2º cai na ignição e o 3º, maior, no quadro em que Marte aparece; a emenda fica escondida na subida
    E = MARTE - 2.5; a = ler(F + 'titan.mp3', 25.70 - LIGA, E + .9); a = a * 10 ** ((curva(len(a), [(0, 6), (2.2, 5), (LIGA - .05, 0), (LIGA + .6, 0), (5.5, 2), (20, 2)]) + musica) / 20); m.por(a, 0, 0, ataque=.8, soltura=.9)
    b = ler(F + 'titan.mp3', 37.70 - 2.5, TOT - E); b = b * 10 ** ((musica + curva(len(b), [(0, 0), (2.4, 0), (2.5, 3.5), (9, 3.5)])) / 20); m.por(b, E, 0, ataque=.9, soltura=.6)
    # 1. NAVE PERTO: metal enorme rangendo e a passada do painel pela câmera
    m.por('0616', .15, -15, ini=3, vel=.32, ate=2.3, lp=900, ataque=.4, soltura=.5, pan=(-.6, .3), espaco='corredor')
    m.por('1796', .55, -7, vel=.30, lp=1600, ataque=.2, soltura=.6, pan=(-.7, .8)); m.por(AR, 1.15, -16, ini=.0, dur=.9, lp=3500, ataque=.02, soltura=.3, pan=.35)
    # 2. MOTORES: sucção, um instante de silêncio e o RS-25 de verdade; vai ficando longe com a câmera
    m.riser(F + 'rs25_a.wav', 2.0, dur=1.0, db=-14, vel=1.2); r = ler(F + 'rs25_a.wav', 11.10, 4.2); q = ler(F + 'rs25_b.wav', 12.3, 4.2); n = min(len(r), len(q)); r = r[:n]; q = q[:n]
    r = np.stack([r[:, 0] + .5 * q[:, 0], r[:, 1] + 1.1 * q[:, 1]], 1); g = filtro(r, lp=140); r = filtro(r, lp=7000, hp=30); lon = filtro(r, lp=900); k = curva(n, [(0, 0), (1.3, 0), (3.4, 1), (9, 1)]); r = r * (1 - k) + lon * k
    r = (r * 2.0 + g * 2.6) * 10 ** (curva(n, [(0, 0), (.4, 0), (1.5, 3), (2.6, -5), (3.4, -18), (4.2, -40)]) / 20); m.por(r, LIGA - .45, 0, ataque=.02, soltura=.3)
    m.por(IMP, LIGA - .48, -4, hp=25, soltura=.5); m.por(METAL, LIGA - .02, -9, ini=.17, vel=.55, lp=2500, soltura=.6)
    # 3. TRAJETÓRIA: a câmera sobe para ver de cima; o contador marca os dias bem de leve; a câmera mergulha em Marte
    m.por('1800', 4.55, -5, vel=.26, lp=2200, ataque=.35, soltura=.9, pan=(.6, -.5)); m.por('1023', 5.0, -13, vel=.6, lp=300, ataque=.3, soltura=1.5)
    for i in range(9): m.por('2254', 6.0 + i * .5, -31 + i * .5, vel=.8, lp=5000, pan=-.55)
    m.por(SOBE, MARTE - 5.0 / 1.35 - .05, -13, vel=1.35, ate=MARTE - .06, hp=60, ataque=1.6, soltura=.05); m.riser(IMP, MARTE - .04, dur=1.6, db=-6, vel=1.1)
    # 4. MARTE: o golpe, e a nave passando devagar
    m.por(IMP, MARTE - .48, 1, hp=25, soltura=.8); m.por(METAL, MARTE - .02, -11, ini=.17, vel=.4, lp=1500, soltura=1.0); m.por('1023', MARTE, -10, vel=.45, lp=220, ataque=.01, soltura=2)
    m.por('1796', 12.6, -11, vel=.22, lp=1200, ataque=.4, soltura=1.2, pan=(-.8, .7))
    n = int(TOT * SR); f = int(.7 * SR); m.mix[n - f:n] *= np.linspace(1, 0, f)[:, None] ** 1.5; m.mix[n:] = 0; m.finalizar(sai, media=media); return m
if __name__ == '__main__': sonoriza(sys.argv[1])
