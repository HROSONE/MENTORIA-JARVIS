"""PANELA CORTADA AO MEIO (plano y = 0, nós olhamos de -y): arroz que incha, água, bolhas, vapor abrindo caminho."""
from base_a import *
from liquido import *
Y0 = .0
class Cama:
    """fatia de arroz: esc(t, z01) -> (quanto subiu 1..e, comprimento, grossura) em relação ao cru. mexe(c, t) = deslocamento extra"""
    def __init__(s, nome, N, P, inch, tipo='cozido', cor='cozido', mexe=None, corta=None):
        Q = fisica('corte_cru'); c = Q['c'][0].astype(float); ok = (np.abs(c[:, 0]) < RP) & (c[:, 1] > -.001) & (c[:, 1] < FI.FAT + .002) & (c[:, 2] > FP) & ~((np.abs(Q['u'][0][:, 2]) > .6) & (c[:, 2] < FP + .0065)); ix = np.where(ok if corta is None else ok & corta(c))[0]; s.c, U, L = c[ix], Q['u'][:, ix], Q['L'][ix]; me, PV = _m(nome, len(ix), tipo, cor); s.o = q.obj(nome, me); s.o['viva'] = 1; M = quat(U, 1)[0]; g = np.random.default_rng(4); gr = g.normal(1, .06, len(ix)).clip(.85, 1.15); z1 = ((s.c[:, 2] - FP) / .022).clip(0, 1); k0 = .60 if tipo == 'cozido' else 1.0; s.P = np.array(P); ult = [None]
        def f(fr):
            t = fr / 24; al, co, gs = inch(t, z1); ch = (float(np.sum(al)), float(np.sum(gs))) if mexe is None else fr
            if ult[0] == ch: return
            ult[0] = ch; w = s.c.copy(); w[:, 2] = FP + (w[:, 2] - FP) * al; w += 0 if mexe is None else mexe(w, t); s.at = w; v = np.einsum('nij,nvj->nvi', M, PV * np.stack([L * co, gr * gs * k0 / (.60 if tipo == 'cozido' else 1) * (.80 if tipo == 'cozido' else 1), gr * gs * (.80 if tipo == 'cozido' else 1)], 1)[:, None]) + w[:, None]; v[..., 1] = np.maximum(v[..., 1], .0002); v[..., 2] = np.maximum(v[..., 2], FP + .0003); me.vertices.foreach_set('co', (v + s.P).astype(np.float32).ravel()); me.update()
        K.por_quadro(f); f(0)
_m = lambda nome, n, tipo, cor: AR._malha(nome, n, tipo, cor, 7)
import arroz as AR
def recheio(P, topo, N, cor=(236, 228, 208)):
    """atrás da fatia: miolo opaco para não ver o fundo da panela; topo(t) = altura"""
    o = D.objects.new('x', None) if False else q.caixa('rech', (0, FI.FAT + .012, .5), (RP * 1.86, .020, 1.0), m_creme(cor, .7), bisel=0); o.scale = (1, 1, 1)
    def f(fr): h = max(.0005, (topo(fr / 24) - FP) * .72 - .002); o.scale = (1, 1, h); o.location = V(*P) + V(0, FI.FAT + .012, FP + h / 2); o.keyframe_insert('scale', frame=fr); o.keyframe_insert('location', frame=fr)
    [f(k) for k in range(N)]; return o
def agua_corte(nome, N, P, topo, onda=None, m=None):
    """meia panela de água: frente reta no plano do corte e superfície com ondas"""
    nx, ny = 90, 14; pf = [(FP + .0004, RP * .895), (.0112, RP * .96), (.022, RP - .0012)]; me = D.meshes.new(nome); F, V0 = [], []; xs = np.linspace(-1, 1, nx); al = 16
    for i in range(al): V0 += [(x, 0, i) for x in xs]                                           # frente
    F += [(i * nx + j, i * nx + j + 1, (i + 1) * nx + j + 1, (i + 1) * nx + j) for i in range(al - 1) for j in range(nx - 1)]; b0 = len(V0)
    for i in range(ny): V0 += [(x, 1, i) for x in xs]                                           # superfície
    F += [(b0 + i * nx + j, b0 + i * nx + j + 1, b0 + (i + 1) * nx + j + 1, b0 + (i + 1) * nx + j) for i in range(ny - 1) for j in range(nx - 1)]; me.from_pydata([(0, 0, 0)] * len(V0), [], F); o = q.obj(nome, me, m or AGUA(), liso=True); o['viva'] = 1; o.location = P; A = np.array(V0, float); fr_, sp = A[:, 1] == 0, A[:, 1] == 1; rz = lambda z: np.interp(z, [a for a, _ in pf], [b for _, b in pf])
    def f(fr):
        t = fr / 24; H = max(FP + .0008, topo(t)); C_ = np.zeros((len(A), 3)); k = A[fr_, 2] / (al - 1); w = onda(A[fr_, 0] * RP, np.zeros(fr_.sum()), t) if onda else 0; z = FP + .0004 + (H + w - FP - .0004) * k; C_[fr_] = np.stack([A[fr_, 0] * rz(z), 0 * z - .0004, z], 1); R = rz(H); x = A[sp, 0] * R; y = np.sqrt(np.maximum(0, R * R - x * x)) * A[sp, 2] / (ny - 1); C_[sp] = np.stack([x, y - .0004, H + (onda(x, y, t) if onda else 0 * x)], 1); me.vertices.foreach_set('co', C_.astype(np.float32).ravel()); me.update()
    K.por_quadro(f); f(0); return o
