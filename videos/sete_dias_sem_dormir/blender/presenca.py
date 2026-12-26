"""Silhueta da "coisa do canto" (a presença que chega mais perto a cada dia). Base: "Silverback Gorilla Figurine", de Tyler Jackson (CC BY 4.0), escaneamento de uma miniatura.
uso: blender -b --python presenca.py -- gorila.glb   ->  presenca.npz (malha leve em tamanho real, olhos na origem, de frente para -Y)"""
import bpy, sys, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ALTURA = 1.58; OLHOS = ((-.04019, 4.97903), (-.02936, 4.97944))        # x e z dos olhos no arquivo original (vistos de frente)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[-1]); s = bpy.context.scene
me = [o for o in s.objects if o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT')
for o in me: o.select_set(True)
bpy.context.view_layer.objects.active = me[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.data.transform(o.matrix_world); o.parent = None; o.matrix_world.identity()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.object.mode_set(mode='OBJECT')
V = np.array([v.co for v in o.data.vertices]); lo, hi = V.min(0), V.max(0); k = ALTURA / (hi[2] - lo[2]); t = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); E = np.array([t.ray_cast(Vector((x, lo[1] - 1, z)), Vector((0, 1, 0)))[0] for x, z in OLHOS])
d = o.modifiers.new('d', 'DECIMATE'); d.ratio = 16000 / len(o.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
org = np.array([E[:, 0].mean(), E[:, 1].mean(), lo[2]]); V = (np.array([v.co for v in o.data.vertices]) - org) * k; F = np.array([p.vertices[:] for p in o.data.polygons]); E = (E - org) * k
np.savez_compressed(os.path.dirname(os.path.abspath(__file__)) + '/presenca.npz', v=V.astype('f4'), f=F.astype('i4'), olhos=E.astype('f4')); print('PRESENCA', len(V), 'pontos', len(F), 'faces; caixa', V.min(0).round(2), V.max(0).round(2), 'olhos', E.round(3).tolist())
