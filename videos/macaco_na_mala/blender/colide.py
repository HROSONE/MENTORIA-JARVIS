"""Acusa, quadro a quadro, onde a pele do macaco (e as mãos das pessoas) cruza a lataria, o vidro, a tampa e a forração.
uso: blender -b --python colide.py -- cena [passo]      saída: COL cena quadro peça triângulos lugar(no carro)"""
import bpy, sys, os, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/../../sete_dias_sem_dormir/blender']; import estudio as E
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; E.carrega(); f, n = E.CENAS[a[0]]; f(os.environ['CACHE']); D = bpy.data; s = bpy.context.scene; T = {}
def arv(o, ev=None):
    me = (ev or o).data if not ev else ev.to_mesh(); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); return V.reshape(-1, 3), [tuple(p.vertices) for p in me.polygons]
for o in D.objects:
    if o.type == 'MESH' and (o.name in ('carro_m', 'c_mala_m') or o.name.startswith(('f_lado', 'f_fundo', 'f_coluna', 'f_teto', 'f_piso', 'travessa', 'cacho'))): V, F = arv(o); T[o.name] = (o, BVHTree.FromPolygons(V.tolist(), F))
R = D.objects.get('carro_r')
for q_ in range(0, n, int(a[1]) if len(a) > 1 else 2):
    s.frame_set(q_); dg = bpy.context.evaluated_depsgraph_get(); m = D.objects.get('mc_pele')
    if not m: break
    ev = m.evaluated_get(dg); V, F = arv(m, ev); W = np.array(m.matrix_world); V = V @ W[:3, :3].T + W[:3, 3]; C0 = np.array(R.matrix_world.inverted()) if R else np.eye(4)
    for k, (o, b) in T.items():
        I = np.array(o.matrix_world.inverted()); X = V @ I[:3, :3].T + I[:3, 3]; mb = BVHTree.FromPolygons(X.tolist(), F); L = mb.overlap(b)
        if L: c = np.mean([V[F[i][0]] for i, _ in L], 0); c = C0[:3, :3] @ c + C0[:3, 3]; print('COL', a[0], q_, k, len(L), c.round(2).tolist())
