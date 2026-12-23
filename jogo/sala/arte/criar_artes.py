"""Ilustrações da sala do Hryz City (mapas, personagens, veículos e locais) em Blender/Cycles, com os modelos do próprio jogo.
uso: blender -b -P criar_artes.py -- <pasta dos glb de extrair.js> <pasta de saída> <arte> [arte...] [--rapido]
Eixos: os GLB do jogo entram com Y para cima -> no Blender X = x, Y = -z, Z = y. A função P(x, y, z) converte do jogo."""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix, Euler
A = sys.argv[sys.argv.index('--') + 1:]; RAP = '--rapido' in A; A = [a for a in A if not a.startswith('--')]; GLB, SAI, ARTES = A[0], A[1], A[2:]
BIB = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../videos/biblioteca3d')); os.makedirs(SAI, exist_ok=True); random.seed(4)
P = lambda x, y, z: Vector((x, -z, y))
hexa = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)

def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = 24 if RAP else 26; c.use_adaptive_sampling = True; c.adaptive_threshold = .06 if RAP else .05; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6; s.render.use_persistent_data = False
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; return s
def ceu(alt=20, az=0, forca=.12, poeira=1.0, ozonio=1.0, disco=True):
    n = bpy.context.scene.world.node_tree; t = n.nodes.new('ShaderNodeTexSky'); t.sky_type = 'NISHITA'; t.sun_elevation = math.radians(alt); t.sun_rotation = math.radians(az); t.dust_density = poeira; t.ozone_density = ozonio; t.sun_disc = disco; t.sun_size = math.radians(1.2); n.nodes['Background'].inputs[1].default_value = forca; n.links.new(t.outputs[0], n.nodes['Background'].inputs[0])
def grad(cores, forca=1.0, visivel=True):
    """mundo em degradê vertical: lista (posição 0..1 do chão ao zênite, cor)"""
    n = bpy.context.scene.world.node_tree; tc = n.nodes.new('ShaderNodeTexCoord'); sp = n.nodes.new('ShaderNodeSeparateXYZ'); mr = n.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; r = n.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(cores): e.new(.5)
    for k, (p, c) in enumerate(cores): e[k].position = p; e[k].color = hexa(c)
    n.links.new(tc.outputs['Generated'], sp.inputs[0]); n.links.new(sp.outputs[2], mr.inputs[0]); n.links.new(mr.outputs[0], r.inputs[0]); n.links.new(r.outputs[0], n.nodes['Background'].inputs[0]); n.nodes['Background'].inputs[1].default_value = forca
def nuvens(qtd=.5, cor='#ffffff', escala=2.2, forca=1.0):
    """nuvens macias no degradê do céu"""
    n = bpy.context.scene.world.node_tree; b = n.nodes['Background']; src = b.inputs[0].links[0].from_socket; tc = n.nodes.new('ShaderNodeTexCoord'); mp = n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 3.4); t = n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = escala; t.inputs['Detail'].default_value = 9; t.inputs['Roughness'].default_value = .56; t.inputs['Distortion'].default_value = .35
    n.links.new(tc.outputs['Generated'], mp.inputs[0]); n.links.new(mp.outputs[0], t.inputs['Vector']); r = n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .72 - qtd * .3; r.color_ramp.elements[1].position = .92 - qtd * .3; n.links.new(t.outputs[0], r.inputs[0]); sp = n.nodes.new('ShaderNodeSeparateXYZ'); n.links.new(tc.outputs['Generated'], sp.inputs[0]); mr = n.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .01; mr.inputs[2].default_value = .16; n.links.new(sp.outputs[2], mr.inputs[0])
    mu = n.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; n.links.new(r.outputs[0], mu.inputs[0]); n.links.new(mr.outputs[0], mu.inputs[1]); mx = n.nodes.new('ShaderNodeMixRGB'); mx.inputs[2].default_value = tuple(v * forca for v in hexa(cor)[:3]) + (1,); n.links.new(mu.outputs[0], mx.inputs[0]); n.links.new(src, mx.inputs[1]); n.links.new(mx.outputs[0], b.inputs[0])
def rocha_viva(cores=('#7a2f1c', '#c8653a', '#e8a468', '#a5482a')):
    """troca as montanhas facetadas do jogo por rocha em camadas, com relevo de verdade"""
    m = bpy.data.materials.new('rocha'); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .93; g = n.nodes.new('ShaderNodeNewGeometry'); sp = n.nodes.new('ShaderNodeSeparateXYZ'); t = n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = .05; t.inputs['Detail'].default_value = 12; n.links.new(g.outputs['Position'], t.inputs['Vector']); n.links.new(g.outputs['Position'], sp.inputs[0])
    a = n.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = 26; n.links.new(t.outputs[0], a.inputs[0]); n.links.new(sp.outputs[2], a.inputs[2]); w = n.nodes.new('ShaderNodeMath'); w.operation = 'PINGPONG'; w.inputs[1].default_value = 9; n.links.new(a.outputs[0], w.inputs[0]); dv = n.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = 9; n.links.new(w.outputs[0], dv.inputs[0]); r = n.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(cores): e.new(.5)
    for k, c in enumerate(cores): e[k].position = k / (len(cores) - 1); e[k].color = hexa(c)
    n.links.new(dv.outputs[0], r.inputs[0]); n.links.new(r.outputs[0], b.inputs['Base Color']); t2 = n.nodes.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value = .35; t2.inputs['Detail'].default_value = 14; mp = n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.6); n.links.new(g.outputs['Position'], mp.inputs[0]); n.links.new(mp.outputs[0], t2.inputs['Vector']); bp = n.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = 2.2; n.links.new(t2.outputs[0], bp.inputs['Height']); n.links.new(bp.outputs[0], b.inputs['Normal'])
    tx = bpy.data.textures.new('rel', 'CLOUDS'); tx.noise_scale = .32; tx.noise_depth = 5; vistos = {}
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or not 400 < len(o.data.vertices) < 1400 or o.dimensions.z < 24 or o.dimensions.x < 24: continue
        if o.data.name not in vistos: vistos[o.data.name] = 1; o.data.materials.clear(); o.data.materials.append(m)
        if len(o.data.vertices) > 500 or True:
            w = o.modifiers.new('sol', 'WELD'); w.merge_threshold = .001; v = o.modifiers.new('sub', 'SUBSURF'); v.subdivision_type = 'SIMPLE'; v.levels = v.render_levels = 3; d = o.modifiers.new('d', 'DISPLACE'); d.texture = tx; d.texture_coords = 'LOCAL'; d.strength = .22; d.mid_level = .5
