#!/usr/bin/env python3
"""O Abençoado — Personagem 3D Anime Estilizado no Blender 4.0.2 + Rig 53 Ossos `game_engine` (10 Dedos Articulados).

Modelagem fiel às 4 vistas da folha de referência (FRENTE | PERFIL DIREITO | COSTAS | PERFIL ESQUERDO):
  - Cabeça e rosto ANIME 3D esculpidos em SubD, olhos âmbar-dourados brilhantes, delineado 3D, sobrancelhas e cabelo preto
    volumoso bagunçado em camadas (~52 mechas fluidas + ahoge).
  - Gola alta preta com filetes dourados, túnica preta, mangas 3/4 largas com barra dourada em ponta, mangas internas justas,
    luvas sem dedos sobre os 5 dedos reais articulados e braçadeiras com ponta em V dourada.
  - Capuz branco/preto abaixado em V nas costas, estola branca assimétrica com broche estrela dourada, pingente losango/cruz
    dourada no peito, brasão geométrico dourado nas costas.
  - Cintura com faixas branca+preta, fivela losango dourada, cordões dourados, painéis brancos assimétricos com filigrana,
    fitas brancas esvoaçantes e sobretudo longo preto com cauda bipartida e estrelas geométricas douradas.
  - Calças pretas folgadas nos joelhos e botas preto/branco/dourado com X dourado nas canelas.

Uso:
  blender -b -P criar_abencoado.py -- [--samples 32] [--shots front,side_r,back,side_l,hero_3q,close_head]
"""
import os
import sys
import math
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler, kdtree

AQUI = os.path.dirname(os.path.abspath(__file__))
TEX_DIR = os.path.join(AQUI, 'tex')
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def get_arg(name, default=None):
    k = '--' + name
    return argv[argv.index(k) + 1] if k in argv else default


OUT_DIR = get_arg('out', os.path.join(AQUI, 'renders'))
SAMPLES = int(get_arg('samples', '32'))
BASE_GLB = get_arg('base', '/home/antigravity/HROSONE/MENTORIA-JARVIS/videos/biblioteca3d/personagens/realistas/maratonista.glb')
os.makedirs(OUT_DIR, exist_ok=True)

# ====================================================================================================
# 1. CENA LIMPA + IMPORTAÇÃO DO ESQUELETO DE 53 OSSOS + POSE ELEGANTE DA FOLHA
# ====================================================================================================
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

bpy.ops.import_scene.gltf(filepath=BASE_GLB)
bpy.context.view_layer.update()

arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
arm.name = 'AbencoadoRig'
arm.data.name = 'AbencoadoRigData'

src_corpo = bpy.data.objects['corpo']
src_roupa = bpy.data.objects['roupa']
src_sapatos = bpy.data.objects['sapatos']
for o in list(bpy.data.objects):
    if o not in (arm, src_corpo, src_roupa, src_sapatos):
        bpy.data.objects.remove(o, do_unlink=True)

# Calibra o esqueleto para a postura firme e elegante das 4 vistas (A-pose estreita com mãos abertas!)
bpy.context.view_layer.objects.active = arm
for side, sgn in (('l', 1.0), ('r', -1.0)):
    pb_ua = arm.pose.bones[f'upperarm_{side}']
    b_ua = arm.data.bones[f'upperarm_{side}']
    pb_ua.matrix = (
        Matrix.Translation(b_ua.head_local)
        @ Matrix.Rotation(math.radians(22.0 * sgn), 4, 'Y')
        @ Matrix.Rotation(math.radians(8.0), 4, 'X')
        @ Matrix.Translation(-b_ua.head_local)
    ) @ pb_ua.matrix
    bpy.context.view_layer.update()

    pb_la = arm.pose.bones[f'lowerarm_{side}']
    cur_dir = (pb_la.tail - pb_la.head).normalized()
    tgt_dir = Vector((0.14 * sgn, -0.05, -0.988)).normalized()
    q_rot = cur_dir.rotation_difference(tgt_dir).to_matrix().to_4x4()
    pb_la.matrix = Matrix.Translation(pb_la.head) @ q_rot @ Matrix.Translation(-pb_la.head) @ pb_la.matrix
    bpy.context.view_layer.update()

    # Dedos levemente curvados naturalmente (iguais à vista FRENTE!)
    for fname, a1, a2, a3 in (
        ('index', 8.0, 12.0, 8.0),
        ('middle', 10.0, 14.0, 9.0),
        ('ring', 12.0, 16.0, 10.0),
        ('pinky', 14.0, 18.0, 11.0),
    ):
        for seg, ang_f in (('01', a1), ('02', a2), ('03', a3)):
            pbf = arm.pose.bones[f'{fname}_{seg}_{side}']
            pbf.rotation_mode = 'XYZ'
            pbf.rotation_euler.x = math.radians(ang_f)

    # Pernas retas com abertura natural elegante
    pb_th = arm.pose.bones[f'thigh_{side}']
    b_th = arm.data.bones[f'thigh_{side}']
    pb_th.matrix = (
        Matrix.Translation(b_th.head_local)
        @ Matrix.Rotation(math.radians(1.6 * sgn), 4, 'Y')
        @ Matrix.Translation(-b_th.head_local)
    ) @ pb_th.matrix
    bpy.context.view_layer.update()

for m_src in (src_corpo, src_roupa, src_sapatos):
    if m_src.data.shape_keys:
        m_src.shape_key_clear()
    if hasattr(m_src.data, 'color_attributes'):
        while len(m_src.data.color_attributes) > 0:
            m_src.data.color_attributes.remove(m_src.data.color_attributes[0])
    if m_src.data.uv_layers:
        m_src.data.uv_layers[0].name = 'UVMap'
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = m_src
    m_src.select_set(True)
    for md in list(m_src.modifiers):
        if md.type == 'ARMATURE':
            bpy.ops.object.modifier_apply(modifier=md.name)

bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')

for m_src in (src_corpo, src_roupa, src_sapatos):
    mw = m_src.matrix_world.copy()
    m_src.parent = None
    m_src.matrix_world = mw
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = m_src
    m_src.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    m_src.parent = arm
    m_src.matrix_parent_inverse = arm.matrix_world.inverted()
    m_src.modifiers.new('Armature', 'ARMATURE').object = arm

BONES_W = {b.name: (arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local) for b in arm.data.bones}
BONE_NAMES = [b.name for b in arm.data.bones]
print(f'[RIG] O Abençoado pronto com {len(BONE_NAMES)} ossos (incluindo 30 ossos dos 10 dedos).')


# ====================================================================================================
# 2. MATERIAIS PBR ANIME-ESTILIZADOS (PRETO NOBRE, MARFIM SEDOSO, OURO METÁLICO, OLHOS ÂMBAR)
# ====================================================================================================
def load_img(fname, non_color=False):
    im = bpy.data.images.load(os.path.join(TEX_DIR, fname), check_existing=True)
    im.colorspace_settings.name = 'Non-Color' if non_color else 'sRGB'
    return im


