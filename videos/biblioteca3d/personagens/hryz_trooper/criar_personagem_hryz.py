#!/usr/bin/env python3
"""HRYZ Tactical Sci-Fi Trooper v4 — Escultura Anatômica + Placas Orgânicas Volumosas + Rig 53 Ossos (10 Dedos Articulados).

Corrige 100% dos pontos da revisão:
  1. Placas arredondadas, abauladas (compound-curved crown + Subdivision Surface) e volumosas — zero blocos quadrados/"de brinquedo".
  2. Traje base preto (undersuit) esculpido sobre anatomia humana real musculosa (V-taper forte no tronco, braços e coxas grossos,
     dobras reais de tecido tático nos cotovelos, axilas, virilha, glúteos e sanfona atrás dos joelhos).
  3. Esqueleto completo `game_engine` de 53 ossos (incluindo as 30 falanges dos 10 dedos!) + luvas táticas reais com 5 dedos
     separados e articulados, protetores arredondados de juntas (knuckles) e almofadas por falange que dobram junto com cada dedo.

Uso:
  blender -b -P criar_personagem_hryz.py -- [--samples 40] [--out pasta] [--shots front,side,back,hero_3q,close_head,close_back,close_hand_flex]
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
SAMPLES = int(get_arg('samples', '40'))
DEFAULT_BASE = os.path.abspath(os.path.join(AQUI, '..', 'realistas', 'maratonista.glb'))
if not os.path.exists(DEFAULT_BASE):
    DEFAULT_BASE = '/home/antigravity/HROSONE/MENTORIA-JARVIS/videos/biblioteca3d/personagens/realistas/maratonista.glb'
BASE_GLB = get_arg('base', DEFAULT_BASE)
os.makedirs(OUT_DIR, exist_ok=True)

# ====================================================================================================
# 1. CENA LIMPA + IMPORTAÇÃO DO ESQUELETO DE 53 OSSOS + POSE BASE A-POSE DA FOLHA DE REFERÊNCIA
# ====================================================================================================
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

bpy.ops.import_scene.gltf(filepath=BASE_GLB)
bpy.context.view_layer.update()

arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
arm.name = 'HryzTrooperRig'
arm.data.name = 'HryzTrooperRigData'

src_corpo = bpy.data.objects['corpo']
src_roupa = bpy.data.objects['roupa']
src_sapatos = bpy.data.objects['sapatos']

for o in list(bpy.data.objects):
    if o not in (arm, src_corpo, src_roupa, src_sapatos):
        bpy.data.objects.remove(o, do_unlink=True)

# Coloca o esqueleto de 53 ossos na A-Pose heroica exata da folha de referência (FRONT | SIDE | BACK)
# e aplica como Rest Pose limpa preservando 100% dos 53 ossos e pesos das 30 falanges dos dedos!
bpy.context.view_layer.objects.active = arm
for side, sgn in (('l', 1.0), ('r', -1.0)):
    pb_ua = arm.pose.bones[f'upperarm_{side}']
    b_ua = arm.data.bones[f'upperarm_{side}']
    pb_ua.matrix = (
        Matrix.Translation(b_ua.head_local)
        @ Matrix.Rotation(math.radians(19.5 * sgn), 4, 'Y')
        @ Matrix.Rotation(math.radians(13.5), 4, 'X')
        @ Matrix.Translation(-b_ua.head_local)
    ) @ pb_ua.matrix
    bpy.context.view_layer.update()

    pb_la = arm.pose.bones[f'lowerarm_{side}']
    cur_dir = (pb_la.tail - pb_la.head).normalized()
    tgt_dir = Vector((0.215 * sgn, -0.135, -0.967)).normalized()
    q_rot = cur_dir.rotation_difference(tgt_dir).to_matrix().to_4x4()
    pb_la.matrix = Matrix.Translation(pb_la.head) @ q_rot @ Matrix.Translation(-pb_la.head) @ pb_la.matrix
    bpy.context.view_layer.update()

    # Relaxamento natural leve dos 5 dedos na pose padrão (sem fechar, mantendo separação limpa)
    for fname, a1, a2, a3 in (
        ('index', 5.0, 8.0, 6.0),
        ('middle', 7.0, 10.0, 7.0),
        ('ring', 9.0, 12.0, 8.0),
        ('pinky', 10.0, 13.0, 9.0),
    ):
        for seg, ang_f in (('01', a1), ('02', a2), ('03', a3)):
            pbf = arm.pose.bones[f'{fname}_{seg}_{side}']
            pbf.rotation_mode = 'XYZ'
            pbf.rotation_euler.x = math.radians(ang_f)
    for seg, ang_t in (('02', 6.0), ('03', 8.0)):
        pbt = arm.pose.bones[f'thumb_{seg}_{side}']
        pbt.rotation_mode = 'XYZ'
        pbt.rotation_euler.z = math.radians(-ang_t * sgn)
    bpy.context.view_layer.update()

    # Postura firme das pernas (largura atlética dos ombros idêntica à folha)
    pb_th = arm.pose.bones[f'thigh_{side}']
    b_th = arm.data.bones[f'thigh_{side}']
    pb_th.matrix = (
        Matrix.Translation(b_th.head_local)
        @ Matrix.Rotation(math.radians(2.6 * sgn), 4, 'Y')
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
    md = m_src.modifiers.new('Armature', 'ARMATURE')
    md.object = arm

BONES_W = {b.name: (arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local) for b in arm.data.bones}
BONE_NAMES = [b.name for b in arm.data.bones]
print(f'[RIG] Esqueleto pronto com {len(BONE_NAMES)} ossos (incluindo 30 ossos de dedos articulados).')


# ====================================================================================================
# 2. MATERIAIS PBR COM OCLUSÃO AMBIENTAL E DESGASTE CERÂMICO FIEL À REFERÊNCIA
# ====================================================================================================
def load_img(fname, non_color=False):
    path = os.path.join(TEX_DIR, fname)
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = 'Non-Color' if non_color else 'sRGB'
    return im


def make_mat(name, base_col=(0.8, 0.8, 0.8), rough=0.42, met=0.0, coat=0.0,
             tex=None, rough_tex=None, bump_tex=None, bump_str=0.22,
             emis_col=None, emis_str=0.0, scale=1.0, ao_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*base_col, 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = met
    bsdf.inputs['Coat Weight'].default_value = coat
    if emis_col and emis_str > 0:
        bsdf.inputs['Emission Color'].default_value = (*emis_col, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emis_str

    color_out = None
    if tex or rough_tex or bump_tex:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (scale, scale, scale)
        nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
        if tex:
            ti = nt.nodes.new('ShaderNodeTexImage')
            ti.image = load_img(tex, False)
            nt.links.new(mp.outputs['Vector'], ti.inputs['Vector'])
            color_out = ti.outputs['Color']
        if rough_tex:
            tr = nt.nodes.new('ShaderNodeTexImage')
            tr.image = load_img(rough_tex, True)
            nt.links.new(mp.outputs['Vector'], tr.inputs['Vector'])
            nt.links.new(tr.outputs['Color'], bsdf.inputs['Roughness'])
        if bump_tex:
            tb = nt.nodes.new('ShaderNodeTexImage')
            tb.image = load_img(bump_tex, True)
            nt.links.new(mp.outputs['Vector'], tb.inputs['Vector'])
            bmp = nt.nodes.new('ShaderNodeBump')
            bmp.inputs['Strength'].default_value = bump_str
            bmp.inputs['Distance'].default_value = 0.0035
            nt.links.new(tb.outputs['Color'], bmp.inputs['Height'])
            nt.links.new(bmp.outputs['Normal'], bsdf.inputs['Normal'])

    if ao_strength > 0.0:
        ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
        ao.samples = 8
        ao.inputs['Distance'].default_value = 0.075
        if color_out is not None:
            nt.links.new(color_out, ao.inputs['Color'])
        else:
            ao.inputs['Color'].default_value = (*base_col, 1.0)
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.22
        ramp.color_ramp.elements[0].color = (0.24, 0.26, 0.29, 1.0)
        ramp.color_ramp.elements[1].position = 0.90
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


def make_decal_mat(name, tex_fname):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = 0.44
    bsdf.inputs['Metallic'].default_value = 0.04
    tc = nt.nodes.new('ShaderNodeTexCoord')
    ti = nt.nodes.new('ShaderNodeTexImage')
    ti.image = load_img(tex_fname, False)
    ti.extension = 'CLIP'
    nt.links.new(tc.outputs['UV'], ti.inputs['Vector'])
    nt.links.new(ti.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(ti.outputs['Alpha'], bsdf.inputs['Alpha'])
    m.blend_method = 'BLEND'
    return m


MAT = {
    'white': make_mat('HryzWhite', (0.78, 0.80, 0.82), rough=0.38, met=0.08, coat=0.22,
                      tex='armor_white.png', rough_tex='armor_white_rough.png',
                      bump_tex='armor_white_bump.png', bump_str=0.22, scale=1.5, ao_strength=0.90),
    'white_seam': make_mat('HryzWhiteSeam', (0.55, 0.58, 0.62), rough=0.48, met=0.14,
                           tex='armor_white.png', scale=1.5, ao_strength=0.92),
    'blue': make_mat('HryzBlue', (0.12, 0.30, 0.66), rough=0.34, met=0.16, coat=0.26,
                     tex='armor_blue.png', bump_tex='armor_white_bump.png', bump_str=0.14, scale=1.2, ao_strength=0.84),
    'pauldron_hryz': make_mat('HryzPauldron', (1, 1, 1), rough=0.38, met=0.08, coat=0.22,
                              tex='pauldron_side_hryz.png', bump_tex='armor_white_bump.png', bump_str=0.16, scale=1.0, ao_strength=0.86),
    'visor': make_mat('HryzVisor', (0.04, 0.38, 0.80), rough=0.05, met=0.84, coat=1.0,
                      tex='visor_cyan.png', emis_col=(0.04, 0.50, 0.94), emis_str=0.52, scale=1.0),
    'cyan_glow': make_mat('HryzCyanGlow', (0.03, 0.60, 1.0), rough=0.12, met=0.1,
                          emis_col=(0.02, 0.56, 1.0), emis_str=3.1),
    'undersuit': make_mat('HryzUndersuit', (0.095, 0.105, 0.122), rough=0.72, met=0.03,
                          tex='undersuit_albedo.png', bump_tex='undersuit_bump.png', bump_str=0.44, scale=7.0, ao_strength=0.82),
    'ribbed': make_mat('HryzRibbed', (0.072, 0.078, 0.090), rough=0.68, met=0.06, ao_strength=0.82),
    'glove': make_mat('HryzGlove', (0.082, 0.088, 0.098), rough=0.58, met=0.07,
                      tex='undersuit_albedo.png', bump_tex='undersuit_bump.png', bump_str=0.28, scale=11.0, ao_strength=0.78),
    'glove_pad': make_mat('HryzGlovePad', (0.125, 0.135, 0.152), rough=0.46, met=0.18, coat=0.12, ao_strength=0.80),
    'gunmetal': make_mat('HryzGunmetal', (0.14, 0.16, 0.19), rough=0.35, met=0.74, coat=0.15, ao_strength=0.82),
    'steel': make_mat('HryzSteel', (0.34, 0.38, 0.43), rough=0.28, met=0.86, ao_strength=0.68),
    'dark': make_mat('HryzDarkRecess', (0.040, 0.045, 0.052), rough=0.60, met=0.28),
    'brown': make_mat('HryzCanvasBrown', (0.32, 0.25, 0.18), rough=0.84, met=0.0,
                      tex='canvas_brown.png', bump_tex='canvas_brown_bump.png', bump_str=0.38, scale=2.4, ao_strength=0.88),
    'brown_dark': make_mat('HryzCanvasDark', (0.19, 0.14, 0.10), rough=0.86, met=0.0, ao_strength=0.80),
    'sole': make_mat('HryzSole', (0.10, 0.105, 0.115), rough=0.84, met=0.03, ao_strength=0.75),
    'decal_chest': make_decal_mat('HryzDecalChest', 'decal_hryz_chest.png'),
    'decal_back': make_decal_mat('HryzDecalBack', 'decal_hryz_back.png'),
}


# ====================================================================================================
# 3. HELPERS DE MALHA, RIGGING DE 53 OSSOS E ESCULTURA ORGÂNICA SUBD (ZERO PEÇAS QUADRADAS!)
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


def copy_world_mesh(src, name):
    ob = src.copy()
    ob.name = name
    ob.data = src.data.copy()
    scene.collection.objects.link(ob)
    mw = src.matrix_world.copy()
    ob.parent = None
    ob.modifiers.clear()
    ob.matrix_world = mw
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ob.select_set(False)
    return ob


class SuperficieCorpo:
    """Projetor KDTree suave sobre a malha anatômica p/ moldar placas curvas e herdar pesos dos 53 ossos."""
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
            w = 1.0 / (dist + 0.0035) ** 2
            p_acc += co * w
            n_acc += self.verts[idx].normal * w
            w_sum += w
            for bname, bw in self.pesos[idx].items():
                pesos_acc[bname] = pesos_acc.get(bname, 0.0) + bw * w
        p_surf = p_acc / w_sum
        n_surf = n_acc.normalized()
        tot_b = sum(pesos_acc.values()) or 1.0
        pesos_top = sorted(((bn, bw / tot_b) for bn, bw in pesos_acc.items()), key=lambda x: -x[1])[:4]
        return p_surf, n_surf, pesos_top


def round_uv_domain(u, v, corner_round=0.26, power=3.6):
    """Arredonda suavemente os 4 cantos de um domínio paramétrico [0,1]x[0,1] (elimina pontas quadradas 90°!)."""
    if corner_round <= 1e-4:
        return u, v
    s = u * 2.0 - 1.0
    t = v * 2.0 - 1.0
    r_inf = max(abs(s), abs(t))
    if r_inf < 1e-6:
        return u, v
    # Raio máximo de um supercírculo |cos|^p + |sin|^p = 1 na direção (s, t)
    ang = math.atan2(t, s)
    ca, sa = abs(math.cos(ang)), abs(math.sin(ang))
    r_sq = (ca ** power + sa ** power) ** (-1.0 / power)
    r_box = 1.0 / max(ca, sa)
    scale = (1.0 - corner_round) + corner_round * (r_sq / r_box)
    return 0.5 + 0.5 * s * scale, 0.5 + 0.5 * t * scale


def make_molded_plate(name, surf, uv_fn, nu=19, nv=15, offset=0.004, thick=0.015, crown=0.011,
                      corner_round=0.28, mat_key='white', bone=None, subdiv=1, bevel=0.0035,
                      preserve_uv=False, center_ridge=0.0, smooth_iters=3):
    """Cria uma placa de armadura ORGÂNICA, ABAULADA (crown 3D) e de CANTOS ARREDONDADOS moldada ao corpo!"""
    pts_g = [[None] * nv for _ in range(nu)]
    nrm_g = [[None] * nv for _ in range(nu)]
    wgt_g = [[None] * nv for _ in range(nu)]

    for iu in range(nu):
        u0 = iu / (nu - 1)
        for iv in range(nv):
            v0 = iv / (nv - 1)
            ur, vr = round_uv_domain(u0, v0, corner_round=corner_round)
            ps, ns, pw = surf.projetar(uv_fn(ur, vr))
            pts_g[iu][iv] = ps
            nrm_g[iu][iv] = ns
            wgt_g[iu][iv] = pw

    # Suavização tangencial da malha base para eliminar caroços locais e dar curvatura automotiva/sci-fi limpa
    for _ in range(smooth_iters):
        np_g = [[pts_g[i][j].copy() for j in range(nv)] for i in range(nu)]
        nn_g = [[nrm_g[i][j].copy() for j in range(nv)] for i in range(nu)]
        for i in range(nu):
            for j in range(nv):
                acc_p = Vector((0, 0, 0))
                acc_n = Vector((0, 0, 0))
                cnt = 0.0
                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1):
                        ii, jj = i + di, j + dj
                        if 0 <= ii < nu and 0 <= jj < nv:
                            w = 4.0 if (di == 0 and dj == 0) else (2.0 if (di == 0 or dj == 0) else 1.0)
                            acc_p += pts_g[ii][jj] * w
                            acc_n += nrm_g[ii][jj] * w
                            cnt += w
                np_g[i][j] = acc_p / cnt
                nn_g[i][j] = (acc_n / cnt).normalized()
        pts_g, nrm_g = np_g, nn_g

    # Aplica abaulamento volumétrico (crown 3D) + vinco central opcional
    bm = bmesh.new()
    vgrid = [[None] * nv for _ in range(nu)]
    vert_uv = {}
    for iu in range(nu):
        u0 = iu / (nu - 1)
        su = math.sin(u0 * math.pi)
        s_sym = abs(u0 * 2.0 - 1.0)
        for iv in range(nv):
            v0 = iv / (nv - 1)
            sv = math.sin(v0 * math.pi)
            dome = crown * ((max(0.0, su * sv)) ** 0.62)
            ridge = center_ridge * math.exp(-((s_sym / 0.14) ** 2)) * (sv ** 0.5)
            p_final = pts_g[iu][iv] + nrm_g[iu][iv] * (offset + dome + ridge)
            bv = bm.verts.new(p_final)
            vgrid[iu][iv] = bv
            vert_uv[bv] = (u0, v0)

    for iu in range(nu - 1):
        for iv in range(nv - 1):
            bm.faces.new((vgrid[iu][iv], vgrid[iu + 1][iv], vgrid[iu + 1][iv + 1], vgrid[iu][iv + 1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Garante normal apontando no sentido de nrm_g
    dots = sum(f.normal.dot(nrm_g[nu // 2][nv // 2]) for f in bm.faces)
    if dots < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)

    uv_lay = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for loop in f.loops:
            loop[uv_lay].uv = vert_uv[loop.vert]

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    obj.data.materials.append(MAT[mat_key])

    # Transfere pesos da grade ANTES dos modificadores (Solidify/Bevel/Subsurf interpolam vertex groups automaticamente!)
    for bname in BONE_NAMES:
        obj.vertex_groups.new(name=bname)
    if bone is None:
        for iu in range(nu):
            for iv in range(nv):
                v_idx = iu * nv + iv
                for bn, bw in wgt_g[iu][iv]:
                    obj.vertex_groups[bn].add([v_idx], bw, 'REPLACE')
    else:
        obj.vertex_groups[bone].add(list(range(len(me.vertices))), 1.0, 'REPLACE')

    mods = [('SOLIDIFY', {'thickness': thick, 'offset': 1.0, 'use_even_offset': False, 'use_quality_normals': True})]
    if bevel > 0:
        mods.append(('BEVEL', {'width': bevel, 'segments': 2, 'limit_method': 'ANGLE', 'angle_limit': math.radians(40), 'use_clamp_overlap': True}))
    if subdiv > 0:
        mods.append(('SUBSURF', {'levels': subdiv, 'render_levels': subdiv}))
    apply_mods(obj, *mods)

    if not preserve_uv and mat_key != 'pauldron_hryz' and not mat_key.startswith('decal_'):
        add_box_uv(obj)
    return parent_to_rig(obj, single_bone=bone)


def make_round_solid(name, size, loc, mat_key, bone='spine_03', rot=(0, 0, 0),
                     power=3.2, taper_z=1.0, taper_y=1.0, bend_y=0.0, subdiv=1):
    """Cria um sólido 3D SUPERELIPSOIDE orgânico e arredondado (substitui caixas quadradas em bolsas, pods, botas, fivelas!)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)

    hx, hy, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        ax, ay, az = abs(x), abs(y), abs(z)
        m = max(ax, ay, az)
        if m > 1e-6:
            nx, ny, nz = x / m, y / m, z / m
            denom = (abs(nx) ** power + abs(ny) ** power + abs(nz) ** power) ** (1.0 / power)
            sx, sy, sz = (nx / denom) * m, (ny / denom) * m, (nz / denom) * m
        else:
            sx, sy, sz = 0.0, 0.0, 0.0
        # Afunilamento suave ao longo de Z ou Y + curvatura orgânica
        tz = 1.0 + (taper_z - 1.0) * ((sz + 1.0) * 0.5)
        ty = 1.0 + (taper_y - 1.0) * ((sy + 1.0) * 0.5)
        px = sx * hx * tz * ty
        py = sy * hy * tz + bend_y * (sx * sx)
        pz = sz * hz
        v.co = Vector((px, py, pz))

    xf = Matrix.LocRotScale(Vector(loc), Euler(rot, 'XYZ'), Vector((1.0, 1.0, 1.0)))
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
    add_box_uv(obj)
    return parent_to_rig(obj, single_bone=bone)


