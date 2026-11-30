"""Monta o planeta Marte (esfera de raio 1, textura equirretangular da Viking + normal map do MOLA) e exporta marte.glb.
Uso: blender -b -P criar_planeta_marte.py -- [--previa arquivo.png]"""
import bpy, os, sys, math
AQUI = os.path.dirname(os.path.abspath(__file__))
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PREVIA = arg[arg.index('--previa') + 1] if '--previa' in arg else None
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=1.0)
m = bpy.context.active_object; m.name = 'PlanetaMarte'
for p in m.data.polygons: p.use_smooth = True
mat = bpy.data.materials.new('Mat_Marte'); mat.use_nodes = True; nt = mat.node_tree; b = nt.nodes['Principled BSDF']
b.inputs['Roughness'].default_value = 0.9
ta = nt.nodes.new('ShaderNodeTexImage'); ta.image = bpy.data.images.load(os.path.join(AQUI, 'gerado', 'marte_cor.jpg'))
tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = bpy.data.images.load(os.path.join(AQUI, 'gerado', 'marte_normal.png')); tn.image.colorspace_settings.name = 'Non-Color'
nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 1.0
nt.links.new(ta.outputs['Color'], b.inputs['Base Color']); nt.links.new(tn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
m.data.materials.append(mat)
out = os.path.join(AQUI, 'marte.glb')
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_image_format='JPEG', export_jpeg_quality=88)
print('GLB', out, round(os.path.getsize(out) / 1e6, 2), 'MB')
if PREVIA:
    c = bpy.context.scene
    w = bpy.data.worlds.new('w'); c.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0, 0, 0, 1)
    s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); c.collection.objects.link(s); s.data.energy = 4; s.rotation_euler = (math.radians(70), 0, math.radians(-60))
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.collection.objects.link(cam); c.camera = cam; cam.location = (0, -3.4, 0.4); cam.rotation_euler = (math.radians(84), 0, 0)
    c.render.engine = 'CYCLES'; c.cycles.samples = 16; c.render.resolution_x, c.render.resolution_y = 1000, 1000; c.render.filepath = PREVIA
    bpy.ops.render.render(write_still=True)
