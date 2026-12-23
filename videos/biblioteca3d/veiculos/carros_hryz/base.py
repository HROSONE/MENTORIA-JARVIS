"""Kit de carros HRYZ no Blender 4.2: casca por altura/laterais, fusos, recortes projetados na lataria (vidro, faróis, linhas, marca), rodas e exportação.
Eixos: s = metros a partir do bico; x = lateral (+x é o lado esquerdo do motorista); z = altura. O bico fica em -Y (vira +Z no jogo)."""
import bpy, math, os, sys, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
COL = bpy.context.scene.collection
C = type('C', (), {'L': 4.5})                                    # comprimento do carro atual
Y = lambda s: s - C.L / 2
def cor(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c)
CARB, PRETO, BORR, METAL, CINZA = cor('#1b1e24'), cor('#0b0c0f'), cor('#131418'), cor('#c9d0d8'), cor('#5b626c')
# ------------------------------------------------------------------ materiais (nome = papel no jogo)
def mat(nome, rug, metal=0, emis=None):
    m = bpy.data.materials.new(nome); m.use_nodes = True; m.use_backface_culling = True; n = m.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal
    a = n.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Cor'; n.links.new(a.outputs['Color'], b.inputs['Base Color'])
    if emis: b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = 1
    return m
PINT, PECA, VIDRO, CROMO = mat('pintura', .26, .25), mat('pecas', .55), mat('vidro', .06, .3), mat('cromo', .18, .9)
FAROL, FREIO, RE, SETAE, SETAD = mat('farol', .15, 0, (.75, .9, 1)), mat('freio', .2, 0, (1, .01, .015)), mat('re', .2, 0, (1, 1, 1)), mat('setaE', .2, 0, (1, .32, 0)), mat('setaD', .2, 0, (1, .32, 0))
NEON = mat('neon', .3, 0, (1, 1, 1))
GRUPOS = {}                                                       # material -> objetos
def _guarda(o, m): GRUPOS.setdefault(m.name, []).append(o); return o
def pinta(o, c):
    a = o.data.color_attributes.get('Cor') or o.data.color_attributes.new('Cor', 'BYTE_COLOR', 'CORNER')
    if callable(c):
        me = o.data; vs = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', vs); vs = vs.reshape(-1, 3); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
        k = c(vs[:, 1] + C.L / 2, vs[:, 0], vs[:, 2]); a.data.foreach_set('color', np.c_[k, np.ones(len(k))][li].ravel())
    else: a.data.foreach_set('color', list((*c, 1)) * len(a.data))
    return o
def objeto(verts, faces, m, c, liso=True, guarda=True):
    me = bpy.data.meshes.new('o'); me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces]); me.validate(); me.update()
    o = bpy.data.objects.new('o', me); COL.objects.link(o); me.materials.append(m); me.polygons.foreach_set('use_smooth', [liso] * len(me.polygons)); pinta(o, c)
    if guarda: _guarda(o, m)
    return o
def aplica(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o
def normais(o):
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); return o
# ------------------------------------------------------------------ peças simples
def caixa(s0, s1, x0, x1, z0, z1, c, m=PECA, ch=.008, seg=1, gira=None, guarda=True):
    v = [(x, y, z) for x in (-(x1 - x0) / 2, (x1 - x0) / 2) for y in (-(s1 - s0) / 2, (s1 - s0) / 2) for z in (-(z1 - z0) / 2, (z1 - z0) / 2)]
    o = objeto(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, c, False, guarda)
    if ch: b = o.modifiers.new('b', 'BEVEL'); b.width = ch; b.segments = seg; aplica(o); pinta(o, c)
    o.data.transform(Matrix.Translation((((x0 + x1) / 2), Y((s0 + s1) / 2), (z0 + z1) / 2)) @ (gira or Matrix())); return o
def dois(f):
    """repete a peça dos dois lados: f(sg)"""
    return [f(1), f(-1)]
