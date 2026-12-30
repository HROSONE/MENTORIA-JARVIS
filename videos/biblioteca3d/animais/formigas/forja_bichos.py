"""Bichos escaneados (Sketchfab, CC0) e a esponja (CC BY) da fase das formigas: escala em cm, frente em +z, pés em y = 0.
Uso: python3 -I forja_bichos.py PASTA_GLB PASTA_TEMP && node forja_bichos.mjs CAMINHO/meshoptimizer/index.js PASTA_TEMP
Endereços dos modelos: README.md desta pasta."""
import json, struct, io, sys, os, numpy as np
from PIL import Image, ImageEnhance
CT = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def le(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); c = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride') or t.itemsize * c
        return np.frombuffer(B, t, a['count'] * c, o).reshape(-1, c) if s == t.itemsize * c else np.stack([np.frombuffer(B, t, c, o + k * s) for k in range(a['count'])])
    def img(i): v = j['bufferViews'][j['images'][i]['bufferView']]; o = v.get('byteOffset', 0); return Image.open(io.BytesIO(B[o:o + v['byteLength']])).convert('RGB')
    def mat(n):
        if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
        T = np.eye(4); T[:3, 3] = n.get('translation', [0, 0, 0]); x, y, z, w = n.get('rotation', [0, 0, 0, 1]); R = np.eye(4); R[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
        return T @ R @ np.diag(list(n.get('scale', [1, 1, 1])) + [1])
    out = []
    def anda(i, M):
        n = j['nodes'][i]; M = M @ mat(n)
        for p in j['meshes'][n['mesh']]['primitives'] if 'mesh' in n else []:
            V = acc(p['attributes']['POSITION']); tx = j['materials'][p['material']]['pbrMetallicRoughness'].get('baseColorTexture'); out.append(((np.c_[V, np.ones(len(V))] @ M.T)[:, :3], acc(p['attributes']['TEXCOORD_0']).astype(np.float32), acc(p['indices']).reshape(-1).astype(np.uint32), j['textures'][tx['index']]['source']))
        for c in n.get('children', []): anda(c, M)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: anda(r, np.eye(4))
    k = max(out, key=lambda p: len(p[2]))[3]; P = [p for p in out if p[3] == k]; b = 0; I = []
    for p in P: I.append(p[2] + b); b += len(p[0])
    return np.concatenate([p[0] for p in P]), np.concatenate([p[1] for p in P]), np.concatenate(I), img(k)
# nome: (escala em cm, giro em y para a frente ficar em +z, filtro de vértices)
Q = {'besouro': (2.75, 90, lambda V: np.abs(V[:, 2] - np.median(V[:, 2])) < 1.15), 'lagartixa': (2.05, 90, None), 'grilo': (1.15, 90, None), 'joaninha': (.62, -90, None), 'esponja': (215, 0, None)}
SAI = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jogo/real/'); os.makedirs(sys.argv[2], exist_ok=True)
for n, (e, g, fil) in Q.items():
    V, U, I, im = le(f'{sys.argv[1]}/{n}.glb')
    if fil is not None: ok = fil(V); T = I.reshape(-1, 3); I = T[ok[T].all(1)].reshape(-1)
    a = np.radians(g); u = V[np.unique(I)]; c = (u.max(0) + u.min(0)) / 2; V = (V - [c[0], u[:, 1].min(), c[2]]) * e; V = np.stack([V[:, 0] * np.cos(a) + V[:, 2] * np.sin(a), V[:, 1], -V[:, 0] * np.sin(a) + V[:, 2] * np.cos(a)], 1)
    if n == 'joaninha':                                                                            # a espécie escaneada é creme; aqui ela fica vermelha, como a joaninha comum
        A = np.asarray(im).astype(float) / 255; l = A.max(2, keepdims=True); k = np.clip((l - .28) * 3.2, 0, 1); im = Image.fromarray((np.clip(A * (1 - k) + k * l * [1.12, .20, .10], 0, 1) * 255).astype(np.uint8))
    if n in ('lagartixa', 'grilo'):                                                                 # a textura destes vem em milhares de retalhos: a cor vai para os pontos da malha
        A = np.asarray(im).astype(float); h, w = A.shape[:2]; C = A[(U[:, 1] % 1 * (h - 1)).astype(int), (U[:, 0] % 1 * (w - 1)).astype(int)] * (1.3 if n == 'grilo' else 1); np.clip(C, 0, 255).astype(np.uint8).tofile(f'{sys.argv[2]}/{n}.c')
    im = im.resize((512, 512) if n in ('esponja', 'joaninha', 'grilo') else (1024, 1024), Image.LANCZOS); im = ImageEnhance.Brightness(im).enhance({'besouro': 1.25, 'grilo': 1.3}.get(n, 1))
    if n not in ('lagartixa', 'grilo'): im.save(f'{SAI}b_{n}.webp', quality=82, method=4)
    V.astype(np.float32).tofile(f'{sys.argv[2]}/{n}.v'); U.astype(np.float32).tofile(f'{sys.argv[2]}/{n}.u'); I.astype(np.uint32).tofile(f'{sys.argv[2]}/{n}.i'); print(n, len(I) // 3, 'tam cm', np.ptp(V[np.unique(I)], 0).round(1))
