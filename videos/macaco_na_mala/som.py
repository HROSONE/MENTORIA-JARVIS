#!/usr/bin/env python3
"""SOM do Short do macaco na mala: voz do dono + efeito GRAVADO em cada ação + música brincalhona que muda com a história e PARA na pancada da mala e no susto. Tempos presos às palavras de linha.json.
uso: som.py voz.wav saida.wav [so_efeitos]     música: Kevin MacLeod (incompetech.com, CC BY 4.0), pasta em MUS     efeitos: Mixkit (pasta em FXB) e biblioteca3d/sons (BigSoundBank), fora do Git     SEM_MUSICA=1 sai sem música"""
import sys, os, json, subprocess, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + '/../biblioteca3d/sons')
from mesa import Mesa, ler, filtro, grave, SR
B = os.environ.get('BASE', '/tmp/claude-0/s/667494073717/scratchpad/macaco'); MUS, FXB = B + '/mus', B + '/fxb/mp3'
J = json.load(open(AQ + '/linha.json')); C = J['cenas']; DUR = J['total'] / 30; T = lambda c, f=0: (C[c]['q0'] + f) / 30; fim = lambda c: (C[c]['q0'] + C[c]['n']) / 30
def pal(c, p): return next((C[c]['q0'] + q) / 30 for w, q in C[c]['w'] if w.lower().strip('.,').startswith(p))
def FX(n): return n if n.isdigit() else next((p for p in (f'{FXB}/{n}.mp3', f'{AQ}/../bolha_de_ar/midia/fx/{n}.mp3') if os.path.exists(p)), f'{AQ}/../biblioteca3d/sons/oga/{n}.ogg')
rms = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
class M(Mesa):
    def pico(s, som, t, alvo, dur=1.0, antes=.06, ini=0, ate_=None, **k):
        """o ponto mais forte do som cai em t; alvo = pico em dB"""
        v = k.pop('vel', 1.0); a = ler(FX(som), ini, ate_, v); q = np.abs(a).max(1).argmax() / SR; i = max(0, q - antes); a = a[int(i * SR):int((i + dur) * SR)]; t0 = t - (q - i); c = max(0, -t0); s.por(a[int(c * SR):], t0 + c, alvo - 20 * np.log10(np.abs(a).max() + 1e-9), **{'ataque': .004, 'soltura': min(.25, dur * .4), **k})
    def leito(s, som, t, ate, alvo, ini=0, **k):
        a = ler(FX(som), ini); n = int((ate - t) * SR); e = min(int(.2 * SR), len(a) // 4); w = np.linspace(0, 1, e)[:, None] ** .5; c = a[e:].copy(); c[-e:] = c[-e:] * w[::-1] + a[:e] * w; a = np.concatenate([a[:len(a) - e], c[-e:]] + [c] * (1 + n // len(c)))[:n]; s.por(a, t, alvo - rms(filtro(a, k.get('lp'), k.get('hp'))), **{'ataque': .12, 'soltura': .15, **k})
m = M(DUR); W = 'cinematic_whoosh_fast_transition'; SW, TU, SP, ZO = 'slow_sweeping_swoosh', 'cinematic_tunnel_reverb_woosh', 'futuristic_sweep_pass_by', 'futuristic_zoom_move'
def passo_(c, f, k=0, db=-18, vel=.92): m.pico('1318', T(c, f), db, .20, .01, ini=1.0 + .62 * (k % 9), ate_=.55, vel=vel, pan=.15 * (-1) ** k)
def baque(t, f=52, dur=.45, db=-14): m.por(grave(f, dur, 7), t, db)
def mac(som, t, db, dur=.5, vel=1.0, ini=0, ate_=None, **o): m.pico(som, t, db, dur, .08, ini=ini, ate_=ate_, vel=vel, **o)
G1, G2, GR, PE = 'monkey_excited_screech', 'little_monkey_screech', 'excited_monkey_grunt', 'excited_monkey_thumping_chest_call'
# um sopro diferente em cada corte
for c, s_, a, op in (('m02', ZO, -18, dict(antes=.2, dur=.6)), ('m03', SP, -20, dict(antes=.25, dur=.6)), ('m04', W, -17, dict(pan=(.6, -.6))), ('m05', SW, -18, dict(antes=.35, dur=.8, vel=1.4)), ('m06', W, -17, dict(vel=1.15, pan=(-.5, .5))), ('m07', TU, -19, dict(antes=.2, dur=.6)),
                    ('m08', W, -19, dict(vel=.9)), ('m09', SP, -21, dict(antes=.2, dur=.6, vel=.9)), ('m10', W, -18, dict(vel=1.05, pan=(.5, -.5))), ('m11', ZO, -19, dict(antes=.2, dur=.6, vel=.9)), ('m12', SW, -18, dict(antes=.3, dur=.8, vel=1.5)), ('m13', W, -18, dict(pan=(-.6, .6))), ('m14', ZO, -19, dict(antes=.2, dur=.6, vel=1.1)), ('m15', W, -18, dict(vel=.95))): m.pico(s_, T(c), a, **op)
# ambiente: passarinho e rua nas cenas de fora; dentro do carro, estrada abafada
m.leito('3575', 0, T('m10', 6), -33, ini=6, hp=250); m.leito('3575', T('m13'), DUR, -34, ini=40, hp=250); m.leito('3099', T('m10', 6), T('m13'), -31, ini=20, lp=2600)
# 1 a 3. o cacho cai na mala (23); o macaco repara
baque(T('m01', 22), 62, .4, -13); m.pico('qubodupImpactWood', T('m01', 22), -17, .4, .01, vel=.75, lp=2500); m.pico('0986', T('m01', 21), -22, .4, .05, ini=4, ate_=2)
mac(GR, pal('m02', 'macaco') + .10, -13, .55, 1.15, 1.5, .8); mac(G2, T('m03', 34), -15, .5, 1.05, 0, .7)
# 4 a 6. passos, mapa, a corrida
[passo_('m04', 5 + 7 * k, k, -21) for k in range(6)]; m.pico('1251', T('m05', 6), -21, .4, .05, ini=2, ate_=1.6); [passo_('m05', 22 + 3 * k, k, -22, 1.6) for k in range(5)]; [m.pico(x_, T('m05', 23), -21, .2, .5) for x_ in ()]; [passo_('m06', 1 + 2.4 * k, k, -18, 1.55) for k in range(10)]; mac(PE, T('m06', 8), -14, .5, 1.25, .8, .6)
# 7. pula, agarra (7), a tampa bate (17)
m.pico(W, T('m07', 5), -14, .5, .15, vel=1.3); mac(G1, T('m07', 9), -9, .5, 1.05, 0, .7); m.pico('0616', T('m07', 13), -20, .35, .1, ini=9, ate_=2, vel=1.5)
Q = T('m07', 17); m.pico('car_door_slam', Q, -5.5, .7, .01); m.pico('getting_into_a_car', Q + .01, -12, .9, .02, ini=3, ate_=1.4, vel=.85); baque(Q, 46, .6, -10); mac(G2, Q + .22, -19, .45, .95, .4, .8, lp=1800)
# 8 e 9. ele ouve de longe e dá de ombros; tapinha no vidro
mac(GR, T('m09', 18), -17, .5, 1.2, 1.3, .8, lp=2400)
# 10 e 11. liga e sai
m.pico('car_engine_start', T('m09', 20), -13, .8, .1, vel=1.05); m.pico('fast_car_drive_by', T('m10', 12), -11, 1.1, .45, vel=1.1, pan=(-.3, .4)); m.leito('0291', T('m10'), T('m13', 3), -31, ini=1, lp=900)
# 12. come sem parar; no fim, suspira
[m.pico('0986', T('m12', f), -13, .28, .03, ini=6 + 2.1 * k, ate_=1.5, vel=1.15, espaco='carro') for k, f in enumerate((2, 7, 12, 21, 26, 31))]; [m.pico('0990', T('m11', f), -21, .3, .03, ini=3 + 2 * k, ate_=1.5, lp=2600) for k, f in enumerate((8, 20))]; mac(GR, T('m12', 40), -13, .8, .82, 1.9, .7, espaco='carro')
# 13 a 15. chega, abre, a cara dele; a última mordida
m.pico('car_door_close', T('m13', 2), -14, .7, .02, ate_=.8); [passo_('m13', 5 + 6 * k, k, -19) for k in range(4)]; m.pico('0037', T('m14', 1), -14, .4, .05); m.pico('0616', T('m14', 8), -21, .4, .1, ini=30, ate_=2, vel=1.3); m.pico('0243', T('m14', 16), -10, .6, .02)
[m.pico('0986', T('m15', f), -13, .3, .03, ini=20 + 2 * k, ate_=1.5) for k, f in enumerate((4, 11))]; mac(GR, T('m15', 22), -12, .5, 1.05, .6, .7); mac(G1, T('m15', 40), -9, .6, 1.1, .9, .8)
fx = m.mix[:int(DUR * SR)]; v = ler(sys.argv[1])[:len(fx)]; v = np.pad(v, ((0, len(fx) - len(v)), (0, 0))); v = v * 10 ** ((-17.5 - rms(v[np.abs(v).max(1) > .01])) / 20)
ROT = [          # (música, segundo em que entra, começo, fim, ganho a mais em dB, cauda): troca com a história
    ('Monkeys_Spinning_Monkeys', .0, 0, T('m02'), 0, .06),                     # o cacho de banana: feira alegre
    ('Sneaky_Snitch', .0, T('m02'), Q - .02, 1, .03),                          # o macaco repara e chega de fininho; a pancada CORTA a música
    ('Scheming_Weasel_faster', .0, pal('m08', 'achou'), T('m10'), 1, .06),     # silêncio cômico depois da pancada; ele acha normal
    ('Monkeys_Spinning_Monkeys', 5.0, T('m10'), T('m14', 8), 1, .05),          # estrada e comilança
    ('Fluffing_a_Duck', .0, T('m15', 2), DUR, 1, 0)]                           # susto sem música; a cara de pau do macaco e emenda com o começo
mus = np.zeros_like(fx); ALVO = -17.5 - float(os.environ.get('ABAIXO', 11))
for f, ini, t0, t1, ex, cauda in ROT:
    a = ler(f'{MUS}/{f}.mp3', 0, None); s0 = np.argmax(np.abs(a).max(1) > .03) / SR if ini == 0 else ini; a = a[int(max(0, s0 - .01) * SR):int((s0 + t1 - t0 + .5) * SR)]; g = min(10 ** ((ALVO + ex - rms(filtro(a, None, 220))) / 20), 10 ** ((-22.5 - rms(a)) / 20)); a = a * g; w = int(.006 * SR); s_ = int(max(.03, cauda) * SR); a[:w] *= np.linspace(0, 1, w)[:, None]; n = int((t1 - t0 + cauda) * SR); a = a[:n]; a[-s_:] *= np.linspace(1, 0, s_)[:, None]; i0 = int(t0 * SR); a = a[:len(mus) - i0]; mus[i0:i0 + len(a)] += a
if os.environ.get('SEM_MUSICA'): mus *= 0
e = np.sqrt(np.convolve((v ** 2).mean(1), np.ones(int(.06 * SR)) / int(.06 * SR), 'same')); g = 1 - .38 * np.clip(e / .09, 0, 1); gm = 1 - .16 * np.clip(e / .09, 0, 1)
y = fx * g[:, None] + mus * gm[:, None] + (0 if len(sys.argv) > 3 else v); h = lambda a: rms(filtro(a, None, 220))
print('voz menos música (dB):', {f'{r[0][:9]} {r[2]:.1f}s': round(float(h(v[int(r[2] * SR):int(r[3] * SR)]) - h((mus * gm[:, None])[int(r[2] * SR):int(r[3] * SR)])), 1) for r in ROT}); print('voz menos efeito a cada 1 s:', [round(float(rms(v[i:i + SR]) - rms((fx * g[:, None])[i:i + SR])), 1) for i in range(0, len(fx) - SR, SR)])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'volume=2.2dB,alimiter=limit=0.80:level=disabled:attack=2:release=60,aresample=48000', '-c:a', 'pcm_s16le', sys.argv[2]], input=y.astype(np.float32).tobytes(), check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', sys.argv[2], '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print([x.strip() for x in r.splitlines() if x.strip().startswith(('I:', 'Peak:', 'LRA:'))][-3:])
