"""Peças do submarino: caixas com quina arredondada, canos com curva e braçadeira, armários, válvulas, luminárias, porta estanque redonda.
Eixos do Blender: x = largura, y = comprimento do corredor, z = altura."""
import bpy, math, random
from mathutils import Vector, Matrix
D, C = bpy.data, bpy.context
def limpa(): bpy.ops.wm.read_factory_settings(use_empty=True)
def srgb(c): return tuple(((x / 255) / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c)
def mat(nome, cor=(200, 200, 200), rug=.5, metal=0., emissao=0., tex=None, alfa=None):
    m = D.materials.get(nome)
    if m: return m
    m = D.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; c = (*srgb(cor), 1)
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal
    if emissao: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emissao
    if tex: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = D.images.load(tex, check_existing=True); m.node_tree.links.new(n.outputs[0], b.inputs['Base Color'])
    return m
COL = None
def novo(nome, v, f, m, liso=False, uv=None):
    me = D.meshes.new(nome); me.from_pydata(v, [], f); o = D.objects.new(nome, me); (COL or C.scene.collection).objects.link(o); me.materials.append(m)
    if liso: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if uv:
        l = me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            for k, i in enumerate(p.loop_indices): l.data[i].uv = uv[p.index][k]
    return o
def caixa(p, t, m, b=.008, seg=2, nome='cx', rot=None):
    """caixa de centro p e tamanho t com quina arredondada b"""
    x, y, z = [a / 2 for a in t]; v = [(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    o = novo(nome, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m); o.location = p
    if rot: o.rotation_euler = rot
    if b: d = o.modifiers.new('b', 'BEVEL'); d.width = min(b, min(t) * .45); d.segments = seg; d.limit_method = 'NONE'; d.harden_normals = True; o.data.polygons.foreach_set('use_smooth', [True] * 6)
    return o
def cano(pts, r, m, lados=12, raio=.07, tampa=True):
    """cano que passa pelos pontos, com as curvas arredondadas"""
    P = [Vector(p) for p in pts]; L = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, w = (a - b), (c - b); k = min(raio, u.length * .48, w.length * .48); u.normalize(); w.normalize()
        for i in range(7): t = i / 6; q0, q1 = b + u * k, b + w * k; L.append(q0 * (1 - t) ** 2 + b * 2 * t * (1 - t) + q1 * t * t)
    L.append(P[-1]); v, f = [], []; n0 = None
    for i, p in enumerate(L):
        d = (L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)]).normalized()
        if n0 is None: n0 = d.orthogonal().normalized()
        n0 = (n0 - d * n0.dot(d)).normalized(); e = d.cross(n0)
        for k in range(lados): a = 2 * math.pi * k / lados; v.append(p + (n0 * math.cos(a) + e * math.sin(a)) * r)
        if i:
            for k in range(lados): k2 = (k + 1) % lados; j = i * lados; f.append((j - lados + k, j - lados + k2, j + k2, j + k))
    if tampa: f += [tuple(range(lados))[::-1], tuple(range(len(v) - lados, len(v)))]
    return novo('cano', v, f, m, True)
def roda(p, perfil, eixo, m, lados=32, nome='roda', ang=2 * math.pi):
    """sólido de revolução: perfil = [(raio, altura)], girando em volta de `eixo`"""
    z = Vector(eixo).normalized(); x = z.orthogonal().normalized(); y = z.cross(x); v, f = [], []; n = len(perfil); cheio = ang > 6.28; q = lados if cheio else lados + 1
    for k in range(q):
        a = ang * k / lados; d = x * math.cos(a) + y * math.sin(a)
        for r, h in perfil: v.append(Vector(p) + d * r + z * h)
    for k in range(lados):
        for i in range(n - 1): a, b = k * n + i, ((k + 1) % q) * n + i; f.append((a, b, b + 1, a + 1))
    # face para fora: a área com sinal do perfil diz o sentido (perfil descendo = virado para dentro; o assador jogaria fora)
    if sum((perfil[i][0] + perfil[i + 1][0]) / 2 * (perfil[i + 1][1] - perfil[i][1]) for i in range(n - 1)) < 0: f = [q[::-1] for q in f]
    o = novo(nome, v, f, m); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(38); return o
def toro(p, R, r, eixo, m, lados=28, sub=10): return roda(p, [(R + r * math.cos(2 * math.pi * i / sub), r * math.sin(2 * math.pi * i / sub)) for i in range(sub + 1)], eixo, m, lados, 'toro')
def parafuso(p, eixo, m, r=.009): return roda(p, [(0, r * .75), (r * .7, r * .7), (r, r * .35), (r, 0)], eixo, m, 6, 'paraf')
def valvula(p, eixo, r, m, metal):
    e = Vector(eixo).normalized(); x = e.orthogonal().normalized(); y = e.cross(x); p = Vector(p); toro(p + e * .05, r, r * .13, e, m, 24, 8); roda(p + e * .02, [(0, .05), (r * .2, .05), (r * .24, .03), (r * .16, -.03)], e, metal, 14)
    for k in range(5): a = 2 * math.pi * k / 5; d = x * math.cos(a) + y * math.sin(a); cano([p + e * .05 + d * r * .15, p + e * .05 + d * r * .97], r * .075, m, 6)
def texto(s, p, X, Y, tam, m, fonte=None, esp=.0006):
    c = D.curves.new('t', 'FONT'); c.body = s; c.size = tam; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = esp
    if fonte: c.font = D.fonts.load(fonte, check_existing=True)
    o = D.objects.new('t', c); (COL or C.scene.collection).objects.link(o); c.materials.append(m); X, Y = Vector(X).normalized(), Vector(Y).normalized(); o.matrix_world = Matrix.Translation(Vector(p)) @ Matrix((X, Y, X.cross(Y))).transposed().to_4x4(); return o
