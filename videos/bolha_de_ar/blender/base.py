"""Short da bolha de ar: o que é comum às cenas. Usa o estúdio azul, as câmeras e as ajudas dos Shorts do raio e da mulher congelada."""
import bpy, os, sys, math, random, json, importlib.util, numpy as np, bmesh
from mathutils import Vector, Matrix
AQ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('base_gelo', AQ + '/../../mulher_congelada/blender/base.py'); BG = importlib.util.module_from_spec(_s); _s.loader.exec_module(BG); BR = BG.BR
TX = AQ + '/tex/'; LI = json.load(open(AQ + '/../linha.json'))['cenas']; BR.LI = BG.LI = LI; BR.TX = TX; globals().update({k: v for k, v in vars(BG).items() if not k.startswith('_') and k not in ('AQ', 'TX', 'LI', 'ATOR', 'moca', 'jaqueta', 'ROSTOS', 'OLHO', 'PELE', 'G_')})
OK_ = os.environ.get('OKENE', '/tmp/claude-0/s/667494073717/scratchpad/okene'); ATORES = dict(cozinheiro=OK_ + '/ator/vestido_ator.blend', harrison=OK_ + '/ator/okoro_ator.blend', mergulhador=OK_ + '/ator/nemo_ator.blend'); PELE = lambda n: OK_ + '/tex/' + n; un = atuar.un
OH, OM = V(0, -.1325, 1.7576), V(0, -.1371, 1.7978)                                       # meio dos olhos em pé: Harrison e mergulhador
def ossoT(A): return Matrix.Translation(Vector(A.pos0)) @ Matrix.Rotation(math.radians(A.giro), 4, 'Z')
def recolhe(A, n):
    """some com uma peça do ator sem tirar da cena (o motor precisa que ela exista)"""
    o = A.O[n]; me = o.data; [o.modifiers.remove(m_) for m_ in list(o.modifiers) if m_.type != 'ARMATURE']; c = o.matrix_world.inverted() @ (ossoT(A) @ V(0, .02, 1.05)); B = [c + v.co * 1e-4 for v in me.vertices]
    for k in (me.shape_keys.key_blocks if me.shape_keys else []): [setattr(k.data[i], 'co', b) for i, b in enumerate(B)]
    for v, b in zip(me.vertices, B): v.co = b
    o.vertex_groups.clear(); o.vertex_groups.new(name='pelvis').add(list(range(len(B))), 1, 'REPLACE')
def infla(A, d=.0028):
    """a roupa de mergulho tem espessura: o corpo cresce um pouco, menos na cabeça"""
    o = A.O['corpo']; me = o.data; gi = {g.index: g.name for g in o.vertex_groups}; e = o.matrix_world.to_scale().x; N_ = [v.normal.copy() for v in me.vertices]; w = []
    for v in me.vertices: g = {gi[x.group]: x.weight for x in v.groups}; s_ = sum(g.values()) or 1; cab = sum(p for n, p in g.items() if n.startswith('head')) / s_; mao = sum(p for n, p in g.items() if n.startswith(('hand', 'index', 'middle', 'ring', 'pinky', 'thumb'))) / s_; w.append((1 - cab) * (1 - .55 * mao))
    for k in me.shape_keys.key_blocks:
        for i, p in enumerate(w): k.data[i].co = k.data[i].co + N_[i] * (d * p / e)
def encolhe(A):
    """a pele por baixo da cueca recua (11 mm no quadril, 35% da grossura na coxa): nunca fura o pano"""
    o = A.O['corpo']; me = o.data; W = ossoT(A).inverted() @ o.matrix_world; WI = W.inverted(); C0 = [W @ v.co for v in me.vertices]; e = o.matrix_world.to_scale().x; ei = {s_: [ossoT(A).inverted() @ Vector(A.P(f'{b}_{l}')) for b in ('thigh', 'calf')] for l, s_ in (('l', 1), ('r', -1))}; N_ = [v.normal.copy() for v in me.vertices]; D_ = {}
    for i, c in enumerate(C0):
        if abs(c.x) > .26 or not .84 < c.z < 1.08: continue
        a, b = ei[1 if c.x > 0 else -1]; t = (c.z - a.z) / (b.z - a.z); x = a.lerp(b, t); k = sm((c.z - .848) / .022) * sm((.995 - c.z) / .05); d = -N_[i] * (.011 * sm((c.z - .850) / .02) * sm((1.075 - c.z) / .02) / e); alvo = W @ (me.vertices[i].co + d); alvo += V(x.x - c.x, x.y - c.y, 0) * .35 * k; D_[i] = WI @ alvo - me.vertices[i].co
    for kb in me.shape_keys.key_blocks:
        for i, d in D_.items(): kb.data[i].co = kb.data[i].co + d
    import bmesh                                                                              # e a pele que nunca aparece sai de vez (só as faces: os pontos ficam, para não mudar a numeração)
    bm = bmesh.new(); bm.from_mesh(me); esc = [i for i, c in enumerate(C0) if abs(c.x) < .22 and .868 - .034 * max(0, 1 - abs(c.x) / .13) < c.z < 1.055]; esc = set(esc); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in esc for v in f.verts)], context='FACES_ONLY'); bm.to_mesh(me); bm.free()
