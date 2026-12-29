"""AS FÍSICAS DO VÍDEO: cada função devolve os grãos de uma cena (rodam fora do Blender, com numba): python3 fisicas.py nome pasta
No Blender: arroz.fisica('nome') carrega o resultado e roda de novo só se a função mudou."""
import sys, os, hashlib, inspect, json, numpy as np, math
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + '/../../biblioteca3d']
from formas import *
COZ, CRU = dict(comp=.0098, r=.00138), dict(comp=.0071, r=.00100)
F = {}
def fis(f): F[f.__name__] = f; return f
def pasta(): return os.environ.get('FISICA', '/tmp/claude-0/s/667494073717/scratchpad/arroz/fisica')
def chave(n):
    s = inspect.getsource(F[n]); t = f'{NIVEL}{RP}' + s + ''.join(inspect.getsource(v) for k, v in globals().items() if k.startswith('pose_') and k in s) + ''.join(chave(m) for m in F if m != n and f"le('{m}')" in s); return hashlib.md5(t.encode()).hexdigest()[:10]
def le(n):
    f = f'{pasta()}/{n}_{chave(n)}.npz'
    if not os.path.exists(f): roda(n)
    return dict(np.load(f))
def roda(n):
    os.makedirs(pasta(), exist_ok=True); Q = F[n](); f = f'{pasta()}/{n}_{chave(n)}.npz'; np.savez(f + '.tmp.npz', **Q); os.replace(f + '.tmp.npz', f); print('FISICA', n, Q['c'].shape, flush=True)
def chuva(g, n, r, z0, z1): a = g.uniform(0, 6.283, n); d = r * np.sqrt(g.random(n)); return np.stack([d * np.cos(a), d * np.sin(a), g.uniform(z0, z1, n)], 1)
@fis
def panela_pronta():
    """arroz pronto assentado na panela: só a camada de cima (fundo falso), superfície fofa"""
    from graos import Mundo
    g = np.random.default_rng(3); m = Mundo(**COZ, passos=9, its=4, atrito=.9, atrito_p=.8, ar=1.2); n = 7600; m.poe(chuva(g, n, RP - .008, NIVEL - .022, NIVEL + .20)); m.plano(NIVEL - .026); m.torno([(RP + .002, 0), (RP + .002, .5)], .004); Q = m.roda(34); return {k: (v[-1:] if k in 'cu' else v) for k, v in Q.items()}
def pose_garfo1(t):
    """abertura: entra por baixo do arroz e sobe devagar (câmera lenta 3x)"""
    p = su([(0, (.030, -.004, NIVEL - .004)), (.10, (.006, -.004, NIVEL - .012)), (.22, (-.012, -.004, NIVEL - .010)), (.60, (-.010, -.004, NIVEL + .048)), (1.1, (-.008, -.004, NIVEL + .088)), (2.2, (-.006, -.004, NIVEL + .102))])(t); a = su([(0, 26), (.22, 12), (.6, 5), (1.0, 2), (1.5, -5), (2.2, -11)])(t); tr = .0011 * math.sin(t * 38) * su([(.75, 0), (.95, 1), (1.6, .8), (2.0, 0)])(t)
    return p + np.array([0, tr, 0]), giro((0, 1, 0), -a) @ giro((1, 0, 0), 8 * math.sin(t * 9) * su([(.8, 0), (1.1, 1), (2.2, .6)])(t))
@fis
def abertura():
    from graos import Mundo
    A = le('panela_pronta'); m = Mundo(**COZ, passos=6, its=4, atrito=.95, atrito_p=.75, ar=.3); m.poe(A['c'][0], A['u'][0]); m.plano(NIVEL - .026); m.torno([(RP + .002, 0), (RP + .002, HP)], .004); m.capsulas(garfo_caps(), pose_garfo1); return m.roda(144, fps=72)
if __name__ == '__main__': os.environ['FISICA'] = sys.argv[2] if len(sys.argv) > 2 else pasta(); roda(sys.argv[1])