def chapa(cont, x, esp, c, m=PECA):
    n = len(cont); v = [(x - esp / 2, Y(s), z) for s, z in cont] + [(x + esp / 2, Y(s), z) for s, z in cont]
    return normais(objeto(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)], m, c, False))
def lamina(cont, z, esp, c, m=PECA):
    n = len(cont); zf = z if callable(z) else (lambda x, s: z); v = [(x, Y(s), zf(x, s)) for x, s in cont] + [(x, Y(s), zf(x, s) + esp) for x, s in cont]
    return normais(objeto(v, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)], m, c, False))
def curva(pts, n=24):
    """Catmull-Rom pelos pontos"""
    p = [np.array(q, float) for q in pts]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; r = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, max(2, n // (len(p) - 3) + 1))[(0 if i == 1 else 1):]:
            a, b, d, e = p[i - 1:i + 3]; r.append(.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
    return r
def tubo(pts, r, c, m=PECA, n=8, achata=1):
    """tubo por pontos (s, x, z); achata < 1 deixa a seção em gota (braço de suspensão)"""
    P = [Vector((x, Y(s), z)) for s, x, z in pts]; V, F = [], []; up = Vector((0, 0, 1))
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); a = d.cross(up); a = a.normalized() if a.length > 1e-3 else Vector((1, 0, 0)); b = a.cross(d); rr = r[i] if hasattr(r, '__len__') else r
        for k in range(n): t = 2 * math.pi * k / n; V.append(p + a * math.cos(t) * rr + b * math.sin(t) * rr * achata)
    for i in range(len(P) - 1):
        for k in range(n): F.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    F += [tuple(range(n))[::-1], tuple(range((len(P) - 1) * n, len(P) * n))]; return normais(objeto(V, F, m, c))
def disco(s, x, z, r, eixo, c, m=PECA, esp=.02, n=20, r2=None):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=esp, vertices=n, rotation={'x': (0, math.pi / 2, 0), 'y': (math.pi / 2, 0, 0), '-y': (-math.pi / 2, 0, 0), 'z': (0, 0, 0)}[eixo], location=(x, Y(s), z)); o = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    return _guarda(pinta(o, c), m)
def anel(s, x, z, r, t, eixo, c, m=CROMO, n=28):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=t, major_segments=n, minor_segments=8, rotation={'x': (0, math.pi / 2, 0), 'y': (math.pi / 2, 0, 0), 'z': (0, 0, 0)}[eixo], location=(x, Y(s), z)); o = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    return _guarda(pinta(o, c), m)
# ------------------------------------------------------------------ funções de forma
def itp(s, pts): p = np.array(pts, float); return np.interp(s, p[:, 0], p[:, 1])
def suave(s, pts, r=.08): s = np.asarray(s, float); return np.mean([itp(s + k * r, pts) for k in np.linspace(-1, 1, 9)], axis=0)
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)
def casca(altura, larg, lateral, fundo, s0=0, s1=None, recuo=None, recuo_t=None, ns=88, nx=36, nz=7, arred=.05, c=(1, 1, 1), m=PINT, conc=.75):
    """lataria: topo = altura(s, x); laterais = larg(s) - lateral(s, q), q de 0 (embaixo) a 1 (borda). Estações concentradas nas pontas."""
    s1 = C.L if s1 is None else s1; t = np.linspace(0, 1, ns + 1); tt = t - conc * np.sin(2 * math.pi * t) / (2 * math.pi)
    u = np.linspace(-1, 1, nx + 1); u = np.sign(u) * (1 - (1 - np.abs(u)) ** 1.25); V, R = [], []
    for t in tt:
        s = s0 + t * (s1 - s0); w = float(larg(s)); wt = w - float(lateral(s, 1)); z0 = float(fundo(s)); zb = float(altura(s, wt)); lin = []
        def p(x, z):
            d = (recuo(x) * (1 - t) ** 4 if recuo else 0) - (recuo_t(x) * t ** 6 if recuo_t else 0); V.append((x, Y(s + d), z)); return len(V) - 1
        lado = [(w - float(lateral(s, q)), z0 + (max(zb - arred, z0) - z0) * q) for q in np.linspace(0, 1, nz + 1)]
        lin += [p(-x, z) for x, z in lado]
        for uu in u: x = uu * (wt - arred * .35); lin.append(p(x, max(z0, float(altura(s, x)) - arred * .30 * max(0, (abs(uu) - .9) / .1) ** 2)))
        lin += [p(x, z) for x, z in lado[::-1]]; R.append(lin)
    M = len(R[0]); F = [(R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]) for i in range(ns) for j in range(M - 1)] + [(R[i][M - 1], R[i][0], R[i + 1][0], R[i + 1][M - 1]) for i in range(ns)] + [tuple(R[0][::-1]), tuple(R[-1])]
    o = objeto(V, F, m, c)
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0008); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.mesh.select_face_by_sides(number=4, type='GREATER'); bpy.ops.mesh.quads_convert_to_tris(ngon_method='BEAUTY'); bpy.ops.object.mode_set(mode='OBJECT')
    normais(o); return pinta(o, c)
