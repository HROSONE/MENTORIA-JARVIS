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
        a = ler(som, ini); a = np.concatenate([a] * (1 + int((ate - t) * SR / len(a)))) if len(a) < (ate - t) * SR else a; a = a[:int((ate - t) * SR)]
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
def trilha(m, v, nome, a0=0, corte=None, aj=0):
    """trilha nivelada: baixa sob a voz, sobe nos respiros; corte = tempos em que ela some de repente (tampa batendo)"""
    n = int(FIM * SR); x = ler(MU(nome), a0, FIM + 1); x = np.concatenate([x] * (1 + n // len(x)))[:n]; h = SR // 100; e = np.sqrt((v[:len(v) // h * h].reshape(-1, h, 2) ** 2).mean((1, 2))) > .004; e = np.convolve(e, np.ones(45) / 45, 'same') > .02; k = np.hanning(71); fala = np.convolve(e.astype(float), k / k.sum(), 'same')
    j = 4 * SR; env = np.array([rms(x[max(0, i - j):i + j]) for i in range(0, n, SR // 2)]); g = (MUS + aj - env) * .7 + .3 * (MUS + aj - rms(x)); T = np.arange(n) / SR; g = np.interp(T, np.arange(len(env)) / 2, g) + np.interp(T, np.arange(len(fala)) / 100, SOBE * (1 - fala))
    for t, d in corte or []: g += np.interp(T, [t - .03, t, t + d, t + d + 1.5], [0, -30, -30, 0])
    m.por((x * 10 ** (g / 20)[:, None]).astype(np.float32), 0, 0, ataque=.6, soltura=1.5)
if __name__ == '__main__':
    A = sys.argv[1:]; sai = A[0]; v = voz(); m = M(FIM); abertura(m); T = A[A.index('--trilha') + 1] if '--trilha' in A else None
    e = np.sqrt((m.mix ** 2).mean()); print('efeitos', round(rms(m.mix[:int(FIM * SR)]), 1))
    if '--so-efeitos' not in A:
        t = ini('a7') + float(C['a7']['q'].split('bate=')[1]) if 'a7' in C else 0; ini0 = {'silent_descent': 0, 'echoes': 0, 'epical_drums_05': 0, 'vertigo': 25}
        if T: trilha(m, v, T, ini0.get(T, 0), [(t, 1.3)], {'silent_descent': 1, 'epical_drums_05': 1}.get(T, 0))
        m.por(v[:int(FIM * SR)], 0, 0, ataque=.001, soltura=.02)
    m.finalizar(sai, media=-19.0)
