"""Short do raio na cabeça: estúdio azul-claro gradeado, acelerador gigante, cabeça em raio X e o cientista"""
import bpy, os, math, random, json, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, atuar
E.FPS = 30; D = bpy.data; V = lambda *a: Vector(a); AQ = os.path.dirname(os.path.abspath(__file__)); TX = AQ + '/tex/'; ATOR = E.PERS + '/cinema/nilo_ator.blend'; ATEX = os.environ.get('ROSTOS', '/tmp/claude-0/s/667494073717/scratchpad/raiocab/rosto_tex') + '/normal'
sm = lambda u: (lambda k: k * k * (3 - 2 * k))(min(1, max(0, u))); lerp = lambda a, b, k: a + (b - a) * k
LI = json.load(open(AQ + '/../linha.json'))['cenas']; n_ = lambda c: LI[c]['n']
def pal(c, w, k=0): return [q_ for t, q_ in LI[c]['w'] if t.lower().strip('.,') == w][k]
sai = lambda x, p=2.2: 1 - (1 - min(1, max(0, x))) ** p; em = lambda t, a, b: min(1, max(0, (t - a) / (b - a)))
orb = lambda c, ang, r, z=0: Vector(c) + V(math.sin(math.radians(ang)) * r, -math.cos(math.radians(ang)) * r, z)          # 0 = de frente, 90 = lado esquerdo dele, 180 = nuca
OLHO = 1.718                                                                                      # altura dos olhos dele em pé (m); o cano da máquina passa aqui
def estudio(tam=16, alt=9, noite=0, forca=1.0, quad=.25, expo=0.0):
    """sala enorme azul-clara com linhas de grade em todas as faces (a cara dos Shorts do canal)"""
    s = K.novo(.14, ceu='kloofendal_48d_partly_cloudy_puresky', forca=0); s['expo'] = expo; t = tam / 2
    m = q.mat('grade', rug=.62, tex=TX + ('grade_noite.png' if noite else 'grade.png'), escala=quad * 4, spec=.25)
    q.caixa('chao', (0, 0, -.05), (tam, tam, .1), m, bisel=0)
    for n, c, sz, g in (('p0', (0, t, alt / 2), (tam, .1, alt), 'x'), ('p1', (0, -t, alt / 2), (tam, .1, alt), 'x'), ('p2', (t, 0, alt / 2), (.1, tam, alt), 'y'), ('p3', (-t, 0, alt / 2), (.1, tam, alt), 'y')): q.caixa(n, c, sz, m, grao=g, bisel=0)
    q.caixa('teto', (0, 0, alt + .05), (tam, tam, .1), K.cor('tetoc', (196, 222, 240), .8), bisel=0)
    k = tam * tam / 256 * forca; K.luz('geral', 'area', (0, 0, alt - .1), 900 * k * (.12 if noite else 1), (.62, .76, 1) if noite else (1, .985, .96), (0, 0, 0), tam * .72, reflete=False); return s
def luzes(c, f=1.0, frente=(0, -1), cor=(1, .96, .90), contra=(.72, .86, 1)):
    """três luzes de retrato em volta do ponto c: principal macia, enchimento e contraluz"""
    F = V(frente[0], frente[1], 0).normalized(); L = V(-F.y, F.x, 0); c = Vector(c)
    K.luz('principal', 'area', c + F * 1.5 + L * 1.1 + V(0, 0, .9), 46 * f, cor, c, .9); K.luz('enche', 'area', c + F * 1.4 - L * 1.5 + V(0, 0, .2), 13 * f, (.86, .93, 1), c, 1.4, reflete=False); K.luz('contra', 'area', c - F * 1.4 - L * .9 + V(0, 0, 1.0), 40 * f, contra, c, .6)
