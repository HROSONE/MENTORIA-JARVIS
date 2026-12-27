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
def passos(m, a, b, passo=.52, db=-26, pan=(0, 0), lp=2000, som='metal_grill_quick_hit', esp='corredor'):
    n = max(1, int((b - a) / passo))
    for k in range(n): m.pico(FX(som), a + k * passo + .02 * (k % 3), db + (k % 2) * 1.5 - (k % 3) * .7, .3, .01, lp=lp, espaco=esp, pan=pan[0] + (pan[1] - pan[0]) * k / n)
troca = lambda m, t, db=-26: m.pico(FX('cinematic_whoosh_fast_transition'), t, db, .7, .32, pan=(.5, -.5), lp=4500)
def parte_comida(m):
    t = ini('d1'); ar(m, t, fim('d1'), -41); [m.pico('0576', t + .35 + k * .62, -23 + k % 2, .7, .03, lp=2600, pan=.5 - .22 * (k % 5), espaco='corredor') for k in range(int(dur('d1') / .62) - 1)]; m.pico('0576', fim('d1') - .18, -12, .6, .04, lp=900)
    t = ini('d2_1'); ar(m, t, fim('d2_1'), -40); m.por(ler('1404', .2, 1.4), t + 1.2, -29, espaco='quarto')
    t = ini('d2_2'); ar(m, t, fim('d2_2'), -41); m.pico('0246', t + .55, -20, .9, .02, espaco='corredor'); t = ini('d2_3'); ar(m, t, fim('d2_3'), -41); passos(m, t + .25, fim('d2_3') - .3, .50, -19, (-.1, .3)); [m.pico(i, t + z, -27, .5, .02, pan=q, espaco='corredor') for i, z, q in (('0247', .9, -.4), ('0248', 1.9, .4), ('0249', 3.1, -.2))]
    t = ini('d3_1'); [m.pico(('0247', '0248', '0249')[k % 3], t + .15 + k * .19, -24 + k % 3, .35, .01, pan=-.6 + .3 * (k % 5), espaco='corredor') for k in range(11)]; m.leito('0616', t + .3, fim('d3_1') - .1, -33, 20, lp=1500)
    t = ini('d3_2'); ar(m, t, fim('d3_2'), -42); m.leito('0541', t + .05, fim('d3_2') - .1, -31, 2, espaco='quarto', ataque=.03, soltura=.08)
    t = ini('d3_3'); ar(m, t, fim('d3_3'), -41); [m.pico('0576', t + .55 + k * 1.0, -20, .6, .02, lp=1100, espaco='corredor') for k in range(3)]; [m.pico('0246', t + .50 + k * 1.0, -25, .5, .02) for k in range(3)]
    t = ini('d5'); q = par('d5'); m.leito('3515', t, t + q[3], -38, 9, lp=2500); [m.pico(FX('quick_switch_click') if i == 2 else '1114', t + z - .02, -23, .4, .02) for i, z in enumerate(q[:3])]; troca(m, t + q[3], -24); m.pico('0576', t + q[4], -20, .6, .03, lp=1500); troca(m, t + q[5] - .1, -26); m.pico('0246', t + q[6] - .02, -14, 1.0, .02, espaco='quarto')
    t = ini('d6_1'); ar(m, t, fim('d6_1'), -43); m.leito(FX('frying_pan'), t, fim('d6_1'), -34, 3); m.pico(FX('pan_set_down'), t + .7, -21, .7, .02, espaco='quarto'); m.pico(FX('pot_lid'), t + 2.4, -23, .8, .02, espaco='quarto', pan=.3)
    t = ini('d6_2'); ar(m, t, fim('d6_2'), -37); m.por(ler('1405', .2, 2.0), t + .6, -25, espaco='quarto'); t = ini('d6_3'); ar(m, t, fim('d6_3'), -40); troca(m, t + .25, -23); t = ini('d6_4'); m.pico(FX('oven_ding'), t + .08, -20, 1.4, .02, espaco='quarto'); m.leito(FX('fridge_door'), t + .35, t + 1.2, -30, 0); m.leito('2131', t + .7, fim('d6_4'), -38, 1, lp=3500)
    t = ini('d6_5'); m.leito('1015', t + .2, fim('d6_5') + .1, -38, 3); m.leito('0407', t + .8, t + 1.9, -31, .2)
