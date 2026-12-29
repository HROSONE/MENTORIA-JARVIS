"""AS FÍSICAS DO VÍDEO: cada função devolve os grãos de uma cena (rodam fora do Blender, com numba): python3 fisicas.py nome pasta
No Blender: arroz.fisica('nome') carrega o resultado e roda de novo só se a função mudou."""
import sys, os, hashlib, inspect, json, numpy as np, math
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + '/../../biblioteca3d']
from formas import *
COZ, CRU = dict(comp=.0104, r=.00113, var=.15), dict(comp=.0069, r=.00095, var=.10)
F = {}
def fis(f): F[f.__name__] = f; return f
def pasta(): return os.environ.get('FISICA', '/tmp/claude-0/s/667494073717/scratchpad/arroz/fisica')
def chave(n):
    s = inspect.getsource(F[n]); t = f'{NIVEL}{RP}{COZ}{CRU}' + s + ''.join(inspect.getsource(v) for k, v in globals().items() if k.startswith('pose_') and k in s) + ''.join(chave(m) for m in F if m != n and f"le('{m}')" in s); return hashlib.md5(t.encode()).hexdigest()[:10]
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
    g = np.random.default_rng(3); m = Mundo(**COZ, passos=9, its=3, atrito=1.6, atrito_p=1.2, ar=5.0); n = 9800; m.poe(chuva(g, n, RP - .008, NIVEL - .022, NIVEL + .20), g.normal(size=(n, 3)) * [1, 1, .95]); m.plano(NIVEL - .026); m.torno([(RP + .002, 0), (RP + .002, .5)], .004); Q = m.roda(44); return {k: (v[-1:] if k in 'cu' else v) for k, v in Q.items()}
def pose_garfo1(t):
    """abertura: entra por baixo do arroz e sobe devagar (câmera lenta 3x)"""
    p = su([(0, (.030, -.004, NIVEL - .004)), (.10, (.006, -.004, NIVEL - .012)), (.22, (-.012, -.004, NIVEL - .010)), (.60, (-.010, -.004, NIVEL + .048)), (1.1, (-.008, -.004, NIVEL + .088)), (2.2, (-.006, -.004, NIVEL + .102))])(t); a = su([(0, 26), (.22, 12), (.6, 5), (1.0, 2), (1.5, -5), (2.2, -11)])(t); tr = .0011 * math.sin(t * 38) * su([(.75, 0), (.95, 1), (1.6, .8), (2.0, 0)])(t)
    return p + np.array([0, tr, 0]), giro((0, 1, 0), -a) @ giro((1, 0, 0), 8 * math.sin(t * 9) * su([(.8, 0), (1.1, 1), (2.2, .6)])(t))
def pose_afofa(t):
    a = t * 5.2; r = .012 + .062 * (.5 - .5 * math.cos(t * 1.55)); z = NIVEL - .012 + .017 * (.5 + .5 * math.sin(t * 13)); return np.array([r * math.cos(a), r * math.sin(a), z + (.06 if t > 2.55 else 0)]), giro(Z, math.degrees(a) + 90) @ giro((0, 1, 0), 28 * math.sin(t * 13 + .8))
@fis
def fofo():
    """o mesmo arroz depois de afofado com um garfo: grãos em pé, buraquinhos, superfície irregular"""
    from graos import Mundo
    A = le('panela_pronta'); m = Mundo(**COZ, passos=7, its=3, atrito=1.6, atrito_p=1.1, ar=3.0); m.poe(A['c'][0], A['u'][0]); m.plano(NIVEL - .026); m.torno([(RP + .002, 0), (RP + .002, .5)], .004); m.capsulas([((0, y, -.004), (0, y, .05), .0013) for y in (-.0135, -.0045, .0045, .0135)], pose_afofa); Q = m.roda(72); return {k: (v[-1:] if k in 'cu' else v) for k, v in Q.items()}