def sol(alt, az, forca, cor='#fff0d8', tam=1.0):
    l = bpy.data.lights.new('sol', 'SUN'); l.energy = forca; l.angle = math.radians(tam); l.color = hexa(cor)[:3]; o = bpy.data.objects.new('sol', l); bpy.context.collection.objects.link(o); o.rotation_euler = Euler((math.radians(90 - alt), 0, math.radians(az)), 'XYZ'); return o
def area(pos, alvo, forca, tam, cor='#ffffff', tamy=None):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = forca; l.size = tam; l.color = hexa(cor)[:3]
    if tamy: l.shape = 'RECTANGLE'; l.size_y = tamy
    o = bpy.data.objects.new('a', l); bpy.context.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); return o
def camera(pos, alvo, lente=35, res=(1600, 900), foco=None, f=2.8, rola=0, desloca=None):
    if res == (640, 480): res = (1280, 720); lente /= 1.333; desloca = desloca or (-.15, -.065)   # assunto à direita e acima: o texto da sala fica à esquerda e os cartões embaixo
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); c.lens = lente; c.clip_end = 20000; c.clip_start = .02; c.shift_x, c.shift_y = desloca or (0, 0); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); o.location = pos; q = (Vector(alvo) - Vector(pos)).to_track_quat('-Z', 'Y'); o.rotation_euler = (q.to_matrix() @ Matrix.Rotation(math.radians(rola), 3, 'Z')).to_euler()
    if foco is not None: c.dof.use_dof = True; c.dof.focus_distance = (Vector(foco) - Vector(pos)).length; c.dof.aperture_fstop = f
    s.camera = o; k = .5 if RAP else 1; s.render.resolution_x = int(res[0] * k); s.render.resolution_y = int(res[1] * k); return o
def traz(arq, pos=(0, 0, 0), giro=0, esc=1.0, pasta=None):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(pasta or GLB, arq)); novos = [o for o in bpy.data.objects if o not in antes]; pai = bpy.data.objects.new('pai_' + arq, None); bpy.context.collection.objects.link(pai)
    for o in novos:
        if o.parent is None: o.parent = pai
    pai.location = pos; pai.rotation_euler = (0, 0, giro); pai.scale = (esc,) * 3; bpy.context.view_layer.update(); return pai, novos
def luzes(forca=6):
    """materiais 'luz_' viram emissão de verdade; metais e tintas ganham verniz"""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b and m.name.startswith('luz_'): b.inputs['Emission Strength'].default_value = forca
def nevoa(d=.002, cor='#ffffff', tam=2000, alt=200, aniso=.6):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, alt / 2 - 5)); o = bpy.context.object; o.scale = (tam, tam, alt); m = bpy.data.materials.new('nev'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); v = n.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value = d; v.inputs['Color'].default_value = hexa(cor); v.inputs['Anisotropy'].default_value = aniso; n.links.new(v.outputs[0], n.nodes.new('ShaderNodeOutputMaterial').inputs['Volume']); o.data.materials.append(m); return o
def material(nome, cor, rug=.6, metal=0, emis=0, ruido=None, escala=4, relevo=0):
    m = bpy.data.materials.new(nome); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = hexa(cor); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal
    if emis: b.inputs['Emission Color'].default_value = hexa(cor); b.inputs['Emission Strength'].default_value = emis
    if ruido or relevo:
        t = n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = escala; t.inputs['Detail'].default_value = 10; tc = n.nodes.new('ShaderNodeTexCoord'); n.links.new(tc.outputs['Object'], t.inputs['Vector'])
        if ruido: r = n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68; r.color_ramp.elements[0].color = hexa(cor); r.color_ramp.elements[1].color = hexa(ruido); n.links.new(t.outputs[0], r.inputs[0]); n.links.new(r.outputs[0], b.inputs['Base Color'])
        if relevo: bp = n.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = relevo; n.links.new(t.outputs[0], bp.inputs['Height']); n.links.new(bp.outputs[0], b.inputs['Normal'])
    return m
def faixa_fogo(pos, dirv, comp=2.2, raio=.16, cor='#7fdcff', forca=30):
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=raio, radius2=0, depth=comp); o = bpy.context.object; d = Vector(dirv).normalized(); o.location = Vector(pos) + d * comp / 2; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(material('fogo', cor, emis=forca)); return o
def fim(nome): s = bpy.context.scene; s.render.image_settings.file_format = 'PNG'; s.render.filepath = os.path.join(SAI, nome + '.png'); bpy.ops.render.render(write_still=True); print('ARTE', nome, flush=True)


# ============================================================================================ mapas (fundo 1600x900)
def pista():
    limpa(); grad([(0, '#c98350'), (.5, '#ffd9a0'), (.54, '#ffc27a'), (.62, '#7cc0ee'), (.8, '#2a83dc'), (1, '#0f55b0')], 1.0); nuvens(.55, '#fff2dc', 2.0, 1.15); sol(24, 38, 5.2, '#ffe0b0'); traz('pista_canion.glb'); rocha_viva()
    for o in bpy.data.objects:   # as nuvens de bolota do jogo saem; o céu já tem as dele
        if o.type == 'MESH' and o.location.z > 150 and o.dimensions.z < 60: o.hide_render = True
    for a, x, z, g in (('hryz', 18.6, 221, .10), ('rubi', 24.3, 208, -.04), ('laranja', 17.3, 199, .05), ('verde', 23, 189, 0)): traz(f'carro_{a}.glb', P(x, PISO, z), g)
    verniz(); luzes(5); faisca_turbo(18.6, 221, .10); area(P(10, 14, 234), P(18.6, 10.5, 221), 2600, 6, '#fff1da')
    camera(P(14.9, 10.85, 228.4), P(19.6, 13.7, 205), 25, foco=P(18.6, 10.8, 222), f=4); fim('mapa_pista')
