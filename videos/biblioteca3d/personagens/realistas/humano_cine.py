# HUMANO DE CINEMA (Blender Cycles): pega o GLB de um personagem (criar.py) e monta a versão realista para render na placa (Colab) ou em retrato.
#   etapa 1 (--montar x.blend): pose, camiseta com DOBRAS por simulação de tecido, olhos com íris HD e córnea, cabelo em mechas fio a fio,
#                               sobrancelha fio a fio, penugem do rosto, pele com sangue/poros/óleo.
#   etapa 2 (--abrir x.blend --vista rosto|tresq|corpo --saida x.png [--amostras --larg --alt --threads]): luz de um quarto real (HDRI) e render.
import bpy, bmesh, sys, os, json, math, hashlib, numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.kdtree import KDTree
A = sys.argv[sys.argv.index('--') + 1:]
def arg(n, d=None): return A[A.index('--' + n) + 1] if '--' + n in A else d
import time; T0 = time.time(); diz = lambda *a: print(f'[{time.time()-T0:5.1f}s]', *a, flush=True)
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
link = lambda o: (bpy.context.scene.collection.objects.link(o), o)[1]
def nos(m): m.use_nodes = True; return m.node_tree, next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def avaliada(ob):                                                             # malha final (pose + expressão) em coordenadas do mundo
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(ob.matrix_world); return me
def co_de(me): c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', c); return c.reshape(-1, 3)

