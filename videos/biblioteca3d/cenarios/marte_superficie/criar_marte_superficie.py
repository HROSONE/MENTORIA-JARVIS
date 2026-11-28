"""MARTE no Blender 4.0: monta o terreno de 1400 m × 1400 m com texturas e altimetria reais da NASA/USGS,
o horizonte de 14 km com vulcão-escudo estilo Olympus Mons e escarpas MOLA, o Arco Natural de Arenito,
as 6 famílias de rochas marcianas (textura real Perseverance PIA26481), o Rover Marciano 6x6 dirigível
e as 4 Megaestruturas de Terraformação (Biodomo Central, Usina Geotérmica, Extrator Aquífero e Torre da Magnetosfera).

Exporta:
  - marte_terreno.glb     (MarteTerreno + MarteHorizonte + ArcoMarciano)
  - marte_rochas.glb      (RochaMarte0 .. RochaMarte5)
  - marte_estruturas.glb  (RoverMarte6x6, NucleoBiodomo, UsinaGeotermica, ExtratorAquifero, TorreMagnetosfera)

Coordenadas: Three (x, y, z) = Blender (x, -z, y) -> export_yup=True converte Z_blender -> Y_three e -Y_blender -> +Z_three.
Uso: blender -b -P criar_marte_superficie.py -- [--render previas] [--amostras 32]
"""
import json
import math
import os
import random
import sys
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Euler, noise

AQUI = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(AQUI, "gerado")
arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opc(n, p=None):
    return arg[arg.index("--" + n) + 1] if "--" + n in arg else p


SAIDA_GLB = opc("glb", AQUI)
SAIDA_R = opc("render")
AMOSTRAS = int(opc("amostras", 32))

META = json.load(open(os.path.join(G, "rochas_marte.json")))
L, NJ = float(META["L"]), int(META["n"])
HJ = np.fromfile(os.path.join(G, "altura_jogo.bin"), dtype=np.float32).reshape(NJ, NJ)
MOLA_H = np.load(os.path.join(G, "mola_horizonte.npy"))

bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene


def altura(x, z):
    fx = np.clip((np.asarray(x) + L / 2) / L * (NJ - 1), 0, NJ - 1.001)
    fz = np.clip((np.asarray(z) + L / 2) / L * (NJ - 1), 0, NJ - 1.001)
    j, i = np.floor(fx).astype(int), np.floor(fz).astype(int)
    a, b = fx - j, fz - i
    return (
        HJ[i, j] * (1 - a) * (1 - b)
        + HJ[i, j + 1] * a * (1 - b)
        + HJ[i + 1, j] * (1 - a) * b
        + HJ[i + 1, j + 1] * a * b
    )


def malha(nome, verts, faces, uvs=None):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    if uvs is not None:
        uv = me.uv_layers.new(name="UVMap")
        idx = np.zeros(len(me.loops), dtype=int)
        me.loops.foreach_get("vertex_index", idx)
        uv.data.foreach_set("uv", uvs[idx].astype(np.float32).ravel())
    if hasattr(me, "shade_smooth"):
        me.shade_smooth()
    else:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(nome, me)
    cena.collection.objects.link(ob)
    return ob


def grade_faces(nr, nc, fecha=False):
    f = []
    for i in range(nr - 1):
        for j in range(nc - (0 if fecha else 1)):
            j2 = (j + 1) % nc
            a, b, c, d = i * nc + j, i * nc + j2, (i + 1) * nc + j2, (i + 1) * nc + j
            f.append((a, d, c, b))
    return f


def imagem(arq, nao_cor=False):
    im = bpy.data.images.load(os.path.join(G, arq) if not os.path.isabs(arq) else arq)
    im.colorspace_settings.name = "Non-Color" if nao_cor else "sRGB"
    return im