def verniz():
    for m in bpy.data.materials:
        if m.use_nodes and any(k in m.name.lower() for k in ('pintura', 'lataria', 'paint', 'meshstandardmaterial')):
            b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if b: b.inputs['Coat Weight'].default_value = .8; b.inputs['Coat Roughness'].default_value = .06; b.inputs['Metallic'].default_value = min(.35, b.inputs['Metallic'].default_value); b.inputs['Emission Strength'].default_value = min(.12, b.inputs['Emission Strength'].default_value)
PISO = 10.02
def faisca_turbo(x, z, g):
    for l in (-.16, .16): faixa_fogo(P(x + math.cos(g) * l - math.sin(g) * 2.5, PISO + .45, z - math.cos(g) * 2.5), P(-math.sin(g), 0, -math.cos(g)), 2.4, .13)
def lua():
    s = limpa(); grad([(0, '#000000'), (1, '#02040a')], 1); estrelas(); sol(24, 58, 5.2, '#fff6ea', .5); traz('lua_terreno.glb', pasta=BIB + '/cenarios/lua'); chao = altura(P(0, 0, 0)); traz('pers_astronauta.glb', P(0, chao, 0), .55)
    esfera(P(150, 118, -420), 74, BIB + '/cenarios/lua/terra.jpg', giro=(.35, .2, 2.3), brilho='#6fb4ff'); traz('foguete_hryz.glb', P(17, altura(P(17, 0, -30)), -30), .4, pasta=BIB + '/veiculos/foguete')
    chao_rico(['Lua', 'lua'], 1.1, .7, .5); luzes(4); area(P(-5, 4, 6), P(0, chao + 1.2, 0), 260, 4, '#7fb8ff'); area(P(3, 3, -4), P(0, chao + 1.3, 0), 330, 2, '#bfe0ff'); rochas(BIB + '/cenarios/lua/lua_rochas.glb', 60, 40)
    camera(P(-1.9, chao + 1.05, 4.6), P(1.75, chao + 2.0, -3), 30, foco=P(0, chao + 1.3, .3), f=4, desloca=(-.17, 0)); fim('mapa_lua')
def marte():
    limpa(); grad([(0, '#c98a5c'), (.5, '#f2c08a'), (.56, '#e7a877'), (.75, '#b9785a'), (1, '#6d4a48')], .85); sol(20, -60, 4.6, '#ffdcb4'); traz('marte_terreno.glb', pasta=BIB + '/cenarios/marte_superficie'); c = altura(P(0, 0, 0)); traz('pers_guerreiro_marte.glb', P(0, c, 0), .45)
    chao_rico(['Marte', 'marte'], 1.0, .7, .4); traz('marte_estruturas.glb', P(-13, altura(P(-13, 0, -32)), -32), .2, pasta=BIB + '/cenarios/marte_superficie'); luzes(5); area(P(-4, 3.5, 5), P(0, c + 1.2, 0), 300, 4, '#9fd4ff'); rochas(BIB + '/cenarios/marte_superficie/marte_rochas.glb', 70, 45); nevoa(.0012, '#ffc79a', 1500, 140)
    camera(P(-1.5, c + .95, 4.4), P(1.6, c + 1.9, -3), 27, foco=P(0, c + 1.3, .3), f=4, desloca=(-.17, 0)); fim('mapa_marte')
def selva():
    floresta(); c = altura(P(4.0, 0, 17.6)); pai, n = traz('trex.glb', P(4.0, c - .05, 17.6), TREX, pasta=BIB + '/animais/trex'); arm = next(o for o in n if o.type == 'ARMATURE'); gira_osso(arm, 'mandibula', (0, 1, 0), BOCA); gira_osso(arm, 'cabeca', (0, 1, 0), -.12)
    y = altura(P(2.5, 0, 26.2)); traz('pers_kael.glb', P(2.5, y, 26.2), 2.75); luzes(4); area(P(-4, y + 5, 30), P(1.5, y + 2, 20), 1800, 5, '#e6f2ff'); area(P(8, y + 6, 26), P(4, y + 3.4, 20), 1500, 4, '#ffe6b8'); area(P(5.4, y + 3, 28), P(2.5, y + 1.2, 26.2), 420, 2, '#ffd08a')
    nevoa(.0045, '#fff0cf', 190, 40, .7); k = altura(P(.4, 0, 30.4)); camera(P(.4, k + 1.15, 30.4), P(1.5, y + 2.3, 17), 25, foco=P(1, y + 2.4, 21), f=8); fim('mapa_selva')