def calca_sapato(A, glb):
    """põe no ator o sapato do .glb do mesmo corpo (o ator de cinema vem sem) e tira a pele que fica escondida pela calça e pelo sapato"""
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=glb); nv = [o for o in D.objects if o not in a]; sp = next(o for o in nv if o.type == 'MESH' and 'sapatos' in o.name.lower()); o = A.O['sapatos']; W = ossoT(A); me = sp.data.copy(); P = [W @ (sp.matrix_world @ v.co) for v in me.vertices]; I = o.matrix_world.inverted(); [setattr(v, 'co', I @ p) for v, p in zip(me.vertices, P)]; print('SAPATO', len(P), 'z', round(min(p.z for p in P), 3), round(max(p.z for p in P), 3), 'pé', A.P('foot_l').round(3))
    G = [(g.index, g.name) for g in sp.vertex_groups]; o.vertex_groups.clear(); o.data = me; me.name = 'sapatos_m'; [o.vertex_groups.new(name=n) for _, n in G]; m = D.materials.get('sapatos') or K.cor('sapatos', (30, 26, 24), .5); m.name = 'sapatos'; me.materials.clear(); me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]
    for x in nv: D.objects.remove(x, do_unlink=True)
    c = A.O['corpo']; M_ = W.inverted() @ c.matrix_world; esc = {i for i, w in ((v.index, M_ @ v.co) for v in c.data.vertices) if w.z < .92 and abs(w.x) < .32}; bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in esc for v in f.verts)], context='FACES_ONLY'); bm.to_mesh(c.data); bm.free()
def colete(A):
    """a camiseta do ator vira o colete-arnês: sem mangas e mais afastado do corpo"""
    o = A.O['camiseta']; me = o.data; uvc = np.fromfile(bpy.context.scene['ator_tex'] + '/camiseta_uv.bin', np.float32); 'UV' in me.uv_layers or me.uv_layers.new(name='UV').data.foreach_set('uv', uvc); T = ossoT(A).inverted() @ o.matrix_world; N_ = [v.normal.copy() for v in me.vertices]; e = o.matrix_world.to_scale().x
    for v, n in zip(me.vertices, N_): v.co = v.co + n * (.011 / e)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.transform(bm, matrix=T, verts=bm.verts); [bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=(s_ * .186, 0, 1.42), plane_no=Vector((s_, 0, .13)).normalized(), clear_outer=True) for s_ in (-1, 1)]; bmesh.ops.transform(bm, matrix=T.inverted(), verts=bm.verts); bm.to_mesh(me); bm.free()
    [o.modifiers.remove(m) for m in list(o.modifiers) if m.type not in ('ARMATURE',)]; x = o.modifiers.new('alisa', 'CORRECTIVE_SMOOTH'); x.factor, x.iterations, x.smooth_type = .5, 12, 'LENGTH_WEIGHTED'; x = o.modifiers.new('esp', 'SOLIDIFY'); x.thickness = .008 / e; x.offset = 1
