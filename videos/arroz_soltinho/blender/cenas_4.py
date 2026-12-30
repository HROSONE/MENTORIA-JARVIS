"""b14 a b20: a panela, a conta, o ímã 1 e o que acontece com água de mais e de menos."""
from corte import *
from cenas_3 import F8, ILZ, arroz_na_xicara, rz_xic
TRES = dict(APONTA, middle=(-16, -7, -4), ring=(-15, -6, -5), polegar=.95, leque=9)
@E.cena('b14', dur(14))
def b14(cache):
    N = dur(14); s = cozinha(N); P = boca(0); panela('panela', tuple(P)); tp = tampa('tampa'); T = 3.3; A, B = V(-.152, -.10, 1.62), V(.152, -.10, 1.62); fina = panela('fina', A, 0, .088, .070); gros = panela('grossa', B)
    for f in range(N): t = f / 24; u = min(1, max(0, (t - T + .5) / .5)); tp.location = V(*P) + V(.0, 0, HP + .003 + .13 * (1 - u * u)); tp.rotation_euler = (0, .10 * (1 - u) + (.03 * math.sin((t - T) * 40) * math.exp(-(t - T) * 9) if t > T else 0), .4 * (1 - u)); tp.keyframe_insert('location', frame=f); tp.keyframe_insert('rotation_euler', frame=f)
    for nm, c in (('fina', A), ('grossa', B)):                                                  # calor em cores no fundo, 8 passos
        for k in range(8):
            o = K.disco(f'cal_{nm}{k}', .080, K.tela(f'tela_{nm}{k}', TX + f'calor_{nm}{k}.webp', 1.5), tuple(c + V(0, 0, -.0006 - .0001 * k)), (90, 0, 0), seg=72); a = 5.1 + .42 * k
            for f in range(N): t = f / 24; o.hide_render = t < a; o.keyframe_insert('hide_render', frame=f)
    luz_comida(P + [0, 0, .09], .8, -.02); brilha(E.preenche('baixo', (0, -.55, 1.05), (0, -.10, 1.62), 5, .5, (1, .95, .88))); m = P + [0, 0, .07]; c = (A + B) / 2; cam(N, [(0, 4.5, m + [-.26, -.46, .24], m + [.10, -.46, .17], m, m + [0, 0, .02], 42, m + [0, -.05, .02], 5), (4.5, 8.2, c + V(-.24, -.26, -.42), c + V(-.02, -.18, -.50), c, c, 36, c, 7), (8.2, 30, c + V(.02, -.20, -.44), c + V(-.13, -.12, -.30), c + V(-.02, 0, 0), A, 38, c, 6)])
def bancada_pronta(N):
    """tudo o que vai usar, enfileirado na ilha"""
    pc = pacote(tuple(F8(-.52, .10)), 10); arroz_na_xicara(F8(-.40, -.12), 'ax', 150); ag = AGUA()
    for k, x in enumerate((-.27, -.15)): xicara(f'xa{k}', tuple(F8(x, -.14)), 200 + 30 * k); tampo(f'ag{k}', N, F8(x, -.14), rz_xic, lambda t: .0705, ag, onda=lambda t: .00010)
    oleo(tuple(F8(-.03, -.08)), 200); cabeca('cab', tuple(F8(.09, -.12)), 40); d1, d2 = dente('d1', 1.3, True, 1), dente('d2', 1.25, True, 4); d1.location, d2.location = V(*F8(.075, -.185)) + V(0, 0, .0103), V(*F8(.115, -.18)) + V(0, 0, .010); d1.rotation_euler, d2.rotation_euler = (0, 0, .5), (0, 0, 2.2); saleiro(tuple(F8(.22, -.12)), 0); panela('panela', tuple(F8(.42, -.10)), 15); t_ = tampa('tampa', tuple(F8(.42, -.10) + [0, 0, HP + .003])); return pc