def parte_papel(m):
    t = ini('d9_1'); ar(m, t, fim('d9_1'), -43); m.leito('3515', t, fim('d9_1'), -39, 20, lp=2200); m.pico('0785', t + dur('d9_1') * .45, -21, .6, .02, espaco='quarto'); t = ini('d9_2'); ar(m, t, fim('d9_2'), -43); m.pico('0785', t + .3, -27, .5, .03)
    t = ini('d9_3'); q = par('d9_3'); ar(m, t, fim('d9_3'), -43); m.leito('0785', t + q[0], t + q[1] + .3, -36, 6, hp=600)
    t = ini('d11'); q = par('d11'); m.leito('1015', t, fim('d11'), -35, 6, ataque=.08, soltura=.1); m.leito('0659', t, fim('d11'), -39, 10, ataque=.1); m.pico('0303', t + .55, -20, 1.0, .1, espaco='vale'); m.pico(FX('cabinet_door_closing'), t + 1.15, -22, .5, .02, lp=3000); [m.pico('3216', t + q[0] + .1 + k * .13, -26, .2, .01, pan=-.7 + .2 * k) for k in range(8)]
    t = ini('d12_1'); q = par('d12_1'); ar(m, t, fim('d12_1'), -42); m.pico('0785', t + q[0], -21, .8, .05); m.pico('0785', t + q[0] + .30, -23, .5, .03); m.pico('0576', t + q[1] + .1, -28, .5, .03, lp=1800); t = ini('d12_2'); ar(m, t, fim('d12_2'), -41); m.leito('2655', t + .1, fim('d12_2'), -30, 2, lp=4000)
