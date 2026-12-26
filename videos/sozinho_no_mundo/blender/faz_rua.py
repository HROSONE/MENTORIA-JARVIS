"""frota de rua sem marca: separa os carros do pacote, põe cada um de frente para -Y, rodas em z = 0, com UMA malha por material.
uso: blender -b --python faz_rua.py -- carros.glb rua.blend     ("Generic passenger car pack", Comrade1280, Sketchfab, CC BY)"""
import bpy, sys, numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); D = bpy.data; bpy.ops.import_scene.gltf(filepath=a[0]); bpy.context.view_layer.update()
G = {}; M = [o for o in D.objects if o.type == 'MESH']
for o in M:
    p = o.name.split(' ')[0].split('_')[0].lower()
    if 'body' in o.name.lower() and not o.name.lower().startswith('wheel') and 'cylinder' not in o.name.lower(): G.setdefault(p, []).append(o)
C = {k: (np.mean([np.mean([o.matrix_world @ Vector(c) for c in o.bound_box], 0) for o in v], 0), next(o for o in v if 'Body_' in o.name.split('_', 1)[1] or True)) for k, v in G.items()}; print('CARROS', list(G))
for o in M:
    if o.name.lower().startswith('cylinder') or any(o in v for v in G.values()): continue
    c = np.mean([o.matrix_world @ Vector(b) for b in o.bound_box], 0); k = min(C, key=lambda q: np.linalg.norm((C[q][0] - c)[:2])); G[k].append(o)
cols = {}
for k, v in G.items():
    P = np.concatenate([np.array([o.matrix_world @ x.co for x in o.data.vertices]) for o in v if 'body' in o.name.lower()]); m = P.mean(0); u, s_, vt = np.linalg.svd((P - m)[:, :2], full_matrices=False); e = vt[0]
    centro = -m[:2] / np.linalg.norm(m[:2]); e = e if e @ centro > 0 else -e                  # no pacote todos apontam para o meio da roda (ou para fora): confere na foto
    ang = np.arctan2(e[0], -e[1]); R = Matrix.Rotation(-ang, 4, 'Z'); T = None; B = []
    for o in v: w = R @ Matrix.Translation(-Vector((m[0], m[1], 0))) @ o.matrix_world; o.parent = None; o.data = o.data.copy(); o.data.transform(w); o.matrix_world = Matrix()
    Q = np.concatenate([np.array([x.co for x in o.data.vertices]) for o in v]); lo, hi = Q.min(0), Q.max(0); d = Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])); print('CARRO', k, 'tam', (hi - lo).round(2), 'peças', [(o.name[-24:], o.data.materials[0].name, len(o.data.polygons)) for o in v]); por = {}
    for o in v: o.data.transform(Matrix.Translation(d)); por.setdefault(o.data.materials[0].name.split('.')[0].rsplit('_', 1)[0] if o.data.materials[0].name[-1].isdigit() else o.data.materials[0].name, []).append(o)
    c = D.collections.new('carro_' + k); bpy.context.scene.collection.children.link(c)
    for n, os_ in por.items():
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in os_]; bpy.context.view_layer.objects.active = os_[0]; bpy.ops.object.join() if len(os_) > 1 else None; o = bpy.context.view_layer.objects.active; o.name = f'{k}_{n}'; [x.objects.unlink(o) for x in list(o.users_collection)]; c.objects.link(o)
PAL = dict(branco=(.80, .80, .78), prata=(.52, .54, .56), preto=(.022, .023, .026), cinza=(.17, .18, .19), vermelho=(.36, .03, .03), azul=(.045, .09, .17))          # frota de verdade: quase tudo branco, prata, preto e cinza
USA = dict(compact=('branco', 'vermelho', 'prata'), hatchback=('prata', 'branco', 'cinza'), coupe=('cinza',), minivan=('branco', 'preto'), sedan=('prata', 'preto', 'branco'), wagon=('cinza', 'azul'), suv=('preto', 'branco'), pickup=('branco', 'cinza'))
def tinta(im, nome, c):
    v = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(v); v = v.reshape(-1, 4); mx, mn = v[:, :3].max(1), v[:, :3].min(1); sat = (mx - mn) / (mx + 1e-4); h = np.argmax(v[:, :3], 1); w = np.clip((sat - .35) / .25, 0, 1) * (mx > .06); ref = np.percentile(mx[w > .9], 85) if (w > .9).any() else 1
    if (w > .9).mean() < .03: w = np.clip(1 - np.abs(mx - np.median(mx)) / .04, 0, 1) * (sat < .3); ref = np.median(mx)          # carro preto de fábrica
    sr = np.array(c) ** (1 / 2.2); v[:, :3] = v[:, :3] * (1 - w[:, None]) + sr * np.clip(mx / ref, .25, 1.12)[:, None] * w[:, None]; i = D.images.new(nome, *im.size); i.pixels.foreach_set(v.ravel()); i.pack(); return i
for k, cs in USA.items():
    c = D.collections['carro_' + k]; corpo = next(o for o in c.objects if '_Body' in o.name); m0 = corpo.data.materials[0]; im = next(n.image for n in m0.node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in n.outputs[0].links))
    for cn in cs:
        m = D.materials.new(f'lataria_{k}_{cn}'); m.use_nodes = True; n = m.node_tree.nodes; t = n.new('ShaderNodeTexImage'); t.image = tinta(im, f'{k}_{cn}', PAL[cn]); b = n['Principled BSDF']; m.node_tree.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .38; b.inputs['Coat Weight'].default_value = .7; b.inputs['Coat Roughness'].default_value = .04; m.use_fake_user = True
for m in D.materials:
    b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
    if b and m.name.startswith('Glass'): b.inputs['Base Color'].default_value = (.012, .015, .018, 1); b.inputs['Alpha'].default_value = 1; b.inputs['Roughness'].default_value = .06; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .02
    if b and m.name.startswith('Optics'): b.inputs['Roughness'].default_value = .2
for k in [c.name[6:] for c in D.collections if c.name.startswith('carro_')]:
    if k not in USA: [D.objects.remove(o, do_unlink=True) for o in list(D.collections['carro_' + k].objects)]; D.collections.remove(D.collections['carro_' + k])
for o in list(D.objects):
    if o.type != 'MESH' or o.name.lower().startswith('cylinder') or not any(c.name.startswith(('carro_', 'arvore')) for c in o.users_collection): D.objects.remove(o, do_unlink=True)
bpy.ops.file.pack_all(); [D.images.remove(i) for i in list(D.images) if not i.users]; [i.scale(1024, 1024) for i in D.images if max(i.size) > 1024]; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=a[1], compress=True)
