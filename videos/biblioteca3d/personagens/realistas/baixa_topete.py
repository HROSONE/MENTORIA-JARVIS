"""abaixa os fios do alto e de trás da cabeça que ficavam espetados: blender -b cinema/<x>_ator.blend --python baixa_topete.py -- altura_mm [raizes.npy]
A altura é medida a partir do couro cabeludo (não do centro da cabeça: assim os fios da nuca afundavam no crânio e ele ficava careca atrás)."""
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; H = float(a[0]) / 1000; bpy.data.objects['esqueleto'].data.pose_position = 'REST'; bpy.context.view_layer.update(); o = bpy.data.objects['cabelo']; c = o.data; n = len(c.points) // len(c.curves); P = np.empty(len(c.points) * 3, np.float32); c.attributes['position'].data.foreach_get('vector', P); W = np.array(o.matrix_world); Q = (P.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]).reshape(-1, n, 3)
b = bpy.data.objects['corpo']; M = b.matrix_world; k = b.data.shape_keys.key_blocks[0].data if b.data.shape_keys else b.data.vertices; b.data.calc_loop_triangles(); T = BVHTree.FromPolygons([M @ v.co for v in k], [tuple(t.vertices) for t in b.data.loop_triangles]); f = np.clip((Q[:, 0, 1] + .035) / .02, 0, 1) * np.clip((Q[:, 0, 2] - 1.70) / .03, 0, 1); lim = H * np.linspace(.35, 1, n); mx = [0, 0, 0]
for i in np.where(f > 0)[0]:
    for j in range(1, n):
        p, nn, _, _ = T.find_nearest(Vector(Q[i, j])); d = (Vector(Q[i, j]) - p); h = d.length if d.dot(nn) > 0 else -d.length; h2 = max(.0018 + .0012 * j / n, lim[j] + (h - lim[j]) * .12 if h > lim[j] else h); u = (d / d.length if h > 1e-5 else nn); Q[i, j] += np.array(u) * ((h2 - h) * f[i]); mx = [max(mx[0], h), max(mx[1], h2), mx[2] + (h < .0018)]
I = np.linalg.inv(W); c.attributes['position'].data.foreach_set('vector', (Q.reshape(-1, 3) @ I[:3, :3].T + I[:3, 3]).astype(np.float32).ravel()); c.update_tag(); print('TOPETE', int((f > 0).sum()), 'fios; altura maior mm', round(mx[0] * 1000, 1), '->', round(mx[1] * 1000, 1), '; pontos que estavam dentro da cabeça', mx[2]); bpy.data.objects['esqueleto'].data.pose_position = 'POSE'
if len(a) > 1: np.save(a[1], Q[:, 0])
bpy.ops.wm.save_mainfile(compress=True)
