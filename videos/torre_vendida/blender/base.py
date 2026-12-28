"""Short da Torre Eiffel vendida (1925): o que é comum às cenas. Usa as ajudas dos Shorts do estômago, da bolha de ar e do raio."""
import bpy, os, sys, math, random, json, importlib.util, numpy as np, bmesh
from mathutils import Vector, Matrix
AQ = os.path.dirname(os.path.abspath(__file__)); _j = json.load(open(AQ + '/../linha.json'))['cenas']
_s = importlib.util.spec_from_file_location('base_estomago', AQ + '/../../estomago_aberto/blender/base.py'); BE = importlib.util.module_from_spec(_s); _s.loader.exec_module(BE); BB, BR = BE.BB, BE.BR
TX = AQ + '/tex/'; LI = _j; BR.LI = BB.BG.LI = BB.LI = BE.LI = LI; BR.TX = BB.TX = TX; globals().update({k: v for k, v in vars(BE).items() if not k.startswith('_') and k not in ('AQ', 'TX', 'LI', 'PELE', 'ES')})
ES = os.environ.get('TORRE', '/tmp/claude-0/s/667494073717/scratchpad/eiffel'); GL = os.environ.get('MODELOS_TORRE', ES + '/sk/glb') + '/'; un = atuar.un
from mathutils.bvhtree import BVHTree
def importa(f, nome=None, loc=(0, 0, 0), giro=0, esc=1.0, pai=None):
    """modelo .glb inteiro como peças soltas presas a um vazio (origem do modelo na origem do vazio)"""
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=f); nv = [o for o in D.objects if o not in a]; bpy.context.view_layer.update(); v = q.vazio(nome or 'mod'); M = [o for o in nv if o.type == 'MESH']; W = {o: o.matrix_world.copy() for o in M}
    for o in M: o.parent = None; o.matrix_world = Matrix(); o.data = o.data.copy() if o.data.users > 1 else o.data; o.data.transform(W[o]); o.parent = v
    [D.objects.remove(o, do_unlink=True) for o in nv if o not in M]; v.location = loc; v.rotation_euler = (0, 0, math.radians(giro)); v.scale = (esc,) * 3; v['pecas'] = [o.name for o in M]; return v, M
def fundido(f, nome, m=None, dec=None, muda=None):
    """o .glb virando uma malha só, com um material nosso"""
    v, M = importa(f, nome + '_v'); bpy.context.view_layer.update(); bm = bmesh.new(); [bm.from_mesh(o.data) for o in M]; me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); [D.objects.remove(o, do_unlink=True) for o in M]; D.objects.remove(v); me.transform(muda) if muda is not None else None; me.materials.clear(); o = q.obj(nome, me, m, liso=False)
    if dec: x = o.modifiers.new('d', 'DECIMATE'); x.ratio = dec
    return o
# ---------------------------------------------------------------- gente
def _miolo(A):
    """medidas da cabeça em repouso, na origem: (centro x, y da testa, y da nuca, meia largura, altura da linha do chapéu)"""
    e = float(A.D['olho'][2]); z = e + .037; ya, yb = [A.bv.ray_cast(V(0, 0, z), V(0, s, 0))[0].y for s in (-1, 1)]; yc = (ya + yb) / 2; mx = max(A.bv.ray_cast(V(0, yc + dy, z), V(1, 0, 0))[0].x for dy in (-.02, 0, .02, .04)); return ya, yb, mx, z