def parte_tempo(m):
    t = ini('e1'); q = par('e1'); m.leito('2655', t, t + q[0], -24, 5, espaco='corredor'); m.leito('1372', t + .8, t + q[0], -27, 5, espaco='corredor'); [passos(m, t + z, t + z + 1.0, .24, -26, w) for z, w in ((.1, (.6, -.2)), (1.4, (-.6, .4)), (2.5, (.5, -.5)))]; m.leito('0218', t + q[0], fim('e1'), -27, 1, lp=300)
    t = ini('e2_1'); q = par('e2_1'); ar(m, t, fim('e2_1'), -42); [m.pico(FX('electric_switch'), t + z, -19, .3, .01, espaco='quarto') for z in q]
    for n in ('e2_2', 'e2_4'): t = ini(n); troca(m, t + .05, -23); m.leito(FX('low_electricity_hum'), t, fim(n), -38, 1); [m.pico('1735', t + .3 + k * .17, -24, .15, .01, pan=-.2 + .1 * k) for k in range(5)]
    for n in ('e2_3', 'e2_5'): t = ini(n); troca(m, t + .05, -24); m.pico('0576', t + .12, -26, .5, .03, lp=900); ar(m, t, fim(n), -41)
    t = ini('e2_6'); q = par('e2_6'); m.leito(FX('low_electricity_hum'), t, fim('e2_6'), -39, 1); [m.pico('0164', t + z, -19, .6, .05) for z in q]; [m.pico('1735', t + .2 + k * .21, -27, .15, .01) for k in range(7)]
    t = ini('e3_1'); q = par('e3_1'); ar(m, t, fim('e3_1'), -42); m.leito('3515', t, fim('e3_1'), -40, 30, lp=2200); m.pico(FX('cutlery_on_plate'), t + .5, -25, .4, .02, pan=-.4); m.pico(FX('dish_on_table'), t + 1.3, -27, .4, .02, pan=.4)
    t = ini('e3_2'); q = par('e3_2'); T = q[0]; k = 0; z = .15; p = .20   # disco de prato: as batidas aceleram até assentar
    while z < T - .02: m.pico(FX('dish_on_table'), t + z, -21 - 6 * z / T, .12, .005, vel=1.15, pan=-.15 + .3 * (k % 2)); z += p; p = max(.045, p * .93); k += 1
    m.pico(FX('dish_on_table'), t + T, -17, .5, .01)
    t = ini('e3_3'); q = par('e3_3'); ar(m, t, fim('e3_3'), -43); [(m.pico(FX('cinematic_whoosh_fast_transition'), t + z - .12, -27, .5, .25), m.pico(FX('dish_on_table'), t + z + .16, -19, .5, .02)) for z in q]
    t = ini('e3_4'); ar(m, t, fim('e3_4'), -42); m.leito('0541', t + .1, t + 1.7, -29, 9, espaco='corredor', ataque=.03, soltura=.08)
    t = ini('e4_1'); q = par('e4_1'); m.pico(FX('gear_fast_lock_tap'), t + .12, -16, .3, .01, espaco='corredor'); m.leito('2470', t + .15, fim('e4_1'), -33, 3, lp=1800, ataque=.05); m.pico('0164', t + q[0], -23, .4, .03, pan=-.3); [m.pico('1735', t + q[1] + k * .11, -25, .12, .01, pan=.3) for k in range(5)]; m.pico('0164', t + q[2], -24, .5, .03, pan=-.2)
    t = ini('e4_2'); q = par('e4_2'); m.leito('2470', t, t + q[0] - .45, -33, 7, lp=1800, ataque=.03); m.pico('0543', t + q[0] - .45, -17, .8, .01, espaco='corredor', vel=1.4); m.por(ler('0237', 2, 1.6), t + q[0] - .30, -24, espaco='corredor', soltura=.5)
    t = ini('e5'); q = par('e5'); ar(m, t, fim('e5'), -41); passos(m, t + .3, fim('e5') - .2, .62, -22, (0, 0)); passos(m, t + 1.0, t + 3.2, .40, -27, (-.3, .5)); passos(m, t + 3.0, t + 5.4, .40, -27, (.5, -.3)); m.por(ler('1406', .3, 2.2), t + q[1] - .15, -21, espaco='corredor')
def corre(m, t, db=-18): m.pico('0399', t, db, .55, .10, vel=1.5, hp=500)      # cortina correndo no trilho
def parte_cama(m):
    t = ini('f1'); q = par('f1'); ar(m, t, fim('f1'), -40); m.pico('0518', t + .6, -26, .9, .05, espaco='quarto'); m.leito('2195', t + 1.0, fim('f1'), -36, 12, lp=1500, pan=.4); [m.pico('0576', t + z, -27, .4, .03, lp=1200, espaco='quarto') for z in q]
    t = ini('f2_1'); ar(m, t, fim('f2_1'), -41); corre(m, t + par('f2_1')[1] - .1, -24); t = ini('f2_2'); q = par('f2_2'); ar(m, t, fim('f2_2'), -41); passos(m, t + .2, t + q[2] - .4, .5, -27, (-.7, .7), 1400); m.leito('3515', t, t + q[2], -40, 3, lp=1500, soltura=.05); corre(m, t + q[2], -15)
    t = ini('f2_3'); q = par('f2_3'); ar(m, t, fim('f2_3'), -45); m.leito('2195', t + .4, fim('f2_3'), -33, 20, lp=2500); m.leito('0146', t + q[1], fim('f2_3'), -36, 10, lp=500, ataque=1.0)
    t = ini('f4_1'); ar(m, t, fim('f4_1'), -43); [m.pico('0785', t + z, -22, .5, .03) for z in (.6, 1.5, 2.3)]; t = ini('f4_2'); q = par('f4_2'); m.leito('1289', t, fim('f4_2'), -31, 5, ataque=.08, soltura=.1); m.por(ler('0021', 1, 1.6), t + q[0] - .05, -27, lp=2600, pan=.5, soltura=.5); m.pico('0518', t + q[0] + .1, -25, .7, .03)
    t = ini('f4_3'); ar(m, t, fim('f4_3'), -43); m.por(ler('1404', .2, .9), t + par('f4_3')[0] - .1, -24)