def make_cyl(name, r1, h, loc, mat_key, bone='spine_03', rot=(0, 0, 0), r2=None, seg=28, bevel=0.003):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r1 if r2 is None else r2, depth=h)
    xf = Matrix.LocRotScale(Vector(loc), Euler(rot, 'XYZ'), Vector((1.0, 1.0, 1.0)))
    bmesh.ops.transform(bm, matrix=xf, verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    obj.data.materials.append(MAT[mat_key])
    if bevel > 0:
        apply_mods(obj, ('BEVEL', {'width': bevel, 'segments': 3, 'limit_method': 'ANGLE', 'angle_limit': math.radians(38)}))
    else:
        for p in obj.data.polygons:
            p.use_smooth = True
    add_box_uv(obj)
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
    add_box_uv(o)
    return parent_to_rig(o, single_bone=bone)


def make_molded_strap(name, surf, guide_pts, width=0.024, thick=0.006, mat_key='brown', closed=False, bone=None):
    """Cria uma tira/correia tática arredondada perfeitamente colada à anatomia (sem flutuar e sem cantos vivos!)."""
    pts = [Vector(p) for p in guide_pts]
    if closed:
        pts = pts + [pts[0]]
    dense = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        steps = max(3, int((b - a).length / 0.010))
        for k in range(steps):
            dense.append(a.lerp(b, k / steps))
    if not closed:
        dense.append(pts[-1])

    for _ in range(3):
        nd = list(dense)
        rng = range(len(dense)) if closed else range(1, len(dense) - 1)
        for i in rng:
            nd[i] = dense[i] * 0.5 + (dense[(i - 1) % len(dense)] + dense[(i + 1) % len(dense)]) * 0.25
        dense = nd

    samples = [surf.projetar(p) for p in dense]
    ps_l = [s[0] for s in samples]
    ns_l = [s[1] for s in samples]
    ws_l = [s[2] for s in samples]
    n_s = len(samples)

    # Perfil arredondado em 6 pontos (meia-cápsula macia)
    prof = [
        (-0.50, -0.001),
        (-0.42, thick * 0.65),
        (-0.20, thick),
        (0.20, thick),
        (0.42, thick * 0.65),
        (0.50, -0.001),
    ]
    bm = bmesh.new()
    rings = []
    ring_weights = []
    for i in range(n_s):
        p_prev = ps_l[(i - 1) % n_s] if closed else ps_l[max(0, i - 1)]
        p_next = ps_l[(i + 1) % n_s] if closed else ps_l[min(n_s - 1, i + 1)]
        tang = (p_next - p_prev)
        tang = tang.normalized() if tang.length > 1e-6 else Vector((0, 0, 1))
        lat = tang.cross(ns_l[i]).normalized()
        ring = []
        for sx, sy in prof:
            ring.append(bm.verts.new(ps_l[i] + lat * (sx * width) + ns_l[i] * sy))
        rings.append(ring)
        ring_weights.append(ws_l[i])

    n_seg = n_s if closed else n_s - 1
    for i in range(n_seg):
        r0 = rings[i]
        r1 = rings[(i + 1) % n_s]
        for k in range(len(prof) - 1):
            bm.faces.new((r0[k], r0[k + 1], r1[k + 1], r1[k]))
        bm.faces.new((r0[-1], r0[0], r1[0], r1[-1]))
    if not closed:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    obj.data.materials.append(MAT[mat_key])
    for bname in BONE_NAMES:
        obj.vertex_groups.new(name=bname)
    if bone is None:
        for i in range(n_s):
            for k in range(len(prof)):
                vi = i * len(prof) + k
                for bn, bw in ring_weights[i]:
                    obj.vertex_groups[bn].add([vi], bw, 'REPLACE')
    else:
        obj.vertex_groups[bone].add(list(range(len(me.vertices))), 1.0, 'REPLACE')
    for p in obj.data.polygons:
        p.use_smooth = True
    add_box_uv(obj)
    return parent_to_rig(obj, single_bone=bone)


# ====================================================================================================
# 4. LUVAS TÁTICAS ARTICULADAS DE 5 DEDOS (30 OSSOS DE FALANGE + PLACAS E KNUCKLES ARREDONDADOS)
# ====================================================================================================
def build_articulated_gloves():
    luvas = copy_world_mesh(src_corpo, 'Gloves_Articulated')
    la_l0, la_l1 = BONES_W['lowerarm_l']
    la_r0, la_r1 = BONES_W['lowerarm_r']
    dir_l = (la_l1 - la_l0).normalized()
    dir_r = (la_r1 - la_r0).normalized()
    len_l = (la_l1 - la_l0).length

    bm = bmesh.new()
    bm.from_mesh(luvas.data)
    bm.verts.ensure_lookup_table()
    bm.normal_update()

    # Encorpa os dedos e a palma (+2.2 mm suave com gomos acolchoados nas falanges) mantendo os 5 dedos separados!
    apagar = []
    for v in bm.verts:
        p = v.co
        s = ((p - la_l0).dot(dir_l) if p.x >= 0 else (p - la_r0).dot(dir_r)) / len_l
        if s < 0.78 or p.z > 1.25 or abs(p.x) < 0.22:
            apagar.append(v)
        else:
            fator = min(1.0, max(0.0, (s - 0.78) / 0.10))
            # Acolchoamento tático canelado sutil no dorso dos dedos (sem peças soltas prateadas!)
            out_mask = max(0.0, v.normal.x * (1.0 if p.x >= 0 else -1.0))
            rib = 0.00075 * math.sin(p.z * 280.0) * out_mask if p.z < 0.86 else 0.0
            v.co = p + v.normal * ((0.0021 + rib) * fator)

    bmesh.ops.delete(bm, geom=apagar, context='VERTS')
    bm.to_mesh(luvas.data)
    bm.free()
    luvas.data.update()
    luvas.data.materials.clear()
    luvas.data.materials.append(MAT['glove'])
    for p in luvas.data.polygons:
        p.use_smooth = True
    add_box_uv(luvas, scale=10.0)
    parent_to_rig(luvas)  # Preserva 100% dos vertex_groups originais das 30 falanges!

    surf_gloves = SuperficieCorpo(luvas)

    for side, sgn in (('l', 1.0), ('r', -1.0)):
        h0, h1 = BONES_W[f'hand_{side}']
        idx0 = BONES_W[f'index_01_{side}'][0]
        pnk0 = BONES_W[f'pinky_01_{side}'][0]
        mid0 = BONES_W[f'middle_01_{side}'][0]

        across = (pnk0 - idx0).normalized()
        down_h = (mid0 - h0).normalized()
        out_h = (across.cross(down_h)).normalized()
        if out_h.x * sgn < 0:
            out_h = -out_h

        plate_center = h0.lerp(mid0, 0.50) + out_h * 0.012
        # 4.1 Placa branca ABAULADA e ARREDONDADA nas costas da mão + 2 micro-rebites nos cantos inferiores (SIDE view!)
        dorsal_w = make_molded_plate(
            f'GloveDorsalWhite_{side}', surf_gloves,
            lambda u, v, pc=plate_center, ac=across, dh=down_h: pc + ac * ((u - 0.5) * 0.064) + dh * ((v - 0.5) * 0.056),
            nu=11, nv=11, offset=0.0012, thick=0.0052, crown=0.0036, corner_round=0.35,
            mat_key='white', bone=f'hand_{side}', subdiv=1, bevel=0.002
        )
        surf_dw = SuperficieCorpo(dorsal_w)
        for su in (-0.34, 0.34):
            rp_d, rn_d, _ = surf_dw.projetar(plate_center + across * (su * 0.064) + down_h * 0.018 + out_h * 0.015)
            make_cyl(f'GloveRivet_{side}_{su:+.2f}', 0.0024, 0.0025, rp_d + rn_d * 0.0005, 'dark',
                     bone=f'hand_{side}', rot=rn_d.to_track_quat('Z', 'Y').to_euler(), seg=12, bevel=0.0005)

        blue_c = h0.lerp(mid0, 0.27) + out_h * 0.016
        make_molded_plate(
            f'GloveDorsalBlue_{side}', surf_gloves,
            lambda u, v, bc=blue_c, ac=across, dh=down_h: bc + ac * ((u - 0.5) * 0.032) + dh * ((v - 0.5) * 0.020),
            nu=9, nv=9, offset=0.0052, thick=0.0032, crown=0.0016, corner_round=0.36,
            mat_key='blue', bone=f'hand_{side}', subdiv=1, bevel=0.0015
        )

        # 4.2 Quatro protetores redondos escuros de juntas (knuckles) presos individualmente a cada dedo (*_01_*)!
        for fname in ('index', 'middle', 'ring', 'pinky'):
            b1_h, _ = BONES_W[f'{fname}_01_{side}']
            kn_p, kn_n, _ = surf_gloves.projetar(b1_h + out_h * 0.015)
            rot_kn = kn_n.to_track_quat('Z', 'Y').to_euler()
            make_round_solid(f'GloveKnuckle_{side}_{fname}', (0.014, 0.013, 0.0065),
                             kn_p + kn_n * 0.0015, 'gunmetal', bone=f'{fname}_01_{side}',
                             rot=rot_kn, power=2.3, subdiv=1)

    return luvas


# ====================================================================================================
# 5. TRAJE PRETO ESCULPIDO (MUSCULATURA FORTE + V-TAPER + DOBRAS TÁTICAS REAIS NOS MEMBROS)
# ====================================================================================================
def build_muscular_undersuit():
    c_body = copy_world_mesh(src_corpo, '_tmp_corpo')
    c_roupa = copy_world_mesh(src_roupa, '_tmp_roupa')
    c_sap = copy_world_mesh(src_sapatos, '_tmp_sapatos')

    # Fonte unificada com pesos originais dos 53 ossos para DataTransfer limpo
    w_sources = [
        copy_world_mesh(src_corpo, '_w_corpo'),
        copy_world_mesh(src_roupa, '_w_roupa'),
        copy_world_mesh(src_sapatos, '_w_sapatos'),
    ]
    bpy.ops.object.select_all(action='DESELECT')
    for o in w_sources:
        o.select_set(True)
    bpy.context.view_layer.objects.active = w_sources[0]
    bpy.ops.object.join()
    fonte_pesos = bpy.context.active_object
    fonte_pesos.name = '_FontePesos'

    # Remove cabeça acima do pescoço (z > 1.59) e mãos abaixo do pulso (cobertas por Gloves_Base)
    la_l0, la_l1 = BONES_W['lowerarm_l']
    la_r0, la_r1 = BONES_W['lowerarm_r']
    dir_l = (la_l1 - la_l0).normalized()
    dir_r = (la_r1 - la_r0).normalized()
    len_l = (la_l1 - la_l0).length

    bm = bmesh.new()
    bm.from_mesh(c_body.data)
    apagar = []
    for v in bm.verts:
        p = v.co
        if p.z > 1.595:
            apagar.append(v)
            continue
        if p.z > 1.515 and abs(p.x) < 0.14:
            k_neck = min(1.0, (p.z - 1.515) / 0.070)
            cx_n, cy_n = 0.0, -0.032
            dx_n, dy_n = p.x - cx_n, p.y - cy_n
            r_n = math.hypot(dx_n, dy_n)
            if r_n > 0.058:
                esc_n = (0.058 / r_n) * k_neck + (1.0 - k_neck)
                v.co.x = cx_n + dx_n * esc_n
                v.co.y = cy_n + dy_n * esc_n
        if abs(p.x) > 0.24 and p.z < 1.10:
            s = ((p - la_l0).dot(dir_l) if p.x >= 0 else (p - la_r0).dot(dir_r)) / len_l
            if s > 0.84:
                apagar.append(v)
    bmesh.ops.delete(bm, geom=apagar, context='VERTS')
    bm.to_mesh(c_body.data)
    bm.free()

    # Cola camiseta/bermuda de maratonista rente à anatomia antes do Voxel Remesh
    th_l0, th_l1 = BONES_W['thigh_l']
    th_r0, th_r1 = BONES_W['thigh_r']
    for v in c_roupa.data.vertices:
        p = v.co
        if p.z < 0.84:
            a0, a1 = (th_l0, th_l1) if p.x >= 0 else (th_r0, th_r1)
            ab = a1 - a0
            t = max(0.0, min(1.0, (p - a0).dot(ab) / ab.length_squared))
            eixo = a0 + ab * t
            k_pull = min(1.0, max(0.0, (0.84 - p.z) / 0.16)) * 0.20
            v.co = p - (p - eixo) * k_pull
        elif 0.96 < p.z < 1.28:
            k_w = math.exp(-((p.z - 1.10) / 0.11) ** 2) * 0.06
            v.co.x *= (1.0 - k_w)
            v.co.y *= (1.0 - k_w * 0.80)

    # Ajusta base dos pés para caber limpa dentro das botas táticas compactas (z >= 0.004, y >= -0.180)
    ank_l = BONES_W['foot_l'][0]
    ank_r = BONES_W['foot_r'][0]
    for v in c_sap.data.vertices:
        p = v.co
        p.z = max(0.004, (p.z + 0.020) * 0.90)
        cx_f = ank_l.x if p.x >= 0 else ank_r.x
        p.x = cx_f + (p.x - cx_f) * 0.76
        if p.y < -0.04:
            p.y = -0.04 + (p.y + 0.04) * 0.68

    for ob in (c_body, c_roupa, c_sap):
        bm_s = bmesh.new()
        bm_s.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm_s, faces=bm_s.faces)
        bm_s.to_mesh(ob.data)
        bm_s.free()
        apply_mods(ob, ('SOLIDIFY', {'thickness': 0.032, 'offset': -1.0, 'use_rim': True}))

    bpy.ops.object.select_all(action='DESELECT')
    for ob in (c_body, c_roupa, c_sap):
        ob.select_set(True)
    bpy.context.view_layer.objects.active = c_body
    bpy.ops.object.join()
    traje = bpy.context.active_object
    traje.name = 'Undersuit_Body'

    apply_mods(
        traje,
        ('REMESH', {'mode': 'VOXEL', 'voxel_size': 0.0058, 'use_smooth_shade': True}),
        ('SMOOTH', {'factor': 0.62, 'iterations': 8}),
    )

    # ----------------------------------------------------------------------------------------------
    # ESCULTURA ANATÔMICA PESADA DE SOLDADO TÁTICO + DOBRAS DE TECIDO BALÍSTICO
    # (Elimina tronco quadrado, mantém cintura atlética robusta e engrossa braços/pernas pretos!)
    # ----------------------------------------------------------------------------------------------
    if hasattr(traje.data, 'calc_normals'):
        traje.data.calc_normals()
    n_v = len(traje.data.vertices)
    P = np.empty(n_v * 3, dtype=np.float64)
    N = np.empty(n_v * 3, dtype=np.float64)
    traje.data.vertices.foreach_get('co', P)
    traje.data.vertices.foreach_get('normal', N)
    P = P.reshape(-1, 3)
    N = N.reshape(-1, 3)

    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    ax = np.abs(x)
    disp = np.zeros(n_v, dtype=np.float64)
    shift_x = np.zeros(n_v, dtype=np.float64)
    shift_y = np.zeros(n_v, dtype=np.float64)

    # Máscara estrita do tronco (não pega braços que estão em ax > 0.22)
    m_tronco = np.exp(-((ax / 0.205) ** 6))

    # 1) V-Taper Atlético Sólido: dorsais largos sob o peitoral + oblíquos fortes sem cintura de vespa!
    v_lat = np.exp(-((z - 1.35) / 0.120) ** 2) * np.clip((ax - 0.05) / 0.11, 0.0, 1.0) * m_tronco
    waist_cinch = np.exp(-((z - 1.085) / 0.085) ** 2) * m_tronco
    oblique_pad = np.exp(-((ax - 0.125) / 0.036) ** 2) * np.exp(-((z - 1.12) / 0.095) ** 2) * m_tronco
    shift_x += np.sign(x) * (0.026 * v_lat + 0.014 * oblique_pad) - x * 0.068 * waist_cinch
    shift_y -= (y + 0.022) * 0.055 * waist_cinch

    # Volume muscular oblíquo + gomos lombares táticos nas costas (visíveis entre mochila e cinto!)
    disp += 0.0115 * oblique_pad
    back_mask = np.clip((y - 0.02) / 0.06, 0.0, 1.0) * m_tronco
    lumbar_pads = np.exp(-((ax - 0.048) / 0.030) ** 2) * np.exp(-((z - 1.12) / 0.075) ** 2) * back_mask
    lumbar_ribs = 0.0032 * np.sin((z - 1.04) * 145.0) * np.exp(-((z - 1.11) / 0.065) ** 2) * np.exp(-(ax / 0.090) ** 2) * back_mask
    spine_ch = np.exp(-(ax / 0.012) ** 2) * np.exp(-((z - 1.13) / 0.09) ** 2) * back_mask
    disp += 0.0090 * lumbar_pads + lumbar_ribs - 0.0055 * spine_ch

    # 2) Glúteos fortes e virilha com dobras reais de tensão do tecido balístico
    glute_m = np.clip((y - 0.03) / 0.06, 0.0, 1.0) * np.exp(-((ax - 0.082) / 0.064) ** 2) * np.clip((ax - 0.010) / 0.018, 0.0, 1.0)
    glute_z = np.exp(-((z - 0.925) / 0.078) ** 2)
    disp += 0.0185 * glute_m * glute_z

    groin_wrinkle = (
        0.0032 * np.sin((z - 0.84 + ax * 0.45) * 175.0)
        * np.exp(-((z - 0.87) / 0.055) ** 2)
        * np.exp(-((ax - 0.085) / 0.055) ** 2)
        * np.clip((-y - 0.02) / 0.07, 0.0, 1.0)
    )
    disp += groin_wrinkle

    # 3) Braços e Pernas ENCORPADOS + Dobras Táticas nos Cotovelos e Sanfona atrás dos Joelhos!
    for side, sgn in (('l', 1.0), ('r', -1.0)):
        ua0, ua1 = BONES_W[f'upperarm_{side}']
        la0, la1 = BONES_W[f'lowerarm_{side}']
        ua_v = np.array(ua1 - ua0)
        ua_len = np.linalg.norm(ua_v)
        ua_u = ua_v / ua_len
        la_v = np.array(la1 - la0)
        la_len = np.linalg.norm(la_v)
        la_u = la_v / la_len

        m_arm = (x * sgn) > 0.14
        # Deltoides cheios
        d_sh = np.linalg.norm(P - np.array(ua0 + Vector((sgn * 0.018, 0.0, -0.025))), axis=1)
        disp += 0.022 * np.exp(-(d_sh / 0.102) ** 2) * m_arm

        # Bíceps, tríceps e braquial bem grossos e acolchoados (preenche toda a manga preta!)
        rel_ua = P - np.array(ua0)
        s_ua = (rel_ua @ ua_u) / ua_len
        rad_ua = np.linalg.norm(rel_ua - np.outer(s_ua * ua_len, ua_u), axis=1)
        m_ua = m_arm & (rad_ua < 0.108) & (s_ua > -0.05) & (s_ua < 1.12)
        arm_bulk = 0.0235 * (np.sin(np.clip((s_ua + 0.05) / 1.15, 0.0, 1.0) * math.pi) ** 0.52)
        disp += arm_bulk * m_ua

        # Antebraço musculoso + transição grossa no cotovelo
        rel_la = P - np.array(la0)
        s_la = (rel_la @ la_u) / la_len
        rad_la = np.linalg.norm(rel_la - np.outer(s_la * la_len, la_u), axis=1)
        m_la = m_arm & (rad_la < 0.098) & (s_la > -0.10) & (s_la < 0.90)
        fore_bulk = 0.0185 * (np.sin(np.clip((s_la + 0.10) / 0.98, 0.0, 1.0) * math.pi) ** 0.52)
        disp += fore_bulk * m_la

        # Dobras horizontais de tecido comprimido na dobra do cotovelo (visíveis em FRONT e SIDE!)
        d_elb = np.linalg.norm(P - np.array(ua1), axis=1)
        elb_folds = 0.0042 * np.sin((z - ua1.z) * 185.0) * np.exp(-(d_elb / 0.072) ** 2) * m_arm
        disp += elb_folds

        # Coxas grossas (quadríceps + isquiotibiais + ADUTORES internos p/ eliminar pernas finas!)
        th0, th1 = BONES_W[f'thigh_{side}']
        cf0, cf1 = BONES_W[f'calf_{side}']
        th_v = np.array(th1 - th0)
        th_len = np.linalg.norm(th_v)
        th_u = th_v / th_len
        cf_v = np.array(cf1 - cf0)
        cf_len = np.linalg.norm(cf_v)
        cf_u = cf_v / cf_len

        m_leg = (x * sgn) > 0.004
        rel_th = P - np.array(th0)
        s_th = (rel_th @ th_u) / th_len
        rad_th = np.linalg.norm(rel_th - np.outer(s_th * th_len, th_u), axis=1)
        m_th = m_leg & (rad_th < 0.150) & (s_th > -0.04) & (s_th < 1.06)
        thigh_bulk = 0.0235 * (np.sin(np.clip((s_th + 0.04) / 1.08, 0.0, 1.0) * math.pi) ** 0.50)
        # Reforço robusto nos adutores (parte interna da coxa) e joelho!
        inner_adductor = 0.0145 * np.exp(-((ax - 0.058) / 0.048) ** 2) * np.exp(-((s_th - 0.44) / 0.36) ** 2) * m_th
        disp += thigh_bulk * m_th + inner_adductor

        # Dobras diagonais do tecido na coxa interna e logo acima do joelho
        th_folds = 0.0032 * np.sin((z * 155.0) + ax * 40.0) * np.exp(-((s_th - 0.55) / 0.34) ** 2) * m_th
        disp += th_folds

        # Panturrilha robusta + Sanfona tática canelada atrás do joelho (BACK & SIDE views!)
        rel_cf = P - np.array(cf0)
        s_cf = (rel_cf @ cf_u) / cf_len
        rad_cf = np.linalg.norm(rel_cf - np.outer(s_cf * cf_len, cf_u), axis=1)
        m_cf = m_leg & (rad_cf < 0.118) & (s_cf > -0.06) & (s_cf < 0.92)
        calf_bulk = 0.0195 * np.exp(-((s_cf - 0.30) / 0.32) ** 2) + 0.0095 * np.clip(1.0 - s_cf, 0.0, 1.0)
        disp += calf_bulk * m_cf

        # Sanfona canelada profunda na fossa poplítea (atrás do joelho)
        d_knee_back = np.linalg.norm(P - np.array(cf0 + Vector((0, 0.038, 0.0))), axis=1)
        knee_acc = (0.0058 + 0.0044 * np.sin((z - cf0.z) * 230.0)) * np.exp(-(d_knee_back / 0.070) ** 2) * np.clip((y - cf0.y) / 0.03, 0.0, 1.0)
        disp += knee_acc

    P[:, 0] += shift_x + N[:, 0] * disp
    P[:, 1] += shift_y + N[:, 1] * disp
    P[:, 2] += N[:, 2] * disp
    P[:, 2] = np.maximum(P[:, 2], 0.003)

    traje.data.vertices.foreach_set('co', P.ravel())
    traje.data.update()

    apply_mods(
        traje,
        ('SMOOTH', {'factor': 0.36, 'iterations': 3}),
        ('DECIMATE', {'decimate_type': 'COLLAPSE', 'ratio': 0.35}),
    )

    # Transfere pesos suaves dos 53 ossos
    for bname in BONE_NAMES:
        if bname not in traje.vertex_groups:
            traje.vertex_groups.new(name=bname)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = traje
    traje.select_set(True)
    dt = traje.modifiers.new('DT', 'DATA_TRANSFER')
    dt.object = fonte_pesos
    dt.use_vert_data = True
    dt.data_types_verts = {'VGROUP_WEIGHTS'}
    dt.vert_mapping = 'POLYINTERP_NEAREST'
    bpy.ops.object.modifier_apply(modifier='DT')
    bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
    bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=4)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
    bpy.ops.object.mode_set(mode='OBJECT')
    traje.select_set(False)

    bpy.data.objects.remove(fonte_pesos, do_unlink=True)

    traje.data.materials.clear()
    traje.data.materials.append(MAT['undersuit'])
    for p in traje.data.polygons:
        p.use_smooth = True
    add_box_uv(traje, scale=6.5)
    parent_to_rig(traje)

    # Gola canelada acolchoada no pescoço (gaiter tático)
    nh, nt = BONES_W['neck_01']
    for k in range(5):
        p_rib = nh.lerp(nt, 0.08 + k * 0.19) + Vector((0, 0.006, 0))
        make_cyl(f'NeckGaiterRib_{k}', 0.072 - k * 0.0015, 0.017, p_rib,
                 'ribbed', 'neck_01', seg=28, bevel=0.005)

    return traje


