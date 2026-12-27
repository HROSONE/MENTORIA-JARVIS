#!/usr/bin/env python3
"""SOM do vídeo: voz (com os respiros de linha.json) + um efeito GRAVADO por ação + trilha baixa sob a voz. uso: som.py saida.wav [de ate] [--trilha nome] [--so-efeitos]
Nada de 'ping' de sonar: um submarino escondido não emite som. Nada de subida de tensão (riser), regra do dono. Áudios fora do Git, em midia/ (Mixkit) e biblioteca3d/sons/bsb."""
import sys, os, json, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + '/../biblioteca3d/sons')
from mesa import Mesa, ler, filtro, grave, SR
import wave
J = json.load(open(AQ + '/linha.json')); C = {c['n']: c for c in J['cenas']}; PV = json.load(open(AQ + '/palavras.json')); FPS = 24
FIM = max((c['f0'] + c['nq']) / FPS for c in J['cenas']); ini = lambda n: C[n]['f0'] / FPS; fim = lambda n: (C[n]['f0'] + C[n]['nq']) / FPS; dur = lambda n: C[n]['nq'] / FPS
FX = lambda n: next(f for f in (f'{AQ}/midia/som/fx/{n}.mp3', f'{AQ}/midia/som/fx/{n}.wav') if os.path.exists(f)); MU = lambda n: f'{AQ}/midia/som/mus/{n}.mp3'
rms = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
VOZ, MUS, SOBE = -18.5, -37.0, 8.0            # médias em dB: voz; trilha embaixo da voz; quanto a trilha sobe nos respiros
RES = {int(k): v for k, v in J['respiro'].items()}; L = {i: (a, b) for i, a, b in PV['L']}
def voz():
    """voz com silêncio aberto depois das falas de RES"""
    x = ler(AQ + '/midia/voz.wav'); p = []; a = 0
    for i in sorted(RES): c = int(L[i][1] * SR) - int(.03 * SR); p += [x[a:c], np.zeros((int(RES[i] * SR), 2), np.float32)]; a = c
    y = np.concatenate(p + [x[a:]]); return y * 10 ** ((VOZ - rms(y[np.abs(y).max(1) > .01])) / 20)
