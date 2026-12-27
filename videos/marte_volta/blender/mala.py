"""A mala antiga do Henrizinho (azul-clara, couro, marca HRYZ ANIMATION na tampa), as roupas dobradas e o pote de pão de queijo. Metros, Z para cima.
mala(): origem no centro do fundo; -Y = frente (alça e fechos), +Y = dobradiça. m['tampa'].rotation_euler.x: 0 fechada, -100° aberta.  pote(): origem no centro do fundo."""
import bpy, bmesh, math, os, random, numpy as np
from mathutils import Vector, Matrix, noise
import quarto as q, objetos as ob, cenarios as K
D = bpy.data; TX = os.path.dirname(os.path.abspath(__file__)) + '/tex/'; W, P, H, HT = .66, .43, .150, .055
def m_(nome, arq, cor, rug, esc=1.0, **k): return D.materials.get(nome) or q.mat(nome, cor, rug, tex=TX + arq if arq else None, escala=esc, **k)
def contorno(w, p, r, n=7):
    L = []
    for cx, cy, a0 in ((w / 2 - r, p / 2 - r, 0), (-w / 2 + r, p / 2 - r, 90), (-w / 2 + r, -p / 2 + r, 180), (w / 2 - r, -p / 2 + r, 270)):
        for i in range(n + 1): a = math.radians(a0 + 90 * i / n); L.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return L
def casca(nome, w, p, h, mf, md, r=.045, esp=.006, vira=False):
    """meia mala: parede de fora, borda, parede de dentro e fundo; vira=True: tampa (boca para baixo)"""
    A = [(contorno(w, p, r), h), (contorno(w - 2 * esp, p - 2 * esp, r - esp), h)]; anel = [(contorno(w - .016, p - .016, r - .008), 0, 0), (contorno(w - .004, p - .004, r - .002), .003, 0), (contorno(w, p, r), .010, 0), (contorno(w, p, r), h, 0), (contorno(w - 2 * esp, p - 2 * esp, r - esp), h, 1), (contorno(w - 2 * esp, p - 2 * esp, r - esp), esp, 1)]
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UV'); L = [[bm.verts.new((x, y, z)) for x, y in c] for c, z, _ in anel]; n = len(L[0]); ac = [0]
    for i in range(n): a, b = anel[2][0][i], anel[2][0][(i + 1) % n]; ac.append(ac[-1] + math.dist(a, b))
    for k in range(len(L) - 1):
        for i in range(n):
            j = (i + 1) % n; f = bm.faces.new((L[k][i], L[k][j], L[k + 1][j], L[k + 1][i])); f.material_index = anel[k + 1][2]; f.smooth = True
            for l, (s, z) in zip(f.loops, ((ac[i], anel[k][1]), (ac[i + 1], anel[k][1]), (ac[i + 1], anel[k + 1][1]), (ac[i], anel[k + 1][1]))): l[uv].uv = (s, z)
    for c, m, inv in ((L[0], 0, True), (L[-1], 1, False)):
        f = bm.faces.new(c[::-1] if inv else c); f.material_index = m
        for l in f.loops: l[uv].uv = (l.vert.co.x, l.vert.co.y)
    if vira: bmesh.ops.scale(bm, vec=(1, 1, -1), verts=bm.verts[:]); bmesh.ops.translate(bm, vec=(0, 0, h), verts=bm.verts[:]); bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); o = q.obj(nome, me, mf); me.materials.append(md); w_ = o.modifiers.new('n', 'WEIGHTED_NORMAL'); w_.keep_sharp = True; return o
