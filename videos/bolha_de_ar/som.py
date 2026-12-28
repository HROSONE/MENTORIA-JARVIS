#!/usr/bin/env python3
"""SOM do Short do homem na bolha de ar: voz + efeito GRAVADO em cada ação, sem música e sem subida de tensão (regras do dono). Tempos presos às palavras de linha.json.
uso: som.py voz.wav saida.wav [so_efeitos]     efeitos: midia/fx (Mixkit) e biblioteca3d/sons (BigSoundBank e OpenGameArt), fora do Git"""
import sys, os, json, subprocess, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + '/../biblioteca3d/sons')
from mesa import Mesa, ler, filtro, grave, SR
import wave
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
def fundo(c0, c1, db=-33, ini=0, **k): m.leito('1446', T(c0), fim(c1), db, ini=ini, lp=330, **k); m.leito('0150', T(c0), fim(c1), db - 3, ini=ini + 1, lp=1700, **k)          # debaixo d'água: mar grave e bolhas distantes
def bolhas_(t, db=-19, dur=.9, ini=5.6, vel=1.0, **k): m.pico('0150', t, db, dur, .05, ini=ini, ate_=1.2, vel=vel, lp=5200, **k)
def respira(t, k, db=-22): m.pico('2195', t, db, 1.1, .5, ini=(2.8, 9.8, 15.4, 22.4)[k % 4] - .8, ate_=1.6, lp=1500, espaco='sala')                                                                 # respiração de dentro do capacete
def onda(c0, c1, db=-32, **k): m.leito('1446', T(c0), fim(c1), db, ini=20, hp=120, **k)
# 1 e 2. o fundo do mar, a mão mole, e o aperto
fundo('c1', 'c2', -31); respira(T('c1', 14), 0, -20); respira(T('c1', 52), 1, -21); bolhas_(pal('c1', 'morto'), -20)
q = pal('c2', 'apertou'); m.por(grave(48, .7, 6), q, -10); m.pico('metal_grill_quick_hit', q, -19, .3, .01, lp=2200); bolhas_(q + .06, -11, 1.3, 11.6, 1.1); m.pico('2195', q + .30, -14, .7, .12, ini=29.4, lp=1900, espaco='sala')
# cortes: um sopro diferente em cada um
for c, s_, a, op in (('c3', 'slow_sweeping_swoosh', -17, {'antes': .4, 'dur': 1.1, 'vel': 1.3}), ('c4', 'cinematic_whoosh_fast_transition', -15, {'pan': (-.6, .6)}), ('c5', 'futuristic_sweep_pass_by', -17, {'antes': .3, 'dur': .9}), ('c7', 'futuristic_zoom_move', -19, {'antes': .2, 'dur': .8}), ('c9', 'cinematic_whoosh_fast_transition', -17, {'vel': .85, 'pan': (.6, -.6)}), ('c10', 'meteor_whoosh', -19, {'antes': .22, 'dur': .8}), ('c12', 'cinematic_tunnel_reverb_woosh', -18, {'antes': .3, 'dur': 1.0}), ('c14', 'slow_sweeping_swoosh', -17, {'antes': .4, 'dur': 1.0, 'vel': 1.5}), ('c15', 'cinematic_whoosh_fast_transition', -16, {'vel': 1.15, 'pan': (-.5, .5)}), ('c16', 'light_ship_engine_flutter_whosh_by', -18, {'antes': .3, 'dur': 1.0})): m.pico(s_, T(c), a, **op)
# 3 e 4. o convés ao sol; o banheiro balançando
onda('c3', 'c3', -29); m.pico('1204', pal('c3', 'cozinheiro'), -22, .5, .02, ini=3, ate_=.8)
onda('c4', 'c4', -37, lp=600); m.leito('low_electricity_hum', T('c4'), fim('c4'), -43, lp=700); m.pico('0616', T('c4', 26), -23, 1.2, .3, ini=.0, ate_=1.6, lp=2600, espaco='sala')
# 5. o barco vira: casco rangendo, pancada na água, engole
onda('c5', 'c5', -26); q = pal('c5', 'virou'); m.pico('2355', q - .1, -14, 1.3, .4, vel=.6, lp=3000); m.pico('1519', q + .25, -9, 1.6, .03, vel=.6); m.por(grave(42, .8, 5), q + .25, -13); m.pico('1521', pal('c5', 'afundou') + .1, -11, 1.6, .05, vel=.7); bolhas_(fim('c5') - .25, -13, 1.2, 9.6, .8)
# 6. descendo de cabeça para baixo, a régua, o baque no fundo
fundo('c6', 'c8', -30, 4); [bolhas_(T('c6', f), -18, .9, (11.6, 15.6, 21.6)[k], .8, pan=.3 * (-1) ** k) for k, f in enumerate((6, 26, 44))]; m.pico('0616', T('c6', 30), -22, 1.4, .3, ini=25.5, ate_=2, vel=.6, lp=1500)
q = pal('c6', '30'); m.pico('submarine_metal_impact', q + .2, -17, 1.6, .02, lp=1800); m.por(grave(38, .9, 5), q + .2, -17)
# 7. as onze luzes apagam, uma a uma
[m.pico('electric_switch', T('c7') + z, -21 + (k == 10) * 3, .3, .01, vel=1 - .02 * k, pan=.35 * (-1) ** k) for k, z in enumerate(np.linspace(.18, 1.02, 11))]
# 8 a 10. a bolha de ar: água batendo na parede, respiração, relógio, garrafa
q = pal('c8', 'bolha'); bolhas_(q, -15, 1.0, 15.6, 1.2); m.leito('0651', T('c8'), fim('c10'), -36, ini=5, lp=3400, espaco='sala'); [m.pico('2195', t, a, .9, .2, ini=i, ate_=1.2, hp=200, espaco='sala') for t, a, i in ((T('c8', 26), -21, 11.6), (T('c9', 30), -23, 18.6), (T('c9', 54), -23, 25.4))]
[m.pico('0007', T('c9') + .17 * k, -26, .12, .01, ini=1.0, ate_=1.1, vel=1.3) for k in range(int(C['c9']['n'] / 30 / .17))]; m.pico('0651', T('c10', 4), -16, .6, .05, ini=7.4, ate_=1, espaco='sala'); m.pico('1335', T('c10', 14), -21, .5, .01, vel=.7, espaco='sala'); [m.pico('0150', T('c10', f), -20, .16, .02, ini=5.9 + k, ate_=.4, vel=.8, lp=1800) for k, f in enumerate((22, 27, 32))]
# 11. mergulho; 12. a lanterna acha a mão; 13. o puxão
m.pico('1520', T('c11', 1), -11, 1.1, .02, lp=4200); fundo('c11', 'c13', -31, 9); [bolhas_(T('c11', f), -18, .9, (9.6, 21.6, 11.6)[k], 1.0, pan=.3 * (-1) ** k) for k, f in enumerate((12, 34, 58))]; respira(T('c11', 44), 2, -21); respira(T('c12', 10), 3, -20); m.pico('electric_switch', T('c12', 3), -19, .3, .01); m.pico('0616', T('c12', 24), -24, 1.0, .3, ini=39.5, ate_=1.5, vel=.6, lp=1400)
q = pal('c13', 'puxou'); m.por(grave(46, .8, 6), q, -9); bolhas_(q + .05, -10, 1.2, 21.6, 1.15); m.pico('cinematic_whoosh_deep_impact', q, -17, .8, .15, lp=2600); m.pico('2195', q + .22, -13, .7, .12, ini=29.4, lp=2000, espaco='sala')
# 14 e 15. hoje, ao sol; o capacete trava
onda('c14', 'c15', -30); q = pal('c15', 'mergulhador') + 1 / 30; m.pico('2414', q + .05, -14, .4, .02, ini=0, ate_=2); m.pico('metal_grill_quick_hit', q, -16, .35, .01, lp=3500); m.pico('2195', q + .30, -20, .4, .1, ini=11.6, lp=1500)
# 16. as telas saem da Terra; a última chega na câmera (emenda com o começo)
q = pal('c16', 'rodou'); [m.pico('cinematic_whoosh_fast_transition', q + z, -21, .5, .12, vel=v, pan=p) for z, v, p in ((-.1, 1.5, (-.7, .2)), (.14, 1.7, (.7, -.2)), (.36, 1.4, (-.4, .7)))]; m.pico('slow_sweeping_swoosh', fim('c16') - .1, -15, 1.2, .7, vel=1.1)
fx = m.mix[:int(DUR * SR)]; v = ler(sys.argv[1])[:len(fx)]; v = np.pad(v, ((0, len(fx) - len(v)), (0, 0))); v = v * 10 ** ((-17.5 - rms(v[np.abs(v).max(1) > .01])) / 20)
e = np.sqrt(np.convolve((v ** 2).mean(1), np.ones(int(.06 * SR)) / int(.06 * SR), 'same')); g = 1 - .42 * np.clip(e / .09, 0, 1)                        # o efeito abaixa um pouco enquanto a voz fala
y = fx * g[:, None] + (0 if len(sys.argv) > 3 else v)
jan = 2 * SR; print('voz menos efeito (dB) a cada 2 s:', [round(float(rms(v[i:i + jan]) - rms((fx * g[:, None])[i:i + jan])), 1) for i in range(0, len(fx) - SR, jan)])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'volume=2.2dB,alimiter=limit=0.89:level=disabled:attack=2:release=60,aresample=48000', '-c:a', 'pcm_s16le', sys.argv[2]], input=y.astype(np.float32).tobytes(), check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', sys.argv[2], '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print([x.strip() for x in r.splitlines() if x.strip().startswith(('I:', 'Peak:', 'LRA:'))][-3:])
