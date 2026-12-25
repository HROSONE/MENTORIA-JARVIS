"""QUARTO DO HOSPITAL, abandonado há três semanas. A cabeceira encosta na parede x1; ele olha para -X (televisão); a janela fica na parede y1 (direita dele) e a porta entreaberta na y0 (esquerda dele)."""
import bpy, math, os, random, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, atuar
from poses import *
from cenas_dia1 import chaves, pano, filma
D = bpy.data; AQ = os.path.dirname(os.path.abspath(__file__)); GLB = AQ + '/glb/'; TX = AQ + '/tex/'; curva = atuar.curva
JX0, JX1, JZ0, JZ1 = -.75, 1.45, .92, 2.28; PX0, PX1 = -1.95, -1.03                   # vão da janela e da porta
def glb(nome, so=None, loc=(0, 0, 0), giro=0, escala=1.0, rotulo=None):
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=GLB + nome + '.glb'); n = set(D.objects) - a
    if so:
        for o in [o for o in n if o.type == 'MESH' and not any(o.name.startswith(s) for s in so)]: n.discard(o); D.objects.remove(o)
    return K.junta(rotulo or nome, n, loc, giro, escala)
def cortina(nome, x0, x1, y, z0, z1, m, ondas=9, fundo=.05):
    n = ondas * 12; V, F, U = [], [], []
    for j in range(13):
        v = j / 12
        for i in range(n + 1): u = i / n; V.append((x0 + (x1 - x0) * u, y + math.sin(u * ondas * 2 * math.pi) * fundo * (.55 + .45 * (1 - v)) + .012 * math.sin(u * 23 + v * 5), z0 + (z1 - z0) * v)); U.append((u * 2, v * 2))
    for j in range(12):
        for i in range(n): a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1))
    me = D.meshes.new(nome); me.from_pydata(V, [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; return q.obj(nome, me, m, liso=True)
def hospital(hora='tarde', porta=28, ventilador=True, sol=(-.42, -1, -.62), forca_sol=7.5):
    dia = hora == 'tarde'; s = K.novo(.10, ceu='kloofendal_misty_morning_puresky', forca=1.5 if dia else .02, cor=(.72, .87, 1) if dia else (.4, .6, 1), sol=forca_sol if dia else 0, sol_cor=(1, .84, .62), sol_dir=sol)
    par = K.cor('parede_h', (212, 220, 218), .82); faixa = K.cor('faixa_h', (118, 160, 176), .5); teto = K.cor('teto_h', (214, 216, 212), .92); chao = q.mat('piso_h', (150, 156, 154), .42, tex=K.TEX + 'piso_lab.jpg', escala=.61, spec=.45); rod = K.cor('rodape_h', (96, 116, 124), .5)
    al = K.cor('aluminio_h', (188, 192, 194), .35, 1); br = K.cor('branco_h', (222, 224, 220), .5); pr = K.cor('preto_h', (18, 19, 21), .22); po = K.cor('poeira', (158, 150, 136), .98)
    X0, X1, Y0, Y1, H = -2.45, 2.35, -2.0, 2.0, 2.75; K.sala(X0, X1, Y0, Y1, H, par, chao, teto, abertas=('y0', 'y1'), barra=rod)
    def vao(nome, y, x0, x1, z0, z1):                                                   # parede com um buraco (janela ou porta)
        for n, a, b, c, d in (('a', X0 - .15, x0, 0, H), ('b', x1, X1 + .15, 0, H), ('c', x0, x1, z1, H)) + ((('d', x0, x1, 0, z0),) if z0 > 0 else ()): q.caixa(f'parede_{nome}{n}', ((a + b) / 2, y, (c + d) / 2), (b - a, .14, d - c), par, bisel=0)
    vao('janela', Y1 + .07, JX0, JX1, JZ0, JZ1); vao('porta', Y0 - .07, PX0, PX1, 0, 2.10)
    for x0, x1, y, d in ((X0, PX0 - .06, Y0, 1), (PX1 + .06, X1, Y0, 1), (X0, X1, Y1, -1)): q.caixa('faixa', ((x0 + x1) / 2, y + d * .006, 1.02), (x1 - x0, .012, .16), faixa, bisel=0) if d > 0 else [q.caixa('faixa', ((a + b) / 2, y + d * .006, 1.02), (b - a, .012, .16), faixa, bisel=0) for a, b in ((X0, JX0 - .05), (JX1 + .05, X1))]; q.caixa('rodape_v', ((x0 + x1) / 2, y + d * .01, .05), (x1 - x0, .02, .10), rod)
    for x, d in ((X0, 1), (X1, -1)): q.caixa('faixa', (x + d * .006, 0, 1.02), (.012, Y1 - Y0, .16), faixa, grao='y', bisel=0)
    # janela de alumínio com três folhas, peitoril empoeirado e cortina puxada para um lado
    L = JX1 - JX0; cx = (JX0 + JX1) / 2
    for z in (JZ0 + .025, JZ1 - .025): q.caixa('esquadria', (cx, Y1 + .06, z), (L, .07, .05), al)
    for i in range(4): q.caixa('esquadria', (JX0 + .02 + i * (L - .04) / 3, Y1 + .06, (JZ0 + JZ1) / 2), (.045, .06, JZ1 - JZ0), al)
    q.caixa('peitoril', (cx, Y1 - .03, JZ0 - .02), (L + .12, .22, .035), br); q.caixa('trilho', (cx, Y1 - .10, JZ1 + .16), (L + .7, .03, .03), al); cortina('cortina', JX0 - .30, JX0 + .22, Y1 - .10, .55, JZ1 + .15, K.cor('cortina_h', (150, 188, 206), .95), 7, .035)
    # porta entreaberta e o corredor escuro
    mp = K.cor('porta_h', (150, 176, 184), .5); q.PAI[0] = q.vazio('porta_hosp', (PX0, Y0 - .02, 0), (0, 0, math.radians(porta))); w = PX1 - PX0; q.caixa('porta_folha', (w / 2, 0, 1.04), (w - .02, .045, 2.06), mp); q.caixa('chapa', (w / 2, .025, .22), (w - .10, .004, .30), al); q.caixa('visor', (w / 2 + .12, .024, 1.55), (.16, .006, .55), pr); q.tubo('puxador', [(w - .08, .03, 1.02), (w - .08, .07, 1.02), (w - .20, .07, 1.02)], .010, al); q.PAI[0] = None
    for x in (PX0 - .035, PX1 + .035): q.caixa('batente', (x, Y0 + .01, 1.06), (.07, .06, 2.14), rod)
    q.caixa('batente_c', (( PX0 + PX1) / 2, Y0 + .01, 2.13), (w + .14, .06, .07), rod); q.caixa('corredor_chao', (-1.5, -3.3, -.05), (4, 2.5, .1), chao, bisel=0); q.caixa('corredor_fundo', (-1.5, -4.5, 1.4), (4, .1, 2.8), par, bisel=0); q.caixa('corredor_t', (-1.5, -3.3, 2.80), (4, 2.5, .1), teto, bisel=0); [q.caixa('corredor_l', (x, -3.3, 1.4), (.1, 2.5, 2.8), par, bisel=0) for x in (-3.5, .5)]
    # cama, suporte com a bolsa, régua de gases, monitor apagado, televisão, cadeira, criado, ventilador
    glb('cama', None, (1.12, 0, .025), 0, .60); bpy.context.view_layer.update()
    for o in [o for o in D.objects if o.type == 'MESH' and any(m and m.name.startswith('Material.008') for m in o.data.materials)]: D.objects.remove(o)      # o travesseiro do modelo ficava atravessado nas costas dele
    travesseiro()
    q.caixa('regua', (X1 - .03, 0, 1.55), (.06, 1.5, .16), br, grao='y'); [q.torno('tomada_gas', [(0, .012), (.022, .012), (.028, 0)], K.cor(f'gas{i}', c, .4), 24, (X1 - .06, -.55 + i * .16, 1.55), (0, -math.pi / 2, 0)) for i, c in enumerate(((60, 130, 80), (220, 200, 70), (170, 170, 176)))]
    q.caixa('monitor', (X1 - .20, -.95, 1.42), (.16, .34, .27), br, bisel=.012); K.quadro('monitor_vidro', .29, .20, pr, (X1 - .283, -.95, 1.43), (0, 0, -90)); q.tubo('braco_monitor', [(X1, -.95, 1.38), (X1 - .13, -.95, 1.38)], .02, al)
    q.caixa('tv', (X0 + .13, .15, 1.98), (.06, .92, .54), pr, bisel=.008); q.tubo('braco_tv', [(X0, .15, 1.98), (X0 + .11, .15, 1.98)], .025, al)
    K.modelo('painted_wooden_chair_01', (-1.75, 1.15, 0), 60); K.modelo('metal_office_desk', (0, 0, 0), 0) if False else None; q.caixa('criado', (1.98, -1.28, .36), (.46, .42, .70), br, bisel=.01); q.caixa('criado_tampo', (1.98, -1.28, .72), (.50, .46, .025), al); [q.caixa('gaveta', (1.745, -1.28, z), (.008, .36, .18), mp) for z in (.56, .33)]
    ventilador and K.modelo('ceiling_fan', (-.85, 0, H), 0); suporte()
    r = random.Random(4)                                                                 # três semanas de pó: folhas secas perto da janela e papéis no chão
    for i in range(7): K.quadro('papel_chao', .21, .297, K.foto('papel_h%d' % (i % 2), K.TEX + 'papel_coracao.jpg', .9) if False else br, (r.uniform(-2.1, -.3), r.uniform(-1.6, 1.4), .004 + i * .0006), (-90, 0, r.uniform(0, 360)))
    if dia: K.luz('luz_janela', 'area', (cx, Y1 - .02, 1.62), 105, (.88, .94, 1), (cx - .2, -1, .7), L - .1, 1.25, reflete=False); K.luz('luz_corredor', 'area', (-1.5, -4.2, 2.5), 3.5, (.7, .84, 1), (-1.5, -2.2, 1), .8, reflete=False)
    return s
BOLSA = Vector((1.62, 1.02, 1.62)); ACESSO = Vector((1.235, .272, .822))                 # onde o tubinho entra na mão direita dele
def suporte():
    """suporte de soro com a bolsa CHEIA e limpa e o tubinho; o rótulo vermelho é a única cor quente do quarto"""
    x, y = BOLSA.x + .15, BOLSA.y; glb('suporte', ('Box', 'Cylinder', 'rode'), (x - .02, y, 0), 0, 1.42)
    liq = K.cor('bolsa_soro', (206, 226, 232), .08, spec=.7); rot_ = K.cor('rotulo_soro', (196, 34, 34), .45); bra = K.cor('rotulo_branco', (238, 238, 234), .5); al = K.D.materials['aluminio_h']; import objetos as ob
    V, F, U = [], [], []; n, m = 28, 40; W, Hh = .125, .23
    for j in range(m + 1):
        v = j / m; w = W * (1 - .10 * abs(2 * v - 1) ** 6 - (.45 * max(0, (.10 - v) / .10) ** 2)); e = .030 * math.sin(math.pi * min(1, v * 1.02 + .02)) ** .45 * (1.10 - .45 * v)
        for i in range(n): a = 2 * math.pi * i / n; c, s_ = math.cos(a), math.sin(a); V.append((math.copysign(abs(c) ** .75, c) * w / 2, math.copysign(abs(s_) ** 1.1, s_) * e, (v - 1) * Hh))
    for j in range(m):
        for i in range(n): a = j * n + i; b = j * n + (i + 1) % n; F.append((a, b, b + n, a + n))
    me = D.meshes.new('bolsa'); me.from_pydata(V, [], F); o = q.obj('bolsa', me, liq, liso=True); o.location = BOLSA
    q.caixa('bolsa_solda', (BOLSA.x, BOLSA.y, BOLSA.z + .012), (.118, .004, .034), liq); q.tubo('gancho_b', [(BOLSA.x, BOLSA.y, BOLSA.z + .015), (BOLSA.x, BOLSA.y, BOLSA.z + .07)], .003, al)
    for sy in (-1, 1): K.quadro('rot_b', .082, .100, bra, (BOLSA.x, BOLSA.y + sy * .0312, BOLSA.z - .105), (0, 0, 0 if sy < 0 else 180), curva=.0); K.quadro('rot_v', .082, .026, rot_, (BOLSA.x, BOLSA.y + sy * .0318, BOLSA.z - .068), (0, 0, 0 if sy < 0 else 180))
    b = BOLSA + Vector((0, 0, -Hh)); q.torno('conta_gotas', [(0, 0), (.004, .0), (.010, -.012), (.010, -.060), (.004, -.072), (0, -.072)], liq, 24, b)
    q.tubo('tubinho', [b + Vector((0, 0, -.07)), (1.62, 1.00, 1.05), (1.54, .86, .84), (1.40, .62, .74), (1.30, .44, .79), (1.255, .32, .835), ACESSO], .0026, liq)
def travesseiro():
    """travesseiro só debaixo da cabeça, apoiado no encosto e afundado pelo peso dela; começa depois dos ombros"""
    CO = ((1.6, .885), (1.7, .937), (1.8, .971), (1.9, 1.028), (2.0, 1.030), (2.3, 1.0)); CA = ((1.70, .935), (1.76, .975), (1.84, 1.048), (1.92, 1.098), (2.02, 1.16), (2.3, 1.3)); I = lambda T, x: float(np.interp(x, *zip(*T))); X0, X1, W = 1.735, 2.215, .30; nx, ny = 44, 56; V, F, U = [], [], []; r = np.random.default_rng(3); on = [(r.uniform(9, 30), r.uniform(9, 30), r.uniform(0, 6), r.uniform(.0006, .0018)) for _ in range(9)]
    for lado in (1, 0):
        for i in range(nx + 1):
            for j in range(ny + 1):
                u, v = 2 * i / nx - 1, 2 * j / ny - 1; k = (max(0, 1 - abs(u) ** 3.2) * max(0, 1 - abs(v) ** 3.6)) ** .5; x = (X0 + X1) / 2 + (X1 - X0) / 2 * u * (1 - .045 * (1 - v * v)); y = W * v * (1 - .04 * (1 - u * u)); b = I(CO, x) + .012; h = .155 * k; m = b + .045 * (1 - k)
                if lado: z = max(m, b + h) if k > 0 else m; z += k * sum(a * math.sin(p * x + q_ * y + f) for p, q_, f, a in on); c = I(CA, x) - .004 + 3.2 * max(0, abs(y) - .075) ** 1.6; z = min(z, z * .15 + c * .85) if z > c else z; z = max(z, b + .003)
                else: z = m - .040 * k
                V.append((x, y, z)); U.append((u, v))
    n = (nx + 1) * (ny + 1)
    for i in range(nx):
        for j in range(ny): a = i * (ny + 1) + j; F += [(a, a + ny + 1, a + ny + 2, a + 1), (n + a, n + a + 1, n + a + ny + 2, n + a + ny + 1)]
    for a in [i * (ny + 1) for i in range(nx)]: F += [(a, a + n, a + n + ny + 1, a + ny + 1), (a + ny, a + ny + ny + 1, a + n + ny + ny + 1, a + n + ny)]
    for j in range(ny): a = j; F.append((a, a + 1, a + n + 1, a + n)); a = nx * (ny + 1) + j; F.append((a, a + n, a + n + 1, a + 1))
    me = D.meshes.new('travesseiro'); me.from_pydata(V, [], F); return q.obj('travesseiro', me, K.cor('fronha', (222, 226, 226), .92), liso=True)
def pijama():
    import bmesh                                                                        # cós mais alto e barra mais comprida: sem vão na cintura nem no tornozelo
    o = D.objects['calca']; M = o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); borda = [e for e in bm.edges if e.is_boundary]; alto = max((M @ v.co).z for v in bm.verts)
    for faixa, passos in ((lambda z: z > alto - .12, ((.035, 0), (.035, 0))), (lambda z: z < .20, ((-.022, 0),))):
        es = [e for e in borda if all(faixa((M @ v.co).z) for v in e.verts)]
        for dz, _ in passos:
            g = bmesh.ops.extrude_edge_only(bm, edges=es)['geom']; vs = [v for v in g if isinstance(v, bmesh.types.BMVert)]; es = [e for e in g if isinstance(e, bmesh.types.BMEdge)]
            for v in vs: w = M @ v.co; w.z += dz; v.co = M.inverted() @ w
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); [setattr(f, 'use_smooth', True) for f in o.data.polygons]
    D.objects['camiseta']['camisa'] = TX + 'pijama_camisa.png'; D.objects['calca']['tex'] = TX + 'pijama_calca.png'; D.objects['sapatos']['tex'] = TX + 'pantufa.png'
