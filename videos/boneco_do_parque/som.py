#!/usr/bin/env python3
"""SOM do Short do boneco do parque: voz + efeito GRAVADO em cada ação + música que muda com a história (terror, faroeste, funerária, aventura, enterro, terror). Tempos presos às palavras de linha.json.
uso: som.py voz.(wav|m4a) saida.wav [so_efeitos]     música: Kevin MacLeod (incompetech.com, CC BY 4.0), pasta em MUS     efeitos: midia/fx (Mixkit) e biblioteca3d/sons (BigSoundBank e OpenGameArt), fora do Git"""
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
W = 'cinematic_whoosh_fast_transition'; MUS = os.environ.get('MUS', '/tmp/claude-0/s/667494073717/scratchpad/boneco/mus')
def papel(t, db=-19, ini=2, dur=.4, vel=1.0, **o): m.pico('1251', t, db, dur, .05, ini=ini, ate_=1.6, vel=vel, **o)
def nota_(t, db=-22, k=0, **o): m.pico('0164', t, db, .3, .04, vel=1.3 + .12 * (k % 4), **o)
def passo_(c, f, k=0, db=-18, vel=.92): m.pico('1318', T(c, f), db, .20, .01, ini=1.0 + .62 * (k % 9), ate_=.55, vel=vel, pan=.15 * (-1) ** k)
def madeira(t, db=-15, vel=1.0, **o): m.pico('qubodupImpactWood', t, db, .4, .01, vel=vel, **o)
def metal(t, db=-14, vel=1.0, **o): m.pico('qubodupImpactMetal', t, db, .7, .01, vel=vel, **o)
def pedra(t, db=-12, vel=1.0, **o): m.pico('qubodupImpactStone', t, db, .7, .01, vel=vel, **o)
def baque(t, f=52, dur=.45, db=-14): m.por(grave(f, dur, 7), t, db)
# cortes: um sopro diferente em cada um
SW, TU, SP, ZO = 'slow_sweeping_swoosh', 'cinematic_tunnel_reverb_woosh', 'futuristic_sweep_pass_by', 'futuristic_zoom_move'
for c, s_, a, op in (('b02', ZO, -18, {'antes': .2, 'dur': .7}), ('b03', W, -17, {'pan': (.6, -.6)}), ('b04', TU, -19, {'antes': .25, 'dur': .8}), ('b05', W, -18, {'vel': .9, 'pan': (-.5, .5)}), ('b06', SW, -17, {'antes': .35, 'dur': .9, 'vel': 1.4}), ('b07', SP, -20, {'antes': .25, 'dur': .6}), ('b09', ZO, -18, {'antes': .2, 'dur': .8, 'vel': .9}), ('b10', 'cinematic_whoosh_deep_impact', -15, {'antes': .25, 'dur': 1.1}), ('b12', W, -19, {'vel': 1.2}), ('b13', SW, -17, {'antes': .35, 'dur': 1.0, 'vel': 1.2}), ('b14', W, -19, {'vel': .95, 'pan': (.5, -.5)}), ('b15', TU, -18, {'antes': .3, 'dur': .9, 'vel': .9}), ('b16', SP, -21, {'antes': .25, 'dur': .6, 'vel': 1.1}), ('b17', W, -20, {'vel': 1.25}), ('b18', SW, -19, {'antes': .35, 'dur': .9, 'vel': 1.5}), ('b19', 'meteor_whoosh', -19, {'antes': .22, 'dur': .9}), ('b20', W, -17, {'pan': (-.7, .7)}), ('b21', W, -17, {'vel': 1.1, 'pan': (.7, -.7)}), ('b22', W, -17, {'vel': 1.2, 'pan': (-.7, .7)}), ('b23', 'light_ship_engine_flutter_whosh_by', -20, {'antes': .3, 'dur': .8}), ('b24', SP, -20, {'antes': .25, 'dur': .6}), ('b26', SW, -19, {'antes': .35, 'dur': .9, 'vel': 1.3}), ('b27', W, -18, {'vel': .85, 'pan': (.5, -.5)}), ('b28', TU, -20, {'antes': .25, 'dur': .7, 'vel': 1.2}), ('b29', ZO, -18, {'antes': .2, 'dur': .8}), ('b30', W, -19, {'vel': 1.1})): m.pico(s_, T(c), a, **op)
# 1 a 3. o susto; o raio X; o carrinho no trilho
baque(T('b01', 1), 44, .7, -11); m.pico('0243', T('b01', 2), -14, .6, .02); m.pico('3209', T('b01', 20), -22, .8, .2, vel=.8)
[m.pico('0243', T('b02', f), -15, .4, .02) for f in (2, 12)]; m.pico('1408', pal('b02', 'verdade'), -19, .4, .02)
m.leito('3010', T('b03'), fim('b03'), -31, ini=14, lp=3500); [m.pico('0616', T('b03', f), -23, .35, .05, ini=8 + f / 9, ate_=2, vel=1.3) for f in (3, 20)]; [metal(T('b03', f), -25, 1.5, pan=p) for f, p in ((6, -.3), (9, -.1), (18, .1), (21, .3))]
# 4 a 6. as lâmpadas do 1976 acendem; claquete, câmera; o portal
[m.pico('electric_switch', pal('b04', '1976') + .055 * k, -19, .15, .01, vel=1 + .07 * k, pan=.4 * (k / 2 - 1)) for k in range(5)]; metal(pal('b04', '1976'), -20, .8)
m.leito('2824', T('b05'), fim('b05'), -34, ini=3, hp=300); m.pico('3022', pal('b05', 'tv'), -16, .5, .02); m.leito('3010', T('b06'), fim('b06'), -32, ini=16, lp=3500); m.pico('3209', T('b06', 6), -21, .7, .1, vel=.9)
# 7 a 9. puxa, range e QUEBRA; os ossos
m.pico('0518', pal('b07', 'puxou'), -18, .6, .05, ini=7.5, ate_=2); m.pico('0518', pal('b07', 'braço'), -17, .5, .05, ini=2, ate_=1.6, vel=1.2)
q = pal('b08', 'quebrou') - 4 / 30; [m.pico('1382', q + d, -28, .15, .01, ini=3 + k, ate_=.9, vel=1.6 + .1 * k) for k, d in enumerate((.35, .5, .62))]
m.pico('0243', pal('b09', 'osso'), -12, .7, .02); m.pico('1409', pal('b09', 'osso') - .03, -14, .5, .02); m.pico('0596', pal('b09', 'dentro'), -24, .9, .2, ini=27, ate_=2, vel=.8)
# 10 a 14. o velho oeste: vento, a locomotiva, o tiro do 1911 no chão, a corrida, o cofre vazio
m.leito('0146', T('b10'), fim('b14'), -35, ini=9, hp=200, lp=3000); m.pico('0225', T('b10', 20), -18, 1.6, .1, vel=.9, espaco='vale'); m.pico('3009', T('b11', 10), -9, 1.8, .9, espaco='vale', pan=(-.6, .6))
madeira(T('b12', 11), -21, .9); [(pedra(T('b12', 13 + 4 * k), -12 - (k % 2) * 2, 1.05 - .06 * k, pan=.4 * (k / 1.5 - 1)), baque(T('b12', 13 + 4 * k), 58 - 4 * k, .35, -15)) for k in range(4)]
m.leito('3021', T('b13'), fim('b13'), -27, ini=27); [passo_('b13', 3 + 6 * k, k, -22, 1.1) for k in range(7)]; m.pico('0226', pal('b13', 'errou') - .05, -16, .9, .1, espaco='vale')
m.pico('3209', T('b14', 6), -17, .8, .2, ini=2, vel=1.1); madeira(T('b14', 13), -16, .9); [papel(pal('b14', 'só') + .2 + .16 * k, -20, 3 + k, .25, 1.2) for k in range(4)]; [m.pico('0193', pal('b14', '46') + d, -19, .3, .02, ini=3 + 2.5 * k, ate_=2) for k, d in enumerate((.1, .35))]
# 15 a 18. a funerária: sino longe, a moeda, o choro de mentira
m.pico('0135', T('b15', 4), -19, 2.6, .02, vel=.8, lp=2600, espaco='vale'); m.leito('0007', T('b15'), fim('b18'), -36, ini=1, lp=3000); m.pico('0518', T('b16', 8), -23, .5, .05, ini=4.8, ate_=1.2); m.pico('0193', pal('b16', 'cobrava'), -20, .4, .02, ini=6.5, ate_=1.5)
[(m.pico('0339', T('b17', f), -12 - 2 * (k > 0), .8, .01, vel=1 + .05 * k), madeira(T('b17', f), -24, 1.6)) for k, f in enumerate((14, 24, 31, 37, 42))]
passo_('b18', 4, 0, -21); passo_('b18', 10, 1, -21); [papel(pal('b18', 'fingiram') + .3 * k, -25, 5 + k, .3, .9) for k in range(2)]; m.pico('2844', pal('b18', 'dele'), -21, .7, .01)
# 19 a 22. estrada, feira, museu e parque
m.leito('0344', T('b19'), fim('b19'), -27, ini=1); [passo_('b19', 3 + 6.6 * k, k, -21) for k in range(6)]; m.leito('3515', T('b20'), fim('b22') + .1, -32, ini=8, hp=250); [m.pico('0028', T(c, 5), -23, .6, .01, vel=v) for c, v in (('b20', 1.0), ('b22', 1.2))]; m.pico('3022', T('b21', 5), -21, .4, .02); m.pico('0225', T('b22', 2), -23, .5, .05, vel=1.3)
# 23 e 24. os anos correm; o museu
[m.pico('1735', T('b23', 1 + 1.7 * k), -21 + k * .2, .08, .01, vel=.9 + .02 * k, pan=.3 * (-1) ** k) for k in range(17)]; m.pico('2844', T('b23', 30), -19, .7, .01, vel=.9); passo_('b24', 5, 2, -23); passo_('b24', 12, 3, -23)
# 25 a 28. o 65 de pedra, vento e corvos, a descida, o concreto
m.leito('0147', T('b25'), fim('b28'), -33, ini=0, lp=3500); [(pedra(T('b25', 15 + 6 * k), -9 - k, .8 - .06 * k), baque(T('b25', 15 + 6 * k), 48, .6, -12)) for k in range(2)]; m.pico('0956', T('b25', 34), -23, 1.3, .1, espaco='vale', pan=.4)
[m.pico('0518', T('b26', f), -20, .5, .05, ini=8 + 2 * k, ate_=1.6, vel=.8) for k, f in enumerate((5, 17))]; madeira(T('b26', 28), -20, .7); m.pico('0135', T('b26', 8), -20, 1.8, .02, vel=.8, lp=2600, espaco='vale')
q = pal('b27', 'concreto') - 8 / 30; m.leito('1442', T('b27'), fim('b27'), -27, ini=1, lp=1800); m.pico('1625', T('b27', 1), -24, .45, .02, ini=1, ate_=.9); metal(q - .05, -17, .8); m.leito('0623', q + .15, fim('b27'), -19, ini=1.4); m.leito('1305', q + .1, fim('b27'), -25, ini=45, lp=4000); [m.pico(f'squish_0{k + 2}', q + .25 + .28 * k, -20, .4, .02, vel=.8) for k in range(4)]
[passo_('b28', f, k, -21, .8) for k, f in enumerate((4, 11))]; pedra(pal('b28', 'levar'), -21, 1.3)
# 29 e 30. ele vira a cabeça e olha para você; o botão
m.pico('3209', pal('b29', 'você') - .15, -13, .8, .3, vel=.75, espaco='corredor'); m.pico('0243', pal('b29', 'você') + .1, -12, .6, .02); m.pico('0243', pal('b29', 'você') + .62, -14, .6, .02); m.pico('2195', pal('b29', 'bizarro'), -17, 1.2, .4, ini=26, ate_=3, vel=.78); q = pal('b30', 'inscreve') + .1; m.pico('1735', q, -12, .3, .01); m.pico('0028', q + .05, -19, .8, .01); m.pico(SW, fim('b30') - .08, -15, 1.2, .7, vel=1.2)
fx = m.mix[:int(DUR * SR)]; v = ler(sys.argv[1])[:len(fx)]; v = np.pad(v, ((0, len(fx) - len(v)), (0, 0))); v = v * 10 ** ((-17.5 - rms(v[np.abs(v).max(1) > .01])) / 20)
# MÚSICA: cada trecho troca com a história. O nível é medido só acima de 220 Hz, que é o que o alto-falante do celular toca
# GANCHO DE PAVOR (pedido do dono): coral, sussurro e caixinha de música só até b03; depois a música CORTA e troca a cada mudança de assunto ou lugar
QX = pal('b08', 'quebrou') - 4 / 30; QB = QX + .34          # QX: o osso estala sozinho; QB: o susto e a música só voltam depois
O = M(DUR); O.pico('0518', QX - .20, -13, .22, .10, ini=7.5, ate_=1.6, vel=1.25); [O.pico(i, QX + d, a, c, .012, vel=v, pan=p, ini=n, ate_=1.2) for i, d, a, c, v, p, n in (('1300', 0, -2, .5, .92, 0, 0), ('1408', .015, -5, .5, .72, 0, 0), ('1409', .10, -5, .6, .95, -.25, 0), ('0596', .19, -7, .45, .85, .25, 24.7), ('1300', .27, -9, .4, 1.25, .1, 0))]; O.pico('1409', pal('b09', 'osso') - .05, -9, .5, .02, vel=.85)          # OSSO: camada à parte, que não abaixa sob a voz
QM = QX; V1 = 'corredor'
[m.pico('0243', t, -12 - (k % 2) * 4, .45, .02) for k, t in enumerate(np.concatenate([[x, x + .26] for x in np.r_[np.arange(T('b02'), T('b04') - .3, 1.0), T('b07', 14), T('b07', 38)]]))]          # o coração dispara conforme chega perto
baque(QB, 40, .9, -8); m.pico('submarine_metal_impact', T('b01', 1), -14, 1.4, .02, vel=.7); m.pico('submarine_metal_impact', QB + .02, -13, 1.5, .02, vel=.6, espaco=V1)
[m.pico('3255', t, -14, 1.5, .5, ini=i, ate_=3, vel=.82, pan=p, hp=300) for t, i, p in ((T('b01', 22), 2, -.8), (T('b03', 18), 9, .8))]
m.leito('0195', T('b02'), T('b04'), -27, ini=2, lp=4200); m.pico('2100', T('b03', 12), -18, 1.3, .3, vel=.62, espaco=V1); m.pico('2054', T('b02', 6), -22, 1.6, .6, vel=.8, espaco=V1)
fx = m.mix[:int(DUR * SR)]
ESPANTO = {'final': ('Final_Count', 70.82), 'segredo': ('Tempting_Secrets', .80), 'coral': ('Agnus_Dei_X', 50.77)}[os.environ.get('ESPANTO', 'segredo')]; m.pico('0135', pal('b25', '65'), -13, 2.4, .01, vel=.62, espaco='vale')
fx = m.mix[:int(DUR * SR)]
ROT = [          # (música, segundo em que ela entra no ataque, começo, fim, ganho a mais em dB, cauda)
    ('Hush', 94.35, 0, T('b04'), 2, .06),                                                    # gancho: pavor
    ('Tenebrous_Brothers_Carnival_-_Act_One', 25.14, T('b04'), QX - .42, 0, .06),             # a equipe de TV no trem fantasma: suspense de parque
    ('Bent_and_Broken', 2.07, QB, T('b10'), 2, .10),                                          # o braço quebra: pancada de piano
    ('Neo_Western', 77.16, T('b10'), T('b13'), 0, .06),                                       # Elmer: velho oeste
    ('Cowboy_Sting', 0.82, T('b13'), T('b15'), 1.5, .06),                                     # o último assalto: ação
    ('Darkest_Child', 81.44, T('b15'), T('b18'), 0, .06),                                     # a funerária
    ('Volatile_Reaction', 29.84, T('b18'), T('b20'), 1.5, .06),                               # os dois homens: ação eletrizante
    ('Tenebrous_Brothers_Carnival_-_Act_Two', 41.56, T('b20'), T('b23'), 0, .06),             # feira, museu e parque
    ('Five_Armies', 121.73, T('b23'), T('b25'), 1, .06),                                      # os anos passando: aventura
    (*ESPANTO, pal('b25', '65') - .02, T('b27'), 2.5, .10),                                  # "Foram" fica no silêncio e o "65" EXPLODE com a música: o "caramba, tudo isso?" (pedido do dono)
    ('Come_Play_with_Me', 86.06, T('b27'), T('b29'), 0, .10),                                 # o concreto
    ('Hush', 107.6, T('b29'), DUR, 1, 0)]                                                     # ele olha para você: volta o pavor e emenda com o começo