# ---------------------------------------------------------------- acelerador
def mats():
    return dict(jugo=K.cor('jugo', (226, 96, 34), .34, spec=.5), escuro=K.cor('escuro', (52, 58, 66), .45), aco=q.mat('aco', (206, 210, 214), .22, 1), cobre=q.mat('cobre', (214, 122, 74), .28, 1), preto=K.cor('borracha', (24, 26, 30), .6), branco=K.cor('brancoe', (232, 236, 240), .4), amar=K.cor('amarelo', (246, 190, 40), .4), marca=K.foto('marca', TX + 'marca.png', .4, .4), perigo=K.foto('perigo', TX + 'perigo.png', .4, .4))
def ima(M, k=0, comp=1.7, marca=True):
    """um ímã do anel: comprimento em Y, cano passando em (0, y, 0). Culatra em C, bobinas de cobre, pés, mangueiras"""
    r = q.vazio(f'ima{k}'); velho = q.PAI[0]; q.PAI[0] = r; c = comp
    q.caixa('topo', (0, 0, .62), (1.50, c, .62), M['jugo'], bisel=.05, seg=4); q.caixa('base', (0, 0, -.62), (1.50, c, .62), M['jugo'], bisel=.05, seg=4)
    for s in (-1, 1): q.caixa('lado', (s * .60, 0, 0), (.30, c * .985, .66), M['jugo'], bisel=.02, seg=3)
    for z in (-1, 1):
        q.caixa('polo', (0, 0, z * .20), (.42, c * 1.0, .24), M['aco'], bisel=.02)
        for i in range(4):
            for s in (-1, 1): q.caixa('bob', (s * .33, 0, z * (.13 + i * .062)), (.19, c + .10, .050), M['cobre'], bisel=.012, seg=3)
            for e in (-1, 1): q.caixa('bobf', (0, e * (c / 2 + .09), z * (.13 + i * .062)), (.85, .15, .050), M['cobre'], bisel=.02, seg=3)
    for y in (-.36, .36):
        for s in (-1, 1): q.caixa('pe', (s * .52, y * c, -.93 - (OLHO - .93) / 2 + .0), (.22, .22, OLHO - .93), M['escuro'], bisel=.01); q.caixa('sapata', (s * .52, y * c, -OLHO + .02), (.36, .36, .04), M['aco'], bisel=.006)
    for i in range(7): q.torno('paraf', [(0, .022), (.026, .022), (.030, .016), (.030, 0)], M['aco'], 6, (-.60 + i * .2, 0, .93))
    for s in (-1, 1):
        for y in (-.30, .30): q.caixa('nerv', (s * .755, y * c, .62), (.03, .10, .56), M['escuro'], bisel=.006)
        q.tubo('mang', [(s * .42, -c / 2 - .10, .30), (s * .62, -c / 2 - .16, .34), (s * .80, -c / 2 + .1, .20), (s * .82, 0, -.10), (s * .80, c / 2 - .1, -.62)], .022, M['preto'])
        if marca: K.quadro('marcaq', c * .72, c * .72 * .22, M['marca'], (s * .7525, 0, .62) if not True else (s * .772, 0, .66), (0, 0, 90 if s > 0 else -90))
    q.PAI[0] = velho; return r
def flange(M, y, s=1, r=.115):
    """boca do cano aberta, com parafusos, virada para s*Y"""
    q.torno('flange', [(.052, -.03), (r, -.03), (r + .006, -.022), (r + .006, .022), (r, .03), (.052, .03), (.048, 0), (.052, -.03)], M['aco'], 64, (0, y, OLHO), (math.pi / 2, 0, 0))
    for i in range(10): a = i * math.pi / 5; q.torno('pf', [(0, .014), (.009, .014), (.0105, .010), (.0105, 0)], M['escuro'], 6, (math.cos(a) * (r - .024), y + s * .030, OLHO + math.sin(a) * (r - .024)), (-s * math.pi / 2, 0, 0))