@E.cena('hq', 6)
def hq(cache):
    """fotos do quarto vazio: 0 = geral, 1 = da porta, 2 = bolsa, 3 = cama"""
    s = hospital(); s.frame_start, s.frame_end = 0, 5; s['expo'] = 0.0
    for f, (p, a, l) in enumerate((((-2.1, -1.6, 2.35), (1.0, .3, .6), 20), ((-1.5, -2.6, 1.5), (.9, .7, .9), 24), ((1.25, .20, 1.45), tuple(BOLSA - Vector((0, 0, .1))), 70), ((-.9, -1.3, 1.35), (1.4, .1, .75), 32), ((2.0, -.3, 1.45), (-2.4, .1, 1.3), 20), ((.4, 0, 2.7), (.7, 0, 0), 18))): p, a = Vector(p), Vector(a); E.cam(f, p, a, l, (a - p).length, 8)
LEITO = Lugar((1.36, 0), -90); TOPO = .745                                              # quadril dele na cama; F = para os pés, E = lado da porta
def recostado(A, L, t, sobe=0.0, baixa=0, vira=0, inclina=0, bracos=True, resp=1.0):
    """deitado de costas no encosto; sobe 0 = descansando, 1 = sentado reto na cama com as pernas esticadas"""
    s_ = float(sobe); r = corpo(A, L, t, .826, frente=-6 + 14 * s_, baixa=0, resp=resp, vida=.5, ritmo=4.2); X, _ = A._eixos(); A.gira('pelvis', rot(X, -56 * (1 - s_) - 6 * s_)); A.cabeca(baixa=26 * (1 - s_) + baixa, vira=vira, inclina=inclina)
    for l, s in LADOS: A.perna(l, L(.80 + s * .025, s * (.105 + .02 * (s > 0)), TOPO + .040), Z + L.E * s * .25, Z * .92 + L.E * s * .35 + L.F * .25, L.F * -.25 + Z * .0 - L.F)
    if bracos:
        for l, s in LADOS: A.braco(l, L(.13 + .12 * s_ + .004 * r, s * (.265 + .01 * s), TOPO + .040), un(L.E * s * .9 - L.F * .5), un(L.F - L.E * s * .22 - Z * .06), -Z, pose='mesa', ombro=1 + r)
    return r