mus = np.zeros_like(fx); ALVO = -17.5 - float(os.environ.get('ABAIXO', 12))
for f, ini, t0, t1, ex, cauda in ROT:
    a = ler(f'{MUS}/{f}.mp3', max(0, ini - .04), t1 - t0 + .5); a = filtro(a, None, 150) + .25 * a if f[:4] in ('Hush', 'Bent', 'Neo_', 'Cowb', 'Fina', 'Temp', 'Agnu') else a; g = 10 ** ((ALVO + ex - rms(filtro(a, None, 220))) / 20); g = min(g, 10 ** ((-23.5 - rms(a)) / 20)); a = a * g; w = int(.03 * SR); s_ = int(max(.05, cauda) * SR); a[:w] *= np.linspace(0, 1, w)[:, None]; n = int((t1 - t0 + cauda) * SR); a = a[:n]; a[-s_:] *= np.linspace(1, 0, s_)[:, None]
    i0 = int((t0 - .04) * SR); a = a[max(0, -i0):]; i0 = max(0, i0); a = a[:len(mus) - i0]; mus[i0:i0 + len(a)] += a
b_ = int(.02 * SR); mus[-b_:] *= np.linspace(1, .0, b_)[:, None]
e = np.sqrt(np.convolve((v ** 2).mean(1), np.ones(int(.06 * SR)) / int(.06 * SR), 'same')); g = 1 - .42 * np.clip(e / .09, 0, 1)                        # o efeito abaixa um pouco enquanto a voz fala
gm = 1 - .16 * np.clip(e / .09, 0, 1)                                                                          # a música abaixa só um pouquinho sob a voz
y = O.mix[:len(fx)] + fx * g[:, None] + mus * gm[:, None] + (0 if len(sys.argv) > 3 else v)
h = lambda a: rms(filtro(a, None, 220)); print('voz menos música, no que o celular toca (dB):', {f'{r[0][:9]}{r[2]:.0f}s': round(float(h(v[int(r[2] * SR):int(r[3] * SR)]) - h((mus * gm[:, None])[int(r[2] * SR):int(r[3] * SR)])), 1) for r in ROT})
jan = 2 * SR; print('voz menos efeito (dB) a cada 2 s:', [round(float(rms(v[i:i + jan]) - rms((fx * g[:, None])[i:i + jan])), 1) for i in range(0, len(fx) - SR, jan)])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'volume=2.2dB,alimiter=limit=0.80:level=disabled:attack=2:release=60,aresample=48000', '-c:a', 'pcm_s16le', sys.argv[2]], input=y.astype(np.float32).tobytes(), check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', sys.argv[2], '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print([x.strip() for x in r.splitlines() if x.strip().startswith(('I:', 'Peak:', 'LRA:'))][-3:])
