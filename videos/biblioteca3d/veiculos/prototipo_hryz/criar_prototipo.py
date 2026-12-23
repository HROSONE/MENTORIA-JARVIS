"""Protótipo de corrida HRYZ, feito por script no Blender 4.2.
Referência: carros reais LMDh/LMH (cabine fechada em gota, para-lamas altos, barbatana, asa com placas laterais). Sem marcas de terceiros.
Uso: blender -b -P criar_prototipo.py -- <saida.glb> [--leve] [--fotos pasta]"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector, Matrix
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from forma import *
arg = sys.argv[sys.argv.index('--') + 1:]; SAIDA = arg[0]; LEVE = '--leve' in arg
bpy.ops.wm.read_factory_settings(use_empty=True)
COL = bpy.context.scene.collection
Y = lambda s: s - L / 2                       # bico em -Y (vira +Z no glTF)

# ------------------------------------------------------------------ materiais
def mat(nome, cor=(1, 1, 1), rug=.4, metal=0, emis=None, vc=False, img=None):
    m = bpy.data.materials.new(nome); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal
    if emis: b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = 1
    if vc: a = n.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Cor'; n.links.new(a.outputs['Color'], b.inputs['Base Color'])
    if img: t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); n.links.new(t.outputs['Color'], b.inputs['Base Color'])
    return m
PINTURA = mat('pintura', rug=.28, img=os.path.join(AQUI, 'pintura_hryz.webp')); PECAS = mat('pecas', rug=.55, vc=True); LUZ = mat('luz', rug=.4, vc=True, emis=(1, 1, 1))
CARB, PRETO, METAL, AMAR, AZUL = (.018, .022, .03), (.006, .007, .010), (.22, .25, .29), (1, .62, .01), (.01, .30, .85)

def objeto(nome, verts, faces, material, cor=None, liso=True):
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces]); me.validate(); me.update()
    o = bpy.data.objects.new(nome, me); COL.objects.link(o); me.materials.append(material)
    me.polygons.foreach_set('use_smooth', [liso] * len(me.polygons))
    if cor is not None: pinta(o, cor)
    return o
def pinta(o, cor):
    a = o.data.color_attributes.get('Cor') or o.data.color_attributes.new('Cor', 'BYTE_COLOR', 'CORNER')
    a.data.foreach_set('color', list((*cor, 1)) * len(a.data)); return o
def aplica(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o
def caixa(nome, s0, s1, x0, x1, z0, z1, cor, m=PECAS, chanfro=.008):
    v = [(x, Y(s), z) for x in (x0, x1) for s in (s0, s1) for z in (z0, z1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; o = objeto(nome, v, f, m, None, False)
    if chanfro and not LEVE: b = o.modifiers.new('b', 'BEVEL'); b.width = chanfro; b.segments = 1; aplica(o)
    return pinta(o, cor)
def chapa(nome, contorno, x, esp, cor, m=PECAS):
    """placa vertical: contorno em (s, z), de espessura esp em x"""
    n = len(contorno); v = [(x - esp / 2, Y(s), z) for s, z in contorno] + [(x + esp / 2, Y(s), z) for s, z in contorno]
    return objeto(nome, v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)], m, cor, False)
def lamina(nome, contorno, z, esp, cor):
    n = len(contorno); v = [(x, Y(s), z) for x, s in contorno] + [(x, Y(s), z + esp) for x, s in contorno]
    return objeto(nome, v, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)], PECAS, cor, False)

# ------------------------------------------------------------------ casca: topo por altura, laterais com cintura
NS, NX, NZ = (44, 20, 3) if LEVE else (112, 48, 6)
tt = np.linspace(0, 1, NS + 1); u = np.linspace(-1, 1, NX + 1); u = np.sign(u) * (1 - (1 - np.abs(u)) ** 1.12)
V, linhas = [], []
for t in tt:
    s0 = t * L; w = float(meia_largura(s0)); lin = []
    def ponto(x, z): V.append((x, Y(max(s0, 0) + float(recuo_bico(x)) * (1 - t) ** 3), z)); return len(V) - 1
    borda = float(altura(s0, .97 * w)); arred = .055; fundo = .115
    def lado(sg):
        r = []
        for k in range(NZ + 1):
            q = k / NZ; z = fundo + (borda - arred - fundo) * q
            cint = .10 * math.exp(-((s0 - 2.75) / .62) ** 2) * (1 - q) ** 1.5 + .012 * math.sin(math.pi * q)     # lateral cavada embaixo, na porta
            r.append((sg * (w - cint * (1 if q < 1 else 0)), z))
        return r
    esq = [ponto(x, z) for x, z in lado(-1)]
    meio = []
    for uu in u: x = uu * w * .985; h = float(altura(s0, x)); meio.append(ponto(x, h - arred * .55 * max(0, (abs(uu) - .90) / .10) ** 2))
    dir_ = [ponto(x, z) for x, z in lado(1)][::-1]
    linhas.append(esq + meio + dir_)
F = []; M_ = len(linhas[0])
for i in range(NS):
    for j in range(M_ - 1): F.append((linhas[i][j], linhas[i][j + 1], linhas[i + 1][j + 1], linhas[i + 1][j]))
    F.append((linhas[i][M_ - 1], linhas[i][0], linhas[i + 1][0], linhas[i + 1][M_ - 1]))
F += [tuple(linhas[0][::-1]), tuple(linhas[-1])]
casca = objeto('casca', V, F, PINTURA)
bpy.context.view_layer.objects.active = casca; casca.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
# caixas de roda e recorte da traseira (difusor) por booleana
casca.data.materials.append(PECAS)
def corta(o):
    b = casca.modifiers.new('c', 'BOOLEAN'); b.object = o; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.material_mode = 'TRANSFER'; aplica(casca); bpy.data.objects.remove(o)
for s, xc in ((S_DIANT, .655), (S_TRAS, .615)):
    for sg in (1, -1):
        bpy.ops.mesh.primitive_cylinder_add(radius=.382, depth=.70, vertices=20 if LEVE else 40, location=(sg * (xc + .35), Y(s), R_RODA + .012), rotation=(0, math.pi / 2, 0)); c = bpy.context.object; c.data.materials.append(PECAS); corta(c)
c = caixa('dif', 4.55, 5.3, -.80, .80, -.1, .40, CARB, chanfro=0); c.data.materials[0] = PECAS; corta(c)
if not LEVE:
    for sg in (1, -1): c = caixa('boca', -.1, .34, *sorted((sg * .20, sg * .60)), .150, .225, CARB, chanfro=0); corta(c)
# UV: topo, lado direito, lado esquerdo (atlas de pintar.py)
pinta(casca, PRETO); me = casca.data
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])          # as peças de corte trazem o UV delas
uv = me.uv_layers.new(name='UVMap'); T = 2048
for p in me.polygons:
    n = p.normal; ce = p.center; q = ce.y + L / 2; lateral = abs(n.x) > .72 and (abs(ce.x) > float(meia_largura(q)) * .88 or (abs(ce.x) < .60 and ce.z > .62))
    for li in p.loop_indices:
        x, y, z = me.vertices[me.loops[li].vertex_index].co; s = y + L / 2
        if lateral and n.x > 0: U, Vv = s / L, (820 + (1.2 - z) / 1.2 * 492) / T
        elif lateral: U, Vv = 1 - s / L, (1312 + (1.2 - z) / 1.2 * 492) / T
        else: U, Vv = s / L, (x + 1) / 2 * 820 / T
        uv.data[li].uv = (min(max(U, .001), .999), 1 - Vv)

partes = []
# ------------------------------------------------------------------ assoalho, splitter, difusor, saias
arco = [(x, .02 + float(recuo_bico(x)) - .10) for x in np.linspace(-.99, .99, 9 if LEVE else 17)]
partes.append(lamina('splitter', arco + [(.99, .62), (-.99, .62)], .058, .024, CARB))
partes.append(caixa('assoalho', .5, 4.7, -.60, .60, .062, .13, PRETO, chanfro=0))
partes.append(caixa('base', 1.42, 3.76, -.955, .955, .062, .118, CARB))
for sg in (1, -1):
    partes.append(caixa('filete', 1.44, 3.74, *sorted((sg * .957, sg * .966)), .085, .108, AMAR, chanfro=0))
    partes.append(chapa('aleta', [(-.02, .075), (.30, .075), (.34, .22), (.10, .19)], sg * .985, .014, CARB))
    if not LEVE:
        for k in range(2): a = lamina('canard', [(sg * .93, .42 + k * .12), (sg * 1.0, .46 + k * .12), (sg * 1.0, .64 + k * .10), (sg * .95, .66 + k * .10)][::sg], .30 + k * .10, .010, CARB); a.rotation_euler = (0, 0, 0); partes.append(a)
rampa = [(-.80, 4.35), (.80, 4.35), (.80, 5.02), (-.80, 5.02)]
v = [(x, Y(s), z) for x in (-.80, .80) for s, z in ((4.30, .075), (4.72, .16), (5.02, .33), (5.02, .345), (4.30, .09))]
partes.append(objeto('difusor', v, [(0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8)], PECAS, CARB, False))
for x in ((-.5, 0, .5) if LEVE else (-.78, -.52, -.26, 0, .26, .52, .78)): partes.append(chapa('quilha', [(4.45, .07), (5.06, .07), (5.06, .335), (4.72, .17)], x, .012, CARB))
partes.append(caixa('painel', 4.90, 4.965, -.78, .78, .40, .50, PRETO))
if not LEVE:
    for sg in (1, -1):
        bpy.ops.mesh.primitive_cylinder_add(radius=.052, depth=.10, vertices=16, location=(sg * .16, Y(4.98), .45), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(PECAS); partes.append(pinta(o, METAL))
# ------------------------------------------------------------------ asa, placas, pescoços de cisne, barbatana
def perfil_asa(s0, z0, corda, inc, esp, n):
    a = np.linspace(0, 1, n); t = esp * 5 * (.2969 * np.sqrt(a) - .126 * a - .3516 * a ** 2 + .2843 * a ** 3 - .1015 * a ** 4); cv = -.07 * 4 * a * (1 - a)
    pts = list(zip(a, cv + t)) + list(zip(a[::-1], (cv - t)[::-1]))[1:-1]; c, q = math.cos(inc), math.sin(inc)
    return [(s0 + corda * (px * c - pz * q), z0 + corda * (px * q + pz * c)) for px, pz in pts]
def asa(s0, z0, corda, inc, m):
    pf = perfil_asa(s0, z0, corda, inc, .10, 6 if LEVE else 12); n = len(pf); o = objeto('asa', [(x, Y(s), z) for x in (-.95, .95) for s, z in pf], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)], m, CARB)
    return o
a1 = asa(4.60, .985, .30, .10, PINTURA); a2 = asa(4.895, 1.035, .14, .42, PECAS); partes.append(a2)
for o in (a1,):
    lu = o.data.uv_layers.new(name='UVMap')
    for p in o.data.polygons:
        for li in p.loop_indices: x, y, z = o.data.vertices[o.data.loops[li].vertex_index].co; lu.data[li].uv = (.5 + (x + .95) / 1.9 * .5 if p.normal.z > 0 else .5 + (x + .95) / 1.9 * .5, 1 - (2040 - (y + L / 2 - 4.6) / .30 * 225) / T)
fins = []
for sg in (1, -1):
    c_ = [(4.50, .80), (4.62, 1.06), (5.03, 1.13), (5.05, .56), (4.86, .50), (4.72, .66)]; partes.append(chapa('placa', c_, sg * .957, .016, CARB))
    partes.append(chapa('pescoco', [(4.30, .60), (4.52, 1.04), (4.66, 1.075), (4.74, 1.035), (4.66, 1.0), (4.56, .98), (4.44, .55)], sg * .30, .018, CARB))
barb = [(2.72, 1.02), (3.02, 1.10), (4.10, 1.12), (4.62, 1.10), (4.62, .58), (3.6, .74)]; b = chapa('barbatana', barb, 0, .016, PRETO, PINTURA); lu = b.data.uv_layers.new(name='UVMap')
for p in b.data.polygons:
    for li in p.loop_indices:
        x, y, z = b.data.vertices[b.data.loops[li].vertex_index].co; q = (y + L / 2 - 2.72) / 1.9; q = q if p.normal.x > 0 else 1 - q; lu.data[li].uv = (.004 + q * .48, 1 - (1808 + (1.13 - z) / .55 * 236) / T)
# tomada de ar no teto, espelhos, antenas, limpador
partes.append(chapa('tomada0', [(2.30, 1.045), (2.30, 1.15), (2.75, 1.10), (2.75, 1.03)], .10, .012, CARB)); partes.append(chapa('tomada1', [(2.30, 1.045), (2.30, 1.15), (2.75, 1.10), (2.75, 1.03)], -.10, .012, CARB))
v = [(x, Y(s), z) for x in (-.106, .106) for s, z in ((2.28, 1.15), (2.75, 1.10), (2.75, 1.115), (2.28, 1.165))]; partes.append(objeto('tomadat', v, [(0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5), (0, 3, 2, 1), (4, 5, 6, 7)], PECAS, AZUL, False))
partes.append(caixa('tomadai', 2.36, 2.37, -.10, .10, 1.04, 1.145, PRETO, chanfro=0))
for sg in (1, -1):
    partes.append(caixa('espelho', 1.40, 1.50, *sorted((sg * .70, sg * .90)), .885, .975, AZUL, chanfro=.02)); partes.append(caixa('vidroesp', 1.501, 1.506, *sorted((sg * .715, sg * .885)), .897, .963, METAL, chanfro=0)); partes.append(chapa('haste', [(1.42, .74), (1.47, .90), (1.50, .90), (1.52, .74)], sg * .79, .014, CARB))
if not LEVE: partes.append(caixa('limpador', 1.60, 1.625, -.02, .34, .70, .712, PRETO, chanfro=0))
# ------------------------------------------------------------------ luzes: três barras empilhadas em cada para-lama e verticais atrás
luzes = []
def pele(x, z):
    """(s, z) da casca no para-lama dianteiro onde ela atinge a altura z"""
    q = next((q for q in np.linspace(0, .95, 381) if altura(q, x) >= z), .4); return q + float(recuo_bico(x)) * (1 - q / L) ** 3
def farol(sg):
    for k in range(3):
        z0 = .395 + k * .060; xs = np.linspace(.63 + k * .012, .90 - k * .012, 6); n = len(xs)
        v = [(sg * x, Y(pele(x, z0) - .016), z0 + .012) for x in xs] + [(sg * x, Y(pele(x, z0 + .034) - .016), z0 + .046) for x in xs]
        f = [(q, q + 1, q + 1 + n, q + n) for q in range(n - 1)]; luzes.append(objeto('farol', v, f if sg > 0 else [w[::-1] for w in f], LUZ, (.80, .93, 1)))
for sg in (1, -1):
    farol(sg)
    luzes.append(caixa('lanterna', 5.045, 5.062, *sorted((sg * .944, sg * .972)), .60, 1.08, (1, .01, .02), LUZ, 0)); luzes.append(caixa('lanternah', 4.955, 4.985, *sorted((sg * .52, sg * .88)), .60, .625, (1, .01, .02), LUZ, 0))
luzes.append(caixa('chuva', 5.03, 5.045, -.05, .05, .20, .30, (1, .02, .02), LUZ, 0))
# ------------------------------------------------------------------ rodas: pneu, faixa colorida, aro de dez raios, porca central
def roda(nome, larg):
    ps = []; N = 18 if LEVE else 36; R = R_RODA; w = larg / 2
    def giro(nome, perf, cor, n=N):
        v = [(px, r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False) for px, r in perf]; k = len(perf)
        return objeto(nome, v, [(i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j) for i in range(n) for j in range(k - 1)], PECAS, cor)
    ps.append(giro('pneu', [(-w * .9, .235), (-w, .27), (-w * .97, R - .03), (-w * .84, R - .005), (0, R), (w * .84, R - .005), (w * .97, R - .03), (w, .27), (w * .9, .235)], (.012, .012, .014)))
    ps.append(giro('faixa', [(w + .001, .283), (w + .001, .306)], AMAR)); ps.append(giro('aro', [(w * .9, .240), (w * .96, .232), (w * .85, .222), (w * .2, .215), (-w * .9, .235)], (.05, .055, .065))); ps.append(giro('disco', [(w * .1, .02), (w * .1, .17), (w * -.05, .17)], METAL))
    nr = 6 if LEVE else 10
    for k in range(nr):
        a = 2 * math.pi * k / nr; m = Matrix.Rotation(a, 4, 'X'); v = [m @ Vector(q) for q in ((w * .78, .016, .04), (w * .78, -.016, .04), (w * .90, -.010, .228), (w * .90, .010, .228), (w * .4, .020, .04), (w * .4, -.020, .04), (w * .55, -.013, .228), (w * .55, .013, .228))]
        ps.append(objeto('raio', v, [(0, 1, 2, 3), (1, 5, 6, 2), (0, 3, 7, 4)], PECAS, (.09, .10, .12), False))
    ps.append(giro('porca', [(w * .3, .055), (w * .92, .048), (w * .98, .03), (w * .98, 0)], AMAR if larg > .3 else AMAR, 12))
    return junta(ps, nome)
def junta(ps, nome, normais=True):
    bpy.ops.object.select_all(action='DESELECT')
    for o in ps: o.select_set(True)
    bpy.context.view_layer.objects.active = ps[0]
    if len(ps) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.name = nome; o.data.name = nome
    if not normais: return o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    return o
pec = junta(partes, 'pecas'); lz = junta(luzes, 'luzes', False)
corpo = junta([casca, a1, b], 'corpo')
for o in (corpo, pec):                                             # arestas vivas onde o ângulo passa de 38 graus
    o.data.set_sharp_from_angle(angle=math.radians(38 if o is corpo else 32))
rd, rt = roda('roda_d', .29), roda('roda_t', .34)
raiz = bpy.data.objects.new('prototipo_hryz', None); COL.objects.link(raiz)
for o in (corpo, pec, lz): o.parent = raiz
def poe(base, nome, s, x):
    o = bpy.data.objects.new(nome, base.data); COL.objects.link(o); o.location = (x, Y(s), R_RODA); o.parent = raiz
    if x < 0: o.rotation_euler = (0, 0, math.pi)
    return o
for nome, b_, s, x in (('rodaDE', rd, S_DIANT, X_RODA_D), ('rodaDD', rd, S_DIANT, -X_RODA_D), ('rodaTE', rt, S_TRAS, X_RODA_T), ('rodaTD', rt, S_TRAS, -X_RODA_T)): poe(b_, nome, s, x)
bpy.data.objects.remove(rd); bpy.data.objects.remove(rt)
dg = bpy.context.evaluated_depsgraph_get(); tri = 0
for o in COL.all_objects:
    if o.type == 'MESH': o.data.calc_loop_triangles(); n = len(o.data.loop_triangles); tri += n; print('  ', o.name, n)
print('TRIANGULOS', tri)
# a textura vai à parte (o jogo troca de equipe): o GLB sai sem imagem
nt = PINTURA.node_tree
if '--fotos' in arg:
    P = arg[arg.index('--fotos') + 1]; sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 960, 540
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .72, .95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
    bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(mat('chao', (.16, .2, .26), .5)); bpy.ops.object.light_add(type='SUN', rotation=(.7, .5, .3)); bpy.context.object.data.energy = 3.2; bpy.context.object.data.angle = .1
    LUZ.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .4
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(cam); sc.camera = cam; cam.data.lens = 50
    for nome, pos in (('frente', (4.2, -6.2, 1.7)), ('lado', (8.6, 0, 1.2)), ('tras', (-4.2, 6.0, 2.2)), ('topo', (.5, -3.5, 8.2))):
        cam.location = pos; cam.rotation_euler = (Vector((0, 0, .45)) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{P}/{nome}.png'; bpy.ops.render.render(write_still=True)
else:
    for l in list(nt.links):
        if l.from_node.type == 'TEX_IMAGE': nt.links.remove(l)
    bpy.ops.export_scene.gltf(filepath=SAIDA, export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=True)