@fis
def abertura():
    from graos import Mundo
    A = le('fofo'); m = Mundo(**COZ, passos=6, its=3, atrito=1.2, atrito_p=.75, ar=.3); m.poe(A['c'][0], A['u'][0]); m.plano(NIVEL - .026); m.torno([(RP + .002, 0), (RP + .002, HP)], .004); m.capsulas(garfo_caps(), pose_garfo1); return m.roda(144, fps=72)
P_MONTE = [(0, .054), (.016, .052), (.033, .043), (.050, .025), (.064, .004)]                      # recheio escondido do montinho no prato
@fis
def prato():
    """montinho de arroz solto no prato raso: grãos caem em volta de um recheio escondido"""
    from graos import Mundo
    g = np.random.default_rng(8); n = 4600; m = Mundo(**COZ, passos=8, its=4, atrito=3.0, atrito_p=3.0, ar=9.0); a = g.uniform(0, 6.283, n); d = .072 * np.sqrt(g.random(n)); R_, H_ = np.array(P_MONTE).T; h = np.interp(d, R_, H_); c = g.integers(0, 3, n); U = g.normal(size=(n, 3)) * [1, 1, .45]
    m.poe(np.stack([d * np.cos(a), d * np.sin(a), h + .0035 + .0036 * c], 1), U); m.torno(P_PRATO, .003); m.torno(P_MONTE, .003); Q = m.roda(26); return {k: (v[-1:] if k in 'cu' else v) for k, v in Q.items()}
T_FACA = (4.55, 6.0)                                                                           # b08: a faca passa por cima da xícara
def pose_faca_x(t): u = max(0., min(1., (t - T_FACA[0]) / (T_FACA[1] - T_FACA[0]))); e = u * u * (3 - 2 * u); return np.array([-.075 + .150 * e, 0, .0800]), np.eye(3)
@fis
def xicara():
    """arroz cru caindo na xícara até sobrar; a faca nivela. Fundo falso em z = .046 (a xícara é opaca)"""
    from graos import Mundo
    g = np.random.default_rng(12); n = 3900; m = Mundo(**CRU, passos=11, its=3, atrito=.95, atrito_p=.8, ar=.4); a = g.uniform(0, 6.283, n); d = .0085 * np.sqrt(g.random(n)); m.poe(np.stack([d * np.cos(a), d * np.sin(a), g.uniform(.235, .262, n)], 1), g.normal(size=(n, 3)) * [.5, .5, 1], nasce=np.sort(g.uniform(.15, 3.5, n)), v=(0, 0, -1.3)); m.torno([(0, .050), (.037, .050)], .014); m.torno([(.0375, .030), (.0395, .046), (.0412, .058), (.0422, .078)], .0036); m.plano(0); m.capsulas([((0, -.07, .0012), (0, .07, .0012), .0012), ((-.0004, -.07, .012), (-.0004, .07, .012), .0012), ((-.0008, -.07, .026), (-.0008, .07, .026), .0012)], pose_faca_x); return m.roda(210)
P_PILHA = [(0, .030), (.014, .028), (.030, .019), (.046, .008), (.056, 0)]
@fis
def monte_cru():
    """montinho de arroz cru na mesa"""
    from graos import Mundo
    g = np.random.default_rng(5); n = 4200; m = Mundo(**CRU, passos=8, its=4, atrito=2.4, atrito_p=2.4, ar=8.0); a = g.uniform(0, 6.283, n); d = .064 * np.sqrt(g.random(n)); R_, H_ = np.array(P_PILHA).T; h = np.interp(d, R_, H_, right=0); m.poe(np.stack([d * np.cos(a), d * np.sin(a), h + .002 + .0026 * g.integers(0, 3, n) * (d < .056)], 1), g.normal(size=(n, 3)) * [1, 1, .4]); m.plano(0); m.torno(P_PILHA, .002); Q = m.roda(26); return {k: (v[-1:] if k in 'cu' else v) for k, v in Q.items()}
