# Prepara os bichos da batalha do escorpião (Blender 4.2): python só nosso, lendo os GLB baixados do Sketchfab (ver CREDITOS.md).
# uso: blender -b --python preparar.py -- <rato|lacraia> <entrada.glb> <saida.glb>   (escorpiao, aranha e louva são os GLB originais; bichos.js alisa na hora)
import bpy, sys, math
import numpy as np
from mathutils import Vector
qual, ENT, SAI = sys.argv[sys.argv.index('--') + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ENT)
malhas = [o for o in bpy.data.objects if o.type == 'MESH']
def ativar(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def coords(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def gravar(o, P): o.data.vertices.foreach_set('co', P.ravel()); o.data.update()
def soltar():   # aplica a transformação do mundo e tira os pais
    for o in malhas: mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; ativar(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in [x for x in bpy.data.objects if x.type != 'MESH']: bpy.data.objects.remove(o)
def armadura(ossos):   # ossos: nome -> (pai, cabeça, ponta) em espaço glTF (x, y cima, z)
    b = lambda p: Vector((p[0], -p[2], p[1])); ad = bpy.data.armatures.new('rig'); a = bpy.data.objects.new('rig', ad); bpy.context.collection.objects.link(a); ativar(a); bpy.ops.object.mode_set(mode='EDIT')
    for n, (pai, h, t) in ossos.items():
        e = ad.edit_bones.new(n); e.head = b(h); e.tail = b(t); e.roll = 0
        if pai: e.parent = ad.edit_bones[pai]
    bpy.ops.object.mode_set(mode='OBJECT'); return a
def exportar(): bpy.ops.export_scene.gltf(filepath=SAI, export_format='GLB', export_skins=True, export_animations=False, export_image_format='JPEG', export_jpeg_quality=90, export_yup=True); print('OK', SAI)

if qual == 'rato':
    soltar(); pele = max((o for o in malhas if 'skin' in (o.data.materials[0].name if o.data.materials else '')), key=lambda o: len(o.data.vertices)); resto = [o for o in malhas if o is not pele]
    P = coords(pele); x = P[:, 0].copy(); k = x > 0.92                         # rato-gafanhoto: cauda curta e grossa
    cz = np.interp(x, [0.9, 1.1, 1.3, 1.5, 1.7, 1.9, 2.1, 2.3, 2.5, 2.7, 2.9, 3.15], [0.42, 0.33, 0.235, 0.24, 0.29, 0.365, 0.48, 0.58, 0.625, 0.59, 0.495, 0.37])
    e = 1 + 0.75 * np.clip((x - 0.92) / 0.5, 0, 1); novo = np.interp(x, [0.92, 3.15], [0.92, 1.95]); cn = np.interp(novo, [0.92, 1.2, 1.5, 1.95], [0.42, 0.25, 0.17, 0.14])
    P[k, 2] = cn[k] + (P[k, 2] - cz[k]) * e[k]; P[k, 1] *= e[k]; P[k, 0] = novo[k]; gravar(pele, P)
    for o in resto:
        if len(o.data.vertices) > 4000: ativar(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = 0.12; bpy.ops.object.modifier_apply(modifier='d')
    J = {'raiz': (None, (0.62, 0.55, 0), (0.30, 0.74, 0)), 'coluna1': ('raiz', (0.30, 0.74, 0), (-0.18, 0.84, 0)), 'coluna2': ('coluna1', (-0.18, 0.84, 0), (-0.68, 0.84, 0)), 'pescoco': ('coluna2', (-0.68, 0.84, 0), (-0.98, 0.95, 0)), 'cabeca': ('pescoco', (-0.98, 0.95, 0), (-1.58, 0.94, 0)), 'boca': ('cabeca', (-1.08, 0.84, 0), (-1.46, 0.82, 0))}
    for s, n in ((1, 'E'), (-1, 'D')):
        J.update({f'ombro{n}': ('coluna2', (-0.70, 0.66, s * .16), (-0.62, 0.40, s * .25)), f'braco{n}': (f'ombro{n}', (-0.62, 0.40, s * .25), (-0.76, 0.13, s * .20)), f'mao{n}': (f'braco{n}', (-0.76, 0.13, s * .20), (-0.97, 0.03, s * .18)),
                  f'coxa{n}': ('raiz', (0.42, 0.60, s * .22), (0.16, 0.36, s * .42)), f'perna{n}': (f'coxa{n}', (0.16, 0.36, s * .42), (0.46, 0.13, s * .30)), f'pe{n}': (f'perna{n}', (0.46, 0.13, s * .30), (0.0, 0.03, s * .29)), f'orelha{n}': ('cabeca', (-0.92, 1.12, s * .20), (-0.80, 1.36, s * .36))})
    tx = np.linspace(0.80, 1.95, 7); th = np.interp(tx, [0.8, 0.92, 1.2, 1.5, 1.95], [0.47, 0.42, 0.25, 0.17, 0.14])
    for i in range(6): J[f'cauda{i}'] = ('raiz' if i == 0 else f'cauda{i-1}', (tx[i], th[i], 0), (tx[i + 1], th[i + 1], 0))
    a = armadura(J); ativar(pele); a.select_set(True); bpy.context.view_layer.objects.active = a; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    sem = sum(1 for v in pele.data.vertices if not v.groups); print('sem peso', sem)
    for o in resto:
        g = o.vertex_groups.new(name='cabeca'); g.add(range(len(o.data.vertices)), 1.0, 'REPLACE'); o.parent = a; m = o.modifiers.new('a', 'ARMATURE'); m.object = a
    exportar()
elif qual == 'lacraia':
    soltar(); malhas = sorted(malhas, key=lambda o: len(o.data.vertices)); bpy.data.objects.remove(malhas[0]); malhas = malhas[1:]
    ativar(malhas[0]); [o.select_set(True) for o in malhas]; bpy.ops.object.join(); o = bpy.context.object
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
    ps = sorted([x for x in bpy.data.objects if x.type == 'MESH'], key=lambda x: -len(x.data.vertices)); inf = [(len(p.data.vertices), coords(p).min(0).round(2).tolist(), coords(p).max(0).round(2).tolist()) for p in ps[:6]]; print('PARTES', inf)
    corpo = max(ps[:4], key=lambda p: np.ptp(coords(p)[:, 0])); [bpy.data.objects.remove(p) for p in ps if p is not corpo]; o = corpo; ativar(o)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, 60000 / max(1, len(o.data.polygons))); bpy.ops.object.modifier_apply(modifier='d'); P = coords(o)     # blender: x, y=-z, z=cima
    xs = np.linspace(P[:, 0].min(), P[:, 0].max(), 61); C = []
    for i in range(60):
        q = P[(P[:, 0] >= xs[i]) & (P[:, 0] < xs[i + 1])]
        if len(q) < 12: C.append([np.nan] * 3); continue
        yy = q[:, 1]; h, e = np.histogram(yy, 40, weights=np.clip(q[:, 2] - np.percentile(q[:, 2], 40), 0, None) + 1e-6); c = (e[np.argmax(np.convolve(h, np.ones(5), 'same'))] + e[1]- e[0]); n = q[np.abs(yy - c) < 0.22]; C.append([(xs[i] + xs[i + 1]) / 2, np.median(n[:, 1]) if len(n) else c, np.median(n[:, 2]) if len(n) else 0])
    C = np.array(C); C = C[~np.isnan(C[:, 0])]; f = lambda k: np.polynomial.Polynomial.fit(C[:, 0], C[:, k], 9 if k == 1 else 5); fy, fz = f(1), f(2); X = np.linspace(C[0, 0], C[-1, 0], 600); L = np.stack([X, fy(X), fz(X)], 1); T = np.gradient(L, axis=0); T[:, 2] = 0; ds = np.linalg.norm(np.diff(L[:, :2], axis=0), axis=1); s = np.r_[0, np.cumsum(ds)]; T /= np.linalg.norm(T, axis=1)[:, None]
    from mathutils.kdtree import KDTree
    kd = KDTree(600); [kd.insert((*l[:2], 0), i) for i, l in enumerate(L)]; kd.balance(); I = np.array([kd.find((p[0], p[1], 0))[1] for p in P]); d = P - L[I]; ao = (d * T[I]).sum(1); lat = d[:, 0] * -T[I][:, 1] + d[:, 1] * T[I][:, 0]; S = s[I] + ao; Q = np.stack([S, lat, d[:, 2]], 1); Q[:, 2] -= np.percentile(Q[:, 2], 1); Q *= 10 / s[-1]; print('COMPR', s[-1], 'lat', np.percentile(np.abs(Q[:, 1]), [50, 90, 99]).round(2), 'alt', Q[:, 2].max().round(2)); gravar(o, Q)
    N = 22; J = {'raiz': (None, (5, 0.2, 0), (5.3, 0.2, 0))}
    for i in range(N): J[f'c{i}'] = ('raiz', (10 * i / N, 0.2, 0), (10 * (i + 1) / N, 0.2, 0))
    lw = 0.24
    for i in range(1, N):
        for sg, n in ((1, 'E'), (-1, 'D')): J[f'p{n}{i}'] = (f'c{i}', (10 * (i + 0.5) / N, 0.15, sg * lw), (10 * (i + 0.5) / N, 0.05, sg * 0.9))
    a = armadura(J); vg = {n: o.vertex_groups.new(name=n) for n in J}; o.parent = a; md = o.modifiers.new('a', 'ARMATURE'); md.object = a
    for v, (S_, l, h) in enumerate(Q):
        u = np.clip(S_ / 10 * N - 0.5, 0, N - 1.001); i = int(u); w = u - i; pl = float(np.clip((abs(l) - lw) / 0.10, 0, 1)); j = int(np.clip(round(u), 1, N - 1))
        if S_ < 0.35 or S_ > 9.75: pl = 0
        if pl < 1: vg[f'c{i}'].add([v], (1 - w) * (1 - pl), 'ADD'); vg[f'c{i+1}'].add([v], w * (1 - pl), 'ADD')
        if pl > 0: vg[f"p{'E' if l < 0 else 'D'}{j}"].add([v], pl, 'ADD')
    exportar()
