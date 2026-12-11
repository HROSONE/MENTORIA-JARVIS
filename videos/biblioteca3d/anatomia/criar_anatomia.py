# Anatomia humana (órgãos, esqueleto completo e dentes) a partir do BodyParts3D 4.0 (DBCLS, CC BY-SA 2.1 JP).
# Lê os OBJ, junta cada órgão num objeto, deixa cada osso e cada dente como objeto separado, simplifica e exporta GLB.
# uso: blender -b --python criar_anatomia.py -- --isa <pasta isa_BP3D_4.0_obj_99> --partof <pasta partof_BP3D_4.0_obj_99> \
#        --elem <partof_element_parts.txt> --saida anatomia.glb [--previa previa.png]
# Crédito obrigatório: "BodyParts3D, © The Database Center for Life Science, licensed under CC Attribution-Share Alike 2.1 Japan".
import bpy, os, re, sys, math, collections
A = sys.argv[sys.argv.index('--') + 1:]
def arg(n, d=None): return A[A.index('--' + n) + 1] if '--' + n in A else d
ISA, PART, ELEM, SAIDA, PREVIA = arg('isa'), arg('partof'), arg('elem'), arg('saida'), arg('previa')

ORGAOS = {  # nome no GLB -> conceito FMA (part-of)
    'estomago': 'FMA7148', 'pancreas': 'FMA7198', 'intestino_delgado': 'FMA7200', 'intestino_grosso': 'FMA7201',
    'figado': 'FMA7197', 'coracao': 'FMA7088', 'pulmao_d': 'FMA7309', 'pulmao_e': 'FMA7310',
    'rim_d': 'FMA7204', 'rim_e': 'FMA7205', 'cerebro': 'FMA50801', 'olho_d': 'FMA12514', 'olho_e': 'FMA12515'}
OSSO = re.compile(r'(\bbone\b|\bvertebra\b|\brib\b|\bfemur\b|\btibia\b|\bfibula\b|\bpatella\b|\bhumerus\b|\bradius\b|\bulna\b|\bphalanx\b|'
                  r'\bscaphoid\b|\blunate\b|\btriquetral\b|\bpisiform\b|\btrapezium\b|\btrapezoid\b|\bcapitate\b|\bhamate\b|\btalus\b|\bcalcaneus\b|\bnavicular\b|\bcuboid\b|cuneiform\b|'
                  r'\bclavicle\b|\bscapula\b|\bsternum\b|\bmanubrium\b|\bxiphoid process\b|\bsacrum\b|\bcoccyx\b|\bmandible\b|\bmaxilla\b|\bethmoid\b|\bvomer\b|^atlas$|^axis$|nasal concha)', re.I)
NAO_OSSO = re.compile(r'(artery|vein|nerve|muscle|ligament|tendon|branch|marrow|periosteum|surface|tract|extensor|flexor|levator|abductor|adductor|'
                      r'pronator|supinator|interosse|lumbrical|opponens|fibularis|tibialis|carpi|digitorum|pollicis|hallucis|anconeus|brachi|gland|chamber|cornea|sclera|iris|lens|vitreous|choroid)', re.I)
DENTE = re.compile(r'secondary (central|lateral)? ?(incisor|canine|premolar|molar) tooth|secondary .*tooth', re.I)
CART = re.compile(r'(costal cartilage|intervertebral disk|meniscus|pubic symphysis)', re.I)

def nome_ingles(p):
    with open(p, errors='ignore') as f:
        for _ in range(20):
            l = f.readline()
            if 'English name' in l: return l.split(':', 1)[1].strip()
    return ''
def slug(s): return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')

bpy.ops.wm.read_factory_settings(use_empty=True)
def importar(p):
    antes = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=p, forward_axis='NEGATIVE_Y', up_axis='Z')
    return [o for o in bpy.data.objects if o not in antes]
def mat(nome, cor, rug, sss=0.0, brilho=0.5):
    m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Specular IOR Level'].default_value = brilho
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1, .3, .2); b.inputs['Subsurface Scale'].default_value = .01
    return m