def parte_perigo(m):
    t = ini('f5'); q = par('f5'); ar(m, t, fim('f5'), -40); m.pico(FX('gear_fast_lock_tap'), t + q[0] - .25, -19, .3, .01, espaco='corredor'); m.pico(FX('slow_sweeping_swoosh'), t + q[0] + .35, -22, 1.4, .5, lp=2200); m.pico('0576', t + q[1] - .02, -17, .35, .01, lp=2500); m.por(ler('1405', .2, 1.2), t + q[1] + .25, -26)
    t = ini('c5_3'); m.leito(FX('underwater_white_noise'), t, fim('c5_3'), -34, 7, lp=1200, ataque=.1); [m.pico(FX('submarine_metal_impact'), t + .10 + k * .7, -15 - 5 * k, 1.4, .02, lp=1100 - 250 * k, espaco='vale') for k in range(3)]
    t = ini('f6'); q = par('f6'); ar(m, t, t + q[3], -39); m.por(ler('1406', .3, 2.0), t + q[0] + .1, -25, espaco='quarto'); m.leito('2655', t + .2, t + q[3], -34, 10, lp=3500, soltura=.02); m.leito('0268', t + q[3], fim('f6'), -27, 0, lp=3800, ataque=.01, espaco='corredor'); m.pico(FX('electric_switch'), t + q[3], -13, .4, .01, espaco='corredor'); [m.pico('1735', t + q[3] + .15 + k * .12, -22, .12, .01, pan=-.6 + .15 * (k % 9)) for k in range(14)]
    t = ini('f7'); q = par('f7'); ar(m, t, fim('f7'), -42); m.leito('2195', t, t + q[1], -34, 30, lp=1500, soltura=.03); m.por(ler('2361'), t + q[2] - .10, -15, espaco='corredor'); corre(m, t + q[1] + .12, -16)
    t = ini('f8'); passos(m, t + .05, fim('f8'), .27, -19, (.2, -.2)); passos(m, t + .15, fim('f8'), .29, -21, (-.3, .3)); m.leito('0344', t, fim('f8'), -29, 1, espaco='corredor', ataque=.05); m.leito('1103', t + .2, fim('f8'), -33, 3)
    t = ini('f9_1'); q = par('f9_1'); ar(m, t, fim('f9_1'), -42); m.leito('0456', t + .3, fim('f9_1'), -36, 0, lp=2500); m.pico(FX('electric_switch'), t + .20, -20, .4, .01, espaco='quarto'); m.pico(FX('gear_fast_lock_tap'), t + q[0] - .4, -26, .3, .01); m.leito('2195', t + 1, fim('f9_1'), -36, 40, lp=1200)
    t = ini('f9_2'); q = par('f9_2'); ar(m, t, fim('f9_2'), -41); [m.pico(FX('cutlery_on_plate'), t + q[1] - .5 + k * .18, -23, .3, .02, pan=-.4 + .3 * k) for k in range(3)]; [m.pico(FX('dish_on_table'), t + q[2] - .35 + k * .13, -22, .25, .01, pan=.5 - .3 * k) for k in range(4)]; m.pico('0399', t + q[2] + .25, -18, .8, .1, lp=2500); m.pico(FX('electric_switch'), t + q[3], -17, .4, .01, espaco='quarto')
    t = ini('f9_3'); ar(m, t, fim('f9_3'), -39); m.pico(FX('cinematic_whoosh_fast_transition'), t + par('f9_3')[0], -26, .8, .35, lp=2500)
