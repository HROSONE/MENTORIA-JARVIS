"""SOM do filme inteiro: voz do dono (sem tratamento), trilha por parte e um efeito gravado para cada ação. uso: python3 som_filme.py voz_final.wav saida.wav [de ate]
Efeitos das cenas aprovadas (espaço, quarto, cabine) saem dos mesmos scripts e acompanham o corte de planos.py. Sem riser (regra do dono).
Fontes fora do Git, em midia/som: fx, casa, mus (Mixkit), cab e film (FSD50K, só domínio público CC0) e BigSoundBank pelo número."""
import sys, os, json, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/../biblioteca3d/sons', AQ]
from mesa import Mesa, ler, filtro, SR
import som_espaco, som_quarto, som_cabine
L = json.load(open(AQ + '/linha.json')); FIM = L['fim']; PL = L['planos']; J = json.load(open(AQ + '/palavras.json')); W = J['P']
import cortes2 as C2                                                       # segundo corte: efeitos seguem a imagem nova, a trilha segue a voz nova
class MesaNova(Mesa):
    livre = False
    def por(self, som, t, db=0.0, **k):
        if not self.livre:
            if k.get('ate') is not None: k['ate'] = C2.novo(k['ate'])
            t = C2.novo(t)
        super().por(som, t, db, **k)
FX = lambda n: AQ + f'/midia/som/fx/{n}.mp3'; CA = lambda n: AQ + f'/midia/som/casa/{n}.mp3'; FI = lambda n: AQ + f'/midia/som/film/{n}.wav'; MU = lambda n: AQ + f'/midia/som/mus/{n}.mp3'
rms = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9); amp = lambda d: 10 ** (d / 20)
VOZ, MUS, SOBE = -18.5, -38.0, 8.0                                         # média da voz; trilha por baixo da voz; quanto ela sobe onde não há fala
# (início, fim, música, ponto de entrada na música, ajuste em dB)
TRILHA = [(0, 24.85, 'epical_drums_01', 0, 1.5), (24.85, 62.66, 'curiosity', 4.5, 0), (62.66, 101.86, 'digital_clouds', 0, -1), (101.86, 123.9, 'what_it_takes', 5, 0), (127.0, 139.35, 'our_journey', 9.9, 1), (139.35, 146.65, 'epical_drums_01', 11, 2),
          (149.0, 183.14, 'staring_at_the_night_sky', 0, 0), (183.14, 210.52, 'smile', 5, 0), (210.52, 230.92, 'feedback_dreams', 2, 0), (230.92, 260.62, 'our_journey', 40, 0), (260.62, 283.75, 'sci_fi_score', 5, 0), (283.75, 313.68, 'epical_drums_01', 0, 2),
          (317.4, 339.6, 'infinity', 48, 0), (339.6, 366.72, 'life_s_a_movie', 2, 1), (366.72, 397.05, 'digital_clouds', 40, -1), (397.05, 422.28, 'vastness', 0, 2), (422.28, 458.78, 'curiosity', 10, 0), (458.78, FIM, 'better_times_are_coming', 151.2, 1)]
def presenca(W=W):                                                            # 1 onde o dono fala, 0 nos respiros; rampas de 0,45 s
    v = np.zeros(int(FIM * 100) + 1, np.float32); q = 0
    for i, (w, a, b) in enumerate(W): v[int(a * 100):int(b * 100) + 1] = 1; (i and 0 < a - W[i - 1][2] < 1.1) and v.__setitem__(slice(int(W[i - 1][2] * 100), int(a * 100) + 1), 1)
    k = np.hanning(91); return np.convolve(v, k / k.sum(), 'same')
def falada(voz):                                                           # trechos com voz, medidos no próprio áudio (não depende da transcrição)
    x = ler(voz).mean(1); h = SR // 100; e = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); s = np.flatnonzero(20 * np.log10(np.convolve(e, np.ones(5) / 5, 'same') + 1e-7) > -45); q = np.split(s, np.flatnonzero(np.diff(s) > 12) + 1); return [['', i[0] / 100, i[-1] / 100] for i in q if len(i) > 5]
