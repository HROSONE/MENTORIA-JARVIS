"""cadeira de rodas (rodas separadas, aro de empurrar) e bicicleta (rodas, pedivela e pedais separados), de frente para -Y, em metros.
uso: blender -b --python faz_veiculos.py -- pasta_glb veiculos.blend"""
import bpy, sys, numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); D = bpy.data
def traz(n): v = set(D.objects); bpy.ops.import_scene.gltf(filepath=f'{a[0]}/{n}.glb'); bpy.context.view_layer.update(); N = [o for o in D.objects if o not in v]; return [o for o in N if o.type == 'MESH'], [o for o in N if o.type != 'MESH']
def fecha(nome, os_, T, piv=(0, 0, 0)):
    """junta por material, aplica a matriz e deixa a origem no pivô"""
    c = D.collections.get(nome) or D.collections.new(nome); c.name == nome and nome not in bpy.context.scene.collection.children and bpy.context.scene.collection.children.link(c); g = {}
    for o in os_: g.setdefault(o.data.materials[0].name, []).append(o)
    for m, l in g.items():
        for o in l: w = o.matrix_world.copy(); o.data = o.data.copy(); o.parent = None; o.data.transform(Matrix.Translation(-Vector(piv)) @ T @ w); o.matrix_world = Matrix(); [x.objects.unlink(o) for x in list(o.users_collection)]; c.objects.link(o)
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in l]; bpy.context.view_layer.objects.active = l[0]; len(l) > 1 and bpy.ops.object.join(); o = l[0]; o.name = f'{nome}_{len(c.objects)}'; o.location = piv; [setattr(p, 'use_smooth', True) for p in o.data.polygons]; print('PEÇA', nome, o.name, m, len(o.data.polygons), [round(x, 3) for x in piv])
# --- cadeira
M, X = traz('cadeira_rodas'); o = M[0]; W = o.matrix_world.copy(); V = np.array([W @ v.co for v in o.data.vertices]); _, c = np.unique(V.round(4), axis=0, return_inverse=True); c = c.ravel(); L = np.arange(c.max() + 1)
def r(x):
    while L[x] != x: L[x] = L[L[x]]; x = L[x]
    return x
for p in o.data.polygons:
    q = r(c[p.vertices[0]])
    for v in p.vertices[1:]: L[r(c[v])] = q
R = np.array([r(x) for x in c]); cx = {k: (V[R == k].min(0) + V[R == k].max(0)) / 2 for k in np.unique(R)}; lado = {k: 0 if abs(v[0]) < .50 else (1 if v[0] > 0 else -1) for k, v in cx.items()}; fl = np.array([lado[R[p.vertices[0]]] for p in o.data.polygons]); E = .52; T = Matrix.Scale(E, 4) @ Matrix.Translation((0, 0, .992))
import bmesh
for nome, s in (('cad_corpo', 0), ('cad_roda_e', 1), ('cad_roda_d', -1)):
    n = o.copy(); n.data = o.data.copy(); bpy.context.scene.collection.objects.link(n); n.matrix_world = W; bm = bmesh.new(); bm.from_mesh(n.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if fl[f.index] != s], context='FACES'); bm.to_mesh(n.data); bm.free(); fecha(nome, [n], T, (0, 0, 0) if not s else (s * .561 * E, .425 * E, .577 * E))
D.objects.remove(o); [D.objects.remove(x) for x in X]
# --- bicicleta: a frente do arquivo é +X; vira para -Y
M, X = traz('bicicleta'); E = .93; T = Matrix.Rotation(np.radians(-90), 4, 'Z') @ Matrix.Scale(E, 4) @ Matrix.Translation((-.36, 0, 0)); G = dict(bic_roda_f=[], bic_roda_t=[], bic_pedivela=[], bic_pedal_e=[], bic_pedal_d=[], bic_quadro=[])
for o in M:
    n = o.name; k = 'bic_quadro'
    if 'Parking' in n or 'Stand_Return' in n: D.objects.remove(o); continue
    if any(x in n for x in ('Front_Rim', 'Front_Spokes', 'Front_Tire', 'Front_Valve', 'Front_Hub')): k = 'bic_roda_f'
    elif any(x in n for x in ('Rear_Rim', 'Rear_Spokes', 'Rear_Tire', 'Rear_Valve', 'Rear_Hub', 'Rear_Sprocket')): k = 'bic_roda_t'
    elif any(x in n for x in ('Crank_', 'Chainring')): k = 'bic_pedivela'
    elif 'Pedal_Left' in n: k = 'bic_pedal_e'
    elif 'Pedal_Right' in n: k = 'bic_pedal_d'
    G[k].append(o)
piv = lambda x, y, z: tuple(T @ Vector((x, y, z)))
for k, l in G.items():
    for o in l:
        n = len(o.data.polygons)
        if n > 3000 and 'Rim' not in o.name: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = .45; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    fecha(k, l, T, dict(bic_roda_f=piv(1.0835, 0, .3365), bic_roda_t=piv(0, 0, .3365), bic_pedivela=piv(.4355, 0, .2955), bic_pedal_e=piv(.342, .13, .43), bic_pedal_d=piv(.529, -.13, .161), bic_quadro=(0, 0, 0))[k])
for x in list(D.objects):
    if x.type != 'MESH': D.objects.remove(x)
[i.scale(1024, 1024) for i in D.images if max(i.size) > 1024]; bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=a[1], compress=True)
