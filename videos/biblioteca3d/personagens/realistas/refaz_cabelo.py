"""troca só os fios de cabelo do ator pronto (corte de ator.py), sem refazer o resto.
blender -b cinema/davi_ator.blend --python refaz_cabelo.py -- --ficha fichas/davi.json --dados <pasta data do MPFB> [--sai outro.blend]"""
import bpy, sys, os, json, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); import ator; from mh import corpo, medidas_cabeca; arg = ator.arg
FICHA = json.load(open(arg('ficha'))); D = arg('dados'); o = bpy.data.objects['cabelo']; bpy.data.objects['esqueleto'].data.pose_position = 'REST'; bpy.context.view_layer.update()
V, VT, F, G, gr = corpo(D, FICHA['corpo']); base = lambda p: np.stack([p[..., 0] * .1, -p[..., 2] * .1, p[..., 1] * .1], -1); zmin = base(V)[sorted(gr['body'])][:, 2].min()
OM, kk, Ch, orelhas = medidas_cabeca(V, gr, F, G); N = len(o.data.curves); P, _ = (ator.cabelo_rabo if FICHA.get('fio', {}).get('corte') == 'rabo' else ator.cabelo)(V, F, G, gr, D, np.asarray(OM), kk, np.asarray(Ch), orelhas, N, np.random.default_rng(4), 0.0)
w = (base(P) - np.array([0, 0, zmin])).reshape(-1, 3); W = np.array(o.matrix_world); a = o.data.attributes['position']; b = np.empty(len(w) * 3, np.float32); a.data.foreach_get('vector', b); v = b.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
print('ANTES', v.min(0).round(3), v.max(0).round(3), 'DEPOIS', w.min(0).round(3), w.max(0).round(3)); I = np.linalg.inv(W); a.data.foreach_set('vector', (w @ I[:3, :3].T + I[:3, 3]).astype(np.float32).ravel()); o.data.update_tag()
bpy.data.objects['esqueleto'].data.pose_position = 'POSE'; bpy.ops.wm.save_as_mainfile(filepath=arg('sai') or bpy.data.filepath, compress=True, copy=bool(arg('sai'))); print('CABELO', N)