def bota(A):
    """bota de borracha: o pé engrossado e fundido (os dedos somem)"""
    o = A.O['corpo']; T = ossoT(A).inverted() @ o.matrix_world; e = o.matrix_world.to_scale().x; bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (T @ v.co).z > .185], context='VERTS'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5 / e)
    for v in bm.verts: v.co = v.co + v.normal * (.007 / e)
    bmesh.ops.holes_fill(bm, edges=[x for x in bm.edges if x.is_boundary], sides=0); me = D.meshes.new('bota'); bm.to_mesh(me); bm.free(); me.transform(T); b = D.objects.new('bota', me); bpy.context.scene.collection.objects.link(b); m = b.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .0085; m.use_smooth_shade = True; m = b.modifiers.new('s', 'SMOOTH'); m.factor, m.iterations = .5, 9; bpy.context.view_layer.update(); me2 = D.meshes.new_from_object(b.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(b)
    from mathutils.kdtree import KDTree
    P = [(T @ v.co, v) for v in o.data.vertices if (T @ v.co).z < .25]; kd = KDTree(len(P)); [kd.insert(p, i) for i, (p, _) in enumerate(P)]; kd.balance(); gi = {g.index: g.name for g in o.vertex_groups}; b = q.obj('bota', me2, K.cor('borracha_bota', (34, 37, 43), .55, spec=.4), liso=True); G = {}
    for v in me2.vertices:
        s = 'l' if v.co.x > 0 else 'r'; f = min(1, max(0, (.13 - v.co.z) / .05)); fr = min(1, max(0, (-v.co.y - .10) / .05))
        for n, w in (('foot_' + s, f * (1 - fr)), ('ball_' + s, f * fr), ('calf_' + s, 1 - f)):
            if w > .01: (G.get(n) or G.setdefault(n, b.vertex_groups.new(name=n))).add([v.index], w, 'REPLACE')
    me2.transform(A.arm.matrix_world.inverted() @ ossoT(A)); b.parent = A.arm; b.matrix_parent_inverse = Matrix(); m = b.modifiers.new('rig', 'ARMATURE'); m.object = A.arm; b['viva'] = 1; return b
def no_osso(A, o, osso, M):
    """prende uma peça rígida ao osso, com M = lugar dela com o ator em pé, parado, na origem"""
    b = A.arm.data.bones[osso]; o.parent = A.arm; o.parent_type = 'BONE'; o.parent_bone = osso; o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix(); bpy.context.view_layer.update(); alvo = ossoT(A) @ M; o.matrix_basis = o.matrix_world.inverted() @ alvo; bpy.context.view_layer.update()
def arred(w, h, r, n=96):
    """contorno de retângulo de cantos redondos (n pontos, meia largura w, meia altura h)"""
    P = []; L = [(w - r, h - r, 0), (-(w - r), h - r, 90), (-(w - r), -(h - r), 180), (w - r, -(h - r), 270)]; k = n // 4
    for cx, cz, a0 in L:
        for i in range(k): a = math.radians(a0 + 90 * i / (k - 1)); P.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return P
def pele_de(nome, aneis, m, fecha=False):
    """liga contornos com o mesmo número de pontos"""
    n = len(aneis[0]); V_ = [p for a in aneis for p in a]; F_ = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(aneis) - 1) for i in range(n)]
    if fecha: F_.append(tuple(range(len(V_) - n, len(V_))))
    me = D.meshes.new(nome); me.from_pydata(V_, [], F_); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return q.obj(nome, me, m, liso=True)
