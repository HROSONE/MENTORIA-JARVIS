"""Objetos de cena feitos no código (metros, Z para cima, origem onde a mão pega). Cada função devolve um vazio com as peças dentro.
Folha de conferência: blender -b --python objetos.py -- folha.png"""
import bpy, bmesh, math, sys, os, random
import numpy as np
from mathutils import Vector, Matrix, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quarto as q
D = bpy.data; no, lin, caixa, torno = q.no, q.lin, q.caixa, q.torno
def raiz(nome): q.ATUAL[0] = 'objetos'; q.PAI[0] = None; r = q.vazio(nome); q.PAI[0] = r; return r
def fim(r): q.PAI[0] = None; return r
def mat(nome, *a, **k): return D.materials.get(nome) or q.mat(nome, *a, **k)
def vidro(nome='vidro_copo', cor=(236, 246, 244), rug=.02):
    """vidro que deixa a luz passar na sombra (sem cáustica a sombra ficaria preta)"""
    if nome in D.materials: return D.materials[nome]
    m = D.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); s = no(nt, 'ShaderNodeOutputMaterial'); g = no(nt, 'ShaderNodeBsdfGlass'); g.inputs['Color'].default_value = lin(cor); g.inputs['Roughness'].default_value = rug; g.inputs['IOR'].default_value = 1.47
    t = no(nt, 'ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.93, .95, .95, 1); lp = no(nt, 'ShaderNodeLightPath'); x = no(nt, 'ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Shadow Ray'], x.inputs[0]); nt.links.new(g.outputs[0], x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], s.inputs[0]); return m
def apoio(P, d=.0016):
    """perfil com anéis de apoio junto das quinas: sem eles a normal suave entorta a parede toda e o vidro fica preto"""
    S = [P[0]]
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b)
        if L > 5 * d: S += [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u) for u in (d / L, .5, 1 - d / L)]
        S.append(b)
    return S
def macio(nome, cor, rug, sss=.25, raio=(1, .6, .35), escala=.004, ruido=None):
    """comida e líquido leitoso: luz que entra um pouco; ruido = (escala, força, distância) do relevo"""
    if nome in D.materials: return D.materials[nome]
    m = q.mat(nome, cor, rug); nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = raio; b.inputs['Subsurface Scale'].default_value = escala
    if ruido:
        tc = no(nt, 'ShaderNodeTexCoord'); n = no(nt, 'ShaderNodeTexNoise', Scale=ruido[0], Detail=6.0); v = no(nt, 'ShaderNodeTexVoronoi', Scale=ruido[0] * .55); ma = no(nt, 'ShaderNodeMath', operation='MULTIPLY'); bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = ruido[1]; bp.inputs['Distance'].default_value = ruido[2]
        nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(tc.outputs['Object'], v.inputs['Vector']); nt.links.new(n.outputs[0], ma.inputs[0]); nt.links.new(v.outputs[0], ma.inputs[1]); nt.links.new(ma.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m
def funde(nome, bolas, m, voxel=.0022, alisa=8):
    """massa única a partir de elipsoides [(centro, raios, giro_z)]: corpo de controle, bicho, manteiga"""
    bm = bmesh.new()
    for c, r, g in bolas: x = bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=18, radius=1); bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Matrix.Rotation(math.radians(g), 4, 'Z') @ Matrix.Diagonal((*r, 1)), verts=x['verts'])
    me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); o = q.obj(nome, me, m); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True; s = o.modifiers.new('s', 'SMOOTH'); s.iterations = alisa; s.factor = .5; dg = bpy.context.evaluated_depsgraph_get(); n = D.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = n; n.materials.clear(); n.materials.append(m); n.shade_smooth(); return o
