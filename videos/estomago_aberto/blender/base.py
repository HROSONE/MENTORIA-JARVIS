"""Short do buraco na barriga (1822): o que é comum às cenas. Usa o estúdio azul, as câmeras e as ajudas dos Shorts da bolha de ar, da mulher congelada e do raio."""
import bpy, os, sys, math, random, json, importlib.util, numpy as np, bmesh
from mathutils import Vector, Matrix
AQ = os.path.dirname(os.path.abspath(__file__)); _j = json.load(open(AQ + '/../linha.json'))['cenas']
_s = importlib.util.spec_from_file_location('base_bolha', AQ + '/../../bolha_de_ar/blender/base.py'); BB = importlib.util.module_from_spec(_s); _s.loader.exec_module(BB); BR = BB.BR
TX = AQ + '/tex/'; LI = _j; BR.LI = BB.BG.LI = BB.LI = LI; BR.TX = BB.TX = TX; globals().update({k: getattr(BR, k) for k in ('homem', 'forma', 'fala_forma', 'estatica', 'cristal', 'anda', 'letreiro', 'pose_pe')}); globals().update({k: v for k, v in vars(BB).items() if not k.startswith('_') and k not in ('AQ', 'TX', 'LI', 'pessoa', 'so_malha', 'PELE', 'OK_', 'ATORES')})
ES = os.environ.get('ESTOMAGO', '/tmp/claude-0/s/667494073717/scratchpad/estomago'); PELE = lambda n: ES + '/tex/' + n; FURO = V(.062, 0, 1.135); R_F = .0165; un = atuar.un
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
# ---------------------------------------------------------------- gente
def canoeiro(pos=(0, 0, 0), giro=0, tex='moco', camisa=False, furo=True, faixa_=True, sapato=False):
    """ele: sem camisa, calça de lã, faixa vermelha na cintura e o buraco na barriga"""
    A = atuar.Ator(ES + '/ator/alexo_ator.blend', pos, giro); A.pos0 = pos; A.quem = 'canoeiro'; bpy.context.scene['ator_tex'] = PELE(tex)
    if sapato: calca_sapato(A, AQ + '/../../biblioteca3d/personagens/realistas/alexo.glb')
    A.bv, A.kd = pele_rep(A); A.OLHO = V(*[float(v) for v in A.D['olho']]); A.OLHO.y = -abs(A.OLHO.y); A.OLHO.x = 0
    if camisa: o = A.O['camiseta']; [o.modifiers.remove(m) for m in list(o.modifiers) if m.type not in ('ARMATURE',)]; x = o.modifiers.new('alisa', 'CORRECTIVE_SMOOTH'); x.factor, x.iterations, x.smooth_type = .5, 14, 'LENGTH_WEIGHTED'
    else: recolhe(A, 'camiseta')
    if furo and not camisa: buraco(A)
    sob_calca(A)
    if faixa_: cinta(A, .975, 1.040, .030 if camisa else .013, K.foto_t('faixa') if False else K.cor('faixa', (178, 30, 36), .8), 'faixa', dobra=.004); laco(A)
    return A
def sob_calca(A, z=.992):
    """tira a pele que fica escondida pela calça e pela faixa: ela furava o pano na virilha"""
    c = A.O['corpo']; M_ = ossoT(A).inverted() @ c.matrix_world; e = {v.index for v in c.data.vertices if (M_ @ v.co).z < z and abs((M_ @ v.co).x) < .27}; bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in e for v in f.verts)], context='FACES_ONLY'); bm.to_mesh(c.data); bm.free()
def pele_rep(A):
    """a pele dele em pé, parada, na origem: para achar a superfície e copiar o peso dos ossos"""
    o = A.O['corpo']; M = ossoT(A).inverted() @ o.matrix_world; P = [M @ v.co for v in o.data.vertices]; b = BVHTree.FromPolygons(P, [tuple(p.vertices) for p in o.data.polygons]); kd = KDTree(len(P)); [kd.insert(p, i) for i, p in enumerate(P)]; kd.balance(); return b, kd
def na_pele(A, o):
    """a peça (modelada com ele em pé, na origem) passa a dobrar junto com a pele: cada ponto copia os pesos dos 4 pontos de pele mais próximos"""
    c = A.O['corpo']; gi = {g.index: g.name for g in c.vertex_groups}; G = {}
    for v in o.data.vertices:
        W = {}; viz = A.kd.find_n(v.co, 4); tot = sum(1 / (d + .002) for _, _, d in viz)
        for _, i, d in viz:
            for g in c.data.vertices[i].groups: W[gi[g.group]] = W.get(gi[g.group], 0) + g.weight / (d + .002) / tot
        for n, w in W.items():
            if w > .005: (G.get(n) or G.setdefault(n, o.vertex_groups.new(name=n))).add([v.index], w, 'REPLACE')
    o.data.transform(A.arm.matrix_world.inverted() @ ossoT(A)); o.parent = A.arm; o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix(); m = o.modifiers.new('rig', 'ARMATURE'); m.object = A.arm; m.use_deform_preserve_volume = True; o['viva'] = 1; return o