def capacete(nome='cap'):
    """capacete rígido de mergulho comercial, centrado no meio dos olhos (0, 0, 0), frente para -Y. Devolve o vazio que segura tudo"""
    r = q.vazio(nome); velho = q.PAI[0]; q.PAI[0] = r; am = K.cor('fibra', (246, 186, 20), .28, spec=.6); cr = q.mat('cromo', (214, 218, 222), .22, 1); la = q.mat('latao', (206, 160, 80), .30, 1); pr = K.cor('borr', (24, 26, 30), .6); C = V(0, .082, .005); R_ = V(.137, .150, .168); YF = .034                                             # YF: o visor fica perto do rosto
    def casca(a, z, fora=0.0):                                                                     # a = ângulo em volta (0 = frente), z = -1..1
        e = 2.5; c = max(0, 1 - abs(z) ** e) ** (1 / e); x, y = math.sin(a), -math.cos(a); k = (abs(x) ** e + abs(y) ** e) ** (-1 / e) * .55 + .45; return C + V(x * k * c * (R_.x + fora), y * k * c * (R_.y + fora), z * (R_.z + fora))
    na, nz = 128, 72; W_, H_ = .096, .072; VV = [casca(2 * math.pi * i / na, math.sin(math.radians(-58 + 148 * j / nz))) for j in range(nz + 1) for i in range(na)]; F_ = []
    for j in range(nz):
        for i in range(na):
            f = (j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i); c = sum((VV[k] for k in f), V(0, 0, 0)) / 4
            if not (c.y < 0 and abs(c.x) < W_ - .006 and abs(c.z + .004) < H_ - .006): F_.append(f)
    me = D.meshes.new(nome); me.from_pydata([tuple(v) for v in VV], [], F_); me.materials.append(am); me.materials.append(K.cor('forro', (150, 162, 172), .7)); o = q.obj('casco', me, None, liso=True); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .005; s.offset = -1; s.material_offset = 1; s.material_offset_rim = 1
    P = lambda w, h, rr, y: [(x, y + YF, z - .004) for x, z in arred(w, h, rr)]
    pele_de('moldura', [P(W_ + .012, H_ + .012, .040, -.030), P(W_ + .010, H_ + .010, .038, -.098), P(W_ + .002, H_ + .002, .034, -.104), P(W_ - .004, H_ - .004, .030, -.102)], am); pele_de('moldura_d', [P(W_ - .004, H_ - .004, .030, -.102), P(W_ - .006, H_ - .006, .030, -.085), P(W_ + .004, H_ + .004, .034, -.060)], pr); pele_de('aro', [P(W_ + .006, H_ + .006, .036, -.100), P(W_ + .006, H_ + .006, .036, -.1095), P(W_ + .003, H_ + .003, .034, -.1125), P(W_ - .010, H_ - .010, .028, -.1125), P(W_ - .012, H_ - .012, .027, -.108), P(W_ - .012, H_ - .012, .027, -.098)], cr)
    pele_de('visor', [P((W_ - .006) * k, (H_ - .006) * k, .030 * k, -.1035 - .004 * (1 - k * k)) for k in (1, .8, .55, .3, .1)], cristal('visor', (232, 244, 250), 100), True); L = arred(W_ - .002, H_ - .002, .032, 96)
    for i in range(3, 96, 8): x, z = L[i]; q.torno('paraf', [(0, .0045), (.0042, .0045), (.0050, .0025), (.0050, -.001)], la, 6, (x, -.1125 + YF, z - .004), (math.pi / 2, 0, 0))
    q.torno('nariz_k', [(0, .030), (.011, .030), (.013, .026), (.013, .010), (.007, .009), (.007, 0)], cr, 24, (0, -.090 + YF, -.090), (math.pi / 2, 0, 0)); [q.caixa('nariz_d', (.0125 * math.sin(k * .785), -.108 + YF, -.090 + .0125 * math.cos(k * .785)), (.003, .014, .003), cr, bisel=.0005) for k in range(8)]
    q.torno('reg', [(0, .050), (.030, .050), (.040, .044), (.045, .034), (.045, .010), (.040, 0), (.036, -.03)], pr, 48, (0, -.072 + YF * .6, -.138), (math.radians(82), 0, 0)); q.torno('reg_a', [(.0455, .012), (.049, .014), (.049, .026), (.0455, .028)], cr, 48, (0, -.072 + YF * .6, -.138), (math.radians(82), 0, 0)); K.disco('reg_m', .030, K.foto('marca_reg', TX + 'marca_reg.png', .45, .4), (0, -.1220 + YF * .6, -.1452), (8, 0, 0), 0, 48, 3)
    for sx in (-1, 1): q.tubo('escape', [(sx * .030, -.085, -.155), (sx * .070, -.094, -.158), (sx * .115, -.070, -.140), (sx * .150, -.020, -.105), (sx * .166, .035, -.080)], .0165, pr); q.torno('fone', [(0, .020), (.030, .020), (.036, .014), (.036, 0)], am, 32, (sx * .132, .085, -.012), (0, sx * math.pi / 2, 0)); q.torno('fone_a', [(0, .0225), (.012, .0225), (.014, .019)], cr, 24, (sx * .132, .085, -.012), (0, sx * math.pi / 2, 0))
    q.caixa('bloco', (-.148, .020, -.062), (.034, .060, .044), cr, bisel=.006, seg=4); [q.torno('volante', [(0, .034), (.014, .034), (.0165, .030), (.0165, .018), (.006, .016), (.006, 0)], K.cor('vol' + str(i), c, .4), 24, p, e) for i, (c, p, e) in enumerate((((196, 32, 32), (-.150, -.010, -.062), (math.pi / 2, 0, 0)), ((30, 92, 176), (-.165, .024, -.060), (0, -math.pi / 2, 0))))]; q.tubo('cano_ar', [(-.150, .010, -.082), (-.146, -.040, -.118), (-.100, -.088, -.146), (-.044, -.092, -.142)], .0075, cr)
    q.tubo('alca', [(0, -.055, .160), (0, -.045, .196), (0, .010, .214), (0, .090, .216), (0, .150, .200), (0, .170, .150)], .0075, cr); q.torno('gola_a', [(.112, -.012), (.126, -.012), (.130, -.008), (.130, .014), (.124, .020), (.112, .020)], cr, 64, (0, .076, -.148)); q.torno('gola_b', [(.110, 0), (.118, -.012), (.110, -.030), (.092, -.052), (.080, -.066)], K.cor('gola_n', (24, 27, 32), .75), 64, (0, .070, -.160)); q.caixa('fecho', (0, .214, -.146), (.030, .018, .030), cr, bisel=.004)
    for sx in (-1, 1):                                                                             # lanterna de um lado e câmera do outro
        q.torno('lant', [(0, 0), (.013, 0), (.015, .004), (.015, .060), (.021, .068), (.021, .082), (.018, .084)], pr, 32, (sx * .078, -.010, .140), (math.pi / 2, 0, 0)); q.torno('lente_l', [(0, .001), (.0175, .001), (.0175, 0)], K.tela('luz_lanterna', None, 26, (222, 238, 255)) if sx > 0 and 'luz_lanterna' not in D.materials else D.materials['luz_lanterna'] if sx > 0 else K.cor('lente_c', (26, 34, 60), .08, spec=.9), 24, (sx * .078, -.092, .140), (math.pi / 2, 0, 0)); q.caixa('sup_l', (sx * .078, .012, .122), (.012, .05, .020), cr, bisel=.002)
    M_ = K.foto('marca_cap', TX + 'marca_cap.png', .30, .5); n1, n2 = 14, 5; VV, U_, F_ = [], [], []
    for j in range(n2 + 1):
        for i in range(n1 + 1): VV.append(tuple(casca((i / n1 - .5) * .72, .60 + j / n2 * .215, .0012))); U_.append((i / n1, j / n2))
    F_ = [(j * (n1 + 1) + i, j * (n1 + 1) + i + 1, (j + 1) * (n1 + 1) + i + 1, (j + 1) * (n1 + 1) + i) for j in range(n2) for i in range(n1)]; me = D.meshes.new('marca_f'); me.from_pydata(VV, [], F_); u = me.uv_layers.new(name='UV'); [setattr(u.data[l.index], 'uv', U_[l.vertex_index]) for l in me.loops]; q.obj('marca_f', me, M_, liso=True); q.PAI[0] = velho; return r