def cano(M, y0, y1, r=.055):
    q.torno('cano', [(r - .006, 0), (r, 0), (r, abs(y1 - y0)), (r - .006, abs(y1 - y0)), (r - .006, 0)], M['aco'], 48, (0, max(y0, y1), OLHO), (math.pi / 2, 0, 0))
    n = max(1, int(abs(y1 - y0) / .5))
    for i in range(n): y = lerp(y0, y1, (i + .5) / n); q.torno('anel', [(r, -.012), (r + .014, -.010), (r + .014, .010), (r, .012)], M['escuro'], 40, (0, y, OLHO), (math.pi / 2, 0, 0))
def vao(M, a=.62, fora=2, comp=1.7, lados=(-1, 1)):
    """o trecho aberto onde ele se mete: ímãs dos dois lados, bocas de cano viradas uma para a outra. a = metade do vão (m)"""
    for s in lados:
        flange(M, s * a, -s); cano(M, s * (a + .03), s * (a + .55))
        for k in range(fora): r = ima(M, k + 10 * s, comp); r.location = (0, s * (a + .50 + comp / 2 + .2 + k * (comp + .55)), OLHO); (cano(M, s * (a + .5 + comp + .3 + k * (comp + .55)), s * (a + .5 + comp + .9 + k * (comp + .55))) if k < fora - 1 else None)
# ---------------------------------------------------------------- raio
NUCA, NARIZ = V(.030, .070, OLHO + .004), V(.013, -.118, OLHO - .040); RUMO = (NARIZ - NUCA).normalized()
def feixe(nome, a, b, r=.0032, forca=60, cor=(255, 214, 150)):
    m = K.tela('luz_' + nome, None, forca, cor); d = Vector(b) - Vector(a); o = q.torno(nome, [(0, 0), (r, 0), (r, 1), (0, 1)], m, 20); o.location = a; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); o.scale = (1, 1, d.length); return o
def rumo_q(d): return Vector(d).to_track_quat('Z', 'Y')
# ---------------------------------------------------------------- pessoa
def homem(pos=(0, 0, 0), giro=0, tex=None, jaleco=True):
    """o cientista (rosto de cinema). jaleco=True: veste o jaleco branco no lugar da camiseta e recolhe a pele que fica por baixo dele"""
    A = atuar.Ator(ATOR, pos, giro); A.pos0 = pos; bpy.context.scene['ator_tex'] = tex or ATEX
    if jaleco: veste(A)
    return A
