# blender -b -P reduzir.py -- entrada.glb saida.glb razao [--sem nome]  : junta as malhas, solda e reduz os triângulos mantendo UV e textura
import bpy,sys
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0])
sem=a[a.index('--sem')+1].split(',') if '--sem' in a else []
M=[o for o in bpy.data.objects if o.type=='MESH' and not any(o.name.startswith(s) or o.data.name.startswith(s) for s in sem)]
for o in bpy.data.objects: o.select_set(o in M)
bpy.context.view_layer.objects.active=M[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=max(o.dimensions)*1e-6); bpy.ops.object.mode_set(mode='OBJECT')
d=o.modifiers.new('d','DECIMATE'); d.ratio=float(a[2]); bpy.ops.object.modifier_apply(modifier='d')
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x)
bpy.ops.object.shade_smooth(); print('FIM',len(o.data.vertices),len(o.data.polygons),[round(v,3) for v in o.dimensions],[tuple(round(c,3) for c in v) for v in (o.bound_box[0],o.bound_box[6])])
bpy.ops.export_scene.gltf(filepath=a[1],export_format='GLB',export_image_format='JPEG',export_jpeg_quality=92)
