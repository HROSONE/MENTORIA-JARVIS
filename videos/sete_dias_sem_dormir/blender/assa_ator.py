"""Passa os materiais de cinema do Henrizinho para texturas comuns (o Three.js não entende os nós do Blender).
uso: blender -b davi_ator.blend --python assa_ator.py -- pasta_saida [tam] [corpo|camiseta]      -> pele0/pele1 (descansado/cansado), pele_n (poros), camiseta, camiseta_n, uv da camiseta (camiseta_uv.bin, por canto de face)"""
import bpy, sys, os, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; sai = a[0]; T = int(a[1]) if len(a) > 1 else 2048; PARTE = a[2] if len(a) > 2 else ''; D = bpy.data; s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 4; s.cycles.use_denoising = False; s.render.bake.margin = 12; s.render.bake.use_selected_to_active = False
for o in D.objects: o.hide_render = o.name not in ('corpo', 'camiseta')
def assa(o, nome, tipo, tam):
    if os.path.exists(f'{sai}/{nome}.png') or (PARTE and o.name != PARTE): return            # continua de onde parou
    [m.show_render and setattr(m, 'show_render', False) for m in o.modifiers]; o.hide_set(False); o.hide_viewport = False; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    im = D.images.new(nome, tam, tam, float_buffer=False); im.colorspace_settings.name = 'Non-Color' if tipo == 'NORMAL' else 'sRGB'
    for sl in o.material_slots: nt = sl.material.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; nt.nodes.active = n; n.select = True
    if tipo == 'COR': bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'})
    else: bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
    im.filepath_raw = f'{sai}/{nome}.png'; im.file_format = 'PNG'; im.save(); print('ASSOU', nome, flush=True)
    for sl in o.material_slots: nt = sl.material.node_tree; nt.nodes.remove(nt.nodes.active)
c, t = D.objects['corpo'], D.objects['camiseta']
if c.data.shape_keys: [setattr(k, 'value', 0) for k in c.data.shape_keys.key_blocks]
for v in (0, 1): c['cansaco'] = float(v); c.update_tag(); bpy.context.view_layer.update(); assa(c, f'pele{v}', 'COR', T)
assa(c, 'pele_n', 'NORMAL', T)
me = t.data; R = np.empty(len(me.vertices) * 3, np.float32); me.attributes['rest'].data.foreach_get('vector', R); R = R.reshape(-1, 3); uv = me.uv_layers.new(name='UV'); lo, hi = R.min(0), R.max(0); e = max(hi[0] - lo[0], hi[2] - lo[2]) * 1.02; U = np.zeros((len(me.loops), 2), np.float32)
for p in me.polygons:                                                            # frente na metade esquerda da folha, costas na direita
    q = R[list(p.vertices)]; n = np.cross(q[1] - q[0], q[2] - q[0]); m = 0 if n[1] <= 0 else 1
    for l, v in zip(p.loop_indices, p.vertices): x = (R[v, 0] - (lo[0] + hi[0]) / 2) / e; U[l] = (.25 + .5 * m + x * .49 * (1 if m == 0 else -1), .02 + (R[v, 2] - lo[2]) / e * .96)
uv.data.foreach_set('uv', U.ravel()); uv.active_render = True; U.tofile(sai + '/camiseta_uv.bin'); assa(t, 'camiseta', 'COR', T); assa(t, 'camiseta_n', 'NORMAL', T)
