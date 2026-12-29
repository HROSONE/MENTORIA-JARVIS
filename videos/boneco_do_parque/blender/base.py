"""Short do boneco do parque (Elmer McCurdy): o que é comum às cenas. Usa as ajudas dos Shorts da Torre Eiffel, do estômago, da bolha de ar e do raio."""
import bpy, os, sys, math, random, json, importlib.util, numpy as np, bmesh
from mathutils import Vector, Matrix
AQ = os.path.dirname(os.path.abspath(__file__)); _j = json.load(open(AQ + '/../linha.json'))['cenas']; os.environ.setdefault('TORRE', '/tmp/claude-0/s/667494073717/scratchpad/boneco')
_s = importlib.util.spec_from_file_location('base_torre', AQ + '/../../torre_vendida/blender/base.py'); BT = importlib.util.module_from_spec(_s); _s.loader.exec_module(BT); BE, BB, BR = BT.BE, BT.BB, BT.BR
TX = AQ + '/tex/'; LI = _j; BT.LI = BR.LI = BB.BG.LI = BB.LI = BE.LI = LI; BT.TX = BR.TX = BB.TX = TX; globals().update({k: v for k, v in vars(BT).items() if not k.startswith('_') and k not in ('AQ', 'TX', 'LI')})
CORES = {'conde': (44, 32, 26), 'comprador': (58, 44, 36), 'chefao': (30, 26, 26), 'elmer': (70, 40, 26), 'elmer_cera': (62, 38, 26), 'elmer_neon': (54, 26, 16)}; BT.cabelo_malha.__defaults__ = (CORES,); cabelo_malha = BT.cabelo_malha
rad = math.radians
def ruido1(a, s=0): return .5 * math.sin(a * 2.3 + s) + .3 * math.sin(a * 5.1 + 1.7 * s) + .2 * math.sin(a * 11.7 + 2.9 * s)
# ---------------------------------------------------------------- modelos
def peca(arq, medida, eixo='z', filtro=None, loc=(0, 0, 0), giro=0, nome=None, vira=None, funde=False):
    """modelo do Sketchfab em pé, centrado, com a medida real (m) no eixo pedido. filtro(nome) escolhe as peças"""
    v, M = importa(GL + arq + '.glb', nome or arq); fica = [o for o in M if filtro is None or filtro(o.name)]; [D.objects.remove(o, do_unlink=True) for o in M if o not in fica]; M = fica
    if vira is not None: [o.data.transform(vira) for o in M]
    P = np.concatenate([np.array([x.co[:] for x in o.data.vertices]) for o in M]); a, b = P.min(0), P.max(0); k = medida / (b - a)['xyz'.index(eixo)]; T_ = Matrix.Scale(k, 4) @ Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, -a[2])); [o.data.transform(T_) for o in M]; v.location = loc; v.rotation_euler = (0, 0, rad(giro)); v['dim'] = list((b - a) * k); print('PECA', arq, [round(float(x) * k, 2) for x in (b - a)], len(M)); return v, M
def lampada(p, cor=(255, 206, 120), r=.022, f=14, nome=None):
    n = 'luz_b%d_%d_%d_%d' % (*cor, int(f)); m = D.materials.get(n) or K.tela(n, forca=f, cor=cor); o = D.objects.new('lamp', _bola(m)); q.colecao('lampadas').objects.link(o); o.location = p; o.scale = (r,) * 3; return o
def _bola(m):
    k = 'bola_' + m.name
    if k not in D.meshes: me = D.meshes.new(k); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1); [setattr(f, 'smooth', True) for f in bm.faces]; bm.to_mesh(me); bm.free(); me.materials.append(m); me.uv_layers.new(name='UV')
    return D.meshes[k]