TREX, BOCA = -1.95, .5
# ============================================================================================ peças das cenas
def chao_rico(nomes, escala=1.2, forca=.5, var=.25):
    """grão, pedrinhas e variação de cor no terreno, para o primeiro plano não ficar liso"""
    for m in bpy.data.materials:
        if not any(k in m.name for k in nomes) or not m.use_nodes: continue
        n = m.node_tree; b = next((x for x in n.nodes if x.type == 'BSDF_PRINCIPLED'), None)
        if not b: continue
        tc = n.nodes.new('ShaderNodeTexCoord'); som = None
        for e, k in ((escala, 1.0), (escala * 7, .35)):
            t = n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = e; t.inputs['Detail'].default_value = 12; t.inputs['Roughness'].default_value = .62; n.links.new(tc.outputs['Object'], t.inputs['Vector']); mu = n.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = k; n.links.new(t.outputs[0], mu.inputs[0])
            if som: ad = n.nodes.new('ShaderNodeMath'); n.links.new(som.outputs[0], ad.inputs[0]); n.links.new(mu.outputs[0], ad.inputs[1]); som = ad
            else: som = mu
        bp = n.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = forca; bp.inputs['Distance'].default_value = .12; n.links.new(som.outputs[0], bp.inputs['Height']); n.links.new(bp.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = .95
        lk = b.inputs['Base Color'].links
        if lk: src = lk[0].from_socket; mx = n.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'OVERLAY'; mx.inputs[0].default_value = var; n.links.new(src, mx.inputs[1]); n.links.new(som.outputs[0], mx.inputs[2]); n.links.new(mx.outputs[0], b.inputs['Base Color'])
def altura(p):
    """altura do terreno (ignora plantas, prédios e névoa quando a cena tem uma malha de terreno)"""
    d = bpy.context.evaluated_depsgraph_get(); T = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.split('.')[0] in ('Terreno', 'LuaTerreno', 'MarteTerreno')]
    for o in T:
        inv = o.matrix_world.inverted(); a = inv @ Vector((p.x, p.y, 900)); b = inv @ Vector((p.x, p.y, -900)); ok, loc, *_ = o.ray_cast(a, (b - a).normalized())
        if ok: return (o.matrix_world @ loc).z
    ok, loc, *_ = bpy.context.scene.ray_cast(d, Vector((p.x, p.y, 900)), Vector((0, 0, -1))); return loc.z if ok else 0
def gira_osso(arm, nome, eixo, ang):
    b = arm.pose.bones[nome]; h = b.head.copy(); b.matrix = Matrix.Translation(h) @ Matrix.Rotation(ang, 4, Vector(eixo)) @ Matrix.Translation(-h) @ b.matrix; bpy.context.view_layer.update()
def osso(arm, nome, rot):
    b = arm.pose.bones[nome]; b.rotation_mode = 'XYZ'; b.rotation_euler = rot; bpy.context.view_layer.update()
def estrelas():
    n = bpy.context.scene.world.node_tree; v = n.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 190; tc = n.nodes.new('ShaderNodeTexCoord'); n.links.new(tc.outputs['Generated'], v.inputs['Vector']); r = n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (1, 1, 1, 1); r.color_ramp.elements[1].color = (0, 0, 0, 1); r.color_ramp.elements[1].position = .075; n.links.new(v.outputs['Distance'], r.inputs[0]); b = n.nodes['Background']
    for l in list(b.inputs[0].links): n.links.remove(l)
    n.links.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1.6
def esfera(pos, raio, img, giro=(0, 0, 0), brilho=None, emis=.25):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=raio, location=pos, rotation=giro); o = bpy.context.object; bpy.ops.object.shade_smooth(); m = bpy.data.materials.new('planeta'); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); n.links.new(t.outputs[0], b.inputs['Base Color']); n.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emis; b.inputs['Roughness'].default_value = .6; o.data.materials.append(m)
    if brilho:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=raio * 1.045, location=pos); h = bpy.context.object; bpy.ops.object.shade_smooth(); m = bpy.data.materials.new('atm'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); lw = n.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; e = n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = hexa(brilho); e.inputs[1].default_value = 1.5; tr = n.nodes.new('ShaderNodeBsdfTransparent'); mx = n.nodes.new('ShaderNodeMixShader'); r = n.nodes.new('ShaderNodeValToRGB'); el = r.color_ramp.elements; el[0].position = 0; el[0].color = (.75,) * 3 + (1,); el[1].position = .55; el[1].color = (0, 0, 0, 1)
        inv = n.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; n.links.new(lw.outputs['Facing'], r.inputs[0]); el[0].color = (0, 0, 0, 1); el[1].color = (.6,) * 3 + (1,); el.new(.85).color = (0, 0, 0, 1); n.links.new(r.outputs[0], mx.inputs[0]); n.links.new(tr.outputs[0], mx.inputs[1]); n.links.new(e.outputs[0], mx.inputs[2]); n.links.new(mx.outputs[0], n.nodes.new('ShaderNodeOutputMaterial').inputs[0]); h.data.materials.append(m)
def rochas(arq, n, raio, livre=3.5):
    chao = bpy.context.evaluated_depsgraph_get(); _, ob = traz(os.path.basename(arq), P(0, -500, 0), pasta=os.path.dirname(arq)); base = [o for o in ob if o.type == 'MESH']; pts = []
    while len(pts) < n:
        x, z = random.uniform(-raio, raio), random.uniform(-raio, raio * .3)
        if math.hypot(x, z) > livre and not (abs(x + 1) < 1.6 and z > 0): pts.append((x, z, altura(P(x, 0, z))))
    for x, z, y in pts:
        o = random.choice(base); q = bpy.data.objects.new('r', o.data); bpy.context.collection.objects.link(q); q.location = P(x, y, z); q.rotation_euler = o.matrix_world.to_euler(); q.rotation_euler.rotate_axis('Z', random.random() * 6); k = random.uniform(.12, .5) * (1.8 if random.random() < .15 else 1); q.scale = (k,) * 3
def floresta():
    import json
    limpa(); d = BIB + '/cenarios/floresta'; J = json.load(open(d + '/floresta_instancias.json')); traz('floresta_cena.glb', pasta=d); _, pl = traz('floresta_plantas.glb', P(0, -900, 0), pasta=d); grupos = {}
    for o in pl:
        if o.type == 'MESH':
            r = o
            while r.parent and not r.parent.name.startswith('pai_'): r = r.parent
            grupos.setdefault(r.name.split('.')[0], []).append(o)
    falta = set(); n = 0; pai0 = {o.name: o.matrix_world.copy() for o in pl}; desl = Matrix.Translation(-P(0, -900, 0))
    for nome, L in J['instancias'].items():
        if nome not in grupos: falta.add(nome); continue
        for x, y, z, r, e in L:
            if math.hypot(x - 1, z - 18) > 75 or (nome.lower().startswith(('capim', 'grama')) and math.hypot(x - .4, z - 30.4) < 2.6): continue
            if any(math.hypot(x - a, z - b) < k and (e > .2) for a, b, k in LIVRES) and not nome.lower().startswith(('capim', 'grama', 'flor', 'folha', 'trevo')): continue
            for o in grupos[nome]:
                q = bpy.data.objects.new(nome, o.data); bpy.context.collection.objects.link(q); q.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Scale(e, 4) @ desl @ pai0[o.name]; n += 1
    print('floresta', n, 'falta', falta); sx, sy, sz = J['sol']; ceu(32, 0, .16, 1.5, disco=False); l = sol(0, 0, 7, '#ffe2ae', 1.5); l.rotation_euler = (-P(sx, sy, sz)).to_track_quat('-Z', 'Y').to_euler()