def mat_pbr(nome, cor=(0.8, 0.8, 0.8, 1.0), rough=0.45, metal=0.2, emissao=None, forca_em=0.0, alfa=1.0):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = cor
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emissao is not None and forca_em > 0:
        bsdf.inputs["Emission Color"].default_value = (*emissao[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = forca_em
    if alfa < 0.999:
        bsdf.inputs["Alpha"].default_value = alfa
        m.blend_method = "BLEND"
    return m


# ==============================================================================
# 1. MATERIAIS COM TEXTURAS REAIS DA NASA (Terreno + Rocha Perseverance PIA26481)
# ==============================================================================
def criar_mat_terreno_marte():
    m = bpy.data.materials.new("MarteRegolitoNASA")
    m.use_nodes = True
    nt = m.node_tree
    N_, Lk = nt.nodes, nt.links
    bsdf = N_["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.94
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.16

    tc = N_.new("ShaderNodeTexImage")
    tc.image = imagem("albedo.png", False)
    tc.extension = "MIRROR"
    Lk.new(tc.outputs["Color"], bsdf.inputs["Base Color"])

    tn = N_.new("ShaderNodeTexImage")
    tn.image = imagem("normal.png", True)
    tn.extension = "MIRROR"
    nm = N_.new("ShaderNodeNormalMap")
    nm.name = "NormalTerreno"
    nm.inputs["Strength"].default_value = 1.0
    Lk.new(tn.outputs["Color"], nm.inputs["Color"])
    Lk.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def criar_mat_rocha_nasa():
    m = bpy.data.materials.new("MarteRochaNASA")
    m.use_nodes = True
    nt = m.node_tree
    N_, Lk = nt.nodes, nt.links
    bsdf = N_["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.88
    bsdf.inputs["Metallic"].default_value = 0.02

    tc = N_.new("ShaderNodeTexImage")
    tc.image = imagem("nasa_rocha_albedo.png", False)
    tc.extension = "REPEAT"
    Lk.new(tc.outputs["Color"], bsdf.inputs["Base Color"])

    bmp = N_.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.42
    bmp.inputs["Distance"].default_value = 0.08
    Lk.new(tc.outputs["Color"], bmp.inputs["Height"])
    Lk.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


MAT_TERRENO = criar_mat_terreno_marte()
MAT_ROCHA = criar_mat_rocha_nasa()

# ==============================================================================
# 2. TERRENO JOGÁVEL (1400 m × 1400 m) + HORIZONTE MOLA ATÉ 14 KM + ARCO NATURAL
# ==============================================================================
c = np.linspace(-L / 2, L / 2, NJ)
XX, ZZ = np.meshgrid(c, c)
V = np.stack([XX.ravel(), -ZZ.ravel(), HJ.ravel()], 1)
UV = np.stack([(XX.ravel() + L / 2) / L, 1.0 - (ZZ.ravel() + L / 2) / L], 1)
ter = malha("MarteTerreno", V, grade_faces(NJ, NJ), UV)
ter.data.materials.append(MAT_TERRENO)

# Horizonte de 660 m até 14.000 m (14 km!) usando o recorte real de altimetria MOLA da NASA + Vulcão Olympus ao fundo!
NA, NR = 512, 112
rr = 660.0 + (14000.0 - 660.0) * (np.linspace(0, 1, NR) ** 2.15)
aa = np.linspace(0, 2 * np.pi, NA, endpoint=False)
RA, AA = np.meshgrid(rr, aa, indexing="ij")
hx, hz = RA * np.cos(AA), RA * np.sin(AA)

# Amostra altimetria real MOLA no anel externo
mh_h, mh_w = MOLA_H.shape
mu = np.clip((hx / 28000.0 + 0.5) * (mh_w - 1), 0, mh_w - 1.001)
mv = np.clip((hz / 28000.0 + 0.5) * (mh_h - 1), 0, mh_h - 1.001)
mj, mi = np.floor(mu).astype(int), np.floor(mv).astype(int)
ma, mb = mu - mj, mv - mi
mola_val = (
    MOLA_H[mi, mj] * (1 - ma) * (1 - mb)
    + MOLA_H[mi, mj + 1] * ma * (1 - mb)
    + MOLA_H[mi + 1, mj] * (1 - ma) * mb
    + MOLA_H[mi + 1, mj + 1] * ma * mb
)
mola_val = (mola_val - np.median(mola_val)) * 520.0

# Ruído de serras marcianas + grande vulcão-escudo estilo Olympus Mons ao NNW (x=-4800, z=-7800, +740 m!)
ruido_serra = np.array(
    [
        165.0 * noise.noise(Vector((x_ / 2200.0 + 3.1, z_ / 2200.0 - 1.7, 0.5)))
        + 68.0 * abs(noise.noise(Vector((x_ / 820.0 - 4.2, z_ / 820.0 + 2.3, 1.3))))
        for x_, z_ in zip(hx.ravel(), hz.ravel())
    ],
    dtype=np.float32,
).reshape(hx.shape)

d_olympus = np.hypot(hx - (-4600.0), hz - (-7900.0))
cone_olympus = np.clip(1.0 - d_olympus / 4600.0, 0.0, 1.0) ** 1.65 * 740.0
caldeira_olympus = np.exp(-((d_olympus / 680.0) ** 2)) * 115.0

k_trans = np.clip((RA - 820.0) / 1600.0, 0.0, 1.0)
k_trans = k_trans * k_trans * (3.0 - 2.0 * k_trans)
km_dist = np.clip((RA - 1700.0) / 7500.0, 0.0, 1.0) ** 1.35

dentro_quad = (np.abs(hx) < L / 2 - 3.0) & (np.abs(hz) < L / 2 - 3.0)
hb = altura(hx, hz)
hm = (mola_val * 0.65 + ruido_serra) * (0.12 + 0.88 * km_dist) + 185.0 * km_dist + cone_olympus - caldeira_olympus
hh = hb * (1.0 - k_trans) + (hb * 0.35 + hm) * k_trans
hh = np.where(dentro_quad, hb - 2.5, hh)

Vh = np.stack([hx.ravel(), -hz.ravel(), hh.ravel()], 1)
UVh = np.stack([(hx.ravel() + L / 2) / L, 1.0 - (hz.ravel() + L / 2) / L], 1)
hor = malha("MarteHorizonte", Vh, grade_faces(NR, NA, fecha=True), UVh)
hor.data.materials.append(MAT_TERRENO)


def criar_arco_marciano():
    """Arco natural escultural de arenito marciano na borda do Planalto Kimberley (318, -205)."""
    bm = bmesh.new()
    segs = 34
    va = 18.0   # vão de 18 m
    alt_arco = 11.5
    aneis = []
    for i in range(segs + 1):
        t = i / segs
        ang = t * math.pi
        cx = math.cos(ang) * (va * 0.5)
        cz = math.sin(ang) * alt_arco - 1.5
        esp = 2.6 - 0.95 * math.sin(ang) + 0.35 * math.sin(t * 9.0)
        anel = []
        for k in range(10):
            ak = (k / 10.0) * 2.0 * math.pi
            # achata levemente para parecer camadas sedimentares horizontais
            rx = esp * (1.0 + 0.22 * noise.noise(Vector((cx * 0.25, math.cos(ak), math.sin(ak)))))
            ry = esp * 0.85 * (1.0 + 0.22 * noise.noise(Vector((cz * 0.25 + 3.0, math.sin(ak), math.cos(ak)))))
            vx = cx + math.cos(ak) * rx * math.cos(ang * 0.35)
            vy = math.sin(ak) * ry
            vz = cz + math.cos(ak) * rx * 0.35
            v = bm.verts.new((vx, vy, vz))
            anel.append(v)
        aneis.append(anel)
    for i in range(segs):
        for k in range(10):
            k2 = (k + 1) % 10
            bm.faces.new((aneis[i][k], aneis[i][k2], aneis[i + 1][k2], aneis[i + 1][k]))
    bmesh.ops.contextual_create(bm, geom=aneis[0])
    bmesh.ops.contextual_create(bm, geom=aneis[-1])

    me = bpy.data.meshes.new("ArcoMarciano")
    bm.to_mesh(me)
    bm.free()
    # Projeção UV cúbica proporcional para a textura real Perseverance PIA26481
    uv_lay = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        poly.use_smooth = True
        n = poly.normal
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if abs(n.z) > 0.65:
                uv_lay.data[li].uv = (co.x * 0.18, co.y * 0.18)
            else:
                uv_lay.data[li].uv = ((co.x + co.y) * 0.16, co.z * 0.18)
    ob = bpy.data.objects.new("ArcoMarciano", me)
    cena.collection.objects.link(ob)
    ax, az = 318.0, -205.0
    ob.location = (ax, -az, float(altura(ax, az)) - 0.8)
    ob.rotation_euler = (0, 0, math.radians(38))
    me.materials.append(MAT_ROCHA)
    return ob


ARCO = criar_arco_marciano()

# ==============================================================================
# 3. SEIS FAMÍLIAS DE ROCHAS MARCIANAS (Ventifactos, Lajes e Pilares NASA PIA26481)
# ==============================================================================
PERFIS_ROCHA = [
    (1.15, 0.95, 0.62, 0.25),   # 0: matacão basáltico sub-arredondado
    (1.45, 1.10, 0.36, 0.18),   # 1: laje estratificada de arenito Kimberley
    (0.85, 0.80, 1.35, 0.30),   # 2: pilar erodido pelo vento (hoodoo marciano)
    (1.25, 0.78, 0.72, 0.35),   # 3: ventifacto facetado com crista eólica
    (1.05, 1.05, 0.52, 0.22),   # 4: bloco fraturado poligonal
    (0.92, 1.28, 0.82, 0.28),   # 5: afloramento angular de borda de cratera
]


def criar_rocha_marte(i):
    rnd = random.Random(200 + i * 17)
    ex, ey, ez, crista = PERFIS_ROCHA[i]
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    sem = Vector((rnd.random() * 12, rnd.random() * 12, rnd.random() * 12))
    for v in bm.verts:
        p = v.co.copy()
        d = (
            1.0
            + 0.26 * noise.noise(p * 1.4 + sem)
            + 0.11 * noise.noise(p * 3.9 + sem)
            + crista * abs(noise.noise(Vector((p.x * 1.8, p.y * 1.8, p.z * 3.2)) + sem * 2.0))
        )
        # Degraus sutis de estratificação horizontal
        estr = 1.0 + 0.045 * math.sin(p.z * 9.0 + i)
        v.co = Vector((p.x * ex * estr, p.y * ey * estr, p.z * ez)) * d
        if v.co.z < -0.26 * ez:
            v.co.z = -0.26 * ez
    me = bpy.data.meshes.new(f"RochaMarte{i}")
    bm.to_mesh(me)
    bm.free()
    uv_lay = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv_lay.data[li].uv = (co.x * 0.55 + co.y * 0.25 + 0.5, co.z * 0.65 + co.y * 0.35 + 0.5)
    ob = bpy.data.objects.new(f"RochaMarte{i}", me)
    cena.collection.objects.link(ob)
    dm = ob.modifiers.new("dec", "DECIMATE")
    dm.ratio = 0.52
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier="dec")
    ob.select_set(False)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(MAT_ROCHA)
    return ob


ROCHAS = [criar_rocha_marte(i) for i in range(6)]
for idx_r, r_ob in enumerate(ROCHAS):
    r_ob.location = (idx_r * 4.0 - 10.0, 0, -300.0)


# ==============================================================================
# 4. ROVER MARCIANO 6x6 PRESSURIZADO + 4 MEGAESTRUTURAS DE TERRAFORMAÇÃO
# ==============================================================================
MAT_BRANCO = mat_pbr("NASA_Branco", (0.88, 0.89, 0.91, 1), rough=0.36, metal=0.18)
MAT_TITANIO = mat_pbr("NASA_Titanio", (0.20, 0.23, 0.27, 1), rough=0.42, metal=0.62)
MAT_ESCURO = mat_pbr("NASA_Carbono", (0.09, 0.10, 0.12, 1), rough=0.58, metal=0.35)
MAT_COBRE = mat_pbr("NASA_Cobre", (0.84, 0.42, 0.14, 1), rough=0.32, metal=0.68)
MAT_VIDRO_OURO = mat_pbr("NASA_VisorOuro", (0.85, 0.62, 0.18, 1), rough=0.12, metal=0.78)
MAT_VIDRO_DOMO = mat_pbr("Domo_Vidro", (0.62, 0.86, 0.96, 1), rough=0.14, metal=0.08, alfa=0.36)
MAT_CIANO_EM = mat_pbr("Emissor_Ciano", (0.15, 0.88, 1.0, 1), rough=0.2, metal=0.1, emissao=(0.12, 0.85, 1.0), forca_em=4.2)
MAT_LARANJA_EM = mat_pbr("Emissor_Termico", (1.0, 0.42, 0.08, 1), rough=0.25, metal=0.1, emissao=(1.0, 0.38, 0.06), forca_em=3.8)
MAT_FAROL_EM = mat_pbr("Farol_Rover", (1.0, 0.97, 0.88, 1), rough=0.15, metal=0.05, emissao=(1.0, 0.96, 0.82), forca_em=5.0)
MAT_FOLHA = mat_pbr("Bio_Folhagem", (0.14, 0.56, 0.22, 1), rough=0.68, metal=0.0)
MAT_TRONCO = mat_pbr("Bio_Tronco", (0.32, 0.20, 0.11, 1), rough=0.85, metal=0.0)


def add_prim(pai, tipo, nome, loc, esc=(1, 1, 1), rot=(0, 0, 0), mat=MAT_BRANCO, **kw):
    if tipo == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    elif tipo == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=kw.get("verts", 24), radius=kw.get("r", 1.0), depth=kw.get("h", 1.0), location=loc, rotation=rot
        )
    elif tipo == "cone":
        bpy.ops.mesh.primitive_cone_add(
            vertices=kw.get("verts", 24),
            radius1=kw.get("r1", 1.0),
            radius2=kw.get("r2", 0.0),
            depth=kw.get("h", 1.0),
            location=loc,
            rotation=rot,
        )
    elif tipo == "torus":
        bpy.ops.mesh.primitive_torus_add(
            major_radius=kw.get("R", 1.0),
            minor_radius=kw.get("r", 0.15),
            major_segments=kw.get("segM", 32),
            minor_segments=kw.get("segm", 12),
            location=loc,
            rotation=rot,
        )
    elif tipo == "uv":
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=kw.get("seg", 28), ring_count=kw.get("rings", 16), radius=kw.get("r", 1.0), location=loc, rotation=rot
        )
    elif tipo == "ico":
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=kw.get("sub", 2), radius=kw.get("r", 1.0), location=loc, rotation=rot)
    ob = bpy.context.active_object
    ob.name = nome
    ob.scale = esc
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    ob.parent = pai
    return ob


