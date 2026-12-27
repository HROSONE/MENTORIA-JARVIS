"""Tripulante leve (cerca de 3 mil triângulos) para as cenas com dezenas de pessoas pequenas: mesmo esqueleto do marujo. blender -b --python mini.py -- mini.glb"""
import bpy, sys, os
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../biblioteca3d/personagens/realistas/marujo.glb')); C = bpy.context
for o in list(bpy.data.objects):
    k = o.name.split('.')[0]
    if o.type == 'MESH' and k not in ('corpo', 'roupa', 'cabelo', 'sapatos'): bpy.data.objects.remove(o); continue
    if o.type == 'MESH':
        C.view_layer.objects.active = o; o.select_set(True)
        if o.data.shape_keys: o.shape_key_clear()
        w = o.modifiers.new('w', 'WELD'); w.merge_threshold = .0004; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = {'corpo': .085, 'roupa': .085, 'cabelo': .10, 'sapatos': .08}[k]
        for m in (w, d): o.modifiers.move(o.modifiers.find(m.name), 0) if m is d else None
        o.modifiers.move(o.modifiers.find('w'), 0); [bpy.ops.object.modifier_apply(modifier=n) for n in ('w', 'd')]; print('MINI', k, len(o.data.polygons)); o.select_set(False)
bpy.ops.export_scene.gltf(filepath=sys.argv[sys.argv.index('--') + 1], export_animations=False, export_morph=False, export_image_format='NONE')
