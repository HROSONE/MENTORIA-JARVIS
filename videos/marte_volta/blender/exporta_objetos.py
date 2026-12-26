"""Leva a mala e a bicicleta do Blender para o Three.js: blender -b --python exporta_objetos.py -- pasta"""
import sys, os, bpy
A = os.path.dirname(os.path.abspath(__file__)); V = os.path.abspath(A + '/../..'); sai = sys.argv[-1]
for p in (A, V + '/sete_dias_sem_dormir/blender', V + '/sozinho_no_mundo/blender', V + '/biblioteca3d/personagens/realistas'): sys.path.insert(0, p)
def grava(nome, objs):
    [o.select_set(False) for o in bpy.data.objects]; [o.select_set(True) for o in objs]
    bpy.ops.export_scene.gltf(filepath=f'{sai}/{nome}.glb', use_selection=True, export_apply=True, export_image_format='JPEG', export_jpeg_quality=85, export_yup=True, export_animations=False, export_extras=True)
    print('GLB', nome, len(objs), os.path.getsize(f'{sai}/{nome}.glb') // 1024, 'KB', sum(len(o.data.polygons) for o in objs if o.type == 'MESH'))
def filhos(o): return [o] + [f for c in o.children for f in filhos(c)]
bpy.ops.wm.read_factory_settings(use_empty=True)
import mala as M, veiculos as W
R = M.mala(); R = R if hasattr(R, 'children') else bpy.data.objects['mala']; bpy.context.view_layer.update(); grava('mala', filhos(R)); print('MALA', M.W, M.P, M.H, M.HT)
O = W.pega('bic_quadro', 'bic_roda_f', 'bic_roda_t', 'bic_pedivela', 'bic_pedal_e', 'bic_pedal_d')
T = []
for n, o in O.items(): o.name = n; o.location = o['piv']; T += filhos(o); print('PIV', n, [round(x, 3) for x in o['piv']], len(o.children))
bpy.context.view_layer.update(); grava('bicicleta', T)
