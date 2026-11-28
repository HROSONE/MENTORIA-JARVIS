#!/usr/bin/env python3
"""
Constrói no Blender 4.0 o Guerreiro Marciano (Traje Tático de Combate Espacial) e o Fuzil de Plasma
fiel às folhas de referência enviadas pelo usuário:
  1. Capacete tático branco-titânio & grafite com viseira metálica dourado-bronze em V, lanterna lateral dupla,
     módulo óptico lateral, respirador no queixo e mangueiras traseiras corrugadas;
  2. Peitoral e placas abdominais cinza-carbono segmentadas com frisos LED laranja luminosos e mangueira peitoral;
  3. Jetpack tático alado branco-titânio & grafite nas costas com 2 propulsores laterais, aletas e cilindro inferior;
  4. Computador holográfico azul no pulso esquerdo + lâmina tática retrátil no antebraço esquerdo;
  5. Bolsas táticas verde-oliva no cinto e nas coxas, joelheiras de carbono e caneleiras com LEDs laranjas;
  6. Fuzil de Plasma (fuzil_plasma.glb) com bobina laranja, câmara de plasma azul, pente curvo translúcido azul,
     mira holográfica e peças móveis (Ferrolho, Gatilho, Carregador, Boca, Ejecao, Apoio) p/ jogo/armas.js!

Exporta:
  - videos/biblioteca3d/personagens/guerreiro_marte/guerreiro_marte_jogo.glb (esqueleto 53 ossos 100% compatível)
  - videos/biblioteca3d/objetos/armas/fuzil_plasma.glb
  - Render Cycles de estúdio (Turnaround 3 vistas + Fuzil de Plasma)
"""
import math
import os
import sys
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler, kdtree

DIR = os.path.dirname(os.path.abspath(__file__))
BASE_GLB = os.path.abspath(os.path.join(DIR, '..', 'realistas', 'maratonista.glb'))
OUT_PERS_GLB = os.path.join(DIR, 'guerreiro_marte_jogo.glb')
OUT_ARMA_GLB = os.path.abspath(os.path.join(DIR, '..', '..', 'objetos', 'armas', 'fuzil_plasma.glb'))

ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT_TURN = ARGV[ARGV.index('--turnaround') + 1] if '--turnaround' in ARGV else os.path.join(DIR, 'previa_guerreiro.png')


def srgb_lin(c):
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)


def novo_mat(nome, cor_srgb, rough=0.45, metal=0.1, emissao=None, forca_em=0.0, coat=0.0, alpha=1.0):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*srgb_lin(cor_srgb), 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if 'Coat Weight' in b.inputs and coat > 0:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.08
    if emissao is not None and forca_em > 0:
        b.inputs['Emission Color'].default_value = (*srgb_lin(emissao), 1.0)
        b.inputs['Emission Strength'].default_value = forca_em
    if alpha < 0.999:
        b.inputs['Alpha'].default_value = alpha
        m.blend_method = 'BLEND'
    return m