FAT = .026                                                                                    # espessura da fatia de arroz na panela cortada ao meio (y de 0 a FAT)
@fis
def corte_cru():
    """arroz cru assentado na panela cortada: só a fatia da frente"""
    from graos import Mundo
    g = np.random.default_rng(21); n = 5200; m = Mundo(**CRU, passos=7, its=3, atrito=.9, atrito_p=.6, ar=2.0); m.poe(np.stack([g.uniform(-.082, .082, n), g.uniform(.003, FAT - .003, n), g.uniform(FP + .004, FP + .16, n)], 1), g.normal(size=(n, 3)) * [1, .7, .7]); m.torno([(0, FP), (RP * .90, FP), (RP * .965, .0115), (RP, .022), (RP, .3)], .004); R = 6.0; m.capsulas([((-1, -R, .03), (1, -R, .03), R), ((-1, FAT + R, .03), (1, FAT + R, .03), R)]); Q = m.roda(40); return {k: (v[-1:] if k in 'cu' else v) for k, v in Q.items()}
PIVO = np.array([.030, -.078, .185])                                                          # a colher de pau gira apoiada neste ponto do ar (mão), acima da borda
def pose_pau(t):
    """colher de pau mexendo em roda, devagar, com pequenas idas ao meio"""
    a = 1.2 + t * 2.5; r = .034 + .009 * math.sin(t * 1.9); c = np.array([r * math.cos(a), r * math.sin(a) * .92, FP + .0135]); X = PIVO - c; X = X / np.linalg.norm(X); v = np.array([-math.sin(a), math.cos(a), 0]); n = v - X * (v @ X); n /= np.linalg.norm(n); y = np.cross(n, X); return c, np.stack([X, y, n], 1)
PA = [((-.026 * math.sqrt(1 - (y / .042) ** 2) - .001, y, .001), (.030 * math.sqrt(1 - (y / .042) ** 2), y, .001), .0052) for y in (-.037, -.030, -.022, -.0145, -.007, 0, .007, .0145, .022, .030, .037)] + [((.025, 0, .003), (.20, 0, .006), .0075)]
@fis
def cascata():
    """arroz cru caindo da xícara no meio da panela"""
    from graos import Mundo
    g = np.random.default_rng(31); n = 6200; m = Mundo(**CRU, passos=8, its=3, atrito=.8, atrito_p=.5, ar=.4); m.poe(np.stack([g.normal(0, .010, n), g.normal(0, .007, n), g.uniform(.235, .262, n)], 1), g.normal(size=(n, 3)), nasce=np.sort(g.uniform(.02, 2.7, n)), v=(-.10, 0, -.75)); m.torno([(0, FP), (RP * .90, FP), (RP * .965, .0115), (RP, .022), (RP, HP)], .004); m.plano(FP); return m.roda(100)
@fis
def mexe():
    """arroz sendo mexido com a colher de pau no fundo da panela"""
    from graos import Mundo
    A = le('cascata'); m = Mundo(**CRU, passos=8, its=3, atrito=.55, atrito_p=.35, ar=1.2); c = A['c'][-1]; ok = np.hypot(c[:, 0], c[:, 1]) < RP; m.poe(c[ok] + [0, 0, .001], A['u'][-1][ok]); m.torno([(0, FP), (RP * .90, FP), (RP * .965, .0115), (RP, .022), (RP, HP)], .004); m.plano(FP); m.capsulas(PA, pose_pau); Q = m.roda(216); r = np.hypot(Q['c'][..., 0], Q['c'][..., 1]).max(0); ok = (r < RP + .0005) & (Q['c'][..., 2].min(0) > 0); print('mexe: grãos dentro', ok.sum(), 'de', len(ok)); return dict(c=Q['c'][:, ok], u=Q['u'][:, ok], L=Q['L'][ok])
if __name__ == '__main__': os.environ['FISICA'] = sys.argv[2] if len(sys.argv) > 2 else pasta(); roda(sys.argv[1])