def solda(me):
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5 if max(v.co.length for v in bm.verts) < 10 else 2e-3); bm.to_mesh(me); bm.free()
def saia(A, r, T):
    """a barra do paletó anda por fora da calça: a coxa que avança empurra o pano em vez de atravessar (ka: em quem é mais baixo que o Nilo a regra desce junto)"""
    me = r.data; pai = list(range(len(me.vertices))); W = T.inverted() @ A.arm.matrix_world
    def raiz(i):
        while pai[i] != i: pai[i] = pai[pai[i]]; i = pai[i]
        return i
    for e in me.edges: a, b = raiz(e.vertices[0]), raiz(e.vertices[1]); pai[a] = b
    Z = [(W @ v.co).z for v in me.vertices]; G = {}; [G.setdefault(raiz(i), []).append(z) for i, z in enumerate(Z)]; cal = {k for k in G if min(G[k]) < .3}; ka = min(1, abs(float(A.D['olho'][2])) / 1.7177); c = r.copy(); c.data = me.copy(); c.name = 'calca_alvo'; bpy.context.scene.collection.objects.link(c); [c.modifiers.remove(m) for m in list(c.modifiers) if m.type != 'ARMATURE']; c.hide_render = True
    import bmesh; bm = bmesh.new(); bm.from_mesh(c.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in range(len(pai)) if raiz(i) not in cal], context='VERTS'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(c.data); bm.free(); g = r.vertex_groups.new(name='saia')
    for i, z in enumerate(Z):
        k = raiz(i); w = 0 if k in cal else sm((1.10 * ka - (sum(G[k]) / len(G[k]) if len(G[k]) < 120 else z)) / .10)          # botão (ilha pequena) anda inteiro, nunca estica
        if w > 0: g.add([i], w, 'REPLACE')
    x = r.modifiers.new('saia', 'SHRINKWRAP'); x.target = c; x.wrap_method = 'NEAREST_SURFACEPOINT'; x.wrap_mode = 'OUTSIDE'; x.offset = .012; x.vertex_group = 'saia'; x = r.modifiers.new('saia2', 'SMOOTH'); x.factor, x.iterations, x.vertex_group = .5, 3, 'saia'
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); fora = [f for f in bm.faces if raiz(f.verts[0].index) in cal and min(Z[v.index] for v in f.verts) > .985 * ka]; bmesh.ops.delete(bm, geom=fora, context='FACES_ONLY'); bm.to_mesh(me); bm.free()      # cós escondido: o paletó cobre sempre, e na passada ele furava o pano
def veste(A):
    f = E.PERS + '/nilo_jaleco.glb'; a = set(D.objects); bpy.ops.import_scene.gltf(filepath=f, bone_heuristic='TEMPERANCE'); nv = [o for o in D.objects if o not in a]; r = next(o for o in nv if o.type == 'MESH' and o.name.split('.')[0] == 'roupa'); bpy.context.view_layer.update()
    T = Matrix.Translation(Vector(A.pos0)) @ Matrix.Rotation(math.radians(A.giro), 4, 'Z'); MW0 = r.matrix_world.copy(); r.parent = None; r.matrix_world = Matrix(); r.data.transform(MW0)
    [r.modifiers.remove(x) for x in list(r.modifiers)]; r.shape_key_clear() if r.data.shape_keys else None; r.data.transform(A.arm.matrix_world.inverted() @ T); solda(r.data); r.parent = A.arm; r.matrix_parent_inverse = Matrix(); r.matrix_basis = Matrix(); x = r.modifiers.new('esq', 'ARMATURE'); x.object = A.arm; x.use_deform_preserve_volume = True; vg = r.vertex_groups.new(name='axila')
    for v in r.data.vertices:                                                             # alisa a dobra que se cruzava debaixo do braço (mancha escura)
        c = r.data.vertices[v.index].co; c = T.inverted() @ A.arm.matrix_world @ c; w = max(0, 1 - max(0, math.hypot(abs(c.x) - .19, (c.z - 1.36) / 1.2) - .05) / .06)
        if w > 0: vg.add([v.index], w, 'REPLACE')
    cs = r.modifiers.new('axila', 'CORRECTIVE_SMOOTH'); cs.factor = .5; cs.iterations = 16; cs.smooth_type = 'LENGTH_WEIGHTED'; cs.use_only_smooth = True; cs.vertex_group = 'axila'; saia(A, r, T); r.name = 'jaleco'; r['viva'] = 1; r['fonte'] = f; r['malha'] = 'roupa'; [D.objects.remove(o, do_unlink=True) for o in nv if o is not r]; A.O['jaleco'] = r
    for n in ('camiseta', 'calca'):                                                             # recolhidas para dentro do tronco: o motor precisa que existam
        o = A.O[n]; me = o.data; [o.modifiers.remove(m_) for m_ in list(o.modifiers) if m_.type != 'ARMATURE']; c = o.matrix_world.inverted() @ (T @ V(0, .02, 1.05)); B = [c + v.co * 1e-4 for v in me.vertices]; K_ = me.shape_keys.key_blocks if me.shape_keys else []
        for v, b in zip(me.vertices, B): v.co = b
        for k in K_: [setattr(k.data[i], 'co', b) for i, b in enumerate(B)]
        o.vertex_groups.clear(); o.vertex_groups.new(name='pelvis').add(list(range(len(B))), 1, 'REPLACE')      # um osso só: com vários, o pontinho estica quando ele anda e vira um fio que fura o paletó
    o = A.O['corpo']; me = o.data; W = o.matrix_world; gi = {g.index: g.name for g in o.vertex_groups}; iW = (T.inverted() @ W); w = []
    for v in me.vertices:
        g = {gi[x_.group]: x_.weight for x_ in v.groups}; livre = sum(p for n, p in g.items() if n.startswith(('head', 'neck', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb'))); tudo = sum(g.values()) or 1; w.append(max(0, 1 - 1.6 * livre / tudo))
    N_ = [v.normal.copy() for v in me.vertices]; esc = W.to_scale().x
    for k in me.shape_keys.key_blocks:
        for i, p in enumerate(w):
            if p > 0: k.data[i].co = k.data[i].co - N_[i] * (.014 * p / esc)
def pose_pe(A, t, pos=(0, 0), giro=0, frente=2, cabeca=(0, 0, 0), vivo=.6, quadril=0.0):
    F = np.array([math.sin(math.radians(giro)), -math.cos(math.radians(giro)), 0]); L = np.array([math.cos(math.radians(giro)), math.sin(math.radians(giro)), 0]); v = A.vivo; h = A.R0[A.ix['pelvis']][2, 3] - .012 - quadril; A.gira('pelvis', atuar.rot([0, 0, 1], giro - A.giro)); A.anda('pelvis', np.array([pos[0], pos[1], h]) + L * .006 * v(6, t * .5) - A.P('pelvis')); A.tronco(frente + .5 * vivo * v(0, t), .4 * vivo * v(1, t), .5 * vivo * v(2, t)); A.cabeca(cabeca[0] + .9 * vivo * v(3, t), cabeca[1] + 1.0 * vivo * v(4, t), cabeca[2] + .7 * vivo * v(5, t))
    z = A.R0[A.ix['foot_l']][2, 3]
    for l, s in (('l', 1), ('r', -1)): p = np.array([pos[0], pos[1], 0]) + L * s * .10 - F * .02; p[2] = z; A.perna(l, p, atuar.un(F + L * s * .1), atuar.un(F + L * s * .2), (0, 0, 1))
def x_(sobe=0, dentro=0, desce=0, fecha=0, abre=0, aperta=0, **o): return {**{f'eyebrows_{l}_up': sobe for l in ('left', 'right')}, **{f'eyebrows_{l}_inner_up': dentro for l in ('left', 'right')}, **{f'eyebrows_{l}_down': desce for l in ('left', 'right')}, 'pisca': fecha, **{f'eye_{l}_opened_up': abre for l in ('left', 'right')}, **{f'eye_{l}_slit': aperta for l in ('left', 'right')}, **o}
def caras(A, L):
    """[(quadro, expressão x_())]: passa de uma para a outra sem salto"""
    N = sorted({k for _, e in L for k in e})
    for f, e in L: [A.cara(f, **{n: e.get(n, 0)}) for n in N]
def camera(N, pos, alvo, lente, foco=None, ab=7, inclina=None):
    """pos, alvo, lente: funções de u (0..1)"""
    for f in range(N): u = f / max(1, N - 1); p, a = Vector(pos(u)), Vector(alvo(u)); E.cam(f, p, a, lente(u) if callable(lente) else lente, foco(u) if foco else (a - p).length, ab(u) if callable(ab) else ab, inclina(u) if inclina else 0)
def estatica(o, nome, m=None):
    """cópia parada da malha como ela está agora (sem esqueleto)"""
    bpy.context.view_layer.update(); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); me.name = nome
    if m: me.materials.clear(); me.materials.append(m)
    return q.obj(nome, me, None, liso=True)
def cristal(nome, cor=(255, 255, 255), ind=99): return K.cor(f'cristal_{ind}_{nome}', cor, .0)
def anatomia(A, corta=True):
    """crânio, dentes, vértebras e cérebro reais (BodyParts3D) dentro da cabeça dele. corta=True: tira a metade esquerda no plano do raio, para ver o caminho por dentro"""
    import bmesh
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=q.BIB + '/anatomia/anatomia.glb'); nv = [o for o in D.objects if o not in a]; bpy.context.view_layer.update()
    CAB = ('cerebro', 'mandible', 'maxilla', 'frontal', 'pariet', 'occip', 'temporal', 'sphen', 'ethmo', 'vomer', 'nasal', 'zygo', 'lacri', 'palat', 'atlas', 'axis', 'cervical', 'dente__')
    F = {o.name.split('.')[0]: o for o in nv if o.type == 'MESH' and any(k in o.name for k in CAB)}; oe, od = [next(np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in nv if o.type == 'MESH' and o.name.startswith(n)) for n in ('orgao__olho_e', 'orgao__olho_d')]; ce = lambda x: (x.min(0) + x.max(0)) / 2; ce_, cd_ = ce(oe), ce(od); GZ = Matrix.Rotation(math.pi if ce_[0] < cd_[0] else 0, 4, 'Z')
    P = {n: np.array([GZ @ (o.matrix_world @ v.co) for v in o.data.vertices]) for n, o in F.items()}; m = np.array(GZ @ Vector((ce_ + cd_) / 2)); cran = np.vstack([p for n, p in P.items() if n.startswith('osso') and not any(k in n for k in ('atlas', 'axis', 'cervical', 'mandible'))]); topo, tras, larg = cran[:, 2].max() - m[2], cran[:, 1].max() - m[1], np.ptp(cran[:, 0])
    cp = A.O['corpo']; bpy.context.view_layer.update(); e = cp.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); B = np.array([cp.matrix_world @ v.co for v in e.vertices]); ol = (np.array(D.objects['olhoE_piv'].matrix_world.translation) + np.array(D.objects['olhoD_piv'].matrix_world.translation)) / 2; cab = B[B[:, 2] > ol[2] - .02]; ht, hy, hx = cab[:, 2].max() - ol[2], cab[:, 1].max() - ol[1], np.ptp(cab[(cab[:, 2] > ol[2] + .04)][:, 0])
    sc = np.array([(hx - .014) / larg, (hy - .009) / tras, (ht - .008) / topo]); print('CRANIO escala', sc.round(3), 'olhos', ol.round(3)); sc = sc.clip(.86, 1.06); osso = q.mat('osso', (236, 224, 198), .42, spec=.45); dente = q.mat('dente', (246, 243, 232), .25); cer = q.mat('cerebro', (232, 138, 140), .34, spec=.55); mc = q.mat('cer_corte', (250, 206, 190), .40, spec=.5); mo = q.mat('osso_corte', (214, 158, 120), .6)
    nr = RUMO.cross(V(0, 0, 1)).normalized(); nr = nr if nr.x > 0 else -nr; out = {}
    for n, o in F.items():
        p = (P[n] - m) * sc + ol; me = o.data.copy(); me.transform(Matrix()); [setattr(v, 'co', p[i]) for i, v in enumerate(me.vertices)]; me.materials.clear(); br = n.endswith('cerebro'); me.materials.append(cer if br else dente if n.startswith('dente') else osso); me.materials.append(mc if br else mo); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); [setattr(f, 'material_index', 0) for f in bm.faces]
        if corta and not any(k in n for k in ('mandible', 'atlas', 'axis', 'cervical', 'lower')):
            r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=NUCA - nr * .0022, plane_no=nr, clear_outer=True); ar = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
            if ar: g = bmesh.ops.holes_fill(bm, edges=ar, sides=0)['faces']; [(setattr(f, 'material_index', 1), setattr(f, 'smooth', False)) for f in g]; bmesh.ops.triangulate(bm, faces=g)
        if not bm.faces: bm.free(); continue
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); x = D.objects.new('an_' + n, me); q.colecao('anatomia').objects.link(x); [setattr(f, 'use_smooth', f.material_index == 0) for f in me.polygons]; out[n] = x
    if corta and 'orgao__cerebro' in out: D.objects.remove(out['orgao__cerebro'], do_unlink=True); out['orgao__cerebro'] = cerebro_liso(nr)
    [D.objects.remove(o, do_unlink=True) for o in nv]; return out