# ==============================================================================
# PARTE A — CONSTRUIR E EXPORTAR O FUZIL DE PLASMA (fuzil_plasma.glb)
# ==============================================================================
def construir_fuzil_plasma():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M = {
        'grafite':   novo_mat('ArmaGrafite',   (0.24, 0.25, 0.27), rough=0.38, metal=0.72),
        'polimero':  novo_mat('ArmaPolimero',  (0.11, 0.12, 0.13), rough=0.62, metal=0.12),
        'titanio':   novo_mat('ArmaTitanio',   (0.56, 0.58, 0.61), rough=0.28, metal=0.90),
        'alma':      novo_mat('ArmaAlma',      (0.03, 0.03, 0.04), rough=0.80, metal=0.30),
        'bobina_lar':novo_mat('BobinaLaranja', (1.00, 0.42, 0.06), rough=0.22, metal=0.40, emissao=(1.00, 0.44, 0.05), forca_em=4.8),
        'plasma_az': novo_mat('PlasmaAzul',    (0.18, 0.72, 1.00), rough=0.14, metal=0.15, emissao=(0.14, 0.68, 1.00), forca_em=6.2),
        'mag_trans': novo_mat('PentePlasma',   (0.20, 0.56, 0.92), rough=0.16, metal=0.10, emissao=(0.12, 0.58, 1.00), forca_em=2.4),
        'lente_holo':novo_mat('LenteHolo',     (0.14, 0.85, 0.98), rough=0.06, metal=0.20, emissao=(0.15, 0.88, 1.00), forca_em=3.2),
    }

    def caixa(nome, x0, x1, y0, y1, z0, z1, mt, bevel=0.0018, rot=None, piv=None):
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.name = nome
        o.scale = (x1 - x0, y1 - y0, z1 - z0)
        o.location = ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5)
        bpy.ops.object.transform_apply(location=False, scale=True)
        if bevel > 0:
            md = o.modifiers.new('b', 'BEVEL')
            md.width = bevel
            md.segments = 2
            md.limit_method = 'ANGLE'
            bpy.ops.object.modifier_apply(modifier='b')
        if rot is not None:
            pv = Vector(piv if piv else o.location)
            o.location = pv + Matrix.Rotation(rot[1], 3, rot[0]) @ (o.location - pv)
            o.rotation_euler = Euler({'X': (rot[1], 0, 0), 'Y': (0, rot[1], 0), 'Z': (0, 0, rot[1])}[rot[0]])
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        o.data.materials.append(mt)
        bpy.ops.object.shade_smooth(use_auto_smooth=True, auto_smooth_angle=math.radians(38))
        return o

    def cil(nome, r, y0, y1, x, z, mt, n=20, r2=None):
        bpy.ops.mesh.primitive_cone_add(
            vertices=n, radius1=r, radius2=r if r2 is None else r2,
            depth=abs(y1 - y0), location=(x, (y0 + y1) * 0.5, z), rotation=(math.pi * 0.5, 0, 0)
        )
        o = bpy.context.object
        o.name = nome
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        o.data.materials.append(mt)
        bpy.ops.object.shade_smooth(use_auto_smooth=True, auto_smooth_angle=math.radians(38))
        return o

    def vazio(nome, loc, pai=None):
        e = bpy.data.objects.new(nome, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = loc
        e.empty_display_size = 0.015
        if pai:
            e.parent = pai
        return e

    def juntar(objs, nome):
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join()
        objs[0].name = nome
        return objs[0]

    # Eixos idênticos a criar_armas.py: cano para -Y, +Z para cima, origem no topo do cabo (mão direita)!
    raiz = vazio('FuzilPlasma', (0, 0, 0))
    zc = 0.048
    pc = []

    # 1. Receptor superior/inferior chanfrado cinza-grafite + trilho Picatinny longo
    pc.append(caixa('rec_sup', -0.0175, 0.0175, -0.175, 0.115, 0.022, 0.074, M['grafite'], 0.003))
    pc.append(caixa('rec_inf', -0.0160, 0.0160, -0.115, 0.082, -0.012, 0.024, M['polimero'], 0.003))
    pc.append(caixa('poco_mag', -0.0168, 0.0168, -0.112, -0.036, -0.042, -0.006, M['grafite'], 0.0025))
    for k in range(22):
        y_t = -0.430 + k * 0.024
        pc.append(caixa(f'rail_{k}', -0.0115, 0.0115, y_t, y_t + 0.013, 0.074, 0.081, M['titanio'], 0.0007))

    # 2. Guarda-mão futurista recortado revelando a BOBINA LARANJA + CÂMARA DE PLASMA AZUL!
    pc.append(caixa('shroud_top', -0.0185, 0.0185, -0.455, -0.170, 0.062, 0.075, M['grafite'], 0.002))
    pc.append(caixa('shroud_bot', -0.0195, 0.0195, -0.455, -0.165, 0.004, 0.026, M['polimero'], 0.0025))
    for sgn in (-1, 1):
        pc.append(caixa(f'shroud_lat_{sgn}', sgn * 0.0165 - 0.0035, sgn * 0.0165 + 0.0035, -0.455, -0.405, 0.024, 0.064, M['grafite'], 0.0015))
        pc.append(caixa(f'shroud_mid_{sgn}', sgn * 0.0165 - 0.0035, sgn * 0.0165 + 0.0035, -0.315, -0.285, 0.024, 0.064, M['grafite'], 0.0015))
        # Fendas inferiores de ventilação
        for fv in range(4):
            yf = -0.415 + fv * 0.045
            pc.append(caixa(f'vent_{sgn}_{fv}', sgn * 0.020 - 0.002, sgn * 0.020 + 0.002, yf, yf + 0.024, 0.010, 0.019, M['alma'], 0.0004))

    # Núcleo energético interno: metade traseira Bobina Laranja + metade dianteira Plasma Azul!
    pc.append(cil('nucleo_eixo', 0.0115, -0.440, -0.180, 0, zc, M['titanio'], n=18))
    for kb in range(8):
        yb = -0.295 + kb * 0.014
        pc.append(cil(f'anel_bob_{kb}', 0.0148, yb, yb + 0.008, 0, zc, M['bobina_lar'], n=18))
    pc.append(cil('camara_plasma', 0.0142, -0.415, -0.315, 0, zc, M['plasma_az'], n=20))

    # 3. Cano duplo futurista: emissor superior com fendas azuis + lançador secundário inferior com núcleo laranja!
    pc.append(cil('cano_sup', 0.0112, -0.555, -0.450, 0, zc + 0.004, M['titanio'], n=20))
    pc.append(cil('boca_azul', 0.0132, -0.565, -0.505, 0, zc + 0.004, M['plasma_az'], n=20))
    pc.append(caixa('fenda_boca_sup', -0.014, 0.014, -0.567, -0.515, zc + 0.001, zc + 0.007, M['grafite'], 0.0008))
    pc.append(cil('cano_inf', 0.0102, -0.545, -0.435, 0, 0.016, M['grafite'], n=18))
    pc.append(cil('boca_lar', 0.0068, -0.548, -0.510, 0, 0.016, M['bobina_lar'], n=16))

    # 4. Coronha tática vazada + cabo de força laranja + empunhadura ergonômica
    pc.append(caixa('stock_top', -0.0155, 0.0155, 0.110, 0.295, 0.040, 0.068, M['polimero'], 0.003))
    pc.append(caixa('stock_strut', -0.0110, 0.0110, 0.130, 0.285, -0.018, 0.004, M['grafite'], 0.002, rot=('X', math.radians(14)), piv=(0, 0.21, 0)))
    pc.append(caixa('soleira', -0.0180, 0.0180, 0.288, 0.312, -0.038, 0.072, M['polimero'], 0.004))
    pc.append(cil('cabo_energia', 0.0036, 0.065, 0.195, 0.0, 0.012, M['bobina_lar'], n=12))
    pc.append(caixa('grip', -0.0148, 0.0148, -0.012, 0.032, -0.112, 0.002, M['polimero'], 0.0045, rot=('X', math.radians(-21)), piv=(0, 0.018, 0)))
    pc.append(caixa('guarda_mato', -0.0055, 0.0055, -0.078, 0.002, -0.034, -0.026, M['grafite'], 0.0015))

    # 5. Mira holográfica tática sobre o trilho
    pc.append(caixa('holo_base', -0.0175, 0.0175, -0.085, 0.022, 0.080, 0.096, M['grafite'], 0.0025))
    pc.append(caixa('holo_arco', -0.0185, 0.0185, -0.068, 0.010, 0.095, 0.126, M['polimero'], 0.003))
    pc.append(caixa('holo_lente', -0.0135, 0.0135, -0.056, -0.050, 0.097, 0.120, M['lente_holo'], 0.0005))

    corpo = juntar(pc, 'Corpo')
    corpo.parent = raiz

    # Peças móveis p/ Armas.atualizar() em jogo/armas.js
    fe = [
        caixa('ferr_bloco', 0.009, 0.0168, -0.065, 0.008, 0.038, 0.058, M['titanio'], 0.001),
        caixa('ferr_alav', -0.018, 0.018, -0.145, -0.125, 0.052, 0.062, M['titanio'], 0.0015),
    ]
    ferrolho = juntar(fe, 'Ferrolho')
    ferrolho.parent = raiz

    gat = caixa('Gatilho', -0.0036, 0.0036, -0.048, -0.039, -0.024, 0.000, M['titanio'], 0.0012, rot=('X', math.radians(12)), piv=(0, -0.042, 0))
    gat.parent = raiz

    # Carregador curvo translúcido com coluna luminosa azul de células de plasma!
    gomos = []
    p = Vector((0, -0.072, -0.034))
    ang = 0.0
    for k in range(6):
        c_ext = caixa(f'mg_e_{k}', -0.0132, 0.0132, -0.026, 0.026, -0.030, 0.0, M['grafite'] if k in (0, 5) else M['mag_trans'], 0.0015)
        c_ext.rotation_euler = (ang, 0, 0)
        c_ext.location = p.copy()
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action='DESELECT')
        c_ext.select_set(True)
        bpy.context.view_layer.objects.active = c_ext
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        gomos.append(c_ext)
        if 1 <= k <= 4:
            c_luz = caixa(f'mg_l_{k}', -0.0142, 0.0142, -0.009, 0.009, -0.026, -0.004, M['plasma_az'], 0.0008)
            c_luz.rotation_euler = (ang, 0, 0)
            c_luz.location = p.copy()
            bpy.context.view_layer.update()
            bpy.ops.object.select_all(action='DESELECT')
            c_luz.select_set(True)
            bpy.context.view_layer.objects.active = c_luz
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            gomos.append(c_luz)
        p = p + Matrix.Rotation(ang, 3, 'X') @ Vector((0, 0, -0.029))
        ang += math.radians(5.2)

    car = juntar(gomos, 'Carregador')
    car.parent = raiz

    vazio('Boca', (0, -0.568, zc + 0.004), raiz)
    vazio('Ejecao', (0.018, -0.030, 0.050), raiz)
    vazio('Apoio', (0, -0.320, 0.006), raiz)

    os.makedirs(os.path.dirname(OUT_ARMA_GLB), exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    raiz.select_set(True)
    for ch in raiz.children_recursive:
        ch.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT_ARMA_GLB, export_format='GLB', use_selection=True, export_apply=True)
    print('Fuzil de Plasma exportado em:', OUT_ARMA_GLB)


