"""A BIBLIOTECA da escola: x -4,6..4,6, y -3,6..3,6, pé-direito 3,2. Três janelões em y = 3,6 (o sol entra por eles), estantes na parede x-, estante solta em x = -1,9 (o colchonete mora entre as duas),
mapa no chão em MP, lousa e porta na parede y-. B = biblioteca(hora) -> dict(s, M)"""
import bpy, json, math, random, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, cidade3d as C, mercado as ME
D = bpy.data; T = C.T; X, Y, H = 4.6, 3.6, 3.2; JAN = [(-3.95, -1.85), (-1.05, 1.05), (1.85, 3.95)]; JZ = (1.0, 2.75); COL = (-3.05, 1.55); MP = (1.25, .15); LM = 1.42; V = lambda *a: Vector(a)
_m = json.load(open(T + 'i_mapa.json')); HM = LM * _m['H'] / _m['W']; _e = LM / _m['W']
def no_mapa(lo, la, z=.004): return V(MP[0] - LM / 2 + (_m['b'] + (lo - _m['LO0']) * _m['PX']) * _e, MP[1] + HM / 2 - (_m['b'] + (_m['LA1'] - la) * _m['PX']) * _e, z)
class Livros:
    """todos os livros numa malha só. põe(M, w, h, d, k): lombada em -y, w = grossura, d = fundura; origem no meio da base"""
    def __init__(s, sem=1): s.P, s.U, s.R = [], [], random.Random(sem)
    def põe(s, M, w, h, d, k):
        c, r = k % 12, k // 12; u0, u1, v0, v1 = c / 12 + .002, (c + 1) / 12 - .002, 1 - (r + 1) / 5 + .001, 1 - r / 5 - .001; um, vm = (u0 + u1) / 2, v0 + .13 * (v1 - v0); a, y0, y1 = w / 2, 0, d; e = .004
        lomb = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; capa = [(um - .01, vm), (um + .01, vm), (um + .01, vm + .004), (um - .01, vm + .004)]; pag = [(.1, .02), (.4, .02), (.4, .15), (.1, .15)]
        F = [([(-a, y0, 0), (a, y0, 0), (a, y0, h), (-a, y0, h)], lomb), ([(a, y0, 0), (a, y1, 0), (a, y1, h), (a, y0, h)], capa), ([(-a, y1, 0), (-a, y0, 0), (-a, y0, h), (-a, y1, h)], capa), ([(-a, y0, h - e), (a, y0, h - e), (a, y1 - e, h - e), (-a, y1 - e, h - e)], pag), ([(a, y1 - e, 0), (-a, y1 - e, 0), (-a, y1 - e, h), (a, y1 - e, h)], pag), ([(-a, y1, 0), (a, y1, 0), (a, y0, 0), (-a, y0, 0)], capa)]
        M = np.asarray(M, float)
        for p, u in F: s.P.append(np.asarray(p) @ M[:3, :3].T + M[:3, 3]); s.U.append(u)
    def fileira(s, M, larg, vao, cheio=.92):
        """enche uma prateleira: M leva x = ao longo, -y = para fora"""
        x = .012; R = s.R; fim = larg * (cheio if R.random() < .7 else R.uniform(.45, .8)); alto = min(vao - .03, R.uniform(.21, .29))
        while x < fim:
            w = R.uniform(.018, .052); h = alto * R.uniform(.80, 1.0); d = R.uniform(.15, .20); t = 0
            if x + w > larg - .01: break
            s.põe(np.asarray(M) @ np.array(Matrix.Translation((x + w / 2, R.uniform(.0, .025), 0))), w, h, d, R.randrange(48)); x += w + .0012
        if x < larg - .16: a = math.radians(R.uniform(9, 16)); w, h = .032, alto * .92; s.põe(np.asarray(M) @ np.array(Matrix.Translation((x + w * .5 + h * math.sin(a) * .98, .01, w / 2 * math.sin(a))) @ Matrix.Rotation(-a, 4, 'Y')), w, h, .17, R.randrange(48))
    def cria(s, nome='livros'):
        P = np.concatenate(s.P); return ME.malha(nome, P, np.arange(len(P)).reshape(-1, 4), np.array(s.U).reshape(-1, 2), K.foto('m_livros', T + 'i_lombadas.png', .55, .35), liso=False)