def construir_rover_marte():
    """Rover Marciano 6x6 Pressurizado (frente em +Z do Three.js = -Y do Blender!)."""
    raiz = bpy.data.objects.new("RoverMarte6x6", None)
    cena.collection.objects.link(raiz)

    # Chassi rocker-bogie inferior + cabine pressurizada chanfrada
    add_prim(raiz, "cube", "Rover_Chassi", (0, 0, 0.72), (1.95, 4.35, 0.38), mat=MAT_TITANIO)
    cb = add_prim(raiz, "cube", "Rover_Cabine", (0, -0.25, 1.42), (2.10, 3.25, 1.12), mat=MAT_BRANCO)
    bv = cb.modifiers.new("bv", "BEVEL")
    bv.width = 0.22
    bv.segments = 3
    bpy.context.view_layer.objects.active = cb
    cb.select_set(True)
    bpy.ops.object.modifier_apply(modifier="bv")
    cb.select_set(False)

    # Cúpula frontal dourada estilo Mars Pressurized Rover da NASA (frente = -Y no Blender)
    add_prim(raiz, "uv", "Rover_Visor", (0, -1.62, 1.48), (0.94, 0.62, 0.48), mat=MAT_VIDRO_OURO, r=1.0)
    # Faixas cobre e rack superior com mastro Mastcam-Z e antena parabólica
    add_prim(raiz, "cube", "Rover_FaixaCobre", (0, -0.20, 1.12), (2.16, 3.05, 0.14), mat=MAT_COBRE)
    add_prim(raiz, "cube", "Rover_RackTopo", (0, 0.15, 2.04), (1.65, 2.15, 0.10), mat=MAT_TITANIO)
    add_prim(raiz, "cyl", "Rover_MastroCam", (0.58, -1.05, 2.42), (1, 1, 1), mat=MAT_TITANIO, r=0.06, h=0.72)
    add_prim(raiz, "cube", "Rover_CabecaMastcam", (0.58, -1.08, 2.82), (0.34, 0.22, 0.18), mat=MAT_BRANCO)
    add_prim(raiz, "cyl", "Rover_LenteCam", (0.58, -1.20, 2.82), (1, 1, 1), (math.pi / 2, 0, 0), mat=MAT_CIANO_EM, r=0.055, h=0.06)
    # Gerador nuclear RTG traseiro inclinado (+Y no Blender = traseira -Z no Three.js)
    add_prim(raiz, "cyl", "Rover_RTG", (0, 1.95, 1.38), (1, 1, 1), (math.radians(32), 0, 0), mat=MAT_TITANIO, r=0.32, h=1.25)
    add_prim(raiz, "cyl", "Rover_RTG_Nucleo", (0, 2.02, 1.42), (1, 1, 1), (math.radians(32), 0, 0), mat=MAT_CIANO_EM, r=0.34, h=0.22)
    # Barra dupla de faróis de LED na frente
    add_prim(raiz, "cube", "Rover_FarolE", (-0.68, -2.05, 0.96), (0.38, 0.10, 0.14), mat=MAT_FAROL_EM)
    add_prim(raiz, "cube", "Rover_FarolD", (0.68, -2.05, 0.96), (0.38, 0.10, 0.14), mat=MAT_FAROL_EM)

    # Braços da suspensão Rocker-Bogie
    for sx in (-1.04, 1.04):
        add_prim(raiz, "cube", f"Bogie_{sx:.1f}", (sx, 0.0, 0.62), (0.12, 3.35, 0.14), mat=MAT_COBRE)

    # 6 Rodas grandes de titânio (r = 0.52 m, apoiadas exatamente em z = 0!)
    ys_rodas = [-1.52, 0.0, 1.52]
    idx_w = 0
    for wy in ys_rodas:
        for sx in (-1.18, 1.18):
            w_pivo = bpy.data.objects.new(f"RodaRover{idx_w}", None)
            cena.collection.objects.link(w_pivo)
            w_pivo.location = (sx, wy, 0.52)
            w_pivo.parent = raiz
            add_prim(w_pivo, "cyl", f"Pneu_{idx_w}", (0, 0, 0), (1, 1, 1), (0, math.pi / 2, 0), mat=MAT_ESCURO, r=0.52, h=0.42, verts=24)
            add_prim(w_pivo, "cyl", f"Cubo_{idx_w}", (0, 0, 0), (1, 1, 1), (0, math.pi / 2, 0), mat=MAT_COBRE, r=0.26, h=0.45, verts=16)
            idx_w += 1
    return raiz