# ====================================================================================================
# 6. CAPACETE ESCULPIDO CONTÍNUO (DOMO + MANDÍBULA INTEGRADA + PAINÉIS AZUIS MOLDADOS RENTES)
# ====================================================================================================
def build_helmet():
    # Alinhado exatamente ao osso `head` da anatomia real (cy ~ -0.035, topo em z=1.823)
    C = Vector((0.0, -0.035, 1.690))
    RX, RY, RZ = 0.113, 0.136, 0.133

    # 6.1 Casco principal esculpido parametricamente (domo tático + mandíbulas volumosas contínuas!)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=44, radius=1.0)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < -0.78], context='FACES')

    for v in bm.verts:
        u, f, w = v.co.x, v.co.y, v.co.z
        # Volume arredondado nas bochechas/mandíbulas inferiores
        jaw_sw = math.exp(-((w + 0.36) / 0.32) ** 2) * max(0.0, -f + 0.25)
        sx = RX * (1.0 + 0.075 * jaw_sw)
        sy = RY * (1.0 + 0.095 * jaw_sw * (1.0 if f < 0 else -0.25))
        sz = RZ * (0.97 if w > 0.75 else 1.0)

        # Cavidade orbital recuada para abrigar a viseira sob a aba frontal esculpida!
        if f < -0.24 and -0.22 < w < 0.30 and abs(u) < 0.86:
            depth_mask = math.exp(-((w - 0.04) / 0.18) ** 2) * (1.0 - (abs(u) / 0.88) ** 3)
            sy *= (1.0 - 0.16 * depth_mask)

        # Dois sulcos sutis de painel no topo da calota (FRONT & BACK reference)
        if w > 0.20 and abs(abs(u) - 0.34) < 0.032:
            sx *= 0.985
            sz *= 0.988

        v.co = Vector((u * sx, f * sy, w * sz)) + C

    me_dome = bpy.data.meshes.new('Helmet_Dome')
    bm.to_mesh(me_dome)
    bm.free()
    dome = bpy.data.objects.new('Helmet_Dome', me_dome)
    scene.collection.objects.link(dome)
    dome.data.materials.append(MAT['white'])
    apply_mods(dome, ('SOLIDIFY', {'thickness': 0.009, 'offset': -1.0}), ('SUBSURF', {'levels': 1, 'render_levels': 1}))
    add_box_uv(dome, scale=2.6)
    parent_to_rig(dome, single_bone='head')

    # Projetor de superfície do próprio capacete -> garante que faixa azul, bochechas e aba fiquem 100% RENTES e CURVAS!
    surf_helm = SuperficieCorpo(dome)

    # 6.2 Faixa Azul Curva: sobe nas têmporas superiores da testa (visível em FRONT e SIDE!) e desce em degrau na nuca (BACK!)
    def uv_blue_band(u, v):
        # u: 0 (têmpora superior frontal dir -44°) -> 0.5 (nuca -180°) -> 1.0 (têmpora superior frontal esq -316°)
        ang = math.radians(-44.0 - u * 272.0)
        front_rise = 0.066 * (1.0 - math.exp(-((abs(u - 0.5) / 0.23) ** 2.2)))
        width_band = 0.044 - 0.008 * (1.0 - math.exp(-((abs(u - 0.5) / 0.30) ** 2)))
        pz = C.z - 0.012 + front_rise + (v - 0.5) * width_band
        return Vector((C.x + math.sin(ang) * (RX + 0.035), C.y - math.cos(ang) * (RY + 0.035), pz))

    make_molded_plate('Helmet_BlueBand', surf_helm, uv_blue_band, nu=38, nv=9,
                      offset=0.0006, thick=0.0040, crown=0.0016, corner_round=0.14,
                      mat_key='blue', bone='head', subdiv=1, bevel=0.0015)

    # 6.3 Módulo/clipe traseiro arredondado sobre a faixa azul na nuca (vista BACK!)
    make_round_solid('Helmet_BackClip', (0.064, 0.024, 0.062), C + Vector((0, RY + 0.001, -0.006)),
                     'gunmetal', 'head', rot=(math.radians(8), 0, 0), power=3.0, subdiv=1)
    make_round_solid('Helmet_BackClipInner', (0.036, 0.027, 0.034), C + Vector((0, RY + 0.003, -0.006)),
                     'dark', 'head', rot=(math.radians(8), 0, 0), power=3.0, subdiv=1)
    make_round_solid('Helmet_BackClipBlue', (0.018, 0.029, 0.018), C + Vector((0, RY + 0.004, -0.006)),
                     'blue', 'head', rot=(math.radians(8), 0, 0), power=2.8, subdiv=1)

    # 6.4 Aba frontal esculpida (brow hood) + Suporte NVG tático destacado na testa
    def uv_brow(u, v):
        ang = math.radians(-61.0 + u * 122.0)
        dip = -0.009 * math.cos(ang * 1.4)
        return C + Vector((math.sin(ang) * (RX * 0.99), -math.cos(ang) * (RY * 1.08), 0.024 + v * 0.024 + dip))

    make_molded_plate('Helmet_BrowRim', surf_helm, uv_brow, nu=23, nv=7,
                      offset=0.0015, thick=0.0082, crown=0.0035, corner_round=0.24,
                      mat_key='gunmetal', bone='head', subdiv=1, bevel=0.0022)

    nvg_p = C + Vector((0, -RY * 0.91, 0.065))
    make_round_solid('Helmet_NVG_Base', (0.064, 0.026, 0.058), nvg_p, 'gunmetal', 'head',
                     rot=(math.radians(-24), 0, 0), power=3.2, taper_z=0.88, subdiv=1)
    make_round_solid('Helmet_NVG_Recess', (0.040, 0.029, 0.034), nvg_p + Vector((0, -0.002, 0.000)), 'dark', 'head',
                     rot=(math.radians(-24), 0, 0), power=3.2, subdiv=1)
    make_round_solid('Helmet_NVG_Core', (0.020, 0.031, 0.020), nvg_p + Vector((0, -0.003, 0.000)), 'steel', 'head',
                     rot=(math.radians(-24), 0, 0), power=2.8, subdiv=1)

    # 6.5 Moldura de borracha escura + Viseira Curva Azul-Ciano envolvente (estilo ODST!)
    for is_visor in (False, True):
        bm_v = bmesh.new()
        nr, nc = 11, 29
        vg = []
        v_uv = {}
        span = 57.5 if is_visor else 60.5
        for ir in range(nr):
            v0 = ir / (nr - 1)
            row = []
            for ic in range(nc):
                u0 = ic / (nc - 1)
                ur, vr = round_uv_domain(u0, v0, corner_round=0.26)
                s = ur * 2.0 - 1.0
                ang = s * math.radians(span)
                nose_arch = 0.027 * math.exp(-(s * 3.5) ** 2)
                cheek_dip = -0.007 * math.exp(-((abs(s) - 0.52) / 0.28) ** 2)
                z_bot = (-0.040 if is_visor else -0.045) + nose_arch + cheek_dip + 0.013 * (s * s)
                z_top = (0.025 if is_visor else 0.030) - 0.005 * (s * s)
                pz = z_bot + (z_top - z_bot) * vr
                rx_m = RX * (0.935 if is_visor else 0.950)
                ry_m = RY * (0.968 if is_visor else 0.948)
                bulge = (0.0055 if is_visor else 0.001) * math.sin(vr * math.pi)
                bv = bm_v.verts.new(C + Vector((math.sin(ang) * (rx_m + bulge), -math.cos(ang) * (ry_m + bulge), pz)))
                row.append(bv)
                v_uv[bv] = (u0, v0)
            vg.append(row)
        for r in range(nr - 1):
            for c in range(nc - 1):
                bm_v.faces.new((vg[r][c], vg[r][c + 1], vg[r + 1][c + 1], vg[r + 1][c]))
        bmesh.ops.recalc_face_normals(bm_v, faces=bm_v.faces)
        if sum(f.normal.y for f in bm_v.faces) > 0:
            bmesh.ops.reverse_faces(bm_v, faces=bm_v.faces)
        uv_l = bm_v.loops.layers.uv.new('UVMap')
        for f in bm_v.faces:
            for lp in f.loops:
                lp[uv_l].uv = v_uv[lp.vert]
        vname = 'Helmet_Visor' if is_visor else 'Helmet_VisorGasket'
        me_v = bpy.data.meshes.new(vname)
        bm_v.to_mesh(me_v)
        bm_v.free()
        ob_v = bpy.data.objects.new(vname, me_v)
        scene.collection.objects.link(ob_v)
        ob_v.data.materials.append(MAT['visor' if is_visor else 'dark'])
        apply_mods(ob_v, ('SOLIDIFY', {'thickness': 0.005, 'offset': 1.0}), ('SUBSURF', {'levels': 1, 'render_levels': 1}))
        parent_to_rig(ob_v, single_bone='head')

    # 6.6 Bochechas azuis rentes sob a viseira + mandíbulas brancas volumosas MOLDADAS ao casco
    for s in (-1.0, 1.0):
        make_molded_plate(
            f'Helmet_CheekBlue_{s}', surf_helm,
            lambda u, v, sg=s: C + Vector(((0.036 + u * 0.058) * sg, -0.142 + u * 0.052, -0.050 + v * 0.025 + u * 0.014)),
            nu=11, nv=9, offset=0.001, thick=0.0048, crown=0.0022, corner_round=0.35,
            mat_key='blue', bone='head', subdiv=1, bevel=0.0018
        )
        make_molded_plate(
            f'Helmet_MandibleWhite_{s}', surf_helm,
            lambda u, v, sg=s: C + Vector(((0.048 + u * 0.056) * sg, -0.124 + u * 0.076, -0.100 + v * 0.050 + u * 0.010)),
            nu=12, nv=10, offset=0.0015, thick=0.0075, crown=0.0048, corner_round=0.36,
            mat_key='white', bone='head', subdiv=1, bevel=0.0025
        )

    # Focinho central arredondado + Queixeira azul moldada + 2 Respiradores cilíndricos integrados
    make_round_solid('Helmet_MuzzleWhite', (0.054, 0.045, 0.080), C + Vector((0, -0.125, -0.067)),
                     'white', 'head', rot=(math.radians(10), 0, 0), power=2.8, taper_z=0.80, subdiv=1)
    make_round_solid('Helmet_ChinBlue', (0.044, 0.036, 0.034), C + Vector((0, -0.129, -0.100)),
                     'blue', 'head', rot=(math.radians(14), 0, 0), power=2.8, subdiv=1)

    for s in (-1.0, 1.0):
        rp = C + Vector((0.051 * s, -0.113, -0.087))
        rrot = (math.radians(80), math.radians(-12 * s), math.radians(28 * s))
        ax_r = Euler(rrot, 'XYZ').to_matrix() @ Vector((0, 0, 1))
        make_cyl(f'Helmet_RespPod_{s}', 0.026, 0.032, rp, 'gunmetal', 'head', rot=rrot, r2=0.023, seg=28, bevel=0.004)
        make_cyl(f'Helmet_RespInner_{s}', 0.018, 0.008, rp + ax_r * 0.015, 'dark', 'head', rot=rrot, seg=24, bevel=0.002)
        make_cyl(f'Helmet_RespCore_{s}', 0.012, 0.010, rp + ax_r * 0.016, 'steel', 'head', rot=rrot, seg=20, bevel=0.002)

    # 6.7 Cápsulas auriculares arredondadas + Trilho/Antena (Direita -X) + Lanterna Ciano (Esquerda +X)
    for s in (-1.0, 1.0):
        ep = C + Vector(((RX - 0.001) * s, 0.006, -0.018))
        make_cyl(f'Helmet_EarDome_{s}', 0.039, 0.019, ep, 'white', 'head', rot=(0, math.pi / 2, 0), r2=0.034, seg=28, bevel=0.006)
        make_cyl(f'Helmet_EarRecess_{s}', 0.023, 0.022, ep + Vector((0.002 * s, 0, 0)), 'white_seam', 'head', rot=(0, math.pi / 2, 0), seg=24, bevel=0.003)

    # Trilho curvo moldado ao lado direito (-X) + rádio + antena
    make_molded_plate(
        'Helmet_RightRail', surf_helm,
        lambda u, v: C + Vector((-RX - 0.02, -0.056 + u * 0.094, 0.010 + v * 0.024)),
        nu=13, nv=7, offset=0.002, thick=0.007, crown=0.002, corner_round=0.25,
        mat_key='gunmetal', bone='head', subdiv=1, bevel=0.002
    )
    ant_base = C + Vector((-RX - 0.007, 0.038, 0.002))
    make_round_solid('Helmet_AntennaPod', (0.018, 0.026, 0.050), ant_base, 'gunmetal', 'head', power=2.8, subdiv=1)
    make_cyl('Helmet_AntennaWhip', 0.0038, 0.132, ant_base + Vector((0, 0.002, 0.088)), 'dark', 'head', r2=0.0020, seg=14, bevel=0.001)

    # Lanterna tática esquerda (+X) compacta e arredondada
    pod_p = C + Vector((RX + 0.009, -0.016, 0.048))
    make_cyl('Helmet_LeftLightBody', 0.016, 0.040, pod_p, 'gunmetal', 'head', rot=(math.pi / 2, 0, 0), seg=24, bevel=0.004)
    make_cyl('Helmet_LeftLightLens', 0.011, 0.006, pod_p + Vector((0, -0.019, 0)), 'cyan_glow', 'head', rot=(math.pi / 2, 0, 0), seg=20, bevel=0.001)