def cerebro_liso(nr):
    """meio cérebro inteiro e com dobras (faz_cerebro.py), com a face do corte encostada no plano por onde o raio passa"""
    d = np.load(TX + 'cerebro.npz'); v = d['v'].astype(float); cy, cz = -.075, 1.735; v[:, 1] = cy + (v[:, 1] - cy) * .965; v[:, 2] = cz + (v[:, 2] - cz) * .965; o = NUCA - nr * .0026; v[:, 0] += (o.x - (v[:, 1] - o.y) * nr.y / nr.x) - .0005
    me = D.meshes.new('cerebro_liso'); me.from_pydata(v.tolist(), [], d['f'].tolist()); u = me.uv_layers.new(name='UVMap'); ix = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', ix); u.data.foreach_set('uv', d['uv'][ix].astype(np.float32).ravel()); [setattr(f, 'use_smooth', True) for f in me.polygons]; me.materials.append(K.foto('cerebro_corte', TX + 'cerebro.png', .34, .4)); x = D.objects.new('an_orgao__cerebro', me); q.colecao('anatomia').objects.link(x); return x
def raiox(A):
    """troca o ator por: cabeça e pescoço de vidro + jaleco parado + anatomia. Chamar com a pose já aplicada"""
    out = anatomia(A); v = cristal('pele', (214, 236, 250)); c = estatica(A.O['corpo'], 'cabeca_vidro', v); import bmesh; bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[x for x in bm.verts if x.co.z < OLHO - .27], context='VERTS'); bm.to_mesh(c.data); bm.free()
    j = A.O.get('jaleco'); jm = j.data.materials[0] if j else None
    if j: estatica(j, 'jaleco_parado')
    for o in list(A.O.values()): D.objects.remove(o, do_unlink=True)
    return out
