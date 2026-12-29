"""Diz onde cada mão de cada pessoa aparece na tela, para recortar e conferir de perto.
SEM_PANO=1 blender -b --python acha_maos.py -- saida_dir cena1,cena2…  ->  saida_dir/<cena>.json"""
import sys, os, json, math, bpy, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, AQUI + '/../../sete_dias_sem_dormir/blender']; os.environ.setdefault('CENAS', AQUI)
import estudio as E
from bpy_extras.object_utils import world_to_camera_view as w
E.carrega(); sai, c = sys.argv[sys.argv.index('--') + 1:][:2]
E.CENAS[c][0](os.environ.get('CACHE', '/tmp/nada')); s = bpy.context.scene; n = E.CENAS[c][1]; R = []
AR = [o for o in s.objects if o.type == 'ARMATURE' and 'hand_l' in o.pose.bones and not o.hide_render]; s.render.resolution_x, s.render.resolution_y = 1280, 720; s.render.resolution_percentage = 100
for f in range(0, n, 6):
    s.frame_set(f); cam = s.camera; dg = bpy.context.evaluated_depsgraph_get(); C = cam.matrix_world.translation
    for a in AR:
        for l in 'lr':
            B = a.pose.bones; M = a.matrix_world; p, q = M @ B['hand_' + l].head, M @ B['middle_03_' + l].tail; m = (p + q) / 2; v, vp, vq = w(s, cam, m), w(s, cam, p), w(s, cam, q)
            if v.z < .02 or not (-.02 < v.x < 1.02 and -.02 < v.y < 1.02): continue
            T = np.hypot((vp.x - vq.x) * 1280, (vp.y - vq.y) * 720); k = .19 / v.z * s.camera.data.lens / s.camera.data.sensor_width * 1280
            e = M @ B['lowerarm_' + l].head; g = math.degrees((p - e).angle((M @ B['middle_01_' + l].head) - p)); R.append([a.name, l, f, round(v.x, 4), round(1 - v.y, 4), round(float(k), 1), round(g)])      # último número: dobra do pulso em graus (de verdade vai até uns 70)
json.dump(R, open(f'{sai}/{c}.json', 'w')); print('MAOS', c, len(R), [a.name for a in AR])
