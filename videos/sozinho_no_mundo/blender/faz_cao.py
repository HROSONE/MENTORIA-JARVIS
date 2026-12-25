"""vira-lata caramelo: a forma do dingo dos 5 casos ("Black Wolf", Pigcraft, CC BY, já modificado pelo canal), mais leve e com pelo caramelo pintado.
uso: blender -b --python faz_cao.py -- ../../cinco_casos/modelos/dingo.glb cao.blend"""
import bpy, sys, numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); D = bpy.data; bpy.ops.import_scene.gltf(filepath=a[0]); bpy.context.view_layer.update(); o = D.objects['dingo']; w = o.matrix_world.copy(); o.modifiers.clear(); o.parent = None; o.data.transform(w); o.matrix_world = Matrix(); o.name = 'cao'
bpy.context.view_layer.objects.active = o; import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-4); bm.to_mesh(o.data); bm.free(); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = .22; bpy.ops.object.modifier_apply(modifier='d')
while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
uv = o.data.uv_layers.new(name='UV')                                              # projeção de lado: comprimento x altura
for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; uv.data[l.index].uv = ((c.y + .5) / 1.05, c.z / .62)
N = (900, 1500); r = np.random.default_rng(3); y, x = np.mgrid[0:N[0], 0:N[1]]; Y = x / N[1] * 1.05 - .5; Z = (1 - y / N[0]) * .62; sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
base = np.array([186, 122, 62.]); claro = np.array([224, 184, 132.]); escuro = np.array([132, 80, 40.]); foc = np.array([58, 42, 36.])
k = sm(.36, .24, Z) * .85; k = np.maximum(k, sm(-.26, -.33, Y) * sm(.40, .32, Z)); c = base[None, None] * (1 - k[..., None]) + claro * k[..., None]; e = sm(.44, .52, Z) * sm(-.34, -.15, Y) * .55; c = c * (1 - e[..., None]) + escuro * e[..., None]; f = sm(-.385, -.41, Y) * .85; c = c * (1 - f[..., None]) + foc * f[..., None]; ca = sm(.42, .46, Y) * sm(.24, .17, Z) * .7; c = c * (1 - ca[..., None]) + claro * ca[..., None]; pt = sm(.045, .02, Z) * .5; c = c * (1 - pt[..., None]) + claro * pt[..., None]
p = np.zeros(N)                                                                   # fios curtos penteados para trás
for q, am in ((3, .5), (9, .3), (28, .2)): n = r.normal(0, 1, N); n = np.stack([np.convolve(l, np.ones(q * 5) / (q * 5) ** .5, 'same') for l in n]); p += am * n
c = np.clip(c * (1 + .11 * p[..., None]), 0, 255) / 255; i = D.images.new('pelo_cao', N[1], N[0]); im = np.ones((*N, 4), np.float32); im[..., :3] = c[::-1]; i.pixels.foreach_set(im.ravel()); i.pack(); m = D.materials.new('pelo_cao'); m.use_nodes = True; n = m.node_tree.nodes; t = n.new('ShaderNodeTexImage'); t.image = i; b = n['Principled BSDF']; m.node_tree.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .2; o.data.materials.clear(); o.data.materials.append(m)
[setattr(p_, 'use_smooth', True) for p_ in o.data.polygons]; print('CAO', len(o.data.vertices), len(o.data.polygons), [g.name for g in o.vertex_groups])
f = D.objects['cara']; w = f.matrix_world.copy(); f.modifiers.clear(); f.parent = None; f.data.transform(w); f.matrix_world = Matrix(); f.name = 'cao_cara'; f.vertex_groups.clear(); g = f.vertex_groups.new(name='cabeca'); g.add(list(range(len(f.data.vertices))), 1, 'ADD')
mf = f.data.materials[0]; im = next(l.from_node for n_ in mf.node_tree.nodes if n_.type == 'BSDF_PRINCIPLED' for l in n_.inputs['Base Color'].links); im = im.image if im.type == 'TEX_IMAGE' else next(n_.image for n_ in mf.node_tree.nodes if n_.type == 'TEX_IMAGE'); v = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(v); v = v.reshape(im.size[1], im.size[0], 4); H, W_ = v.shape[:2]
# cor nova por posição: escurece no focinho; os olhos (laranja, saturados) e o nariz (quase preto) ficam como estavam
l_ = v[..., :3].mean(-1); sat = v[..., :3].max(-1) - v[..., :3].min(-1); P = np.zeros((H, W_, 3), np.float32); cont = np.zeros((H, W_), np.float32); f.data.calc_loop_triangles(); UV = f.data.uv_layers[0].data
for t_ in f.data.loop_triangles:
    q = [f.data.vertices[k_].co for k_ in t_.vertices]; uu = [UV[k_].uv for k_ in t_.loops]
    for a_, b_ in ((.33, .33), (.6, .2), (.2, .6), (.15, .15), (.9, .05), (.05, .9), (.05, .05)):
        c_ = 1 - a_ - b_; u_ = uu[0] * a_ + uu[1] * b_ + uu[2] * c_; X_, Y_ = int(u_.x % 1 * W_) % W_, int(u_.y % 1 * H) % H; z_ = q[0] * a_ + q[1] * b_ + q[2] * c_; P[Y_, X_] += z_; cont[Y_, X_] += 1
def espalha(M, n):
    for _ in range(n): M = sum(np.roll(np.roll(M, i_, 0), j_, 1) for i_ in (-1, 0, 1) for j_ in (-1, 0, 1)) / 9 * 1.0
    return M
for s_ in (4, 10, 24, 50): A_, B_ = espalha(P, s_), espalha(cont, s_); vz = cont == 0; ok = vz & (B_ > 1e-6); P[ok] = A_[ok] / B_[ok][:, None]; cont[ok] = 1
P = P / np.maximum(cont, 1)[..., None]; y_, z_ = P[..., 1], P[..., 2]; med = np.median(l_[cont > 0]); fo = sm(-.435, -.465, y_) * .8; cl = sm(.40, .36, z_) * .7; c = base[None, None] * (1 - cl[..., None]) + claro * cl[..., None]; c = c * (1 - fo[..., None]) + foc * fo[..., None]; c = c / 255 * np.clip(.55 + .45 * l_ / (med + 1e-4), .45, 1.35)[..., None]; olho = np.clip((sat - .22) / .1, 0, 1) * (np.abs(y_ + .435) < .03); nariz = sm(-.475, -.485, y_) * (z_ > .36); ma = np.maximum(olho, nariz)[..., None]; v[..., :3] = np.where(ma > 0, v[..., :3] * ma + c * (1 - ma), c); i2 = D.images.new('cara_cao', W_, H); v[..., 3] = 1; i2.pixels.foreach_set(v.astype(np.float32).ravel()); i2.scale(1024, 1024); i2.pack(); m2 = m.copy(); m2.name = 'cara_cao'; next(n_ for n_ in m2.node_tree.nodes if n_.type == 'TEX_IMAGE').image = i2; f.data.materials.clear(); f.data.materials.append(m2)
for x_ in list(D.objects):
    if x_ not in (o, f): D.objects.remove(x_, do_unlink=True)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=a[1], compress=True)
