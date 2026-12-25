"""Camiseta já simulada, em arquivo pequeno: vai junto no projeto e o Colab não gasta placa simulando de novo.
pano_leve.py aperta cena.pc2 cena.pano   |   pano_leve.py solta cena.pano cena.pc2       (erro máximo de 0,02 mm)"""
import sys, struct, lzma, numpy as np
CAB = '<12siiffi'
def aperta(pc2, leve):
    b = open(pc2, 'rb').read(); _, versao, n, ini, passo, q = struct.unpack(CAB, b[:32]); X = np.frombuffer(b, '<f4', offset=32, count=n * q * 3).reshape(q, n, 3); mi = X.min((0, 1)); es = float((X.max((0, 1)) - mi).max()) / 65000
    I = np.rint((X - mi) / es).astype(np.int32); D = I.copy(); D[1] = I[1] - I[0]; D[2:] = I[2:] - 2 * I[1:-1] + I[:-2]; D[:, 1:] = D[:, 1:] - D[:, :-1].copy()                     # só o que foge do movimento esperado, e só a diferença para o ponto vizinho
    z = ((D << 1) ^ (D >> 31)).astype(np.uint32).transpose(2, 0, 1); assert z.max() < 1 << 24; corpo = b''.join(((z >> (8 * k)) & 255).astype(np.uint8).tobytes() for k in range(3))
    open(leve, 'wb').write(b'PANO1' + struct.pack('<iifffff', n, q, ini, passo, *mi.astype(float)[:3]) + struct.pack('<d', es) + lzma.compress(corpo, preset=9 | lzma.PRESET_EXTREME))
def solta(leve, pc2):
    b = open(leve, 'rb').read(); assert b[:5] == b'PANO1'; n, q, ini, passo, mx, my, mz = struct.unpack('<iifffff', b[5:33]); es, = struct.unpack('<d', b[33:41]); c = np.frombuffer(lzma.decompress(b[41:]), np.uint8).reshape(3, 3, q, n).astype(np.uint32)
    z = c[0] | c[1] << 8 | c[2] << 16; D = ((z >> 1).astype(np.int32) ^ -(z & 1).astype(np.int32)).transpose(1, 2, 0); D = np.cumsum(D, 1); I = D.copy(); I[1] = D[1] + I[0]
    for f in range(2, q): I[f] = D[f] + 2 * I[f - 1] - I[f - 2]
    X = (I * es + np.array([mx, my, mz])).astype('<f4'); open(pc2, 'wb').write(struct.pack(CAB, b'POINTCACHE2\0', 1, n, ini, passo, q) + X.tobytes())
if __name__ == '__main__': {'aperta': aperta, 'solta': solta}[sys.argv[1]](sys.argv[2], sys.argv[3])