def cilindro(nome='garrafa'):
    """garrafa de emergência nas costas, de cabeça para baixo"""
    r = q.vazio(nome); velho = q.PAI[0]; q.PAI[0] = r; cr = D.materials.get('cromo') or q.mat('cromo', (214, 218, 222), .22, 1); am = D.materials.get('fibra') or K.cor('fibra', (246, 186, 20), .28, spec=.6); q.torno('tanque', [(0, .27), (.030, .268), (.060, .250), (.078, .222), (.082, .19), (.082, -.23), (.076, -.25), (.03, -.258), (0, -.258)], am, 48); q.torno('t_pesc', [(.018, .265), (.020, .30), (.014, .305), (.014, .33), (0, .33)], cr, 24)
    q.torno('t_vol', [(0, .05), (.018, .05), (.021, .044), (.021, .03), (.007, .028), (.007, 0)], K.cor('t_volp', (30, 32, 36), .6), 20, (0, 0, .315), (0, math.pi / 2, 0)); [q.torno('t_cinta', [(.0825, -.016), (.086, -.015), (.086, .015), (.0825, .016)], K.cor('t_cintap', (30, 32, 36), .7), 48, (0, 0, z)) for z in (-.12, .12)]; q.PAI[0] = velho; return r
def luz_dentro(A, w=1.6):
    """luzinha dentro do capacete: sem ela o rosto some atrás do visor"""
    o = K.luz('dentro_cap', 'area', (0, 0, 0), w, (1, .97, .92), None, .10, reflete=False); no_osso(A, o, 'head', Matrix.Translation((OM if A.quem == 'mergulhador' else OH) + V(0, -.058, .066)) @ V(0, .10, -.12).to_track_quat('-Z', 'Y').to_matrix().to_4x4()); return o
def equipa(A):
    """capacete, garrafa e o ponto de onde sai o umbilical"""
    c = capacete(); no_osso(A, c, 'head', Matrix.Translation(OM if A.quem == 'mergulhador' else OH)); g = cilindro(); no_osso(A, g, 'spine_03', Matrix.Translation(V(0, .205, 1.30)) @ Matrix.Rotation(math.pi, 4, 'X')); A.cap = c; A.gar = g; luz_dentro(A); return A
def pessoa(quem, pos=(0, 0, 0), giro=0, tex=None, roupa='cueca'):
    """roupa: 'cueca' | 'camisa' | 'mergulho'"""
    A = atuar.Ator(ATORES[quem], pos, giro); A.pos0 = pos; A.quem = quem; bpy.context.scene['ator_tex'] = PELE(tex or quem)
    if quem != 'cozinheiro': A.O['calca']['sem_liso'] = 1                                                             # a cueca já vem lisa: o alisador de calça afundava o pano na pele
    if quem == 'cozinheiro': calca_sapato(A, os.path.dirname(os.path.abspath(__file__)) + '/../../biblioteca3d/personagens/realistas/okoro_vestido.glb')
    if roupa == 'cueca': encolhe(A)
    if roupa == 'cueca': recolhe(A, 'camiseta')
    if roupa == 'mergulho': infla(A); colete(A); recolhe(A, 'calca'); bota(A); equipa(A)
    if roupa == 'camisa': o = A.O['camiseta']; [o.modifiers.remove(m) for m in list(o.modifiers) if m.type not in ('ARMATURE',)]; x = o.modifiers.new('alisa', 'CORRECTIVE_SMOOTH'); x.factor, x.iterations, x.smooth_type = .5, 14, 'LENGTH_WEIGHTED'
    return A
