#!/usr/bin/env python3
"""SOM do Short do homem que vendeu a Torre Eiffel: voz + efeito GRAVADO em cada ação, sem música e sem subida de tensão (regras do dono). Tempos presos às palavras de linha.json.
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
W = 'cinematic_whoosh_fast_transition'; HITS = (30, 42, 56)
def papel(t, db=-19, ini=2, dur=.4, vel=1.0, **o): m.pico('1251', t, db, dur, .05, ini=ini, ate_=1.6, vel=vel, **o)
def nota_(t, db=-22, k=0, **o): m.pico('0164', t, db, .3, .04, vel=1.3 + .12 * (k % 4), **o)
def passo_(c, f, k=0, db=-18, vel=.92): m.pico('1318', T(c, f), db, .20, .01, ini=1.0 + .62 * (k % 9), ate_=.55, vel=vel, pan=.15 * (-1) ** k)
def madeira(t, db=-15, vel=1.0, **o): m.pico('qubodupImpactWood', t, db, .4, .01, vel=vel, **o)
def rua(c, db=-33): m.leito('3576', T(c), fim(c), db, ini=30, hp=500)
def hotel(c0, c1, db=-34): m.leito('0480', T(c0), fim(c1), db, ini=20, lp=2400)
# cortes: um sopro diferente em cada um
for c, s_, a, op in (('t2', W, -17, {'pan': (.6, -.6)}), ('t3', 'slow_sweeping_swoosh', -17, {'antes': .35, 'dur': .9, 'vel': 1.4}), ('t4', 'futuristic_sweep_pass_by', -19, {'antes': .25, 'dur': .7}), ('t5', 'futuristic_zoom_move', -17, {'antes': .2, 'dur': .8}), ('t6', W, -18, {'vel': .9, 'pan': (-.5, .5)}), ('t7', 'meteor_whoosh', -18, {'antes': .22, 'dur': .9}), ('t8', W, -19, {'vel': 1.2}), ('t9', 'cinematic_tunnel_reverb_woosh', -19, {'antes': .25, 'dur': .8}), ('t12', 'futuristic_sweep_pass_by', -20, {'antes': .25, 'dur': .6, 'vel': 1.2}), ('t15', 'slow_sweeping_swoosh', -17, {'antes': .35, 'dur': .9, 'vel': 1.5}), ('t16', W, -18, {'vel': 1.1, 'pan': (.5, -.5)}), ('t18', 'cinematic_tunnel_reverb_woosh', -20, {'antes': .25, 'dur': .7, 'vel': 1.2}), ('t20', 'light_ship_engine_flutter_whosh_by', -19, {'antes': .3, 'dur': .9}), ('t21', W, -18, {'vel': .95, 'pan': (-.6, .6)}), ('t22', 'slow_sweeping_swoosh', -18, {'antes': .35, 'dur': 1.0}), ('t24', 'futuristic_zoom_move', -18, {'antes': .2, 'dur': .7, 'vel': 1.15}), ('t25', W, -18, {'vel': 1.05, 'pan': (.6, -.6)})): m.pico(s_, T(c), a, **op)
# 1 e 2. a etiqueta balança na torre de ferro
m.por(grave(48, .6, 6), T('t1', 1), -13); m.pico('0785', T('t1', 3), -18, .5, .05, ini=6, ate_=1.5, hp=300); m.pico('0322', T('t1', 14), -27, .7, .1, vel=.7, lp=4500); m.pico('qubodupImpactMetal', pal('t1', 'torre'), -22, .6, .01, vel=.7)
# 3. os números de ferro batem no chão
[(m.pico('qubodupImpactMetal', T('t3', f), -13 + (k == 3) * 2, .7, .01, vel=.95 - .09 * k, pan=.4 * (k / 1.5 - 1)), m.por(grave(58 - 4 * k, .35, 7), T('t3', f), -17)) for k, f in enumerate((6, 11, 16, 21))]; m.pico(W, T('t3', 36), -20, .4, .15, vel=1.4)
# 4 e 5. o jornal; a torre velha range e solta casca; notas voam
papel(T('t4', 3), -16, 3); m.pico('0616', pal('t5', 'tava'), -21, 1.0, .1, ini=8, ate_=4, vel=.75, lp=4200); [m.pico('0303', pal('t5', 'velha') + .1 * k, -28, .25, .02, vel=1.5 + .2 * k) for k in range(3)]; [nota_(pal('t5', 'cara') + .11 * k, -19, k, pan=.5 * (-1) ** k) for k in range(6)]
# 6. três carimbadas
[(madeira(T('t6', f), -10 - k, .82 + .04 * k), m.por(grave(66, .22, 9), T('t6', f), -16), papel(T('t6', f + 6), -23, 5 + 2 * k, .35)) for k, f in enumerate(HITS)]
# 7 e 8. o convite voa até a mão; a fechadura
[papel(T('t7', f), -24, 2 + k, .3, 1.4, pan=p) for k, (f, p) in enumerate(((4, .6), (11, .2)))]; papel(pal('t7', 'ferro'), -15, 9, .4, 1.1); m.pico('0037', T('t8', 5), -19, .6, .02, ini=.2, ate_=1.4)
hotel('t8', 't14')
# 9 e 10. o lustre tilinta; ele mostra o papel; a torrinha
m.pico('1335', T('t9', 4), -23, .9, .01, vel=1.25, hp=1500); m.pico('1335', T('t9', 11), -26, .7, .01, vel=1.5, hp=1800, pan=-.4); papel(pal('t10', 'governo') - .15, -18, 12); m.pico('qubodupImpactMetal', pal('t10', 'torre') + .05, -23, .4, .01, vel=1.7)
# 11. desmonta em ferro-velho
q = pal('t11', 'sucata') - .05; m.pico('1382', q, -11, .9, .02, ini=0, ate_=4, vel=1.1); [m.pico('qubodupImpactMetal', q + d, -17 - 2 * k, .35, .005, vel=v, pan=p) for k, (d, v, p) in enumerate(((.05, 1.5, -.3), (.14, 1.9, .3), (.24, 1.7, 0), (.38, 2.1, .4)))]
# 13 e 14. o dinheiro bate na mesa
[(madeira(T('t14', f), -14 - (k == 0) * 2, 1.35 + .08 * k), papel(T('t14', f), -20, 4 + k, .25, 1.3)) for k, f in enumerate((1, 3, 6, 9))]; [nota_(pal('t14', 'pagou') + .10 + .09 * k, -21, k, pan=.4 * (-1) ** k) for k in range(4)]
# 15. passos apressados na alameda, a mala, as notas
rua('t15'); [passo_('t15', 5 + 11.7 * k, k) for k in range(5)]; m.pico('0802', T('t15', 14), -22, .5, .05, ini=1, ate_=2); [nota_(T('t15', 8 + 8 * k), -24, k, pan=-.3) for k in range(6)]
# 16 e 17. um jornal por dia; a notícia do pão
m.leito('0007', T('t16'), fim('t16'), -30, ini=1); [(madeira(T('t16', 4 + k * 68 / 14), -21, 1.5 + .05 * (k % 4), lp=2600), papel(T('t16', 4 + k * 68 / 14), -20, 1 + 1.3 * k, .25, 1.2, pan=-.3)) for k in range(14)]; papel(T('t17', 3), -15, 14, .4)
# 18 e 19. vergonha; a ideia (campainha da máquina de escrever)
m.pico('2195', pal('t18', 'vergonha') + .15, -18, .8, .10, ini=29.4, lp=3400); rua('t19', -35); m.pico('2844', T('t19', 11), -20, .9, .01)
# 20. volta andando e a etiqueta rodopia
[passo_('t20', 4 + 13.8 * k, k, -20, .85) for k in range(3)]; q = pal('t20', 'novo'); [m.pico('0785', q - .30 + .13 * k, -19, .2, .03, ini=6 + k, ate_=1.0, vel=1.3, hp=300) for k in range(4)]; m.pico('2844', q + .12, -22, .8, .01, vel=.85)
# 21. o apito e a marcha
rua('t21'); [passo_('t21', 3 + 6 * k, k, -18, .8) for k in range(7)]; m.pico('1017', pal('t21', 'chamaram') - .05, -18, .7, .05)
# 22. o apito do navio, ondas e gaivotas
m.leito('1446', T('t22'), fim('t22') + .1, -29, ini=20); m.leito('2573', T('t22'), fim('t22'), -34, ini=5); m.pico('0261', T('t22', 22), -15, 1.7, .8, ataque=.1)
# 23. a buzina antiga e o maço trocando de mão
m.pico('0679', T('t23', 4), -21, .9, .05, espaco='sala'); papel(pal('t23', 'enganou') + .1, -18, 6, .35, 1.2); papel(T('t23', 31), -21, 9, .35, 1.3)
# 24 e 25. chuva de notas; mergulho na etiqueta
[nota_(T('t24', 2 + 4 * k), -22, k, pan=.6 * (-1) ** k) for k in range(7)]; [papel(T('t25', f), -24, 3 + k, .3, 1.2) for k, f in enumerate((14, 34))]; m.pico('slow_sweeping_swoosh', fim('t25') - .1, -15, 1.2, .7, vel=1.1)
fx = m.mix[:int(DUR * SR)]; v = ler(sys.argv[1])[:len(fx)]; v = np.pad(v, ((0, len(fx) - len(v)), (0, 0))); v = v * 10 ** ((-17.5 - rms(v[np.abs(v).max(1) > .01])) / 20)
e = np.sqrt(np.convolve((v ** 2).mean(1), np.ones(int(.06 * SR)) / int(.06 * SR), 'same')); g = 1 - .42 * np.clip(e / .09, 0, 1)                        # o efeito abaixa um pouco enquanto a voz fala
y = fx * g[:, None] + (0 if len(sys.argv) > 3 else v)
jan = 2 * SR; print('voz menos efeito (dB) a cada 2 s:', [round(float(rms(v[i:i + jan]) - rms((fx * g[:, None])[i:i + jan])), 1) for i in range(0, len(fx) - SR, jan)])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'volume=2.2dB,alimiter=limit=0.89:level=disabled:attack=2:release=60,aresample=48000', '-c:a', 'pcm_s16le', sys.argv[2]], input=y.astype(np.float32).tobytes(), check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', sys.argv[2], '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print([x.strip() for x in r.splitlines() if x.strip().startswith(('I:', 'Peak:', 'LRA:'))][-3:])