def feltro(cor): n = 'feltro%d_%d_%d' % cor; return D.materials.get(n) or K.cor(n, cor, .92, spec=.15)
def chapeu(A, cor=(52, 56, 68), fita=(20, 20, 24), tipo='fedora', solto=False, sobe=0.0):
    """fedora de feltro (modelo de Marko Korbun, CC BY) ou chapéu-coco; ajusta o tamanho à cabeça e abaixa o cabelo que ficaria por fora"""
    ya, yb, mx, z = _miolo(A); c = V(0, (ya + yb) / 2, z + sobe)
    if tipo == 'fedora':
        v, M = importa(GL + 'chapeu2.glb', 'chapeu'); mats = {0: feltro(cor), 1: feltro(fita)}; G = []
        for o in M: k = 1 if 'trap' in o.name else 0; o.data.materials.clear(); o.data.materials.append(mats[k]); G.append(o)
        Fi = next(o for o in G if 'trap' in o.name); P = np.array([p.co[:] for p in Fi.data.vertices]); a, b = P.min(0), P.max(0); m = (a + b) / 2; kx = (yb - ya + .020) / (b[0] - a[0]); ky = (2 * mx + .020) / (b[1] - a[1]); kz = (kx + ky) / 2 * 1.0; print('CHAPEU faixa', a.round(1), b.round(1), 'k', round(kx, 5), round(ky, 5), 'testa', round(ya, 3), 'nuca', round(yb, 3), 'meia', round(mx, 3))
        R = Matrix(((0, ky, 0, 0), (kx * FRENTE_CH, 0, 0, 0), (0, 0, kz, 0), (0, 0, 0, 1))) @ Matrix.Translation(-Vector((m[0], m[1], a[2]))); [(o.data.transform(R), o.data.flip_normals() if R.determinant() < 0 else None) for o in G]; [setattr(p, 'use_smooth', True) for o in G for p in o.data.polygons]; topo = .115
    else:
        m = feltro(cor); f = feltro(fita); s = (yb - ya + .018) / 2; v = q.vazio('chapeu'); per = [(0, .128), (.35, .124), (.66, .108), (.88, .078), (.985, .040), (1.0, .010), (1.0, 0), (1.18, -.006), (1.38, -.004), (1.48, .008), (1.50, .020), (1.47, .022), (1.44, .012), (1.34, .002), (1.18, .000), (.985, .004), (.96, .030), (.60, .098), (0, .118)]; o = q.torno('coco', [(r * s, h) for r, h in per], m, 96); o2 = q.torno('coco_f', [(1.0 * s, .003), (1.012 * s, .003), (1.010 * s, .030), (.99 * s, .030)], f, 96); G = [o, o2]
        if tipo == 'boina': pass
        for x in G: x.data.transform(Matrix.Diagonal((( 2 * mx + .018) / 2 / s, 1, 1, 1))); x.parent = v
    if not solto: no_osso(A, v, 'head', Matrix.Translation(c) @ Matrix.Rotation(math.radians(-7), 4, 'X')); cabelo_baixo(A, z, ya, yb, mx)
    v['c'] = c[:]; return v
FRENTE_CH = -1
def cabelo_baixo(A, z, ya, yb, mx):
    """fio que ficaria por cima da linha do chapéu é apertado contra a cabeça"""
    o = A.O.get('cabelo'); 
    if o is None: print('SEM CABELO'); return
    M_ = ossoT(A).inverted() @ o.matrix_world; MI = M_.inverted(); a = o.data.attributes['position'].data; n = len(a); P = np.empty(n * 3, np.float32); a.foreach_get('vector', P); P = P.reshape(-1, 3); m = np.array(M_); W = P @ m[:3, :3].T + m[:3, 3]; c = np.array([0, (ya + yb) / 2, z]); W0 = W.copy(); d = W - c; r = np.sqrt((d[:, 0] / (mx + .004)) ** 2 + (d[:, 1] / ((yb - ya) / 2 + .004)) ** 2 + (np.maximum(d[:, 2], 0) / .098) ** 2); alto = np.clip((W[:, 2] - (z - .004)) / .010, 0, 1); k = np.where(r > 1, 1 / r, 1); W = c + d * (1 - alto + alto * k)[:, None]; mi = np.array(MI); n1 = 14 if n % 14 == 0 else 1; raiz = np.repeat(W0[::n1, 2] > z + .006, n1); W = np.where(raiz[:, None], np.stack([c[0] + d[:, 0] * .86 * np.minimum(1, k), c[1] + d[:, 1] * .86 * np.minimum(1, k), np.maximum(z + .012, W[:, 2])], 1), W); P = (W @ mi[:3, :3].T + mi[:3, 3]).astype(np.float32); a.foreach_set('vector', P.ravel()); print('CABELO fios', n, 'presos', int((r > 1)[alto > 0].sum()))
def terno(quem, pos=(0, 0, 0), giro=0, chap=True, roupa=None, **k):
    """conde (o golpista), comprador (dono de ferro-velho) e chefao (gângster), de terno"""
    A = atuar.Ator(f'{ES}/ator/{quem}_ator.blend', pos, giro); A.pos0 = pos; A.quem = quem; bpy.context.scene['ator_tex'] = f'{ES}/ator/tex_{quem}'; A.bv, A.kd = pele_rep(A); v = E.PERS; E.PERS = f'{ES}/terno/{quem}'; BR.veste(A); troca_roupa(A, roupa) if roupa else 0; E.PERS = v; sob_casaca(A); sob_manga(A); A.OLHO = V(*[float(x) for x in A.D['olho']]); A.OLHO.y = -abs(A.OLHO.y); A.OLHO.x = 0
    if chap: A.chap = chapeu(A, **({'conde': dict(cor=(112, 110, 108), fita=(22, 22, 26)), 'comprador': dict(cor=(44, 34, 28), tipo='coco'), 'chefao': dict(cor=(226, 214, 186), fita=(24, 22, 24))}[quem] | k))
    if quem == 'comprador': bigode(A)
    return A