@E.cena('b15', dur(15))
def b15(cache):
    N = dur(15); s = cozinha(N); bancada_pronta(N); A = menino(CAD, 180); LM = L_MESA; T = 4.4; bate = [T + 2.0 + .42 * k for k in range(3)]
    def pm(A, t):
        senta(A, LM, t, frente=6, baixa=-2, cabeca=(0, 6 * math.sin(max(0, t - T) * 3), 0) if False else None) if False else senta(A, LM, t, frente=6, baixa=-2); pousa(A, LM, 'l', LM(.30, .13, MESA[2] + .012), LM.F * .9 - LM.E * .3)
        u = sv(t, T + 1.45, T + 1.95); al = max([0] + [math.exp(-((t - b) / .10) ** 2) for b in bate]); k = sum(sv(t, T + .25 + .34 * j, T + .40 + .34 * j) for j in range(3)); R_ = APONTA if k < 1.5 else dict(TRES, ring=APONTA['ring']) if k < 2.5 else TRES
        pa = LM(.26, -.20, 1.10); pb = LM(.145 + .035 * (1 - al), -.115, .985); p = pa * (1 - u) + pb * u; d = un((Z * .97 + LM.E * -.08) * (1 - u) + (-LM.F * .55 + LM.E * .80 + Z * .10) * u); n = un(LM.F * (1 - u) + (-Z * .5 - LM.F * .75) * u); A.braco('r', p, -LM.E * .8 - Z * .7 - LM.F * .1, d, n, pose=R_ if u < .4 else APONTA, ombro=2)
    A.gravar(0, N - 1, lambda t: pm(A, t)); rosto(A, [(0, .4), (T + 1.6, .4), (T + 2.1, .75)], [(0, .03), (99, .03)], (T + .9, T + 3.4), [(0, .1), (T + 2, .5)]); A.olhar(0, (.2, 1.0, 1.35)); veste(A, cache, 'b15')
    luz_comida(F8(0, -.10) + [0, 0, .06], 1.3, .0); luz_rosto((-.6, -.9, 1.7), (CAD[0], CAD[1], 1.1), 8, nome='r2'); h_ = LM(.10, 0, 1.12); cam(N, [(0, T, (-.62, -.58, 1.08), (.22, -.74, 1.20), (-.36, -.06, .96), (.10, -.06, .95), 36, lambda t: (-.40 + .13 * t, -.12, .97), 6), (T, 30, h_ + [.30, 1.12, .10], h_ + [.14, .98, .06], h_ + [0, 0, -.06], h_ + [0, 0, -.04], 40, h_ + [0, .08, 0], 4)])
@E.cena('b16', dur(16))
def b16(cache):
    N = dur(16); s = cozinha(N); L = [F8(-.22, -.14), F8(.02, -.12), F8(.21, -.12)]
    for k, (p, c) in enumerate(zip(L, ('cru', 'parbo', 'integral'))): q.torno(f'mp{k}', [(r, max(0, z - .002)) for r, z in reversed(FI.P_PILHA)], M_(f'mio_{c}', dict(cru=(214, 206, 186), parbo=(186, 146, 84), integral=(116, 78, 46))[c], .9), 48, tuple(p)); graos(f'pi{k}', fisica('monte_cru'), 'cru' if c != 'integral' else 'medio', c, desloca=p, R=giro(Z, 70 * k), semente=k)
    R, B = timer(tuple(F8(-.095, -.145)), 0, .95)
    for f in range(N): gira(B, 15 + 10 * sv(f / 24, 2.6, 4.4), f)
    pc = pacote(tuple(F8(.40, .02)), -14); luz_comida(L[1] + [0, 0, .03], 1.1, -.06); a, b, c = L; z = np.array([0, 0, .02]); cam(N, [(0, 2.7, a + [-.10, -.27, .12], a + [.06, -.26, .11], a + z + [-.015, 0, 0], a + z + [-.010, 0, 0], 46, a + z + [0, -.03, 0], 5), (2.7, 6.0, a + [.16, -.40, .15], b + [.05, -.36, .13], a + z + [.12, 0, .01], b + z + [.05, 0, 0], 42, lambda t: (a + [.12, 0, .03]) * (1 - sv(t, 2.9, 4.6)) + (b + [0, -.03, .02]) * sv(t, 2.9, 4.6), 5), (6.0, 30, c + [.02, -.52, .17], c + [.08, -.48, .15], c + z + [.07, .02, .045], c + z + [.10, .06, .066], 42, c + [.12, .08, .07], 6)])
