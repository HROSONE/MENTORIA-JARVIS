# cena de prova do RAIO: sala com janela, bola de vidro, metal, pano que balança, textura calculada e lâmpada. 24 quadros
import bpy, math
D = bpy.data; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.frame_start, s.frame_end = 1, 24; s.render.fps = 24; s.render.resolution_x, s.render.resolution_y = 1280, 720; s.world = D.worlds.new('w'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.55, .75, 1, 1); s.world.node_tree.nodes['Background'].inputs[1].default_value = .8
def mat(n, cor, asp=.5, metal=0, **k):
    m = D.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = asp; b.inputs['Metallic'].default_value = metal; [b.inputs[a.replace('_', ' ')].__setattr__('default_value', v) for a, v in k.items()]; return m
def poe(o, m, suave=False): o.data.materials.append(m); [setattr(p, 'use_smooth', suave) for p in o.data.polygons]; return o
A = bpy.ops.mesh; ob = lambda: bpy.context.object; par = mat('parede', (.45, .68, .82), .9); chao = mat('chao', (.5, .5, .5), .35); nt = chao.node_tree; x = nt.nodes.new('ShaderNodeTexChecker'); x.inputs['Scale'].default_value = 8; x.inputs['Color1'].default_value = (.75, .75, .72, 1); x.inputs['Color2'].default_value = (.12, .22, .34, 1); nt.links.new(x.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
A.primitive_plane_add(size=6); poe(ob(), chao)
for p, r in (((0, 3, 1.5), (math.pi / 2, 0, 0)), ((-3, 0, 1.5), (0, math.pi / 2, 0))): A.primitive_plane_add(size=6, location=p, rotation=r); poe(ob(), par)
A.primitive_uv_sphere_add(segments=48, ring_count=24, radius=.5, location=(-.9, .3, .5)); poe(ob(), mat('vidro', (1, 1, 1), 0, Transmission_Weight=1, IOR=1.45), True)
A.primitive_uv_sphere_add(segments=48, ring_count=24, radius=.45, location=(.2, 1.1, .45)); poe(ob(), mat('ouro', (1, .62, .2), .18, 1), True)
A.primitive_cube_add(size=.7, location=(1.25, .4, .35), rotation=(0, 0, .5)); c = poe(ob(), mat('vermelho', (.75, .05, .04), .3, Coat_Weight=.6)); m = c.modifiers.new('b', 'BEVEL'); m.width, m.segments = .04, 3; c.keyframe_insert('rotation_euler', frame=1); c.rotation_euler.z += 1.2; c.keyframe_insert('rotation_euler', frame=24)
A.primitive_grid_add(x_subdivisions=40, y_subdivisions=40, size=1.5, location=(1.7, 2.3, 1.5), rotation=(math.pi / 2, 0, 0)); w = poe(ob(), mat('pano', (.95, .8, .2), .9), True).modifiers.new('o', 'WAVE'); w.height, w.width, w.speed, w.time_offset = .12, .6, .06, -60
A.primitive_uv_sphere_add(radius=.12, location=(-1.9, 1.9, 1.7)); poe(ob(), mat('lampada', (1, 1, 1), Emission_Color=(1, .6, .25, 1), Emission_Strength=12), True)
def luz(t, p, e, cor, tam, alvo=(0, .6, .5)): l = D.lights.new(t, t); l.energy, l.color = e, cor; (setattr(l, 'size', tam) if t == 'AREA' else setattr(l, 'shadow_soft_size', tam) if t != 'SUN' else None); o = D.objects.new(t, l); s.collection.objects.link(o); o.location = p; from_ = o.location.copy(); o.rotation_euler = (from_ - __import__('mathutils').Vector(alvo)).to_track_quat('Z', 'Y').to_euler(); return o
luz('SUN', (4, -3, 5), 3, (1, .92, .8), 0); luz('AREA', (-1, -2.5, 3), 60, (.8, .9, 1), 1.5); luz('POINT', (-1.9, 1.9, 1.7), 25, (1, .6, .25), .12)
c = D.cameras.new('c'); c.lens = 32; o = D.objects.new('c', c); s.collection.objects.link(o); s.camera = o
for q, p in ((1, (2.9, -4.2, 1.7)), (24, (2.3, -4.4, 1.9))): o.location = p; o.rotation_euler = (o.location - __import__('mathutils').Vector((0, .6, .75))).to_track_quat('Z', 'Y').to_euler(); o.keyframe_insert('location', frame=q); o.keyframe_insert('rotation_euler', frame=q)
c.dof.use_dof, c.dof.focus_distance, c.dof.aperture_fstop = True, 5.2, 2.8
