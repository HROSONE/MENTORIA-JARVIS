# PISTOLA DE PORTAIS (ficção científica, ~38 cm), feita por script no Blender para a história do lado escuro da Lua no jogo Hryz City.
# Corpo branco-gelo arredondado com placas cinza, câmara de vidro com núcleo de energia que brilha, três garras na boca em volta de
# um anel emissor, bobinas de cobre, aletas, cabo emborrachado com gatilho e uma tela lateral.
# Peças separadas para o jogo animar/acender: Nucleo (energia que pulsa), Anel (emissor que brilha no disparo), Garras (abrem no tiro),
# Gatilho. Marcadores: Boca (saída do disparo) e Apoio (onde a mão esquerda segura).
# Eixos no Blender: cano para -Y, z para cima; origem = topo do cabo (mão direita). No glTF/Three.js: cano para +Z, y para cima.
# uso: blender -b -P criar_pistola_portal.py -- [--glb pasta] [--render pasta]
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, Euler
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda n, d=None: argv[argv.index('--' + n) + 1] if '--' + n in argv else d
bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(nome, cor, rough=0.5, metal=0.0, emis=None, alpha=None):
    m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emis: b.inputs['Emission Color'].default_value = (*emis[:3], 1); b.inputs['Emission Strength'].default_value = emis[3]
    if alpha is not None:
        b.inputs['Alpha'].default_value = alpha; m.blend_method = 'BLEND'
        if hasattr(m, 'surface_render_method'): m.surface_render_method = 'BLENDED'
    return m
M = {'casco': mat('casco_branco', (0.80, 0.82, 0.84), 0.35), 'placa': mat('placa_cinza', (0.16, 0.17, 0.19), 0.45, 0.3),
     'metal': mat('metal_escuro', (0.05, 0.05, 0.06), 0.3, 0.9), 'cobre': mat('cobre', (0.75, 0.38, 0.18), 0.28, 1.0),
     'borracha': mat('borracha', (0.025, 0.025, 0.028), 0.8), 'vidro': mat('vidro', (0.6, 0.9, 1.0), 0.05, 0.0, alpha=0.30),
     'energia': mat('energia', (0.2, 0.9, 1.0), 0.2, 0.0, emis=(0.25, 0.85, 1.0, 6.0)),
     'tela': mat('tela', (0.02, 0.10, 0.12), 0.2, 0.0, emis=(0.15, 0.75, 0.95, 2.0))}

def malha(nome, m, pai=None):
    o = bpy.context.object; o.name = nome; o.data.materials.append(m)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    if pai: o.parent = pai
    return o
def cil(nome, r, y0, y1, x, z, m, n=32, r2=None, pai=None):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=abs(y1 - y0), location=(x, (y0 + y1) / 2, z), rotation=(math.pi / 2, 0, 0))
    return malha(nome, m, pai)
def toro(nome, R, r, y, z, m, pai=None, x=0.0):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=10, location=(x, y, z), rotation=(math.pi / 2, 0, 0))
    return malha(nome, m, pai)
def caixa(nome, c, s, m, bevel=0.004, pai=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=[math.radians(a) for a in rot]); o = bpy.context.object; o.scale = s
    bpy.ops.object.transform_apply(location=False, scale=True, rotation=False)
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3; bpy.ops.object.modifier_apply(modifier='b')
    return malha(nome, m, pai)
def esfera(nome, c, s, m, pai=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=c); o = bpy.context.object; o.scale = s
    bpy.ops.object.transform_apply(location=False, scale=True); return malha(nome, m, pai)
def vazio(nome, loc, pai=None):
    e = bpy.data.objects.new(nome, None); bpy.context.scene.collection.objects.link(e); e.location = loc; e.empty_display_size = 0.02
    if pai: e.parent = pai
    return e
def juntar(objs, nome):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); objs[0].name = nome; return objs[0]

raiz = vazio('PistolaPortal', (0, 0, 0))
zc = 0.065                                                    # altura do eixo do cano acima da mão
# corpo: casco traseiro arredondado + cano grosso + câmara de vidro no meio
casco = [esfera('c1', (0, 0.07, zc), (0.055, 0.10, 0.058), M['casco']),
         cil('c2', 0.050, -0.02, -0.17, 0, zc, M['casco'], r2=0.044),
         cil('c3', 0.040, -0.17, -0.24, 0, zc, M['casco'], r2=0.046),
         caixa('c4', (0, 0.0, zc + 0.045), (0.05, 0.16, 0.03), M['casco'], 0.012)]