def make_mat(name, base_col=(0.5, 0.5, 0.5), rough=0.58, met=0.0, coat=0.0, sheen=0.0,
             tex=None, met_tex=None, bump_tex=None, bump_str=0.18, scale=1.0, ao_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*base_col, 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = met
    bsdf.inputs['Coat Weight'].default_value = coat
    if 'Sheen Weight' in bsdf.inputs:
        bsdf.inputs['Sheen Weight'].default_value = sheen

    color_out = None
    if tex or met_tex or bump_tex:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (scale, scale, scale)
        nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
        if tex:
            ti = nt.nodes.new('ShaderNodeTexImage')
            ti.image = load_img(tex, False)
            nt.links.new(mp.outputs['Vector'], ti.inputs['Vector'])
            color_out = ti.outputs['Color']
        if met_tex:
            tm = nt.nodes.new('ShaderNodeTexImage')
            tm.image = load_img(met_tex, True)
            nt.links.new(mp.outputs['Vector'], tm.inputs['Vector'])
            nt.links.new(tm.outputs['Color'], bsdf.inputs['Metallic'])
            # Áreas douradas ficam mais polidas (roughness 0.24), tecido continua fosco (roughness 0.68)!
            mr = nt.nodes.new('ShaderNodeMapRange')
            mr.inputs['From Min'].default_value = 0.0
            mr.inputs['From Max'].default_value = 1.0
            mr.inputs['To Min'].default_value = rough
            mr.inputs['To Max'].default_value = 0.24
            nt.links.new(tm.outputs['Color'], mr.inputs['Value'])
            nt.links.new(mr.outputs['Result'], bsdf.inputs['Roughness'])
        if bump_tex:
            tb = nt.nodes.new('ShaderNodeTexImage')
            tb.image = load_img(bump_tex, True)
            nt.links.new(mp.outputs['Vector'], tb.inputs['Vector'])
            bmp = nt.nodes.new('ShaderNodeBump')
            bmp.inputs['Strength'].default_value = bump_str
            bmp.inputs['Distance'].default_value = 0.003
            nt.links.new(tb.outputs['Color'], bmp.inputs['Height'])
            nt.links.new(bmp.outputs['Normal'], bsdf.inputs['Normal'])

    if ao_strength > 0.0:
        ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
        ao.samples = 8
        ao.inputs['Distance'].default_value = 0.075
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.18
        ramp.color_ramp.elements[0].color = (0.34, 0.34, 0.36, 1.0)
        ramp.color_ramp.elements[1].position = 0.88
        ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        nt.links.new(ao.outputs['AO'], ramp.inputs['Fac'])
        mix_ao = nt.nodes.new('ShaderNodeMix')
        mix_ao.data_type = 'RGBA'
        mix_ao.blend_type = 'MULTIPLY'
        mix_ao.inputs['Factor'].default_value = ao_strength
        if color_out is not None:
            nt.links.new(color_out, mix_ao.inputs['A'])
        else:
            mix_ao.inputs['A'].default_value = (*base_col, 1.0)
        nt.links.new(ramp.outputs['Color'], mix_ao.inputs['B'])
        nt.links.new(mix_ao.outputs['Result'], bsdf.inputs['Base Color'])
    elif color_out is not None:
        nt.links.new(color_out, bsdf.inputs['Base Color'])
    return m


def make_eye_mat():
    m = bpy.data.materials.new('AbencoadoEyeGold')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = 0.30
    bsdf.inputs['Coat Weight'].default_value = 0.12
    bsdf.inputs['Specular IOR Level'].default_value = 0.25
    tc = nt.nodes.new('ShaderNodeTexCoord')
    ti = nt.nodes.new('ShaderNodeTexImage')
    ti.image = load_img('eye_gold_anime.png', False)
    ti.extension = 'EXTEND'
    nt.links.new(tc.outputs['UV'], ti.inputs['Vector'])
    nt.links.new(ti.outputs['Color'], bsdf.inputs['Base Color'])
    # Emissão controlada para os olhos âmbar-dourados brilharem vivos e nítidos sem reflexo branco lavado!
    bsdf.inputs['Emission Strength'].default_value = 0.36
    nt.links.new(ti.outputs['Color'], bsdf.inputs['Emission Color'])
    return m


MAT = {
    'skin': make_mat('AbencoadoSkin', (0.96, 0.80, 0.67), rough=0.48, tex='skin_anime.png', scale=1.5, ao_strength=0.25),
    'eye': make_eye_mat(),
    'lash': make_mat('AbencoadoLash', (0.008, 0.008, 0.010), rough=0.52),
    'mouth': make_mat('AbencoadoMouth', (0.50, 0.29, 0.25), rough=0.52),
    'hair': make_mat('AbencoadoHair', (0.014, 0.014, 0.018), rough=0.45, coat=0.06, sheen=0.0,
                     tex='hair_black.png', bump_tex='hair_black_bump.png', bump_str=0.08, scale=2.2, ao_strength=0.55),
    'black': make_mat('AbencoadoBlackCloth', (0.016, 0.017, 0.021), rough=0.68, sheen=0.04,
                      tex='cloth_black.png', bump_tex='cloth_black_bump.png', bump_str=0.14, scale=3.5, ao_strength=0.68),
    'black_lining': make_mat('AbencoadoLining', (0.14, 0.135, 0.13), rough=0.75, ao_strength=0.60),
    'ivory': make_mat('AbencoadoIvoryCloth', (0.92, 0.90, 0.84), rough=0.54, sheen=0.14,
                      tex='cloth_ivory.png', bump_tex='cloth_ivory_bump.png', bump_str=0.12, scale=3.0, ao_strength=0.55),
    'ivory_gold': make_mat('AbencoadoIvoryGold', (0.92, 0.90, 0.84), rough=0.54, sheen=0.12,
                           tex='ivory_gold_albedo.png', met_tex='ivory_gold_metal.png', scale=1.0, ao_strength=0.50),
    'coat_skirt': make_mat('AbencoadoCoatSkirt', (0.016, 0.017, 0.021), rough=0.66, sheen=0.04,
                           tex='coat_skirt_albedo.png', met_tex='coat_skirt_metal.png', scale=1.0, ao_strength=0.58),
    'back_emblem': make_mat('AbencoadoBackEmblem', (0.016, 0.017, 0.021), rough=0.66, sheen=0.04,
                            tex='back_emblem_albedo.png', met_tex='back_emblem_metal.png', scale=1.0, ao_strength=0.58),
    'gold': make_mat('AbencoadoGoldMetal', (0.88, 0.72, 0.34), rough=0.22, met=0.94, coat=0.35, ao_strength=0.38),
    'leather': make_mat('AbencoadoBlackLeather', (0.014, 0.015, 0.019), rough=0.34, coat=0.25, ao_strength=0.65),
    'sole': make_mat('AbencoadoSole', (0.82, 0.80, 0.75), rough=0.58, ao_strength=0.55),
}


# ====================================================================================================
# 3. HELPERS DE MALHA, PROJEÇÃO KDTree, FITAS ORGÂNICAS E RIGGING
# ====================================================================================================
SKINNED_OBJS = []


def parent_to_rig(obj, single_bone=None):
    obj.parent = arm
    obj.matrix_parent_inverse = arm.matrix_world.inverted()
    for bname in BONE_NAMES:
        if bname not in obj.vertex_groups:
            obj.vertex_groups.new(name=bname)
    if single_bone is not None:
        obj.vertex_groups[single_bone].add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
    mod = obj.modifiers.get('Armature') or obj.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm
    SKINNED_OBJS.append(obj)
    return obj


def add_box_uv(obj, scale=2.2):
    me = obj.data
    uv_layer = me.uv_layers.active or me.uv_layers.new(name='UVMap')
    verts = me.vertices
    for poly in me.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            v = verts[me.loops[li].vertex_index].co
            if ay >= ax and ay >= az:
                s = 1.0 if n.y < 0 else -1.0
                uv = (v.x * s * scale, v.z * scale)
            elif ax >= ay and ax >= az:
                s = 1.0 if n.x >= 0 else -1.0
                uv = (v.y * s * scale, v.z * scale)
            else:
                uv = (v.x * scale, v.y * scale)
            uv_layer.data[li].uv = uv


def apply_mods(obj, *mods):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    for mtype, cfg in mods:
        md = obj.modifiers.new(mtype, mtype)
        for k, v in cfg.items():
            setattr(md, k, v)
        bpy.ops.object.modifier_apply(modifier=md.name)
    obj.select_set(False)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


class SuperficieCorpo:
    def __init__(self, ob_corpo):
        if hasattr(ob_corpo.data, 'calc_normals'):
            ob_corpo.data.calc_normals()
        self.ob = ob_corpo
        self.verts = ob_corpo.data.vertices
        n = len(self.verts)
        self.kd = kdtree.KDTree(n)
        for i, v in enumerate(self.verts):
            self.kd.insert(v.co, i)
        self.kd.balance()
        self.pesos = [{} for _ in range(n)]
        vg_names = {vg.index: vg.name for vg in ob_corpo.vertex_groups}
        for i, v in enumerate(self.verts):
            for g in v.groups:
                if g.weight > 1e-4 and g.group in vg_names:
                    self.pesos[i][vg_names[g.group]] = g.weight

    def projetar(self, pt, k=10):
        hits = self.kd.find_n(Vector(pt), k)
        p_acc = Vector((0.0, 0.0, 0.0))
        n_acc = Vector((0.0, 0.0, 0.0))
        w_sum = 0.0
        pesos_acc = {}
        for co, idx, dist in hits:
            w = 1.0 / (dist + 0.004) ** 2
            p_acc += co * w
            n_acc += self.verts[idx].normal * w
            w_sum += w
            for bn, bw in self.pesos[idx].items():
                pesos_acc[bn] = pesos_acc.get(bn, 0.0) + bw * w
        p_surf = p_acc / w_sum
        n_surf = n_acc.normalized()
        tot_b = sum(pesos_acc.values()) or 1.0
        pesos_top = sorted(((bn, bw / tot_b) for bn, bw in pesos_acc.items()), key=lambda x: -x[1])[:4]
        return p_surf, n_surf, pesos_top


def make_round_solid(name, size, loc, mat_key, bone='spine_03', rot=(0, 0, 0),
                     power=3.0, taper_z=1.0, taper_y=1.0, subdiv=1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    hx, hy, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        m = max(abs(x), abs(y), abs(z))
        if m > 1e-6:
            nx, ny, nz = x / m, y / m, z / m
            d = (abs(nx) ** power + abs(ny) ** power + abs(nz) ** power) ** (1.0 / power)
            sx, sy, sz = (nx / d) * m, (ny / d) * m, (nz / d) * m
        else:
            sx = sy = sz = 0.0
        tz = 1.0 + (taper_z - 1.0) * ((sz + 1.0) * 0.5)
        ty = 1.0 + (taper_y - 1.0) * ((sy + 1.0) * 0.5)
        v.co = Vector((sx * hx * tz * ty, sy * hy * tz, sz * hz))
    xf = Matrix.LocRotScale(Vector(loc), Euler(rot, 'XYZ'), Vector((1, 1, 1)))
    bmesh.ops.transform(bm, matrix=xf, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    obj.data.materials.append(MAT[mat_key])
    if subdiv > 0:
        apply_mods(obj, ('SUBSURF', {'levels': subdiv, 'render_levels': subdiv}))
    else:
        for p in obj.data.polygons:
            p.use_smooth = True
    add_box_uv(obj, scale=2.5)
    return parent_to_rig(obj, single_bone=bone)


def make_cyl(name, r1, h, loc, mat_key, bone='spine_03', rot=(0, 0, 0), r2=None, seg=24, bevel=0.002):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r1 if r2 is None else r2, depth=h)
    xf = Matrix.LocRotScale(Vector(loc), Euler(rot, 'XYZ'), Vector((1, 1, 1)))
    bmesh.ops.transform(bm, matrix=xf, verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    obj.data.materials.append(MAT[mat_key])
    if bevel > 0:
        apply_mods(obj, ('BEVEL', {'width': bevel, 'segments': 2, 'limit_method': 'ANGLE', 'angle_limit': math.radians(38), 'use_clamp_overlap': True}))
    else:
        for p in obj.data.polygons:
            p.use_smooth = True
    add_box_uv(obj, scale=2.8)
    return parent_to_rig(obj, single_bone=bone)


def make_tube(name, pts, radius, mat_key, bone='spine_03', res=10):
    cv = bpy.data.curves.new(name, 'CURVE')
    cv.dimensions = '3D'
    cv.bevel_depth = radius
    cv.bevel_resolution = 5
    cv.resolution_u = res
    sp = cv.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = Vector(p)
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cv)
    scene.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.view_layer.objects.active
    o.select_set(False)
    o.data.materials.clear()
    o.data.materials.append(MAT[mat_key])
    for p in o.data.polygons:
        p.use_smooth = True
    add_box_uv(o, scale=4.0)
    return parent_to_rig(o, single_bone=bone)


def make_ribbon_surface(name, center_pts, widths, normal_hints, mat_key, bone='pelvis',
                        thick=0.0055, subdiv=1, preserve_uv=True, v_flip=False):
    """Cria uma faixa/painel de tecido fluido com UV exato [0,1]x[0,1] (ideal para bordados dourados e fitas!)."""
    pts = [Vector(p) for p in center_pts]
    n = len(pts)
    bm = bmesh.new()
    nu = 7
    grid = []
    vert_uv = {}
    for i in range(n):
        v_coord = (1.0 - i / (n - 1)) if v_flip else (i / (n - 1))
        t = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        nh = Vector(normal_hints[i]).normalized()
        side = t.cross(nh)
        side = side.normalized() if side.length > 1e-5 else Vector((1, 0, 0))
        norm = side.cross(t).normalized()
        hw = widths[i] * 0.5
        row = []
        for iu in range(nu):
            u_coord = iu / (nu - 1)
            s = u_coord * 2.0 - 1.0
            # Leve curvatura orgânica de dobra de tecido no meio da faixa
            bulge = 0.0055 * (1.0 - s * s)
            bv = bm.verts.new(pts[i] + side * (s * hw) + norm * bulge)
            row.append(bv)
            vert_uv[bv] = (u_coord, v_coord)
        grid.append(row)
    for i in range(n - 1):
        for iu in range(nu - 1):
            bm.faces.new((grid[i][iu], grid[i][iu + 1], grid[i + 1][iu + 1], grid[i + 1][iu]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv_l = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for lp in f.loops:
            lp[uv_l].uv = vert_uv[lp.vert]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    ob.data.materials.append(MAT[mat_key])
    mods = [('SOLIDIFY', {'thickness': thick, 'offset': 0.0, 'use_even_offset': False, 'use_quality_normals': True})]
    if subdiv > 0:
        mods.append(('SUBSURF', {'levels': subdiv, 'render_levels': subdiv}))
    apply_mods(ob, *mods)
    if not preserve_uv:
        add_box_uv(ob, scale=2.6)
    return parent_to_rig(ob, single_bone=bone)


def make_diamond_ornament(name, center, rot, sx, sz, thick, bone='spine_03', mat_key='gold'):
    """Cria um broche/pingente losango/estrela vazado dourado em 3D metálico (idêntico à folha!)."""
    pts = [
        Vector((0.0, 0.0, sz)),
        Vector((sx, 0.0, 0.0)),
        Vector((0.0, 0.0, -sz)),
        Vector((-sx, 0.0, 0.0)),
    ]
    xf = Matrix.LocRotScale(Vector(center), Euler(rot, 'XYZ'), Vector((1, 1, 1)))
    wpts = [xf @ p for p in pts]
    objs = []
    # Moldura losango + cruz central
    for i in range(4):
        objs.append(make_tube(f'{name}_E{i}', [wpts[i], wpts[(i + 1) % 4]], thick, mat_key, bone=bone, res=4))
    objs.append(make_tube(f'{name}_V', [xf @ Vector((0, 0, sz * 1.25)), xf @ Vector((0, 0, -sz * 1.25))], thick * 0.85, mat_key, bone=bone, res=4))
    objs.append(make_tube(f'{name}_H', [xf @ Vector((-sx * 1.12, 0, 0)), xf @ Vector((sx * 1.12, 0, 0))], thick * 0.80, mat_key, bone=bone, res=4))
    return objs


def make_body_shell(name, base_ob, filter_fn, offset=0.008, thick=0.006, mat_key='black',
                    smooth_iters=3, uv_scale=2.6, deform_fn=None):
    ob = base_ob.copy()
    ob.name = name
    ob.data = base_ob.data.copy()
    scene.collection.objects.link(ob)
    ob.parent = None
    ob.modifiers.clear()

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    bm.normal_update()
    apagar = [v for v in bm.verts if not filter_fn(v.co)]
    bmesh.ops.delete(bm, geom=apagar, context='VERTS')
    for v in bm.verts:
        v.co += v.normal * offset
        if deform_fn is not None:
            v.co = deform_fn(v.co, v.normal)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()

    ob.data.materials.clear()
    ob.data.materials.append(MAT[mat_key])
    mods = []
    if smooth_iters > 0:
        mods.append(('SMOOTH', {'factor': 0.52, 'iterations': smooth_iters}))
    if thick > 0:
        mods.append(('SOLIDIFY', {'thickness': thick, 'offset': 1.0, 'use_even_offset': False, 'use_quality_normals': True}))
    if mods:
        apply_mods(ob, *mods)
    else:
        for p in ob.data.polygons:
            p.use_smooth = True
    add_box_uv(ob, scale=uv_scale)
    return parent_to_rig(ob, single_bone=None)


# ====================================================================================================
# 4. CABEÇA & ROSTO ANIME 3D ESCULPIDO + OLHOS ÂMBAR VISÍVEIS + CABELO PRETO EM CAMADAS (~78 MECHAS!)
# ====================================================================================================
def make_anime_lock(bm, pts, widths, thicks, center_pt, mat_idx=0):
    """Cria uma mecha anime 3D larga na raiz com ponta afiada e aresta central orientada para fora (sem torcer!)."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    rings = []
    prev_side = None
    for i, p in enumerate(pts):
        t = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        out = (p - center_pt)
        if out.length < 1e-4:
            out = Vector((0, -1, 0))
        else:
            out = out.normalized()
        side = t.cross(out)
        if side.length < 1e-4:
            side = t.cross(Vector((0, 0, 1)))
        side.normalize()
        if prev_side is not None and side.dot(prev_side) < 0:
            side = -side
        prev_side = side
        norm = side.cross(t).normalized()
        if norm.dot(out) < 0:
            norm = -norm
        w = widths[i]
        th = thicks[i]
        if i == n - 1 or (w < 1e-4 and th < 1e-4):
            rings.append([bm.verts.new(p)])
        else:
            # Seção em diamante/folha anime: dorso suave + crista frontal nítida para brilhos limpos!
            ring = [
                bm.verts.new(p + side * w),
                bm.verts.new(p + side * (w * 0.42) + norm * (th * 0.72)),
                bm.verts.new(p + norm * th),
                bm.verts.new(p - side * (w * 0.42) + norm * (th * 0.72)),
                bm.verts.new(p - side * w),
                bm.verts.new(p - norm * (th * 0.45)),
            ]
            rings.append(ring)
    for i in range(n - 1):
        r0, r1 = rings[i], rings[i + 1]
        if len(r0) == 1:
            continue
        if len(r1) == 1:
            tip = r1[0]
            for k in range(6):
                f = bm.faces.new((r0[k], r0[(k + 1) % 6], tip))
                f.material_index = mat_idx
        else:
            for k in range(6):
                f = bm.faces.new((r0[k], r0[(k + 1) % 6], r1[(k + 1) % 6], r1[k]))
                f.material_index = mat_idx
    if len(rings[0]) == 6:
        f_cap = bm.faces.new(rings[0][::-1])
        f_cap.material_index = mat_idx


def build_anime_head_and_hair():
    # Centro anatômico da cabeça anime (proporção elegante de pescoço acima da gola alta!)
    C = Vector((0.0, -0.044, 1.706))

    # 4.1 Pescoço esguio anime (liga limpo ao torso sob a gola alta)
    make_cyl('Anime_Neck', 0.043, 0.128, (0.0, -0.038, 1.594), 'skin', 'neck_01', r2=0.040, seg=28, bevel=0.004)

    # 4.2 Cabeça e Rosto Anime Esculpido Parametricamente (queixo em V elegante + perfil de nariz anime nítido!)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=56, v_segments=40, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        rx = 0.088
        ry = 0.098
        rz = 0.114

        # Maxilar esguio afinando em V anime até o queixo delicado
        if z < -0.08:
            t_j = min(1.0, (-0.08 - z) / 0.92)
            rx *= (1.0 - 0.58 * (t_j ** 1.32))
            if y < 0:
                ry *= (1.0 - 0.20 * (t_j ** 1.55))
                z -= 0.055 * (t_j ** 1.9) * max(0.0, -y)
            else:
                ry *= (1.0 - 0.48 * (t_j ** 1.25))

        # Face frontal suavemente achatada para assentamento perfeito dos olhos anime
        if y < -0.40 and -0.40 < z < 0.35:
            flat = math.exp(-((z - 0.0) / 0.38) ** 2) * (1.0 - min(1.0, (abs(x) / 0.80) ** 2))
            ry *= (1.0 - 0.055 * flat)

        px = x * rx
        py = y * ry
        pz = z * rz

        if y < -0.55:
            # Leve rebaixo anatômico nas órbitas dos olhos para profundidade natural
            for sx in (-1.0, 1.0):
                orb = math.exp(-(((px - 0.031 * sx) / 0.020) ** 2)) * math.exp(-(((pz + 0.004) / 0.013) ** 2))
                py += 0.0038 * orb
            # Nariz anime delicado e bem recortado no perfil (ponte + ponta aguda + filtro suave!)
            nose_tip = math.exp(-((px / 0.0105) ** 2)) * math.exp(-(((pz + 0.024) / 0.014) ** 2))
            nose_bridge = math.exp(-((px / 0.009) ** 2)) * math.exp(-(((pz + 0.008) / 0.016) ** 2))
            py -= 0.0165 * nose_tip + 0.0065 * nose_bridge
            # Leve recuo abaixo do nariz (filtro) + lábios suaves + queixo definido no perfil
            philtrum = math.exp(-((px / 0.015) ** 2)) * math.exp(-(((pz + 0.044) / 0.008) ** 2))
            py += 0.0028 * philtrum
            lip_u = math.exp(-((px / 0.015) ** 2)) * math.exp(-(((pz + 0.053) / 0.005) ** 2))
            lip_l = math.exp(-((px / 0.013) ** 2)) * math.exp(-(((pz + 0.062) / 0.005) ** 2))
            py -= 0.0036 * lip_u + 0.0028 * lip_l
            chin_dip = math.exp(-((px / 0.016) ** 2)) * math.exp(-(((pz + 0.072) / 0.007) ** 2))
            py += 0.0032 * chin_dip

        v.co = Vector((px, py, pz)) + C

    me_hd = bpy.data.meshes.new('Anime_Head')
    bm.to_mesh(me_hd)
    bm.free()
    ob_hd = bpy.data.objects.new('Anime_Head', me_hd)
    scene.collection.objects.link(ob_hd)
    ob_hd.data.materials.append(MAT['skin'])
    apply_mods(ob_hd, ('SUBSURF', {'levels': 1, 'render_levels': 1}))
    add_box_uv(ob_hd, scale=3.0)
    parent_to_rig(ob_hd, single_bone='head')
    bpy.context.view_layer.update()

    def face_surface(px, pz, fwd_offset=0.0024):
        """Projeta ponto (px, pz) exatamente sobre a superfície frontal do rosto via raycast (ZERO clipping!)."""
        hit, loc, norm, _ = ob_hd.ray_cast(C + Vector((px, -0.30, pz)), Vector((0.0, 1.0, 0.0)))
        if hit:
            return loc + norm.normalized() * fwd_offset
        return C + Vector((px, -0.098 - fwd_offset, pz))

    # Orelhas anime delicadas
    for s in (-1.0, 1.0):
        make_round_solid(f'Anime_Ear_{s}', (0.015, 0.025, 0.042), C + Vector((0.082 * s, 0.005, -0.014)),
                         'skin', 'head', rot=(math.radians(8), math.radians(-10 * s), math.radians(-16 * s)),
                         power=2.3, taper_z=0.74, subdiv=1)

    # Linha delicada da boca (expressão serena idêntica à folha!)
    make_tube('Anime_MouthLine', [
        face_surface(-0.013, -0.056, 0.0012),
        face_surface(0.0, -0.055, 0.0014),
        face_surface(0.013, -0.056, 0.0012),
    ], 0.0011, 'mouth', bone='head', res=6)

    # 4.3 Olhos Anime Âmbar-Dourados 3D (olhar sereno e marcante de protagonista anime!) + Delineado + Sobrancelhas!
    for s in (-1.0, 1.0):
        bm_e = bmesh.new()
        nu_e, nv_e = 11, 7
        eg = []
        euv = {}
        ew = 0.032
        eh = 0.0158
        for iv in range(nv_e):
            v0 = iv / (nv_e - 1)
            sv = v0 * 2.0 - 1.0  # -1 baixo .. +1 topo
            row = []
            for iu in range(nu_e):
                u0 = iu / (nu_e - 1)
                su = u0 * 2.0 - 1.0  # -1 esq .. +1 dir
                arch_h = math.sqrt(max(0.06, 1.0 - (su * 0.94) ** 2))
                tilt = 0.0026 * su * s
                px = (0.031 * s) + su * (ew * 0.5)
                pz = -0.005 + sv * (eh * 0.5) * arch_h + tilt
                cornea = 0.0014 * (1.0 - min(1.0, su * su + sv * sv * 0.5))
                pt_e = face_surface(px, pz, fwd_offset=0.0022 + cornea)
                bv = bm_e.verts.new(pt_e)
                row.append(bv)
                # Recorta 12% do topo da íris sob a pálpebra superior para olhar calmo e confiante!
                euv[bv] = (u0 if s > 0 else 1.0 - u0, 0.06 + v0 * 0.80)
            eg.append(row)
        for iv in range(nv_e - 1):
            for iu in range(nu_e - 1):
                bm_e.faces.new((eg[iv][iu], eg[iv][iu + 1], eg[iv + 1][iu + 1], eg[iv + 1][iu]))
        bmesh.ops.recalc_face_normals(bm_e, faces=bm_e.faces)
        if sum(f.normal.y for f in bm_e.faces) > 0:
            bmesh.ops.reverse_faces(bm_e, faces=bm_e.faces)
        uv_l = bm_e.loops.layers.uv.new('UVMap')
        for f in bm_e.faces:
            for lp in f.loops:
                lp[uv_l].uv = euv[lp.vert]
        me_e = bpy.data.meshes.new(f'Anime_Eye_{s}')
        bm_e.to_mesh(me_e)
        bm_e.free()
        ob_e = bpy.data.objects.new(f'Anime_Eye_{s}', me_e)
        scene.collection.objects.link(ob_e)
        ob_e.data.materials.append(MAT['eye'])
        for p in ob_e.data.polygons:
            p.use_smooth = True
        parent_to_rig(ob_e, single_bone='head')

        # Delineado superior preto marcante em arco + leve asa no canto externo
        lash_pts = []
        for k in range(7):
            tk = k / 6.0
            su = -1.05 + tk * 2.18
            arch_h = math.sqrt(max(0.02, 1.0 - min(0.98, (su * 0.90) ** 2)))
            px = (0.031 * s) + (su * s) * (ew * 0.5)
            pz = -0.005 + (eh * 0.52) * arch_h + 0.0026 * su
            lash_pts.append(face_surface(px, pz, fwd_offset=0.0040))
        make_tube(f'Anime_UpperLash_{s}', lash_pts, 0.0024, 'lash', bone='head', res=8)

        # Cílio inferior fino + sobrancelha séria anime!
        low_pts = [
            face_surface((0.031 - 0.011) * s, -0.0118, 0.0034),
            face_surface(0.031 * s, -0.0128, 0.0034),
            face_surface((0.031 + 0.013) * s, -0.0102, 0.0034),
        ]
        make_tube(f'Anime_LowerLash_{s}', low_pts, 0.0009, 'lash', bone='head', res=6)

        brow_pts = [
            face_surface(0.011 * s, 0.0115, 0.0034),
            face_surface(0.029 * s, 0.0148, 0.0034),
            face_surface(0.049 * s, 0.0145, 0.0034),
        ]
        make_tube(f'Anime_Brow_{s}', brow_pts, 0.0018, 'lash', bone='head', res=6)

    # 4.4 Cabelo Preto Anime Volumoso, Repicado e Bagunçado em Camadas (~78 mechas, franja varrida descendo até os olhos!)
    bm_h = bmesh.new()
    bmesh.ops.create_uvsphere(bm_h, u_segments=32, v_segments=22, radius=1.0)
    del_f = [f for f in bm_h.faces if (f.calc_center_median().y < -0.10 and f.calc_center_median().z < 0.44) or f.calc_center_median().z < -0.58]
    bmesh.ops.delete(bm_h, geom=del_f, context='FACES')
    for v in bm_h.verts:
        p = v.co
        v.co = Vector((p.x * 0.095, p.y * 0.106, p.z * 0.118)) + C + Vector((0.0, 0.006, 0.010))

    # --- CAMADA 1: FRANJA EM V MULTICAMADAS DESCENDO SUAVE SOBRE AS SOBRANCELHAS E ENTRE OS OLHOS! ---
    dz = -0.014  # acompanha C.z = 1.706
    bangs = [
        # Mecha central longa em V afiado descendo entre os dois olhos dourados até a ponte do nariz!
        ([(0.000, -0.052, 1.848 + dz), (0.004, -0.118, 1.812 + dz), (0.006, -0.148, 1.756 + dz), (0.002, -0.150, 1.694 + dz)],
         [0.030, 0.025, 0.015, 0.0], [0.015, 0.013, 0.008, 0.0]),
        # Mechas centrais varridas em diagonal sobre as sobrancelhas (assimetria natural anime!)
        ([(0.014, -0.050, 1.848 + dz), (0.028, -0.118, 1.810 + dz), (0.038, -0.146, 1.756 + dz), (0.024, -0.146, 1.708 + dz)],
         [0.032, 0.027, 0.016, 0.0], [0.015, 0.012, 0.007, 0.0]),
        ([(-0.014, -0.050, 1.848 + dz), (-0.026, -0.118, 1.810 + dz), (-0.034, -0.146, 1.758 + dz), (-0.018, -0.146, 1.710 + dz)],
         [0.032, 0.027, 0.016, 0.0], [0.015, 0.012, 0.007, 0.0]),
        # Mechas sobre os cantos externos dos olhos descendo rente às sobrancelhas
        ([(0.028, -0.048, 1.845 + dz), (0.050, -0.112, 1.806 + dz), (0.062, -0.136, 1.752 + dz), (0.052, -0.134, 1.706 + dz)],
         [0.032, 0.026, 0.015, 0.0], [0.015, 0.012, 0.007, 0.0]),
        ([(-0.028, -0.048, 1.845 + dz), (-0.050, -0.112, 1.806 + dz), (-0.062, -0.136, 1.752 + dz), (-0.050, -0.134, 1.704 + dz)],
         [0.032, 0.026, 0.015, 0.0], [0.015, 0.012, 0.007, 0.0]),
        # Sub-camada frontal interna (enche completamente a testa sem vãos!)
        ([(0.010, -0.060, 1.842 + dz), (0.016, -0.122, 1.802 + dz), (0.018, -0.142, 1.760 + dz), (0.012, -0.142, 1.724 + dz)],
         [0.026, 0.022, 0.013, 0.0], [0.011, 0.009, 0.006, 0.0]),
        ([(-0.010, -0.060, 1.842 + dz), (-0.016, -0.122, 1.802 + dz), (-0.018, -0.142, 1.760 + dz), (-0.012, -0.142, 1.724 + dz)],
         [0.026, 0.022, 0.013, 0.0], [0.011, 0.009, 0.006, 0.0]),
        # Mechas longas das têmporas descendo junto às bochechas até o maxilar (FRENTE & PERFIL!)
        ([(0.046, -0.042, 1.838 + dz), (0.078, -0.095, 1.798 + dz), (0.088, -0.108, 1.732 + dz), (0.072, -0.096, 1.652 + dz)],
         [0.034, 0.028, 0.017, 0.0], [0.016, 0.013, 0.008, 0.0]),
        ([(-0.046, -0.042, 1.838 + dz), (-0.078, -0.095, 1.798 + dz), (-0.088, -0.108, 1.732 + dz), (-0.072, -0.096, 1.652 + dz)],
         [0.034, 0.028, 0.017, 0.0], [0.016, 0.013, 0.008, 0.0]),
        ([(0.058, -0.030, 1.825 + dz), (0.092, -0.072, 1.775 + dz), (0.098, -0.078, 1.708 + dz), (0.082, -0.068, 1.642 + dz)],
         [0.032, 0.025, 0.015, 0.0], [0.015, 0.011, 0.007, 0.0]),
        ([(-0.058, -0.030, 1.825 + dz), (-0.092, -0.072, 1.775 + dz), (-0.098, -0.078, 1.708 + dz), (-0.082, -0.068, 1.642 + dz)],
         [0.032, 0.025, 0.015, 0.0], [0.015, 0.011, 0.007, 0.0]),
        # Mechas finas delicadas avançando levemente no contorno do rosto (perfil estiloso!)
        ([(0.038, -0.048, 1.832 + dz), (0.068, -0.105, 1.786 + dz), (0.076, -0.118, 1.736 + dz), (0.066, -0.112, 1.682 + dz)],
         [0.022, 0.016, 0.010, 0.0], [0.010, 0.008, 0.005, 0.0]),
        ([(-0.038, -0.048, 1.832 + dz), (-0.068, -0.105, 1.786 + dz), (-0.076, -0.118, 1.736 + dz), (-0.066, -0.112, 1.682 + dz)],
         [0.022, 0.016, 0.010, 0.0], [0.010, 0.008, 0.005, 0.0]),
    ]
    for pts, ws, ts in bangs:
        make_anime_lock(bm_h, pts, ws, ts, C)

    # --- CAMADA 2: TUFOS LATERAIS BAGUNÇADOS E TOPO VOLUMOSO + AHOGE (SILHUETA ANIME ICÔNICA!) ---
    side_and_top = [
        ([(0.055, -0.022, 1.835 + dz), (0.108, -0.042, 1.800 + dz), (0.146, -0.046, 1.762 + dz)],
         [0.036, 0.024, 0.0], [0.017, 0.011, 0.0]),
        ([(-0.055, -0.022, 1.835 + dz), (-0.108, -0.042, 1.800 + dz), (-0.146, -0.046, 1.762 + dz)],
         [0.036, 0.024, 0.0], [0.017, 0.011, 0.0]),
        ([(0.072, -0.012, 1.792 + dz), (0.120, -0.022, 1.750 + dz), (0.152, -0.018, 1.718 + dz)],
         [0.034, 0.022, 0.0], [0.016, 0.010, 0.0]),
        ([(-0.072, -0.012, 1.792 + dz), (-0.120, -0.022, 1.750 + dz), (-0.152, -0.018, 1.718 + dz)],
         [0.034, 0.022, 0.0], [0.016, 0.010, 0.0]),
        ([(0.076, 0.008, 1.748 + dz), (0.118, 0.012, 1.702 + dz), (0.136, 0.018, 1.668 + dz)],
         [0.030, 0.019, 0.0], [0.014, 0.009, 0.0]),
        ([(-0.076, 0.008, 1.748 + dz), (-0.118, 0.012, 1.702 + dz), (-0.136, 0.018, 1.668 + dz)],
         [0.030, 0.019, 0.0], [0.014, 0.009, 0.0]),
        ([(0.000, -0.015, 1.842 + dz), (0.032, -0.055, 1.862 + dz), (0.088, -0.078, 1.825 + dz), (0.124, -0.072, 1.775 + dz)],
         [0.038, 0.034, 0.022, 0.0], [0.018, 0.015, 0.010, 0.0]),
        ([(0.000, -0.015, 1.842 + dz), (-0.032, -0.055, 1.862 + dz), (-0.088, -0.078, 1.825 + dz), (-0.124, -0.072, 1.775 + dz)],
         [0.038, 0.034, 0.022, 0.0], [0.018, 0.015, 0.010, 0.0]),
        ([(0.000, -0.010, 1.848 + dz), (0.048, -0.018, 1.868 + dz), (0.102, -0.010, 1.832 + dz), (0.132, 0.005, 1.782 + dz)],
         [0.038, 0.034, 0.022, 0.0], [0.018, 0.015, 0.010, 0.0]),
        ([(0.000, -0.010, 1.848 + dz), (-0.048, -0.018, 1.868 + dz), (-0.102, -0.010, 1.832 + dz), (-0.132, 0.005, 1.782 + dz)],
         [0.038, 0.034, 0.022, 0.0], [0.018, 0.015, 0.010, 0.0]),
        ([(0.002, -0.035, 1.848 + dz), (0.012, -0.048, 1.894 + dz), (0.042, -0.052, 1.888 + dz)],
         [0.015, 0.009, 0.0], [0.008, 0.005, 0.0]),
        ([(-0.012, -0.028, 1.852 + dz), (-0.038, -0.045, 1.886 + dz), (-0.068, -0.048, 1.868 + dz)],
         [0.022, 0.014, 0.0], [0.010, 0.006, 0.0]),
        ([(0.018, -0.022, 1.852 + dz), (0.052, -0.032, 1.882 + dz), (0.084, -0.034, 1.858 + dz)],
         [0.022, 0.014, 0.0], [0.010, 0.006, 0.0]),
        ([(-0.006, 0.010, 1.852 + dz), (-0.025, 0.055, 1.880 + dz), (-0.052, 0.095, 1.852 + dz)],
         [0.026, 0.016, 0.0], [0.012, 0.007, 0.0]),
        ([(0.012, 0.012, 1.852 + dz), (0.036, 0.058, 1.878 + dz), (0.064, 0.098, 1.848 + dz)],
         [0.026, 0.016, 0.0], [0.012, 0.007, 0.0]),
    ]
    for pts, ws, ts in side_and_top:
        make_anime_lock(bm_h, pts, ws, ts, C)

    # --- CAMADA 3: COROA TRASEIRA CHEIA, MECHAS REPICADAS MÉDIAS E NUCA EM PONTAS (COSTAS & PERFIS!) ---
    for idx, ang_deg in enumerate(range(-170, 185, 16)):
        if -58 < ang_deg < 58:
            continue
        rad = math.radians(ang_deg)
        sx, sy = math.sin(rad), -math.cos(rad)
        # Tier superior (volume arredondado-repicado envolvendo toda a coroa traseira)
        jitter = ((idx % 3) - 1) * 0.012
        p0 = C + Vector((sx * 0.036, sy * 0.044 + 0.006, 0.136))
        p1 = C + Vector((sx * 0.106, sy * 0.118 + 0.008, 0.084 + jitter * 0.4))
        p2 = C + Vector((sx * 0.132, sy * 0.144 + 0.010, 0.002 + jitter))
        p3 = C + Vector((sx * 0.126, sy * 0.138 + 0.012, -0.068 - (idx % 2) * 0.022))
        make_anime_lock(bm_h, [p0, p1, p2, p3], [0.036, 0.034, 0.022, 0.0], [0.018, 0.016, 0.010, 0.0], C)

        # Tier médio abrindo levemente para fora (silhueta repicada de perfil e costas!)
        if idx % 2 == 0:
            m0 = C + Vector((sx * 0.084, sy * 0.094 + 0.008, 0.045))
            m1 = C + Vector((sx * 0.128, sy * 0.140 + 0.010, -0.005))
            m2 = C + Vector((sx * 0.148, sy * 0.158 + 0.012, -0.042 + jitter * 0.5))
            make_anime_lock(bm_h, [m0, m1, m2], [0.030, 0.020, 0.0], [0.014, 0.009, 0.0], C)

        # Tier inferior na nuca (pontinhas afiadas descendo até a gola em COSTAS e PERFIS!)
        if abs(ang_deg) >= 95:
            q0 = C + Vector((sx * 0.086, sy * 0.096 + 0.008, -0.022))
            q1 = C + Vector((sx * 0.094, sy * 0.106 + 0.010, -0.075))
            q2 = C + Vector((sx * 0.084, sy * 0.098 + 0.012, -0.124 - (idx % 3) * 0.010))
            make_anime_lock(bm_h, [q0, q1, q2], [0.028, 0.018, 0.0], [0.013, 0.008, 0.0], C)

    bmesh.ops.recalc_face_normals(bm_h, faces=bm_h.faces)
    me_h = bpy.data.meshes.new('Anime_Hair')
    bm_h.to_mesh(me_h)
    bm_h.free()
    ob_h = bpy.data.objects.new('Anime_Hair', me_h)
    scene.collection.objects.link(ob_h)
    ob_h.data.materials.append(MAT['hair'])
    apply_mods(ob_h, ('SUBSURF', {'levels': 1, 'render_levels': 1}))
    add_box_uv(ob_h, scale=3.2)
    parent_to_rig(ob_h, single_bone='head')


# ====================================================================================================
# 5. MÃOS REAIS + LUVAS SEM DEDOS + BRAÇADEIRAS DOURADAS (53 OSSOS ARTICULADOS!)
# ====================================================================================================
def build_hands_and_gloves():
    la_l0, la_l1 = BONES_W['lowerarm_l']
    la_r0, la_r1 = BONES_W['lowerarm_r']
    dir_l = (la_l1 - la_l0).normalized()
    dir_r = (la_r1 - la_r0).normalized()
    len_l = (la_l1 - la_l0).length

    # 5.1 Mãos reais em pele anime limpa (preserva 100% das 30 falanges!)
    maos = make_body_shell(
        'Anime_HandsSkin', src_corpo,
        lambda p: abs(p.x) > 0.20 and p.z < 1.15 and (((p - la_l0).dot(dir_l) if p.x >= 0 else (p - la_r0).dot(dir_r)) / len_l) >= 0.80,
        offset=0.0, thick=0.0, mat_key='skin', smooth_iters=0, uv_scale=4.0
    )

    # 5.2 Luvas pretas sem dedos (cobrem dorso da mão até as falanges proximais, deixando dedos livres!)
    make_body_shell(
        'Gloves_BlackFingerless', src_corpo,
        lambda p: abs(p.x) > 0.20 and p.z < 1.12 and 0.84 <= (((p - la_l0).dot(dir_l) if p.x >= 0 else (p - la_r0).dot(dir_r)) / len_l) <= 1.24 and p.z > 0.862,
        offset=0.0028, thick=0.0026, mat_key='leather', smooth_iters=1, uv_scale=5.0
    )

    # 5.3 Braçadeiras / punhos dourados com ponta em V no dorso da mão (FRENTE, COSTAS, PERFIS!)
    for side, sgn in (('l', 1.0), ('r', -1.0)):
        l0, l1 = BONES_W[f'lowerarm_{side}']
        d_l = (l1 - l0).normalized()
        cuff_p = l0.lerp(l1, 0.90)
        make_cyl(f'WristGoldRing_{side}', 0.044, 0.016, cuff_p, 'gold', f'lowerarm_{side}',
                 rot=d_l.to_track_quat('Z', 'Y').to_euler(), r2=0.042, seg=24, bevel=0.003)
        # Ponta em V dourada sobre o dorso da luva
        h0, _ = BONES_W[f'hand_{side}']
        mid0 = BONES_W[f'middle_01_{side}'][0]
        v_p = h0.lerp(mid0, 0.35) + Vector((0.022 * sgn, 0.0, 0.0))
        make_diamond_ornament(f'GloveGoldV_{side}', v_p, (0, math.radians(90), 0), 0.014, 0.024, 0.0028, bone=f'hand_{side}')
    return maos


# ====================================================================================================
# 6. TÚNICA FITTED ANIME, GOLA ALTA, CAPUZ BRANCO EM V, ESTOLA, MANTO, BRASÃO, SOBRETUDO, CALÇA & BOTAS
# ====================================================================================================
def _torso_profile(z):
    """Retorna (cy, rx, ry) do tronco anime esguio e atlético de z=0.95 (quadril) até z=1.535 (base do pescoço)."""
    t = max(0.0, min(1.0, (z - 0.95) / (1.535 - 0.95)))
    # Eixo Y acompanha suavemente a coluna até o pescoço
    cy = 0.002 * (1.0 - t) - 0.036 * t
    if z < 1.05:
        u = (z - 0.95) / 0.10
        rx = 0.132 * (1.0 - u) + 0.120 * u
        ry = 0.092 * (1.0 - u) + 0.084 * u
    elif z < 1.43:
        u = (z - 1.05) / 0.38
        s = u * u * (3.0 - 2.0 * u)
        rx = 0.120 * (1.0 - s) + 0.168 * s
        ry = 0.084 * (1.0 - s) + 0.100 * s
    else:
        u = (z - 1.43) / 0.105
        s = u * u
        rx = 0.168 * (1.0 - s) + 0.056 * s
        ry = 0.100 * (1.0 - s) + 0.054 * s
    return cy, rx, ry


def build_abencoado_outfit():
    # 6.1 Gola alta preta (mandarin collar) + filetes dourados
    make_cyl('Collar_BlackHigh', 0.056, 0.076, (0.0, -0.036, 1.556), 'black', 'neck_01', r2=0.052, seg=32, bevel=0.004)
    make_cyl('Collar_GoldTopRim', 0.054, 0.006, (0.0, -0.036, 1.594), 'gold', 'neck_01', seg=32, bevel=0.001)
    make_tube('Collar_GoldVertLine', [
        (0.020, -0.086, 1.592),
        (0.022, -0.091, 1.556),
        (0.026, -0.102, 1.510),
    ], 0.0024, 'gold', bone='neck_01', res=6)

    # 6.2 Túnica Superior Preta Esculpida Anime (cintura fina, ombros limpos sem frestas, ZERO volume de barril!)
    bm_t = bmesh.new()
    nt_u, nt_v = 36, 20
    tg = []
    for iv in range(nt_v):
        v = iv / (nt_v - 1)
        pz = 0.95 + v * (1.535 - 0.95)
        cy, rx, ry = _torso_profile(pz)
        row = []
        for iu in range(nt_u):
            a = math.tau * iu / nt_u
            ca, sa = math.cos(a), math.sin(a)
            pleat = 0.003 * math.sin(a * 8.0) * math.exp(-((pz - 1.09) / 0.08) ** 2)
            px = sa * (rx + pleat)
            py = cy - ca * (ry + pleat)
            z_off = -0.020 * (sa * sa) * max(0.0, (pz - 1.44) / 0.095)
            row.append(bm_t.verts.new(Vector((px, py, pz + z_off))))
        tg.append(row)
    for iv in range(nt_v - 1):
        for iu in range(nt_u):
            bm_t.faces.new((tg[iv][iu], tg[iv][(iu + 1) % nt_u], tg[iv + 1][(iu + 1) % nt_u], tg[iv + 1][iu]))
    bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces)
    me_t = bpy.data.meshes.new('Tunic_BlackFitted')
    bm_t.to_mesh(me_t)
    bm_t.free()
    ob_t = bpy.data.objects.new('Tunic_BlackFitted', me_t)
    scene.collection.objects.link(ob_t)
    ob_t.data.materials.append(MAT['black'])
    apply_mods(ob_t, ('SUBSURF', {'levels': 1, 'render_levels': 1}))
    add_box_uv(ob_t, scale=3.2)
    parent_to_rig(ob_t, single_bone=None)
    for vi, v in enumerate(ob_t.data.vertices):
        z = v.co.z
        if z < 1.04:
            ob_t.vertex_groups['pelvis'].add([vi], 0.7, 'REPLACE')
            ob_t.vertex_groups['spine_01'].add([vi], 0.3, 'REPLACE')
        elif z < 1.15:
            ob_t.vertex_groups['spine_01'].add([vi], 0.6, 'REPLACE')
            ob_t.vertex_groups['spine_02'].add([vi], 0.4, 'REPLACE')
        elif z < 1.24:
            ob_t.vertex_groups['spine_02'].add([vi], 0.5, 'REPLACE')
            ob_t.vertex_groups['spine_03'].add([vi], 0.5, 'REPLACE')
        else:
            ob_t.vertex_groups['spine_03'].add([vi], 1.0, 'REPLACE')

    # 6.3 Mangas Internas Pretas Justas + Mangas 3/4 Largas em Sino (encaixe contínuo nos ombros sem degrau!)
    for side, sgn in (('l', 1.0), ('r', -1.0)):
        u0, u1 = BONES_W[f'upperarm_{side}']
        l0, l1 = BONES_W[f'lowerarm_{side}']
        du = (u1 - u0).normalized()
        dl = (l1 - l0).normalized()

        # Manga interna preta justa do ombro até o pulso
        bm_in = bmesh.new()
        seg_u = 22
        pts_arm = [u0.lerp(u1, 0.0), u0.lerp(u1, 0.50), u1, l0.lerp(l1, 0.48), l0.lerp(l1, 0.93)]
        rads_arm = [0.056, 0.049, 0.044, 0.039, 0.033]
        ig = []
        for idx_p, (cp, rd) in enumerate(zip(pts_arm, rads_arm)):
            ax_d = du if idx_p < 2 else dl
            la = ax_d.cross(Vector((0, -1, 0))).normalized()
            lb = ax_d.cross(la).normalized()
            ig.append([bm_in.verts.new(cp + (la * math.cos(math.tau * k / seg_u) + lb * math.sin(math.tau * k / seg_u)) * rd) for k in range(seg_u)])
        for iv in range(len(ig) - 1):
            for iu in range(seg_u):
                bm_in.faces.new((ig[iv][iu], ig[iv][(iu + 1) % seg_u], ig[iv + 1][(iu + 1) % seg_u], ig[iv + 1][iu]))
        bmesh.ops.recalc_face_normals(bm_in, faces=bm_in.faces)
        me_in = bpy.data.meshes.new(f'Sleeve_InnerBlack_{side}')
        bm_in.to_mesh(me_in)
        bm_in.free()
        ob_in = bpy.data.objects.new(f'Sleeve_InnerBlack_{side}', me_in)
        scene.collection.objects.link(ob_in)
        ob_in.data.materials.append(MAT['black'])
        apply_mods(ob_in, ('SUBSURF', {'levels': 1, 'render_levels': 1}))
        add_box_uv(ob_in, scale=3.5)
        parent_to_rig(ob_in, single_bone=None)
        for vi, v in enumerate(ob_in.data.vertices):
            k_low = max(0.0, min(1.0, (u1.z + 0.03 - v.co.z) / 0.08))
            ob_in.vertex_groups[f'upperarm_{side}'].add([vi], 1.0 - k_low, 'REPLACE')
            ob_in.vertex_groups[f'lowerarm_{side}'].add([vi], k_low, 'REPLACE')

        # Ombro fechado suave conectando a manga larga ao torso
        make_round_solid(f'Sleeve_ShoulderCap_{side}', (0.118, 0.128, 0.116),
                         u0 + Vector((-0.025 * sgn, 0.0, 0.012)), 'black', f'upperarm_{side}', power=2.4, subdiv=1)

        # Manga 3/4 larga elegante: topo fecha suave sobre o ombro (ZERO borda aberta!) + bico externo com debrum dourado!
        bm_s = bmesh.new()
        ns_u, ns_v = 28, 11
        sg = []
        lat_a = du.cross(Vector((0, -1, 0))).normalized()
        lat_b = du.cross(lat_a).normalized()
        for iv in range(ns_v):
            v = iv / (ns_v - 1)  # 0 topo abraçado no ombro -> 1 barra larga abaixo do cotovelo
            row = []
            c_pt = u0 + du * (-0.022 + v * 0.352)
            # Fecha suavemente no anel iv=0 para fundir no ombro sem fresta
            tuck = 0.72 if iv == 0 else (0.94 if iv == 1 else 1.0)
            for iu in range(ns_u):
                a = math.tau * iu / ns_u
                rad = (0.062 + 0.044 * (v ** 1.25)) * tuck
                tip_ext = 0.036 * max(0.0, math.cos(a)) * (v ** 1.8)
                p = c_pt + (lat_a * math.cos(a) * sgn + lat_b * math.sin(a)) * rad + du * tip_ext
                row.append(bm_s.verts.new(p))
            sg.append(row)
        for iv in range(ns_v - 1):
            for iu in range(ns_u):
                bm_s.faces.new((sg[iv][iu], sg[iv][(iu + 1) % ns_u], sg[iv + 1][(iu + 1) % ns_u], sg[iv + 1][iu]))
        bmesh.ops.recalc_face_normals(bm_s, faces=bm_s.faces)
        me_s = bpy.data.meshes.new(f'WideSleeve_{side}')
        bm_s.to_mesh(me_s)
        bm_s.free()
        ob_s = bpy.data.objects.new(f'WideSleeve_{side}', me_s)
        scene.collection.objects.link(ob_s)
        ob_s.data.materials.append(MAT['black'])
        apply_mods(ob_s, ('SOLIDIFY', {'thickness': 0.005, 'offset': 0.0, 'use_even_offset': False}), ('SUBSURF', {'levels': 1, 'render_levels': 1}))
        add_box_uv(ob_s, scale=3.2)
        parent_to_rig(ob_s, single_bone=f'upperarm_{side}')

        # Debrum dourado acompanhando o bico da barra da manga 3/4
        hem_pts = []
        c_end = u0 + du * 0.330
        for iu in range(29):
            a = math.tau * iu / 28
            tip_ext = 0.036 * max(0.0, math.cos(a))
            hem_pts.append(c_end + (lat_a * math.cos(a) * sgn + lat_b * math.sin(a)) * 0.107 + du * tip_ext)
        make_tube(f'WideSleeveGoldTrim_{side}', hem_pts, 0.0038, 'gold', bone=f'upperarm_{side}', res=6)

        # Emblema dourado delicado rente à lateral superior externa da manga (PERFIL DIREITO/ESQUERDO!)
        sh_pt = u0 + du * 0.080 + lat_a * (0.075 * sgn)
        make_diamond_ornament(f'SleeveShoulderGold_{side}', sh_pt, (0, math.radians(90), 0), 0.012, 0.022, 0.0022, bone=f'upperarm_{side}')

    # 6.4 Capuz Branco-Marfim Amplo com Forro Interno Preto Afilado (SEM pontas de tubo abertas!) + V Dourado nas Costas!
    # Faixa interna escura de tecido envolvendo a gola e morrendo em ponta suave no peito
    make_ribbon_surface('Hood_BlackInnerCowl', [
        (-0.070, -0.104, 1.482),
        (-0.125, -0.055, 1.530),
        (-0.122, 0.068, 1.535),
        (0.0, 0.114, 1.495),
        (0.122, 0.068, 1.535),
        (0.125, -0.055, 1.530),
        (0.070, -0.104, 1.482),
    ], [0.014, 0.052, 0.068, 0.076, 0.068, 0.052, 0.014],
        [(-0.2, -0.9, 0.3), (-0.7, -0.4, 0.5), (-0.7, 0.5, 0.5), (0.0, 0.8, 0.6), (0.7, 0.5, 0.5), (0.7, -0.4, 0.5), (0.2, -0.9, 0.3)],
        'black', bone='spine_03', thick=0.006, preserve_uv=False)

    # Capa externa branca ampla do capuz descansando suave sobre os ombros e formando o V nítido dourado nas costas!
    bm_hd = bmesh.new()
    nh_u, nh_v = 31, 11
    hg = []
    huv = {}
    for iv in range(nh_v):
        v = iv / (nh_v - 1)  # 0 borda frontal/alta nos ombros -> 1 ponta traseira em V nas costas
        row = []
        for iu in range(nh_u):
            u = iu / (nh_u - 1)
            s = u * 2.0 - 1.0  # -1..1 (esq/dir)
            v_point = 0.120 * ((1.0 - abs(s)) ** 1.25)
            ang = s * math.radians(122.0)
            rad_x = 0.170 - 0.018 * v
            rad_y = 0.124 + 0.022 * v
            px = math.sin(ang) * rad_x * (1.0 - 0.34 * v * (1.0 - abs(s)))
            py = -0.018 + math.cos(ang) * rad_y + 0.016 * v
            fold = 0.008 * math.sin(v * math.pi) * (1.0 - 0.5 * abs(s))
            # Caimento natural das bordas frontais sobre as clavículas/ombros (SEM abas rígidas em pé!)
            front_drop = 0.058 * (abs(s) ** 1.55) * (1.0 - 0.55 * v)
            pz = 1.556 - 0.088 * v - v_point * v - front_drop + fold * 0.35
            bv = bm_hd.verts.new(Vector((px, py + fold, pz)))
            row.append(bv)
            huv[bv] = (u, 1.0 - v)
        hg.append(row)
    for iv in range(nh_v - 1):
        for iu in range(nh_u - 1):
            bm_hd.faces.new((hg[iv][iu], hg[iv][iu + 1], hg[iv + 1][iu + 1], hg[iv + 1][iu]))
    bmesh.ops.recalc_face_normals(bm_hd, faces=bm_hd.faces)
    uv_l = bm_hd.loops.layers.uv.new('UVMap')
    for f in bm_hd.faces:
        for lp in f.loops:
            lp[uv_l].uv = huv[lp.vert]
    me_hc = bpy.data.meshes.new('Hood_IvoryOuter')
    bm_hd.to_mesh(me_hc)
    bm_hd.free()
    ob_hc = bpy.data.objects.new('Hood_IvoryOuter', me_hc)
    scene.collection.objects.link(ob_hc)
    ob_hc.data.materials.append(MAT['ivory_gold'])
    apply_mods(ob_hc, ('SOLIDIFY', {'thickness': 0.0065, 'offset': 1.0, 'use_even_offset': False}), ('SUBSURF', {'levels': 1, 'render_levels': 1}))
    parent_to_rig(ob_hc, single_bone='spine_03')

    # 6.5 Painel das Costas com o Brasão Geométrico Dourado (alinhado exatamente à túnica ajustada!)
    bm_bk = bmesh.new()
    nb_u, nb_v = 15, 17
    bg_g = []
    buv = {}
    for iv in range(nb_v):
        v = iv / (nb_v - 1)  # 0 baixo (z=1.00) -> 1 alto (z=1.42)
        pz = 1.00 + v * 0.42
        cy, rx, ry = _torso_profile(pz)
        row = []
        for iu in range(nb_u):
            u = iu / (nb_u - 1)
            s = u * 2.0 - 1.0
            ang = s * math.radians(52.0)
            px = math.sin(ang) * (rx + 0.008)
            py = cy + math.cos(ang) * (ry + 0.009)
            bv = bm_bk.verts.new(Vector((px, py, pz)))
            row.append(bv)
            buv[bv] = (u, v)
        bg_g.append(row)
    for iv in range(nb_v - 1):
        for iu in range(nb_u - 1):
            bm_bk.faces.new((bg_g[iv][iu], bg_g[iv][iu + 1], bg_g[iv + 1][iu + 1], bg_g[iv + 1][iu]))
    bmesh.ops.recalc_face_normals(bm_bk, faces=bm_bk.faces)
    if sum(f.normal.y for f in bm_bk.faces) < 0:
        bmesh.ops.reverse_faces(bm_bk, faces=bm_bk.faces)
    uv_l = bm_bk.loops.layers.uv.new('UVMap')
    for f in bm_bk.faces:
        for lp in f.loops:
            lp[uv_l].uv = buv[lp.vert]
    me_bk = bpy.data.meshes.new('Back_EmblemPanel')
    bm_bk.to_mesh(me_bk)
    bm_bk.free()
    ob_bk = bpy.data.objects.new('Back_EmblemPanel', me_bk)
    scene.collection.objects.link(ob_bk)
    ob_bk.data.materials.append(MAT['back_emblem'])
    apply_mods(ob_bk, ('SOLIDIFY', {'thickness': 0.0035, 'offset': 1.0, 'use_even_offset': False}), ('SUBSURF', {'levels': 1, 'render_levels': 1}))
    parent_to_rig(ob_bk, single_bone='spine_03')

    # 6.6 Estola Assimétrica Branca-Marfim (100% VISÍVEL à frente da túnica!) + Manto Branco no Braço Direito (-X)!
    stole_pts = [
        (0.165, 0.028, 1.505),
        (0.155, -0.108, 1.482),
        (0.102, -0.138, 1.392),
        (0.036, -0.138, 1.275),
        (-0.022, -0.124, 1.152),
        (-0.056, -0.108, 1.032),
    ]
    make_ribbon_surface('Stole_FrontDiagonal', stole_pts,
                        [0.135, 0.148, 0.132, 0.108, 0.092, 0.080],
                        [(0.35, -0.85, 0.35), (0.30, -0.92, 0.18), (0.18, -0.98, 0.0), (0.05, -1.0, 0.0), (-0.08, -1.0, 0.0), (-0.15, -0.98, 0.0)],
                        'ivory_gold', bone='spine_03', thick=0.0052)

    # Caimento branco secundário sobre o ombro esquerdo (+X) — livre fora da manga esquerda!
    drape_l_pts = [
        (0.172, -0.025, 1.488),
        (0.242, -0.065, 1.385),
        (0.298, -0.040, 1.272),
        (0.352, 0.028, 1.155),
    ]
    make_ribbon_surface('Drape_LeftShoulderIvory', drape_l_pts,
                        [0.115, 0.132, 0.118, 0.028],
                        [(0.7, -0.6, 0.3), (0.82, -0.52, 0.15), (0.88, -0.25, 0.1), (0.85, 0.25, 0.1)],
                        'ivory', bone='upperarm_l', thick=0.0042)

    # Manto/faixa branca dramática envolvendo o braço direito (-X) 100% POR FORA da manga (ZERO clipping preto!)
    drape_r_pts = [
        (-0.172, -0.028, 1.495),
        (-0.262, -0.142, 1.372),
        (-0.342, -0.136, 1.252),
        (-0.405, -0.020, 1.132),
        (-0.448, 0.115, 1.005),
    ]
    make_ribbon_surface('Drape_RightSleeveIvory', drape_r_pts,
                        [0.120, 0.145, 0.155, 0.125, 0.025],
                        [(-0.55, -0.78, 0.25), (-0.55, -0.82, 0.10), (-0.72, -0.68, 0.05), (-0.85, -0.22, 0.05), (-0.75, 0.48, 0.05)],
                        'ivory', bone='upperarm_r', thick=0.0045)

    # Broche Estrela Dourada de 4 Pontas sobre a estola branca no ombro esquerdo (+X)
    make_diamond_ornament('Chest_LeftStarBrooch', (0.098, -0.150, 1.392), (math.radians(-10), math.radians(16), 0),
                          0.022, 0.042, 0.0034, bone='spine_03')

    # Pingente Central Dourado no Peito (cordão 100% contínuo sobre o peito + losango/cruz vazada!)
    make_tube('Chest_NecklaceCord', [
        (-0.046, -0.104, 1.518),
        (-0.032, -0.132, 1.460),
        (0.0, -0.142, 1.422),
        (0.032, -0.132, 1.460),
        (0.046, -0.104, 1.518),
    ], 0.0024, 'gold', bone='spine_03', res=8)
    make_diamond_ornament('Chest_CenterPendant', (0.0, -0.142, 1.388), (math.radians(-6), 0, 0),
                          0.026, 0.040, 0.0036, bone='spine_03')
    make_cyl('Chest_PendantDrop', 0.0038, 0.042, (0.0, -0.144, 1.334), 'gold', 'spine_03', r2=0.001, seg=10, bevel=0.0005)

    # 6.7 Cintura Fina: Faixa Branca + Cintas Pretas Cruzadas + Debrum Dourado + Fivela Losango + Cordões!
    def make_waist_band(name, rx, ry, z_bot, z_top, mat_key, bone, tilt_amp=0.0, tilt_sgn=1.0, thick=0.006):
        bm_b = bmesh.new()
        n_seg = 36
        r_bot, r_top = [], []
        for k in range(n_seg):
            a = math.tau * k / n_seg
            sa, ca = math.sin(a), math.cos(a)
            dz = tilt_amp * sa * tilt_sgn
            r_bot.append(bm_b.verts.new(Vector((sa * rx, -0.006 - ca * ry, z_bot + dz))))
            r_top.append(bm_b.verts.new(Vector((sa * rx, -0.006 - ca * ry, z_top + dz))))
        for k in range(n_seg):
            bm_b.faces.new((r_bot[k], r_bot[(k + 1) % n_seg], r_top[(k + 1) % n_seg], r_top[k]))
        bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
        me_b = bpy.data.meshes.new(name)
        bm_b.to_mesh(me_b)
        bm_b.free()
        ob_b = bpy.data.objects.new(name, me_b)
        scene.collection.objects.link(ob_b)
        ob_b.data.materials.append(MAT[mat_key])
        apply_mods(ob_b, ('SOLIDIFY', {'thickness': thick, 'offset': 1.0, 'use_even_offset': False}), ('SUBSURF', {'levels': 1, 'render_levels': 1}))
        add_box_uv(ob_b, scale=4.0)
        return parent_to_rig(ob_b, single_bone=bone)

    # Faixa branca-marfim sob as cintas pretas (bem visível na cintura!)
    make_waist_band('Waist_WhiteSash', 0.132, 0.095, 1.015, 1.072, 'ivory', 'spine_01', thick=0.007)
    # Duas cintas pretas cruzadas elegantes com filetes dourados
    make_waist_band('Waist_BlackBeltA', 0.139, 0.102, 1.006, 1.036, 'leather', 'pelvis', tilt_amp=0.022, tilt_sgn=1.0, thick=0.007)
    make_waist_band('Waist_BlackBeltB', 0.141, 0.104, 1.004, 1.034, 'leather', 'pelvis', tilt_amp=0.022, tilt_sgn=-1.0, thick=0.006)
    make_waist_band('Waist_GoldTrimA', 0.145, 0.108, 1.032, 1.039, 'gold', 'pelvis', tilt_amp=0.022, tilt_sgn=1.0, thick=0.003)
    make_waist_band('Waist_GoldTrimB', 0.146, 0.109, 1.002, 1.009, 'gold', 'pelvis', tilt_amp=0.022, tilt_sgn=-1.0, thick=0.003)

    # Fivela losango dourada central na cintura (100% visível!)
    make_diamond_ornament('Waist_GoldBuckle', (0.0, -0.120, 1.020), (0, 0, 0), 0.025, 0.025, 0.0042, bone='pelvis')
    make_round_solid('Waist_GoldBuckleCenter', (0.016, 0.012, 0.016), (0.0, -0.122, 1.020), 'gold', 'pelvis',
                     rot=(0, math.radians(45), 0), power=3.2, subdiv=0)

    # Cordão dourado vertical com pingente na frente direita + cordão longo curvando sobre o quadril esquerdo!
    make_tube('Waist_GoldTasselCord', [
        (-0.036, -0.118, 0.998),
        (-0.044, -0.122, 0.855),
        (-0.048, -0.120, 0.705),
    ], 0.0026, 'gold', bone='pelvis', res=6)
    make_cyl('Waist_GoldTasselTip', 0.0055, 0.038, (-0.048, -0.120, 0.682), 'gold', 'pelvis', r2=0.0018, seg=12, bevel=0.001)

    make_tube('Waist_GoldSideCord', [
        (0.045, -0.120, 0.995),
        (0.130, -0.145, 0.840),
        (0.240, -0.115, 0.715),
        (0.325, -0.025, 0.580),
    ], 0.0030, 'gold', bone='pelvis', res=10)
    make_cyl('Waist_GoldSideTip', 0.006, 0.040, (0.330, -0.020, 0.558), 'gold', 'pelvis', r2=0.0018, seg=12, bevel=0.001)

    # 6.8 Sobretudo Longo Preto (Cauda Bipartida em V nas Costas + Estrelas Douradas nas 4 Pontas!)
    bm_sk = bmesh.new()
    nu_sk, nv_sk = 45, 15
    sk_g = []
    sk_uv = {}
    for iv in range(nv_sk):
        v = iv / (nv_sk - 1)  # 0 barra (z~0.35) -> 1 cintura (z=1.02)
        row = []
        for iu in range(nu_sk):
            u = iu / (nu_sk - 1)  # 0 = abertura frontal esq (+22°) -> 0.5 = costas (+180°) -> 1 = abertura frontal dir (+338°)
            ang = math.radians(22.0 + u * 316.0)
            back_split = 0.25 * math.exp(-(((u - 0.5) / 0.052) ** 2))
            front_peak = -0.062 * (math.exp(-((u / 0.075) ** 2)) + math.exp(-(((1.0 - u) / 0.075) ** 2)))
            side_lift = 0.048 * (math.exp(-(((u - 0.25) / 0.085) ** 2)) + math.exp(-(((u - 0.75) / 0.085) ** 2)))
            z_bot = 0.355 + back_split + front_peak + side_lift
            pz = z_bot * (1.0 - v) + 1.028 * v
            flare = (1.0 - v) ** 1.08
            pleat = 0.011 * math.sin(u * math.tau * 6.0) * flare
            rx = 0.143 + 0.192 * flare + pleat
            ry = 0.106 + 0.152 * flare + pleat
            px = math.sin(ang) * rx
            py = -0.006 - math.cos(ang) * ry
            bv = bm_sk.verts.new(Vector((px, py, pz)))
            row.append(bv)
            sk_uv[bv] = (u, v)
        sk_g.append(row)
    for iv in range(nv_sk - 1):
        for iu in range(nu_sk - 1):
            u_mid = (iu + 0.5) / (nu_sk - 1)
            v_mid = (iv + 0.5) / (nv_sk - 1)
            if abs(u_mid - 0.5) < 0.025 and v_mid < 0.62:
                continue
            bm_sk.faces.new((sk_g[iv][iu], sk_g[iv][iu + 1], sk_g[iv + 1][iu + 1], sk_g[iv + 1][iu]))
    bmesh.ops.recalc_face_normals(bm_sk, faces=bm_sk.faces)
    uv_l = bm_sk.loops.layers.uv.new('UVMap')
    for f in bm_sk.faces:
        for lp in f.loops:
            lp[uv_l].uv = sk_uv[lp.vert]
    me_sk = bpy.data.meshes.new('Coat_LongSkirt')
    bm_sk.to_mesh(me_sk)
    bm_sk.free()
    ob_sk = bpy.data.objects.new('Coat_LongSkirt', me_sk)
    scene.collection.objects.link(ob_sk)
    ob_sk.data.materials.append(MAT['coat_skirt'])
    ob_sk.data.materials.append(MAT['black_lining'])
    apply_mods(
        ob_sk,
        ('SOLIDIFY', {'thickness': 0.0055, 'offset': 0.0, 'material_offset': 1, 'use_even_offset': False}),
        ('SUBSURF', {'levels': 1, 'render_levels': 1}),
    )
    parent_to_rig(ob_sk, single_bone=None)
    for vi, v in enumerate(ob_sk.data.vertices):
        k_leg = max(0.0, min(0.85, (0.94 - v.co.z) / 0.45))
        ob_sk.vertex_groups['pelvis'].add([vi], 1.0 - k_leg, 'REPLACE')
        if v.co.x >= 0:
            ob_sk.vertex_groups['thigh_l'].add([vi], k_leg, 'REPLACE')
        else:
            ob_sk.vertex_groups['thigh_r'].add([vi], k_leg, 'REPLACE')

    # 6.9 Painéis Brancos-Marfim Finos e Pontudos + 2 Fitas Brancas em S Esvoaçantes (ZERO clipping com as mãos!)
    # Painel branco frontal esquerdo (+X) em seda fina com ponta em V descendo diagonalmente abaixo do joelho
    make_ribbon_surface('Panel_IvoryFrontLeft', [
        (0.052, -0.118, 1.008),
        (0.112, -0.142, 0.835),
        (0.172, -0.158, 0.655),
        (0.218, -0.168, 0.485),
    ], [0.098, 0.128, 0.115, 0.016],
        [(0.28, -0.96, 0), (0.35, -0.94, 0), (0.42, -0.90, 0), (0.45, -0.88, 0)],
        'ivory_gold', bone='pelvis', thick=0.0032, v_flip=True)

    # Painel branco traseiro esquerdo (-X nas costas!) fino e pontudo sobre a aba esquerda do sobretudo
    make_ribbon_surface('Panel_IvoryBackLeft', [
        (-0.068, 0.116, 1.005),
        (-0.118, 0.168, 0.815),
        (-0.168, 0.215, 0.620),
        (-0.205, 0.248, 0.445),
    ], [0.088, 0.115, 0.105, 0.016],
        [(-0.28, 0.96, 0), (-0.35, 0.94, 0), (-0.42, 0.90, 0), (-0.45, 0.88, 0)],
        'ivory_gold', bone='pelvis', thick=0.0032, v_flip=True)

    # Fita branca longa lateral direita (-X) com curva em S suave e ponta larga esvoaçante (10cm ATRÁS da mão!)
    make_ribbon_surface('Ribbon_IvoryRightLong', [
        (-0.140, 0.048, 1.012),
        (-0.225, 0.088, 0.915),
        (-0.312, 0.120, 0.805),
        (-0.398, 0.135, 0.688),
        (-0.468, 0.165, 0.590),
        (-0.502, 0.210, 0.515),
        (-0.485, 0.248, 0.468),
    ], [0.068, 0.082, 0.095, 0.104, 0.096, 0.062, 0.016],
        [(-0.35, 0.90, 0.15), (-0.45, 0.86, 0.18), (-0.52, 0.82, 0.22), (-0.42, 0.86, 0.26), (-0.30, 0.90, 0.30), (-0.20, 0.92, 0.32), (-0.15, 0.94, 0.30)],
        'ivory_gold', bone='pelvis', thick=0.0028, v_flip=True)

    # Fita branca longa traseira direita (+X atrás) com curva em S fluida (COSTAS & PERFIL ESQUERDO!)
    make_ribbon_surface('Ribbon_IvoryBackRight', [
        (0.152, 0.102, 1.210),
        (0.225, 0.148, 1.075),
        (0.305, 0.195, 0.925),
        (0.382, 0.232, 0.775),
        (0.445, 0.258, 0.642),
        (0.478, 0.285, 0.548),
        (0.462, 0.312, 0.495),
    ], [0.070, 0.084, 0.094, 0.102, 0.092, 0.060, 0.016],
        [(0.42, 0.88, 0.12), (0.48, 0.85, 0.14), (0.55, 0.80, 0.18), (0.50, 0.82, 0.22), (0.42, 0.86, 0.26), (0.35, 0.88, 0.28), (0.30, 0.90, 0.28)],
        'ivory_gold', bone='spine_02', thick=0.0028, v_flip=True)

    # 6.10 Calça Preta Contínua e Bloused (ZERO fenda no joelho — entra suave dentro das botas!)
    # Quadril contínuo ligando o topo das duas pernas
    make_round_solid('Pants_PelvisBridge', (0.270, 0.185, 0.195), (0.0, -0.004, 0.915), 'black', 'pelvis',
                     power=2.6, taper_z=0.92, subdiv=1)

    for side, sgn in (('l', 1.0), ('r', -1.0)):
        th0, th1 = BONES_W[f'thigh_{side}']
        ca0, ca1 = BONES_W[f'calf_{side}']
        # 14 anéis contínuos do topo da coxa (z=0.98) passando pelo joelho (z=0.52) até dentro da bota (z=0.33)!
        z_levels = [0.98, 0.91, 0.84, 0.76, 0.68, 0.60, 0.53, 0.47, 0.42, 0.37, 0.32]
        r_levels = [0.088, 0.086, 0.082, 0.078, 0.075, 0.074, 0.076, 0.082, 0.078, 0.058, 0.044]
        bm_p = bmesh.new()
        seg_p = 26
        pg = []
        for idx_z, (zl, rl) in enumerate(zip(z_levels, r_levels)):
            if zl >= th1.z:
                kt = (th0.z - zl) / max(1e-4, th0.z - th1.z)
                cp = th0.lerp(th1, max(0.0, min(1.0, kt)))
            else:
                kc = (ca0.z - zl) / max(1e-4, ca0.z - ca1.z)
                cp = ca0.lerp(ca1, max(0.0, min(1.0, kc)))
            cp = Vector((cp.x, cp.y, zl))
            row = []
            for iu in range(seg_p):
                a = math.tau * iu / seg_p
                # Pregas suaves naturais na altura do joelho/blousing (z=0.40..0.55)
                bl_fold = 0.005 * math.sin(a * 5.0 + idx_z * 0.6) * math.exp(-((zl - 0.45) / 0.09) ** 2)
                px = cp.x + math.cos(a) * (rl + bl_fold) * 0.96
                py = cp.y + math.sin(a) * (rl + bl_fold) * 1.04
                row.append(bm_p.verts.new(Vector((px, py, zl))))
            pg.append(row)
        for iv in range(len(pg) - 1):
            for iu in range(seg_p):
                bm_p.faces.new((pg[iv][iu], pg[iv][(iu + 1) % seg_p], pg[iv + 1][(iu + 1) % seg_p], pg[iv + 1][iu]))
        bmesh.ops.recalc_face_normals(bm_p, faces=bm_p.faces)
        me_p = bpy.data.meshes.new(f'Pants_Leg_{side}')
        bm_p.to_mesh(me_p)
        bm_p.free()
        ob_p = bpy.data.objects.new(f'Pants_Leg_{side}', me_p)
        scene.collection.objects.link(ob_p)
        ob_p.data.materials.append(MAT['black'])
        apply_mods(ob_p, ('SUBSURF', {'levels': 1, 'render_levels': 1}))
        add_box_uv(ob_p, scale=3.2)
        parent_to_rig(ob_p, single_bone=None)
        for vi, v in enumerate(ob_p.data.vertices):
            z = v.co.z
            if z > 0.88:
                kp = min(1.0, (z - 0.88) / 0.10)
                ob_p.vertex_groups['pelvis'].add([vi], kp * 0.65, 'REPLACE')
                ob_p.vertex_groups[f'thigh_{side}'].add([vi], 1.0 - kp * 0.65, 'REPLACE')
            elif z > 0.46:
                kc = max(0.0, min(1.0, (0.58 - z) / 0.12))
                ob_p.vertex_groups[f'thigh_{side}'].add([vi], 1.0 - kc, 'REPLACE')
                ob_p.vertex_groups[f'calf_{side}'].add([vi], kc, 'REPLACE')
            else:
                ob_p.vertex_groups[f'calf_{side}'].add([vi], 1.0, 'REPLACE')

    # 6.11 Botas Esbeltas Preto / Branco / Dourado (X dourado na canela + biqueira/calcanhar brancos integrados + ponta dourada!)
    for side, sgn in (('l', 1.0), ('r', -1.0)):
        f0 = BONES_W[f'foot_{side}'][0]
        fx = f0.x
        cb = f'calf_{side}'
        fb = f'foot_{side}'

        # Cano alto preto esguio na canela (z = 0.09 .. 0.38)
        make_cyl(f'Boot_HighShaft_{side}', 0.044, 0.290, (fx, -0.016, 0.235), 'leather', cb, r2=0.055, seg=28, bevel=0.005)
        make_cyl(f'Boot_TopGoldRim_{side}', 0.056, 0.007, (fx, -0.016, 0.376), 'gold', cb, seg=28, bevel=0.001)
        # Colarinho médio esguio preto + borda dourada (z = 0.15 .. 0.245)
        make_cyl(f'Boot_MidCuff_{side}', 0.048, 0.095, (fx, -0.017, 0.198), 'leather', cb, r2=0.058, seg=28, bevel=0.004)
        make_cyl(f'Boot_MidCuffGold_{side}', 0.059, 0.007, (fx, -0.017, 0.245), 'gold', cb, seg=28, bevel=0.001)

        # Faixas douradas cruzadas em X nítidas na canela superior (z = 0.265 .. 0.365)
        for dir_x in (-1.0, 1.0):
            make_tube(f'Boot_GoldX_{side}_{dir_x:+.0f}', [
                (fx - 0.040 * dir_x, -0.056, 0.362),
                (fx, -0.072, 0.316),
                (fx + 0.040 * dir_x, -0.056, 0.270),
                (fx + 0.050 * dir_x, 0.010, 0.292),
            ], 0.0044, 'gold', bone=cb, res=8)

        # Anel dourado no tornozelo + pequeno escudo dourado frontal
        make_cyl(f'Boot_AnkleGold_{side}', 0.050, 0.010, (fx, -0.018, 0.112), 'gold', cb, seg=24, bevel=0.0015)
        make_diamond_ornament(f'Boot_FrontShield_{side}', (fx, -0.076, 0.125), (math.radians(-30), 0, 0), 0.015, 0.024, 0.0030, bone=fb)

        # Pé da bota esguio e aerodinâmico estilo anime (SEM bolotas brancas gigantes!)
        make_round_solid(f'Boot_SoleWhite_{side}', (0.090, 0.252, 0.024), (fx, -0.072, 0.012), 'sole', fb, power=3.6, taper_y=0.90, subdiv=1)
        make_round_solid(f'Boot_SoleGoldTip_{side}', (0.084, 0.050, 0.013), (fx, -0.175, 0.008), 'gold', fb, power=3.2, subdiv=1)
        make_round_solid(f'Boot_UpperBlack_{side}', (0.088, 0.168, 0.082), (fx, -0.056, 0.062), 'leather', fb, power=3.0, taper_z=0.80, subdiv=1)
        # Biqueira branca baixa e integrada ao perfil afiado da bota
        make_round_solid(f'Boot_ToeWhite_{side}', (0.084, 0.082, 0.042), (fx, -0.155, 0.036), 'ivory', fb,
                         rot=(math.radians(8), 0, 0), power=2.8, taper_z=0.72, subdiv=1)
        # Calcanhar branco integrado e limpo (PERFIS & COSTAS!)
        make_round_solid(f'Boot_HeelWhite_{side}', (0.084, 0.056, 0.052), (fx, 0.018, 0.044), 'ivory', fb, power=3.2, subdiv=1)
        # Tira dourada diagonal elegante separando o preto da biqueira branca
        make_round_solid(f'Boot_SideGoldStrap_{side}', (0.091, 0.018, 0.046), (fx, -0.114, 0.044), 'gold', fb,
                         rot=(math.radians(-26), 0, 0), power=3.2, subdiv=1)


# ====================================================================================================
# 7. EXECUÇÃO, AGRUPAMENTO SEMÂNTICO LIMPO (6 MALHAS EXATAS) E EXPORTAÇÃO (.BLEND & .GLB 53 OSSOS)
# ====================================================================================================
print('[1/3] Esculpindo cabeça/rosto anime 3D, olhos âmbar-dourados visíveis e cabelo preto em camadas...')
build_anime_head_and_hair()

print('[2/3] Criando mãos reais articuladas (30 falanges), luvas sem dedos e punhos dourados...')
build_hands_and_gloves()

print('[3/3] Modelando túnica esguia, capuz branco/preto, estola, manto, brasão nas costas, sobretudo e botas...')
build_abencoado_outfit()

# Remove malhas temporárias da base
for _tmp in (src_corpo, src_roupa, src_sapatos):
    bpy.data.objects.remove(_tmp, do_unlink=True)

bpy.context.view_layer.update()


def agrupar_malhas():
    regras = [
        ('Head_Face_Anime', ('Anime_Head', 'Anime_Neck', 'Anime_Ear', 'Anime_Eye', 'Anime_UpperLash', 'Anime_LowerLash', 'Anime_Brow', 'Anime_Mouth')),
        ('Hair_Black_Anime', ('Anime_Hair',)),
        ('Hands_And_Gloves', ('Anime_HandsSkin', 'Gloves_BlackFingerless', 'WristGoldRing', 'GloveGoldV')),
        ('Tunic_Hood_And_Stole', ('Collar_', 'Tunic_', 'Sleeve_', 'WideSleeve', 'SleeveShoulderGold', 'Hood_', 'Back_Emblem', 'Stole_', 'Drape_', 'Chest_')),
        ('Waist_Coat_And_Ribbons', ('Waist_', 'Coat_LongSkirt', 'Panel_Ivory', 'Ribbon_Ivory')),
        ('Pants_And_Boots', ('Pants_', 'Boot_')),
    ]
    vivos = [o.name for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
    usados = set()
    for nome, prefixos in regras:
        grupo = [bpy.data.objects[n] for n in vivos if n not in usados and n.startswith(prefixos)]
        if not grupo:
            continue
        for o in grupo:
            usados.add(o.name)
            if o.data.uv_layers:
                o.data.uv_layers[0].name = 'UVMap'
            else:
                o.data.uv_layers.new(name='UVMap')
        bpy.ops.object.select_all(action='DESELECT')
        for o in grupo:
            o.select_set(True)
        bpy.context.view_layer.objects.active = grupo[0]
        if len(grupo) > 1:
            bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active
        ob.name = nome
        ob.data.name = nome
        ob.data.validate(verbose=False)
        ob.data.update()
    sobra = [n for n in vivos if n not in usados]
    if sobra:
        print('[AVISO] Peças sem grupo:', sobra)
    bpy.ops.object.select_all(action='DESELECT')


agrupar_malhas()
bpy.context.view_layer.update()

final_meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
total_tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in final_meshes)
print(f'[O ABENCOADO] Malhas={len(final_meshes)} {[o.name for o in final_meshes]}, Ossos={len(arm.data.bones)}, Triangulos={total_tris:,}')

blend_path = os.path.join(AQUI, 'o_abencoado.blend')
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('[SAVED BLEND]', blend_path)

glb_path = os.path.join(AQUI, 'o_abencoado.glb')
bpy.ops.export_scene.gltf(
    filepath=glb_path,
    export_format='GLB',
    export_image_format='JPEG',
    export_jpeg_quality=92,
    export_skins=True,
    export_animations=False,
    export_lights=False,
    export_cameras=False,
    export_yup=True,
)
print('[SAVED GLB]', glb_path, f'{os.path.getsize(glb_path) / 1e6:.2f} MB')


# ====================================================================================================
# 8. RENDERS DE ESTÚDIO CYCLES (4 VISTAS EXATAS DA FOLHA + 3/4 HERO + CLOSE NO ROSTO!)
# ====================================================================================================
world = bpy.data.worlds.new('StudioWorld')
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
bg = wn['Background']
lp = wn.new('ShaderNodeLightPath')
bg_env = wn.new('ShaderNodeBackground')
bg_env.inputs['Color'].default_value = (0.48, 0.50, 0.55, 1.0)
bg_env.inputs['Strength'].default_value = 0.42
bg.inputs['Color'].default_value = (0.042, 0.046, 0.054, 1.0)  # Fundo grafite escuro idêntico à folha!
bg.inputs['Strength'].default_value = 1.0
mix = wn.new('ShaderNodeMixShader')
wl.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
wl.new(bg_env.outputs['Background'], mix.inputs[1])
wl.new(bg.outputs['Background'], mix.inputs[2])
wl.new(mix.outputs['Shader'], wn['World Output'].inputs['Surface'])

bm_fl = bmesh.new()
bmesh.ops.create_circle(bm_fl, cap_ends=True, radius=1.4, segments=32)
me_fl = bpy.data.meshes.new('StudioFloor')
bm_fl.to_mesh(me_fl)
bm_fl.free()
fl_obj = bpy.data.objects.new('StudioFloor', me_fl)
scene.collection.objects.link(fl_obj)
fl_obj.is_shadow_catcher = True


def add_area(name, loc, target, energy, size, col=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.size = size
    ld.color = col
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    lo.location = Vector(loc)
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


add_area('KeyFront',  (-2.0, -3.2, 2.5), (0, 0, 1.15), 290, 2.2, (1.0, 0.97, 0.92))
add_area('FillFront', (2.6, -2.4, 1.7),  (0, 0, 1.08), 115, 2.6, (0.86, 0.92, 1.0))
add_area('KeyBack',   (1.8, 3.2, 2.5),   (0, 0, 1.15), 275, 2.2, (1.0, 0.97, 0.93))
add_area('FillBack',  (-2.2, 2.6, 1.6),  (0, 0, 1.08), 110, 2.4, (0.86, 0.92, 1.0))
add_area('RimLeft',   (-3.0, -0.1, 2.2), (0, 0, 1.15), 165, 1.8, (1.0, 0.97, 0.92))
add_area('RimRight',  (3.0, -0.1, 2.2),  (0, 0, 1.15), 165, 1.8, (1.0, 0.97, 0.92))

scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = SAMPLES
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.030
scene.cycles.sample_clamp_direct = 6.0
scene.cycles.sample_clamp_indirect = 2.5
scene.cycles.use_denoising = False
scene.render.use_persistent_data = True
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 1
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Punchy'
scene.render.image_settings.file_format = 'PNG'

cam_d = bpy.data.cameras.new('StudioCam')
cam_o = bpy.data.objects.new('StudioCam', cam_d)
scene.collection.objects.link(cam_o)
scene.camera = cam_o

only_shots = get_arg('shots', None)
wanted = set(only_shots.split(',')) if only_shots else None

# Ordem exata da folha: FRENTE | PERFIL DIREITO (-X olhando p/ +X) | COSTAS | PERFIL ESQUERDO (+X olhando p/ -X)
shots = [
    ('front',      (0.0, -4.6, 0.94),   (0.0, -0.02, 0.94),  'ORTHO', 1.98, 480, 880),
    ('side_r',     (-4.6, -0.02, 0.94), (0.0, -0.02, 0.94),  'ORTHO', 1.98, 480, 880),
    ('back',       (0.0, 4.6, 0.94),    (0.0, -0.02, 0.94),  'ORTHO', 1.98, 480, 880),
    ('side_l',     (4.6, -0.02, 0.94),  (0.0, -0.02, 0.94),  'ORTHO', 1.98, 480, 880),
    ('hero_3q',    (-1.9, -3.3, 1.18),  (0.0, -0.02, 0.98),  'PERSP', 72.0, 720, 1080),
    ('close_head', (-0.32, -1.38, 1.66),(0.0, -0.04, 1.60),  'PERSP', 88.0, 720, 720),
]

for name, loc, tgt, ctype, val, rx, ry in shots:
    if wanted and name not in wanted:
        continue
    cam_d.type = ctype
    if ctype == 'ORTHO':
        cam_d.ortho_scale = val
    else:
        cam_d.lens = val
    cam_o.location = Vector(loc)
    cam_o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    scene.render.resolution_x = rx
    scene.render.resolution_y = ry
    out_p = os.path.join(OUT_DIR, f'{name}.png')
    scene.render.filepath = out_p
    bpy.ops.render.render(write_still=True)
    print('[RENDER]', name, '->', out_p)