# ==============================================================================
# PARTE B — CONSTRUIR O GUERREIRO MARCIANO (53 OSSOS) + RENDER DE ESTÚDIO
# ==============================================================================
def construir_guerreiro_marte():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    bpy.ops.import_scene.gltf(filepath=BASE_GLB)
    bpy.context.view_layer.update()

    arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
    arm.name = 'guerreiro_marte'
    arm.data.name = 'guerreiro_marte_rig'

    src_corpo = bpy.data.objects['corpo']
    src_roupa = bpy.data.objects['roupa']
    src_sapatos = bpy.data.objects['sapatos']
    for o in list(bpy.data.objects):
        if o not in (arm, src_corpo, src_roupa, src_sapatos):
            bpy.data.objects.remove(o, do_unlink=True)

    BONES_W = {b.name: (arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local) for b in arm.data.bones}
    BONE_NAMES = [b.name for b in arm.data.bones]

    MATS = {
        'tecido':     novo_mat('MatTecidoTatico',  (0.16, 0.17, 0.18), rough=0.68, metal=0.08),
        'carbono':    novo_mat('MatPlacaCarbono',  (0.19, 0.20, 0.22), rough=0.34, metal=0.45, coat=0.22),
        'grafite':    novo_mat('MatGrafiteArmadura',(0.28, 0.30, 0.32), rough=0.36, metal=0.58),
        'titanio_br': novo_mat('MatTitanioBranco', (0.76, 0.77, 0.75), rough=0.30, metal=0.35, coat=0.20),
        'oliva':      novo_mat('MatBolsaOliva',    (0.28, 0.30, 0.23), rough=0.82, metal=0.04),
        'viseira_ouro':novo_mat('MatViseiraOuro',  (0.86, 0.56, 0.24), rough=0.07, metal=0.96, coat=0.85),
        'led_laranja':novo_mat('MatLedLaranja',    (1.00, 0.45, 0.05), rough=0.18, metal=0.10, emissao=(1.00, 0.44, 0.04), forca_em=5.5),
        'holo_azul':  novo_mat('MatHoloAzul',      (0.16, 0.80, 1.00), rough=0.12, metal=0.10, emissao=(0.14, 0.78, 1.00), forca_em=4.6),
        'lamina_aco': novo_mat('MatLaminaAco',     (0.78, 0.81, 0.85), rough=0.16, metal=0.96),
        'mangueira':  novo_mat('MatMangueira',     (0.10, 0.11, 0.12), rough=0.58, metal=0.22),
        'led_verde':  novo_mat('MatLedLanterna',   (0.75, 1.00, 0.45), rough=0.12, metal=0.10, emissao=(0.75, 1.00, 0.42), forca_em=4.5),
    }

    def copiar_mundo(src, nome):
        me = src.data.copy()
        ob = bpy.data.objects.new(nome, me)
        scene.collection.objects.link(ob)
        if ob.data.shape_keys:
            ob.shape_key_clear()
        mw = src.matrix_world.copy()
        me.transform(mw)
        me.update()
        ob.matrix_world = Matrix.Identity(4)
        return ob

    def parentar_no_rig(ob):
        for name in BONE_NAMES:
            if name not in ob.vertex_groups:
                ob.vertex_groups.new(name=name)
        ob.parent = arm
        ob.matrix_parent_inverse = arm.matrix_world.inverted()
        mod = ob.modifiers.new('Armature', 'ARMATURE')
        mod.object = arm

    # 1. LUVAS TÁTICAS ARTICULADAS DE 5 DEDOS
    luvas = copiar_mundo(src_corpo, 'LuvasGuerreiro')
    la_l0, la_l1 = BONES_W['lowerarm_l']
    la_r0, la_r1 = BONES_W['lowerarm_r']
    dir_l = (la_l1 - la_l0).normalized()
    dir_r = (la_r1 - la_r0).normalized()
    len_l = (la_l1 - la_l0).length
    bm = bmesh.new()
    bm.from_mesh(luvas.data)
    bm.verts.ensure_lookup_table()
    bm.normal_update()
    apagar = []
    for v in bm.verts:
        p = v.co
        s = ((p - la_l0).dot(dir_l) if p.x >= 0 else (p - la_r0).dot(dir_r)) / len_l
        if s < 0.84 or p.z > 1.32 or abs(p.x) < 0.36:
            apagar.append(v)
        else:
            v.co = p + v.normal * 0.0022
    bmesh.ops.delete(bm, geom=apagar, context='VERTS')
    bm.to_mesh(luvas.data)
    bm.free()
    luvas.data.materials.clear()
    luvas.data.materials.append(MATS['tecido'])
    for p in luvas.data.polygons:
        p.use_smooth = True
    parentar_no_rig(luvas)

    # 2. TRAJE BASE TÁTICO CONTÍNUO (VOXEL 0.0105 -> LEVE E ROBUSTO!)
    c_body = copiar_mundo(src_corpo, '_t_c')
    c_roupa = copiar_mundo(src_roupa, '_t_r')
    c_sap = copiar_mundo(src_sapatos, '_t_s')

    w_obs = [copiar_mundo(src_corpo, '_wc'), copiar_mundo(src_roupa, '_wr'), copiar_mundo(src_sapatos, '_ws')]
    bpy.ops.object.select_all(action='DESELECT')
    for o in w_obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = w_obs[0]
    bpy.ops.object.join()
    fonte_pesos = bpy.context.active_object

    bm = bmesh.new()
    bm.from_mesh(c_body.data)
    apagar = []
    for v in bm.verts:
        p = v.co
        if p.z > 1.585:
            apagar.append(v)
        elif abs(p.x) > 0.36 and p.z < 1.35:
            s = ((p - la_l0).dot(dir_l) if p.x >= 0 else (p - la_r0).dot(dir_r)) / len_l
            if s > 0.88:
                apagar.append(v)
    bmesh.ops.delete(bm, geom=apagar, context='VERTS')
    bm.to_mesh(c_body.data)
    bm.free()

    # Expande canelas e braços radialmente ANTES do Remesh p/ calça e mangas táticas 100% lisas!
    cf_l0, cf_l1 = BONES_W['calf_l']
    cf_r0, cf_r1 = BONES_W['calf_r']
    for v in c_body.data.vertices:
        p = v.co
        if 0.06 < p.z < 0.64:
            a0, a1 = (cf_l0, cf_l1) if p.x >= 0 else (cf_r0, cf_r1)
            ab = a1 - a0
            t = max(0.0, min(1.0, (p - a0).dot(ab) / ab.length_squared))
            eixo = a0 + ab * t
            rad = p - eixo
            k_cf = math.sin(min(1.0, max(0.0, (p.z - 0.06) / 0.58)) * math.pi)
            v.co = eixo + rad * (1.0 + 0.38 * k_cf)
        elif abs(p.x) > 0.20 and p.z > 1.05:
            v.co = p + v.normal * 0.009
    c_body.data.update()

    for ob in (c_body, c_roupa, c_sap):
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        sol = ob.modifiers.new('Sol', 'SOLIDIFY')
        sol.thickness = 0.032
        sol.offset = -1.0
        sol.use_rim = True
        bpy.ops.object.modifier_apply(modifier='Sol')

    bpy.ops.object.select_all(action='DESELECT')
    for ob in (c_body, c_roupa, c_sap):
        ob.select_set(True)
    bpy.context.view_layer.objects.active = c_body
    bpy.ops.object.join()
    traje = bpy.context.active_object
    traje.name = 'TrajeTaticoBase'

    rem = traje.modifiers.new('Rem', 'REMESH')
    rem.mode = 'VOXEL'
    rem.voxel_size = 0.0105
    rem.use_smooth_shade = True
    bpy.ops.object.modifier_apply(modifier='Rem')

    sm = traje.modifiers.new('Sm', 'SMOOTH')
    sm.factor = 0.58
    sm.iterations = 7
    bpy.ops.object.modifier_apply(modifier='Sm')

    if hasattr(traje.data, 'calc_normals'):
        traje.data.calc_normals()
    for v in traje.data.vertices:
        if v.co.z > 0.03:
            v.co = v.co + v.normal * 0.0055
    traje.data.update()

    for name in BONE_NAMES:
        if name not in traje.vertex_groups:
            traje.vertex_groups.new(name=name)
    dt = traje.modifiers.new('DT', 'DATA_TRANSFER')
    dt.object = fonte_pesos
    dt.use_vert_data = True
    dt.data_types_verts = {'VGROUP_WEIGHTS'}
    dt.vert_mapping = 'POLYINTERP_NEAREST'
    bpy.ops.object.modifier_apply(modifier='DT')
    bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
    bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.45, repeat=2)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
    bpy.ops.object.mode_set(mode='OBJECT')

    bpy.data.objects.remove(fonte_pesos, do_unlink=True)
    for o in (src_corpo, src_roupa, src_sapatos):
        bpy.data.objects.remove(o, do_unlink=True)

    traje.data.materials.clear()
    traje.data.materials.append(MATS['tecido'])
    for p in traje.data.polygons:
        p.use_smooth = True
    parentar_no_rig(traje)

    # KDTree na superfície do traje p/ moldar peitoral, frisos LED laranja e joelheiras/caneleiras
    if hasattr(traje.data, 'calc_normals'):
        traje.data.calc_normals()
    kd = kdtree.KDTree(len(traje.data.vertices))
    pesos_traje = [{} for _ in range(len(traje.data.vertices))]
    vg_map = {vg.index: vg.name for vg in traje.vertex_groups}
    for i, v in enumerate(traje.data.vertices):
        kd.insert(v.co, i)
        for g in v.groups:
            if g.weight > 1e-4 and g.group in vg_map:
                pesos_traje[i][vg_map[g.group]] = g.weight
    kd.balance()

    def projetar(pt, k=6):
        hits = kd.find_n(Vector(pt), k)
        pa = Vector((0, 0, 0))
        na = Vector((0, 0, 0))
        ws = 0.0
        pw = {}
        for co, idx, dist in hits:
            w = 1.0 / (dist + 0.003) ** 2
            pa += co * w
            na += traje.data.vertices[idx].normal * w
            ws += w
            for bn, bw in pesos_traje[idx].items():
                pw[bn] = pw.get(bn, 0.0) + bw * w
        tot = sum(pw.values()) or 1.0
        top = sorted(((bn, bw / tot) for bn, bw in pw.items()), key=lambda x: -x[1])[:4]
        return pa / ws, na.normalized(), top

    # Construtor de peças rígidas vinculadas a um osso específico (zero deformação borrachuda em jetpack, bolsas, visor, etc.!)
    pecas_rigidas = []

    def add_prim_osso(bm_fn, mat_key, bone_name, smooth=True):
        bm_p = bmesh.new()
        bm_fn(bm_p)
        bmesh.ops.recalc_face_normals(bm_p, faces=bm_p.faces)
        me = bpy.data.meshes.new(f'Peca_{bone_name}')
        bm_p.to_mesh(me)
        bm_p.free()
        me.materials.append(MATS[mat_key])
        for poly in me.polygons:
            poly.use_smooth = smooth
        ob = bpy.data.objects.new(f'Peca_{bone_name}', me)
        scene.collection.objects.link(ob)
        parentar_no_rig(ob)
        ob.vertex_groups[bone_name].add(list(range(len(me.vertices))), 1.0, 'REPLACE')
        pecas_rigidas.append(ob)
        return ob

    def bmesh_caixa_chanfrada(bm_p, centro, tam, rot_euler=(0, 0, 0), chanfro=0.004):
        m = Matrix.Translation(centro) @ Euler(rot_euler, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((tam[0], tam[1], tam[2], 1.0))
        ret = bmesh.ops.create_cube(bm_p, size=1.0, matrix=m)
        if chanfro > 0:
            edges = list({e for v in ret['verts'] for e in v.link_edges})
            bmesh.ops.bevel(bm_p, geom=edges, offset=chanfro, segments=2, affect='EDGES')

    # ==========================================================================
    # 3. PLACAS DO PEITORAL, ABDÔMEN 6-PACK E CANELEIRAS COM LEDS LARANJAS (KDTree)
    # ==========================================================================
    verts_m, faces_m, mats_m, pesos_m = [], [], [], []
    ordem_m = ['carbono', 'grafite', 'titanio_br', 'led_laranja', 'oliva']

    def add_placa_uv(fn_uv, nu, nv, esp, mat_k):
        mid = ordem_m.index(mat_k)
        gp = [[None] * nv for _ in range(nu)]
        gn = [[None] * nv for _ in range(nu)]
        gw = [[None] * nv for _ in range(nu)]
        for iu in range(nu):
            for iv in range(nv):
                ps, ns, pw = projetar(fn_uv(iu / (nu - 1), iv / (nv - 1)))
                gp[iu][iv], gn[iu][iv], gw[iu][iv] = ps, ns, pw
        bt = len(verts_m)
        for iu in range(nu):
            du = min(iu, nu - 1 - iu)
            for iv in range(nv):
                dv = min(iv, nv - 1 - iv)
                h = esp * (0.28 if min(du, dv) == 0 else 1.0)
                verts_m.append(gp[iu][iv] + gn[iu][iv] * h)
                pesos_m.append(gw[iu][iv])
        bb = len(verts_m)
        for iu in range(nu):
            for iv in range(nv):
                verts_m.append(gp[iu][iv] - gn[iu][iv] * 0.0015)
                pesos_m.append(gw[iu][iv])
        for iu in range(nu - 1):
            for iv in range(nv - 1):
                a = bt + iu * nv + iv
                b = bt + (iu + 1) * nv + iv
                c = bt + (iu + 1) * nv + (iv + 1)
                d = bt + iu * nv + (iv + 1)
                nq = (verts_m[b] - verts_m[a]).cross(verts_m[d] - verts_m[a])
                faces_m.append([a, b, c, d] if nq.dot(gn[iu][iv]) >= 0 else [d, c, b, a])
                mats_m.append(mid)
        per = [(iu, 0) for iu in range(nu - 1)] + [(nu - 1, iv) for iv in range(nv - 1)] + [(iu, nv - 1) for iu in range(nu - 1, 0, -1)] + [(0, iv) for iv in range(nv - 1, 0, -1)]
        for k in range(len(per)):
            u0, v0 = per[k]
            u1, v1 = per[(k + 1) % len(per)]
            faces_m.append([bb + u0 * nv + v0, bb + u1 * nv + v1, bt + u1 * nv + v1, bt + u0 * nv + v0])
            mats_m.append(mid)

    def add_tira_led(pts, larg=0.006, alt=0.004, mat_k='led_laranja'):
        mid = ordem_m.index(mat_k)
        dens = []
        for i in range(len(pts) - 1):
            a, b = Vector(pts[i]), Vector(pts[i + 1])
            st = max(3, int((b - a).length / 0.012))
            for s in range(st):
                dens.append(a.lerp(b, s / st))
        dens.append(Vector(pts[-1]))
        am = [projetar(p) for p in dens]
        bi = len(verts_m)
        for i, (ps, ns, pw) in enumerate(am):
            tang = (am[min(len(am) - 1, i + 1)][0] - am[max(0, i - 1)][0]).normalized()
            lat = tang.cross(ns).normalized()
            for sx, sy in [(-0.5, 0.0), (-0.32, alt), (0.32, alt), (0.5, 0.0)]:
                verts_m.append(ps + lat * (sx * larg) + ns * sy)
                pesos_m.append(pw)
        for i in range(len(am) - 1):
            r0, r1 = bi + i * 4, bi + (i + 1) * 4
            for k in range(3):
                faces_m.append([r0 + k, r0 + k + 1, r1 + k + 1, r1 + k])
                mats_m.append(mid)

    # Colarinho branco-titânio + Peitoral bipartido amplo de carbono + 6 placas abdominais + LEDs laranjas!
    add_placa_uv(lambda u, v: ((u - 0.5) * 0.16, -0.17, 1.445 + v * 0.055), 12, 6, 0.010, 'titanio_br')
    for sgn in (-1.0, 1.0):
        # Peitoral superior carbono largo e imponente
        add_placa_uv(lambda u, v, s=sgn: (s * (0.012 + u * 0.162), -0.19, 1.322 + v * 0.122), 13, 9, 0.014, 'carbono')
        # 3 fileiras de gomos abdominais blindados
        for row, z0 in enumerate((1.235, 1.158, 1.082)):
            w_ab = 0.088 - row * 0.008
            add_placa_uv(lambda u, v, s=sgn, zb=z0, wa=w_ab: (s * (0.010 + u * wa), -0.19, zb + v * 0.062), 9, 6, 0.011, 'grafite')
        # Frisos LED laranjas no peito (em V diagonal) e nas costelas verticais!
        add_tira_led([(sgn * 0.020, -0.20, 1.316), (sgn * 0.095, -0.19, 1.348), (sgn * 0.155, -0.14, 1.392)], larg=0.0075, alt=0.0050, mat_k='led_laranja')
        add_tira_led([(sgn * 0.094, -0.19, 1.305), (sgn * 0.088, -0.19, 1.215), (sgn * 0.078, -0.19, 1.115)], larg=0.0068, alt=0.0050, mat_k='led_laranja')

        # Tiras de arnês nas coxas
        side = 'l' if sgn > 0 else 'r'
        th0, th1 = BONES_W[f'thigh_{side}']
        zt = th0.lerp(th1, 0.50).z
        add_tira_led([(th0.x - 0.08, -0.16, zt), (th0.x + 0.08, -0.16, zt)], larg=0.024, alt=0.005, mat_k='oliva')

    # Cinto tático 360° na cintura + Fivela central!
    pts_cinto = [(math.sin(a) * 0.21, -math.cos(a) * 0.18, 1.025) for a in np.linspace(0, math.pi * 2, 32, endpoint=False)]
    pts_cinto.append(pts_cinto[0])
    add_tira_led(pts_cinto, larg=0.042, alt=0.010, mat_k='carbono')

    me_arm = bpy.data.meshes.new('ArmaduraMoldada')
    me_arm.from_pydata([tuple(v) for v in verts_m], [], faces_m)
    bm_a = bmesh.new()
    bm_a.from_mesh(me_arm)
    bmesh.ops.recalc_face_normals(bm_a, faces=bm_a.faces)
    bm_a.to_mesh(me_arm)
    bm_a.free()
    for mk in ordem_m:
        me_arm.materials.append(MATS[mk])
    for poly, mi in zip(me_arm.polygons, mats_m):
        poly.material_index = mi
        poly.use_smooth = True
    ob_arm_mold = bpy.data.objects.new('ArmaduraMoldada', me_arm)
    scene.collection.objects.link(ob_arm_mold)
    parentar_no_rig(ob_arm_mold)
    for vi, pw in enumerate(pesos_m):
        for bn, bw in pw:
            ob_arm_mold.vertex_groups[bn].add([vi], bw, 'REPLACE')

    # ==========================================================================
    # 4. OMBREIRAS DOMO, CANELEIRAS PESADAS, COMPUTADOR DE PULSO AZUL + LÂMINA RETRÁTIL
    # ==========================================================================
    for side, sgn in (('l', 1.0), ('r', -1.0)):
        ua0, ua1 = BONES_W[f'upperarm_{side}']
        la0, la1 = BONES_W[f'lowerarm_{side}']
        d_la = (la1 - la0).normalized()

        # Ombreira de carbono em domo anatômico (cobre o deltoide sem pontas quadradas!)
        def bm_ombreira(bm_p, u0=ua0, sg=sgn):
            m = Matrix.Translation(u0 + Vector((sg * 0.042, -0.004, 0.005))) @ Matrix.Rotation(sg * 0.32, 4, 'Y') @ Matrix.Diagonal((0.088, 0.098, 0.115, 1.0))
            ret = bmesh.ops.create_uvsphere(bm_p, u_segments=20, v_segments=14, radius=1.0, matrix=m)
            ap = [v for v in ret['verts'] if (v.co.x * sg) < (u0.x * sg + 0.008)]
            bmesh.ops.delete(bm_p, geom=ap, context='VERTS')
            sol_geom = bmesh.ops.ContextualCreate(bm_p, geom=[]) if False else None
        add_prim_osso(
            lambda bm_p, u0=ua0, sg=sgn: bmesh_caixa_chanfrada(bm_p, u0 + Vector((sg * 0.048, -0.004, -0.005)), (0.095, 0.145, 0.165), (0.0, sg * 0.28, 0.0), 0.032),
            'carbono', f'upperarm_{side}'
        )
        # Placa branca-titânio no antebraço
        c_brac = la0.lerp(la1, 0.45) + Vector((sgn * 0.018, 0.0, 0.010))
        q_la = d_la.to_track_quat('X' if sgn > 0 else '-X', 'Z').to_euler()
        add_prim_osso(
            lambda bm_p, c=c_brac, q=q_la: bmesh_caixa_chanfrada(bm_p, c, (0.148, 0.096, 0.096), q, 0.018),
            'titanio_br', f'lowerarm_{side}'
        )

        # NO BRAÇO ESQUERDO: Computador Tático Holográfico Azul + Lâmina de Combate Retrátil (igual às 2 imagens!)
        if side == 'l':
            c_comp = la0.lerp(la1, 0.68) + Vector((0.012, -0.036, 0.038))
            add_prim_osso(
                lambda bm_p, c=c_comp, q=q_la: bmesh_caixa_chanfrada(bm_p, c, (0.085, 0.068, 0.024), q, 0.005),
                'grafite', 'lowerarm_l'
            )
            c_tela = c_comp + Vector((0.002, -0.007, 0.012))
            add_prim_osso(
                lambda bm_p, c=c_tela, q=q_la: bmesh_caixa_chanfrada(bm_p, c, (0.070, 0.050, 0.006), q, 0.001),
                'holo_azul', 'lowerarm_l'
            )
            # Lâmina tática afiada projetando além do punho esquerdo!
            c_lam = la1 + d_la * 0.055 + Vector((0.022, 0.005, 0.030))
            add_prim_osso(
                lambda bm_p, c=c_lam, q=q_la: bmesh_caixa_chanfrada(bm_p, c, (0.175, 0.024, 0.005), q, 0.001),
                'lamina_aco', 'lowerarm_l', smooth=False
            )

        # Joelheiras robustas + Caneleiras cilíndricas pesadas + LED laranja nas canelas!
        kn = BONES_W[f'calf_{side}'][0]
        ank = BONES_W[f'foot_{side}'][0]
        add_prim_osso(
            lambda bm_p, k=kn: bmesh_caixa_chanfrada(bm_p, Vector((k.x, k.y - 0.052, k.z + 0.005)), (0.118, 0.095, 0.115), (0.08, 0, 0), 0.024),
            'carbono', f'calf_{side}'
        )
        def bm_caneleira(bm_p, k=kn, a=ank):
            zc_m = (k.z + a.z) * 0.5 - 0.01
            h_c = (k.z - a.z) * 0.76
            m = Matrix.Translation((k.x, k.y - 0.008, zc_m))
            bmesh.ops.create_cone(bm_p, cap_ends=True, cap_tris=False, segments=20, radius1=0.068, radius2=0.082, depth=h_c, matrix=m)
        add_prim_osso(bm_caneleira, 'grafite', f'calf_{side}')
        add_prim_osso(
            lambda bm_p, k=kn: bmesh_caixa_chanfrada(bm_p, Vector((k.x, k.y - 0.082, k.z - 0.105)), (0.068, 0.018, 0.012), (0, 0, 0), 0.002),
            'led_laranja', f'calf_{side}'
        )

        # Bolsas táticas verde-oliva na cintura frontal/lateral e coxa externa + Botas blindadas!
        add_prim_osso(
            lambda bm_p, sg=sgn: bmesh_caixa_chanfrada(bm_p, Vector((sg * 0.145, -0.095, 1.005)), (0.068, 0.085, 0.112), (0, 0, sg * -0.22), 0.010),
            'oliva', 'pelvis'
        )
        th0, th1 = BONES_W[f'thigh_{side}']
        c_bolsa_coxa = th0.lerp(th1, 0.48) + Vector((sgn * 0.102, -0.005, 0.0))
        add_prim_osso(
            lambda bm_p, c=c_bolsa_coxa: bmesh_caixa_chanfrada(bm_p, c, (0.055, 0.105, 0.135), (0, 0, 0), 0.010),
            'oliva', f'thigh_{side}'
        )
        ft0, ft1 = BONES_W[f'foot_{side}']
        c_bota = Vector((ft0.x, ft0.y - 0.052, 0.056))
        add_prim_osso(
            lambda bm_p, c=c_bota: bmesh_caixa_chanfrada(bm_p, c, (0.122, 0.252, 0.112), (0, 0, 0), 0.022),
            'grafite', f'foot_{side}'
        )

    # Mangueira corrugada diagonal no peito (colarinho -> costela esquerda)
    def bm_mangueira_peito(bm_p):
        pts_m = [Vector((-0.035, -0.155, 1.465)), Vector((0.025, -0.188, 1.395)), Vector((0.098, -0.178, 1.315)), Vector((0.155, -0.105, 1.235))]
        for k in range(18):
            t = k / 17.0
            i0 = min(2, int(t * 3))
            u = t * 3 - i0
            p = pts_m[i0].lerp(pts_m[i0 + 1], u)
            r = 0.013 if k % 2 == 0 else 0.010
            bmesh.ops.create_uvsphere(bm_p, u_segments=10, v_segments=8, radius=r, matrix=Matrix.Translation(p))
    add_prim_osso(bm_mangueira_peito, 'mangueira', 'spine_03')

    # ==========================================================================
    # 5. JETPACK TÁTICO ALADO NAS COSTAS (FIEL À IMAGEM 2!)
    # ==========================================================================
    add_prim_osso(
        lambda bm_p: bmesh_caixa_chanfrada(bm_p, Vector((0.0, 0.172, 1.345)), (0.255, 0.140, 0.320), (0.06, 0, 0), 0.024),
        'titanio_br', 'spine_03'
    )
    add_prim_osso(
        lambda bm_p: bmesh_caixa_chanfrada(bm_p, Vector((0.0, 0.236, 1.365)), (0.150, 0.034, 0.198), (0.06, 0, 0), 0.009),
        'grafite', 'spine_03'
    )
    add_prim_osso(
        lambda bm_p: bmesh_caixa_chanfrada(bm_p, Vector((0.0, 0.246, 1.435)), (0.118, 0.020, 0.011), (0.06, 0, 0), 0.002),
        'led_laranja', 'spine_03'
    )
    def bm_cil_jet(bm_p):
        m = Matrix.Translation((0.0, 0.162, 1.142)) @ Matrix.Rotation(math.pi * 0.5, 4, 'Y')
        bmesh.ops.create_cone(bm_p, cap_ends=True, cap_tris=False, segments=18, radius1=0.050, radius2=0.050, depth=0.225, matrix=m)
    add_prim_osso(bm_cil_jet, 'grafite', 'spine_03')

    for sgn in (-1.0, 1.0):
        def bm_pod_jet(bm_p, sg=sgn):
            m = Matrix.Translation((sg * 0.154, 0.162, 1.395)) @ Matrix.Rotation(math.radians(-8), 4, 'X')
            bmesh.ops.create_cone(bm_p, cap_ends=True, cap_tris=False, segments=16, radius1=0.036, radius2=0.030, depth=0.148, matrix=m)
        add_prim_osso(bm_pod_jet, 'grafite', 'spine_03')

        def bm_bocal_jet(bm_p, sg=sgn):
            m = Matrix.Translation((sg * 0.154, 0.168, 1.316))
            bmesh.ops.create_cone(bm_p, cap_ends=True, cap_tris=False, segments=14, radius1=0.028, radius2=0.022, depth=0.024, matrix=m)
        add_prim_osso(bm_bocal_jet, 'led_laranja', 'spine_03')

        add_prim_osso(
            lambda bm_p, sg=sgn: bmesh_caixa_chanfrada(bm_p, Vector((sg * 0.242, 0.162, 1.425)), (0.150, 0.018, 0.075), (0.15, sg * -0.32, sg * -0.14), 0.004),
            'titanio_br', 'spine_03'
        )

    # ==========================================================================
    # 6. CAPACETE TÁTICO COM VISEIRA DOURADO-BRONZE + LANTERNA E SENSOR LATERAIS
    # ==========================================================================
    cx, cy = 0.0, -0.040
    def bm_casco_cap(bm_p):
        m = Matrix.Translation((cx, cy + 0.010, 1.688)) @ Matrix.Diagonal((0.122, 0.142, 0.145, 1.0))
        bmesh.ops.create_uvsphere(bm_p, u_segments=32, v_segments=24, radius=1.0, matrix=m)
    add_prim_osso(bm_casco_cap, 'titanio_br', 'head')

    add_prim_osso(
        lambda bm_p: bmesh_caixa_chanfrada(bm_p, Vector((cx, cy + 0.015, 1.795)), (0.128, 0.198, 0.070), (-0.08, 0, 0), 0.020),
        'grafite', 'head'
    )
    add_prim_osso(
        lambda bm_p: bmesh_caixa_chanfrada(bm_p, Vector((cx, cy - 0.106, 1.592)), (0.116, 0.084, 0.074), (0.22, 0, 0), 0.016),
        'grafite', 'head'
    )
    def bm_viseira_ouro(bm_p):
        m = Matrix.Translation((cx, cy - 0.038, 1.682)) @ Matrix.Diagonal((0.110, 0.120, 0.088, 1.0))
        ret = bmesh.ops.create_uvsphere(bm_p, u_segments=28, v_segments=18, radius=1.0, matrix=m)
        ap = [v for v in ret['verts'] if v.co.y > cy - 0.030 or v.co.z < 1.615 or v.co.z > 1.748]
        bmesh.ops.delete(bm_p, geom=ap, context='VERTS')
    add_prim_osso(bm_viseira_ouro, 'viseira_ouro', 'head')

    add_prim_osso(
        lambda bm_p: bmesh_caixa_chanfrada(bm_p, Vector((cx, cy - 0.116, 1.738)), (0.138, 0.050, 0.028), (0.18, 0, 0), 0.007),
        'grafite', 'head'
    )
    def bm_gola_cap(bm_p):
        for kz in range(3):
            m = Matrix.Translation((cx, cy + 0.012, 1.552 + kz * 0.018))
            bmesh.ops.create_cone(bm_p, cap_ends=True, cap_tris=False, segments=22, radius1=0.098 - kz * 0.004, radius2=0.094 - kz * 0.004, depth=0.016, matrix=m)
    add_prim_osso(bm_gola_cap, 'mangueira', 'head')

    add_prim_osso(
        lambda bm_p: bmesh_caixa_chanfrada(bm_p, Vector((-0.126, cy - 0.025, 1.722)), (0.028, 0.062, 0.044), (0, 0, 0), 0.005),
        'grafite', 'head'
    )
    add_prim_osso(
        lambda bm_p: bmesh_caixa_chanfrada(bm_p, Vector((-0.127, cy - 0.056, 1.722)), (0.016, 0.006, 0.030), (0, 0, 0), 0.001),
        'led_verde', 'head'
    )
    add_prim_osso(
        lambda bm_p: bmesh_caixa_chanfrada(bm_p, Vector((0.128, cy - 0.020, 1.728)), (0.032, 0.068, 0.048), (0, 0, 0), 0.006),
        'grafite', 'head'
    )

    bpy.ops.object.select_all(action='DESELECT')
    for ob in pecas_rigidas:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = pecas_rigidas[0]
    bpy.ops.object.join()
    ob_rigido = bpy.context.active_object
    ob_rigido.name = 'EquipamentoTaticoGuerreiro'

    bpy.context.view_layer.update()

    # EXPORTA GLB EM REST-POSE LIMPA!
    print('Exportando Guerreiro Marciano:', OUT_PERS_GLB)
    bpy.ops.export_scene.gltf(
        filepath=OUT_PERS_GLB,
        export_format='GLB',
        export_yup=True,
        export_skins=True,
        export_morph=False,
        export_lights=False,
        export_cameras=False,
    )

    # ==========================================================================
    # 7. RENDER CYCLES DE ESTÚDIO (TURNAROUND 3 VISTAS COM FUZIL DE PLASMA NA MÃO!)
    # ==========================================================================
    bpy.ops.import_scene.gltf(filepath=OUT_ARMA_GLB)
    arma_imp = bpy.data.objects.get('FuzilPlasma')

    bpy.context.view_layer.objects.active = arm
    for side, sgn in (('l', 1.0), ('r', -1.0)):
        pb_ua = arm.pose.bones[f'upperarm_{side}']
        b_ua = arm.data.bones[f'upperarm_{side}']
        pb_ua.matrix = (
            Matrix.Translation(b_ua.head_local)
            @ Matrix.Rotation(math.radians(31.0 * sgn), 4, 'Y')
            @ Matrix.Rotation(math.radians(-6.0), 4, 'X')
            @ Matrix.Translation(-b_ua.head_local)
        ) @ pb_ua.matrix
        bpy.context.view_layer.update()
        pb_la = arm.pose.bones[f'lowerarm_{side}']
        pb_la.matrix = (
            Matrix.Translation(pb_la.head)
            @ Matrix.Rotation(math.radians(-16.0), 4, 'X')
            @ Matrix.Translation(-pb_la.head)
        ) @ pb_la.matrix
        bpy.context.view_layer.update()

    if arma_imp:
        hand_r = arm.pose.bones['hand_r']
        arma_imp.location = arm.matrix_world @ hand_r.head + Vector((-0.02, -0.04, -0.05))
        arma_imp.rotation_euler = (math.radians(-72), math.radians(8), math.radians(-12))
        bpy.context.view_layer.update()

    base_arm_mw = arm.matrix_world.copy()

    def clonar_guerreiro(dx, rot_z_deg):
        rz = Matrix.Rotation(math.radians(rot_z_deg), 4, 'Z')
        ac = arm.copy()
        scene.collection.objects.link(ac)
        ac.matrix_world = Matrix.Translation((dx, 0.0, 0.0)) @ rz @ base_arm_mw
        for ch in (luvas, traje, ob_arm_mold, ob_rigido):
            c = ch.copy()
            c.parent = ac
            c.matrix_parent_inverse = ch.matrix_parent_inverse.copy()
            for md in c.modifiers:
                if md.type == 'ARMATURE':
                    md.object = ac
            scene.collection.objects.link(c)
        if arma_imp:
            for src_o in [arma_imp] + list(arma_imp.children_recursive):
                if src_o.type == 'MESH':
                    co = src_o.copy()
                    scene.collection.objects.link(co)
                    co.matrix_world = Matrix.Translation((dx, 0, 0)) @ rz @ src_o.matrix_world

    clonar_guerreiro(-1.08, 32.0)
    clonar_guerreiro(1.08, 152.0)

    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = 16
    scene.eevee.use_bloom = True
    scene.eevee.bloom_threshold = 0.72
    scene.eevee.bloom_intensity = 0.08
    scene.eevee.use_ssr = True
    scene.eevee.use_gtao = True
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'

    world = bpy.data.worlds.new('EstudioGuerreiro')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (*srgb_lin((0.09, 0.095, 0.105)), 1.0)
    bg.inputs['Strength'].default_value = 0.85

    bpy.ops.mesh.primitive_plane_add(size=24.0, location=(0, 0, 0))
    piso = bpy.context.active_object
    piso.data.materials.append(novo_mat('PisoEst', (0.08, 0.085, 0.095), rough=0.52, metal=0.15))

    def luz_area(n, loc, rot, en, sx, sy, cor=(1, 1, 1)):
        ld = bpy.data.lights.new(n, type='AREA')
        ld.energy = en; ld.shape = 'RECTANGLE'; ld.size = sx; ld.size_y = sy; ld.color = cor
        lo = bpy.data.objects.new(n, ld)
        scene.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot)

    luz_area('Key',  (-1.4, -3.6, 3.2), (52, 0, -16),  520.0, 5.2, 3.2, (1.00, 0.96, 0.92))
    luz_area('Fill', (2.0,  -3.8, 1.8), (76, 0, 24),   190.0, 4.5, 2.8, (0.85, 0.92, 1.00))
    luz_area('RimL', (-3.2,  1.6, 2.5), (64, 0, -125), 420.0, 2.4, 3.2, (1.00, 0.72, 0.45))
    luz_area('RimR', (3.2,   1.6, 2.5), (64, 0, 125),  420.0, 2.4, 3.2, (0.68, 0.88, 1.00))

    cd = bpy.data.cameras.new('CamTurn')
    cd.lens = 50.0
    cam = bpy.data.objects.new('CamTurn', cd)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = (0.0, -5.65, 0.94)
    cam.rotation_euler = (math.radians(90.0), 0.0, 0.0)

    scene.render.resolution_x = 1440
    scene.render.resolution_y = 810
    scene.render.filepath = OUT_TURN
    bpy.ops.render.render(write_still=True)
    print('Turnaround Cycles do Guerreiro Marciano salvo em:', OUT_TURN)


if __name__ == '__main__':
    construir_fuzil_plasma()
    construir_guerreiro_marte()
