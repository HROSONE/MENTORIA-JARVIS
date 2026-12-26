"""jacarandá de calçada (Poly Haven, CC0: 3,8 milhões de faces) em versão leve: galhos simplificados e menos folhas, cada uma maior.
uso: blender -b --python faz_arvore.py -- jacaranda_tree_1k.gltf arvore.blend [altura]"""
import bpy, sys, numpy as np
from mathutils import Matrix
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); D = bpy.data; bpy.ops.import_scene.gltf(filepath=a[0]); bpy.context.view_layer.update(); o = next(o for o in D.objects if o.type == 'MESH'); me = o.data; H = float(a[2]) if len(a) > 2 else 9.0
n = len(me.vertices); V = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); M = np.array(o.matrix_world); V = V @ M[:3, :3].T + M[:3, 3]; nf = len(me.polygons); F = np.empty(nf * 3, np.int32); me.loops.foreach_get('vertex_index', F); F = F.reshape(-1, 3); mi = np.empty(nf, np.int32); me.polygons.foreach_get('material_index', mi); U = np.empty(nf * 6, np.float32); me.uv_layers[0].data.foreach_get('uv', U); U = U.reshape(-1, 3, 2); mats = list(me.materials)
base = V[V[:, 2] < V[:, 2].min() + .8].mean(0); e = H / (V[:, 2].max() - V[:, 2].min()); V = (V - [base[0], base[1], V[:, 2].min()]) * e; col = D.collections.new('arvore'); bpy.context.scene.collection.children.link(col)
def malha(nome, V, F, U, m):
    u, i = np.unique(F, return_inverse=True); d = D.meshes.new(nome); d.from_pydata(V[u], [], i.reshape(-1, 3)); d.uv_layers.new(name='UV').data.foreach_set('uv', U.ravel()); d.materials.append(m); d.polygons.foreach_set('use_smooth', np.ones(len(d.polygons), bool)); q = D.objects.new(nome, d); col.objects.link(q); return q
import bmesh
for k, alvo in ((0, 26000), (1, 9000)):
    s = mi == k; f, u = F[s], U[s]
    q = malha('arv_' + mats[k].name[15:], V, f, u, mats[k]); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-4); bm.to_mesh(q.data); bm.free(); d = q.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, alvo / len(q.data.polygons)); bpy.context.view_layer.objects.active = q; bpy.ops.object.modifier_apply(modifier='d'); print('ARV', q.name, len(q.data.polygons))
s = mi == 2; f, u = F[s], U[s]; L = np.arange(len(V))
_, c = np.unique(V[f.ravel()].round(4), axis=0, return_inverse=True); c = c.reshape(-1, 3); L = np.arange(c.max() + 1)
for _ in range(60):
    m = L[c].min(1); N = L.copy(); [np.minimum.at(N, c[:, j], m) for j in range(3)]; N = N[N]
    if (N == L).all(): break
    L = N
g = L[c[:, 0]]; ids, inv, cnt = np.unique(g, return_inverse=True, return_counts=True); print('FOLHAS', len(ids), 'faces por folha', np.percentile(cnt, [5, 50, 95]))
r = np.random.default_rng(2); med = np.median(cnt); quer = 230000 / med; p = min(1, quer / len(ids)); fica = r.random(len(ids)) < p; esc = min(2.0, p ** -.5 * .62); C = np.stack([np.bincount(inv, V[f].mean(1)[:, j]) / cnt for j in range(3)], 1); k = fica[inv]; f2 = f[k]; u2 = u[k]; P = (V[f2] - C[inv[k]][:, None]) * esc + C[inv[k]][:, None]; flor = r.random(len(ids)) < .62; fl = flor[inv[k]]
q = malha('arv_folhas', P[~fl].reshape(-1, 3), np.arange((~fl).sum() * 3).reshape(-1, 3), u2[~fl], mats[2]); bs = mats[2].node_tree.nodes['Principled BSDF']
im = next(n.image for n in mats[2].node_tree.nodes if n.type == 'TEX_IMAGE' and 'diff' in n.image.name); v = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(v); v = v.reshape(-1, 4); l_ = v[:, :3].mean(1); l_ = l_ / np.median(l_[l_ > .02])
def pinta(nome, c, lo=.72, hi=1.35): w = v.copy(); w[:, :3] = np.clip(np.array(c)[None] * np.clip(l_, lo, hi)[:, None], 0, 1); i = D.images.new(nome, *im.size); i.pixels.foreach_set(w.ravel()); i.pack(); return i
def mt(nome, i): m = D.materials.new(nome); m.use_nodes = True; n = m.node_tree.nodes; t = n.new('ShaderNodeTexImage'); t.image = i; m.node_tree.links.new(t.outputs[0], n['Principled BSDF'].inputs['Base Color']); n['Principled BSDF'].inputs['Roughness'].default_value = .8; n['Principled BSDF'].inputs['Specular IOR Level'].default_value = .2; return m
q.data.materials[0] = mt('jacaranda_folha', pinta('jac_folha', (.40, .50, .20))); q = malha('arv_flores', P[fl].reshape(-1, 3), np.arange(fl.sum() * 3).reshape(-1, 3), u2[fl], mt('jacaranda_flor', pinta('jac_flor', (.66, .52, .86)))); print('ARV folhas', len(P), 'escala', round(esc, 2))
# versão de longe: um quinto das folhas, maiores, e galhos bem mais simples
c2 = D.collections.new('arvore_longe'); bpy.context.scene.collection.children.link(c2)
for x in list(col.objects):
    y = x.copy(); y.data = x.data.copy(); y.name = x.name + '_l'; c2.objects.link(y); bpy.context.view_layer.objects.active = y
    if 'branches' in x.name or 'trunk' in x.name: d = y.modifiers.new('d', 'DECIMATE'); d.ratio = .14 if 'branches' in x.name else .3; bpy.ops.object.modifier_apply(modifier='d')
    else:
        g = fl if 'flores' in x.name else ~fl; iv = inv[k][g]; Q = P[g]; keep = (iv * 2654435761 % 1000) < 170; ctr = C[iv[keep]][:, None]; Q = (Q[keep] - ctr) * 2.1 + ctr; m = y.data.materials[0]; h = keep & (np.arange(len(keep)) % 1 == 0); w = u2[g][keep]; y2 = malha('tmp', Q.reshape(-1, 3), np.arange(len(Q) * 3).reshape(-1, 3), w, m); col.objects.unlink(y2); nm = y.name; D.objects.remove(y); y2.name = nm; c2.objects.link(y2); bpy.context.view_layer.objects.active = y2; y2.select_set(True)
        import bmesh as bmm; b_ = bmm.new(); b_.from_mesh(y2.data); bmm.ops.remove_doubles(b_, verts=b_.verts[:], dist=1e-4); b_.to_mesh(y2.data); b_.free(); d = y2.modifiers.new('d', 'DECIMATE'); d.ratio = .42; bpy.ops.object.modifier_apply(modifier='d'); y = y2
    print('LONGE', y.name, len(y.data.polygons))
for x in list(D.objects):
    if x.name not in col.objects and x.name not in c2.objects: D.objects.remove(x, do_unlink=True)
for m in list(D.meshes):
    if not m.users: D.meshes.remove(m)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=a[1], compress=True)
