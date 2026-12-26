"""O MERCADO: gôndolas em Y (x = ±1.55 e ±4.65), entrada de vidro em y = -9, freezers no fundo (y = 7.9), claraboias no teto. Prateleira do café (vazia) em x = 1.55, face para -x, y de 1 a 4."""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, cidade3d as C
D = bpy.data; T = C.T; NIV = (.14, .47, .80, 1.32, 1.66); FUNDO = .42
class Prod:
    """junta milhares de cópias de um produto numa malha só"""
    def __init__(s, nome, forma, tam, rug=.45, verniz=0): s.nome, s.tam, s.rug, s.ver = nome, tam, rug, verniz; s.P, s.F, s.U = forma(*tam); s.L = []
    def põe(s, x, y, z, g=0, deita=0): s.L.append((x, y, z, g, deita))
    def matriz(s, l): x, y, z, g, d = l; return np.array(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(g), 4, 'Z') @ Matrix.Rotation(math.radians(d), 4, 'X'))
    def cria(s, mat):
        if not s.L: return
        M = np.array([s.matriz(l) for l in s.L]); n, k = len(M), len(s.P); X = np.einsum('kij,vj->kvi', M[:, :3, :3], s.P) + M[:, None, :3, 3]; F = (s.F[None] + (np.arange(n) * k)[:, None, None]).reshape(-1, 4); U = np.tile(s.U.reshape(-1, 2), (n, 1)); return malha(s.nome, X.reshape(-1, 3), F, U, mat)
def malha(nome, P, F, U, mat, liso=True):
    m = len(F); me = D.meshes.new(nome); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel()); me.loops.add(m * 4); me.loops.foreach_set('vertex_index', np.asarray(F, np.int32).ravel()); me.polygons.add(m); me.polygons.foreach_set('loop_start', np.arange(m, dtype=np.int32) * 4); me.polygons.foreach_set('loop_total', np.full(m, 4, np.int32)); uv = me.uv_layers.new(name='UV'); uv.data.foreach_set('uv', np.asarray(U, np.float32).ravel()); me.polygons.foreach_set('use_smooth', np.full(m, liso)); me.update(calc_edges=True); me.validate(); me.materials.append(mat); o = D.objects.new(nome, me); q.colecao(q.ATUAL[0]).objects.link(o); return o
def f_saco(w, h, d, n=9):
    """almofada em pé: frente em -y; a costura de cima fica reta"""
    P, F, U = [], [], []; u = np.linspace(-1, 1, n); v = np.linspace(0, 1, n)
    for s_ in (-1, 1):
        b = len(P)
        for j in v:
            for i in u: e = max(0, 1 - abs(i) ** 3.2) ** .5 * max(0, 1 - abs(2 * j - .92) ** 5 if j > .46 else 1 - (1 - j / .46) ** 5 * .6) ** .5; e = 0 if j > .97 else e; P.append((i * w / 2 * (1 - .05 * math.sin(math.pi * j)), s_ * d / 2 * e, j * h))
        for j in range(n - 1):
            for i in range(n - 1): a = b + j * n + i; f = (a, a + 1, a + n + 1, a + n); g = [((u[i + x] + 1) / 2, v[j + y]) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))]; F.append(f if s_ < 0 else f[::-1]); U.append(g if s_ < 0 else [(1 - a_, b_) for a_, b_ in g[::-1]])
    return np.array(P, float), np.array(F), np.array(U, float)