placas = [caixa('p1', (0.050, 0.05, zc), (0.012, 0.12, 0.05), M['placa'], 0.004), caixa('p2', (-0.050, 0.05, zc), (0.012, 0.12, 0.05), M['placa'], 0.004),
          caixa('p3', (0, 0.13, zc + 0.02), (0.04, 0.05, 0.05), M['placa'], 0.008),
          caixa('aleta1', (0.0, 0.07, zc + 0.075), (0.008, 0.09, 0.03), M['placa'], 0.003, rot=(12, 0, 0))]
for k, y in enumerate((-0.035, -0.11)):
    placas.append(toro(f'aro{k}', 0.052, 0.008, y, zc, M['metal']))
bobinas = [toro(f'bob{k}', 0.047, 0.005, -0.18 - 0.012 * k, zc, M['cobre']) for k in range(4)]
vidro = cil('vidro', 0.036, -0.05, -0.10, 0, zc + 0.0, M['vidro'], r2=0.036)
nucleo = esfera('Nucleo', (0, -0.075, zc), (0.022, 0.034, 0.022), M['energia'], raiz)
# boca: anel emissor e três garras curvas em volta
anel = toro('Anel', 0.034, 0.007, -0.248, zc, M['energia'], raiz)
garras = []
for k in range(3):
    a = math.radians(90 + 120 * k); dx, dz = math.cos(a), math.sin(a)
    g = caixa(f'g{k}', (dx * 0.046, -0.265, zc + dz * 0.046), (0.014, 0.06, 0.010), M['metal'], 0.003)
    g.rotation_euler = (0, -(a - math.pi / 2), 0)
    garras.append(g)
G = juntar(garras, 'Garras'); G.parent = raiz
# cabo com borracha, guarda-mato, gatilho e tela lateral
cabo = caixa('cabo', (0, 0.025, -0.045), (0.034, 0.045, 0.11), M['borracha'], 0.012, rot=(-14, 0, 0))
guarda = toro('guarda', 0.028, 0.005, -0.035, 0.012, M['placa'])
guarda.rotation_euler = (0, math.pi / 2, 0)
gat = caixa('Gatilho', (0, -0.030, 0.012), (0.008, 0.012, 0.028), M['metal'], 0.002, raiz, rot=(14, 0, 0))
tela = caixa('tela', (0.056, 0.03, zc + 0.01), (0.003, 0.05, 0.026), M['tela'], 0.0)
apoio = caixa('apoio', (0, -0.135, zc - 0.055), (0.03, 0.06, 0.03), M['borracha'], 0.008)
corpo = juntar(casco + placas + bobinas + [vidro, cabo, guarda, tela, apoio], 'Corpo'); corpo.parent = raiz
vazio('Boca', (0, -0.29, zc), raiz); vazio('Apoio', (0, -0.135, zc - 0.07), raiz)

if arg('glb'):
    bpy.ops.object.select_all(action='DESELECT')
    def sel(o):
        o.select_set(True); [sel(c) for c in o.children]
    sel(raiz)
    bpy.ops.export_scene.gltf(filepath=os.path.join(arg('glb'), 'pistola_portal.glb'), export_format='GLB', use_selection=True, export_apply=True)
if arg('render'):
    bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, -0.12)); ch = bpy.context.object; ch.data.materials.append(mat('fundo', (0.08, 0.085, 0.10), 0.7))
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.05, 0.06, 0.08, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.5
    bpy.ops.object.light_add(type='AREA', location=(0.4, 0.5, 0.7)); l = bpy.context.object; l.data.energy = 40; l.data.size = 0.8; l.rotation_euler = (math.radians(-35), math.radians(25), 0)
    bpy.ops.object.light_add(type='AREA', location=(-0.5, -0.3, 0.3)); l2 = bpy.context.object; l2.data.energy = 15; l2.data.size = 0.6; l2.data.color = (0.6, 0.8, 1.0)
    l2.rotation_euler = (Vector((0, -0.1, 0.05)) - l2.location).to_track_quat('-Z', 'Y').to_euler()
    cd = bpy.data.cameras.new('c'); cd.lens = 55; c = bpy.data.objects.new('c', cd); bpy.context.scene.collection.objects.link(c)
    c.location = (0.62, -0.42, 0.30); alvo = Vector((0, -0.09, 0.03)); c.rotation_euler = (alvo - c.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.camera = c
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 32; sc.render.resolution_x, sc.render.resolution_y = 1200, 750
    sc.eevee.use_raytracing = False
    sc.render.filepath = os.path.join(arg('render'), 'pistola_portal.png'); sc.view_settings.view_transform = 'AgX'; bpy.ops.render.render(write_still=True)
print('pronto')