def copo(cheio=.7, liquido='leite', h=.112, r=.033):
    """copo de vidro; origem no meio da altura. liquido: leite, agua ou None"""
    R = raiz('copo'); b = r * .84; z0 = -h / 2; e = .0019; torno('copo_vidro', apoio([(0, z0), (b - .003, z0), (b, z0 + .003), (r, h / 2 - .001), (r - e / 2, h / 2), (r - e, h / 2 - .001), (b - e, z0 + .009), (b - .006, z0 + .0065), (0, z0 + .0065)]), vidro(), seg=96)
    if liquido:
        a = z0 + .0066; t = z0 + h * cheio; rr = lambda z: (b - e) + (r - b) * (z - z0) / h - .0003; m = macio('leite', (246, 243, 234), .22, .6, (1, .85, .7), .006) if liquido == 'leite' else vidro('agua', (240, 249, 250), .0); torno('copo_liquido', apoio([(0, a), (rr(a) - .005, a), (rr(a + .004), a + .004), (rr(t), t + .0006), (rr(t) - .0012, t), (0, t - .0003)]), m, seg=96)
    return fim(R)
def tigela(cereal=True):
    """tigela de louça com leite e cereal; origem no centro do fundo"""
    R = raiz('tigela'); m = mat('louca', (232, 236, 238), .16, spec=.6); torno('tg_corpo', [(0, 0), (.030, 0), (.031, .004), (.028, .006), (.050, .020), (.068, .043), (.0725, .062), (.0712, .0632), (.0695, .062), (.0655, .044), (.048, .0225), (.026, .0095), (0, .009)], m, seg=72); f = mat('louca_faixa', (84, 150, 205), .18, spec=.6); torno('tg_faixa', [(.0703, .0530), (.0716, .0575), (.0709, .0578), (.0697, .0532)], f, seg=72)
    torno('tg_leite', [(.0688, .0475), (.067, .0472), (0, .0470)], macio('leite', (246, 243, 234), .22, .6, (1, .85, .7), .006), seg=64)
    if cereal:
        g = macio('cereal', (214, 150, 74), .62, .15, ruido=(900, .8, .0006)); rd = random.Random(4); me = None
        for k in range(64):
            a = rd.uniform(0, 6.283); r = .060 * math.sqrt(rd.random()); z = .0485 + rd.uniform(-.001, .004)
            if me is None: bpy.ops.mesh.primitive_torus_add(major_radius=.0052, minor_radius=.0024, major_segments=20, minor_segments=10); o = bpy.context.object; me = o.data; me.name = 'anel_cereal'; me.shade_smooth(); me.materials.append(g); D.objects.remove(o)
            o = D.objects.new('cereal', me); q.colecao('objetos').objects.link(o); o.parent = R; o.location = (r * math.cos(a), r * math.sin(a), z); o.rotation_euler = (rd.uniform(-.7, .7), rd.uniform(-.7, .7), rd.uniform(0, 3)); s = rd.uniform(.86, 1.14); o.scale = (s, s, s * rd.uniform(.9, 1.1))
    return fim(R)
def colher():
    """colher de mesa: origem onde os dedos seguram (no cabo), ponta para +X, côncavo para +Z"""
    R = raiz('colher'); m = mat('inox', (205, 207, 210), .19, metal=1); L = [(-.052, .0055, .0012), (-.045, .0072, .0015), (-.02, .0058, .0003), (.02, .0042, -.0012), (.055, .0036, -.0030), (.066, .0060, -.0036), (.076, .0150, -.0030), (.092, .0195, -.0010), (.108, .0165, .0012), (.118, .0070, .0030)]; bm = bmesh.new(); V = []
    for x, w, z in L:
        fundo = .0062 * max(0, 1 - abs((x - .092) / .027) ** 2.2) if x > .066 else 0; V.append([bm.verts.new((x, w * u, z - fundo * (1 - u * u) + (.0008 if x < .066 else 0) * (1 - u * u))) for u in (-1, -.75, -.4, 0, .4, .75, 1)])
    for a, b in zip(V, V[1:]): [bm.faces.new((a[k], b[k], b[k + 1], a[k + 1])) for k in range(6)]
    me = D.meshes.new('colher'); bm.to_mesh(me); bm.free(); o = q.obj('cl_corpo', me, m, True); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .0011; s.offset = 0; o.modifiers.new('s', 'SUBSURF').render_levels = 2; o.modifiers['s'].levels = 2; return fim(R)