def faixa(nome, w, p, z, alto, m, r=.045, sai=.0022):
    """fita de couro em volta (tira chata com quinas boleadas)"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UV'); An = [(contorno(w + 2 * s, p + 2 * s, r + s), z + dz) for s, dz in ((0, -alto / 2), (sai, -alto / 2 + .0015), (sai, alto / 2 - .0015), (0, alto / 2))]; L = [[bm.verts.new((x, y, h)) for x, y in c] for c, h in An]; n = len(L[0]); s = 0
    for i in range(n):
        j = (i + 1) % n; ds = math.dist(An[0][0][i], An[0][0][j])
        for k in range(3):
            f = bm.faces.new((L[k][i], L[k][j], L[k + 1][j], L[k + 1][i])); f.smooth = True
            for l, (a, b) in zip(f.loops, ((s, An[k][1]), (s + ds, An[k][1]), (s + ds, An[k + 1][1]), (s, An[k + 1][1]))): l[uv].uv = (a, b)
        s += ds
    me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); return q.obj(nome, me, m)
def canto(nome, x, y, z, sx, sy, sz, m, r=.045, tam=.062):
    """cantoneira: um oitavo de casca arredondada"""
    bm = bmesh.new(); N = 8; V = {}
    for i in range(N + 1):
        for j in range(N + 1):
            a = math.pi / 2 * i / N; u = j / N; e = .0026; cx, cy = x - sx * r, y - sy * r; dx, dy = math.cos(a), math.sin(a)
            if u < .55: h = tam * (1 - u / .55); p = (cx + sx * dx * (r + e), cy + sy * dy * (r + e), z + sz * -(h + .006))
            else: k = (u - .55) / .45; p = (cx + sx * dx * ((r + e) * (1 - k * .92)), cy + sy * dy * ((r + e) * (1 - k * .92)), z + sz * (e - .006 * (1 - min(1, k * 5)) ** 2))
            V[i, j] = bm.verts.new(p)
    [setattr(bm.faces.new((V[i, j], V[i + 1, j], V[i + 1, j + 1], V[i, j + 1])), 'smooth', True) for i in range(N) for j in range(N)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); o = q.obj(nome, me, m); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .0012; s.offset = 1; return o
def mala(nome='mala'):
    az = m_('mala_azul', 'mala_azul.webp', (150, 194, 214), .52, 1.0, spec=.4); fo = m_('mala_forro', 'forro.webp', (238, 228, 206), .9, .5); co = m_('mala_couro', 'couro.webp', (150, 92, 52), .5, .5); la = K.cor('mala_metal', (206, 178, 120), .28, 1.0)
    R = ob.raiz(nome); casca('ml_fundo', W, P, H, az, fo); faixa('ml_fx1', W, P, H - .012, .020, co); faixa('ml_fx2', W, P, .014, .018, co)
    [canto('ml_ct', sx * W / 2, sy * P / 2, 0, sx, sy, -1, co) for sx in (-1, 1) for sy in (-1, 1)]
    for x in (-.19, .19): q.caixa('ml_cinta', (x, -P / 2 - .0020, H / 2), (.034, .0045, H - .004), co, 'z', .0015); q.caixa('ml_fecho', (x, -P / 2 - .0055, H - .020), (.042, .006, .030), la, 'x', .002)
    [q.caixa('ml_alca_b', (x, -P / 2 - .005, H - .060), (.024, .010, .022), la, 'x', .003) for x in (-.075, .075)]; q.tubo('ml_alca', [(-.075, -P / 2 - .010, H - .060), (-.062, -P / 2 - .036, H - .060), (0, -P / 2 - .043, H - .060), (.062, -P / 2 - .036, H - .060), (.075, -P / 2 - .010, H - .060)], .0085, co)
    T = q.vazio(nome + '_tampa', (0, P / 2, H + .001)); T.parent = R; q.PAI[0] = T; dy = -P / 2
    def t(o): o.location.y += dy; return o
    t(casca('mt_casca', W, P, HT, az, fo, vira=True)); t(faixa('mt_fx1', W, P, .012, .020, co)); t(faixa('mt_fx2', W, P, HT - .012, .016, co)); [canto('mt_ct', sx * W / 2, sy * P / 2 + dy, HT, sx, sy, 1, co, tam=.040) for sx in (-1, 1) for sy in (-1, 1)]
    for x in (-.19, .19): q.caixa('mt_cinta', (x, dy, HT + .0012), (.034, P - .004, .0034), co, 'y', .0012); q.caixa('mt_cinta2', (x, -P - .0020, HT / 2), (.034, .0045, HT - .002), co, 'z', .0012); q.caixa('mt_trinco', (x, -P - .0065, .006), (.030, .005, .034), la, 'x', .002)
    pl = K.quadro('mt_placa', .285, .106, K.foto('mala_placa', TX + 'placa.webp', .5), (0, dy - .01, HT + .0014), (-90, 0, 0)); ad = K.disco('mt_marte', .050, K.foto('mala_marte', TX + 'marte.webp', .45), (.268, dy - .115, HT + .0014), (-90, 0, 14)); q.tubo('mt_elastico', [(-W / 2 + .02, dy + .06, .012), (0, dy + .075, .010), (W / 2 - .02, dy + .05, .012)], .004, m_('elastico', None, (92, 140, 168), .8)); ob.fim(R); R['tampa'] = T.name; return R, T
def dobrada(nome, w, p, h, cor, camadas=3, semente=1, tecido=None):
    """roupa dobrada: camadas de pano com a dobra redonda na frente, um pouco desencontradas e com caimento"""
    m = tecido or D.materials.get('pano_%02x%02x%02x' % cor) or q.mat('pano_%02x%02x%02x' % cor, cor, .92, normal=next((K.PH + 'textura/cotton_jersey/' + x for x in os.listdir(K.PH + 'textura/cotton_jersey') if '_nor_gl_' in x and x.endswith('.jpg')), None), escala=.22, relevo=.7, spec=.2, brilho=.3); rd = random.Random(semente); bm = bmesh.new(); uv = bm.loops.layers.uv.new('UV'); e = h / camadas; NX, NY, NC = 40, 34, 5; amostra = lambda i, n: math.copysign(1 - (1 - abs(i / n * 2 - 1)) ** 1.9, i / n * 2 - 1)
    for c in range(camadas):
        z0 = e * c; ox, oy = rd.uniform(-.005, .005), rd.uniform(-.004, .004); ww, pp = w * rd.uniform(.965, 1), p * rd.uniform(.965, 1); s0 = rd.uniform(0, 50); g = lambda x, y: .0075 * noise.noise(Vector((x * 8, y * 9, s0))) + .0040 * noise.noise(Vector((x * 24, y * 15, s0))) + .0016 * noise.noise(Vector((x * 60, y * 40, s0)))
        pf = [(-1 + 2 * i / NC, 0) for i in range(NC + 1)]; V = {}
        for i in range(NX + 1):
            for j in range(NY + 1):
                x, y = amostra(i, NX), amostra(j, NY); esp = e / 2 * 1.10 * math.sqrt(max(0, 1 - min(1, max(0, (abs(x) - (1 - 1.5 * e / ww)) / (1.5 * e / ww)) ** 2 + max(0, (abs(y) - (1 - 1.5 * e / pp)) / (1.5 * e / pp)) ** 2))); X, Y = ox + x * ww / 2, oy + y * pp / 2; gz = g(X, Y) * (c + 1) / camadas
                for lado in (1, -1): V[i, j, lado] = (X, Y, z0 + e / 2 + lado * esp + gz * (1 if lado > 0 else .55))
        B = {}
        for i in range(NX + 1):
            for j in range(NY + 1):
                bo = i in (0, NX) or j in (0, NY); a = bm.verts.new(V[i, j, 1]); B[i, j, 1] = a; B[i, j, -1] = a if bo else bm.verts.new(V[i, j, -1])
        for i in range(NX):
            for j in range(NY):
                for l in (1, -1):
                    vs = [B[i, j, l], B[i + 1, j, l], B[i + 1, j + 1, l], B[i, j + 1, l]]; f = bm.faces.new(vs if l > 0 else vs[::-1]); f.smooth = True
                    for lo in f.loops: lo[uv].uv = (lo.vert.co.x, lo.vert.co.y + lo.vert.co.z)
    me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); return q.obj(nome, me, m, True)
def meia(loc, cor, r=.034, semente=0):
    """par de meias enrolado"""
    rd = random.Random(semente); o = ob.funde('ml_meia', [((0, 0, r * .8), (r * 1.18, r * .92, r * .80), 20), ((r * .5, r * .2, r * .85), (r * .72, r * .74, r * .74), 60)], K.cor('meia_%02x%02x%02x' % cor, cor, .95), voxel=.003, alisa=6); o.location = loc; o.rotation_euler.z = rd.uniform(0, 6); return o
def pote(nome='pote', cheio=True, r=.082, h=.118):
    """pote de vidro fino com tampa azul e a fita escrita à mão"""
    R = ob.raiz(nome); vi = D.materials.get('cristal_100_pote') or q.mat('cristal_100_pote', (246, 250, 250), .02); q.torno('pt_vidro', ob.apoio([(0, .001), (r - .010, .001), (r - .002, .005), (r, .013), (r, h - .008), (r - .003, h)], .0012), vi, 72)
    tp = K.cor('pote_tampa', (62, 134, 190), .42); q.torno('pt_tampa', ob.apoio([(r + .0005, h - .010), (r + .005, h - .010), (r + .006, h - .008), (r + .006, h + .008), (r + .003, h + .012), (r - .010, h + .0125), (r - .014, h + .010), (0, h + .010)], .0012), tp, 72); K.quadro('pt_marca', .078, .078, K.foto('pote_marca', TX + 'tampa.webp', .42), (0, .0, h + .0102), (-90, 0, 0))
    if cheio:
        mp = m_('pao_queijo', 'pao.webp', (232, 178, 92), .62, 1.0, spec=.3); rd = random.Random(5); n = 0
        for c, (z, anel) in enumerate(((.030, 5), (.066, 5), (.095, 5))):
            for k in range(anel + 1):
                a = 6.283 * k / anel + c * .63; ra = 0 if k == anel else r - .034; b = rd.uniform(.0275, .0305); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=30, v_segments=20, radius=1, calc_uvs=True); s0 = rd.uniform(0, 90)
                for v in bm.verts: d = v.co.normalized(); f = 1 + .055 * noise.noise(d * 1.6 + Vector((s0, 0, 0))) + .030 * noise.noise(d * 4.5 + Vector((0, s0, 0))) - .035 * max(0, noise.noise(d * 3.1 + Vector((0, 0, s0)))) ** .5; v.co = Vector((d.x * b * f, d.y * b * f, d.z * b * .80 * f + (.004 if d.z > 0 else 0)))
                uv = bm.loops.layers.uv.verify(); ux, uy = rd.random(), rd.random()
                for f in bm.faces:
                    f.smooth = True
                    for l in f.loops: l[uv].uv = (l[uv].uv.x * .5 + ux, l[uv].uv.y * .25 + uy)
                me = D.meshes.new('pq'); bm.to_mesh(me); bm.free(); o = q.obj(f'pt_pao{n}', me, mp); o.location = (ra * math.cos(a), ra * math.sin(a), z - .004 + rd.uniform(-.002, .002)); o.rotation_euler = (rd.uniform(-.5, .5), rd.uniform(-.5, .5), rd.uniform(0, 6)); n += 1
    me = D.meshes.new('fita'); N = 20; ab = .115 / r; V = []; F = []; U = []                       # fita crepe colada na curva, virada para -Y
    for i in range(N + 1):
        for j in (0, 1): a = -math.pi / 2 + (i / N - .5) * ab; V.append(((r + .0009) * math.cos(a), (r + .0009) * math.sin(a), .022 + j * .040)); U.append((i / N, j))
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N)]; me.from_pydata(V, [], F); uv = me.uv_layers.new(name='UV')
    for l in me.loops: uv.data[l.index].uv = U[l.vertex_index]
    q.obj('pt_fita', me, K.foto('pote_fita', TX + 'etiqueta.webp', .8), True); return ob.fim(R)
VERM, JEANS, CINZA, AZUL, CREME, AMARELO = (176, 30, 32), (52, 74, 112), (150, 152, 156), (122, 176, 206), (232, 222, 200), (224, 170, 62)
def arruma(R, vao=True, camisa=True):
    """roupas dentro da mala: duas pilhas com um vão no meio para o pote. Alturas: esquerda .118 (a camisa vermelha entra por cima), direita .150"""
    q.PAI[0] = R; L = {}; f = .008
    def pe(o, x, y, z, g=0): o.location = (x, y, z); o.rotation_euler.z = math.radians(g); L[o.name] = o; return o
    pe(dobrada('rp_jeans', .235, .33, .060, JEANS, 2, 1), -.196, .005, f, 1); pe(dobrada('rp_cinza', .226, .31, .050, CINZA, 2, 2), -.194, .0, f + .060, -2)
    if camisa: pe(dobrada('rp_verm', .214, .29, .040, VERM, 2, 3), -.192, -.004, f + .111, 1.5)
    pe(dobrada('rp_azul', .186, .34, .056, AZUL, 2, 4), .220, .0, f, -1); pe(dobrada('rp_creme', .182, .315, .046, CREME, 2, 5), .220, .004, f + .056, 2); pe(dobrada('rp_amar', .178, .30, .040, AMARELO, 2, 6), .219, -.002, f + .103, -1.5)
    pe(dobrada('rp_meio', .180, .36, .026, (92, 104, 122), 1, 7), .015, 0, f, 0); L['m1'] = meia((-.022, .150, f + .026), (236, 236, 232), semente=1); L['m2'] = meia((.056, .156, f + .026), (196, 60, 52), semente=2); q.PAI[0] = None; return L
def afunda(nomes, x, y, z, w=W, p=P, folga=.10):
    """a coberta cede debaixo da mala: nada do pano passa para dentro dela"""
    for n in nomes:
        o = D.objects.get(n)
        if not o: continue
        M = o.matrix_world; I = M.inverted(); o.data = o.data.copy()
        for v in o.data.vertices:
            c = M @ v.co; d = max(abs(c.x - x) - w / 2, abs(c.y - y) - p / 2, 0); t = z - .003 + max(0, d) * .55
            if c.z > t and d < folga: v.co = I @ Vector((c.x, c.y, t))
def viva(prefixos):
    """peça que se mexe vira malha viva: o motor sabe para onde cada ponto foi e a etiqueta ou a marca não borra. Uma peça = um material"""
    for o in [o for o in D.objects if o.type == 'MESH' and o.name.startswith(prefixos)]:
        n = len(o.data.materials)
        if n > 1:
            for k in range(1, n):
                c = o.copy(); c.data = o.data.copy(); o.users_collection[0].objects.link(c); _so(c, k)
            _so(o, 0)
    for o in [o for o in D.objects if o.type == 'MESH' and o.name.startswith(prefixos)]: o['viva'] = 1
def _so(o, k):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != k], context='FACES'); [setattr(f, 'material_index', 0) for f in bm.faces]; bm.to_mesh(o.data); bm.free(); m = o.data.materials[k]; o.data.materials.clear(); o.data.materials.append(m)
