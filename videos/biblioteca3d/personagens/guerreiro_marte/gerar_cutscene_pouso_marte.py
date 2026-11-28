#!/usr/bin/env python3
"""
Gera a Cutscene 3D HD completa em vídeo .mp4 (1280x720, 24 fps, 14,0 s = 336 quadros + Áudio Estéreo Sci-Fi):
  1. [0,0s – 3,5s] A Nave HRYZ-MARS aterrissa no solo vermelho real de Marte (terreno NASA) levantando nuvens de poeira;
  2. [3,5s – 6,2s] Interior da Armaria da Nave: o Astronauta com traje branco entra na Câmara de Equipagem Tática;
  3. [6,2s – 9,7s] Anéis holográficos escaneiam o corpo e trocam o traje de astronauta pelo Traje Guerreiro Marciano
                   (armadura cinza-carbono com LEDs laranjas, Jetpack alado, computador/lâmina de pulso e capacete viseira dourada);
  4. [9,7s – 11,8s] O Guerreiro pega o Fuzil de Plasma no suporte de armas e carrega o núcleo azul/laranja;
  5. [11,8s – 14,0s] A rampa pressurizada da nave se abre revelando a superfície de Marte enquanto o Guerreiro avança equipado!

Uso:
  blender -b -P videos/biblioteca3d/personagens/guerreiro_marte/gerar_cutscene_pouso_marte.py
"""
import math
import os
import shutil
import subprocess
import sys
import wave
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

DIR = os.path.dirname(os.path.abspath(__file__))
BIB = os.path.abspath(os.path.join(DIR, '..', '..'))

GLB_TERRENO = os.path.join(BIB, 'cenarios', 'marte_superficie', 'marte_terreno.glb')
GLB_ESTRUT  = os.path.join(BIB, 'cenarios', 'marte_superficie', 'marte_estruturas.glb')
GLB_NAVE    = os.path.join(BIB, 'veiculos', 'nave_marte', 'nave_marte.glb')
GLB_ASTRO   = os.path.join(BIB, 'personagens', 'elenco', 'astronauta.glb')
GLB_GUERR   = os.path.join(DIR, 'guerreiro_marte_jogo.glb')
GLB_FUZIL   = os.path.join(BIB, 'objetos', 'armas', 'fuzil_plasma.glb')

QUADROS_DIR = os.path.join(DIR, 'quadros_cutscene')
WAV_PATH    = os.path.join(DIR, 'cutscene_audio.wav')
MP4_OUT     = os.path.join(DIR, 'cutscene_pouso_guerreiro_marte.mp4')

FPS = 16
N_FRAMES = 208   # 13,0 segundos exatos em EEVEE HD


def srgb_lin(c):
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)


