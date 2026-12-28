"""blender -b ator.blend --python tira_corpo.py -- corpo.npz : posição real da pele, uv, raízes do cabelo e ossos, para pintar as texturas no lugar certo"""
import bpy, sys, numpy as np
D = bpy.data; o = D.objects['corpo']; me = o.data; W = np.array(o.matrix_world); me.calc_loop_triangles(); k = me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices; P = np.array([v.co for v in k]) @ W[:3, :3].T + W[:3, 3]
T = np.array([t.loops for t in me.loop_triangles]); L = np.array([l.vertex_index for l in me.loops]); U = np.array([u.uv for u in me.uv_layers[0].data]); arm = D.objects['esqueleto']; A = np.array(arm.matrix_world); B = {b.name: (A @ np.array([*b.head_local, 1]))[:3] for b in arm.data.bones}
c = next(x for x in D.objects if x.type == 'CURVES' and x.name.startswith('cabelo')); q = np.empty(len(c.data.points) * 3, np.float32); c.data.attributes['position'].data.foreach_get('vector', q); n = len(c.data.points) // len(c.data.curves); R = q.reshape(-1, n, 3)[:, 0] @ np.array(c.matrix_world)[:3, :3].T + np.array(c.matrix_world)[:3, 3]
cs = D.objects['camiseta']; q = np.empty(len(cs.data.vertices) * 3, np.float32); cs.data.attributes['rest'].data.foreach_get('vector', q); q = q.reshape(-1, 3)
olho = np.abs(np.array(D.objects['olhoE_piv'].matrix_world.translation)); np.savez_compressed(sys.argv[-1], P=P, T=T, L=L, U=U, R=R, olho=olho, cam_lo=q.min(0), cam_hi=q.max(0), ossos=np.array(list(B)), ossos_p=np.array(list(B.values()))); print('CORPO', P.min(0).round(3), P.max(0).round(3), 'olho', olho.round(4), 'uv', U.min(0), U.max(0)); [print('OSSO', b, B[b].round(3)) for b in ('head', 'neck_01', 'spine_03', 'pelvis', 'upperarm_l', 'lowerarm_l', 'hand_l', 'middle_01_l', 'thigh_l', 'calf_l', 'foot_l', 'ball_l')]
# uv da camiseta (o mesmo cálculo do assa_ator.py: frente na metade esquerda, costas na direita)
me = cs.data; lo, hi = q.min(0), q.max(0); e = max(hi[0] - lo[0], hi[2] - lo[2]) * 1.02; U = np.zeros((len(me.loops), 2), np.float32)
for p in me.polygons:
    r = q[list(p.vertices)]; n = np.cross(r[1] - r[0], r[2] - r[0]); m = 0 if n[1] <= 0 else 1
    for l, v in zip(p.loop_indices, p.vertices): x = (q[v, 0] - (lo[0] + hi[0]) / 2) / e; U[l] = (.25 + .5 * m + x * .49 * (1 if m == 0 else -1), .02 + (q[v, 2] - lo[2]) / e * .96)
U.tofile(sys.argv[-1][:-4] + '_uv.bin'); print('UV camiseta', e, lo, hi)
