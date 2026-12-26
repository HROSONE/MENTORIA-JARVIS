"""SOM da cena do quarto (b13 + b14). uso: python3 som_quarto.py saida.wav [trilha.mp3 início dB]
Efeitos gravados de verdade (Mixkit e BigSoundBank, fora do Git: midia/som/casa/): mala 0802, casaco esfregado 1104, pano 0013, pote apoiado, riso de criança, passarinhos. Sem riser (o dono não quer)."""
import os, sys, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + '/../biblioteca3d/sons'); from mesa import Mesa, ler, filtro, SR
C = AQ + '/midia/som/casa/'; ROCA, PANO, MALA, POTE, RISO, PASSAROS = C + 'bsb_1104.ogg', C + 'bsb_0013.ogg', C + 'bsb_0802.ogg', C + 'set_down_jelly_jar.mp3', C + 'happy_child_laughing.mp3', C + 'morning_birds_singing.mp3'
def rms(a): return 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
def nivel(som, ini, dur): a = ler(som, ini, dur); return 20 * np.log10(np.abs(a).max() + 1e-9)
def efeitos(m, TOT):
    def p(som, pico, t, alvo, antes=.12, dur=.5, **k): k.setdefault('lp', 5200 if som == ROCA else 11000); ini = max(0, pico - antes); m.por(som, t - (pico - ini), alvo + 9 - nivel(som, ini, dur), ini=ini, dur=dur, ataque=k.pop('ataque', .02), soltura=k.pop('soltura', .15), espaco='quarto', **k)      # alvo + 9 = pico em dB
    b = ler(PASSAROS, 20, TOT); m.por(PASSAROS, 0, -31 - rms(b), ini=20, dur=TOT, ataque=.8, soltura=1.0, lp=5500, hp=500, pan=.5)            # manhã do lado de fora da janela
    p(ROCA, .50, 2.25, -24, dur=.5, antes=.2)                                                                                                    # ele se mexe
    p(ROCA, 1.54, 3.50, -18, dur=.7, antes=.3); p(PANO, .86, 4.08, -12, dur=.6, antes=.1); p(PANO, .18, 4.40, -17, dur=.35)                      # leva a camisa, pousa, a beirada cai
    for k, (s, x) in enumerate(((2.68, 5.02), (3.60, 5.33), (4.64, 5.64))): p(ROCA, s, x, -15, dur=.34, antes=.15, pan=(-.2, .2)[k % 2])         # alisa
    p(ROCA, 5.96, 6.15, -17, dur=.6, antes=.3, pan=-.4)                                                                                         # a mãe chega
    p(PANO, 2.58, 7.45, -16, dur=.5); p(POTE, .02, 7.68, -10, antes=.02, dur=.5); p(ROCA, 7.32, 7.97, -15, dur=.45, antes=.2)                      # o pote desce, encosta e entra no meio das roupas
    p(POTE, .02, 8.36, -14, antes=.02, dur=.35, vel=1.25); p(POTE, .02, 8.69, -15, antes=.02, dur=.35, vel=1.3)                                    # dois tapinhas na tampa
    p(RISO, .76, 10.12, -14, antes=.4, dur=2.0, soltura=.4)                                                                                       # ele ri
    p(MALA, 3.1, 12.25, -20, dur=.45, antes=.25); p(MALA, 3.72, 12.95, -10, antes=.10, dur=.9, soltura=.4); p(PANO, .86, 13.72, -15, dur=.4)       # a tampa desce, fecha, e a mão dá um tapinha
def sonoriza(sai, TOT, trilha=AQ + '/midia/som/mus/our_journey.mp3', ini=9.9, musica=-28.5, media=-20.0):
    m = Mesa(TOT); efeitos(m, TOT); a = ler(trilha, ini, TOT); m.por(trilha, 0, musica - rms(a), ini=ini, dur=TOT, ataque=.5, soltura=1.4); n = int(TOT * SR); f = int(.5 * SR); m.mix[n - f:n] *= np.linspace(1, 0, f)[:, None] ** 1.3; m.mix[n:] = 0; m.finalizar(sai, media=media)
if __name__ == '__main__': sonoriza(sys.argv[1], 346 / 24, **(dict(trilha=sys.argv[2], ini=float(sys.argv[3]), musica=float(sys.argv[4])) if len(sys.argv) > 4 else {}))
