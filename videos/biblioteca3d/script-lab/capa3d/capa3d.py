"""A capa em 3D: um sorriso em que os dentes são os instrumentos, saltando pra fora, e a conta ½ + ½ = 1 feita de notas.
   python capa3d.py SAIDA.png [tamanho] [amostras]      (precisa do pacote bpy, o Blender em Python, e do fonttools com brotli)
Tudo é modelado aqui, do zero. O fundo sai transparente, com a sombra; quem põe a parede é o ../grava_icone.js."""
import math, os, sys, tempfile
import bpy
from mathutils import Vector, Matrix
AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA, TAM, AMOSTRAS = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1080, int(sys.argv[3]) if len(sys.argv) > 3 else 96
bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene
sen, cos, pi, rad = math.sin, math.cos, math.pi, math.radians


def cor(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v] + [1]


def mat(nome, h, rug=.25, metal=0, coat=.6):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = cor(h); p.inputs['Roughness'].default_value = rug; p.inputs['Metallic'].default_value = metal
    p.inputs['Coat Weight'].default_value = coat; p.inputs['Coat Roughness'].default_value = .08
    return m


M = dict(madeira=mat('madeira', '#c4611c', .28), madeira2=mat('madeira2', '#7a2f0c', .3), preto=mat('preto', '#16161b', .18), ouro=mat('ouro', '#ffb52e', .2, .85), ouro2=mat('ouro2', '#d98a12', .25, .85), prata=mat('prata', '#dfe6ea', .2, .85),
         branco=mat('branco', '#fffaf0', .18), osso=mat('osso', '#ffe9c2', .3), labio=mat('labio', '#e3243f', .16, 0, 1), boca=mat('boca', '#5a0817', .6, 0, 0), tambor=mat('tambor', '#d61f3a', .18, .2, 1), pele=mat('pele', '#fff6e2', .5, 0, .1),
         pau=mat('pau', '#e79a4d', .35), amarelo=mat('amarelo', '#ffae0a', .2), menta=mat('menta', '#34d3a6', .2), giz=mat('giz', '#fff3d6', .3), tinta=mat('tinta', '#12382f', .4, 0, 0), corda=mat('corda', '#fff4d8', .3, .3))


def poe(o, m, pai=None, liso=True):
    if o.name not in cena.collection.objects: cena.collection.objects.link(o)
    o.data.materials.append(M[m])
    if liso and o.type == 'MESH':
        for f in o.data.polygons: f.use_smooth = True
    if pai: o.parent = pai
    return o


def grupo(nome):
    o = bpy.data.objects.new(nome, None); cena.collection.objects.link(o); return o


def malha(nome, v, f, m, pai=None, liso=True):
    d = bpy.data.meshes.new(nome); d.from_pydata(v, [], f); d.update()
    return poe(bpy.data.objects.new(nome, d), m, pai, liso)


def torno(perfil, m, pai=None, n=48):
    """gira um perfil [(raio, z)] em volta do eixo z"""
    v = [(r * cos(2 * pi * k / n), r * sen(2 * pi * k / n), z) for r, z in perfil for k in range(n)]
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(perfil) - 1) for k in range(n)]
    return malha('torno', v, f, m, pai)


