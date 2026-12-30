import numpy as np, json, struct, io
from PIL import Image
def abre(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def ac(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0); d = np.dtype(t)
        if st and st != d.itemsize * c: r = np.stack([np.frombuffer(B, d, c, o + k * st) for k in range(a['count'])])
        else: r = np.frombuffer(B, d, a['count'] * c, o).reshape(a['count'], c)
        return r
    def img(i): v = j['bufferViews'][j['images'][i]['bufferView']]; o = v.get('byteOffset', 0); return Image.open(io.BytesIO(B[o:o + v['byteLength']]))
    return j, ac, img