def suave(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def mat_pbr(nome, cor, rough=0.45, metal=0.2, em_cor=None, em_forca=0.0, alpha=1.0):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*srgb_lin(cor), 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if em_cor is not None and em_forca > 0:
        b.inputs['Emission Color'].default_value = (*srgb_lin(em_cor), 1.0)
        b.inputs['Emission Strength'].default_value = em_forca
    if alpha < 0.999:
        b.inputs['Alpha'].default_value = alpha
        m.blend_method = 'BLEND'
    return m


# ==============================================================================
# 1. SÍNTESE DE ÁUDIO ESTÉREO CINEMATOGRÁFICO SCI-FI (44.1 kHz, 16-bit Estéreo)
# ==============================================================================
def gerar_audio_cutscene(caminho_wav):
    sr = 44100
    dur = N_FRAMES / FPS
    n = int(sr * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    rng = np.random.default_rng(42)

    L = np.zeros(n, dtype=np.float64)
    R = np.zeros(n, dtype=np.float64)

    def env_janela(t0, t1, fade_in=0.08, fade_out=0.15):
        e = np.zeros(n, dtype=np.float64)
        m = (t >= t0) & (t <= t1)
        tt = t[m]
        fi = np.clip((tt - t0) / max(1e-4, fade_in), 0.0, 1.0)
        fo = np.clip((t1 - tt) / max(1e-4, fade_out), 0.0, 1.0)
        e[m] = fi * fo
        return e

    # Ruído filtrado suave p/ foguete, vento marciano e pneumática
    ruido_branco = rng.normal(0.0, 1.0, n)
    ruido_grave = np.convolve(ruido_branco, np.ones(48) / 48.0, mode='same')
    ruido_medio = np.convolve(ruido_branco, np.ones(10) / 10.0, mode='same')

    # --- ATO 1 (0.0s .. 3.5s): Retropropulsores da Nave + Impacto Hidráulico no Solo de Marte ---
    e_fog = env_janela(0.0, 3.45, 0.15, 0.55) * lerp(1.0, 0.35, np.clip((t - 2.6) / 0.85, 0.0, 1.0))
    sub_fog = np.sin(2 * np.pi * (54.0 - 12.0 * np.clip(t / 3.2, 0, 1)) * t) * 0.34
    turbina = np.sin(2 * np.pi * (210.0 - 55.0 * np.clip(t / 3.2, 0, 1)) * t) * 0.09
    L += (ruido_grave * 0.65 + sub_fog + turbina) * e_fog
    R += (np.roll(ruido_grave, 22) * 0.65 + sub_fog + turbina * 0.9) * e_fog

    # Impacto dos patins de pouso em t = 2.75s + sopro hidráulico
    m_imp = t >= 2.72
    dt_imp = np.maximum(0.0, t - 2.72)
    thud = np.sin(2 * np.pi * (78.0 * np.exp(-dt_imp * 6.5) + 28.0) * dt_imp) * np.exp(-dt_imp * 5.2) * m_imp * 0.58
    hiss_pouso = ruido_medio * env_janela(2.78, 3.45, 0.03, 0.35) * 0.22
    L += thud + hiss_pouso
    R += thud + hiss_pouso * 0.92

    # --- ATO 2 (3.5s .. 6.2s): Interior da Nave + Passos Metálicos + Ativação da Câmara ---
    hum_nave = (np.sin(2 * np.pi * 62.0 * t) * 0.10 + np.sin(2 * np.pi * 124.0 * t) * 0.04) * env_janela(3.45, 12.0, 0.25, 0.4)
    L += hum_nave
    R += hum_nave
    for tp in (3.85, 4.38, 4.92):
        dt_p = np.maximum(0.0, t - tp)
        mp = (t >= tp) & (t <= tp + 0.22)
        passo = (np.sin(2 * np.pi * 135.0 * dt_p) * np.exp(-dt_p * 28.0) + ruido_medio * np.exp(-dt_p * 35.0) * 0.4) * mp * 0.30
        L += passo * 1.05
        R += passo * 0.95

    # --- ATO 3 (6.2s .. 9.7s): Scanner Holográfico + Travas Mecânicas da Armadura + Capacete + Jetpack ---
    e_scan = env_janela(6.15, 8.35, 0.12, 0.25)
    f_scan = 220.0 + 420.0 * np.clip((t - 6.15) / 2.1, 0.0, 1.0)
    fase_scan = 2 * np.pi * np.cumsum(f_scan) / sr
    som_scan = (np.sin(fase_scan) * 0.16 + np.sin(fase_scan * 1.5) * 0.08) * e_scan
    L += som_scan * (0.7 + 0.3 * np.sin(t * 9.0))
    R += som_scan * (0.7 - 0.3 * np.sin(t * 9.0))

    # Clanks mecânicos das placas de carbono/titânio travando (6.8s, 7.35s, 7.85s) + selagem do capacete (8.15s)
    for tc, fc in ((6.82, 420.0), (7.35, 540.0), (7.82, 680.0)):
        dtc = np.maximum(0.0, t - tc)
        mc = (t >= tc) & (t <= tc + 0.28)
        clank = (np.sin(2 * np.pi * fc * dtc) * 0.25 + ruido_medio * 0.45) * np.exp(-dtc * 24.0) * mc
        L += clank
        R += clank
    # Pulso de transformação energética em t = 7.35s + sopro de vedação do capacete em t = 8.15s + teste do Jetpack em t = 8.75s
    dt_tr = np.maximum(0.0, t - 7.30)
    pulso_tr = np.sin(2 * np.pi * (180.0 + 90.0 * np.exp(-dt_tr * 4.0)) * dt_tr) * np.exp(-dt_tr * 3.8) * (t >= 7.30) * 0.42
    ved_cap = ruido_branco * env_janela(8.12, 8.52, 0.02, 0.25) * 0.18
    jet_test = (ruido_grave * 0.45 + np.sin(2 * np.pi * 310.0 * t) * 0.10) * env_janela(8.65, 9.35, 0.05, 0.22)
    L += pulso_tr + ved_cap + jet_test
    R += pulso_tr + ved_cap * 0.9 + jet_test * 1.05

    # --- ATO 4 (9.7s .. 11.8s): Destravar e Carregar o Fuzil de Plasma ---
    for tl, fl in ((9.95, 880.0), (10.22, 1240.0)):
        dtl = np.maximum(0.0, t - tl)
        ml = (t >= tl) & (t <= tl + 0.18)
        trava = (np.sin(2 * np.pi * fl * dtl) + ruido_medio * 0.5) * np.exp(-dtl * 34.0) * ml * 0.26
        L += trava
        R += trava
    e_carga = env_janela(10.25, 11.75, 0.08, 0.25)
    f_pl = 340.0 + 980.0 * (np.clip((t - 10.25) / 1.4, 0.0, 1.0) ** 1.4)
    carga_pl = np.sin(2 * np.pi * np.cumsum(f_pl) / sr) * e_carga * 0.18
    L += carga_pl
    R += carga_pl * 1.08

    # --- ATO 5 (11.8s .. 14.0s): Rampa Hidráulica Abrindo + Acorde Épico Sci-Fi Marciano (Ré Menor: D2+A2+D3+F3) ---
    e_fim = env_janela(11.75, 14.0, 0.35, 0.55)
    rampa = (ruido_grave * 0.38 + np.sin(2 * np.pi * 88.0 * t) * 0.14) * env_janela(11.80, 13.10, 0.10, 0.30)
    acorde = (
        np.sin(2 * np.pi * 73.42 * t) * 0.28
        + np.sin(2 * np.pi * 110.00 * t) * 0.18
        + np.sin(2 * np.pi * 146.83 * t) * 0.15
        + np.sin(2 * np.pi * 174.61 * t) * 0.12
    ) * e_fim
    vento_marte = ruido_grave * env_janela(12.1, 14.0, 0.3, 0.4) * 0.25
    L += rampa + acorde * 1.04 + vento_marte
    R += rampa * 0.96 + acorde * 0.96 + np.roll(vento_marte, 35)

    # Normalização suave sem clipping
    pico = max(np.max(np.abs(L)), np.max(np.abs(R)), 1e-6)
    L = np.clip(L / pico * 0.88, -0.98, 0.98)
    R = np.clip(R / pico * 0.88, -0.98, 0.98)
    inter = np.empty(n * 2, dtype=np.int16)
    inter[0::2] = (L * 32767).astype(np.int16)
    inter[1::2] = (R * 32767).astype(np.int16)

    with wave.open(caminho_wav, 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(inter.tobytes())
    print('Áudio Sci-Fi sintetizado salvo em:', caminho_wav)


# ==============================================================================
# 2. MONTAGEM DOS 2 SETS 3D NO BLENDER 4.0 (SOLO DE MARTE + ARMARIA DA NAVE)
# ==============================================================================
def montar_e_renderizar():
    argv_chk = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if '--clean' in argv_chk and os.path.exists(QUADROS_DIR):
        shutil.rmtree(QUADROS_DIR)
    os.makedirs(QUADROS_DIR, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.eevee.taa_render_samples = 3
    sc.eevee.use_bloom = True
    sc.eevee.bloom_threshold = 0.75
    sc.eevee.bloom_intensity = 0.065
    sc.eevee.bloom_radius = 5.5
    sc.eevee.use_ssr = False
    sc.eevee.use_gtao = False
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.render.resolution_percentage = 75
    sc.render.fps = FPS
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 94

    # Céu marciano quente p/ o Set Externo (alternado p/ azul-escuro tático no Interior)
    world = bpy.data.worlds.new('MarteCutsceneWorld')
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (*srgb_lin((0.76, 0.46, 0.28)), 1.0)
    bg.inputs['Strength'].default_value = 0.85

    # Sol Marciano p/ exterior + Luz frontal heroica p/ desembarque do Guerreiro
    ld_sol = bpy.data.lights.new('SolMarte', type='SUN')
    ld_sol.energy = 3.6
    ld_sol.color = srgb_lin((1.0, 0.82, 0.64))
    ob_sol = bpy.data.objects.new('SolMarte', ld_sol)
    sc.collection.objects.link(ob_sol)
    ob_sol.rotation_euler = (math.radians(58), math.radians(12), math.radians(-38))

    ld_hero_ext = bpy.data.lights.new('FillHeroiMarte', type='AREA')
    ld_hero_ext.energy = 260.0
    ld_hero_ext.size = 4.0
    ld_hero_ext.color = srgb_lin((1.0, 0.88, 0.76))
    ld_hero_ext.use_shadow = False
    ob_hero_ext = bpy.data.objects.new('FillHeroiMarte', ld_hero_ext)
    sc.collection.objects.link(ob_hero_ext)
    ob_hero_ext.location = (-8.5, -7.8, 2.6)
    ob_hero_ext.rotation_euler = (math.radians(68), 0.0, math.radians(-42))

    # --------------------------------------------------------------------------
    # SET 1: EXTERIOR DE MARTE (Terreno NASA + Biodomo + Rover + Nave pousando!)
    # --------------------------------------------------------------------------
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB_TERRENO)
    obs_terreno = list(set(bpy.data.objects) - antes)

    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB_ESTRUT)
    obs_estrut = list(set(bpy.data.objects) - antes)
    for o in obs_estrut:
        if o.parent is None:
            if 'Biodomo' in o.name:
                o.location = (38.0, 22.0, 0.2)
            elif 'Rover' in o.name:
                o.location = (-16.0, -13.0, 0.1)
            else:
                o.location = (6000.0, 6000.0, -200.0)

    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB_NAVE)
    obs_nave = list(set(bpy.data.objects) - antes)
    piv_nave = bpy.data.objects.new('PivoNavePouso', None)
    sc.collection.objects.link(piv_nave)
    for o in obs_nave:
        if o.parent is None:
            o.parent = piv_nave

    # Jatos azuis-brancos dos propulsores traseiros da nave (cauda em y = +4,43)
    mat_jato = mat_pbr('MatJatoNave', (0.35, 0.85, 1.0), rough=0.1, metal=0.0, em_cor=(0.30, 0.85, 1.0), em_forca=12.0)
    mat_jato.shadow_method = 'NONE'
    jatos_nave = []
    for sx in (-1.28, 1.28):
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.72, radius2=0.05, depth=4.8, location=(sx, 6.65, 1.55), rotation=(math.radians(-90), 0, 0))
        jn = bpy.context.active_object
        jn.data.materials.append(mat_jato)
        jn.parent = piv_nave
        jatos_nave.append(jn)

    # Nuvens suaves de poeira marciana com textura radial translúcida (sem sombra dura!)
    img_po = bpy.data.images.new('TexPoeiraSuave', width=64, height=64, alpha=True)
    yy, xx = np.mgrid[0:64, 0:64]
    rr_p = np.hypot(xx - 31.5, yy - 31.5) / 31.5
    alfa_p = np.clip(1.0 - rr_p ** 1.6, 0.0, 1.0) ** 2.0 * 0.52
    px_po = np.zeros((64, 64, 4), dtype=np.float32)
    px_po[:, :, 0] = 0.62; px_po[:, :, 1] = 0.28; px_po[:, :, 2] = 0.14; px_po[:, :, 3] = alfa_p
    img_po.pixels = px_po.ravel().tolist()

    mat_poeira = bpy.data.materials.new('MatPoeiraVol')
    mat_poeira.use_nodes = True
    mat_poeira.blend_method = 'BLEND'
    mat_poeira.shadow_method = 'NONE'
    nt_p = mat_poeira.node_tree
    bsdf_p = nt_p.nodes['Principled BSDF']
    bsdf_p.inputs['Roughness'].default_value = 1.0
    tn_p = nt_p.nodes.new('ShaderNodeTexImage')
    tn_p.image = img_po
    nt_p.links.new(tn_p.outputs['Color'], bsdf_p.inputs['Base Color'])
    nt_p.links.new(tn_p.outputs['Alpha'], bsdf_p.inputs['Alpha'])

    bolhas_poeira = []
    for k in range(18):
        bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0, 0, -50))
        bp = bpy.context.active_object
        bp.data.materials.append(mat_poeira)
        bolhas_poeira.append((bp, (k / 18.0) * math.pi * 2.0, (k % 3) * 0.35))

    # --------------------------------------------------------------------------
    # SET 2: INTERIOR DA ARMARIA TÁTICA DA NAVE (em X=500, Y=500, Z=80)
    # --------------------------------------------------------------------------
    IX, IY, IZ = 500.0, 500.0, 80.0
    mat_casco_int = mat_pbr('CascoArmaria',   (0.09, 0.10, 0.12), rough=0.40, metal=0.82)
    mat_piso_int  = mat_pbr('PisoArmaria',    (0.14, 0.15, 0.17), rough=0.34, metal=0.86)
    mat_nervura   = mat_pbr('NervuraArmaria', (0.20, 0.22, 0.25), rough=0.36, metal=0.88)
    mat_led_lar   = mat_pbr('LedArmariaLar',  (1.00, 0.45, 0.05), rough=0.15, metal=0.1, em_cor=(1.0, 0.44, 0.05), em_forca=4.5)
    mat_led_az    = mat_pbr('LedArmariaAzul', (0.15, 0.80, 1.00), rough=0.15, metal=0.1, em_cor=(0.15, 0.82, 1.00), em_forca=5.5)
    mat_painel_br = mat_pbr('PainelTetoLuz',  (0.92, 0.95, 1.00), rough=0.20, metal=0.1, em_cor=(0.88, 0.94, 1.00), em_forca=2.8)
    mat_janela_m  = mat_pbr('JanelaMarte',    (0.88, 0.44, 0.20), rough=0.25, metal=0.1, em_cor=(0.88, 0.42, 0.18), em_forca=1.6)

    def add_box_int(dx, dy, dz, sx, sy, sz, mt, bev=0.015):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(IX + dx, IY + dy, IZ + dz))
        o = bpy.context.active_object
        o.scale = (sx, sy, sz)
        bpy.ops.object.transform_apply(location=False, scale=True)
        if bev > 0:
            md = o.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = 2; bpy.ops.object.modifier_apply(modifier='b')
        o.data.materials.append(mt)
        return o

    add_box_int(0, 0, -0.08, 6.4, 9.2, 0.16, mat_piso_int, 0.01)
    add_box_int(0, 0,  3.48, 6.4, 9.2, 0.16, mat_casco_int, 0.01)
    add_box_int(-3.1, 0, 1.7, 0.22, 9.2, 3.6, mat_casco_int, 0.01)
    add_box_int( 3.1, 0, 1.7, 0.22, 9.2, 3.6, mat_casco_int, 0.01)
    add_box_int(0,  4.5, 1.7, 6.4, 0.22, 3.6, mat_casco_int, 0.01)
    add_box_int(0, -4.5, 1.7, 6.4, 0.22, 3.6, mat_casco_int, 0.01)

    for ky in (-3.2, -1.6, 0.0, 1.6, 3.2):
        add_box_int(-2.85, ky, 1.7, 0.26, 0.24, 3.35, mat_nervura, 0.02)
        add_box_int( 2.85, ky, 1.7, 0.26, 0.24, 3.35, mat_nervura, 0.02)
        add_box_int(0.0,   ky, 3.34, 5.7, 0.22, 0.14, mat_nervura, 0.015)
        add_box_int(0.0,   ky, 3.26, 1.8, 0.10, 0.03, mat_painel_br, 0.004)
    for sx in (-1.35, 1.35):
        add_box_int(sx, 0.0, 0.008, 0.045, 7.6, 0.012, mat_led_lar, 0.002)
    add_box_int(-1.75, 4.35, 1.85, 1.55, 0.04, 0.78, mat_janela_m, 0.01)

    PY = 0.40
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=1.18, depth=0.10, location=(IX, IY + PY, IZ + 0.05))
    plat = bpy.context.active_object; plat.data.materials.append(mat_nervura)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.05, minor_radius=0.022, location=(IX, IY + PY, IZ + 0.105))
    aro_plat = bpy.context.active_object; aro_plat.data.materials.append(mat_led_az)

    braco_gantry = add_box_int(0.0, PY, 2.85, 0.42, 0.42, 1.15, mat_nervura, 0.02)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.78, minor_radius=0.022, location=(IX, IY + PY, IZ + 0.12))
    anel_scan_az = bpy.context.active_object; anel_scan_az.data.materials.append(mat_led_az)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.72, minor_radius=0.018, location=(IX, IY + PY, IZ + 0.12))
    anel_scan_lar = bpy.context.active_object; anel_scan_lar.data.materials.append(mat_led_lar)

    mat_campo_holo = mat_pbr('CampoHolo', (0.18, 0.82, 1.0), rough=0.1, metal=0.0, em_cor=(0.20, 0.85, 1.0), em_forca=5.2, alpha=0.26)
    mat_campo_holo.shadow_method = 'NONE'
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.72, depth=1.95, location=(IX, IY + PY, IZ + 1.05))
    cil_holo = bpy.context.active_object; cil_holo.data.materials.append(mat_campo_holo)

    # Rack escuro de Armas na parede direita com filetes LED finos (destaca o Fuzil de Plasma!)
    add_box_int(1.48, 0.55, 1.25, 0.16, 1.15, 1.55, mat_casco_int, 0.018)
    add_box_int(1.39, 0.55, 1.98, 0.03, 1.05, 0.03, mat_led_lar, 0.002)
    add_box_int(1.39, 0.55, 0.52, 0.03, 1.05, 0.03, mat_led_lar, 0.002)

    def add_luz_int(n, dx, dy, dz, rot, en, sx, sy, cor, sombra=False):
        ld = bpy.data.lights.new(n, 'AREA')
        ld.energy = en; ld.shape = 'RECTANGLE'; ld.size = sx; ld.size_y = sy; ld.color = srgb_lin(cor)
        ld.use_shadow = sombra
        lo = bpy.data.objects.new(n, ld); sc.collection.objects.link(lo)
        lo.location = (IX + dx, IY + dy, IZ + dz)
        lo.rotation_euler = tuple(math.radians(a) for a in rot)
        return lo

    add_luz_int('IntKey',  -1.4, -1.9, 2.5, (52, 0, -24),  190.0, 2.2, 1.6, (0.94, 0.97, 1.00), sombra=False)
    add_luz_int('IntRimL', -2.1,  1.6, 2.2, (65, 0, -132), 220.0, 1.6, 2.0, (1.00, 0.58, 0.25), sombra=False)
    add_luz_int('IntRimR',  2.1,  1.4, 2.2, (65, 0,  132), 210.0, 1.6, 2.0, (0.35, 0.82, 1.00), sombra=False)
    ld_pulso = bpy.data.lights.new('PulsoTransf', 'POINT')
    ld_pulso.energy = 0.0; ld_pulso.color = srgb_lin((0.35, 0.88, 1.00)); ld_pulso.use_shadow = False
    ob_pulso = bpy.data.objects.new('PulsoTransf', ld_pulso); sc.collection.objects.link(ob_pulso)
    ob_pulso.location = (IX, IY + PY, IZ + 1.25)

    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB_ASTRO)
    obs_astro = list(set(bpy.data.objects) - antes)
    for o in list(obs_astro):
        if o.name.startswith('Icosphere'):
            bpy.data.objects.remove(o, do_unlink=True)
            obs_astro.remove(o)
    piv_astro = bpy.data.objects.new('PivoAstro', None); sc.collection.objects.link(piv_astro)
    for o in obs_astro:
        if o.parent is None:
            o.parent = piv_astro

    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB_GUERR)
    obs_guerr = list(set(bpy.data.objects) - antes)
    for o in list(obs_guerr):
        if o.name.startswith('Icosphere'):
            bpy.data.objects.remove(o, do_unlink=True)
            obs_guerr.remove(o)
    arm_guerr = [o for o in obs_guerr if o.type == 'ARMATURE'][0]
    piv_guerr = bpy.data.objects.new('PivoGuerreiro', None); sc.collection.objects.link(piv_guerr)
    for o in obs_guerr:
        if o.parent is None:
            o.parent = piv_guerr

    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB_FUZIL)
    obs_fr = list(set(bpy.data.objects) - antes)
    fuzil_rack = [o for o in obs_fr if o.parent is None][0]
    fuzil_rack.name = 'FuzilNoRack'

    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB_FUZIL)
    obs_fm = list(set(bpy.data.objects) - antes)
    fuzil_mao = [o for o in obs_fm if o.parent is None][0]
    fuzil_mao.name = 'FuzilNaMao'

    rampa_piv = bpy.data.objects.new('PivoRampaMarte', None); sc.collection.objects.link(rampa_piv)
    rampa_piv.location = (0.0, 4.25, 0.26)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 1.35, 0.0))
    rampa_mesh = bpy.context.active_object
    rampa_mesh.scale = (2.30, 2.70, 0.12)
    bpy.ops.object.transform_apply(location=False, scale=True)
    rampa_mesh.data.materials.append(mat_piso_int)
    rampa_mesh.parent = rampa_piv

    jatos_jet = []
    for sx in (-0.154, 0.154):
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.036, radius2=0.005, depth=0.38, location=(sx, 0.17, 1.12))
        jj = bpy.context.active_object
        jj.data.materials.append(mat_jato)
        jj.parent = piv_guerr
        jatos_jet.append(jj)

    cd = bpy.data.cameras.new('CamCutscene')
    cd.lens = 42.0
    cam = bpy.data.objects.new('CamCutscene', cd)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def apontar_cam(pos, alvo, lente=42.0):
        cam.location = Vector(pos)
        cd.lens = lente
        d = (Vector(alvo) - cam.location).normalized()
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    def set_vis_arvore(obs_lista, visivel):
        hr = not visivel
        for o in obs_lista:
            if o and o.name in bpy.data.objects:
                o.hide_render = hr

    def pose_bracos_guerreiro(modo_pose, k=1.0):
        bpy.context.view_layer.objects.active = arm_guerr
        for pb in arm_guerr.pose.bones:
            pb.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()
        if modo_pose == 'abertos':
            for side, sgn in (('l', 1.0), ('r', -1.0)):
                b_ua = arm_guerr.data.bones[f'upperarm_{side}']
                pb_ua = arm_guerr.pose.bones[f'upperarm_{side}']
                ang = lerp(16.0, 28.0, k) * sgn
                pb_ua.matrix = (
                    Matrix.Translation(b_ua.head_local)
                    @ Matrix.Rotation(math.radians(ang), 4, 'Y')
                    @ Matrix.Rotation(math.radians(-6.0), 4, 'X')
                    @ Matrix.Translation(-b_ua.head_local)
                ) @ pb_ua.matrix
            bpy.context.view_layer.update()
        elif modo_pose == 'rifle':
            # Mesma pose heroica natural e testada do Turnaround (mão direita segura o Fuzil na lateral, mão esquerda tática)!
            for side, sgn in (('l', 1.0), ('r', -1.0)):
                b_ua = arm_guerr.data.bones[f'upperarm_{side}']
                pb_ua = arm_guerr.pose.bones[f'upperarm_{side}']
                pb_ua.matrix = (
                    Matrix.Translation(b_ua.head_local)
                    @ Matrix.Rotation(math.radians(29.0 * sgn), 4, 'Y')
                    @ Matrix.Rotation(math.radians(-6.0), 4, 'X')
                    @ Matrix.Translation(-b_ua.head_local)
                ) @ pb_ua.matrix
                bpy.context.view_layer.update()
                pb_la = arm_guerr.pose.bones[f'lowerarm_{side}']
                pb_la.matrix = (
                    Matrix.Translation(pb_la.head)
                    @ Matrix.Rotation(math.radians(-16.0), 4, 'X')
                    @ Matrix.Translation(-pb_la.head)
                ) @ pb_la.matrix
                bpy.context.view_layer.update()

    # ==========================================================================
    # 3. LOOP DE RENDERIZAÇÃO QUADRO A QUADRO (208 QUADROS @ 16 FPS -> 24 FPS MP4)
    #    1..56 (0–3,5s): Pouso no solo de Marte
    #    57..98 (3,5–6,1s): Astronauta entra na Câmara de Equipagem
    #    99..148 (6,1–9,25s): Troca do traje de astronauta pelo Traje Guerreiro
    #    149..178 (9,3–11,1s): Guerreiro empunha o Fuzil de Plasma
    #    179..208 (11,1–13,0s): Desembarque equipado diante da Nave em Marte!
    # ==========================================================================
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    modo_test5 = '--test5' in argv
    dir_test5 = argv[argv.index('--test5') + 1] if modo_test5 else None
    quadros_alvo = [32, 82, 126, 165, 196] if modo_test5 else list(range(1, N_FRAMES + 1))

    print(f'Renderizando {len(quadros_alvo)} quadros HD (1280x720) no Blender 4.0 EEVEE...')
    for f in quadros_alvo:
        if not modo_test5:
            fp_chk = os.path.join(QUADROS_DIR, f'frame_{f:04d}.jpg')
            if os.path.exists(fp_chk) and os.path.getsize(fp_chk) > 2048:
                continue
        sc.frame_set(f)
        t_seg = (f - 1) / FPS

        eh_exterior = (f <= 56) or (f >= 179)
        set_vis_arvore(obs_terreno, eh_exterior)
        set_vis_arvore(obs_estrut, eh_exterior)
        set_vis_arvore(obs_nave, eh_exterior)
        ob_sol.hide_render = not eh_exterior
        ob_hero_ext.hide_render = f < 179
        if eh_exterior:
            bg.inputs['Color'].default_value = (*srgb_lin((0.76, 0.46, 0.28)), 1.0)
            bg.inputs['Strength'].default_value = 0.85
        else:
            bg.inputs['Color'].default_value = (*srgb_lin((0.06, 0.08, 0.11)), 1.0)
            bg.inputs['Strength'].default_value = 0.52

        anel_scan_az.hide_render = True
        anel_scan_lar.hide_render = True
        cil_holo.hide_render = True
        ld_pulso.energy = 0.0
        for jj in jatos_jet:
            jj.hide_render = True

        # ----------------------------------------------------------------------
        # ATO 1 (frames 1..56 · 0.0s – 3.5s): POUSO DA NAVE NO SOLO DE MARTE
        # ----------------------------------------------------------------------
        if f <= 56:
            set_vis_arvore(obs_astro, False)
            set_vis_arvore(obs_guerr, False)
            set_vis_arvore(obs_fr, False)
            set_vis_arvore(obs_fm, False)
            rampa_mesh.hide_render = True

            u = (f - 1) / 55.0
            k_desc = suave(min(1.0, u / 0.82))
            ny = lerp(26.0, 0.0, k_desc)
            nz = lerp(19.0, 0.0, u ** 0.72 if u < 0.82 else 1.0)
            pitch = math.radians(lerp(-8.0, 11.0, suave(u / 0.78)) * (1.0 - suave((u - 0.78) / 0.22)))
            piv_nave.location = (0.0, ny, nz)
            piv_nave.rotation_euler = (pitch, math.radians(math.sin(t_seg * 3.5) * 1.6 * (1 - k_desc)), 0.0)

            esc_j = (1.15 + 0.25 * math.sin(t_seg * 45.0)) * lerp(1.0, 0.08, suave((u - 0.80) / 0.20))
            for jn in jatos_nave:
                jn.hide_render = esc_j < 0.12
                jn.scale = (1.0, 1.0, esc_j)

            trem = math.exp(-((u - 0.81) / 0.045) ** 2) * 0.14 * math.sin(f * 2.7)
            apontar_cam(
                pos=(lerp(-14.0, -10.5, suave(u)), lerp(-14.5, -11.5, suave(u)), lerp(2.2, 1.65, suave(u)) + trem),
                alvo=(0.0, lerp(14.0, 0.0, suave(u)), lerp(9.0, 1.65, suave(u)) + trem * 0.5),
                lente=40.0
            )

            k_po = suave((u - 0.28) / 0.55)
            for idx_b, (bp, ang_b, off_b) in enumerate(bolhas_poeira):
                bp.hide_render = k_po < 0.02
                rr = 2.2 + ((t_seg * 9.5 + off_b * 12.0 + idx_b * 0.8) % 13.0) * k_po
                bx = piv_nave.location.x + math.cos(ang_b + t_seg * 0.4) * rr
                by = piv_nave.location.y + math.sin(ang_b + t_seg * 0.4) * rr
                bp.location = (bx, by, 0.65 + rr * 0.10)
                esc_b = (1.1 + rr * 0.25) * k_po
                bp.scale = (esc_b * 1.4, esc_b * 0.9, 1.0)
                bp.rotation_euler = (cam.location - bp.location).to_track_quat('Z', 'Y').to_euler()

        # ----------------------------------------------------------------------
        # ATO 2 (frames 57..98 · 3.5s – 6.1s): ASTRONAUTA ENTRA NA CÂMARA INTERNA
        # ----------------------------------------------------------------------
        elif f <= 98:
            for bp, _, _ in bolhas_poeira:
                bp.hide_render = True
            for jn in jatos_nave:
                jn.hide_render = True
            rampa_mesh.hide_render = True
            set_vis_arvore(obs_astro, True)
            set_vis_arvore(obs_guerr, False)
            set_vis_arvore(obs_fr, True)
            set_vis_arvore(obs_fm, False)

            u = (f - 57) / 41.0
            k_walk = suave(min(1.0, u / 0.62))
            ay = lerp(PY + 1.10, PY, k_walk)
            bal_passo = math.sin(t_seg * 9.5) * 0.032 * (1.0 - k_walk)
            piv_astro.location = (IX, IY + ay, IZ + 0.10 + abs(bal_passo))
            piv_astro.rotation_euler = (0.0, 0.0, math.radians(lerp(-8.0, 0.0, k_walk)))

            fuzil_rack.location = (IX + 1.28, IY + 0.55, IZ + 1.28)
            fuzil_rack.rotation_euler = (math.radians(90), 0.0, math.radians(-90))

            if u > 0.60:
                anel_scan_az.hide_render = False
                anel_scan_az.location = (IX, IY + PY, IZ + 0.13 + (u - 0.60) * 0.55)
                ob_pulso.location = (IX, IY + PY, IZ + 1.25)
                ld_pulso.energy = (u - 0.60) * 80.0

            apontar_cam(
                pos=(IX + lerp(-0.95, -0.55, suave(u)), IY + lerp(-2.95, -2.35, suave(u)), IZ + lerp(1.38, 1.32, suave(u))),
                alvo=(IX + 0.22, IY + ay, IZ + 1.18),
                lente=35.0
            )

        # ----------------------------------------------------------------------
        # ATO 3 (frames 99..148 · 6.1s – 9.25s): TRANSFORMAÇÃO NO TRAJE GUERREIRO!
        # ----------------------------------------------------------------------
        elif f <= 148:
            for bp, _, _ in bolhas_poeira:
                bp.hide_render = True
            for jn in jatos_nave:
                jn.hide_render = True
            rampa_mesh.hide_render = True
            set_vis_arvore(obs_fr, True)
            set_vis_arvore(obs_fm, False)

            u = (f - 99) / 49.0
            fuzil_rack.location = (IX + 1.28, IY + 0.55, IZ + 1.28)
            fuzil_rack.rotation_euler = (math.radians(90), 0.0, math.radians(-90))

            if u < 0.72:
                ks = min(1.0, u / 0.64)
                anel_scan_az.hide_render = False
                anel_scan_lar.hide_render = False
                anel_scan_az.location = (IX, IY + PY, IZ + 0.12 + ks * 1.80)
                anel_scan_lar.location = (IX, IY + PY, IZ + 0.12 + max(0.0, ks - 0.10) * 1.80)

            pulso_k = math.exp(-((u - 0.36) / 0.09) ** 2)
            cil_holo.hide_render = pulso_k < 0.12
            cil_holo.scale = (1.0 + pulso_k * 0.22, 1.0 + pulso_k * 0.22, 1.0)
            ob_pulso.location = (IX, IY + PY - 0.5, IZ + 1.25)
            ld_pulso.energy = 25.0 + pulso_k * 320.0
            braco_gantry.location = (IX, IY + PY, IZ + lerp(2.85, 2.40, math.sin(min(1.0, u / 0.72) * math.pi)))

            if u < 0.36:
                set_vis_arvore(obs_astro, True)
                set_vis_arvore(obs_guerr, False)
                piv_astro.location = (IX, IY + PY, IZ + 0.10)
                piv_astro.rotation_euler = (0, 0, 0)
            else:
                set_vis_arvore(obs_astro, False)
                set_vis_arvore(obs_guerr, True)
                piv_guerr.location = (IX, IY + PY, IZ + 0.10)
                # Gira levemente o guerreiro para mostrar o Jetpack alado e o computador de pulso!
                piv_guerr.rotation_euler = (0, 0, math.radians(lerp(-35.0, 28.0, suave((u - 0.36) / 0.64))))
                pose_bracos_guerreiro('abertos', suave((u - 0.36) / 0.45))

                if 0.68 <= u <= 0.94:
                    for jj in jatos_jet:
                        jj.hide_render = False
                        jj.scale = (1.0, 1.0, 0.75 + 0.35 * math.sin(f * 1.9))

            # Arco frontal desimpedido (-0.48 rad .. +0.38 rad) mostrando 100% do capacete dourado ao peito/cinto!
            ang_orb = lerp(-0.48, 0.38, suave(u))
            dist_orb = lerp(2.65, 2.25, suave(u))
            apontar_cam(
                pos=(IX + math.sin(ang_orb) * dist_orb, IY + PY - math.cos(ang_orb) * dist_orb, IZ + lerp(1.36, 1.48, suave(u))),
                alvo=(IX + 0.06, IY + PY, IZ + lerp(1.16, 1.24, suave(u))),
                lente=lerp(35.0, 38.0, suave(u))
            )

        # ----------------------------------------------------------------------
        # ATO 4 (frames 149..178 · 9.3s – 11.1s): EMPUNHANDO O FUZIL DE PLASMA!
        # ----------------------------------------------------------------------
        elif f <= 178:
            for bp, _, _ in bolhas_poeira:
                bp.hide_render = True
            for jn in jatos_nave:
                jn.hide_render = True
            rampa_mesh.hide_render = True
            set_vis_arvore(obs_astro, False)
            set_vis_arvore(obs_guerr, True)
            set_vis_arvore(obs_fr, False)
            set_vis_arvore(obs_fm, True)

            u = (f - 149) / 29.0
            rz_g = math.radians(lerp(-22.0, 18.0, suave(u)))
            piv_guerr.location = (IX + 0.12, IY + PY, IZ + 0.10)
            piv_guerr.rotation_euler = (0.0, 0.0, rz_g)
            pose_bracos_guerreiro('rifle', 1.0)
            bpy.context.view_layer.update()

            pos_mao_w = arm_guerr.matrix_world @ arm_guerr.pose.bones['hand_r'].head
            fuzil_mao.matrix_world = (
                Matrix.Translation(pos_mao_w)
                @ Matrix.Rotation(rz_g, 4, 'Z')
                @ Matrix.Translation((-0.02, -0.04, -0.05))
                @ Euler((math.radians(-72), math.radians(8), math.radians(-12))).to_matrix().to_4x4()
            )
            ob_pulso.location = (IX - 0.4, IY + PY - 1.2, IZ + 1.45)
            ld_pulso.energy = 18.0

            apontar_cam(
                pos=(IX + lerp(-0.55, 0.42, suave(u)), IY + PY - lerp(2.42, 2.15, suave(u)), IZ + lerp(1.44, 1.50, suave(u))),
                alvo=(IX + 0.10, IY + PY, IZ + 1.26),
                lente=36.0
            )

        # ----------------------------------------------------------------------
        # ATO 5 (frames 179..208 · 11.1s – 13.0s): DESEMBARQUE EM MARTE DIANTE DA NAVE!
        # ----------------------------------------------------------------------
        else:
            set_vis_arvore(obs_astro, False)
            set_vis_arvore(obs_guerr, True)
            set_vis_arvore(obs_fr, False)
            set_vis_arvore(obs_fm, True)
            rampa_mesh.hide_render = False
            for jn in jatos_nave:
                jn.hide_render = True

            u = (f - 179) / 29.0
            piv_nave.location = (0.0, 0.0, 0.0)
            piv_nave.rotation_euler = (0.0, 0.0, 0.0)

            # Rampa lateral-frontal junto à proa da nave (longe dos bocais traseiros!), com as Montanhas NASA e o Biodomo ao fundo!
            rampa_piv.location = (-2.8, -1.8, 0.22)
            rampa_piv.rotation_euler = (0.0, math.radians(lerp(18.0, -6.0, suave(min(1.0, u / 0.55)))), math.radians(90.0))

            gx = lerp(-3.6, -5.2, suave(u))
            gy = lerp(-2.2, -3.6, suave(u))
            gz = lerp(0.18, 0.02, suave(u)) + abs(math.sin(t_seg * 8.5)) * 0.022
            rz_g = math.radians(-38.0)
            piv_guerr.location = (gx, gy, gz)
            piv_guerr.rotation_euler = (0.0, 0.0, rz_g)
            pose_bracos_guerreiro('rifle', 1.0)
            bpy.context.view_layer.update()

            pos_mao_w = arm_guerr.matrix_world @ arm_guerr.pose.bones['hand_r'].head
            fuzil_mao.matrix_world = (
                Matrix.Translation(pos_mao_w)
                @ Matrix.Rotation(rz_g, 4, 'Z')
                @ Matrix.Translation((-0.02, -0.04, -0.05))
                @ Euler((math.radians(-72), math.radians(8), math.radians(-12))).to_matrix().to_4x4()
            )

            apontar_cam(
                pos=(lerp(-7.4, -8.4, suave(u)), lerp(-6.4, -7.4, suave(u)), lerp(1.28, 1.38, suave(u))),
                alvo=(gx + 0.8, gy + 0.8, gz + 1.18),
                lente=40.0
            )

            for idx_b, (bp, ang_b, _) in enumerate(bolhas_poeira):
                bp.hide_render = idx_b >= 6
                if idx_b < 6:
                    bp.location = (-6.5 + idx_b * 1.4 + t_seg * 0.3, -4.5 + (idx_b % 3) * 1.6, 0.55)
                    bp.scale = (1.5, 0.85, 1.0)
                    bp.rotation_euler = (cam.location - bp.location).to_track_quat('Z', 'Y').to_euler()

        if modo_test5:
            idx_s = quadros_alvo.index(f) + 1
            sc.render.filepath = os.path.join(dir_test5, f'cutscene_shot_{idx_s}.jpg')
            bpy.ops.render.render(write_still=True)
            print(f'  -> Preview Shot {idx_s} (frame {f}) salvo!', flush=True)
        else:
            sc.render.filepath = os.path.join(QUADROS_DIR, f'frame_{f:04d}.jpg')
            bpy.ops.render.render(write_still=True)
            if f % 32 == 0 or f == N_FRAMES:
                print(f'  -> Quadro {f}/{N_FRAMES} concluído', flush=True)


def codificar_mp4():
    cmd = [
        'ffmpeg', '-y',
        '-framerate', str(FPS),
        '-i', os.path.join(QUADROS_DIR, 'frame_%04d.jpg'),
        '-i', WAV_PATH,
        '-vf', 'scale=1280:720:flags=lanczos,minterpolate=fps=24:mi_mode=blend',
        '-c:v', 'libx264',
        '-preset', 'medium',
        '-crf', '20',
        '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart',
        '-c:a', 'aac',
        '-b:a', '160k',
        '-shortest',
        MP4_OUT,
    ]
    subprocess.run(cmd, check=True)
    shutil.rmtree(QUADROS_DIR, ignore_errors=True)
    if os.path.exists(WAV_PATH):
        os.remove(WAV_PATH)
    print('Cutscene MP4 HD finalizada em:', MP4_OUT)


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if '--test5' in argv:
        montar_e_renderizar()
    else:
        gerar_audio_cutscene(WAV_PATH)
        montar_e_renderizar()
        codificar_mp4()