def elips(nome, c, r, m, seg=48, corta=None): o = q.torno(nome, [(math.sin(t) * r[0], -math.cos(t) * r[2]) for t in np.linspace(1e-3, math.pi - 1e-3, 28)], m, seg, c); o.scale = (1, r[1] / r[0], 1); return o
# ---------------------------------------------------------------- o boneco (Elmer parado, malha que não se mexe sozinha)
def boneco(quem='elmer_neon', pos=(0, 0, 0), giro=0, br=None, cab=(6, 0, 0), frente=2, rosto=None, manga=None, chap=None, nome='boneco', pe=None):
    """Elmer numa pose congelada. br(A) põe os braços; manga=('r', .3) rasga a manga nessa altura do antebraço e deixa a pele à mostra. Devolve dict de malhas no mundo + pontos do braço"""
    antes = set(D.objects); H_ = bpy.app.handlers.frame_change_post; h0 = list(H_); sm_ = BT.sob_manga; BT.sob_manga = (lambda A: None) if manga else sm_; A = terno(quem, pos, giro, chap=False); BT.sob_manga = sm_
    if chap: chapeu_cow(A, **(chap if isinstance(chap, dict) else {}))
    def pose(t): pose_pe(A, t, pos=pos[:2], giro=giro, frente=frente, cabeca=cab, vivo=0); (br(A) if br else [A.solto(l, abre=12, frente=6, dobra=22, afasta=5) for l in 'lr'])
    A.gravar(0, 1, pose, pre=0, segura=0); Rh_ = Matrix((A.M[A.ix['head']][:3, :3] @ np.linalg.inv(A.R0[A.ix['head']][:3, :3])).tolist()); A.estado(0, 0, 0); A.olhar(0, V(*A.P('head')) + Rh_ @ V(0, -3, .05)); A.ligar(); print('FORMAS', [k.name for k in A.O['corpo'].data.shape_keys.key_blocks][:60]) if A.O['corpo'].data.shape_keys else 0; bpy.context.scene.frame_set(0); bpy.context.view_layer.update(); W = {f'{b}_{l}': V(*A.P(f'{b}_{l}')) for b in ('upperarm', 'lowerarm', 'hand', 'middle_01', 'middle_03', 'index_01', 'pinky_01', 'thigh', 'calf', 'foot') for l in 'lr'}; W['head'] = V(*A.P('head')); W['neck'] = V(*A.P('neck_01')); W['Rh'] = Matrix((A.M[A.ix['head']][:3, :3] @ np.linalg.inv(A.R0[A.ix['head']][:3, :3])).tolist()); W['Rt'] = Matrix((A.M[A.ix['spine_03']][:3, :3] @ np.linalg.inv(A.R0[A.ix['spine_03']][:3, :3])).tolist()); extra = olhos_parados(A, nome) + fios_malha(A, nome); vira_malha(A, nome, 'roupa', rosto_(rosto)); bpy.context.view_layer.update(); out = dict(W=W, A=A)
    dg = bpy.context.evaluated_depsgraph_get(); pre = [o for o in D.objects if o.type == 'MESH' and (o.name.startswith(nome + '_') and o not in extra)]; [D.objects.remove(o, do_unlink=True) for o in list(D.objects) if o.name.startswith('fio_' + quem)]; out['extra'] = extra
    for o in pre:
        e = o.evaluated_get(dg); me = D.meshes.new_from_object(e); me.transform(o.matrix_world); n = o.name; D.objects.remove(o, do_unlink=True); x = D.objects.new(n, me); q.colecao(nome).objects.link(x); out[n.replace(nome + '_', '').split('.')[0]] = x
    for o in [o for o in D.objects if o not in antes and (o.type == 'ARMATURE' or o.name.split('.')[0] in ('mira', 'olhoE_piv', 'olhoD_piv', 'esqueleto') or o.name.startswith(nome + '_esq'))]: D.objects.remove(o, do_unlink=True)
    [H_.remove(h) for h in list(H_) if h not in h0]
    if manga: rasga(out, *manga)
    return out
def rosto_(r): return None if r is None else {k: v for a, b in r.items() if b for k, v in ([('eye-left-closure', b), ('eye-right-closure', b)] if a == 'pisca' else [(a.replace('_', '-'), b)])}
def olhos_parados(A, nome):
    """globos, dentes e língua copiados como malha parada (o vira_malha tira os originais)"""
    if A.O['corpo'].data.shape_keys: pass
    mo = D.materials.get('olho_el') or K.foto('olho_el', f'{ES}/ator/tex_{A.quem}/olho_descansado.webp', .10, .6); de = D.materials.get('dente_v') or q.mat('dente_v', (214, 196, 150), .3); li = D.materials.get('ling_v') or q.mat('ling_v', (70, 26, 22), .6); L = []
    for n, m in (('olhoE_g', mo), ('olhoD_g', mo), ('dentes', de), ('lingua', li), ('mucosa', li)):
        if n in A.O: o = BR.estatica(A.O[n], nome + '_' + n, m); L.append(o)
    return L
def fios_malha(A, nome, cada=2, larg=.0014):
    """cabelo e sobrancelha de verdade do ator, como fitas finas paradas: para o boneco visto de perto"""
    L = []
    for n in ('cabelo', 'sobrancelha'):
        h = A.O.get(n)
        if h is None or h.type != 'CURVES': continue
        e = h.evaluated_get(bpy.context.evaluated_depsgraph_get()); d = e.data; a = d.attributes['position'].data; P = np.empty(len(a) * 3, np.float32); a.foreach_get('vector', P); P = P.reshape(-1, 3); of = np.array([c.first_point_index for c in d.curves] + [len(P)]); Mh = np.array(h.matrix_world); P = P @ Mh[:3, :3].T + Mh[:3, 3]; VV, F_ = [], []; w_ = larg * (1 if n == 'cabelo' else .45)
        for k in range(0, len(of) - 1, cada if n == 'cabelo' else 2):
            q_ = P[of[k]:of[k + 1]:2] if of[k + 1] - of[k] > 6 else P[of[k]:of[k + 1]]
            if len(q_) < 2: continue
            t = np.gradient(q_, axis=0); r_ = np.array([math.sin(k * 1.7), math.cos(k * 2.3), math.sin(k * .9)]); s_ = np.cross(t, r_); s_ /= np.linalg.norm(s_, axis=1)[:, None] + 1e-9; g = np.linspace(1, .25, len(q_))[:, None] * w_ / 2; b0 = len(VV); VV += [x for a_, b_ in zip(q_ - s_ * g, q_ + s_ * g) for x in (a_, b_)]; F_ += [(b0 + 2 * i, b0 + 2 * i + 1, b0 + 2 * i + 3, b0 + 2 * i + 2) for i in range(len(q_) - 1)]
        m = D.materials.get('pelo_' + A.quem) or K.cor('pelo_' + A.quem, CORES.get(A.quem, (50, 30, 20)), .5, spec=.4); L.append(malha_(nome + '_pelo_' + n, [tuple(map(float, v)) for v in VV], F_, m)); print('PELO', n, len(F_))
    return L