# ====================================================================================================
# 7. PEITORAL ABAULADO, GOLA, ARCOS ALTOS DE OMBRO, ABDÔMEN LARGO EM V, CINTO, BOLSAS E CODPIECE
# ====================================================================================================
def build_torso_armor(surf_body):
    # 7.1 Gola blindada curva (gorget) abraçando a base do pescoço
    def uv_collar(u, v):
        ang = math.radians(-165.0 + u * 330.0)
        dip = -0.018 * (max(0.0, math.cos(ang)) ** 1.6)
        return Vector((math.sin(ang) * 0.112, -0.025 - math.cos(ang) * 0.112, 1.488 + v * 0.056 + dip))

    make_molded_plate('Torso_Collar', surf_body, uv_collar, nu=28, nv=9,
                      offset=0.006, thick=0.015, crown=0.005, corner_round=0.12,
                      mat_key='white', bone=None, subdiv=1, bevel=0.004)
    for sx in (-0.050, -0.018, 0.018, 0.050):
        p_b, n_b, _ = surf_body.projetar((sx, -0.15, 1.502))
        make_round_solid(f'CollarPort_{sx:+.2f}', (0.010, 0.008, 0.010), p_b + n_b * 0.022, 'dark', 'spine_03', power=2.6, subdiv=0)

    # 7.2 Arcos Altos Esculpidos das Alças de Ombro (Shoulder Yokes em SubD subindo até z=1.564 ao lado da gola!)
    yoke_prof = [
        (-0.030, -0.014), (-0.032, 0.004), (-0.021, 0.017),
        (0.021, 0.017), (0.032, 0.004), (0.030, -0.014),
    ]
    for s in (-1.0, 1.0):
        arch_pts = [
            Vector((0.110 * s, -0.144, 1.448)),
            Vector((0.111 * s, -0.118, 1.502)),
            Vector((0.106 * s, -0.070, 1.552)),
            Vector((0.102 * s, -0.010, 1.564)),
            Vector((0.104 * s,  0.048, 1.552)),
            Vector((0.108 * s,  0.095, 1.512)),
            Vector((0.108 * s,  0.122, 1.456)),
        ]
        bm_y = bmesh.new()
        rings_y = []
        n_a = len(arch_pts)
        # Vetor radial a partir do centro do arco garante orientação 100% contínua e sem torção em ambos os lados!
        arc_center = Vector((0.106 * s, -0.012, 1.425))
        lat_v = Vector((1.0, 0.0, 0.0))
        for i, ap in enumerate(arch_pts):
            t_v = (arch_pts[min(n_a - 1, i + 1)] - arch_pts[max(0, i - 1)]).normalized()
            # Projeta o vetor radial (ap - arc_center) perpendicular à tangente t_v
            rad = ap - arc_center
            up_v = (rad - t_v * rad.dot(t_v)).normalized()
            ring = [bm_y.verts.new(ap + lat_v * px + up_v * pz) for px, pz in yoke_prof]
            rings_y.append(ring)
        for i in range(n_a - 1):
            r0, r1 = rings_y[i], rings_y[i + 1]
            m = len(yoke_prof)
            for k in range(m):
                bm_y.faces.new((r0[k], r0[(k + 1) % m], r1[(k + 1) % m], r1[k]))
        bm_y.faces.new(rings_y[0][::-1])
        bm_y.faces.new(rings_y[-1])
        bmesh.ops.recalc_face_normals(bm_y, faces=bm_y.faces)
        me_y = bpy.data.meshes.new(f'ShoulderYoke_{s}')
        bm_y.to_mesh(me_y)
        bm_y.free()
        ob_y = bpy.data.objects.new(f'ShoulderYoke_{s}', me_y)
        scene.collection.objects.link(ob_y)
        ob_y.data.materials.append(MAT['white'])
        apply_mods(ob_y, ('SUBSURF', {'levels': 2, 'render_levels': 2}))
        add_box_uv(ob_y, scale=2.2)
        parent_to_rig(ob_y, single_bone='spine_03')

        # Sulco escuro interno no topo do arco da alça + Fivela frontal inclinada (idêntico à vista FRONT!)
        make_round_solid(f'ShoulderYokeSlot_{s}', (0.026, 0.056, 0.016), (0.104 * s, -0.045, 1.560),
                         'gunmetal', 'spine_03', rot=(math.radians(-18), 0, 0), power=2.8, subdiv=1)
        rot_cl = (math.radians(-32), 0, math.radians(-6 * s))
        cl_loc = Vector((0.112 * s, -0.132, 1.482))
        make_round_solid(f'ShoulderBuckle_{s}', (0.068, 0.030, 0.048), cl_loc,
                         'gunmetal', 'spine_03', rot=rot_cl, power=3.0, subdiv=1)
        make_round_solid(f'ShoulderBuckleBar_{s}', (0.050, 0.034, 0.014), cl_loc + Vector((0, -0.003, 0)),
                         'steel', 'spine_03', rot=rot_cl, power=2.8, subdiv=1)

    # 7.3 Placa Peitoral Principal VOLUMOSA e ABAULADA envolvendo o tórax!
    def uv_chest(u, v):
        s = u * 2.0 - 1.0  # -1..1
        ang = s * math.radians(76.0)
        bot_arch = 0.026 * math.exp(-(s * 2.5) ** 2)
        top_scoop = -0.018 * math.exp(-(s * 3.0) ** 2)
        z_low = 1.262 + bot_arch + 0.022 * (s * s)
        z_high = 1.472 + top_scoop - 0.032 * (abs(s) ** 2.2)
        pz = z_low + (z_high - z_low) * v
        return Vector((math.sin(ang) * 0.228, -0.022 - math.cos(ang) * 0.188, pz))

    chest_obj = make_molded_plate(
        'Chest_MainCuirass', surf_body, uv_chest, nu=27, nv=17,
        offset=0.008, thick=0.018, crown=0.018, corner_round=0.30,
        mat_key='white', bone=None, subdiv=1, bevel=0.005, smooth_iters=4
    )
    surf_chest = SuperficieCorpo(chest_obj)

    # Decalque HRYZ projetado diretamente sobre a superfície curva externa do peitoral!
    bm_d = bmesh.new()
    nr_d, nc_d = 5, 13
    dg = []
    duv = {}
    for ir in range(nr_d):
        vr = ir / (nr_d - 1)
        vz = 1.344 + vr * 0.086
        row = []
        for ic in range(nc_d):
            uc = ic / (nc_d - 1)
            px = (uc * 2.0 - 1.0) * 0.104
            ps, ns, _ = surf_chest.projetar((px, -0.24, vz))
            bv = bm_d.verts.new(ps + ns * 0.0022)
            row.append(bv)
            duv[bv] = (uc, vr)
        dg.append(row)
    for r in range(nr_d - 1):
        for c in range(nc_d - 1):
            bm_d.faces.new((dg[r][c], dg[r][c + 1], dg[r + 1][c + 1], dg[r + 1][c]))
    bmesh.ops.recalc_face_normals(bm_d, faces=bm_d.faces)
    if sum(f.normal.y for f in bm_d.faces) > 0:
        bmesh.ops.reverse_faces(bm_d, faces=bm_d.faces)
    uv_l = bm_d.loops.layers.uv.new('UVMap')
    for f in bm_d.faces:
        for lp in f.loops:
            lp[uv_l].uv = duv[lp.vert]
    me_dec = bpy.data.meshes.new('Chest_HRYZ_Decal')
    bm_d.to_mesh(me_dec)
    bm_d.free()
    dec_chest = bpy.data.objects.new('Chest_HRYZ_Decal', me_dec)
    scene.collection.objects.link(dec_chest)
    dec_chest.data.materials.append(MAT['decal_chest'])
    for p in dec_chest.data.polygons:
        p.use_smooth = True
    dec_chest.visible_shadow = False
    dec_chest.visible_diffuse = False
    dec_chest.visible_glossy = False
    parent_to_rig(dec_chest, single_bone='spine_03')

    # Faixas diagonais azuis MOLDADAS RENTES ao peitoral + Costelas inferiores curvas com ventilação!
    for s in (-1.0, 1.0):
        make_molded_plate(
            f'Chest_BlueStripe_{s}', surf_chest,
            lambda u, v, sg=s: Vector(((0.088 + u * 0.086) * sg, -0.24 + u * 0.07, 1.318 + u * 0.068 + (v - 0.5) * 0.022)),
            nu=13, nv=7, offset=0.001, thick=0.0045, crown=0.002, corner_round=0.35,
            mat_key='blue', bone=None, subdiv=1, bevel=0.0015
        )
        # Costelas inferiores blindadas abraçando organicamente a lateral do tronco (FRONT & SIDE!)
        flank = make_molded_plate(
            f'Chest_RibFlank_{s}', surf_body,
            lambda u, v, sg=s: Vector((
                math.sin(math.radians((24.0 + u * 68.0) * sg)) * 0.215,
                -0.022 - math.cos(math.radians(24.0 + u * 68.0)) * 0.180,
                1.192 + v * 0.076 + u * 0.055
            )),
            nu=14, nv=10, offset=0.007, thick=0.015, crown=0.009, corner_round=0.35,
            mat_key='white', bone=None, subdiv=1, bevel=0.004
        )
        surf_fl = SuperficieCorpo(flank)
        make_molded_plate(
            f'Chest_RibVent_{s}', surf_fl,
            lambda u, v, sg=s: Vector(((0.132 + u * 0.024) * sg, -0.155 + u * 0.025, 1.224 + v * 0.024 + u * 0.014)),
            nu=8, nv=7, offset=0.0005, thick=0.003, crown=0.001, corner_round=0.35,
            mat_key='dark', bone=None, subdiv=1, bevel=0.001
        )
        # Placas laterais escuras de proteção oblíqua (preenchem a silhueta atlética do tronco como na referência!)
        make_molded_plate(
            f'Abs_ObliqueGuard_{s}', surf_body,
            lambda u, v, sg=s: Vector((
                math.sin(math.radians((38.0 + u * 50.0) * sg)) * 0.195,
                -0.022 - math.cos(math.radians(38.0 + u * 50.0)) * 0.165,
                1.055 + v * 0.135 + u * 0.025
            )),
            nu=11, nv=10, offset=0.003, thick=0.010, crown=0.006, corner_round=0.34,
            mat_key='gunmetal', bone=None, subdiv=1, bevel=0.003
        )

    # 7.4 Placa Azul Curva do Esterno + 3 Placas Abdominais Largas e Abauladas em V!
    make_molded_plate(
        'Abs_BlueSternum', surf_body,
        lambda u, v: Vector(((u * 2.0 - 1.0) * 0.062, -0.20, 1.222 + v * 0.038)),
        nu=13, nv=9, offset=0.007, thick=0.013, crown=0.006, corner_round=0.36,
        mat_key='blue', bone=None, subdiv=1, bevel=0.003
    )

    for idx, (z0, z1, hw_bot, hw_top) in enumerate((
        (1.162, 1.218, 0.112, 0.130),
        (1.102, 1.158, 0.096, 0.112),
        (1.042, 1.098, 0.082, 0.096),
    )):
        make_molded_plate(
            f'Abs_Plate_{idx}', surf_body,
            lambda u, v, zb=z0, zt=z1, wb=hw_bot, wt=hw_top: Vector((
                (u * 2.0 - 1.0) * (wb + (wt - wb) * v),
                -0.20,
                zb + (zt - zb) * v - 0.009 * (1.0 - abs(u * 2.0 - 1.0))
            )),
            nu=17, nv=9, offset=0.006, thick=0.014, crown=0.0085, corner_round=0.32,
            mat_key='white', bone=None, subdiv=1, bevel=0.0035, center_ridge=0.003
        )

    # 7.5 Cinto Tático Moldado à Cintura + Fivela Esculpida + 5 Bolsas Estufadas e Macias (superelipsoides!)
    belt_pts = [
        Vector((math.sin(a) * 0.18, -0.022 - math.cos(a) * 0.15, 1.002))
        for a in (math.tau * k / 32 for k in range(32))
    ]
    make_molded_strap('Belt_Webbing', surf_body, belt_pts, width=0.052, thick=0.011, mat_key='brown', closed=True)

    for sx in (-0.058, 0.058):
        pk, nk, _ = surf_body.projetar((sx, -0.17, 1.002))
        make_round_solid(f'BeltKeeper_{sx:+.2f}', (0.015, 0.020, 0.058), pk + nk * 0.009, 'white_seam', 'pelvis', power=2.8, subdiv=1)

    pb_c, nb_c, _ = surf_body.projetar((0.0, -0.18, 1.002))
    make_round_solid('Belt_Buckle', (0.072, 0.022, 0.054), pb_c + nb_c * 0.011, 'steel', 'pelvis', power=3.0, subdiv=1)
    make_round_solid('Belt_BuckleCore', (0.030, 0.026, 0.034), pb_c + nb_c * 0.013, 'gunmetal', 'pelvis', power=2.8, subdiv=1)

    def make_soft_pouch(name, size, target_pt, rot, bone='pelvis', twin=False):
        ps, ns, _ = surf_body.projetar(target_pt)
        loc = ps + ns * (size[1] * 0.48 + 0.006)
        # Corpo macio estufado (power=2.7 -> cantos bem orgânicos de lona recheada!)
        make_round_solid(name, size, loc, 'brown', bone, rot=rot, power=2.7, taper_z=0.94, subdiv=1)
        e = Euler(rot, 'XYZ').to_matrix()
        flap_s = (size[0] * 1.05, size[1] * 1.10, size[2] * 0.36)
        flap_p = loc + e @ Vector((0, 0, size[2] * 0.32))
        make_round_solid(name + '_Flap', flap_s, flap_p, 'brown', bone, rot=rot, power=2.5, taper_z=0.90, subdiv=1)
        out_y = -1.0 if target_pt[1] < -0.02 else 1.0
        offs = (-size[0] * 0.24, size[0] * 0.24) if twin else (0.0,)
        for k, ox in enumerate(offs):
            sp = loc + e @ Vector((ox, out_y * size[1] * 0.48, 0.002))
            make_round_solid(f'{name}_Strap_{k}', (0.015, 0.009, size[2] * 0.72), sp, 'brown_dark', bone, rot=rot, power=2.8, subdiv=1)
            cp = loc + e @ Vector((ox, out_y * size[1] * 0.52, -size[2] * 0.06))
            make_round_solid(f'{name}_Snap_{k}', (0.018, 0.011, 0.016), cp, 'steel', bone, rot=rot, power=2.6, subdiv=1)

    for s in (-1.0, 1.0):
        make_soft_pouch(f'BeltPouch_Front_{s}', (0.062, 0.052, 0.102), (0.122 * s, -0.145, 0.998), (0, 0, math.radians(-26 * s)))
        make_soft_pouch(f'BeltPouch_Side_{s}', (0.054, 0.058, 0.098), (0.165 * s, 0.015, 1.000), (0, 0, math.radians(-85 * s)))

    make_soft_pouch('BeltPouch_BackWide', (0.184, 0.066, 0.108), (0.0, 0.135, 1.000), (0, 0, 0), twin=True)

    # 7.6 Codpiece anatômico abaulado + Placa Sacro-Pélvica Traseira + Tiras da Virilha moldadas
    make_molded_plate(
        'Pelvis_Codpiece', surf_body,
        lambda u, v: Vector(((u * 2.0 - 1.0) * (0.036 + 0.044 * v), -0.18, 0.852 + v * 0.122)),
        nu=15, nv=13, offset=0.006, thick=0.016, crown=0.015, corner_round=0.38,
        mat_key='white', bone='pelvis', subdiv=1, bevel=0.004, center_ridge=0.003
    )

    make_molded_plate(
        'Pelvis_BackShield', surf_body,
        lambda u, v: Vector(((u * 2.0 - 1.0) * (0.072 + 0.052 * v), 0.15, 0.878 + v * 0.098)),
        nu=15, nv=11, offset=0.006, thick=0.014, crown=0.009, corner_round=0.34,
        mat_key='white', bone='pelvis', subdiv=1, bevel=0.004
    )

    for s in (-1.0, 1.0):
        make_molded_strap(f'PelvisGroinStrap_{s}', surf_body, [
            (0.102 * s, -0.14, 0.978),
            (0.082 * s, -0.14, 0.915),
            (0.064 * s, -0.10, 0.858),
        ], width=0.022, thick=0.006, mat_key='brown')