def acesso(A, pose, N):
    """curativo branco com a agulha no dorso da mão direita, seguindo a mão"""
    b = K.cor('esparadrapo', (240, 240, 236), .8); o = q.caixa('curativo', (0, 0, 0), (.030, .042, .003), b, bisel=.001)
    for f in range(N): A.zera(); pose(A, f / 24); c, d, n, la = palma(A, 'r'); prende(o, Vector(c - n * .0125 - d * .012), d, -n, f)
def leito(A, cache, nome):
    """a camisa encosta numa cópia simples e invisível da cama (a malha do modelo é pesada demais para simular)"""
    Dg = bpy.context.evaluated_depsgraph_get(); C = [o for o in D.objects if o.type == 'MESH' and o.name.startswith('NurbsCurve') and any(m and m.name.startswith(('Material.005', 'Material.006', 'Material.008')) for m in o.data.materials)]; nx, ny = 44, 26; V, F = [], []
    from mathutils.bvhtree import BVHTree
    B = []
    for o in C: e = o.evaluated_get(Dg); m = e.to_mesh(); M = o.matrix_world; m.calc_loop_triangles(); B.append(BVHTree.FromPolygons([M @ v.co for v in m.vertices], [tuple(t.vertices) for t in m.loop_triangles])); e.to_mesh_clear()
    for i in range(nx):
        for j in range(ny): x, y = .30 + 1.80 * i / (nx - 1), -.56 + 1.12 * j / (ny - 1); z = [h[0].z for b in B for h in [b.ray_cast(Vector((x, y, 1.5)), Vector((0, 0, -1)))] if h[0]]; V.append((x, y, max(z) if z else .5))
    for i in range(nx - 1):
        for j in range(ny - 1): a = i * ny + j; F.append((a, a + ny, a + ny + 1, a + 1))
    me = D.meshes.new('cama_col'); me.from_pydata(V, [], F); o = D.objects.new('cama_col', me); q.colecao('ajuda').objects.link(o); o.hide_render = True; __import__('cenas_chao').pano(A, cache, nome, [(o, .004)]); D.objects.remove(o, do_unlink=True)