@E.cena('b17', dur(17))
def b17(cache):
    N = dur(17); s = cozinha(N); vira_ima(s['imas'], 0, .55, N, .42); luz_gel(); P = boca(0); panela('panela', tuple(P)); Q = fisica('panela_pronta'); graos('ar', dict(c=Q['c'] - [0, 0, .042], u=Q['u'], L=Q['L'] * .68), 'cru', 'cru', desloca=P); miolo(P, FO.NIVEL - .062, (200, 192, 170)); T = 2.15; ch = chaleira('chaleira'); bico = np.array([.160, 0, .124]); ag = AGUA(); w_ = lambda t: giro(Z, -20) @ giro((0, 1, 0), 34 + 3 * math.sin(t * 9)); C_ = P + [-.050, .015, .205]
    segue(ch, lambda t: (C_ + [0, 0, .004 * math.sin(t * 7)] - w_(t) @ bico, w_(t)), N); nv = lambda t: .036 + .052 * sv(t, T - .4, T + 3.4); tampo('ag', N, P, lambda z: float(np.interp(z, [0, .012, .022, .1], [RP * .9, RP * .965, RP - .001, RP - .001])), nv, ag, onda=lambda t: .0018, foco=(-.005, 0)); fio('f', N, C_, (.24, -.08, -.10), lambda t: P[2] + nv(t), ag, .0085, -1, 99, 3); gotas('g', N, respinga(np.random.default_rng(2), T, T + 3, 110, P + [-.01, .0, .075], .8, .0015), ag, chao=P[2] + .04); luz_comida(P + [0, 0, .08], .8, -.05); i_ = np.array(ima_pos(0)); m = P + [0, 0, .08]
    cam(N, [(0, T, i_ + [-.10, -.50, .02], i_ + [0, -.27, .0], i_ + [.05, 0, 0], i_, 46, i_, 4), (T, 20, m + [.10, -.34, .22], m + [.04, -.30, .19], m + [-.01, 0, .02], m + [-.01, 0, .01], 42, m + [-.01, -.03, 0], 6)])
def cozido(t0, t1, e=2.45): return lambda t, z: (1 + (e - 1) * sv(t, t0, t1) * np.ones_like(z), 1 + .50 * sv(t, t0, t1), 1 + .30 * sv(t, t0, t1))
def palco_corte(N, y=-.10, z=BA + .115):
    """a meia panela em cima da ilha, na altura dos olhos, com uma boca acesa embaixo"""
    P = np.array([0., y, z]); panela('meia', tuple(P), corte=True); q.torno('sup', [(0, -.040), (.030, -.040), (.034, -.036), (.034, -.026), (.028, -.024), (0, -.024)], materiais()['ferro'], 64, tuple(P)); q.torno('sup2', [(.050, -.114), (.056, -.114), (.056, -.110), (.036, -.040), (.030, -.040)], materiais()['ferro'], 64, tuple(P)); return P
@E.cena('b18', dur(18))
def b18(cache):
    N = dur(18); s = cozinha(N); P = palco_corte(N); chama(P + [0, 0, -.022], N, lambda t: .62); a, b = 1.8, 7.0; inc = cozido(a, b, 2.6); topo_r = lambda t: FP + .0235 * float(inc(t, np.zeros(1))[0][0]); topo_a = lambda t: .072 - .004 * sv(t, a, 11)
    Cama('arz', N, P, inc, cor='papa', mexe=lambda c, t: np.stack([.0016 * np.sin(c[:, 2] * 190 + t * 3.1 + c[:, 0] * 60), 0 * c[:, 0], .0014 * np.sin(c[:, 0] * 150 + t * 2.3)], 1) * sv(t, .5, 2)); recheio(P, topo_r, N); agua_corte('ag', N, P, topo_a, ferve(.8), cristal('leite', 133, (248, 246, 236))); bolhas('bo', N, P, 90, topo_a, forca=lambda t: .8 - .5 * sv(t, 6, 9)); luz_comida(P + [0, 0, .05], 1.0, .0); E.preenche('den', tuple(P + [-.10, -.45, .12]), tuple(P + [0, 0, .03]), 3.2, .25, (1, .97, .92)); m = P + [0, 0, .045]; cam(N, [(0, 3.4, m + [-.20, -.42, .09], m + [-.03, -.30, .03], m, m, 42, m, 6), (3.4, 7.4, m + [-.045, -.125, .012], m + [.02, -.105, .008], m + [-.03, 0, -.004], m + [.01, 0, .002], 46, None, 6), (7.4, 30, m + [.05, -.24, .05], m + [.02, -.30, .06], m, m, 44, m, 6)])
