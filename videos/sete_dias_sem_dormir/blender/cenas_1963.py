"""CASA DE 1963 (caso real: Randy Gardner, 17 anos, 11 dias). O estudante aparece SEMPRE de costas, em sombra ou só as mãos e os pés: nenhuma semelhança com a pessoa real."""
import bpy, math, numpy as np
from mathutils import Vector
import estudio as E, quarto as q, cenarios as K, atuar
from cenarios import un_ as un
from cenas_lab import senta_levanta
suave = atuar.suave; curva = atuar.curva; V = lambda *a: np.array(a, float); D = bpy.data
ESTUDANTE = dict(arq='marido_mi', altura=1.74, cores=dict(roupa=(3.0, 2.85, 2.5, .92)))            # camisa clara, calça cinza
def casa(hora='tarde', fundo=True, movel=True):
    """sala: x -2,5..2,5; y -2,3..2,5. Parede do papel florido em y = -2,3; janela na direita da imagem (x = -2,5)"""
    s = K.novo(.10, ceu='suburban_garden', forca=2.0 if hora == 'tarde' else .05, cor=(1, .84, .62) if hora == 'tarde' else (.4, .6, 1)); pp = q.mat('papel_parede', (190, 195, 165), .85, tex=K.TEX + 'papel_parede.jpg', escala=.62); chao = K.tx('wood_floor_worn', 2.0, 'chao63', .42); teto = K.cor('teto63', (222, 214, 196), .9); br = K.cor('branco63', (226, 218, 200), .45)
    K.sala(-2.5, 2.5, -2.3, 2.5, 2.6, pp, chao, teto, abertas=('x0', 'y1') + (() if fundo else ('y0',)), barra=br)
    for c, z in (((-2.56, -1.55, 1.3), (.12, 1.7, 2.6)), ((-2.56, 1.45, 1.3), (.12, 2.3, 2.6)), ((-2.56, -.2, .40), (.12, 1.1, .80)), ((-2.56, -.2, 2.38), (.12, 1.1, .46))): q.caixa('parede_x0', c, z, pp, grao='y', bisel=0)
    q.caixa('parede_y1', (0, 2.56, 1.3), (5.2, .12, 2.6), pp, bisel=0)
    [q.caixa('cx63', c, z, br) for c, z in (((-2.52, -.2, 1.475), (.05, .035, 1.35)), ((-2.52, -.2, 1.475), (.05, 1.1, .035)), ((-2.48, -.77, 1.475), (.06, .08, 1.46)), ((-2.48, .37, 1.475), (.06, .08, 1.46)), ((-2.46, -.2, .78), (.16, 1.3, .045)), ((-2.48, -.2, 2.18), (.06, 1.3, .08)))]
    co = K.tx('rough_linen', .5, 'cortina63', .95, .5, cor=(214, 190, 150))
    for y0 in (-1.02, .44):                                                      # cortina com pregas
        N = 60; Vt, F, U = [], [], []
        for j in range(2):
            for i in range(N + 1): Vt.append((-2.40 + .028 * math.sin(i * .95) + .01 * math.sin(i * .31), y0 + .36 * i / N, .55 + 1.68 * j)); U.append((.6 * i / N, 1.7 * j))
        for i in range(N): F.append((i, i + 1, N + 2 + i, N + 1 + i))
        me = D.meshes.new('cortina'); me.from_pydata(Vt, [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; q.obj('cortina', me, co, liso=True)
    if movel: K.modelo('vintage_wooden_drawer_01', (-1.30, -1.86, 0), 180, .62, 'comoda63'); K.modelo('Television_01', (-1.30, -1.84, .675), 180, 1.0, 'tv63'); K.modelo('potted_plant_01', (2.05, -1.80, 0), 30, .95); K.modelo('ArmChair_01', (-1.15, .35, 0), 180, 1.0, 'poltrona63')
    if hora == 'tarde': K.luz('luz_sol63', 'area', (-3.1, -.35, 2.2), 300, (1, .80, .56), (.4, .2, .3), .7, .9, reflete=False); K.luz('luz_jan', 'area', (-2.62, -.2, 1.5), 170, (1, .95, .86), (2, -.2, 1.1), 1.05, 1.3, reflete=False); K.luz('luz_reb', 'area', (1.8, 2.2, 2.3), 46, (1, .95, .88), (0, -1, .9), 1.6, reflete=False)
    else: K.luz('luz_abajur', 'ponto', (1.7, -1.6, 1.35), 26, (1, .70, .40), raio=.09); K.luz('luz_lua63', 'area', (-2.62, -.2, 1.5), 30, (.52, .70, 1), (2, -.2, .9), 1.05, 1.3, reflete=False); K.luz('luz_reb', 'area', (.6, 2.3, 2.3), 13, (.95, .84, .78), (0, -1, .9), 1.6, reflete=False)
    return s
def traco(nome, a, b, m, larg=.0055, y=-2.284):
    a, b = Vector((a[0], y, a[1])), Vector((b[0], y, b[1])); d = b - a; o = q.caixa(nome, (a + b) / 2, (d.length, .002, larg), m, bisel=.0008); o.rotation_euler = (0, -math.atan2(d.z, d.x), 0); return o
# ------------------------------------------------------------ c2: de costas, marca X nas onze caixas
QX, QZ, QL, QA = .55, 1.52, .84, .602
def caixa_dia(k): l = k // 6; n = 6 if l == 0 else 5; return QX + QL / 2 - (600 + (k % 6 - (n - 1) / 2) * 176) / 1200 * QL, QZ + QA / 2 - (280 + l * 210 + 8) / 860 * QA
@E.cena('c2', 198)
def c2(cache):
    s = casa(); K.quadro('quadro_dias', QL, QA, K.foto('quadro_dias', 'quadro_dias.jpg', .8), (QX, -2.286, QZ), (0, 0, 180)); [q.torno('tacha', [(0, .006), (.007, .004), (.008, 0)], K.cor('tacha', (170, 40, 34), .3), 14, (QX + sx * .40, -2.286, QZ + sz * .282), (-math.pi / 2, 0, 0)) for sx in (-1, 1) for sz in (-1, 1)]
    A = K.Gente(ESTUDANTE['arq'], (.42, -1.70, 0), 0, ESTUDANTE['altura'], ESTUDANTE['cores']); ver = K.cor('lapis_v', (168, 34, 28), .5); T0 = [.55 + .62 * i if i < 3 else 0 for i in range(3)]; TX = [.5, 1.9, 3.3, 4.5, 5.35, 6.05, 6.55, 6.95, 7.27, 7.52, 7.72]; H = []
    for k, t in enumerate(TX):
        x, z = caixa_dia(k); d = .034; du = (TX[k + 1] - t if k < 10 else .22); g = min(.24, du * .34); P = [((x + d, z + d), (x - d, z - d)), ((x - d, z + d), (x + d, z - d))]
        for j, (a, b) in enumerate(P):
            t0 = t + j * g * 1.25; H += [(t0, a), (t0 + g, b)]
            for i in range(4): u, w = i / 4, (i + 1) / 4; o = traco('x63', (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w), ver); K.some(o, [(0, 0), (max(1, round((t0 + g * w) * 24)), 1)])
    H = [(0, (caixa_dia(0)[0] + .05, caixa_dia(0)[1] - .10))] + H + [(8.2, (caixa_dia(10)[0] - .05, caixa_dia(10)[1] - .10))]; C = [(t, V(x, -2.262, z)) for t, (x, z) in H]; la = q.torno('lapis63', [(0, 0), (.0035, .012), (.0038, .15), (0, .151)], ver, 12)
    def p(t):
        a = curva(t, C); A.em_pe(t, (.42 + (a[0] - .55) * .25, -1.72), 4, frente=3, cabeca=(2 - 14 * (a[2] - 1.5), (a[0] - .5) * -26, 2)); A.solto('l', abre=11, frente=6, dobra=20)
        e = un(V(-.18, .62, -.50)); A.braco('r', a + e * .105 + V(-.015, .03, -.05), un(V(-.55, .35, -1)), un(V(.10, -.70, .52)), un(V(.75, -.35, -.45)), dict(index=(30, 34, 16), middle=(44, 46, 22), ring=(54, 54, 28), pinky=(58, 56, 30), polegar=.72)); p.lp = (a, e)
    G = []; A.gravar(0, 197, lambda t: (p(t), G.append(p.lp))); [E.na_mao(A, la, 'r', a, e, f) for f, (a, e) in enumerate(G)]
    for f, x, y, l in ((0, 1.35, -.35, 30), (100, .95, -.55, 34), (197, .72, -.75, 38)): E.cam(f, (x, y, 1.60), (.60, -2.2, 1.50), l, 1.72 - .4 * f / 197, 3.2)
    E.EXPO[:] = [(0, .15)]
# ------------------------------------------------------------ c3: dois colegas de prancheta; a cabeça cai; um deles cutuca
@E.cena('c3', 145)
def c3(cache):
    s = casa(); D.objects['poltrona63'].location = (0, -.10, 0); D.objects['poltrona63'].rotation_euler.z = 0; A = K.Gente(ESTUDANTE['arq'], (0, -.1, 0), 0, ESTUDANTE['altura'], ESTUDANTE['cores']); PV = V(0, -.12, .555); T = 3.55; B1 = K.Gente('visitante_b', (.95, .25, 0), 0); B2 = K.Gente('pescador_syd', (-.98, .18, 0), 0); D.objects['poltrona63'].rotation_euler.z = math.pi * 0
    pr = K.cor('prancheta', (146, 104, 62), .5); pa = K.cor('folha63', (236, 232, 220), .8); P1, P2 = [], []
    for n in (1, 2): r = q.vazio('pran%d' % n); q.PAI[0] = r; q.caixa('pr_t%d' % n, (0, 0, 0), (.23, .32, .006), pr); q.caixa('pr_f%d' % n, (0, -.005, .005), (.205, .28, .003), pa); q.caixa('pr_c%d' % n, (0, .145, .010), (.09, .03, .012), K.cor('clipe', (180, 182, 184), .3, 1)); q.PAI[0] = None
    def pA(t):
        k = curva(t, [(0, .12), (1.2, .32), (2.4, .62), (3.1, .55), (T + .12, .95), (T + .24, 1), (T + .42, -.25), (5.0, -.08), (6.1, .06)]); A.sentado(t, PV, 0, frente=2 + 11 * max(0, k) - 4 * min(0, k), cabeca=(46 * k, 6 * k, 14 * max(0, k)), vivo=.8)
        for l, sx in (('l', 1), ('r', -1)): j = A.P('calf_' + l) * .5 + A.P('thigh_' + l) * .5 + V(sx * .04, 0, .105); A.braco(l, j, V(sx * .8, .5, -.4), V(-sx * .25, -.95, -.2), V(0, .1, -1), 'mesa')
    def guarda(B, sx, pos, gi, lista, n):
        def p(t):
            ol = float(curva(t, [(0, 14), (1.0, 26), (1.8, 12), (2.6, 24), (3.2, 10), (6, 14)])); cut = float(curva(t, [(T - .35, 0), (T + .22, 1), (T + .5, 1), (T + 1.0, 0)])) if n == 1 else 0; B.em_pe(t, pos, gi, frente=4 + 7 * cut, cabeca=(ol, sx * -6, 0)); F, L = B.F, B.E; c = B.P('spine_02') + F * .30 + V(0, 0, .02); lista.append((c, F, L)); e = 'l'; B.braco('l', c + L * .10 - F * .02 - V(0, 0, .035), un(L * .8 - V(0, 0, .8)), un(F * .65 - L * .75), un(V(0, 0, 1) - F * .1), 'segura'); r = c - L * .05 + F * .02 + V(0, 0, .055) + L * .015 * math.sin(t * 9) * (math.sin(t * 1.7) > -.2) * (1 - cut); Ma = B.M.copy(); B.braco('r', r, un(-L * .8 - V(0, 0, .8)), un(F * .55 + L * .55 - V(0, 0, .45)), un(L * .3 - V(0, 0, 1)), dict(index=(30, 34, 16), middle=(44, 46, 22), ring=(54, 54, 28), pinky=(58, 56, 30), polegar=.72))
            if cut > 0:
                from captura import mistura
                Mb = B.M.copy(); B.M = Ma; A.zera(); pA(t); om = A.P('upperarm_l') + V(.07, .05, .03); B.braco('r', om, un(-L * .5 - V(0, 0, .9)), un(om - B.P('upperarm_r')), un(V(0, 0, -1)), 'mesa'); B.M = mistura(B, Mb, B.M, cut)
        return p
    A.gravar(0, 144, pA); B1.gravar(0, 144, guarda(B1, 1, (.80, .28), -22, P1, 1)); B2.gravar(0, 144, guarda(B2, -1, (-1.02, .10), 30, P2, 2))
    from poses import prende
    for n, L_ in ((1, P1), (2, P2)): [prende(D.objects['pran%d' % n], c, L if True else L, un(V(0, 0, 1) - F * .55), f) for f, (c, F, L) in enumerate(L_[-145:])]
    for f, y in ((0, 2.35), (144, 2.05)): E.cam(f, (.22 - .1 * f / 144, y, 1.34), (0, -.4, .98), 29, y + .25, 4)
    E.EXPO[:] = [(0, .2)]

# ------------------------------------------------------------ c5: pelos olhos dele, a TV embaça e dobra; a mão desliga e a imagem vira um pontinho
@E.cena('c5', 204)
def c5(cache):
    s = casa('noite'); T = 5.95; DF = round((T + .12) * 24); X, Y, ZT = -1.255, -1.628, .935
    for k in range(4):
        for nome, a, b in (('n', 0, 26), ('d', 26, DF)):
            o = K.quadro(f'tela_tv{nome}{k}', .392, .300, K.tela(f'tela_tv{nome}{k}', f'tv_{nome}{k}.jpg', 1.25), (X, Y, ZT), (0, 0, 180), curva=.012); K.some(o, [(0, 0)] + [(f, int(a <= f < b and (f // 5) % 4 == k)) for f in range(0, DF + 1)])
    K.quadro('placa_tv', .122, .040, K.foto('placa_tv', 'placa_hryz.png', .4), (-1.4985, -1.6215, 1.092), (0, 0, 180)); K.quadro('tv_apagada', .392, .300, q.mat('tv_vidro', (16, 19, 18), .08, spec=.6), (X, Y - .002, ZT), (0, 0, 180), curva=.012); p = K.quadro('tela_pontinho', .392, .300, K.tela('tela_pontinho', None, 4, (225, 240, 255)), (X, Y + .014, ZT), (0, 0, 180)); K.some(p, [(0, 0), (DF, 1), (DF + 34, 0)])
    for f, a, b in ((DF, 1, .9), (DF + 2, .95, .06), (DF + 5, .10, .03), (DF + 9, .022, .029), (DF + 24, .015, .020), (DF + 33, .003, .004)): K.anima(p, f, esc=(a, 1, b))
    lt = K.luz('luz_tv', 'area', (X, Y + .05, ZT), 5, (.78, .90, 1), (X, 0, .95), .3, reflete=False); K.energia(lt, [(f, 5 + 1.2 * math.sin(f * .9) * math.sin(f * .37)) for f in range(0, DF, 3)] + [(DF, 5), (DF + 3, .5), (DF + 30, 0)])
    A = K.Gente(ESTUDANTE['arq'], (-1.84, -1.10, 0), 0, ESTUDANTE['altura'], ESTUDANTE['cores']); B = V(-1.497, -1.615, .985)
    def pose(t):
        u = float(curva(t, [(4.6, 0), (5.6, 1), (6.35, 1), (7.4, .10), (8.5, 0)])); A.em_pe(t, (-1.84, -1.06), 4, frente=13, cabeca=(8, 0, 0)); g = float(curva(t, [(T - .15, -.3), (T + .12, .7)])); al = B + V(0, .045, 0) + (1 - u) * V(-.16, .34, -.40); e = un(V(.06, -1, .16)); n = un(V(-math.sin(g), .1, -math.cos(g))); A.solto('r', abre=12, frente=6, dobra=25); A.braco('l', al - e * .10, un(V(.35, .35, -1)), e, n, dict(index=(18, 34, 14), middle=(34, 46, 22), ring=(52, 54, 28), pinky=(56, 56, 30), polegar=.6))
    A.gravar(0, 203, pose)
    for f in range(204): t = f / 24; E.cam(f, (-1.30 + .008 * math.sin(t * 1.3), -.80 + .02 * math.sin(t * .8), 1.03 + .008 * math.sin(t * 1.9)), (-1.30, -1.65, .935), 38 + .01 * f, float(curva(t, [(0, .83), (.9, .83), (1.9, .50), (2.6, .62), (4.6, .48), (5.4, .83), (8.5, .83)])), 1.5, 1.2 * math.sin(t * .9))
    E.EXPO[:] = [(0, .5), (DF, .5), (DF + 14, .9)]
# ------------------------------------------------------------ f3: os pés andam certinho em cima da linha
def anda_reto(A, t, x0, y, passo=.36, dur=.62, giro=270, abre=.0):
    """caminha para -X pondo um pé na frente do outro; dur = segundos por passo"""
    k = t / dur; n = int(k); u = k - n; P = {}
    for l, s in (('l', 0), ('r', 1)):
        m = n - (n + s) % 2; meu = (n + s) % 2 == 0; a = x0 - passo * (m - 1 if meu else m) - (0 if meu else 0); a = x0 - passo * (n - 1) if meu else x0 - passo * n; w = suave(min(1, u / .86)) if meu else 0; P[l] = (a - 2 * passo * w, .115 * math.sin(math.pi * min(1, u / .86)) if meu else 0, w if meu else -1, u)
    xc = x0 - passo * (n + .5 + .5 * math.sin((u - .5) * math.pi) * .6 + (u - .5) * .4) + passo * .5; A.em_pe(t, (xc - .02, y), giro, frente=2, cabeca=(24, 0, 0), vivo=.4); A.anda('pelvis', V(0, 0, -.035 + .012 * math.sin(u * math.pi)))
    for l, s in (('l', -1), ('r', 1)):
        x, z, w, uu = P[l]; f = V(-1, 0, 0); tl = 0 if w < 0 else (-.75 * math.sin(math.pi * min(1, uu / .4)) if uu < .4 else .42 * math.sin(math.pi * min(1, max(0, (uu - .55) / .33)))); A.perna(l, V(x, y + s * .018 + (s * .05 * math.sin(math.pi * w) if w > 0 else 0), A.R0[A.ix['foot_l']][2, 3] + z), un(V(-1, s * .10, .1)), un(f + V(0, s * .10, tl)), un(V(tl * 1.0, 0, 1)))
@E.cena('f3', 78)
def f3(cache):
    s = casa(movel=False); K.modelo('ArmChair_01', (1.7, -1.75, 0), 200, 1.0); fi = K.cor('fita_linha', (226, 222, 208), .7); q.caixa('linha', (0, -.62, .0012), (4.6, .045, .0024), fi, bisel=0); A = K.Gente(ESTUDANTE['arq'], (1.0, -.62, 0), 270, ESTUDANTE['altura'], ESTUDANTE['cores'])
    def pose(t):
        anda_reto(A, t + .3, .78, -.62)
        for l, s_ in (('l', -1), ('r', 1)): A.solto(l, abre=48, frente=4, dobra=16)
    b = A.O['sapatos']; W = b.matrix_world; C = {}                                       # cano da bota encolhido: senão ele fura a calça quando o joelho dobra
    for v in b.data.vertices: C.setdefault((W @ v.co - Vector((.98, -.62, 0))).dot(Vector(A.E if hasattr(A, 'E') else (0, -1, 0))) > 0, []).append(v)
    for L_ in C.values():
        c = sum((W @ v.co for v in L_ if (W @ v.co).z > .11), Vector()) / max(1, sum((W @ v.co).z > .11 for v in L_))
        for v in L_: w = W @ v.co; k = min(1, max(0, (w.z - .095) / .04)) * .55; v.co = W.inverted() @ Vector((w.x + (c.x - w.x) * k, w.y + (c.y - w.y) * k, w.z))
    A.O['corpo'].hide_render = True; A.gravar(0, 77, pose)
    for f in range(78): k = f / 77; x = .78 - .36 * (f / 24 + .3) / .62; E.cam(f, (x - .98 + .10 * k, -.05, .13), (x - .10, -.62, .17), 34, 1.02, 3.2)
    E.EXPO[:] = [(0, .25)]
# ------------------------------------------------------------ f7: a parede florida se abre num caminho de floresta; ele estica a mão... e é papel de parede
@E.cena('f7', 191)
def f7(cache):
    s = casa(fundo=False, movel=False); pp = D.materials['papel_parede']; C = 131; XB = .95; br = D.materials['branco63']; q.caixa('par_e', (1.725, -2.36, 1.3), (1.55, .12, 2.6), pp, bisel=0); q.caixa('par_d', (-1.725, -2.36, 1.3), (1.55, .12, 2.6), pp, bisel=0)
    for sx in (-1, 1):
        q.PAI[0] = pv = q.vazio(f'folha63{sx}', (sx * XB, -2.36, 0)); q.caixa('par_folha', (-sx * XB / 2, 0, 1.3), (XB, .10, 2.6), pp, bisel=0); q.PAI[0] = None
        for f in range(20, 86, 2): K.anima(pv, f, rot=(0, 0, sx * -96 * suave((f - 20) / 64)))
        K.anima(pv, C - 1, rot=(0, 0, sx * -96)); K.anima(pv, C, rot=(0, 0, 0))
        for fc in pv.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if abs(k.co[0] - (C - 1)) < .1 else 'LINEAR'
    o = K.quadro('tela_floresta', 7.2, 4.8, K.tela('tela_floresta', 'trilha.jpg', 1.15), (-.3, -5.2, 1.0), (0, 0, 180)); r = np.random.default_rng(4)
    lf = K.luz('luz_mata', 'area', (0, -3.4, 2.7), 0, (.86, 1, .70), (0, .4, .4), 1.7, reflete=False); K.energia(lf, [(0, 0), (20, 0), (84, 210), (C - 1, 210), (C, 0), (190, 0)]); [setattr(k, 'interpolation', 'CONSTANT') for fc in lf.data.animation_data.action.fcurves for k in fc.keyframe_points if abs(k.co[0] - (C - 1)) < .1]
    cores = [K.cor(f'folha{i}', c, .6) for i, c in enumerate(((96, 128, 52), (150, 124, 50), (170, 96, 40)))]
    for i in range(26):
        me = D.meshes.new('folha_v'); w = .022 + .012 * r.random(); me.from_pydata([(-w, 0, 0), (0, w * .55, .004), (w, 0, 0), (0, -w * .55, .004), (0, 0, -.004)], [], [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)]); o = q.obj('folha_v', me, cores[i % 3]); a = V(r.uniform(-.8, .8), r.uniform(-4.2, -2.9), r.uniform(1.2, 2.5)); f0 = int(r.uniform(38, 100)); vx, vy, fa = r.uniform(-.25, .25), r.uniform(.7, 1.15), r.uniform(0, 6)
        for f in range(f0, C, 4): t = (f - f0) / 24; K.anima(o, f, loc=(a[0] + vx * t + .12 * math.sin(3 * t + fa), a[1] + vy * t, max(.01, a[2] - .42 * t + .06 * math.sin(5 * t + fa))), rot=(200 * t + 60 * fa, 160 * math.sin(2 * t + fa), 90 * t))
        K.linear(o); K.some(o, [(0, 0), (f0, 1), (C, 0)])
    A = K.Gente(ESTUDANTE['arq'], (.30, -1.62, 0), 4, ESTUDANTE['altura'], ESTUDANTE['cores']); T = C / 24
    def pose(t):
        u = float(curva(t, [(3.9, 0), (T - .05, 1), (7.9, 1)])); A.em_pe(t, (.30, -1.50 - .24 * u), 6, frente=1 + 4 * u, cabeca=(float(curva(t, [(0, 4), (3, -6), (T + .35, -2), (6.6, 14), (7.9, 24)])), float(curva(t, [(0, 0), (4, -6), (7.9, -8)])), 2)); A.solto('l', abre=11, frente=6, dobra=20); A.solto('r', abre=11, frente=6, dobra=20); Ma = A.M.copy(); d = .10 * float(curva(t, [(T + .5, 0), (T + 1.5, 1), (7.9, 1.4)])); A.braco('r', V(-.04, -2.262, 1.36 - d), un(V(-.7, .5, -.8)), un(V(.12, -.10, 1)), V(0, -1, 0), 'mesa'); from captura import mistura; A.M = mistura(A, Ma, A.M, u)
    A.gravar(0, 190, pose)
    for f in range(191):
        k = suave(min(1, f / (C - 1)))
        if f < C: E.cam(f, (.62 - .30 * k, 1.75 - .95 * k, 1.50), (.06, -2.6, 1.32), 28, 3.4 if f < 40 else 3.4 - 1.0 * k, 4)
        else: w = (f - C) / 59; E.cam(f, (-.62 - .05 * w, -1.05 + .06 * w, 1.50), (.10, -2.2, 1.36 - .05 * w), 32, 1.34, 3.2)
    E.corta(C); E.EXPO[:] = [(0, .25), (C - 1, .35), (C, .1)]
# ------------------------------------------------------------ i4: desaba na cama; o sol atravessa o quarto
@E.cena('i4', 164)
def i4(cache):
    s = casa(movel=False); D.objects.remove(D.objects['luz_sol63'], do_unlink=True); K.modelo('old_bed_frame', (.15, -1.10, 0), 180, 1.08); le = K.tx('rough_linen', .7, 'lencol63', .95, .6, cor=(236, 232, 222)); co = K.tx('cotton_jersey', .5, 'manta63', .95, .6, cor=(96, 122, 142)); fr = K.cor('fronha63', (242, 240, 234), .9)
    q.caixa('colchao', (.15, -1.10, .46), (.90, 1.98, .20), le, bisel=.06); q.caixa('manta', (.15, -.72, .475), (.97, 1.22, .205), co, bisel=.06); import objetos as ob; ob.funde('travesseiro', [((.15 + x, -1.80 + y, .60), (.17, .14, .055), 0) for x in (-.14, 0, .14) for y in (-.05, .05)], fr, voxel=.012, alisa=10)
    K.modelo('painted_wooden_nightstand', (.98, -1.90, 0), 180, .9); av = K.modelo('alarm_clock_01', (.98, -1.88, .555), 172, 1.15); K.modelo('ArmChair_01', (-1.65, -1.70, 0), 150, .95); q.caixa('tapete63', (-1.0, -.7, .006), (1.1, 1.9, .012), K.cor('tapete63', (150, 82, 62), .95), bisel=.004)
    A = K.Gente(ESTUDANTE['arq'], (.15, -.1, 0), 0, ESTUDANTE['altura'], ESTUDANTE['cores']); T = .95
    def pose(t):
        k = float(curva(t, [(.25, 0), (T, 1), (T + .12, .985), (T + .28, 1)])); k2 = float(curva(t, [(T, 0), (T + .5, 1)])); v = A.vivo; r = .004 * math.sin(t * 2 * math.pi / 3.6)
        sb = float(curva(k, [(.10, 0), (.55, 1)])); th = math.pi / 2 * k; zp = .07 + .59 * sb; hp = V(.15, .10 - .94 * math.sin(th), 0); hz = max(zp + .86 * math.cos(th) + (.025 + r) * k, .685 + r);  # cai inteiro, girando sobre os pés: a perna fica esticada e não afunda no colchão
        A.gira('pelvis', atuar.rot([1, 0, 0], 90 * k)); A.anda('pelvis', V(hp[0], hp[1], hz) - A.P('pelvis')); A.tronco(2 - 4 * k, 0, 0); A.cabeca(-6 * k, 52 * k2, 0)
        for l, sx in (('l', 1), ('r', -1)):
            ax = sx * .115; pe = V(.15 + ax, .06, .07) * (1 - k) + V(.15 + ax * 1.3, .02 + (.0 if sx > 0 else .06), .66) * k; pe[2] = zp; A.perna(l, pe, un(V(sx * .15, -1, .1) * (1 - k) + V(sx * .5, .1, -1) * k), un(V(sx * .1, -1, 0) * (1 - k) + V(sx * .25, .75, -.65) * k), un(V(0, 0, 1) * (1 - k) + V(0, -.65, -.75) * k) if k > .5 else (0, 0, 1))
            om = A.P('upperarm_' + l); al = om + V(sx * .10, -.30, .02 if k > .5 else -.2); al[2] = al[2] * (1 - k) + .625 * k; A.braco(l, al, un(V(sx * 1, .35, -.1 - (1 - k))), un(V(-sx * .55, -.85, -.15)), V(0, 0, -1), 'mesa')
    A.gravar(0, 163, pose); m = 6
    W = V(-2.56, -.2, 1.50); lz = [K.luz(f'luz_sol{i}', 'area', tuple(W + (W - V(*a)) * .34), 0, c, a, .16, .22, reflete=False) for i, (a, c) in enumerate((((1.7, -.45, 0), (1, .66, .40)), ((.95, -.9, .3), (1, .82, .60)), ((.2, -1.05, .65), (1, .94, .82)), ((-.45, -1.15, .3), (1, .95, .84)), ((-1.0, -1.1, 0), (1, .80, .52)), ((-1.5, -1.0, 0), (1, .56, .32))))]
    for i, o in enumerate(lz): c = 30 + i * 22; K.energia(o, [(0, 0 if i else 800), (max(1, c - 22), 0 if i else 800), (c, 1000), (c + 22, 0), (163, 0)] if c + 22 < 163 else [(0, 0), (c - 22, 0), (c, 1000), (163, 60)])
    K.energia(D.objects['luz_jan'], [(0, 70), (30, 70), (75, 190), (120, 150), (163, 26)]); K.energia(D.objects['luz_reb'], [(0, 36), (75, 50), (163, 20)])
    for f in range(164): k = suave(f / 163); E.cam(f, (.05, -.52 - .10 * k, 2.54), (.05, -1.02, .5), 21 + 3 * k, 2.0, 4)
    E.EXPO[:] = [(0, .2), (120, .2), (163, .35)]

# ------------------------------------------------------------ g3: colher, pente, moeda: a mão gira a coisa e o nome não vem; a moeda cai e rola
def _objetos63():
    me = K.cor('metal63', (206, 206, 202), .22, 1); ou = K.cor('moeda63', (214, 170, 92), .28, 1); pl = K.cor('pente63', (74, 38, 22), .3); r1, r2, r3 = (q.vazio('g3_' + n) for n in ('colher', 'pente', 'moeda')); import objetos as ob
    q.PAI[0] = r1; q.tubo('cb', [(-.075, 0, 0), (-.02, 0, .003), (.045, 0, .001), (.062, 0, -.002)], .0032, me); q.torno('concha', [(0, -.009), (.010, -.0075), (.016, -.003), (.0185, .0005), (.0175, .001), (.0150, -.0022), (.009, -.0064), (0, -.0078)], me, 32, (.082, 0, 0), escala=(1.45, 1, 1)) if 'escala' in q.torno.__code__.co_varnames else ob.funde('concha', [((.082, 0, -.002), (.025, .0165, .006), 0)], me, voxel=.0012, alisa=6)
    q.PAI[0] = r2; q.caixa('pt_dorso', (0, .010, 0), (.135, .011, .0042), pl, bisel=.0018); [q.caixa('pt_dente', (-.0635 + i * .0031, -.007, 0), (.0015, .026, .0026), pl, bisel=.0005) for i in range(42)]
    q.PAI[0] = r3; q.torno('md', [(0, -.0010), (.0128, -.0010), (.0132, -.0014), (.0140, -.0012), (.0142, 0), (.0140, .0012), (.0132, .0014), (.0128, .0010), (0, .0010)], ou, 56); [q.caixa('md_r', (.0085 * math.cos(a), .0085 * math.sin(a), .0010), (.0016, .0050, .0006), ou, giro=(0, 0, a), bisel=.0002) for a in np.linspace(0, 2 * math.pi, 5, endpoint=False)]; q.PAI[0] = None; return r1, r2, r3
@E.cena('g3', 244)
def g3(cache):
    from poses import prende, palma
    s = casa('noite', movel=False); K.modelo('wooden_table_02', (0, -.62, 0), 0, 1.0); C1, C2, QUEDA = 85, 151, 192; O = _objetos63(); [K.some(o, k) for r, k in zip(O, ([(0, 1), (C1, 0)], [(0, 0), (C1, 1), (C2, 0)], [(0, 0), (C2, 1)])) for o in r.children]
    K.luz('luz_mesa63', 'area', (.55, -1.0, 1.75), 26, (1, .84, .62), (0, -.45, .85), .35, reflete=True); K.luz('luz_mesa64', 'area', (-.9, .1, 1.7), 10, (.75, .86, 1), (0, -.45, .85), .8, reflete=False); A = K.Gente(ESTUDANTE['arq'], (0, .12, 0), 0, ESTUDANTE['altura'], ESTUDANTE['cores']); Zt = .803; P = V(0, -.44, .985); G = []
    def pose(t):
        f = t * 24; k = 0 if f < C1 else 1 if f < C2 else 2; u = t - (0, C1 / 24, C2 / 24)[k]; A.sentado(t, V(0, .12, .50), 0, frente=16, cabeca=(18, 0, 6 * math.sin(t * .8)), vivo=.6); w = math.sin(u * 2.1); w2 = math.sin(u * 1.5 + .8); cai = float(curva(t, [(QUEDA / 24 - .12, 0), (QUEDA / 24 + .10, 1)])); tr_ = .0018 * math.sin(t * 41) + .0012 * math.sin(t * 57)
        c = P + V(-.03 + .012 * w2, .01 * w, -.045 + .010 * w + tr_); e = un(V(.30 + .10 * w2, -.92, .10 + .05 * w)); n = un(V(.34 * w + .62 * cai, -.22 - .25 * cai, 1 - .35 * cai)); j = dict(index=(-6 + 6 * w2, 8, 6), middle=(-4 + 5 * w2, 10, 8), ring=(0, 12, 8), pinky=(2, 14, 8), polegar=(.40, .40, .10)[k] - .1 * cai); A.braco('r', c - e * .075, un(V(-.95, .35, -.8)), e, n, j)
        A.braco('l', V(.30, -.36, .845), un(V(.95, .45, -.5)), un(V(-.55, -.85, 0)), V(0, 0, -1), 'mesa'); G.append(palma(A, 'r'))
    A.gravar(0, 243, pose)
    for f, (p, e, n, l) in enumerate(G):
        if f < C1: a = un(l + e * (.25 + .12 * math.sin(f * .07))); prende(O[0], p + e * .034 + n * .024 + a * .012, a, n, f)
        elif f < C2: a = un(l + e * (.12 + .10 * math.sin(f * .08))); prende(O[1], p + e * .036 + n * .033 + a * .01, a, n, f)
        elif f < QUEDA: d = .030 * suave(max(0, (f - QUEDA + 7) / 6)); prende(O[2], p + e * (.010 + d) + n * .030 - l * d * .6, l, n, f)
    p0 = V(*O[2].location); q0 = O[2].rotation_quaternion.copy(); tq = math.sqrt(2 * (p0[2] - Zt - .0142) / 9.8); nq = QUEDA - 1 + tq * 24                       # cai, quica, corre de pé em curva e deita
    from mathutils import Quaternion as Q4
    for f in range(QUEDA, 244):
        t = (f - QUEDA + 1) / 24
        if t < tq: z = p0[2] - 4.9 * t * t; k = t / tq; rq = q0.slerp(Q4((0, 0, 1), math.radians(35)) @ Q4((1, 0, 0), math.pi / 2), k); x, y = p0[0], p0[1]
        else:
            r = t - tq; z = Zt + .0142 + (abs(.035 * math.sin(math.pi * r / .17)) if r < .17 else 0); dd = .27 * (1 - math.exp(-1.5 * r)); g = math.radians(35 + 62 * r); x = p0[0] + dd * math.cos(math.radians(35 + 31 * r)); y = p0[1] + dd * math.sin(math.radians(35 + 31 * r)) * -.55; dt = max(0, (r - 1.05) / .75); tomba = min(1, dt) ** 2 * math.pi / 2; z = Zt + .0142 * math.cos(tomba) + .0014 if r > .17 else z; rq = Q4((0, 0, 1), -g) @ Q4((1, 0, 0), math.pi / 2 + tomba) @ Q4((0, 0, 1), -dd / .0142)
        o = O[2]; rq = rq if o.rotation_quaternion.dot(rq) >= 0 else -rq; o.location = (x, y, z); o.rotation_quaternion = rq; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    for a, b, c, al, l in ((0, C1 - 1, (.22, -.90, 1.24), (-.02, -.50, .945), 46), (C1, C2 - 1, (-.22, -.70, 1.38), (-.03, -.47, .94), 46), (C2, QUEDA, (.10, -.72, 1.38), (-.03, -.47, .94), 46), (QUEDA + 1, 243, (.34, -.92, 1.02), (.05, -.50, .84), 42)):
        for f in (a, b): u = (f - a) / (b - a); cc = V(*c) * (1 - .06 * u) + V(*al) * .06 * u; E.cam(f, tuple(cc), al, l, float(np.linalg.norm(cc - V(*al))), 3.5)
    E.corta(C1, C2, QUEDA + 1); E.EXPO[:] = [(0, .3)]
