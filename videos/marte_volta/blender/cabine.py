"""A cabine da nave de Marte por dentro (cenário de c2, c3, c7, c9, c16, c17 e e10) e o traje espacial no ator de cinema.
Metros, Z para cima. Ele senta na origem olhando para -Y (frente da nave: painel e janelão). O motor empurra a nave para -Y: tudo o que está solto voa para +Y.
monta(): cenário parado. traje(A): veste o ator. banco(): poltrona. cintos(A): cinto que acompanha o peito."""
import bpy, bmesh, math, os, random, numpy as np
from mathutils import Vector, Matrix
import quarto as q, objetos as ob
D = bpy.data; AQ = os.path.dirname(os.path.abspath(__file__)); TX = AQ + '/tex/cab_'; V = lambda *a: Vector(a)
RX, RZ, CZ, Y0, Y1, SEG, VOLTA = 1.42, 1.18, 1.16, -2.30, 1.90, 8, 16                       # meia largura, meia altura, centro, frente, fundo, gomos no comprimento, painéis em volta
def m_(nome, cor=(200, 200, 200), rug=.5, tex=None, esc=1.0, **k): return D.materials.get(nome) or q.mat(nome, cor, rug, tex=TX + tex if tex else None, escala=esc, **k)
def brilha(nome, tex=None, cor=(255, 255, 255), forca=1.0):
    m = D.materials.get(nome)
    if m: return m
    m = q.emissor(nome, cor, forca)
    if tex: nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = q.img(TX + tex); nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs['Emission Color'])
    return m
def forma(a):
    """ponto da parede no ângulo a (superelipse: quase um retângulo de cantos redondos)"""
    c, s = math.cos(a), math.sin(a); n = 2 / 3.2; return RX * math.copysign(abs(c) ** n, c), CZ + RZ * math.copysign(abs(s) ** n, s)