class M(Mesa):
    def pico(s, som, t, alvo, dur=1.2, antes=.06, ini=0, **k):
        """o pico do som cai em t; alvo = pico em dB"""
        v = k.pop('vel', 1.0); a = ler(som, ini, None, v); q = np.abs(a).max(1).argmax() / SR; i = max(0, q - antes); a = a[int(i * SR):int((i + dur) * SR)]; t0 = t - (q - i); c = max(0, -t0)
        s.por(a[int(c * SR):], t0 + c, alvo - 20 * np.log10(np.abs(a).max() + 1e-9), **{'ataque': .006, 'soltura': min(.25, dur * .4), **k})
    def leito(s, som, t, ate, alvo, ini=0, **k):
        a_ = ler(som); n = int((ate - t) * SR); e = min(int(.25 * SR), len(a_) // 4); w = np.linspace(0, 1, e)[:, None] ** .5; c = a_[e:].copy(); c[-e:] = c[-e:] * w[::-1] + a_[:e] * w   # emenda sem estalo quando o som é curto
        a = (np.concatenate([a_[int((ini % (len(a_) / SR)) * SR):]] + [c] * (1 + n // len(c))) if len(a_) - ini * SR < n else a_[int(ini * SR):])[:n]
        s.por(a, t, alvo - rms(filtro(a, k.get('lp'), k.get('hp'))), **{'ataque': .4, 'soltura': .4, **k})
def ar(m, a, b, db=-44): m.leito(FX('underwater_transmitter_hum'), a, b, db, lp=1400, ataque=.06, soltura=.06); m.leito(FX('space_ship_hum'), a, b, db - 2, lp=420, ataque=.06, soltura=.06)   # ventilação e casco: o ar de dentro
def abertura(m):
    a = ini('a1'); m.leito(FX('distant_sea_humming_ambiance'), a, fim('a1'), -33, lp=700, ataque=.8, soltura=.2); m.leito(FX('underwater_white_noise'), a, fim('a1'), -42, lp=900); m.por(ler(FX('deep_water_bubbles')), a + .1, -17, lp=2500, pan=(-.5, .3)); m.pico(FX('slow_sweeping_swoosh'), a + 2.6, -17, 3.6, 1.3, lp=3000, pan=(.5, -.5)); m.por(ler(FX('ship_hull_creak'), 0, 4), a + 3.4, -15, espaco='vale', lp=2600)
    b = ini('a2'); ar(m, b, fim('a2'), -38); m.pico(FX('submarine_metal_impact'), b + .02, -13, 2.4, .02, espaco='vale', lp=1800)
    for k in range(1, 6): t = ini(f'a3_{k}'); m.pico(FX('cinematic_whoosh_fast_transition'), t, -19, .7, .32, pan=(.6, -.6)); ar(m, t, fim(f'a3_{k}'), -40)
    m.por(ler('0399', 3, .7), ini('a3_1') + .15, -20, hp=300); m.pico('0613', ini('a3_2') + .62, -30, .15); m.leito('1735', ini('a3_3') + .08, fim('a3_3') - .08, -31); [m.pico('1735', ini('a3_3') + z, -21, .2, .01, pan=p) for z, p in ((.18, -.2), (.33, .2), (.47, -.1), (.66, .25))]; m.pico(FX('metal_grill_quick_hit'), ini('a3_4') + .52, -30, .25, .01, hp=2500, vel=1.5); m.por(ler('0399', 8, .5), ini('a3_5') + .12, -22, hp=300)
    ar(m, ini('a4'), fim('a4'), -39); m.por(ler(FX('ship_hull_creak'), 3.5, 4), ini('a4') + .8, -19, espaco='corredor', pan=.3, lp=3000)
    t = ini('a5'); ar(m, t, fim('a5'), -40); m.por(ler('0616', 6, 1.2), t + dur('a5') * .46, -24, espaco='quarto'); m.pico(FX('cabinet_door_closing'), t + dur('a5') * .87, -9, .7, .03, espaco='quarto'); m.pico(FX('gear_lock_sound'), t + dur('a5') * .87 + .14, -18, .5)
    t = ini('a6'); m.leito(FX('sea_waves_with_birds_loop'), t, fim('a6'), -27, ataque=.10, soltura=.3); m.leito(FX('motorboat_on_the_sea'), t, fim('a6'), -34, 6, lp=1500, pan=(-.6, .2), ataque=.3); m.leito('2841', t + 1.6, t + 2.25, -30, 1, ataque=.01, soltura=.05); m.leito('2841', t + 2.4, t + 3.6, -31, 2.4, ataque=.01, soltura=.05)
    t = ini('a7'); B = float(C['a7']['q'].split('bate=')[1]); m.leito(FX('sea_waves_with_birds_loop'), t, t + B, -31, 9, lp=3500, ataque=.05, soltura=.35)
    for k in range(5): m.pico(FX('metal_grill_quick_hit'), t + .35 + k * .60, -21 - k % 2, .35, .01, lp=2600, espaco='corredor', pan=-.15 + .3 * (k % 2))
    m.por(ler('3209', .4, 1.1, .55), t + B - 1.15, -22, espaco='corredor', lp=2400); m.evento(t + B, [(FX('prison_metal_door_close'), -3), (FX('factory_hit_with_echo'), -9, {'lp': 1500})], espaco='vale'); m.por(grave(46, 1.1, 4), t + B, -11); m.por(ler('0322'), t + B + .2, -20, espaco='corredor'); m.pico(FX('gear_metallic_lock_sound'), t + B + .85, -17, .6, espaco='corredor'); m.pico(FX('electric_switch'), t + B + .12, -19, .4)
    t = ini('a9'); ar(m, t - 1.0, fim('a9'), -39); q = [float(z) for z in C['a9']['q'].split('m=')[1].split(',')]
    for i, z in enumerate(q[:6]): p = -.6 + .24 * i; m.pico(FX('quick_switch_click'), t + z, -20, .4, .02, pan=p); m.pico(FX('submarine_metal_impact'), t + z + .50, -20 + i * .6, 1.0, .02, vel=1.35 - i * .07, lp=1700, pan=p, espaco='corredor')
    m.pico(FX('cinematic_tunnel_reverb_woosh'), t + q[6], -16, 2.2, .5, lp=2600)
    t = ini('a11'); ar(m, t, fim('a11'), -39)
    for k in range(5): m.pico(FX('metal_grill_quick_hit'), t + .28 + k * .52, -25 - k, .3, .01, lp=1700, espaco='corredor')
    z = t + dur('a11') * .84; m.por(ler('3209', .3, 1.2, .5), t + dur('a11') * .52, -26, espaco='corredor', lp=2200); m.evento(z, [(FX('prison_metal_door_close'), -8, {'lp': 3200}), (FX('heavy_sliding_door'), -14, {'lp': 2000})], espaco='corredor'); m.pico(FX('gear_lock_sound'), z + .28, -18, .5, espaco='corredor')
def par(n, c='m'): return [float(z) for z in C[n]['q'].split(f'&{c}=')[1].split('&')[0].split(',')]
def parte_ar(m):
    t = ini('b1'); q = par('b1'); m.leito(FX('distant_sea_humming_ambiance'), t, fim('b1'), -38, lp=600)
    for k in range(9): m.pico(FX('electric_switch'), t + .55 + (q[0] - .55) * k / 11, -27 + k % 2, .25, .01, pan=-.7 + .17 * k, espaco='corredor')
    for a in (q[1] - 1.5, q[3] - .9, q[4] - .85, q[6] - .5): m.pico(FX('cinematic_whoosh_fast_transition'), t + a + .35, -25, .8, .35, lp=3500)
    m.leito(FX('frying_pan'), t + q[1] - .5, t + q[2] - .1, -33, 1, ataque=.25, soltura=.2); m.leito(FX('chopping_food'), t + q[1] - .3, t + q[2] - .1, -30, .2, ataque=.05, soltura=.1); [m.pico(FX('metal_grill_quick_hit'), t + q[2] + .02 + k * .48, -23, .35, .01, espaco='quarto', vel=1.2) for k in range(3)]; m.leito(FX('ship_engine_loop'), t + q[4] - .5, t + q[5] + .6, -28, 1, lp=900, ataque=.4, soltura=.8); m.pico(FX('sink_drip'), t + q[6] + .25, -24, .6, .02, espaco='quarto')
    t = ini('b2'); ar(m, t, fim('b2')); m.pico(FX('gear_metallic_lock_sound'), t + .15, -21, .5, .02, espaco='quarto'); m.pico(FX('gear_fast_lock_tap'), t + .62, -22, .35, .02, espaco='quarto')
    t = ini('b3'); ar(m, t, fim('b3'), -38); m.leito('3515', t, fim('b3'), -39, 4, lp=2200, ataque=.2, soltura=.2); [m.pico(FX('metal_grill_quick_hit'), t + .10 + k * .37 + .05 * (k % 3), -31 + k % 3, .25, .01, lp=2200, pan=-.5 + .5 * (k % 3), espaco='corredor') for k in range(12)]
    t = ini('b4'); ab = par('b4', 'abre')[0]; fe = par('b4', 'fecha')[0]; ar(m, t, fim('b4')); m.por(ler('0616', 6, .7), t + .08, -30, hp=900); m.pico(FX('gear_lock_sound'), t + ab, -21, .5); m.pico(FX('sea_water_splash'), t + ab + .12, -11, 1.8, .05); m.leito(FX('filling_sink'), t + ab + .05, t + fe + .12, -21, 2, ataque=.03, soltura=.08); m.pico(FX('cabinet_door_closing'), t + fe + .14, -10, .7, .03, espaco='corredor'); m.pico(FX('sink_drip'), t + fe + .75, -26, .5, .02)
    t = ini('b5'); q = par('b5'); ar(m, t, fim('b5'), -42); m.leito(FX('water_pour_stream'), t, t + q[2] - .2, -33, 0, lp=3500, ataque=.3, soltura=.4); m.leito('0150', t + .2, t + q[2], -36, 4, lp=1800); m.pico(FX('machine_activation_short'), t + q[1] - .3, -28, 1.0, .05); m.pico(FX('electric_switch'), t + q[2] - .02, -18, .3, .01); m.leito(FX('static_electric_crackles'), t + q[2], t + q[2] + 1.3, -29, 0, ataque=.01, soltura=.5); m.leito(FX('low_electricity_hum'), t + q[2], fim('b5'), -36, 0, ataque=.05); m.leito('0149', t + q[2] + .1, fim('b5'), -29, 2, ataque=.3, soltura=.1); m.pico(FX('water_bubble'), t + q[3] + .15, -18, .5, .02)
    t = ini('b6'); ar(m, t, fim('b6'), -42); m.leito(FX('extractor_fan'), t, fim('b6'), -31, 1, ataque=.15, soltura=.15, pan=(-.2, .5)); m.leito('2195', t + .05, t + 1.2, -30, 2.2, lp=3500, pan=-.4, ataque=.1, soltura=.2)
    t = ini('b7'); m.leito(FX('underwater_white_noise'), t, fim('b7'), -34, 3, lp=1400, ataque=.3, soltura=.4); m.por(ler(FX('deep_water_bubbles')), t + .6, -25, lp=1800); m.leito('2195', t + .2, fim('b7'), -33, 6, lp=900, espaco='vale')
    t = ini('b8'); q = par('b8'); ar(m, t, fim('b8'), -40); m.leito(FX('sea_waves_with_birds_loop'), t, t + q[0] + .05, -34, 4, ataque=.15, soltura=.12); m.leito('2195', t + .10, t + .95, -27, 2.2, hp=200, ataque=.05, soltura=.1); m.por(ler('0616', 6, .5), t + q[2] + .1, -30); m.por(ler('0616', 6.6, .5), t + q[2] + .7, -31); m.pico(FX('slow_sweeping_swoosh'), t + q[3], -25, 1.6, .6, lp=2600); m.pico(FX('quick_switch_click'), t + q[5] + .1, -23, .4, .02)
def parte_agua(m):
    t = ini('c1_1'); D = dur('c1_1'); s = t + D * .55; ar(m, t, fim('c1_1'), -43); m.pico(FX('sink_drip'), s + .175, -13, .9, .01, espaco='quarto')
    t = ini('c1_2'); m.leito(FX('underwater_white_noise'), t, fim('c1_2'), -31, 5, lp=1500, ataque=.4, soltura=.2); m.por(ler(FX('deep_water_bubbles')), t + .3, -22, lp=2600, pan=(-.4, .4)); m.pico(FX('slow_sweeping_swoosh'), t + .8, -23, 1.8, .6, lp=2400)
    t = ini('c1_3'); q = par('c1_3'); m.leito(FX('low_electricity_hum'), t, fim('c1_3'), -40, 0); m.pico(FX('water_bubble'), t + .25, -23, .5, .03); m.pico(FX('water_splash'), t + q[0] + .22, -25, .7, .04, lp=4200, vel=1.2); m.por(ler('0616', 3, .8), t + q[0] + .45, -30, hp=2500); m.pico(FX('water_drop_cave'), t + q[1] + .1, -19, .9, .02)
    chu = lambda a, b, d=-29, i=3: (m.leito('0399', a, b, d - 4, i, hp=250, ataque=.05, soltura=.07), m.leito(FX('filling_sink'), a, b, d - 3, i, ataque=.05, soltura=.07))
    chu(ini('c2_1'), ini('c2_1') + par('c2_1')[1] + .06); t = ini('c2_1'); q = par('c2_1'); [m.pico(FX('quick_switch_click'), t + q[0] + (q[1] - q[0]) * k / 10, -29, .15, .01, hp=1500) for k in range(10)]; m.pico(FX('gear_lock_sound'), t + q[1] + .02, -17, .5, .02, espaco='quarto'); m.pico(FX('sink_drip'), t + q[1] + .55, -23, .5, .01, espaco='quarto')
    chu(ini('c2_2'), ini('c2_3') + .32); m.pico(FX('gear_metallic_lock_sound'), ini('c2_3') + .34, -17, .5, .03, espaco='quarto'); m.leito('0616', ini('c2_4'), fim('c2_4'), -30, 6, ataque=.03, soltura=.05); chu(ini('c2_5'), fim('c2_5'), -27, 7)
    t = ini('c2_6'); chu(t, t + .60, -30); m.leito('0616', t + .90, t + 2.1, -31, 7, ataque=.05, soltura=.08); chu(t + 2.15, t + 2.98, -29, 9); m.pico(FX('gear_lock_sound'), t + 2.98, -18, .5, .02, espaco='quarto'); [m.pico(FX('quick_switch_click'), t + .295 * k, -30, .15, .01, hp=1500) for k in range(10)]
    t = ini('c2_8'); chu(t, fim('c2_8') + .05, -29, 5); m.leito(FX('sea_waves_with_birds_loop'), t, fim('c2_8'), -44, 2, hp=2500)
    t = ini('c2_7'); z = par('c2_7', 'corta')[0]; chu(t, t + z + .05, -28, 11); ar(m, t, fim('c2_7'), -41); m.pico(FX('gear_metallic_lock_sound'), t + z + .04, -15, .6, .03, espaco='quarto'); m.pico(FX('sink_drip'), t + z + .7, -23, .5, .01, espaco='quarto')
    t = ini('c5_1'); m.leito(FX('sea_waves_with_birds_loop'), t, fim('c5_1'), -27, 6, ataque=.06, soltura=.08); m.leito(FX('rough_sea_waves_loop'), t, fim('c5_1'), -33, 2, ataque=.1, soltura=.08)
    t = ini('c5_2'); q = par('c5_2'); m.leito(FX('underwater_white_noise'), t, fim('c5_2'), -34, 1, lp=1200, ataque=.1, soltura=.3); m.leito(FX('ship_engine_loop'), t + q[0] - .1, t + q[1] + .25, -24, 2, lp=1300, ataque=.10, soltura=.35); n = int((q[1] - .05 - q[0]) / .42) + 1
    for k in range(n): m.pico(FX('submarine_metal_impact'), t + q[0] + k * .42, -20 - k * .5, 1.1, .02, lp=900, espaco='vale')
    m.pico(FX('metal_button_radio_ping'), t + q[0] + 1.75, -27, .5, .02, lp=2500, pan=.4)
    t = ini('c6'); q = par('c6'); ar(m, t, fim('c6'), -41)
    for z, v in ((q[0], 1.1), (q[1], 1.0), (q[2], .85)): m.pico(FX('electric_switch'), t + z - .05, -17, .35, .01, vel=v, espaco='corredor'); m.pico(FX('cinematic_whoosh_fast_transition'), t + z - .25, -26, .8, .35, lp=3000)
    m.leito(FX('extractor_fan'), t + q[0], t + q[1] - .2, -33, 1, ataque=.1, soltura=.3); m.leito(FX('water_pour_stream'), t + q[1], t + q[2] - .2, -32, 0, ataque=.1, soltura=.3); m.leito(FX('ship_engine_loop'), t + q[2], t + q[3] - .2, -28, 1, lp=900, ataque=.2, soltura=.6); m.pico(FX('low_electricity_hum'), t + q[4], -30, .5, .05); m.pico(FX('quick_switch_click'), t + q[4], -21, .4, .02, espaco='corredor'); m.pico(FX('heavy_sliding_door'), fim('c6') - .55, -22, .9, .3, lp=1800, espaco='corredor')
def trilha(m, v, nome, a0=0, corte=None, aj=0):
    """trilha nivelada: baixa sob a voz, sobe nos respiros; corte = tempos em que ela some de repente (tampa batendo)"""
    n = int(FIM * SR); x = ler(MU(nome), a0, FIM + 1); x = np.concatenate([x] * (1 + n // len(x)))[:n]; h = SR // 100; e = np.sqrt((v[:len(v) // h * h].reshape(-1, h, 2) ** 2).mean((1, 2))) > .004; e = np.convolve(e, np.ones(45) / 45, 'same') > .02; k = np.hanning(71); fala = np.convolve(e.astype(float), k / k.sum(), 'same')
    j = 4 * SR; env = np.array([rms(x[max(0, i - j):i + j]) for i in range(0, n, SR // 2)]); g = (MUS + aj - env) * .7 + .3 * (MUS + aj - rms(x)); T = np.arange(n) / SR; g = np.interp(T, np.arange(len(env)) / 2, g) + np.interp(T, np.arange(len(fala)) / 100, SOBE * (1 - fala))
    for t, d in corte or []: g += np.interp(T, [t - .03, t, t + d, t + d + 1.5], [0, -30, -30, 0])
    m.por((x * 10 ** (g / 20)[:, None]).astype(np.float32), 0, 0, ataque=.6, soltura=1.5)
if __name__ == '__main__':
    A = sys.argv[1:]; sai = A[0]; v = voz(); m = M(FIM); abertura(m); parte_ar(m); parte_agua(m); T = A[A.index('--trilha') + 1] if '--trilha' in A else None
    e = np.sqrt((m.mix ** 2).mean()); print('efeitos', round(rms(m.mix[:int(FIM * SR)]), 1))
    if '--so-efeitos' not in A:
        t = ini('a7') + float(C['a7']['q'].split('bate=')[1]) if 'a7' in C else 0; ini0 = {'silent_descent': 0, 'echoes': 0, 'epical_drums_05': 0, 'vertigo': 25}
        if T: trilha(m, v, T, ini0.get(T, 0), [(t, 1.3)], {'silent_descent': 1, 'epical_drums_05': 1}.get(T, 0))
        m.por(v[:int(FIM * SR)], 0, 0, ataque=.001, soltura=.02)
    m.finalizar(sai, media=-19.0)