def tubo(pts, r, m, pai=None, fecha=False, raios=None):
    c = bpy.data.curves.new('tubo', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 8; c.use_fill_caps = True
    s = c.splines.new('NURBS' if len(pts) > 3 else 'POLY'); s.points.add(len(pts) - 1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = raios[i] if raios else 1
    if s.type == 'NURBS': s.order_u = 4; s.use_endpoint_u = not fecha; s.resolution_u = 6
    s.use_cyclic_u = fecha
    return poe(bpy.data.objects.new('tubo', c), m, pai)


def bola(x, y, z, r, m, pai=None, esc=(1, 1, 1)):
    o = torno([(max(1e-4, r * sen(pi * i / 24)), -r * cos(pi * i / 24)) for i in range(25)], m, pai)
    o.location, o.scale = (x, y, z), esc
    return o


def capsula(a, b, r, m, pai=None):
    """bastão de pontas redondas"""
    a, b = Vector(a), Vector(b); L = (b - a).length
    o = torno([(max(1e-4, r * sen(pi / 2 * i / 10)), -r * cos(pi / 2 * i / 10)) for i in range(11)] + [(max(1e-4, r * cos(pi / 2 * i / 10)), L + r * sen(pi / 2 * i / 10)) for i in range(11)], m, pai)
    o.matrix_local = Matrix.Translation(a) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return o


def placa(pts, fundo, gordo, m, pai=None, y=0):
    """recorte com a borda bem redonda, de pé, virado pra câmera (-y)"""
    c = bpy.data.curves.new('placa', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = fundo; c.bevel_depth = gordo; c.bevel_resolution = 7; c.offset = -gordo
    s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = True
    for i, (a, b) in enumerate(pts): s.points[i].co = (a, b, 0, 1)
    o = poe(bpy.data.objects.new('placa', c), m, pai); o.rotation_euler = (pi / 2, 0, 0); o.location = (0, y, 0)
    return o


# ---------------- instrumentos: de pé, frente em -y, com uns 4 de altura
def violino():
    g = grupo('violino')
    meia = [(0, -12), (36, -8), (62, 14), (64, 42), (50, 68), (38, 86), (38, 104), (54, 122), (80, 142), (90, 172), (76, 204), (42, 224), (0, 230)]
    fim = []
    for i in range(len(meia) - 1):                       # contorno suave passando pelos pontos
        a, b, c, d = meia[max(0, i - 1)], meia[i], meia[i + 1], meia[min(len(meia) - 1, i + 2)]
        a = (-meia[1][0], meia[1][1]) if i == 0 else a; d = (-meia[-2][0], meia[-2][1]) if i == len(meia) - 2 else d
        for u in range(8):
            t = u / 8; fim.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    todo = [(x / 100, -y / 100) for x, y in fim] + [(0, -2.3)] + [(-x / 100, -y / 100) for x, y in reversed(fim[1:])]
    placa(todo, .12, .2, 'madeira', g); placa([(x * 1.03, (y + 1.08) * 1.02 - 1.08) for x, y in todo], .02, .07, 'madeira2', g, .2)
    o = placa([(-.12, 1.75), (.12, 1.75), (.17, -.95), (-.17, -.95)], .06, .07, 'preto', g, -.42)
    capsula((0, -.12, 1.4), (0, -.1, 2.05), .16, 'madeira', g)
    tubo([(.0, -.1, 2.05), (0, -.1, 2.3), (0, -.3, 2.52), (0, -.55, 2.42), (0, -.55, 2.15), (0, -.36, 2.12)], .17, 'madeira', g)
    for s in (-1, 1):
        for z in (1.72, 1.98): capsula((s * .14, -.12, z + s * .05), (s * .42, -.12, z + s * .05), .065, 'preto', g)
        tubo([(s * .36, -.36, -.98), (s * .3, -.37, -.92), (s * .27, -.37, -1.05), (s * .36, -.37, -1.2), (s * .42, -.36, -1.36), (s * .37, -.36, -1.46), (s * .31, -.36, -1.4)], .035, 'preto', g)
    placa([(-.24, -1.28), (.24, -1.28), (.2, -1.14), (-.2, -1.14)], .02, .035, 'osso', g, -.5)
    placa([(-.15, -1.45), (.15, -1.45), (.1, -2.05), (-.1, -2.05)], .04, .05, 'preto', g, -.44)
    for x in (-.09, -.03, .03, .09): tubo([(x * .8, -.5, 1.75), (x * 1.3, -.6, -1.2), (x, -.5, -1.5)], .013, 'corda', g)
    return g


def trompete():                                          # campana pra baixo, na direção de quem olha
    g = grupo('trompete')
    torno([(.1, 2.3), (.1, -.7), (.13, -1.0), (.2, -1.25), (.34, -1.5), (.56, -1.72), (.86, -1.88), (.92, -1.9), (.93, -1.86), (.88, -1.82), (.6, -1.62), (.38, -1.4), (.2, -1.1), (.08, -.8), (.02, -.7)], 'ouro', g)
    torno([(.02, 2.75), (.2, 2.76), (.23, 2.7), (.2, 2.6), (.11, 2.45), (.1, 2.25)], 'prata', g)
    tubo([(0, 0, -.55), (-.1, 0, -.95), (-.55, 0, -1.0), (-.72, 0, -.75), (-.72, 0, 0), (-.72, 0, .8), (-.72, 0, 1.35), (-.55, 0, 1.6), (-.1, 0, 1.55), (0, 0, 1.2)], .1, 'ouro', g)
    for z in (-.3, .22, .74):
        capsula((.36, 0, z), (-1.0, 0, z), .2, 'ouro2', g); capsula((.5, 0, z), (.72, 0, z), .06, 'prata', g); bola(.78, 0, z, .17, 'branco', g, (.6, 1, 1))
    return g


def flauta():
    g = grupo('flauta')
    torno([(.001, 2.1), (.18, 2.1), (.23, 2.04), (.23, 1.1), (.27, 1.08), (.27, .92), (.23, .9), (.23, -1.35), (.27, -1.37), (.27, -1.5), (.23, -1.52), (.23, -2.05), (.18, -2.1), (.001, -2.1)], 'prata', g)
    bola(0, -.2, 1.5, .2, 'prata', g, (1.15, .5, .8)); bola(0, -.29, 1.5, .09, 'preto', g, (1.3, .4, 1))
    for z in (.6, .25, -.1, -.5, -.85, -1.2, -1.75): bola(0, -.25, z, .16, 'ouro', g, (1, .55, 1))
    return g


def clarinete():
    g = grupo('clarinete')
    torno([(.001, 2.5), (.07, 2.5), (.12, 2.3), (.2, 1.95), (.21, 1.7), (.24, 1.66), (.24, -1.0), (.28, -1.3), (.4, -1.65), (.62, -1.95), (.68, -2.0), (.62, -2.02), (.3, -1.7), (.001, -1.6)], 'preto', g)
    for z, r in ((1.6, .26), (.25, .27), (-1.12, .29)): torno([(r, z - .07), (r + .05, z - .05), (r + .05, z + .05), (r, z + .07)], 'prata', g)
    torno([(.66, -1.93), (.73, -1.95), (.73, -2.03), (.66, -2.05)], 'prata', g)
    for z in (1.2, .85, .52, -.05, -.4, -.75): bola(0, -.25, z, .15, 'prata', g, (1, .6, 1))
    capsula((.27, -.12, 1.3), (.27, -.12, .5), .05, 'prata', g); capsula((-.29, -.12, -.1), (-.29, -.12, -.9), .05, 'prata', g)
    return g


def caixa():
    g = grupo('caixa')
    torno([(1.15, -.75), (1.17, .6)], 'tambor', g)
    for z in (-.75, .6): torno([(1.12, z - .13), (1.26, z - .13), (1.3, z), (1.26, z + .13), (1.12, z + .13)], 'ouro', g)
    torno([(.001, .68), (1.0, .68), (1.13, .66)], 'pele', g)
    for k in range(10):
        a = 2 * pi * (k + .5) / 10; capsula((1.24 * cos(a), 1.24 * sen(a), -.6), (1.24 * cos(a), 1.24 * sen(a), .45), .055, 'prata', g)
    for a, b in (((-1.35, -.2, 2.2), (.3, -.35, .84)), ((1.35, .05, 2.3), (-.25, -.1, .84))): capsula(a, b, .085, 'pau', g); bola(*b, .16, 'pau', g)
    return g


def harpa():
    g = grupo('harpa')
    tubo([(-.85, 0, -1.7), (-.9, 0, -.6), (-.92, 0, .6), (-.9, 0, 1.5), (-.7, 0, 1.95), (-.35, 0, 1.7), (.05, 0, 1.25), (.5, 0, 1.2), (.85, 0, 1.55), (1.05, 0, 1.75)], .17, 'ouro', g)
    tubo([(1.05, 0, 1.75), (.95, 0, 1.0), (.55, 0, 0), (0, 0, -.9), (-.5, 0, -1.55), (-.85, 0, -1.8)], .25, 'ouro2', g, raios=[.7, .8, 1, 1.15, 1.2, 1])
    bola(-.83, 0, 1.92, .26, 'ouro', g); bola(1.05, 0, 1.75, .27, 'ouro', g); bola(-.8, 0, -1.8, .32, 'ouro2', g)
    for x, a, b in ((-.62, 1.8, -1.45), (-.38, 1.65, -1.2), (-.12, 1.35, -.85), (.14, 1.18, -.45), (.4, 1.12, .0), (.64, 1.25, .5)): tubo([(x, -.03, a), (x, -.03, b)], .028, 'corda', g)
    return g


# ---------------- o sorriso
ZC = 3.05
topo = lambda a: 3.25 + .12 * abs(a) / 54
base = lambda a: topo(a) + 2.85 - 1.0 * (abs(a) / 54) ** 2
sai = lambda a: -1.25 * cos(rad(a) * 1.25)               # a boca é curva: o meio vem pra frente
P = lambda a, r, y=0: Vector((r * sen(rad(a)), sai(a) + y, ZC - r * cos(rad(a))))


def dente(a, b, m, fundo=.34, r0=None, r1=None, y=0, gordo=.13):
    """tecla ou dente gordinho entre os ângulos a e b"""
    n, c = 10, []
    for i in range(n + 1): c.append((a + (b - a) * i / n, r0 or topo))
    for i in range(n + 1): c.append((b + (a - b) * i / n, r1 or base))
    fr, tr = [P(g, f(g), y - fundo) for g, f in c], [P(g, f(g), y + fundo) for g, f in c]; N = len(c)
    o = malha('dente', fr + tr, [tuple(range(N))[::-1], tuple(range(N, 2 * N))] + [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)], m, liso=True)
    v = o.modifiers.new('b', 'BEVEL'); v.width = gordo; v.segments = 6; v.limit_method = 'ANGLE'; v.angle_limit = rad(40)
    w = o.modifiers.new('n', 'WEIGHTED_NORMAL'); w.keep_sharp = False
    return o


F = 57
borda = [P(-F + 2 * F * i / 40, topo(-F + 2 * F * i / 40) - .18) for i in range(41)] + [P(F - 2 * F * i / 40, base(F - 2 * F * i / 40) + .2) for i in range(41)]
tubo(borda, .3, 'labio', fecha=True)
n = 41
malha('boca', [p + Vector((0, .5, 0)) for p in borda], [(i, i + 1, 2 * n - 2 - i, 2 * n - 1 - i) for i in range(n - 1)], 'boca')
G = 18
for i in range(5): dente(-G + i * 7.2 + .3, -G + (i + 1) * 7.2 - .3, 'branco')
for i in (1, 2, 4):
    a = -G + i * 7.2; dente(a - 2.1, a + 2.1, 'preto', .4, lambda g: topo(g) + .02, lambda g: topo(g) + (base(g) - topo(g)) * .58, -.3, .1)
for a in (-24.6, -37.2, -49.4, 24.6, 37.2, 49.4): dente(a - 5.6, a + 5.6, 'branco', .3, y=.18)

# cada instrumento salta da boca: gira junto com o dente, deita pra frente e passa do lábio
for f, a, r, k, y, deita, vira in ((violino, -24.5, 5.15, .96, -1.45, -.5, .25), (trompete, -38.5, 5.35, .78, -1.7, -.6, .5), (flauta, -54, 4.15, .8, -1.5, -.3, 0),
                                   (clarinete, 24, 5.1, .82, -1.3, -.55, -.1), (caixa, 37.5, 5.55, .74, -1.9, .42, 0), (harpa, 57, 3.75, .84, -1.3, -.12, -.25)):
    o = f(); o.location = P(a, r, y); o.scale = (k,) * 3
    o.matrix_basis = Matrix.Translation(P(a, r, y)) @ Matrix.Rotation(-rad(a), 4, 'Y') @ Matrix.Rotation(deita, 4, 'X') @ Matrix.Rotation(vira, 4, 'Z') @ Matrix.Scale(k, 4)

# ---------------- as notas: um triângulo com a ponta pra cima, na ordem da conta ½ + ½ = 1
from fontTools.ttLib import TTFont
t = TTFont(os.path.join(AQUI, '..', 'pagina', 'fontes', 'kalam-latin-700-normal.woff2')); t.flavor = None
ttf = os.path.join(tempfile.mkdtemp(), 'k.ttf'); t.save(ttf); LETRA = bpy.data.fonts.load(ttf)


def nota(x, y, z, texto, rabo, m, k, gira):
    g = grupo('nota'); bola(0, 0, 0, .8, m, g, (1.08, .62, .84)).rotation_euler = (0, -.25, 0)
    capsula((.68, 0, .1), (.68, 0, 2.15), .125, m, g)
    if rabo: tubo([(.68, 0, 2.05), (.74, -.02, 1.8), (.98, -.05, 1.5), (1.3, -.08, 1.2), (1.42, -.1, .82), (1.32, -.1, .5)], .2, m, g, raios=[.9, 1.25, 1.2, .95, .6, .2])
    c = bpy.data.curves.new('t', 'FONT'); c.body = texto; c.font = LETRA; c.size = 1.3; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .05; c.bevel_depth = .02
    o = poe(bpy.data.objects.new('t', c), 'tinta', g); o.rotation_euler = (pi / 2, 0, 0); o.location = (-.02, -.5, -.02)
    g.matrix_basis = Matrix.Translation((x, y, z)) @ Matrix.Rotation(gira, 4, 'Y') @ Matrix.Rotation(-.12, 4, 'X') @ Matrix.Scale(k, 4)


nota(-2.0, -1.5, .62, '½', True, 'amarelo', .8, -.22)
nota(-.12, -2.1, 2.2, '½', True, 'amarelo', 1.0, 0)
nota(1.75, -1.5, .62, '1', False, 'menta', .8, .2)
capsula((-1.0, -1.9, .72), (-.56, -1.9, .92), .11, 'giz'); capsula((-.88, -1.9, 1.04), (-.68, -1.9, .6), .11, 'giz')
for d in (0, .3): capsula((.42 + d * .4, -1.9, .72 + d), (.9 + d * .4, -1.9, .5 + d), .11, 'giz')

# ---------------- parede que só recebe sombra, luz e câmera
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 1.0, 0), rotation=(pi / 2, 0, 0)); bpy.context.object.is_shadow_catcher = True
w = bpy.data.worlds.new('w'); cena.world = w; w.use_nodes = True; nt = w.node_tree
bg = next(x for x in nt.nodes if x.type == 'BACKGROUND'); gr = nt.nodes.new('ShaderNodeTexGradient'); mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); rp = nt.nodes.new('ShaderNodeValToRGB')
mp.inputs['Rotation'].default_value = (0, pi / 2, 0); mp.inputs['Location'].default_value = (.5, 0, 0); mp.inputs['Scale'].default_value = (.5, .5, .5)
rp.color_ramp.elements[0].color = (.1, .16, .15, 1); rp.color_ramp.elements[1].color = (.95, .97, 1, 1)
for a, b in ((tc.outputs['Generated'], mp.inputs[0]), (mp.outputs[0], gr.inputs[0]), (gr.outputs[0], rp.inputs[0]), (rp.outputs[0], bg.inputs[0])): nt.links.new(a, b)
bg.inputs[1].default_value = .8


def luz(loc, tam, forca, c=(1, 1, 1)):
    d = bpy.data.lights.new('l', 'AREA'); d.size, d.energy, d.color = tam, forca, c
    o = bpy.data.objects.new('l', d); cena.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


luz((-6, -9, 9), 4, 1650, (1, .96, .9)); luz((8, -8, 3), 5, 800, (.8, .92, 1)); luz((0, -10, -7), 6, 420, (1, .85, .8))
d = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', d); cena.collection.objects.link(cam); cena.camera = cam
cam.location = (0, -13, .9); cam.rotation_euler = (Vector((-.05, -.8, .12)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); d.sensor_width = 36
d.lens = 24.2                                             # 1,5 vez o quadro visível: é a sobra que o ícone do Android pede

r = cena.render; r.engine = 'CYCLES'; cena.cycles.samples = AMOSTRAS; cena.cycles.use_denoising = True; cena.cycles.max_bounces = 6; r.film_transparent = True
r.resolution_x = r.resolution_y = TAM; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; cena.view_settings.view_transform = 'Standard'; cena.view_settings.exposure = .25; r.filepath = os.path.abspath(SAIDA)
bpy.ops.render.render(write_still=True)