def placa(nome, w, h, e, m, bisel=.012, raio=.0):
    """painel com a frente em +Z, UV 0..1 na frente"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector((v.co.x * w, v.co.y * h, (v.co.z + .5) * e))) for v in bm.verts]
    if raio: bmesh.ops.bevel(bm, geom=[x for x in bm.edges if abs(x.verts[0].co.z - x.verts[1].co.z) > e * .5], offset=raio, segments=5, profile=.5, affect='EDGES')
    bmesh.ops.bevel(bm, geom=[x for x in bm.edges if x.verts[0].co.z > e * .9 and x.verts[1].co.z > e * .9], offset=bisel, segments=3, profile=.6, affect='EDGES', clamp_overlap=True); uv = bm.loops.layers.uv.new('UV')
    for f in bm.faces:
        f.smooth = True
        for l in f.loops: l[uv].uv = (l.vert.co.x / w + .5, l.vert.co.y / h + .5)
    me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); o = q.obj(nome, me, m); x = o.modifiers.new('n', 'WEIGHTED_NORMAL'); x.keep_sharp = True; return o
def poe(o, p, X, Y): X, Y = Vector(X).normalized(), Vector(Y).normalized(); Z = X.cross(Y); o.matrix_world = Matrix.Translation(Vector(p)) @ Matrix((X, Y, Z)).transposed().to_4x4(); return o
def almofada(nome, w, h, e, m, r=.05):
    """almofada boleada, origem no meio de trás, frente em +Z"""
    return placa(nome, w, h, e, m, bisel=min(e * .75, .045), raio=r)
def terra(nome, w, h, forca=1.0): return q.plano(nome, [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], brilha('tela_terra', 'terra.webp', forca=forca), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
def monta():
    q.ATUAL[0] = 'cabine'; q.PAI[0] = None; R = random.Random(4); esc = m_('cab_fundo', (44, 50, 60), .7); P = [m_(f'cab_p{k}', rug=.42, tex=f'painel{k}.webp') for k in range(4)]; colc = m_('cab_colcha', (226, 232, 236), .78, normal=TX + 'colcha_n.webp', relevo=1.0); colz = m_('cab_colcha_azul', (110, 164, 200), .78, normal=TX + 'colcha_n.webp', relevo=1.0); azul, met, lar, preto = m_('cab_trilho', (38, 116, 196), .35), m_('cab_metal', (176, 182, 190), .32, metal=1), m_('cab_laranja', (232, 116, 38), .5), m_('cab_preto', (30, 33, 40), .55)
    # casca escura por trás dos painéis
    n = 48; A = [forma(2 * math.pi * i / n) for i in range(n)]; vs = [(x * 1.045, y, CZ + (z - CZ) * 1.045) for y in (Y0, Y1) for x, z in A]; me = D.meshes.new('casca'); jan = {}
    seg = (Y1 - Y0) / SEG; ang = [2 * math.pi * (i + .5) / VOLTA for i in range(VOLTA)]; vaos = {(i, 3) for i in (0, 7)}                                       # janela redonda de cada lado, no gomo 3
    fc = []
    for i in range(n):
        j = (i + 1) % n; fc.append((i, j, n + j, n + i))
    me.from_pydata(vs, [], fc); me.uv_layers.new(name='UV'); casca = q.obj('casca', me, esc)
    # painéis
    for i in range(VOLTA):
        a0, a1 = 2 * math.pi * i / VOLTA, 2 * math.pi * (i + 1) / VOLTA; p0, p1 = V(forma(a0)[0], 0, forma(a0)[1]), V(forma(a1)[0], 0, forma(a1)[1]); T = (p1 - p0); w = T.length; T.normalize(); N = V(-T.z, 0, T.x); meio = (p0 + p1) / 2; sob = meio.z; chao = sob < .12
        if N.dot(V(0, 0, CZ) - meio) < 0: N = -N
        for s in range(SEG):
            y = Y0 + seg * (s + .5); c = V(meio.x, y, meio.z)
            if chao: o = placa('piso', w - .006, seg - .006, .02, m_('cab_piso', (92, 100, 112), .6), .004); poe(o, c, N.cross(V(0, 1, 0)) * -1 if False else V(0, 1, 0).cross(N), V(0, 1, 0)); continue
            u = V(0, 1, 0).cross(N)
            if sob > 2.2: tipo = colc if (i + s) % 2 else P[2]
            elif abs(meio.x) > 1.2 and .7 < sob < 1.7: tipo = [P[0], P[3], P[1], P[3]][(i * 3 + s) % 4]
            else: tipo = colz if sob < .7 else colc
            if abs(meio.x) > 1.2 and s == 3 and sob > .7: tipo = colc
            esp = .055 if tipo in (colc, colz) else .032
            if tipo in P: X = V(0, 1, 0); Y = N.cross(X); X, Y = (X, Y) if Y.z > 0 or abs(Y.z) < .2 else (-X, -Y); o = placa('painel', seg - .018, w - .018, esp, tipo, .010)
            else: X, Y = u, V(0, 1, 0); o = placa('painel', w - .014, seg - .014, esp, tipo, .030)
            poe(o, c, X, Y)
    # nervuras entre os gomos: aros finos de metal com trilho azul
    for s in (1, 4, 7): y = Y0 + seg * s; q.tubo('aro', [(x * .965, y, CZ + (z - CZ) * .965) for x, z in A[::2]], .011, met, 6, True)
    for x in (-1, 1):                                                                                                                                              # corrimãos azuis e cabos
        for y0, y1, z in ((-1.55, -.98, 1.02), (.62, 1.35, 1.22)): q.tubo('corrimao', [(x * 1.36, y0, z), (x * 1.27, y0 + .04, z), (x * 1.27, y1 - .04, z), (x * 1.36, y1, z)], .013, azul, 8)
        for k in range(4): r = R.random(); q.tubo('cabo', [(x * (1.05 + .022 * k), -2.2, 2.16 - .03 * k), (x * (1.06 + .02 * k), -1.0, 2.13 - .03 * k + .02 * r), (x * (1.05 + .022 * k), .4, 2.16 - .03 * k), (x * (1.07 + .02 * k), 1.85, 2.12 - .03 * k)], .009, [preto, lar, met, azul][k], 8)
    # luz de teto: duas fitas largas
    for x in (-1, 1): o = placa('fita', .085, 3.7, .02, brilha('luz_fita', cor=(236, 244, 255), forca=3.2), .004); poe(o, V(x * .62, -.2, 2.285), V(1, 0, 0), V(0, -1, 0)); [q.caixa('fita_b', (x * .62 + d * .052, -.2, 2.28), (.014, 3.74, .035), met) for d in (-1, 1)]
    # janelas redondas dos lados
    for x in (-1, 1):
        c = V(x * 1.345, -.72, 1.42); r = V(0, 90 * x, 0); pr = [(.205, 0), (.30, 0), (.305, .012), (.30, .035), (.285, .05), (.225, .05), (.21, .035), (.205, 0)]
        o = q.torno('jan_aro', pr, met, 64, c, (0, -math.radians(90) * x, 0)); [q.torno('jan_par', [(0, .062), (.009, .062), (.011, .050), (.011, .04)], preto, 10, c + V(0, .262 * math.cos(b), .262 * math.sin(b)), (0, -math.radians(90) * x, 0)) for b in np.linspace(0, 2 * math.pi, 13)[:12]]
        t = terra('vista_lado', 1.0, .625); poe(t, c + V(-x * .030, 0, 0), V(0, x, 0), V(0, 0, 1)); recorta(t, .212)
    # frente: parede com janelão e painel de comando
    paredao(Y0 + .02, 1, m_('cab_parede', (214, 218, 218), .5)); f = Y0 + .10
    o = terra('vista_frente', 2.24, 1.10, 1.0); poe(o, V(0, f - .02, 1.60), V(1, 0, 0), V(0, 0, 1))
    for x in (-1.10, 0, 1.10): q.caixa('jf_v', (x, f + .02, 1.60), (.075, .09, 1.12), met, bisel=.012)
    for z in (1.05, 2.13): q.caixa('jf_h', (0, f + .02, z), (2.28, .09, .075), met, bisel=.012)
    co = m_('cab_console', (62, 70, 82), .45); q.caixa('console', (0, f + .36, .62), (2.0, .62, .62), co, bisel=.05); tampo = q.caixa('console_t', (0, f + .30, .98), (2.0, .07, .34), co, bisel=.02, giro=(math.radians(-28), 0, 0))
    for k, x in enumerate((-.62, 0, .62)): b = q.caixa('tela_b', (x, f + .335, 1.00), (.56, .035, .33), preto, bisel=.012, giro=(math.radians(-28), 0, 0)); o = placa(f'tl{k}', .52, .292, .004, brilha(f'tela_{k}', f'tela{(0, 2, 1)[k]}.webp', forca=1.0), .001); o.matrix_world = Matrix.Translation(V(x, f + .335, 1.00)) @ Matrix.Rotation(math.radians(-28), 4, 'X') @ Matrix.Translation(V(0, .0185, 0)) @ Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Rotation(math.pi, 4, 'Z')
    o = placa('teclas', 1.86, .34, .012, m_('cab_teclas', rug=.4, tex='teclas.webp'), .004); poe(o, V(0, f + .52, .930), V(-1, 0, 0), V(0, -1, 0))
    # fundo: parede com escotilha, armários e rede de carga
    paredao(Y1 - .02, -1, m_('cab_parede')); q.torno('esc_aro', [(.40, 0), (.55, 0), (.56, .02), (.54, .06), (.43, .06), (.40, .03)], met, 64, (0, Y1 - .03, 1.22), (math.radians(90), 0, 0)); q.torno('esc_porta', [(0, .035), (.30, .035), (.40, .015), (.42, .0)], m_('cab_azul', rug=.5, tex='azul.webp'), 64, (0, Y1 - .03, 1.22), (math.radians(90), 0, 0)); q.torno('esc_volante', [(.13, .10), (.145, .115), (.16, .10), (.145, .085), (.13, .10)], lar, 40, (0, Y1 - .03, 1.22), (math.radians(90), 0, 0))
    o = placa('placa_marca', .74, .555, .012, m_('cab_marca', rug=.4, tex='tela2.webp'), .006); poe(o, V(0, Y1 - .05, 2.0), V(1, 0, 0), V(0, 0, 1)); o.scale = (.62, .62, 1)
    for x in (-1, 1):
        for k, z in enumerate((.38, .86)): b = almofada('bolsa', .58, .42, .24, m_('cab_bolsa' + 'ab'[k], ((226, 226, 218), (112, 166, 202))[k], .85, normal=TX + 'colcha_n.webp', relevo=.5), .07); poe(b, V(x * .88, Y1 - .06, z), V(1, 0, 0), V(0, 0, 1)); [q.caixa('tira', (x * .88 + d, Y1 - .315, z), (.032, .012, .44), lar, bisel=.003) for d in (-.16, .16)]
def recorta(o, r):
    """deixa só o disco de raio r do plano (vista da janela redonda)"""
    n = 64; me = D.meshes.new(o.name); w, h = 1.0, .625; P = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), 0) for k in range(n)]; me.from_pydata(P, [], [tuple(range(n))]); u = me.uv_layers.new(name='UV')
    for l in me.loops: p = P[l.vertex_index]; u.data[l.index].uv = (p[0] / w + .5, p[1] / h + .40)
    me.materials.append(o.data.materials[0]); o.data = me
def paredao(y, lado, m):
    n = 64; P = [(forma(2 * math.pi * k / n)[0] * 1.04, y, CZ + (forma(2 * math.pi * k / n)[1] - CZ) * 1.04) for k in range(n)]; P = P if lado < 0 else P[::-1]; return q.plano('paredao', P, m, uv=[(p[0], p[2]) for p in P])
def banco(recosto=14, alt=.44):
    """poltrona de foguete: concha, almofadas, abas, apoio de cabeça e braços com manche. alt = topo do assento"""
    q.ATUAL[0] = 'cabine'; q.PAI[0] = None; co, al, az, met, pr = m_('cab_concha', (52, 58, 70), .42), m_('ban_claro', (206, 214, 220), .8, normal=TX + 'colcha_n.webp', relevo=.6), m_('ban_azul', (44, 108, 170), .8, normal=TX + 'colcha_n.webp', relevo=.6), m_('cab_metal'), m_('cab_preto'); g = math.radians(recosto); u = V(0, math.sin(g), math.cos(g)); n = V(0, -math.cos(g), math.sin(g)); b = V(0, .235, alt + .02); X = V(1, 0, 0)
    p = lambda s, a=0, x=0: b + u * s + n * a + X * x
    def pc(f, nome, w, h, e, m, s, a, x=0, gx=0, **k): o = f(nome, w, h, e, m, **k); N = (Matrix.Rotation(gx, 3, u) @ n); return poe(o, p(s, a, x), u.cross(N), u)
    pc(almofada, 'bn_concha', .56, .86, .06, co, .38, -.075, r=.10); pc(almofada, 'bn_costas', .40, .56, .055, al, .27, -.03, r=.05); pc(almofada, 'bn_cabeca', .34, .25, .06, az, .72, -.035, r=.06)
    for x in (-1, 1): pc(almofada, 'bn_aba', .10, .56, .07, az, .27, -.03, x * .235, x * -.50, r=.03); pc(almofada, 'bn_aba_c', .09, .20, .10, az, .72, -.02, x * .195, x * -.7, r=.03)
    o = almofada('bn_assento', .46, .50, .09, al, r=.06); poe(o, V(0, -.02, alt - .09), X, V(0, math.cos(.10), -math.sin(.10)) * 1); q.caixa('bn_base', (0, .02, alt - .15), (.44, .44, .12), co, bisel=.03); q.caixa('bn_pe', (0, .06, .14), (.24, .30, .26), met, bisel=.02)
    for x in (-1, 1):
        q.caixa('bn_braco', (x * .315, -.05, alt + .185), (.075, .40, .035), pr, bisel=.014); q.tubo('bn_haste', [(x * .315, .10, alt + .17), (x * .315, .16, alt + .02), (x * .27, .20, alt - .06)], .016, met, 8)
        if x < 0: q.torno('bn_manche', [(0, .0), (.022, .0), (.024, .012), (.012, .02), (.012, .035), (.017, .05), (.019, .10), (.016, .125), (0, .132)], pr, 24, (x * .315, -.225, alt + .20), (math.radians(-12), 0, 0))
def traje(A, viseira=True):
    """põe o traje espacial HRYZ no ator (sem a mochila de oxigênio, que não cabe no banco); devolve as peças"""
    antes = set(D.objects); im = set(D.images); bpy.ops.import_scene.gltf(filepath=AQ + '/../../biblioteca3d/personagens/realistas/traje_espacial/traje_espacial.glb'); N = [o for o in D.objects if o not in antes]; arm = A.arm; ped = {}; bpy.context.view_layer.update(); DZ = arm.matrix_world.translation.z      # as peças são guardadas com a origem na bacia
    for o in N:
        if o.type != 'MESH' or not o.name.startswith(('traje_', 'marca_')): continue
        n = o.name.split('.')[0]; ped[n] = o
        if n == 'marca_costas' or not viseira and n == 'traje_vidro': continue
        bm = bmesh.new(); bm.from_mesh(o.data); vis = set(); fora = []                                       # ilhas atrás das costas = mochila
        for v in bm.verts:
            if v.index in vis: continue
            pilha, il = [v], []; vis.add(v.index)
            while pilha:
                x = pilha.pop(); il.append(x)
                for e in x.link_edges:
                    w = e.other_vert(x)
                    if w.index not in vis: vis.add(w.index); pilha.append(w)
            c = [np.mean([x.co[k] for x in il]) for k in range(3)]
            if n not in ('traje_tecido', 'traje_luva', 'traje_bota', 'traje_sola') and c[1] > .115 and .62 < c[2] + DZ < 1.22: fora += il
        bmesh.ops.delete(bm, geom=fora, context='VERTS'); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); bm.to_mesh(o.data); bm.free()
    for n, o in ped.items():
        for m in list(o.modifiers): o.modifiers.remove(m)
        o.parent = arm; o.matrix_parent_inverse = Matrix(); o.matrix_local = arm.matrix_world.inverted() @ (arm.matrix_world @ Matrix()); x = o.modifiers.new('a', 'ARMATURE'); x.object = arm; o['viva'] = 1; o.name = 'tj_' + n[6:]
        if n == 'traje_azul': x = o.modifiers.new('sai', 'DISPLACE'); x.strength = .005; x.mid_level = 0
        if n == 'traje_tecido': x = o.modifiers.new('dobra', 'CORRECTIVE_SMOOTH'); x.factor = .6; x.iterations = 40; x.smooth_type = 'LENGTH_WEIGHTED'; x.use_pin_boundary = True; gs = o.vertex_groups.new(name='_axila'); [gs.add([v.index], k, 'REPLACE') for v in o.data.vertices for k in [max(0, min(1, (.25 - (Vector((abs(v.co.x), v.co.y, v.co.z + DZ)) - V(.15, .03, .98)).length) / .08))] if k > 0]; x.vertex_group = '_axila'      # sem isto a axila sanfona quando o braço sobe
        if not len(o.data.polygons): o['viva'] = 0
    for o in N:
        if o not in ped.values(): D.objects.remove(o)
    for n in ('marca_costas',) + (() if viseira else ('traje_vidro',)): D.objects.remove(ped.pop(n))
    ped['traje_vidro'].data.materials.clear() if viseira else None
    if viseira: ped['traje_vidro'].data.materials.append(m_('cristal_100_viseira', (250, 253, 255), .01))
    o = ped['marca_peito']; o.data.materials.clear(); o.data.materials.append(m_('cab_marca_peito', rug=.55, tex='marca_peito.webp'))
    for n, c in (('traje_tela', 'tela_peito'), ('traje_luz', 'luz_capacete')):
        if n in ped: e = ped[n].data.materials[0]; ped[n].data.materials.clear(); ped[n].data.materials.append(brilha(c, cor=(120, 210, 255) if 'tela' in c else (255, 246, 226), forca=1.4))
    for n, keep in (('camiseta', lambda c: abs(c.x) < .07 and .86 < c.z < .96), ('calca', lambda c: .30 < c.z < .36), ('sapatos', lambda c: c.z < .03)):      # o traje cobre tudo: da roupa comum só fica um retalho escondido (o exportador precisa da peça)
        me = D.objects[n].data; mw = D.objects[n].matrix_world.copy(); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); fo = [v for v in bm.verts if not keep(mw @ v.co)]
        if len(fo) < len(bm.verts) - 3: bmesh.ops.delete(bm, geom=fo, context='VERTS')
        bm.to_mesh(me); bm.free(); x = D.objects[n].modifiers.new('enc', 'DISPLACE'); x.strength = -.02; x.mid_level = 0
    me = A.cp.data; mz = A.cp.matrix_world.copy(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (mz @ v.co).z < 1.085 or (mz @ v.co).z < 1.13 and math.hypot((mz @ v.co).x, (mz @ v.co).y - .03) > .060], context='VERTS'); bm.to_mesh(me); bm.free()      # da pele só sobra a cabeça e o pescoço
    return ped
def cintos(ped):
    """cinto do banco: fitas deitadas no traje na pose de descanso e presas aos mesmos ossos (acompanham o peito sem afundar)"""
    from mathutils.bvhtree import BVHTree
    lar, met = m_('cab_cinto', (226, 112, 36), .7), m_('cab_metal'); tc = ped['traje_tecido']; me0 = tc.data; bv = BVHTree.FromPolygons([v.co.copy() for v in me0.vertices], [p.vertices[:] for p in me0.polygons]); L = []; gn = {g.index: g.name for g in tc.vertex_groups}
    DZ = tc.matrix_world.translation.z
    def frente(x, z, y=-.6): z -= DZ; h = bv.ray_cast(V(x, y, z), V(0, 1 if y < 0 else -1, 0)); return h[0], h[1]
    def cima(x, y): h = bv.ray_cast(V(x, y, 1.6), V(0, 0, -1)); return h[0], h[1]
    def fita(nome, P, W, larg, m):
        P = [p for p in P if p[0] is not None]
        for _ in range(3): P = [P[0]] + [((a[0] + b[0] * 2 + c[0]) / 4, (a[1] + b[1] + c[1]).normalized()) for a, b, c in zip(P, P[1:], P[2:])] + [P[-1]]
        vs, fc, uv, wg = [], [], [], []
        for k, (p, n) in enumerate(P):
            t = (P[min(k + 1, len(P) - 1)][0] - P[max(k - 1, 0)][0]).normalized(); w = n.cross(t).normalized() * larg / 2
            for j in range(5):
                q0 = p + w * (j / 2 - 1); h = bv.find_nearest(q0); no = h[1] if h[1].dot(n) > 0 else -h[1]; d = (q0 - h[0]).dot(no); vs.append(q0 + no * max(0, .009 - d)); uv.append((j / 4 * larg, k * .02)); wg.append(h[2])
        for k in range(len(P) - 1): fc += [(k * 5 + j, k * 5 + j + 1, k * 5 + j + 6, k * 5 + j + 5) for j in range(4)]
        me = D.meshes.new(nome); me.from_pydata([v for v in vs], [], fc); u = me.uv_layers.new(name='UV')
        for l in me.loops: u.data[l.index].uv = uv[l.vertex_index]
        me.materials.append(m); me.shade_smooth(); o = D.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); o.parent = tc.parent; o.matrix_parent_inverse = Matrix(); G = {}
        for i, fi in enumerate(wg):
            ac = {}
            for a in me0.polygons[fi].vertices:
                for g in me0.vertices[a].groups: ac[g.group] = ac.get(g.group, 0) + g.weight
            tt = sum(ac.values()) or 1
            for g, w in ac.items(): G.setdefault(gn[g], o.vertex_groups.get(gn[g]) or o.vertex_groups.new(name=gn[g])).add([i], w / tt, 'REPLACE')
        x = o.modifiers.new('a', 'ARMATURE'); x.object = tc.parent; x = o.modifiers.new('e', 'SOLIDIFY'); x.thickness = .005; x.offset = 1; o['viva'] = 1; L.append(o); return o
    def lado(a): d = V(math.sin(a), -math.cos(a), 0); h = bv.ray_cast(V(0, 0, .775 + .03 * abs(math.sin(a)) - DZ), d); n = h[1]; return h[0], (n if n.dot(d) > 0 else -n)
    fita('ct_c', [lado(a) for a in np.linspace(-1.75, 1.75, 34)], V(0, 0, 1), .046, lar); return L
def solta(a):
    """bagageiro do lado do banco, onde a mala vai amarrada"""
    q.ATUAL[0] = 'cabine'; q.PAI[0] = None; x, y, z = a; q.caixa('bg_base', (x, y, z / 2 - .02), (.70, .46, z - .04), m_('cab_console', (62, 70, 82), .45), bisel=.03); q.caixa('bg_tapete', (x, y, z - .012), (.68, .44, .022), m_('ban_azul'), bisel=.008); [q.caixa('bg_quina', (x + d, y - .235, z + .03), (.05, .02, .10), m_('cab_metal'), bisel=.006) for d in (-.25, .25)]