M = {'osso': mat('osso', (0.78, 0.70, 0.56), 0.62), 'dente': mat('dente', (0.93, 0.90, 0.82), 0.18, brilho=0.9),
     'cartilagem': mat('cartilagem', (0.80, 0.82, 0.78), 0.4, 0.3),
     'estomago': mat('estomago', (0.72, 0.36, 0.33), 0.45, 0.3), 'pancreas': mat('pancreas', (0.85, 0.66, 0.45), 0.5, 0.3),
     'intestino_delgado': mat('intestino_delgado', (0.78, 0.48, 0.42), 0.4, 0.3), 'intestino_grosso': mat('intestino_grosso', (0.66, 0.42, 0.34), 0.45, 0.3),
     'figado': mat('figado', (0.42, 0.14, 0.12), 0.35, 0.3), 'coracao': mat('coracao', (0.58, 0.13, 0.12), 0.35, 0.3),
     'pulmao': mat('pulmao', (0.78, 0.52, 0.52), 0.55, 0.3), 'rim': mat('rim', (0.50, 0.18, 0.15), 0.35, 0.3),
     'cerebro': mat('cerebro', (0.86, 0.68, 0.66), 0.5, 0.35), 'olho': mat('olho', (0.92, 0.92, 0.90), 0.15, 0.1)}

def simplificar(o, alvo):
    n = len(o.data.polygons)
    if n > alvo:
        md = o.modifiers.new('d', 'DECIMATE'); md.ratio = alvo / n
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
def finalizar(objs, nome, m, alvo):
    for o in bpy.data.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = nome; o.data.name = nome
    o.data.materials.clear(); o.data.materials.append(m)
    o.scale = (0.001, 0.001, 0.001); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    simplificar(o, alvo); bpy.ops.object.shade_smooth()
    return o

# órgãos (part-of)
E = collections.defaultdict(list)
for l in open(ELEM).read().splitlines()[1:]:
    c, n, f = l.split('\t'); E[c].append(f)
for nome, c in ORGAOS.items():
    objs = []
    for f in E[c]:
        p = os.path.join(PART, f + '.obj')
        if os.path.exists(p): objs += importar(p)
    mk = 'pulmao' if nome.startswith('pulmao') else 'rim' if nome.startswith('rim') else 'olho' if nome.startswith('olho') else nome
    o = finalizar(objs, 'orgao__' + nome, M[mk], 12000 if nome in ('intestino_delgado', 'cerebro', 'figado') else 6000)
    print('órgão', nome, len(objs), len(o.data.polygons))

# esqueleto, dentes e cartilagens (is-a: um objeto por osso)
vistos = collections.Counter()
for f in sorted(os.listdir(ISA)):
    if not f.endswith('.obj'): continue
    p = os.path.join(ISA, f); n = nome_ingles(p)
    if DENTE.search(n): cat, alvo = 'dente', 1500
    elif CART.search(n): cat, alvo = 'cartilagem', 800
    elif OSSO.search(n) and not NAO_OSSO.search(n): cat, alvo = 'osso', 2500
    else: continue
    s = slug(n); vistos[s] += 1
    if vistos[s] > 1: s += f'_{vistos[s]}'
    o = finalizar(importar(p), f'{cat}__{s}', M[cat], alvo)
print('ossos/dentes/cartilagens:', sum(vistos.values()))

# exporta
tot = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
print('faces no total', tot)
bpy.ops.export_scene.gltf(filepath=SAIDA, export_format='GLB', export_apply=True, export_yup=True)
if PREVIA:
    cena = bpy.context.scene; cena.render.engine = 'BLENDER_EEVEE_NEXT'; cena.render.resolution_x, cena.render.resolution_y = 700, 1100
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cena.collection.objects.link(cam); cena.camera = cam
    cam.location = (0, -3.2, 1.0); cam.rotation_euler = (math.radians(88), 0, 0); cam.data.lens = 35
    sol = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); sol.data.energy = 3; sol.rotation_euler = (0.8, 0.2, 0.5); cena.collection.objects.link(sol)
    w = bpy.data.worlds.new('w'); cena.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.2, 0.2, 0.22, 1)
    cena.render.filepath = PREVIA; bpy.ops.render.render(write_still=True)
print('PRONTO', SAIDA)