def fuso(est, c, m=PINT, n=28, ns=48, r=.10, xc0=0):
    """corpo por seções (s, x, z, meia largura, meia altura cima, meia altura baixo, expoente): bico, chassi, sidepod, capô do motor"""
    e = np.array(est, float); s0, s1 = e[0, 0], e[-1, 0]; V = []; t = np.linspace(0, 1, ns + 1); t = t - .6 * np.sin(2 * math.pi * t) / (2 * math.pi)
    for q in t:
        s = s0 + q * (s1 - s0); f = lambda k: float(suave(s, e[:, [0, k]], r)); X, Z, w, hc, hb, ex = (f(k) for k in range(1, 7))
        for k in range(n):
            a = 2 * math.pi * k / n; ca, sa = math.cos(a), math.sin(a); V.append((X + w * math.copysign(abs(ca) ** (2 / ex), ca), Y(s), Z + (hc if sa > 0 else hb) * math.copysign(abs(sa) ** (2 / ex), sa)))
    F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(ns) for k in range(n)] + [tuple(range(n)), tuple(range(ns * n, ns * n + n))]
    return normais(objeto(V, F, m, c))
def corta(alvo, o):
    """booleana: tira o da casca; a parede do corte leva o material (peças) e a cor de o"""
    if PECA.name not in [q.name for q in alvo.data.materials]: alvo.data.materials.append(PECA)
    b = alvo.modifiers.new('c', 'BOOLEAN'); b.object = o; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.material_mode = 'TRANSFER'; aplica(alvo)
    for g in GRUPOS.values():
        if o in g: g.remove(o)
    bpy.data.objects.remove(o)
def caixas_de_roda(alvo, eixos, R, fundo_x, folga=.035, n=40):
    for s in eixos:
        for sg in (1, -1): corta(alvo, disco(s, sg * (fundo_x + .4), R + .01, R + folga, 'x', PRETO, PECA, .8, n))
# ------------------------------------------------------------------ recortes projetados na lataria
def vidro_ceu(s, x, z):
    """céu refletido pintado no vidro: escuro embaixo, azul em cima, com uma faixa clara inclinada (vale também no celular, sem reflexo calculado)"""
    a = np.clip((z - z.min()) / max(.05, np.ptp(z)), 0, 1); d = (s + np.abs(x) * .5) * 2.1 - z * 1.6; f = np.clip(1 - np.abs((d % 1.9) - .8) / .22, 0, 1) * .5
    k = (np.clip(a ** 1.7 * .75 + f * a, 0, 1))[:, None]; return np.array(cor('#070b11')) * (1 - k) + np.array(cor('#4f86ad')) * k
