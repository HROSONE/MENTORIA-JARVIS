"""Versão leve do Soldado HRYZ para o jogo (celular): hryz_trooper.glb (~506 mil triângulos, 19,6 MB) → hryz_trooper_jogo.glb.
- simplifica cada malha (Decimate, mantém UVs e pesos do esqueleto), com taxa por peça: capacete, luvas e mochila guardam mais detalhe;
- junta tudo numa malha só (uma chamada de desenho por material);
- mantém o esqueleto de 53 ossos (nomes game_engine), então as animações universais do jogo valem.
Uso: blender -b -P otimizar_jogo.py -- [--entrada arq.glb] [--saida arq.glb]"""
import bpy, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opc(n, p): return arg[arg.index('--' + n) + 1] if '--' + n in arg else p
ENT = opc('entrada', os.path.join(AQUI, 'hryz_trooper.glb')); SAI = opc('saida', os.path.join(AQUI, 'hryz_trooper_jogo.glb'))
TAXA = {'Helmet_HRYZ': 0.2, 'Torso_Armor': 0.13, 'Arms_Armor': 0.13, 'Legs_And_Boots': 0.11, 'Undersuit_Body': 0.15,
        'Gloves_Articulated': 0.4, 'Backpack_Jetpack': 0.45, 'Belt_And_Pouches': 0.32, 'Decals_HRYZ': 1.0}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=ENT)
cena = bpy.context.scene
ARM = [o for o in cena.objects if o.type == 'ARMATURE'][0]
ms = [o for o in cena.objects if o.type == 'MESH']
tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
antes = sum(tris(o) for o in ms)
for o in ms:
    r = TAXA.get(o.name, 0.15)
    if r >= 1: continue
    bpy.context.view_layer.objects.active = o
    md = o.modifiers.new('dec', 'DECIMATE'); md.ratio = r; md.use_collapse_triangulate = True
    bpy.ops.object.modifier_move_to_index(modifier='dec', index=0)
    bpy.ops.object.modifier_apply(modifier='dec')
    print('malha', o.name, tris(o))
# juntar numa malha só (o modificador Armature fica)
bpy.ops.object.select_all(action='DESELECT')
for o in ms: o.select_set(True)
corpo = [o for o in ms if o.name == 'Undersuit_Body'][0]
bpy.context.view_layer.objects.active = corpo; bpy.ops.object.join()
corpo.name = 'HryzTrooper'
for p in corpo.data.polygons: p.use_smooth = True
depois = tris(corpo)
print(f'TRIS {antes} -> {depois}; materiais {len(corpo.data.materials)}')
bpy.ops.object.select_all(action='DESELECT'); ARM.select_set(True); corpo.select_set(True)
bpy.ops.export_scene.gltf(filepath=SAI, use_selection=True, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=86,
                          export_skins=True, export_animations=False, export_yup=True)
print('GLB', SAI, round(os.path.getsize(SAI) / 1e6, 2), 'MB')