@E.cena('b19', dur(19))
def b19(cache):
    N = dur(19); s = cozinha(N); P = F8(0, -.16); prato('pr', tuple(P), cor=(58, 108, 136), k=.82); g = np.random.default_rng(5); n = 26; T = 1.95; a = g.uniform(0, 6.28, n); d = .034 * np.sqrt(g.random(n)); rp, zp = np.array(FO.P_PRATO).T * .82; chao = lambda x, y: np.interp(np.hypot(x, y), rp, zp) + .0021 + .0009; c0 = np.stack([d * np.cos(a), d * np.sin(a), chao(d, 0)], 1); c0[0] = (.004, -.012, chao(.004, .012)); U = np.stack([np.cos(a * 2), np.sin(a * 2), 0 * a], 1); U[0] = (1, .2, 0); C_, Q_ = np.repeat(c0[None], N, 0), np.repeat(U[None], N, 0)
    for f in range(N):                                                                          # o grão duro salta, quica no prato e na tábua: TIC
        t = f / 24 - T
        if t > 0: h, x, v, t_ = 0, .0, 1.05, t; k = 0
        else: continue
        while t_ > 2 * v / 9.8 and v > .12: t_ -= 2 * v / 9.8; x += 2 * v / 9.8 * .16; v *= .50; k += 1
        if v > .12: h = v * t_ - 4.9 * t_ * t_; x += .16 * t_
        gx, gy = c0[0, 0] + x * .9, c0[0, 1] - x * .25; C_[f, 0] = (gx, gy, chao(gx, gy) + h); an = min(t, 1.1) * 21; Q_[f, 0] = (math.cos(an), .2, math.sin(an) * (1 if v > .12 else 0))
    graos('gr', dict(c=C_.astype(np.float32), u=Q_.astype(np.float32), L=np.full(n, .0040, np.float32)), 'cru', 'cru', desloca=P, parado=False); G = garfo(); alt = SO([(0, .10), (1.5, .034), (1.75, .045), (T, .0045), (T + .15, .012), (T + .8, .05), (9, .09)]); X = un((.75, .15, .75))
    for f in range(N): t = f / 24; segue_um(G, P + c0[0] + [.030 * X[0] * 1.2 - .001, .006, float(alt(t)) + .030], X, f)
    luz_comida(P + [0, 0, .02], .8, -.10); T2 = 3.7; Pc = palco_corte(N, .16, BA + .115); Cama('cq', N, Pc, lambda t, z: (1.45 + 0 * z, 1.12, 1.05), cor='cru', tipo='cru', corta=lambda c: c[:, 2] > .0118); Cama('cq2', N, Pc, lambda t, z: (1.45 + 0 * z, 1.12, 1.05), cor='tostado', tipo='cru', corta=lambda c: c[:, 2] <= .0118); recheio(Pc, lambda t: FP + .026, N, (214, 200, 170)); chama(Pc + [0, 0, -.022], N, lambda t: .62, nome='c2'); brilha(E.preenche('fc', tuple(Pc + [.3, -.6, .5]), tuple(Pc), 6, .3, (1, .94, .85))); m = P + [.02, 0, .02]; e = Pc + [0, 0, .022]; cam(N, [(0, T2, m + [-.04, -.17, .075], m + [.02, -.17, .065], m + [0, 0, -.01], m + [.03, 0, .02], 46, lambda t: P + C_[min(N - 1, int(t * 24)), 0], 5), (T2, 30, e + [-.10, -.24, .06], e + [.03, -.15, .012], e, e + [.01, 0, -.008], 44, e + [0, 0, 0], 6)])
@E.cena('b20', dur(20))
def b20(cache):
    N = dur(20); s = cozinha(N); T = 4.9; L = [(xicara('x1'), F8(-.16, -.14), 160), (copo('cp'), F8(0, -.15), 0), (caneca('cn'), F8(.16, -.14), 20)]
    for k, (o, p, g_) in enumerate(L):
        for f in range(N):
            t = f / 24; sai = sv(t, T + .18 * k, T + .75 + .18 * k) if k else 0; vai = sv(t, T + .4, T + 1.2) if k == 0 else 0; pulo = [0, 1.9, 2.7][k]; d = t - pulo if k else -1; o.location = V(*p) + V(.75 * sai * (1 if k == 2 else 1) + .155 * vai, .10 * sai * (k == 1), .030 * max(0, math.sin(math.pi * min(1, max(0, d / .28))))); o.rotation_euler = (0, 0, rad(g_) + (.5 * sai) - 1.2 * vai); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    luz_comida(F8(0, -.14) + [0, 0, .05], 1.0, -.05); m = F8(0, -.14) + [0, 0, .055]; cam(N, [(0, 4.7, m + [-.24, -.42, .10], m + [.16, -.42, .10], m + [-.06, 0, 0], m + [.05, 0, 0], 42, m, 6), (4.7, 30, m + [.02, -.48, .16], m + [0, -.30, .09], m, m, 42, m, 6)])