def letreiro(loc, giro, larg=2.4): K.quadro('letreiro', larg, larg * .22, K.foto('letreiro', TX + 'letreiro.png', .5, .3), loc, (0, 0, giro))

ROSTOS = os.environ.get('ROSTOS', '/tmp/claude-0/s/667494073717/scratchpad/raiocab/rosto_tex')                # saída do faz_rosto.py
def forma(A, nome, f):
    """cria no rosto uma expressão nova: f(x, y, z) -> deslocamento (m), na pose de repouso e nas medidas dele"""
    o = A.O['corpo']; me = o.data; T = Matrix.Translation(Vector(A.pos0)) @ Matrix.Rotation(math.radians(A.giro), 4, 'Z'); W = T.inverted() @ o.matrix_world; R = W.inverted().to_3x3(); b = me.shape_keys.key_blocks[0]; k = o.shape_key_add(name=nome, from_mix=False); k.value = 0; [setattr(k.data[i], 'co', v.co) for i, v in enumerate(b.data)]      # a chave nova nasce da malha original, sem o recolhimento do jaleco
    for i, v in enumerate(b.data):
        p = W @ v.co
        if p.z > 1.50:
            d = f(p)
            if d is not None and d.length > 1e-6: k.data[i].co = v.co + R @ d
def incha(A):
    G = lambda p, c, s_: math.exp(-(p - V(*c)).length_squared / s_ ** 2); C = V(.012, -.030, 1.665)
    def f(p):
        m = sm((p.x + .001) / .016) * sm((-p.y - .030) / .060) * (1 - math.exp(-((((p.x - .0303) / 1.45) ** 2 + (p.z - 1.7165) ** 2) / .0135 ** 2) ** 1.5)); a = .033 * G(p, (.050, -.104, 1.686), .032) + .022 * G(p, (.050, -.082, 1.640), .030) + .017 * G(p, (.034, -.130, 1.700), .015) + .013 * G(p, (.034, -.132, 1.734), .013) + .012 * G(p, (.018, -.142, 1.655), .013) + .006 * G(p, (.012, -.150, 1.690), .012); d = (p - C).normalized(); return (d * .85 + V(.35, -.15, 0)) * (a * m)
    forma(A, 'incha', f)
