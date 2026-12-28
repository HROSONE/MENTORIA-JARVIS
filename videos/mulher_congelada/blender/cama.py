"""Quarto de hospital e lençol assentado por cima do corpo (vieram do Short do raio, ../../raio_cabeca/blender/cenas_d.py)"""
from base import *
def quarto_h(N):
    from cenas_hospital import hospital, glb
    s = hospital(ventilador=False); s['expo'] = .45
    for o in [o for o in D.objects if o.name.startswith(('papel_chao', 'painted_wooden', 'poeira', 'tv', 'braco_tv', 'monitor', 'braco_monitor'))]: D.objects.remove(o, do_unlink=True)
    ml, X = K.cor('branco_mon', (232, 236, 238), .4), 2.35; q.caixa('mon2', (X - .22, -1.02, 1.42), (.10, .42, .32), ml, bisel=.014); K.quadro('mon2t', .36, .26, K.tela('tela_mon', TX + 'monitor.png', 1.2), (X - .272, -1.02, 1.42), (0, 0, -90)); q.tubo('mon2b', [(X, -1.02, 1.42), (X - .17, -1.02, 1.42)], .02, K.cor('cinza_mon', (150, 156, 160), .4))
    K.luz('teto_h1', 'area', (.6, 0, 2.70), 60, (1, .98, .95), (.6, 0, 0), 1.6, reflete=False); return s
def gf(H, sg):
    for e in (0, 1):
        g = (sg, sg)[e] if not isinstance(sg, tuple) else sg[e]; n = int(3 * g + 1); k = np.exp(-(np.arange(-n, n + 1) / g) ** 2 / 2); k /= k.sum(); P = np.pad(H, [(n, n) if e == a else (0, 0) for a in (0, 1)], 'edge'); H = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), e, P)
    return H
def lencol(A, x0=.10, x1=1.70, y=.52, folga=.014, teto=None):
    """lençol azul-claro caído por cima dele: altura do corpo e da cama por raio, depois alisada (tecido esticado de um ponto alto ao outro)"""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); B = []
    for o in [o for o in D.objects if o.type == 'MESH' and not o.hide_render and (o in A.O.values() or o.name.startswith('NurbsCurve'))]: e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); B.append(BVHTree.FromPolygons([o.matrix_world @ v.co for v in m.vertices], [tuple(t.vertices) for t in m.loop_triangles])); e.to_mesh_clear()
    nx, ny = 150, 130; xs, ys = np.linspace(x0, x1, nx), np.linspace(-y, y, ny); H = np.full((nx, ny), .55)
    for i, a in enumerate(xs):
        for j, b in enumerate(ys): z = [h[0].z for t in B for h in [t.ray_cast(V(a, b, 2.0), V(0, 0, -1))] if h[0]]; H[i, j] = max(z) if z else .55
    if teto: P_ = np.pad(H, 3, 'edge'); H = np.minimum(np.max([P_[3 + i:3 + i + nx, 3 + j:3 + j + ny] for i in range(-3, 4) for j in range(-3, 4)], 0), teto)                                                            # sentada: o lençol passa em volta da cintura em vez de subir no peito
    H += folga; G = H.copy()
    for _ in range(26): G = np.maximum(gf(G, 2.2), H)
    r = np.random.default_rng(4); dob = gf(r.normal(size=(nx, ny)), (9, 2.2)); G = np.maximum(G + dob / np.abs(dob).max() * .006, H); G = gf(G, .7) + .004; yy = np.sign(ys) * np.minimum(np.abs(ys), .50)
    me = D.meshes.new('lencol'); me.from_pydata([(xs[i], yy[j], float(G[i, j]) if abs(ys[j]) < .505 else float(G[i, j]) - .02) for i in range(nx) for j in range(ny)], [], [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]); return q.obj('lencol', me, K.cor('lencol', (150, 198, 232), .85), liso=True)