def bolhas(nome, N, P, n, topo, t0=0., t1=99., r=(.0012, .0034), vel=.10, semente=2, base=FP + .001, forca=lambda t: 1.):
    """bolhas que nascem no fundo, sobem cambaleando e estouram em cima"""
    g = np.random.default_rng(semente); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=1.0); bv = np.array([v.co for v in b.verts]); bf = [tuple(v.index for v in f.verts) for f in b.faces]; b.free(); nb_ = len(bv); me = D.meshes.new(nome); me.from_pydata([(0, 0, -5)] * (nb_ * n), [], [tuple(i * nb_ + k for k in f) for i in range(n) for f in bf]); o = q.obj(nome, me, cristal('bolha', 100, (252, 254, 255)), liso=True); o['viva'] = 1; x0, y0, ra, ve, fa, pe = g.uniform(-.078, .078, n), g.uniform(.002, .022, n), g.uniform(*r, n), vel * g.uniform(.7, 1.4, n), g.uniform(0, 6.28, n), g.uniform(0, 1, n); im = g.random(n)
    def f(fr):
        t = fr / 24; H = topo(t); T_ = (H - base) / ve + .25; s = ((t - t0) / T_ + pe) % 1 * T_; z = base + ve * np.maximum(0, s - .25); cr = np.clip(s / .25, .1, 1) * (1 + .5 * (z - base) / max(.01, H - base)); viva = (t > t0) & (t < t1) & (im < forca(t)); c = np.stack([x0 + .0022 * np.sin(z * 260 + fa), y0 + .0015 * np.cos(z * 210 + fa), z], 1); c[~viva] = (0, 0, -5); R_ = ra * cr; me.vertices.foreach_set('co', (c[:, None] + bv[None] * R_[:, None, None] * [1.08, 1, .9]).astype(np.float32).ravel()); me.update()
    o.location = P; K.por_quadro(f); f(0); return o
def ferve(k=1.0): return lambda x, y, t: k * (.0022 * np.sin(x * 130 + t * 15) * np.sin(y * 160 - t * 12 + 1) + .0016 * np.sin(x * 260 - t * 22 + 2) * np.cos(y * 220 + t * 17) + .0010 * np.sin(x * 480 + t * 31))
def chama(P, N, k=lambda t: 1., n=30, r0=.036, nome='cha'):
    """boca acesa: línguas azuis em roda, com ponta clara. k(t) = tamanho 0..1"""
    m1, m2 = q.emissor('luz_ch1', (52, 116, 255), 5.0), q.emissor('luz_ch2', (170, 214, 255), 9.0); pf = [(-1, .0), (.0014, .10), (.0026, .30), (.0024, .52), (.0013, .80), (0, 1.0)]; L_ = []
    for nm, m, e, h in (('a', m1, 1.0, .026), ('b', m2, .52, .013)):
        k_ = 8; P_, F = [], []
        for i in range(n):
            a = 2 * math.pi * i / n
            for j, (r, z) in enumerate(pf[1:]):
                for l in range(k_): b = 2 * math.pi * l / k_; P_.append((i, r * e * math.cos(b), r * e * math.sin(b), z))
            b0 = i * 5 * k_; F += [(b0 + j * k_ + l, b0 + j * k_ + (l + 1) % k_, b0 + (j + 1) * k_ + (l + 1) % k_, b0 + (j + 1) * k_ + l) for j in range(4) for l in range(k_)]
        A = np.array(P_); an = A[:, 0] * 2 * math.pi / n; me = D.meshes.new(nome + nm); me.from_pydata([(0, 0, 0)] * len(A), [], F); o = q.obj(nome + nm, me, m, liso=True); o['viva'] = 1; o.location = P; L_.append(o)
        def f(fr, me=me, A=A, an=an, h=h):
            t = fr / 24; K_ = float(k(t)); al = h * K_ * (1 + .16 * np.sin(A[:, 0] * 2.4 + t * 31) + .10 * np.sin(A[:, 0] * 5.1 - t * 47)); z = A[:, 3]; rr = r0 + A[:, 1] + z * al * .55 + .003; x, y = rr * np.cos(an) - A[:, 2] * np.sin(an), rr * np.sin(an) + A[:, 2] * np.cos(an); me.vertices.foreach_set('co', np.stack([x, y, z * al - (0 if K_ > .02 else 5)], 1).astype(np.float32).ravel()); me.update()
        K.por_quadro(f); f(0)
    return L_
