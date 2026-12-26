"""Roupa de cama do quarto, amassada por simulação de pano (Blender): lençol, travesseiros, colcha com a dobra e a manta.
uso: blender -b --python tecidos.py -- --parte colcha|branco|azul --saida pasta      (cada parte é independente: dá para rodar ao mesmo tempo)
poe(M, pasta) coloca o resultado no quarto."""
import bpy, bmesh, math, sys, os, time, random
import numpy as np
from mathutils import Vector, Matrix, noise
CX0, CX1, CY0, CY1, CZ0, CZ1 = -.632, 1.300, 2.385, 3.295, .31, .53           # colchão
def malha(nome, V, F, UV=None, mi=None):
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in F]); me.update()
    if UV is not None:
        u = me.uv_layers.new(name='UV'); lv = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', lv); u.data.foreach_set('uv', np.asarray(UV, np.float32)[lv].ravel())
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); return o
def colchao(n=(96, 48, 12), r=.045):
    """caixa de cantos redondos com o lençol esticado (vincos rasos saindo dos cantos)."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).x) > .5], cuts=n[0]); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).y) > .5], cuts=n[1]); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).z) > .5], cuts=n[2]); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    S = Vector((CX1 - CX0, CY1 - CY0, CZ1 - CZ0)); c = Vector(((CX0 + CX1) / 2, (CY0 + CY1) / 2, (CZ0 + CZ1) / 2)); uv = bm.loops.layers.uv.new('UV')
    for v in bm.verts:
        p = Vector((v.co.x * S.x, v.co.y * S.y, v.co.z * S.z)); q = Vector([max(-S[i] / 2 + r, min(S[i] / 2 - r, p[i])) for i in range(3)]); d = p - q; p = q + d.normalized() * r if d.length > 1e-6 else p; topo = max(0, p.z / (S.z / 2)) ** 2
        w = Vector((p.x, p.y, 0)); a = .0
        for i, (sx, sy) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))): k = Vector((sx * S.x / 2, sy * S.y / 2, 0)); dd = w - k; ang = math.atan2(dd.y, dd.x); a += math.exp(-dd.length * 3.2) * noise.noise(Vector((ang * 9, dd.length * 1.4, i * 7))) * .010
        p.z += topo * (a + .0035 * noise.noise(Vector((p.x * 2.2, p.y * 7, 1))) + .012 * (1 - (2 * p.x / S.x) ** 4) * (1 - (2 * p.y / S.y) ** 4)); v.co = c + p
    for f in bm.faces:
        f.smooth = True
        for l in f.loops: l[uv].uv = (l.vert.co.x, l.vert.co.y + l.vert.co.z)
    me = bpy.data.meshes.new('colchao'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('colchao', me); bpy.context.scene.collection.objects.link(o); return o
def colide(o, dist=.006, atrito=18): m = o.modifiers.new('c', 'COLLISION'); c = o.collision; c.thickness_outer = dist; c.thickness_inner = .02; c.cloth_friction = atrito; c.use_culling = False; return o
def bloco(c, s): bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = s; bpy.context.view_layer.update(); return o
def moveis(so_cabeceira=False):
    L = [bloco((-.665, 2.84, .60), (.062, .96, .72)), bloco((-.72, 2.84, 1.0), (.10, 1.4, 1.6))]
    if not so_cabeceira: L += [bloco((.33, 2.354, .25), (2.03, .030, .16)), bloco((.33, 3.326, .25), (2.03, .030, .16)), bloco((1.33, 2.84, .25), (.05, .96, .16)), bloco((1.332, 2.37, .17), (.055, .055, .34)), bloco((1.332, 3.31, .17), (.055, .055, .34)), bloco((-.50, 3.72, .30), (.46, .46, .60))]
    for o in L: colide(o, .008, 12)
    return L
def pano(o, massa=.25, tensao=18, flexao=.35, amort=6, qual=9, dist=.007, proprio=True, pressao=0, encolhe=0.0, ar=1.2):
    m = o.modifiers.new('pano', 'CLOTH'); s, c = m.settings, m.collision_settings; s.quality = qual; s.mass = massa; s.air_damping = ar; s.tension_stiffness = s.compression_stiffness = tensao; s.shear_stiffness = tensao * .4; s.bending_stiffness = flexao; s.tension_damping = s.compression_damping = amort; s.shear_damping = amort; s.bending_damping = .6; s.shrink_min = encolhe
    if pressao: s.use_pressure = True; s.uniform_pressure_force = pressao; s.use_pressure_volume = False
    c.use_collision = True; c.distance_min = dist; c.collision_quality = 4; c.use_self_collision = proprio; c.self_distance_min = dist * .9; c.self_friction = 8; return m
def roda(o, n, nome):
    s = bpy.context.scene; s.frame_start, s.frame_end = 1, n; m = o.modifiers['pano']; m.point_cache.frame_start, m.point_cache.frame_end = 1, n; t = time.time()
    for f in range(1, n + 1):
        s.frame_set(f)
        if f % 10 == 0: print(nome, 'quadro', f, round(time.time() - t, 1), 's', flush=True)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); W = np.array(o.matrix_world); V = V @ W[:3, :3].T + W[:3, 3]; e.to_mesh_clear(); return V
def grade(nu, nv): I = lambda i, j: i * (nv + 1) + j; return [(I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1)) for i in range(nu) for j in range(nv)]
def colcha(D):
    """s = ao longo do comprimento, do pé (0) até a barra da dobra; t = de um lado ao outro. Um lado é xadrez, o avesso é branco com a faixa vichy."""
    P, dob, larg, R = 1.60, .47, 1.62, .034; L = P + dob; e = .0165; nu, nv = int(L / e), int(larg / e); V, UV = [], []; x_pe, z0 = 1.60, .60; xd = x_pe - P
    for i in range(nu + 1):
        s = L * i / nu
        for j in range(nv + 1):
            t = larg * j / nv; y = 2.84 - larg / 2 + t
            if s <= P: x, z = x_pe - s, z0
            elif s <= P + math.pi * R: a = (s - P) / R; x, z = xd - R * math.sin(a), z0 + R - R * math.cos(a)
            else: x, z = xd + (s - P - math.pi * R), z0 + 2 * R
            q = noise.noise(Vector((s * 2.2, t * 3.1, 5))) * .010 + noise.noise(Vector((s * 9, t * 9, 9))) * .004; V.append((x, y, z + q)); UV.append((s, t))
    o = malha('colcha', V, grade(nu, nv), UV); colide(colchao((40, 20, 5)), .010, 25); moveis(); m = pano(o, .32, 14, 1.0, 5, 5, .012, True, 0, -.016, 1.5); m.collision_settings.collision_quality = 2; Vf = roda(o, 60, 'colcha'); me = o.data
    np.savez_compressed(f'{D}/colcha.npz', V=Vf.astype(np.float32), F=np.array([p.vertices[:] for p in me.polygons], np.int32)[:, ::-1], UV=np.array(UV, np.float32), P=P, L=L)
    # manta por cima do resultado
    o.modifiers.clear(); me.vertices.foreach_set('co', Vf.ravel()); me.update(); o.matrix_world = Matrix(); colide(o, .020, 30); lx, ly = .47, 1.20; e = .0135; nu, nv = int(lx / e), int(ly / e); topo = float(Vf[(Vf[:, 0] > .55) & (Vf[:, 0] < 1.1), 2].max()) + .05; g = math.radians(-7); V, UV = [], []
    for i in range(nu + 1):
        for j in range(nv + 1): u, v = lx * i / nu - lx / 2, ly * j / nv - ly / 2 - .10; V.append((.83 + u * math.cos(g) - v * math.sin(g), 2.84 + u * math.sin(g) + v * math.cos(g), topo + .006 * noise.noise(Vector((u * 7, v * 7, 2))))); UV.append((lx * i / nu, ly * j / nv))
    b = malha('manta', V, grade(nu, nv), UV); m = pano(b, .40, 16, 1.4, 6, 5, .009, False, 0, -.018, 1.5); m.collision_settings.collision_quality = 3; Vm = roda(b, 58, 'manta'); np.savez_compressed(f'{D}/manta.npz', V=Vm.astype(np.float32), F=np.array([p.vertices[:] for p in b.data.polygons], np.int32), UV=np.array(UV, np.float32))
def travesseiro(D, qual):
    """fronha: dois panos costurados na borda e enchidos com pressão, apoiados na cabeceira."""
    w, h, loc, rot, pr, sem = dict(branco=(.70, .50, (-.36, 2.72, .80), (0, math.radians(-54), math.radians(4)), 5.5, 1), azul=(.47, .47, (-.13, 2.95, .775), (0, math.radians(-48), math.radians(-14)), 6.0, 2))[qual]; e = .0105; nu, nv = int(h / e), int(w / e); r = random.Random(sem); V, UV, F = [], [], []; I = {}
    for c in (0, 1):
        for i in range(nu + 1):
            for j in range(nv + 1):
                b = i in (0, nu) or j in (0, nv)
                if b and c: I[(c, i, j)] = I[(0, i, j)]; continue
                u, v = i / nu, j / nv; I[(c, i, j)] = len(V); q = (0 if b else .012 * (1 if c else -1) * (math.sin(math.pi * u) * math.sin(math.pi * v)) ** .5); V.append(((u - .5) * h, (v - .5) * w, q + .002 * noise.noise(Vector((u * 8 + sem, v * 8, c * 5))))); UV.append((u * h + c * h, v * w))
    for c in (0, 1):
        for i in range(nu):
            for j in range(nv): f = [I[(c, i, j)], I[(c, i + 1, j)], I[(c, i + 1, j + 1)], I[(c, i, j + 1)]]; F.append(f if c else f[::-1])
    o = malha(qual, V, F, UV); o.location = loc; o.rotation_euler = rot; bpy.context.view_layer.update(); colide(colchao((40, 20, 5)), .008, 30); moveis(True)
    if qual == 'azul':                                                               # o branco fica atrás dele: usa o resultado se já existir, senão um calço
        x = bloco((-.41, 2.76, .74), (.16, .62, .42)); x.rotation_euler = (0, math.radians(36), 0); colide(x, .01, 30)
    colide(bloco((-.10 if qual == 'branco' else .085, 2.84, .555), (.03, .95, .05)), .004, 30)
    m = pano(o, .15, 9, .02, 3, 6, .006, False, pr, -.022, 2.5); m.settings.effector_weights.gravity = .12; Vf = roda(o, 46, qual); np.savez_compressed(f'{D}/{qual}.npz', V=Vf.astype(np.float32), F=np.array(F, np.int32), UV=np.array(UV, np.float32))
def poe(M, D, colecao=None, desloca=(0, 0, 0)):
    """coloca o resultado na cena, com espessura e materiais."""
    for q in ('colchao', 'branco', 'azul', 'colcha', 'manta'):
        if q == 'colchao': o = colchao(); o.data.materials.append(M['lencol'])
        else:
            z = np.load(f'{D}/{q}.npz'); F = z['F']; mi = None
            if q == 'colcha':                                                        # material pelo lado: xadrez por fora; avesso branco e faixa vichy
                o = malha(q, z['V'], F, z['UV']); me = o.data; [me.materials.append(M[k]) for k in ('colcha', 'lencol', 'vichy')]; sm = z['UV'][F].mean(1)[:, 0]; L = float(z['L']); idx = np.where(sm > L - .125, 2, 1)
                s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .030; s.offset = 0; s.use_quality_normals = True; s.material_offset = 1; s.use_rim = True; s.material_offset_rim = 0; me.polygons.foreach_set('material_index', np.zeros(len(F), np.int32)); at = me.attributes.new('vichy', 'FLOAT', 'FACE'); at.data.foreach_set('value', (idx == 2).astype(np.float32)); avesso_vichy(M)
            else: o = malha(q, z['V'], F, z['UV']); o.data.materials.append(M[dict(branco='lencol', azul='linho', manta='manta')[q]])
            if q == 'manta': s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .013; s.offset = 0
        o.data.shade_smooth(); b = o.modifiers.new('s', 'SUBSURF'); b.levels = b.render_levels = 1; o.name = 'cama_' + q; o['tom'] = .5; o.location = desloca
        if colecao:
            for c in list(o.users_collection): c.objects.unlink(o)
            colecao.objects.link(o)
def avesso_vichy(M):
    """o avesso da colcha: branco, com a faixa vichy perto da barra (atributo de face)."""
    m = M['lencol'].copy(); m.name = 'colcha_avesso'; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = next(n.image for n in M['vichy'].node_tree.nodes if n.type == 'TEX_IMAGE'); uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UV'; mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / .072, 1 / .072, 1); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'vichy'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = b.inputs['Base Color'].default_value
    nt.links.new(uv.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(at.outputs['Fac'], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color']); me = bpy.data.objects['colcha'].data; me.materials[1] = m; return m
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; a = {A[i][2:]: A[i + 1] for i in range(0, len(A), 2)}; os.makedirs(a['saida'], exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); (colcha(a['saida']) if a['parte'] == 'colcha' else travesseiro(a['saida'], a['parte'])); print('PRONTO', a['parte'])
