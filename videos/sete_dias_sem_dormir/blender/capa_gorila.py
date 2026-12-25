"""O gorila da miniatura com pelo de verdade, só com luz vermelha por trás (Cycles, uma imagem com fundo transparente, mesma câmera da cena 'capa').
blender -b --python blender/capa_gorila.py -- saida.png amostras escala%"""
import sys, os, math; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + '/../../biblioteca3d/personagens/realistas']
import bpy, numpy as np
import estudio as E, cenarios as K
from cenas_dia7 import gorila2
from mathutils import Vector
sai, am, esc = sys.argv[sys.argv.index('--') + 1:]; D = bpy.data; s = K.novo(.0); s = bpy.context.scene
C = Vector((2.96, 1.63, 1.065)); a = math.radians(112.5); G = C + Vector((math.cos(a), math.sin(a), 0)) * 3.5; ALT = 1.5; piv, M = gorila2(ALT, (G.x, G.y, 0), 14); bpy.context.view_layer.update()
pele = D.materials.new('pele'); pele.use_nodes = True; b = pele.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.012, .010, .010, 1); b.inputs['Roughness'].default_value = .55
pelo = D.materials.new('pelo'); pelo.use_nodes = True; n = pelo.node_tree; h = n.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'MELANIN'; h.inputs['Melanin'].default_value = .93; h.inputs['Roughness'].default_value = .30; h.inputs['Radial Roughness'].default_value = .45; n.links.new(h.outputs[0], n.nodes['Material Output'].inputs['Surface'])
tot = sum(len(o.data.polygons) for o in M)
for o in M:
    o.data.materials.clear(); o.data.materials.append(pele); o.data.materials.append(pelo); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); P = np.array([v.co for v in o.data.vertices]) / ALT; N = np.array([v.normal for v in o.data.vertices])
    cara = (P[:, 2] > .73) & (P[:, 2] < .915) & (N[:, 1] < -.25) & (np.abs(P[:, 0]) < .105)                    # focinho e em volta dos olhos: pele nua
    peito = (P[:, 2] > .40) & (P[:, 2] < .66) & (N[:, 1] < -.6) & (np.abs(P[:, 0]) < .12); w = np.where(cara, 0, np.where(peito, .25, 1)).astype(float)
    comp = np.clip(.55 + (.84 - P[:, 2]) * 1.6, .42, 1.0) * np.where(cara, 0, 1)                                 # curto na cabeça, comprido nos ombros e braços
    for nome, v in (('dens', w), ('comp', comp)):
        g = o.vertex_groups.new(name=nome)
        for i, x in enumerate(v): g.add([i], float(x), 'REPLACE')
    m = o.modifiers.new('pelo', 'PARTICLE_SYSTEM'); ps = o.particle_systems[0]; t = ps.settings; t.type = 'HAIR'; t.count = max(50, int(26000 * len(o.data.polygons) / tot)); t.hair_length = .062; t.hair_step = 4; t.render_step = 4; t.use_advanced_hair = True; t.normal_factor = .020; t.object_align_factor = (0, .004, -.022); t.factor_random = .007
    t.child_type = 'INTERPOLATED'; t.child_percent = 2; t.rendered_child_count = 14; t.child_length = 1; t.clump_factor = .35; t.roughness_1 = .012; t.roughness_endpoint = .016; t.roughness_2 = .012; t.root_radius = .55; t.tip_radius = .05; t.radius_scale = .0011; t.material = 2; ps.vertex_group_density = 'dens'; ps.vertex_group_length = 'comp'
F = (C - G).normalized(); F.z = 0; R = Vector((-F.y, F.x, 0)); cab = Vector((G.x, G.y, 1.22)); V = (1, .016, .006)
def area(n, p, alvo, w, tam, cor=V): K.luz(n, 'area', p, w, cor, alvo, tam)
k = float(os.environ.get('FORCA', 1)); area('tras_e', cab - R * .95 - F * 1.75 + Vector((0, 0, .55)), cab, 62 * k, .35); area('tras_d', cab + R * .95 - F * 1.75 + Vector((0, 0, .55)), cab, 62 * k, .35); area('cima', cab - F * 1.1 + Vector((0, 0, 1.25)), cab, 26 * k, .35)
area('frente', C + Vector((0, 0, .6)), cab, .35, .6, (.55, .65, 1))
if os.environ.get('ROSTO'):                                                                                             # segunda imagem: só uma luz fraca e baixa no focinho, somada depois na capa (capa.py)
    [D.objects.remove(o, do_unlink=True) for o in list(D.objects) if o.type == 'LIGHT']; area('rosto', cab + F * .8 + R * .35 + Vector((0, 0, -.25)), cab + Vector((0, 0, -.03)), 5, .3, (1, .10, .05))
for o in D.objects:
    if o.type == 'LIGHT': o.visible_camera = False
g = math.radians(119.4); E.cam(0, C, C + Vector((math.cos(g), math.sin(g), -.002)) * 2, 68, 3.4, 16); s.camera = D.objects['cam']; s.frame_set(0)
s.world = s.world or D.worlds.new('w'); s.world.use_nodes = True; [setattr(x.inputs[1], 'default_value', 0) for x in s.world.node_tree.nodes if x.type == 'BACKGROUND']
r = s.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1920, 1080; r.resolution_percentage = int(esc); r.film_transparent = True; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 938 / 1920, 1660 / 1920, 0, 1
c = s.cycles; c.device = 'CPU'; c.samples = int(am); c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; s.cycles_curves.shape = 'RIBBONS'; s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = 0; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = sai; bpy.ops.render.render(write_still=True); print('FEITO')