def livro_solto(k, w=.035, h=.24, d=.17, nome='livro_s', capa=None):
    L = Livros(); L.põe(np.eye(4), w, h, d, k); o = L.cria(nome)
    if capa is not None:                                                                  # a capa desenhada fica do lado +x (para cima quando o livro deita)
        c = capa; x = w / 2 + .0005; u0, u1 = c / 5, (c + 1) / 5; f = ME.malha(nome + '_c', [(x, 0, 0), (x, d, 0), (x, d, h), (x, 0, h)], np.array([(0, 1, 2, 3)]), np.array([(u0, 0), (u1, 0), (u1, 1), (u0, 1)]), K.foto('m_capas', T + 'i_capas.png', .45, .4), liso=False); bpy.ops.object.select_all(action='DESELECT'); f.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
    return o
def estante(G, B, M, larg=1.0, alto=2.05, n=6, fundo=.26, costas=True):
    """estante de madeira (x = largura, y = para o fundo, frente em y = 0)"""
    F = C.Malha(); e = .025; [F.caixa('mad', (x, fundo / 2, alto / 2), (e, fundo, alto)) for x in (e / 2, larg - e / 2)]; costas and F.caixa('mad2', (larg / 2, fundo - .006, alto / 2), (larg, .012, alto)); vao = (alto - .10) / n
    for i in range(n + 1): F.caixa('mad', (larg / 2, fundo / 2, .08 + i * vao), (larg - 2 * e, fundo - .01, e))
    G.junta(F, M)
    for i in range(n):
        if B: B.fileira(np.asarray(M) @ np.array(Matrix.Translation((e, .025, .08 + i * vao + e / 2))), larg - 2 * e, vao - e)