def montar():
    from mh import corpo, medidas_cabeca
    FICHA = json.load(open(arg('ficha'))); D = arg('dados'); rng = np.random.default_rng(4)
    bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene; cena.render.fps = 24
    bpy.ops.import_scene.gltf(filepath=arg('glb')); arm = next(o for o in cena.objects if o.type == 'ARMATURE')
    for o in [o for o in cena.objects if o.type == 'MESH' and o.name.split('.')[0] in ('cabelo', 'Icosphere')]: bpy.data.objects.remove(o)
    O = {o.name.split('.')[0]: o for o in cena.objects if o.type == 'MESH'}
    V, VT, F, G, gr = corpo(D, FICHA['corpo']); base = lambda p: np.stack([p[..., 0] * .1, -p[..., 2] * .1, p[..., 1] * .1], -1); B = base(V); zmin = B[sorted(gr['body'])][:, 2].min(); B[:, 2] -= zmin; mundo = lambda p: base(p) - np.array([0, 0, zmin])
    # expressões naturais: sorriso SEM apertar boca, sobrancelha relaxada (levemente erguida) e cabeça nivelada. Nada de cantos puxados com olhar por baixo (fica cara de vilão)
    ROSTOS = {'calmo': {"mouth-corner-puller": 0.12, "eyebrows-left-inner-up": 0.16, "eyebrows-right-inner-up": 0.16},
              'simpatico': {"mouth-corner-puller": 0.43, "mouth-retraction": 0.08, "eye-left-slit": 0.14, "eye-right-slit": 0.14, "eyebrows-left-inner-up": 0.10, "eyebrows-right-inner-up": 0.10, "eyebrows-left-up": 0.16, "eyebrows-right-up": 0.14},
              'surpreso': {"mouth-open": 0.22, "eyebrows-left-up": 0.70, "eyebrows-right-up": 0.62, "eye-left-opened-up": 0.35, "eye-right-opened-up": 0.35},
              'sono': {"eye-left-closure": 0.50, "eye-right-closure": 0.50, "eyebrows-left-up": 0.22, "eyebrows-right-up": 0.22, "eyebrows-left-inner-up": 0.15, "eyebrows-right-inner-up": 0.15}}
    EXP = ROSTOS[arg('expressao', 'calmo')] if arg('expressao', 'calmo') in ROSTOS else json.loads(arg('expressao'))
    for o in O.values():
        k = o.data.shape_keys.key_blocks if o.data.shape_keys else {}
        for n, v in EXP.items():
            if n in k: k[n].value = v
    # ---- ossos de torção do antebraço: a palma gira sem amassar o cotovelo nem o punho (o giro cresce do cotovelo até a mão)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT'); ebs = arm.data.edit_bones
    for l in 'lr':
        for n in '12': e = ebs.new(f'lowerarm_tw{n}_{l}'); b0 = ebs['lowerarm_' + l]; e.head, e.tail, e.roll = b0.head, b0.tail, b0.roll; e.parent = b0; e.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT'); MA = np.array(arm.matrix_world); osso0 = lambda n: MA[:3, :3] @ np.array(arm.data.bones[n].head_local) + MA[:3, 3]
    ob = O['corpo']; r_ = co_de(ob.data) @ np.array(ob.matrix_world)[:3, :3].T + np.array(ob.matrix_world)[:3, 3]
    for l in 'lr':
        c_, h_ = osso0('lowerarm_' + l), osso0('hand_' + l); ax = h_ - c_; t_ = np.clip(((r_ - c_) @ ax / (ax @ ax) - 0.06) / 0.86, 0, 1); g0 = ob.vertex_groups['lowerarm_' + l]; g1, g2 = [ob.vertex_groups.new(name=f'lowerarm_tw{n}_{l}') for n in '12']
        for v in ob.data.vertices:
            w = next((g.weight for g in v.groups if g.group == g0.index), 0)
            if w > 0: t = t_[v.index]; g0.add([v.index], w * max(0, 1 - 2 * t), 'REPLACE'); g1.add([v.index], w * (1 - abs(2 * t - 1)), 'REPLACE'); g2.add([v.index], w * max(0, 2 * t - 1), 'REPLACE')
    for m in ob.modifiers:
        if m.type == 'ARMATURE': m.use_deform_preserve_volume = True               # sem isso o cotovelo e o ombro murcham ao dobrar
    # ---- pose: quadro 1 = repouso; quadro 26 = pose final (a camiseta cai em cima)
    # ATENÇÃO: no repouso do MakeHuman o cotovelo já está dobrado uns 45 graus para a frente. Somar giros em cima disso deixa o antebraço na horizontal ("zumbi").
    # Por isso cada osso recebe uma DIREÇÃO no mundo, e o cotovelo recebe o ângulo final.
    pb = arm.pose.bones
    for b in pb: b.rotation_mode = 'QUATERNION'; b.keyframe_insert('rotation_quaternion', frame=1); b.keyframe_insert('location', frame=1)
    up = bpy.context.view_layer.update
    def P(o): up(); return (arm.matrix_world @ pb[o].matrix).translation.copy()
    def girar(o, eixo, g):
        up(); M = arm.matrix_world @ pb[o].matrix; c = M.translation.copy(); pb[o].matrix = arm.matrix_world.inverted() @ (Matrix.Translation(c) @ Matrix.Rotation(math.radians(g), 4, Vector(eixo)) @ Matrix.Translation(-c) @ M); up()
    def mover(o, v): up(); pb[o].matrix = arm.matrix_world.inverted() @ (Matrix.Translation(Vector(v)) @ arm.matrix_world @ pb[o].matrix); up()
    dir_ = lambda a, b: (P(b) - P(a)).normalized()
    def rumo(o, filho, d, f=1.0): q = dir_(o, filho).rotation_difference(Vector(d).normalized()); girar(o, q.axis, math.degrees(q.angle) * f)
    def em_volta(eixo, de, para): de, para = (de - eixo * de.dot(eixo)).normalized(), (para - eixo * para.dot(eixo)).normalized(); return math.degrees(math.atan2(de.cross(para).dot(eixo), de.dot(para)))
    pe0 = {l: (arm.matrix_world @ pb['foot_' + l].matrix).copy() for l in 'lr'}
    # quadril: o peso cai na perna esquerda, a direita descansa (ninguém fica parado em pé feito boneco)
    mover('pelvis', (0.010, 0, -0.009)); girar('pelvis', (0, 1, 0), -1.8); girar('pelvis', (0, 0, 1), 3); girar('spine_01', (0, 1, 0), 1.6); girar('spine_02', (0, 1, 0), 1.0); girar('spine_03', (0, 0, 1), -5)
    for l, alvo_p, polo, giro_p in (('l', (0.078, 0.004), (0.10, -1, 0), 8), ('r', (-0.118, -0.040), (-0.30, -1, 0), -17)):
        H_, K_, A_ = P('thigh_' + l), P('calf_' + l), P('foot_' + l); L1, L2 = (K_ - H_).length, (A_ - K_).length; T_ = Vector((alvo_p[0], pe0[l].translation.y + alvo_p[1], pe0[l].translation.z)); D_ = T_ - H_; d = min(D_.length, (L1 + L2) * 0.9995); D_.normalize()
        a_ = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)))); pl = Vector(polo); pl = (pl - D_ * pl.dot(D_)).normalized(); rumo('thigh_' + l, 'calf_' + l, D_ * math.cos(a_) + pl * math.sin(a_)); rumo('calf_' + l, 'foot_' + l, T_ - P('calf_' + l))
        up(); M = Matrix.Rotation(math.radians(giro_p), 4, 'Z') @ pe0[l]; M.translation = (arm.matrix_world @ pb['foot_' + l].matrix).translation; pb['foot_' + l].matrix = arm.matrix_world.inverted() @ M; up()
    # braços: ombro solto, braço quase na vertical, cotovelo levemente dobrado, palma para a coxa, dedos meio fechados. Os dois lados são diferentes
    BR = json.loads(arg('bracos', '{"l": [9, 4, 13, 3], "r": [9, -3, 10, 3]}'))          # [abre, frente, dobra do cotovelo, afasta o antebraço] em graus
    for l in 'lr':
        sx = 1 if P('hand_' + l).x > 0 else -1; ab, fr_b, cot, afa = BR[l]; ab, fr_b = math.radians(ab), math.radians(fr_b); girar('clavicle_' + l, (0, 1, 0), sx * 3)
        rumo('upperarm_' + l, 'lowerarm_' + l, (sx * math.sin(ab), -math.sin(fr_b), -math.cos(ab) * math.cos(fr_b))); u = dir_('upperarm_' + l, 'lowerarm_' + l)
        girar('upperarm_' + l, u, em_volta(u, dir_('lowerarm_' + l, 'hand_' + l), Vector((-sx * 0.12, -1, 0)))); f = dir_('lowerarm_' + l, 'hand_' + l); girar('lowerarm_' + l, u.cross(f).normalized(), -(math.degrees(u.angle(f)) - cot)); girar('lowerarm_' + l, (0, 1, 0), -sx * afa)
        ei = dir_('lowerarm_' + l, 'hand_' + l); g = em_volta(ei, P('index_01_' + l) - P('pinky_01_' + l), Vector((-sx * 0.38, -1, 0)))
        girar(f'lowerarm_tw1_{l}', ei, g / 2); girar(f'lowerarm_tw2_{l}', ei, g); girar('hand_' + l, ei, g)
        rumo('hand_' + l, 'middle_01_' + l, ei + Vector((-sx * 0.05, 0.04, -0.25))); m_ = dir_('hand_' + l, 'middle_01_' + l); lado = (P('index_01_' + l) - P('pinky_01_' + l)).normalized(); palma = m_.cross(lado).normalized(); palma = palma if palma.dot(Vector((-sx, 0, 0))) > 0 else -palma
        md = dir_('middle_01_' + l, 'middle_02_' + l)
        for k_ in ('index', 'ring', 'pinky'): rumo(f'{k_}_01_{l}', f'{k_}_02_{l}', dir_(f'{k_}_01_{l}', f'{k_}_02_{l}').lerp(md, 0.55))
        ex = m_.cross(palma).normalized()                                                    # girar em volta de ex leva a ponta do dedo para a palma
        for k_, gs in (('index', (10, 16, 10)), ('middle', (15, 20, 12)), ('ring', (19, 23, 14)), ('pinky', (22, 25, 15))):
            for q, g_ in zip('123', gs): girar(f'{k_}_0{q}_{l}', ex, g_ * float(arg('dedos', 1)))
        rumo('thumb_01_' + l, 'thumb_02_' + l, m_ * 0.80 + lado * 0.52 + palma * 0.30, 0.85); rumo('thumb_02_' + l, 'thumb_03_' + l, m_ * 0.95 + lado * 0.22 + palma * 0.22, 0.8)
        f = dir_('lowerarm_' + l, 'hand_' + l); print('BRACO', l, 'cotovelo', round(math.degrees(dir_('upperarm_' + l, 'lowerarm_' + l).angle(f))), 'antebraço da vertical', round(math.degrees(f.angle(Vector((0, 0, -1))))), 'punho', round(math.degrees(f.angle(dir_('hand_' + l, 'middle_01_' + l)))), 'giro da palma', round(g))
    girar('head', (0, 1, 0), 3); girar('head', (0, 0, 1), -3); girar('head', (1, 0, 0), float(arg('cabeca', -2)))
    for b in pb: b.keyframe_insert('rotation_quaternion', frame=26); b.keyframe_insert('location', frame=26)
    # ---- camiseta: separa da calça, solda, subdivide e simula sobre o corpo inteiro
    rp = O['roupa']; me = rp.data; uv = me.uv_layers[0].data; cam_f = np.array([np.mean([uv[i].uv[1] for i in p.loop_indices]) > 0.596 for p in me.polygons])
    def parte(nome, quer):
        o = rp.copy(); o.data = rp.data.copy(); o.name = nome; link(o); o.shape_key_clear() if o.data.shape_keys else None; bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if cam_f[f.index] != quer], context='FACES'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free(); return o
    calca, camisa = parte('calca', False), parte('camisa', True); bpy.data.objects.remove(rp); O['calca'] = calca
    fc = [vs for (vs, _), g in zip(F, G) if g == 'body']; usados = sorted(set(i for f in fc for i in f)); mapa = {v: i for i, v in enumerate(usados)}
    mc = bpy.data.meshes.new('colisor'); mc.from_pydata(B[usados].tolist(), [], [[mapa[i] for i in f] for f in fc]); col = link(bpy.data.objects.new('colisor', mc))
    for osso, lst in json.load(open(os.path.join(D, 'rigs/standard/weights.game_engine.json')))['weights'].items():
        vg = col.vertex_groups.new(name=osso)
        for vi, w in lst:
            if vi in mapa: vg.add([mapa[vi]], w, 'REPLACE')
    m = col.modifiers.new('rig', 'ARMATURE'); m.object = arm
    for o, e in ((col, 0.0035), (calca, 0.002)): m = o.modifiers.new('col', 'COLLISION'); o.collision.thickness_outer = e; o.collision.cloth_friction = 8; o.collision.damping = 0.5
    bpy.context.view_layer.objects.active = camisa
    for mm in list(camisa.modifiers): 
        if mm.type != 'ARMATURE': camisa.modifiers.remove(mm)
    cena.frame_set(1); mw = avaliada(camisa); cs = link(bpy.data.objects.new('camiseta', mw)); bpy.data.objects.remove(camisa)
    vg = cs.vertex_groups.new(name='gola'); c0 = co_de(mw); topo = c0[:, 2].max(); pesc = c0[:, 2] > topo - 0.028; [vg.add([int(i)], 1.0, 'REPLACE') for i in np.where(pesc)[0]]
    s = cs.modifiers.new('sub', 'SUBSURF'); s.levels = s.render_levels = 1; bpy.context.view_layer.objects.active = cs; bpy.ops.object.modifier_apply(modifier='sub')
    # barra da manga reta: o corte da malha sai em zigue-zague; cada contorno de manga vai para um plano perpendicular ao braço, e os dois anéis vizinhos acompanham
    bmh = bmesh.new(); bmh.from_mesh(cs.data); bmh.verts.ensure_lookup_table(); resto = {v for e in bmh.edges if e.is_boundary for v in e.verts}
    while resto:
        pilha, laco = [resto.pop()], []
        while pilha:
            v = pilha.pop(); laco.append(v)
            for e in v.link_edges:
                o = e.other_vert(v)
                if e.is_boundary and o in resto: resto.discard(o); pilha.append(o)
        c_ = sum((v.co for v in laco), Vector()) / len(laco); l = 'l' if c_.x > 0 else 'r'; o_, c2 = Vector(osso0('upperarm_' + l)), Vector(osso0('lowerarm_' + l)); ax = (c2 - o_).normalized()
        if len(laco) < 8 or (c_ - o_ - ax * (c_ - o_).dot(ax)).length > 0.05 or not 0.03 < (c_ - o_).dot(ax) < 0.30: continue
        alt_ = [(v.co - o_).dot(ax) for v in laco]; lim_ = max(alt_) - 0.004; fixos = set(laco)
        for v, h_ in zip(laco, alt_): v.co += ax * (lim_ - h_)
        anel, ja = set(laco), set(laco)
        viz = []
        for q in range(4): anel = {o for v in anel for e in v.link_edges for o in [e.other_vert(v)] if o not in ja}; ja |= anel; viz += list(anel)
        for q in range(30):
            novo_ = {v: sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) for v in viz}
            for v, n_ in novo_.items(): v.co = v.co.lerp(v.co + ax * (n_ - v.co).dot(ax), 0.7)
        diz('MANGA', l, len(laco), 'desnível antes', round((max(alt_) - min(alt_)) * 1000), 'mm')
    bmh.to_mesh(cs.data); bmh.free(); cs.data.update()
    CX = arg('camiseta'); cena.frame_set(46); sig = hashlib.md5(np.round(co_de(avaliada(col))[::40], 4).tobytes()).hexdigest(); cena.frame_set(1); pronta = CX and os.path.exists(CX) and os.path.exists(CX + '.sig') and open(CX + '.sig').read() == sig and len(np.load(CX)) == len(cs.data.vertices)
    if not pronta:
        c = cs.modifiers.new('pano', 'CLOTH'); st = c.settings; st.quality = 5; st.mass = 0.18; st.tension_stiffness = st.compression_stiffness = 14; st.shear_stiffness = 6; st.bending_stiffness = 0.12; st.tension_damping = 6; st.air_damping = 1.5; st.use_sewing_springs = False; st.shrink_min = -0.02
        bmh = bmesh.new(); bmh.from_mesh(cs.data); borda_ = {v.index for e in bmh.edges if e.is_boundary for v in e.verts}; anel = {o.index for v in bmh.verts if v.index in borda_ for e in v.link_edges for o in e.verts}; bmh.free(); vb = cs.vertex_groups.new(name='bainha'); vb.add(list(anel - borda_), 0.6, 'REPLACE'); vb.add(list(borda_), 1.0, 'REPLACE')
        st.vertex_group_bending = 'bainha'; st.bending_stiffness_max = 6; st.vertex_group_structural_stiffness = 'bainha'; st.tension_stiffness_max = 45; st.compression_stiffness_max = 45
        c.collision_settings.collision_quality = 2; c.collision_settings.distance_min = 0.002; c.collision_settings.use_self_collision = False; c.point_cache.frame_start = 1; c.point_cache.frame_end = 46
        diz('simulando', len(mw.vertices), len(cs.data.vertices))
        for q in range(1, 47): cena.frame_set(q)
    cena.frame_set(46); mf = avaliada(cs)
    if pronta: mf.vertices.foreach_set('co', np.load(CX).ravel()); mf.update()
    elif CX: np.save(CX, co_de(mf)); open(CX + '.sig', 'w').write(sig)
    bpy.data.objects.remove(cs); bpy.data.objects.remove(col); camiseta = link(bpy.data.objects.new('camiseta', mf)); [setattr(p, 'use_smooth', True) for p in mf.polygons]; diz('CAMISETA', len(mf.vertices))
    so = camiseta.modifiers.new('esp', 'SOLIDIFY'); so.thickness = 0.0016; so.offset = 1; s = camiseta.modifiers.new('sub', 'SUBSURF'); s.levels = 0; s.render_levels = 2
    cena.frame_set(46)
    for o in list(calca.modifiers): 
        if o.type == 'COLLISION': calca.modifiers.remove(o)
    CIL0 = avaliada(O['cilios']); cl = O['cilios']; zc = co_de(cl.data); bm = bmesh.new(); bm.from_mesh(cl.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); ilhas = []; vistos = set()
    for v in bm.verts:
        if v in vistos: continue
        pilha, il = [v], []; vistos.add(v)
        while pilha: a = pilha.pop(); il.append(a); [(vistos.add(o), pilha.append(o)) for e in a.link_edges for o in [e.other_vert(a)] if o not in vistos]
        ilhas.append(il)
    alt_ = [np.mean([v.co.z for v in il]) for il in ilhas]; meio = (max(alt_) + min(alt_)) / 2; print('CILIOS ilhas', len(ilhas), [round(x, 4) for x in alt_]); bmesh.ops.delete(bm, geom=[v for il, h in zip(ilhas, alt_) if h < meio for v in il], context='VERTS') if max(alt_) - min(alt_) > 0.002 else None; bm.to_mesh(cl.data); bm.free()
    # ---- braços: não podem encostar nem atravessar a roupa (regra do dono)
    from mathutils.bvhtree import BVHTree
    cv_ = avaliada(O['corpo']); nomes = {g.index: g.name for g in O['corpo'].vertex_groups}
    for l in 'lr':
        dono = {v.index: nomes[max(v.groups, key=lambda g: g.weight).group] for v in O['corpo'].data.vertices if len(v.groups)}; idx = [i for i, n in dono.items() if n.endswith('_' + l) and any(k in n for k in ('lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky'))]; pior, onde = 9, ''
        for alvo_ in (mf, avaliada(calca)):
            bv = BVHTree.FromPolygons([v.co.copy() for v in alvo_.vertices], [list(p.vertices) for p in alvo_.polygons])
            for i in idx: q_ = cv_.vertices[i].co; dd = bv.find_nearest(q_)[3]; dd = -dd if bv.ray_cast(q_, Vector((1 if l == 'l' else -1, 0, 0)), 0.3)[0] else dd; pior, onde = (dd, dono[i] + ' x ' + alvo_.name) if dd < pior else (pior, onde)
        diz(f'FOLGA braço {l}: {pior*100:.1f} cm', onde, 'OK' if pior > 0.012 else 'ENCOSTA/ATRAVESSA')
    # ---- costura da camiseta: pesponto duplo nas emendas do molde (borda das ilhas do UV) e na barra
    bmc = bmesh.new(); bmc.from_mesh(mf); luv = bmc.loops.layers.uv.active; bmc.normal_update(); em = []
    for e in bmc.edges:
        if e.is_boundary: em.append((e, 'barra')); continue
        if len(e.link_loops) != 2: continue
        a_, b_ = e.link_loops; ua = {a_.vert: a_[luv].uv, a_.link_loop_next.vert: a_.link_loop_next[luv].uv}; ub = {b_.vert: b_[luv].uv, b_.link_loop_next.vert: b_.link_loop_next[luv].uv}
        if any((ua[v] - ub[v]).length > 1e-4 for v in e.verts): em.append((e, 'emenda'))
    LINHA = []
    for e, tipo in em:
        p0, p1 = e.verts[0].co, e.verts[1].co; dv = p1 - p0; tam = dv.length
        if tam < 1e-5: continue
        for f_ in e.link_faces:
            lat = f_.calc_center_median() - (p0 + p1) / 2; lat -= dv * lat.dot(dv) / dv.length_squared
            if lat.length < 1e-6: continue
            lat.normalize(); d0 = 0.0022 if tipo == 'emenda' else 0.0135; nq = max(1, round(tam / 0.0031))
            for k_ in range(nq): u0, u1 = (k_ + 0.12) / nq, (k_ + 0.80) / nq; LINHA.append([p0 + dv * (u0 + (u1 - u0) * w) + lat * d0 + f_.normal * 0.0035 for w in (0, 0.33, 0.67, 1)])
    s.levels = 2; mr = avaliada(camiseta); s.levels = 0; bvc = BVHTree.FromPolygons([v.co.copy() for v in mr.vertices], [list(p.vertices) for p in mr.polygons])   # assenta a linha na superfície final
    for pt in LINHA:
        for k_, w in enumerate((0.0, 0.00022, 0.00022, 0.0)): lo, no_, _, _ = bvc.find_nearest(pt[k_] + (pt[k_] - pt[k_]) ); pt[k_] = lo + no_ * w
    bmc.free(); diz('COSTURA arestas', len(em), 'pontos', len(LINHA))
    # ---- medidas do rosto
    OM, kk, Ch, orelhas = medidas_cabeca(V, gr, F, G); OM = np.asarray(OM); oe = np.array(orelhas); cabo = arm.matrix_world @ pb['head'].matrix; X = np.array(cabo @ (arm.matrix_world @ arm.data.bones['head'].matrix_local).inverted())
    segue = lambda p: p @ X[:3, :3].T + X[:3, 3]
    # ---- pele: posição de repouso (textura não escorrega) e mapa de sangue (nariz, bochechas, orelhas, pálpebras, queixo, dedos)
    cp = O['corpo']; rest = co_de(cp.data) @ np.array(cp.matrix_world)[:3, :3].T + np.array(cp.matrix_world)[:3, 3]; ob_ = np.stack([rest[:, 0], rest[:, 2] + zmin, -rest[:, 1]], 1) * 10
    q = (ob_ - OM) / kk; g = lambda c, r: np.exp(-(((q - np.array(c)) / np.array(r)) ** 2).sum(1)); sx = np.abs(q[:, 0]); q2 = q.copy(); q2[:, 0] = sx; g2 = lambda c, r: np.exp(-(((q2 - np.array(c)) / np.array(r)) ** 2).sum(1))
    sang = 0.45 * g2((0.42, -0.42, 0.0), (0.24, 0.20, 0.45)) + 0.32 * g((0, -0.42, 0.30), (0.14, 0.12, 0.2)) + 0.35 * g((0, -1.02, 0.1), (0.18, 0.12, 0.3)) + 0.45 * np.clip(1 - np.min([np.linalg.norm(ob_ - o, axis=1) for o in oe], 0) / (0.32 * kk), 0, 1) + 0.35 * g2((0.31, -0.13, 0.0), (0.20, 0.06, 0.3))
    maos = [np.array(arm.matrix_world @ arm.data.bones[f'{d}_02_{l}'].head_local) for l in 'lr' for d in ('index', 'middle', 'ring', 'pinky')]; sang += 0.5 * np.clip(1 - np.min([np.linalg.norm(rest - m, axis=1) for m in maos], 0) / 0.02, 0, 1)
    at = cp.data.attributes.new('sangue', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.clip(sang, 0, 1).astype(np.float32)); at = cp.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', rest.astype(np.float32).ravel())
    for o, n in ((cp, 2), (calca, 1), (O['sapatos'], 1), (O['dentes'], 1)): s = o.modifiers.new('sub', 'SUBSURF'); s.levels = 0; s.render_levels = n
    for o in cena.objects:
        if o.type == 'MESH': [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    # ---- câmera (antes dos olhos: ele olha para ela)
    olho_w = segue(mundo(OM[None]))[0]; z = olho_w[2]; alt = 1.0
    ox, oy = float(olho_w[0]), float(olho_w[1])
    VIS = {'rosto': ((ox - 0.22, -1.22, z + 0.02), (ox, oy, z - 0.035), 90, 2.8), 'tresq': ((ox + 0.92, -0.98, z + 0.03), (ox + 0.015, oy + 0.03, z - 0.045), 90, 2.8), 'corpo': ((-0.55, -3.7, 1.0), (0, 0, z * 0.53), 68, 4.0), 'lado': ((-2.75, -2.55, 1.05), (0, -0.02, z * 0.53), 68, 4.0)}
    olho_v = Vector([float(x) for x in olho_w]); cena['vistas'] = json.dumps(VIS); cena['olho'] = [float(x) for x in olho_w]; alvo = olho_v + (Vector(VIS['rosto'][0]) - olho_v) * 3.2; alvo.x += 0.0   # mira além da câmera: olhos quase paralelos (convergir de perto deixa vesgo)
    diz('olhos')
    # ---- olhos: globo com íris funda, córnea e filete de lágrima; os dois miram a câmera
    W_, H_ = 2048, 2048; rr = np.random.default_rng(9); y = np.linspace(0, 1, H_)[:, None]; t = np.linspace(0, 2 * np.pi, W_, endpoint=False)[None]
    i0, i1 = 0.062, 0.160; k = np.clip((y - i0) / (i1 - i0), 0, 1); fib = sum(np.sin(t * n + rr.uniform(0, 6.28) + rr.uniform(-2, 2) * k * 3) * rr.uniform(0.4, 1) for n in rr.integers(28, 170, 26)) / 9
    ir = np.array(FICHA['olhos']); dentro = np.array([0.24, 0.115, 0.045]); fora = ir * 0.72; base_i = (dentro * np.exp(-((k - 0.18) / 0.22) ** 2)[..., None] * 0.9 + ir * np.exp(-((k - 0.55) / 0.35) ** 2)[..., None] * 0.95 + fora * (k[..., None] * 0.6)); im = base_i * (0.80 + 0.42 * fib[..., None]) * (1 - 0.72 * np.clip((k - 0.78) / 0.22, 0, 1) ** 1.6)[..., None]
    veia = np.zeros((H_, W_)); 
    for _ in range(46):
        x0, yy, dx = rr.uniform(0, W_), rr.uniform(0.40, 0.5) * H_, 0.0
        while yy > rr.uniform(0.17, 0.30) * H_: yy -= 2; dx += rr.normal(0, 0.35); dx *= 0.97; x0 += dx; veia[int(yy), int(x0) % W_] = 1; veia[int(yy), int(x0 + 1) % W_] = 0.7
    esc = np.array([0.80, 0.745, 0.71]) * (1 - 0.10 * np.clip((y - 0.2) / 0.2, 0, 1))[..., None]; esc = np.broadcast_to(esc, (H_, W_, 3)) * (1 - veia[..., None] * np.array([0.10, 0.42, 0.42])); lim = np.clip((y - (i1 - 0.010)) / 0.022, 0, 1); lim = (lim * lim * (3 - 2 * lim))[..., None]; pup = np.clip((y - (i0 - 0.004)) / 0.007, 0, 1)[..., None]
    fim = (im * (1 - lim) + esc * lim) * pup + 0.004 * (1 - pup); tx = bpy.data.images.new('olho_hd', W_, H_); tx.pixels.foreach_set(np.concatenate([np.clip(fim, 0, 1), np.ones((H_, W_, 1))], 2)[::-1].astype(np.float32).ravel()); tx.pack()
    mo = bpy.data.materials.new('olho_hd'); nt, b = nos(mo); n = nt.nodes.new('ShaderNodeTexImage'); n.image = tx; nt.links.new(n.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.35; b.inputs['Specular IOR Level'].default_value = 0.15; b.inputs['Subsurface Weight'].default_value = 0.25; b.inputs['Subsurface Scale'].default_value = 0.002; b.inputs['Subsurface Radius'].default_value = (1, 0.4, 0.3)
    mk = bpy.data.materials.new('cornea'); mk.use_nodes = True; nt = mk.node_tree; nt.nodes.clear(); ou, mi, tr, gl, fr = [nt.nodes.new(x) for x in ('ShaderNodeOutputMaterial', 'ShaderNodeMixShader', 'ShaderNodeBsdfTransparent', 'ShaderNodeBsdfGlossy', 'ShaderNodeFresnel')]; gl.inputs['Roughness'].default_value = 0.01; fr.inputs['IOR'].default_value = 1.40; nt.links.new(fr.outputs[0], mi.inputs[0]); nt.links.new(tr.outputs[0], mi.inputs[1]); nt.links.new(gl.outputs[0], mi.inputs[2]); nt.links.new(mi.outputs[0], ou.inputs[0])
    for nome in ('olhoE', 'olhoD'):
        ob = O[nome]; me = avaliada(ob); co = co_de(me); c = (co.max(0) + co.min(0)) / 2; r = np.linalg.norm(co - c, axis=1).max(); q0 = np.linalg.norm(co - c, axis=1); fr_ = Vector(X[:3, :3] @ np.array([0, -1, 0])); mira = (alvo - Vector(c)).normalized(); mira = Matrix.Rotation(math.radians(6 if c[0] > olho_w[0] else -6), 3, 'Z') @ mira; qd = fr_.rotation_difference(mira); qd = Quaternion().slerp(qd, min(1, math.radians(18) / max(qd.angle, 1e-6))); co = (co - c) @ np.array(qd.to_matrix()).T; e = np.array(qd @ fr_); d = co / r; cosv = d @ e
        ang = np.degrees(np.arccos(np.clip(cosv, -1, 1))); f = np.clip((27 - ang) / 10, 0, 1); f = f * f * (3 - 2 * f); globo = me.copy(); globo.vertices.foreach_set('co', (co - e[None] * (f * r * 0.045)[:, None] + c).ravel()); globo.materials.clear(); globo.materials.append(mo); link(bpy.data.objects.new(nome + '_g', globo))
        f = np.clip((33 - ang) / 33, 0, 1); f = f * f * (3 - 2 * f); me.vertices.foreach_set('co', (co * (1.006 + 0.075 * f)[:, None] + c).ravel()); me.materials.clear(); me.materials.append(mk); k_ = link(bpy.data.objects.new(nome + '_c', me)); s = k_.modifiers.new('sub', 'SUBSURF'); s.levels = s.render_levels = 1; bpy.data.objects.remove(ob)
    diz('fios')
    # ---- fios
    def fios(nome, Pts, raio, mel, verm, rug=0.28, ponta=0.25, afina=0.7):
        N, K = Pts.shape[:2]; cv = bpy.data.hair_curves.new(nome); cv.add_curves([K] * N); cv.position_data.foreach_set('vector', Pts.astype(np.float32).ravel()); ra = cv.attributes.get('radius') or cv.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.tile(np.linspace(1, ponta, K) ** afina * raio, N).astype(np.float32)); link(bpy.data.objects.new(nome, cv))
        m = bpy.data.materials.new('fio_' + nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o, h = nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'MELANIN'
        for n, v in (('Melanin', mel), ('Melanin Redness', verm), ('Roughness', rug), ('Radial Roughness', 0.40), ('Random Color', 0.35), ('Random Roughness', 0.25), ('Coat', 0.0)):
            if n in h.inputs: h.inputs[n].default_value = v
        nt.links.new(h.outputs[0], o.inputs[0]); cv.materials.append(m)
    # cabelo: raiz no couro cabeludo com contorno natural, mechas que se juntam na ponta
    azE = float(np.mean(np.arctan2(np.abs(oe[:, 0] - Ch[0]), oe[:, 2] - Ch[2]))); yE = float(oe[:, 1].mean() - OM[1]) / kk; fcab = [vs for (vs, _), g_ in zip(F, G) if g_ == 'body' and V[vs][:, 1].min() > OM[1] - kk and np.linalg.norm(V[vs].mean(0) - Ch) < 1.7 * kk]
    def sorteio(M, faces):
        T_ = np.array([(vs[0], vs[a], vs[a + 1]) for vs in faces for a in range(1, len(vs) - 1)]); a_, b_, c_ = M[T_[:, 0]], M[T_[:, 1]], M[T_[:, 2]]; nf = np.cross(b_ - a_, c_ - a_); ar = np.linalg.norm(nf, axis=1); nf = nf / (ar[:, None] + 1e-15)
        def s(n): t = rng.choice(len(T_), n, p=ar / ar.sum()); u, v = rng.random(n), rng.random(n); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; return a_[t] + u[:, None] * (b_[t] - a_[t]) + v[:, None] * (c_[t] - a_[t]), nf[t], t, np.stack([1 - u - v, u, v], 1)
        return s, T_
    from mh import vertices_orelhas, linha_cabelo
    EV = vertices_orelhas(D, V); contorno = linha_cabelo(EV, OM, kk, Ch); kdo = KDTree(sum(len(e) for e in EV)); [kdo.insert(x, n) for n, x in enumerate(np.vstack(EV))]; kdo.balance(); longe = lambda p: np.array([kdo.find(x)[2] for x in p])   # distância até a orelha (dm)
    s, _ = sorteio(V, fcab); NF = int(arg('fios', 95000)); R0, Nn = np.zeros((0, 3)), np.zeros((0, 3))
    while len(R0) < NF:
        p_, m_, _, _ = s(NF * 2); m_ = m_ * np.sign((m_ * (p_ - Ch)).sum(1))[:, None]; fo = (p_[:, 1] - OM[1]) / kk - contorno(p_); ok = (fo > rng.normal(0.030, 0.030, len(p_))) & ~((p_[:, 2] > Ch[2] - 0.45 * kk) & (p_[:, 1] < OM[1] - 0.25 * kk) & (np.abs(p_[:, 0]) < 0.5 * kk)); ok[ok] = longe(p_[ok]) > rng.normal(0.060, 0.010, int(ok.sum())); R0 = np.vstack([R0, p_[ok]]); Nn = np.vstack([Nn, m_[ok]])
    R0, Nn = R0[:NF], Nn[:NF]; C_ = (R0 - Ch) / kk; borda = np.clip(((R0[:, 1] - OM[1]) / kk - contorno(R0)) / 0.22, 0, 1); alto = np.clip(((R0[:, 1] - OM[1]) / kk - 0.34) / 0.42, 0, 1); alto = alto * alto * (3 - 2 * alto); fz = np.clip(C_[:, 2] / 0.9, -1, 1); fr1 = np.clip(fz, 0, 1)
    def ruido(p, se, e): r = np.random.default_rng(se); w = r.normal(0, e, (6, 3)); f = r.uniform(0, 6.28, 6); return np.sin(p @ w.T + f).mean(1)
    G1 = np.stack([ruido(R0 / kk, 10 + i, 7) for i in range(3)], 1); comp = kk * (0.11 + 0.34 * alto * (0.90 + 0.40 * fr1)) * rng.uniform(0.70, 1.08, NF) * np.where(np.arctan2(np.abs(R0[:, 0] - Ch[0]), R0[:, 2] - Ch[2]) < 0.95, 0.66 + 0.34 * borda, 0.42 + 0.58 * borda)
    topo = np.stack([0.62 - 0.55 * np.clip(C_[:, 0], 0, 0.8), 0.30 + 0.25 * fr1, 0.55 - 0.10 * fr1], 1); baixo = np.stack([0 * alto, -1 + 0 * alto, -0.25 + 0 * alto], 1); di = topo * alto[:, None] + baixo * (1 - alto)[:, None] + 0.62 * G1 + rng.normal(0, 0.05, (NF, 3)); di -= Nn * ((di * Nn).sum(1) - 0.10 - 0.20 * alto)[:, None]
    K = 12; Pt = np.zeros((NF, K, 3)); Pt[:, 0] = R0 - Nn * 0.01; p = R0.copy(); d = Nn * (0.35 + 0.65 * alto)[:, None] + di * 0.6; d /= np.linalg.norm(d, axis=1)[:, None]; r0 = np.linalg.norm(R0 - Ch, axis=1)
    for i in range(1, K):
        f = i / (K - 1); al = di + np.array([0, -1.0, 0]) * ((0.95 - 0.45 * fr1) * f * alto)[:, None]; al /= np.linalg.norm(al, axis=1)[:, None]; d = d * 0.72 + al * 0.28 + rng.normal(0, 0.018, (NF, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = p + d * (comp / (K - 1))[:, None]; rr_ = p - Ch; ds = np.linalg.norm(rr_, axis=1); p = p + rr_ / ds[:, None] * np.maximum(0, r0 * 0.99 + 0.012 * kk - ds)[:, None]; Pt[:, i] = p
    for ng, forca, ex in ((420, 0.50, 1.3), (3200, 0.62, 1.1)):                 # mechas grandes, depois mechinhas
        gi = rng.choice(NF, ng, replace=False); kd = KDTree(ng); [kd.insert(R0[j], n) for n, j in enumerate(gi)]; kd.balance(); viz = gi[np.array([kd.find(x)[1] for x in R0])]; w = np.linspace(0, 1, K) ** ex * forca; w = w[None] * (0.35 + 0.65 * alto)[:, None] * (rng.random(NF) > 0.05)[:, None]; dif = Pt[viz] - Pt; esc_c = (comp / comp[viz]); Pt = Pt + dif * np.clip(w, 0, 0.9)[..., None] * np.clip(1.4 - np.abs(esc_c - 1), 0, 1)[:, None, None]
    rr_ = Pt - Ch; ds = np.linalg.norm(rr_, axis=2); Pt[:, 1:] += (rr_ / ds[..., None] * np.maximum(0, r0[:, None] * 0.99 + 0.010 * kk - ds)[..., None])[:, 1:]
    fios('cabelo', segue(mundo(Pt)), 0.000058, 0.78, 0.30)
    # cílios: raiz na borda da pálpebra de cima, curva para fora e para cima; juntos fazem a linha escura do olho
    ck = O['cilios']; me = avaliada(ck); co = co_de(me); uvv = np.zeros((len(co), 2)); [uvv.__setitem__(l.vertex_index, me.uv_layers[0].data[l.index].uv[:]) for l in me.loops]; Pc = []
    globo_c = {n: co_de(avaliada(bpy.data.objects[n + '_g'])).mean(0) for n in ('olhoE', 'olhoD')}; bvp = BVHTree.FromPolygons([v.co.copy() for v in cv_.vertices], [list(p.vertices) for p in cv_.polygons])
    for lado_ in (1, -1):
        idx = np.where((co[:, 0] - olho_w[0]) * lado_ > 0)[0]; P_ = co[idx]; ce = min(globo_c.values(), key=lambda c: abs(c[0] - P_[:, 0].mean())); dist = np.array([bvp.find_nearest(Vector(x))[3] for x in P_]); raiz = P_[dist < np.percentile(dist, 38)]
        xs = np.linspace(P_[:, 0].min() + 0.0012, P_[:, 0].max() - 0.0012, 60); raiz = raiz[np.argsort(raiz[:, 0])]; lin = np.stack([np.interp(xs, raiz[:, 0], np.convolve(np.pad(raiz[:, k_], 2, 'edge'), np.ones(5) / 5, 'valid')) for k_ in range(3)], 1)
        n_c = int(arg('cilios', 210)); t_ = np.sort(rng.random(n_c)); b_ = np.stack([np.interp(t_, np.linspace(0, 1, 60), lin[:, k_]) for k_ in range(3)], 1); f_ = t_ if lado_ > 0 else 1 - t_   # f_ = 0 no canto do nariz, 1 no canto de fora
        fora_ = b_ - ce; fora_ /= np.linalg.norm(fora_, axis=1)[:, None]; dc = np.stack([lado_ * (-0.12 + 0.50 * f_), -0.95 - 0 * f_, -0.06 + 0 * f_], 1) * 0.75 + fora_ * 0.25 + rng.normal(0, 0.045, (n_c, 3)); dc /= np.linalg.norm(dc, axis=1)[:, None]
        cc = (0.0026 + 0.0036 * np.sin(np.pi * np.clip(0.12 + 0.70 * f_, 0, 1))) * rng.uniform(0.75, 1.1, n_c) * np.clip((1.04 - f_) / 0.16, 0.45, 1); u_ = np.linspace(0, 1, 8); up = np.array([0, 0, 1.0])
        Pc.append(b_[:, None] + fora_[:, None] * 0.0002 + dc[:, None] * (u_[None, :, None] * cc[:, None, None]) + up * ((u_ ** 2 * 0.62 - u_ * 0.10)[None, :, None] * cc[:, None, None]))
    fios('cilio', np.concatenate(Pc), 0.000055, 0.97, 0.1, ponta=0.08); bpy.data.objects.remove(ck)
    # sobrancelhas: fios sobre a malha original, só onde a textura tem pelo
    sb = O['sobrancelhas']; me = avaliada(sb); co = co_de(me); me.calc_loop_triangles(); T_ = np.array([t.vertices[:] for t in me.loop_triangles]); L_ = np.array([t.loops[:] for t in me.loop_triangles]); uvs = np.array([l.uv[:] for l in me.uv_layers[0].data]); img = next(n.image for n in sb.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE'); wi, hi = img.size; px = np.empty(wi * hi * 4, np.float32); img.pixels.foreach_get(px); alfa = px.reshape(hi, wi, 4)[..., 3]
    s, _ = sorteio(co, [list(t) for t in T_]); p_, n_, t_, bw = s(60000); uvp = (uvs[L_[t_]] * bw[..., None]).sum(1); a = alfa[np.clip((uvp[:, 1] % 1 * hi).astype(int), 0, hi - 1), np.clip((uvp[:, 0] % 1 * wi).astype(int), 0, wi - 1)]; ok = np.where(rng.random(len(a)) < a * 0.9)[0][:1200]; p_, n_ = p_[ok], n_[ok]; n_ *= np.sign((n_ * np.array([0, -1, 0])).sum(1))[:, None]; lado = np.sign(p_[:, 0] - olho_w[0]); xr = np.abs(p_[:, 0] - olho_w[0]); xr = (xr - xr.min()) / (np.ptp(xr) + 1e-9)
    zc = np.array([np.median(p_[np.abs(xr - x) < 0.08][:, 2]) for x in xr]); di = np.stack([lado * (0.25 + 0.75 * xr), 0 * xr, (1 - xr) * 0.95 - 0.10 - (p_[:, 2] - zc) * 120 * (0.30 + 0.2 * xr)], 1) + rng.normal(0, 0.16, (len(p_), 3)); di -= n_ * (di * n_).sum(1)[:, None]; di /= np.linalg.norm(di, axis=1)[:, None]; cb = rng.uniform(0.0050, 0.0092, len(p_)) * (1 - 0.25 * xr); u_ = np.linspace(0, 1, 6)
    fios('sobrancelha', p_[:, None] - n_[:, None] * 0.0004 + di[:, None] * (u_[None, :, None] * cb[:, None, None]) + n_[:, None] * (np.sin(u_ * 2.6)[None, :, None] * 0.0011), 0.000031, 0.62, 0.36, ponta=0.10); bpy.data.objects.remove(sb)
    cvl = bpy.data.hair_curves.new('linha'); cvl.add_curves([4] * len(LINHA)); cvl.position_data.foreach_set('vector', np.array(LINHA, np.float32).ravel()); ra = cvl.attributes.get('radius') or cvl.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.full(4 * len(LINHA), 0.00026, np.float32)); link(bpy.data.objects.new('linha', cvl)); ml = bpy.data.materials.new('linha_m'); ntl, bl = nos(ml); bl.inputs['Base Color'].default_value = (0.55, 0.055, 0.05, 1); bl.inputs['Roughness'].default_value = 0.6; cvl.materials.append(ml)
    # penugem: só aparece na contraluz, mas é o que tira a cara de plástico
    me = avaliada(cp); co = co_de(me); rosto = (q[:, 1] < 0.5) & (q[:, 1] > -1.6) & (q[:, 2] > -1.0); boca = (np.abs(q[:, 0]) < 0.30) & (np.abs(q[:, 1] + 0.72) < 0.13); olh = (np.abs(sx - 0.31) < 0.24) & (np.abs(q[:, 1]) < 0.17); bom = rosto & ~boca & ~olh; nv = len(bom); fcs = [list(p.vertices) for p in me.polygons if max(p.vertices) < nv and bom[list(p.vertices)].all()] if len(co) == nv else []
    diz('PENUGEM faces', len(fcs), len(co), nv)
    if fcs: s, _ = sorteio(co, fcs); p_, n_, _, _ = s(int(arg('penugem', 26000))); di = np.array([0, 0, -1.0]) + rng.normal(0, 0.35, p_.shape); di -= n_ * (di * n_).sum(1)[:, None]; di /= np.linalg.norm(di, axis=1)[:, None]; cb = rng.uniform(0.0010, 0.0024, len(p_)); u_ = np.linspace(0, 1, 4); fios('penugem', p_[:, None] + di[:, None] * (u_[None, :, None] * cb[:, None, None]) + n_[:, None] * (np.sin(u_ * 1.6)[None, :, None] * cb[:, None, None] * 0.45), 0.0000065, 0.12, 0.4, rug=0.4, ponta=0.1)
    # ---- materiais
    def no(nt, t, **kw): n = nt.nodes.new(t); [setattr(n, k, v) for k, v in kw.items()]; return n
    for m in bpy.data.materials:
        if not m.use_nodes or not any(n.type == 'BSDF_PRINCIPLED' for n in m.node_tree.nodes): continue
        n0 = m.name.split('.')[0]; nt, b = nos(m); lk = nt.links.new
        if n0 == 'pele':
            b.subsurface_method = 'RANDOM_WALK_SKIN'; b.inputs['Subsurface Weight'].default_value = 1; b.inputs['Subsurface Radius'].default_value = (1, 0.30, 0.16); b.inputs['Subsurface Scale'].default_value = 0.0032; b.inputs['Specular IOR Level'].default_value = 0.40
            r_ = no(nt, 'ShaderNodeAttribute', attribute_name='rest').outputs['Vector']; sg = no(nt, 'ShaderNodeAttribute', attribute_name='sangue').outputs['Fac']; ori = b.inputs['Base Color'].links[0].from_socket
            def rd(esc, det=5, r=0.55): n = no(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = esc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = r; lk(r_, n.inputs['Vector']); return n.outputs['Fac']
            def fx(s_, a, b_, c, d): n = no(nt, 'ShaderNodeMapRange'); [setattr(n.inputs[k], 'default_value', v) for k, v in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b_, c, d))]; lk(s_, n.inputs['Value']); return n.outputs[0]
            def mt(op, a, b_): n = no(nt, 'ShaderNodeMath', operation=op); [lk(v, n.inputs[i]) if not isinstance(v, (int, float)) else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((a, b_))]; return n.outputs[0]
            def tinge(o, cor, f): n = no(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); lk(f, n.inputs['Factor']); lk(o, n.inputs[6]); n.inputs[7].default_value = (*cor, 1); return n.outputs[2]
            o = tinge(ori, (1.0, 0.62, 0.55), mt('MULTIPLY', sg, fx(rd(60), 0.3, 0.7, 0.45, 1.0))); o = tinge(o, (1.0, 0.86, 0.80), fx(rd(45), 0.45, 0.7, 0, 0.6)); o = tinge(o, (0.90, 0.82, 0.76), fx(rd(420, 6), 0.48, 0.75, 0, 0.7)); o = tinge(o, (0.70, 0.46, 0.34), fx(rd(300, 2), 0.70, 0.78, 0, 0.35)); lk(o, b.inputs['Base Color'])
            lk(fx(rd(260), 0.3, 0.7, 0.34, 0.54), b.inputs['Roughness']); vo = no(nt, 'ShaderNodeTexVoronoi', feature='SMOOTH_F1'); vo.inputs['Scale'].default_value = 1500; vo.inputs['Smoothness'].default_value = 0.4; lk(r_, vo.inputs['Vector']); poro = fx(vo.outputs['Distance'], 0.0, 0.55, 0.0, 1.0)
            h = mt('ADD', mt('MULTIPLY', poro, 0.55), mt('MULTIPLY', rd(900, 8, 0.65), 0.9)); h = mt('ADD', h, mt('MULTIPLY', rd(230, 4), 1.1)); bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.55; bp.inputs['Distance'].default_value = 0.00055; lk(h, bp.inputs['Height']); lk(bp.outputs[0], b.inputs['Normal']); b.inputs['Coat Weight'].default_value = 0.05; b.inputs['Coat Roughness'].default_value = 0.22
        elif n0 == 'roupa':
            b.inputs['Roughness'].default_value = 0.95; b.inputs['Specular IOR Level'].default_value = 0.2; b.inputs['Sheen Weight'].default_value = 0.12; b.inputs['Sheen Roughness'].default_value = 0.45; tc = no(nt, 'ShaderNodeTexCoord'); w1 = [no(nt, 'ShaderNodeTexWave', bands_direction=x) for x in 'XY']; h = no(nt, 'ShaderNodeMath', operation='ADD')
            for i, w in enumerate(w1): w.inputs['Scale'].default_value = 330; w.inputs['Distortion'].default_value = 0.8; lk(tc.outputs['UV'], w.inputs['Vector']); lk(w.outputs['Fac'], h.inputs[i])
            bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.40; bp.inputs['Distance'].default_value = 0.0005; lk(h.outputs[0], bp.inputs['Height']); lk(bp.outputs[0], b.inputs['Normal'])
        elif n0 == 'dentes': b.inputs['Base Color'].default_value = (0.80, 0.755, 0.66, 1); b.inputs['Subsurface Weight'].default_value = 0.5; b.inputs['Subsurface Scale'].default_value = 0.0018; b.inputs['Roughness'].default_value = 0.16
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(arg('montar'))); diz('MONTADO', arg('montar'))

def renderizar():
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(arg('abrir'))); cena = bpy.context.scene; cena.frame_set(46); VIS = json.loads(cena['vistas']); pos, alvo, lente, f = VIS[arg('vista', 'rosto')]; olho = Vector(cena['olho']); z = olho.z
    W = bpy.data.worlds.new('w'); cena.world = W; W.use_nodes = True; nt = W.node_tree; en = nt.nodes.new('ShaderNodeTexEnvironment'); en.image = bpy.data.images.load(os.path.join(AQUI, '../../polyhaven/hdri', arg('hdri', 'lythwood_room_2k.hdr'))); mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value[2] = math.radians(float(arg('giro', 0))); nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], en.inputs[0]); bg = nt.nodes['Background']; nt.links.new(en.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(arg('ceu', 0.42))
    def area(p, a, pot, tam, cor):
        l = bpy.data.lights.new('a', 'AREA'); l.energy = pot; l.size = tam; l.color = cor; o = bpy.data.objects.new('a', l); o.location = p; o.rotation_euler = (Vector(a) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cena.collection.objects.link(o)
    area((-1.3, -1.2, z + 0.55), (0, -0.05, z - 0.08), 34, 0.5, (1, 0.94, 0.87)); area((0.95, 0.9, z + 0.45), (0, 0, z), 6, 0.6, (1, 0.95, 0.88))
    if arg('vista') in ('corpo', 'lado'):
        def placa(n, vs, cor, rug, nos_=None): me = bpy.data.meshes.new(n); me.from_pydata(vs, [], [(0, 1, 2, 3)]); m = bpy.data.materials.new(n); nt, b = nos(m); b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rug; me.materials.append(m); link(bpy.data.objects.new(n, me)); return nt, b
        placa('parede', [(-5, 1.6, 0), (5, 1.6, 0), (5, 1.6, 4), (-5, 1.6, 4)], (0.34, 0.55, 0.70), 0.85); placa('rodape', [(-5, 1.58, 0), (5, 1.58, 0), (5, 1.58, 0.12), (-5, 1.58, 0.12)], (0.8, 0.8, 0.78), 0.5)
        nt, b = placa('piso', [(-5, -5, 0), (5, -5, 0), (5, 1.6, 0), (-5, 1.6, 0)], (0.4, 0.25, 0.14), 0.38); N = nt.nodes; tc_ = N.new('ShaderNodeTexCoord'); br = N.new('ShaderNodeTexBrick'); br.inputs['Color1'].default_value = (0.36, 0.20, 0.10, 1); br.inputs['Color2'].default_value = (0.47, 0.29, 0.16, 1); br.inputs['Mortar'].default_value = (0.08, 0.04, 0.02, 1); br.inputs['Scale'].default_value = 1; br.inputs['Mortar Size'].default_value = 0.002; br.inputs['Brick Width'].default_value = 1.1; br.inputs['Row Height'].default_value = 0.12; nt.links.new(tc_.outputs['Object'], br.inputs['Vector'])
        no_ = N.new('ShaderNodeTexNoise'); mp_ = N.new('ShaderNodeMapping'); mp_.inputs['Scale'].default_value = (2.5, 40, 1); no_.inputs['Detail'].default_value = 7; nt.links.new(tc_.outputs['Object'], mp_.inputs['Vector']); nt.links.new(mp_.outputs[0], no_.inputs['Vector']); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.75; nt.links.new(br.outputs[0], mx.inputs[6]); nt.links.new(no_.outputs['Fac'], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
        area((-1.8, -2.4, 2.4), (0, 0, 0.7), 110, 1.2, (1, 0.95, 0.88))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cena.collection.objects.link(cam); cena.camera = cam; cam.location = pos; cam.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lente; cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (Vector(pos) - olho).length - 0.005; cam.data.dof.aperture_fstop = f
    r = cena.render; r.engine = 'CYCLES'; cy = cena.cycles; cy.samples = int(arg('amostras', 64)); cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.denoising_prefilter = 'ACCURATE'; cy.use_adaptive_sampling = True; r.resolution_x, r.resolution_y = int(arg('larg', 640)), int(arg('alt', 800)); r.threads_mode = 'FIXED'; r.threads = int(arg('threads', 2)); cy.transparent_max_bounces = 16; cy.sample_clamp_indirect = 6
    cena.view_settings.view_transform = 'AgX'; cena.view_settings.look = 'AgX - Medium High Contrast'; cena.view_settings.exposure = float(arg('expo', -0.05)); r.filepath = os.path.abspath(arg('saida')); r.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); print('PRONTO', arg('saida'))
if arg('montar'): montar()
else: renderizar()
