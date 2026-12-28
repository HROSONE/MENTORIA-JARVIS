#!/usr/bin/env python3
"""SOM do Short do buraco na barriga: voz + efeito GRAVADO em cada ação, sem música e sem subida de tensão (regras do dono). Tempos presos às palavras de linha.json.
uso: som.py voz.wav saida.wav [so_efeitos]     efeitos: midia/fx (Mixkit) e biblioteca3d/sons (BigSoundBank e OpenGameArt), fora do Git"""
import sys, os, json, subprocess, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + '/../biblioteca3d/sons')
from mesa import Mesa, ler, filtro, grave, SR
import wave
J = json.load(open(AQ + '/linha.json')); C = J['cenas']; DUR = J['total'] / 30; T = lambda c, f=0: (C[c]['q0'] + f) / 30; fim = lambda c: (C[c]['q0'] + C[c]['n']) / 30
def pal(c, p): return next((C[c]['q0'] + q) / 30 for w, q in C[c]['w'] if w.lower().strip('.,').startswith(p))
def FX(n): return n if n.isdigit() else (f'{AQ}/../bolha_de_ar/midia/fx/{n}.mp3' if os.path.exists(f'{AQ}/../bolha_de_ar/midia/fx/{n}.mp3') else f'{AQ}/../biblioteca3d/sons/oga/{n}.ogg')
rms = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
class M(Mesa):
    def pico(s, som, t, alvo, dur=1.0, antes=.06, ini=0, ate_=None, **k):
        """o ponto mais forte do som cai em t; alvo = pico em dB"""
        v = k.pop('vel', 1.0); a = ler(FX(som), ini, ate_, v); q = np.abs(a).max(1).argmax() / SR; i = max(0, q - antes); a = a[int(i * SR):int((i + dur) * SR)]; t0 = t - (q - i); c = max(0, -t0); s.por(a[int(c * SR):], t0 + c, alvo - 20 * np.log10(np.abs(a).max() + 1e-9), **{'ataque': .004, 'soltura': min(.25, dur * .4), **k})
    def leito(s, som, t, ate, alvo, ini=0, **k):
        a = ler(FX(som), ini); n = int((ate - t) * SR); e = min(int(.2 * SR), len(a) // 4); w = np.linspace(0, 1, e)[:, None] ** .5; c = a[e:].copy(); c[-e:] = c[-e:] * w[::-1] + a[:e] * w; a = np.concatenate([a[:len(a) - e], c[-e:]] + [c] * (1 + n // len(c)))[:n]; s.por(a, t, alvo - rms(filtro(a, k.get('lp'), k.get('hp'))), **{'ataque': .12, 'soltura': .15, **k})
m = M(DUR)
def mole(k, t, db=-15, dur=.5, vel=1.0, **o): m.pico(('squish_01_0', 'squish_02', 'squish_03', 'squish_04', 'squish_05', 'squish_06')[k % 6], t, db, dur, .03, vel=vel, lp=5200, **o)          # coisa molhada
def cai_(k, t, db=-17, vel=1.0, **o): m.pico(('impactsplat01', 'impactsplat03', 'impactsplat05', 'impactsplat07')[k % 4], t, db, .4, .02, vel=vel, **o)
def dentro(c0, c1, db=-33): m.leito('1446', T(c0), fim(c1), db, ini=6, lp=260); m.leito('0150', T(c0), fim(c1), db - 2, ini=8, lp=900, )          # dentro do estômago: grave e borbulho
def campo(c0, c1, db=-33): m.leito('3576', T(c0), fim(c1), db, ini=30, hp=500)
# cortes: um sopro diferente em cada um
for c, s_, a, op in (('e2', 'slow_sweeping_swoosh', -17, {'antes': .35, 'dur': .9, 'vel': 1.3}), ('e3', 'futuristic_zoom_move', -18, {'antes': .2, 'dur': .8}), ('e5', 'cinematic_whoosh_fast_transition', -16, {'pan': (-.6, .6)}), ('e7', 'futuristic_sweep_pass_by', -19, {'antes': .25, 'dur': .7}), ('e9', 'cinematic_whoosh_fast_transition', -17, {'vel': .85, 'pan': (.6, -.6)}), ('e10', 'cinematic_tunnel_reverb_woosh', -18, {'antes': .25, 'dur': .8}), ('e12', 'meteor_whoosh', -18, {'antes': .22, 'dur': .9}), ('e13', 'slow_sweeping_swoosh', -17, {'antes': .35, 'dur': .9, 'vel': 1.5}), ('e15', 'cinematic_whoosh_fast_transition', -16, {'vel': 1.15, 'pan': (-.5, .5)}), ('e17', 'futuristic_sweep_pass_by', -18, {'antes': .3, 'dur': .8, 'vel': 1.2}), ('e18', 'cinematic_tunnel_reverb_woosh', -19, {'antes': .3, 'dur': 1.0, 'vel': .9}), ('e20', 'light_ship_engine_flutter_whosh_by', -18, {'antes': .3, 'dur': 1.0})): m.pico(s_, T(c), a, **op)
# 1 e 2. o buraco; o olho do médico visto de dentro
m.por(grave(46, .7, 6), T('e1', 1), -11); mole(1, T('e1', 2), -14, .6, .8); m.pico('2195', pal('e1', 'barriga'), -22, .8, .2, ini=11.6, ate_=1.2, lp=2600)
dentro('e2', 'e2', -29); mole(3, pal('e2', 'olhava'), -19, .5, .7); mole(4, pal('e2', 'dentro'), -18, .5, .85)
# 3. os números de madeira batem no chão, um a um
QUEDA = (6, 11, 16, 21)
[(m.pico('qubodupImpactWood', T('e3', f), -13 + (k == 3) * 2, .4, .01, vel=1.05 - .10 * k, pan=.4 * (k / 1.5 - 1)), m.por(grave(60 - 4 * k, .3, 8), T('e3', f), -20)) for k, f in enumerate(QUEDA)]
# 4. o tiro
q = pal('e4', 'tiro'); m.leito('0518', T('e4'), q, -33, ini=3, espaco='sala'); m.pico('1204', q - .22, -21, .2, .01, ini=3, ate_=.8, vel=1.2); m.pico('2853', q, -5, 1.6, .01); m.por(grave(44, .8, 5), q, -9); m.pico('2195', q + .28, -13, .8, .10, ini=29.4, lp=3200, espaco='sala'); m.pico('0518', pal('e4', 'pertinho'), -23, .6, .05, ini=9, ate_=1.5, espaco='sala')
# 5 e 6. engole e cai no prato
m.pico('0407', T('e5', 6), -17, .5, .02, ini=1.5, ate_=1.5); m.pico('0407', T('e5', 15), -19, .4, .02, ini=5, ate_=1.5); mole(0, pal('e5', 'engolia') + .15, -15, .6, .75)
mole(2, pal('e6', 'caía'), -15, .4, 1.1); [(cai_(k, T('e6', f), -14 - k, 1 + .08 * k), m.pico('metal_grill_quick_hit', T('e6', f), -23, .25, .005, vel=1.3 + .1 * k)) for k, f in enumerate((6, 12, 18, 25))]
# 7 e 8. respira aliviado; o curativo escorrega; as folhas do calendário
m.pico('2195', T('e7', 12), -17, .8, .25, ini=18.6, ate_=1.3, lp=4500); m.pico('0785', T('e8', 10), -20, .7, .1, ini=6, ate_=1.5, vel=.8, lp=5000); [m.pico('0164', T('e8', f), -22, .4, .05, vel=v, pan=p) for f, v, p in ((3, 1.2, -.5), (18, 1.4, .5), (30, 1.1, -.3))]; m.por(grave(48, .5, 7), pal('e8', 'fechou'), -15); mole(5, pal('e8', 'fechou'), -17, .5, .8)
# 9 a 11. o barbante aperta, entra e sai
m.pico('0785', pal('e9', 'amarrava'), -18, .5, .05, ini=12, ate_=1.2, vel=1.3, hp=300); mole(3, pal('e9', 'amarrava') + .30, -17, .35, 1.2); m.pico('cinematic_whoosh_fast_transition', pal('e9', 'barbante') - .1, -22, .4, .1, vel=1.6)
dentro('e10', 'e10', -29); mole(1, T('e10', 10), -13, .5, .8); cai_(2, T('e10', 22), -17, .8, lp=2600)
q = pal('e11', 'volta') - .25; mole(4, pal('e11', 'puxava') + .08, -12, .5, 1.05); m.pico('cinematic_whoosh_fast_transition', q, -21, .4, .1, vel=1.5, pan=(.4, -.4)); m.pico('2195', pal('e11', 'ver'), -20, .5, .1, ini=11.6, ate_=1, vel=1.1)
# 12. mais de duzentas comidas penduradas
[m.pico('1204', T('e12', 4 + 3.4 * k), -25, .25, .01, ini=3, ate_=.8, vel=1.0 + .05 * (k % 5), pan=.6 * (-1) ** k) for k in range(14)]
# 13 e 14. a lambida; a cara dele
dentro('e13', 'e13', -29); q = pal('e13', 'lambeu'); [mole(k, q + z, a, .45, v, pan=p) for k, z, a, v, p in ((0, .10, -11, .72, 0), (2, .42, -13, .85, .25), (3, .66, -13, .78, -.25))]; m.pico('2109', T('e14', 3), -21, .5, .05, vel=1.5, lp=2600) if False else m.pico('2195', T('e14', 4), -16, .5, .10, ini=29.4, lp=3000)
# 15 a 17. ao ar livre: passos na grama, botinas na tábua, o tempo passando
campo('e15', 'e19', -33); [m.pico('2889', T('e15', f), -19, .3, .02, ini=4 + 1.1 * k, ate_=.6, pan=.2 * (-1) ** k) for k, f in enumerate((3, 18))]; m.pico('2889', T('e15', 10), -20, .3, .02, ini=9, ate_=.6)
[m.pico('qubodupImpactWood', T('e16', 5 + 3 * k), -15 - .6 * k, .25, .01, vel=1.05 + .13 * k, pan=-.5 + .2 * k) for k in range(6)]; m.pico('slow_sweeping_swoosh', pal('e17', '78') + .1, -17, 1.1, .5, vel=1.1); m.por(grave(70, .5, 6), pal('e17', '78') + .1, -20)
# 18 e 19. o caixão ao sol, as moscas
m.leito('0822', T('e18'), fim('e19'), -30, ini=8, hp=150); q = pal('e18', 'morreu'); m.pico('qubodupImpactWood', q, -13, .6, .01, vel=.55); m.por(grave(44, .7, 5), q, -13); m.pico('0518', pal('e18', 'corpo'), -22, 1.0, .1, ini=5, ate_=2, vel=.8); m.pico('1335', T('e19', 5), -24, .4, .01, vel=1.1); m.pico('2195', pal('e19', 'médico') + .12, -13, .6, .10, ini=29.4, lp=3600)
# 20. a digestão e a volta ao começo
dentro('e20', 'e20', -31); [mole(k, T('e20', f), -18, .5, .65 + .05 * k, pan=.3 * (-1) ** k) for k, f in enumerate((14, 34, 52))]; m.pico('slow_sweeping_swoosh', fim('e20') - .1, -15, 1.2, .7, vel=1.1)
fx = m.mix[:int(DUR * SR)]; v = ler(sys.argv[1])[:len(fx)]; v = np.pad(v, ((0, len(fx) - len(v)), (0, 0))); v = v * 10 ** ((-17.5 - rms(v[np.abs(v).max(1) > .01])) / 20)
e = np.sqrt(np.convolve((v ** 2).mean(1), np.ones(int(.06 * SR)) / int(.06 * SR), 'same')); g = 1 - .42 * np.clip(e / .09, 0, 1)                        # o efeito abaixa um pouco enquanto a voz fala
y = fx * g[:, None] + (0 if len(sys.argv) > 3 else v)
jan = 2 * SR; print('voz menos efeito (dB) a cada 2 s:', [round(float(rms(v[i:i + jan]) - rms((fx * g[:, None])[i:i + jan])), 1) for i in range(0, len(fx) - SR, jan)])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'volume=2.2dB,alimiter=limit=0.89:level=disabled:attack=2:release=60,aresample=48000', '-c:a', 'pcm_s16le', sys.argv[2]], input=y.astype(np.float32).tobytes(), check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', sys.argv[2], '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print([x.strip() for x in r.splitlines() if x.strip().startswith(('I:', 'Peak:', 'LRA:'))][-3:])