def f_caixa(w, h, d):
    P = np.array([(x * w / 2, y * d / 2, z * h) for z in (0, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], float); F = [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]; c = [(0, 0), (1, 0), (1, 1), (0, 1)]; l = [(.02, 0), (.05, 0), (.05, 1), (.02, 1)]; t = [(.02, .95), (.05, .95), (.05, .99), (.02, .99)]
    Q = P[np.array(F)].reshape(-1, 3); return Q, np.arange(24).reshape(6, 4), np.array([c, c, l, l, t, t], float)
def f_giro(perfil, seg=14):
    """corpo de revolução; u dá a volta com o rótulo virado para -y, v = altura"""
    Z = np.array([p[1] for p in perfil], float); P, F, U = [], [], []; n = len(perfil)
    for k in range(seg + 1): a = -math.pi / 2 - math.pi / 2 + 2 * math.pi * k / seg; [P.append((r * math.cos(a), r * math.sin(a), z)) for r, z in perfil]
    for k in range(seg):
        for j in range(n - 1): F.append((k * n + j, (k + 1) * n + j, (k + 1) * n + j + 1, k * n + j + 1)); U.append([(k / seg, Z[j] / Z[-1]), ((k + 1) / seg, Z[j] / Z[-1]), ((k + 1) / seg, Z[j + 1] / Z[-1]), (k / seg, Z[j + 1] / Z[-1])])
    return np.array(P, float), np.array(F), np.array(U, float)
f_garrafa = lambda w, h, d: f_giro([(.0, 0), (w * .46, .002), (w * .5, .012), (w * .5, h * .30), (w * .46, h * .34), (w * .5, h * .39), (w * .5, h * .74), (w * .40, h * .82), (w * .17, h * .90), (w * .15, h * .915), (w * .19, h * .92), (w * .19, h * .995), (0, h)])
f_lata = lambda w, h, d: f_giro([(0, .002), (w * .47, .002), (w * .5, .006), (w * .5, h - .006), (w * .47, h - .002), (w * .46, h - .006), (0, h - .006)])
def produtos():
    return dict(arroz=Prod('arroz', f_saco, (.27, .40, .105), .35), arroz2=Prod('arroz2', f_saco, (.155, .225, .065), .35), feijao=Prod('feijao', f_saco, (.155, .225, .065), .35), feijao2=Prod('feijao2', f_saco, (.155, .225, .065), .35), massa=Prod('massa', f_saco, (.115, .27, .05), .35), leite=Prod('leite', f_caixa, (.075, .20, .062), .4), biscoito=Prod('biscoito', f_caixa, (.13, .19, .05), .45), sabao=Prod('sabao', f_caixa, (.15, .21, .055), .5), aveia=Prod('aveia', f_caixa, (.11, .16, .05), .5), agua=Prod('agua', f_garrafa, (.088, .315, .088), .14, .5), oleo=Prod('oleo', f_garrafa, (.080, .26, .080), .16, .5), milho=Prod('milho', f_lata, (.074, .108, .074), .3), molho=Prod('molho', f_lata, (.074, .108, .074), .3), choco=Prod('choco', f_caixa, (.080, .158, .011), .32, .3))
def enche(R, prods, lista, xc, lado, y, nivel, vao, falta=.05, tira=None):
    """um metro de prateleira cheio de um produto; lado = para onde a frente olha (+1 = +x)"""
    n = lista[nivel % len(lista)]; p = prods[n]; w, h, d = p.tam; g = 90 if lado > 0 else -90; nx = int(.97 / (w * 1.03)); pilha = max(1, int((vao - .05) / h)) if n in ('choco', 'milho', 'molho', 'biscoito', 'aveia', 'sabao') else 1; pilha = 1 if n == 'choco' and nivel == 2 else pilha; prof = max(1, min(3 if n != 'choco' else 8, int((FUNDO - .03) / (d * 1.06))))
    for i in range(nx):
        cheio = prof if R.random() > falta else R.randrange(0, prof)
        for j in range(cheio):
            for k in range(min(pilha, 2)):
                yy = y - .485 + (i + .5) * (.97 / nx) + R.uniform(-.004, .004); xx = xc + lado * (FUNDO - .012 - d / 2 - (prof - 1 - (cheio - 1 - j)) * 0 - j * d * 1.06)
                if tira and tira(n, xx, yy, k, j): continue
                p.põe(xx, yy, NIV[nivel] + .012 + k * (h + .001), g + R.uniform(-3, 3) * (n != 'choco') + R.uniform(-1, 1))
def tex(n, rug=.45, ver=0, **k):
    m = K.foto('m_' + n, T + f'm_{n}.png', rug, .45); ver and C.verniz(m, ver, .06); return m
def placa(n, x, y, z, giro, larg=1.5):
    m = tex('placa_' + n, .5); [K.quadro('placa', larg, larg * .283, m, (x - math.sin(math.radians(giro + a)) * -.012, y - math.cos(math.radians(giro + a)) * .012, z), (0, 0, giro + a)) for a in (0, 180)]; u = Vector((math.cos(math.radians(giro)), math.sin(math.radians(giro)), 0))
    for e in (-.42, .42): p = Vector((x, y, z + larg * .14)) + u * larg * e; q.tubo('cabo', [p, p + Vector((0, 0, 3.5 - p.z))], .003, D.materials['aco_m'])
def mercado(claridade=1.0, tira=None, semente=2):
    s = K.novo(.16, ceu='kloofendal_48d_partly_cloudy_puresky', forca=1.6, sol=3.2, sol_dir=(.25, .80, -.62)); R = random.Random(semente); M = dict(chao=q.mat('piso_m', (208, 208, 204), .22, tex=C.tinge('terrazzo_tiles', (146, 150, 150), 'piso_m2'), escala=1.8, relevo=.3), par=K.cor('parede_m', (176, 184, 180), .85), azul=K.cor('faixa_m', (30, 104, 164), .5), teto=K.cor('teto_m', (168, 172, 172), .9), aco=K.cor('aco_m', (178, 182, 186), .35, 1), br=K.cor('branco_m', (196, 198, 196), .42), cz=K.cor('cinza_m', (92, 97, 104), .55), pre=K.cor('preto_m', (24, 25, 28), .4), clar=K.cor('claraboia', (236, 242, 248), .8), calc=K.cor('calcada_m', (168, 164, 156), .9), asf=K.cor('asfalto_m', (74, 74, 76), .95)); G = C.Malha(); H = 3.5
    M['fora'] = K.cor('fora_m', (240, 246, 250), .9); bf = M['fora'].node_tree.nodes['Principled BSDF']; bf.inputs['Emission Color'].default_value = (.88, .94, 1, 1); bf.inputs['Emission Strength'].default_value = 3.2 * claridade
    b = M['clar'].node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (.86, .93, 1, 1); b.inputs['Emission Strength'].default_value = 11 * claridade; C.verniz(M['chao'], .5, .10)
    G.caixa('chao', (0, 0, -.05), (13, 18.2, .1)); G.caixa('par', (-6.5, 0, H / 2), (.12, 18, H)); G.caixa('par', (6.5, 0, H / 2), (.12, 18, H)); G.caixa('par', (0, 9.0, H / 2), (13, .12, H)); [G.caixa('azul', (x, 0, 2.7), (.014, 18, .34)) for x in (-6.434, 6.434)]; G.caixa('azul', (0, 8.93, 2.75), (13, .014, .34))
    cl = (-3.1, 0, 3.1); xs = [-6.5, *[v for c in cl for v in (c - .42, c + .42)], 6.5]
    for a, b_ in zip(xs[::2], xs[1::2]): G.caixa('teto', ((a + b_) / 2, 0, H + .04), (b_ - a, 18, .08))
    for c in cl:
        for y in np.arange(-8.1, 8.2, 1.8): G.caixa('clar', (c, y + .9 if y < 8 else y, H + .07), (.84, 1.70, .02)); G.caixa('aco', (c, y, H + .03), (.84, .10, .08))
        G.caixa('teto', (c, -8.8, H + .04), (.84, .5, .08)); K.luz(f'clara{c}', 'area', (c, 0, H - .02), 330 * claridade, (.86, .93, 1), (c, 0, 0), .8, 16, reflete=False)
    # frente de vidro com a rua lá fora
    for x in np.arange(-6.4, 6.5, 1.6): G.caixa('aco', (x, -9, 1.35), (.07, .08, 2.7))
    for z in (.06, 2.7): [G.caixa('aco', (x, -9, z), (l, .08, .08)) for x, l in (((-3.6, 5.6), (3.6, 5.6)) if z < 1 else ((0, 12.9),))]
    G.caixa('par', (0, -9, 3.12), (13, .12, .8)); G.caixa('calc', (0, -11, -.06), (40, 4, .1)); G.caixa('asf', (0, -19, -.14), (60, 12, .1)); G.caixa('fora', (0, -13.2, 2), (60, .05, 9))
    # gôndolas
    prods = produtos(); S_ = [('arroz2', 'arroz2', 'arroz2', 'arroz2', 'arroz'), ('feijao', 'feijao2', 'feijao'), ('agua',), ('choco', 'biscoito', 'choco')]; O_ = [('massa', 'molho'), ('oleo', 'milho'), ('leite', 'aveia'), ('sabao',), ('biscoito', 'massa'), ('molho', 'milho', 'oleo')]
    for xc in (-4.65, -1.55, 1.55, 4.65):
        aberta = xc == -1.55; G.caixa('br', (xc, 0, .07), (.80, 8.0, .13))
        if not aberta: G.caixa('cz', (xc, 0, .98), (.03, 8.0, 1.80))
        for z in NIV:
            G.caixa('br', (xc, 0, z), (2 * FUNDO, 8.0, .022)); [G.põe('trilho_c' if (xc == 1.55 and l < 0 and y > 1) else 'trilho', [(xc + l * (FUNDO + .002), y - .5 * l * -1 * -1, z - .030), (xc + l * (FUNDO + .002), y + .5 * l, z - .030), (xc + l * (FUNDO + .002), y + .5 * l, z + .012), (xc + l * (FUNDO + .002), y - .5 * l, z + .012)], [(0, 0), (1, 0), (1, 1), (0, 1)]) for l in (-1, 1) for y in np.arange(-3.5, 4, 1.0)]
        for y in (-4.02, 4.02): G.caixa('br', (xc, y, .98), (.84, .035, 1.84))
        for l in (-1, 1):
            for i, y in enumerate(np.arange(-3.5, 4, 1.0)):
                if xc == 1.55 and l < 0 and y > 1: continue
                lista = S_[i // 2] if aberta and l > 0 else O_[(i // 2 + int(xc + 5) + (l > 0) * 2) % 6]
                for nv in range(5): enche(R, prods, lista, xc, l, y, nv, (NIV + (2.1,))[nv + 1] - NIV[nv], tira=tira)
    for n, p in prods.items(): p.cria(tex(n, p.rug, p.ver))
    M['trilho'] = tex('trilho_geral'); M['trilho_c'] = tex('trilho_cafe')
    placa('arroz', -1.05, -2.0, 2.42, 90); placa('agua', -1.05, 1.0, 2.42, 90, 1.1); placa('doces', -1.05, 3.1, 2.42, 90, 1.1); placa('cafe', 1.05, 2.5, 2.42, -90, 1.5); placa('massas', 1.05, -2.2, 2.42, -90, 1.2); placa('limpeza', 4.0, 0, 2.6, 0, 1.3); placa('leite', -4.0, 0, 2.6, 0, 1.2); placa('frios', 0, 7.0, 2.75, 0, 2.0)
    # freezers no fundo
    v = set(D.objects); bpy.ops.import_scene.gltf(filepath=C.AQ + '/glb/freezer.glb') if hasattr(C, 'AQ') else bpy.ops.import_scene.gltf(filepath=__file__.rsplit('/', 1)[0] + '/glb/freezer.glb'); bpy.context.view_layer.update(); N = [o for o in D.objects if o not in v]; FZ = [o for o in N if o.type == 'MESH']; em = K.cor('vidro_embacado', (168, 184, 190), .55); [o.data.transform(o.matrix_world) for o in FZ]
    for o in FZ: o.parent = None; o.matrix_world = Matrix(); o.data.transform(Matrix.Diagonal((.29, .29, .29, 1)) @ Matrix.Translation((-3.565, 9.9, 7.5))); 'transparent' in o.name and (o.data.materials.clear(), o.data.materials.append(em))
    [D.objects.remove(o) for o in N if o.type != 'MESH']
    for k, x in enumerate((-4.4, -.1 - .8, 2.6, 6.1)[:3]):
        for o in FZ: c = o.copy(); q.colecao('cena').objects.link(c); c.matrix_world = Matrix.Translation((x + 1.0, 8.5, 0)); c['porta'] = f'{k}{o.name[:8]}'
    [D.objects.remove(o) for o in FZ]
    # caixas e balcão com o jornal
    v = set(D.objects); bpy.ops.import_scene.gltf(filepath=__file__.rsplit('/', 1)[0] + '/glb/caixa.glb'); bpy.context.view_layer.update(); N = [o for o in D.objects if o not in v]; CX = [o for o in N if o.type == 'MESH']; W = [o.matrix_world.copy() for o in CX]; Q = np.concatenate([[w @ Vector(c) for c in o.bound_box] for o, w in zip(CX, W)]); lo, hi = Q.min(0), Q.max(0); e = 2.1 / max(hi - lo); ce = (lo + hi) / 2; gz = 90 if (hi - lo)[0] > (hi - lo)[1] else 0
    for o, w in zip(CX, W): o.parent = None; o.matrix_world = Matrix(); o.data.transform(w); o.data.transform(Matrix.Rotation(math.radians(gz), 4, 'Z') @ Matrix.Scale(e, 4) @ Matrix.Translation((-ce[0], -ce[1], -lo[2])))
    for x in (-4.2, -1.9, 3.9):
        for o in CX: c = o.copy(); q.colecao('cena').objects.link(c); c.matrix_world = Matrix.Translation((x, -6.2, 0))
    [D.objects.remove(o) for o in N]; print('CAIXA', (hi - lo) * e)
    K.luz('luz_porta', 'area', (0, -8.7, 1.6), 260 * claridade, (1, .93, .82), (0, 0, .5), 10, 2.4, reflete=False)
    G.cria('merc', M); G.Q.clear(); s['expo'] = .12; return s, M, prods