def umbilical(A, ancora, n=90, folga=.25, N=1, nome='umb'):
    """três mangueiras trançadas (amarela, azul e preta) que saem das costas e vão até ancora(f); acompanham o corpo"""
    ms = [K.cor('umb_a', (246, 190, 30), .45), K.cor('umb_b', (30, 110, 200), .45), K.cor('umb_c', (30, 32, 36), .55)]; out = []; seg = 10
    def linha(f):
        b = A.arm.pose.bones['spine_03']; M = A.arm.matrix_world @ b.matrix @ (A.arm.matrix_world @ b.bone.matrix_local).inverted() @ ossoT(A) if False else (A.arm.matrix_world @ b.matrix) @ (b.bone.matrix_local.inverted() @ A.arm.matrix_world.inverted()) @ ossoT(A); p0, d0 = M @ V(-.10, .14, 1.22), (M.to_3x3() @ V(-.25, .75, .55)).normalized(); p3 = Vector(ancora(f)); L = (p3 - p0).length; t = np.linspace(0, 1, n)[:, None]; w = np.array([math.sin(3 * x + f * .05) * math.sin(math.pi * x) for x in np.linspace(0, 1, n)])[:, None]
        a, b_, c, d = [np.array(v[:]) for v in (p0, p0 + d0 * L * .35, p3 - V(0, 0, 1) * L * folga, p3)]; return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b_ + 3 * (1 - t) * t * t * c + t ** 3 * d + w * np.array([.05, .03, 0]) * L * .4
    def malha_(f, k):
        P = linha(f); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; X = np.cross(T, [.3, .1, 1.]); X /= np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(T, X); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); a = s * 26 + k * 2.094; C_ = P + (X * np.cos(a)[:, None] + Y * np.sin(a)[:, None]) * .0115; g = np.linspace(0, 2 * np.pi, seg, endpoint=False); return (C_[:, None] + (X[:, None] * np.cos(g)[None, :, None] + Y[:, None] * np.sin(g)[None, :, None]) * .0098).reshape(-1, 3)
    F_ = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)]; bpy.context.view_layer.update()
    for k in range(3): o = viva(f'{nome}{k}', ms[k], malha_(0, k), F_); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; out.append(o)
    def h(sc, dg=None): [(o.data.vertices.foreach_set('co', malha_(sc.frame_current, k).astype(np.float32).ravel()), o.data.update()) for k, o in enumerate(out)]
    bpy.app.handlers.frame_change_post.append(h); return out
def so_malha(A, nome, tex, rosto=False):
    """o segundo ator da cena vira malha comum que se mexe (o motor só tem um ator de pele completa)"""
    for n, o in list(A.O.items()):
        if n in ('esqueleto', 'mira') or n.endswith('_piv'): continue
        if n == 'corpo' or (n == 'camiseta' and A.quem == 'mergulhador'):
            if n == 'corpo' and o.data.shape_keys: (o.shape_key_clear())
            solda_(o.data); f = PELE(tex) + ('/pele0.webp' if n == 'corpo' else '/camiseta.webp'); o.data.materials.clear(); o.data.materials.append(K.foto(f'{nome}_{n}', f, .55, .35)); o.name = f'{nome}_{n}'; o['viva'] = 1
            for x in o.modifiers:
                if x.type == 'SUBSURF': x.levels = 1
        else: D.objects.remove(o, do_unlink=True); A.O.pop(n)
    A.arm.name = nome + '_esq'; return A
def solda_(me): bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(me); bm.free()
# ---------------------------------------------------------------- bolhas e água
def esfera(n=12, m=8):
    P = [(0, 0, 1.)] + [(math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n), math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n), math.cos(math.pi * j / m)) for j in range(1, m) for i in range(n)] + [(0, 0, -1.)]; F_ = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in range(1, m - 1) for i in range(n)]; u = 1 + (m - 2) * n; F_ += [(u + i, len(P) - 1, u + (i + 1) % n) for i in range(n)]; return np.array(P), [t for f in F_ for t in ([f] if len(f) == 3 else [f[:3], (f[0], f[2], f[3])])]
def bolhas(nome, n, onde, raio, m=None, semente=1):
    """n bolhas redondas; onde(f) -> (n, 3), NaN = escondida; raio: vetor de n"""
    E_, Fe = esfera(); m = m or D.materials.get('bolha') or K.cor('bolha', (236, 246, 252), .06, spec=1.0); Fc = [tuple(k + i * len(E_) for k in f) for i in range(n) for f in Fe]; raio = np.broadcast_to(raio, (n,)); a = np.random.default_rng(semente).uniform(0, 6, n)
    ref = np.full((n, 3), np.nan)
    for f in range(0, 100, 2): p = np.asarray(onde(f), float); k = np.isnan(ref[:, 0]) & np.isfinite(p).all(1); ref[k] = p[k]
    ref = np.where(np.isnan(ref), 0, ref) - (0, 0, 40.)                                         # escondida = 40 m embaixo do próprio lugar: empilhar todas num ponto deixa o RAIO até 20 vezes mais lento
    def pos(f): p = onde(f); ok = np.isfinite(p).all(1); w = 1 + .12 * np.sin(f * .9 + a); e = np.stack([w, w, 2 - w], 1) * raio[:, None] * ok[:, None]; return (E_[None] * e[:, None] + np.where(ok[:, None], p, ref)[:, None]).reshape(-1, 3)
    o = viva(nome, m, pos(0), Fc); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; K.por_quadro(lambda f: (o.data.vertices.foreach_set('co', pos(f).astype(np.float32).ravel()), o.data.update())); return o