def frente(A, x, z): h = A.bv.ray_cast(V(x, -1, z), V(0, 1, 0)); return h[0], h[1]
def malha_(nome, P, F_, m, uv=None, liso=True):
    me = D.meshes.new(nome); me.from_pydata([tuple(p) for p in P], [], F_); u = me.uv_layers.new(name='UV')
    if uv is not None: [setattr(u.data[l.index], 'uv', uv[l.vertex_index]) for l in me.loops]
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return q.obj(nome, me, m, liso=liso)
def grade_f(n, k, fecha=True): return [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n if fecha else n - 1)]
def mucosa(escala=1.0, nome='mucosa'): return D.materials.get(nome) or q.mat(nome, (214, 110, 98), .26, tex=TX + 'mucosa.png', escala=escala, spec=.6)
def buraco(A):
    """abre a pele num círculo e põe a borda cicatrizada (rosada, lisa) e o começo do estômago atrás dela"""
    o = A.O['corpo']; me = o.data; M = ossoT(A).inverted() @ o.matrix_world; MI = M.inverted(); C0, Nn = frente(A, FURO.x, FURO.z); Nn = Nn if Nn.y < 0 else -Nn; Nn.normalize(); X = V(0, 0, 1).cross(Nn).normalized(); Y = Nn.cross(X); A.furo = (C0, Nn, X, Y); P = [M @ v.co for v in me.vertices]; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    ce = min(bm.verts, key=lambda v: (P[v.index] - C0).length); fora = set(ce.link_faces); borda = {v.index for f in fora for v in f.verts} - {ce.index}; viz2 = {e.other_vert(bm.verts[i]).index for i in borda for e in bm.verts[i].link_edges} - borda - {ce.index}; D_ = {}
    def polar(i): d = P[i] - C0; return math.atan2(d.dot(Y), d.dot(X)), math.hypot(d.dot(X), d.dot(Y))
    raio = R_F + .0045
    for i in borda: a, r = polar(i); D_[i] = (X * math.cos(a) + Y * math.sin(a)) * (raio - r)
    for i in viz2:
        a, r = polar(i)
        if r < raio + .010: D_[i] = (X * math.cos(a) + Y * math.sin(a)) * (raio + .012 - r)
    print('FURO centro', [round(v, 4) for v in C0], 'normal', [round(v, 3) for v in Nn], 'borda', len(borda), [round(polar(i)[1], 4) for i in borda]); bmesh.ops.delete(bm, geom=list(fora), context='FACES_ONLY'); bm.to_mesh(me); bm.free(); R3 = MI.to_3x3()
    for kb in me.shape_keys.key_blocks:
        for i, d in D_.items(): kb.data[i].co = kb.data[i].co + R3 @ d
    for i, d in D_.items(): me.vertices[i].co = me.vertices[i].co + R3 @ d
    r_ = np.random.default_rng(4); n = 72; ond = lambda a, k: 1 + k * (.5 * math.sin(3 * a + 1) + .3 * math.sin(5 * a + 2.4) + .3 * math.sin(8 * a)); perf = [(.0315, None), (.0265, .0006), (.0235, .0022), (.0205, .0042), (.0178, .0046), (.0152, .0030), (.0138, -.0010), (.0132, -.0065), (.0136, -.0130), (.0160, -.0200), (.0230, -.0270), (.034, -.034)]; VV, U_ = [], []
    for j, (r, h) in enumerate(perf):
        for i in range(n):
            a = 2 * math.pi * i / n; k = ond(a, .05 if j > 2 else .02); p = C0 + (X * math.cos(a) + Y * math.sin(a)) * r * k * (R_F / .0165); hh = A.bv.ray_cast(p + Nn * .08, -Nn); base = hh[0] if hh[0] is not None and j < 5 else p
            VV.append(base + Nn * (-.0012 if h is None else h * (1 + .22 * math.sin(7 * a + j)))); U_.append((i / n * 1.2, j * .07))
    b = malha_('borda_f', VV, grade_f(n, len(perf)), D.materials.get('borda_f') or q.mat('borda_f', (222, 116, 104), .30, tex=TX + 'mucosa.png', escala=.35, spec=.55), U_); na_pele(A, b); A.borda = b
    F_ = []; VV = []; m_ = 28; cx = C0 - Nn * .062                                          # bolsa escura atrás do buraco
    for j in range(m_ + 1):
        for i in range(n): th = math.pi * (.10 + .90 * j / m_); a = 2 * math.pi * i / n; k = 1 + .07 * math.sin(a * 9 + 3 * math.sin(th * 3)); VV.append(cx + (Nn * math.cos(th) * .040 + (X * math.cos(a) + Y * math.sin(a)) * math.sin(th) * .040) * k)
    b = malha_('bolsa_f', VV, grade_f(n, m_ + 1), D.materials.get('bolsa_f') or q.mat('bolsa_f', (150, 40, 38), .30, tex=TX + 'mucosa.png', escala=.35, spec=.5, ), [(i % n / n * 2, i // n / m_ * 1.5) for i in range(len(VV))]); na_pele(A, b)
def cinta(A, z0, z1, folga, m, nome, dobra=.003, n=160, k=9, esc=1.0, prende=True, inclina=0.0):
    """faixa de pano em volta do tronco, entre z0 e z1"""
    VV = []; H = np.zeros(n); alt = [z0 + (z1 - z0) * j / (k - 1) for j in range(k)]
    for i in range(n):
        a = 2 * math.pi * i / n; d = V(math.sin(a), -math.cos(a), 0)
        for z in np.linspace(z0, z1, 5): h = A.bv.ray_cast(V(0, .01, z), d); H[i] = max(H[i], (h[0] - V(0, .01, z)).length if h[0] is not None else .12)
    H = np.convolve(np.pad(H, 6, 'wrap'), np.hanning(13) / np.hanning(13).sum(), 'valid')
    for j, z in enumerate(alt):
        for i in range(n): a = 2 * math.pi * i / n; bo = abs(2 * j / (k - 1) - 1); VV.append(V(0, .01, z + inclina * math.sin(a)) + V(math.sin(a), -math.cos(a), 0) * (H[i] * esc + folga * (1 - .55 * bo ** 4) + dobra * math.sin(j * 2.1 + 1.3 * math.sin(a * 3)) * (1 - bo ** 6)))
    o = malha_(nome, VV, grade_f(n, k), m, [(i % n / n * 6, i // n / (k - 1)) for i in range(len(VV))]); x = o.modifiers.new('e', 'SOLIDIFY'); x.thickness = .004; x.offset = -1
    if prende: o.modifiers.remove(x); na_pele(A, o)
    return o
def laco(A):
    """nó e as duas pontas da faixa, do lado direito dele"""
    m = D.materials['faixa']; c, nn = frente(A, -.105, 1.005); c = c + V(-.004, -.018, 0); G = []
    for k, (dx, L, w) in enumerate(((-.012, .21, .036), (.022, .17, .032))):
        VV = []; n, l = 9, 14
        for j in range(l):
            for i in range(n): u, v = i / (n - 1) - .5, j / (l - 1); VV.append(c + V(dx + u * w * (.55 + .5 * v) + dx * v * .8, -.004 - .010 * math.cos(u * 9) * v - .010 * math.sin(v * 3) - .006 * k, -.010 - v * L))
        o = malha_('ponta_f', VV, grade_f(n, l, False), m); x = o.modifiers.new('e', 'SOLIDIFY'); x.thickness = .003; G.append(o)
    G.append(q.torno('no_f', [(0, .020), (.012, .018), (.021, .010), (.024, 0), (.021, -.010), (.012, -.018), (0, -.020)], m, 24, c + V(0, -.004, 0), (.3, .5, 0)))
    for o in G: no_osso(A, o, 'pelvis', o.matrix_world.copy() if not bpy.context.view_layer.update() else None)
def doutor(pos=(0, 0, 0), giro=0, tex=None):
    """o médico: rosto do ator nilo, casaca azul-marinho de 1822"""
    v = E.PERS; E.PERS = ES + '/tex/casaca'; A = BR.homem(pos, giro, tex); E.PERS = v; A.quem = 'doutor'; sob_casaca(A); A.O['jaleco']['fonte'] = ES + '/tex/casaca/nilo_jaleco.glb'; A.OLHO = V(0, -.13, 1.718); return A
def pega(A, l, raio, polegar=.9, ao_longo=.080):
    """fecha a mão em volta de um cilindro de raio dado; devolve (pose, matriz do cabo em repouso: Z = lado do indicador, origem no meio da mão)"""
    A.zera(); A.dedos(l, dict(index=(0, 4, 2), middle=(0, 4, 2), ring=(0, 4, 2), pinky=(0, 4, 2), polegar=.1)); h = A.P('hand_' + l); m = un(A.P('middle_01_' + l) - h); la = A.P('index_01_' + l) - A.P('pinky_01_' + l); la = un(la - m * (la @ m)); pa = np.cross(m, la) * (1 if l == 'l' else -1); c = h + m * ao_longo + pa * (raio + .0165)
    P = fecha_em(A, l, [(c - la * .12, c + la * .12, raio)], dict(index=(0, 4, 2), middle=(0, 4, 2), ring=(0, 4, 2), pinky=(0, 4, 2), polegar=.1), limites=((85, 100, 65),) * 4, polegar=polegar); M = Matrix([[*map(float, r_)] for r_ in np.stack([pa, np.cross(la, pa), la], 1)]).to_4x4(); M.translation = Vector(c); return P, ossoT(A).inverted() @ M
def sob_casaca(A):
    """tira a pele do tronco, dos braços e das pernas que a casaca cobre: com o braço alto ela furava o ombro"""
    c = A.O['corpo']; gi = {g.index: g.name for g in c.vertex_groups}; e = set()
    for v in c.data.vertices:
        g = {gi[x.group]: x.weight for x in v.groups}; t = sum(g.values()) or 1
        if sum(w for n, w in g.items() if n.startswith(('upperarm', 'spine', 'thigh', 'calf', 'pelvis', 'clavicle'))) / t > .93: e.add(v.index)
    bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in e for v in f.verts)], context='FACES_ONLY'); bm.to_mesh(c.data); bm.free()
def resto(A, nome, tex='moco', manter=('corpo', 'calca')):
    """o canoeiro como segundo ator: vira malha comum que se mexe"""
    for n, o in list(A.O.items()):
        if n in ('esqueleto', 'mira') or n.endswith('_piv'): continue
        if n in manter:
            if o.data.shape_keys: o.shape_key_clear()
            solda_(o.data); f = PELE(tex) + ('/pele0.webp' if n == 'corpo' else '/roupa.webp' if n == 'calca' else '/camiseta.webp'); o.data.materials.clear(); o.data.materials.append(K.foto(f'{nome}_{n}', f, .55, .35)); o.name = f'{nome}_{n}'; o['viva'] = 1
            for x in o.modifiers:
                if x.type == 'SUBSURF': x.levels = 1
        else: D.objects.remove(o, do_unlink=True); A.O.pop(n)
    A.arm.name = nome + '_esq'; return A
def em_pe(A, N, cab=lambda t: (0, 0, 0), frente=2, vivo=.6, br=None, corpo_=None):
    def pose(t): pose_pe(A, t, frente=frente(t) if callable(frente) else frente, cabeca=cab(t), vivo=vivo); [A.solto(l, abre=13, frente=6, dobra=20, afasta=6) for l in 'lr'] if br is None else br(t)
    A.gravar(0, N - 1, pose, pre=0, segura=0)
def agora(A, f=0): bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
def ponto(A, osso, p):
    """onde está no mundo, agora, um ponto do corpo dado com ele em pé na origem"""
    b = A.arm.pose.bones[osso]; return (A.arm.matrix_world @ b.matrix) @ (b.bone.matrix_local.inverted() @ A.arm.matrix_world.inverted()) @ ossoT(A) @ Vector(p)
def luz_furo(A, w=.10):
    """luzinha dentro da bolsa: o fundo do buraco aparece rosado em vez de preto"""
    C, Nn = A.furo[:2]; o = K.luz('l_furo', 'ponto', C - Nn * .045, w, (1, .62, .52), raio=.012, reflete=False); no_osso(A, o, 'spine_02', Matrix.Translation(C - Nn * .045)); return o
def envelhece2(A):
    """rosto aos 78 anos: bochecha, papada e pálpebra caem, têmpora e bochecha afundam"""
    G = lambda p, c, s_: math.exp(-(V(abs(p.x), p.y, p.z) - V(*c)).length_squared / s_ ** 2); e = float(A.D['olho'][2]) - 1.7177
    def f(p):
        if p.y > .02: return None
        k = p - V(0, 0, e); sg = 1 if p.x > 0 else -1; d = V(.0012, -.0010, -.0066) * G(k, (.044, -.105, 1.668), .024) + V(.0036, -.0030, -.0052) * G(k, (.040, -.095, 1.622), .022) + V(0, -.0004, -.0042) * G(k, (.034, -.132, 1.741), .013) + V(0, -.0030, -.0014) * G(k, (.030, -.134, 1.702), .009) + V(-.0045, .0010, 0) * G(k, (.062, -.080, 1.735), .018) + V(-.0040, .0020, 0) * G(k, (.052, -.092, 1.655), .016) + V(0, -.0022, -.0060) * G(k, (.010, -.095, 1.590), .022); return V(d.x * sg, d.y, d.z)
    forma(A, 'velho', f); fala_forma(A, 'velho', [(0, 1.0)])
# ---------------------------------------------------------------- estômago por dentro (unidade: metro, tamanho real; o buraco fica na origem, virado para -Y)
HF = 1.135                                                                                 # altura do buraco nas cenas de dentro
def estomago_dentro(furo=.022, comp=.26, r=.075, liquido=-.050, n=220, k=130):
    """cavidade rosada com pregas; o buraco é uma janela redonda na parede da frente (y = 0). A câmera fica dentro, olhando para -Y"""
    rr = np.random.default_rng(3); VV, F_, U_ = [], [], []; vz, velho = q.vazio('dentro', (0, 0, HF)), q.PAI[0]; q.PAI[0] = vz
    def raio(a, u):
        """a = volta; u = 0 no buraco, 1 no fundo"""
        perfil = r * (math.sin(math.pi * min(1, u * 1.0) ** .62) ** .55 if u < 1 else 0); per = .010 * (1 - abs(math.sin(a * 6 + 2.2 * math.sin(u * 7) + 1.1 * math.sin(u * 17 + a * 2)))) ** 1.6 + .004 * math.sin(a * 13 + 5 * math.sin(u * 9)) * sm(u * 6); return max(1e-5, perfil), per * sm(u * 5) * sm((1 - u) * 6)
    for j in range(k + 1):
        u = (j / k) ** 1.25
        for i in range(n):
            a = 2 * math.pi * i / n; b, p = raio(a, u); R = max(furo * (1 + .05 * math.sin(3 * a + 1) + .04 * math.sin(7 * a)), b - p) if u < .5 else b - p; y = u * comp; VV.append((math.cos(a) * R * 1.15, y, math.sin(a) * R)); U_.append((i / n * 3, y / .16))
    o = malha_('estomago', VV, grade_f(n, k + 1), q.mat('mucosa_d', (222, 112, 98), .22, tex=TX + 'mucosa.png', escala=1, spec=.62), U_)
    P = [(.040, -.030), (.034, -.034), (.028, -.032), (furo + .001, -.024), (furo - .001, -.012), (furo, 0), (furo + .004, .006)]; VV = []                # borda vista de dentro e, por fora, a pele da barriga
    for rad, y in P: VV += [((rad * (1 + .04 * math.sin(3 * a + 1) + .03 * math.sin(7 * a))) * math.cos(a), y, rad * (1 + .04 * math.sin(3 * a + 1)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 96, endpoint=False)]
    malha_('borda_d', VV, grade_f(96, len(P)), q.mat('borda_d', (226, 122, 106), .28, tex=TX + 'mucosa.png', escala=.3, spec=.6), [(i % 96 / 96 * 1.5, i // 96 * .05) for i in range(len(VV))])
    if liquido is not None:                                                                # suco gástrico no fundo
        VV = [(x * .001, y * .001, liquido + .0012 * math.sin(x * .09 + y * .05) + .0009 * math.sin(y * .16)) for y in range(4, 262, 4) for x in range(-100, 101, 4)]; w = 51; malha_('suco', VV, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(VV) // w - 1) for i in range(w - 1)], q.mat('suco', (232, 190, 128), .05, spec=.9))
    q.PAI[0] = velho; return o
def luzes_dentro(f=1.0): K.luz('ld1', 'ponto', (.030, .085, HF + .052), .60 * f, (1, .84, .74), raio=.012); K.luz('ld2', 'ponto', (-.045, .150, HF + .030), .55 * f, (1, .72, .62), raio=.015); K.luz('ld3', 'ponto', (.020, .200, HF + .035), .5 * f, (1, .80, .70), raio=.015)
# ---------------------------------------------------------------- comida
def _massa(nome, seg, forma_, m, semente=0, amp=.12, freq=3.0, uvk=1.0):
    """pedaço irregular: esfera deformada por forma_(d) e um ruído suave"""
    from mathutils import noise
    VV, U_ = [], []; h = seg // 2
    for j in range(h + 1):
        for i in range(seg): t, a = math.pi * j / h, 2 * math.pi * i / seg; d = V(math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)); k = 1 + amp * noise.noise(d * freq + V(semente * 7.3, 1, 2)) * 2 + amp * .35 * noise.noise(d * freq * 3.1 + V(semente, 5, 2)); VV.append(V(*forma_(d)) * k); U_.append((i / seg * 2 * uvk, j / h * uvk))
    return malha_(nome, VV, grade_f(seg, h + 1), m, U_)
def carne(t=.02, s=0, nome='carne'):
    m = D.materials.get('carne_m') or q.mat('carne_m', (142, 62, 44), .38, tex=TX + 'carne.png', escala=1, spec=.5); q8 = lambda v, e=.55: math.copysign(abs(v) ** e, v); return _massa(nome, 40, lambda d: (q8(d.x) * t, q8(d.y) * t * .72, q8(d.z) * t * .80), m, s, .10, 2.6)
def pao(t=.024, s=0, nome='pao'):
    m = D.materials.get('pao_m') or q.mat('pao_m', (226, 178, 108), .75, tex=TX + 'pao.png', escala=1, spec=.2); q8 = lambda v, e=.6: math.copysign(abs(v) ** e, v); return _massa(nome, 40, lambda d: (q8(d.x) * t, q8(d.y) * t * .55, q8(d.z) * t * .8), m, s + 20, .14, 3.4)
def repolho(t=.026, s=0, nome='repolho'):
    m = D.materials.get('repolho_m') or q.mat('repolho_m', (150, 190, 88), .42, tex=TX + 'repolho.png', escala=1, spec=.4); VV, U_ = [], []; n = 26
    for j in range(n):
        for i in range(n): u, v = i / (n - 1) * 2 - 1, j / (n - 1) * 2 - 1; r = math.hypot(u, v); VV.append((u * t * (1 + .1 * math.sin(v * 5 + s)), .45 * t * r * r + .16 * t * math.sin(6 * math.atan2(v, u) + s) * r ** 3, v * t)); U_.append((i / (n - 1), j / (n - 1)))
    o = malha_(nome, VV, grade_f(n, n, False), m, U_); x = o.modifiers.new('e', 'SOLIDIFY'); x.thickness = t * .09; return o
def ovo(t=.018, s=0, nome='ovo'): return _massa(nome, 36, lambda d: (d.x * t, d.y * t, d.z * t * 1.28), D.materials.get('ovo_m') or K.cor('ovo_m', (246, 240, 226), .30, spec=.5), s, .015, 2)
def cenoura(t=.03, s=0, nome='cenoura'): return q.torno(nome, [(0, t), (t * .30, t * .97), (t * .40, t * .80), (t * .36, t * .2), (t * .27, -t * .5), (t * .13, -t * 1.1), (0, -t * 1.35)], D.materials.get('cenoura_m') or K.cor('cenoura_m', (232, 122, 40), .45, spec=.4), 24)
def fio_m(): return D.materials.get('barbante') or K.cor('barbante', (226, 210, 172), .8)
def fio(nome, pts, r=.0011, m=None): return q.tubo(nome, [tuple(p) for p in pts], r, m or fio_m(), 6)
def amarra(o, t, topo=.05, nome='fio'):
    """barbante em cruz em volta do pedaço (raios t) e a ponta que sobe; tudo preso à peça"""
    k = 1.04; tx, ty, tz = t; an = np.linspace(0, 2 * math.pi, 25); q8 = lambda v, e: math.copysign(abs(v) ** e, v); L = [fio(nome + 'a', [(q8(math.cos(a), .62) * tx * k, 0, q8(math.sin(a), .62) * tz * k) for a in an]), fio(nome + 'b', [(0, q8(math.cos(a), .62) * ty * k, q8(math.sin(a), .62) * tz * k) for a in an])]
    if topo: L.append(fio(nome + 'c', [(0, 0, tz * k), (.0006, 0, tz + topo * .5), (0, 0, tz + topo)]))
    L.append(q.torno(nome + 'n', [(0, .0026), (.0022, .0015), (.0028, 0), (.0022, -.0015), (0, -.0026)], fio_m(), 10, (0, 0, tz * k + .001))); [setattr(x, 'parent', o) for x in L]; return L
def anima_(o, f, loc=None, rot=None, esc=None): K.anima(o, f, loc, rot, esc)
def cam_(N, pos, alvo, lente=45, ab=8, inclina=None, foco=None):
    """câmera por funções de f (quadro)"""
    for f in range(N): p, a = Vector(pos(f)), Vector(alvo(f)); E.cam(f, p, a, lente(f) if callable(lente) else lente, (Vector(foco(f)) - p).length if foco else (a - p).length, ab, inclina(f) if inclina else 0)
def cv(L):
    """curva suave que passa pelos pontos [(quadro, valor)]; valor pode ser número ou vetor"""
    X = np.array([a for a, _ in L], float); Y = np.array([np.atleast_1d(np.array(b, float)) for _, b in L]); T = np.arange(X[0] - 30, X[-1] + 31, .25); G = np.stack([np.interp(T, X, Y[:, k]) for k in range(Y.shape[1])], 1); w = np.hanning(33); w /= w.sum(); G = np.stack([np.convolve(np.pad(G[:, k], 16, 'edge'), w, 'valid') for k in range(G.shape[1])], 1); return lambda f: (lambda r: r if len(r) > 1 else float(r[0]))(np.array([np.interp(f, T, G[:, k]) for k in range(G.shape[1])]))
def solta_no(c, w, m, nome='numero', prof=.22):
    """número em relevo (fonte Anton) com w metros de altura, centrado embaixo"""
    t = D.curves.new(nome, 'FONT'); t.body = c; t.font = D.fonts.load(AQ + '/../../biblioteca3d/fontes/Anton.ttf', check_existing=True); t.extrude = prof / 2 / w; t.bevel_depth = .012; t.bevel_resolution = 2; o = D.objects.new(nome, t); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o); P = np.array([v.co[:] for v in me.vertices]); a, b = P.min(0), P.max(0); k = w / (b[1] - a[1])
    for v in me.vertices: v.co = ((v.co.x - (a[0] + b[0]) / 2) * k, -v.co.z * k, (v.co.y - a[1]) * k)
    u = me.uv_layers.new(name='UV') if not me.uv_layers else me.uv_layers[0]
    for pl in me.polygons:
        for l in pl.loop_indices: c_ = me.vertices[me.loops[l].vertex_index].co; n = pl.normal; u.data[l].uv = (c_.z, c_.x) if abs(n.y) > .5 else (c_.z, c_.y) if abs(n.x) > .5 else (c_.x, c_.y)
    return q.obj(nome, me, m), (b[0] - a[0]) * k
def quica(f, f0, alt, dur=7):
    """altura de quem cai de alt e quica (chega em f0)"""
    if f < f0 - dur: return alt
    if f < f0: u = (f - f0 + dur) / dur; return alt * (1 - u * u)
    u = (f - f0) / 6; return alt * .05 * 4 * u * (1 - u) if u < 1 else 0
def cordao(nome, linha, r=.0011, m=None, seg=6):
    """barbante que muda de forma: linha(f) -> pontos (n, 3)"""
    def malha(f):
        P = np.asarray([tuple(p) for p in linha(f)], float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; X = np.cross(T, [.31, .17, 1.]) + 1e-6; X /= np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(T, X); g = np.linspace(0, 2 * np.pi, seg, endpoint=False); return (P[:, None] + (X[:, None] * np.cos(g)[None, :, None] + Y[:, None] * np.sin(g)[None, :, None]) * r).reshape(-1, 3)
    n = len(linha(0)); o = viva(nome, m or fio_m(), malha(0), grade_f(seg, n)); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; K.por_quadro(lambda f: (o.data.vertices.foreach_set('co', malha(f).astype(np.float32).ravel()), o.data.update())); return o
def bez(a, b, c, d, n=24): t = np.linspace(0, 1, n)[:, None]; a, b, c, d = [np.array(tuple(v), float) for v in (a, b, c, d)]; return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d
def vidro_corpo(A):
    """corpo de vidro parado, com esqueleto do tronco, estômago e intestinos reais (BodyParts3D) dentro. Chamar com a pose já aplicada"""
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=q.BIB + '/anatomia/anatomia.glb'); nv = [o for o in D.objects if o not in a and o.type == 'MESH']; bpy.context.view_layer.update(); W = {o.name.split('.')[0]: np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in nv}; T = np.vstack(list(W.values())); oe, od = W['orgao__olho_e'].mean(0), W['orgao__olho_d'].mean(0); gz = -1 if oe[0] < od[0] else 1
    eh, z0 = (oe[2] + od[2]) / 2, T[:, 2].min(); k = float(A.D['olho'][2]) / (eh - z0); cost = np.vstack([w for n, w in W.items() if 'rib' in n and 'osso' in n] or [T]); cx, cy = (oe[0] + od[0]) / 2, (cost[:, 1].min() + cost[:, 1].max()) / 2; lx = np.ptp(cost[:, 0]) * k; tz = 1.24; hx = abs(A.bv.ray_cast(V(0, .01, tz), V(1, 0, 0))[0].x) * 2; fy, by = A.bv.ray_cast(V(0, .01, tz), V(0, -1, 0))[0].y, A.bv.ray_cast(V(0, .01, tz), V(0, 1, 0))[0].y; sx, sy = min(1, (hx - .030) / lx), min(1, (by - fy - .030) / (np.ptp(cost[:, 1]) * k)); M = lambda P: np.stack([(P[:, 0] - cx) * gz * k * sx, (P[:, 1] - cy) * gz * k * sy + (fy + by) / 2, (P[:, 2] - z0) * k], 1); print('ANATOMIA k', round(k, 3), 'sx sy', round(sx, 3), round(sy, 3), 'estomago', M(W['orgao__estomago']).min(0).round(3), M(W['orgao__estomago']).max(0).round(3))
    osso = q.mat('osso_v', (238, 226, 202), .45, spec=.4); out = {}; est = M(W['orgao__estomago']); C0, Nn = frente(A, FURO.x, FURO.z); i = np.argmin(np.abs(est[:, 0] - FURO.x) + np.abs(est[:, 2] - FURO.z) + .4 * (est[:, 1] - est[:, 1].min())); dv = np.array([0, C0.y + .030 - est[i][1], FURO.z - est[i][2]]); print('MOVE', dv.round(3))
    mats = {'orgao__estomago': cristal('estomago', (255, 150, 140)), 'orgao__intestino_delgado': q.mat('int_d', (228, 150, 136), .35, spec=.5), 'orgao__intestino_grosso': q.mat('int_g', (206, 122, 108), .35, spec=.5)}
    for o in nv:
        n = o.name.split('.')[0]; P = M(W[n]); zc = P[:, 2].mean()
        if not (n in mats or (n.startswith(('osso', 'cartilagem')) and .86 < zc < 1.50 and np.abs(P[:, 0]).max() < .19)): continue
        P = P + dv * (1 if n in mats else 0) + (np.array([0, .012, -.030]) if 'intestino' in n else 0); me = D.meshes.new('an_' + n); me.from_pydata(P.tolist(), [], [tuple(f.vertices) for f in o.data.polygons]); solda_(me); x = q.obj('an_' + n, me, mats.get(n, osso), liso=True); out[n] = x
    r_ = {o_ for o_ in D.objects if o_ not in a and o_.name.split('.')[0] in W or (o_ not in a and o_.type != 'MESH' and o_.parent is None and not o_.name.startswith('an_') and o_.type == 'EMPTY')}
    for o in nv: D.objects.remove(o, do_unlink=True)
    v = cristal('pele', (214, 236, 250)); c = estatica(A.O['corpo'], 'corpo_vidro', v)
    x = estatica(A.O['calca'], 'calca_parada', K.foto('calca_v', PELE('moco') + '/roupa.webp', .85, .2))
    for o in [o for o in D.objects if o.get('viva') and o.name.split('.')[0] in ('faixa', 'borda_f', 'bolsa_f')]:
        if not o.name.startswith('bolsa'): estatica(o, o.name + '_p')
        D.objects.remove(o, do_unlink=True)
    for o in list(A.O.values()): D.objects.remove(o, do_unlink=True)
    A.O = {}; card = V(.012, .012 + dv[1] * .3, est[:, 2].max() + dv[2] - .012); P = [V(0, -.105, 1.592), V(0, -.060, 1.580), V(0, -.022, 1.545), V(0, -.004, 1.48), V(0, .012, 1.36), V(.004, .012, 1.28), card]; q.tubo('esofago', [tuple(p) for p in P[1:]], .0145, cristal('esofago', (255, 170, 156)), 16); return out, P, est + dv
def mosquete(nome='mosquete'):
    """espingarda de pederneira, cano para +X, boca na origem"""
    r = q.vazio(nome); velho = q.PAI[0]; q.PAI[0] = r; ma = q.mat('nogueira', (104, 58, 30), .42, spec=.45); fe = q.mat('ferro_g', (120, 124, 130), .30, 1); la = q.mat('latao_g', (206, 160, 80), .30, 1); q.torno('cano_g', [(.0088, 0), (.0118, .001), (.0125, .012), (.0125, .55), (.0165, 1.0), (.0165, 1.02), (.0088, 1.02), (.0088, 0)], fe, 32, (0, 0, 0), (0, -math.pi / 2, 0)); q.torno('alma', [(0, .05), (.0088, .05), (.0088, 0)], K.cor('alma_g', (12, 12, 13), .9), 24, (0, 0, 0), (0, -math.pi / 2, 0))
    q.caixa('coronha', (-.60, 0, -.017), (.95, .032, .030), ma, bisel=.010, seg=4); q.torno('vareta', [(0, 0), (.004, 0), (.004, .85), (0, .85)], ma, 12, (-.02, 0, -.034), (0, -math.pi / 2, 0)); [q.torno('braca', [(.0195, -.012), (.0215, -.010), (.0215, .010), (.0195, .012)], la, 32, (x, 0, -.010), (0, math.pi / 2, 0)) for x in (-.14, -.42, -.72)]; q.torno('mira', [(0, .006), (.002, .005), (.003, 0)], la, 12, (-.02, 0, .0125)); q.PAI[0] = velho; return r
