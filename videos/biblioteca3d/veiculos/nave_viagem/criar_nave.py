"""NAVE DE VIAGEM HRYZ (60 m): cápsula, casa pressurizada com janelas acesas, treliça com 4 tanques, 2 asas solares, radiadores, antena e 3 motores. Eixo +Y = frente; 1 unidade = 1 m.
Uso: blender -b --python criar_nave.py → nave_viagem.glb"""
import bpy, os, math, random
from mathutils import Vector, Matrix
A = os.path.dirname(os.path.abspath(__file__)); T = A + '/tex/'; bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(4); C = bpy.context.scene.collection; pi = math.pi
def mat(n, cor=(.8, .8, .8), met=0, rug=.5, tex=None, nor=None, rm=None, luz=0, fn=1):
    m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Metallic'].default_value = met; b.inputs['Roughness'].default_value = rug
    def im(f, dado):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(T + f); t.image.colorspace_settings.name = 'Non-Color' if dado else 'sRGB'; return t
    if tex: L.new(im(tex, 0).outputs[0], b.inputs['Base Color'])
    if rm: s = N.new('ShaderNodeSeparateColor'); L.new(im(rm, 1).outputs[0], s.inputs[0]); L.new(s.outputs['Green'], b.inputs['Roughness']); L.new(s.outputs['Blue'], b.inputs['Metallic'])
    if nor: q = N.new('ShaderNodeNormalMap'); q.inputs[0].default_value = fn; L.new(im(nor, 1).outputs[0], q.inputs['Color']); L.new(q.outputs[0], b.inputs['Normal'])
    if luz: b.inputs['Emission Color'].default_value = (*cor, 1); b.inputs['Emission Strength'].default_value = luz
    return m
M = dict(casco=mat('casco', tex='casco.jpg', nor='casco_n.jpg', rm='casco_r.jpg'), branco=mat('branco', (.80, .81, .82), 0, .48), manta=mat('manta', (.86, .56, .20), .9, .32, nor='manta_n.jpg', fn=1.2), prata=mat('prata', (.70, .72, .75), .9, .30, nor='manta_n.jpg', fn=.8), metal=mat('metal', (.42, .44, .47), .9, .38), escuro=mat('escuro', (.035, .04, .05), .3, .5), azul=mat('azul', (.09, .44, .75), 0, .45), solar=mat('solar', met=.35, rug=.22, tex='solar.jpg'), sverso=mat('solar_verso', (.62, .60, .55), .1, .6), rad=mat('radiador', (.86, .87, .88), 0, .35), janela=mat('janela', (1, .78, .48), 0, .3, luz=3.2), sino=mat('sino', (.20, .17, .16), .95, .34), dentro=mat('bocal_dentro', (.05, .045, .045), .6, .6), vd=mat('luz_verde', (.1, 1, .3), luz=6), vm=mat('luz_vermelha', (1, .08, .05), luz=6))
O = []
def obj(n, v, f, m, uv=None, liso=True):
    e = bpy.data.meshes.new(n); e.from_pydata(v, [], f); o = bpy.data.objects.new(n, e); C.objects.link(o); e.materials.append(M[m]); u = e.uv_layers.new(name='UVMap')
    if uv:
        for p in e.polygons:
            for l, q in zip(p.loop_indices, uv[p.index]): u.data[l].uv = q
    for p in e.polygons: p.use_smooth = liso
    O.append(o); return o
def torno(n, perf, m, seg=96, uvx=1, uv01=None, M4=None, uvy=1):
    """gira o perfil [(y, raio)] em volta do eixo Y; quinas entre pontos repetidos"""
    v, f, U = [], [], []; y0, y1 = uv01 or (min(p[0] for p in perf), max(p[0] for p in perf)); L = [0]; [L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1])) for a, b in zip(perf, perf[1:])]
    for y, r in perf: v += [(r * math.cos(2 * pi * k / seg), y, r * math.sin(2 * pi * k / seg)) for k in range(seg)]
    tv = lambda i: (perf[i][0] - y0) / (y1 - y0) if uv01 else uvy * L[i] / max(L[-1], 1e-6)
    for i in range(len(perf) - 1):
        if perf[i] == perf[i + 1]: continue
        for k in range(seg): q = (k + 1) % seg; f.append((i * seg + k, (i + 1) * seg + k, (i + 1) * seg + q, i * seg + q)); U.append([(1 - k / seg * uvx, tv(i)), (1 - k / seg * uvx, tv(i + 1)), (1 - (k + 1) / seg * uvx, tv(i + 1)), (1 - (k + 1) / seg * uvx, tv(i))])
    o = obj(n, v, f, m, U); o.data.transform(M4 or Matrix()); o.data.set_sharp_from_angle(angle=math.radians(32)); return o
