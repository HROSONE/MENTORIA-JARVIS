"""Prepara o macaco e o carro do Sketchfab para as cenas: blender -b --python faz_modelos.py -- macaco|carro   (lê $TORRE/sk/glb, grava $TORRE/*.blend)"""
import bpy, bmesh, os, sys, math, numpy as np
from mathutils import Vector, Matrix
W = os.environ.get('TORRE', '/tmp/claude-0/s/667494073717/scratchpad/macaco'); D = bpy.data; qual = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 24; bpy.ops.import_scene.gltf(filepath=f'{W}/{"sk/glb/macaco" if qual == "macaco" else "sk3/glb/combi"}.glb'); vl = bpy.context.view_layer
for o in [o for o in D.objects if 'Icosphere' in o.name]: D.objects.remove(o, do_unlink=True)
def junta(objs, nome):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; vl.objects.active = objs[0]; len(objs) > 1 and bpy.ops.object.join(); objs[0].name = nome; objs[0].data.name = nome; return objs[0]
if qual == 'macaco':
    arm = next(o for o in D.objects if o.type == 'ARMATURE'); arm.animation_data and setattr(arm.animation_data, 'action', None); [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)] if arm.animation_data else 0
    for b in arm.pose.bones: b.matrix_basis = Matrix()
    vl.update(); mw = arm.matrix_world.copy(); arm.parent = None; arm.matrix_world = mw; M = [o for o in D.objects if o.type == 'MESH']
    for m, n in (('Monkey_Fur', 'mc_pelo'), ('Monkey_Skin', 'mc_pele'), ('Monkey_Eyes', 'mc_olho'), ('Monkey_Mouth', 'mc_boca')): o = junta([o for o in D.objects if o.type == 'MESH' and o.data.materials[0].name == m], n); print('JUNTO', n, len(o.data.polygons), [x.type for x in o.modifiers], o.parent and o.parent.name)
    [D.objects.remove(o, do_unlink=True) for o in list(D.objects) if o.type == 'EMPTY']; arm.name = 'mc_arm'; v = D.objects.new('macaco', None); bpy.context.scene.collection.objects.link(v); arm.parent = v
    for a in D.actions: a.name = a.name.replace('_GLTF_created_0', ''); a.use_fake_user = True
    for m in D.materials: print('MAT', m.name, m.blend_method, [(n.type, n.image and n.image.name, n.image and n.image.size[:]) for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'])
    print('ARM', [list(map(lambda x: round(x, 4), l)) for l in arm.matrix_world]); H = arm.data.bones; print('ALTURAS', {n: [round(x, 3) for x in (arm.matrix_world @ next(b for b in H if b.name.startswith(n)).head_local)] for n in ('Pelvis', 'Head', 'Hand.L', 'Foot.L', 'Chest', 'Jaw', 'Eye.L', 'Tail09', 'UpperArm.L', 'Thigh.L')})
else:                                                                                          # perua: frente para -Y, traseira para +Y, rodas no chão, centro na origem
    s = bpy.context.scene; [o.animation_data_clear() for o in D.objects if False]; s.frame_set(0); vl.update(); M = [o for o in D.objects if o.type == 'MESH']; R = Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Translation((-1.35, 0, -.112))
    porta = lambda o: next((p.name for p in (o.parent, o.parent and o.parent.parent, o.parent and o.parent.parent and o.parent.parent.parent) if p and p.name.startswith(('OCT_Door_Front', 'OCT_Door_Rear'))), None); PV = {}
    def comp(k, e):
        l = np.arange(k)
        while True:
            m = np.minimum(l[e[:, 0]], l[e[:, 1]]); n = l.copy(); np.minimum.at(n, e[:, 0], m); np.minimum.at(n, e[:, 1], m); n = n[n]
            if (n == l).all(): u, i = np.unique(l, return_inverse=True); return len(u), i
            l = n
    RD = {f'c_roda_{a}{b}': (sx * .765, y) for a, y in (('f', -1.43), ('t', 1.255)) for b, sx in (('e', 1), ('d', -1))}; G = {}; fora = {}
    for o in M:
        pd = porta(o); pai = o.parent.name if o.parent else ''; mt = o.data.materials[0].name if o.data.materials else ''
        if pd and pd not in PV:
            q_ = next(p for p in (o.parent, o.parent.parent, o.parent.parent.parent) if p and p.name == pd); PV[pd] = R @ q_.matrix_world.translation
        me = o.data.copy(); me.transform(R @ o.matrix_world); n = len(me.vertices); X = np.empty(n * 3); me.vertices.foreach_get('co', X); X = X.reshape(-1, 3); nv = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_start', nv); lv = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', lv)
        if pd: fc = np.array([pd] * len(me.polygons), object)
        else:
            _, iv = np.unique((X / 2e-4).round().astype(int), axis=0, return_inverse=True); iv = iv.ravel(); e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', e); nc, lb = comp(iv.max() + 1, iv[e.reshape(-1, 2)]); c = lb[iv]; gr = {}
            lo = np.full((nc, 3), 9.); hi = -lo; [np.minimum.at(lo[:, k], c, X[:, k]) for k in range(3)]; [np.maximum.at(hi[:, k], c, X[:, k]) for k in range(3)]
            for k in range(nc):
                a, b = lo[k], hi[k]; m = (a + b) / 2; g = 'carro'; w = [n_ for n_, (rx, ry) in RD.items() if math.hypot(m[1] - ry, m[2] - .33) < .32 and max(abs(a[1] - ry), abs(b[1] - ry)) < .36 and abs(abs(m[0]) - .77) < .17 and m[0] * rx > 0 and b[2] < .69]
                if w: g = w[0]
                if a[1] > 1.50 and b[1] > 1.68 and max(-a[0], b[0]) < .612 and a[2] > .53 and 'Trucnk' not in pai: g = 'c_mala'
                if 'Trucnk' in pai and a[2] > 1.0 and b[2] - a[2] < .06 and b[0] - a[0] > .9: g = 'FORA'                    # tampão: o macaco precisa aparecer no vidro de trás
                if pai.startswith(('OCT_CombI_Body.014', 'RZ_znacka')) or (mt.startswith('E_Chrome.011') and max(-a[0], b[0]) < .06 and a[2] > .68 and b[1] < -2.1) or (mt.startswith('e_plastic_Black_gloss') and max(-a[0], b[0]) < .045 and b[1] < -2.1 and .7 < a[2] < .72): g = 'FORA'    # emblemas e placas de fábrica
                gr[k] = g
            fc = np.array([gr[c[lv[l]]] for l in nv], object)
        for g in set(fc):
            if g == 'FORA': fora[pai] = fora.get(pai, 0) + int((fc == g).sum()); continue
            x = me.copy(); bm = bmesh.new(); bm.from_mesh(x); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(fc != g)[0]], context='FACES'); bm.to_mesh(x); bm.free(); ob = D.objects.new(g, x); s.collection.objects.link(ob); G.setdefault(g, []).append(ob)
    print('FORA', fora); velhos = [o for o in D.objects if not any(o in L for L in G.values())]; raiz = D.objects.new('carro_r', None); s.collection.objects.link(raiz); FIM = []
    for g, L in G.items():
        P = np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in L]); lo, hi = P.min(0), P.max(0); c = Vector((0, 0, 0)) if g == 'carro' else Vector((0, 1.56, 1.365)) if g == 'c_mala' else Vector((float((lo[0] + hi[0]) / 2), float((lo[1] + hi[1]) / 2), float((lo[2] + hi[2]) / 2))) if g.startswith('c_roda') else PV[g]
        for o in L:
            for u in list(o.data.uv_layers)[1:]: o.data.uv_layers.remove(u)
            if o.data.uv_layers: o.data.uv_layers[0].name = 'UV'
        nm = {'OCT_Door_Front_L': 'c_porta_fe', 'OCT_Door_Front_R': 'c_porta_fd', 'OCT_Door_Rear_L': 'c_porta_te', 'OCT_Door_Rear_R': 'c_porta_td'}; nome = next((v for k, v in nm.items() if g.startswith(k)), g); o = junta(L, nome + '_m'); o.data.transform(Matrix.Translation(-c)); e = D.objects.new('carro' if g == 'carro' else nome, None); s.collection.objects.link(e); e.parent = raiz; e.location = c; o.parent = e; FIM += [o, e]; print('GRUPO', nome, len(o.data.polygons), 'mats', len(o.data.materials), lo.round(2), hi.round(2), 'pivo', [round(x, 3) for x in c])
    [D.objects.remove(o, do_unlink=True) for o in velhos if o.name in D.objects and o not in FIM and o is not raiz]; [D.actions.remove(a) for a in list(D.actions)]
    for m in list(D.materials):
        if not m.users: D.materials.remove(m); continue
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.node_tree else None; print('MAT', m.name, b and [round(x, 2) for x in b.inputs['Base Color'].default_value[:3]], b and [round(b.inputs[k].default_value, 2) for k in ('Metallic', 'Roughness', 'Alpha')], b and [round(x, 1) for x in b.inputs['Emission Color'].default_value[:3]], b and round(b.inputs['Emission Strength'].default_value, 1), [(n.image.name, n.image.size[:]) for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image])
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'{W}/{qual}.blend', compress=True); print('SALVO', os.path.getsize(f'{W}/{qual}.blend') // 1024, 'KB')