def trilha(m, PR):
    m.livre = True
    g = np.interp(np.arange(len(m.mix)) / SR, np.arange(len(PR)) / 100, SOBE * (1 - PR)).astype(np.float32)
    for a, b, n, ini, aj in TRILHA:
        a0, b0 = a, b; a, b = C2.novo(a), C2.novo(b); ini += (b0 - a0) - (b - a) if n == 'better_times_are_coming' else 0; d = b - a; x = ler(MU(n), ini, d + 1.2); j = SR * 3; env = np.array([rms(x[max(0, i - j):i + j]) for i in range(0, len(x), SR // 2)]); alvo = MUS + aj
        ganho = np.clip(alvo - env, -60, 34) * .75 + .25 * (alvo - rms(x)); ganho = np.interp(np.arange(len(x)) / SR, np.arange(len(env)) / 2, ganho) if a0 < 455 else np.full(len(x), alvo + 3 - rms(x))   # nivela os trechos; no fim a música cresce como foi gravada
        i0 = int(a * SR); y = (x * (10 ** (ganho / 20))[:, None]).astype(np.float32); y = y[:len(m.mix) - i0] * (10 ** (g[i0:i0 + len(y)] / 20))[:, None]; m.por(y, a, 0, ataque=.05 if a0 in (0, 139.35, 283.75) else 1.0, soltura=.06 if b0 in (146.65, 313.68) else 1.2)
    m.livre = False
def aprovadas(m, PR):                                                      # efeitos das cenas já aprovadas, no tempo do corte
    G = {}
    for s, mod, tot, f in (('esp', som_espaco, 15.7, 30), ('qua', som_quarto, 14.4, 24), ('cab', som_cabine, 15.0, 24)):
        k = Mesa(tot); mod.efeitos(k, TOT=tot); x = k.mix[:int(tot * SR)]; G[s] = (x * (.8 / np.abs(x).max()), f)
    for p in PL:
        if p.get('src') not in G: continue
        x, f = G[p['src']]; v = p.get('vel', 1); a = int(p['ini'] / f * SR); d = p['t1'] - p['t0']; y = x[a:a + int(d * v * SR)]
        if v != 1: i = np.arange(int(len(y) / v)) * v; y = np.stack([np.interp(i, np.arange(len(y)), y[:, c]) for c in (0, 1)], 1).astype(np.float32)
        fala = PR[int(p['t0'] * 100):int(p['t1'] * 100)].mean(); m.por(y, p['t0'], -9 - 6 * fala, ataque=.04, soltura=.12)
def efeitos(m):
    def p(som, t, alvo, pico=None, dur=.8, antes=.05, **k):                 # o pico do som cai em t; alvo = pico em dB
        v = k.get('vel', 1); a = ler(som, k.pop('ini', 0) if pico is None else max(0, pico - antes), None if pico is None else dur)
        if pico is None: q = np.abs(a).max(1).argmax() / SR; i = max(0, q - antes); a = a[int(i * SR):int((i + dur) * SR)]; at = q - i
        else: at = pico - max(0, pico - antes)
        if v != 1: k.pop('vel'); i = np.arange(int(len(a) / v)) * v; a = np.stack([np.interp(i, np.arange(len(a)), a[:, c]) for c in (0, 1)], 1).astype(np.float32); at /= v
        t0 = t - at; c = max(0, -t0); m.por(a[int(c * SR):], t0 + c, alvo - 20 * np.log10(np.abs(a).max() + 1e-9), ataque=k.pop('ataque', .008), soltura=k.pop('soltura', .15), **k)
    def f(som, t, ate, alvo, ini=0, **k): a = ler(som, ini, ate - t); m.por(som, t, alvo - rms(filtro(a, k.get('lp'), k.get('hp'))), ini=ini, ate=ate, ataque=k.pop('ataque', .25), soltura=k.pop('soltura', .35), **k)
    WF, WS, WT = FX('cinematic_whoosh_fast_transition'), FX('slow_sweeping_swoosh'), FX('cinematic_tunnel_reverb_woosh')
    for a, b in zip(PL, PL[1:]):                                            # trocas de plano com movimento
        tr = b.get('tr')
        if tr == 'chicote': p(WF, b['t0'], -15, dur=1.2, antes=.55, soltura=.4, pan=(-.6, .6))
        elif tr == 'clarao': p(FX('movie_trailer_whoosh_hit'), b['t0'], -15, dur=1.2, antes=.3, soltura=.5)
    for t in L['titulos']:                                                  # cada título tem o som do seu material
        if t.get('sub') is None: continue
        e = t.get('estilo', '')
        if e == 'maquina': f(FI('204465'), t['t0'] + .05, t['t0'] + min(1.1, .05 * len(t['txt'])), -30, ini=.4, ataque=.01, soltura=.04, hp=300); p(FI('204466'), t['t0'] + min(1.15, .05 * len(t['txt'])) + .05, -22, dur=.8)
        elif e == 'manchete': p('0164', t['t0'] + .10, -17, dur=.5)
        else: p('1796', t['t0'] + .12, -21, dur=.5, antes=.25, vel=1.15)
    # --- abertura
    p(CA('shut_and_lock'), 5.87, -12, .05, .3); p(FX('machine_activation_short'), 5.95, -20, dur=.8)
    for k in range(3): p(FX('high_tech_bleep'), 7.35 + .3 * k, -18, dur=.2)
    p(WS, 10.7, -24, dur=1.5, antes=.5); p('0801', 12.9, -17, dur=.5); f('0146', 10.55, 24.4, -42, ini=20, hp=250, ataque=.6, soltura=.8); f(FX('sci_fi_spaceship_traveling_in_cosmos'), 14.5, 17, -40, ini=1)
    # --- 1: o dia de ir
    f(FI('414710'), 24.85, 29.2, -38, ataque=.6); [p(FI('119153'), 31.1 + .13 * k, -27, .6 + .2 * (k % 4), .14) for k in range(9)]; p(FX('high_tech_bleep'), 32.3, -22, dur=.3)
    f(FI('350674'), 33.2, 37.2, -40, ini=5, pan=(-.7, .7)); f(FI('265992'), 37.0, 42.0, -35, ini=5, pan=(.7, -.7)); f(FI('350674'), 42.0, 49.8, -38, ini=4, pan=(-.6, .6), soltura=.8)
    f(FI('414710'), 50.05, 61.0, -36, laco=True); f(FI('362249'), 50.3, 53.9, -34, ini=.5, pan=(.5, -.2)); f(FI('362249'), 57.4, 60.4, -33, ini=3, pan=(-.4, .5)); p(FI('88499'), 54.40, -14, dur=.4); p('1796', 54.55, -20, dur=.5); p(FI('88499'), 58.80, -13, dur=.4); p('1796', 59.0, -19, dur=.5); p(FI('88499'), 60.2, -15, dur=.4, vel=1.1)
    for t in (64.9, 66.9, 71.2): p(FX('high_tech_bleep'), t, -21, dur=.35)
    p('0801', 64.0, -21, dur=.3, hp=500); p(WS, 70, -24, dur=1.6, antes=.8, pan=(-.6, .6)); f(FI('14262'), 73.0, 78.9, -37, ini=4, laco=True); p(FX('machine_activation_short'), 79.3, -18, dur=.9)
    p('1703', 82.2, -17, dur=1.0, antes=.4); p(FI('369924'), 85.55, -13, dur=1.0); f(FI('379381'), 86.12, 92.9, -31, ini=5, pan=(-.5, .7), laco=True); p('1087', 88.2, -28, dur=.6); f('0147', 92.9, 97.6, -38, ini=2); p('1703', 98.6, -16, dur=1.0, antes=.4)
    f(FX('sci_fi_spaceship_traveling_in_cosmos'), 101.9, 105.0, -34, ini=1, pan=(-.6, .6)); [p(FX('high_tech_bleep'), 102.6 + .45 * k, -21, dur=.25) for k in range(3)]
    f(FX('rocket_ignition_flames'), 109.55, 113.4, -33, ini=.6, hp=200, ataque=.05, soltura=.6); f(FX('space_rocket_full_power_turbine'), 109.55, 113.4, -30, ini=.5, hp=150, soltura=.8); f(FX('sci_fi_spaceship_traveling_in_cosmos'), 113.5, 119.3, -37, ini=1); p(FX('machine_activation_short'), 119.6, -23, dur=.6); p(FI('119153'), 126.3, -22, .6, .3)
    # --- 2: a estrada
    f(FX('space_shuttle_rocket_ignition_start'), 139.35, 141.15, -24, ini=10, hp=80, ataque=.05, soltura=.1); f('0140', 159.12, 163.9, -28, ini=6, laco=True); f('0155', 159.12, 163.9, -36, ini=5, hp=300); p(FI('78970'), 160.7, -28, dur=1.2); f(FI('414710'), 159.12, 163.9, -40)
    f(FX('spaceship_engine_whoosh_working'), 169.72, 183.1, -44, ini=2, laco=True, hp=120); p(CA('cloth_slide_out'), 176.2, -22, dur=.6); f(FX('spaceship_engine_whoosh_working'), 195.62, 198.2, -44, ini=2, hp=120)
    f(FI('120527'), 187.1, 190.4, -30, soltura=.5); p(FI('120527'), 191.6, -22, dur=1.0); p(CA('set_down_jelly_jar'), 197.2, -18, .02, .4); [p('0801', 200.9 + .9 * k, -27 + k, dur=.35, hp=700, vel=1.4) for k in range(4)]
    f(FI('243654'), 205.2, 210.5, -29, ini=3, soltura=.3); f(FX('space_ship_hum'), 210.52, 215.9, -38, ini=4, hp=100); f(FI('14263'), 216, 220.8, -36, ini=0, laco=True); f('0146', 222.28, 230.9, -39, ini=30, hp=250); f(FI('335181'), 226.4, 229.2, -28, ini=1); p(FI('182571'), 227.2, -24, dur=2.5, antes=.6, soltura=1.2)
    for t in (232.1, 234.0, 234.9, 237.4, 239.7, 242.9): p(FI('413691'), t, -21, dur=.7)
    f(FI('120527'), 244.6, 246.2, -31); p(CA('set_down_jelly_jar'), 247.4, -19, .02, .4); p(FI('413691'), 249.0, -15, dur=.8); p(WF, 252.9, -18, dur=1.1, antes=.5, pan=(-.8, .8)); f(FX('sci_fi_spaceship_traveling_in_cosmos'), 257.6, 260.6, -36, ini=2)
    # --- 3: sete minutos
    f(FX('space_ship_hum'), 260.62, 265.4, -34, ini=4, hp=90); p(FX('space_rocket_passing_by'), 266.3, -14, dur=2.0, antes=.9, pan=(-.7, .7)); f(FX('rocket_ignition_flames'), 267.5, 269.7, -26, ini=.6, hp=200, ataque=.1); p(FX('big_cinematic_impact'), 267.55, -11, dur=1.6)
    for k in range(4): p(FX('high_tech_bleep'), 270.0 + .55 * k, -21, dur=.25)
    f(FI('14262'), 272.8, 277.9, -34, ini=4, laco=True); p(FI('413691'), 279.6, -18, dur=.8); f('0146', 283.75, 287.9, -29, ini=20, hp=180); p('0399', 283.9, -14, dur=.9, vel=.8); f('0146', 287.9, 291.9, -30, ini=40, hp=220); f(FX('rocket_ignition_flames'), 287.9, 294.2, -34, ini=.6, hp=300)
    p(FX('space_impact'), 295.4, -16, dur=1.4); p(FI('48980'), 299.3, -18, dur=.6); f('0147', 301.75, 306, -36, ini=2)
    f(FX('rocket_ignition_flames'), 310.15, 310.95, -21, ini=.7, hp=150, ataque=.02, soltura=.05); p('0399', 310.98, -8, dur=.8, vel=.75); f('0146', 310.95, 311.75, -24, ini=22, ataque=.02, soltura=.05); p(FI('48980'), 311.78, -7, dur=.6); f(FX('space_rocket_full_power_turbine'), 312.2, 313.72, -18, ini=.5, ataque=.02, soltura=.08); f('0146', 312.75, 313.75, -20, ini=33, hp=300, ataque=.05, soltura=.08)
    p(FX('big_cinematic_impact'), 313.72, -5, dur=2.4); p(FI('48980'), 313.74, -10, dur=.7, vel=.8); f('0146', 314.0, 317.6, -31, ini=50, hp=250, ataque=.6, soltura=.8); p(FX('machine_activation_short'), 315.6, -21, dur=.8, vel=.8)
    # --- 4: a porta fechada
    f('0147', 317.6, 327.0, -36, ini=2, laco=True); p(FI('335181'), 318.55, -13, .9, .5); p(FI('335181'), 319.4, -17, 1.8, .5); p('1104', 320.55, -20, 1.54, .5); p(FI('335181'), 323.25, -12, .9, .6)
    f(FI('414710'), 327.0, 330.7, -36); f('0147', 330.72, 339.6, -37, ini=8, laco=True); p('3022', 335.6, -14, dur=1.0); f('0147', 339.6, 346.4, -39, ini=3); p(FX('ui_zoom_in_long_sound'), 346.75, -20, dur=1.4, antes=.5)
    for t in (346.75, 347.45, 348.3, 349.05, 349.3, 349.6): p('0164', t + .05, -18, dur=.35, vel=1.1)
    p(WT, 350.8, -16, dur=1.6, antes=.7); p(FX('high_tech_bleep'), 351.3, -23, dur=.4); f(FX('space_ship_hum'), 353.05, 355.9, -42, ini=4, hp=100); p('3022', 357.4, -13, dur=.8)
    for t in (356.18, 356.4, 356.62): p('0164', t, -17, dur=.35)
    for k in range(11): p('0801', 357.95 + .085 * k + .02 * (k % 3), -21 - (k % 4), dur=.22, hp=900, vel=1.7 + .08 * (k % 5), pan=-.6 + .12 * k)
    f(FI('335181'), 359.6, 360.45, -25, ini=1, ataque=.03, soltura=.05); p(CA('shut_and_lock'), 361.70, -10, .05, .3); [p(FX('high_tech_bleep'), 364.28 + .32 * k, -13, dur=.28, vel=.72) for k in range(3)]; p(FX('machine_activation_short'), 364.3, -17, dur=.8, vel=.7)
    f(FX('sci_fi_spaceship_traveling_in_cosmos'), 374.3, 378.4, -36, ini=1); p('0801', 376.8, -18, dur=.35, hp=500); p(FI('369924'), 378.9, -19, dur=1.0); f(FI('14262'), 379.6, 385.4, -36, ini=4, laco=True)
    p(FI('119153'), 387.2, -21, .7, .5); p(WS, 389.3, -24, dur=1.6, antes=.8); p(FI('119153'), 391.4, -20, .7, .5); [p('1796', 393.5 + .7 * k, -20, dur=.45, antes=.2, vel=1.1 + .1 * k) for k in range(3)]
    f(FX('space_ship_hum'), 397.05, 408.0, -38, ini=4, hp=90, laco=True); radio(m, 404.55, 407.9, -33); radio(m, 409.9, 414.8, -36); f('0147', 417.9, 422.2, -34, ini=2)
    # --- fim: o robô
    f('0147', 422.28, 430.4, -40, ini=6, laco=True); f(FI('147019'), 436.9, 441.9, -36, ini=1.2, hp=300, laco=True); parabens(m, 443.35); f('0147', 446, 458.7, -40, ini=6, laco=True); [p(FI('119153'), 456.0 + .5 * k, -28, .6, .12) for k in range(3)]; p(FX('machine_activation_short'), 457.7, -21, dur=.9, vel=.7)
    p(FI('413691'), 462.6, -19, dur=.8); p('1703', 465.9, -18, dur=1.0, antes=.4); f(FI('414710'), 467.5, 475.2, -34, laco=True); p(FI('336390'), 469.35, -12, dur=1.3, antes=.1); f('0147', 475.45, 492.9, -39, ini=6, laco=True); f(FI('395222'), 493.0, 499.3, -34, ini=1, ataque=.6); f('0147', 499.3, 503.0, -36, ini=6)
    # --- viagem de volta, sem voz
    f(FI('335181'), 503.05, 505.7, -20, ini=.6, ataque=.05); f('0147', 503, 505.6, -32, ini=6); p(FI('48980'), 505.75, -13, dur=.6); f(FX('space_ship_hum'), 505.6, 512.6, -32, ini=4, hp=80); p(CA('shut_and_lock'), 507.0, -8, .05, .3)
    [p(FX('high_tech_bleep'), 507.6 + .28 * k, -17, dur=.25, vel=1 + .06 * k) for k in range(3)]; p(FX('futuristic_machine_starting'), 510.4, -12, dur=2.4, antes=1.8, soltura=.4)
    f(FX('space_shuttle_rocket_ignition_start'), 512.55, 516.0, -16, ini=12, hp=70, ataque=.05, soltura=.4); f(FX('space_rocket_full_power_turbine'), 512.55, 516.2, -18, ini=.5, hp=120, ataque=.05, soltura=.8); p(FX('movie_trailer_epic_impact'), 512.6, -5, dur=1.8)
    p(FX('fast_rocket_whoosh'), 516.4, -9, dur=1.8, antes=.8, pan=(.6, -.6)); f(FX('sci_fi_rocket_afterburner'), 516.1, 519.2, -21, ini=.3, soltura=.8); f(FX('sci_fi_spaceship_traveling_in_cosmos'), 519.1, 521.8, -24, ini=1, pan=(-.6, .6)); p(FX('high_tech_bleep'), 521.3, -19, dur=.35)
    p(WT, 521.7, -9, dur=1.8, antes=.7); p(FX('space_rocket_passing_by'), 523.2, -11, dur=2.4, antes=1.2, pan=(-.8, .8)); f(FI('414710'), 524.9, FIM, -28, laco=True, ataque=1.0, soltura=1.2)
def radio(m, a, b, alvo):                                                  # chiado de rádio: vapor de água gravado (BigSoundBank 0202), estreito como alto-falante pequeno, falhando
    x = ler('0202', .3, None); n = int((b - a) * SR); x = np.concatenate([x] * (n // len(x) + 1))[:n]; x = filtro(x, lp=3400, hp=700); r = np.random.default_rng(4); g = np.repeat(r.choice([.35, .7, 1, 1.3], n // 3000 + 1), 3000)[:n]; g = np.convolve(g, np.ones(600) / 600, 'same')
    y = (x * g[:, None]).astype(np.float32); m.por(y, a, alvo - rms(y), ataque=.05, soltura=.08)
def parabens(m, t0):                                                       # o SAM vibrando: um motor elétrico gravado, tocado em cada nota (foi assim que o robô "cantou")
    x = ler(FI('147019'), 1.6, 1.4); s = x.mean(1); q = np.abs(np.fft.rfft(s * np.hanning(len(s)))); fr = np.fft.rfftfreq(len(s), 1 / SR); k = (fr > 90) & (fr < 900); base = fr[k][q[k].argmax()]
    N = [(0, .75), (0, .25), (2, 1), (0, 1), (5, 1), (4, 2), (0, .75), (0, .25), (2, 1), (0, 1), (7, 1), (5, 2)]; b = .42; t = t0
    for n, d in N:
        f = 392 * 2 ** ((n - 5) / 12); v = f / base; L_ = int(d * b * .92 * SR); i = (np.arange(L_) * v) % (len(s) - 1); y = np.interp(i, np.arange(len(s)), s); T = np.arange(L_) / SR; y = y / (np.abs(y).max() + 1e-9) * .35 + .5 * np.sign(np.sin(2 * np.pi * f * T)) * .5 * (1 + .3 * np.sin(2 * np.pi * 27 * T)); y = filtro(np.stack([y, y], 1).astype(np.float32), lp=2600, hp=180)
        m.por(y, t, -17 - 20 * np.log10(np.abs(y).max() + 1e-9), ataque=.02, soltura=.05, espaco='vale'); t += d * b
if __name__ == '__main__':
    voz, sai = sys.argv[1:3]; m = MesaNova(FIM); PR = presenca(); PRV = presenca(falada(voz)); so = os.environ.get('SO', 'tevm'); n = len(m.mix)
    if 't' in so: trilha(m, PRV)
    if 'e' in so: aprovadas(m, PR); efeitos(m)
    if 'v' in so: v = ler(voz); fala = np.interp(np.arange(len(v)) / SR, np.arange(len(PRV)) / 100, PRV) > .9; g = VOZ - rms(v[fala]); print('ganho da voz', round(g, 1)); v = v[:n]; m.mix[:len(v)] += v * amp(g)
    f = int(2.0 * SR); a = int((FIM - C2.TIRA) * SR); m.mix[a - f:a] *= np.linspace(1, 0, f)[:, None] ** 1.3; m.mix[a:] = 0; x = m.mix[:a]; lim = .60; q = np.abs(x); s = q > lim; x[s] = np.sign(x[s]) * (lim + (.97 - lim) * np.tanh((q[s] - lim) / (.97 - lim))); m.mix = m.mix
    import wave
    with wave.open(sai, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
    print('SOM PRONTO', sai, 'média', round(rms(x), 1), 'eventos', len(m.eventos), 'pico', round(float(np.abs(x).max()), 2))