LIVRES = [(5, 13, 7), (3.6, 19, 6), (0, 25, 4), (.4, 30, 3.4)]

# ============================================================================================ cidade (exportada inteira do jogo)
def cidade(alt=22, az=0, forca=.12, sol_f=4.2, cor='#ffe0b0', refaz=False):
    b = os.path.join(GLB, 'cidade.blend'); limpa()
    if not os.path.exists(b):
        traz('cidade.glb'); foto_fachadas(); bpy.ops.wm.save_as_mainfile(filepath=b, compress=False)
    else: bpy.ops.wm.open_mainfile(filepath=b)
    c = bpy.context.scene.cycles; c.samples = 24 if RAP else 26; c.adaptive_threshold = .06 if RAP else .05
    for m in list(bpy.context.scene.world.node_tree.nodes):
        if m.type not in ('BACKGROUND', 'OUTPUT_WORLD'): bpy.context.scene.world.node_tree.nodes.remove(m)
    ceu_cidade(); luzes(2.5)
def foto_fachadas():
    """prédios da cidade nova: a foto das fachadas (<pasta>/fachadas.png, feita por videos/biblioteca3d/cidade_nova/fachadas.py) vezes a cor de cada prédio"""
    im = bpy.data.images.load(os.path.join(GLB, 'fachadas.png')); im.pack()
    for m in bpy.data.materials:
        if not m.name.startswith('fachada') or not m.use_nodes: continue
        n = m.node_tree; b = next(x for x in n.nodes if x.type == 'BSDF_PRINCIPLED'); t = n.nodes.new('ShaderNodeTexImage'); t.image = im; c = n.nodes.new('ShaderNodeVertexColor'); x = n.nodes.new('ShaderNodeMixRGB'); x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
        o = next(o for o in bpy.data.objects if o.type == 'MESH' and any(k.material == m for k in o.material_slots)); c.layer_name = o.data.color_attributes[0].name if o.data.color_attributes else ''; print('FACHADA', m.name, c.layer_name, [u.name for u in o.data.uv_layers])
        n.links.new(t.outputs[0], x.inputs[1]); n.links.new(c.outputs[0], x.inputs[2]); n.links.new(x.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6
def ceu_cidade(hora='tarde'):
    for m in bpy.data.materials:   # cores mais cheias nos gramados e na pintura dos prédios
        b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None) if m.use_nodes else None
        if b and not b.inputs['Base Color'].links:
            import colorsys; r, g, a, _ = b.inputs['Base Color'].default_value; h, sa, v = colorsys.rgb_to_hsv(r, g, a); b.inputs['Base Color'].default_value = colorsys.hsv_to_rgb(h, min(1, sa * 1.18), v * .82) + (1,)
        if b and any(k in m.name.lower() for k in ('vidro', 'janela', 'glass')): b.inputs['Roughness'].default_value = .06; b.inputs['Metallic'].default_value = .5
    if hora == 'tarde': grad([(0, '#8a7a66'), (.5, '#ffcf96'), (.53, '#ffb878'), (.6, '#8fc4ee'), (.78, '#2f86dc'), (1, '#0d4fa8')], .72); nuvens(.75, '#fff0dc', 1.9, 1.1)
    else: grad([(0, '#6f7a6a'), (.5, '#e2f2ff'), (.56, '#a8d6f8'), (.72, '#3f95e6'), (1, '#0f58b8')], .7); nuvens(.7, '#ffffff', 1.9, 1.1)
def so_perto(x, z, raio):
    """esconde o que está longe do quadro (o render fica bem mais leve)"""
    for o in bpy.data.objects:
        if o.type == 'MESH' and max(o.dimensions) < 120 and math.hypot(o.matrix_world.translation.x - x, -o.matrix_world.translation.y - z) > raio: o.hide_render = True
def descola_pisos(x, z, raio):
    """dois asfaltos no mesmo nível (rotatória sobre a rua) saem pretos no Cycles: cada face sobe uma fração de milímetro diferente"""
    import bmesh
    for o in bpy.data.objects:
        if o.type != 'MESH' or not o.name.startswith('Chunk'): continue
        M = o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        F = [f for f in bm.faces if abs(f.normal.z) > .9 and abs((M @ f.calc_center_median()).z) < .02 and math.hypot((M @ f.calc_center_median()).x - x, (M @ f.calc_center_median()).y + z) < raio]
        if F:
            bmesh.ops.split_edges(bm, edges=list({e for f in F for e in f.edges}))
            for k, f in enumerate(F):
                for v in f.verts: v.co.z += .0003 * (k % 12)
            bm.to_mesh(o.data)
        bm.free()
def prepara_cidade(): cidade(); print('ARTE cidade.blend', len(bpy.data.objects))

def explora():
    """folha rápida com os ângulos possíveis da cidade"""
    cidade(); sc = bpy.context.scene; sc.cycles.samples = 10; sol(26, 40, 4.6, '#ffd9a2')
    for nome, (p, a, l) in LOCAIS.items():
        if EX and nome not in EX: continue
        camera(P(*p), P(*a), l, (960, 540)); fim('ex_' + nome)