def construir_biodomo():
    """Núcleo Central de Terraformação & Biodomo Geodésico de Oxigênio (raio ~13 m)."""
    raiz = bpy.data.objects.new("NucleoBiodomo", None)
    cena.collection.objects.link(raiz)

    # Base octogonal reforçada ancorada até z = -1.2 m (nunca flutua!)
    add_prim(raiz, "cyl", "Bio_Fundacao", (0, 0, -0.25), (1, 1, 1), mat=MAT_TITANIO, r=13.2, h=1.3, verts=16)
    add_prim(raiz, "cyl", "Bio_Conves", (0, 0, 0.48), (1, 1, 1), mat=MAT_BRANCO, r=12.4, h=0.25, verts=32)
    add_prim(raiz, "torus", "Bio_AnelCobre", (0, 0, 0.62), (1, 1, 1), mat=MAT_COBRE, R=12.2, r=0.32, segM=36)

    # Cúpula geodésica translúcida + arcos estruturais brancos
    domo_v = add_prim(raiz, "ico", "Bio_DomoVidro", (0, 0, 0.55), (11.8, 11.8, 8.6), mat=MAT_VIDRO_DOMO, sub=3, r=1.0)
    # Corta metade inferior da cúpula
    bm = bmesh.new()
    bm.from_mesh(domo_v.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
    bm.to_mesh(domo_v.data)
    bm.free()

    # Arcos estruturais externos + coroa emissiva de oxigênio
    for k in range(4):
        ang = k * math.pi / 4.0
        arco = add_prim(raiz, "torus", f"Bio_Arco{k}", (0, 0, 0.55), (1.0, 1.0, 0.73), (math.pi / 2, 0, ang), mat=MAT_BRANCO, R=11.85, r=0.16, segM=32)
        bm = bmesh.new()
        bm.from_mesh(arco.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
        bm.to_mesh(arco.data)
        bm.free()

    add_prim(raiz, "torus", "Bio_CoroaTopo", (0, 0, 9.05), (1, 1, 1), mat=MAT_CIANO_EM, R=2.2, r=0.22)
    # Airlock frontal (-Y no Blender = +Z no Three.js)
    add_prim(raiz, "cube", "Bio_Airlock", (0, -12.6, 1.65), (3.4, 3.6, 2.5), mat=MAT_BRANCO)
    add_prim(raiz, "cube", "Bio_PortaLuz", (0, -14.42, 1.55), (1.8, 0.12, 2.0), mat=MAT_CIANO_EM)

    # Interior vivo (coluna biorreatora + canteiro verde e árvores pioneiras!)
    add_prim(raiz, "cyl", "Bio_ColunaO2", (0, 0, 4.6), (1, 1, 1), mat=MAT_CIANO_EM, r=0.75, h=8.0, verts=20)
    add_prim(raiz, "cyl", "Bio_GramaInterna", (0, 0, 0.64), (1, 1, 1), mat=MAT_FOLHA, r=9.8, h=0.14, verts=28)
    for k in range(6):
        ak = k * math.pi / 3.0
        tx, ty = math.cos(ak) * 5.6, math.sin(ak) * 5.6
        add_prim(raiz, "cyl", f"Bio_Tronco{k}", (tx, ty, 1.8), (1, 1, 1), mat=MAT_TRONCO, r=0.22, h=2.2, verts=10)
        add_prim(raiz, "ico", f"Bio_Copa{k}", (tx, ty, 3.4), (1.6, 1.6, 1.9), mat=MAT_FOLHA, sub=2, r=1.0)
    return raiz


def construir_usina_geotermica():
    """Usina Geotérmica de Pressurização Atmosférica (chaminés gêmeas de 22 m + trocadores térmicos)."""
    raiz = bpy.data.objects.new("UsinaGeotermica", None)
    cena.collection.objects.link(raiz)
    add_prim(raiz, "cyl", "Geo_Base", (0, 0, -0.2), (1, 1, 1), mat=MAT_TITANIO, r=10.5, h=1.6, verts=12)
    add_prim(raiz, "cube", "Geo_Reator", (0, 0, 3.2), (7.6, 7.6, 5.2), mat=MAT_ESCURO)
    add_prim(raiz, "torus", "Geo_AnelMagma", (0, 0, 3.2), (1, 1, 1), mat=MAT_LARANJA_EM, R=5.1, r=0.38, segM=28)
    for sx in (-3.2, 3.2):
        add_prim(raiz, "cone", f"Geo_Torre_{sx:.0f}", (sx, 0, 11.5), (1, 1, 1), mat=MAT_BRANCO, r1=2.4, r2=1.35, h=21.5, verts=24)
        add_prim(raiz, "torus", f"Geo_Bocal_{sx:.0f}", (sx, 0, 22.1), (1, 1, 1), mat=MAT_LARANJA_EM, R=1.42, r=0.24, segM=24)
    for k in range(4):
        ak = k * math.pi / 2.0 + math.pi / 4.0
        add_prim(raiz, "cyl", f"Geo_Tanque{k}", (math.cos(ak) * 7.2, math.sin(ak) * 7.2, 2.8), (1, 1, 1), mat=MAT_COBRE, r=1.55, h=4.6, verts=18)
    return raiz


def construir_extrator_aquifero():
    """Extrator Criotérmico Aquífero para derreter o permafrost da Cratera Korolev."""
    raiz = bpy.data.objects.new("ExtratorAquifero", None)
    cena.collection.objects.link(raiz)
    add_prim(raiz, "cyl", "Aq_Base", (0, 0, -0.2), (1, 1, 1), mat=MAT_TITANIO, r=8.2, h=1.5, verts=16)
    add_prim(raiz, "cyl", "Aq_BrocaCentral", (0, 0, 5.8), (1, 1, 1), mat=MAT_COBRE, r=1.15, h=12.5, verts=20)
    add_prim(raiz, "torus", "Aq_NucleoHidro", (0, 0, 5.5), (1, 1, 1), mat=MAT_CIANO_EM, R=2.8, r=0.35, segM=28)
    add_prim(raiz, "torus", "Aq_CoroaTopo", (0, 0, 11.8), (1, 1, 1), mat=MAT_CIANO_EM, R=1.6, r=0.25, segM=24)
    for k in range(3):
        ak = k * 2.0 * math.pi / 3.0
        add_prim(raiz, "uv", f"Aq_TanqueAgua{k}", (math.cos(ak) * 4.8, math.sin(ak) * 4.8, 2.6), (1.8, 1.8, 2.1), mat=MAT_BRANCO, r=1.0)
    return raiz


def construir_torre_magnetosfera():
    """Torre Planetária de Escudo Magnético (27 m de altura no Planalto Kimberley)."""
    raiz = bpy.data.objects.new("TorreMagnetosfera", None)
    cena.collection.objects.link(raiz)
    add_prim(raiz, "cyl", "Mag_Base", (0, 0, -0.2), (1, 1, 1), mat=MAT_TITANIO, r=8.8, h=1.5, verts=12)
    add_prim(raiz, "cone", "Mag_Pilar", (0, 0, 12.5), (1, 1, 1), mat=MAT_BRANCO, r1=2.8, r2=0.65, h=24.0, verts=20)
    for idx_a, (alt_a, raio_a) in enumerate([(8.5, 4.2), (15.0, 3.3), (21.5, 2.4)]):
        add_prim(raiz, "torus", f"Mag_Bobina{idx_a}", (0, 0, alt_a), (1, 1, 1), mat=MAT_COBRE, R=raio_a, r=0.26, segM=32)
        add_prim(raiz, "torus", f"Mag_Plasma{idx_a}", (0, 0, alt_a), (1, 1, 1), mat=MAT_CIANO_EM, R=raio_a * 0.86, r=0.14, segM=28)
    add_prim(raiz, "uv", "Mag_EsferaTopo", (0, 0, 26.2), (1, 1, 1), mat=MAT_CIANO_EM, r=1.55)
    return raiz


ROVER = construir_rover_marte()
BIODOMO = construir_biodomo()
USINA = construir_usina_geotermica()
EXTRATOR = construir_extrator_aquifero()
TORRE_MAG = construir_torre_magnetosfera()

ESTRUTURAS_RAIZES = [ROVER, BIODOMO, USINA, EXTRATOR, TORRE_MAG]
for idx_e, e_ob in enumerate(ESTRUTURAS_RAIZES):
    e_ob.location = (idx_e * 35.0 - 70.0, 0, -450.0)


# ==============================================================================
# 5. EXPORTAÇÃO GLB (marte_terreno.glb, marte_rochas.glb, marte_estruturas.glb)
# ==============================================================================
def selecionar_com_filhos(objs):
    bpy.ops.object.select_all(action="DESELECT")
    pilha = list(objs)
    while pilha:
        o = pilha.pop()
        o.select_set(True)
        pilha.extend(o.children)


def exportar_glb(objs, arq, jpg_qual=88):
    selecionar_com_filhos(objs)
    caminho = os.path.join(SAIDA_GLB, arq)
    bpy.ops.export_scene.gltf(
        filepath=caminho,
        use_selection=True,
        export_format="GLB",
        export_image_format="JPEG",
        export_jpeg_quality=jpg_qual,
        export_apply=True,
        export_yup=True,
        export_texcoords=True,
        export_normals=True,
    )
    print(f"GLB {arq}: {os.path.getsize(caminho) / 1e6:.2f} MB")


# 1) Rochas na origem (0,0,0) para InstancedMesh
loc_r = [r.location.copy() for r in ROCHAS]
for r in ROCHAS:
    r.location = (0, 0, 0)
exportar_glb(ROCHAS, "marte_rochas.glb", jpg_qual=88)
for r, l_ in zip(ROCHAS, loc_r):
    r.location = l_

# 2) Estruturas + Rover na origem (0,0,0) cada um (o Three.js posiciona por nome do nó raiz!)
loc_e = [e.location.copy() for e in ESTRUTURAS_RAIZES]
for e in ESTRUTURAS_RAIZES:
    e.location = (0, 0, 0)
exportar_glb(ESTRUTURAS_RAIZES, "marte_estruturas.glb", jpg_qual=88)
for e, l_ in zip(ESTRUTURAS_RAIZES, loc_e):
    e.location = l_

# 3) Terreno 1400m + Horizonte 14km + Arco Natural
exportar_glb([ter, hor, ARCO], "marte_terreno.glb", jpg_qual=88)


# ==============================================================================
# 6. PRÉVIAS EM CYCLES (Atmosfera Marciana Real + Montanhas + Biodomo + Rover)
# ==============================================================================
if SAIDA_R:
    os.makedirs(SAIDA_R, exist_ok=True)
    # Posiciona Biodomo, Rover e Rochas na superfície p/ a foto cinematográfica em Cycles!
    BIODOMO.location = (38.0, 22.0, float(altura(38.0, -22.0)))
    ROVER.location = (-14.0, -12.0, float(altura(-14.0, 12.0)))
    ROVER.rotation_euler = (0, 0, math.radians(-35))

    col_r = bpy.data.collections.new("RochasCena")
    cena.collection.children.link(col_r)
    for x, z, s, rot, var in META["rochas"][:1400]:
        o = bpy.data.objects.new("rm", ROCHAS[var].data)
        col_r.objects.link(o)
        o.location = (x, -z, float(altura(x, z)) - 0.12 * s)
        o.scale = (s, s, s)
        o.rotation_euler = (0, 0, rot)

    w = bpy.data.worlds.new("CeuMarteNASA")
    cena.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.58, 0.36, 0.21, 1.0)   # céu butterscotch real da Curiosity/Perseverance
    bg.inputs["Strength"].default_value = 0.85

    sol = bpy.data.objects.new("SolMarte", bpy.data.lights.new("SolMarte", "SUN"))
    cena.collection.objects.link(sol)
    sol.data.energy = 4.2
    sol.data.angle = math.radians(0.35)   # Sol visto de Marte (~0,35° no céu!)
    sol.data.color = (1.0, 0.88, 0.74)
    sol.rotation_euler = (math.radians(90 - 22), 0, math.radians(-58))

    cena.render.engine = "CYCLES"
    cena.cycles.device = "CPU"
    cena.cycles.samples = AMOSTRAS
    cena.cycles.use_denoising = False
    cena.render.resolution_x, cena.render.resolution_y = 1280, 720
    cena.view_settings.view_transform = "AgX"
    cena.view_settings.exposure = 0.25

    cam = bpy.data.objects.new("CamMarte", bpy.data.cameras.new("CamMarte"))
    cena.collection.objects.link(cam)
    cena.camera = cam

    T = lambda x, y, z: (x, -z, y)

    def olhar(p, a, lente=26):
        cam.location = Vector(p)
        cam.rotation_euler = (Vector(a) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lente
        cam.data.clip_end = 22000

    vistas = {
        "chao": (T(-32, float(altura(-32, 34)) + 2.6, 34), T(22, 12, -160), 24),
        "canion": (T(18, 92, -520), T(0, 26, -120), 26),
    }
    for nome_v, (p_v, a_v, ln_v) in vistas.items():
        olhar(p_v, a_v, ln_v)
        cena.render.filepath = os.path.join(SAIDA_R, f"marte_{nome_v}.png")
        bpy.ops.render.render(write_still=True)
        print("Render Cycles concluído:", nome_v)
