#!/usr/bin/env python3
"""SOM do Short da mulher congelada: voz + efeito GRAVADO em cada ação, sem música e sem subida de tensão (regras do dono). Tempos presos às palavras de linha.json.
uso: som.py voz.wav saida.wav [so_efeitos]     efeitos: midia/fx (Mixkit) e biblioteca3d/sons (BigSoundBank e OpenGameArt), fora do Git"""
import sys, os, json, subprocess, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + '/../biblioteca3d/sons')
from mesa import Mesa, ler, filtro, grave, SR
import wave
PASSO7 = .571
J = json.load(open(AQ + '/linha.json')); C = J['cenas']; DUR = J['total'] / 30; T = lambda c, f=0: (C[c]['q0'] + f) / 30; fim = lambda c: (C[c]['q0'] + C[c]['n']) / 30
def pal(c, p): return next((C[c]['q0'] + q) / 30 for w, q in C[c]['w'] if w.lower().strip('.,').startswith(p))
def FX(n): return n if n.isdigit() else (f'{AQ}/midia/fx/{n}.mp3' if os.path.exists(f'{AQ}/midia/fx/{n}.mp3') else f'{AQ}/../biblioteca3d/sons/oga/{n}.ogg')
rms = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
class M(Mesa):
    def pico(s, som, t, alvo, dur=1.0, antes=.06, ini=0, ate_=None, **k):
        """o ponto mais forte do som cai em t; alvo = pico em dB"""
        v = k.pop('vel', 1.0); a = ler(FX(som), ini, ate_, v); q = np.abs(a).max(1).argmax() / SR; i = max(0, q - antes); a = a[int(i * SR):int((i + dur) * SR)]; t0 = t - (q - i); c = max(0, -t0); s.por(a[int(c * SR):], t0 + c, alvo - 20 * np.log10(np.abs(a).max() + 1e-9), **{'ataque': .004, 'soltura': min(.25, dur * .4), **k})
    def leito(s, som, t, ate, alvo, ini=0, **k):
        a = ler(FX(som), ini); n = int((ate - t) * SR); e = min(int(.2 * SR), len(a) // 4); w = np.linspace(0, 1, e)[:, None] ** .5; c = a[e:].copy(); c[-e:] = c[-e:] * w[::-1] + a[:e] * w; a = np.concatenate([a[:len(a) - e], c[-e:]] + [c] * (1 + n // len(c)))[:n]; s.por(a, t, alvo - rms(filtro(a, k.get('lp'), k.get('hp'))), **{'ataque': .12, 'soltura': .15, **k})
m = M(DUR)
passo_neve = (.50, 1.75, 2.90, 4.15, 5.30)                                                                                    # onde cada pisada começa na gravação 2890
def pisa(t, k, db=-21): m.pico('2890', t, db, .34, .06, ini=passo_neve[k % 5] - .25, ate_=.6, vel=1.0 + .06 * (k % 3 - 1), pan=.12 * (-1) ** k)
def vento(c0, c1, db=-33, **k): m.leito('0146', T(c0), fim(c1), db, ini=k.pop('ini', 5), lp=k.pop('lp', 2600), **k)
# 1 a 3. o rosto congelado estala no primeiro quadro; ela dura na tábua; o gelo estoura e ela fala
m.pico('2205', .03, -7, .9, .02, ini=.5, espaco='sala'); m.pico('2207', pal('c1', 'congelou'), -12, .7, .02); m.leito('0147', 0, fim('c2'), -36, hp=250)
m.pico('0518', pal('c2', 'dura'), -17, .8, .1, lp=3500); m.pico('2205', pal('c2', 'tábua'), -15, .7, .02, ini=1.0, vel=.85)
m.pico('2207', pal('c3', 'acordou') + .02, -7, .8, .02); m.pico('1121', pal('c3', 'acordou') + .05, -15, .7, .02)
# cortes: um sopro diferente em cada um
for c, s_, a, op in (('c2', 'futuristic_zoom_move', -18, {'antes': .2, 'dur': .8}), ('c4', 'cinematic_whoosh_fast_transition', -13, {'pan': (-.6, .6)}), ('c5', 'meteor_whoosh', -16, {'antes': .22, 'dur': .8}), ('c6', 'slow_sweeping_swoosh', -18, {'antes': .4, 'dur': 1.1, 'vel': 1.3}), ('c7', 'cinematic_whoosh_fast_transition', -16, {'vel': .85, 'pan': (.6, -.6)}), ('c10', 'futuristic_sweep_pass_by', -15, {'antes': .35, 'dur': 1.0, 'pan': (.7, -.7)}), ('c11', 'light_ship_engine_flutter_whosh_by', -17, {'antes': .4, 'dur': .9}), ('c12', 'cinematic_whoosh_fast_transition', -16, {'vel': 1.25, 'pan': (-.5, .5)}), ('c13', 'slow_sweeping_swoosh', -17, {'antes': .4, 'dur': 1.4}), ('c15', 'cinematic_whoosh_fast_transition', -16, {'pan': (.6, -.6)}), ('c16', 'meteor_whoosh', -18, {'antes': .3, 'dur': .9, 'vel': .8})): m.pico(s_, T(c), a, **{'antes': .12, 'dur': .6, **op})
m.pico('electric_switch', pal('c4', '19'), -15, .4, .01); m.leito('low_electricity_hum', pal('c4', '19'), fim('c4'), -40, lp=900)
# 5. o carro vem, derrapa e cai na vala de neve
q = pal('c5', 'caiu'); m.leito('0291', T('c5'), q + .25, -25, ini=1, lp=3200, pan=(-.2, .3), soltura=.3); m.pico('2371', q - .15, -20, 1.0, .5, ini=4.3, lp=1800, soltura=.3); m.pico('2452', q + .32, -9, 1.0, .02, lp=1500, vel=.7); m.pico('qubodupImpactMetal', q + .33, -17, .8, .01, lp=2400); m.pico('0148', q + .36, -24, .8, .02, lp=5000); m.por(grave(46, .6, 6), q + .30, -13)
for k in range(3): m.pico('3363', q + .42 + k * .16, -21 - 2 * k, .5, .03, ini=(3.0, 6.6, 10.4)[k], ate_=.8)
vento('c5', 'c5', -35, ini=2)
# 6. o termômetro desce e o gelo cresce na placa
vento('c6', 'c9', -31, ini=8); [m.pico(('2205', '2207')[k % 2], pal('c6', '30') + z, -20 + k, .5, .02, vel=1.2, pan=.2 * (-1) ** k) for k, z in enumerate((-.35, -.1, .15, .5))]; m.pico('0155', pal('c6', 'negativos'), -22, 1.3, .4, lp=3500)
# 7 e 8. passos na neve, a queda diante da porta
for k in range(int(C['c7']['n'] / 30 / PASSO7) + 1): (T('c7') + .22 + k * PASSO7 < fim('c7')) and pisa(T('c7') + .22 + k * PASSO7, k, -19)
q = pal('c8', 'caiu')
for k in range(2): pisa(T('c8') + .02 + k * .20, k, -20)
m.pico('2453', q + .36, -10, .9, .02, lp=2200, vel=.8); m.pico('3363', q + .38, -14, .8, .03, ini=6.6, ate_=1.0); m.por(grave(48, .5, 7), q + .36, -17)
# 9. seis horas em segundos: o relógio corre e o gelo fecha; 10. a agulha quebra
[m.pico('0007', T('c9') + .12 * k, -27, .1, .01, ini=1.0, ate_=1.1, vel=1.5) for k in range(int(C['c9']['n'] / 30 / .12) - 3)]
[m.pico(('2205', '2207')[k % 2], T('c9') + z, -19, .6, .02, vel=(.9, 1.15, 1.0)[k % 3], pan=.25 * (-1) ** k) for k, z in enumerate((.35, .95, 1.6, 2.2))]; m.pico('2207', pal('c9', 'abertos'), -14, .7, .02)
q = pal('c10', 'quebrava') + 4 / 30; m.pico('0518', q - .45, -24, .45, .3, hp=900); m.pico('1121', q, -7, .7, .01, vel=1.5); m.pico('metal_grill_quick_hit', q + .01, -19, .25, .01, hp=1500); m.pico('1335', q + .30, -20, .5, .01, vel=1.3)
# 11. uma única batida em toda a cena, e o bipe
q = pal('c11', 'oito') + 3 / 30; m.pico('0243', q, -6, 1.2, .03, lp=1400, espaco='sala'); m.por(grave(50, .5, 7), q, -13); m.pico('2254', q + .02, -21, .25, .02, vel=.8, espaco='quarto', pan=.2); m.leito('low_electricity_hum', T('c11'), fim('c11'), -42, lp=600)
# 12 a 14. o quarto, o calor chegando, o relógio, ela tagarelando
for t in (T('c12', 10), T('c13', 6), T('c13', 40), T('c14', 30), T('c14', 58)): m.pico('2254', t, -28, .25, .02, vel=.8, espaco='quarto', pan=.35)
m.por(grave(44, .8, 5), pal('c12', 'cortar'), -17); m.leito('2120', T('c13'), fim('c13'), -38, lp=1200, ataque=.5); m.pico('2205', T('c13', 16), -23, .8, .05, ini=.5, lp=5000)
[m.pico('0007', T('c14') + .16 * k, -21, .12, .01, ini=1.0, ate_=1.1, vel=1.25) for k in range(5)]; m.pico('electric_switch', pal('c14', 'meio-dia') + .1, -22, .3, .01, hp=900); m.pico('cinematic_whoosh_fast_transition', pal('c14', 'meio-dia') + .30, -17, .6, .15, vel=1.1)
# 15. em casa; 16. chaves na mão e o vidro que congela (emenda com o começo)
m.pico('0445', pal('c16', 'pega') - .2, -21, .7, .05, ini=2, hp=700, pan=-.2); vento('c16', 'c16', -30, ini=20)
[m.pico(('2205', '2207')[k % 2], pal('c16', 'gelo') + z, -21 + 1.2 * k, .7, .02, vel=(1.2, .95, 1.05, .9)[k % 4], pan=.3 * (-1) ** k) for k, z in enumerate((-1.1, -.55, -.05, .45, .95))]; m.pico('0243', pal('c16', 'porque') + .15, -17, .6, .03, lp=900)
fx = m.mix[:int(DUR * SR)]; v = ler(sys.argv[1])[:len(fx)]; v = np.pad(v, ((0, len(fx) - len(v)), (0, 0))); v = v * 10 ** ((-17.5 - rms(v[np.abs(v).max(1) > .01])) / 20)
e = np.sqrt(np.convolve((v ** 2).mean(1), np.ones(int(.06 * SR)) / int(.06 * SR), 'same')); g = 1 - .42 * np.clip(e / .09, 0, 1)                        # o efeito abaixa um pouco enquanto a voz fala
y = fx * g[:, None] + (0 if len(sys.argv) > 3 else v)
jan = 2 * SR; print('voz menos efeito (dB) a cada 2 s:', [round(float(rms(v[i:i + jan]) - rms((fx * g[:, None])[i:i + jan])), 1) for i in range(0, len(fx) - SR, jan)])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'volume=2.2dB,alimiter=limit=0.89:level=disabled:attack=2:release=60,aresample=48000', '-c:a', 'pcm_s16le', sys.argv[2]], input=y.astype(np.float32).tobytes(), check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', sys.argv[2], '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print([x.strip() for x in r.splitlines() if x.strip().startswith(('I:', 'Peak:', 'LRA:'))][-3:])