_SEG = (('coxa', ('femur', 'patella')), ('perna', ('tibia', 'fibula')), ('pe', ('talus', 'calcaneus', 'navicular_bone_of', 'cuboid', 'cuneiform_bone', 'metatarsal', 'toe', '_foot')), ('braco', ('humerus',)), ('antebraco', ('radius', 'ulna')), ('mao', ('scaphoid', 'lunate', 'triquetral', 'pisiform', 'trapezium', 'trapezoid', 'capitate', 'hamate', 'metacarpal', 'finger', 'thumb', '_hand')), ('cabeca', ('frontal', 'parietal', 'occipital', 'temporal', 'sphenoid', 'ethmoid', 'vomer', 'nasal', 'lacrimal', 'palatine', 'zygomatic', 'maxilla', 'mandible', 'tooth')))
def ossada():
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=q.BIB + '/anatomia/anatomia.glb'); nv = [o for o in D.objects if o not in a]; bpy.context.view_layer.update(); G = {}; GZ = Matrix.Rotation(math.pi, 4, 'Z')
    for o in nv:
        if o.type != 'MESH' or not o.name.startswith(('osso__', 'dente__')) or 'cartilage' in o.name: continue
        n = o.name.split('__')[1]; seg = next((s_ for s_, ks in _SEG if any(k in n for k in ks)), 'tronco'); lado = '' if seg in ('tronco', 'cabeca') else ('l' if 'left' in n else 'r'); G.setdefault(seg + lado, {})[n + ('_d' if o.name.startswith('dente') else '')] = (np.array([(GZ @ o.matrix_world @ v.co)[:] for v in o.data.vertices]), [tuple(p.vertices) for p in o.data.polygons])
    [D.objects.remove(o, do_unlink=True) for o in nv]; return G
def _base(e, sec): a = Vector(e).normalized(); b = (Vector(sec) - a * Vector(sec).dot(a)).normalized(); c = a.cross(b); return Matrix((a, b, c)).transposed()
def _sim(A0, A1, sa, B0, B1, sb): k = (B1 - B0).length / (A1 - A0).length; R = _base(B1 - B0, sb) @ _base(A1 - A0, sa).transposed(); return Matrix.Translation(B0) @ R.to_4x4() @ Matrix.Scale(k, 4) @ Matrix.Translation(-A0)
def esqueleto(B, nome='esq'):
    """esqueleto de verdade (BodyParts3D, CC BY-SA) na mesma pose do boneco"""
    G = ossada(); W = B['W']; P = lambda *k: np.concatenate([p for g in k for p, _ in G[g].values()]); def_ = lambda p, q0, q1, e=2: Vector(p[(p[:, e] >= np.quantile(p[:, e], q0)) & (p[:, e] <= np.quantile(p[:, e], q1))].mean(0)); T = {}; fr = V(0, -1, 0); os_ = q.mat('osso_x', (240, 232, 208), .4, spec=.4); de = q.mat('dente_x', (250, 248, 240), .25)
    for l in 'lr':
        h = P('braco' + l); f = P('antebraco' + l); o0, o1 = def_(h, .94, 1), def_(h, 0, .05); T['braco' + l] = _sim(o0, o1, fr, W['upperarm_' + l], W['lowerarm_' + l], fr); T['antebraco' + l] = _sim(def_(f, .93, 1), def_(f, 0, .06), G['antebraco' + l]['left_radius' if l == 'l' else 'right_radius'][0].mean(0) - G['antebraco' + l]['left_ulna' if l == 'l' else 'right_ulna'][0].mean(0), W['lowerarm_' + l], W['hand_' + l], W['index_01_' + l] - W['pinky_01_' + l]); s_ = 'left' if l == 'l' else 'right'; m = G['mao' + l]; mc = lambda n: Vector(m[f'{s_}_{n}_metacarpal_bone'][0].mean(0)); T['mao' + l] = _sim(Vector(m[f'{s_}_capitate'][0].mean(0)), def_(m[f'{s_}_third_metacarpal_bone'][0], 0, .1), mc('second') - mc('fifth'), W['hand_' + l] + (W['middle_01_' + l] - W['hand_' + l]) * .12, W['middle_01_' + l], W['index_01_' + l] - W['pinky_01_' + l])
        c = P('coxa' + l); T['coxa' + l] = _sim(def_(c, .95, 1), def_(c, 0, .06), fr, W['thigh_' + l], W['calf_' + l], fr); c = P('perna' + l); T['perna' + l] = _sim(def_(c, .95, 1), def_(c, 0, .05), fr, W['calf_' + l], W['foot_' + l], fr); T['pe' + l] = T['perna' + l]
    h0 = (def_(P('coxal'), .95, 1) + def_(P('coxar'), .95, 1)) / 2; T['tronco'] = _sim(h0, Vector(G['tronco']['atlas'][0].mean(0)), fr, (W['thigh_l'] + W['thigh_r']) / 2, W['head'] + V(0, .004, .010), W['Rt'] @ fr)
    c = B['corpo']; pele = np.array([v.co[:] for v in c.data.vertices]); topo = pele[:, 2].max(); cr = P('cabeca'); at = Vector(G['tronco']['atlas'][0].mean(0)); k = (topo - .010 - W['head'].z - .012) / (cr[:, 2].max() - at.z); T['cabeca'] = Matrix.Translation(W['head'] + V(0, .004, .012)) @ W['Rh'].to_4x4() @ Matrix.Scale(k, 4) @ Matrix.Translation(-at); print('ESQ cabeça', round(k, 3)); out = []
    for g, d in G.items():
        VV, F_, mi = [], [], []
        for n, (p, f) in d.items(): b0 = len(VV); VV += [tuple(T[g] @ Vector(x)) for x in p]; F_ += [tuple(b0 + i for i in t) for t in f]; mi += [int(n.endswith('_d'))] * len(f)
        o = malha_(nome + '_' + g, VV, F_, os_); o.data.materials.append(de); o.data.polygons.foreach_set('material_index', mi); out.append(o)
    return out
