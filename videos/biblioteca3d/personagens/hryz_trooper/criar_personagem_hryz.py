"""HRYZ Tactical Sci-Fi Trooper — Modelo 3D Hard-Surface fiel em todos os aspectos à folha de referência.
Gera:
  - hryz_trooper.blend (completo com materiais PBR, decalques e Armature completo)
  - hryz_trooper.glb (pronto para Three.js / WebGL se aprovado)
  - renders de verificação em alta qualidade (turnaround 3 vistas + 3/4 + closeups)
Uso: blender -b -P criar_personagem_hryz.py -- [--samples 48] [--out pasta]
"""
import os
import sys
import math
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

AQUI = os.path.dirname(os.path.abspath(__file__))
TEX_DIR = os.path.join(AQUI, 'tex')
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def get_arg(name, default=None):
    k = '--' + name
    return argv[argv.index(k) + 1] if k in argv else default

OUT_DIR = get_arg('out', os.path.join(AQUI, 'renders'))
SAMPLES = int(get_arg('samples', '40'))
os.makedirs(OUT_DIR, exist_ok=True)

# ----------------------------------------------------------------------------------------------------
# 1. Cena limpa + Materiais PBR + Decalques
# ----------------------------------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def load_img(fname, non_color=False):
    path = os.path.join(TEX_DIR, fname)
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = 'Non-Color' if non_color else 'sRGB'
    return im


def make_mat(name, base_col=(0.8, 0.8, 0.8), rough=0.45, met=0.0, coat=0.0,
             tex=None, rough_tex=None, bump_tex=None, bump_str=0.22,
             emis_col=None, emis_str=0.0, scale=1.0, alpha_tex=None, ao_strength=0.0):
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
    if tex or rough_tex or bump_tex or alpha_tex:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (scale, scale, scale)
        nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])

        if tex:
            ti = nt.nodes.new('ShaderNodeTexImage')
            ti.image = load_img(tex, False)
            nt.links.new(mp.outputs['Vector'], ti.inputs['Vector'])
            color_out = ti.outputs['Color']
            if alpha_tex == 'same':
                nt.links.new(ti.outputs['Alpha'], bsdf.inputs['Alpha'])
                m.blend_method = 'BLEND'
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
            bmp.inputs['Distance'].default_value = 0.004
            nt.links.new(tb.outputs['Color'], bmp.inputs['Height'])
            nt.links.new(bmp.outputs['Normal'], bsdf.inputs['Normal'])

    if ao_strength > 0.0:
        ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
        ao.samples = 8
        ao.inputs['Distance'].default_value = 0.065
        if color_out is not None:
            nt.links.new(color_out, ao.inputs['Color'])
        else:
            ao.inputs['Color'].default_value = (*base_col, 1.0)
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.25
        ramp.color_ramp.elements[0].color = (0.28, 0.30, 0.33, 1.0)
        ramp.color_ramp.elements[1].position = 0.92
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
    bsdf.inputs['Roughness'].default_value = 0.45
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
    'white': make_mat('HryzWhite', (0.78, 0.80, 0.82), rough=0.38, met=0.08, coat=0.18,
                      tex='armor_white.png', rough_tex='armor_white_rough.png',
                      bump_tex='armor_white_bump.png', bump_str=0.22, scale=1.5, ao_strength=0.88),
    'white_seam': make_mat('HryzWhiteSeam', (0.56, 0.60, 0.64), rough=0.48, met=0.14,
                           tex='armor_white.png', scale=1.5, ao_strength=0.90),
    'blue': make_mat('HryzBlue', (0.12, 0.30, 0.66), rough=0.34, met=0.15, coat=0.25,
                     tex='armor_blue.png', bump_tex='armor_white_bump.png', bump_str=0.14, scale=1.2, ao_strength=0.82),
    'pauldron_hryz': make_mat('HryzPauldron', (1, 1, 1), rough=0.38, met=0.08, coat=0.18,
                              tex='pauldron_side_hryz.png', bump_tex='armor_white_bump.png', bump_str=0.16, scale=1.0, ao_strength=0.85),
    'visor': make_mat('HryzVisor', (0.04, 0.36, 0.78), rough=0.06, met=0.82, coat=1.0,
                      tex='visor_cyan.png', emis_col=(0.04, 0.48, 0.92), emis_str=0.48, scale=1.0),
    'cyan_glow': make_mat('HryzCyanGlow', (0.03, 0.58, 1.0), rough=0.12, met=0.1,
                          emis_col=(0.02, 0.54, 1.0), emis_str=3.0),
    'undersuit': make_mat('HryzUndersuit', (0.10, 0.11, 0.13), rough=0.76, met=0.02,
                          tex='undersuit_albedo.png', bump_tex='undersuit_bump.png', bump_str=0.42, scale=6.0, ao_strength=0.78),
    'ribbed': make_mat('HryzRibbed', (0.075, 0.082, 0.095), rough=0.70, met=0.06, ao_strength=0.75),
    'glove': make_mat('HryzGlove', (0.085, 0.090, 0.100), rough=0.56, met=0.08, ao_strength=0.70),
    'gunmetal': make_mat('HryzGunmetal', (0.14, 0.16, 0.19), rough=0.36, met=0.72, coat=0.14, ao_strength=0.80),
    'steel': make_mat('HryzSteel', (0.34, 0.37, 0.42), rough=0.30, met=0.85, ao_strength=0.65),
    'dark': make_mat('HryzDarkRecess', (0.042, 0.048, 0.056), rough=0.62, met=0.28),
    'brown': make_mat('HryzCanvasBrown', (0.32, 0.25, 0.18), rough=0.84, met=0.0,
                      tex='canvas_brown.png', bump_tex='canvas_brown_bump.png', bump_str=0.36, scale=2.4, ao_strength=0.85),
    'brown_dark': make_mat('HryzCanvasDark', (0.19, 0.14, 0.10), rough=0.86, met=0.0, ao_strength=0.75),
    'sole': make_mat('HryzSole', (0.11, 0.115, 0.125), rough=0.85, met=0.02, ao_strength=0.70),
    'decal_chest': make_decal_mat('HryzDecalChest', 'decal_hryz_chest.png'),
    'decal_back': make_decal_mat('HryzDecalBack', 'decal_hryz_back.png'),
}

# ----------------------------------------------------------------------------------------------------
# 2. Helpers de Modelagem Hard-Surface & Malha
# ----------------------------------------------------------------------------------------------------
PARTS = []  # lista de (obj, bone_name_or_dict)


def link_obj(name, bm, mat_key, bone='spine_03', smooth=True, auto_uv=True):
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    obj.data.materials.append(MAT[mat_key])
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    if auto_uv and not obj.data.uv_layers:
        add_box_uv(obj)
    PARTS.append((obj, bone))
    return obj


def add_box_uv(obj, scale=2.2):
    me = obj.data
    uv_layer = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            if az >= ax and az >= ay:
                uv = (v.x * scale, v.y * scale)
            elif ax >= ay and ax >= az:
                uv = (v.y * scale, v.z * scale)
            else:
                uv = (v.x * scale, v.z * scale)
            uv_layer.data[li].uv = uv


def apply_mods(obj, *mods):
    bpy.context.view_layer.objects.active = obj
    for mtype, cfg in mods:
        md = obj.modifiers.new(mtype, mtype)
        for k, v in cfg.items():
            setattr(md, k, v)
        bpy.ops.object.modifier_apply(modifier=md.name)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def make_box(name, size, loc, mat_key, bone='spine_03', rot=(0, 0, 0), bevel=0.005, seg=2):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    xf = Matrix.LocRotScale(Vector(loc), Euler(rot, 'XYZ'), Vector((1.0, 1.0, 1.0)))
    bmesh.ops.transform(bm, matrix=xf, verts=bm.verts)
    o = link_obj(name, bm, mat_key, bone, auto_uv=False)
    if bevel > 0:
        apply_mods(o, ('BEVEL', {'width': bevel, 'segments': seg, 'limit_method': 'NONE'}))
    add_box_uv(o)
    return o


def make_cyl(name, r1, h, loc, mat_key, bone='spine_03', rot=(0, 0, 0), r2=None, seg=28, bevel=0.0025):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r1 if r2 is None else r2, depth=h)
    xf = Matrix.LocRotScale(Vector(loc), Euler(rot, 'XYZ'), Vector((1.0, 1.0, 1.0)))
    bmesh.ops.transform(bm, matrix=xf, verts=bm.verts)
    o = link_obj(name, bm, mat_key, bone, auto_uv=False)
    if bevel > 0:
        apply_mods(o, ('BEVEL', {'width': bevel, 'segments': 2, 'limit_method': 'ANGLE', 'angle_limit': math.radians(38)}))
    add_box_uv(o)
    return o


