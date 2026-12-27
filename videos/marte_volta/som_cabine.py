"""SOM da cena da cabine (c2 + c3): motor e tremedeira, a mala solta, o pote bate no capacete, o motor DESLIGA e fica silêncio. uso: python3 som_cabine.py saida.wav [trilha_calma.mp3 início dB]
Gravações de verdade, fora do Git: midia/som/fx (Mixkit), midia/som/casa (Mixkit e BigSoundBank), midia/som/cab (FSD50K, domínio público CC0: metal tremendo 421154, fivelas 405043, ventilação desligando 395881; BigSoundBank 2195 respiração). Sem riser."""
import os, sys, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + '/../biblioteca3d/sons'); from mesa import Mesa, ler, filtro, SR
FX = lambda n: AQ + f'/midia/som/fx/{n}.mp3'; C = AQ + '/midia/som/casa/'; B = AQ + '/midia/som/cab/'
def rms(a): return 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
SOLTA, BATE, DESLIGA, TOQUE = 2.90, 4.72, 5.60, 12.70
def efeitos(m, TOT):
    def p(som, pico, t, alvo, antes=.10, dur=.5, **k):                                                   # o ponto "pico" do arquivo cai no instante t; alvo = pico em dB
        ini = max(0, pico - antes); a = ler(som, ini, dur); m.por(som, t - (pico - ini), alvo - 20 * np.log10(np.abs(a).max() + 1e-9), ini=ini, dur=dur, ataque=k.pop('ataque', .01), soltura=k.pop('soltura', .15), **k)
    def f(som, t, ate, alvo, ini=0, **k): a = ler(som, ini, ate - t); m.por(som, t, alvo - rms(a), ini=ini, ate=ate, ataque=k.pop('ataque', .05), soltura=k.pop('soltura', .10), **k)   # fundo: alvo = média em dB
    f(FX('space_rocket_full_power_turbine'), 0, DESLIGA + .08, -24, ini=.5, hp=70); f(FX('rocket_ignition_flames'), 0, DESLIGA + .06, -24, ini=.6, hp=250)                                   # o motor
    f(B + 'fs_421154.wav', 0, DESLIGA + .15, -26, ini=2, hp=700, pan=.5); f(B + 'fs_405043.wav', 0, DESLIGA + .10, -28, ini=5.6, hp=600, pan=-.5)                                            # tudo tremendo: metal e fivelas
    for t, s in ((.55, .40), (1.30, .55), (1.95, .40), (2.45, .55), (2.72, .40)): p(C + 'bsb_0801.ogg', s, t, -13, dur=.30, antes=.05, pan=.45)                                             # a mala batendo no bagageiro
    p(C + 'shut_and_lock.mp3', .05, SOLTA, -4, antes=.03, dur=.4, pan=.35); p(B + 'fs_405043.wav', 6.05, SOLTA + .04, -8, dur=.6, pan=.35)                                                  # as fitas soltam
    p(FX('cinematic_whoosh_fast_transition'), 1.05, 3.42, -4, antes=1.0, dur=1.3, pan=(.2, -.6)); p(C + 'bsb_0802.ogg', 3.62, 3.99, -4, dur=.6, pan=-.5); p(FX('movie_trailer_whoosh_hit'), 3.05, 3.99, -9, antes=.05, dur=.7)   # a mala passa voando e bate lá atrás
    p(FX('fast_rocket_whoosh'), 1.05, 4.62, -9, antes=.45, dur=.75, vel=1.25, hp=300, pan=(.8, .1)); p(C + 'set_down_jelly_jar.mp3', .02, BATE, -1.5, antes=.02, dur=.6, vel=.9); p(C + 'plastic_cd_box_closed_hard.mp3', .33, BATE, -7, dur=.35); p(FX('meteor_whoosh'), .3, 5.0, -14, dur=.8, hp=400, pan=(.3, -.8))   # o pote bate no capacete e segue
    p(C + 'shut_and_lock.mp3', .60, DESLIGA, -8, dur=.4); f(B + 'fs_395881.wav', DESLIGA, 7.0, -33, ini=7.2, soltura=1.0)                                                                   # desliga: um estalo e a ventilação morrendo
    for t, s, a in ((6.55, 4.25, -13), (8.55, 5.5, -17), (10.75, 9.45, -19)): p(B + 'bsb_2195.ogg', s, t, a, antes=.45, dur=1.15, vel=1.18, lp=5200, hp=220, ataque=.15, soltura=.4)      # só ele respirando dentro do capacete
    p(C + 'bsb_1104.ogg', 1.54, 7.1, -22, antes=.3, dur=.7); p(C + 'bsb_1104.ogg', .50, 11.75, -21, antes=.2, dur=.6)                                                                      # a roupa quando os braços sobem
    p(C + 'set_down_jelly_jar.mp3', .02, TOQUE, -9, antes=.02, dur=.5, vel=1.35)                                                                                                             # o dedo no vidro
def sonoriza(sai, TOT=15.0, calma=AQ + '/midia/som/mus/staring_at_the_night_sky.mp3', ini=0.0, musica=-27.0, tambor=11.0, media=-19.0):
    m = Mesa(TOT); efeitos(m, TOT); t = AQ + '/midia/som/mus/epical_drums_01.mp3'; a = ler(t, tambor, DESLIGA); m.por(t, 0, -25 - rms(a), ini=tambor, dur=DESLIGA + .05, ataque=.1, soltura=.06)
    a = ler(calma, ini, TOT - 8.3); m.por(calma, 8.3, musica - rms(a), ini=ini, dur=TOT - 8.3, ataque=1.5, soltura=.8); n = int(TOT * SR); f = int(.4 * SR); m.mix[n - f:n] *= np.linspace(1, 0, f)[:, None]; m.mix[n:] = 0; m.finalizar(sai, media=media)
if __name__ == '__main__': sonoriza(sys.argv[1], **(dict(calma=sys.argv[2], ini=float(sys.argv[3]), musica=float(sys.argv[4])) if len(sys.argv) > 4 else {}))