def caveiras(L):
    """caveiras de enfeite: [(lugar, giro, tamanho)]"""
    G = ossada()['cabeca']; VV, F_ = [], []; m = D.materials.get('caveira') or q.mat('caveira', (222, 206, 164), .55)
    for p, f in G.values(): b0 = len(VV); VV += [tuple(x) for x in p]; F_ += [tuple(b0 + i for i in t) for t in f]
    c = np.array(VV); c0 = np.array([c[:, 0].mean(), c[:, 1].mean(), c[:, 2].min()]); base = malha_('caveira', [tuple(x - c0) for x in c], F_, m); base.location = (0, 0, -40); x = base.modifiers.new('d', 'DECIMATE'); x.ratio = .4; bpy.context.view_layer.update(); me = D.meshes.new_from_object(base.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(base, do_unlink=True)
    for loc, g, k in L: o = D.objects.new('caveira', me); q.colecao('cav').objects.link(o); o.location = loc; o.rotation_euler = [rad(v) for v in g] if isinstance(g, tuple) else (0, 0, rad(g)); o.scale = (k,) * 3
def fantasma(loc, giro=0, k=1.0, s=1):
    """lençol de fantasma pendurado, com olhos e boca"""
    n, h = 64, 22; VV = []
    for j in range(h):
        t = j / (h - 1); r_ = .17 * math.sin(min(1, t * 3.2) * math.pi / 2) + .20 * max(0, t - .3) ** 1.3; z = -t * 1.25 + .0
        for i in range(n): a = 2 * math.pi * i / n; w = 1 + (.22 * max(0, t - .25)) * math.sin(a * 7 + s) + .05 * math.sin(a * 3 + s * 2) * t; VV.append((math.cos(a) * r_ * w, math.sin(a) * r_ * w * .8, z + (.07 * math.sin(a * 5 + s) if j == h - 1 else 0) + (.0 if t > .3 else 0)))
    v = q.vazio('fant', loc, (0, 0, rad(giro))); m = D.materials.get('lencol_f') or K.cor('lencol_f', (232, 240, 250), .85); o = malha_('fant_p', VV, grade_f(n, h), m); o.parent = v; p = D.materials.get('preto_f') or K.cor('preto_f', (12, 8, 18), .6)
    for x, z, rx, rz in ((-.062, -.20, .030, .048), (.062, -.20, .030, .048), (0, -.34, .036, .060)): e = elips('fant_o', (x, -.142 - (.012 if x == 0 else 0), z), (rx, .030, rz), p, 24); e.parent = v
    v.scale = (k,) * 3; q.tubo('fant_c', [(loc[0], loc[1], loc[2] + 1.2), tuple(loc)], .003, K.cor('fio_f', (40, 34, 50), .8), 5); return v
def rasga(B, l, t0, amp=.10):
    a, b = B['W'][f'lowerarm_{l}'], B['W'][f'hand_{l}']; ax = (b - a); L = ax.length; ax /= L; j = B['jaleco']; bm = bmesh.new(); bm.from_mesh(j.data); perto = lambda p: -.05 < (p - a).dot(ax) < L + .12 and ((p - a) - ax * (p - a).dot(ax)).length < .11; u = ax.orthogonal().normalized(); w = ax.cross(u)
    for _ in range(2):
        es = [e for e in bm.edges if all(perto(v.co) and (v.co - a).dot(ax) / L > t0 - .25 for v in e.verts)]; bmesh.ops.subdivide_edges(bm, edges=es, cuts=1, use_grid_fill=True)
    def fora(p): d = p - a; return perto(p) and d.dot(ax) / L > t0 + amp * ruido1(math.atan2(d.dot(w), d.dot(u)) * 2, 3)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if fora(f.calc_center_median())], context='FACES'); bm.to_mesh(j.data); bm.free()
