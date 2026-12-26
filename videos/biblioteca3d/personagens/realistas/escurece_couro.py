"""pinta o couro cabeludo de escuro nas texturas do motor RAIO, só onde há raiz de cabelo por cima (o redemoinho deixava ver pele clara).
blender -b cinema/davi_ator.blend --python escurece_couro.py -- saida.npz ; depois: python3 escurece_couro.py saida.npz <pasta das texturas>"""
import sys, numpy as np
try: import bpy
except ImportError: bpy = None
if bpy:
    from mathutils.kdtree import KDTree
    bpy.data.objects['esqueleto'].data.pose_position = 'REST'; bpy.context.view_layer.update(); c = bpy.data.objects['cabelo']; b = np.empty(len(c.data.points) * 3, np.float32); c.data.attributes['position'].data.foreach_get('vector', b); W = np.array(c.matrix_world); r = b.reshape(-1, 3)[::14] @ W[:3, :3].T + W[:3, 3]; kd = KDTree(len(r)); [kd.insert(p, i) for i, p in enumerate(r)]; kd.balance()
    o = bpy.data.objects['corpo']; me = o.data; W = np.array(o.matrix_world); m = np.zeros(len(me.vertices)); L = {}
    for v in me.vertices:
        p = W[:3, :3] @ np.array(v.co) + W[:3, 3]
        if p[2] > 1.19: n = len(kd.find_range(p, .010)); m[v.index] = min(1, n / 60)
    uv = me.uv_layers.active.data; T = [([tuple(uv[l].uv) for l in p.loop_indices], float(min(m[v] for v in p.vertices))) for p in me.polygons]; T = [(u, k) for u, k in T if k > .02]; print('COURO', len(T)); np.savez(sys.argv[-1], uv=np.array([u if len(u) == 4 else u + [u[-1]] for u, _ in T]), k=np.array([k for _, k in T]))
else:
    from PIL import Image, ImageDraw, ImageFilter
    z = np.load(sys.argv[1]); P = sys.argv[2]
    for n in ('pele0', 'pele1'):
        i = Image.open(f'{P}/{n}.png').convert('RGB'); w, h = i.size; m = Image.new('L', (w, h)); d = ImageDraw.Draw(m)
        for u, k in zip(z['uv'], z['k']): d.polygon([(a * w, (1 - b) * h) for a, b in u], fill=int(255 * k))
        m = np.asarray(m.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(w / 500)), np.float32)[..., None] / 255 * .92; a = np.asarray(i, np.float32); a = a * (1 - m) + (a * .25 + np.array([26, 15, 10]) * .75) * m; o = Image.fromarray(a.clip(0, 255).astype(np.uint8)); o.save(f'{P}/{n}.webp', quality=95, method=6); o.resize((900, 900)).save(sys.argv[1] + n + '.jpg'); print(n, i.size, float(m.mean()))
