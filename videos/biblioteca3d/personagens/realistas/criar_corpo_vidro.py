# Corpo inteiro (só a malha "body" do MakeHuman, lisa e sem textura) com o esqueleto game_engine: vidro.glb, para a pele de raio X.
# Reaproveita o começo de criar.py (esqueleto, pesos, expressões, criar_malha) e monta apenas o corpo.
# uso: blender -b --python criar_corpo_vidro.py -- --dados <mpfb/data> --ficha fichas/vidro.json --saida vidro.glb
import os
AQUI = os.path.dirname(os.path.abspath(__file__))
fonte = open(os.path.join(AQUI, 'criar.py')).read().split('# ------------------------------------------------------------------------------------------------ materiais')[0]
exec(compile(fonte, os.path.join(AQUI, 'criar.py'), 'exec'))
faces, uvs, usados = [], [], set()
for (vs, ts), g in zip(base_F, base_G):
    if g == 'body': faces.append(vs); uvs.append([base_VT[t] for t in ts]); usados.update(vs)
inv = np.array(sorted(usados)); mapa = {o: n for n, o in enumerate(inv)}
m = bpy.data.materials.new('pele'); m.use_nodes = True
criar_malha('corpo', V[inv], [[mapa[i] for i in f] for f in faces], uvs, refs=(np.stack([inv] * 3, 1), np.tile([1.0, 0, 0], (len(inv), 1))), mat=m)
bpy.ops.export_scene.gltf(filepath=SAIDA, export_format='GLB', export_apply=False, export_skins=True, export_morph=True, export_morph_normal=False, export_animations=False, export_yup=True)
print('OK', SAIDA, len(faces))
