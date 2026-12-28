"""s11 e s12: hospital"""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + '/../../sozinho_no_mundo/blender')
from base import *
@E.cena('gente', 1)
def gente(cache):
    s = estudio(12, 5); luzes(V(0, 0, 1.4), 2, (0, -1))
    for i, n in enumerate(('colega_b', 'professora', 'cientista', 'mendes', 'colega_a')): g = K.Gente(n, (-1.4 + i * .7, 0, 0), 0); g.gravar(0, 0, lambda t: (g.em_pe(t, (-1.4 + i * .7, 0), 0), [g.solto(l) for l in 'lr']))
    E.cam(0, V(0, -4.2, 1.3), V(0, 0, 1.0), 30, 4.2, 8)
def quarto_h(N):
    from cenas_hospital import hospital, glb
    s = hospital(ventilador=False); s['expo'] = .45
    for o in [o for o in D.objects if o.name.startswith(('papel_chao', 'painted_wooden', 'poeira', 'tv', 'braco_tv', 'monitor', 'braco_monitor'))]: D.objects.remove(o, do_unlink=True)
    ml, X = K.cor('branco_mon', (232, 236, 238), .4), 2.35; q.caixa('mon2', (X - .22, -1.02, 1.42), (.10, .42, .32), ml, bisel=.014); K.quadro('mon2t', .36, .26, K.tela('tela_mon', TX + 'monitor.png', 1.2), (X - .272, -1.02, 1.42), (0, 0, -90)); q.tubo('mon2b', [(X, -1.02, 1.42), (X - .17, -1.02, 1.42)], .02, K.cor('cinza_mon', (150, 156, 160), .4))
    K.luz('teto_h1', 'area', (.6, 0, 2.70), 60, (1, .98, .95), (.6, 0, 0), 1.6, reflete=False); return s
def deita(A, N, vira, baixa=0):
    import cenas_hospital as H; from poses import LADOS, Z
    L = H.LEITO; f = lambda t: H.recostado(A, L, t, 0, baixa=baixa, vira=vira(t * 30)); A.gravar(0, N - 1, f, pre=0, segura=0); return L
def gf(H, sg):
    for e in (0, 1):
        g = (sg, sg)[e] if not isinstance(sg, tuple) else sg[e]; n = int(3 * g + 1); k = np.exp(-(np.arange(-n, n + 1) / g) ** 2 / 2); k /= k.sum(); P = np.pad(H, [(n, n) if e == a else (0, 0) for a in (0, 1)], 'edge'); H = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), e, P)
    return H
def lencol(A, x0=.10, x1=1.70, y=.52, folga=.014):
    """lençol azul-claro caído por cima dele: altura do corpo e da cama por raio, depois alisada (tecido esticado de um ponto alto ao outro)"""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); B = []
    for o in [o for o in D.objects if o.type == 'MESH' and not o.hide_render and (o in A.O.values() or o.name.startswith('NurbsCurve'))]: e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); B.append(BVHTree.FromPolygons([o.matrix_world @ v.co for v in m.vertices], [tuple(t.vertices) for t in m.loop_triangles])); e.to_mesh_clear()
    nx, ny = 150, 130; xs, ys = np.linspace(x0, x1, nx), np.linspace(-y, y, ny); H = np.full((nx, ny), .55)
    for i, a in enumerate(xs):
        for j, b in enumerate(ys): z = [h[0].z for t in B for h in [t.ray_cast(V(a, b, 2.0), V(0, 0, -1))] if h[0]]; H[i, j] = max(z) if z else .55
    H += folga; G = H.copy()
    for _ in range(26): G = np.maximum(gf(G, 2.2), H)
    r = np.random.default_rng(4); dob = gf(r.normal(size=(nx, ny)), (9, 2.2)); G = np.maximum(G + dob / np.abs(dob).max() * .006, H); G = gf(G, .7) + .004; yy = np.sign(ys) * np.minimum(np.abs(ys), .50)
    me = D.meshes.new('lencol'); me.from_pydata([(xs[i], yy[j], float(G[i, j]) if abs(ys[j]) < .505 else float(G[i, j]) - .02) for i in range(nx) for j in range(ny)], [], [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]); return q.obj('lencol', me, K.cor('lencol', (150, 198, 232), .85), liso=True)
N11 = n_('s11')
@E.cena('s11', N11)
def s11(cache):
    """de cima, girando: ele na cama e os médicos parados em volta"""
    s = quarto_h(N11); A = homem((1.36, 0, 0), -90, tex=ROSTOS + '/inchado', jaleco=False); incha(A); fala_forma(A, 'incha', [(0, 1.05)]); A.cara(0, eye_left_closure=1, eye_right_closure=1); deita(A, N11, lambda f: 0, -4); A.estado(0, .5, .2); A.ligar(); bpy.context.scene.frame_set(0); lencol(A)
    for i, (n, x, y, g) in enumerate((('professora', 1.00, .98, 0), ('cientista', 1.05, -.98, 180), ('colega_b', .20, -1.0, 160))): B = K.Gente(n, (x, y, 0), g, cores={'roupa': (4.6, 4.8, 5.0, 1.0)} if n == 'colega_b' else {}); B.gravar(0, N11 - 1, lambda t, B=B, x=x, y=y, g=g, i=i: (B.em_pe(t, (x, y), g, frente=6, cabeca=(22, (8, -12, -20)[i] + 5 * math.sin(t * 1.5 + i), 0), vivo=.6), [B.solto(l, abre=9, frente=8, dobra=22) for l in 'lr']))
    camera(N11, lambda u: V(lerp(1.25, .75, sm(u)), lerp(-.12, .10, u), lerp(1.95, 2.62, sai(u))), lambda u: V(lerp(1.62, .95, sm(u)), 0, .8), lambda u: lerp(26, 20, sm(u)), foco=lambda u: lerp(1.0, 1.7, u), ab=8, inclina=lambda u: lerp(20, -14, sm(u)))
N12 = n_('s12')
@E.cena('s12', N12)
def s12(cache):
    """os olhos abrem"""
    s = quarto_h(N12); A = homem((1.36, 0, 0), -90, tex=ROSTOS + '/inchado', jaleco=False); incha(A); fala_forma(A, 'incha', [(0, .42)]); so = pal('s12', 'sobreviveu'); deita(A, N12, lambda f: 0, -4); [A.cara(f, eye_left_closure=e, eye_right_closure=d) for f, e, d in ((0, 1, 1), (so - 5, 1, 1), (so, .45, .05), (N12 - 1, .35, 0))]; caras(A, [(0, x_()) if False else (0, {'mouth_corner_puller': 0}), (so + 4, {'mouth_corner_puller': .1}), (N12 - 1, {'mouth_corner_puller': .6})]); A.estado(0, .4, .2); bpy.context.scene.frame_set(0); c = Vector(A.O['corpo'].matrix_world @ V(0, 0, 0)); ol = (D.objects['olhoE_piv'].matrix_world.translation + D.objects['olhoD_piv'].matrix_world.translation) / 2
    A.olhar(0, V(-.6, -.4, 2.2)); A.ligar(); bpy.context.scene.frame_set(0); lencol(A); camera(N12, lambda u: ol + V(lerp(-.40, -.25, sai(u)), lerp(-.30, -.10, sai(u)), lerp(.26, .32, u)), lambda u: ol + V(-.01, 0, -.035), 46, ab=8, inclina=lambda u: lerp(-14, 4, sai(u)))