def troca_roupa(A, roupa):
    A.O['jaleco']['fonte'] = f'{ES}/terno/{A.quem}/{roupa}.glb'
def quepe(A):
    """quepe de guarda francês (cilindro baixo de pano, fita vermelha, pala preta) no lugar do chapéu"""
    e = A.OLHO.z; z = e + .040; ya, yb = [A.bv.ray_cast(V(0, 0, z), V(0, s_, 0))[0].y for s_ in (-1, 1)]; yc = (ya + yb) / 2; mx = max(A.bv.ray_cast(V(0, yc + dy, z), V(1, 0, 0))[0].x for dy in (-.02, 0, .02, .04)); rx, ry = mx + .010, (yb - ya) / 2 + .010; v = q.vazio('quepe'); ve = q.PAI[0]; q.PAI[0] = v; m = K.cor('quepe_m', (26, 36, 66), .85); vm = K.cor('quepe_v', (176, 30, 38), .8); pr = K.cor('quepe_p', (14, 14, 18), .18); ou = D.materials.get('latao') or q.mat('latao', (214, 168, 84), .3, 1); n = 56
    def anel(L): return [(math.sin(2 * math.pi * i / n) * rx * k, yc + math.cos(2 * math.pi * i / n) * ry * k + dy, h) for k, h, dy in L for i in range(n)]
    malha_('q_corpo', anel([(1, z - .004, 0), (1, z + .035, 0), (.97, z + .085, -.006), (.93, z + .098, -.008), (.90, z + .096, -.008), (.02, z + .092, -.008)]), grade_f(n, 6), m); malha_('q_fita', anel([(1.012, z + .002, 0), (1.018, z + .004, 0), (1.018, z + .028, 0), (1.005, z + .030, 0)]), grade_f(n, 4), vm); g = 25; W = [(math.sin(a) * rx * (1 + .0 * j) * (1 + .10 * j / 5), yc - math.cos(a) * (ry * 1.01 + .058 * (j / 5) * math.cos(a) ** .5), z + .006 - .024 * (j / 5) ** 1.3) for j in range(6) for a in [math.radians(-68 + 136 * i / (g - 1)) for i in range(g)]]; o = malha_('q_pala', W, grade_f(g, 6, False), pr); x = o.modifiers.new('s', 'SOLIDIFY'); x.thickness = .003; [q.torno('q_bot', [(0, .003), (.006, .002), (.007, 0)], ou, 12, (sx * rx * .93, yc - ry * .42, z + .012), (0, sx * math.pi / 2, 0)) for sx in (-1, 1)]; q.torno('q_dist', [(0, .004), (.012, .003), (.015, 0)], ou, 24, (0, yc - ry * 1.0, z + .055), (math.pi / 2, 0, 0)); q.PAI[0] = ve; no_osso(A, v, 'head', Matrix()); cabelo_baixo(A, z, ya, yb, mx); return v
def sob_manga(A):
    """tira também a pele do cotovelo e do antebraço, que a manga cobre (o cotovelo furava o pano com o braço dobrado)"""
    c = A.O['corpo']; gi = {g.index: g.name for g in c.vertex_groups}; M_ = c.matrix_world; h = {l: Vector(A.P('hand_' + l)) for l in 'lr'}; e = set()
    for v in c.data.vertices:
        g = {gi[x.group]: x.weight for x in v.groups}; t = sum(g.values()) or 1; p = M_ @ v.co
        if sum(w for n, w in g.items() if n.startswith(('lowerarm', 'upperarm'))) / t > .97 and min((p - h[l]).length for l in 'lr') > .055: e.add(v.index)
    bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in e for v in f.verts)], context='FACES_ONLY'); bm.to_mesh(c.data); bm.free()