class Pele:
    """projeta desenhos 2D na superfície. vista: 'L' laterais (s, z) dos dois lados; 'E'/'D' um lado só; 'T' de cima (x, s); 'F' frente (x, z); 'R' traseira (x, z)"""
    def __init__(self, *objs):
        self.bv = []
        for o in objs: me = o.data; self.bv.append(BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]))
    def ponto(self, vista, a, b, off):
        o, d = {'E': ((6, Y(a), b), (-1, 0, 0)), 'D': ((-6, Y(a), b), (1, 0, 0)), 'T': ((a, Y(b), 6), (0, 0, -1)), 'F': ((a, Y(-3), b), (0, 1, 0)), 'R': ((a, Y(C.L + 3), b), (0, -1, 0))}[vista]
        o, d = Vector(o), Vector(d); melhor = None
        for bv in self.bv:
            h = bv.ray_cast(o, d)
            if h[0] and (melhor is None or h[3] < melhor[2]): melhor = (h[0], h[1], h[3])
        if melhor is None:
            for bv in self.bv:
                q = bv.find_nearest(o + d * 6)
                if melhor is None or q[3] < melhor[2]: melhor = (q[0], q[1], q[3])
        n = melhor[1]; n = n if n.dot(d) < 0 else -n; return melhor[0] + (n * .6 - d * .4) * off
    def malha(self, vista, V2, F, c, m, off):
        V = [self.ponto(vista, a, b, off) for a, b in V2]; d = {'E': (1, 0, 0), 'D': (-1, 0, 0), 'T': (0, 0, 1), 'F': (0, -1, 0), 'R': (0, 1, 0)}[vista]; d = Vector(d); G = []
        for f in F: n = (V[f[1]] - V[f[0]]).cross(V[f[2]] - V[f[0]]); G.append(f if n.dot(d) >= 0 else tuple(f)[::-1])
        return objeto(V, G, m, c)
    def recorte(self, vista, cont, c, m=PECA, off=.004, passo=.07, r=0, ms=None):
        if vista == 'L': return [self.recorte(v, cont, c, (ms or {}).get(v, m), off, passo, r) for v in 'ED']
        if r: cont = arred(cont, r)
        if m is VIDRO and vista != 'F': c = vidro_ceu
        P = np.array(cont, float); fino = []
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]; k = max(1, int(np.hypot(*(b - a)) / passo)); fino += [a + (b - a) * j / k for j in range(k)]
        P = np.array(fino); n = len(P); (a0, b0), (a1, b1) = P.min(0), P.max(0); g = []
        for a in np.arange(a0 + passo * .5, a1, passo):
            for b in np.arange(b0 + passo * .5, b1, passo):
                if dentro(a, b, P) and np.min(np.hypot(P[:, 0] - a, P[:, 1] - b)) > passo * .4: g.append((a, b))
        r_ = delaunay_2d_cdt([Vector(q) for q in list(map(tuple, P)) + g], [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-6); return self.malha(vista, [tuple(q) for q in r_[0]], [tuple(f) for f in r_[2]], c, m, off)
    def linha(self, vista, pts, larg=.007, c=PRETO, m=PECA, off=.002, passo=.05, fecha=False):
        if vista == 'L': return [self.linha(v, pts, larg, c, m, off, passo, fecha) for v in 'ED']
        P = [np.array(q, float) for q in pts]; P = P + [P[0]] if fecha else P; f = [P[0]]
        for a, b in zip(P, P[1:]): k = max(1, int(np.hypot(*(b - a)) / passo)); f += [a + (b - a) * j / k for j in range(1, k + 1)]
        V2, F = [], []
        for i, p in enumerate(f):
            d = f[min(i + 1, len(f) - 1)] - f[max(i - 1, 0)]; d = d / (np.hypot(*d) + 1e-9); nn = np.array((-d[1], d[0])) * larg / 2; V2 += [tuple(p + nn), tuple(p - nn)]
        for i in range(len(f) - 1): F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        return self.malha(vista, V2, F, c, m, off)
    def texto(self, vista, txt, a, b, alt, c, m=PECA, off=.005, esp=1.0, inclina=.18):
        if vista == 'L': return [self.texto(v, txt, a, b, alt, c, m, off, esp, inclina) for v in 'ED']
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.font = FONTE(); cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = alt / .72; cu.space_character = esp; cu.shear = inclina; cu.resolution_u = 3
        o = bpy.data.objects.new('t', cu); COL.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); sg = -1 if vista in 'DR' else 1
        V2 = [(a + sg * v.co.x, b + v.co.y) for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); return self.malha(vista, V2, F, c, m, off)
    def flare(self, s, zc, r, larg, sai, a0=0, a1=180, c=CARB, m=PECA, n=26):
        """moldura do para-lama: arco com seção em caixa que sai da lataria"""
        for v, sg in (('E', 1), ('D', -1)):
            V, F = [], []
            for a in np.radians(np.linspace(a0, a1, n + 1)):
                ca, sa = math.cos(a), math.sin(a); xo = abs(self.ponto(v, s + (r + larg) * ca, zc + (r + larg) * sa, 0).x); xi = xo + sai
                for rr, x in ((r, xo - .10), (r, xi), (r + larg * .55, xi), (r + larg, xo - .004)): V.append((sg * x, Y(s + rr * ca), zc + rr * sa))
            for i in range(n):
                for k in range(3): F.append((i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4))
            F += [(0, 1, 2, 3), (n * 4, n * 4 + 1, n * 4 + 2, n * 4 + 3)]; normais(objeto(V, F, m, c))