# ====================================================================================================
# 8. MOCHILA PROPULSORA AERODINÂMICA E ARREDONDADA (SUBD + BOCAIS CIANO + MANGUEIRAS)
# ====================================================================================================
def build_backpack(surf_body):
    # Encostada perfeitamente nas costas anatômicas (y_back ~ +0.092 em z=1.36)
    C = Vector((0.0, 0.146, 1.362))

    # 8.1 Chassi escuro arredondado acoplado às costas
    make_round_solid('Back_Chassis', (0.268, 0.084, 0.325), C + Vector((0, -0.026, -0.010)),
                     'gunmetal', 'spine_03', power=3.0, taper_z=0.92, subdiv=1)

    # 8.2 Núcleo central branco chanfrado/abaulado com cantos orgânicos SubD!
    core = make_round_solid('Back_CoreWhite', (0.188, 0.098, 0.320), C + Vector((0, 0.022, 0.002)),
                            'white', 'spine_03', power=3.1, taper_z=0.88, bend_y=-0.010, subdiv=1)
    surf_core = SuperficieCorpo(core)

    # Decalque HRYZ projetado limpo na face traseira curva do núcleo
    bm = bmesh.new()
    y_d = C.y + 0.0735
    vs = [
        bm.verts.new(Vector((0.068, y_d, 1.382))),
        bm.verts.new(Vector((-0.068, y_d, 1.382))),
        bm.verts.new(Vector((-0.068, y_d, 1.434))),
        bm.verts.new(Vector((0.068, y_d, 1.434))),
    ]
    f = bm.faces.new(vs)
    uv_l = bm.loops.layers.uv.new('UVMap')
    for lp, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv_l].uv = uv
    me_bd = bpy.data.meshes.new('Back_HRYZ_Decal')
    bm.to_mesh(me_bd)
    bm.free()
    dec_back = bpy.data.objects.new('Back_HRYZ_Decal', me_bd)
    scene.collection.objects.link(dec_back)
    dec_back.data.materials.append(MAT['decal_back'])
    dec_back.visible_shadow = False
    dec_back.visible_diffuse = False
    dec_back.visible_glossy = False
    parent_to_rig(dec_back, single_bone='spine_03')

    make_round_solid('Back_TopSlot', (0.054, 0.014, 0.015), (0.0, C.y + 0.067, 1.478), 'dark', 'spine_03', power=3.0, subdiv=1)
    make_round_solid('Back_SmallHatch', (0.018, 0.014, 0.044), (0.034, C.y + 0.069, 1.345), 'gunmetal', 'spine_03', power=2.8, subdiv=1)

    # Grade central luminosa CIANO ELÉTRICO
    make_round_solid('Back_CenterVentFrame', (0.082, 0.022, 0.076), (0.0, C.y + 0.062, 1.252), 'dark', 'spine_03', power=3.0, subdiv=1)
    make_round_solid('Back_CenterVentGlow', (0.064, 0.016, 0.058), (0.0, C.y + 0.068, 1.252), 'cyan_glow', 'spine_03', power=3.2, subdiv=0)
    for k in range(3):
        make_round_solid(f'Back_CenterLouver_{k}', (0.066, 0.008, 0.0045), (0.0, C.y + 0.075, 1.234 + k * 0.018),
                         'gunmetal', 'spine_03', power=2.8, subdiv=0)

    # 8.3 Dois Pods Laterais Aerodinâmicos Arredondados em V + Grades Verticais Ciano + Bocais Propulsores!
    for s in (-1.0, 1.0):
        px = 0.124 * s
        pod_rot = (math.radians(-4), math.radians(-6 * s), 0)
        make_round_solid(f'Back_SidePod_{s}', (0.084, 0.114, 0.305), (px, C.y + 0.016, 1.392),
                         'white', 'spine_03', rot=pod_rot, power=3.6, taper_z=0.95, subdiv=1)
        make_round_solid(f'Back_PodTopBlue_{s}', (0.044, 0.050, 0.016), (px + 0.008 * s, C.y + 0.012, 1.540),
                         'blue', 'spine_03', rot=pod_rot, power=2.8, subdiv=1)

        vp = Vector((px + 0.004 * s, C.y + 0.066, 1.448))
        make_round_solid(f'Back_PodVentFrame_{s}', (0.052, 0.020, 0.104), vp, 'dark', 'spine_03', rot=pod_rot, power=3.0, subdiv=1)
        make_round_solid(f'Back_PodVentGlow_{s}', (0.036, 0.014, 0.086), vp + Vector((0, 0.006, 0)), 'cyan_glow', 'spine_03', rot=pod_rot, power=3.2, subdiv=0)
        for k in range(4):
            make_round_solid(f'Back_PodLouver_{s}_{k}', (0.038, 0.007, 0.0042), vp + Vector((0, 0.012, -0.027 + k * 0.018)),
                             'gunmetal', 'spine_03', rot=pod_rot, power=2.8, subdiv=0)

        make_round_solid(f'Back_PodLowerModule_{s}', (0.034, 0.020, 0.064), (px + 0.001 * s, C.y + 0.064, 1.336),
                         'gunmetal', 'spine_03', rot=pod_rot, power=2.8, subdiv=1)
        make_round_solid(f'Back_PodSideBlue_{s}', (0.014, 0.024, 0.042), (px + 0.040 * s, C.y + 0.014, 1.326),
                         'blue', 'spine_03', rot=pod_rot, power=2.8, subdiv=1)

        # Carenagem arredondada + Bocal circular inclinado com núcleo CIANO ELÉTRICO
        np_p = Vector((0.104 * s, C.y + 0.056, 1.212))
        nrot = (math.radians(58), math.radians(-22 * s), 0)
        axis_out = Euler(nrot, 'XYZ').to_matrix() @ Vector((0, 0, -1))
        make_cyl(f'Back_ThrusterShroud_{s}', 0.048, 0.072, np_p, 'gunmetal', 'spine_03', rot=nrot, r2=0.038, seg=28, bevel=0.006)
        make_cyl(f'Back_ThrusterRim_{s}', 0.040, 0.016, np_p + axis_out * 0.033, 'steel', 'spine_03', rot=nrot, seg=28, bevel=0.003)
        make_cyl(f'Back_ThrusterPlasma_{s}', 0.029, 0.012, np_p + axis_out * 0.037, 'cyan_glow', 'spine_03', rot=nrot, seg=24, bevel=0.001)

        # Duas mangueiras curvas entrando na lombar acima da bolsa traseira
        make_tube(f'Back_Hose_{s}', [
            (0.064 * s, C.y - 0.008, 1.185),
            (0.050 * s, 0.115, 1.112),
            (0.040 * s, 0.108, 1.040),
        ], 0.013, 'ribbed', 'spine_02', res=10)


