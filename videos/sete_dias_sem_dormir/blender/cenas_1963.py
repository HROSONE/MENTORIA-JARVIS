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
    if movel: K.modelo('vintage_wooden_drawer_01', (-1.30, -1.84, 0), 0, .62, 'comoda63'); K.modelo('Television_01', (-1.30, -1.86, .675), 0, 1.0, 'tv63'); K.modelo('potted_plant_01', (2.05, -1.80, 0), 30, .95); K.modelo('ArmChair_01', (-1.15, .35, 0), 180, 1.0, 'poltrona63')
    if hora == 'tarde': K.luz('luz_sol63', 'area', (-3.1, -.35, 2.2), 210, (1, .72, .42), (.4, .2, .3), .7, .9, reflete=False); K.luz('luz_jan', 'area', (-2.62, -.2, 1.5), 90, (1, .90, .74), (2, -.2, 1.1), 1.05, 1.3, reflete=False); K.luz('luz_reb', 'area', (1.8, 2.2, 2.3), 22, (1, .90, .78), (0, -1, .9), 1.6, reflete=False)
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