def dentro(a, b, P):
    r = False; j = len(P) - 1
    for i in range(len(P)):
        if (P[i][1] > b) != (P[j][1] > b) and a < (P[j][0] - P[i][0]) * (b - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]: r = not r
        j = i
    return r
def arred(cont, r, n=4):
    out = []; N = len(cont)
    for i in range(N):
        p, a, b = (np.array(cont[k % N], float) for k in (i, i - 1, i + 1)); da, db = a - p, b - p; la, lb = np.hypot(*da), np.hypot(*db); q = min(r, la * .45, lb * .45); A, B = p + da / la * q, p + db / lb * q
        for t in np.linspace(0, 1, n + 1): out.append(tuple((1 - t) ** 2 * A + 2 * t * (1 - t) * p + t * t * B))
    return out
_f = []
def FONTE():
    if not _f:
        for c in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
            if os.path.exists(c): _f.append(bpy.data.fonts.load(c)); break
    return _f[0]
def asa(s0, z0, corda, inc, esp, x0, x1, c, m=PECA, n=9, sobe=0, recua=0, nx=1, fz=None):
    """aerofólio entre x0 e x1; sobe/recua: quanto a ponta sobe e vai para trás; fz(u) altura extra ao longo da envergadura"""
    a = np.linspace(0, 1, n) ** 1.3; t = esp * 5 * (.2969 * np.sqrt(a) - .126 * a - .3516 * a ** 2 + .2843 * a ** 3 - .1015 * a ** 4); cv = -.28 * a * (1 - a); pf = list(zip(a, cv + t)) + list(zip(a[::-1], (cv - t)[::-1]))[1:-1]
    ci, si = math.cos(inc), math.sin(inc); V = []; k = len(pf)
    for u in np.linspace(0, 1, nx + 1):
        x = x0 + (x1 - x0) * u
        for px, pz in pf: V.append((x, Y(s0 + recua * u + corda * (px * ci - pz * si)), z0 + sobe * u + (fz(u) if fz else 0) + corda * (px * si + pz * ci)))
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(nx) for j in range(k)] + [tuple(range(k)), tuple(range(nx * k, nx * k + k))]; return normais(objeto(V, F, m, c))
# ------------------------------------------------------------------ rodas (centro na origem, face de fora em +x)
def roda(nome, R, larg, aro, estilo, c_aro, c_det, talao=None, n=40, cravos=0):
    w = larg / 2; ini = {k: list(v) for k, v in GRUPOS.items()}; ra = R * aro
    def giro(perf, c, m=PECA, n=n):
        k = len(perf); v = [(px, Y(C.L / 2) + r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False) for px, r in perf]
        return objeto(v, [(i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j) for i in range(n) for j in range(k - 1)], m, c)
    f = R - ra
    giro([(-w * .8, ra), (-w * .98, ra + f * .25), (-w, ra + f * .55), (-w * .93, R - f * .12), (-w * .8, R - .004), (0, R), (w * .8, R - .004), (w * .93, R - f * .12), (w, ra + f * .55), (w * .98, ra + f * .25), (w * .8, ra)], BORR)
    if talao: giro([(w + .002, ra + f * .42), (w + .003, ra + f * .60)], talao)
    for q in (-.45, 0, .45) if not cravos else (): giro([(w * q - .006, R + .0006), (w * q + .006, R + .0006)], PRETO)
    giro([(w * .84, ra + .004), (w * .97, ra), (w * .93, ra - .016), (w * .72, ra - .022), (-w * .8, ra - .03), (-w * .84, ra + .004)], c_aro, CROMO)
    giro([(w * .15, .02), (w * .15, ra * .78), (w * .05, ra * .78), (w * .05, .02)], cor('#8a9099'), CROMO, 28)
    giro([(-w * .5, 0.001), (-w * .5, ra - .02)], PRETO)
    def raio(a, pts, c=c_aro):
        m_ = Matrix.Rotation(a, 4, 'X'); k = len(pts); v = [m_ @ Vector((x, t * h, r)) for r, h, x, e in pts for x, t in ((x, -1), (x, 1), (x - e, 1.25), (x - e, -1.25))]
        objeto([(p.x, p.y + Y(C.L / 2), p.z) for p in v], [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(k - 1) for j in (0, 1, 3)], CROMO, c, False)
    if estilo == 'super':
        for k in range(5):
            for d in (-.17, .17): raio(2 * math.pi * k / 5 + d * .35, [(.05, .020, w * .62, .03), (ra * .5, .014, w * .74, .03)]); raio(2 * math.pi * k / 5 + d, [(ra * .42, .013, w * .72, .03), (ra - .01, .015, w * .90, .035)])
    elif estilo == 'luxo':
        for k in range(12): raio(2 * math.pi * k / 12, [(.05, .010, w * .72, .03), (ra * .6, .012, w * .82, .03), (ra - .01, .020, w * .92, .03)], c_aro if k % 2 else c_det)
    elif estilo == 'jipe':
        for k in range(6): raio(2 * math.pi * k / 6, [(.06, .040, w * .55, .04), (ra * .6, .028, w * .66, .04), (ra - .012, .040, w * .84, .04)])
        giro([(w * .88, ra - .03), (w * 1.0, ra - .028), (w * 1.0, ra + .008), (w * .88, ra + .01)], c_det, CROMO)
    elif estilo == 'capa':
        giro([(w * .90, .05), (w * .97, ra * .55), (w * .93, ra - .012)], c_aro); giro([(w * .972, ra * .62), (w * .968, ra * .72)], c_det)
        for k in range(8): raio(2 * math.pi * k / 8, [(.07, .004, w * .945, .004), (ra * .52, .010, w * .985, .004)], c_det)
    giro([(w * .3, .062), (w * .86, .055), (w * .92, .038), (w * .92, .001)], c_det, PECA, 14)
    if estilo in ('super', 'luxo', 'jipe'):
        for k in range(5 if estilo != 'jipe' else 6): a = 2 * math.pi * (k + .5) / (5 if estilo != 'jipe' else 6); disco(C.L / 2 + .048 * math.cos(a) * 1.6, w * .66, .048 * math.sin(a) * 1.6, .009, 'x', METAL, CROMO, .03, 6)
    for k in range(cravos):
        for lado in (-1, 1):
            a = 2 * math.pi * (k + (.5 if lado > 0 else 0)) / cravos; o = caixa(C.L / 2 - .030, C.L / 2 + .030, *sorted((lado * w * .30, lado * w * 1.02)), R - .022, R + .014, BORR, PECA, 0); o.data.transform(Matrix.Rotation(a, 4, 'X'))
        a = 2 * math.pi * (k + .25) / cravos; o = caixa(C.L / 2 - .022, C.L / 2 + .022, -w * .24, w * .24, R - .02, R + .012, BORR, PECA, 0); o.data.transform(Matrix.Rotation(a, 4, 'X'))
    novos = [o for k, v in GRUPOS.items() for o in v if o not in ini.get(k, [])]
    for k in list(GRUPOS): GRUPOS[k] = ini.get(k, [])
    return junta(novos, nome, 35)
