"""b02 a b06: a papa, os dois pratos, os ímãs, o relógio e a mãe."""
from base_a import *
ILZ = BA + .001                                                                                # tampo da ilha
def montinho(P, nome='mt', **k): prato(nome + '_pr', tuple(P)); q.torno(nome + '_m', [(r, max(0, z - .004)) for r, z in reversed(FI.P_MONTE)], m_creme((236, 228, 208), .6), 48, tuple(P)); return graos(nome, fisica('prato'), desloca=P, **k)
@E.cena('b02', dur(2))
def b02(cache):
    N = dur(2); s = cozinha(N, gel=False, mesa=False, cad=False); P = boca(0); panela('panela', tuple(P)); chaleira('chaleira', (*BOCAS[3], ZG), 205); superficie(P, buraco=(-.012, 0, .030, .012), parede=RP + .0012); co = colher_servir()
    h = SO([(0, -.004), (.35, .0), (1.5, .083), (4, .088)]); tr = lambda t: .0016 * math.sin(t * 46) * max(0, min(1, (t - .9) * 2)) * (t < 2.5); inc = SO([(0, 4), (1.5, 2), (1.95, -6), (2.35, -34), (2.6, -38), (3.0, -20), (4, -16)])
    T0, TQ = 2.18, .20; topo = lambda t: P + [-.004 + tr(t), 0, FO.NIVEL + .002 + float(h(t)) + tr(t + .1)]
    def mapa(p, t):
        th = rad(float(inc(min(t, T0)))); c = topo(min(t, T0)) + [0, 0, .010]; q_ = p * [.032, .024, .0165]; hh = max(0, float(h(t))); w = min(1, max(0, (t - .8) * 1.5)) * (t < T0); q_ = q_ + np.stack([.0032 * w * np.sin(t * 34 + p[:, 2] * 2), .0022 * w * np.cos(t * 29 + p[:, 2] * 2), .0016 * w * np.sin(t * 41 + p[:, 0] * 3)], 1)
        baixo = np.clip(-p[:, 2] - .15, 0, 1); q_[:, 2] -= baixo * (.010 * min(1, hh / .04)); rx = np.hypot(p[:, 0] + .55, p[:, 1]); fio = np.exp(-(rx / .20) ** 2) * baixo * (hh if hh < .050 else max(0, .050 - (hh - .050) * 5)); q_[:, 2] -= fio
        desl = max(0, min(1, (t - 1.55) / (T0 - 1.55))) ** 2 * .030; R_ = giro((0, 1, 0), math.degrees(th)); a = q_ @ R_.T + c + R_ @ np.array([-desl, 0, 0])
        if t <= T0: return a
        u = min(1, (t - T0) / TQ); zc = P[2] + FO.NIVEL + .004; k = max(0, t - T0 - TQ); am = .55 + .38 * math.exp(-k * 7) * math.cos(k * 30) * (k > 0) - (0 if k > 0 else 0); cai = c + R_ @ np.array([-desl, 0, 0]) + [-.010 * u, 0, -(c[2] - zc - .012) * u * u]; b = q_ @ R_.T * [1, 1, 1 + .35 * u * (k == 0)] + cai
        if k == 0: return b
        am = .62 + .30 * math.exp(-k * 6) * math.cos(k * 26); return p * [.036 * (1.5 - .45 * am), .028 * (1.5 - .45 * am), .0175 * am] + cai - [0, 0, .004]
    Bloco('torrao', mapa, N)
    for f in range(N): t = f / 24; a = rad(float(inc(t))); segue_um(co, topo(t) + [0, 0, .012 * max(0, t - T0 - .05) if t < T0 + .6 else .008], (math.cos(a), 0, -math.sin(a) + .30), f)
    vapor(N, tuple(P + [0, 0, FO.NIVEL]), k=.026, sig=.32, larg=.05); luz_comida(P + [0, 0, .09], .8, -.42); a = P + [0, 0, FO.NIVEL + .030]; b = P + [0, 0, FO.NIVEL + .074]; cam(N, [(0, 2.1, P + [.035, -.265, .245], P + [-.02, -.290, .250], a, b, 52, lambda t: topo(t) + [-.01, 0, 0], 4.5), (2.1, 9, P + [-.02, -.225, .185], P + [-.03, -.200, .165], P + [-.01, 0, .086], P + [-.012, 0, .078], 62, P + [-.012, -.02, .080], 5)])