def controle():
    """controle de videogame sem marca de terceiros: origem no centro, frente (botões) para +Z, gatilhos para +Y; HRYZ no meio"""
    R = raiz('controle'); c = mat('plastico_ctl', (38, 42, 50), .46, spec=.45, grao=(900, .10)); p = mat('borracha_ctl', (22, 23, 26), .72)
    funde('ct_corpo', [((0, .004, 0), (.052, .026, .0145), 0), ((-.045, .002, 0), (.030, .030, .0160), 14), ((.045, .002, 0), (.030, .030, .0160), -14), ((-.060, -.022, -.004), (.0185, .036, .0165), -18), ((.060, -.022, -.004), (.0185, .036, .0165), 18), ((-.066, -.044, -.007), (.0150, .022, .0140), -20), ((.066, -.044, -.007), (.0150, .022, .0140), 20)], c)
    for x, y in ((-.047, .010), (.024, -.013)): torno('ct_base', [(0, .0135), (.0105, .0135), (.0118, .0125), (.0118, .010)], p, seg=40, loc=(x, y, .0025)); torno('ct_haste', [(.0045, 0), (.0045, .010), (0, .010)], p, seg=24, loc=(x, y, .013)); torno('ct_topo', [(0, -.0010), (.0050, -.0008), (.0078, .0005), (.0090, 0), (.0092, -.0018), (.0070, -.0034), (0, -.0036)], p, seg=40, loc=(x, y, .0255))
    for s in ((.0215, .0072, .005), (.0072, .0215, .005)): caixa('ct_cruz', (-.024, -.013, .0150), s, p, bisel=.0012)
    for (x, y), cor in zip(((0, .0095), (.0095, 0), (0, -.0095), (-.0095, 0)), ((232, 178, 40), (206, 58, 52), (72, 160, 84), (66, 120, 206))): torno('ct_botao', [(0, .0030), (.0030, .0028), (.0041, .0018), (.0043, 0)], mat('botao_%d' % cor[0], cor, .28, spec=.5), seg=28, loc=(.047 + x, .010 + y, .0140))
    for x in (-.044, .044): caixa('ct_gatilho', (x, .0290, .003), (.031, .0105, .012), p, bisel=.0045, seg=4, giro=(.25, 0, -.12 * (1 if x > 0 else -1)))
    cu = D.curves.new('ct_marca', 'FONT'); cu.body = 'HRYZ'; cu.size = .0088; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .0002; f = q.BIB + '/fontes/Anton-Regular.ttf'; cu.font = D.fonts.load(f) if os.path.exists(f) else cu.font; o = D.objects.new('ct_marca', cu); q.colecao('objetos').objects.link(o); o.parent = R; o.location = (0, .0125, .0150); cu.materials.append(q.emissor('ct_luz', (150, 205, 255), 1.6) if 'ct_luz' not in D.materials else D.materials['ct_luz']); return fim(R)
def pao(manteiga=True):
    """fatia de pão de forma com manteiga; origem no centro, manteiga para +Z"""
    R = raiz('pao'); mi = macio('miolo', (238, 214, 168), .82, .25, ruido=(420, 1.0, .0012)); ca = macio('casca', (146, 92, 48), .66, .10, ruido=(260, .7, .0008)); N = 96; P = []
    for k in range(N):
        a = 2 * math.pi * k / N; c, s = math.cos(a), math.sin(a); r = 1 / (abs(c) ** 4.4 + abs(s) ** 4.4) ** (1 / 4.4); x, y = .050 * r * c, .047 * r * s
        if y > .018: x *= 1 + .10 * min(1, (y - .018) / .018) * (1 - max(0, y - .034) / .02); y += .0035 * (1 - (x / .055) ** 2)
        d = noise.noise(Vector((x * 60, y * 60, 3))) * .0008; P.append((x * (1 + d * 12), y * (1 + d * 12)))
    bm = bmesh.new(); A = []
    for z, e in ((-.0068, .0016), (-.0076, .0040), (-.0058, 0), (.0058, 0), (.0076, .0040), (.0068, .0016))[1:5]: A.append([bm.verts.new((x * (1 - e / .05), y * (1 - e / .05), z)) for x, y in P])
    for a, b in zip(A, A[1:]): [setattr(bm.faces.new((a[k], a[(k + 1) % N], b[(k + 1) % N], b[k])), 'material_index', 1) for k in range(N)]
    bm.faces.new(A[-1]); bm.faces.new(A[0][::-1]); me = D.meshes.new('pao'); bm.to_mesh(me); bm.free(); o = q.obj('po_fatia', me, mi, True); me.materials.append(ca)
    if manteiga: rd = random.Random(2); funde('po_manteiga', [((rd.uniform(-.026, .026), rd.uniform(-.026, .026), .0082), (rd.uniform(.012, .020), rd.uniform(.010, .017), rd.uniform(.0016, .0028)), rd.uniform(0, 180)) for _ in range(9)] + [((0, 0, .0078), (.034, .032, .0014), 0)], macio('manteiga', (250, 214, 104), .24, .5, (1, .8, .35), .004), voxel=.0012, alisa=5)
    return fim(R)
