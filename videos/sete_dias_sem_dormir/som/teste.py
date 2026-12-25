#!/usr/bin/env python3
"""Som da cena de teste (d1, 7 s). Só gravações reais do BigSoundBank (a mesa baixa pelo número). uso: python3 som/teste.py saida.wav [--voz voz.wav]
A porta range enquanto ele dorme e cala quando ele acorda; o zumbido morre junto com o abajur; no escuro sobra a respiração de quem está no corredor."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../biblioteca3d/sons')
from mesa import Mesa, ler, filtro, SR
q = lambda f: f / 24                                                        # quadro -> segundo
def desce(a, ate=.25, cai=.45):
    """aparelho desligando: o tom despenca e some"""
    n = int(cai * SR); v = np.linspace(1, ate, n); i = np.cumsum(v).astype(int); i = i[i < len(a)]; return a[i] * np.linspace(1, 0, len(i))[:, None].astype(np.float32) ** 1.5
def sopros(a, larg=.12):
    """onde estão os sopros de uma gravação de respiração: [(início, fim, brilho)] ; inspirar é mais agudo que soltar o ar"""
    m = a.mean(1); h = int(.05 * SR); e = np.array([np.sqrt((m[i:i + h] ** 2).mean()) for i in range(0, len(m) - h, h)]); L = e > e.max() * .22; r, i = [], 0
    while i < len(L):
        if L[i]:
            j = i
            while j < len(L) and L[j]: j += 1
            if (j - i) * .05 >= larg: s = m[i * h:j * h]; F = np.abs(np.fft.rfft(s)) ** 2; f = np.fft.rfftfreq(len(s), 1 / SR); r.append((i * .05, j * .05, float((F * f).sum() / F.sum())))
            i = j
        i += 1
    return r
def monta(voz=None):
    m = Mesa(7.0); z = ler('2120', 0, 9.5); m.por(z, 0, -25, ate=q(98), lp=620, soltura=.02); m.por('2118', 0, -47, ate=7, lp=2200, hp=300, soltura=.02)
    for a, b, d in ((99, 101, -25), (103, 104, -26), (105, 107, -29)): m.por(z, q(a), d, ate=q(b), lp=620, ataque=.004, soltura=.01)      # o zumbido falha com a luz
    m.por(desce(z), q(107), -20, lp=700, ataque=.002, soltura=.01); m.por('0221', .0, -15, ate=1.15, espaco='quarto', pan=-.15, soltura=.3)
    r = ler('2195', 0, 40); S = sopros(r); alto = sorted(S, key=lambda s: -s[2]); puxa = [s for s in alto if .35 < s[1] - s[0] < 1.6][:6]; solta = [s for s in alto[::-1] if .5 < s[1] - s[0] < 2.2][:6]; print('puxar', [tuple(round(x, 2) for x in s) for s in puxa[:3]], 'soltar', [tuple(round(x, 2) for x in s) for s in solta[:3]])
    m.por('2195', .15, -17, ini=solta[1][0], dur=1.5, vel=1.32, ate=1.7, espaco='quarto', pan=-.1, soltura=.3)                         # ele cochilando
    m.por('3209', q(14), -7, ini=.05, ate=q(47), espaco='corredor', pan=.45, ataque=.10, soltura=.025)                                 # a porta range e para no susto
    m.por('2195', q(48), -4, ini=puxa[0][0], dur=.55, vel=1.5, espaco='quarto', ataque=.02, soltura=.08); m.por('0243', q(48), -9, lp=260); m.por('0518', q(47), -16, ini=.2, dur=.5, espaco='quarto', soltura=.2)
    m.por('0613', q(88), -9, ini=.0, dur=.5, vel=.72, espaco='quarto', pan=.15); m.por('0026', q(88), -13, dur=.5, vel=.85, espaco='quarto', pan=.15)
    for f, s, d in ((98, '2143', -5), (101, '2145', -6), (104, '2144', -5), (107, '2143', -3)): m.por(s, q(f), d, espaco='quarto', pan=-.1)
    m.por('0026', q(109), -9, dur=.4, vel=.6, espaco='quarto', pan=-.1)
    m.por('3547', 5.58 - 1.45, -11, ini=6.75, ate=7, lp=520, ataque=.7, soltura=.02); m.por('0218', 5.25, -15, ate=7, lp=300, ataque=.05, soltura=.02)
    m.por('2195', 5.22, -13, ini=puxa[1][0], dur=.5, vel=1.45, espaco='quarto', pan=-.2, soltura=.12)                                   # ele prende o ar
    m.por('2195', q(133), 1, ini=solta[0][0], dur=.8, vel=.50, espaco='corredor', pan=.6, lp=1500, ataque=.25, soltura=.35)             # a coisa respira, no corredor
    m.por('2195', 6.45, 5, ini=puxa[0][0], dur=.5, vel=.50, espaco='corredor', pan=.35, lp=2300, ataque=.12, soltura=.02)              # mais perto
    if voz: m.por(voz, 0, 2.5, ini=132.5, dur=2.6, ataque=.005, soltura=.02)
    return m
if __name__ == '__main__': monta(sys.argv[3] if len(sys.argv) > 3 else None).finalizar(sys.argv[1], media=-22)
