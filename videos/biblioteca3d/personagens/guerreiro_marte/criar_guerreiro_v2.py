"""GUERREIRO DE MARTE v2: refeito pela folha de referência do dono (traje tático espacial de combate).
Usa o MESMO esqueleto do personagem realista (maratonista.glb, nomes de ossos estilo UE), então as animações do jogo valem.

Como é feito:
  - traje: o próprio corpo, um pouco inflado, com tecido tático (ripstop) e luvas de borracha;
  - placas: recortadas da superfície do corpo por planos (bordas retas), afastadas, com espessura e chanfro.
    Herdam os pesos do corpo, então dobram junto (peito, abdômen segmentado, costas, ombreiras em 2 camadas, braçadeiras,
    antebraços, coxas, joelheiras, caneleiras, botas, gola);
  - peças rígidas presas a um osso: capacete (viseira dourada em V, moldura, queixeira com respiros, crista, lanternas verde
    e amarela, câmera, módulo de trás com mangueiras), jetpack alado (corpo branco-titânio, 2 propulsores, aletas, tanque de
    baixo, mangueiras), bolsas verde-oliva, computador de pulso, faca na bainha, fivela, frisos de LED laranja.
Saídas: guerreiro_marte_jogo.glb (substitui o antigo) e prévias (Eevee) em --previa.
Uso: python3 gerar_texturas_v2.py && blender -b -P criar_guerreiro_v2.py -- [--previa pasta] [--glb arquivo]"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

AQUI = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(AQUI, 'gerado')
BASE = os.path.join(AQUI, '..', 'realistas', 'maratonista.glb')
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opc(n, p=None): return arg[arg.index('--' + n) + 1] if '--' + n in arg else p
SAIDA = opc('glb', os.path.join(AQUI, 'guerreiro_marte_jogo.glb')); PREVIA = opc('previa')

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
md = SUP_P.modifiers.new('dc', 'DECIMATE'); md.ratio = 0.42; bpy.ops.object.modifier_apply(modifier='dc')
if os.environ.get('DEPURA'):
    import collections
    cnt = collections.Counter(max(((SUP.vertex_groups[g.group].name, g.weight) for g in v.groups), key=lambda t: t[1], default=('nenhum', 0))[0] for v in SUP.data.vertices)
    print('DOM', cnt.most_common(30))
CORPO = SUP

# ------------------------------------------------------------------------------------------------ materiais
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
            if emis: nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
            nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if nrm:
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(nrm, True); nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.7
            nt.links.new(t.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    return m
M = {
    'traje': mat('GmTraje', (1, 1, 1), 0.82, tex='tecido.png', nrm='tecido_n.png', escala=40),
    'luva': mat('GmLuva', (0.055, 0.056, 0.06), 0.62, 0.05),
    'carbono': mat('GmCarbono', (1, 1, 1), 0.33, 0.25, coat=0.6, tex='carbono.png', nrm='carbono_n.png', escala=34),
    'grafite': mat('GmGrafite', (0.135, 0.14, 0.15), 0.42, 0.55, coat=0.2),
    'cinza': mat('GmCinza', (0.30, 0.31, 0.32), 0.45, 0.45),
    'branco': mat('GmTitanioBranco', (0.60, 0.61, 0.62), 0.38, 0.35, coat=0.3),
    'bota': mat('GmBota', (0.07, 0.072, 0.075), 0.78),
    'led': mat('GmLedLaranja', (1.0, 0.36, 0.06), 0.3, emis=((1.0, 0.33, 0.04), 7.0)),
    'ouro': mat('GmViseiraOuro', (0.95, 0.66, 0.30), 0.16, 1.0, coat=1.0),
    'oliva': mat('GmOliva', (1, 1, 1), 0.88, tex='oliva.png', escala=4),
    'nylon': mat('GmNylon', (0.04, 0.042, 0.045), 0.7),
    'lente_v': mat('GmLenteVerde', (0.3, 1, 0.3), 0.2, emis=((0.4, 1, 0.3), 5)),
    'lente_a': mat('GmLenteAmarela', (1, 0.8, 0.3), 0.2, emis=((1, 0.75, 0.25), 4)),
    'vidro': mat('GmLente', (0.02, 0.025, 0.03), 0.05, 0.3, coat=1.0),
    'tela': mat('GmTelaPulso', (1, 1, 1), 0.2, emis=((1, 1, 1), 2.2), tex='tela_pulso.png'),
    'aco': mat('GmAco', (0.62, 0.63, 0.65), 0.22, 1.0),
    'mangueira': mat('GmMangueira', (0.06, 0.06, 0.065), 0.55),
}
ORDEM = list(M)

# ------------------------------------------------------------------------------------------------ corpo base: dominante por vértice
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
    """plano perpendicular ao osso na fração t; lado +1 corta o que fica depois (para a ponta), -1 o que fica antes"""
    h, c = OSSOS[osso]; ax = (c - h).normalized(); return (h.lerp(c, t), ax * lado)

def placa(nome, ossos, planos, off, esp, m, bevel=0.004, esfera=None, subdiv=0, frente=None):
    """recorta do corpo a região dos `ossos` (dominantes), corta por `planos` [(ponto, normal → lado removido)],
    afasta `off` pela normal, dá espessura `esp` e chanfro; herda os pesos do corpo"""
    bm = bmesh.new(); bm.from_mesh(SUP_P.data); dl = bm.verts.layers.deform.active
    if ossos:
        fora = [v for v in bm.verts if dominante(v[dl]) not in ossos]
        bmesh.ops.delete(bm, geom=fora, context='VERTS')
    if esfera:
        c, r = esfera; bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co - c).length > r], context='VERTS')
    if subdiv: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=subdiv, use_grid_fill=True)
    for co, no in planos:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=Vector(co), plane_no=Vector(no), clear_outer=True)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * off
    for f in bm.faces: f.smooth = True
    o = novo_obj(nome, bm); o.data.materials.append(M[m])
    aplicar(o, ('SOLIDIFY', {'thickness': esp, 'offset': 1.0, 'use_even_offset': False, 'use_quality_normals': True}),
            ('BEVEL', {'width': bevel, 'segments': 2, 'limit_method': 'ANGLE', 'angle_limit': math.radians(50)}))
    return o

def rigido(o, osso):
    """prende uma peça inteira a um osso (peso 1)"""
    if not o.vertex_groups.get(osso): o.vertex_groups.new(name=osso)
    o.vertex_groups[osso].add(range(len(o.data.vertices)), 1.0, 'REPLACE'); return o

PECAS = []
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

# ------------------------------------------------------------------------------------------------ traje (corpo inflado)
bm = bmesh.new(); bm.from_mesh(CORPO.data); bm.normal_update()
for v in bm.verts: v.co += v.normal * 0.004
traje = novo_obj('Traje', bm); traje.data.materials.append(M['traje'])
for p in traje.data.polygons: p.use_smooth = True
PECAS.append(traje)
# luvas: as mãos originais, um pouco infladas (os grupos dela seguem a ordem da base)
bm = bmesh.new(); bm.from_mesh(MAOS_OBJ.data); bm.normal_update()
for v in bm.verts: v.co += v.normal * 0.0035
me = bpy.data.meshes.new('Luvas'); bm.to_mesh(me); bm.free(); luvas = bpy.data.objects.new('Luvas', me); cena.collection.objects.link(luvas)
for g in MAOS_OBJ.vertex_groups: luvas.vertex_groups.new(name=g.name)
luvas.data.materials.append(M['luva'])
for p in luvas.data.polygons: p.use_smooth = True
PECAS.append(luvas)

# ------------------------------------------------------------------------------------------------ placas moldadas
TOR = {'spine_02', 'spine_03', 'clavicle_l', 'clavicle_r'}
PECAS.append(placa('Peito', TOR, [((0, -0.02, 0), Y), ((0, 0, 1.475), Z), ((0, 0, 1.19), -Z), ((0.165, 0, 0), X), ((-0.165, 0, 0), -X)], 0.022, 0.014, 'carbono', 0.005))
PECAS.append(placa('PeitoCanga', TOR, [((0, -0.03, 0), Y), ((0, 0, 1.51), Z), ((0, 0, 1.415), -Z), ((0.15, 0, 0), X), ((-0.15, 0, 0), -X)], 0.038, 0.012, 'branco', 0.005))
for i, (z0, z1) in enumerate(((1.03, 1.075), (1.082, 1.127), (1.134, 1.18))):
    for s in (-1, 1):
        xa, xb = (0.006, 0.098) if s > 0 else (-0.098, -0.006)
        PECAS.append(placa(f'Abdomen{i}{s}', {'spine_01', 'spine_02', 'pelvis'}, [((0, -0.03, 0), Y), ((0, 0, z1), Z), ((0, 0, z0), -Z), ((xb, 0, 0), X), ((xa, 0, 0), -X)], 0.02, 0.012, 'carbono', 0.004))
for s in (-1, 1):
    PECAS.append(placa(f'Costela{s}', {'spine_01', 'spine_02', 'spine_03'}, [((0, 0, 1.36), Z), ((0, 0, 1.08), -Z), ((0, 0.05, 0), Y), ((0, -0.07, 0), -Y)] + ([((0.12, 0, 0), -X)] if s > 0 else [((-0.12, 0, 0), X)]), 0.016, 0.01, 'grafite', 0.004))
PECAS.append(placa('Costas', TOR, [((0, 0.03, 0), -Y), ((0, 0, 1.47), Z), ((0, 0, 1.12), -Z), ((0.15, 0, 0), X), ((-0.15, 0, 0), -X)], 0.02, 0.014, 'grafite', 0.005))
PECAS.append(placa('Cinto', {'pelvis', 'spine_01'}, [((0, 0, 1.025), Z), ((0, 0, 0.975), -Z)], 0.022, 0.01, 'nylon', 0.003))
PECAS.append(placa('Virilha', {'pelvis', 'thigh_l', 'thigh_r'}, [((0, -0.03, 0), Y), ((0, 0, 0.965), Z), ((0, 0, 0.86), -Z), ((0.075, 0, 0), X), ((-0.075, 0, 0), -X)], 0.02, 0.012, 'grafite', 0.004))
PECAS.append(placa('Gola', {'neck_01', 'spine_03', 'head'}, [((0, 0, 1.655), Z), ((0, 0, 1.545), -Z)], 0.026, 0.016, 'nylon', 0.005))
for L, s in (('l', 1), ('r', -1)):
    # ombreiras em duas camadas (grafite + borda branca)
    PECAS.append(placa(f'Ombreira{L}', {f'upperarm_{L}', f'clavicle_{L}'}, [((0, 0, 1.355), -Z), ((0.15 * s, 0, 0), -X * s)], 0.036, 0.015, 'grafite', 0.006))
    PECAS.append(placa(f'OmbreiraTopo{L}', {f'upperarm_{L}', f'clavicle_{L}'}, [((0, 0, 1.415), -Z), ((0.19 * s, 0, 0), -X * s)], 0.054, 0.012, 'branco', 0.005))
    PECAS.append(placa(f'Bracadeira{L}', {f'upperarm_{L}'}, [plano_osso(f'upperarm_{L}', 0.78, 1), plano_osso(f'upperarm_{L}', 0.52, -1)], 0.012, 0.009, 'branco', 0.003))
    PECAS.append(placa(f'Antebraco{L}', {f'lowerarm_{L}'}, [plano_osso(f'lowerarm_{L}', 0.5, 1), plano_osso(f'lowerarm_{L}', 0.12, -1)], 0.011, 0.008, 'branco', 0.003))
    PECAS.append(placa(f'Manopla{L}', {f'lowerarm_{L}', f'hand_{L}'}, [plano_osso(f'lowerarm_{L}', 0.97, 1), plano_osso(f'lowerarm_{L}', 0.58, -1)], 0.012, 0.009, 'grafite', 0.003))
    PECAS.append(placa(f'Cotoveleira{L}', None, [((0, -0.005, 0), -Y)], 0.026, 0.014, 'carbono', 0.006, esfera=(OSSOS[f'lowerarm_{L}'][0], 0.055)))
    # pernas: coxa (frente e lado), joelheira, caneleira, bota
    hk = OSSOS[f'calf_{L}'][0]
    xc = OSSOS[f'thigh_{L}'][0].lerp(OSSOS[f'thigh_{L}'][1], 0.5).x
    PECAS.append(placa(f'Coxa{L}', {f'thigh_{L}'}, [plano_osso(f'thigh_{L}', 0.66, 1), plano_osso(f'thigh_{L}', 0.28, -1), ((0, -0.015, 0), Y), ((xc - 0.012 * s, 0, 0), -X * s)], 0.012, 0.009, 'grafite', 0.004))
    PECAS.append(placa(f'Joelheira{L}', None, [((0, hk.y - 0.015, 0), Y)], 0.03, 0.016, 'carbono', 0.008, esfera=(hk + Vector((0, -0.02, 0)), 0.08)))
    PECAS.append(placa(f'Caneleira{L}', {f'calf_{L}'}, [plano_osso(f'calf_{L}', 0.70, 1), plano_osso(f'calf_{L}', 0.16, -1), ((0, hk.y + 0.005, 0), Y)], 0.014, 0.01, 'grafite', 0.004))
    PECAS.append(placa(f'Bota{L}', {f'calf_{L}', f'foot_{L}', f'ball_{L}'}, [plano_osso(f'calf_{L}', 0.74, -1)], 0.008, 0.01, 'bota', 0.004))

# ------------------------------------------------------------------------------------------------ peças rígidas (helpers)
def caixa(nome, tam, pos, m, rot=(0, 0, 0), bevel=0.006, seg=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=tam, verts=bm.verts)
    o = novo_obj(nome, bm); o.data.materials.append(M[m]); o.rotation_euler = rot; o.location = pos
    if bevel: aplicar(o, ('BEVEL', {'width': bevel, 'segments': seg, 'limit_method': 'NONE'}))
    for p in o.data.polygons: p.use_smooth = True
    return o
def cil(nome, r, h, pos, m, rot=(0, 0, 0), seg=28, r2=None, bevel=0.003):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = novo_obj(nome, bm); o.data.materials.append(M[m]); o.rotation_euler = rot; o.location = pos
    if bevel: aplicar(o, ('BEVEL', {'width': bevel, 'segments': 2, 'limit_method': 'ANGLE', 'angle_limit': math.radians(40)}))
    for p in o.data.polygons: p.use_smooth = True
    return o
def tubo(nome, pts, r, m, res=12):
    cv = bpy.data.curves.new(nome, 'CURVE'); cv.dimensions = '3D'; cv.bevel_depth = r; cv.bevel_resolution = 3; cv.resolution_u = res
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

# ------------------------------------------------------------------------------------------------ capacete
CAP_C, CAP_R = Vector((0, -0.028, 1.738)), Vector((0.152, 0.172, 0.168))
def capacete():
    pecas = []
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=1.0)
    meia = lambda w: 0.17 + (w + 0.46) / 0.88 * 0.47                         # meia-largura da viseira em V (fina embaixo)
    def regiao(v):
        c = v.co if hasattr(v, 'co') else v
        u, f, w = c.x, c.y, c.z
        if f > -0.25 or w > 0.47 or w < -0.62: return 'casco'
        if w > -0.46 and abs(u) < meia(w): return 'viseira'
        if w > -0.54 and abs(u) < meia(w) + 0.09: return 'moldura'
        if w <= -0.46: return 'queixo'
        return 'casco'
    # casco inteiro (só a abertura do pescoço); moldura e viseira em V são recortes por planos, um pouco por fora do casco
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < -0.80], context='FACES')
    def recorte_v(margem, escala, w_baixo=-0.46, w_cima=0.42):
        b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=96, v_segments=64, radius=1.0)
        bmesh.ops.delete(b, geom=[f for f in b.faces if f.calc_center_median().y > -0.2], context='FACES')
        # laterais em V: reta de (0,64+m, 0,42) a (0,17+m, -0,46) no plano u-w; tira o que fica por fora
        for s_ in (1, -1):
            n = Vector((0.93 * s_, 0, -0.42)); n.normalize(); p0 = Vector(((0.56 + margem) * s_, 0, 0.42))   # lados do V: de 0,56 no alto até ~0,1 embaixo
            bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=1e-6, plane_co=p0, plane_no=n, clear_outer=True)
        bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=1e-6, plane_co=Vector((0, 0, w_cima + margem)), plane_no=Vector((0, 0.35, 1)).normalized(), clear_outer=True)
        bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], dist=1e-6, plane_co=Vector((0, 0, w_baixo - margem)), plane_no=Vector((0, 0, -1)), clear_outer=True)
        bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
        for v in b.verts: v.co = Vector((v.co.x * CAP_R.x, v.co.y * CAP_R.y, v.co.z * CAP_R.z)) * escala + CAP_C
        return b
    for v in bm.verts: v.co = Vector((v.co.x * CAP_R.x, v.co.y * CAP_R.y, v.co.z * CAP_R.z)) + CAP_C
    casco = novo_obj('Capacete', bm)
    for k in ('branco', 'grafite', 'cinza'): casco.data.materials.append(M[k])
    for p in casco.data.polygons:
        c = (p.center - CAP_C); u, f, w = c.x / CAP_R.x, c.y / CAP_R.y, c.z / CAP_R.z
        p.use_smooth = True
        if f < -0.2 and w < -0.45: p.material_index = 2                          # queixeira cinza
        elif w > 0.25 and abs(u) < 0.5: p.material_index = 1                     # topo grafite (duas cores, como na referência)
        elif f > 0.5 and w > -0.25: p.material_index = 1                         # nuca grafite
    aplicar(casco, ('SOLIDIFY', {'thickness': 0.012, 'offset': -1.0}))
    pecas.append(casco)
    mold = novo_obj('Moldura', recorte_v(0.09, 1.018, w_baixo=-0.50)); mold.data.materials.append(M['cinza'])
    aplicar(mold, ('SOLIDIFY', {'thickness': 0.006, 'offset': -1.0}), ('BEVEL', {'width': 0.002, 'segments': 2, 'limit_method': 'ANGLE', 'angle_limit': math.radians(50)}))
    v = novo_obj('Viseira', recorte_v(0.0, 1.034, w_baixo=-0.52)); v.data.materials.append(M['ouro'])
    aplicar(v, ('SOLIDIFY', {'thickness': 0.005, 'offset': -1.0}), ('BEVEL', {'width': 0.0015, 'segments': 2, 'limit_method': 'ANGLE', 'angle_limit': math.radians(50)}))
    for o_ in (mold, v):
        for p in o_.data.polygons: p.use_smooth = True
    pecas += [mold, v]
    # crista no topo e friso de LED
    pecas.append(fixar(caixa('Crista', (0.05, 0.22, 0.018), CAP_C + Vector((0, 0.02, CAP_R.z - 0.004)), 'grafite', rot=(math.radians(-8), 0, 0), bevel=0.007)))
    # queixeira com respiros
    for i in range(3):
        pecas.append(fixar(caixa(f'Respiro{i}', (0.05, 0.012, 0.007), CAP_C + Vector((0, -CAP_R.y * 0.93, -0.105 - i * 0.014)), 'nylon', bevel=0.002, seg=1)))
    # orelhas: discos com anel laranja
    for s in (-1, 1):
        d = cil(f'Orelha{s}', 0.042, 0.022, CAP_C + Vector((CAP_R.x * 0.98 * s, -0.01, -0.02)), 'cinza', rot=(0, math.pi / 2, 0)); pecas.append(fixar(d))
        pecas.append(fixar(cil(f'OrelhaLed{s}', 0.024, 0.024, CAP_C + Vector((CAP_R.x * 0.99 * s, -0.01, -0.02)), 'led', rot=(0, math.pi / 2, 0), bevel=0)))
    # lanterna dupla (esquerda: verde e amarela) e câmera (direita)
    pecas.append(fixar(caixa('Lanterna', (0.035, 0.05, 0.075), CAP_C + Vector((CAP_R.x + 0.012, -0.05, 0.045)), 'grafite', bevel=0.006)))
    pecas.append(fixar(cil('LenteVerde', 0.012, 0.012, CAP_C + Vector((CAP_R.x + 0.012, -0.078, 0.07)), 'lente_v', rot=(math.pi / 2, 0, 0), bevel=0)))
    pecas.append(fixar(cil('LenteAmarela', 0.012, 0.012, CAP_C + Vector((CAP_R.x + 0.012, -0.078, 0.025)), 'lente_a', rot=(math.pi / 2, 0, 0), bevel=0)))
    pecas.append(fixar(caixa('Camera', (0.034, 0.06, 0.05), CAP_C + Vector((-CAP_R.x - 0.014, -0.03, 0.06)), 'grafite', bevel=0.006)))
    pecas.append(fixar(cil('CameraLente', 0.016, 0.02, CAP_C + Vector((-CAP_R.x - 0.014, -0.065, 0.06)), 'vidro', rot=(math.pi / 2, 0, 0))))
    # módulo de trás com mangueiras descendo para o jetpack
    pecas.append(fixar(caixa('ModuloNuca', (0.11, 0.035, 0.07), CAP_C + Vector((0, CAP_R.y + 0.005, -0.085)), 'grafite', bevel=0.008)))
    for i, s in enumerate((-1, 1)):
        pecas.append(tubo(f'MangueiraNuca{i}', [CAP_C + Vector((0.035 * s, CAP_R.y + 0.02, -0.11)), Vector((0.07 * s, 0.17, 1.55)), Vector((0.1 * s, 0.2, 1.5))], 0.012, 'mangueira'))
    for p in pecas: rigido(p, 'head')
    # as mangueiras vão do capacete às costas: metade do peso em cada (dobram com o pescoço)
    for p in pecas:
        if p.name.startswith('MangueiraNuca'):
            for vtx in p.data.vertices:
                k = max(0.0, min(1.0, (1.6 - vtx.co.z) / 0.1)); p.vertex_groups['head'].add([vtx.index], 1 - k, 'REPLACE'); p.vertex_groups['spine_03'].add([vtx.index], k, 'REPLACE')
    return pecas
PECAS += capacete()

# ------------------------------------------------------------------------------------------------ jetpack alado (costas)
def jetpack():
    pc = []; C = Vector((0, 0.235, 1.30))
    pc.append(fixar(caixa('JetCorpo', (0.33, 0.15, 0.43), C, 'branco', bevel=0.03, seg=4)))
    pc.append(fixar(caixa('JetPainel', (0.17, 0.02, 0.25), C + Vector((0, 0.08, 0.02)), 'grafite', bevel=0.012)))
    pc.append(fixar(caixa('JetTrava', (0.06, 0.02, 0.09), C + Vector((0, 0.092, -0.02)), 'cinza', bevel=0.008)))
    for s in (-1, 1):
        pc.append(fixar(caixa(f'JetLed{s}', (0.006, 0.006, 0.12), C + Vector((0.095 * s, 0.087, 0.09)), 'led', bevel=0.002, seg=1)))
    pc.append(fixar(caixa('JetLedTopo', (0.12, 0.006, 0.006), C + Vector((0, 0.087, 0.16)), 'led', bevel=0.002, seg=1)))
    for i in range(4): pc.append(fixar(caixa(f'JetGrade{i}', (0.2, 0.012, 0.01), C + Vector((0, 0.078, -0.15 + i * 0.022)), 'nylon', bevel=0.002, seg=1)))
    for s in (-1, 1):
        # propulsor: cilindro vertical, anel laranja e bocal escuro embaixo
        t = C + Vector((0.215 * s, 0.0, 0.10))
        pc.append(fixar(cil(f'JetPropulsor{s}', 0.048, 0.19, t, 'grafite')))
        pc.append(fixar(cil(f'JetAnel{s}', 0.05, 0.012, t + Vector((0, 0, 0.04)), 'led', bevel=0)))
        pc.append(fixar(cil(f'JetBocal{s}', 0.036, 0.06, t + Vector((0, 0, -0.12)), 'cinza', r2=0.046)))
        pc.append(fixar(cil(f'JetTampa{s}', 0.05, 0.03, t + Vector((0, 0, 0.105)), 'branco')))
        # aleta: placa trapezoidal saindo para o lado, levemente inclinada
        bm = bmesh.new(); pts = [(0, 0, 0.06), (0.17, 0, 0.03), (0.17, 0, -0.03), (0, 0, -0.07)]
        vs = [bm.verts.new((x * s, y, z)) for x, y, z in pts]; bm.faces.new(vs if s > 0 else vs[::-1])
        a = novo_obj(f'JetAleta{s}', bm); a.data.materials.append(M['cinza']); a.location = t + Vector((0.045 * s, 0, 0.03)); a.rotation_euler = (0, 0, math.radians(-12 * s))
        aplicar(a, ('SOLIDIFY', {'thickness': 0.016, 'offset': 0}), ('BEVEL', {'width': 0.004, 'segments': 2, 'limit_method': 'NONE'}))
        pc.append(fixar(a))
    # tanque de baixo e mangueiras
    tq = C + Vector((0, 0.005, -0.27))
    pc.append(fixar(cil('JetTanque', 0.055, 0.30, tq, 'grafite', rot=(0, math.pi / 2, 0))))
    for s in (-1, 1): pc.append(fixar(cil(f'JetTanqueAnel{s}', 0.058, 0.018, tq + Vector((0.1 * s, 0, 0)), 'cinza', rot=(0, math.pi / 2, 0))))
    pc.append(tubo('JetMangueira', [C + Vector((-0.12, 0.02, -0.2)), C + Vector((-0.2, 0.0, -0.26)), tq + Vector((-0.17, 0, 0))], 0.011, 'mangueira'))
    pc.append(tubo('JetMangueira2', [C + Vector((0.12, -0.02, -0.21)), Vector((0.17, 0.06, 1.0)), Vector((0.12, -0.02, 0.98))], 0.01, 'mangueira'))
    for p in pc: rigido(p, 'spine_03')
    return pc
PECAS += jetpack()

# ------------------------------------------------------------------------------------------------ bolsas, fivela, pulso, faca, mangueira do peito, LEDs do corpo
def bolsa(nome, tam, pos, osso, rot=(0, 0, 0)):
    b = fixar(caixa(nome, tam, pos, 'oliva', rot=rot, bevel=0.01))
    aba = fixar(caixa(nome + 'Aba', (tam[0] * 1.04, tam[1] * 1.08, tam[2] * 0.32), Vector(pos) + Vector((0, 0, tam[2] * 0.36)), 'oliva', rot=rot, bevel=0.008))
    tira = fixar(caixa(nome + 'Tira', (tam[0] * 0.22, tam[1] * 1.12, tam[2] * 0.55), Vector(pos) + Vector((0, 0, tam[2] * 0.12)), 'nylon', rot=rot, bevel=0.003))
    return [rigido(p, osso) for p in (b, aba, tira)]
for s in (-1, 1):
    PECAS += bolsa(f'BolsaCinto{s}', (0.085, 0.05, 0.10), (0.12 * s, -0.10, 0.955), 'pelvis', rot=(0, 0, math.radians(-25 * s)))
    PECAS += bolsa(f'BolsaCoxa{s}', (0.06, 0.05, 0.12), (0.205 * s, -0.035, 0.72), 'thigh_l' if s > 0 else 'thigh_r', rot=(0, math.radians(6 * s), math.radians(80 * s)))
PECAS.append(rigido(fixar(caixa('Fivela', (0.07, 0.014, 0.045), (0, -0.142, 1.0), 'aco', bevel=0.004)), 'pelvis'))
# computador de pulso (esquerdo) com a tela
hL, cL = OSSOS['lowerarm_l']; d = (cL - hL).normalized(); pp = hL.lerp(cL, 0.72)
pulso = fixar(caixa('PulsoComp', (0.06, 0.08, 0.016), pp + Vector((0.035, 0, 0.01)), 'grafite', rot=(0, math.radians(-75), math.atan2(d.y, d.x)), bevel=0.004))
PECAS.append(rigido(pulso, 'lowerarm_l'))
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
tela = novo_obj('PulsoTela', bm); tela.data.materials.append(M['tela'])
uv = tela.data.uv_layers.new(); [setattr(l, 'uv', (0.5 + tela.data.vertices[tela.data.loops[i].vertex_index].co.x, 0.5 + tela.data.vertices[tela.data.loops[i].vertex_index].co.y)) for i, l in enumerate(uv.data)]
tela.scale = (0.05, 0.065, 1); tela.location = pp + Vector((0.044, 0, 0.012)); tela.rotation_euler = (0, math.radians(-75), math.atan2(d.y, d.x))
PECAS.append(rigido(fixar(tela), 'lowerarm_l'))
# faca na bainha (antebraço direito, lado de fora)
hR, cR = OSSOS['lowerarm_r']; dR = (cR - hR).normalized(); pr = hR.lerp(cR, 0.45)
ang = math.atan2(dR.z, math.hypot(dR.x, dR.y))
PECAS.append(rigido(fixar(caixa('Bainha', (0.016, 0.03, 0.15), pr + Vector((-0.04, 0, 0)), 'nylon', rot=(0, ang + math.pi / 2, math.atan2(dR.y, dR.x)), bevel=0.004)), 'lowerarm_r'))
PECAS.append(rigido(fixar(caixa('Cabo', (0.018, 0.026, 0.07), pr + Vector((-0.04, 0, 0)) - dR * 0.1, 'grafite', rot=(0, ang + math.pi / 2, math.atan2(dR.y, dR.x)), bevel=0.005)), 'lowerarm_r'))
# mangueira do peito (do centro do peito para o lado)
PECAS.append(rigido(tubo('MangueiraPeito', [Vector((0.0, -0.17, 1.40)), Vector((0.05, -0.18, 1.30)), Vector((0.11, -0.16, 1.22)), Vector((0.15, -0.10, 1.17))], 0.009, 'mangueira'), 'spine_03'))

# frisos de LED: projetados na superfície das placas (raio vindo da frente)
def friso(nome, alvo, pts2d, osso, direcao=Vector((0, 1, 0)), r=0.0032):
    dg = bpy.context.evaluated_depsgraph_get(); arv = BVHTree.FromObject(alvo, dg)
    pts = []
    for x, z in pts2d:
        o = Vector((x, -1.0, z)) if direcao.y > 0 else Vector((x, 1.0, z))
        hit = arv.ray_cast(o, direcao)
        if hit[0] is not None: pts.append(hit[0] + hit[1] * 0.002)
    if len(pts) >= 2: PECAS.append(rigido(tubo(nome, pts, r, 'led', res=6), osso))
pe = cena.objects['Peito']
for s in (-1, 1):
    friso(f'LedPeito{s}', pe, [(0.03 * s, 1.40), (0.08 * s, 1.37), (0.13 * s, 1.36)], 'spine_03')
    friso(f'LedPeitoV{s}', pe, [(0.06 * s, 1.30), (0.085 * s, 1.26), (0.09 * s, 1.21)], 'spine_03')
for L, s in (('l', 1), ('r', -1)):
    hk = OSSOS[f'calf_{L}'][0]
    friso(f'LedCanela{L}', cena.objects[f'Caneleira{L}'], [(hk.x - 0.03, 0.33), (hk.x + 0.03, 0.33)], f'calf_{L}', r=0.004)
    friso(f'LedOmbro{L}', cena.objects[f'Ombreira{L}'], [(0.2 * s, 1.43), (0.24 * s, 1.40)], f'upperarm_{L}', r=0.003)

# ------------------------------------------------------------------------------------------------ juntar, prender ao esqueleto, exportar
for o in PECAS:
    vs = [v.co for v in o.data.vertices]
    if vs:
        tam = max(max(v[i] for v in vs) - min(v[i] for v in vs) for i in range(3))
        if tam > 0.9 or os.environ.get('DEPURA'): print('PECA', o.name, len(vs), round(tam, 2))
bpy.ops.object.select_all(action='DESELECT')
for o in PECAS: o.select_set(True)
bpy.context.view_layer.objects.active = traje
bpy.ops.object.join()
G_OBJ = bpy.context.view_layer.objects.active; G_OBJ.name = 'GuerreiroMarte'
for o in (SUP, SUP_P, MAOS_OBJ, BASE_OBJ): bpy.data.objects.remove(o, do_unlink=True)
G_OBJ.parent = ARM; G_OBJ.matrix_parent_inverse = ARM.matrix_world.inverted()   # mantém no lugar (o esqueleto está deslocado em z)
md = G_OBJ.modifiers.new('Armature', 'ARMATURE'); md.object = ARM
# limpa grupos vazios
for vg in list(G_OBJ.vertex_groups):
    if vg.name not in ARM.data.bones: G_OBJ.vertex_groups.remove(vg)
print('tris', sum(len(p.vertices) - 2 for p in G_OBJ.data.polygons), 'verts', len(G_OBJ.data.vertices))
ARM.name = 'guerreiro_marte'
bpy.ops.object.select_all(action='DESELECT'); ARM.select_set(True); G_OBJ.select_set(True)
bpy.ops.export_scene.gltf(filepath=SAIDA, use_selection=True, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=88, export_skins=True, export_animations=False, export_yup=True)
print('GLB', SAIDA, round(os.path.getsize(SAIDA) / 1e6, 2), 'MB')

# ------------------------------------------------------------------------------------------------ prévias: frente 3/4, frente, costas (fundo escuro como a referência)
if PREVIA:
    os.makedirs(PREVIA, exist_ok=True)
    w = bpy.data.worlds.new('w'); cena.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.32, 0.33, 0.36, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.55   # estúdio cinza: os metais refletem algo (como no jogo, com o env map)
    for rot, en, cor in (((55, 0, 35), 3.5, (1, 0.97, 0.92)), ((65, 0, 215), 2.0, (0.75, 0.82, 1.0)), ((20, 0, 120), 1.2, (1, 1, 1))):
        s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); cena.collection.objects.link(s); s.data.energy = en; s.data.color = cor; s.rotation_euler = [math.radians(a) for a in rot]
    cena.render.engine = 'CYCLES'; cena.cycles.device = 'CPU'; cena.cycles.samples = int(opc('amostras', 32)); cena.cycles.use_denoising = True
    cena.view_settings.view_transform = 'AgX'; cena.render.resolution_x, cena.render.resolution_y = 700, 1100
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cena.collection.objects.link(cam); cena.camera = cam; cam.data.lens = 85
    for nome, ang in (('tq', 30), ('frente', 0), ('costas', 180), ('cabeca', 25)):
        a = math.radians(ang); dist = 6.2 if nome != 'cabeca' else 1.6; alvo = Vector((0, 0, 0.93 if nome != 'cabeca' else 1.68))
        cam.location = alvo + Vector((-math.sin(a) * dist, -math.cos(a) * dist, 0.15 if nome != 'cabeca' else 0.05))
        cam.rotation_euler = (alvo - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cena.render.filepath = os.path.join(PREVIA, f'guerreiro_{nome}.png'); bpy.ops.render.render(write_still=True); print('render', nome)