def luz_(hora): return dict(dia=dict(ceu='kloofendal_48d_partly_cloudy_puresky', forca=2.1, sol=8.5, sol_cor=(1, .90, .74), sol_dir=(-.34, -1, -.80)), manha=dict(ceu='kloofendal_48d_partly_cloudy_puresky', forca=2.2, sol=8.5, sol_cor=(1, .84, .62), sol_dir=(.62, -1, -.62)), tarde=dict(ceu='kloofendal_48d_partly_cloudy_puresky', forca=1.7, sol=8.5, sol_cor=(1, .66, .36), sol_dir=(-.75, -1, -.46)), noite=dict(ceu='vialactea', forca=.55, sol=.9, sol_cor=(.55, .70, 1), sol_dir=(-.30, -1, -.80)))[hora]
def biblioteca(hora='dia', mapa=False, colchonete=True, regras=False, livros=True):
    s = K.novo(.13, **luz_(hora)); M = C.materiais(); C.carrega_rua(); n_ = hora == 'noite'
    M.update(mad=q.mat('mad_est', rug=.5, tex=C.tinge('oak_veneer_01', (146, 98, 58), 'mad_est'), escala=1.2, spec=.4), mad2=K.cor('mad_costas', (112, 78, 50), .8), par=q.mat('par_bib', rug=.88, tex=C.tinge('painted_plaster_wall', (222, 208, 172), 'par_bib'), escala=2.4, spec=.3), barra=q.mat('barra_bib', rug=.5, tex=C.tinge('painted_plaster_wall', (62, 112, 158), 'barra_bib'), escala=2.4, spec=.4), chao=q.mat('chao_bib', rug=.42, tex=C.tinge('wood_floor_worn', (148, 114, 82), 'chao_bib2'), escala=2.2, spec=.45), teto=K.cor('teto_bib', (218, 214, 202), .9), az=K.cor('esq_bib', (44, 92, 150), .45), rod=K.cor('rod_bib', (92, 62, 42), .5), metal=K.cor('metal_bib', (150, 154, 158), .35, .9), lousa=K.foto('lousa', T + 'i_lousa.png', .8, .2) if regras else q.mat('lousa_v', rug=.8, tex=C.tinge('grey_plaster_02', (40, 78, 62), 'lousa_v'), escala=2.0))
    G = C.Malha(); G.folha('chao', (-X, -Y, 0), (X, -Y, 0), (X, Y, 0), (-X, Y, 0)); G.caixa('teto', (0, 0, H + .05), (2 * X + .4, 2 * Y + .4, .1))
    def parede(o, sx, n, larg, buracos=()):
        F = C.Malha(); xs = [0]; f = lambda m, a, b, c, d, y=0: b > a and d > c and F.folha(m, (a, y, c), (b, y, c), (b, y, d), (a, y, d), [(a, c), (b, c), (b, d), (a, d)])
        c0 = 0
        for a, b, z0, z1 in list(buracos) + [(larg, larg, 0, H)]: f('par', c0, a, 1.0, H); f('barra', c0, a, 0, 1.0, .0); a < b and (f('par', a, b, z1, H), f('barra', a, b, 0, z0)); c0 = b
        F.caixa('teto', (larg / 2, .14, H / 2), (larg + .3, .01, H)) if not buracos else None; M4 = C.lado(o, sx, n); G.junta(F, M4)
    parede((-X, Y, 0), (1, 0), (0, -1), 2 * X, [(a + X, b + X, *JZ) for a, b in JAN]); parede((X, -Y, 0), (-1, 0), (0, 1), 2 * X, [(X - 4.15, X - 3.25, 0, 2.12)]); parede((-X, -Y, 0), (0, 1), (1, 0), 2 * Y); parede((X, Y, 0), (0, -1), (-1, 0), 2 * Y)
    for x, y, a, b in ((-X + .012, 0, .02, 2 * Y), (X - .012, 0, .02, 2 * Y), (0, Y - .012, 2 * X, .02)): G.caixa('rod', (x, y, .06), (a, b, .12))
    for a, b in ((-X, 3.18), (4.22, X)): G.caixa('rod', ((a + b) / 2, -Y + .012, .06), (b - a, .02, .12))
    # janelões: parede grossa, caixilho basculante, peitoril
    for a, b in JAN:
        c, d = JZ; w = b - a; cx = (a + b) / 2; [G.caixa('par', (x, Y + .10, (c + d) / 2), (.02, .20, d - c)) for x in (a, b)]; G.caixa('par', (cx, Y + .10, d), (w, .20, .02)); G.caixa('rod', (cx, Y + .06, c - .015), (w + .14, .34, .04))
        for z in np.linspace(c + .02, d - .02, 5): G.caixa('az', (cx, Y + .12, z), (w, .035, .035))
        for x in np.linspace(a + .02, b - .02, 4): G.caixa('az', (x, Y + .12, (c + d) / 2), (.04, .04, d - c))
        for i in range(3): wx = (w - .04) / 3; x = a + .02 + (i + .5) * wx; zz = np.linspace(c + .02, d - .02, 5)[-2]
    # porta e o corredor atrás
    G.caixa('barra', (3.7, -Y - .03, 1.05), (.88, .04, 2.10)); [G.caixa('rod', (x, -Y + .01, 1.07), (.07, .08, 2.14)) for x in (3.22, 4.18)]; G.caixa('rod', (3.7, -Y + .01, 2.15), (1.03, .08, .07)); q.torno('macaneta', [(0, 0), (.028, 0), (.030, .02), (.012, .03), (.012, .05), (.026, .06), (.026, .085), (0, .09)], M['metal'], 20, (3.36, -Y + .0, 1.02), (-math.pi / 2, 0, 0))
    # lousa com moldura e giz
    G.folha('lousa', (2.75, -Y + .03, 1.0), (.35, -Y + .03, 1.0), (.35, -Y + .03, 2.0), (2.75, -Y + .03, 2.0), [(0, 0), (1, 0), (1, 1), (0, 1)] if regras else None); [G.caixa('mad', (1.55, -Y + .025, z), (2.5, .05, .05)) for z in (.985, 2.02)]; [G.caixa('mad', (x, -Y + .025, 1.5), (.05, .05, 1.08)) for x in (.33, 2.77)]; G.caixa('mad', (1.55, -Y + .06, .965), (1.6, .10, .02)); [q.caixa('giz', (1.1 + .13 * i, -Y + .07, .983), (.07, .011, .011), K.cor(f'giz{i}', c, .9), giro=(0, 0, i * .5)) for i, c in enumerate(((236, 236, 230), (240, 214, 120), (226, 140, 140)))]
    # estantes: parede x-, parede y- e a solta (duas costas com costas)
    B = Livros(4) if livros else None; g = lambda x, y, giro: np.array(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(giro), 4, 'Z'))
    for i in range(6): estante(G, B, g(-X + .28, -2.55 + i * 1.02, 90))
    for i in range(4): estante(G, B, g(-4.15 + i * 1.02, -Y + .28, 180) @ np.array(Matrix.Translation((-1.0, 0, 0))))
    for i in range(2): y = 1.10 + i * 1.02; estante(G, B, g(-1.92, y, 90), alto=1.75, n=5, costas=i == 9); estante(G, B, g(-1.90, y + 1.0, -90), alto=1.75, n=5)
    # estante baixa na parede x+, com globo, planta, livros em pé e deitados
    for i in range(4): estante(G, B, g(X - .28, 2.2 - i * 1.02, -90), alto=.82, n=2)
    G.caixa('mad', (X - .14, .19, .835), (.32, 4.14, .03)); gl = q.torno('globo_pe', [(0, 0), (.09, 0), (.09, .015), (.02, .03), (.014, .09), (0, .09)], M['mad'], 28, (X - .17, 1.55, .85)); bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=.13, location=(X - .17, 1.55, 1.10), rotation=(math.radians(20), 0, 2.2)); o = bpy.context.object; o.name = 'globo'; o.data.materials.append(K.foto('m_globo', q.BIB + '/cenarios/lua/terra.jpg', .3, .5)); bpy.ops.object.shade_smooth(); q.tubo('globo_a', [(X - .17 + .155 * math.sin(a) * math.sin(.35), 1.55 + .155 * math.sin(a), 1.10 + .155 * math.cos(a)) for a in np.linspace(.35, math.pi - .05, 16)], .006, M['metal'])
    K.modelo('potted_plant_01', (X - .20, -1.35, .85), 40, .62); B and [B.põe(np.array(Matrix.Translation((X - .30 + .01 * i, .55 - .02 * i, .866 + .036 * i)) @ Matrix.Rotation(math.radians(-90 + 6 * i), 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'Y') @ Matrix.Translation((0, 0, -.12))), .034, .24, .17, 9 + 7 * i) for i in range(4)]
    # mesa com cadeiras no canto
    K.modelo('wooden_table_02', (3.0, -1.75, 0), 90, .85); [K.modelo('painted_wooden_chair_01', (x, y, 0), a, .92) for x, y, a in ((2.35, -1.45, 96), (3.0, -2.75, 178))]; B and B.cria()
    if colchonete: colchao((*COL, .05), 90)
    if mapa: abre_mapa()
    G.cria('bib', M)
    # lá fora: muro, copa e prédio
    F = C.Malha(); F.folha('piso_f', (-30, Y + .2, -.4), (30, Y + .2, -.4), (30, 30, -.4), (-30, 30, -.4)); F.caixa('p_creme', (0, 11, 1.0), (40, .2, 2.8)); M['piso_f'] = K.cor('piso_fora', (150, 142, 126), .9); F.cria('fora', M); [C.copia('arvore_longe', (x, y, -.4), a, e) for x, y, a, e in ((-6.5, 9.2, 20, .75), (3.6, 8.4, 200, .8), (10, 9.6, 90, .7))]
    if not n_: [K.luz(f'luz_j{i}', 'area', ((a + b) / 2, Y - .05, 1.9), 75, (.92, .96, 1) if hora != 'tarde' else (1, .86, .70), ((a + b) / 2, 0, .8), 2.0, 1.7, reflete=False) for i, (a, b) in enumerate(JAN)]; K.luz('luz_teto', 'area', (.6, -.6, H - .08), 60, (1, .95, .88), (.6, -.6, 0), 3.4, reflete=False)
    s['expo'] = dict(dia=.75, manha=.45, tarde=.9, noite=.9)[hora]; return dict(s=s, M=M)