def junta(ps, nome, ang=35):
    bpy.ops.object.select_all(action='DESELECT')
    for o in ps: o.select_set(True)
    bpy.context.view_layer.objects.active = ps[0]
    if len(ps) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = nome
    if ang: o.data.set_sharp_from_angle(angle=math.radians(ang))
    return o
def separa(nome, fn, ang=35):
    """monta as peças de fn() num objeto só, fora dos grupos por material (o jogo pode mostrar e esconder)"""
    ini = {k: list(v) for k, v in GRUPOS.items()}; fn(); novos = [o for k, v in GRUPOS.items() for o in v if o not in ini.get(k, [])]
    for k in list(GRUPOS): GRUPOS[k] = ini.get(k, [])
    return junta(novos, nome, ang)
def bola(s, x, z, rx, ry, rz, c, m=PINT, n=24):
    V = [(x, Y(s), z + rz)]; k = n // 2
    for i in range(1, k): a = math.pi * i / k; V += [(x + rx * math.sin(a) * math.cos(b), Y(s) + ry * math.sin(a) * math.sin(b), z + rz * math.cos(a)) for b in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    V.append((x, Y(s), z - rz)); F = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)] + [(1 + (i - 1) * n + j, 1 + i * n + j, 1 + i * n + (j + 1) % n, 1 + (i - 1) * n + (j + 1) % n) for i in range(1, k - 1) for j in range(n)] + [(len(V) - 1, 1 + (k - 2) * n + (j + 1) % n, 1 + (k - 2) * n + j) for j in range(n)]; return normais(objeto(V, F, m, c))
