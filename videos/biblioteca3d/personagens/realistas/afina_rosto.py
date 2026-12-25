"""afina a bochecha do Henrizinho (pedido do dono, 25/12): a correção da vala da orelha tinha enchido o lado do rosto.
blender -b cinema/davi_ator.blend --python afina_rosto.py -- 5.2      (mm no ponto mais cheio; grava no próprio arquivo; não rodar duas vezes)"""
import bpy, sys, numpy as np
mm = float(sys.argv[-1]); o = bpy.data.objects['corpo']; assert not o.get('rosto_fino'), 'já foi afinado'
KB = o.data.shape_keys.key_blocks; n = len(o.data.vertices); W = np.array(o.matrix_world); b = np.empty(n * 3, np.float32); KB[0].data.foreach_get('co', b); w = b.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
s = lambda x, a, c: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (c - a), 0, 1)); ax = np.abs(w[:, 0])
k = s(w[:, 2], 1.185, 1.215) * (1 - s(w[:, 2], 1.262, 1.300)) * s(ax, .026, .052) * (1 - s(w[:, 1], -.082, -.064)); d = np.zeros_like(w); d[:, 0] = -np.sign(w[:, 0]) * k * mm / 1000; d[:, 1] = k * mm / 1000 * .35; d = (d @ np.linalg.inv(W[:3, :3]).T).astype(np.float32).ravel()
for q in KB: q.data.foreach_get('co', b); q.data.foreach_set('co', b + d)
o.data.vertices.foreach_get('co', b); o.data.vertices.foreach_set('co', b + d); o['rosto_fino'] = mm; o.data.update(); bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True); print('AFINOU', mm, 'mm em', int((k > .02).sum()), 'pontos')