def envelhece(A):
    G = lambda p, c, s_: math.exp(-(p - V(*c)).length_squared / s_ ** 2)
    def f(p): m = sm((-p.x + .002) / .012); return (V(-.0012, -.0010, -.0062) * G(p, (-.044, -.105, 1.668), .024) + V(-.0040, -.0030, -.0045) * G(p, (-.040, -.095, 1.622), .020) + V(0, -.0004, -.0038) * G(p, (-.034, -.132, 1.741), .013) + V(0, -.0028, -.0012) * G(p, (-.030, -.134, 1.702), .009) + V(0, .0022, 0) * G(p, (-.056, -.100, 1.668), .014)) * m
    forma(A, 'velho', f)
import types
for n_f in ('em_pe',): setattr(atuar.Ator, n_f, getattr(K.Gente, n_f))
def fala_forma(A, nome, L): [(setattr(A.O['corpo'].data.shape_keys.key_blocks[nome], 'slider_max', 1.6), setattr(A.O['corpo'].data.shape_keys.key_blocks[nome], 'value', v), A.O['corpo'].data.shape_keys.key_blocks[nome].keyframe_insert('value', frame=f)) for f, v in L]
def anda(g, t, P, vel=1.05, passo=.62, frente=3, cabeca=(2, 0, 0), braco=1.0, abre=.075, t0=0.0, bracos=True):
    """caminha pelos pontos P a vel m/s, pé plantado (o mesmo passo do 'Sozinho no mundo')"""
    un = atuar.un; Z = np.array([0, 0, 1.]); P = [np.array(p, float) for p in P]; S = [0]; [S.append(S[-1] + np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]; d = min(S[-1], max(0, (t - t0) * vel))
    def ponto(x): x = min(max(x, 0), S[-1] - 1e-6); i = min(max(0, int(np.searchsorted(S, x, 'right')) - 1), len(P) - 2); a, b = P[i], P[i + 1]; return a + (b - a) * (x - S[i]) / (S[i + 1] - S[i] + 1e-9)
    p = ponto(d); v = ponto(min(S[-1], d + .22)) - ponto(max(0, d - .22)); v = v / (np.linalg.norm(v) + 1e-9); f = d / passo; g.em_pe(t, tuple(p), math.degrees(math.atan2(v[0], -v[1])), frente=frente, cabeca=cabeca, vivo=.5); g.anda('pelvis', np.array([0, 0, -.022 + .016 * math.cos(2 * math.pi * f)]))
    F, L = np.array([v[0], v[1], 0]), np.array([-v[1], v[0], 0]); z = g.R0[g.ix['foot_l']][2, 3]; w = math.sin(math.pi * f)
    for l, s, o in (('l', 1, 0.), ('r', -1, 1.)):
        u = (f + o) / 2; n = math.floor(u); m = min(1, max(0, (u - n - .5) / .5)); x0 = (2 * n - o) * passo + passo * .5; x = x0 + 2 * passo * sm(m); c = np.array([p[0], p[1], 0]) + F * (x - d) + L * s * abre; c[2] = z + .085 * min(1, 4 * m * (1 - m)); g.perna(l, c, un(F + L * s * .06), un(F + L * s * .1 - Z * .6 * math.sin(math.pi * m) * (1 - m)), (0, 0, 1) if m in (0, 1) else None)
        if bracos: g.solto(l, abre=5, frente=3 - s * 22 * w * braco, dobra=20 + 10 * abs(w), afasta=3)
    return d