def chave():
    """chave comum de porta: origem onde os dedos seguram (na cabeça), ponta para +X"""
    R = raiz('chave'); m = mat('latao', (206, 172, 98), .27, metal=1); bm = bmesh.new(); pts = [(-.012 + .0115 * math.cos(a) * 1.05, .0115 * math.sin(a)) for a in np.linspace(math.radians(20), math.radians(340), 40)]; pts += [(.004, -.0040), (.036, -.0040), (.039, -.0016), (.0385, .0004), (.0355, .0022), (.0335, .0002), (.0310, .0030), (.0285, .0006), (.0260, .0034), (.0232, .0012), (.0205, .0030), (.0180, .0040), (.004, .0040)]
    v = [bm.verts.new((x, y, -.001)) for x, y in pts]; f = bm.faces.new(v); e = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[x for x in e['geom'] if isinstance(x, bmesh.types.BMVert)], vec=(0, 0, .002)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = D.meshes.new('chave'); bm.to_mesh(me); bm.free(); o = q.obj('ch_corpo', me, m); w = o.modifiers.new('b', 'BEVEL'); w.width = .00035; w.segments = 2; bpy.ops.mesh.primitive_torus_add(major_radius=.0105, minor_radius=.0008, major_segments=48, minor_segments=10); a = bpy.context.object; a.name = 'ch_argola'; a.data.shade_smooth(); a.data.materials.append(mat('inox', (205, 207, 210), .19, metal=1)); a.parent = R; a.location = (-.0275, 0, 0); a.rotation_euler = (1.2, .3, 0); return fim(R)
def poca(r=.09, semente=3):
    """poça de água: rasa, borda irregular; origem no centro, no chão"""
    R = raiz('poca'); rd = random.Random(semente); funde('pc_agua', [((rd.gauss(0, r * .33), rd.gauss(0, r * .26), 0), (rd.uniform(.25, .5) * r, rd.uniform(.2, .42) * r, .0022), rd.uniform(0, 180)) for _ in range(9)], vidro('agua', (240, 249, 250), .0), voxel=.0016, alisa=4); return fim(R)
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; q.PASTA.clear(); saida = sys.argv[sys.argv.index('--') + 1]; os.chdir(q.AQUI)
    q.ATUAL[0] = 'fundo'; q.caixa('mesa', (0, 0, -.02), (1.6, 1.0, .04), mat('mesa', (182, 140, 98), .5), bisel=0); P = [(copo(), (-.30, .08, .056)), (tigela(), (-.14, .06, 0)), (colher(), (-.14, -.09, .008)), (controle(), (.07, .02, .022)), (pao(), (.24, .05, .009)), (chave(), (.22, -.09, .002)), (copo(.6, 'agua'), (.36, .08, .056)), (poca(.05), (.36, -.08, 0))]
    for o, l in P: o.location = l
    w = D.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
    for p, e, t in (((-.7, -.5, .9), 16, .5), ((.8, .5, .7), 7, .3)): l = D.lights.new('l', 'AREA'); l.energy = e; l.size = t; o = D.objects.new('l', l); s.collection.objects.link(o); o.location = p; o.rotation_euler = (-Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    q.camera((.02, -.62, .46), (.03, .0, .02), 42); q.render(saida, 1280, 640, 24, threads=2, exposicao=.2)