EX = os.environ.get('EX', '').split(',') if os.environ.get('EX') else None
LOCAIS = {   # câmera, alvo, lente
    'praca': ((239, 15, 177), (213, 1.5, 133), 24), 'vista': ((69.5, 1.9, 245), (72.8, 8, 212), 22), 'delegacia': ((158, 2.4, 170), (141, 6, 150), 24), 'escola': ((172.6, 2.3, 163), (165.2, 4.7, 184), 22), 'hospital': ((154, 2.4, 93.5), (140, 8.6, 122), 22), 'rotatoria': ((262, 9, 262), (249, 5, 215), 22),
    'rodovia': ((20, 1.6, 262), (15, 4, 190), 26), 'aeroporto': ((92, 3, 590), (130, 6, 545), 24), 'estadio': ((392, 62, 140), (424, -6, 50), 22), 'condominio': ((245, 2.4, 312.6), (280, 4.6, 302), 24), 'parque': ((330, 3.2, 170), (344, 3, 140), 24), 'canteiro': ((192, 3, 13), (186, 11, -14), 22), 'foguete': ((566, 2.5, 548), (590, 17, 520), 22),
    'canteiro_b': ((140, 6, 16), (190, 14, -20), 24), 'canteiro_c': ((214, 5, 24), (180, 16, -22), 24), 'canteiro_d': ((186, 40, 60), (184, 5, -10), 24), 'foguete_b': ((500, 30, 590), (572, 10, 510), 24), 'foguete_c': ((620, 8, 560), (572, 20, 512), 24),
    'cidade_a': ((206, 44, 214), (240, 16, 130), 26), 'cidade_b': ((236, 1.9, 196), (258, 16, 150), 22), 'cidade_d': ((196, 2.0, 170), (262, 17, 150), 24), 'estadio_b': ((396, 7, 84), (420, 4, 52), 22),
}

# ---------------------------------------------------------------- mapas feitos na cidade
def some(par):
    pai, n = par
    for o in n + [pai]: bpy.data.objects.remove(o, do_unlink=True)
def verniz_em(par, forca=.7):
    for o in par[1]:
        if o.type != 'MESH': continue
        for sl in o.material_slots:
            m = sl.material; b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None) if m and m.use_nodes else None
            if not b or m.name.startswith('luz_'): continue
            r = b.inputs['Roughness'].default_value
            if r < .62: b.inputs['Coat Weight'].default_value = forca; b.inputs['Coat Roughness'].default_value = .05; b.inputs['Metallic'].default_value = min(.6, b.inputs['Metallic'].default_value)
    luzes(3); return par
def grua(x, z, alt=40, lanca=30, giro=.5, cor='#f5a80b'):
    """guindaste de torre em treliça"""
    m = material('grua', cor, .45, .2); import bmesh; bm = bmesh.new()
    def barra(a, b, r=.07):
        a, b = Vector(a), Vector(b); d = b - a; q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); bmesh.ops.create_cone(bm, segments=6, radius1=r, radius2=r, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ q)
    def trelica(o, u, v, w, n, passo, L):   # o origem, u ao longo, v e w lados
        o, u, v, w = map(Vector, (o, u, v, w)); C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; pt = lambda k, c: o + u * k * passo + v * c[0] * L + w * c[1] * L
        for c in C: barra(pt(0, c), pt(n, c), .10)
        for k in range(n):
            for i in range(4): barra(pt(k, C[i]), pt(k + 1, C[(i + 1) % 4]), .045); barra(pt(k + 1, C[i]), pt(k + 1, C[(i + 1) % 4]), .045)
    trelica((0, 0, 0), (0, 0, 1), (1, 0, 0), (0, 1, 0), int(alt / 1.8), 1.8, .8); trelica((-10, 0, alt), (1, 0, 0), (0, 1, 0), (0, 0, 1), int((lanca + 10) / 1.6), 1.6, .6); barra((0, 0, alt), (0, 0, alt + 7), .25); barra((0, 0, alt + 7), (lanca * .8, 0, alt + .6), .05); barra((0, 0, alt + 7), (-9, 0, alt + .6), .05); barra((lanca * .62, 0, alt - .6), (lanca * .62, 0, alt - 13), .05)
    me = bpy.data.meshes.new('grua'); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new('grua', me); bpy.context.collection.objects.link(o); o.location = P(x, 0, z); o.rotation_euler = (0, 0, giro)
    for loc, dim, c in (((-8.6, 0, alt - 1), (2.4, 1.6, 2.6), '#7d858c'), ((1.4, -1.6, alt - 1.6), (1.6, 1.4, 2.0), '#e9f4fb')):
        bpy.ops.mesh.primitive_cube_add(size=1); q = bpy.context.object; q.scale = dim; q.parent = o; q.location = loc; q.data.materials.append(material('bloco', c, .5))
def obra():
    for i in (0, 1): pass
    traz('obra.glb'); grua(172, -20, 40, 30, -.35)
def rastro(x, z, n=26, cor='#4fc3ff', comp=16):
    """riscos de luz da supervelocidade"""
    m = material('risco', '#1c8dff', emis=5); m2 = material('risco2', '#7fe0ff', emis=8)
    for k in range(n):
        a = random.uniform(-.2, 3.34); r = random.uniform(.35, 1.5); L = random.uniform(.35, 1) * comp; bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=random.uniform(.002, .008), depth=L, location=P(x + math.cos(a) * r, max(.12, .9 + math.sin(a) * r * .8 - .4), z - L / 2 - random.uniform(.2, 2)), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(m if k % 3 else m2)
def mapa_cidade():
    cidade(); sol(24, -62, 5, '#ffd6a0'); so_perto(250, 160, 330)
    y = altura(P(200.7, 0, 166.75)); traz('pers_jovem_a.glb', P(200.7, y, 166.75), -math.pi / 2 + .25); verniz_em(traz('veic_taxi.glb', P(207.2, y, 169.9), -math.pi / 2)); verniz_em(traz('veic_hatch.glb', P(217, y, 166.3), math.pi / 2)); verniz_em(traz('veic_p71.glb', P(224, y, 169.9), -math.pi / 2)); verniz_em(traz('veic_onibus.glb', P(240, y, 166.2), math.pi / 2)); traz('pers_caramelo.glb', P(200.2, y, 165.6), -math.pi / 2 + .1) if os.path.exists(GLB + '/pers_caramelo.glb') else None
    area(P(195, 4.5, 162), P(200.7, 1.3, 166.7), 260, 3, '#fff0dc'); camera(P(196.2, 1.15, 166.2), P(262, 13, 156.5), 24, foco=P(200.7, 1.2, 166.75), f=5.6); fim('mapa_cidade')
