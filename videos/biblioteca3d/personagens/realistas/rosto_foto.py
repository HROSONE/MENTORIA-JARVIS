# Foto de frente do rosto de um GLB em repouso (sem cabelo e sem roupa), para o detector de pontos do rosto (rosto_ref.py).
# blender -b --python rosto_foto.py -- x.glb saida.png [--expr '{"mouth-open":.2}'] [--lado 1024] [--amostras 10] [--giro 0] [--luz 1.0]
import bpy, sys, json, math, numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]
def arg(n, d=None): return A[A.index('--' + n) + 1] if '--' + n in A else d
bpy.ops.wm.read_factory_settings(use_empty=True); c = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=A[0])
O = {o.name.split('.')[0]: o for o in c.objects if o.type == 'MESH'}
for n in ('cabelo', 'roupa', 'Icosphere'):
    if n in O: O[n].hide_render = True
for o in O.values():
    k = o.data.shape_keys.key_blocks if o.data.shape_keys else {}
    for n, v in json.loads(arg('expr', '{}')).items():
        if n in k: k[n].value = v
P = {l: np.array([O['olho' + l].matrix_world @ v.co for v in O['olho' + l].data.vertices]) for l in 'ED'}; m = lambda q: (q.max(0) + q.min(0)) / 2; ce, cd = m(P['E']), m(P['D']); alvo = (ce + cd) / 2; e = P['E']
L, DIST, FOV = int(arg('lado', 1024)), float(arg('dist', 1.6)), float(arg('fov', 10.5)); g = math.radians(float(arg('giro', 0)))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); c.collection.objects.link(cam); c.camera = cam; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.angle = math.radians(FOV)
centro = Vector((0, alvo[1] + 0.06, alvo[2] + float(arg('dz', -0.012)))); cam.location = centro + Vector((math.sin(g) * DIST, -math.cos(g) * DIST, 0)); cam.rotation_euler = (centro - cam.location).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); c.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = float(arg('luz', .85))
s = c.render; s.engine = 'CYCLES'; c.cycles.samples = int(arg('amostras', 10)); c.cycles.use_denoising = True; c.cycles.max_bounces = 3; s.resolution_x = s.resolution_y = L; s.resolution_percentage = 100; c.view_settings.view_transform = 'Standard'; s.filepath = A[1]; s.threads_mode = 'FIXED'; s.threads = int(arg('threads', 3))
bpy.ops.render.render(write_still=True)
json.dump({'cam': list(cam.location), 'centro': list(centro), 'f': L / 2 / math.tan(math.radians(FOV) / 2), 'lado': L, 'giro': g, 'olhos': [ce.tolist(), cd.tolist()], 'raio': float((e[:, 2].max() - e[:, 2].min()) / 2)}, open(A[1] + '.json', 'w'))
print('FOTO', json.load(open(A[1] + '.json')))