def quebra(B, l='r', t0=.52, amp=.05):
    """parte o antebraço em dois: devolve o pedaço da mão (origem no ponto da quebra) e põe osso no toco"""
    a, b = B['W'][f'lowerarm_{l}'], B['W'][f'hand_{l}']; ax = (b - a); L = ax.length; ax /= L; c = B['corpo']; u = V(0, 0, 1).cross(ax).normalized(); w = ax.cross(u); bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    raio = lambda p: ((p - a) - ax * (p - a).dot(ax)).length; T = lambda p: (p - a).dot(ax) / L; perto = lambda p: T(p) > t0 - .30 and (raio(p) < .085 or T(p) > .8 and raio(p) < .16) and T(p) < 2.0
    for _ in range(3): bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if all(perto(v.co) and abs(T(v.co) - t0) < .16 for v in e.verts)], cuts=1, use_grid_fill=True)
    lim = lambda p: t0 + amp * ruido1(math.atan2((p - a).dot(w), (p - a).dot(u)) * 3, 1.3); g = {f.index: (perto(f.calc_center_median()) and T(f.calc_center_median()) > lim(f.calc_center_median())) for f in bm.faces}; b2 = bm.copy(); bm.faces.ensure_lookup_table(); b2.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if g[f.index]], context='FACES'); bmesh.ops.delete(b2, geom=[f for f in b2.faces if not g[f.index]], context='FACES'); O = a + ax * L * t0
    mi = K.cor('seco', (84, 48, 30), .9); os_ = q.mat('osso_v', (234, 220, 186), .45, spec=.45); ou = q.mat('osso_d', (196, 150, 104), .8)
    def aba(bm_, s):                                                                        # borda grossa: a casca de tinta e cera dobra para dentro
        e = [x for x in bm_.edges if x.is_boundary and abs(T((x.verts[0].co + x.verts[1].co) / 2) - t0) < .14 and raio(x.verts[0].co) < .085]; prev = e
        for dr, dz in ((.0040, 0), (.0030, .012 * s), (.030, .016 * s)):
            r_ = bmesh.ops.extrude_edge_only(bm_, edges=prev); vs = [x for x in r_['geom'] if isinstance(x, bmesh.types.BMVert)]; fs = [x for x in r_['geom'] if isinstance(x, bmesh.types.BMFace)]; prev = [x for x in r_['geom'] if isinstance(x, bmesh.types.BMEdge)]
            for v in vs: d = (v.co - a) - ax * (v.co - a).dot(ax); k = max(0.02, 1 - dr / max(d.length, 1e-4)); v.co = a + ax * (v.co - a).dot(ax) + d * k + ax * dz
            for f in fs: f.material_index = 1; f.smooth = True
    aba(bm, -1); aba(b2, 1); c.data.materials.append(mi); m2 = D.meshes.new('mao_solta'); m2.materials.append(c.data.materials[0]); m2.materials.append(mi); b2.transform(Matrix.Translation(-O)); b2.to_mesh(m2); bm.to_mesh(c.data); mao = D.objects.new('mao_solta', m2); q.colecao('mao').objects.link(mao); mao.location = O
    def osso(of, r, z0, z1, s, nome, pai=None):
        n, k = 26, 14; VV = []; F_ = []
        for j in range(k):
            for i in range(n): t = i / n * 2 * math.pi; tt = j / (k - 1); z = z0 + (z1 - z0) * tt + (.010 * ruido1(t * 2, s) * (1 if tt == 1 else 0) + .004 * ruido1(t * 5, s) * (tt > .9)); rr = r * (1 + .05 * ruido1(t, s)) * (1 + .05 * math.sin(tt * 4 + s)); p = of[0] * u + of[1] * w + (u * math.cos(t) + w * math.sin(t) * .86) * rr + ax * z; VV.append(p)
        F_ = grade_f(n, k); base = len(VV); VV += [of[0] * u + of[1] * w + (VV[(k - 1) * n + i] - of[0] * u - of[1] * w - ax * (VV[(k - 1) * n + i].dot(ax))) * .55 + ax * VV[(k - 1) * n + i].dot(ax) for i in range(n)]; fundo = len(VV); VV += [of[0] * u + of[1] * w + (VV[base + i] - of[0] * u - of[1] * w - ax * VV[base + i].dot(ax)) * .9 + ax * (z1 - (.018 if z1 > z0 else -.018)) for i in range(n)]; VV.append(of[0] * u + of[1] * w + ax * (z1 - (.018 if z1 > z0 else -.018)))
        F2 = [((k - 1) * n + i, (k - 1) * n + (i + 1) % n, base + (i + 1) % n, base + i) for i in range(n)]; F3 = [(base + i, base + (i + 1) % n, fundo + (i + 1) % n, fundo + i) for i in range(n)] + [(fundo + i, fundo + (i + 1) % n, len(VV) - 1) for i in range(n)]
        o = malha_(nome, VV, F_ + F2 + F3, os_); o.data.materials.append(ou); [setattr(f, 'material_index', 1) for f in o.data.polygons[len(F_) + len(F2):]]; bm3 = bmesh.new(); bm3.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm3, faces=bm3.faces); bm3.to_mesh(o.data); bm3.free(); o.location = O if pai is None else (0, 0, 0)
        if pai is not None: o.parent = pai
        return o
    B['ossos'] = [osso((.012, .002), .0085, -.05, .040, 1.0, 'radio'), osso((-.013, -.003), .0075, -.05, .026, 2.4, 'ulna')]; [osso(x, r, .06, z, s, n, mao) for x, r, z, s, n in (((.012, .002), .0085, .004, 3.1, 'radio2'), ((-.013, -.003), .0075, -.006, 4.4, 'ulna2'))]; B.update(mao=mao, eixo=ax, quebra=O, L=L); return B