def make_loft(name, rings, mat_key, bone='spine_03', closed=True, cap_start=True, cap_end=True, bevel=0.0, subdiv=0):
    """Cria malha suave a partir de uma lista de anéis (cada anel é lista de Vectors de mesmo tamanho)."""
    bm = bmesh.new()
    v_rings = []
    for ring in rings:
        v_rings.append([bm.verts.new(Vector(p)) for p in ring])
    n = len(v_rings[0])
    for r0, r1 in zip(v_rings[:-1], v_rings[1:]):
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    if cap_start and closed and len(v_rings[0]) >= 3:
        bm.faces.new(v_rings[0][::-1])
    if cap_end and closed and len(v_rings[-1]) >= 3:
        bm.faces.new(v_rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = link_obj(name, bm, mat_key, bone, auto_uv=False)
    if subdiv > 0:
        apply_mods(o, ('SUBSURF', {'levels': subdiv, 'render_levels': subdiv}))
    if bevel > 0:
        apply_mods(o, ('BEVEL', {'width': bevel, 'segments': 2, 'limit_method': 'ANGLE', 'angle_limit': math.radians(40)}))
    add_box_uv(o)
    return o


def ellipse_ring(cx, cy, cz, rx, ry, seg=24, front_flat=0.0, back_flat=0.0, squircle=2.0):
    pts = []
    for i in range(seg):
        a = (i / seg) * math.tau
        ca, sa = math.cos(a), math.sin(a)
        if squircle != 2.0:
            ca = math.copysign(abs(ca) ** (2.0 / squircle), ca)
            sa = math.copysign(abs(sa) ** (2.0 / squircle), sa)
        px = cx + ca * rx
        py = cy + sa * ry
        if sa < 0 and front_flat > 0:
            py = cy + sa * ry * (1.0 - front_flat * (-sa))
        if sa > 0 and back_flat > 0:
            py = cy + sa * ry * (1.0 - back_flat * sa)
        pts.append(Vector((px, py, cz)))
    return pts


def make_curved_shell(name, grid_pts, thick, mat_key, bone='spine_03', bevel=0.0035, outward=True, uv_planar=None):
    """Cria uma placa curva 3D (malha grid MxN) com espessura Solidify + Bevel + UVs sempre corretas por vértice."""
    bm = bmesh.new()
    rows = len(grid_pts)
    cols = len(grid_pts[0])
    vgrid = [[bm.verts.new(Vector(p)) for p in row] for row in grid_pts]
    vert_uv = {}
    for r in range(rows):
        for c in range(cols):
            vert_uv[vgrid[r][c]] = (c / (cols - 1), r / (rows - 1))
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((vgrid[r][c], vgrid[r][c + 1], vgrid[r + 1][c + 1], vgrid[r + 1][c]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    avg_z = sum(v.co.z for v in bm.verts) / max(1, len(bm.verts))
    ref_c = Vector((0, 0, avg_z))
    dots = sum(f.normal.dot((f.calc_center_median() - ref_c)) for f in bm.faces)
    if (dots < 0 and outward) or (dots > 0 and not outward):
        bmesh.ops.reverse_faces(bm, faces=bm.faces)

    # Atribui UV direto por vértice (nunca inverte mesmo se reverse_faces rodar!)
    uv_lay = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for loop in f.loops:
            loop[uv_lay].uv = vert_uv[loop.vert]

    o = link_obj(name, bm, mat_key, bone, auto_uv=False)
    mods = [('SOLIDIFY', {'thickness': thick, 'offset': 1.0, 'use_even_offset': True, 'use_quality_normals': True})]
    if bevel > 0:
        mods.append(('BEVEL', {'width': bevel, 'segments': 2, 'limit_method': 'ANGLE', 'angle_limit': math.radians(42)}))
    apply_mods(o, *mods)
    if not uv_planar and mat_key != 'pauldron_hryz' and not mat_key.startswith('decal_'):
        add_box_uv(o)
    return o


def make_tube(name, pts, radius, mat_key, bone='spine_03', res=10):
    cv = bpy.data.curves.new(name, 'CURVE')
    cv.dimensions = '3D'
    cv.bevel_depth = radius
    cv.bevel_resolution = 4
    cv.resolution_u = res
    sp = cv.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = Vector(p)
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cv)
    scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    o.select_set(False)
    o = bpy.context.view_layer.objects.active
    o.data.materials.clear()
    o.data.materials.append(MAT[mat_key])
    for p in o.data.polygons:
        p.use_smooth = True
    add_box_uv(o)
    PARTS.append((o, bone))
    return o


def limb_frame(p0, p1):
    """Retorna eixos ortonormais (dir, right, fwd) ao longo de um membro de p0 para p1."""
    d = (Vector(p1) - Vector(p0)).normalized()
    ref = Vector((0, -1, 0))  # front is -Y
    if abs(d.dot(ref)) > 0.92:
        ref = Vector((1, 0, 0))
    right = ref.cross(d).normalized()
    fwd = d.cross(right).normalized()
    return d, right, fwd


def make_limb_loft(name, p0, p1, profile, mat_key, bone, seg=24):
    """profile: lista de (t, rx, ry, off_r, off_f, squircle)"""
    d, right, fwd = limb_frame(p0, p1)
    p0v, p1v = Vector(p0), Vector(p1)
    rings = []
    for item in profile:
        t, rx, ry = item[0], item[1], item[2]
        off_r = item[3] if len(item) > 3 else 0.0
        off_f = item[4] if len(item) > 4 else 0.0
        sq = item[5] if len(item) > 5 else 2.0
        c = p0v.lerp(p1v, t) + right * off_r + fwd * off_f
        ring = []
        for i in range(seg):
            a = (i / seg) * math.tau
            ca, sa = math.cos(a), math.sin(a)
            if sq != 2.0:
                ca = math.copysign(abs(ca) ** (2.0 / sq), ca)
                sa = math.copysign(abs(sa) ** (2.0 / sq), sa)
            ring.append(c + right * (ca * rx) + fwd * (sa * ry))
        rings.append(ring)
    return make_loft(name, rings, mat_key, bone, closed=True, cap_start=True, cap_end=True)


def make_limb_shell(name, p0, p1, t_profile, a0, a1, thick, mat_key, bone, n_ang=14, bevel=0.003, uv_pauldron=False):
    """Cria placa de armadura curva envolvendo um segmento de membro entre ângulos a0..a1 (0 = frente, pi/2 = right)."""
    d, right, fwd = limb_frame(p0, p1)
    p0v, p1v = Vector(p0), Vector(p1)
    grid = []
    for item in t_profile:
        t, rx, ry = item[0], item[1], item[2]
        off_r = item[3] if len(item) > 3 else 0.0
        off_f = item[4] if len(item) > 4 else 0.0
        a_start = item[5] if len(item) > 5 else a0
        a_end = item[6] if len(item) > 6 else a1
        c = p0v.lerp(p1v, t) + right * off_r + fwd * off_f
        row = []
        for j in range(n_ang):
            u = j / (n_ang - 1)
            ang = a_start + (a_end - a_start) * u
            # ang=0 -> fwd (-Y), ang=pi/2 -> right (+X)
            row.append(c + fwd * (math.cos(ang) * ry) + right * (math.sin(ang) * rx))
        grid.append(row)
    return make_curved_shell(name, grid, thick, mat_key, bone, bevel=bevel, uv_planar=uv_pauldron)


# ----------------------------------------------------------------------------------------------------
# 3. Esqueleto Anatômico de Referência (pose heroica idêntica à folha FRONT / SIDE / BACK)
# ----------------------------------------------------------------------------------------------------
J = {
    'pelvis': Vector((0.0, 0.005, 0.94)),
    'spine_01': Vector((0.0, 0.005, 1.04)),
    'spine_02': Vector((0.0, 0.008, 1.18)),
    'spine_03': Vector((0.0, 0.010, 1.36)),
    'neck_01': Vector((0.0, 0.002, 1.52)),
    'head': Vector((0.0, -0.008, 1.665)),
    'head_top': Vector((0.0, -0.008, 1.815)),
}
for side, s in (('l', 1.0), ('r', -1.0)):
    J[f'clavicle_{side}'] = Vector((0.055 * s, -0.005, 1.465))
    J[f'upperarm_{side}'] = Vector((0.214 * s, 0.004, 1.422))
    J[f'lowerarm_{side}'] = Vector((0.268 * s, 0.016, 1.152))
    J[f'hand_{side}']     = Vector((0.305 * s, -0.008, 0.916))
    J[f'hand_tip_{side}'] = Vector((0.312 * s, -0.014, 0.774))
    J[f'thigh_{side}']    = Vector((0.114 * s, 0.000, 0.915))
    J[f'calf_{side}']     = Vector((0.136 * s, -0.012, 0.495))
    J[f'foot_{side}']     = Vector((0.156 * s, 0.014, 0.110))
    J[f'ball_{side}']     = Vector((0.162 * s, -0.095, 0.036))
    J[f'toe_{side}']      = Vector((0.166 * s, -0.174, 0.030))


# ----------------------------------------------------------------------------------------------------
# 4. Traje Base / Undersuit (escultura muscular tática em tecido charcoal ripstop)
# ----------------------------------------------------------------------------------------------------
def build_undersuit():
    # Tronco + pescoço + pelve (V-taper atlético fiel à folha de referência)
    torso_rings = [
        ellipse_ring(0, 0.012, 0.855, 0.112, 0.092, 28, squircle=2.2),
        ellipse_ring(0, 0.008, 0.915, 0.152, 0.110, 28, squircle=2.3),
        ellipse_ring(0, 0.006, 0.990, 0.146, 0.108, 28, squircle=2.3),
        ellipse_ring(0, 0.006, 1.070, 0.144, 0.106, 28, squircle=2.3),
        ellipse_ring(0, 0.006, 1.175, 0.162, 0.118, 28, squircle=2.4),
        ellipse_ring(0, 0.004, 1.310, 0.198, 0.132, 28, squircle=2.4),
        ellipse_ring(0, 0.004, 1.435, 0.212, 0.126, 28, squircle=2.3),
        ellipse_ring(0, 0.002, 1.500, 0.145, 0.100, 28, squircle=2.1),
        ellipse_ring(0, -0.002, 1.545, 0.082, 0.080, 28, squircle=2.0),
        ellipse_ring(0, -0.006, 1.620, 0.074, 0.074, 28, squircle=2.0),
    ]
    make_loft('Undersuit_Torso', torso_rings, 'undersuit', 'spine_02', subdiv=1)

    # Anéis canelados no pescoço (gaiter tático)
    for k in range(4):
        make_cyl(f'NeckRib_{k}', 0.078 - k * 0.001, 0.014, (0, -0.004, 1.542 + k * 0.018),
                 'ribbed', 'neck_01', seg=28, bevel=0.004)

    # Braços e pernas (undersuit + dobras sanfonadas atrás dos joelhos e nos cotovelos)
    for side, s in (('l', 1.0), ('r', -1.0)):
        # Ombro-bíceps
        make_limb_loft(f'Undersuit_UpperArm_{side}', J[f'upperarm_{side}'], J[f'lowerarm_{side}'], [
            (-0.08, 0.080, 0.080, 0, 0, 2.1),
            (0.08, 0.078, 0.078, 0, 0, 2.1),
            (0.35, 0.068, 0.070, 0, 0, 2.1),
            (0.68, 0.062, 0.064, 0, 0, 2.1),
            (0.95, 0.056, 0.058, 0, 0, 2.1),
            (1.06, 0.052, 0.054, 0, 0, 2.0),
        ], 'undersuit', f'upperarm_{side}')

        # Antebraço
        make_limb_loft(f'Undersuit_LowerArm_{side}', J[f'lowerarm_{side}'], J[f'hand_{side}'], [
            (-0.05, 0.056, 0.058, 0, 0, 2.0),
            (0.18, 0.054, 0.056, 0, 0, 2.1),
            (0.55, 0.048, 0.050, 0, 0, 2.1),
            (0.92, 0.041, 0.043, 0, 0, 2.1),
            (1.05, 0.039, 0.041, 0, 0, 2.0),
        ], 'undersuit', f'lowerarm_{side}')

        # Coxa
        make_limb_loft(f'Undersuit_Thigh_{side}', J[f'thigh_{side}'], J[f'calf_{side}'], [
            (-0.06, 0.102, 0.104, 0, 0, 2.1),
            (0.15, 0.094, 0.098, 0, 0, 2.1),
            (0.45, 0.084, 0.088, 0, 0, 2.1),
            (0.78, 0.073, 0.076, 0, 0, 2.1),
            (1.02, 0.065, 0.068, 0, 0, 2.0),
        ], 'undersuit', f'thigh_{side}')

        # Sanfona tática atrás do joelho (visível na vista SIDE e BACK!)
        for k in range(5):
            zk = 0.455 + k * 0.020
            make_cyl(f'KneeAccordion_{side}_{k}', 0.068, 0.011,
                     (J[f'calf_{side}'].x, J[f'calf_{side}'].y + 0.010, zk),
                     'ribbed', f'calf_{side}', seg=24, bevel=0.003)

        # Panturrilha
        make_limb_loft(f'Undersuit_Calf_{side}', J[f'calf_{side}'], J[f'foot_{side}'], [
            (-0.04, 0.068, 0.070, 0, 0, 2.0),
            (0.24, 0.074, 0.080, 0, -0.005, 2.1),
            (0.58, 0.062, 0.066, 0, -0.003, 2.1),
            (0.88, 0.050, 0.054, 0, 0, 2.1),
            (1.04, 0.048, 0.052, 0, 0, 2.0),
        ], 'undersuit', f'calf_{side}')

        # Luvas táticas articuladas (palma + 4 dedos + polegar + placa branca/azul nas costas da mão + protetor de juntas)
        build_glove(side, s)


def build_glove(side, s):
    bone = f'hand_{side}'
    h = J[f'hand_{side}']
    tip = J[f'hand_tip_{side}']
    out_v = Vector((s, 0.0, 0.0))
    in_v = -out_v
    front_v = Vector((0.0, -1.0, 0.0))
    down_v = (tip - h).normalized()

    # Punho interno da luva encaixando dentro do WristCuff (sem fresta!)
    make_cyl(f'GloveWrist_{side}', 0.038, 0.036, h + down_v * 0.004, 'glove', bone, seg=18, bevel=0.003)

    # Palma tática mais encorpada e anatômica
    palm_c = h + down_v * 0.042
    make_box(f'GlovePalm_{side}', (0.046, 0.084, 0.094), palm_c, 'glove', bone,
             rot=(0.0, -0.08 * s, 0.0), bevel=0.013, seg=3)

    # Placa branca protetora nas costas da mão + detalhe azul perto do pulso (idêntico à vista SIDE!)
    back_c = palm_c + out_v * 0.023 + down_v * -0.006
    make_box(f'GloveArmorWhite_{side}', (0.014, 0.066, 0.058), back_c, 'white', bone,
             rot=(0.0, -0.08 * s, 0.0), bevel=0.004, seg=2)
    make_box(f'GloveArmorBlue_{side}', (0.016, 0.032, 0.020), back_c - down_v * 0.016, 'blue', bone,
             rot=(0.0, -0.08 * s, 0.0), bevel=0.0025, seg=2)

    # 4 protetores redondos de juntas (knuckles) + 4 dedos curvados naturalmente para dentro
    finger_lens = [0.072, 0.080, 0.076, 0.060]
    finger_y = [-0.028, -0.009, 0.010, 0.028]
    for idx, (fl, fy) in enumerate(zip(finger_lens, finger_y)):
        base = palm_c + down_v * 0.042 + front_v * (-fy)
        make_cyl(f'Knuckle_{side}_{idx}', 0.0085, 0.010, base + out_v * 0.018, 'steel', bone,
                 rot=(0, math.pi / 2, 0), seg=12, bevel=0.002)
        p1 = base + down_v * (fl * 0.54) + in_v * 0.009
        p2 = p1 + down_v * (fl * 0.46) + in_v * 0.020
        make_tube(f'Finger_{side}_{idx}', [base, p1, p2], 0.0094 - idx * 0.0004, 'glove', bone, res=6)

    # Polegar na frente, apontando para baixo/dentro
    th0 = palm_c + down_v * 0.006 + front_v * 0.036 + in_v * 0.006
    th1 = th0 + down_v * 0.038 + front_v * 0.022 + in_v * 0.012
    th2 = th1 + down_v * 0.028 + front_v * 0.008 + in_v * 0.018
    make_tube(f'Thumb_{side}', [th0, th1, th2], 0.0110, 'glove', bone, res=6)


# ----------------------------------------------------------------------------------------------------
# 5. Capacete HRYZ (Domo, NVG, Faixa Azul, Viseira Ciano, Respiradores Duplos, Antena, Lanterna)
# ----------------------------------------------------------------------------------------------------
def build_helmet():
    C = Vector((0.0, -0.008, 1.676))
    RX, RY, RZ = 0.118, 0.136, 0.132

    # 5.1 Casco principal branco esculpido (domo tático com leve achatamento superior + mandíbula firme)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=60, v_segments=40, radius=1.0)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < -0.76], context='FACES')
    for v in bm.verts:
        u, f, w = v.co.x, v.co.y, v.co.z
        jaw = max(0.0, -w - 0.12)
        sx = RX * (1.0 + 0.03 * jaw)
        sy = RY * (1.0 + 0.08 * jaw * (1.0 if f < 0 else -0.30))
        sz = RZ * (0.96 if w > 0.72 else 1.0)
        # Recua cavidade da viseira sob a aba da testa
        if f < -0.32 and -0.22 < w < 0.28 and abs(u) < 0.80:
            sy *= 0.84
        # Sulcos sutis de painel no topo da calota (como na referência FRONT/BACK)
        if w > 0.25 and abs(abs(u) - 0.34) < 0.035:
            sx *= 0.985
            sz *= 0.988
        v.co = Vector((u * sx, f * sy, w * sz)) + C
    casco = link_obj('Helmet_Dome', bm, 'white', 'head', auto_uv=False)
    apply_mods(casco, ('SOLIDIFY', {'thickness': 0.008, 'offset': -1.0}))
    add_box_uv(casco, scale=2.6)

    # 5.2 Faixa Azul Curva colada ao casco envolvendo têmporas frontais, laterais e toda a nuca!
    grid_band = []
    for iz in range(5):
        v_z = -0.18 + (iz / 4.0) * 0.36  # mais robusta e nivelada com o clipe traseiro
        row = []
        for ia in range(33):
            # ângulo: -72° (têmpora frontal direita) -> -180° (nuca +Y) -> -288° (têmpora frontal esquerda)
            ang = math.radians(-72 + (ia / 32.0) * -216)
            d_back = abs(ang + math.pi)
            # Sobe em arco elegante nas laterais sobre a orelha e desce suave na testa/nuca
            side_arch = 0.24 * math.exp(-((d_back - 1.15) * 2.1) ** 2)
            w = max(-0.42, min(0.68, v_z + side_arch))
            r_horiz = math.sqrt(max(0.05, 1.0 - w * w))
            px = math.sin(ang) * r_horiz * (RX + 0.0016)
            py = -math.cos(ang) * r_horiz * (RY + 0.0016)
            pz = w * (RZ + 0.0014)
            row.append(C + Vector((px, py, pz)))
        grid_band.append(row)
    make_curved_shell('Helmet_BlueBand', grid_band, 0.0045, 'blue', 'head', bevel=0.0015)

    # 5.3 Placa escura central da nuca sobre a faixa azul (vista BACK!)
    make_box('Helmet_BackClip', (0.064, 0.022, 0.062), C + Vector((0, RY + 0.001, 0.000)),
             'gunmetal', 'head', rot=(math.radians(8), 0, 0), bevel=0.005, seg=2)
    make_box('Helmet_BackClipInner', (0.036, 0.026, 0.034), C + Vector((0, RY + 0.003, 0.000)),
             'dark', 'head', rot=(math.radians(8), 0, 0), bevel=0.003, seg=2)
    make_box('Helmet_BackClipCenter', (0.018, 0.028, 0.018), C + Vector((0, RY + 0.004, 0.000)),
             'blue', 'head', rot=(math.radians(8), 0, 0), bevel=0.002, seg=1)

    # 5.4 Aba escura da testa (brow overhang) + Suporte NVG central na testa
    brow_grid = []
    for ir in range(3):
        dz = 0.026 + ir * 0.011
        dy = -0.014 + ir * 0.005
        row = []
        for ic in range(17):
            a = math.radians(-58 + (ic / 16.0) * 116)
            dip = -0.009 * math.cos(a * 1.6)
            row.append(C + Vector((math.sin(a) * (RX * 0.96), -math.cos(a) * (RY * 1.02) + dy, dz + dip)))
        brow_grid.append(row)
    make_curved_shell('Helmet_BrowRim', brow_grid, 0.008, 'gunmetal', 'head', bevel=0.0022)

    # Moldura escura ao redor da viseira (dá contraste profundo igual à referência!)
    vframe_grid = []
    for ir in range(5):
        v = ir / 4.0
        row = []
        for ic in range(19):
            u = (ic / 18.0) * 2.0 - 1.0
            ang = u * math.radians(56)
            nose_cut = 0.022 * math.exp(-(u * 3.8) ** 2)
            z_bot = -0.048 + nose_cut + 0.014 * (u * u)
            z_top = 0.032 - 0.005 * (u * u)
            pz = z_bot + (z_top - z_bot) * v
            row.append(C + Vector((math.sin(ang) * (RX * 0.93), -math.cos(ang) * (RY * 0.965), pz)))
        vframe_grid.append(row)
    make_curved_shell('Helmet_VisorBacking', vframe_grid, 0.005, 'dark', 'head', bevel=0.001)

    # Montagem NVG (quadrado chanfrado escuro bem no centro da testa!)
    nvg_p = C + Vector((0, -RY * 0.91, 0.072))
    make_box('Helmet_NVG_Base', (0.058, 0.026, 0.052), nvg_p, 'gunmetal', 'head',
             rot=(math.radians(-26), 0, 0), bevel=0.005, seg=2)
    make_box('Helmet_NVG_Slot', (0.034, 0.029, 0.028), nvg_p + Vector((0, -0.003, 0.001)), 'dark', 'head',
             rot=(math.radians(-26), 0, 0), bevel=0.0025, seg=2)
    make_box('Helmet_NVG_Center', (0.015, 0.031, 0.016), nvg_p + Vector((0, -0.004, 0.001)), 'steel', 'head',
             rot=(math.radians(-26), 0, 0), bevel=0.002, seg=1)

    # Entalhe fino rente ao topo frontal do capacete (sem barbatana saliente!)
    make_box('Helmet_TopTrim', (0.030, 0.048, 0.008), C + Vector((0, -0.032, RZ - 0.003)),
             'gunmetal', 'head', rot=(math.radians(-16), 0, 0), bevel=0.002, seg=1)

    # 5.5 Viseira Azul-Ciano curva (formato clássico goggle recortado sobre o nariz!)
    vis_grid = []
    for ir in range(7):
        v = ir / 6.0
        row = []
        for ic in range(21):
            u = (ic / 20.0) * 2.0 - 1.0
            ang = u * math.radians(52)
            nose_cut = 0.025 * math.exp(-(u * 3.8) ** 2)
            z_bot = -0.042 + nose_cut + 0.013 * (u * u)
            z_top = 0.027 - 0.005 * (u * u)
            pz = z_bot + (z_top - z_bot) * v
            px = math.sin(ang) * (RX * 0.915)
            py = -math.cos(ang) * (RY * 0.978) - 0.003 * (1.0 - abs(u))
            row.append(C + Vector((px, py, pz)))
        vis_grid.append(row)
    make_curved_shell('Helmet_Visor', vis_grid, 0.006, 'visor', 'head', bevel=0.0018, uv_planar=True)

    # 5.6 Bochechas azuis sob os cantos da viseira + Mandíbula justa + Ponte nasal branca + Queixo azul
    for s in (-1.0, 1.0):
        make_box(f'Helmet_CheekBlue_{s}', (0.042, 0.056, 0.028),
                 C + Vector((0.068 * s, -0.095, -0.048)), 'blue', 'head',
                 rot=(math.radians(12), math.radians(-20 * s), math.radians(28 * s)), bevel=0.004)
        make_box(f'Helmet_JawSide_{s}', (0.038, 0.088, 0.048),
                 C + Vector((0.078 * s, -0.058, -0.066)), 'white', 'head',
                 rot=(math.radians(10), math.radians(-12 * s), math.radians(20 * s)), bevel=0.007, seg=3)

    # Ponte do nariz / focinho branco central
    nose_rings = [
        [C + Vector((-0.024, -0.136, -0.028)), C + Vector((0.024, -0.136, -0.028)),
         C + Vector((0.026, -0.108, -0.028)), C + Vector((-0.026, -0.108, -0.028))],
        [C + Vector((-0.032, -0.143, -0.068)), C + Vector((0.032, -0.143, -0.068)),
         C + Vector((0.036, -0.108, -0.068)), C + Vector((-0.036, -0.108, -0.068))],
        [C + Vector((-0.024, -0.134, -0.108)), C + Vector((0.024, -0.134, -0.108)),
         C + Vector((0.030, -0.100, -0.108)), C + Vector((-0.030, -0.100, -0.108))],
    ]
    make_loft('Helmet_NoseBridge', nose_rings, 'white', 'head', bevel=0.0045)

    # Peça azul do queixo central (entre os dois respiradores!)
    make_box('Helmet_ChinBlue', (0.044, 0.034, 0.032), C + Vector((0, -0.128, -0.100)),
             'blue', 'head', rot=(math.radians(14), 0, 0), bevel=0.0045, seg=2)

    # 5.7 Dois respiradores circulares duplos na mandíbula (esquerda e direita!)
    for s in (-1.0, 1.0):
        rp = C + Vector((0.054 * s, -0.114, -0.088))
        rrot = (math.radians(82), math.radians(-12 * s), math.radians(28 * s))
        make_cyl(f'Helmet_RespOuter_{s}', 0.027, 0.028, rp, 'gunmetal', 'head', rot=rrot, r2=0.024, seg=24, bevel=0.003)
        make_cyl(f'Helmet_RespRing_{s}', 0.020, 0.032, rp + Vector((0.004 * s, -0.006, -0.001)),
                 'dark', 'head', rot=rrot, seg=20, bevel=0.002)
        make_cyl(f'Helmet_RespCap_{s}', 0.013, 0.034, rp + Vector((0.005 * s, -0.007, -0.001)),
                 'steel', 'head', rot=rrot, seg=18, bevel=0.0015)

    # 5.8 Orelhas táticas + Trilho/Antena (lado DIREITO -X) + Sensor/Lanterna Ciano (lado ESQUERDO +X)
    for s in (-1.0, 1.0):
        ep = C + Vector((RX * 0.98 * s, 0.008, -0.020))
        make_cyl(f'Helmet_EarCup_{s}', 0.040, 0.022, ep, 'white', 'head', rot=(0, math.pi / 2, 0), seg=24, bevel=0.0045)
        make_cyl(f'Helmet_EarInner_{s}', 0.024, 0.025, ep + Vector((0.003 * s, 0, 0)),
                 'white_seam', 'head', rot=(0, math.pi / 2, 0), seg=20, bevel=0.003)

    # Lado DIREITO (-X): trilho lateral com ranhuras + caixa de rádio + ANTENA vertical preta!
    rail_p = C + Vector((-RX - 0.003, -0.012, 0.026))
    make_box('Helmet_RightRail', (0.016, 0.105, 0.026), rail_p, 'gunmetal', 'head', bevel=0.003, seg=2)
    for k in range(5):
        make_box(f'Helmet_RailSlot_{k}', (0.019, 0.006, 0.013), rail_p + Vector((-0.001, -0.024 + k * 0.012, 0)),
                 'dark', 'head', bevel=0.001, seg=1)
    ant_base = C + Vector((-RX - 0.009, 0.038, 0.004))
    make_box('Helmet_AntennaBox', (0.018, 0.026, 0.052), ant_base, 'gunmetal', 'head', bevel=0.003, seg=2)
    make_cyl('Helmet_AntennaWhip', 0.0038, 0.130, ant_base + Vector((0, 0.002, 0.088)),
             'dark', 'head', r2=0.0022, seg=12, bevel=0.001)

    # Lado ESQUERDO (+X): pod cilíndrico alto com lente redonda CIANO BRILHANTE!
    pod_p = C + Vector((RX + 0.012, -0.014, 0.056))
    make_cyl('Helmet_LeftPod', 0.018, 0.044, pod_p, 'gunmetal', 'head', rot=(math.pi / 2, 0, 0), seg=20, bevel=0.003)
    make_cyl('Helmet_LeftLens', 0.012, 0.008, pod_p + Vector((0, -0.023, 0)), 'cyan_glow', 'head',
             rot=(math.pi / 2, 0, 0), seg=18, bevel=0.001)


# ----------------------------------------------------------------------------------------------------
# 6. Peitoral HRYZ, Gola, Alças de Ombro, Abdômen Segmentado, Cinto + Bolsas + Codpiece
# ----------------------------------------------------------------------------------------------------
def build_torso_armor():
    # 6.1 Gola blindada branca (gorget) + 4 rebites escuros na frente
    collar_rings = [
        ellipse_ring(0, -0.004, 1.480, 0.118, 0.104, 24, squircle=2.4),
        ellipse_ring(0, -0.008, 1.525, 0.114, 0.100, 24, squircle=2.4),
        ellipse_ring(0, -0.006, 1.552, 0.102, 0.092, 24, squircle=2.2),
    ]
    make_loft('Torso_Collar', collar_rings, 'white', 'spine_03', bevel=0.004)
    for sx in (-0.055, -0.022, 0.022, 0.055):
        make_box(f'CollarBolt_{sx:+.2f}', (0.010, 0.008, 0.010), (sx, -0.104, 1.515),
                 'dark', 'spine_03', bevel=0.0015, seg=1)

    # 6.2 Pontes/alças blindadas sobre os ombros ligando peitoral à mochila + fivelas escuras na frente!
    for s in (-1.0, 1.0):
        # Ponte superior branca
        strap_pts = [
            Vector((0.125 * s, -0.122, 1.475)),
            Vector((0.130 * s, -0.060, 1.540)),
            Vector((0.130 * s, 0.055, 1.545)),
            Vector((0.125 * s, 0.145, 1.500)),
        ]
        # Constrói ponte como perfil retangular loftado ao longo do arco
        rings = []
        for idx, pt in enumerate(strap_pts):
            # tangente aproximada
            t_vec = (strap_pts[min(len(strap_pts) - 1, idx + 1)] - strap_pts[max(0, idx - 1)]).normalized()
            n_up = Vector((1, 0, 0)).cross(t_vec).normalized()
            if n_up.z < 0 and idx in (1, 2):
                n_up = -n_up
            hw, hh = 0.042, 0.020
            rings.append([
                pt + Vector((-hw, 0, 0)) - n_up * hh,
                pt + Vector((hw, 0, 0)) - n_up * hh,
                pt + Vector((hw, 0, 0)) + n_up * hh,
                pt + Vector((-hw, 0, 0)) + n_up * hh,
            ])
        make_loft(f'ShoulderBridge_{s}', rings, 'white', 'spine_03', bevel=0.006)
        # Fivela tática escura no topo frontal da alça
        make_box(f'ShoulderClasp_{s}', (0.070, 0.032, 0.048), (0.125 * s, -0.132, 1.472),
                 'gunmetal', 'spine_03', rot=(math.radians(-22), 0, math.radians(-8 * s)), bevel=0.004, seg=2)
        make_box(f'ShoulderClaspBar_{s}', (0.054, 0.038, 0.012), (0.125 * s, -0.136, 1.472),
                 'steel', 'spine_03', rot=(math.radians(-22), 0, math.radians(-8 * s)), bevel=0.002, seg=1)

    # 6.3 Placa Peitoral Principal (trapezoidal facetada com recorte inferior em arco sobre a barra azul!)
    chest_grid = []
    z_rows = [
        (1.252, 0.140, -0.148, 0.024, 0.018),
        (1.300, 0.178, -0.166, 0.024, 0.008),
        (1.368, 0.198, -0.172, 0.022, 0.000),
        (1.432, 0.184, -0.160, 0.020, 0.000),
        (1.472, 0.145, -0.136, 0.016, 0.000),
    ]
    for zr, hw, y0, curve_y, z_arch in z_rows:
        row = []
        for ic in range(9):
            u = (ic / 8.0) * 2.0 - 1.0  # -1..1
            px = u * hw
            py = y0 + curve_y * (u * u) + 0.032 * max(0.0, abs(u) - 0.65)
            # Recorte central inferior em arco (abre espaço para a barra azul do abdômen!)
            pz = zr + z_arch * math.exp(-(u * 2.4) ** 2)
            row.append(Vector((px, py, pz)))
        chest_grid.append(row)
    make_curved_shell('Chest_MainPlate', chest_grid, 0.020, 'white', 'spine_03', bevel=0.0055)

    # Decalque HRYZ bem nítido e centralizado 2.8 mm À FRENTE da face externa do peitoral!
    # Como Chest_MainPlate tem thick=0.020 com offset=1.0 (para -Y), a superfície externa está em y ~ -0.192
    decal_grid = []
    for ir in range(3):
        v = ir / 2.0
        vz = 1.345 + v * 0.088
        # Interpola y externo exato da placa nessa altura
        y_surf = (-0.172 - 0.020) * (1.0 - v * 0.42) + (-0.160 - 0.020) * (v * 0.42)
        row = []
        for ic in range(9):
            u = (ic / 8.0) * 2.0 - 1.0
            px = u * 0.108
            py = y_surf + 0.015 * (u * u) - 0.0032
            row.append(Vector((px, py, vz)))
        decal_grid.append(row)
    bm = bmesh.new()
    vg = [[bm.verts.new(p) for p in r] for r in decal_grid]
    for r in range(2):
        for c in range(8):
            bm.faces.new((vg[r][c], vg[r][c + 1], vg[r + 1][c + 1], vg[r + 1][c]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv_lay = bm.loops.layers.uv.new('UVMap')
    for r in range(2):
        for c in range(8):
            f = bm.faces[r * 8 + c]
            uvs = [
                (c / 8.0, r / 2.0),
                ((c + 1) / 8.0, r / 2.0),
                ((c + 1) / 8.0, (r + 1) / 2.0),
                (c / 8.0, (r + 1) / 2.0),
            ]
            for lp, uv in zip(f.loops, uvs):
                lp[uv_lay].uv = uv
    dec_chest = link_obj('Chest_HRYZ_Decal', bm, 'decal_chest', 'spine_03', auto_uv=False)
    dec_chest.visible_shadow = False
    dec_chest.visible_diffuse = False
    dec_chest.visible_glossy = False

    # Duas faixas diagonais AZUIS bem nítidas flanqueando o HRYZ sobre o peitoral!
    for s in (-1.0, 1.0):
        make_box(f'Chest_BlueDiag_{s}', (0.112, 0.016, 0.024), (0.128 * s, -0.184, 1.352),
                 'blue', 'spine_03', rot=(math.radians(-6), math.radians(-42 * s), math.radians(-20 * s)), bevel=0.0035, seg=2)
        # Flancos inferiores do peito abraçando as costelas (sem blocos quadrados saltando!)
        make_box(f'Chest_LowerFlank_{s}', (0.088, 0.058, 0.064), (0.132 * s, -0.118, 1.244),
                 'white', 'spine_02', rot=(math.radians(8), math.radians(-24 * s), math.radians(-42 * s)), bevel=0.008, seg=2)
        make_box(f'Chest_FlankVent_{s}', (0.022, 0.062, 0.015), (0.136 * s, -0.120, 1.244),
                 'dark', 'spine_02', rot=(math.radians(8), math.radians(-24 * s), math.radians(-42 * s)), bevel=0.002, seg=1)

    # 6.4 Barra azul central abaixo do peito + 3 placas abdominais segmentadas em V!
    make_box('Abs_BlueBar', (0.098, 0.026, 0.028), (0, -0.156, 1.232), 'blue', 'spine_02',
             rot=(math.radians(10), 0, 0), bevel=0.0045, seg=2)
    abs_specs = [
        (1.174, 0.118, -0.140, 0.048),
        (1.112, 0.104, -0.136, 0.052),
        (1.052, 0.090, -0.132, 0.044),
    ]
    for idx, (za, hw, ya, ha) in enumerate(abs_specs):
        grid = []
        for ir, dz in enumerate((-ha * 0.5, ha * 0.5)):
            w_row = hw * (0.86 if ir == 0 else 1.02)
            row = []
            for ic in range(7):
                u = (ic / 6.0) * 2.0 - 1.0
                row.append(Vector((u * w_row, ya + 0.026 * (u * u), za + dz)))
            grid.append(row)
        make_curved_shell(f'Abs_Plate_{idx}', grid, 0.017, 'white', 'spine_01' if idx > 0 else 'spine_02', bevel=0.0045)

    # 6.5 Cinto Tático Marrom-Oliva + Fivela Gunmetal + 5 Bolsas (2 frente, 2 lados, 1 grande traseira!)
    belt_rings = [
        ellipse_ring(0, 0.006, 0.968, 0.164, 0.122, 32, squircle=2.4),
        ellipse_ring(0, 0.006, 1.024, 0.164, 0.122, 32, squircle=2.4),
    ]
    make_loft('Belt_Webbing', belt_rings, 'brown', 'pelvis', bevel=0.003)

    # Passadores brancos/cinza do cinto
    for sx in (-0.062, 0.062):
        make_box(f'BeltKeeper_{sx:+.2f}', (0.015, 0.022, 0.062), (sx, -0.122, 0.996),
                 'white_seam', 'pelvis', bevel=0.002, seg=1)

    # Fivela central rápida em aço gunmetal
    make_box('Belt_Buckle', (0.072, 0.026, 0.058), (0, -0.130, 0.996), 'steel', 'pelvis', bevel=0.005, seg=2)
    make_box('Belt_BuckleCenter', (0.030, 0.030, 0.036), (0, -0.132, 0.996), 'gunmetal', 'pelvis', bevel=0.003, seg=2)

    def make_pouch(name, size, loc, rot, bone='pelvis', twin=False):
        make_box(name, size, loc, 'brown', bone, rot=rot, bevel=0.010, seg=3)
        aba_s = (size[0] * 1.04, size[1] * 1.08, size[2] * 0.34)
        e = Euler(rot, 'XYZ').to_matrix()
        aba_p = Vector(loc) + e @ Vector((0, 0, size[2] * 0.34))
        make_box(name + '_Flap', aba_s, aba_p, 'brown', bone, rot=rot, bevel=0.008, seg=2)
        offs = (-size[0] * 0.24, size[0] * 0.24) if twin else (0.0,)
        for k, ox in enumerate(offs):
            sp = Vector(loc) + e @ Vector((ox, -size[1] * 0.50 if loc[1] < 0 else size[1] * 0.50, 0.004))
            make_box(f'{name}_Strap_{k}', (0.015, 0.010, size[2] * 0.72), sp, 'brown_dark', bone, rot=rot, bevel=0.002, seg=1)
            cp = Vector(loc) + e @ Vector((ox, -size[1] * 0.53 if loc[1] < 0 else size[1] * 0.53, -size[2] * 0.05))
            make_box(f'{name}_Clip_{k}', (0.018, 0.012, 0.016), cp, 'steel', bone, rot=rot, bevel=0.002, seg=1)

    for s in (-1.0, 1.0):
        make_pouch(f'BeltPouch_Front_{s}', (0.060, 0.054, 0.102), (0.132 * s, -0.112, 0.990), (0, 0, math.radians(-22 * s)))
        make_pouch(f'BeltPouch_Side_{s}', (0.054, 0.060, 0.098), (0.174 * s, 0.026, 0.992), (0, 0, math.radians(-82 * s)))

    # Bolsa grande dupla nas costas do cinto (BACK view!)
    make_pouch('BeltPouch_BackWide', (0.185, 0.068, 0.108), (0.0, 0.146, 0.994), (0, 0, 0), twin=True)

    # 6.6 Codpiece frontal branco + Placa traseira do cóccix + Alças diagonais marrons da pelve
    cod_grid = []
    for ir, (zc, hw, yc) in enumerate(((0.832, 0.042, -0.098), (0.885, 0.064, -0.124), (0.955, 0.078, -0.128))):
        row = []
        for ic in range(5):
            u = (ic / 4.0) * 2.0 - 1.0
            row.append(Vector((u * hw, yc + 0.016 * (u * u), zc)))
        cod_grid.append(row)
    make_curved_shell('Pelvis_Codpiece', cod_grid, 0.018, 'white', 'pelvis', bevel=0.006)

    # Placa traseira branca (abaixo da bolsa traseira, vista BACK!)
    back_pelv = []
    for ir, (zc, hw, yc) in enumerate(((0.865, 0.074, 0.120), (0.935, 0.120, 0.128), (0.975, 0.130, 0.126))):
        row = []
        for ic in range(7):
            u = (ic / 6.0) * 2.0 - 1.0
            row.append(Vector((u * hw, yc - 0.016 * (u * u), zc)))
        back_pelv.append(row)
    make_curved_shell('Pelvis_BackPlate', back_pelv, 0.015, 'white', 'pelvis', bevel=0.005)

    for s in (-1.0, 1.0):
        make_tube(f'PelvisStrap_{s}', [
            (0.108 * s, -0.118, 0.972),
            (0.084 * s, -0.114, 0.908),
            (0.064 * s, -0.098, 0.855),
        ], 0.011, 'brown', 'pelvis', res=6)


# ----------------------------------------------------------------------------------------------------
# 7. Mochila Propulsora HRYZ (Núcleo HRYZ, 2 Pods Verticais com Grades Ciano, 2 Bocais, 2 Mangueiras)
# ----------------------------------------------------------------------------------------------------
def build_backpack():
    C = Vector((0.0, 0.172, 1.352))

    # 7.1 Chassi estrutural escuro traseiro (base que encosta nas costas)
    make_box('Back_Frame', (0.275, 0.086, 0.335), C + Vector((0, -0.026, -0.012)),
             'gunmetal', 'spine_03', bevel=0.015, seg=3)

    # 7.2 Núcleo central branco chanfrado (com decalque HRYZ + vent ciano central inferior!)
    core_rings = [
        ellipse_ring(0, C.y + 0.018, 1.175, 0.088, 0.046, 8, squircle=5.0),
        ellipse_ring(0, C.y + 0.034, 1.265, 0.108, 0.054, 8, squircle=5.0),
        ellipse_ring(0, C.y + 0.038, 1.445, 0.114, 0.056, 8, squircle=5.0),
        ellipse_ring(0, C.y + 0.022, 1.505, 0.092, 0.042, 8, squircle=5.0),
    ]
    make_loft('Back_CoreWhite', core_rings, 'white', 'spine_03', bevel=0.008)

    # Decalque HRYZ central na mochila (sem projetar sombra/AO no casco atrás!)
    bm = bmesh.new()
    y_dec = C.y + 0.0975
    vs = [
        bm.verts.new(Vector((0.072, y_dec, 1.375))),
        bm.verts.new(Vector((-0.072, y_dec, 1.375))),
        bm.verts.new(Vector((-0.072, y_dec, 1.430))),
        bm.verts.new(Vector((0.072, y_dec, 1.430))),
    ]
    f = bm.faces.new(vs)
    uv_lay = bm.loops.layers.uv.new('UVMap')
    for lp, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv_lay].uv = uv
    dec_back = link_obj('Back_HRYZ_Decal', bm, 'decal_back', 'spine_03', auto_uv=False)
    dec_back.visible_shadow = False
    dec_back.visible_diffuse = False
    dec_back.visible_glossy = False

    # Entalhe superior + slot esquerdo abaixo do HRYZ (como na referência!)
    make_box('Back_TopSlot', (0.056, 0.014, 0.015), (0.0, C.y + 0.092, 1.475), 'dark', 'spine_03', bevel=0.002, seg=1)
    make_box('Back_SmallSlot', (0.018, 0.014, 0.046), (0.036, C.y + 0.093, 1.338), 'gunmetal', 'spine_03', bevel=0.002, seg=1)

    # Ventoinha / grade central CIANO ELÉTRICO na parte inferior do núcleo (4 barras horizontais!)
    make_box('Back_CenterVentFrame', (0.084, 0.024, 0.078), (0.0, C.y + 0.084, 1.242), 'dark', 'spine_03', bevel=0.005, seg=2)
    make_box('Back_CenterVentGlow', (0.068, 0.016, 0.062), (0.0, C.y + 0.092, 1.242), 'cyan_glow', 'spine_03', bevel=0.002, seg=1)
    for k in range(3):
        make_box(f'Back_CenterLouver_{k}', (0.070, 0.008, 0.0045), (0.0, C.y + 0.100, 1.224 + k * 0.018),
                 'gunmetal', 'spine_03', bevel=0.001, seg=1)

    # 7.3 Dois pods verticais laterais brancos em V (com grades verticais ciano + detalhe azul no topo)
    for s in (-1.0, 1.0):
        px = 0.130 * s
        make_box(f'Back_SidePod_{s}', (0.078, 0.114, 0.305), (px, C.y + 0.022, 1.388),
                 'white', 'spine_03', rot=(math.radians(-4), math.radians(-5 * s), 0), bevel=0.014, seg=3)
        make_box(f'Back_PodTopBlue_{s}', (0.044, 0.050, 0.016), (px + 0.008 * s, C.y + 0.016, 1.540),
                 'blue', 'spine_03', bevel=0.003, seg=2)
        vp = Vector((px + 0.005 * s, C.y + 0.075, 1.445))
        make_box(f'Back_PodVentFrame_{s}', (0.054, 0.022, 0.106), vp, 'dark', 'spine_03',
                 rot=(math.radians(-4), math.radians(-5 * s), 0), bevel=0.004, seg=2)
        make_box(f'Back_PodVentGlow_{s}', (0.038, 0.014, 0.088), vp + Vector((0, 0.007, 0)), 'cyan_glow', 'spine_03',
                 rot=(math.radians(-4), math.radians(-5 * s), 0), bevel=0.002, seg=1)
        for k in range(4):
            make_box(f'Back_PodLouver_{s}_{k}', (0.040, 0.007, 0.0042), vp + Vector((0, 0.013, -0.027 + k * 0.018)),
                     'gunmetal', 'spine_03', bevel=0.001, seg=1)
        make_box(f'Back_PodLowerSlot_{s}', (0.034, 0.020, 0.068), (px + 0.002 * s, C.y + 0.073, 1.332),
                 'gunmetal', 'spine_03', bevel=0.004, seg=2)
        make_box(f'Back_PodSideBlue_{s}', (0.014, 0.024, 0.042), (px + 0.039 * s, C.y + 0.018, 1.320),
                 'blue', 'spine_03', bevel=0.002, seg=1)

        # 7.4 Dois bocais propulsores circulares inclinados PARA TRÁS (+Y), BAIXO (-Z) e FORA (+sX)!
        np = Vector((0.108 * s, C.y + 0.068, 1.202))
        nrot = (math.radians(60), math.radians(-22 * s), 0)
        axis_out = Euler(nrot, 'XYZ').to_matrix() @ Vector((0, 0, -1))
        make_cyl(f'Back_ThrusterHousing_{s}', 0.047, 0.072, np, 'gunmetal', 'spine_03',
                 rot=nrot, r2=0.036, seg=24, bevel=0.004)
        make_cyl(f'Back_ThrusterRim_{s}', 0.039, 0.016, np + axis_out * 0.034,
                 'steel', 'spine_03', rot=nrot, seg=24, bevel=0.002)
        make_cyl(f'Back_ThrusterCore_{s}', 0.029, 0.012, np + axis_out * 0.038,
                 'cyan_glow', 'spine_03', rot=nrot, seg=20, bevel=0.001)

        # 7.5 Duas mangueiras/cabos flexíveis descendo da mochila até a cintura traseira (BACK view!)
        make_tube(f'Back_Cable_{s}', [
            (0.066 * s, C.y - 0.012, 1.175),
            (0.050 * s, 0.140, 1.105),
            (0.040 * s, 0.130, 1.035),
        ], 0.012, 'ribbed', 'spine_02', res=8)


# ----------------------------------------------------------------------------------------------------
# 8. Ombreiras HRYZ, Bíceps, Cotoveleiras e Antebraços com Barra Azul-Ciano
# ----------------------------------------------------------------------------------------------------
def build_arms_armor():
    for side, s in (('l', 1.0), ('r', -1.0)):
        u0, u1 = J[f'upperarm_{side}'], J[f'lowerarm_{side}']
        l0, l1 = J[f'lowerarm_{side}'], J[f'hand_{side}']
        ub = f'upperarm_{side}'
        lb = f'lowerarm_{side}'

        # 8.1 Ombreira curva esculpida (mapeando emblema circular + HRYZ no centro da face lateral!)
        a_front = math.radians(14 * s)
        a_back = math.radians(166 * s)
        if s > 0:
            ang_a, ang_b = a_front, a_back
        else:
            ang_a, ang_b = a_back, a_front

        pauldron_prof = [
            (0.46, 0.104, 0.102, 0.004 * s, 0.0, ang_a, ang_b),
            (0.30, 0.112, 0.108, 0.006 * s, 0.0, ang_a, ang_b),
            (0.12, 0.114, 0.106, 0.004 * s, 0.0, ang_a, ang_b),
            (-0.06, 0.102, 0.096, -0.004 * s, 0.0, ang_a, ang_b),
            (-0.20, 0.080, 0.076, -0.022 * s, 0.0, ang_a, ang_b),
        ]
        make_limb_shell(f'Pauldron_{side}', u0, u1, pauldron_prof, ang_a, ang_b, 0.014,
                        'pauldron_hryz', ub, n_ang=18, bevel=0.0045, uv_pauldron=True)

        # Borda inferior escura estrutural sob a ombreira
        make_limb_shell(f'PauldronUnder_{side}', u0, u1, [
            (0.54, 0.088, 0.086, 0.002 * s, 0.0, ang_a, ang_b),
            (0.44, 0.096, 0.094, 0.003 * s, 0.0, ang_a, ang_b),
        ], ang_a, ang_b, 0.011, 'gunmetal', ub, n_ang=14, bevel=0.003)

        # 8.2 Placa do Bíceps (branca + detalhe azul frontal + tira tática marrom!)
        make_limb_shell(f'BicepArmor_{side}', u0, u1, [
            (0.75, 0.080, 0.078, 0.002 * s, 0.0, math.radians(16 * s), math.radians(164 * s)),
            (0.55, 0.086, 0.084, 0.003 * s, 0.0, math.radians(12 * s), math.radians(168 * s)),
        ], math.radians(12 * s), math.radians(168 * s), 0.010, 'white', ub, n_ang=14, bevel=0.003)

        make_limb_shell(f'BicepBlue_{side}', u0, u1, [
            (0.73, 0.085, 0.084, 0.002 * s, 0.0, math.radians(18 * s), math.radians(54 * s)),
            (0.59, 0.090, 0.088, 0.002 * s, 0.0, math.radians(18 * s), math.radians(54 * s)),
        ], math.radians(18 * s), math.radians(54 * s), 0.007, 'blue', ub, n_ang=6, bevel=0.002)

        make_limb_loft(f'BicepStrap_{side}', u0, u1, [
            (0.59, 0.073, 0.075),
            (0.69, 0.071, 0.073),
        ], 'brown', ub, seg=22)

        # 8.3 Cotoveleira hexagonal branca atrás do cotovelo (visível em SIDE e BACK!)
        ec = u1 + Vector((0.010 * s, 0.056, 0.004))
        make_box(f'ElbowPad_{side}', (0.060, 0.034, 0.082), ec, 'white', lb,
                 rot=(math.radians(-12), math.radians(8 * s), math.radians(-10 * s)), bevel=0.011, seg=3)

        # 8.4 Braçadeira / Antebraço blindado (branco + painel lateral azul + barra CIANO brilhante!)
        make_limb_shell(f'ForearmArmor_{side}', l0, l1, [
            (0.14, 0.070, 0.072, 0.002 * s, 0.0, math.radians(-26 * s), math.radians(202 * s)),
            (0.46, 0.067, 0.069, 0.002 * s, 0.0, math.radians(-26 * s), math.radians(202 * s)),
            (0.84, 0.056, 0.058, 0.001 * s, 0.0, math.radians(-26 * s), math.radians(202 * s)),
        ], math.radians(-26 * s), math.radians(202 * s), 0.012, 'white', lb, n_ang=18, bevel=0.004)

        make_limb_loft(f'WristCuff_{side}', l0, l1, [
            (0.84, 0.053, 0.055, 0, 0, 2.3),
            (0.98, 0.051, 0.053, 0, 0, 2.3),
        ], 'white', lb, seg=22)

        make_limb_shell(f'ForearmBlue_{side}', l0, l1, [
            (0.24, 0.076, 0.076, 0.003 * s, 0.0, math.radians(62 * s), math.radians(118 * s)),
            (0.76, 0.064, 0.064, 0.002 * s, 0.0, math.radians(62 * s), math.radians(118 * s)),
        ], math.radians(62 * s), math.radians(118 * s), 0.008, 'blue', lb, n_ang=8, bevel=0.0025)

        bar_c = l0.lerp(l1, 0.54) + Vector((0.077 * s, 0.0, 0.0))
        make_box(f'ForearmGlow_{side}', (0.010, 0.016, 0.064), bar_c, 'cyan_glow', lb,
                 rot=(math.radians(-8), math.radians(-10 * s), 0), bevel=0.0025, seg=2)


# ----------------------------------------------------------------------------------------------------
# 9. Coxas Esculpidas, Bolsas de Coxa, Joelheiras, Caneleiras/Panturrilhas Contornadas e Botas Táticas
# ----------------------------------------------------------------------------------------------------
def build_legs_armor():
    for side, s in (('l', 1.0), ('r', -1.0)):
        t0, t1 = J[f'thigh_{side}'], J[f'calf_{side}']
        c0, c1 = J[f'calf_{side}'], J[f'foot_{side}']
        tb = f'thigh_{side}'
        cb = f'calf_{side}'
        fb = f'foot_{side}'

        # 9.1 Armadura de coxa ESCULPIDA e justa (asa superior externa alta no quadril, decaindo para a virilha!)
        d_t, r_t, f_t = limb_frame(t0, t1)
        thigh_grid = []
        n_rows, n_cols = 7, 19
        a0_t, a1_t = math.radians(-26 * s), math.radians(136 * s)
        for ir in range(n_rows):
            vr = ir / (n_rows - 1)
            row = []
            for ic in range(n_cols):
                uc = ic / (n_cols - 1)
                ang = a0_t + (a1_t - a0_t) * uc
                outer_peak = math.exp(-((uc - 0.60) * 2.4) ** 2)
                t_top = 0.18 - 0.20 * outer_peak
                t_bot = 0.78 - 0.04 * abs(uc - 0.30)
                t = t_top + (t_bot - t_top) * vr
                rx = 0.104 * (1.0 - vr) + 0.080 * vr
                ry = 0.108 * (1.0 - vr) + 0.082 * vr
                ridge = 0.008 * math.exp(-((uc - 0.22) * 4.5) ** 2) * (1.0 - 0.3 * vr)
                c = t0.lerp(t1, t) + r_t * (0.002 * s) + f_t * 0.002
                row.append(c + f_t * (math.cos(ang) * (ry + ridge)) + r_t * (math.sin(ang) * rx))
            thigh_grid.append(row)
        make_curved_shell(f'ThighArmor_{side}', thigh_grid, 0.012, 'white', tb, bevel=0.0045)

        # Friso azul na borda interna-superior da coxa (visível na vista FRONT!)
        make_limb_shell(f'ThighBlueTrim_{side}', t0, t1, [
            (0.16, 0.104, 0.108, 0.002 * s, 0.004, math.radians(-30 * s), math.radians(-14 * s)),
            (0.50, 0.096, 0.100, 0.002 * s, 0.004, math.radians(-32 * s), math.radians(-16 * s)),
        ], math.radians(-32 * s), math.radians(-14 * s), 0.007, 'blue', tb, n_ang=6, bevel=0.002)

        # Duas tiras marrons horizontais envolvendo a parte traseira/interna da coxa (visíveis na vista BACK!)
        for k, tz in enumerate((0.36, 0.56)):
            make_limb_loft(f'ThighStrap_{side}_{k}', t0, t1, [
                (tz - 0.030, 0.094 - k * 0.007, 0.096 - k * 0.007),
                (tz + 0.030, 0.092 - k * 0.007, 0.094 - k * 0.007),
            ], 'brown', tb, seg=24)

        # Bolsa/Coldre tático marrom na lateral externa da coxa!
        tp = t0.lerp(t1, 0.44) + Vector((0.108 * s, 0.004, 0.0))
        if s < 0:
            make_box('ThighHolster_R', (0.048, 0.084, 0.148), tp, 'brown', tb,
                     rot=(0, math.radians(-4), 0), bevel=0.011, seg=3)
            make_box('ThighHolsterFlap_R', (0.052, 0.088, 0.046), tp + Vector((0, 0, 0.050)),
                     'brown', tb, rot=(0, math.radians(-4), 0), bevel=0.008, seg=2)
            # Tira tática envolvendo a frente da coxa direita de ponta a ponta + fivela metálica!
            make_limb_shell('ThighFrontStrap_R', t0, t1, [
                (0.41, 0.106, 0.110, 0.002 * s, 0.002, math.radians(-35 * s), math.radians(105 * s)),
                (0.48, 0.104, 0.108, 0.002 * s, 0.002, math.radians(-35 * s), math.radians(105 * s)),
            ], math.radians(-35 * s), math.radians(105 * s), 0.009, 'brown_dark', tb, n_ang=14, bevel=0.002)
            make_box('ThighFrontBuckle_R', (0.036, 0.022, 0.034), (t0.lerp(t1, 0.445).x - 0.010, -0.116, 0.728),
                     'steel', tb, rot=(0, 0, math.radians(8)), bevel=0.003, seg=2)
        else:
            make_box('ThighPouch_L', (0.048, 0.082, 0.158), tp, 'brown', tb,
                     rot=(0, math.radians(4), 0), bevel=0.011, seg=3)
            make_box('ThighPouchFlap_L', (0.052, 0.086, 0.048), tp + Vector((0, 0, 0.052)),
                     'brown', tb, rot=(0, math.radians(4), 0), bevel=0.008, seg=2)

        # 9.2 Joelheira hexagonal branca proeminente + base escura + detalhe AZUL embaixo!
        kc = Vector((t1.x, t1.y - 0.078, t1.z + 0.012))
        make_box(f'KneeBack_{side}', (0.104, 0.036, 0.120), kc + Vector((0, 0.014, 0.004)),
                 'gunmetal', cb, bevel=0.011, seg=2)
        knee_rings = [
            ellipse_ring(kc.x, kc.y + 0.018, kc.z - 0.048, 0.040, 0.017, 6, squircle=2.4),
            ellipse_ring(kc.x, kc.y - 0.006, kc.z,         0.056, 0.026, 6, squircle=2.4),
            ellipse_ring(kc.x, kc.y + 0.016, kc.z + 0.050, 0.044, 0.019, 6, squircle=2.4),
        ]
        make_loft(f'KneeCap_{side}', knee_rings, 'white', cb, bevel=0.0055)
        make_box(f'KneeBlue_{side}', (0.046, 0.024, 0.026), kc + Vector((0, 0.000, -0.054)),
                 'blue', cb, rot=(math.radians(16), 0, 0), bevel=0.004, seg=2)

        # 9.3 Caneleira frontal branca ESCULPIDA (justa, curva anatômica e afinada no tornozelo!)
        d_c, r_c, f_c = limb_frame(c0, c1)
        shin_grid = []
        n_rs, n_cs = 8, 17
        a0_s, a1_s = math.radians(-68 * s), math.radians(82 * s)
        for ir in range(n_rs):
            vr = ir / (n_rs - 1)
            row = []
            for ic in range(n_cs):
                uc = ic / (n_cs - 1)
                ang = a0_s + (a1_s - a0_s) * uc
                front_ness = math.cos(ang)
                t_top = 0.10 + 0.09 * max(0.0, front_ness) ** 2
                t_bot = 0.92 - 0.05 * (1.0 - max(0.0, front_ness))
                t = t_top + (t_bot - t_top) * vr
                # Curva anatômica: panturrilha alta cheia em vr~0.25, afinando bem no tornozelo (vr=1)!
                calf_curve = math.exp(-((vr - 0.22) * 3.0) ** 2) * 0.010
                rx = (0.080 * (1.0 - vr) + 0.056 * vr) + calf_curve
                ry = (0.084 * (1.0 - vr) + 0.060 * vr) + calf_curve
                ridge = 0.012 * (max(0.0, front_ness) ** 4)
                c = c0.lerp(c1, t) + r_c * (0.002 * s) + f_c * (-0.004)
                row.append(c + f_c * (math.cos(ang) * (ry + ridge)) + r_c * (math.sin(ang) * rx))
            shin_grid.append(row)
        make_curved_shell(f'ShinGreave_{side}', shin_grid, 0.012, 'white', cb, bevel=0.0045)

        # Dois detalhes azuis nítidos NA SUPERFÍCIE EXTERNA da caneleira (topo sob o joelho e tornozelo!)
        make_box(f'ShinBlueTop_{side}', (0.032, 0.018, 0.024),
                 c0.lerp(c1, 0.24) + Vector((0, -0.108, 0.0)), 'blue', cb, bevel=0.003, seg=1)
        make_box(f'ShinBlueBot_{side}', (0.030, 0.018, 0.022),
                 c0.lerp(c1, 0.86) + Vector((0, -0.084, 0.0)), 'blue', cb, bevel=0.003, seg=1)

        # 9.4 Placa curva ESCULPIDA da Panturrilha superior branca (sobrepõe a lateral da caneleira sem fresta!)
        calf_grid = []
        n_rc, n_cc = 7, 17
        a0_c, a1_c = math.radians(74 * s), math.radians(286 * s)
        for ir in range(n_rc):
            vr = ir / (n_rc - 1)
            row = []
            for ic in range(n_cc):
                uc = ic / (n_cc - 1)
                ang = a0_c + (a1_c - a0_c) * uc
                back_ness = max(0.0, -math.cos(ang))
                # Topo sobe nas laterais e faz um V/U atrás do joelho; base faz asa fluida sobre o cano escuro!
                t_top = 0.13 + 0.07 * back_ness
                t_bot = 0.38 + 0.17 * back_ness
                t = t_top + (t_bot - t_top) * vr
                belly = 0.020 * math.sin(vr * math.pi) * (0.25 + 0.75 * back_ness)
                rx = (0.082 * (1.0 - vr) + 0.070 * vr)
                ry = (0.086 * (1.0 - vr) + 0.072 * vr) + belly
                c = c0.lerp(c1, t) + f_c * 0.004
                row.append(c + f_c * (math.cos(ang) * ry) + r_c * (math.sin(ang) * rx))
            calf_grid.append(row)
        make_curved_shell(f'CalfWrap_{side}', calf_grid, 0.012, 'white', cb, bevel=0.0045)

        make_limb_shell(f'CalfLowerDark_{side}', c0, c1, [
            (0.44, 0.068, 0.072, 0.0, 0.004, math.radians(95 * s), math.radians(265 * s)),
            (0.88, 0.056, 0.060, 0.0, 0.004, math.radians(95 * s), math.radians(265 * s)),
        ], math.radians(95 * s), math.radians(265 * s), 0.010, 'gunmetal', cb, n_ang=12, bevel=0.003)

        # Pivô/disco circular do tornozelo (lado externo, destaque na vista SIDE!)
        ap = Vector((c1.x + 0.060 * s, c1.y - 0.004, c1.z + 0.004))
        make_cyl(f'AnkleDiscOut_{side}', 0.026, 0.016, ap, 'white', fb, rot=(0, math.pi / 2, 0), seg=20, bevel=0.003)
        make_cyl(f'AnkleBoltOut_{side}', 0.014, 0.020, ap + Vector((0.003 * s, 0, 0)),
                 'gunmetal', fb, rot=(0, math.pi / 2, 0), seg=16, bevel=0.002)

        # 9.5 Bota Tática Pesada (sola tratorada alongada + biqueira branca + peito do pé branco + tira escura + calcanhar!)
        fx = c1.x + 0.004 * s
        sole_rings = [
            ellipse_ring(fx, -0.042, 0.000, 0.062, 0.152, 24, squircle=3.2),
            ellipse_ring(fx, -0.042, 0.034, 0.066, 0.155, 24, squircle=3.2),
        ]
        make_loft(f'BootSole_{side}', sole_rings, 'sole', fb, bevel=0.004)
        for ky in (-0.154, -0.112, -0.070, -0.024, 0.022, 0.068):
            make_box(f'BootTread_{side}_{ky:+.2f}', (0.134, 0.020, 0.016), (fx, ky, 0.012),
                     'dark', fb, bevel=0.002, seg=1)

        boot_rings = [
            ellipse_ring(fx, -0.036, 0.032, 0.058, 0.140, 24, squircle=2.8),
            ellipse_ring(fx, -0.024, 0.072, 0.056, 0.124, 24, squircle=2.6),
            ellipse_ring(fx,  0.005, 0.116, 0.054, 0.078, 24, squircle=2.4),
        ]
        make_loft(f'BootBody_{side}', boot_rings, 'gunmetal', fb, bevel=0.004)

        toe_rings = [
            ellipse_ring(fx, -0.126, 0.036, 0.056, 0.058, 16, squircle=3.2),
            ellipse_ring(fx, -0.116, 0.066, 0.050, 0.048, 16, squircle=3.0),
            ellipse_ring(fx, -0.100, 0.082, 0.042, 0.032, 16, squircle=2.6),
        ]
        make_loft(f'BootToeCap_{side}', toe_rings, 'white', fb, bevel=0.005)

        make_box(f'BootInstepWhite_{side}', (0.112, 0.072, 0.056), (fx, -0.056, 0.088),
                 'white', fb, rot=(math.radians(-26), 0, 0), bevel=0.010, seg=3)
        make_box(f'BootStrapDark_{side}', (0.120, 0.026, 0.022), (fx, -0.082, 0.070),
                 'dark', fb, rot=(math.radians(-28), 0, 0), bevel=0.003, seg=2)

        make_box(f'BootHeelWhite_{side}', (0.112, 0.062, 0.076), (fx, 0.068, 0.072),
                 'white', fb, rot=(math.radians(8), 0, 0), bevel=0.010, seg=3)


# ----------------------------------------------------------------------------------------------------
# 10. Montagem Completa + Armature Humanoide UE-compatível + Exportação
# ----------------------------------------------------------------------------------------------------
build_undersuit()
build_helmet()
build_torso_armor()
build_backpack()
build_arms_armor()
build_legs_armor()

# Cria Armature completo compatível com UE/Three.js
arm_data = bpy.data.armatures.new('HryzTrooperRig')
arm_obj = bpy.data.objects.new('HryzTrooperRig', arm_data)
scene.collection.objects.link(arm_obj)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.mode_set(mode='EDIT')

bone_defs = [
    ('pelvis', None, J['pelvis'], J['spine_01']),
    ('spine_01', 'pelvis', J['spine_01'], J['spine_02']),
    ('spine_02', 'spine_01', J['spine_02'], J['spine_03']),
    ('spine_03', 'spine_02', J['spine_03'], J['neck_01']),
    ('neck_01', 'spine_03', J['neck_01'], J['head']),
    ('head', 'neck_01', J['head'], J['head_top']),
]
for side in ('l', 'r'):
    bone_defs += [
        (f'clavicle_{side}', 'spine_03', J[f'clavicle_{side}'], J[f'upperarm_{side}']),
        (f'upperarm_{side}', f'clavicle_{side}', J[f'upperarm_{side}'], J[f'lowerarm_{side}']),
        (f'lowerarm_{side}', f'upperarm_{side}', J[f'lowerarm_{side}'], J[f'hand_{side}']),
        (f'hand_{side}', f'lowerarm_{side}', J[f'hand_{side}'], J[f'hand_tip_{side}']),
        (f'thigh_{side}', 'pelvis', J[f'thigh_{side}'], J[f'calf_{side}']),
        (f'calf_{side}', f'thigh_{side}', J[f'calf_{side}'], J[f'foot_{side}']),
        (f'foot_{side}', f'calf_{side}', J[f'foot_{side}'], J[f'ball_{side}']),
        (f'ball_{side}', f'foot_{side}', J[f'ball_{side}'], J[f'toe_{side}']),
    ]

ebones = {}
for bname, pname, head, tail in bone_defs:
    eb = arm_data.edit_bones.new(bname)
    eb.head = head
    eb.tail = tail
    if pname:
        eb.parent = ebones[pname]
    ebones[bname] = eb

bpy.ops.object.mode_set(mode='OBJECT')

# Atribui vertex groups rígidos/suaves por peça e une em uma malha limpa vinculada ao Armature
all_bones = [b[0] for b in bone_defs]
for obj, bname in PARTS:
    vg = obj.vertex_groups.new(name=bname)
    vg.add(range(len(obj.data.vertices)), 1.0, 'REPLACE')
    obj.parent = arm_obj
    md = obj.modifiers.new('Armature', 'ARMATURE')
    md.object = arm_obj

# Contagem de polígonos
total_tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o, _ in PARTS)
print(f'[HRYZ TROOPER] Total pecas={len(PARTS)}, tris={total_tris:,}')

# Salva .blend (com texturas empacotadas) e .glb na pasta do personagem
blend_path = os.path.join(AQUI, 'hryz_trooper.blend')
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print('[SAVED BLEND]', blend_path)

glb_path = os.path.join(AQUI, 'hryz_trooper.glb')
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(
    filepath=glb_path,
    use_selection=True,
    export_format='GLB',
    export_image_format='JPEG',
    export_jpeg_quality=90,
    export_skins=True,
    export_animations=False,
    export_yup=True,
)
print('[SAVED GLB]', glb_path, f'{os.path.getsize(glb_path) / 1e6:.2f} MB')

# ----------------------------------------------------------------------------------------------------
# 11. Renderização de Estúdio (Cycles CPU + OpenImageDenoise + AgX) no fundo verde-grafite da referência
# ----------------------------------------------------------------------------------------------------
world = bpy.data.worlds.new('StudioWorld')
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
bg = wn['Background']
# Fundo escuro verde-musgo/grafite idêntico à referência (#212D25) para a câmera,
# enquanto o ambiente de reflexo recebe iluminação neutra suave para dar volume aos metais e viseira!
lp = wn.new('ShaderNodeLightPath')
bg_env = wn.new('ShaderNodeBackground')
bg_env.inputs['Color'].default_value = (0.45, 0.50, 0.56, 1.0)
bg_env.inputs['Strength'].default_value = 0.72
bg.inputs['Color'].default_value = (0.036, 0.056, 0.042, 1.0)  # ~ #243028 em AgX
bg.inputs['Strength'].default_value = 1.0
mix = wn.new('ShaderNodeMixShader')
wl.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
wl.new(bg_env.outputs['Background'], mix.inputs[1])
wl.new(bg.outputs['Background'], mix.inputs[2])
wl.new(mix.outputs['Shader'], wn['World Output'].inputs['Surface'])

# Chão sutil para sombra de contato sob as botas (como na folha de referência!)
bm_fl = bmesh.new()
bmesh.ops.create_circle(bm_fl, cap_ends=True, radius=1.2, segments=32)
me_fl = bpy.data.meshes.new('StudioFloor')
bm_fl.to_mesh(me_fl)
bm_fl.free()
fl_obj = bpy.data.objects.new('StudioFloor', me_fl)
scene.collection.objects.link(fl_obj)
fl_obj.location = Vector((0, 0, -0.001))
fl_obj.is_shadow_catcher = True

# Iluminação 4 pontos de estúdio (Key + Fill frio + BackKey + Rim lateral)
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

add_area('KeyLight',  (-2.0, -3.0, 2.8), (0, 0, 1.15), 255, 2.0, (1.0, 0.98, 0.94))
add_area('FillLight', (2.6, -2.2, 1.6),  (0, 0, 1.05), 110, 2.8, (0.82, 0.91, 1.0))
add_area('BackKey',   (1.8, 3.0, 2.6),   (0, 0, 1.15), 215, 2.0, (0.95, 0.97, 1.0))
add_area('BackFill',  (-2.2, 2.4, 1.5),  (0, 0, 1.05), 100, 2.6, (0.85, 0.92, 1.0))
add_area('SideKey',   (-3.2, -0.3, 2.3), (0, 0, 1.10), 130, 2.2, (0.96, 0.98, 1.0))

scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = SAMPLES
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.03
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
    # 3 vistas ortográficas exatas para montar a prancha FRONT | SIDE | BACK igual à referência!
    ('front',      (0.0, -4.5, 0.92),  (0.0, 0.0, 0.92),  'ORTHO', 2.02, 560, 960),
    ('side',       (-4.5, 0.0, 0.92),  (0.0, 0.0, 0.92),  'ORTHO', 2.02, 560, 960),
    ('back',       (0.0, 4.5, 0.92),   (0.0, 0.0, 0.92),  'ORTHO', 2.02, 560, 960),
    # Vistas heroicas de inspeção (3/4 + close rosto/peito + close costas/mochila)
    ('hero_3q',    (-2.2, -3.5, 1.16), (0.0, 0.0, 0.95),  'PERSP', 78.0, 760, 1080),
    ('close_head', (-0.52, -1.55, 1.56),(0.0, -0.02, 1.48),'PERSP', 85.0, 760, 760),
    ('close_back', (0.68, 1.82, 1.48), (0.0, 0.10, 1.38), 'PERSP', 82.0, 760, 760),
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
