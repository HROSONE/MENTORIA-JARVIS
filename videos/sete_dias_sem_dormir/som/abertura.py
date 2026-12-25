#!/usr/bin/env python3
"""Som da abertura (a1 + a2, 212 quadros = 8,83 s). uso: python3 som/abertura.py saida.wav [--voz voz.wav]
Começa num baque com a respiração dele; quando os dois pontos acendem o zumbido do relógio some; quando eles inclinam a cabeça, madeira velha torce devagar."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from teste import desce, sopros, q, Mesa, ler
DUR = 212 / 24
def monta(voz=None):
    m = Mesa(DUR); z = ler('2120', 0, 10); m.por(z, 0, -26, ate=q(98), lp=620, soltura=.05); m.por(desce(z, .4, .9), q(98), -23, lp=620, ataque=.002, soltura=.05); m.por('2118', 0, -48, ate=q(98), lp=2200, hp=300, soltura=.05)
    m.por('0243', 0, -5, lp=230); m.por('0243', 0, -13, vel=.6, lp=200, espaco='quarto')                                              # baque do primeiro quadro
    r = ler('2195', 0, 40); S = sopros(r); alto = sorted(S, key=lambda s: -s[2]); puxa = [s for s in alto if .35 < s[1] - s[0] < 1.6][:6]; solta = [s for s in alto[::-1] if .5 < s[1] - s[0] < 2.2][:6]
    for t, s, v, d in ((.10, solta[0], 1.20, -11), (1.55, puxa[0], 1.25, -12), (2.55, solta[1], 1.18, -14)): m.por('2195', t, d, ini=s[0], dur=min(1.3, s[1] - s[0]), vel=v, espaco='quarto', ataque=.06, soltura=.25)      # ele, exausto
    m.por('0218', .3, -23, ate=q(140), lp=240, ataque=.5, soltura=.3); m.por('0218', q(140), -15, vel=1.18, ate=DUR, lp=260, ataque=.3, soltura=.02)                                     # coração
    m.por('0518', 3.35, -15, ini=.2, dur=.7, vel=.8, espaco='corredor', pan=.35, soltura=.25)                                         # o assoalho estala lá no canto
    m.por('2195', q(104), -7, ini=solta[2][0], dur=.9, vel=.48, espaco='corredor', pan=.3, lp=1300, ataque=.3, soltura=.4)            # os pontos acendem: alguma coisa solta o ar
    m.por('2195', q(108), -13, ini=puxa[1][0], dur=.45, vel=1.45, espaco='quarto', pan=-.15, ataque=.02, soltura=.1)                  # ele prende o ar
    m.por('0518', q(151), -19, ini=3.0, dur=.8, vel=1.1, espaco='quarto', pan=-.2, ataque=.1, soltura=.3)                             # a cama range quando ele inclina a cabeça
    m.por('0243', q(177), -4, vel=.7, lp=180); m.por('0146', q(177) - 1.2, -8, ini=8, vel=.4, ate=DUR, lp=420, ataque=1.0, soltura=.02)
    m.por('3209', q(181), -6, ini=.10, vel=.42, ate=q(209), espaco='corredor', pan=.1, ataque=.15, soltura=.2)                        # a cabeça dela inclina: madeira velha torcendo
    if voz: m.por(voz, 0, 2.5, ini=0, dur=DUR, ataque=.005, soltura=.02)
    return m
if __name__ == '__main__': monta(sys.argv[3] if len(sys.argv) > 3 else None).finalizar(sys.argv[1], media=-22)