def bigode(A, cor=(58, 40, 28), n=900):
    """bigode cheio: fiapos curtos presos à cabeça, logo abaixo do nariz"""
    rr = np.random.default_rng(5); VV, F_ = [], []; e = float(A.D['olho'][2]); z0 = e - .067
    for i in range(n):
        x = rr.uniform(-1, 1); x = math.copysign(abs(x) ** .9, x) * .030; z = z0 + rr.uniform(-.0065, .0065) * (1 - (abs(x) / .036) ** 2) - .10 * abs(x) * 1.0; h, nn = frente(A, x, z)
        if h is None: continue
        nn = nn if nn.y < 0 else -nn; L = rr.uniform(.008, .013); s = 1 if x > 0 else -1; d = (V(s * (.55 + .5 * abs(x) / .03), 0, -.85) + nn * .45 + V(rr.normal(0, .12), rr.normal(0, .1), rr.normal(0, .12))).normalized(); a = h - nn * .0005; w = nn.cross(d).normalized() * .00042; b0 = len(VV); m_ = a + d * L * .5 + nn * .0016; t = a + d * L + nn * .0006
        VV += [a - w, a + w, a + nn * .0006, m_ - w, m_ + w, m_ + nn * .0006, t]; F_ += [(b0, b0 + 1, b0 + 4, b0 + 3), (b0 + 1, b0 + 2, b0 + 5, b0 + 4), (b0 + 2, b0, b0 + 3, b0 + 5), (b0 + 3, b0 + 4, b0 + 6), (b0 + 4, b0 + 5, b0 + 6), (b0 + 5, b0 + 3, b0 + 6)]
    o = malha_('bigode', VV, F_, K.cor('bigode', cor, .6, spec=.3), liso=False); no_osso(A, o, 'head', Matrix()); return o
def cabelo_malha(A, cores={'conde': (44, 32, 26), 'comprador': (58, 44, 36), 'chefao': (30, 26, 26)}):
    """cabelo curto e sobrancelha dos figurantes: a própria pele de onde nascem os fios, estufada e escura"""
    from mathutils.kdtree import KDTree
    c = A.O['corpo']; out = []
    for n, est, dist in (('cabelo', .008, .007), ('sobrancelha', .0016, .0015)):
        h = A.O.get(n)
        if h is None or h.type != 'CURVES': continue
        a = h.data.attributes['position'].data; P = np.empty(len(a) * 3, np.float32); a.foreach_get('vector', P); k = 14 if len(a) % 14 == 0 else 1; P = P.reshape(-1, 3)[::k]; Wh = np.array(h.matrix_world); W = P @ Wh[:3, :3].T + Wh[:3, 3]; W = W[::max(1, len(W) // 9000)]; kd = KDTree(len(W)); [kd.insert(w, i) for i, w in enumerate(W)]; kd.balance(); M_ = c.matrix_world
        o = c.copy(); o.data = c.data.copy(); q.colecao('figur').objects.link(o); o.shape_key_clear() if o.data.shape_keys else 0; d = np.array([kd.find(M_ @ v.co)[2] for v in o.data.vertices]); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); no = [v.normal.copy() for v in bm.verts]; peso = np.clip((dist * 2.2 - d) / dist, 0, 1)
        for v in bm.verts: v.co += no[v.index] * (est * float(peso[v.index]) - .0012 * float(peso[v.index] <= 0))
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(peso[v.index] for v in f.verts) <= 0 and sum(peso[v.index] for v in f.verts) < 1.2], context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); o.data.materials.append(D.materials.get('fio_' + A.quem) or K.cor('fio_' + A.quem, cores[A.quem], .75)); o['viva'] = 1; o.name = f'fio_{A.quem}_{n}'; [o.pop(k_) for k_ in ('fonte', 'malha') if k_ in o]; print('FIO', n, len(o.data.polygons)); out.append(o)
    return out