# ====================================================================================================
# 9. ARMADURA ORGÂNICA DOS BRAÇOS (OMBREIRAS ABAULADAS, BÍCEPS, COTOVELEIRAS EM CONCHA E MANOPLAS)
# ====================================================================================================
def build_arms_armor(surf_body):
    for side, sgn in (('l', 1.0), ('r', -1.0)):
        u0, u1 = BONES_W[f'upperarm_{side}']
        l0, l1 = BONES_W[f'lowerarm_{side}']
        ub = f'upperarm_{side}'
        lb = f'lowerarm_{side}'

        d_u = (u1 - u0).normalized()
        fwd_u = Vector((0, -1, 0))
        out_u = (fwd_u.cross(d_u) * sgn).normalized()
        if out_u.x * sgn < 0:
            out_u = -out_u
        fwd_ortho = (d_u.cross(out_u) * sgn).normalized()
        if fwd_ortho.y > 0:
            fwd_ortho = -fwd_ortho

        # 9.1 Ombreira em Cúpula Esculpida (abaulada nas duas direções + ponta inferior em escudo!)
        def uv_pauldron(u, v, p0=u0, du=d_u, ou=out_u, fo=fwd_ortho, sg=sgn):
            # u: 0..1 ao redor do deltoide (garante texto HRYZ não-espelhado em ambos os lados!)
            ang = math.radians(-78.0 + u * 156.0) * (-sg)
            # v: 0 (borda inferior em ponta de escudo) -> 1 (topo curvado sobre a junta do ombro)
            shield_tip = -0.025 * math.cos((u - 0.5) * math.pi)
            t_along = (0.44 + shield_tip) * (1.0 - v) + (-0.18) * v
            c = p0 + du * (t_along * (u1 - u0).length)
            dir_rad = ou * math.cos(ang) + fo * math.sin(ang)
            return c + dir_rad * 0.12

        make_molded_plate(
            f'Pauldron_{side}', surf_body, uv_pauldron, nu=23, nv=17,
            offset=0.011, thick=0.014, crown=0.016, corner_round=0.32,
            mat_key='pauldron_hryz', bone=ub, subdiv=1, bevel=0.0045, preserve_uv=True
        )

        # Camada inferior escura estrutural sob a ombreira
        make_molded_plate(
            f'PauldronUnder_{side}', surf_body,
            lambda u, v, p0=u0, du=d_u, ou=out_u, fo=fwd_ortho, sg=sgn: (
                p0 + du * ((0.54 - 0.16 * v) * (u1 - u0).length)
                + (ou * math.cos(math.radians(-72.0 + u * 144.0) * (-sg)) + fo * math.sin(math.radians(-72.0 + u * 144.0) * (-sg))) * 0.11
            ),
            nu=17, nv=9, offset=0.005, thick=0.010, crown=0.006, corner_round=0.28,
            mat_key='gunmetal', bone=ub, subdiv=1, bevel=0.003
        )

        # 9.2 Placa curva do Bíceps + Detalhe Azul + Correia Marrom moldada ao bíceps musculoso
        bicep_pl = make_molded_plate(
            f'BicepPlate_{side}', surf_body,
            lambda u, v, p0=u0, du=d_u, ou=out_u, fo=fwd_ortho, sg=sgn: (
                p0 + du * ((0.76 - 0.22 * v) * (u1 - u0).length)
                + (ou * math.cos(math.radians(-76.0 + u * 152.0) * (-sg)) + fo * math.sin(math.radians(-76.0 + u * 152.0) * (-sg))) * 0.10
            ),
            nu=17, nv=11, offset=0.004, thick=0.011, crown=0.007, corner_round=0.30,
            mat_key='white', bone=ub, subdiv=1, bevel=0.0035
        )
        surf_bi = SuperficieCorpo(bicep_pl)
        make_molded_plate(
            f'BicepBlue_{side}', surf_bi,
            lambda u, v, p0=u0, du=d_u, ou=out_u, fo=fwd_ortho: (
                p0 + du * ((0.73 - 0.15 * v) * (u1 - u0).length) + (ou * 0.55 + fo * 0.85) * 0.11 + ou * ((u - 0.5) * 0.03)
            ),
            nu=9, nv=9, offset=0.0005, thick=0.004, crown=0.002, corner_round=0.35,
            mat_key='blue', bone=ub, subdiv=1, bevel=0.0015
        )

        # Correia marrom abraçando o bíceps interno/traseiro
        b_c = u0.lerp(u1, 0.65)
        strap_bi = [
            b_c + (out_u * math.cos(a) + fwd_ortho * math.sin(a)) * 0.095
            for a in (math.tau * k / 24 for k in range(24))
        ]
        make_molded_strap(f'BicepStrap_{side}', surf_body, strap_bi, width=0.026, thick=0.0055, mat_key='brown', closed=True, bone=ub)

        # 9.3 Cotoveleira em Concha Arredondada (turtle-shell cup, zero caixa retangular!)
        make_molded_plate(
            f'ElbowCup_{side}', surf_body,
            lambda u, v, ec=u1, ou=out_u, fo=fwd_ortho, du=d_u: (
                ec - fo * 0.085 + ou * ((u - 0.5) * 0.068 + 0.012) + du * ((0.5 - v) * 0.088)
            ),
            nu=13, nv=13, offset=0.004, thick=0.012, crown=0.012, corner_round=0.42,
            mat_key='white', bone=lb, subdiv=1, bevel=0.004
        )

        # 9.4 Braçadeira / Manopla de Antebraço Abaulada (grossa perto do cotovelo, afinando até o punho!)
        d_l = (l1 - l0).normalized()
        out_l = (Vector((0, -1, 0)).cross(d_l) * sgn).normalized()
        if out_l.x * sgn < 0:
            out_l = -out_l
        fwd_l = (d_l.cross(out_l) * sgn).normalized()
        if fwd_l.y > 0:
            fwd_l = -fwd_l

        vambrace = make_molded_plate(
            f'ForearmGauntlet_{side}', surf_body,
            lambda u, v, p0=l0, dl=d_l, ol=out_l, fl=fwd_l, sg=sgn: (
                p0 + dl * ((0.88 - 0.74 * v) * (l1 - l0).length)
                + (ol * math.cos(math.radians(-118.0 + u * 236.0) * (-sg)) + fl * math.sin(math.radians(-118.0 + u * 236.0) * (-sg))) * 0.095
            ),
            nu=23, nv=15, offset=0.004, thick=0.012, crown=0.009, corner_round=0.22,
            mat_key='white', bone=lb, subdiv=1, bevel=0.004
        )
        surf_vam = SuperficieCorpo(vambrace)

        # Colarinho arredondado completo e liso no pulso (cilindro SubD alinhado ao antebraço)
        cuff_c = l0.lerp(l1, 0.89)
        make_cyl(f'WristCuffRing_{side}', 0.056, 0.030, cuff_c, 'white', lb,
                 rot=d_l.to_track_quat('Z', 'Y').to_euler(), r2=0.052, seg=32, bevel=0.007)
        make_cyl(f'WristCuffInner_{side}', 0.047, 0.036, cuff_c + d_l * 0.004, 'dark', lb,
                 rot=d_l.to_track_quat('Z', 'Y').to_euler(), seg=28, bevel=0.002)

        # Painel azul moldado na face externa da manopla + Barra luminosa Ciano embutida!
        make_molded_plate(
            f'ForearmBluePanel_{side}', surf_vam,
            lambda u, v, p0=l0, dl=d_l, ol=out_l, fl=fwd_l: (
                p0 + dl * ((0.76 - 0.52 * v) * (l1 - l0).length) + ol * 0.095 + fl * ((u - 0.5) * 0.040)
            ),
            nu=11, nv=13, offset=0.0005, thick=0.0045, crown=0.0025, corner_round=0.32,
            mat_key='blue', bone=lb, subdiv=1, bevel=0.0018
        )
        make_molded_plate(
            f'ForearmCyanBar_{side}', surf_vam,
            lambda u, v, p0=l0, dl=d_l, ol=out_l, fl=fwd_l: (
                p0 + dl * ((0.69 - 0.26 * v) * (l1 - l0).length) + ol * 0.100 + fl * ((u - 0.5) * 0.015)
            ),
            nu=7, nv=9, offset=0.0042, thick=0.0035, crown=0.0015, corner_round=0.35,
            mat_key='cyan_glow', bone=lb, subdiv=1, bevel=0.001
        )