def parte_onde(m):
    t = ini('g1'); m.leito(FX('distant_sea_humming_ambiance'), t, fim('g1'), -31, 3); m.leito(FX('sea_waves_with_birds_loop'), t, fim('g1'), -40, 8, lp=3000); t = ini('g2'); ar(m, t, fim('g2'), -39); passos(m, t + .8, t + 5.0, .62, -26, (-.4, .4), 1700)
    for n in ('g3_1', 'g3_2', 'g3_3'): troca(m, ini(n), -24); ar(m, ini(n), fim(n), -42)
    m.leito('0399', ini('g3_1'), fim('g3_1'), -32, 3, hp=250, ataque=.04, soltura=.05); m.pico('0576', ini('g3_2') + .7, -22, .3, .01, lp=2500); m.evento(ini('g3_3') + 1.03, [(FX('prison_metal_door_close'), -8)], espaco='vale')
    t = ini('g4_1'); m.leito(FX('underwater_white_noise'), t, fim('g4_1'), -36, 2, lp=1200); m.pico(FX('quick_switch_click'), t + .2, -24, .3, .01); [ar(m, ini(n), fim(n), -40) for n in ('g4_2', 'g4_3', 'g5')]; m.pico('0576', ini('g4_2') + par('g4_2')[0], -27, .4, .02, lp=2000); m.leito(FX('frying_pan'), ini('g4_3'), fim('g4_3'), -36, 4); m.pico('0616', ini('g5') + .7, -31, 1.0, .1, espaco='corredor', lp=1800)
    t = ini('g6_1'); q = par('g6_1'); ar(m, t, fim('g6_1'), -38); m.por(ler(FX('ship_hull_creak'), 1.0, 3), t + q[0] - .5, -21, lp=2500, espaco='corredor'); m.pico('0576', t + q[0], -23, .4, .02, lp=1300); m.por(ler('1405', .1, 1.2), t + q[1] + .1, -25); t = ini('g6_2'); m.leito('0146', t, fim('g6_2'), -36, 30, lp=700); m.leito(FX('underwater_white_noise'), t, fim('g6_2'), -35, 9, lp=1100); m.pico(FX('ship_hull_creak'), t + 1.4, -20, 2.0, .2, vel=.6, lp=1200, espaco='vale')
def parte_familia(m):
    t = ini('g7_1'); m.leito(FX('underwater_white_noise'), t, fim('g7_1'), -32, 4, lp=1500, soltura=.3); m.por(ler(FX('deep_water_bubbles')), t + .3, -22, lp=2600); m.pico(FX('water_splash'), fim('g7_1') - .06, -20, .8, .04)
    t = ini('g7_2'); q = par('g7_2'); m.leito('1286', t, fim('g7_2'), -38, 8, lp=2200, ataque=.1); [m.pico('1735', t + q[0] + k * .13, -25, .12, .01, pan=.2) for k in range(5)]; [troca(m, t + z - .30, -28) for z in q[1:]]; passos(m, t + q[1] - .1, t + q[2] - .4, .36, -24, (-.4, .4), 2500, 'gear_fast_lock_tap', 'quarto'); m.por(ler('2363', 1, 1.1), t + q[2] - .15, -25, soltura=.3); m.leito('1289', t + q[3] - .25, fim('g7_2'), -31, 9, ataque=.2)
    t = ini('g8_1'); ar(m, t, fim('g8_1'), -43); [m.pico('0785', t + z, -23, .5, .03) for z in (.4, 1.0)]; t = ini('g8_2'); m.leito('1880', t, fim('g8_2'), -39, 9, lp=5000, ataque=.08); m.leito('1372', t, fim('g8_2'), -38, 3, lp=2500)
    t = ini('g8_3'); q = par('g8_3'); ar(m, t, fim('g8_3'), -42); m.pico('0785', t + q[0], -22, .6, .04); m.pico('0576', t + q[1] + .1, -28, .4, .03, lp=1800); t = ini('g8_4'); ar(m, t, fim('g8_4'), -41); m.pico('0399', t + par('g8_4')[0] + .1, -17, .55, .10, vel=1.5, hp=500)
    t = ini('g9'); q = par('g9'); ar(m, t, fim('g9'), -44); passos(m, t + .5, t + q[0], .60, -24, (-.8, 0), 1300); passos(m, t + q[1], fim('g9') + .3, .60, -26, (0, .8), 1200); m.leito('0218', t + q[0], t + q[1], -31, 1, lp=260)