def vira_malha(A, nome, roupa='roupa', rosto=None):
    """segundo (terceiro…) ator de terno da cena: vira malha comum que se mexe. Chamar depois de gravar a pose"""
    q_ = A.quem; print('PECAS', {n: o.type for n, o in A.O.items()}) if not globals().get('_dito') else 0; globals()['_dito'] = 1; pelos = cabelo_malha(A)
    for n, o in list(A.O.items()):
        if n in ('esqueleto', 'mira') or n.endswith('_piv'): continue
        if n == 'sapatos': o.name = f'{nome}_sap'; o['viva'] = 1; [o.data.shape_keys and o.shape_key_clear()]; o.data.materials.clear(); o.data.materials.append(D.materials.get('sap_m') or K.cor('sap_m', (26, 22, 22), .28)); [o.pop(k) for k in ('fonte', 'malha') if k in o]; continue
        if n in ('corpo', 'jaleco'):
            if o.data.shape_keys:
                if n == 'corpo' and rosto:                                                  # expressão parada: fica gravada na malha
                    k_ = o.data.shape_keys.key_blocks; [setattr(b, 'value', 0) for b in k_]; [setattr(k_[a], 'value', v) for a, v in rosto.items() if a in k_]; B = np.array([v.co[:] for v in k_[0].data]); T = B.copy()
                    for b in k_[1:]:
                        if b.value: T += (np.array([v.co[:] for v in b.data]) - np.array([v.co[:] for v in b.relative_key.data])) * b.value
                    o.shape_key_clear(); o.data.vertices.foreach_set('co', T.astype(np.float32).ravel())
                else: o.shape_key_clear()
            solda_(o.data); f = f'{ES}/ator/tex_{q_}/pele0.webp' if n == 'corpo' else f'{ES}/terno/{q_}/{roupa}.jpg'; o.data.materials.clear(); o.data.materials.append(K.foto(f'{nome}_{n}', f, .55 if n == 'corpo' else .9, .35 if n == 'corpo' else .15)); o.name = f'{nome}_{n}'; o['viva'] = 1
            for k in ('fonte', 'malha'):
                if k in o: del o[k]
            for x in o.modifiers:
                if x.type == 'SUBSURF': x.levels = 1
        else: D.objects.remove(o, do_unlink=True); A.O.pop(n)
    A.arm.name = nome + '_esq'; return A
# ---------------------------------------------------------------- coisas
def ferro(): return D.materials.get('ferro') or q.mat('ferro', (124, 96, 74), .62, .35, spec=.4)
def torre(alt=3.0, loc=(0, 0, 0), giro=0, m=None, nome='torre', dec=None): o = fundido(GL + 'torre.glb', nome, m or ferro(), dec, Matrix.Diagonal((alt / 120.944,) * 3 + (1,))); o.location = loc; o.rotation_euler = (0, 0, math.radians(giro)); return o
def etiqueta(arq='vendida', larg=.62):
    """etiqueta de preço de papelão com ilhós e cordão; a origem fica no furo (canto esquerdo)"""
    h = larg * 520 / 900; m = K.foto('et_' + arq, TX + arq + '.png', .7, .25); v = q.vazio('etiqueta'); o = K.quadro('etq', larg, h, m, curva=.012); o.parent = v; o.location = (0, 0, -h / 2 - .012); b = K.quadro('etq_v', larg, h, K.cor('papelao', (190, 40, 44), .8), rot=(0, 0, 180), curva=-.012); b.parent = v; b.location = (0, .004, -h / 2 - .012); a = q.torno('ilhos', [(.012, -.004), (.024, -.004), (.024, .004), (.012, .004), (.012, -.004)], q.mat('latao', (214, 168, 84), .3, 1), 32, (0, -.004, -.030), (math.pi / 2, 0, 0)); a.parent = v; return v
def folha(nome, larg, alt, arq, curva=.01, **k): return K.quadro(nome, larg, alt, K.foto(nome + '_m', TX + arq + '.png', .8, .2), curva=curva, **k)
def azul(f=1.0, c=(0, 0, 1.45), frente_=(.5, -1), **k): s = estudio(k.pop('tam', 14), k.pop('alt', 7)); luzes(V(*c), f, frente_); letreiro((-2.6, 6.94, 4.1), 0, 3.4); return s