def colchao(c, giro=0, nome='colchonete'):
    m = D.materials.get('vinil_az') or C.verniz(q.mat('vinil_az', rug=.42, tex=C.tinge('brown_leather', (34, 86, 156), 'vinil_az'), escala=1.0, spec=.5), .15, .3); r = q.vazio(nome, c, (0, 0, math.radians(giro))); o = q.caixa('col_c', (0, 0, 0), (1.88, .84, .10), m, bisel=.032, seg=4); o.parent = r
    for sy in (-1, 1):                                                                    # costura e alças
        w = q.tubo('col_v', [(-.90, sy * .421, 0), (.90, sy * .421, 0)], .004, K.cor('vivo_col', (214, 220, 226), .5)); w.parent = r
    a = q.tubo('col_alca', [(.94, -.10, 0), (.975, -.06, .0), (.98, 0, 0), (.975, .06, 0), (.94, .10, 0)], .009, K.cor('alca', (30, 32, 36), .6)); a.parent = r; return r
def abre_mapa():
    """o mapa aberto no chão: papel com dobras de verdade e a pontinha levantada"""
    nx, ny = 96, 90; u, v = np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1); UU, VV = np.meshgrid(u, v, indexing='ij'); dob = lambda t, n: np.abs(((t * n) % 1) - .5) * 2; z = .0016 + .0052 * (1 - dob(UU, 4)) * .55 + .0048 * dob(VV, 3) ** 2 * .6 + .0010 * np.sin(UU * 17 + VV * 9); c = np.clip(1 - np.hypot((1 - UU) / .10, VV / .11), 0, 1); z = z + .030 * c ** 1.7
    P = np.stack([MP[0] + (UU - .5) * LM, MP[1] + (VV - .5) * HM, z], -1); i = np.arange((nx + 1) * (ny + 1)).reshape(nx + 1, ny + 1); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); U = np.stack([UU, VV], -1).reshape(-1, 2)[F]
    return ME.malha('mapa', P.reshape(-1, 3), F, U.reshape(-1, 2), K.foto('m_mapa', T + 'i_mapa.png', .75, .25))