@E.cena('a6', 162)
def a6(cache):
    """'Se não tem mais ninguém nesse prédio... quem é que trocou o soro dele?' Ele olha a bolsa e depois a porta entreaberta."""
    N = 162; s = hospital(); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .15; L = LEITO; A = E.ator((*L.pos, 0), L.giro); pijama()
    pose = lambda A, t: recostado(A, L, t, .0, baixa=curva(t, [(0, -6), (1.4, -4), (2.1, 2), (4, 4)]), vira=curva(t, [(0, -34), (1.3, -30), (2.1, 34), (4, 38)]), inclina=curva(t, [(0, -4), (2.1, 5), (4, 4)]))
    A.gravar(0, N - 1, lambda t: pose(A, t)); chaves(A, 'pisca', [(0, .12), (1.42, .15), (1.54, 1), (1.70, .12), (4, .08)]); chaves(A, 'boca', [(0, .10), (1.8, .06), (2.5, .20), (4, .16)])
    for n in ('eyebrows-left-inner-up', 'eyebrows-right-inner-up'): chaves(A, n, [(0, .1), (1.9, .2), (2.6, .7), (4, .6)])
    A.olhar(0, BOLSA - Vector((0, 0, .15))); A.olhar(32, BOLSA - Vector((0, 0, .15))); A.olhar(40, Vector((-1.4, -2.0, 1.35))); A.estado(0, .55, .1); leito(A, cache, 'a6')
    acesso(A, pose, N); filma(A, L, pose, N, lambda k, r, R: (Vector((.36 + .16 * k, -.66 + .05 * k, 1.17 + .02 * k)), R[0] + Vector((-.02, .13 - .05 * k, -.005)), 50, 2.4, 0))
@E.cena('ht', 4)
def ht(cache):
    """prova do pijama: 0 perto, 1 de cima, 2 de lado, 3 dos pés"""
    s = hospital(); s.frame_start, s.frame_end = 0, 3; s['expo'] = .55; L = LEITO; A = E.ator((*L.pos, 0), L.giro); pijama(); pose = lambda A, t: recostado(A, L, t, 0, vira=20); A.gravar(0, 3, lambda t: pose(A, t)); A.olhar(0, Vector((-1.4, -2, 1.35))); A.estado(0, .55, .1); leito(A, cache, 'ht'); acesso(A, pose, 4)
    for f, (p, a, l) in enumerate((((.25, -.75, 1.45), (1.7, .05, 1.10), 40), ((1.0, .02, 2.68), (1.02, 0, .7), 26), ((1.0, -1.85, .95), (1.15, 0, .88), 30), ((.75, .85, 1.35), (1.28, .22, .80), 50))): p, a = Vector(p), Vector(a); E.cam(f, p, a, l, (a - p).length, 5)