def chapeu_cow(A, cor=None):
    """chapéu de caubói (Pieter Ferreira, CC BY) no tamanho da cabeça"""
    ya, yb, mx, z = BT._miolo(A); v, M = importa(GL + 'chapeu_cow.glb', 'chapeu'); o = M[0]; P = np.array([p.co[:] for p in o.data.vertices]); a, b = P.min(0), P.max(0); c = (a + b) / 2; h = b[2] - a[2]; f = P[(P[:, 2] > a[2] + h * .30) & (P[:, 2] < a[2] + h * .42) & (np.abs(P[:, 0] - c[0]) < (b[0] - a[0]) * .30) & (np.abs(P[:, 1] - c[1]) < (b[1] - a[1]) * .30)]; fa, fb = f.min(0), f.max(0); fc = (fa + fb) / 2; print('COW', a.round(2), b.round(2), 'copa', fa.round(2), fb.round(2), 'cabeca', round(ya, 3), round(yb, 3), round(mx, 3)); kx = (2 * mx + .030) / (fb[0] - fa[0]); ky = (yb - ya + .034) / (fb[1] - fa[1]); k = (kx + ky) / 2; T_ = Matrix.Diagonal((kx, ky, k, 1)) @ Matrix.Translation((-fc[0], -fc[1], -(a[2] + h * .30))); o.data.transform(T_); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; no_osso(A, v, 'head', Matrix.Translation(V(0, (ya + yb) / 2, z)) @ Matrix.Rotation(rad(-5), 4, 'X')); BT.cabelo_baixo(A, z, ya, yb, mx); A.chap = v; return v
def recolhe_calca(A):
    """a calça recolhe 2,5 cm debaixo da camiseta: sem isso o bolso jeans fura o tecido e parece um remendo"""
    sm = lambda x: max(0, min(1, x)) ** 2 * (3 - 2 * max(0, min(1, x))); o, c = A.O['calca'], A.O['camiseta']; me = o.data; W = o.matrix_world; barra = min((c.matrix_world @ v.co).z for v in c.data.vertices); N_ = [v.normal.copy() for v in me.vertices]; w = [sm(((W @ v.co).z - barra - .012) / .04) * .025 for v in me.vertices]; print('CALCA barra', round(barra, 3), 'recolhidos', sum(x > 0 for x in w), 'de', len(w))
    for X in ([k.data for k in me.shape_keys.key_blocks] if me.shape_keys else [me.vertices]): [setattr(X[i], 'co', X[i].co - N_[i] * w[i]) for i in range(len(w)) if w[i] > 0]
    if me.shape_keys: [setattr(v, 'co', me.shape_keys.key_blocks[0].data[i].co) for i, v in enumerate(me.vertices)]
    return A
# ---------------------------------------------------------------- trem fantasma
def teia(c, r, n=12, voltas=7, rot=(0, 0, 0), s=1):
    m = D.materials.get('teia') or K.cor('teia', (206, 210, 214), .8); q_ = np.random.default_rng(s); A_ = sorted(q_.uniform(0, 2 * math.pi, 3)) and [2 * math.pi * k / n + q_.uniform(-.1, .1) for k in range(n)]; v = q.vazio('teia', c, [rad(x) for x in rot]); P = lambda a, R: V(math.cos(a) * R, 0, math.sin(a) * R); ve = q.PAI[0]; q.PAI[0] = v
    for a in A_: q.tubo('t', [P(a, 0), P(a, r * q_.uniform(.9, 1.15))], .0009, m, 4)
    for j in range(1, voltas + 1): R = r * j / voltas * .95; pts = [p for i in range(n) for p in (P(A_[i], R), P((A_[i] + (A_[(i + 1) % n] + (2 * math.pi if i == n - 1 else 0))) / 2, R * .90))]; q.tubo('t', pts, .0007, m, 4, True)
    q.PAI[0] = ve; return v