def sopro(boca, n=40, cada=1.0, dura=.55, vel=.45, abre=.10, semente=1, rmin=.003, rmax=.013, t0=0.0):
    """bolhas que saem de boca(f) em sopros e sobem abrindo; devolve onde(f), raio"""
    r = np.random.default_rng(semente); k = r.integers(-4, 40, n); nasce = t0 + k * cada + r.uniform(0, dura, n); per = cada * 6; nasce = nasce % per; v = vel * r.uniform(.7, 1.3, n); d = r.normal(0, abre, (n, 2)); a = r.uniform(0, 6, n); R_ = r.uniform(rmin, rmax, n)
    def onde(f):
        t = f / 30; i = (t - nasce) % per; q0 = np.array([boca(f - x * 30)[:] for x in np.minimum(i, 3.0)]); x = np.stack([q0[:, 0] + d[:, 0] * i + .012 * np.sin(i * 9 + a), q0[:, 1] + d[:, 1] * i + .012 * np.cos(i * 8 + a), q0[:, 2] + v * i * (1 + .5 * i)], 1); x[i > 3.0] = np.nan; return x
    return onde, R_
def marinha(n, centro, lado=2.4, semente=3, tam=.0011):
    """poeira que flutua na água"""
    r = np.random.default_rng(semente); U_ = r.random((n, 3)) * lado - lado / 2; a = r.uniform(0, 6, (n, 3)); m = D.materials.get('poeira') or K.tela('luz_poeira', None, .8, (214, 232, 246)); c = np.array(centro, float); return particulas('poeira', n, m, lambda f: c + U_ + .02 * np.sin(f * .04 + a), tam, semente)
# ---------------------------------------------------------------- casco com escotilha
def parede_casco(y=0.0, z=1.35, r=.34, tinta='aco_azul', larg=3.2, alt=2.7, fundo=1.0, porta=True, x=0.0):
    """chapa do navio em pé, com escotilha redonda escura no meio (r = raio do buraco), rebites, aro e tampa aberta"""
    m = q.mat(tinta, rug=.5, tex=TX + tinta + '.png', escala=1.1, spec=.4); es = K.cor('dentro', (10, 16, 24), .8); ac = q.mat('aco_e', rug=.62, tex=TX + 'aco_escuro.png', escala=.6, spec=.5); n = 96; C = [(x + r * 1.10 * math.cos(2 * math.pi * i / n), z + r * 1.10 * math.sin(2 * math.pi * i / n)) for i in range(n)]; Q_ = []
    for i in range(n): a = 2 * math.pi * i / n; k = min(larg / 2 / max(1e-6, abs(math.cos(a))), alt / 2 / max(1e-6, abs(math.sin(a)))); Q_.append((x + k * math.cos(a), z + k * math.sin(a)))
    me = D.meshes.new('chapa'); VV = [(a, y, b) for a, b in C] + [(a, y, b) for a, b in Q_] + [(a, y + .03, b) for a, b in Q_]; F_ = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)]; me.from_pydata(VV, [], F_); u = me.uv_layers.new(name='UV'); [setattr(u.data[l.index], 'uv', (me.vertices[l.vertex_index].co.x / 1.1, me.vertices[l.vertex_index].co.z / 1.1)) for l in me.loops]; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); q.obj('chapa', me, m)
    q.torno('aro_e', [(r, .10), (r, -.055), (r + .012, -.068), (r + .055, -.068), (r + .068, -.055), (r + .072, -.004), (r + .15, -.004), (r + .15, .004)], ac, 96, (x, y, z), (-math.pi / 2, 0, 0)); [q.torno('reb', [(0, .011), (.008, .009), (.012, .003), (.012, 0)], ac, 12, (x + (r + .112) * math.cos(a), y - .004, z + (r + .112) * math.sin(a)), (math.pi / 2, 0, 0)) for a in np.arange(0, 6.28, math.pi / 9)]
    q.torno('tunel', [(r + .002, 0), (r + .02, .3), (r + .3, .5), (r + .5, fundo), (0, fundo)], es, 64, (x, y + .05, z), (-math.pi / 2, 0, 0))
    for k in range(-3, 4):
        for s in (-1, 1): abs(k * .42) > r + .20 and q.torno('reb2', [(0, .010), (.009, .008), (.013, .002), (.013, 0)], ac, 10, (x + k * .42 + .06 * s, y, z + .9 * s), (math.pi / 2, 0, 0))
    for s in (-1, 1): q.caixa('viga', (x + s * (r + .42), y - .035, z), (.05, .07, alt), ac, bisel=.004)
    if porta: P_ = q.vazio('porta'); P_.location = (x + r + .13, y - .05, z); P_.rotation_euler = (0, 0, math.radians(-112)); vv = q.PAI[0]; q.PAI[0] = P_; q.torno('tampa', [(0, -.02), (r * .5, -.03), (r + .05, -.012), (r + .06, 0), (r + .06, .03), (0, .03)], ac, 72, (-r - .13, 0, 0), (-math.pi / 2, 0, 0)); q.torno('vol_t', [(.12, -.008), (.128, 0), (.12, .008), (.112, 0), (.12, -.008)], q.mat('cromo2', (190, 196, 202), .3, 1), 48, (-r - .13, -.10, 0), (math.pi / 2, 0, 0)); [q.caixa('raio_t', (-r - .13, -.10, 0), (.235, .014, .014), D.materials['cromo2'], bisel=.003, giro=(0, a, 0)) for a in (0, 60, 120)]; q.PAI[0] = vv

