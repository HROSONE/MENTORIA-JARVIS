"""Chuva de verdade em malha: riscos que caem, respingos no chão e gotas na água das panelas. Tudo por quadro (malha 'viva')."""
import bpy, math, numpy as np, cenarios as K, quarto as q
D = bpy.data
def _malha(nome, n, mat): me = D.meshes.new(nome); me.vertices.add(n * 4); me.loops.add(n * 4); me.loops.foreach_set('vertex_index', np.arange(n * 4, dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 4, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(n, 4, np.int32)); me.update(calc_edges=True); me.materials.append(mat); o = q.obj(nome, me); o['viva'] = 1; return o
def chuva(centro, forca, n=5200, lado=16, alto=6.5, vel=7.5, vento=(.7, .2), seca=()):
    """forca(t) 0..1 = quanto já chove. centro(t) = (x, y) em volta de onde cai"""
    r = np.random.default_rng(1); m = K.cor('gota', (190, 206, 220), .1); o = _malha('riscos', n, m); U = r.uniform(0, 1, (n, 3)); L_ = r.uniform(.10, .26, n); esp = r.uniform(.0009, .0017, n); a = r.uniform(0, 2 * np.pi, n)
    sp = _malha('respingos', 1500, m); W = r.uniform(0, 1, (1500, 4))
    def f(fr):
        t = fr / 24; k = forca(t); c = centro(t); vx, vy = vento; z = (U[:, 2] * alto - vel * t) % alto; x = (U[:, 0] * lado + vx * (alto - z) / vel - c[0]) % lado - lado / 2 + c[0]; y = (U[:, 1] * lado + vy * (alto - z) / vel - c[1]) % lado - lado / 2 + c[1]; viva = np.arange(n) < n * k; cam = bpy.context.scene.camera; cam = np.array(cam.matrix_world.translation) if cam else np.array([0, 0, 99.]); viva &= (x - cam[0]) ** 2 + (y - cam[1]) ** 2 > 1.7 ** 2; z = np.where(viva, z, -50); d = np.array([-vx / vel, -vy / vel, 1.]); T = np.stack([np.cos(a), np.sin(a), 0 * a], 1) * esp[:, None]; P = np.stack([x, y, z], 1); Q = np.stack([P - T, P + T, P + T + d * L_[:, None], P - T + d * L_[:, None]], 1); o.data.vertices.foreach_set('co', Q.astype('f4').ravel()); o.data.update()
        i = np.floor(t * 9 + W[:, 2]).astype(int); u = (t * 9 + W[:, 2]) % 1; h = np.modf(np.sin(i * 12.9898 + W[:, 0] * 78.233 * 6) * 43758.5453)[0]; g = np.modf(np.sin(i * 39.346 + W[:, 1] * 11.135 * 9) * 24634.6345)[0]; x = c[0] + h * lado * .45; y = c[1] + g * lado * .45; s = .004 + .016 * u; hz = .026 * np.sin(np.pi * u) * (.5 + W[:, 3]); v = np.arange(1500) < 1500 * k; b = W[:, 3] * np.pi; dx, dy = np.cos(b) * s, np.sin(b) * s; z0 = np.where(v, .004, -50.); Q = np.stack([np.stack([x - dx * .4, y - dy * .4, z0], 1), np.stack([x + dx * .4, y + dy * .4, z0], 1), np.stack([x + dx, y + dy, z0 + hz], 1), np.stack([x - dx, y - dy, z0 + hz], 1)], 1); sp.data.vertices.foreach_set('co', Q.astype('f4').ravel()); sp.data.update()
    K.por_quadro(f); return o
def molha(*nomes, r=.10):
    for n in nomes:
        b = D.materials[n].node_tree.nodes['Principled BSDF']
        for l in list(D.materials[n].node_tree.links):
            if l.to_socket == b.inputs['Roughness']: D.materials[n].node_tree.links.remove(l)
        b.inputs['Roughness'].default_value = r + .12; b.inputs['Coat Weight'].default_value = .85; b.inputs['Coat Roughness'].default_value = r
def agua(raio, loc, seg=36, aneis=22, gotas=(), nome='agua'):
    """disco de água com ondas que saem de cada gota: gotas = [(t, dx, dy)]"""
    A = np.linspace(0, 2 * np.pi, seg, endpoint=False); Rr = np.linspace(0, raio, aneis); P = np.array([[0, 0, 0]] + [(r * math.cos(a), r * math.sin(a), 0) for r in Rr[1:] for a in A], float); F = [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)] + [(1 + (j - 1) * seg + k, 1 + j * seg + k, 1 + j * seg + (k + 1) % seg, 1 + (j - 1) * seg + (k + 1) % seg) for j in range(1, aneis - 1) for k in range(seg)]
    m = K.cor('agua_c', (74, 92, 100), .03); me = D.meshes.new(nome); me.from_pydata([tuple(p) for p in P + np.array(loc)], [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(m); o = q.obj(nome, me); o['viva'] = 1
    def f(fr):
        t = fr / 24; z = np.zeros(len(P))
        for t0, dx, dy in gotas:
            u = t - t0
            if 0 < u < 1.6: d = np.hypot(P[:, 0] - dx, P[:, 1] - dy); z += .0032 * np.exp(-2.6 * u) * np.sin(2 * np.pi * (d - .34 * u) / .035) * (d < .34 * u + .01) * np.exp(-d * 7)
        o.data.vertices.foreach_set('co', (P + np.stack([0 * z, 0 * z, z], 1) + np.array(loc)).astype('f4').ravel()); o.data.update()
    K.por_quadro(f); return o
