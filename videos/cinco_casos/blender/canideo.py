# blender -b -P canideo.py -- lobo_leve.glb lobo.glb dingo.glb
# lobo: malha esculpida com esqueleto; dingo: o mesmo corpo refeito sem os tufos, mais magro, com cor por vértice. Espaço glTF: x lado, y cima, z frente.
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
ENT, LOBO, DINGO = sys.argv[sys.argv.index('--') + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ENT); lobo = [o for o in bpy.data.objects if o.type == 'MESH'][0]; lobo.name = 'lobo'
def ativar(o, *r): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in (o, *r)]; bpy.context.view_layer.objects.active = o
def P(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3); return np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)
def G(o, p): o.data.vertices.foreach_set('co', np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1).ravel()); o.data.update()
mw = lobo.matrix_world.copy(); lobo.parent = None; lobo.matrix_world = mw; ativar(lobo); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
J = {'raiz': (None, (0, .42, -.23), (0, .43, -.08)), 'coluna1': ('raiz', (0, .43, -.08), (0, .43, .06)), 'coluna2': ('coluna1', (0, .43, .06), (0, .45, .20)), 'pescoco': ('coluna2', (0, .45, .20), (0, .455, .34)), 'cabeca': ('pescoco', (0, .455, .34), (0, .385, .48)), 'boca': ('cabeca', (0, .385, .375), (0, .335, .45))}
for s, n in ((1, 'E'), (-1, 'D')):
    J.update({f'ombro{n}': ('coluna2', (s*.055, .45, .17), (s*.07, .33, .245)), f'braco{n}': (f'ombro{n}', (s*.07, .33, .245), (s*.075, .245, .17)), f'antebraco{n}': (f'braco{n}', (s*.075, .245, .17), (s*.082, .065, .197)), f'mao{n}': (f'antebraco{n}', (s*.082, .065, .197), (s*.098, .02, .265)),
              f'coxa{n}': ('raiz', (s*.05, .40, -.215), (s*.075, .265, -.165)), f'perna{n}': (f'coxa{n}', (s*.075, .265, -.165), (s*.075, .165, -.335)), f'meta{n}': (f'perna{n}', (s*.075, .165, -.335), (s*.108, .04, -.285)), f'pe{n}': (f'meta{n}', (s*.108, .04, -.285), (s*.114, .015, -.215))})
T = [(.455, -.27), (.43, -.35), (.35, -.40), (.26, -.43), (.165, -.465)]
for i in range(4): J[f'cauda{i}'] = ('raiz' if i == 0 else f'cauda{i-1}', (0, *T[i]), (0, *T[i + 1]))
def armadura(nome, e10=1):
    b = lambda p: Vector((p[0], -p[2], p[1])) * e10; ad = bpy.data.armatures.new(nome); a = bpy.data.objects.new(nome, ad); bpy.context.collection.objects.link(a); ativar(a); bpy.ops.object.mode_set(mode='EDIT')
    for n, (pai, h, t) in J.items():
        e = ad.edit_bones.new(n); e.head = b(h); e.tail = b(t); e.roll = 0
        if pai: e.parent = ad.edit_bones[pai]
    bpy.ops.object.mode_set(mode='OBJECT'); return a