# ---------------------------------------------------------------- mãos que fecham encostando, sem atravessar
DD = ('index', 'middle', 'ring', 'pinky')
def ponta_(A, d, l): a, b = A.P(f'{d}_03_{l}'), A.P(f'{d}_02_{l}'); return a + un(a - b) * (.024 if d == 'thumb' else .021)
def capsulas(A, l, extra=0.0):
    """a mão em cápsulas (a, b, raio): dedos e palma"""
    C = []
    for d in DD + ('thumb',): p = [A.P(f'{d}_0{k}_{l}') for k in (1, 2, 3)] + [ponta_(A, d, l)]; r = .0105 if d == 'thumb' else .0088; C += [(p[k], p[k + 1], r * (1.12 - .08 * k) + extra) for k in range(3)]
    h = A.P('hand_' + l); C += [(h, A.P(f'{d}_01_{l}'), .0135 + extra) for d in DD]; C.append((h, A.P('thumb_02_' + l), .0145 + extra)); C.append((A.P('lowerarm_' + l) * .3 + h * .7, h, .026 + extra)); return C
def dist_seg(p1, q1, p2, q2):
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2; a, e, f = d1 @ d1, d2 @ d2, d2 @ r; c, b = d1 @ r, d1 @ d2; dn = a * e - b * b; s_ = min(1, max(0, (b * f - c * e) / dn)) if dn > 1e-12 else 0; t = (b * s_ + f) / e
    if t < 0: t = 0; s_ = min(1, max(0, -c / a))
    elif t > 1: t = 1; s_ = min(1, max(0, (b - c) / a))
    return np.linalg.norm(p1 + d1 * s_ - p2 - d2 * t)
def fecha_em(A, l, caps, aberta, limites=((75, 95, 55),) * 4, polegar=.8, folga=.0005, extra=0.0, passo=4, junto=True):
    """fecha cada dedo, junta por junta, até encostar nas cápsulas; devolve a pose (dicionário de DEDOS). A mão já tem que estar no lugar"""
    P = {k: (list(v) if isinstance(v, (tuple, list)) else v) for k, v in aberta.items()}; P['polegar'] = polegar
    def livre(d, k0):
        A.dedos(l, P); p = [A.P(f'{d}_0{k}_{l}') for k in (1, 2, 3)] + [ponta_(A, d, l)]
        return min(dist_seg(p[k], p[k + 1], a, b) - r - .0088 * (1.12 - .08 * k) - extra for k in range(k0, 3) for a, b, r in caps)
    dp = lambda: min(dist_seg(p[k], p[k + 1], a, b) - r - .0100 for p in [[A.P(f'thumb_0{k}_{l}') for k in (1, 2, 3)] + [ponta_(A, 'thumb', l)]] for k in range(1, 3) for a, b, r in caps); t_ = aberta['polegar']; A.dedos(l, {**P, 'polegar': t_}); d0 = dp()
    while t_ < polegar:
        A.dedos(l, {**P, 'polegar': t_ + .05}); d1 = dp()
        if d1 < min(0, d0): break
        t_ += .05; d0 = d1
    P['polegar'] = t_; print('POLEGAR', l, round(t_, 2), 'folga mm', round(d0 * 1000, 1), flush=True)
    for d, lim in zip(DD, limites):
        while junto and all(P[d][k] < lim[k] for k in range(3)):                                         # fecha as três juntas ao mesmo tempo até encostar...
            P[d] = [P[d][k] + passo * lim[k] / 90 for k in range(3)]
            if livre(d, 0) < folga: P[d] = [P[d][k] - passo * lim[k] / 90 for k in range(3)]; break
        for k in (1, 2, 0):                                                                    # ...e depois cada uma sozinha
            while P[d][k] < lim[k]:
                P[d][k] += passo
                if livre(d, k) < folga: P[d][k] -= passo; break
        print('DEDO', l, d, [round(x) for x in P[d]], 'folga mm', round(livre(d, 0) * 1000, 1), flush=True)
    return P
def mistura_d(a, b, k): return {n: (tuple(lerp(x, y, k) for x, y in zip(a[n], b[n])) if n != 'polegar' else lerp(a[n], b[n], k)) for n in DD + ('polegar',)}
def so_braco(A, l='r'):
    """deixa na malha só o braço (o resto do corpo fica fora da cena, no escuro)"""
    o = A.O['corpo']; gi = {g.index: g.name for g in o.vertex_groups}; bom = ('upperarm', 'lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb'); f = [v.index for v in o.data.vertices if sum(x.weight for x in v.groups if gi[x.group].startswith(bom) and gi[x.group].endswith('_' + l)) < .5]; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in f], context='VERTS'); bm.to_mesh(o.data); bm.free()