@E.cena('b03', dur(3))
def b03(cache):
    N = dur(3); s = cozinha(N); A, B = np.array([-.17, -.16, ILZ]), np.array([.17, -.16, ILZ]); montinho(A); prato('pp', tuple(B)); superficie(B + [0, 0, .001], .0085, .078, 260, nome='pp_b', k=.8)
    def mp(p, t): w = math.exp(-t * 1.6) * math.sin(t * 24) * .0014; z = np.clip(p[:, 2], -.3, 1); return p * [.060, .056, 1] * [1, 1, 0] + np.stack([w * z, 0 * z, .008 + .030 * z], 1) + B
    Bloco('pp_m', mp, N, 520); I = s['imas']; C_ = [2.95 + .34 * k for k in range(5)]
    for k, o in enumerate(I):                                                                  # os ímãs chegam voando e grudam: PLEC
        b = o.location.copy(); t0 = C_[k]
        for f in range(N): t = f / 24; u = min(1, max(0, (t - t0) / .16)); d = t - t0 - .16; o.location = b + V((1 - u) * (.10 - .05 * k), -(1 - u) * .55 - (.006 * abs(math.sin(d * 34)) * math.exp(-d * 14) if d > 0 else 0), (1 - u) * .16) + (V(0, 0, 0) if t > t0 else V(0, -6, 0)); o.rotation_euler = (0, (1 - u) * 1.4 + (.22 * math.exp(-d * 8) * math.sin(d * 30) if d > 0 else 0), 0); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    vapor(N, tuple(A + [0, 0, .045]), k=.020, sig=.28, larg=.03); luz_comida((A + B) / 2 + [0, 0, .03], 1.2, -.12); brilha(E.preenche('arroz_bom', tuple(A + [.16, -.42, .40]), tuple(A + [0, 0, .02]), 2.7, .08, (1, .95, .86))); luz_gel(); m = (A + B) / 2 + [0, 0, .02]; g_ = np.array([GEL[0] + .03, YIMA, ZIMA]); cam(N, [(0, 2.75, m + [.12, -.52, .26], m + [-.02, -.62, .33], m, m + [0, 0, .01], 38, m + [0, -.03, .01], 6), (2.75, 4.15, g_ + [-.42, -.72, .05], g_ + [-.26, -.66, .03], g_ + [-.06, 0, 0], g_ + [-.02, 0, 0], 44, g_, 5), (4.15, 5.55, g_ + [.40, -.30, -.10], g_ + [.32, -.34, -.05], g_ + [.10, 0, 0], g_ + [.08, 0, 0], 40, g_ + [.13, 0, 0], 4), (5.55, 9, g_ + [.02, -.50, .02], g_ + [-.04, -.92, .06], g_, g_, 42, g_, 5)])
@E.cena('b04', dur(4))
def b04(cache):
    N = dur(4); s = cozinha(N); I = s['imas']; [treme(I[k], .5 + .55 * k, 3.4 + .3 * k, N, 1.0, k * 2) for k in range(4)]; g_ = np.array([GEL[0] + .03, YIMA, ZIMA]); p5 = np.array(ima_pos(4)); luz_gel()
    cam(N, [(0, 1.8, g_ + [-.36, -.52, .02], g_ + [-.22, -.52, .02], g_ + [-.10, 0, 0], g_ + [-.06, 0, 0], 40, g_, 5), (1.8, 3.3, g_ + [.30, -.42, .14], g_ + [.22, -.40, .10], g_ + [-.04, 0, 0], g_ + [-.02, 0, 0], 42, g_ + [-.02, 0, 0], 4), (3.3, 5.6, g_ + [-.30, -.30, .10], g_ + [-.12, -.34, .06], g_ + [-.10, 0, .01], g_ + [.05, 0, 0], 46, g_ + [-.05, 0, 0], 4), (5.6, 7.9, p5 + [-.06, -.44, -.01], p5 + [-.02, -.30, 0], p5, p5, 50, p5, 4), (7.9, 20, p5 + [.13, -.15, -.07], p5 + [.05, -.155, -.02], p5, p5, 48, p5, 4)])
