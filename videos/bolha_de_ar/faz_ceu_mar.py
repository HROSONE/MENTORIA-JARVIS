"""céu visto debaixo d'água: claro em cima, azul no horizonte, fundo escuro (Radiance .hdr) -> blender/tex/mar.hdr"""
import numpy as np, os
O = os.path.dirname(os.path.abspath(__file__)) + '/blender/tex/'
def salva(f, a):
    m = a.max(2); e = np.ceil(np.log2(np.maximum(m, 1e-9))).astype(int); k = 256 / 2. ** e; b = np.concatenate([np.clip(a * k[..., None], 0, 255), (e + 128)[..., None]], 2).astype(np.uint8)
    w = a.shape[1]; L = []
    for y in range(a.shape[0]):                                                              # linha no formato RLE (é o que o RAIO lê)
        L.append(bytes([2, 2, w >> 8, w & 255])); [L.append(bytes([min(128, w - x)]) + b[y, x:x + 128, c].tobytes()) for c in range(4) for x in range(0, w, 128)]
    open(f, 'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n' % a.shape[:2] + b''.join(L))
H, W = 512, 1024; z = np.sin(np.linspace(np.pi / 2, -np.pi / 2, H)); P = [(-1, (.010, .080, .160)), (-.35, (.014, .125, .245)), (0, (.022, .200, .370)), (.30, (.045, .390, .640)), (.70, (.20, .85, 1.15)), (1, (.60, 1.45, 1.7))]
g = np.stack([np.interp(z, [p[0] for p in P], [p[1][k] for p in P]) for k in range(3)], 1); salva(O + 'mar.hdr', np.repeat(g[:, None], W, 1).astype(np.float32))
P = [(-1, (.010, .030, .070)), (0, (.016, .060, .140)), (1, (.010, .030, .080))]; g = np.stack([np.interp(z, [p[0] for p in P], [p[1][k] for p in P]) for k in range(3)], 1); salva(O + 'espaco.hdr', np.repeat(g[:, None], W, 1).astype(np.float32))
