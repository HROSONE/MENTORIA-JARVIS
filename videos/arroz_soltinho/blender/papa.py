"""Arroz que virou papa: creme translúcido com grãos inchados meio afundados. superficie() enche a panela; Bloco é o pedaço que treme e cai."""
from arroz import *
from mathutils import noise
def m_creme(cor=(244, 238, 222), rug=.26): n = 'grao_creme_%d' % cor[2]; return D.materials.get(n) or C.verniz(q.mat(n, cor, rug, spec=.5), .7, .16)
def ondula(x, y, k=1.0, s=0): return k * (.0040 * noise.noise((x * 45, y * 45, s)) + .0024 * noise.noise((x * 120, y * 120, s + 3)) + .0011 * noise.noise((x * 320, y * 320, s + 7)))
def _nuvem(n, g, r=.0016): L = g.normal(.0056, .0007, n).clip(.0035, .0072); return L.astype(np.float32)
def superficie(P, z=FO.NIVEL, r=RP - .001, n=1500, semente=2, buraco=None, nome='papa', k=1.0, parede=None):
    """massa de papa dentro de um círculo; buraco = (x, y, raio, fundo) de onde a colher tirou"""
    g = np.random.default_rng(semente); alt = lambda x, y: z + ondula(x, y, k, semente) - (0 if not buraco else buraco[3] * math.exp(-((x - buraco[0]) ** 2 + (y - buraco[1]) ** 2) / buraco[2] ** 2)); A, B = 46, 120; V_, F = [(0, 0, alt(0, 0))], []
    sobe = lambda a: .0035 + .0075 * max(0, noise.noise((math.cos(a) * 2.6 + semente, math.sin(a) * 2.6, .3)) + .25) + .003 * noise.noise((math.cos(a) * 11, math.sin(a) * 11, 4.))   # na panela a papa gruda e sobe na parede, desigual
    for i in range(1, A + 1):
        ra = r * i / A; e = max(0, i / A - .90) / .10
        for j in range(B):
            a = 6.28318 * j / B; w = ra + (parede - r) * min(1, e * 1.6) if parede else ra; x, y = w * math.cos(a), w * math.sin(a); V_.append((x, y, alt(x, y) + (sobe(a) * e ** 2.2 if parede else .003 * max(0, i / A - .93) / .07)))
    F += [(0, 1 + j, 1 + (j + 1) % B) for j in range(B)] + [(1 + i * B + j, 1 + (i + 1) * B + j, 1 + (i + 1) * B + (j + 1) % B, 1 + i * B + (j + 1) % B) for i in range(A - 1) for j in range(B)]
    me = D.meshes.new(nome); me.from_pydata(V_, [], F); o = q.obj(nome, me, m_creme(), liso=True); o.location = P; a = g.uniform(0, 6.28, n); d = (r - .004) * np.sqrt(g.random(n)); c = np.stack([d * np.cos(a), d * np.sin(a), np.zeros(n)], 1); c[:, 2] = [alt(x, y) - g.uniform(-.0002, .0011) for x, y, _ in c]; U = g.normal(size=(n, 3)) * [1, 1, .22]; U /= np.linalg.norm(U, axis=1, keepdims=True)
    graos(nome + '_g', dict(c=c[None].astype(np.float32), u=U[None].astype(np.float32), L=_nuvem(n, g)), cor='papa', desloca=P, semente=semente); return o
class Bloco:
    """torrão de papa: malha + grãos que obedecem à mesma deformação mapa(p unitário (n,3), t) -> mundo (n,3)"""
    def __init__(s, nome, mapa, N, n=420, semente=4, creme=(244, 238, 222)):
        g = np.random.default_rng(semente); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=5, radius=1.0); me = D.meshes.new(nome); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); s.o = q.obj(nome, me, m_creme(creme)); s.o['viva'] = 1; p = np.array([v.co for v in me.vertices]); f = 1 + np.array([.13 * noise.noise((x * 1.6 + semente, y * 1.6, z * 1.6)) * 2 + .05 * noise.noise((x * 5, y * 5 + semente, z * 5)) * 2 + .022 * noise.noise((x * 14, y * 14, z * 14 + semente)) * 2 for x, y, z in p]); s.p = p * f[:, None]
        U = g.normal(size=(n, 3)); U /= np.linalg.norm(U, axis=1, keepdims=True); ix = [int(np.argmax(p @ u)) for u in U]; s.c = s.p[ix] * g.uniform(.965, 1.02, n)[:, None]; T_ = g.normal(size=(n, 3)); T_ -= U * (T_ * U).sum(1, keepdims=True) * .9; T_ /= np.linalg.norm(T_, axis=1, keepdims=True); e = .02; C_, Q_ = [], []
        for q_ in range(N): a, b_ = mapa(s.c, q_ / 24), mapa(s.c + T_ * e, q_ / 24); d = b_ - a; C_.append(a); Q_.append(d / np.linalg.norm(d, axis=1, keepdims=True))
        graos(nome + '_g', dict(c=np.array(C_, np.float32), u=np.array(Q_, np.float32), L=_nuvem(n, g)), cor='papa', semente=semente, parado=False)
        def f_(fr): s.o.data.vertices.foreach_set('co', mapa(s.p, fr / 24).astype(np.float32).ravel()); s.o.data.update()
        K.por_quadro(f_); f_(0)