@E.cena('b05', dur(5))
def b05(cache):
    N = dur(5); s = cozinha(N); A = menino(CAD, 180); LM = L_MESA; colher_na_mao(A, LM, N); rosto(A, [(0, .35), (6.0, .35), (7.0, .5)], [(0, .03), (6.4, .06)], (6.3, 8.9)); A.olhar(0, (REL[0], REL[1], REL[2])); veste(A, cache, 'b05'); R = s['relogio']
    for f in range(N): hora_em(R, 11, 20, f / 24 + 40, f)
    M = mae(L_ILHA.pos, 0); poe_avental(M); L = L_ILHA
    def pm(t):
        M.em_pe(t, L.pos, 0, frente=4, cabeca=(16, 0, 0)); u = sv(t, 3.1, 3.75); w_ = sv(t, 3.6, 4.25); pux = .5 - .5 * math.cos(max(0, t - 4.4) * 9) if 4.4 < t < 5.8 else 0
        wg = sv(t, 3.85, 4.3)                                                                  # contorna o quadril com os dedos para trás e a palma no corpo; só vira para dentro quando já está nas costas
        for l, sg in LADOS: pousa(M, L, l, L(.150 - .15 * u - .150 * w_, sg * (.10 + .125 * u - .165 * w_ + .035 * pux), 1.02 + .02 * w_), ((-Z * .25 - L.E * sg * .6 - L.F * .5) * (1 - u) + (-Z * .55 - L.F * .8) * u) * (1 - wg) + (-L.E * sg * .9 + Z * .1) * wg, pa=((-L.E * sg * .8 - L.F * .3) * (1 - u) - L.E * sg * u) * (1 - wg) + L.F * wg, pose='solta', cot=L.E * sg - Z * .35 - L.F * .7)
    M.gravar(0, N - 1, pm); MAE_.rosto(M, [(0, .6)], [(0, .2)], [(0, .03)], (3.9,)); luz_rosto((-.6, -.9, 1.7), (CAD[0], CAD[1], 1.1), 8, nome='r2'); luz_rosto((.5, -1.0, 1.9), (0, .3, 1.35), 9); r = np.array(REL); h_ = LM(.05, 0, 1.17)
    cam(N, [(0, 3.1, r + [-.20, -.95, -.12], r + [-.05, -.62, -.03], r + [.04, 0, 0], r, 45, r, 5), (3.1, 5.9, (.42, -1.55, 1.42), (.22, -1.42, 1.40), (.05, .42, 1.20), (.05, .42, 1.22), 40, (.05, .40, 1.3), 5), (5.9, 8.9, h_ + [.42, 1.34, .08], h_ + [.26, 1.18, .05], h_ + [-.03, .10, -.22], h_ + [-.02, .07, -.19], 40, h_ + [0, .10, 0], 4), (8.9, 20, h_ + [-.36, .78, -.06], h_ + [-.24, .66, -.02], h_ + [0, .08, -.10], h_ + [0, .06, -.05], 44, h_ + [0, .10, 0], 4)])
@E.cena('b06', dur(6))
def b06(cache):
    N = dur(6); s = cozinha(N); M = mae(L_ILHA.pos, 0); poe_avental(M); L = L_ILHA; bat = 1.05
    def pm(t):
        M.em_pe(t, L.pos, 0, frente=3, cabeca=(8, 0, 0)); d = float(curva(t, [(0, .15), (.55, .20), (bat, .0125), (bat + .14, .045), (bat + .5, .060), (2.4, .10), (9, .12)]))
        for l, sg in LADOS: pousa(M, L, l, L(.27, sg * d, 1.20), L.F * .55 + Z * .75, pa=-L.E * sg, pose='mesa', cot=L.E * sg * .9 - Z * .7)
    M.gravar(0, N - 1, pm); MAE_.rosto(M, [(0, .5), (bat, .8)], [(0, .25)], [(0, .05), (bat, .16), (2, .05)], (2.4,)); luz_rosto((.5, -1.0, 1.9), (0, .3, 1.35), 9); top = E.preenche('bancada', (0, -.15, 2.05), (0, -.12, .9), 1, .5, (1, .90, .74)); brilha(top)
    for f in range(N): t = f / 24; top.data.energy = 22 * sv(t, bat, bat + .10) + .1; top.data.keyframe_insert('energy', frame=f)
    cam(N, [(0, 2.9, (-.55, -1.35, 1.36), (-.10, -1.12, 1.33), (.02, .4, 1.28), (.02, .4, 1.28), 38, (.02, .2, 1.25), 5), (2.9, 9, (-.30, -.62, 1.86), (0, -.36, 1.80), (0, -.10, .92), (0, -.12, .92), 30, (0, -.1, .92), 7)])
