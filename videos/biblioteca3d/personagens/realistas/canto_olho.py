"""Fecha o vão preto no canto do olho: um fundo de esclera parado, atrás das pálpebras, preso à cabeça (o globo gira na frente dele).
O globo tem 29 mm e a pálpebra passa 2 mm dele no canto de fora; de lado, a câmera via o vazio de dentro da cabeça.
uso: blender -b --python canto_olho.py -- cinema/davi_ator.blend"""
import bpy, sys, numpy as np
f = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.open_mainfile(filepath=f); D = bpy.data; mu = D.objects['mucosa']
for l, s in (('D', -1), ('E', 1)):
    n = f'olho{l}_f'; n in D.objects and D.objects.remove(D.objects[n]); g = D.objects[f'olho{l}_g']; c = np.array(D.objects[f'olho{l}_piv'].matrix_world.translation); me = g.data.copy(); me.name = n; o = D.objects.new(n, me); mu.users_collection[0].objects.link(o); P = np.array([g.matrix_world @ v.co for v in me.vertices]); d = (P - c) / .0145
    X = d * np.array([.0171, .0127, .0139]); lat = s * X[:, 0]; perfil = np.interp(lat * 1000, [0, 9, 11, 13, 15, 16, 16.8, 17.1], [12.0, 10.3, 9.35, 9.15, 8.9, 7.6, 4.5, 0]) / 1000 * np.sqrt(np.clip(1 - (X[:, 2] / .0139) ** 2, 0, 1)) ** .8; q_ = (d[:, 1] < 0) & (lat > 0); X[q_, 1] = -np.maximum(perfil, -X[:, 1] * (lat < .011))[q_]          # no canto de fora o branco vem para a frente: a pálpebra do modelo tem 4 mm de fundura e fazia uma faixa preta
    X = X + c + np.array([s * .0003, 0, 0]); W = mu.matrix_world.copy(); Wi = np.array(W.inverted()); Y = X @ Wi[:3, :3].T + Wi[:3, 3]; me.vertices.foreach_set('co', Y.astype(np.float32).ravel()); uv = me.uv_layers[0].data; q = np.empty(len(uv) * 2, np.float32); uv.foreach_get('uv', q); q = q.reshape(-1, 2); q[:, 1] = .30 + .22 * q[:, 1]; uv.foreach_set('uv', q.ravel()); me.update()
    o.parent, o.parent_type, o.parent_bone, o.matrix_parent_inverse = mu.parent, mu.parent_type, mu.parent_bone, mu.matrix_parent_inverse.copy(); o.matrix_basis = mu.matrix_basis.copy(); print('FUNDO', n, X.min(0).round(4), X.max(0).round(4), mu.parent_type, mu.parent_bone)
bpy.ops.wm.save_mainfile(filepath=f, compress=True)