# ====================================================================================================
# 10. PERNAS VOLUMOSAS ESCULPIDAS (COXAS, BOLSAS MACIAS, JOELHEIRAS EM CÚPULA, CANELAS/PANTURRILHAS E BOTAS)
# ====================================================================================================
def build_legs_armor(surf_body):
    for side, sgn in (('l', 1.0), ('r', -1.0)):
        t0, t1 = BONES_W[f'thigh_{side}']
        c0, c1 = BONES_W[f'calf_{side}']
        f0, f1 = BONES_W[f'foot_{side}']
        b0, b1 = BONES_W[f'ball_{side}']
        tb = f'thigh_{side}'
        cb = f'calf_{side}'
        fb = f'foot_{side}'

        d_t = (t1 - t0).normalized()
        out_t = Vector((sgn, 0, 0))
        fwd_t = Vector((0, -1, 0))

        # 10.1 Armadura de Coxa Volumosa e Abaulada (asa alta no quadril externo, corte diagonal na virilha!)
        def uv_thigh(u, v, p0=t0, p1=t1, sg=sgn):
            # u canônico do lado esquerdo; lado direito espelha u (mantém o mesmo sentido de enrolamento -> malha válida)
            uu = u if sg > 0 else 1.0 - u
            ang = math.radians(-26.0 + uu * 164.0) * sg
            # Asa superior sobe até o quadril no lado externo (u ~ 0.58)
            hip_wing = 0.17 * math.exp(-((uu - 0.58) * 2.3) ** 2)
            t_top = max(0.035, 0.20 - hip_wing)
            t_bot = 0.78 - 0.04 * abs(uu - 0.30)
            t_along = t_bot * (1.0 - v) + t_top * v
            c = p0.lerp(p1, t_along)
            return c + Vector((math.sin(ang) * 0.14, -math.cos(ang) * 0.14, 0.0))

        thigh_pl = make_molded_plate(
            f'ThighCarapace_{side}', surf_body, uv_thigh, nu=23, nv=17,
            offset=0.005, thick=0.014, crown=0.014, corner_round=0.30,
            mat_key='white', bone=None, subdiv=1, bevel=0.0045
        )
        surf_th = SuperficieCorpo(thigh_pl)

        # Friso azul moldado ao longo da borda interna-superior da coxa (FRONT view!)
        make_molded_plate(
            f'ThighBlueBorder_{side}', surf_th,
            lambda u, v, p0=t0, p1=t1, sg=sgn: (
                p0.lerp(p1, 0.48 - 0.30 * v) + Vector((math.sin(math.radians((-28.0 + u * 15.0) * sg)) * 0.14, -0.14, 0.0))
            ),
            nu=7, nv=13, offset=0.0005, thick=0.0045, crown=0.002, corner_round=0.30,
            mat_key='blue', bone=None, subdiv=1, bevel=0.0015
        )

        # Duas correias marrons abraçando os músculos posteriores/internos da coxa (BACK & FRONT views!)
        for k, tz in enumerate((0.36, 0.56)):
            tc_k = t0.lerp(t1, tz)
            ring_t = [
                tc_k + Vector((math.sin(a) * 0.12, -math.cos(a) * 0.12, 0.0))
                for a in (math.tau * j / 28 for j in range(28))
            ]
            make_molded_strap(f'ThighStrap_{side}_{k}', surf_body, ring_t, width=0.032, thick=0.0055, mat_key='brown', closed=True)

        # Coldre direito (-X com correia frontal e fivela) e Bolsa esquerda (+X) — macios e arredondados!
        hp_s, hn_s, _ = surf_th.projetar(t0.lerp(t1, 0.44) + Vector((0.16 * sgn, 0.005, 0.0)))
        pouch_loc = hp_s + Vector((0.024 * sgn, 0.0, 0.0))
        p_rot = (0, math.radians(4 * sgn), 0)
        make_round_solid(f'ThighPouch_{side}', (0.048, 0.086, 0.156), pouch_loc, 'brown', tb, rot=p_rot, power=2.6, taper_z=0.94, subdiv=1)
        make_round_solid(f'ThighPouchFlap_{side}', (0.053, 0.092, 0.048), pouch_loc + Vector((0.002 * sgn, 0, 0.054)),
                         'brown', tb, rot=p_rot, power=2.5, subdiv=1)
        if sgn < 0:
            # Correia frontal moldada atravessando toda a frente da placa da coxa direita + fivela metálica!
            st_pts = [
                t0.lerp(t1, 0.45) + Vector((math.sin(math.radians(a)) * 0.16, -math.cos(math.radians(a)) * 0.16, 0.0))
                for a in range(22, -104, -9)
            ]
            make_molded_strap('ThighHolsterFrontStrap_R', surf_th, st_pts, width=0.026, thick=0.0085, mat_key='brown_dark', bone=tb)
            bk_p, bk_n, _ = surf_th.projetar(t0.lerp(t1, 0.45) + Vector((-0.028, -0.17, 0.0)))
            make_round_solid('ThighHolsterBuckle_R', (0.036, 0.018, 0.034), bk_p + bk_n * 0.009,
                             'steel', tb, rot=(0, 0, math.radians(-12)), power=2.8, subdiv=1)

        # 10.2 Joelheira em Cúpula Esculpida (turtle-shell arredondada + carcaça escura + chevron azul!)
        make_molded_plate(
            f'KneeHousing_{side}', surf_body,
            lambda u, v, c=c0: c + Vector(((u - 0.5) * 0.124, -0.09, (v - 0.5) * 0.132 + 0.010)),
            nu=13, nv=13, offset=0.004, thick=0.011, crown=0.008, corner_round=0.38,
            mat_key='gunmetal', bone=cb, subdiv=1, bevel=0.0035
        )
        knee_cup = make_molded_plate(
            f'KneeShield_{side}', surf_body,
            lambda u, v, c=c0: c + Vector(((u - 0.5) * 0.112, -0.10, (v - 0.5) * 0.116 + 0.014)),
            nu=15, nv=15, offset=0.014, thick=0.015, crown=0.019, corner_round=0.42,
            mat_key='white', bone=cb, subdiv=1, bevel=0.0045
        )
        surf_kn = SuperficieCorpo(knee_cup)
        make_molded_plate(
            f'KneeBlueChevron_{side}', surf_kn,
            lambda u, v, c=c0: c + Vector(((u - 0.5) * 0.060, -0.15, -0.030 + v * 0.028 - 0.010 * abs(u - 0.5))),
            nu=9, nv=7, offset=0.0008, thick=0.005, crown=0.002, corner_round=0.36,
            mat_key='blue', bone=cb, subdiv=1, bevel=0.0018
        )

        # 10.3 Caneleira Curva em S + Concha Volumosa da Panturrilha (silhueta orgânica idêntica à folha!)
        def uv_shin(u, v, p0=c0, p1=c1, sg=sgn):
            ang = math.radians(-72.0 + u * 150.0) * sg
            fn = max(0.0, math.cos(ang))
            t_top = 0.11 + 0.08 * (fn ** 2)
            t_bot = 0.88 - 0.05 * (1.0 - fn)
            t_along = t_bot * (1.0 - v) + t_top * v
            c = p0.lerp(p1, t_along)
            return c + Vector((math.sin(ang) * 0.11, -math.cos(ang) * 0.12, 0.0))

        shin_pl = make_molded_plate(
            f'ShinGreave_{side}', surf_body, uv_shin, nu=21, nv=17,
            offset=0.005, thick=0.014, crown=0.012, corner_round=0.26,
            mat_key='white', bone=cb, subdiv=1, bevel=0.0045, center_ridge=0.007
        )
        surf_sh = SuperficieCorpo(shin_pl)

        # Dois detalhes azuis moldados rentes à superfície frontal da caneleira (topo e tornozelo)
        for btag, tc_z in (('Top', 0.25), ('Bot', 0.81)):
            make_molded_plate(
                f'ShinBlue{btag}_{side}', surf_sh,
                lambda u, v, p0=c0, p1=c1, tz=tc_z: p0.lerp(p1, tz + (0.5 - v) * 0.055) + Vector(((u - 0.5) * 0.032, -0.12, 0.0)),
                nu=9, nv=7, offset=0.0005, thick=0.004, crown=0.002, corner_round=0.35,
                mat_key='blue', bone=cb, subdiv=1, bevel=0.0015
            )

        # Concha branca curva e abaulada da Panturrilha superior (sobrepõe a lateral sem fresta!)
        def uv_calf_shell(u, v, p0=c0, p1=c1, sg=sgn):
            ang = math.radians(72.0 + u * 216.0) * sg
            bn = max(0.0, -math.cos(ang))
            t_top = 0.14 + 0.06 * bn
            t_bot = 0.38 + 0.18 * bn
            t_along = t_bot * (1.0 - v) + t_top * v
            c = p0.lerp(p1, t_along)
            return c + Vector((math.sin(ang) * 0.11, -math.cos(ang) * 0.12, 0.0))

        make_molded_plate(
            f'CalfShell_{side}', surf_body, uv_calf_shell, nu=19, nv=13,
            offset=0.006, thick=0.013, crown=0.015, corner_round=0.30,
            mat_key='white', bone=cb, subdiv=1, bevel=0.0045
        )

        # Cano inferior escuro de proteção do tendão de Aquiles
        make_molded_plate(
            f'CalfAchillesGuard_{side}', surf_body,
            lambda u, v, p0=c0, p1=c1, sg=sgn: (
                p0.lerp(p1, 0.86 - 0.40 * v)
                + Vector((math.sin(math.radians((92.0 + u * 176.0) * sg)) * 0.09, -math.cos(math.radians(92.0 + u * 176.0)) * 0.10, 0.0))
            ),
            nu=15, nv=11, offset=0.004, thick=0.010, crown=0.006, corner_round=0.26,
            mat_key='gunmetal', bone=cb, subdiv=1, bevel=0.003
        )

        # Disco/pivô arredondado do tornozelo
        ap_s, an_s, _ = surf_body.projetar(f0 + Vector((0.08 * sgn, -0.008, 0.022)))
        make_cyl(f'AnklePivotDisc_{side}', 0.026, 0.016, ap_s + Vector((0.008 * sgn, 0, 0)),
                 'white', fb, rot=(0, math.pi / 2, 0), r2=0.023, seg=24, bevel=0.004)
        make_cyl(f'AnklePivotBolt_{side}', 0.014, 0.020, ap_s + Vector((0.010 * sgn, 0, 0)),
                 'gunmetal', fb, rot=(0, math.pi / 2, 0), seg=20, bevel=0.003)

        # 10.4 Bota Tática Sci-Fi Compacta, Robusta e Arredondada (SubD!)
        fx = f0.x
        # Sola tratorada grossa (z = 0.000 .. 0.042, y = -0.205 .. +0.065) + recorte de arco plantar
        make_round_solid(f'BootSole_{side}', (0.126, 0.270, 0.042), (fx, -0.070, 0.021),
                         'sole', fb, power=3.4, taper_y=0.92, subdiv=1)
        for ky in (-0.180, -0.140, -0.100, 0.010, 0.045):
            make_round_solid(f'BootLug_{side}_{ky:+.2f}', (0.130, 0.024, 0.016), (fx, ky, 0.009),
                             'dark', fb, power=2.8, subdiv=0)
        make_round_solid(f'BootArchNotch_{side}', (0.132, 0.050, 0.014), (fx, -0.045, 0.004),
                         'dark', fb, power=3.0, subdiv=0)

        # Corpo escuro blindado da bota
        make_round_solid(f'BootUpperDark_{side}', (0.114, 0.238, 0.100), (fx, -0.064, 0.080),
                         'gunmetal', fb, power=2.9, taper_z=0.86, taper_y=0.88, subdiv=1)

        # Biqueira branca bulbosa e volumosa (SubD!)
        make_round_solid(f'BootToeArmor_{side}', (0.118, 0.098, 0.072), (fx, -0.150, 0.062),
                         'white', fb, rot=(math.radians(6), 0, 0), power=2.6, taper_z=0.80, taper_y=0.88, subdiv=1)

        # Sela branca curva sobre o peito do pé + tira escura no vinco de flexão
        make_round_solid(f'BootInstepSaddle_{side}', (0.116, 0.084, 0.070), (fx, -0.078, 0.106),
                         'white', fb, rot=(math.radians(-28), 0, 0), power=2.7, taper_z=0.85, subdiv=1)
        make_round_solid(f'BootFlexStrap_{side}', (0.120, 0.026, 0.026), (fx, -0.112, 0.084),
                         'dark', fb, rot=(math.radians(-28), 0, 0), power=2.8, subdiv=1)

        # Contraforte branco alto e arredondado envolvendo o calcanhar
        make_round_solid(f'BootHeelCup_{side}', (0.120, 0.082, 0.090), (fx, 0.026, 0.084),
                         'white', fb, rot=(math.radians(8), 0, 0), power=2.7, taper_z=0.88, subdiv=1)


