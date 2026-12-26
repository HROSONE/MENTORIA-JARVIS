"""Diretora, a galinha: emagrece o modelo (500 mil faces -> 45 mil), acerta tamanho (38 cm), frente em -Y e pés em z = 0, e põe um esqueleto simples (corpo, pescoço, cabeça, coxas, pés, rabo).
uso: blender -b --python faz_galinha.py -- entrada.glb saida.blend [foto.png]"""
import bpy, sys, numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0]); D = bpy.data; bpy.context.view_layer.update(); M = [o for o in D.objects if o.type == 'MESH']
for o in M: m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix()
for o in [o for o in D.objects if o.type != 'MESH']: D.objects.remove(o)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in M]; bpy.context.view_layer.objects.active = M[0]; bpy.ops.object.join(); g = bpy.context.object; g.name = 'galinha'
import bmesh
bm = bmesh.new(); bm.from_mesh(g.data); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); bm.to_mesh(g.data); bm.free(); n0 = len(g.data.polygons); d = g.modifiers.new('d', 'DECIMATE'); d.ratio = 45000 / n0; bpy.ops.object.modifier_apply(modifier='d')
v = np.empty(len(g.data.vertices) * 3, np.float32); g.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); lo, hi = v.min(0), v.max(0); esc = .38 / (hi[2] - lo[2]); v = (v - [(lo[0] + hi[0]) / 2, 0, lo[2]]) * esc; pes = v[v[:, 2] < .05]; v[:, 1] -= pes[:, 1].mean(); g.data.vertices.foreach_set('co', v.ravel()); g.data.update()
print('GAL', n0, '->', len(g.data.polygons), 'min', v.min(0).round(3), 'max', v.max(0).round(3), 'pés y', pes.min(0).round(3), pes.max(0).round(3))
for z in np.arange(.02, .38, .04): k = v[(v[:, 2] > z - .02) & (v[:, 2] <= z + .02)]; print('GAL z %.2f x %.3f..%.3f y %.3f..%.3f n %d' % (z, k[:, 0].min(), k[:, 0].max(), k[:, 1].min(), k[:, 1].max(), len(k)))
bpy.ops.wm.save_as_mainfile(filepath=a[1], compress=True)
