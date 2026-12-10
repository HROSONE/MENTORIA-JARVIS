"""RASCUNHO (não usado no jogo; o dono reprovou o visual) · GUERREIRO DE MARTE v3: traje HRYZ branco e azul, refeito do zero pela folha de referência do dono
(referencia_traje_v3.webp, gerada por ele com IA: frente, lado e costas).
Usa o MESMO esqueleto do personagem realista (maratonista.glb, nomes de ossos estilo UE), então as animações do jogo valem.

Como é feito (a base e os pesos vêm do v2; o desenho é novo):
  - macacão preto: o próprio corpo, um pouco inflado, com tecido nervurado;
  - placas brancas: recortadas da superfície do corpo por planos, alisadas, afastadas, com espessura e chanfro, e herdam os
    pesos do corpo. As bordas azuis são uma camada azul um pouco maior por baixo da branca (aparece só na borda);
  - peças rígidas presas a um osso: capacete (viseira azul acesa, respirador com dois filtros, orelha em anel, antena,
    faixa azul no topo), mochila branca com "HRYZ", respiros e luzes azuis, cinto e bolsas de couro, "HRYZ" no peito.
O rosto nunca aparece: a viseira é opaca e acesa.
Saídas: guerreiro_marte_v3.glb e prévias (Cycles) em --previa.
Uso: python3 gerar_texturas_v3.py && blender -b -P criar_guerreiro_v3.py -- [--previa pasta] [--glb arquivo] [--amostras N]"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

AQUI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(AQUI, 'gerado')
BASE = os.path.join(AQUI, '..', 'realistas', 'maratonista.glb')
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opc(n, p=None): return arg[arg.index('--' + n) + 1] if '--' + n in arg else p
SAIDA = opc('glb', os.path.join(AQUI, 'guerreiro_marte_v3.glb')); PREVIA = opc('previa')

bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=BASE)
ARM = [o for o in cena.objects if o.type == 'ARMATURE'][0]
CORPO = cena.objects['corpo']
# o corpo desta base não tem tronco nem pés (ficam na roupa e nos sapatos): junta os três numa superfície só
for o in list(cena.objects):
    if o.type == 'MESH' and o.name not in ('corpo', 'roupa', 'sapatos'): bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for n in ('corpo', 'roupa', 'sapatos'): cena.objects[n].select_set(True)
bpy.context.view_layer.objects.active = CORPO; bpy.ops.object.join()
CORPO = bpy.context.view_layer.objects.active
# trabalha em coordenadas do mundo: aplica a transformação do corpo (ele é filho do esqueleto, deslocado em z)
MW = CORPO.matrix_world.copy(); CORPO.data.transform(MW); CORPO.parent = None; CORPO.matrix_world = Matrix.Identity(4)
for m in list(CORPO.modifiers): CORPO.modifiers.remove(m)
OSSOS = {b.name: (ARM.matrix_world @ b.head_local, ARM.matrix_world @ b.tail_local) for b in ARM.data.bones}
GRUPOS = [g.name for g in CORPO.vertex_groups]
MAOS = {n for n in GRUPOS if n.startswith(('hand', 'index', 'middle', 'ring', 'pinky', 'thumb'))}
BASE_OBJ = CORPO

# superfície única: pele, roupa e sapatos se sobrepõem (duas camadas). Funde tudo por voxel (sem a cabeça e sem as mãos),
# simplifica e copia os pesos do esqueleto da base. As mãos ficam com a malha original (dedos separados para animar).
def dom_v(v): return max(((CORPO.vertex_groups[g.group].name, g.weight) for g in v.groups), key=lambda t: t[1], default=(None, 0))[0]
def copia(nome, manter):
    bm = bmesh.new(); bm.from_mesh(CORPO.data)
    dl = bm.verts.layers.deform.active
    tira = [f for f in bm.faces if not manter(f, dl)]
    bmesh.ops.delete(bm, geom=tira, context='FACES')
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); cena.collection.objects.link(o)
    for g in GRUPOS: o.vertex_groups.new(name=g)
    return o
def dom_bm(v, dl):
    d = v[dl]
    if not d: return None
    return GRUPOS[max(d.items(), key=lambda kv: kv[1])[0]]
MAOS_OBJ = copia('Maos', lambda f, dl: sum(dom_bm(v, dl) in MAOS for v in f.verts) >= len(f.verts) - 1)
SUP = copia('Superficie', lambda f, dl: f.calc_center_median().z < 1.69 and sum(dom_bm(v, dl) in MAOS for v in f.verts) < len(f.verts) - 1)
bpy.context.view_layer.objects.active = SUP
print('copia', len(SUP.data.vertices), len(SUP.data.polygons), [round(x, 2) for x in SUP.dimensions])
md = SUP.modifiers.new('es', 'SOLIDIFY'); md.thickness = 0.014; md.offset = -1.0; bpy.ops.object.modifier_apply(modifier='es')   # fecha as superfícies abertas (roupa)
md = SUP.modifiers.new('rm', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = 0.0065; md.adaptivity = 0.0; md.use_smooth_shade = True
bpy.ops.object.modifier_apply(modifier='rm'); print('remesh', len(SUP.data.polygons))
md = SUP.modifiers.new('dc', 'DECIMATE'); md.ratio = min(1.0, 13000 / max(1, len(SUP.data.polygons)))
bpy.ops.object.modifier_apply(modifier='dc'); print('decimado', len(SUP.data.polygons))
for g in list(SUP.vertex_groups): SUP.vertex_groups.remove(g)
# pesos: média dos 6 vértices mais próximos da base (sem as mãos), ponderada pela distância
from mathutils.kdtree import KDTree
bv = [v for v in BASE_OBJ.data.vertices if dom_v(v) not in MAOS]
kd = KDTree(len(bv))
for i, v in enumerate(bv): kd.insert(v.co, i)
kd.balance()
for g in GRUPOS: SUP.vertex_groups.new(name=g)
acum = {}
for v in SUP.data.vertices:
    soma = {}
    viz = kd.find_n(v.co, 6)
    for co, i, d in viz:
        w0 = 1.0 / (d + 0.004)
        for g in bv[i].groups: soma[g.group] = soma.get(g.group, 0) + g.weight * w0
    tot = sum(soma.values()) or 1
    for gi, w in soma.items():
        if w / tot > 0.02: acum.setdefault(gi, []).append((v.index, w / tot))
for gi, lst in acum.items():
    vg = SUP.vertex_groups[BASE_OBJ.vertex_groups[gi].name]
    for idx, w in lst: vg.add([idx], w, 'REPLACE')
SUP.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.01); bpy.ops.object.mode_set(mode='OBJECT'); SUP.select_set(False)
GRUPOS = [g.name for g in SUP.vertex_groups]
print('superficie', len(SUP.data.vertices), 'verts')
SUP_P = SUP.copy(); SUP_P.data = SUP.data.copy(); cena.collection.objects.link(SUP_P)
bpy.context.view_layer.objects.active = SUP_P
md = SUP_P.modifiers.new('dc', 'DECIMATE'); md.ratio = 0.36; bpy.ops.object.modifier_apply(modifier='dc')
if os.environ.get('DEPURA'):
    import collections
    cnt = collections.Counter(max(((SUP.vertex_groups[g.group].name, g.weight) for g in v.groups), key=lambda t: t[1], default=('nenhum', 0))[0] for v in SUP.data.vertices)
    print('DOM', cnt.most_common(30))
CORPO = SUP


# ------------------------------------------------------------------------------------------------ materiais
FONTE = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
def img(n, nc=False):
    i = bpy.data.images.load(os.path.join(G, n)); i.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; return i
def mat(nome, cor, rug=0.5, met=0.0, emis=None, coat=0.0, tex=None, nrm=None, escala=1.0):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = met
    b.inputs['Coat Weight'].default_value = coat
    if emis: b.inputs['Emission Color'].default_value = (*emis[0], 1); b.inputs['Emission Strength'].default_value = emis[1]
    if tex or nrm:
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (escala, escala, 1)
        nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
        if tex:
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(tex); nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
            nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if nrm:
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(nrm, True); nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.6
            nt.links.new(t.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m
M = {
    'traje': mat('V3Macacao', (1, 1, 1), 0.86, tex='tecido.png', nrm='tecido_n.png', escala=40),
    'branco': mat('V3PlacaBranca', (1, 1, 1), 0.42, 0.0, coat=0.25, tex='placa.png', escala=3),
    'azul': mat('V3Azul', (0.06, 0.20, 0.62), 0.38, 0.0, coat=0.25),
    'luz': mat('V3LuzAzul', (0.35, 0.78, 1.0), 0.3, emis=((0.30, 0.72, 1.0), 6.0)),
    'viseira': mat('V3Viseira', (0.04, 0.30, 0.78), 0.08, 0.0, emis=((0.10, 0.50, 1.0), 1.1), coat=1.0),
    'grafite': mat('V3Grafite', (0.07, 0.075, 0.08), 0.45, 0.3),
    'luva': mat('V3Luva', (0.045, 0.046, 0.05), 0.65, 0.05),
    'couro': mat('V3Couro', (1, 1, 1), 0.72, tex='couro.png', escala=2),
    'aco': mat('V3Aco', (0.62, 0.63, 0.65), 0.25, 1.0),
    'filtro': mat('V3Filtro', (0.025, 0.026, 0.03), 0.6),
    'marinho': mat('V3Letras', (0.04, 0.08, 0.22), 0.45),
    'sola': mat('V3Sola', (0.035, 0.035, 0.038), 0.9),
}

# ------------------------------------------------------------------------------------------------ utilitários
def dominante(dv):
    if not dv: return None
    gi, w = max(dv.items(), key=lambda kv: kv[1]); return GRUPOS[gi]
def novo_obj(nome, bm):
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); cena.collection.objects.link(o)
    for g in GRUPOS: o.vertex_groups.new(name=g)
    return o
def aplicar(o, *mods):
    bpy.context.view_layer.objects.active = o
    for tipo, cfg in mods:
        md = o.modifiers.new(tipo, tipo)
        for k, v in cfg.items(): setattr(md, k, v)
        bpy.ops.object.modifier_apply(modifier=md.name)
def plano_osso(osso, t, lado):
    h, c = OSSOS[osso]; ax = (c - h).normalized(); return (h.lerp(c, t), ax * lado)
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

def placa(nome, ossos, planos, off, esp, m, bevel=0.005, esfera=None, lisa=6):
    """recorta do corpo a região dos `ossos` (dominantes), corta por `planos` [(ponto, normal → lado removido)],
    alisa o miolo (bordas retas ficam), afasta `off` pela normal, dá espessura `esp` e chanfro; herda os pesos do corpo"""
    bm = bmesh.new(); bm.from_mesh(SUP_P.data); dl = bm.verts.layers.deform.active
    if ossos:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if dominante(v[dl]) not in ossos], context='VERTS')
    if esfera:
        c, r = esfera; bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co - c).length > r], context='VERTS')
    for co, no in planos:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=Vector(co), plane_no=Vector(no), clear_outer=True)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    borda = {v for e in bm.edges if e.is_boundary for v in e.verts}
    miolo = [v for v in bm.verts if v not in borda]
    for _ in range(lisa): bmesh.ops.smooth_vert(bm, verts=miolo, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * off
    for f in bm.faces: f.smooth = True
    o = novo_obj(nome, bm); o.data.materials.append(M[m])
    aplicar(o, ('SOLIDIFY', {'thickness': esp, 'offset': 1.0, 'use_even_offset': False, 'use_quality_normals': True}),
            ('BEVEL', {'width': bevel, 'segments': 2, 'limit_method': 'ANGLE', 'angle_limit': math.radians(40)}))
    return o
def rigido(o, osso):
    if not o.vertex_groups.get(osso): o.vertex_groups.new(name=osso)
    o.vertex_groups[osso].add(range(len(o.data.vertices)), 1.0, 'REPLACE'); return o
def caixa(nome, tam, pos, m, rot=(0, 0, 0), bevel=0.006, seg=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=tam, verts=bm.verts)
    o = novo_obj(nome, bm); o.data.materials.append(M[m]); o.rotation_euler = rot; o.location = pos
    if bevel: aplicar(o, ('BEVEL', {'width': bevel, 'segments': seg, 'limit_method': 'NONE'}))
    for p in o.data.polygons: p.use_smooth = True
    return fixar(o)
def cil(nome, r, h, pos, m, eixo=None, seg=28, r2=None, bevel=0.003):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = novo_obj(nome, bm); o.data.materials.append(M[m]); o.location = pos
    if eixo is not None: o.rotation_euler = Vector(eixo).normalized().to_track_quat('Z', 'Y').to_euler()
    if bevel: aplicar(o, ('BEVEL', {'width': bevel, 'segments': 2, 'limit_method': 'ANGLE', 'angle_limit': math.radians(40)}))
    for p in o.data.polygons: p.use_smooth = True
    return fixar(o)
def esfera(nome, r, pos, m):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=r)
    o = novo_obj(nome, bm); o.data.materials.append(M[m]); o.location = pos
    for p in o.data.polygons: p.use_smooth = True
    return fixar(o)
def tubo(nome, pts, r, m, res=10, chato=1.0):
    cv = bpy.data.curves.new(nome, 'CURVE'); cv.dimensions = '3D'; cv.bevel_depth = r; cv.bevel_resolution = 2; cv.resolution_u = res
    sp = cv.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for b, p in zip(sp.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(nome, cv); cena.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o.select_set(False)
    o = bpy.context.view_layer.objects.active
    for g in GRUPOS: o.vertex_groups.new(name=g)
    o.data.materials.clear(); o.data.materials.append(M[m])
    for p in o.data.polygons: p.use_smooth = True
    return o
def fixar(o):
    bpy.context.view_layer.objects.active = o
    for ob in cena.objects: ob.select_set(False)
    o.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.select_set(False); return o
def arvore(o):
    return BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
def raio(arv, origem, direcao):
    h = arv.ray_cast(Vector(origem), Vector(direcao).normalized())
    return (h[0], h[1]) if h[0] is not None else (None, None)
def texto(nome, s, tam, arv, cx, cz, m='marinho', costas=False, prof=0.0025):
    """letras em relevo coladas numa superfície (raio de frente, ou de trás se costas)"""
    cu = bpy.data.curves.new(nome, 'FONT'); cu.body = s; cu.size = tam; cu.extrude = prof / 2; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.font = bpy.data.fonts.load(FONTE); cu.resolution_u = 3
    o = bpy.data.objects.new(nome, cu); cena.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o.select_set(False)
    o = bpy.context.view_layer.objects.active
    for v in o.data.vertices:
        lx, ly, lz = v.co
        X_ = cx - lx if costas else cx + lx; Z_ = cz + ly
        p, n = raio(arv, (X_, 1.5 if costas else -1.5, Z_), (0, -1 if costas else 1, 0))
        if p is None: p = Vector((X_, 0.3 if costas else -0.3, Z_))
        v.co = Vector((X_, p.y + (1 if costas else -1) * (0.0012 + prof / 2 + lz), Z_))
    for g in GRUPOS: o.vertex_groups.new(name=g)
    o.data.materials.clear(); o.data.materials.append(M[m])
    return o

PECAS = []
# ------------------------------------------------------------------------------------------------ macacão preto e luvas
bm = bmesh.new(); bm.from_mesh(CORPO.data); bm.normal_update()
for v in bm.verts: v.co += v.normal * 0.005
traje = novo_obj('Macacao', bm); traje.data.materials.append(M['traje'])
aplicar(traje, ('DECIMATE', {'ratio': 0.55}))
for p in traje.data.polygons: p.use_smooth = True
PECAS.append(traje)
bm = bmesh.new(); bm.from_mesh(MAOS_OBJ.data); bm.normal_update()
for v in bm.verts: v.co += v.normal * 0.004
me = bpy.data.meshes.new('Luvas'); bm.to_mesh(me); bm.free(); luvas = bpy.data.objects.new('Luvas', me); cena.collection.objects.link(luvas)
for g in MAOS_OBJ.vertex_groups: luvas.vertex_groups.new(name=g.name)
luvas.data.materials.append(M['luva'])
for p in luvas.data.polygons: p.use_smooth = True
PECAS.append(luvas)
CORPO_ARV = arvore(traje)

# ------------------------------------------------------------------------------------------------ tronco
TOR = {'spine_02', 'spine_03', 'clavicle_l', 'clavicle_r'}
PEITO = placa('Peito', TOR, [((0, -0.03, 0), Y), ((0, 0, 1.50), Z), ((0, 0, 1.205), -Z), ((0.178, 0, 0), X), ((-0.178, 0, 0), -X)], 0.030, 0.020, 'branco', 0.007)
PECAS.append(PEITO)
# faixa azul por baixo da borda de baixo do peito (aparece como um V azul largo, como na referência)
PECAS.append(placa('PeitoAzulBaixo', TOR | {'spine_01'}, [((0, -0.03, 0), Y), ((0, 0, 1.23), Z), ((0, 0, 1.175), -Z), ((0.15, 0, 0), X), ((-0.15, 0, 0), -X)], 0.026, 0.018, 'azul', 0.005))
# divisas azuis em diagonal sobre o peito
for s in (-1, 1):
    n = Vector((-0.45 * s, 0, 1)).normalized(); p0 = Vector((0.115 * s, 0, 1.335))
    PECAS.append(placa(f'PeitoDivisa{s}', TOR, [((0, -0.03, 0), Y), (p0 + n * 0.016, n), (p0 - n * 0.016, -n), ((0.06 * s, 0, 0), -X * s), ((0.168 * s, 0, 0), X * s)], 0.052, 0.004, 'azul', 0.0015))
for i, (z0, z1) in enumerate(((1.045, 1.105), (1.115, 1.178))):
    PECAS.append(placa(f'Abdomen{i}', {'spine_01', 'spine_02', 'pelvis'}, [((0, -0.03, 0), Y), ((0, 0, z1), Z), ((0, 0, z0), -Z), ((0.105, 0, 0), X), ((-0.105, 0, 0), -X)], 0.022, 0.016, 'branco', 0.005))
PECAS.append(placa('Costas', TOR, [((0, 0.03, 0), -Y), ((0, 0, 1.47), Z), ((0, 0, 1.12), -Z), ((0.16, 0, 0), X), ((-0.16, 0, 0), -X)], 0.02, 0.014, 'branco', 0.005))
PECAS.append(placa('Gola', {'neck_01', 'spine_03', 'head'}, [((0, 0, 1.60), Z), ((0, 0, 1.545), -Z)], 0.02, 0.012, 'grafite', 0.004))
CINTO = placa('Cinto', {'pelvis', 'spine_01'}, [((0, 0, 1.03), Z), ((0, 0, 0.975), -Z)], 0.03, 0.012, 'couro', 0.003, lisa=2)
PECAS.append(CINTO)
PECAS.append(placa('Virilha', {'pelvis', 'thigh_l', 'thigh_r'}, [((0, -0.03, 0), Y), ((0, 0, 0.962), Z), ((0, 0, 0.86), -Z), ((0.072, 0, 0), X), ((-0.072, 0, 0), -X)], 0.02, 0.014, 'branco', 0.005))

# ------------------------------------------------------------------------------------------------ braços e pernas
for L, s in (('l', 1), ('r', -1)):
    # ombreira grande branca sobre uma camada azul um pouco maior (borda azul)
    # ombreira: casca grande e redonda sobre o ombro; por baixo, uma camada azul um pouco maior (borda azul)
    hO = OSSOS[f'upperarm_{L}'][0]; cO = hO + Vector((0.025 * s, 0, 0.0))
    PECAS.append(placa(f'OmbreiraAzul{L}', None, [((0, 0, hO.z - 0.105), -Z), ((0.115 * s, 0, 0), -X * s)], 0.05, 0.016, 'azul', 0.006, esfera=(cO, 0.135)))
    OMB = placa(f'Ombreira{L}', None, [((0, 0, hO.z - 0.085), -Z), ((0.128 * s, 0, 0), -X * s)], 0.062, 0.02, 'branco', 0.008, esfera=(cO, 0.125))
    PECAS.append(OMB)
    p, n = raio(arvore(OMB), hO + Vector((0.4 * s, -0.02, -0.03)), (-s, 0, 0))
    if p is not None:
        PECAS.append(rigido(caixa(f'OmbreiraPainel{L}', (0.006, 0.05, 0.045), p + n * 0.002, 'azul', rot=(0, 0, math.atan2(n.y, n.x)), bevel=0.002, seg=1), f'upperarm_{L}'))
    PECAS.append(placa(f'Cotoveleira{L}', None, [((0, -0.005, 0), -Y)], 0.026, 0.014, 'grafite', 0.006, esfera=(OSSOS[f'lowerarm_{L}'][0], 0.05)))
    ANT = placa(f'Antebraco{L}', {f'lowerarm_{L}'}, [plano_osso(f'lowerarm_{L}', 0.9, 1), plano_osso(f'lowerarm_{L}', 0.18, -1)], 0.018, 0.016, 'branco', 0.005)
    PECAS.append(ANT)
    # faixa de luz azul na frente do antebraço
    arv = arvore(ANT); h, c = OSSOS[f'lowerarm_{L}']; pts = []
    for t in (0.32, 0.5, 0.68, 0.8):
        q = h.lerp(c, t); p, n = raio(arv, (q.x, -1.0, q.z), (0, 1, 0))
        if p is not None: pts.append(p + n * 0.003)
    if len(pts) >= 2: PECAS.append(rigido(tubo(f'LuzAntebraco{L}', pts, 0.0065, 'luz', res=6), f'lowerarm_{L}'))
    # coxa: placa azul por baixo e branca por cima, mais estreita (borda azul dos lados)
    hk = OSSOS[f'calf_{L}'][0]
    # coxa: placa branca na frente e no lado de fora; camada azul por baixo aparece na borda de dentro
    xc = OSSOS[f'thigh_{L}'][0].lerp(OSSOS[f'thigh_{L}'][1], 0.5).x
    PECAS.append(placa(f'CoxaAzul{L}', {f'thigh_{L}'}, [plano_osso(f'thigh_{L}', 0.68, 1), plano_osso(f'thigh_{L}', 0.24, -1), ((0, 0.03, 0), Y), ((xc - 0.062 * s, 0, 0), -X * s)], 0.018, 0.012, 'azul', 0.004))
    PECAS.append(placa(f'Coxa{L}', {f'thigh_{L}'}, [plano_osso(f'thigh_{L}', 0.67, 1), plano_osso(f'thigh_{L}', 0.25, -1), ((0, 0.03, 0), Y), ((xc - 0.045 * s, 0, 0), -X * s)], 0.026, 0.014, 'branco', 0.005))
    PECAS.append(placa(f'Joelheira{L}', None, [((0, hk.y - 0.012, 0), Y)], 0.03, 0.018, 'branco', 0.008, esfera=(hk + Vector((0, -0.02, 0)), 0.085)))
    PECAS.append(placa(f'JoelhoAzul{L}', None, [((0, hk.y - 0.03, 0), Y)], 0.05, 0.005, 'azul', 0.002, esfera=(hk + Vector((0, -0.06, -0.035)), 0.03)))
    CAN = placa(f'Caneleira{L}', {f'calf_{L}'}, [plano_osso(f'calf_{L}', 0.72, 1), plano_osso(f'calf_{L}', 0.18, -1), ((0, hk.y + 0.01, 0), Y)], 0.018, 0.016, 'branco', 0.006)
    PECAS.append(CAN)
    q = hk.lerp(OSSOS[f'calf_{L}'][1], 0.55)
    PECAS.append(placa(f'CanelaAzul{L}', None, [((0, hk.y - 0.0, 0), Y)], 0.036, 0.004, 'azul', 0.0015, esfera=(Vector((q.x, q.y - 0.06, q.z)), 0.032)))
    PECAS.append(placa(f'Bota{L}', {f'calf_{L}', f'foot_{L}', f'ball_{L}'}, [plano_osso(f'calf_{L}', 0.80, -1), ((0, 0, 0.035), -Z)], 0.014, 0.016, 'branco', 0.006))
    PECAS.append(placa(f'Sola{L}', {f'foot_{L}', f'ball_{L}'}, [((0, 0, 0.04), Z)], 0.012, 0.014, 'sola', 0.004, lisa=2))
    # bolsa de couro no lado de fora da coxa, com a tira
    pz = 0.74; p, n = raio(CORPO_ARV, (s * 1.0, -0.01, pz), (-s, 0, 0))
    if p is not None:
        a = math.atan2(n.x, -n.y); c0 = p + n * 0.03
        osso = f'thigh_{L}'
        for pc_ in (caixa(f'BolsaCoxa{L}', (0.06, 0.045, 0.12), c0, 'couro', rot=(0, 0, a), bevel=0.01),
                    caixa(f'BolsaCoxaAba{L}', (0.064, 0.05, 0.04), c0 + Vector((0, 0, 0.045)), 'couro', rot=(0, 0, a), bevel=0.008),
                    caixa(f'BolsaCoxaFecho{L}', (0.018, 0.052, 0.02), c0 + Vector((0, 0, 0.03)) + n * 0.002, 'aco', rot=(0, 0, a), bevel=0.003)):
            PECAS.append(rigido(pc_, osso))
    # tira em volta da coxa (anel achatado)
    hT, cT = OSSOS[f'thigh_{L}']; qq = hT.lerp(cT, 0.6)
    anel = []
    for k in range(14):
        ang = 2 * math.pi * k / 14; d_ = Vector((math.cos(ang), math.sin(ang), 0))
        p, n = raio(CORPO_ARV, qq + d_ * 0.3, -d_)
        if p is not None: anel.append(p + n * 0.006)
    if len(anel) > 8: PECAS.append(rigido(tubo(f'TiraCoxa{L}', anel + anel[:1], 0.008, 'couro', res=4), f'thigh_{L}'))

# ------------------------------------------------------------------------------------------------ cinto: fivela e bolsas
arvC = arvore(CINTO)
p, n = raio(arvC, (0, -1, 1.0), (0, 1, 0))
PECAS.append(rigido(caixa('Fivela', (0.075, 0.016, 0.05), p + Vector((0, -0.01, 0)), 'aco', bevel=0.005), 'pelvis'))
PECAS.append(rigido(caixa('FivelaMiolo', (0.04, 0.01, 0.024), p + Vector((0, -0.018, 0)), 'grafite', bevel=0.003), 'pelvis'))
for i, xb in enumerate((0.105, 0.175, -0.105, -0.175)):
    p, n = raio(arvC, (xb, -1, 1.0), (0, 1, 0))
    if p is None: continue
    a = math.atan2(n.x, -n.y); c0 = p + n * 0.032 + Vector((0, 0, -0.012))
    for pc_ in (caixa(f'Bolsa{i}', (0.058, 0.045, 0.075), c0, 'couro', rot=(0, 0, a), bevel=0.009),
                caixa(f'BolsaAba{i}', (0.062, 0.05, 0.026), c0 + Vector((0, 0, 0.03)), 'couro', rot=(0, 0, a), bevel=0.006),
                caixa(f'BolsaFecho{i}', (0.014, 0.052, 0.016), c0 + Vector((0, 0, 0.02)) + n * 0.002, 'aco', rot=(0, 0, a), bevel=0.003)):
        PECAS.append(rigido(pc_, 'pelvis'))
p, n = raio(arvC, (0, 1, 1.0), (0, -1, 0))
if p is not None:
    PECAS.append(rigido(caixa('BolsaCostas', (0.15, 0.05, 0.08), p + n * 0.03 + Vector((0, 0, -0.01)), 'couro', bevel=0.012), 'pelvis'))
    PECAS.append(rigido(caixa('BolsaCostasAba', (0.155, 0.055, 0.03), p + n * 0.032 + Vector((0, 0, 0.025)), 'couro', bevel=0.008), 'pelvis'))

# ------------------------------------------------------------------------------------------------ "HRYZ" no peito
PECAS.append(rigido(texto('LetrasPeito', 'HRYZ', 0.062, arvore(PEITO), 0.0, 1.425), 'spine_03'))

# ------------------------------------------------------------------------------------------------ capacete
CAP_C, CAP_R = Vector((0, -0.024, 1.738)), Vector((0.152, 0.17, 0.168))
def ponto_cap(u, w, escala=1.0, frente=True):
    f2 = max(0.0, 1 - u * u - w * w); f = -math.sqrt(f2) if frente else math.sqrt(f2)
    return CAP_C + Vector((u * CAP_R.x, f * CAP_R.y, w * CAP_R.z)) * escala, Vector((u / CAP_R.x, f / CAP_R.y, w / CAP_R.z)).normalized()
def casca(nome, escala, filtro, mats, esp, useg=96, vseg=72, cor=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=useg, v_segments=vseg, radius=1.0)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not filtro(f.calc_center_median())], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    unit = {v.index: v.co.copy() for v in bm.verts}
    for v in bm.verts: v.co = Vector((v.co.x * CAP_R.x, v.co.y * CAP_R.y, v.co.z * CAP_R.z)) * escala + CAP_C
    o = novo_obj(nome, bm)
    for k in mats: o.data.materials.append(M[k])
    for p in o.data.polygons:
        p.use_smooth = True
        if cor:
            c = (p.center - CAP_C) / escala; p.material_index = cor(c.x / CAP_R.x, c.y / CAP_R.y, c.z / CAP_R.z)
    aplicar(o, ('SOLIDIFY', {'thickness': esp, 'offset': -1.0}))
    return o
fundo = lambda u: -0.25 + 0.14 * math.exp(-(u / 0.17) ** 2)          # borda de baixo da viseira (sobe no meio, onde entra o respirador)
def capacete():
    pc = []
    def cor_casco(u, f, w):
        if abs(u) < 0.15 and w > 0.3 and f > -0.80: return 1                    # faixa azul do topo
        if f > 0.38 and -0.16 < w < 0.10: return 1                              # faixa azul de trás
        if f < -0.25 and -0.34 < w < 0.2 and abs(u) < 0.84: return 2            # escuro atrás da viseira
        return 0
    pc.append(casca('Casco', 1.0, lambda c: c.z > -0.82, ['branco', 'azul', 'grafite'], 0.012, useg=72, vseg=54, cor=cor_casco))
    vis = lambda c: c.y < -0.22 and fundo(c.x) < c.z < 0.13 and abs(c.x) < 0.80
    pc.append(casca('Viseira', 1.035, vis, ['viseira'], 0.006, useg=160, vseg=120))
    mold = lambda c: c.y < -0.18 and fundo(c.x) - 0.045 < c.z < 0.175 and abs(c.x) < 0.86 and not (fundo(c.x) + 0.01 < c.z < 0.12 and abs(c.x) < 0.79)
    pc.append(casca('MolduraViseira', 1.022, mold, ['branco'], 0.014, useg=160, vseg=120))
    # respirador: máscara branca e peça azul no meio (nariz e queixo)
    masc = lambda c: c.y < -0.15 and -0.93 < c.z < fundo(c.x) - 0.035 and abs(c.x) < 0.66
    pc.append(casca('Mascara', 1.055, masc, ['branco'], 0.016, useg=128, vseg=96))
    meio = lambda c: c.y < -0.3 and -0.90 < c.z < fundo(c.x) - 0.02 and abs(c.x) < 0.17
    pc.append(casca('MascaraAzul', 1.075, meio, ['azul'], 0.012, useg=128, vseg=96))
    for s in (-1, 1):
        p, n = ponto_cap(0.50 * s, -0.56, 1.075); n = (n + Vector((0, -0.25, -0.35))).normalized()
        pc.append(cil(f'Filtro{s}', 0.036, 0.034, p + n * 0.012, 'filtro', eixo=n, seg=24))
        pc.append(cil(f'FiltroGrade{s}', 0.025, 0.006, p + n * 0.03, 'grafite', eixo=n, seg=24, bevel=0.001))
        pc.append(cil(f'FiltroAnel{s}', 0.038, 0.008, p + n * 0.002, 'grafite', eixo=n, seg=24, bevel=0.001))
        # orelha: anel branco com miolo escuro
        p, n = CAP_C + Vector((s * (CAP_R.x + 0.004), 0.005, -0.03)), Vector((s, 0, 0))
        pc.append(cil(f'Orelha{s}', 0.052, 0.022, p, 'branco', eixo=n, seg=32))
        pc.append(cil(f'OrelhaMiolo{s}', 0.022, 0.028, p + n * 0.002, 'grafite', eixo=n, seg=28))
    # módulo do lado esquerdo com grade (acima da orelha), antena do lado direito, luz azul em cima à esquerda
    pc.append(caixa('ModuloLado', (0.022, 0.07, 0.03), CAP_C + Vector((CAP_R.x + 0.006, -0.01, 0.065)), 'grafite', bevel=0.005))
    for i in range(4): pc.append(caixa(f'ModuloGrade{i}', (0.006, 0.008, 0.018), CAP_C + Vector((CAP_R.x + 0.018, -0.035 + i * 0.016, 0.065)), 'branco', bevel=0.001, seg=1))
    pc.append(cil('AntenaBase', 0.012, 0.03, CAP_C + Vector((-0.115, 0.05, 0.115)), 'grafite', seg=12))
    pc.append(cil('Antena', 0.0035, 0.2, CAP_C + Vector((-0.118, 0.055, 0.22)), 'grafite', seg=8, bevel=0))
    pc.append(cil('LuzHasteCap', 0.005, 0.03, CAP_C + Vector((0.148, -0.02, 0.1)), 'grafite', eixo=(1, 0, 0.6), seg=8, bevel=0))
    pc.append(esfera('LuzCap', 0.014, CAP_C + Vector((0.168, -0.02, 0.112)), 'luz'))
    # sensor quadrado na testa
    p, n = ponto_cap(0.0, 0.52, 1.0)
    rot = n.to_track_quat('-Y', 'Z').to_euler()
    pc.append(caixa('Sensor', (0.06, 0.022, 0.05), p + n * 0.006, 'grafite', rot=rot, bevel=0.007))
    pc.append(caixa('SensorMiolo', (0.032, 0.01, 0.026), p + n * 0.018, 'filtro', rot=rot, bevel=0.003))
    # módulo de trás
    p, n = ponto_cap(0.0, -0.05, 1.0, frente=False)
    pc.append(caixa('ModuloNuca', (0.06, 0.03, 0.05), p + n * 0.01, 'grafite', rot=n.to_track_quat('Y', 'Z').to_euler(), bevel=0.006))
    for o in pc: rigido(o, 'head')
    return pc
PECAS += capacete()

# ------------------------------------------------------------------------------------------------ mochila
def mochila():
    pc = []; C = Vector((0, 0.235, 1.30))
    corpo = caixa('Mochila', (0.30, 0.15, 0.40), C, 'branco', bevel=0.035, seg=4); pc.append(corpo)
    tras = C.y + 0.075
    pc.append(caixa('MochilaPainel', (0.20, 0.02, 0.22), Vector((0, tras, C.z + 0.02)), 'branco', bevel=0.012))
    for s in (-1, 1):
        t = Vector((0.175 * s, C.y + 0.005, C.z + 0.10))
        pc.append(caixa(f'Torre{s}', (0.075, 0.13, 0.20), t, 'branco', bevel=0.02))
        pc.append(caixa(f'TorreLuz{s}', (0.042, 0.01, 0.12), t + Vector((0, 0.066, 0)), 'luz', bevel=0.004, seg=2))
        for k in range(4): pc.append(caixa(f'TorreGrade{s}{k}', (0.05, 0.008, 0.006), t + Vector((0, 0.072, -0.045 + k * 0.03)), 'grafite', bevel=0.001, seg=1))
        pc.append(caixa(f'TorreAzul{s}', (0.079, 0.1, 0.02), t + Vector((0, 0, -0.11)), 'azul', bevel=0.006))
    # alça de cima
    pc.append(caixa('MochilaAlca', (0.12, 0.03, 0.03), Vector((0, C.y + 0.03, C.z + 0.215)), 'grafite', bevel=0.008))
    # módulo de baixo: respiro azul no meio e duas luzes redondas
    b = Vector((0, C.y + 0.01, C.z - 0.24))
    pc.append(caixa('MochilaBase', (0.24, 0.12, 0.10), b, 'branco', bevel=0.02))
    pc.append(caixa('MochilaRespiro', (0.05, 0.012, 0.06), b + Vector((0, 0.062, 0.005)), 'luz', bevel=0.004, seg=2))
    for k in range(3): pc.append(caixa(f'MochilaRespiroGrade{k}', (0.056, 0.008, 0.005), b + Vector((0, 0.069, -0.015 + k * 0.02)), 'grafite', bevel=0.001, seg=1))
    for s in (-1, 1):
        q = b + Vector((0.085 * s, 0.06, -0.005))
        pc.append(cil(f'LuzRedondaAro{s}', 0.036, 0.016, q, 'grafite', eixo=(0, 1, 0), seg=28))
        pc.append(cil(f'LuzRedonda{s}', 0.024, 0.01, q + Vector((0, 0.008, 0)), 'luz', eixo=(0, 1, 0), seg=24, bevel=0.001))
    # mangueiras da base para o cinto
    for s in (-1, 1):
        pc.append(tubo(f'MangueiraMochila{s}', [b + Vector((0.05 * s, -0.03, -0.05)), Vector((0.06 * s, 0.17, 1.08)), Vector((0.07 * s, 0.15, 1.02))], 0.008, 'grafite'))
    letras = texto('LetrasMochila', 'HRYZ', 0.05, arvore(pc[1]), 0.0, C.z + 0.08, costas=True)
    pc.append(letras)
    for o in pc: rigido(o, 'spine_03')
    return pc
PECAS += mochila()

# ------------------------------------------------------------------------------------------------ alças chatas no peito e por cima dos ombros, com fivela
arvP = arvore(PEITO)
for L, s in (('l', 1), ('r', -1)):
    PECAS.append(placa(f'Alca{L}', {'spine_03', 'spine_02', f'clavicle_{L}', 'neck_01'}, [((0, 0, 1.37), -Z), ((0.075 * s, 0, 0), -X * s), ((0.112 * s, 0, 0), X * s), ((0, 0.10, 0), Y)], 0.054, 0.007, 'grafite', 0.002))
    p, n = raio(arvP, (0.094 * s, -1, 1.43), (0, 1, 0))
    if p is not None:
        PECAS.append(rigido(caixa(f'AlcaFivela{L}', (0.046, 0.012, 0.03), p + n * 0.03, 'aco', bevel=0.003), 'spine_03'))
        PECAS.append(rigido(caixa(f'AlcaFivelaMiolo{L}', (0.026, 0.01, 0.012), p + n * 0.036, 'grafite', bevel=0.002), 'spine_03'))
# luvas: placa branca nas costas da mão
arvL = arvore(luvas)
for L, s in (('l', 1), ('r', -1)):
    h, c = OSSOS[f'hand_{L}']; q = h.lerp(c, 0.55)
    p, n = raio(arvL, q + Vector((0.3 * s, 0, 0.12)), -Vector((0.3 * s, 0, 0.12)))
    if p is not None:
        PECAS.append(rigido(caixa(f'MaoPlaca{L}', (0.05, 0.05, 0.012), p + n * 0.007, 'branco', rot=n.to_track_quat('Z', 'Y').to_euler(), bevel=0.004), f'hand_{L}'))
# ------------------------------------------------------------------------------------------------ juntar, prender ao esqueleto, exportar
import collections
_t = collections.Counter()
for o in PECAS: _t[''.join(ch for ch in o.name if not ch.isdigit()).rstrip('lr-.')] += sum(len(p.vertices) - 2 for p in o.data.polygons)
print('PECAS_TRIS', _t.most_common(25))
bpy.ops.object.select_all(action='DESELECT')
for o in PECAS: o.select_set(True)
bpy.context.view_layer.objects.active = traje
bpy.ops.object.join()
G_OBJ = bpy.context.view_layer.objects.active; G_OBJ.name = 'GuerreiroMarte'
for o in (SUP, SUP_P, MAOS_OBJ, BASE_OBJ): bpy.data.objects.remove(o, do_unlink=True)
G_OBJ.parent = ARM; G_OBJ.matrix_parent_inverse = ARM.matrix_world.inverted()
md = G_OBJ.modifiers.new('Armature', 'ARMATURE'); md.object = ARM
for vg in list(G_OBJ.vertex_groups):
    if vg.name not in ARM.data.bones: G_OBJ.vertex_groups.remove(vg)
# vértices sem peso nenhum (não deveria haver): presos ao pelvis para não ficarem parados no lugar
sem = [v.index for v in G_OBJ.data.vertices if not v.groups]
if sem:
    G_OBJ.vertex_groups['pelvis'].add(sem, 1.0, 'REPLACE'); print('sem peso', len(sem))
print('tris', sum(len(p.vertices) - 2 for p in G_OBJ.data.polygons), 'verts', len(G_OBJ.data.vertices))
ARM.name = 'guerreiro_marte'
bpy.ops.object.select_all(action='DESELECT'); ARM.select_set(True); G_OBJ.select_set(True)
bpy.ops.export_scene.gltf(filepath=SAIDA, use_selection=True, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=88, export_skins=True, export_animations=False, export_yup=True)
print('GLB', SAIDA, round(os.path.getsize(SAIDA) / 1e6, 2), 'MB')

# ------------------------------------------------------------------------------------------------ prévias
if PREVIA:
    os.makedirs(PREVIA, exist_ok=True)
    w = bpy.data.worlds.new('w'); cena.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.30, 0.33, 0.36, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6
    for rot, en, cor in (((55, 0, 35), 3.2, (1, 0.97, 0.92)), ((65, 0, 215), 2.2, (0.75, 0.85, 1.0)), ((20, 0, 120), 1.0, (1, 1, 1))):
        s_ = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); cena.collection.objects.link(s_); s_.data.energy = en; s_.data.color = cor; s_.rotation_euler = [math.radians(a) for a in rot]
    cena.render.engine = 'CYCLES'; cena.cycles.device = 'CPU'; cena.cycles.samples = int(opc('amostras', 24)); cena.cycles.use_denoising = True
    cena.view_settings.view_transform = 'AgX'; cena.render.resolution_x, cena.render.resolution_y = 640, 1000
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cena.collection.objects.link(cam); cena.camera = cam; cam.data.lens = 85
    vistas = opc('vistas', 'tq,frente,lado,costas,cabeca').split(',')
    for nome in vistas:
        ang = {'tq': 30, 'frente': 0, 'lado': 90, 'costas': 180, 'cabeca': 25}[nome]
        a = math.radians(ang); cab = nome == 'cabeca'; dist = 1.5 if cab else 6.2; alvo = Vector((0, 0, 1.66 if cab else 0.93))
        cam.location = alvo + Vector((-math.sin(a) * dist, -math.cos(a) * dist, 0.05 if cab else 0.15))
        cam.rotation_euler = (alvo - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cena.render.filepath = os.path.join(PREVIA, f'v3_{nome}.png'); bpy.ops.render.render(write_still=True); print('render', nome)