def piloto(s, z, cap, det):
    def f():
        h = bola(s, 0, z, .135, .155, .145, lambda q, x, zz: np.where((np.abs(x) < .03)[:, None], np.array(det), np.array(cap))); H = Pele(h)
        H.recorte('F', [(-.105, z + .01), (.105, z + .01), (.10, z + .065), (-.10, z + .065)], PRETO, VIDRO, .006, .03, r=.02); H.texto('L', 'HRYZ', s + .02, z - .03, .045, det, PECA, .004)
        fuso([(s - .14, 0, z - .30, .16, .06, .1, 2.6), (s, 0, z - .24, .20, .09, .1, 2.8), (s + .12, 0, z - .24, .18, .08, .1, 2.8)], det, PECA, 16, 6, .01)
    return separa('piloto', f)
def halo(s, z, c, larg=.30):
    q = curva([(s + .86, larg - .02, z - .19), (s + .60, larg + .02, z - .075), (s + .28, larg - .02, z - .01), (s + .07, larg * .55, z), (s, 0, z), (s + .07, -larg * .55, z), (s + .28, -larg + .02, z - .01), (s + .60, -larg - .02, z - .075), (s + .86, -larg + .02, z - .19)], 40)
    tubo(q, .027, c, PECA, 10, .8); tubo(curva([(s + .01, 0, z), (s - .10, 0, z - .08), (s - .22, 0, z - .27)], 8), [.024] * 7 + [.020] * 3, c, PECA, 8)