# corpo liso, fechado
d = lobo.copy(); d.data = lobo.data.copy(); d.name = 'dingo'; bpy.context.collection.objects.link(d); ativar(d); d.data.materials.clear()
m = d.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.0032; bpy.ops.object.modifier_apply(modifier='r')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
ps = [o for o in bpy.data.objects if o.type == 'MESH' and o is not lobo]; d = max(ps, key=lambda o: len(o.data.vertices)); [bpy.data.objects.remove(o) for o in ps if o is not d]; ativar(d); d.name = 'dingo'
p = P(d); cab = np.clip((p[:, 2] - .398) / .025, 0, 1) * np.clip((p[:, 1] - .32) / .02, 0, 1); pata = np.clip((.06 - p[:, 1]) / .03, 0, 1); ore = (p[:, 1] > .50) & (p[:, 2] > .37); liso = 1 - np.clip(cab * .93 + pata * .85 + ore * .9, 0, .97)
vg = d.vertex_groups.new(name='liso'); [vg.add([i], float(w), 'REPLACE') for i, w in enumerate(liso)]
m = d.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 120; m.vertex_group = 'liso'; bpy.ops.object.modifier_apply(modifier='s'); m = d.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 2; bpy.ops.object.modifier_apply(modifier='s')
m = d.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, 110000 / len(d.data.polygons)); bpy.ops.object.modifier_apply(modifier='d'); d.vertex_groups.clear()
# cor do lobo por vértice (só para achar olho, nariz e boca)
im = lobo.data.materials[0].node_tree.nodes; im = [n for n in im if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in n.outputs[0].links)][0].image; w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)[:, :, :3]
uv = np.empty(len(lobo.data.loops) * 2); lobo.data.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); vi = np.empty(len(lobo.data.loops), int); lobo.data.loops.foreach_get('vertex_index', vi); U = np.zeros((len(lobo.data.vertices), 2)); U[vi] = uv
pl = P(lobo); kd = KDTree(len(pl)); [kd.insert(q, i) for i, q in enumerate(pl)]; kd.balance(); p = P(d); near = np.array([kd.find(q)[1] for q in p]); c = px[(np.clip(U[near, 1] % 1, 0, .9999) * h).astype(int), (np.clip(U[near, 0] % 1, 0, .9999) * w).astype(int)]
at = d.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(np.float32).ravel())
# pesos no corpo liso e cópia para o lobo
t10 = d.copy(); t10.data = d.data.copy(); bpy.context.collection.objects.link(t10); G(t10, P(t10) * 10); m = t10.modifiers.new('d', 'DECIMATE'); m.ratio = .35; ativar(t10); bpy.ops.object.modifier_apply(modifier='d'); ta = armadura('t', 10); ativar(t10); ta.select_set(True); bpy.context.view_layer.objects.active = ta; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('sem peso no calor', sum(1 for v in t10.data.vertices if not v.groups), len(t10.data.vertices)); t10.parent = None; t10.modifiers.clear(); G(t10, P(t10) / 10)
[d.vertex_groups.new(name=n) for n in J]; ativar(d); m = d.modifiers.new('t', 'DATA_TRANSFER'); m.object = t10; m.use_vert_data = True; m.data_types_verts = {'VGROUP_WEIGHTS'}; m.vert_mapping = 'POLYINTERP_NEAREST'; m.layers_vgroup_select_src = 'ALL'; m.layers_vgroup_select_dst = 'NAME'; bpy.ops.object.modifier_apply(modifier='t'); bpy.data.objects.remove(t10); bpy.data.objects.remove(ta)
a = armadura('rigD'); d.parent = a; m = d.modifiers.new('a', 'ARMATURE'); m.object = a; print('SEM PESO', sum(1 for v in d.data.vertices if not v.groups), len(d.data.vertices))
a2 = armadura('rigL'); [lobo.vertex_groups.new(name=n) for n in J]; ativar(lobo); m = lobo.modifiers.new('t', 'DATA_TRANSFER'); m.object = d; m.use_vert_data = True; m.data_types_verts = {'VGROUP_WEIGHTS'}; m.vert_mapping = 'POLYINTERP_NEAREST'; m.layers_vgroup_select_src = 'ALL'; m.layers_vgroup_select_dst = 'NAME'; bpy.ops.object.modifier_apply(modifier='t'); lobo.parent = a2; m = lobo.modifiers.new('a', 'ARMATURE'); m.object = a2
# dingo mais magro: pescoço, juba, cauda e barriga
def emagrece(p):
    z, y = p[:, 2], p[:, 1]; perna = np.clip((.27 - y) / .05, 0, 1)
    ex = np.interp(z, [-.5, -.30, -.2, 0, .1, .2, .30, .38, .42, .5], [0, .455, .435, .425, .43, .44, .455, .455, .43, .40]); fac = np.interp(z, [-.28, -.2, 0, .1, .18, .26, .33, .385, .42, .5], [1, .92, .88, .84, .78, .66, .62, .74, .95, 1])
    topo = np.interp(z, [-.28, -.2, 0, .1, .2, .3, .385, .42], [1, .95, .97, .9, .72, .62, .8, 1]); tr = (z > -.285) & ~((y > .505) & (z > .37)); f = np.where(tr, fac + (1 - fac) * perna, 1); ft = np.where(tr, np.where(y > ex, topo, fac), 1); ft = ft + (1 - ft) * perna
    p[:, 0] = np.where(tr, p[:, 0] * f, p[:, 0]); p[:, 1] = np.where(tr, ex + (y - ex) * ft, y)
    Tz, Ty = np.array([t[1] for t in T]), np.array([t[0] for t in T]); cau = (z < -.27) & (y > .15) & (np.abs(p[:, 0]) < .08) & ~((z > -.372) & (y < .215)) & ~((z > -.31) & (y < .40)); C = np.interp(y[cau], Ty[::-1], Tz[::-1]); k = np.interp(z[cau], [-.36, -.29], [.62, 1]); C2 = np.where(y[cau] > .43, z[cau], C)
    p[cau, 0] *= k; p[cau, 2] = C2 + (z[cau] - C2) * k
    return p
# rosto original (olhos, dentes e nariz com textura) encaixado no corpo liso; a emenda fica embaixo do pelo
def cortar(o, some):
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); q = P(o); bmesh.ops.delete(bm, geom=[v for v in bm.verts if some[v.index]], context='VERTS'); bm.to_mesh(o.data); bm.free()
cara = lobo.copy(); cara.data = lobo.data.copy(); cara.name = 'cara'; bpy.context.collection.objects.link(cara); q = P(cara); cortar(cara, (q[:, 2] < .402) | (q[:, 1] < .30)); cara.parent = a; [setattr(m, 'object', a) for m in cara.modifiers]
q = P(d); cortar(d, (q[:, 2] > .418) & (q[:, 1] > .315)); G(d, emagrece(P(d))); G(cara, emagrece(P(cara)))
for ob, ar, arq in ((lobo, a2, LOBO), (d, a, DINGO)):
    ativar(ob, ar); arq == DINGO and cara.select_set(True); bpy.ops.object.shade_smooth() if ob.type == 'MESH' else 0; bpy.ops.export_scene.gltf(filepath=arq, export_format='GLB', use_selection=True, export_skins=True, export_animations=False, export_image_format='JPEG', export_jpeg_quality=92, export_vertex_color='ACTIVE', export_all_vertex_colors=True)
print('FIM', len(d.data.vertices), len(lobo.data.vertices))
