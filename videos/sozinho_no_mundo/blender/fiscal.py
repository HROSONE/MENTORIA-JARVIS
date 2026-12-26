"""FISCAL: acha sozinho os defeitos que o dono não pode ver primeiro. blender -b --python fiscal.py -- cena [quantos quadros]
olho sem íris · mão, braço, pé ou cabeça dentro de um objeto · braço dentro do tronco · câmera dentro de alguma coisa · rosto fora do quadro"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + '/../../sete_dias_sem_dormir/blender']; os.environ['CENAS'] = AQ; os.environ['SEM_PANO'] = '1'
nome = sys.argv[sys.argv.index('--') + 1]; NQ = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 7
import estudio as E
E.carrega(); fn = E.CENAS[nome]; (fn[0] if isinstance(fn, tuple) else fn)(os.environ.get('CACHE', '/tmp')); s = bpy.context.scene; D = bpy.data
import importlib.util, re
fonte = open(AQ + '/../../sete_dias_sem_dormir/blender/leva.py').read(); i = fonte.index('def limita_olhar'); exec(fonte[i:fonte.index('\ndef ', i + 5)], globals())
MEU = ('corpo', 'camiseta', 'calca', 'sapatos', 'dentes', 'lingua', 'mucosa', 'olho', 'cabelo', 'cilio', 'sobranc', 'moletom', 'curativo', 'pulseira', 'capacete', 'mochila', 'aba', 'mira'); TEM = 'corpo' in D.objects
FOLGADO = ('nurbscurve', 'jornal', 'esc_laje', 'col_c', 'cad_roda', 'esc_tj', 'esc_terra', 'lencol', 'colcha', 'travesseiro', 'fumaca', 'chama', 'agua', 'poeira', 'fiapo', 'luz', 'ceu', 'cartao', 'vidro')
def malha(o, dg):
    e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); n = len(m.vertices)
    if not n or not len(m.loop_triangles): e.to_mesh_clear(); return None
    v = np.empty(n * 3, np.float32); m.vertices.foreach_get('co', v); M = np.array(e.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; t = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', t); e.to_mesh_clear(); return v, t.reshape(-1, 3)
def grupos(o, dg):
    e = o.evaluated_get(dg); m = e.to_mesh(preserve_all_data_layers=True, depsgraph=dg); g = [x.name for x in o.vertex_groups]; r = np.array([max(v.groups, key=lambda a: a.weight).group if v.groups else -1 for v in m.vertices]); e.to_mesh_clear(); return np.array([g[k] if 0 <= k < len(g) else '' for k in r])
f0, f1 = s.frame_start, s.frame_end; Q = sorted(set(int(round(x)) for x in np.linspace(f0 + 2, f1 - 2, NQ))); ACH = []; GR = {}
for f in Q:
    s.frame_set(f); os.environ.get('SEM_LIMITE') or limita_olhar(); dg = bpy.context.evaluated_depsgraph_get(); cam = s.camera.matrix_world.translation.copy(); inv = s.camera.matrix_world.inverted()
    cen = [o for o in D.objects if o.type in ('MESH', 'CURVE') and not o.hide_render and o.name in bpy.context.view_layer.objects and not o.name.startswith(MEU) and not o.get('viva')]
    for o in cen:                                                                                    # câmera enterrada
        b = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo = [min(v[i] for v in b) for i in range(3)]; hi = [max(v[i] for v in b) for i in range(3)]
        if all(lo[i] < cam[i] < hi[i] for i in range(3)):
            r = malha(o, dg)
            if r and len(r[1]) < 200000:
                T = BVHTree.FromPolygons(r[0].tolist(), r[1].tolist()); n = 0; p = cam.copy()
                for _ in range(40):
                    h = T.ray_cast(p, Vector((.137, .211, .968)))
                    if h[0] is None: break
                    n += 1; p = h[0] + Vector((.137, .211, .968)) * 1e-4
                if n % 2: ACH.append((f, 'CAMERA dentro de ' + o.name))
    if not TEM: continue
    c = D.objects['corpo']; v, t = malha(c, dg)
    if 'c' not in GR: GR['c'] = grupos(c, dg)
    g = GR['c']; naf = lambda *p: np.array([x.startswith(p) for x in g]) if len(g) == len(v) else np.zeros(len(v), bool)
    # olhos
    TC = BVHTree.FromPolygons(v.tolist(), t.tolist()); vis = []
    kb = c.data.shape_keys.key_blocks if c.data.shape_keys else {}; fecha = max([kb[k].value for k in ('eye-left-closure', 'eye-right-closure') if k in kb] or [0])
    cabeca_na_tela = False
    for lado in ('olhoE_piv', 'olhoD_piv'):
        pv = D.objects[lado].evaluated_get(dg).matrix_world; ce = pv.translation; d = (pv.to_3x3().normalized() @ Vector((0, -1, 0))); a = d.orthogonal().normalized(); b = d.cross(a); ok = 0
        for r_ in (0, 9, 16):
            for k in range(1 if r_ == 0 else 8): w = k * math.pi / 4; x = (d + (a * math.cos(w) + b * math.sin(w)) * math.tan(math.radians(r_))).normalized(); h = TC.ray_cast(ce + x * .0125, x, .03); ok += h[0] is None
        l = inv @ ce; vis.append(ok / 17); fr = -l.z; cabeca_na_tela |= fr > 0 and abs(l.x / fr) < s.camera.data.sensor_width / 2 / s.camera.data.lens and abs(l.y / fr) < s.camera.data.sensor_width / 2 / s.camera.data.lens * .5625 and d.dot((cam - ce).normalized()) > .1
    if cabeca_na_tela and fecha < .45 and min(vis) < .40: ACH.append((f, f'OLHO: iris {vis[0]:.0%}/{vis[1]:.0%} visivel (palpebra {fecha:.2f})'))
    # peças do corpo dentro do cenário
    P = {'mao/braco': naf('hand', 'lowerarm', 'index', 'middle', 'ring', 'pinky', 'thumb'), 'cabeca': naf('head')}; pts = {k: v[m] for k, m in P.items()}
    for n_ in ('sapatos', 'calca'):
        if n_ in D.objects and not D.objects[n_].hide_render: r = malha(D.objects[n_], dg); r and pts.__setitem__(n_, r[0])
    # só o que a câmera enxerga conta: ponto na frente da câmera e dentro do quadro
    kx = s.camera.data.sensor_width / 2 / s.camera.data.lens; Mi = np.array(inv)
    for k, p in list(pts.items()): q = p @ Mi[:3, :3].T + Mi[:3, 3]; z = -q[:, 2]; m = (z > .02) & (abs(q[:, 0]) < z * kx * 1.05) & (abs(q[:, 1]) < z * kx * .60); p = p[m]; pts[k] = p[:: max(1, len(p) // 1500)]
    for o in cen:
        if any(x in o.name.lower() for x in FOLGADO): continue
        b = np.array([o.matrix_world @ Vector(c_) for c_ in o.bound_box]); lo, hi = b.min(0), b.max(0); T = None
        for k, p in pts.items():
            m = np.all((p > lo + .004) & (p < hi - .004), axis=1)
            if m.sum() < 4: continue
            if T is None:
                r = malha(o, dg)
                if not r or len(r[1]) > 250000: T = 0
                else: T = BVHTree.FromPolygons(r[0].tolist(), r[1].tolist())
            if T == 0: continue
            den = 0; fundo = 0
            for x in p[m][:400]:
                n = 0; q = Vector(x); u = Vector((.137, .211, .968))
                for _ in range(24):
                    h = T.ray_cast(q, u)
                    if h[0] is None: break
                    n += 1; q = h[0] + u * 1e-4
                if n % 2: den += 1; fundo = max(fundo, T.find_nearest(Vector(x))[3] or 0)
            if den >= 4 and fundo > dict(calca=.030, sapatos=.0145).get(k, .0165): ACH.append((f, f'{k.upper()} {fundo * 1000:.0f} mm dentro de {o.name} ({den} pontos)'))
    # braço dentro do tronco
    tr = naf('spine', 'pelvis', 'thigh'); tt = t[tr[t].all(1)]
    if len(tt):
        T = BVHTree.FromPolygons(v.tolist(), tt.tolist()); den = 0; fu = 0; p = pts['mao/braco']
        for x in p[:900]:
            h = T.find_nearest(Vector(x), .09)
            if h[0] is not None and (Vector(x) - h[0]).dot(h[1]) < -.010 and abs((Vector(x) - h[0]).normalized().dot(h[1])) > .8: den += 1; fu = max(fu, h[3])
        if den > 6: ACH.append((f, f'BRACO {fu * 1000:.0f} mm dentro do corpo ({den} pontos)'))
import collections
J = collections.OrderedDict()
for f, m in ACH: J.setdefault(re.sub(r'\d+ mm|\(\d+ pontos\)|\d+%/\d+%|\d\.\d\d', '#', m), []).append((f, m))
for k, L in J.items(): print('FISCAL', nome, 'q' + ','.join(str(f) for f, _ in L), L[0][1])
print('FISCAL', nome, 'OK' if not J else f'{len(J)} achados', 'quadros', Q)
