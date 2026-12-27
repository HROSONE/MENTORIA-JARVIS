"""SOMBRA PRÓPRIA do personagem (pálpebra, orelha, narina, gola, axila, entre os dedos): mede, em repouso, quanto do céu cada vértice enxerga (até 14 cm) e grava <nome>.ao.
blender -b --python sombra_propria.py -- a.glb b.glb   ·   formato: por malha/primitiva do GLB, na ordem do arquivo, 1 byte por vértice (JSON com os tamanhos no começo)"""
import sys, json, struct, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
TIPO = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; N = 56
G = [(math.sqrt((i + .5) / N), i * 2.399963) for i in range(N)]; HEM = [(r * math.cos(a), r * math.sin(a), math.sqrt(1 - r * r)) for r, a in G]
for f in sys.argv[sys.argv.index('--') + 1:]:
    b = open(f, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
    def ac(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; t = np.dtype(TIPO[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride')
        return np.ndarray((a['count'], k), t, B, o, (st, t.itemsize)).copy() if st and st != t.itemsize * k else np.frombuffer(B, t, a['count'] * k, o).reshape(-1, k)
    PR = [(mi, pi, J['materials'][p['material']]['name'], ac(p['attributes']['POSITION']), ac(p['attributes']['NORMAL']), ac(p['indices']).reshape(-1, 3)) for mi, m in enumerate(J['meshes']) for pi, p in enumerate(m['primitives'])]
    V, T, base = [], [], 0
    for _, _, nome, P, _, I in PR:
        if nome in ('cabelo', 'cilios', 'sobrancelha', 'dentes', 'lingua'): continue
        V.append(P); T.append(I.astype('i8') + base); base += len(P)
    bv = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(T).tolist(), all_triangles=True); cab, out = [], []
    for mi, pi, nome, P, No, I in PR:
        a = np.full(len(P), 255, 'u1')
        if nome in ('pele', 'roupa', 'olho', 'sapato', 'sapatos'):
            for i, (p, q) in enumerate(zip(P, No)):
                z = Vector(q.tolist()); 
                if z.length < .5: continue
                z.normalize(); x = z.orthogonal().normalized(); y = z.cross(x); o = Vector(p.tolist()) + z * .0012; s = 0.
                for hx, hy, hz in HEM:
                    h = bv.ray_cast(o, x * hx + y * hy + z * hz, .14)[3]; s += 1. if h is None else min(1., (h / .14) ** .8) * .9
                a[i] = int(255 * s / N)
        cab.append([nome, len(P)]); out.append(a.tobytes())
    h = json.dumps(cab).encode(); open(f[:-4] + '.ao', 'wb').write(struct.pack('<I', len(h)) + h + b''.join(out)); print('AO', f.split('/')[-1], [(c[0], c[1], int(np.frombuffer(o, 'u1').mean())) for c, o in zip(cab, out)], flush=True)