# ---------------------------------------------------------------- Paris e arvores
def arvore(semente=1, h=8.5, n=5200):
    """árvore de alameda: tronco e copa cheia de folhas soltas (malhas para copiar)"""
    r = np.random.default_rng(semente); t = q.torno('tr', [(.34, 0), (.20, .5), (.17, h * .34), (.10, h * .62), (0, h * .8)], K.tx('brown_mud_03', 1.0, 'casca', .9, cor=(120, 100, 82)), 12); B = np.array([(r.normal(0, .95), r.normal(0, .95), h * r.uniform(.42, .92), r.uniform(.8, 1.45)) for _ in range(15)]); k = r.integers(0, len(B), n); d = r.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; P = B[k, :3] + d * (B[k, 3] * r.uniform(.72, 1.05, n))[:, None]; a, b = r.normal(0, 1, (n, 3)), r.normal(0, 1, (n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, b); b /= np.linalg.norm(b, axis=1)[:, None]; w = r.uniform(.09, .17, n)[:, None]; VV = np.stack([P - a * w, P - b * w * .6, P + a * w, P + b * w * .6], 1).reshape(-1, 3); c = r.integers(0, 3, n); O = [t]
    for j, cor_ in enumerate(((74, 116, 46), (98, 142, 56), (56, 94, 40))): i = np.where(c == j)[0]; me = D.meshes.new('fo'); me.from_pydata(VV.reshape(n, 4, 3)[i].reshape(-1, 3).tolist(), [], [tuple(range(4 * u, 4 * u + 4)) for u in range(len(i))]); O.append(q.obj(f'folhas{j}', me, D.materials.get(f'folha{j}') or K.cor(f'folha{j}', cor_, .8)))
    for o in O: o.location = (0, 0, -60)
    return O
def paris(sol_dir=(-.50, .62, -.42), torre_y=150, torre_x=0, expo=.18, giro=40, arv=True):
    """alameda com a torre de verdade (121 m) no fundo"""
    s = K.novo(.2, neblina=.0007, cor_neblina=(.60, .74, .90), ceu='kloofendal_48d_partly_cloudy_puresky', forca=1.5, giro=giro, sol=5.0, sol_cor=(1, .93, .80), sol_dir=sol_dir); s['expo'] = expo; E.AJUSTE[:] = [.25, 0, .0007, .60, .74, .90, .55, 1]; q.caixa('grama', (0, 80, -.06), (240, 330, .1), K.cor('grama', (92, 132, 58), .95), bisel=0); q.caixa('alameda', (0, 60, -.045), (6.4, 260, .1), K.tx('concrete_pavers', 1.6, 'pedra', .8), bisel=0); [q.caixa('guia', (sg * 3.28, 60, .02), (.16, 260, .14), K.cor('guia_m', (190, 184, 172), .8), bisel=.01) for sg in (-1, 1)]; torre(120.9, (torre_x, torre_y, 0))
    if arv:
        T = [arvore(j) for j in (1, 2)]; r = np.random.default_rng(3)
        for i in range(12):
            for sg in (-1, 1): e = r.uniform(.85, 1.1); v = q.vazio('arv', (sg * (6.6 + r.uniform(-.3, .3)), -3 + i * 7.5, 0), (0, 0, r.uniform(0, 6))); v.scale = (e,) * 3; [(lambda c: (bpy.context.scene.collection.objects.link(c), setattr(c, 'parent', v), setattr(c, 'location', (0, 0, 0))))(o.copy()) for o in T[i % 2]]
    [K.modelo('street_lamp_01', (sg * 3.9, y, 0), 90 * sg) for sg, y in ((-1, 2.5), (1, 9), (-1, 17))]; return s
def maleta():
    """mala de couro com cantoneiras de latão; origem no meio da alça, comprimento em X, mala para baixo"""
    v = q.vazio('maleta'); ve = q.PAI[0]; q.PAI[0] = v; co = K.tx('brown_leather', .5, 'couro', .45); es = K.cor('couro_e', (74, 40, 22), .5); la = q.mat('latao2', (214, 168, 84), .3, 1); q.caixa('ml', (0, 0, -.215), (.46, .145, .32), co, bisel=.018, seg=3); [q.caixa('tira', (x, 0, -.215), (.035, .151, .326), es, bisel=.004) for x in (-.13, .13)]; q.caixa('emenda', (0, 0, -.13), (.464, .149, .008), la, bisel=.001); [q.caixa('canto', (sx * .212, sy * .056, z), (.045, .042, .045), la, bisel=.012, seg=2) for sx in (-1, 1) for sy in (-1, 1) for z in (-.073, -.357)]; q.tubo('alca', [(-.075, 0, -.052), (-.072, 0, -.020), (-.058, 0, -.003), (0, 0, 0), (.058, 0, -.003), (.072, 0, -.020), (.075, 0, -.052)], .0095, es); q.PAI[0] = ve; return v
def leva_maleta(A, l='r'):
    from importlib import import_module; sys.path.append(AQ + '/../../bolha_de_ar/blender') if AQ + '/../../bolha_de_ar/blender' not in sys.path else 0; P_, Mc = import_module('barco').pega(A, l, .0105); m = maleta(); s_ = 1 if l == 'r' else -1; no_osso(A, m, 'hand_' + l, Mc @ Matrix(((0, s_, 0, 0), (0, 0, s_, 0), (1, 0, 0, 0), (0, 0, 0, 1)))); return P_, m