def mapa_rodovia():
    cidade(); sol(17, 150, 4.6, '#ffc890'); so_perto(20, 200, 330); y = altura(P(17, 0, 257)); traz('pers_ciber_heroi.glb', P(17, y, 257), .12); rastro(17, 257, 40)
    verniz_em(traz('veic_race.glb', P(13.2, y, 245), 0)); verniz_em(traz('veic_picape.glb', P(21, y, 238), 0)); verniz_em(traz('veic_p71.glb', P(13.4, y, 226), 0)); verniz_em(traz('veic_suv.glb', P(17, y, 215), 0)); area(P(20.5, 3, 260.5), P(17, 1.1, 257), 220, 2, '#bfe6ff'); area(P(13.5, 2.5, 259.5), P(17, 1.1, 257), 200, 2, '#ffe2c0')
    camera(P(15.5, y + .75, 261.4), P(17.3, y + 2.2, 240), 24, foco=P(17, y + 1.1, 257), f=5.6); fim('mapa_rodovia')
def mapa_canteiro():
    cidade(); sol(22, 48, 5, '#ffd6a0'); so_perto(190, 0, 260); obra(); y = altura(P(191, 0, 6)); traz('pers_operador.glb', P(191.2, y, 6.2), .15); verniz_em(traz('veic_escavadeira.glb', P(197.5, y, -2.5), .55), .4); verniz_em(traz('veic_basculante.glb', P(180.5, y, -3), .55), .4); verniz_em(traz('veic_rolo.glb', P(204, y, -13), .5), .4); verniz_em(traz('veic_carregadeira.glb', P(172, y, -10), .8), .4)
    area(P(187, 5, 12), P(191, 1.2, 6), 300, 3, '#fff0dc'); camera(P(190.2, y + .95, 11.0), P(190.6, y + 6.4, -8), 22, foco=P(191.2, y + 1.2, 6.2), f=5.6); fim('mapa_canteiro')

# ---------------------------------------------------------------- locais, personagens e veículos (640x480)
def placa_escola():
    """o letreiro que o jogo põe na fachada (interiores.js)"""
    def caixa(l, a, y, z, m): bpy.ops.mesh.primitive_cube_add(size=1, location=P(168, y, z)); o = bpy.context.object; o.scale = (l, .06, a); o.data.materials.append(m)
    caixa(6.4, 1.1, 4.7, 174.36, material('pl_borda', '#facc15', emis=1.2)); caixa(6.26, .96, 4.7, 174.32, material('pl_fundo', '#0f172a', .5))
    c = bpy.data.curves.new('esc', 'FONT'); c.body = 'ESCOLA HRYZ'; c.size = .82; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.offset = .018; c.materials.append(material('pl_txt', '#facc15', emis=2.4)); o = bpy.data.objects.new('esc', c); bpy.context.collection.objects.link(o); o.location = P(168, 4.7, 174.27); o.rotation_euler = (math.pi / 2, 0, math.pi)
def locais():
    cidade(); sol(26, 40, 4.8, '#ffd9a2'); obra(); placa_escola(); area(P(160, 9, 88), P(144, 5, 108), 5200, 7, '#ffe6c4'); area(P(178, 8, 160), P(168, 4, 175), 2600, 5, '#ffe6c4'); y = 0; bib = BIB + '/veiculos/foguete'; traz('plataforma_foguete.glb', P(590, 0, 520), 0, pasta=bib) if False else None; traz('foguete_hryz.glb', P(590, altura(P(590, 0, 520)) + 1.7, 520), .4, 1.6, pasta=bib)
    for a, x, z, g in (('p71', 150, 166.3, 1.57), ('ambulancia', 150.5, 103, 2.6), ('taxi', 214, 166.3, 1.57), ('onibus', 190, 169.8, -1.57), ('hatch', 257, 232, .4), ('race', 16, 246, 0), ('suv', 12.5, 230, 0), ('escavadeira', 196, 4, .7), ('basculante', 184, 6, .9)): verniz_em(traz(f'veic_{a}.glb', P(x, altura(P(x, 0, z)), z), g))
    for nome in ('praca', 'vista', 'delegacia', 'escola', 'hospital', 'rotatoria', 'rodovia', 'aeroporto', 'estadio', 'condominio', 'parque', 'canteiro', 'foguete'):
        if EX and nome not in EX: continue
        if nome == 'rotatoria': descola_pisos(252, 222, 30)
        a, b, l = LOCAIS[nome]; camera(P(*a), P(*b), l * .95, (1280, 720), desloca=(0, -.045)); fim('local-' + nome)
def retrato(nome, arq, x, z, chao, olha=0, giro=.3, dist=2.75, alvo=1.24, cam=1.35, lente=50, luz=('#fff0dc', '#9fd0ff'), f=1.8, extra=None):
    """olha: direção (rad) da pessoa para a câmera, medida como a rotação do jogo"""
    par = traz(arq, P(x, chao, z), olha + giro); luzes(3); d = Vector((math.sin(olha), -math.cos(olha), 0)); e = Vector((math.cos(olha), math.sin(olha), 0)); b = P(x, chao, z)
    l = [area(b + d * 2.4 - e * 2.0 + Vector((0, 0, 2.6)), b + Vector((0, 0, 1.2)), 150, 1.6, luz[0]), area(b - d * 1.8 + e * 1.6 + Vector((0, 0, 2.5)), b + Vector((0, 0, 1.3)), 260, 1.2, luz[1])]
    camera(b + d * dist + e * .25 + Vector((0, 0, cam)), b + Vector((0, 0, alvo)), lente * .94, (640, 480), desloca=(-.15, -.035), foco=b + d * .15 + Vector((0, 0, alvo + .3)), f=f); fim('pers-' + nome); some(par)
    for o in l: bpy.data.objects.remove(o, do_unlink=True)
