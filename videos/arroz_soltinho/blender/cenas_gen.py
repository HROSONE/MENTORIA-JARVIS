"""prova das pessoas (não entra no filme)"""
from gente_casa import *
@E.cena('gen', 40)
def gen(cache):
    N = 40; s = cozinha(N); P = boca(0); panela('panela', tuple(P)); pu = colher_pau(); M = mae(L_FOGAO.pos, 180); poe_avental(M); L = L_FOGAO
    def colh(t): a = t * 2.2; c = P + [.035 * math.cos(a), .035 * math.sin(a), .030]; e = un([-.30, -.62, .95]); return c, e
    def pose(t):
        M.em_pe(t, L.pos, 180, frente=9, cabeca=(24, 0, 0)); c, e = colh(t); punho(M, L, 'r', c + e * .175, e, L.F * .3 - L.E * -.9 * -1, .009); punho(M, L, 'l', P + [-.123, 0, .080], L.F, -Z * .2 + L.E * -1, .006) if False else M.solto('l', abre=10, dobra=30, frente=12)
    M.gravar(0, N - 1, pose); MAE_.rosto(M, [(0, .3)], [(0, .1)], [(0, .02)], (1.0,))
    for f in range(N): c, e = colh(f / 24); segue_um(pu, c, e, f)
    A = menino(CAD, 180); LM = L_MESA; co = colher('colh', .0225, .0165)
    def pm(A, t):
        senta(A, LM, t, frente=8, baixa=-4); q_ = LM(.33, -.10, MESA[2] + .060); punho(A, LM, 'r', q_, Z, LM.F * .2 + LM.E * .9, .0045); pousa(A, LM, 'l', LM(.30, .13, MESA[2] + .012), LM.F * .9 - LM.E * .3)
    A.gravar(0, N - 1, lambda t: pm(A, t)); rosto(A, [(0, .3)], [(0, .05)], (.8,)); A.olhar(0, (.2, 1, 1.4)); veste(A, cache, 'gen')
    for f in range(N): q_ = LM(.33, -.10, MESA[2] + .060); segue_um(co, q_ + Z * .080, -Z, f, (0, 1, 0))
    luz_rosto((.9, .2, 1.8), (.1, 1, 1.4)); luz_rosto((-.6, -.9, 1.7), (CAD[0], CAD[1], 1.1), 7, nome='r2')
    V_ = [((1.25, .10, 1.55), (.12, 1.15, 1.12), 34), ((-.75, 1.25, 1.42), (.10, 1.2, 1.14), 42), ((-1.0, -.9, 1.25), (CAD[0], CAD[1], .95), 38), ((.15, .55, 1.45), (.05, 1.35, 1.05), 45)]
    for i, (p, a, l) in enumerate(V_): [E.cam(f, p, a, l, (V(*a) - V(*p)).length, 8) for f in (i * 10, i * 10 + 9)]
    E.corta(10, 20, 30)
