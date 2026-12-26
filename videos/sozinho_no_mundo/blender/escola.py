"""A ESCOLA: pátio (x -15..15, y 0..26), portão em (0, 0) com 4 m, prédio de dois andares no fundo (y 27..39, telhado plano em z = 7.2) e o bairro em volta, para a frente (y < 0).
ESC = escola(hora) -> dict(s, M, folhas=[esquerda, direita] do portão (empties: rotation_euler.z abre), bola)"""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, cidade3d as C
D = bpy.data; T = C.T; TETO = 7.2; AND = 3.4; XP, YP, YB, YF = 15., 26., 27.4, 39.4        # pátio, fachada do prédio, fundo
LUZ = dict(dia=(3.4, 'kloofendal_48d_partly_cloudy_puresky', 8.0, (1, .94, .84), (.40, .52, -.75), (.62, .72, .82), .05), tarde=(2.6, 'kloofendal_48d_partly_cloudy_puresky', 8.0, (1, .74, .46), (.80, .34, -.48), (.80, .64, .48), .25), noite=(.85, 'vialactea', 1.3, (.50, .68, 1), (.45, .50, -.74), (.016, .028, .052), .75), chuva=(2.4, 'temporal', 0, (1, 1, 1), (0, .3, -.9), (.46, .52, .58), .25), luacheia=(.62, 'vialactea', 2.6, (.62, .76, 1), (-.45, .55, -.70), (.030, .044, .072), .7), tempestade=(.13, 'temporal', .25, (.60, .74, 1), (-.45, .55, -.70), (.030, .040, .056), .9), estrelas=(1.0, 'vialactea', .55, (.55, .70, 1), (-.45, .55, -.70), (.018, .028, .050), 1.1), manha=(2.4, 'kloofendal_48d_partly_cloudy_puresky', 5.5, (1, .84, .66), (-.70, .40, -.58), (.66, .68, .72), .15))
def bairro(M, semente=5, perto=True, raio=1.0):
    """o que se vê por cima do muro e do telhado: fileiras viradas para a escola, baixas perto e altas longe"""
    R = random.Random(semente); X = C.Malha(); fila = [(-22, 95, (1, 2, 2), 12), (-52, 120, (1, 2, 3, 3), 13), (-92, 150, (2, 4, 5, 7), 14), (-145, 190, (5, 8, 10, 13), 15), (-215, 240, (9, 13, 17, 20), 16)] if perto else [(-22, 60, (1, 2, 2), 12), (-52, 70, (2, 3, 4), 13), (-92, 90, (5, 7, 9), 14)]; k = 0
    for y0, w, an, prof in fila:
        x = -w * raio
        while x < w * raio: v = R.choice((3, 4, 5)); F = C.Malha(); L = C.predio(F, 0, 0, 1, R.randrange(9), v, prof, R.choice(an), 300 + k, placa=k % 11, lojas=y0 > -30); g = math.radians(90); m = np.array(Matrix.Translation((x + L, y0 + R.uniform(-2, 2) * (y0 < -30), 0)) @ Matrix.Rotation(g, 4, 'Z')); X.junta(F, m); x += L + R.choice((0, 0, .8, 5)); k += 1
    for sx in (-1, 1):                                                              # dos lados e atrás
        y = -8
        while y < 70: L = C.predio(X, sx * (XP + 6), y, -sx, R.randrange(9), R.choice((3, 4)), 11, R.choice((1, 2, 2)), 900 + k, lojas=False); y += L + 1.5; k += 1
    for y0 in (52, 86):                                                              # atrás da escola
        x = -60
        while x < 60: v = R.choice((3, 4)); F = C.Malha(); L = C.predio(F, 0, 0, -1, R.randrange(9), v, 12, R.choice((1, 2, 3)), 1200 + k, lojas=False); X.junta(F, np.array(Matrix.Translation((x + L, y0, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Z'))); x += L + R.choice((0, .8, 4)); k += 1
    X.cria('bairro', M); return k
def janelao(P, w, h, jan, cort):
    """janela basculante de escola: caixilho azul com grade miúda"""
    F = C.vao(P, w, h, jan, 'az', cort, fundo=.18); a, b, c, d = jan
    for z in np.linspace(c, d, 5)[1:-1]: F.caixa('az', ((a + b) / 2, .14, z), (b - a, .03, .035), ('y1',))
    return F
def folha_portao(M, e):
    """uma folha do portão (e = -1 esquerda, 1 direita): chapa embaixo, grade em cima; dobradiça na origem"""
    r = q.vazio('folha', (e * 2.0, 0, 0)); F = C.Malha(); c = -e * .985; F.caixa('pt', (c, 0, .62), (1.93, .022, 1.02)); [F.caixa('pt', (c, 0, z), (1.95, .055, .055)) for z in (.10, 1.14, 2.36)]; [F.caixa('pt', (-e * x, 0, 1.23), (.055, .055, 2.32)) for x in (.02, 1.95)]
    for x in np.arange(.14, 1.9, .125): F.caixa('pt', (-e * x, 0, 1.75), (.020, .020, 1.18), ('z0', 'z1'))
    F.caixa('pt', (-e * 1.86, .05, 1.14), (.20, .05, .05)); O = F.cria('portao', M)
    for o in O: o.parent = r
    return r
def sala_aberta(M, H, w, m_, x, y1, v):
    """vão com a porta aberta para dentro e a sala de aula de verdade atrás: carteiras, lousa e janelões claros no fundo"""
    F = C.Malha(); a, b, d, P = w / 2 - .5, w / 2 + .5, 2.15, 'p_creme'; f = lambda s0, s1, z0, z1, y=0, m=P: F.folha(m, (s0, y, z0), (s1, y, z0), (s1, y, z1), (s0, y, z1), [(s0, z0), (s1, z0), (s1, z1), (s0, z1)])
    f(0, a, 0, AND); f(b, w, 0, AND); f(a, b, d, AND); [F.caixa('az', c, t) for c, t in (((a + .03, .07, d / 2), (.06, .16, d)), ((b - .03, .07, d / 2), (.06, .16, d)), ((w / 2, .07, d - .03), (1.0, .16, .06)))]; F.caixa('pf', (a + .10, .60, 1.07), (.045, .92, 2.10))
    x0, x1, yb = -.9, w + .9, 6.2; F.folha('piso', (x0, .02, .012), (x1, .02, .012), (x1, yb, .012), (x0, yb, .012)); F.folha('p_branco', (x0, .15, AND - .2), (x0, yb, AND - .2), (x1, yb, AND - .2), (x1, .15, AND - .2))
    for xx in (x0, x1): F.folha(P, (xx, .1, 0), (xx, yb, 0), (xx, yb, AND), (xx, .1, AND)); F.caixa('barra', (xx, yb / 2, .5), (.02, yb, 1.0))
    F.folha(P, (x0, yb, 0), (x1, yb, 0), (x1, yb, 1.1), (x0, yb, 1.1)); F.folha(P, (x0, yb, 2.7), (x1, yb, 2.7), (x1, yb, AND), (x0, yb, AND)); F.folha('luz_sala', (x0, yb + .1, 1.1), (x1, yb + .1, 1.1), (x1, yb + .1, 2.7), (x0, yb + .1, 2.7)); [F.caixa('az', (x0 + i * (x1 - x0) / 5, yb, 1.9), (.06, .06, 1.6)) for i in range(6)]; F.caixa('az', ((x0 + x1) / 2, yb, 1.95), (x1 - x0, .06, .05))
    for i in range(3):
        for j in range(3):
            cx, cy = .55 + i * 1.25, 1.75 + j * 1.35; F.caixa('madeira', (cx, cy, .70), (.60, .42, .03)); F.caixa('madeira', (cx, cy + .52, .42), (.38, .36, .025)); F.caixa('madeira', (cx, cy + .70, .68), (.38, .02, .20)); [F.caixa('ant', (cx + dx, cy + dy, h / 2), (.025, .025, h)) for dx, dy, h in ((-.27, -.18, .69), (.27, -.18, .69), (-.27, .18, .69), (.27, .18, .69), (-.17, .36, .42), (.17, .36, .42), (-.17, .70, .60), (.17, .70, .60))]
    M['luz_sala'] = q.emissor('luz_sala', (214, 230, 255), 2.2); H.junta(F, m_); K.luz(f'sala_{v}', 'area', (x + w / 2, y1 + 5.9, 1.9), 70, (.92, .96, 1), (x + w / 2, y1, .4), 2.4, 1.4, reflete=False)
def escola(hora='dia', perto=True, cubinho=.35, raio=1.0, arvores=True, mato=0, telhado=False, salas=()):
    f = LUZ[hora]; s = K.novo(cubinho, neblina=.0016 if hora not in ('noite', 'estrelas', 'luacheia', 'tempestade') else .0010, cor_neblina=f[5], ceu=f[1], forca=f[0], sol=f[2], sol_cor=f[3], sol_dir=f[4]); M = C.materiais(); C.carrega_rua(); R = random.Random(8); G = C.Malha()
    M.update(az=K.cor('esq_azul', (40, 88, 150), .5), pt=K.cor('ferro_portao', (52, 100, 150), .48), barra=q.mat('barra_e', (52, 104, 160), .6), mural=K.foto('mural', T + 'e_mural.png', .8, .3), letr=K.foto('letreiro', T + 'e_letreiro.png', .6, .3), plc=K.foto('placa_e', T + 'e_placa.png', .6, .3), amar=K.foto('amarelinha', T + 'e_amarelinha.png', .85, .2), piso=K.tx('painted_concrete_02', 3.0, rug=.85), qv=q.mat('quadra_v', rug=.75, tex=C.tinge('painted_concrete_02', (64, 118, 96), 'quadra_v'), escala=3.0), ql=K.cor('linha_q', (222, 220, 206), .7), qa=K.cor('linha_qa', (222, 178, 62), .7), pf=K.cor('porta_e', (92, 134, 172), .55), int_=K.cor('interior_e', (30, 34, 38), .9), madeira=K.tx('stained_pine', 1.0, rug=.7), tj=K.tx('red_brick', 1.2, rug=.9), terra2=q.mat('terra_c', rug=.95, tex=C.tinge('brown_mud_leaves_01', (88, 60, 42), 'terra_c'), escala=1.6))
    # chão: rua, calçada, pátio, quadra
    G.folha('asf', (-120, -14, -.02), (120, -14, -.02), (120, -3.2, -.02), (-120, -3.2, -.02)); G.caixa('calc', (0, -1.7, -.07), (240, 3.0, .15), ('z0',)); G.caixa('calc2', (0, -16.5, -.05), (240, 5, .14), ('z0',)); G.folha('laje', (-240, -14, -.10), (240, -14, -.10), (240, 160, -.10), (-240, 160, -.10)); G.folha('laje', (-240, -260, -.06), (240, -260, -.06), (240, -19, -.06), (-240, -19, -.06)); [G.caixa('fxa', (x, -8.6, -.012), (240, .10, .01)) for x in (0,)]
    G.folha('piso', (-XP, 0, 0), (XP, 0, 0), (XP, YB, 0), (-XP, YB, 0)); qx, qy, a, b = -5.2, 13.6, 7.6, 9.6; G.folha('qv', (qx - a, qy - b, .004), (qx + a, qy - b, .004), (qx + a, qy + b, .004), (qx - a, qy + b, .004)); ln = lambda m, c, t: G.caixa(m, (c[0], c[1], .006), (t[0], t[1], .006), ('z0',))
    for sx in (-1, 1): ln('ql', (qx + sx * (a - .5), qy), (.08, 2 * b - 1)); ln('ql', (qx, qy + sx * (b - .5)), (2 * a - 1, .08))
    ln('ql', (qx, qy), (2 * a - 1, .08)); [ln('qa', (qx + sx * 2.4, qy + sy * (b - 2.4)), (.08, 3.8)) for sx in (-1, 1) for sy in (-1, 1)]; [ln('qa', (qx, qy + sy * (b - 4.3)), (4.8, .08)) for sy in (-1, 1)]
    for r_, k0 in ((1.8, 0),):
        for k in range(48): t0, t1 = 2 * math.pi * k / 48, 2 * math.pi * (k + 1) / 48; G.folha('ql', *[(qx + rr * math.cos(t), qy + rr * math.sin(t), .0095) for rr, t in ((r_ - .04, t0), (r_ + .04, t0), (r_ + .04, t1), (r_ - .04, t1))])
    G.folha('amar', (4.2, 3.4, .005), (5.2, 3.4, .005), (5.2, 6.6, .005), (4.2, 6.6, .005), [(0, 0), (1, 0), (1, 1), (0, 1)])
    # muros com mural por dentro
    for x0, x1 in ((-XP, -2.15), (2.15, XP)): G.caixa('p_creme', ((x0 + x1) / 2, -.1, 1.35), (x1 - x0, .2, 2.7)); G.caixa('laje', ((x0 + x1) / 2, -.1, 2.73), (x1 - x0, .28, .07)); G.folha('barra', (x0, -.203, 0), (x1, -.203, 0), (x1, -.203, 1.0), (x0, -.203, 1.0))
    G.folha('mural', (-2.4, .004, .12), (-14.4, .004, .12), (-14.4, .004, 2.52), (-2.4, .004, 2.52), [(0, 0), (1, 0), (1, 1), (0, 1)]); G.folha('mural', (14.6, .004, .12), (2.6, .004, .12), (2.6, .004, 2.52), (14.6, .004, 2.52), [(0, 0), (1, 0), (1, 1), (0, 1)]); G.folha('plc', (2.7, -.206, 1.30), (4.3, -.206, 1.30), (4.3, -.206, 1.98), (2.7, -.206, 1.98), [(0, 0), (1, 0), (1, 1), (0, 1)])
    for sx in (-1, 1): G.caixa('p_creme', (sx * (XP + .1), YF / 2, 1.35), (.2, YF, 2.7)); G.caixa('laje', (sx * (XP + .1), YF / 2, 2.73), (.28, YF, .07)); G.folha('barra', *[(sx * (XP - .003), y, z) for y, z in ((0, 0), (YB, 0), (YB, 1.0), (0, 1.0))][::-sx]); G.caixa('p_creme', (sx * 2.12, -.1, 1.4), (.30, .34, 2.8)); G.caixa('laje', (sx * 2.12, -.1, 2.84), (.40, .44, .08))
    # prédio: térreo com corredor aberto e pilares, em cima salas com janelas
    nv = 9; w = 2 * XP / nv; jan = (.45, w - .45, 1.15, 2.65); y1 = YB + 2.6; H = C.Malha()
    for v in range(nv):
        x = -XP + v * w; c = R.choice((0, 0, 1, 2, 3)); H.junta(janelao('p_creme', w, AND, jan, c), C.desl(x, YB, AND + .35)); G.caixa('barra', (x, YB + .15, AND / 2 + .1), (.30, .30, AND + .2)); m_ = C.desl(x, y1, 0)
        if v in salas: sala_aberta(M, H, w, m_, x, y1, v)
        elif v in (1, 3, 6, 8): F = C.vao('p_creme', w, AND, (w / 2 - .5, w / 2 + .5, .0, 2.15), 'az', 0, fundo=.10); F.caixa('pf', (w / 2, .06, 1.07), (.96, .05, 2.12)); H.junta(F, m_)
        elif v == 4: F = C.Malha(); F.folha('int_', (0, 1.5, 0), (w, 1.5, 0), (w, 1.5, AND), (0, 1.5, AND)); [F.folha('p_creme', (x_, 0, 0), (x_, 1.5, 0), (x_, 1.5, AND), (x_, 0, AND)) for x_ in (0.01, w - .01)]; H.junta(F, m_)
        else: H.junta(janelao('p_creme', w, AND, jan, c), m_)
        if v != 4: G.folha('barra', (x, y1 - .004, 0), (x + (w / 2 - .5 if v in (1, 3, 6, 8) else w), y1 - .004, 0), (x + (w / 2 - .5 if v in (1, 3, 6, 8) else w), y1 - .004, 1.0), (x, y1 - .004, 1.0)); v in (1, 3, 6, 8) and G.folha('barra', (x + w / 2 + .5, y1 - .004, 0), (x + w, y1 - .004, 0), (x + w, y1 - .004, 1.0), (x + w / 2 + .5, y1 - .004, 1.0))
    G.junta(H, np.eye(4)); G.caixa('barra', (XP, YB + .15, AND / 2 + .1), (.30, .30, AND + .2)); G.caixa('p_branco', (0, YB + 1.2, AND + .17), (2 * XP + .2, 3.0, .36)); G.folha('piso', (-XP, YB, .02), (XP, YB, .02), (XP, y1, .02), (-XP, y1, .02)); G.caixa('piso', (0, YB + .02, .0), (2 * XP, .06, .06))
    for sx in (-1, 1): G.folha('p_creme', *[(sx * XP, y, z) for y, z in ((YB, 0), (YF, 0), (YF, TETO), (YB, TETO))][::sx])
    G.folha('p_creme', (XP, YF, 0), (-XP, YF, 0), (-XP, YF, TETO), (XP, YF, TETO)); G.folha('letr', (-4.6, YB - .012, AND + .37 - .0), (4.6, YB - .012, AND + .37), (4.6, YB - .012, AND + 1.46), (-4.6, YB - .012, AND + 1.46), [(0, 0), (1, 0), (1, 1), (0, 1)])
    # telhado plano: piso, mureta de 1 m, casinha da escada, caixa-d'água na torre
    G.folha('laje', (-XP, YB, TETO + .02), (XP, YB, TETO + .02), (XP, YF, TETO + .02), (-XP, YF, TETO + .02)); mu = .85
    for c, t in (((0, YB + .09, TETO + mu / 2), (2 * XP, .18, mu)), ((0, YF - .09, TETO + mu / 2), (2 * XP, .18, mu)), *(((sx * (XP - .09), (YB + YF) / 2, TETO + mu / 2), (.18, YF - YB, mu)) for sx in (-1, 1))): G.caixa('p_creme', c, t, ('z0',)); G.caixa('laje', (c[0], c[1], TETO + mu + .03), (t[0] + .08, t[1] + .08, .07))
    cx, cy = 9.0, 36.4; G.caixa('p_creme', (cx, cy, TETO + 1.35), (3.4, 4.2, 2.7)); G.caixa('laje', (cx, cy, TETO + 2.74), (3.9, 4.7, .12)); G.caixa('pf', (cx - 1.71, cy - .4, TETO + 1.08), (.05, .95, 2.12)); G.caixa('laje', (cx - 1.9, cy - .4, TETO + .06), (.4, 1.1, .10))
    [G.caixa('p_concreto', (-9 + a, 35.8 + b, TETO + 1.1), (.24, .24, 2.2)) for a in (-1.2, 1.2) for b in (-1.2, 1.2)]; G.caixa('laje', (-9, 35.8, TETO + 2.26), (3.2, 3.2, .16)); q.torno('caixa_d', [(0, 0), (1.02, 0), (1.12, .10), (1.28, 1.35), (1.34, 1.40), (1.34, 1.50), (.4, 1.72), (0, 1.74)], M['cx'], 40, (-9, 35.8, TETO + 2.34))
    G.caixa('ant', (4.6, 37.6, TETO + 1.4), (.04, .04, 2.8)); [G.caixa('ant', (4.6, 37.6, TETO + 2.75 - .13 * i), (.8 - .09 * i, .016, .016)) for i in range(5)]
    # canteiro de tijolo na direita, bancos, cesta de basquete
    bx, by = 10.4, 13.0
    for c, t in (((bx - 2.1, by, .19), (.14, 8.2, .38)), ((bx + 2.1, by, .19), (.14, 8.2, .38)), ((bx, by - 4.03, .19), (4.34, .14, .38)), ((bx, by + 4.03, .19), (4.34, .14, .38))): G.caixa('tj', c, t, ('z0',))
    nx, ny = 60, 116; X = np.linspace(bx - 2.03, bx + 2.03, nx); Y = np.linspace(by - 3.96, by + 3.96, ny); rr = np.random.default_rng(3); g = .30 + .045 * np.cos((X[:, None] - bx) * 2 * np.pi / .68) + rr.normal(0, .007, (nx, ny)); P = np.stack([*np.meshgrid(X, Y, indexing='ij'), g], -1); G.põe('terra2', np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]], 2).reshape(-1, 4, 3), np.stack([P[:-1, :-1, :2], P[1:, :-1, :2], P[1:, 1:, :2], P[:-1, 1:, :2]], 2).reshape(-1, 4, 2))
    for x, y in ((3.2, 25.2), (-2.8, 25.2), (6.6, 21.5)): [G.caixa('madeira', (x, y + o, .46), (1.9, .11, .035)) for o in (-.13, 0, .13)]; [G.caixa('p_concreto', (x + e * .7, y, .22), (.12, .36, .44)) for e in (-1, 1)]
    for sy in (-1, 1): y = qy + sy * (b + .35); G.caixa('ant', (qx, y, 1.75), (.14, .14, 3.5)); G.caixa('ant', (qx, y - sy * .55, 3.35), (.09, 1.1, .09)); G.caixa('p_branco', (qx, y - sy * 1.12, 3.45), (1.8, .04, 1.05)); [G.caixa('pf', (qx + dx, y - sy * 1.145, 3.28 + dz), t) for dx, dz, t in ((0, .24, (.62, .012, .05)), (0, -.20, (.62, .012, .05)), (-.29, .02, (.05, .012, .46)), (.29, .02, (.05, .012, .46)))]; q.tubo('aro', [(qx + .225 * math.cos(t), y - sy * (1.14 + .235) + .225 * math.sin(t), 3.05) for t in np.linspace(0, 2 * math.pi, 25)[:-1]], .011, K.cor('aro_c', (206, 84, 40), .4), ciclico=True); [q.tubo('rede', [(qx + rr_ * math.cos(t + s_ * h_ * 1.4), y - sy * 1.375 + rr_ * math.sin(t + s_ * h_ * 1.4), 3.05 - h_) for rr_, h_ in ((.222, 0), (.18, .13), (.145, .27), (.135, .40))], .0035, M['ql']) for t in np.linspace(0, 2 * math.pi, 13)[:-1] for s_ in (-1, 1)]
    G.cria('esc', M); k = bairro(M, perto=perto, raio=raio)
    if arvores:
        for x, y, e, n in ((11.6, 22.6, .95, 'arvore'), (-12.6, 3.0, .7, 'arvore'), (-24, -1.6, .9, 'arvore_longe'), (-11, -1.7, .8, 'arvore_longe'), (9, -1.7, .85, 'arvore_longe'), (24, -1.7, .9, 'arvore_longe')): C.copia(n, (x, y, .02), R.uniform(0, 360), e)
        for x in (-34, -16, 3, 18, 36): C.copia('arvore_longe', (x + R.uniform(-2, 2), -15.4, .02), R.uniform(0, 360), R.uniform(.7, .95))
    for x, k_ in ((-13, 'hatchback'), (-6.8, 'sedan'), (7.5, 'compact'), (14.2, 'minivan')): C.carro(k_, R.choice(C.COR[k_]), x, -4.35, 90)
    r = np.random.default_rng(6); n = 2600; F = C.Malha(); P = np.stack([r.uniform(-XP, XP, n), r.uniform(0, YB, n), np.full(n, .012)], 1); d = np.minimum(XP - np.abs(P[:, 0]), P[:, 1]); P = P[r.random(n) < np.exp(-d * .5) + .06]; n = len(P); g = r.uniform(0, 2 * np.pi, n); t = r.uniform(.02, .045, n); u = np.stack([np.cos(g), np.sin(g), 0 * g], 1) * t[:, None]; v_ = np.stack([-np.sin(g), np.cos(g), r.uniform(0, .5, n)], 1) * t[:, None] * .6; Q = np.stack([P - u - v_, P + u - v_, P + u + v_, P - u + v_], 1); c = r.random(n) < .6; F.põe('folhas', Q[c], np.zeros((c.sum(), 4, 2))); F.põe('folhas2', Q[~c], np.zeros(((~c).sum(), 4, 2)))
    if mato: M['mato1'] = K.cor('mato1', (92, 122, 44), .75); M['mato2'] = K.cor('mato2', (146, 142, 70), .8); P = np.stack([r.uniform(-XP, XP, 1400), r.uniform(.05, YB, 1400), np.full(1400, .004)], 1); d = np.minimum(XP - np.abs(P[:, 0]), P[:, 1]); C.capim(F, P[r.random(1400) < np.exp(-d * 2.2) * mato + .02], r, (.06, .26))
    F.cria('chao_e', M); fl = [folha_portao(M, e) for e in (-1, 1)]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=.11, location=(1.35, 5.2, .114)); bola = bpy.context.object; bola.data.materials.append(K.foto('bola', T + 'e_bola.png', .45, .4)); bpy.ops.object.shade_smooth(); bola.name = 'bola'; bola.rotation_euler = (.5, .9, .3)
    E.AJUSTE.append(1); s['expo'] = f[6]; return dict(s=s, M=M, folhas=fl, bola=bola)
def abre(ESC, chaves_, N):
    """abre o portão: chaves_ = [(t, graus esquerda, graus direita)], positivo = para dentro do pátio"""
    from bichos import chave
    for i, e in ((0, 1), (1, -1)):
        o = ESC['folhas'][i]
        for f in range(N): o.rotation_euler = (0, 0, math.radians(e * chave([(k[0], k[1 + i]) for k in chaves_], f / 24))); o.keyframe_insert('rotation_euler', frame=f)