def arco(c, larg, alt, prof=.10, cor_=(150, 30, 34), n=26, cores=((255, 206, 120), (255, 70, 50))):
    """portal de madeira com lâmpadas em volta do nicho"""
    m = K.cor('arco_m%d' % cor_[0], cor_, .55); P = lambda k, e=0: (lambda t: V(c[0] + (-larg / 2 - e if t < .36 else larg / 2 + e if t > .64 else -math.cos((t - .36) / .28 * math.pi) * (larg / 2 + e)), c[1], c[2] + ((alt - larg / 2) * t / .36 if t < .36 else (alt - larg / 2) * (1 - t) / .36 if t > .64 else alt - larg / 2 + math.sin((t - .36) / .28 * math.pi) * (larg / 2 + e))))(k)
    N_ = 60; VV, F_ = [], []
    for i in range(N_ + 1):
        t = i / N_; a, b = P(t, 0), P(t, .17); VV += [a + V(0, -prof / 2, 0), b + V(0, -prof / 2, 0), b + V(0, prof / 2, 0), a + V(0, prof / 2, 0)]
    for i in range(N_):
        for j in range(4): F_.append((i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j))
    malha_('arco', VV, F_, m, liso=False); return [lampada(P((i + .5) / n, .085) + V(0, -prof / 2 - .012, 0), cores[i % len(cores)], .021, 11) for i in range(n)]
def trilhos(x0, x1, y, eixo='x', bitola=.72):
    a = D.materials.get('aco_t') or q.mat('aco_t', (150, 150, 158), .28, 1); md = K.cor('dorm', (62, 42, 32), .9)
    for s in (-1, 1): q.caixa('trilho', ((x0 + x1) / 2, y + s * bitola / 2, .055) if eixo == 'x' else (y + s * bitola / 2, (x0 + x1) / 2, .055), (x1 - x0, .045, .05) if eixo == 'x' else (.045, x1 - x0, .05), a, bisel=.006)
    for t in np.arange(x0 + .3, x1, .55): q.caixa('dormente', (t, y, .016) if eixo == 'x' else (y, t, .016), (.14, bitola + .4, .032) if eixo == 'x' else (bitola + .4, .14, .032), md, bisel=.006)
def enfeites():
    fantasma((-1.75, .35, 2.75), 14, 1.0, 1); fantasma((2.55, .30, 3.0), -12, 1.15, 4); fantasma((-3.4, .2, 2.95), 10, 1.2, 6); caveiras([((-.80, -.02, .22), 12, 1.0), ((.98, -.10, 0), -25, 1.1), ((1.22, .10, 0), 20, 1.0), ((-1.62, .30, 0), 30, 1.1)])
    for x in np.arange(-5.5, 5.6, .5): lampada((x, -.55 + .06 * math.sin(x * 3), 3.02 - .10 * abs(math.sin(x * 1.57))), ((255, 190, 90), (120, 255, 170), (255, 90, 170), (110, 180, 255))[int(round((x + 5.5) * 2)) % 4], .026, 9)
    r = np.random.default_rng(4); m = [K.cor('trapo%d' % i, c, .95) for i, c in enumerate(((54, 34, 78), (30, 22, 46), (84, 28, 50)))]
    for i in range(16): x = r.uniform(-5, 5); y = r.uniform(-.9, .6); w = r.uniform(.14, .3); h = r.uniform(.3, .8); n = 9; VV = [(x + (a / (n - 1) - .5) * w * (1 - .45 * b / 8 * r.uniform(.6, 1.2)), y + .03 * math.sin(a * 1.9 + i) * (b / 8 + .3), 3.42 - h * b / 8 * (1 if b < 8 else r.uniform(.8, 1.12))) for b in range(9) for a in range(n)]; malha_('trapo', VV, grade_f(n, 9, False), m[i % 3])
