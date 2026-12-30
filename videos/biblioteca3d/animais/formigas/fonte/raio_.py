"""cena direto de numpy para o motor RAIO (sem Blender). 1 unidade = 1 cm de verdade (o motor acha que é metro)"""
import numpy as np, struct, os, subprocess, math
from PIL import Image
BIN = os.path.expanduser('~/.local/share/raio'); LUTA = np.fromfile(BIN + '/bin/agx.lut', np.float32).reshape(48, 48, 48, 3)
def lin(h):
    a = np.array([((h >> s) & 255) / 255 for s in (16, 8, 0)]) if isinstance(h, int) else np.asarray(h, float); return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def srgb8(a): a = np.clip(a, 0, 1); return (np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055) * 255 + .5).astype(np.uint8)
def camera(o, alvo, giro=0., cima=(0, 0, 1)):
    o, alvo = np.asarray(o, float), np.asarray(alvo, float); z = o - alvo; z /= np.linalg.norm(z); x = np.cross(cima, z); x /= np.linalg.norm(x); y = np.cross(z, x); g = math.radians(giro); x, y = x * math.cos(g) + y * math.sin(g), y * math.cos(g) - x * math.sin(g); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, o; return M
def olhando(p, alvo): return camera(p, alvo, cima=(0, 0, 1) if abs(np.asarray(p, float)[2] - np.asarray(alvo, float)[2]) < .999 * np.linalg.norm(np.asarray(p, float) - np.asarray(alvo, float)) else (0, 1, 0))
def sol(az, el): a, e = math.radians(az), math.radians(el); return olhando([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)], [0, 0, 0])
class Cena:
    def __init__(s): s.tex = []; s.it = {}; s.mats = []; s.im = {}; s.objs = []; s.ator = []; s.fr = []; s.ceu = None; s.ajuste = '.35 0 0 0 0 0 .55 1'
    def textura(s, nome, a, srgb=1):
        if nome not in s.it:
            im = a if isinstance(a, Image.Image) else Image.open(a) if isinstance(a, str) else Image.fromarray(a); im = im.convert('RGBA'); s.tex.append((im.size, srgb, im.tobytes())); s.it[nome] = len(s.tex) - 1
        return s.it[nome]
    def mat(s, nome, cor=(1, 1, 1), asp=.8, metal=0, espec=.5, vern=0, vasp=.1, emi=(0, 0, 0), vel=0, tc=-1, ta=-1, tn=-1, tipo=0, uv=(1, 1, 0, 0), tc2=-1, fn=1):
        if nome not in s.im: s.mats.append([*cor, asp, metal, espec, vern, vasp, *emi, vel, tc, ta, tn, tipo, *uv, tc2, fn]); s.im[nome] = len(s.mats) - 1
        return s.im[nome]
    def obj(s, nome, mat, V, N, U, I, M=None): s.objs.append((nome, s.im[mat] if isinstance(mat, str) else mat, np.eye(4) if M is None else M, V, N, U, I)); return len(s.objs) - 1
    def vivo(s, nome, mat, nv, U, I): s.ator.append((nome, s.im[mat] if isinstance(mat, str) else mat, nv, np.asarray(U, np.float32), np.asarray(I, np.uint32))); return len(s.ator) - 1
    def grava(s, D):
        os.makedirs(D, exist_ok=True); info = []; pos = 0
        with open(D + '/ator.bin', 'wb') as f:
            for nm, m, nv, U, I in s.ator: assert len(U) == nv and I.max() < nv, nm; info.append((nm, m, nv, len(I), pos, pos + I.nbytes)); f.write(I.tobytes() + U.tobytes()); pos += I.nbytes + U.nbytes
            f.write(b'\0' * 16)
        open(D + '/fios.bin', 'wb').write(b'\0' * 16)
        with open(D + '/cena.raio', 'wb') as f:
            w = lambda *a: f.write(struct.pack('<' + 'i' * len(a), *a)); w(len(s.tex), len(s.mats), len(s.objs), len(info), 0, -1)
            for (a, b), g, by in s.tex: w(a, b, int(g)); f.write(by)
            f.write(np.array(s.mats, np.float32).tobytes())
            for nm, m, X, V, N, U, I in s.objs:
                f.write(nm.encode()[:47].ljust(48, b'\0')); w(m, len(V), len(I)); [f.write(np.ascontiguousarray(a, t).tobytes()) for a, t in ((X, np.float32), (V, np.float32), (N, np.float32), (U, np.float32), (I, np.uint32))]
            for nm, m, v, t, oi, ou in info: f.write(nm.encode().ljust(48, b'\0')); w(m, v, t, oi, ou, -1)
        if s.ceu is not None: h, w_, _ = s.ceu.shape; open(D + '/ceu.raio', 'wb').write(struct.pack('<ii', w_, h) + s.ceu.astype(np.float32).tobytes())
        open(D + '/ajuste.txt', 'w').write(s.ajuste)
        with open(D + '/mov.raio', 'wb') as f:
            f.write(struct.pack('<i', len(s.fr)))
            for q in s.fr:
                L = []
                for i, l in enumerate(q['luzes']): L += [i, {'area': 0, 'spot': 1, 'ponto': 2, 'sol': 3}[l['t']], l['w'], *l.get('cor', (1, 1, 1)), *np.asarray(l['M']).ravel(), l.get('a', 1), l.get('b', l.get('a', 1)), l.get('raio', .05), l.get('cone', 2.6), l.get('borda', .6), l.get('refl', 0)]
                c = q.get('ceu', (1, (1, 1, 1))); mo, so = q.get('mo', []), q.get('some', [])
                f.write(struct.pack('<5i', q['q'], len(q['luzes']), len(mo), len(so), 0) + np.array([*np.asarray(q['cam']).ravel(), q.get('lente', 35), 20.25, q.get('foco', 0), q.get('f', 0), q.get('expo', 0), 0, *np.eye(4).ravel(), c[0], *c[1], math.radians(q.get('giro', 0)), 2.4, 0, 0, 0, 0] + L, np.float32).tobytes())
                for i, X in mo: f.write(struct.pack('<i', i) + np.asarray(X, np.float32).tobytes())
                f.write(np.array(so, np.int32).tobytes())
    def quadro(s, D, q, malhas=(), **k):
        """malhas = [(V, N)] na ordem dos vivos"""
        s.fr.append(dict(q=q, **k)); os.makedirs(D, exist_ok=True)
        with open(f'{D}/q{q:05d}.bin', 'wb') as f:
            for (V, N), a in zip(malhas, s.ator): assert len(V) == a[2]; f.write(np.ascontiguousarray(V, np.float32).tobytes()); f.write(np.concatenate([np.clip(np.nan_to_num(N), -1, 1) * 127, np.zeros((len(N), 1))], 1).round().astype(np.int8).tobytes())
            f.write(b'\0' * 16)
def rende(D, S, q0, q1, w=540, h=960, passo=1, env={}):
    os.makedirs(S, exist_ok=True); r = subprocess.run([MOTOR, D, S, str(q0), str(q1), str(w), str(h), str(passo)], env={**os.environ, 'LD_LIBRARY_PATH': BIN + '/lib', 'MEMO': '1', 'MF': '3', **env}, capture_output=True, text=True); print(r.stdout[-900:], r.stderr[-900:], r.returncode); return r.returncode
MOTOR = BIN + '/bin/raio-avx512'
