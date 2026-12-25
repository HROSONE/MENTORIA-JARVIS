"""Quarto do Henrizinho no Blender, com as medidas tiradas da imagem de referência do dono. Tudo em metros; Z para cima.
uso: blender -b --python quarto.py -- --tex pasta_das_texturas --salvar quarto.blend [--tecidos tecidos.npz] [--mochila mochila.glb]
Eixos: X = da parede da cama (-0,73) até a parede da janela (3,08); Y = da parede de trás da câmera (-0,75) até a parede da porta (4,66). O canto escuro é o vão ao lado do guarda-roupa.
Animáveis: relogio(cena, 'HHH:MM', quadro) liga os segmentos; objetos 'luz_mesa', 'luz_cabeceira', 'sol', 'ceu' (mundo) e 'porta_piv'."""
import bpy, bmesh, math, random, sys, os, json
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
AQUI = os.path.dirname(os.path.abspath(__file__)); BIB = os.path.abspath(AQUI + '/../../biblioteca3d')
X0, X1, Y0, Y1, ALT = -.73, 3.08, -.75, 4.66, 2.45; CAMA_DY = .24; RND = random.Random(11)
C = bpy.context; D = bpy.data
# ------------------------------------------------------------ materiais
def lin(c): return tuple(((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c[:3]) + (1,)
def no(nt, tipo, **k):
    n = nt.nodes.new(tipo)
    for a, v in k.items():
        if a in n.inputs: n.inputs[a].default_value = v
        else: setattr(n, a, v)
    return n
def img(f, cor=True):
    i = D.images.load(f, check_existing=True); i.colorspace_settings.name = 'sRGB' if cor else 'Non-Color'; return i
def mat(nome, cor=(200, 200, 200), rug=.5, metal=0, tex=None, alt=None, normal=None, trugo=None, escala=1.0, relevo=.3, relevo_d=.002, spec=.5, brilho=0, grao=None, var=0):
    """escala = tamanho real (m) de uma repetição da textura; a UV das peças está em metros."""
    m = D.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin(cor); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec
    if brilho: b.inputs['Sheen Weight'].default_value = brilho; b.inputs['Sheen Roughness'].default_value = .4
    uv = no(nt, 'ShaderNodeUVMap', uv_map='UV'); mp = no(nt, 'ShaderNodeMapping'); e = escala if isinstance(escala, tuple) else (escala, escala); mp.inputs['Scale'].default_value = (1 / e[0], 1 / e[1], 1); nt.links.new(uv.outputs[0], mp.inputs[0])
    if tex:
        t = no(nt, 'ShaderNodeTexImage', image=img(tex)); nt.links.new(mp.outputs[0], t.inputs[0]); s = t.outputs[0]
        if var:                                             # cada peça um tom um pouco diferente
            oi = no(nt, 'ShaderNodeAttribute', attribute_name='tom'); h = no(nt, 'ShaderNodeHueSaturation'); mr = no(nt, 'ShaderNodeMapRange'); mr.inputs[3].default_value = 1 - var; mr.inputs[4].default_value = 1 + var; nt.links.new(oi.outputs['Fac'], mr.inputs[0]); nt.links.new(mr.outputs[0], h.inputs['Value']); nt.links.new(s, h.inputs['Color']); s = h.outputs[0]
        nt.links.new(s, b.inputs['Base Color'])
    if trugo:
        t = no(nt, 'ShaderNodeTexImage', image=img(trugo, False)); nt.links.new(mp.outputs[0], t.inputs[0]); mr = no(nt, 'ShaderNodeMapRange'); mr.inputs[3].default_value = rug * .7; mr.inputs[4].default_value = min(1, rug * 1.35); nt.links.new(t.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs['Roughness'])
    if normal:
        t = no(nt, 'ShaderNodeTexImage', image=img(normal, False)); nt.links.new(mp.outputs[0], t.inputs[0]); n = no(nt, 'ShaderNodeNormalMap', uv_map='UV'); n.inputs['Strength'].default_value = relevo; nt.links.new(t.outputs[0], n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    if alt:
        t = no(nt, 'ShaderNodeTexImage', image=img(alt, False)); nt.links.new(mp.outputs[0], t.inputs[0]); n = no(nt, 'ShaderNodeBump'); n.inputs['Strength'].default_value = relevo; n.inputs['Distance'].default_value = relevo_d; nt.links.new(t.outputs[0], n.inputs['Height']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    if grao:                                                # tinta de rolo: casca de laranja bem leve
        tc = no(nt, 'ShaderNodeTexCoord'); n1 = no(nt, 'ShaderNodeTexNoise', Scale=grao[0], Detail=3.0); n2 = no(nt, 'ShaderNodeBump'); n2.inputs['Strength'].default_value = grao[1]; n2.inputs['Distance'].default_value = .0015; nt.links.new(tc.outputs['Object'], n1.inputs['Vector']); nt.links.new(n1.outputs[0], n2.inputs['Height']); nt.links.new(n2.outputs[0], b.inputs['Normal'])
        n3 = no(nt, 'ShaderNodeTexNoise', Scale=1.3, Detail=5.0); mr = no(nt, 'ShaderNodeMapRange'); mr.inputs[3].default_value = .955; mr.inputs[4].default_value = 1.045; h = no(nt, 'ShaderNodeHueSaturation'); h.inputs['Color'].default_value = lin(cor); nt.links.new(tc.outputs['Object'], n3.inputs['Vector']); nt.links.new(n3.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], h.inputs['Value']); nt.links.new(h.outputs[0], b.inputs['Base Color'])
    return m
def emissor(nome, cor, forca):
    m = D.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .02, .02, 1); b.inputs['Emission Color'].default_value = lin(cor); b.inputs['Emission Strength'].default_value = forca; return m
# ------------------------------------------------------------ peças
PASTA = {}
def colecao(n):
    if n not in PASTA: PASTA[n] = D.collections.new(n); C.scene.collection.children.link(PASTA[n])
    return PASTA[n]
ATUAL = ['quarto']; PAI = [None]
def obj(nome, me, m=None, liso=False):
    o = D.objects.new(nome, me); colecao(ATUAL[0]).objects.link(o); o['tom'] = RND.random()
    if m: me.materials.append(m)
    if liso: me.shade_smooth()
    if PAI[0]: o.parent = PAI[0]
    return o
def caixa(nome, c, s, m, grao='x', bisel=.003, seg=2, giro=(0, 0, 0), tabua=False):
    """tábua com cantos boleados; UV em metros com o veio (U) no eixo `grao` e um pedaço diferente da textura em cada peça."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    b = min(bisel, min(s) * .45)
    if b > 0: bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=b, segments=seg, profile=.6, affect='EDGES', clamp_overlap=True)
    uv = bm.loops.layers.uv.new('UV'); g = 'xyz'.index(grao); ou = RND.random() * 3; larg = sorted((s[i] for i in range(3) if i != g))[1]; ov = ((RND.randrange(10) + .5) * .098 + .004) if larg < .097 else RND.random() * 3
    for f in bm.faces:
        n = f.normal; eixo = max(range(3), key=lambda i: abs(n[i])); r = [i for i in range(3) if i != eixo]
        iu, iv = (g, [i for i in r if i != g][0]) if eixo != g else (r[0], r[1])
        for l in f.loops: p = l.vert.co; l[uv].uv = (p[iu] + ou, p[iv] + ov) if eixo != g else (p[iu] * .3 + ou, p[iv] + ov)
    for f in bm.faces: f.smooth = True
    me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); o = obj(nome, me, m); o.location = c; o.rotation_euler = giro
    w = o.modifiers.new('n', 'WEIGHTED_NORMAL'); w.keep_sharp = True; return o
def torno(nome, perfil, m, seg=48, loc=(0, 0, 0), rot=(0, 0, 0), liso=True):
    """perfil [(raio, z)...] girado em volta de Z."""
    bm = bmesh.new(); L = []; uv = bm.loops.layers.uv.new('UV')
    for r, z in perfil: L.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)] if r > 1e-6 else [bm.verts.new((0, 0, z))])
    for i, (a, b) in enumerate(zip(L, L[1:])):
        for k in range(seg):
            k2 = (k + 1) % seg; f = None
            if len(a) > 1 and len(b) > 1: f = bm.faces.new((a[k], a[k2], b[k2], b[k]))
            elif len(a) > 1: f = bm.faces.new((a[k], a[k2], b[0]))
            elif len(b) > 1: f = bm.faces.new((a[0], b[k2], b[k]))
            if f:
                f.smooth = liso
                for l in f.loops: l[uv].uv = (k / seg * .3, i * .03)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); o = obj(nome, me, m); o.location = loc; o.rotation_euler = rot
    return o
def tubo(nome, pts, r, m, res=10, ciclico=False):
    cu = D.curves.new(nome, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.resolution_u = res; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1); sp.use_cyclic_u = ciclico
    for b, p in zip(sp.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    o = D.objects.new(nome, cu); colecao(ATUAL[0]).objects.link(o); cu.materials.append(m)
    if PAI[0]: o.parent = PAI[0]
    return o
def vazio(nome, loc=(0, 0, 0), rot=(0, 0, 0)): o = D.objects.new(nome, None); colecao(ATUAL[0]).objects.link(o); o.location = loc; o.rotation_euler = rot; o.empty_display_size = .1; return o
def plano(nome, pts, m, uv=None):
    me = D.meshes.new(nome); me.from_pydata(pts, [], [tuple(range(len(pts)))]); u = me.uv_layers.new(name='UV')
    for l in me.loops: u.data[l.index].uv = (uv or [(p[0], p[1]) for p in pts])[l.vertex_index]
    return obj(nome, me, m)
# ------------------------------------------------------------ montagem
def materiais(T):
    P = BIB + '/polyhaven/textura/'; cp, lf, li, cj = [P + f'{n}/{n}_' for n in ('coated_pine_02', 'laminate_floor_03', 'rough_linen', 'cotton_jersey')]; M = {}
    M['parede'] = mat('parede', (174, 194, 205), .62, grao=(260, .10), spec=.35); M['teto'] = mat('teto', (232, 230, 226), .8, grao=(180, .10), spec=.2); M['branco'] = mat('tinta_branca', (236, 234, 228), .32, spec=.45); M['vao'] = mat('parede_vao', (150, 170, 182), .7, grao=(260, .1), spec=.3); M['corredor'] = mat('parede_corredor', (92, 106, 116), .8, grao=(260, .1), spec=.2)
    M['piso'] = mat('piso', rug=.36, tex=T + 'piso.jpg', trugo=lf + 'rough_2k.jpg', normal=lf + 'nor_gl_2k.jpg', escala=2.08, relevo=.55, spec=.45)
    M['pinho'] = mat('pinho', rug=.42, tex=T + 'pinho.jpg', trugo=cp + 'rough_2k.jpg', normal=cp + 'nor_gl_2k.jpg', escala=1.05, relevo=.35, spec=.45, var=.07); M['pinho'].node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .12; M['pinho'].node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value = .22
    M['aco'] = mat('aco_escovado', (178, 174, 166), .32, 1); M['aco2'] = mat('aco_interno', (240, 238, 230), .4); M['latao'] = mat('latao', (150, 128, 96), .35, 1); M['preto'] = mat('plastico_preto', (18, 18, 20), .38); M['cabo'] = mat('cabo', (10, 10, 12), .5); M['tomada'] = mat('tomada', (226, 220, 206), .35); M['bomba'] = mat('vidro_fosco', (250, 246, 236), .3)
    M['colcha'] = mat('colcha', rug=.85, tex=T + 'colcha.jpg', alt=T + 'colcha_alt.jpg', escala=.36, relevo=.25, relevo_d=.0006, spec=.25, brilho=.12); M['vichy'] = mat('vichy', rug=.85, tex=T + 'vichy.jpg', alt=T + 'vichy_alt.jpg', escala=.072, relevo=.25, relevo_d=.0005, spec=.25, brilho=.12)
    M['lencol'] = mat('lencol', (232, 231, 228), .85, normal=cj + 'nor_gl_1k.jpg', escala=.12, relevo=.25, spec=.25, brilho=.15); M['linho'] = mat('linho_azul', (90, 112, 134), .9, normal=li + 'nor_gl_1k.jpg', escala=.2, relevo=.8, spec=.25, brilho=.2); M['manta'] = mat('manta', rug=.95, tex=T + 'manta.jpg', alt=T + 'manta_alt.jpg', escala=(1.0, .9), relevo=.6, relevo_d=.0016, spec=.2, brilho=.5)
    M['tapete'] = mat('tapete', rug=.95, tex=T + 'tapete.jpg', alt=T + 'tapete_alt.jpg', escala=(1.7, 1.02), relevo=.9, relevo_d=.004, spec=.15, brilho=.3); M['franja'] = mat('franja', (206, 196, 180), .95, brilho=.3)
    M['poster'] = mat('poster', rug=.35, tex=T + 'poster.jpg'); M['passe'] = mat('passe_partout', (238, 236, 230), .8); M['caderno'] = mat('caderno', rug=.75, tex=T + 'caderno3.jpg', spec=.3); [setattr(img(T + f'caderno{n}.jpg'), 'use_fake_user', True) for n in (0, 1, 3, 5, 7)]; M['papel'] = mat('papel', (240, 237, 226), .85); M['livros'] = mat('livros', rug=.42, tex=T + 'livros.jpg'); M['lapis'] = mat('lapis', (214, 140, 40), .35); M['lapis2'] = mat('lapis_azul', (30, 44, 96), .35); M['ponta'] = mat('madeira_ponta', (222, 186, 140), .6); M['grafite'] = mat('grafite', (40, 40, 44), .35); M['tela'] = mat('tela_metal', (22, 24, 28), .4, .6)
    v = D.materials.new('vidro'); v.use_nodes = True; nt = v.node_tree; nt.nodes.clear(); out = no(nt, 'ShaderNodeOutputMaterial'); mx = no(nt, 'ShaderNodeMixShader'); tr = no(nt, 'ShaderNodeBsdfTransparent'); gl = no(nt, 'ShaderNodeBsdfGlossy', Roughness=.0); lw = no(nt, 'ShaderNodeFresnel', IOR=1.45); nt.links.new(lw.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0]); M['vidro'] = v
    return M
def estrutura(M):
    ATUAL[0] = 'estrutura'; e = .14; P = M['parede']
    def bl(n, x0, x1, y0, y1, z0, z1, m): return caixa(n, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m, bisel=0)
    vao0, vao1, vaoh, vaod = 2.36, X1, 2.10, .95; px0, px1, ph, cf = 1.15, 1.95, 2.03, 7.25         # porta e fundo do corredor
    piso = plano('piso', [(X0 - e, Y0 - e, 0), (X1 + e, Y0 - e, 0), (X1 + e, cf + .1, 0), (X0 - e, cf + .1, 0)], M['piso'])
    bl('teto', X0 - e, X1 + e, Y0 - e, Y1 + e, ALT, ALT + e, M['teto']); bl('par_esq', X0 - e, X0, Y0 - e, Y1 + e, 0, ALT, P); bl('par_frente', X0, X1, Y0 - e, Y0, 0, ALT, P)
    bl('par_fundo', X0, px0, Y1, Y1 + e, 0, ALT, P); bl('par_fundo3', px1, vao0, Y1, Y1 + e, 0, ALT, P); bl('par_fundo4', px0, px1, Y1, Y1 + e, ph, ALT, P); bl('par_fundo2', vao0, X1, Y1, Y1 + e, vaoh, ALT, P); V = M['vao']
    bl('vao_esq', vao0 - .1, vao0, Y1 + .0, Y1 + vaod, 0, ALT, V); bl('vao_dir', X1, X1 + e, Y1, Y1 + vaod, 0, ALT, V); bl('vao_fundo', vao0 - .1, X1 + e, Y1 + vaod, Y1 + vaod + e, 0, ALT, V); bl('vao_teto', vao0 - .1, X1 + e, Y1 + e, Y1 + vaod, vaoh, vaoh + .1, V)
    jy0, jy1, jz0, jz1 = .80, 2.02, .60, 2.08                                                     # vão da janela na parede direita
    bl('par_dir1', X1, X1 + e, Y0 - e, jy0, 0, ALT, P); bl('par_dir2', X1, X1 + e, jy1, Y1 + e, 0, ALT, P); bl('par_dir3', X1, X1 + e, jy0, jy1, 0, jz0, P); bl('par_dir4', X1, X1 + e, jy0, jy1, jz1, ALT, P)
    W = M['branco']
    for a, b, c, d in ((px0, px0 + .003, 0, ph), (px1 - .003, px1, 0, ph), (px0, px1, ph - .003, ph)): bl('forro_porta', a, b, Y1 + .004, Y1 + e, c, d, W)
    K = M['corredor']; cy = Y1 + e; bl('cor_dentro', X0 - .1, px0, cy, cy + .004, 0, ALT, K); bl('cor_dentro2', px1, vao0 - .1, cy, cy + .004, 0, ALT, K); bl('cor_dentro3', px0, px1, cy, cy + .004, ph, ALT, K)
    bl('cor_fundo', X0 - .1, vao0 + .1, cf, cf + .1, 0, ALT, K); bl('cor_esq', X0 - .2, X0 - .1, cy, cf + .1, 0, ALT, K); bl('cor_dir', vao0 - .1, vao0, Y1 + vaod, cf + .1, 0, ALT, K); bl('cor_teto', X0 - .2, vao0 + .1, cy, cf + .1, ALT, ALT + .1, K)
    def rodape(p0, p1, n):                                                                          # p0->p1 ao longo da parede; n = para dentro do quarto
        p0, p1, n = Vector(p0), Vector(p1), Vector(n); c = (p0 + p1) / 2; L = (p1 - p0).length; ax = abs(p1.x - p0.x) > abs(p1.y - p0.y)
        for h, z, t in ((.105, .0525, .016), (.026, .117, .011), (.012, .006, .024)): q = c + n * t / 2; caixa('rodape', (q.x, q.y, z), (L, t, h) if ax else (t, L, h), W, 'x' if ax else 'y', .004)
    rodape((X0, Y0), (X0, Y1), (1, 0)); rodape((X0, Y0), (X1, Y0), (0, 1)); rodape((X1, Y0), (X1, Y1 + vaod), (-1, 0)); rodape((X0, Y1), (1.065, Y1), (0, -1)); rodape((2.035, Y1), (vao0, Y1), (0, -1)); rodape((vao0, Y1), (vao0, Y1 + vaod), (1, 0)); rodape((vao0, Y1 + vaod), (X1, Y1 + vaod), (0, -1))
    # porta de dois painéis
    pc = (px0 + px1) / 2
    for x in (px0 - .045, px1 + .045):
        caixa('guarnicao', (x, Y1 - .009, ph / 2 + .009), (.078, .018, ph + .018), W, 'z', .004); caixa('guarnicao2', (x + (.03 if x < pc else -.03) * -1, Y1 - .014, ph / 2 + .035), (.018, .028, ph + .07), W, 'z', .005)
    caixa('guarnicao', (pc, Y1 - .009, ph + .058), (px1 - px0 + .168, .018, .078), W, 'x', .004); caixa('guarnicao2', (pc, Y1 - .014, ph + .088), (px1 - px0 + .168, .028, .018), W, 'x', .005)
    piv = vazio('porta_piv', (px1, Y1 - .006, 0)); PAI[0] = piv; lx = px0 - px1; q = lambda x: x - px1
    caixa('porta', (lx / 2, .012, ph / 2 + .004), (px1 - px0 - .006, .02, ph - .008), W, 'z', .002)
    for z0, z1 in ((0, .20), (.86, 1.02), (1.90, ph)): caixa('trav', (lx / 2, -.004, (z0 + z1) / 2), (px1 - px0 - .006, .014, z1 - z0 - .001), W, 'x', .0035)
    for x in (px0 + .06, px1 - .06): caixa('mont', (q(x), -.004, ph / 2), (.115, .0142, ph - .008), W, 'z', .0035)
    for z0, z1 in ((.20, .86), (1.02, 1.90)): caixa('painel', (lx / 2, -.001, (z0 + z1) / 2), (px1 - px0 - .30, .016, z1 - z0 - .07), W, 'z', .012, 3)
    mz = .98; torno('espelho', [(0, 0), (.030, 0), (.030, .004), (.024, .009), (.012, .011), (.011, .030), (.018, .036), (.0275, .046), (.0295, .056), (.026, .066), (.014, .0715), (0, .072)], M['aco'], loc=(q(px0 + .062), -.011, mz), rot=(math.pi / 2, 0, 0))
    torno('cilindro', [(0, 0), (.0165, 0), (.0165, .006), (.0145, .009), (.006, .0095), (0, .0095)], M['aco'], loc=(q(px0 + .062), -.011, mz - .095), rot=(math.pi / 2, 0, 0)); caixa('fenda', (q(px0 + .062), -.0208, mz - .095), (.0022, .0014, .0105), M['preto'], 'z', 0)
    for z in (.22, 1.02, 1.80): caixa('dobradica', (.004, -.009, z), (.013, .013, .088), M['aco'], 'z', .005)
    PAI[0] = None
    # janela de guilhotina: marco, peitoril, duas folhas com pinázios, vidro e persiana recolhida
    yc, zc = (jy0 + jy1) / 2, (jz0 + jz1) / 2; g = .085
    for y in (jy0 - g / 2 + .008, jy1 + g / 2 - .008): caixa('jguar', (X1 - .010, y, zc + .0045), (.020, g, jz1 - jz0 + .008), W, 'z', .004); caixa('jguar2', (X1 - .016, y + (g / 2 - .01) * (-1 if y < yc else 1), zc + .02), (.032, .02, jz1 - jz0 + .10), W, 'z', .005)
    caixa('jguar', (X1 - .010, yc, jz1 + g / 2 + .01), (.020, jy1 - jy0 + 2 * g - .016, g), W, 'y', .004); caixa('jguar2', (X1 - .017, yc, jz1 + g + .004), (.034, jy1 - jy0 + 2 * g + .004, .02), W, 'y', .005)
    caixa('peitoril', (X1 - .035, yc, jz0 - .008), (.115, jy1 - jy0 + 2 * g + .05, .03), W, 'y', .009, 3); caixa('avental', (X1 - .009, yc, jz0 - .06), (.018, jy1 - jy0 + 2 * g - .016, .075), W, 'y', .004)
    for y in (jy0 + .012, jy1 - .012): caixa('jmarco', (X1 + e / 2, y, zc), (e, .024, jz1 - jz0), W, 'z', .001)
    for z in (jz0 + .012, jz1 - .012): caixa('jmarco', (X1 + e / 2, yc, z), (e, jy1 - jy0, .024), W, 'y', .001)
    L = jy1 - jy0 - .048; meio = zc + .0
    for x, z0, z1 in ((X1 + .040, jz0 + .024, meio + .018), (X1 + .078, meio - .018, jz1 - .024)):
        h = z1 - z0; zz = (z0 + z1) / 2
        for y in (yc - L / 2 + .021, yc + L / 2 - .021): caixa('folha', (x, y, zz), (.034, .042, h), W, 'z', .003)
        for z, a in ((z0 + .026, .052), (z1 - .018, .036)): caixa('folha', (x, yc, z), (.034, L, a), W, 'y', .003)
        for k in (1, 2): caixa('pinazio', (x, yc - L / 2 + L * k / 3, zz), (.020, .018, h), W, 'z', .003)
        caixa('pinazio', (x, yc, zz + .008), (.020, L, .018), W, 'y', .003); caixa('vidro', (x, yc, zz), (.003, L - .06, h - .07), M['vidro'], 'y', 0)
    torno('trinco', [(0, 0), (.016, 0), (.016, .006), (.010, .012), (.010, .018), (0, .02)], M['aco'], loc=(X1 + .036, yc, meio + .020))
    for k in range(17): caixa('persiana', (X1 + .012, yc, jz1 - .066 - k * .0125), (.0245, L + .01, .0012), W, 'y', .0004, 1, giro=(RND.uniform(-.004, .004), .20 + RND.uniform(-.05, .05), 0))
    caixa('persiana_cx', (X1 + .012, yc, jz1 - .040), (.030, L + .016, .036), W, 'y', .004); caixa('persiana_base', (X1 + .012, yc, jz1 - .066 - 17 * .0125 - .006), (.028, L + .012, .014), W, 'y', .004)
    for y in (yc - .45, yc + .45): tubo('persiana_fio', [(X1 + .006, y, jz1 - .05), (X1 + .006, y, jz1 - .28)], .0008, W)
    tubo('persiana_cordao', [(X1 - .002, jy1 - .06, jz1 - .06), (X1 - .003, jy1 - .061, jz1 - .4), (X1 - .002, jy1 - .06, jz1 - .72)], .0012, W); torno('persiana_pingo', [(0, 0), (.006, .002), (.005, .02), (.002, .028), (0, .028)], W, 16, (X1 - .002, jy1 - .06, jz1 - .745))
    # tomadas, interruptor e grade de ar no piso
    for (x, y, z), eixo in (((X1 - .003, 2.62, .34), 'x'), ((.98, Y1 - .003, 1.12), 'y')):
        s = (.006, .072, .116) if eixo == 'x' else (.072, .006, .116); caixa('espelho_el', (x, y, z), s, M['tomada'], 'z', .003)
        for d in (-.02, .02) if eixo == 'x' else (0,): caixa('furo', (x - .003, y, z + d), (.003, .026, .028), M['branco'], 'z', .002) if eixo == 'x' else caixa('tecla', (x, y - .004, z), (.012, .012, .028), M['branco'], 'z', .003)
    gx, gy = 2.66, 1.18; caixa('grade', (gx, gy, .003), (.125, .33, .006), M['latao'], 'y', .002)
    for k in range(20): caixa('grade_f', (gx, gy - .142 + k * .015, .0063), (.096, .006, .0012), M['preto'], 'x', 0)
def puxador(M, p, eixo): 
    rot = {'-x': (0, -math.pi / 2, 0), '-y': (math.pi / 2, 0, 0)}[eixo]; o = torno('puxador', [(0, 0), (.009, 0), (.0075, .008), (.0085, .013), (.0145, .019), (.0165, .025), (.0135, .031), (0, .0335)], M['pinho'], 32, p, rot); return o
def cama(M):
    ATUAL[0] = 'cama'; P = M['pinho']; yb, yf, xh, xp = 2.34 + CAMA_DY, 3.34 + CAMA_DY, X0 + .035, 1.36; yc = (yb + yf) / 2
    for y in (yb + .03, yf - .03): caixa('pe_cab', (xh + .03, y, .46), (.055, .055, .92), P, 'z', .005); caixa('pe_pe', (xp - .03, y, .17), (.055, .055, .34), P, 'z', .005)
    caixa('cab_topo', (xh + .03, yc, .935), (.078, yf - yb + .05, .034), P, 'y', .007, 3); caixa('cab_trav', (xh + .03, yc, .865), (.030, yf - yb - .09, .10), P, 'y', .003); caixa('cab_trav2', (xh + .03, yc, .36), (.030, yf - yb - .09, .12), P, 'y', .003)
    for k in range(11): caixa('cab_ripa', (xh + .03, yb + .105 + k * (yf - yb - .21) / 10, .62), (.014, .042, .44), P, 'z', .003)
    for y in (yb + .014, yf - .014): caixa('lateral', ((xh + xp) / 2, y, .255), (xp - xh - .10, .028, .15), P, 'x', .004)
    caixa('pe_trav', (xp - .03, yc, .255), (.030, yf - yb - .09, .15), P, 'y', .004)
    for k in range(9): caixa('estrado', (xh + .16 + k * .21, yc, .30), (.07, yf - yb - .06, .018), P, 'y', .002)
    torno('parafuso', [(0, 0), (.011, 0), (.010, .003), (.004, .004), (0, .002)], M['aco'], 24, (xh + .03, yb + .0022, .80), (math.pi / 2, 0, 0))
def criado(M):
    ATUAL[0] = 'criado'; P = M['pinho']; x0, x1, y0, y1, h = X0 + .03, X0 + .47, 3.76, 4.20, .60; xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
    caixa('cr_tampo', (xc, yc, h - .012), (x1 - x0 + .03, y1 - y0 + .03, .024), P, 'y', .005, 3)
    for x in (x0 + .02, x1 - .02):
        for y in (y0 + .02, y1 - .02): caixa('cr_pe', (x, y, (h - .024) / 2), (.036, .036, h - .024), P, 'z', .004)
    for y in (y0 + .013, y1 - .013): caixa('cr_lado', (xc, y, .47), (x1 - x0 - .07, .016, .20), P, 'x', .002)
    caixa('cr_fundo', (x0 + .013, yc, .47), (.016, y1 - y0 - .07, .20), P, 'y', .002); caixa('cr_prat', (xc, yc, .16), (x1 - x0 - .03, y1 - y0 - .03, .018), P, 'y', .002); caixa('cr_gav', (x1 - .012, yc, .475), (.020, y1 - y0 - .082, .165), P, 'y', .004); puxador(M, (x1 - .002, yc, .475), '-x').rotation_euler = (0, math.pi / 2, 0)
def guarda_roupa(M):
    ATUAL[0] = 'guarda_roupa'; P = M['pinho']; xf, xt, y0, y1, h = 2.555, X1 - .015, 3.55, 4.45, 1.76; yc = (y0 + y1) / 2; xc = (xf + xt) / 2
    for y, s in ((y0, 1), (y1, -1)):                                                              # laterais de tábuas coladas com moldura
        for k in range(5): w = (xt - xf - .02) / 5; caixa('gr_lat', (xf + .02 + w * (k + .5), y + s * .010, h / 2 + .03), (w - .0006, .020, h - .06), P, 'z', .0012, 1)
    caixa('gr_costa', (xt - .006, yc, h / 2), (.010, y1 - y0 - .04, h - .08), P, 'z', 0); caixa('gr_base', (xc, yc, .10), (xt - xf - .02, y1 - y0 - .04, .018), P, 'y', 0)
    caixa('gr_cimalha', (xc - .012, yc, h + .012), (xt - xf + .055, y1 - y0 + .065, .026), P, 'y', .010, 4); caixa('gr_cim2', (xc - .006, yc, h - .010), (xt - xf + .030, y1 - y0 + .035, .020), P, 'y', .006, 3); caixa('gr_testeira', (xf + .010, yc, h - .045), (.020, y1 - y0 - .05, .052), P, 'y', .002)
    for y in (y0 + .024, y1 - .024): caixa('gr_mont', (xf + .010, y, h / 2 + .0), (.022, .048, h - .02), P, 'z', .003)
    caixa('gr_trav', (xf + .010, yc, .495), (.020, y1 - y0 - .09, .030), P, 'y', .002); caixa('gr_rod', (xf + .010, yc, .068), (.020, y1 - y0 - .09, .058), P, 'y', .003)
    for y0d, y1d, lado in ((y0 + .050, yc - .0015, 1), (yc + .0015, y1 - .050, -1)):
        z0, z1 = .512, h - .074; w = y1d - y0d; ym = (y0d + y1d) / 2; x = xf - .002
        for y in (y0d + .034, y1d - .034): caixa('gr_pm', (x, y, (z0 + z1) / 2), (.022, .068, z1 - z0), P, 'z', .003)
        for z, a in ((z0 + .045, .09), (z1 - .040, .08), ((z0 + z1) / 2 + .02, .075)): caixa('gr_pt', (x, ym, z), (.022, w - .136, a), P, 'y', .003)
        for za, zb in ((z0 + .09, (z0 + z1) / 2 - .0175), ((z0 + z1) / 2 + .0575, z1 - .08)):
            for k in range(3): ww = (w - .132) / 3; caixa('gr_alm', (x + .006, y0d + .066 + ww * (k + .5), (za + zb) / 2), (.010, ww - .0004, zb - za + .008), P, 'z', .0008, 1)
        puxador(M, (x - .011, (y1d if lado > 0 else y0d) - lado * .034, .98), '-x')
    for z0, z1 in ((.102, .286), (.294, .478)):
        caixa('gr_gav', (xf - .001, yc, (z0 + z1) / 2), (.022, y1 - y0 - .104, z1 - z0), P, 'y', .005, 3)
        for y in (yc - .22, yc + .22): puxador(M, (xf - .012, y, (z0 + z1) / 2), '-x')
def mesa(M):
    ATUAL[0] = 'mesa'; P = M['pinho']; xf, xt, y0, y1, h = 2.40, X1 - .02, 2.08, 3.28, .715; xc, yc = (xf + xt) / 2, (y0 + y1) / 2
    for k in range(6): w = (xt - xf + .03) / 6; caixa('ms_tampo', (xf - .02 + w * (k + .5), yc, h - .0125), (w - .0003, y1 - y0 + .04, .025), P, 'y', .0016 if 0 < k < 5 else .004, 2)
    for x in (xf + .026, xt - .026): caixa('ms_pe', (x, y0 + .026, (h - .025) / 2), (.052, .052, h - .025), P, 'z', .004)
    yp = y1 - .42                                                                                  # gaveteiro no fundo, gavetão no meio
    caixa('ms_saia', (xc, y0 + .024, h - .085), (xt - xf - .10, .020, .12), P, 'x', .002); caixa('ms_trav', (xc, y0 + .026, .13), (xt - xf - .10, .026, .045), P, 'x', .004); caixa('ms_trav2', (xt - .04, (y0 + yp) / 2, .13), (.026, yp - y0 - .05, .045), P, 'y', .004); caixa('ms_costa', (xt - .012, (y0 + yp) / 2, h - .10), (.016, yp - y0 - .05, .15), P, 'y', .002)
    for y in (yp + .011, y1 - .011): 
        for k in range(4): w = (xt - xf - .012) / 4; caixa('ms_lat', (xf + .006 + w * (k + .5), y, (h - .025) / 2 + .02), (w - .0004, .020, h - .065), P, 'z', .001, 1)
    for x, y in ((xf + .02, yp + .02), (xf + .02, y1 - .02), (xt - .02, yp + .02), (xt - .02, y1 - .02)): caixa('ms_pezinho', (x, y, .03), (.045, .045, .06), P, 'z', .004)
    caixa('ms_fundo_g', (xc, (yp + y1) / 2, .068), (xt - xf - .01, y1 - yp - .02, .016), P, 'y', 0)
    for z0, z1 in ((.078, .285), (.292, .485), (.492, .684)): caixa('ms_gav', (xf + .004, (yp + y1) / 2, (z0 + z1) / 2), (.022, y1 - yp - .046, z1 - z0), P, 'y', .005, 3); puxador(M, (xf - .007, (yp + y1) / 2, (z0 + z1) / 2), '-x')
    caixa('ms_gavetao', (xf + .008, (y0 + yp) / 2 + .02, h - .088), (.022, yp - y0 - .072, .104), P, 'y', .005, 3); puxador(M, (xf - .003, (y0 + yp) / 2 + .02, h - .088), '-x')
def cadeira(M, loc=(2.27, 2.42, 0), giro=0.0):
    """encosto para -X (quem senta olha para +X, para a mesa)."""
    ATUAL[0] = 'cadeira'; P = M['pinho']; piv = vazio('cadeira_piv', loc, (0, 0, giro)); PAI[0] = piv; hs, w, d = .43, .42, .40
    caixa('cd_assento', (.0, 0, hs - .011), (d, w, .022), P, 'x', .007, 3)
    for y in (-w / 2 + .03, w / 2 - .03):
        caixa('cd_pef', (d / 2 - .03, y, (hs - .02) / 2), (.036, .036, hs - .02), P, 'z', .004); o = caixa('cd_pet', (-d / 2 + .025, y, (hs - .02) / 2), (.036, .034, hs - .0), P, 'z', .004, giro=(0, .05, 0)); caixa('cd_mont', (-d / 2 - .012, y, hs + .235), (.030, .040, .50), P, 'z', .006, 3, giro=(0, -.16, 0))
        caixa('cd_trv', (0, y, .17), (d - .08, .020, .032), P, 'x', .003); caixa('cd_saia', (0, y, hs - .055), (d - .08, .018, .060), P, 'x', .002)
    caixa('cd_trv2', (0, 0, .17), (.032, w - .06, .020), P, 'y', .003); caixa('cd_saia2', (d / 2 - .03, 0, hs - .055), (.018, w - .09, .060), P, 'y', .002); caixa('cd_topo', (-d / 2 - .047, 0, hs + .445), (.022, w - .06, .105), P, 'y', .008, 3, giro=(0, -.16, 0)); caixa('cd_base', (-d / 2 + .012, 0, hs + .055), (.018, w - .09, .045), P, 'y', .004, giro=(0, -.16, 0))
    for k in range(5): caixa('cd_ripa', (-d / 2 - .017, -.13 + k * .065, hs + .235), (.012, .034, .36), P, 'z', .004, giro=(0, -.16, 0))
    PAI[0] = None; return piv
def luminaria(M, nome, loc, giro, forca=0.0, alt=.36):
    """base redonda, haste em dois braços e cúpula de aço; a luz sai da lâmpada dentro da cúpula. `luz_<nome>`: objeto com a propriedade 'forca'."""
    ATUAL[0] = 'luminarias'; A = M['aco']; piv = vazio('lum_' + nome, loc, (0, 0, giro)); PAI[0] = piv; torno('lm_base', [(0, 0), (.072, 0), (.074, .004), (.072, .012), (.060, .017), (.012, .020), (.010, .034), (0, .034)], A)
    c, t = Vector((-.10, 0, alt * .70)), Vector((.055, 0, alt)); p0 = Vector((0, 0, .03))
    for a, b in ((p0, c), (c, t)): tubo('lm_haste', [a, (a + b) / 2, b], .0052, A)
    for p in (p0, c, t): torno('lm_junta', [(0, -.012), (.0105, -.012), (.0115, 0), (.0105, .012), (0, .012)], A, 24, p, (math.pi / 2, 0, 0))
    cp = vazio('cupula_' + nome, t); cp.parent = piv; cp.rotation_euler = (0, math.radians(-24), 0); PAI[0] = cp
    f = [(.0, .036), (.018, .036), (.022, .030), (.022, .0), (.030, -.012), (.050, -.026), (.066, -.048), (.075, -.078), (.078, -.100)]; torno('lm_cupula', f + [(.0765, -.100)], A, 64); torno('lm_dentro', [(r - .0012, z - .001) for r, z in f[3:]], M['aco2'], 64)
    lam = emissor('lampada_' + nome, (255, 214, 160), 0.0); b = torno('lm_lampada', [(0, .0), (.013, -.004), (.014, -.022), (.026, -.044), (.030, -.062), (.024, -.080), (.010, -.089), (0, -.090)], lam, 32)
    L = D.lights.new('luz_' + nome, 'SPOT'); L.color = (1, .74, .46); L.energy = 0; L.shadow_soft_size = .026; L.spot_size = math.radians(150); L.spot_blend = .6; lo = D.objects.new('luz_' + nome, L); colecao(ATUAL[0]).objects.link(lo); lo.parent = cp; lo.location = (0, 0, -.094); PAI[0] = None; return piv
def acende(nome, w): D.lights['luz_' + nome].energy = w; D.materials['lampada_' + nome].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = w * 1.6
def livro(M, k, c, giro=(0, 0, 0), s=(.15, .025, .22), nome='livro'):
    """em pé: largura X (corte da frente em +X), espessura Y, altura Z, lombada em -X; k = desenho do atlas."""
    piv = vazio(nome, c, giro); PAI[0] = piv; cx, cy = k % 4, 1 - k // 4; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UV'); e = .0024; w, t, h = s
    def face(p, u): f = bm.faces.new([bm.verts.new(q) for q in p]); [setattr(l[uv], 'uv', ((cx + a / 512) / 4, (cy + 1 - b / 1024) / 2)) for l, (a, b) in zip(f.loops, u)]
    for y, n in ((-t / 2, 1), (t / 2, -1)):                                                         # capas (com espessura)
        p = [(0, y, 0), (w, y, 0), (w, y, h), (0, y, h)]; u = [(4, 1016), (396, 1016), (396, 8), (4, 8)]; p, u = (p, u) if n > 0 else (p[::-1], [(396, 1016), (4, 1016), (4, 8), (396, 8)][::-1]); face(p, u); y2 = y + n * e; q = [(0, y2, 0), (w, y2, 0), (w, y2, h), (0, y2, h)]; face(q[::-1] if n > 0 else q, [(30, 700)] * 4)
        for a, b in (((0, 0), (w, 0)), ((w, 0), (w, h)), ((w, h), (0, h))): face([(a[0], y, a[1]), (a[0], y2, a[1]), (b[0], y2, b[1]), (b[0], y, b[1])], [(30, 700)] * 4)
    N = 8; L = [(-.004 * math.sin(math.pi * i / N) * 2.0, -t / 2 + t * i / N) for i in range(N + 1)]
    for i in range(N): (x0, y0), (x1, y1) = L[i], L[i + 1]; a, b = 410 + 96 * i / N, 410 + 96 * (i + 1) / N; face([(x1, y1, 0), (x0, y0, 0), (x0, y0, h), (x1, y1, h)], [(b, 1016), (a, 1016), (a, 8), (b, 8)])
    me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); obj(nome + '_capa', me, M['livros']); caixa(nome + '_miolo', (w / 2 - .002, 0, h / 2), (w - .008, t - 2 * e - .0004, h - .008), M['papel'], 'z', .0006, 1); PAI[0] = None; return piv
def caderno(M, loc, giro):
    ATUAL[0] = 'mesa'; piv = vazio('caderno', loc, (0, 0, giro)); PAI[0] = piv; nx, ny, W, H = 48, 8, .36, .2475; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UV'); G = []
    for i in range(nx + 1):
        u = i / nx; d = abs(u - .5) * 2; z = .0045 + .011 * (1 - math.exp(-d * 9)) * (1 - .55 * d ** 2.2); G.append([bm.verts.new(((u - .5) * W * (1 - .012 * (1 - d)), (j / ny - .5) * H, z + (.0006 * math.sin(j * 1.7 + i * .2)) * d)) for j in range(ny + 1)])
    for i in range(nx):
        for j in range(ny):
            f = bm.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1])); f.smooth = True
            for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[uv].uv = (a / nx, b / ny)
    me = D.meshes.new('caderno_pag'); bm.to_mesh(me); bm.free(); obj('caderno_pag', me, M['caderno'])
    for s in (-1, 1):
        for k in range(4): caixa('caderno_bloco', (s * (W / 4 + .001 + k * .0003), 0, .0035 + k * .0022), (W / 2 - .004, H - .001 - k * .0004, .0020), M['papel'], 'x', .0004, 1)
    caixa('caderno_capa', (0, 0, .0012), (W + .010, H + .008, .0024), M['lapis2'], 'x', .001); PAI[0] = None; return piv
def lapis(M, loc, giro, L=.17, m='lapis'):
    piv = vazio('lapis', loc, giro); PAI[0] = piv; torno('lapis_corpo', [(0, 0), (.0037, 0), (.0037, L)], M[m], 6, liso=False); torno('lapis_ponta', [(.0037, L), (.0011, L + .017)], M['ponta'], 24); torno('lapis_graf', [(.0011, L + .017), (0, L + .0215)], M['grafite'], 12); torno('lapis_anel', [(.0040, .010), (.0040, .022)], M['aco'], 18); torno('lapis_borr', [(0, -.004), (.0034, -.003), (.0036, .010)], M['vichy'], 18); PAI[0] = None; return piv
def objetos(M, a):
    h = .715; ATUAL[0] = 'mesa'; luminaria(M, 'mesa', (2.90, 3.12, h), math.radians(200)); ATUAL[0] = 'mesa'; y = 2.985
    for k, s in ((1, (.160, .030, .235)), (6, (.155, .024, .225)), (4, (.150, .034, .230)), (5, (.150, .022, .205)), (3, (.155, .026, .222))): y -= s[1] + .0008; livro(M, k, (3.03, y + s[1] / 2, h), (0, 0, math.pi), s)
    livro(M, 7, (3.045, y - .032, h + .002), (math.radians(11), 0, math.pi), (.135, .016, .190)); livro(M, 0, (2.90, 2.20, h + .013), (math.pi / 2, 0, math.radians(97)), (.155, .026, .220), 'livro_deitado'); livro(M, 2, (2.905, 2.205, h + .0385), (math.pi / 2, 0, math.radians(88)), (.150, .022, .205), 'livro_deitado')
    ATUAL[0] = 'mesa'; caderno(M, (2.655, 2.64, h), math.radians(-86)); lapis(M, (2.60, 2.575, h + .0195), (math.radians(90), 0, math.radians(38)), .15, 'lapis2')
    px, py = 2.92, 2.42; torno('copo_fundo', [(0, .001), (.040, .001), (.040, .004)], M['tela'], loc=(px, py, h))                                                  # porta-lápis de tela
    for z in (.004, .098): torno('copo_aro', [(.0385, z - .003), (.0415, z - .003), (.0415, z + .003), (.0385, z + .003), (.0385, z - .003)], M['tela'], loc=(px, py, h))
    for k in range(40):
        for s in (-1, 1): t0 = 2 * math.pi * k / 40; pts = [(px + .0398 * math.cos(t0 + s * j * .16), py + .0398 * math.sin(t0 + s * j * .16), h + .004 + .094 * j / 4) for j in range(5)]; cu = tubo('copo_fio', pts, .0006, M['tela'], 2); cu.data.bevel_resolution = 0
    r = random.Random(4)
    for k in range(9): t = 2 * math.pi * k / 9 + r.random() * .4; inc = r.uniform(.16, .27); rr = .022; lapis(M, (px - rr * math.cos(t), py - rr * math.sin(t), h + .006), (0, inc, t), r.uniform(.13, .17), 'lapis' if k % 3 else 'lapis2')
    luminaria(M, 'cabeceira', (X0 + .20, 4.06, .60), math.radians(-38), alt=.40); ATUAL[0] = 'criado'; livro(M, 4, (X0 + .33, 3.96, .60 + .015), (math.pi / 2, 0, math.radians(100)), (.150, .030, .215), 'livro_cab')
    # pôster HRYZ
    ATUAL[0] = 'poster'; x0, x1, z0, z1 = -.03, .46, 1.14, 1.80; y = Y1; t = .022
    for x in (x0 + t / 2, x1 - t / 2): caixa('moldura', (x, y - .013, (z0 + z1) / 2), (t, .026, z1 - z0), M['preto'], 'z', .002)
    for z in (z0 + t / 2, z1 - t / 2): caixa('moldura', ((x0 + x1) / 2, y - .013, z), (x1 - x0 - 2 * t, .026, t), M['preto'], 'x', .002)
    caixa('passe', ((x0 + x1) / 2, y - .005, (z0 + z1) / 2), (x1 - x0 - .02, .006, z1 - z0 - .02), M['passe'], 'x', 0); w, hh = (x1 - x0) * .62, (z1 - z0) * .68; xc, zc = (x0 + x1) / 2, (z0 + z1) / 2 + .004; plano('poster', [(xc - w / 2, y - .0085, zc - hh / 2), (xc + w / 2, y - .0085, zc - hh / 2), (xc + w / 2, y - .0085, zc + hh / 2), (xc - w / 2, y - .0085, zc + hh / 2)], M['poster'], [(0, 0), (1, 0), (1, 1), (0, 1)]); caixa('poster_vidro', (xc, y - .0115, zc), (x1 - x0 - .03, .001, z1 - z0 - .03), M['vidro'], 'x', 0)
    # tapete com franjas
    ATUAL[0] = 'tapete'; tx0, tx1, ty0, ty1 = .15, 1.85, .72, 1.74; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UV'); n, mm = 68, 40; G = []
    for i in range(n + 1): G.append([bm.verts.new((tx0 + (tx1 - tx0) * i / n, ty0 + (ty1 - ty0) * j / mm, .007 + .0022 * noise.noise(Vector((i * .16, j * .16, 3))) + .0015 * noise.noise(Vector((i * .5, j * .5, 7))))) for j in range(mm + 1)])
    for i in range(n):
        for j in range(mm):
            f = bm.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1])); f.smooth = True
            for l in f.loops: l[uv].uv = (l.vert.co.x - tx0, l.vert.co.y - ty0)
    me = D.meshes.new('tapete'); bm.to_mesh(me); bm.free(); o = obj('tapete', me, M['tapete']); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .008; s.offset = -1
    r = random.Random(9); cu = D.curves.new('franja', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0013; cu.bevel_resolution = 1; cu.resolution_u = 4
    for lado, x in ((-1, tx0), (1, tx1)):
        for k in range(150):
            y = ty0 + (ty1 - ty0) * (k + .5) / 150; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2); dy = r.uniform(-.012, .012); L = r.uniform(.045, .062)
            for b, (dx, ddy, z) in zip(sp.bezier_points, ((-.004, 0, .006), (L * .5, dy * .4, .0045), (L, dy, .0018))): b.co = (x + lado * dx, y + ddy, z); b.handle_left_type = b.handle_right_type = 'AUTO'
    o = D.objects.new('franja', cu); colecao('tapete').objects.link(o); cu.materials.append(M['franja'])
    if a.get('mochila') and os.path.exists(a['mochila']): mochila(a['mochila'])
def mochila(f):
    antes = set(D.objects); bpy.ops.import_scene.gltf(filepath=f); n = [o for o in D.objects if o not in antes]; ms = [o for o in n if o.type == 'MESH']; C.view_layer.update(); P = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]; mn, mx = [Vector([g(p[i] for p in P) for i in range(3)]) for g in (min, max)]; e = .44 / (mx.z - mn.z); c = (mn + mx) / 2
    piv = vazio('mochila', (2.19, 3.06, 0), (0, 0, 0)); colecao('mochila').objects.link(piv); T = Matrix.Scale(e, 4) @ Matrix.Translation((-c.x, -c.y, -mn.z))
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = piv; o.matrix_parent_inverse = Matrix(); o.matrix_basis = T @ mw
        for cl in list(o.users_collection): cl.objects.unlink(o)
        colecao('mochila').objects.link(o)
    for o in n:
        if o.type != 'MESH': D.objects.remove(o)
    piv.rotation_euler = (math.radians(-13), 0, math.radians(-118)); return piv
# relógio de LED: três dígitos de hora (vai até 168) e dois de minuto, com segmentos de verdade
SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg', ' ': ''}
def relogio_monta(M):
    ATUAL[0] = 'relogio'; y0, y1, z0, z1 = 2.28, 3.24, 1.69, 2.01; x = X1; yc, zc = (y0 + y1) / 2, (z0 + z1) / 2
    caixa('rl_caixa', (x - .026, yc, zc), (.052, y1 - y0, z1 - z0), M['preto'], 'y', .006, 3); caixa('rl_fundo', (x - .0535, yc, zc), (.002, y1 - y0 - .035, z1 - z0 - .035), mat('rl_vidro', (6, 5, 6), .16), 'y', 0)
    m = D.materials.new('led'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin((60, 12, 10)); b.inputs['Roughness'].default_value = .35; b.inputs['Emission Color'].default_value = (1.0, .030, .012, 1); at = no(nt, 'ShaderNodeAttribute', attribute_name='on'); at.attribute_type = 'OBJECT'; ml = no(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); ml.name = 'forca'; ml.inputs[1].default_value = 2.2; ml.inputs[2].default_value = .02; nt.links.new(at.outputs['Fac'], ml.inputs[0]); nt.links.new(ml.outputs[0], b.inputs['Emission Strength'])
    H, L, w, inc = .205, .108, .023, .10; g = .003; xs = x - .0552
    def seg(nome, p0, p1):                                                                         # hexágono alongado de p0 a p1 no plano (y, z), com inclinação de itálico
        a, b2 = Vector(p0), Vector(p1); d = (b2 - a).normalized(); n = Vector((-d.y, d.x)); a, b2 = a + d * (g + 0), b2 - d * g; pts = [a, a + d * w / 2 + n * w / 2, b2 - d * w / 2 + n * w / 2, b2, b2 - d * w / 2 - n * w / 2, a + d * w / 2 - n * w / 2]; V = [(xs, yo - (p.x + p.y * inc), zc + p.y) for p in pts]; me = D.meshes.new(nome); me.from_pydata(V + [(xs - .0016, v[1], v[2]) for v in V], [], [tuple(range(5, -1, -1)), tuple(range(6, 12))] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]); o = obj(nome, me, m); o['on'] = 0.0; return o
    pos = [y1 - .125, y1 - .285, y1 - .445, y1 - .650, y1 - .810]                                   # a leitura vai da esquerda (Y maior) para a direita (Y menor), para quem olha para +X
    for i, yo in enumerate(pos):
        l, h = L / 2, H / 2; P = {'a': ((-l, h), (l, h)), 'b': ((l, h), (l, 0)), 'c': ((l, 0), (l, -h)), 'd': ((-l, -h), (l, -h)), 'e': ((-l, 0), (-l, -h)), 'f': ((-l, h), (-l, 0)), 'g': ((-l, 0), (l, 0))}
        for s, (p0, p1) in P.items(): seg(f'led_{i}{s}', p0, p1)
    yo = y1 - .548
    for k, z in enumerate((-.045, .045)): o = caixa(f'led_dp{k}', (xs, yo - z * inc, zc + z), (.002, .024, .024), m, 'y', .0009); o['on'] = 1.0
    L = D.lights.new('luz_relogio', 'AREA'); L.shape = 'RECTANGLE'; L.size = .75; L.size_y = .2; L.color = (1, .05, .03); L.energy = 0; lo = D.objects.new('luz_relogio', L); colecao('relogio').objects.link(lo); lo.location = (xs - .02, yc, zc); lo.rotation_euler = (0, math.pi / 2, 0); lo.visible_camera = False                                   # reforço opcional do vermelho no quarto
    yb = y0 + .0; tubo('rl_cabo', [(x - .02, yb + .02, zc - .06), (x - .012, yb - .012, zc - .12), (x - .008, yb - .004, zc - .5), (x - .010, yb + .018, .95), (x - .008, yb + .05, .70), (x - .012, yb + .16, .46), (x - .02, 2.62, .345)], .0028, M['cabo'], 16)
def relogio(txt, f=None):
    """'00:00', '17:00', '168:00'... quadro f = chave de animação (degrau)."""
    h, mi = txt.split(':'); h = h.rjust(3); d = h + mi
    for i, c in enumerate(d):
        for s in 'abcdefg':
            o = D.objects[f'led_{i}{s}']; v = 1.0 if s in SEG[c] else 0.0
            if f is not None and o.animation_data and o['on'] == v: continue                       # só grava quando o traço muda (rápido mesmo com o relógio correndo)
            o['on'] = v
            if f is not None:
                o.keyframe_insert('["on"]', frame=f)
                for fc in o.animation_data.action.fcurves: fc.keyframe_points[-1].interpolation = 'CONSTANT'
    for o in D.objects:
        if o.name.startswith('led_'): o.update_tag()
# luz do dia, da noite e do quase escuro
def ceu(hdri, forca=1.0, giro=0.0, cor=(1, 1, 1), sol=0.0, sol_cor=(1, .86, .68), sol_dir=(-1, .55, -.62), janela=0.0, janela_cor=(.86, .93, 1)):
    """o céu aparece na janela e nos reflexos; quem ilumina o quarto é uma luz do tamanho da janela, do lado de fora (sem chuvisco), mais o sol."""
    w = C.scene.world or D.worlds.new('ceu'); C.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); out = no(nt, 'ShaderNodeOutputWorld'); bg = no(nt, 'ShaderNodeBackground'); e = no(nt, 'ShaderNodeTexEnvironment', image=D.images.get(os.path.basename(hdri)) or D.images.load(hdri)); tc = no(nt, 'ShaderNodeTexCoord'); mp = no(nt, 'ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, giro); mx = no(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*cor, 1); lp = no(nt, 'ShaderNodeLightPath'); mt = no(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); mt.inputs[1].default_value = -forca; mt.inputs[2].default_value = forca
    nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], bg.inputs[0]); nt.links.new(lp.outputs['Is Diffuse Ray'], mt.inputs[0]); nt.links.new(mt.outputs[0], bg.inputs[1]); nt.links.new(bg.outputs[0], out.inputs[0]); w.cycles.sampling_method = 'NONE'
    if 'luz_janela' not in D.objects: L = D.lights.new('luz_janela', 'AREA'); L.shape = 'RECTANGLE'; L.size = 1.70; L.size_y = 1.50; o = D.objects.new('luz_janela', L); colecao('luzes').objects.link(o); o.location = (X1 + .32, 1.41, 1.42); o.rotation_euler = (0, math.pi / 2, 0); o.visible_camera = o.visible_glossy = o.visible_transmission = False
    j = D.objects['luz_janela']; j.data.energy = janela; j.data.color = janela_cor; j.hide_render = janela <= 0
    if 'sol' not in D.objects: o = D.objects.new('sol', D.lights.new('sol', 'SUN')); colecao('luzes').objects.link(o); o.data.angle = math.radians(.9)
    s = D.objects['sol']; s.data.energy = sol; s.data.color = sol_cor; s.rotation_euler = Vector(sol_dir).to_track_quat('-Z', 'Y').to_euler(); s.hide_render = sol <= 0
def olho_vivo(m):
    """brilho de olho no escuro: âmbar no meio, apaga nas bordas (não é uma lâmpada redonda)"""
    nt = m.node_tree; saida = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = .0, (1.0, .50, .16, 1); e[1].position, e[1].color = .95, (.05, .006, .001, 1)
    for p, c in ((.30, (1.0, .34, .075, 1)), (.62, (.46, .085, .012, 1))): x = e.new(p); x.color = c
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = .4; nt.links.new(lw.outputs['Facing'], r.inputs[0]); nt.links.new(r.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], saida.inputs['Surface'])
def presenca(M=None):
    """a coisa do canto: silhueta em tamanho real, olhos na origem (x, y), de frente para -Y; nasce escondida. Animar por estudio.presenca()."""
    ATUAL[0] = 'presenca'; d = np.load(AQUI + '/presenca.npz'); m = mat('pelo_escuro', (15, 13, 13), .62, spec=.25); m.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .25; b = emissor('brilho_olho', (255, 138, 60), 2.3); olho_vivo(b); piv = vazio('presenca', (0, 0, 0)); me = D.meshes.new('pr_corpo'); me.from_pydata(d['v'].tolist(), [], d['f'].tolist()); me.shade_smooth(); o = obj('pr_corpo', me, m); o.parent = piv
    for n, p in zip(('pr_olho1', 'pr_olho2'), d['olhos']): bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=.0125); e = D.meshes.new(n); bm.to_mesh(e); bm.free(); e.shade_smooth(); x = obj(n, e, b); x.parent = piv; x.location = (float(p[0]), float(p[1]) - .006, float(p[2]))
    for x in piv.children: x.hide_render = True; x.hide_viewport = True
    return piv
def camera(pos, alvo, lente=35, foco=None, f=2.8, desloca=(0, 0)):
    c = D.objects.get('cam')
    if not c: c = D.objects.new('cam', D.cameras.new('cam')); C.scene.collection.objects.link(c)
    c.location = pos; c.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lente; c.data.clip_start = .02; c.data.shift_x, c.data.shift_y = desloca; c.data.dof.use_dof = foco is not None; C.scene.camera = c
    if foco is not None: c.data.dof.focus_distance = foco; c.data.dof.aperture_fstop = f
    return c
def render(png, larg, alt, amostras=32, threads=0, placa=False, exposicao=0.0, olhar='AgX - Medium High Contrast'):
    s = C.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.samples = amostras; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.max_bounces = 8; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False; c.use_light_tree = True
    if threads: s.render.threads_mode = 'FIXED'; s.render.threads = threads
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = larg, alt, 100; s.view_settings.view_transform = 'AgX'; s.view_settings.look = olhar; s.view_settings.exposure = exposicao; s.render.image_settings.file_format = 'PNG'; s.render.filepath = png; bpy.ops.render.render(write_still=True)
def monta(a):
    bpy.ops.wm.read_factory_settings(use_empty=True); M = materiais(a['tex'].rstrip('/') + '/'); estrutura(M); cama(M); criado(M); guarda_roupa(M); mesa(M); cadeira(M); objetos(M, a); relogio_monta(M); relogio('00:00'); presenca(M); return M
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; a = {A[i][2:]: A[i + 1] for i in range(0, len(A), 2)}; import time; t0 = time.time(); M = monta(a); print('MONTADO', len(D.objects), 'objetos', round(time.time() - t0, 1), 's')
    if a.get('tecidos') and os.path.exists(a['tecidos']): sys.path.insert(0, AQUI); import tecidos; tecidos.poe(M, a['tecidos'], colecao('cama'), (0, CAMA_DY, 0))
    if a.get('salvar'):
        for h in ('suburban_garden_2k.hdr', 'residential_garden_2k.hdr')[:1]: (D.images.get(h) or D.images.load(BIB + '/polyhaven/hdri/' + h)).use_fake_user = True      # o céu vai dentro do arquivo: o Colab não tem a biblioteca
        bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=a['salvar'], compress=True); print('SALVO', os.path.getsize(a['salvar']) // 1000, 'KB')
    if a.get('previa'):
        ceu(BIB + '/polyhaven/hdri/' + a.get('hdri', 'residential_garden_2k.hdr'), float(a.get('ceu', 11)), math.radians(float(a.get('giro', 0))), sol=float(a.get('sol', 14)), janela=float(a.get('janela', 260))); camera((0, 0, 1.10), (math.sin(math.radians(24.9)), math.cos(math.radians(24.9)), 1.10), 21.7, desloca=(0, -.022)); render(a['previa'], int(a.get('larg', 800)), int(a.get('alt', 450)), int(a.get('am', 24)), exposicao=float(a.get('exp', 0))); print('PREVIA', round(time.time() - t0, 1), 's')