def parte_carta(m):
    t = ini('h1'); q = par('h1'); ar(m, t, fim('h1'), -40); [m.pico(FX('metal_grill_quick_hit'), t + z, -15, .7, .01, lp=2600, espaco='corredor') for z in (q[0], q[1] + .1)]; t = ini('h2_1'); m.leito(FX('distant_sea_humming_ambiance'), t, fim('h2_1'), -31, 9, lp=1200); m.leito(FX('ship_engine_loop'), t, fim('h2_1'), -37, 3, lp=600)
    t = ini('h2_2'); m.leito('3515', t, fim('h2_2'), -34, 14); m.pico('1335', t + .55, -21, .7, .01, vel=.8); t = ini('h2_3'); m.pico('0298', t + .55, -25, .8, .4); t = ini('h2_4'); ar(m, t, fim('h2_4'), -40); m.pico('0616', t + .7, -22, 1.0, .1, espaco='corredor', lp=2200)
    t = ini('h3_1'); ar(m, t, fim('h3_1'), -42); m.pico(FX('submarine_metal_impact'), t + par('h3_1')[0], -18, 1.4, .02, lp=1200, espaco='vale'); t = ini('h3_2'); q = par('h3_2'); ar(m, t, fim('h3_2'), -42); passos(m, t + .05, t + q[0] - .2, .5, -25, (.5, .1)); m.pico('0576', t + q[0], -22, .4, .02, lp=1200); m.pico('0243', t + q[1], -19, .8, .02, lp=400)
    t = ini('h4_1'); ar(m, t, fim('h4_1'), -42); m.por(ler('0616', 6, 1.4), t + .2, -25, espaco='quarto', lp=2500); m.leito('2841', t + par('h4_1')[0], t + par('h4_1')[0] + .55, -26, 1, ataque=.01, soltura=.03); ar(m, ini('h4_2'), fim('h4_2'), -42); m.leito('0221', ini('h4_2') + .6, fim('h4_2') - .6, -33, 4)
    t = ini('h5_1'); ar(m, t, fim('h5_1'), -42); m.leito('0221', t + .1, fim('h5_1') - .2, -31, 9); t = ini('h5_2'); z = par('h5_2', 'vazia')[0]; m.leito('1289', t, fim('h5_2'), -30, 14, ataque=.05, soltura=.1); m.pico(FX('electric_switch'), t + z, -17, .4, .01, espaco='quarto')
    t = ini('h6'); ar(m, t, fim('h6'), -42); m.pico('0191', t + .25, -22, .6, .05, espaco='quarto'); m.pico(FX('heavy_sliding_door'), t + .85, -27, .8, .2, lp=2500, espaco='quarto'); m.pico('0785', t + 1.45, -23, .5, .03)
    t = ini('h7'); z = par('h7')[0]; m.pico('0164', t + z, -16, .6, .05); m.pico(FX('submarine_metal_impact'), t + z + .05, -15, 1.8, .02, lp=1000, espaco='vale'); t = ini('h8_1'); q = par('h8_1'); ar(m, t, fim('h8_1'), -43); [m.pico('0785', t + z - .05, -22, .5, .04, pan=w) for z, w in zip(q, (-.4, .1, .3, 0))]; m.pico('0243', t + q[3], -20, .8, .02, lp=400)
    for n, z in (('h8_2', par('h8_2')[0]), ('h13_4', par('h13_4')[0])): t = ini(n); ar(m, t, fim(n), -43); m.pico(FX('heavy_sliding_door'), t + z - .15, -24, .7, .2, lp=2500, espaco='quarto'); m.pico(FX('cabinet_door_closing'), t + z + .08, -13, .6, .02, espaco='quarto', lp=3500)
    t = ini('h8_3'); m.leito(FX('distant_sea_humming_ambiance'), t, fim('h8_3'), -31, 12, lp=900); t = ini('h9'); ar(m, t, fim('h9'), -42); m.leito('2195', t, fim('h9'), -36, 50, lp=1300)
    t = ini('h10'); q = par('h10'); ar(m, t, fim('h10'), -44); [m.pico('0785', t + z - .55, -26, .5, .04) for z in q]; [m.pico('0243', t + z, -23, .6, .02, lp=500) for z in q[:2]]; t = ini('h11'); m.leito('1372', t, fim('h11'), -31, 9, espaco='quarto', ataque=.05); t = ini('h12'); ar(m, t, fim('h12'), -42); m.leito('2195', t, fim('h12'), -35, 60, lp=1300); m.pico(FX('electric_switch'), t + par('h12')[0], -20, .3, .01)
    [ar(m, ini(n), fim(n), -42) for n in ('h13_1', 'h13_2', 'h13_3')]; m.leito('2655', ini('h13_1'), fim('h13_1'), -33, 12, espaco='quarto', lp=3000); m.pico(FX('gear_metallic_lock_sound'), ini('h13_2') + .3, -26, .5, .02, espaco='quarto', lp=2500); [m.pico('0785', ini('h13_3') + z, -25, .5, .03) for z in (.4, 2.6)]
    t = ini('h14'); q = par('h14'); ar(m, t, fim('h14'), -41); [m.pico(FX('quick_switch_click'), t + .3 + k * .36, -23, .3, .01, pan=-.6 + .2 * k) for k in range(7)]; m.pico('0616', t + q[1] + .3, -20, 1.0, .1, espaco='corredor', lp=2500)