def caixa(n, c, t, m, ch=.03, rot=None, uv=None):
    x, y, z = [q / 2 for q in t]; v = [(a * x, b * y, d * z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; o = obj(n, v, f, m, [[(0, 0), (0, 1), (1, 1), (1, 0)]] * 6, False)
    if ch: b = o.modifiers.new('b', 'BEVEL'); b.width = min(ch, min(t) * .45); b.segments = 2
    o.matrix_world = Matrix.Translation(c) @ (rot or Matrix()); return o
def tubo(n, pts, r, m, seg=8):
    pts = [Vector(p) for p in pts]; v, f = [], []; up = Vector((.13, .2, .97))
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); a = d.cross(up).normalized(); b = d.cross(a); v += [tuple(p + (a * math.cos(2 * pi * k / seg) + b * math.sin(2 * pi * k / seg)) * r) for k in range(seg)]
    for i in range(len(pts) - 1): f += [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for k in range(seg)]
    return obj(n, v, f, m)
arco = lambda y, r, a0, a1, ry=1, n=10: [(y + math.sin(a0 + (a1 - a0) * i / n) * r * ry, math.cos(a0 + (a1 - a0) * i / n) * r) for i in range(n + 1)]
Ry = lambda a: Matrix.Rotation(a, 4, 'Y')
# CASA (y 2..18, raio 3,6)
torno('casa', [(2.2, 2.3), (2.2, 2.3), (2.9, 3.3), (3.3, 3.6), (3.3, 3.6), (16.6, 3.6), (16.6, 3.6), (17.1, 3.3), (18, 2.2), (18, 2.2)], 'casco', 128, uv01=(2.2, 18))
torno('tampa', [(2.45, 2.62), (2.45, .5)], 'metal', 64); torno('tampa2', [(17.95, .5), (17.95, 2.3)], 'metal', 64)
for y in (3.5, 16.4): torno('aro', [(y - .16, 3.6), (y - .16, 3.72), (y - .16, 3.72), (y + .16, 3.72), (y + .16, 3.72), (y + .16, 3.6)], 'metal', 96)
for k in range(4):   # janelas ovais entre as marcas
    for j, y in enumerate((8.2, 10.4, 12.6)):
        G = Ry(k * pi / 2) @ Matrix.Translation((3.56, y, 0)) @ Matrix.Rotation(-pi / 2, 4, 'Z'); torno('janelaAro', [(0, .62), (.17, .60), (.17, .60), (.17, .44), (.17, .44), (.05, .42)], 'metal', 40, M4=G); torno('janelaVidro', [(.06, .43), (.06, .001)], 'janela', 32, M4=G)
for k in range(8):   # corrimões e caixas de serviço
    a = k * pi / 4 + pi / 8; G = Ry(a); q = [G @ Vector(p) for p in ((3.6, 5, 0), (3.86, 5.05, 0), (3.86, 15, 0), (3.6, 15.05, 0))]; tubo('corrimao', q, .035, 'azul'); [tubo('pe', [G @ Vector((3.58, y, 0)), G @ Vector((3.86, y, 0))], .03, 'metal', 6) for y in (7.5, 10, 12.5)]
    if k % 2: caixa('servico', G @ Vector((3.72, 5.6 + k * .9, .75)), (.35, 1.5, .8), 'branco', .06, G)
# CÁPSULA na frente (y 18..25)
torno('tunel', [(17.9, 1.5), (18.5, 1.5), (18.5, 1.5), (18.5, 1.85), (18.5, 1.85), (18.9, 1.85), (18.9, 1.85)], 'metal'); torno('escudo', [(18.9, 2.5), (18.9, 2.5), (19.25, 2.62), (19.25, 2.62)], 'escuro'); torno('capsula', [(19.25, 2.6), (19.25, 2.6), (19.9, 2.55), (23.0, 1.35), (23.25, 1.15), (23.25, 1.15)], 'casco', 96, uv01=(-3.15, 23.52)); torno('nariz', [(23.25, 1.15), (23.25, .8), (23.25, .8), (24.1, .72), (24.1, .72), (24.1, .58), (24.1, .58), (23.9, .5), (23.9, 0.001)], 'metal', 64)
inc = math.atan2(2.55 - 1.35, 3.1)
for k in range(6): a = k * pi / 3 + .35; G = Ry(a) @ Matrix.Translation((1.98, 21.4, 0)) @ Matrix.Rotation(inc, 4, 'Z') @ Matrix.Rotation(-pi / 2, 4, 'Z'); torno('capAro', [(-.02, .44), (.09, .42), (.09, .42), (.09, .30), (.09, .30)], 'escuro', 32, M4=G); torno('capVidro', [(.05, .31), (.05, .001)], 'janela', 24, M4=G)
for k in range(4): G = Ry(k * pi / 2 + pi / 4); caixa('jatos', G @ Vector((2.62, 19.9, 0)), (.5, .9, .7), 'branco', .1, G); [torno('jato', [(0, .07), (.24, .13), (.24, .10), (.02, .05)], 'escuro', 16, M4=G @ Matrix.Translation((2.9, 19.9 + dy, dz)) @ Matrix.Rotation(-pi / 2, 4, 'Z')) for dy, dz in ((.25, 0), (-.25, 0), (0, .2), (0, -.2))]
# TRELIÇA e tanques (y -22..2)
q = 1.25; cantos = [(q, q), (q, -q), (-q, -q), (-q, q)]
for i, (x, z) in enumerate(cantos): tubo('longa', [(x, -22, z), (x, 2.4, z)], .11, 'metal', 10)
for j in range(11):
    y = -21.6 + j * 2.35
    for i in range(4): a, b = cantos[i], cantos[(i + 1) % 4]; tubo('trav', [(a[0], y, a[1]), (b[0], y, b[1])], .07, 'metal', 8); (j < 10) and tubo('diag', [(a[0], y, a[1]), (b[0], y + 2.35, b[1])] if (i + j) % 2 else [(b[0], y, b[1]), (a[0], y + 2.35, a[1])], .055, 'metal', 6)
torno('miolo', [(-22, .55), (2.4, .55)], 'manta', 40, uvx=1, uvy=7)
for k in range(4):
    a = k * pi / 2; G = Ry(a) @ Matrix.Translation((3.55, 0, 0)); r = 1.95; torno('tanque', arco(-17.4, r, -pi / 2, 0, .7) + [(-17.4, r), (-3.2, r)] + arco(-3.2, r, 0, pi / 2, .7), 'prata' if k % 2 else 'manta', 72, uvx=3, uvy=5, M4=G)
    for y in (-15.6, -10.3, -5): torno('cinta', [(y - .22, r + .02), (y - .22, r + .07), (y - .22, r + .07), (y + .22, r + .07), (y + .22, r + .07), (y + .22, r + .02)], 'branco', 64, M4=G); [tubo('suporte', [Ry(a) @ Vector((1.2, y + d, 0)), Ry(a) @ Vector((1.75, y, 0))], .09, 'metal') for d in (-.6, .6)]
    tubo('cano', [Ry(a + pi / 4) @ Vector(p) for p in ((2.05, 1.6, 0), (2.25, .6, 0), (2.25, -18.5, 0), (1.7, -20.5, 0))], .12, 'metal', 12)
# RADIADORES (em cima e embaixo) e ASAS SOLARES (lados)
for s in (-1, 1):
    tubo('hasteR', [(0, -.4, s * 1.2), (0, -.4, s * 6.6)], .13, 'metal', 10)
    for j in range(3): caixa('radiador', (0, -.4, s * (7.9 + j * 2.7)), (.10, 5.6, 2.55), 'rad', .02); [tubo('veia', [(e * .065, y - .4, s * (6.7 + j * 2.7)), (e * .065, y - .4, s * (9.1 + j * 2.7))], .03, 'metal', 6) for y in (-2.1, -1.05, 0, 1.05, 2.1) for e in (-1, 1)]
    tubo('hasteS', [(s * 1.2, 1.3, 0), (s * 27, 1.3, 0)], .17, 'metal', 12); torno('junta', [(-.5, .4), (-.5, .4), (.5, .4), (.5, .4)], 'branco', 32, M4=Matrix.Translation((s * 5.2, 1.3, 0)) @ Matrix.Rotation(pi / 2, 4, 'Z'))
    for e in (-1, 1):
        y0, y1 = (1.62, 6.3) if e > 0 else (-3.7, .98); x0, x1 = 7.2 * s, 26.6 * s; z = .05
        for k, m in ((1, 'solar'), (-1, 'sverso')): v = [(x0, y0, k * z), (x0, y1, k * z), (x1, y1, k * z), (x1, y0, k * z)]; ok = (s > 0) != (k > 0); obj('painel', v, [(0, 1, 2, 3) if ok else (3, 2, 1, 0)], m, [[(0, 0), (1, 0), (1, 1), (0, 1)] if ok else [(0, 1), (1, 1), (1, 0), (0, 0)]], False)
        for p in ([(x0, y0, 0), (x1, y0, 0)], [(x0, y1, 0), (x1, y1, 0)], *[[(x0 + (x1 - x0) * i / 6, y0, 0), (x0 + (x1 - x0) * i / 6, y1, 0)] for i in range(7)]): tubo('quadro', p, .085, 'branco', 8)
    caixa('luzNav', (s * 27.1, 1.3, 0), (.3, .3, .3), 'vd' if s > 0 else 'vm', .08)
# ANTENA de prato
AN = -pi / 4 - .42      # fora da marca
G = Matrix.Translation((0, 14.2, 0)) @ Ry(AN); tubo('mastro', [G @ Vector(p) for p in ((3.5, 0, 0), (5.1, .4, 0))], .10, 'metal'); G2 = Ry(AN) @ Matrix.Translation((5.3, 14.7, 0)) @ Matrix.Rotation(-pi / 3, 4, 'Z'); torno('prato', [(.62 * (r / 1.7) ** 2, r) for r in [i * .17 + .001 for i in range(11)]] + [(.66, 1.72), (.62, 1.70)] + [(.62 * (r / 1.7) ** 2 - .05, r) for r in [1.7 - i * .17 + .001 for i in range(11)]], 'branco', 64, M4=G2); tubo('foco', [G2 @ Vector((0, 0, 0)), G2 @ Vector((0, 1.25, 0))], .05, 'metal'); [tubo('tripe', [G2 @ Vector((1.45 * math.cos(k * 2.094), .5, 1.45 * math.sin(k * 2.094))), G2 @ Vector((0, 1.2, 0))], .03, 'metal', 6) for k in range(3)]
# MOTORES
torno('placa', [(-23.4, 2.6), (-23.4, 2.6), (-22.9, 3.1), (-22.0, 3.1), (-22.0, 3.1), (-21.7, 1.5)], 'branco', 96); torno('fundo', [(-23.4, 2.6), (-23.4, .001)], 'escuro', 64)
for k in range(3):
    a = k * 2 * pi / 3 + pi / 2; G = Matrix.Translation((1.45 * math.cos(a), -23.2, 1.45 * math.sin(a))); sino = [(-.2, .42), (-.7, .34), (-1.0, .30), (-1.35, .42), (-1.9, .68), (-2.7, .95), (-3.6, 1.14), (-4.3, 1.22)]; torno('sino', sino + [(-4.3, 1.22), (-4.34, 1.20), (-4.3, 1.17)], 'sino', 64, M4=G); torno('bocal', [(y, r - .05) for y, r in reversed(sino)] + [(-.6, .001)], 'dentro', 48, M4=G); [torno('anel', [(y - .05, r), (y - .05, r + .07), (y + .05, r + .07), (y + .05, r)], 'metal', 48, M4=G) for y, r in ((-1.9, .68), (-2.7, .95), (-3.6, 1.14))]; torno('camara', [(0, .5), (0, .5), (-.35, .5), (-.35, .5), (-.35, .3)], 'metal', 40, M4=G)
# junta por material
for o in O:
    for m in list(o.modifiers): bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
G = {}
for o in O: G.setdefault((o.data.materials[0].name), []).append(o)
for n, L in G.items():
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); L[0].name = L[0].data.name = 'N_' + n; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
print('TRIS', sum(len(p.vertices) - 2 for o in bpy.data.objects for p in o.data.polygons), len(bpy.data.objects))
bpy.ops.export_scene.gltf(filepath=A + '/nave_viagem.glb', export_format='GLB', export_image_format='AUTO', export_yup=True, export_apply=True)