# ====================================================================================================
# 11. EXECUÇÃO DA MONTAGEM + OTIMIZAÇÃO DE MALHAS POR GRUPO + EXPORTAÇÃO (.BLEND & .GLB 53 OSSOS)
# ====================================================================================================
print('[1/5] Construindo luvas táticas articuladas de 5 dedos (30 ossos de falange)...')
ob_gloves = build_articulated_gloves()

print('[2/5] Esculpindo traje base muscular V-taper + dobras táticas reais...')
ob_undersuit = build_muscular_undersuit()

# Remove malhas temporárias da base
for o_tmp in (src_corpo, src_roupa, src_sapatos):
    bpy.data.objects.remove(o_tmp, do_unlink=True)

surf_main = SuperficieCorpo(ob_undersuit)

print('[3/5] Construindo capacete esculpido contínuo...')
build_helmet()

print('[4/5] Moldando peitoral abaulado, mochila aerodinâmica, ombreiras e membros orgânicos...')
build_torso_armor(surf_main)
build_backpack(surf_main)
build_arms_armor(surf_main)
build_legs_armor(surf_main)

bpy.context.view_layer.update()


def agrupar_malhas():
    """Une as sub-peças por parte semântica (mantém os 53 ossos e pesos) -> 9 malhas limpas e válidas p/ jogo e GLB."""
    regras = [
        ('Decals_HRYZ', ('Chest_HRYZ_Decal', 'Back_HRYZ_Decal')),
        ('Undersuit_Body', ('Undersuit_Body', 'NeckGaiterRib')),
        ('Gloves_Articulated', ('Gloves_Articulated', 'Glove')),
        ('Helmet_HRYZ', ('Helmet_',)),
        ('Backpack_Jetpack', ('Back_',)),
        ('Belt_And_Pouches', ('Belt', 'PelvisGroinStrap')),
        ('Arms_Armor', ('Pauldron', 'Bicep', 'Elbow', 'Forearm', 'Wrist')),
        ('Legs_And_Boots', ('Thigh', 'Knee', 'Shin', 'Calf', 'Ankle', 'Boot')),
        ('Torso_Armor', ('Torso_', 'Collar', 'Shoulder', 'Chest_', 'Abs_', 'Pelvis_')),
    ]
    vivos = [o.name for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
    usados = set()
    novos = []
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
        # Valida e limpa qualquer face/aresta degenerada p/ exportação glTF 100% sem avisos
        ob.data.validate(verbose=False)
        ob.data.update()
        if nome == 'Decals_HRYZ':
            ob.visible_shadow = False
            ob.visible_diffuse = False
            ob.visible_glossy = False
        novos.append(ob)
    sobra = [n for n in vivos if n not in usados]
    if sobra:
        print('[AVISO] Peças sem grupo (mantidas separadas):', sobra)
    bpy.ops.object.select_all(action='DESELECT')
    SKINNED_OBJS[:] = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
    return novos


n_antes = len([o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm])
agrupar_malhas()
bpy.context.view_layer.update()
total_tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in SKINNED_OBJS)
print(f'[HRYZ TROOPER v5] Pecas={n_antes} -> Malhas={len(SKINNED_OBJS)} {[o.name for o in SKINNED_OBJS]}, '
      f'Ossos={len(arm.data.bones)}, Triangulos={total_tris:,}')

# Salva .blend (com todas as texturas empacotadas) e .glb com os 53 ossos!
blend_path = os.path.join(AQUI, 'hryz_trooper.blend')
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('[SAVED BLEND]', blend_path)

glb_path = os.path.join(AQUI, 'hryz_trooper.glb')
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
# 12. RENDERIZAÇÃO DE ESTÚDIO CYCLES (3 VISTAS ORTOGRÁFICAS + 3/4 + CLOSEUPS + PROVA DE DEDOS ARTICULADOS!)
# ====================================================================================================
world = bpy.data.worlds.new('StudioWorld')
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
bg = wn['Background']
lp = wn.new('ShaderNodeLightPath')
bg_env = wn.new('ShaderNodeBackground')
bg_env.inputs['Color'].default_value = (0.45, 0.50, 0.56, 1.0)
bg_env.inputs['Strength'].default_value = 0.72
bg.inputs['Color'].default_value = (0.036, 0.056, 0.042, 1.0)  # ~ #243028 idêntico à folha
bg.inputs['Strength'].default_value = 1.0
mix = wn.new('ShaderNodeMixShader')
wl.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
wl.new(bg_env.outputs['Background'], mix.inputs[1])
wl.new(bg.outputs['Background'], mix.inputs[2])
wl.new(mix.outputs['Shader'], wn['World Output'].inputs['Surface'])

bm_fl = bmesh.new()
bmesh.ops.create_circle(bm_fl, cap_ends=True, radius=1.2, segments=32)
me_fl = bpy.data.meshes.new('StudioFloor')
bm_fl.to_mesh(me_fl)
bm_fl.free()
fl_obj = bpy.data.objects.new('StudioFloor', me_fl)
scene.collection.objects.link(fl_obj)
fl_obj.location = Vector((0, 0, 0.0))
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
    return lo


add_area('KeyLight',  (-2.0, -3.0, 2.8), (0, 0, 1.15), 260, 2.2, (1.0, 0.98, 0.94))
add_area('FillLight', (2.6, -2.2, 1.6),  (0, 0, 1.05), 115, 2.8, (0.82, 0.91, 1.0))
add_area('BackKey',   (1.8, 3.0, 2.6),   (0, 0, 1.15), 220, 2.2, (0.95, 0.97, 1.0))
add_area('BackFill',  (-2.2, 2.4, 1.5),  (0, 0, 1.05), 105, 2.6, (0.85, 0.92, 1.0))
add_area('SideKey',   (-3.2, -0.3, 2.3), (0, 0, 1.10), 135, 2.2, (0.96, 0.98, 1.0))

scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = SAMPLES
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.028
scene.cycles.sample_clamp_direct = 6.0
scene.cycles.sample_clamp_indirect = 2.5
scene.cycles.use_denoising = False
scene.render.use_persistent_data = True
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 2
scene.cycles.transparent_max_bounces = 6
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Punchy'
scene.render.image_settings.file_format = 'PNG'

cam_d = bpy.data.cameras.new('StudioCam')
cam_o = bpy.data.objects.new('StudioCam', cam_d)
scene.collection.objects.link(cam_o)
scene.camera = cam_o

only_shots = get_arg('shots', None)
wanted = set(only_shots.split(',')) if only_shots else None

shots = [
    ('front',      (0.0, -4.5, 0.92),   (0.0, -0.02, 0.92), 'ORTHO', 2.02, 560, 960),
    ('side',       (-4.5, -0.02, 0.92), (0.0, -0.02, 0.92), 'ORTHO', 2.02, 560, 960),
    ('back',       (0.0, 4.5, 0.92),    (0.0, -0.02, 0.92), 'ORTHO', 2.02, 560, 960),
    ('hero_3q',    (-2.2, -3.5, 1.16),  (0.0, -0.02, 0.95), 'PERSP', 78.0, 760, 1080),
    ('close_head', (-0.52, -1.58, 1.56),(0.0, -0.04, 1.48), 'PERSP', 85.0, 760, 760),
    ('close_back', (0.68, 1.80, 1.48),  (0.0, 0.08, 1.38),  'PERSP', 82.0, 760, 760),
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

# Render extra demonstrando a articulação real dos 5 dedos das luvas no esqueleto de 53 ossos!
if not wanted or 'close_hand_flex' in wanted:
    bpy.context.view_layer.objects.active = arm
    # Levanta o antebraço direito e dobra os dedos progressivamente (punho tático / pegada)
    pb_la = arm.pose.bones['lowerarm_r']
    pb_la.rotation_mode = 'XYZ'
    pb_la.rotation_euler = (math.radians(48), math.radians(-18), math.radians(-22))
    for fname, angs in (
        ('index',  (38, 52, 35)),
        ('middle', (48, 64, 42)),
        ('ring',   (56, 72, 48)),
        ('pinky',  (62, 76, 52)),
    ):
        for seg, dg in zip(('01', '02', '03'), angs):
            pbf = arm.pose.bones[f'{fname}_{seg}_r']
            pbf.rotation_mode = 'XYZ'
            pbf.rotation_euler.x = math.radians(dg)
    for seg, dg in (('01', 18), ('02', 32), ('03', 36)):
        pbt = arm.pose.bones[f'thumb_{seg}_r']
        pbt.rotation_mode = 'XYZ'
        pbt.rotation_euler.z = math.radians(dg)
    bpy.context.view_layer.update()

    hr_pos = arm.matrix_world @ arm.pose.bones['hand_r'].head
    cam_d.type = 'PERSP'
    cam_d.lens = 90.0
    cam_o.location = hr_pos + Vector((-0.42, -0.46, 0.14))
    cam_o.rotation_euler = ((hr_pos + Vector((0.02, -0.04, -0.03))) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.resolution_x = 760
    scene.render.resolution_y = 760
    out_p = os.path.join(OUT_DIR, 'close_hand_flex.png')
    scene.render.filepath = out_p
    bpy.ops.render.render(write_still=True)
    print('[RENDER] close_hand_flex ->', out_p)