def fecho(m):
    t = ini('i1'); a = par('i1')[0]; m.pico(FX('gear_metallic_lock_sound'), t + a - .3, -15, .6, .02, espaco='corredor'); m.por(ler('0616', 6, 1.0), t + a - .25, -18, espaco='corredor', lp=3500); m.leito(FX('sea_waves_with_birds_loop'), t + a - .2, ini('i5_1'), -28, 5, ataque=.5, soltura=.2); m.leito('0146', ini('i2_1') - .2, ini('i5_1'), -36, 20, lp=1500, ataque=.6)
    t = ini('i2_2'); z = par('i2_2')[0]; m.por(ler('1404', .2, 1.3), t + .3, -23); m.por(ler('1405', .2, 1.0), t + z + .85, -26); t = ini('i4'); [m.pico('0445', t + w, -22, .5, .02) for w in (.4, 1.25)]; m.pico('0576', t + par('i4')[0] + .5, -27, .4, .03, lp=2500)
    for k in range(1, 6): troca(m, ini(f'i5_{k}'), -24)
    m.por(ler('1404', .2, .6), ini('i5_1') + .05, -24); m.leito(FX('filling_sink'), ini('i5_2'), fim('i5_2'), -30, 5, ataque=.04, soltura=.06); m.por(ler('2363', 1, .8), ini('i5_3') + .05, -27); m.leito('1880', ini('i5_4'), fim('i5_4'), -35, 9, ataque=.04); m.leito('1015', ini('i5_5'), fim('i5_5'), -33, 9, ataque=.04); m.leito('1286', ini('i5_6'), fim('i5_6'), -33, 14, lp=2800, ataque=.2, soltura=.2)
    t = ini('i6_1'); m.leito(FX('underwater_white_noise'), t, fim('i6_1'), -32, 9, lp=1300, ataque=.1); m.pico(FX('slow_sweeping_swoosh'), t + dur('i6_1') * .55, -22, 2.2, .9, lp=900); m.leito('3515', ini('i6_2'), fim('i6_3'), -31, 25, hp=200, ataque=.15, soltura=.15); m.por(ler('0237', 4, 2.6), ini('i6_2') + .1, -30, lp=5000, soltura=.8); m.leito(FX('sea_waves_with_birds_loop'), ini('i6_2'), fim('i6_3'), -33, 9, soltura=.1)
    ar(m, ini('i7_1'), fim('i7_1'), -40); t = ini('i7_2'); ar(m, t, fim('i7_2'), -43); m.pico('0613', t + .35, -22, .2, .01); [m.pico('0221', t + z, -30, .3, .03) for z in (3.1, 4.0)]; t = ini('i7_3'); [m.pico(FX('submarine_metal_impact'), t + z - .1, -18, 1.3, .02, lp=1300, espaco='vale') for z in par('i7_3')]
    t = ini('i8'); a, e, h = par('i8'); m.leito('1880', t, fim('i8'), -42, 20, lp=4500); n = 18; [m.pico('1735', t + a + (e - a - .3) * k / n, -24 + k % 2, .10, .005) for k in range(n)]; m.pico(FX('cinematic_whoosh_fast_transition'), t + e + .08, -25, .5, .2, hp=600); m.pico('2254', t + h, -27, .4, .01, vel=1.2)