def bracos(s, xi, xo, zs, dz, c=CARB):
    """suspensão: dois triângulos e a barra, dos dois lados. zs = (z baixo na roda, z alto na roda)"""
    for sg in (1, -1):
        for a in (-.17, .30): tubo([(s + a, sg * xi, zs[1] + dz), (s, sg * xo, zs[1])], .016, c, PECA, 8, .45); tubo([(s + a - .04, sg * (xi - .02), zs[0] + dz * .6), (s, sg * xo, zs[0])], .016, c, PECA, 8, .45)
        tubo([(s + .10, sg * xi, zs[1] + dz + .04), (s, sg * (xo - .03), zs[0] + .02)], .012, c); tubo([(s - .10, sg * xi, (zs[0] + zs[1]) / 2 + dz), (s - .10, sg * xo, (zs[0] + zs[1]) / 2)], .011, c)
# ------------------------------------------------------------------ fecho: junta por material, põe as rodas, exporta ou fotografa
def fecha(nome, rodas, extras=()):
    """rodas: [(nó, malha, s, x, R)]"""
    raiz = bpy.data.objects.new(nome, None); COL.objects.link(raiz); tri = 0
    for k, ps in GRUPOS.items():
        ps = [o for o in ps if o.name in bpy.data.objects]
        if ps: junta(ps, k, {'pintura': 34, 'vidro': 50}.get(k, 32)).parent = raiz
    for no, base, s, x, R in rodas:
        o = bpy.data.objects.new(no, base.data); COL.objects.link(o); o.location = (x, Y(s), R); o.parent = raiz
        if x < 0: o.rotation_euler = (0, 0, math.pi)
    for b in {r[1] for r in rodas}: bpy.data.objects.remove(b)
    for o in extras: o.parent = raiz
    for o in COL.all_objects:
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri += len(o.data.loop_triangles)
    print(nome, 'TRIANGULOS', tri, {o.name: len(o.data.loop_triangles) for o in COL.all_objects if o.type == 'MESH'})
    if '--fotos' in arg: fotos(nome, arg[arg.index('--fotos') + 1])
    if arg and not arg[0].startswith('--'): bpy.ops.export_scene.gltf(filepath=arg[0], export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_texcoords=False, export_animations=False)
def fotos(nome, P):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 14; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; g = nt.nodes.new('ShaderNodeTexGradient'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.pi / 2, 0); rp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], nt.nodes['Background'].inputs[0]); rp.color_ramp.elements[0].color = (.9, .95, 1, 1); rp.color_ramp.elements[1].color = (.12, .3, .75, 1)
    bpy.ops.mesh.primitive_plane_add(size=80); ch = bpy.data.materials.new('chao'); ch.use_nodes = True; ch.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.20, .23, .28, 1); bpy.context.object.data.materials.append(ch)
    bpy.ops.object.light_add(type='SUN', rotation=(.8, .35, .5)); bpy.context.object.data.energy = 3.4; bpy.context.object.data.angle = .08
    for mm in (FAROL, FREIO, RE, SETAE, SETAD, NEON): mm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .5
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(cam); sc.camera = cam; cam.data.lens = 50; k = max(C.L / 4.9, 1.02) * (1.08 if nome == 'jipe' else 1)
    for n_, pos in (('frente', (4.0, -6.4, 1.8)), ('tras', (-4.4, 6.0, 2.1)), ('lado', (8.8, 0, 1.2)), ('topo', (1.5, -4.0, 7.4))):
        if '--vistas' in arg and n_ not in arg[arg.index('--vistas') + 1]: continue
        cam.location = Vector(pos) * k; cam.rotation_euler = (Vector((0, 0, .55)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{P}/{nome}_{n_}.png'; bpy.ops.render.render(write_still=True)
