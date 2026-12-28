#!/usr/bin/env python3
"""SOM do Short: voz + efeito GRAVADO em cada ação, sem música e sem subida de tensão (regras do dono). Tempos presos às palavras de linha.json.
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
# 1. o raio na cabeça: estalo no primeiro quadro, zumbido e faísca enquanto o raio está aceso
m.pico('static_electric_crackles', .03, -5, .6, .02, ini=1.2); m.pico('0134', .02, -7, .5, .01, ini=1.4, ate_=1.0); m.por(grave(58, .5, 7), 0, -12); m.leito('low_electricity_hum', 0, T('s1', C['s1']['n'] - 13), -25, ataque=.01, soltura=.2); m.leito('static_electric_crackles', .30, T('s1', C['s1']['n'] - 14), -31, hp=700, pan=.25); m.pico('futuristic_zoom_move', T('s1', 10), -17, 1.0, .15); m.pico('0134', T('s1', C['s1']['n'] - 14), -16, .3, .01, ini=2.2, ate_=.8, lp=5000)
# cortes: um sopro diferente em cada um, com o ponto forte no corte
for c, s, a, op in (('s2', 'cinematic_whoosh_fast_transition', -13, {'pan': (-.6, .6)}), ('s3', 'meteor_whoosh', -15, {'antes': .22, 'dur': .8}), ('s4', 'light_ship_engine_flutter_whosh_by', -15, {'antes': .4, 'dur': 1.0}), ('s5', 'cinematic_whoosh_fast_transition', -15, {'vel': 1.25, 'pan': (.6, -.6)}), ('s8', 'futuristic_sweep_pass_by', -14, {'antes': .35, 'dur': 1.1, 'pan': (.7, -.7)}), ('s9', 'cinematic_whoosh_fast_transition', -16, {'vel': .85}), ('s10', 'slow_sweeping_swoosh', -16, {'antes': .5, 'dur': 1.3, 'lp': 3500}), ('s11', 'meteor_whoosh', -16, {'vel': 1.2, 'antes': .2, 'dur': .8, 'pan': (-.5, .5)}), ('s12', 'cinematic_whoosh_deep_impact', -13, {'antes': .3, 'dur': 1.2}), ('s13', 'futuristic_sweep_pass_by', -15, {'vel': 1.15, 'antes': .3, 'dur': 1.0, 'pan': (-.7, .7)})): m.pico(s, T(c), a, **{'antes': .30, 'dur': .7, **op})
# 3. passos no estúdio; 4. a máquina gigante aparece
m.leito('footsteps_in_a_tunnel_loop', T('s3'), fim('s3') + .1, -31, lp=3500, espaco='sala'); m.leito('low_electricity_hum', T('s4'), fim('s4'), -38, lp=500); m.pico('submarine_metal_impact', pal('s4', 'gigante'), -17, 1.4, .02, lp=2200, espaco='vale'); m.por(grave(44, .8, 5), pal('s4', 'gigante'), -18)
# 5. a placa troca para LIGADA e a máquina acorda
l = pal('s5', 'ligada') - 17 / 30; m.pico('electric_switch', l, -8, .4, .01, espaco='sala'); m.pico('machine_activation_short', l + .5, -17, 1.6, .5); m.leito('low_electricity_hum', l, fim('s6') - .35, -29, ataque=.25, soltura=.1); m.pico('metal_grill_quick_hit', l + .02, -17, .3, .01)
# 6. o clarão; 7. silêncio e um zumbido fininho no ouvido
m.pico('space_impact', pal('s6', 'clarão'), -9, 1.8, .02, lp=6000); m.por(grave(50, .8, 5), pal('s6', 'clarão'), -12); m.leito('static_electric_crackles', pal('s6', 'clarão') + .2, fim('s6') - .25, -29, hp=900, ataque=.5, soltura=.06); m.pico('cinematic_tunnel_reverb_woosh', pal('s6', 'sóis'), -14, 1.0, .5, soltura=.35); m.leito('1388', T('s7'), fim('s7'), -45, 4, ataque=.05, soltura=.4)
# 8. o caminho do raio por dentro: entra, passa, sai
m.leito('low_electricity_hum', T('s8', 14), fim('s8') - .1, -31); m.pico('0134', pal('s8', 'nuca'), -11, .45, .01, ini=1.4, ate_=1.0); m.pico('squish_03', pal('s8', 'nuca') + .02, -21, .4, .01, lp=2600); m.leito('static_electric_crackles', pal('s8', 'nuca'), pal('s8', 'nariz') + .2, -31, hp=600, pan=(.5, -.5)); m.pico('squish_02', pal('s8', 'cérebro') + .1, -22, .6, .05, lp=2200, vel=.7); m.pico('0134', pal('s8', 'nariz') - .05, -10, .4, .01, ini=2.2, ate_=.8, pan=-.4)
# 9. coração; 10. a noite e o rosto que estica; 11 e 12. monitor
for k in range(4): m.pico('0243', T('s9', 6) + k * .66, -19, .5, .03, lp=900)
for k in range(int((fim('s10') - T('s10', 14) - .3) / .78) + 1): m.pico('0243', T('s10', 14) + k * .78, -21, .5, .03, lp=700)
for k, z in enumerate((.02, .36, .72)): m.pico(('squish_04', 'squish_05', 'squish_06')[k], pal('s10', 'inchou') + z, -19, .7, .08, vel=.55, lp=2400, pan=.15)
m.pico('cinematic_whoosh_deep_impact', pal('s10', 'irreconhecível'), -15, 1.2, .25, lp=2500)
t = T('s11', 4); k = 0
while t < fim('s12') - .2: m.pico('2254', t, -23, .25, .02, vel=.8, espaco='quarto', pan=.35); t += (.86 if t < T('s12') else .5)
m.por(grave(52, .7, 6), pal('s12', 'sobreviveu'), -13)
# 13. a volta em torno do rosto e o raio chegando de novo (emenda com o começo)
m.pico('slow_sweeping_swoosh', pal('s13', 'ruga'), -20, 2.4, 1.0, lp=3000, pan=(.5, -.5)); m.leito('low_electricity_hum', DUR - .55, DUR, -30, ataque=.5, soltura=.005)
fx = m.mix[:int(DUR * SR)]; v = ler(sys.argv[1])[:len(fx)]; v = np.pad(v, ((0, len(fx) - len(v)), (0, 0))); v = v * 10 ** ((-17.5 - rms(v[np.abs(v).max(1) > .01])) / 20)
e = np.sqrt(np.convolve((v ** 2).mean(1), np.ones(int(.06 * SR)) / int(.06 * SR), 'same')); g = 1 - .42 * np.clip(e / .09, 0, 1)                        # o efeito abaixa um pouco enquanto a voz fala
y = fx * g[:, None] + (0 if len(sys.argv) > 3 else v)
jan = 2 * SR; print('voz menos efeito (dB) a cada 2 s:', [round(float(rms(v[i:i + jan]) - rms((fx * g[:, None])[i:i + jan])), 1) for i in range(0, len(fx) - SR, jan)])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'volume=2.2dB,alimiter=limit=0.89:level=disabled:attack=2:release=60,aresample=48000', '-c:a', 'pcm_s16le', sys.argv[2]], input=y.astype(np.float32).tobytes(), check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', sys.argv[2], '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print([x.strip() for x in r.splitlines() if x.strip().startswith(('I:', 'Peak:', 'LRA:'))][-3:])