def trilha(m, v, nome, a0=0, corte=None, aj=0):
    """trilha nivelada: baixa sob a voz, sobe nos respiros; corte = tempos em que ela some de repente (tampa batendo)"""
    n = int(FIM * SR); x = ler(MU(nome), a0, FIM + 1); x = np.concatenate([x] * (1 + n // len(x)))[:n]; h = SR // 100; e = np.sqrt((v[:len(v) // h * h].reshape(-1, h, 2) ** 2).mean((1, 2))) > .004; e = np.convolve(e, np.ones(45) / 45, 'same') > .02; k = np.hanning(71); fala = np.convolve(e.astype(float), k / k.sum(), 'same')
    j = 4 * SR; env = np.array([rms(x[max(0, i - j):i + j]) for i in range(0, n, SR // 2)]); g = (MUS + aj - env) * .7 + .3 * (MUS + aj - rms(x)); T = np.arange(n) / SR; g = np.interp(T, np.arange(len(env)) / 2, g) + np.interp(T, np.arange(len(fala)) / 100, SOBE * (1 - fala))
    for t, d in corte or []: g += np.interp(T, [t - .03, t, t + d, t + d + 1.5], [0, -30, -30, 0])
    m.por((x * 10 ** (g / 20)[:, None]).astype(np.float32), 0, 0, ataque=.6, soltura=1.5)
if __name__ == '__main__':
    A = sys.argv[1:]; sai = A[0]; v = voz(); m = M(FIM); [f(m) for f in (abertura, parte_ar, parte_agua, parte_comida, parte_papel, parte_tempo, parte_cama, parte_perigo, parte_onde, parte_familia, parte_carta, fecho)]; T = A[A.index('--trilha') + 1] if '--trilha' in A else None
    e = np.sqrt((m.mix ** 2).mean()); print('efeitos', round(rms(m.mix[:int(FIM * SR)]), 1))
    if '--so-efeitos' not in A:
        t = ini('a7') + float(C['a7']['q'].split('bate=')[1]) if 'a7' in C else 0; ini0 = {'silent_descent': 0, 'echoes': 0, 'epical_drums_05': 0, 'vertigo': 25}
        if T: trilha(m, v, T, ini0.get(T, 0), [(t, 1.3)], {'silent_descent': 1, 'epical_drums_05': 1}.get(T, 0))
        m.por(v[:int(FIM * SR)], 0, 0, ataque=.001, soltura=.02)
    m.finalizar(sai, media=-19.0)