def tunel(luzf=1.0, expo=.35, nevoa=.045, arco_=True, frente_=False, enf=True):
    """corredor do trem fantasma: mural que brilha, nicho com arco de lâmpadas, trilho na frente, teias, caixão, lampião e fumaça baixa. O boneco fica em (0, .15, .22) olhando para -Y"""
    s = K.novo(.12, neblina=nevoa, cor_neblina=(.10, .06, .16), ceu='qwantani_night_puresky', forca=.0); s['expo'] = expo; E.AJUSTE[:] = [.12, 0, nevoa, .10, .06, .16, .55]
    preto = K.cor('parede_tf', (40, 26, 62), .8); q.caixa('chao', (0, -1.0, -.05), (12, 6.4, .1), K.tx('wood_floor_worn', 1.8, 'chao_tf', .55, cor=(120, 110, 120)), bisel=0); q.caixa('teto', (0, -1.0, 3.45), (12, 6.4, .1), preto, bisel=0); q.caixa('fundo', (0, 1.05, 1.7), (12, .1, 3.4), preto, bisel=0); q.caixa('frente', (0, -4.2, 1.7), (12, .1, 3.4), preto, bisel=0) if frente_ else None
    for x, n in ((-3.05, 'mural_a'), (3.05, 'mural_b')): K.quadro('mural', 5.0, 3.42, K.foto(n, TX + n + '.png', .7, .2), (x * .82, .985, 1.70)); K.luz('uv' + n, 'area', (x, -.5, 2.9), 52 * luzf, (.62, .55, 1), (x, 1, 1.2), 1.6, reflete=False)
    q.caixa('palco', (0, .45, .11), (1.9, 1.3, .22), K.tx('stained_pine', 1.2, 'palco', .6), bisel=.015); q.caixa('poste', (0, .42, 1.25), (.13, .13, 2.5), K.tx('stained_pine', .8, 'poste', .7), bisel=.01); [q.caixa('ripa', (sx * 5.4 / 2, .97, z), (3.4, .05, .10), K.cor('ripa', (96, 42, 32), .7), bisel=.01) for sx in (-1, 1) for z in (.10,)]
    L = arco((0, -.12, .22), 1.62, 2.55) if arco_ else []; trilhos(-6, 6, -1.75); [teia(c, r, rot=g, s=k) for k, (c, r, g) in enumerate((((-.60, -.02, 2.42), .42, (0, 0, 12)), ((.66, .1, 2.2), .34, (0, 30, -20)), ((1.9, .8, 2.9), .6, (0, 0, 0))))]
    peca('caixao', 1.95, filtro=lambda n: 'low3' in n, loc=(1.62, .62, 0), giro=-14); K.modelo('vintage_oil_lamp', (-1.25, -.02, 0), 30, 1.25); lampada((-1.25, -.02, .20), (255, 170, 80), .018, 30); K.luz('l_lamp', 'ponto', (-1.2, -.12, .34), 5 * luzf, (1, .62, .28), raio=.05, reflete=False)
    K.luz('l_verde', 'area', (-.55, -.95, .16), 15 * luzf, (.35, 1, .55), (0, .1, 1.5), .5, reflete=False); K.luz('l_mag', 'area', (1.0, .55, 2.5), 30 * luzf, (1, .25, .75), (0, .1, 1.5), .5, reflete=False); K.luz('l_azul', 'area', (-1.0, .7, 2.2), 22 * luzf, (.35, .60, 1), (0, .1, 1.5), .5, reflete=False); enfeites() if enf else None; K.luz('l_chave', 'area', (.75, -1.7, 2.35), 48 * luzf, (1, .88, .74), (0, 0, 1.45), .7, reflete=False)
    return s, L
def pisca(L, N, passo=5):
    """lâmpadas correndo em volta do arco"""
    for i, o in enumerate(L):
        for f in range(0, N, passo): a = ((f // passo + i) % 3 != 0); K.anima(o, f, None, None, .021 if a else .012)
def bracos_susto(A):
    """os dois braços levantados, dedos em garra"""
    p = V(*A.pos0) if hasattr(A, 'pos0') else V(0, 0, 0)
    for l, s in (('l', 1), ('r', -1)): A.solto(l, abre=13, frente=5, dobra=24, afasta=6)
    A.braco('l', np.array([p.x + .44, p.y - .30, p.z + 1.50]), un(np.array([.8, .3, -.6])), un(np.array([.25, -.45, .85])), un(np.array([.1, -.9, -.3])), pose=GARRA, ombro=8)
    A.braco('r', np.array([p.x - .42, p.y - .38, p.z + 1.22]), un(np.array([-.8, .3, -.6])), un(np.array([-.18, -.95, .22])), un(np.array([0, .2, -1])), pose=GARRA, ombro=6)
import poses as _PO
GARRA = {**_PO.ABERTA, **{d: tuple(x + y for x, y in zip(_PO.ABERTA[d], (12, 34, 26))) for d in ('index', 'middle', 'ring', 'pinky') if d in _PO.ABERTA}}
SUSTO = dict(jaw=0)
def mao_cabo(A, l, c, eixo, palma, raio, pose, cotovelo, ao_longo=.080, ombro=4):
    """leva a mão até o cabo: c = ponto do cabo no meio da mão; eixo = para onde aponta o lado do indicador; palma = para onde olha a palma"""
    a = un(np.asarray(eixo, float)); p = np.asarray(palma, float); p = un(p - a * (p @ a)); m = np.cross(a, p) * (1 if l == 'l' else -1); A.braco(l, np.asarray(c, float) - m * ao_longo - p * (raio + .0165), un(np.asarray(cotovelo, float)), m, p, pose=pose, ombro=ombro)