def pessoas():
    cidade(); s1 = sol(26, 40, 4.4, '#ffd9a2'); obra(); q = lambda n: not EX or n in EX; A = lambda x, z: altura(P(x, 0, z))
    if q('jovem_a'): retrato('jovem_a', 'pers_jovem_a.glb', 206, 168, A(206, 168), -1.57)
    if q('policial'): v = verniz_em(traz('veic_p71.glb', P(144.4, A(148, 166), 164.6), 1.2)); retrato('policial', 'pers_policial.glb', 149, 167, A(149, 167), 1.0); some(v)
    if q('operador'): v = verniz_em(traz('veic_escavadeira.glb', P(195, A(191, 9), 2), .7)); retrato('operador', 'pers_operador.glb', 191, 9.5, A(191, 9.5), 0); some(v)
    if q('bombeiro'): v = verniz_em(traz('veic_bombeiros.glb', P(224, A(214, 168), 168.6), -1.45)); retrato('bombeiro', 'pers_bombeiro.glb', 214.5, 167, A(214, 168), -1.57, luz=('#ffb46a', '#ff6a2a')); some(v)
    if q('corredor'): retrato('corredor', 'pers_corredor.glb', 340, 158, A(340, 158), 0, dist=3.2, alvo=1.1)
    if q('ciber_heroi'): rastro(17, 257, 34, comp=9); retrato('ciber_heroi', 'pers_ciber_heroi.glb', 17, 257, A(17, 257), 0, dist=3.1, alvo=1.05, luz=('#ffe2c0', '#4fb8ff'))
    if q('silhueta'): retrato('silhueta', 'pers_silhueta.glb', 206, 168, A(206, 168), -1.57, luz=('#7a5cff', '#22e3ff'))
    for k, n in enumerate(('caramelo', 'dalmata', 'pastor', 'pug')):
        if q(n):
            h = .32 if n == 'pug' else .55; par = traz(n + '.glb', P(222 + k, A(222, 150), 152), .6, pasta=BIB + '/animais/caes'); b = P(222 + k, A(222, 150), 152); l = area(b + Vector((-1.5, -2, 1.8)), b + Vector((0, 0, h)), 60, 1.2, '#fff0dc'); camera(b + Vector((.12, -2.1 if n != 'pug' else -1.45, h * 1.05)), b + Vector((0, 0, h * .92)), 50, (640, 480), foco=b + Vector((.1, -.4, h)), f=2); fim('pers-' + n); some(par); bpy.data.objects.remove(l, do_unlink=True)
def pers_lua():
    limpa(); grad([(0, '#000000'), (1, '#02040a')], 1); estrelas(); sol(24, 58, 5.2, '#fff6ea', .5); traz('lua_terreno.glb', pasta=BIB + '/cenarios/lua'); chao_rico(['Lua', 'lua'], 1.1, .7, .5); esfera(P(75, 62, -420), 74, BIB + '/cenarios/lua/terra.jpg', giro=(.35, .2, 2.3), brilho='#6fb4ff'); retrato('astronauta', 'pers_astronauta.glb', 0, 0, altura(P(0, 0, 0)), 0, dist=3.1, alvo=1.25, luz=('#ffffff', '#6fb0ff'), f=4)
def pers_marte():
    limpa(); grad([(0, '#c98a5c'), (.5, '#f2c08a'), (.56, '#e7a877'), (.75, '#b9785a'), (1, '#6d4a48')], .85); sol(20, -60, 4.6, '#ffdcb4'); traz('marte_terreno.glb', pasta=BIB + '/cenarios/marte_superficie'); chao_rico(['Marte', 'marte'], 1.0, .7, .4); retrato('guerreiro_marte', 'pers_guerreiro_marte.glb', 0, 0, altura(P(0, 0, 0)), 0, dist=2.9, luz=('#ffffff', '#4fb8ff'))
def pers_selva():
    floresta(); y = altura(P(.4, 0, 27)); nevoa(.0045, '#fff0cf', 190, 40, .7); retrato('kael', 'pers_kael.glb', .4, 27, y, 0, dist=3.1, alvo=1.15, luz=('#fff0dc', '#ffc56a'))
MAQ = ('escavadeira', 'retroescavadeira', 'carregadeira', 'rolo', 'basculante')
def veiculos():
    cidade(); sol(27, -38, 5, '#ffdcaa'); obra()
    for f in sorted(os.listdir(GLB)):
        if not f.startswith('veic_') or not f.endswith('.glb'): continue
        n = f[5:-4]
        if EX and n not in EX: continue
        mq = n in MAQ; x, z, olha = (193, -7, 0) if mq else (212, 168.2, -1.57); y = altura(P(x, 0, z)); par = verniz_em(traz(f, P(x, y, z), olha + .62), .45 if mq else .9); cs = [o.matrix_world @ Vector(c) for o in par[1] if o.type == 'MESH' for c in o.bound_box]; mi = Vector([min(c[i] for c in cs) for i in range(3)]); ma = Vector([max(c[i] for c in cs) for i in range(3)]); par[0].location += Vector((x - (mi.x + ma.x) / 2, -z - (mi.y + ma.y) / 2, y - mi.z)); H = ma.z - mi.z; D = max(ma.x - mi.x, ma.y - mi.y, H * 1.25); b = P(x, y, z); d = Vector((math.sin(olha), -math.cos(olha), 0)); dist = D * (1.32 if n in ('escavadeira', 'retroescavadeira') else 1.24) + .4
        l = area(b + d * dist * .8 + Vector((-D * .5, -D * .5, D * .9)), b + Vector((0, 0, H * .4)), (11 if mq else 26) * D * D, D * .8, '#fff4e4'); camera(b + d * dist + Vector((0, 0, max(.55, H * .52))), b + Vector((0, 0, H * .52)), 40, (640, 480), foco=b + d * D * .3 + Vector((0, 0, H * .4)), f=2.2 if D < 7 else 3.5); fim('veic-' + n); some(par); bpy.data.objects.remove(l, do_unlink=True)

if __name__ == '__main__':
    for a in ARTES: globals()[a]()
