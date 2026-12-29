"""O ARROZ em todos os estados (cru, pronto, papa, queimado, integral...) e quem o segura. Junta a física (fisicas.py) com o desenho."""
from coisas import *
import coisas as CO, subprocess, sys, fisicas as FI, formas as FO
from formas import su, un, giro, base
sys.path.append(q.BIB); sys.path.append(q.BIB + '/raio')
from fumaca import fumaca
import importlib.util
_s = importlib.util.spec_from_file_location('graos_quat', q.BIB + '/graos.py')
PY = os.environ.get('PY_FISICA', '/tmp/claude-0/s/667494073717/scratchpad/cvenv/bin/python')
def fisica(n):
    f = f'{FI.pasta()}/{n}_{FI.chave(n)}.npz'
    if not os.path.exists(f): e = {k: v for k, v in os.environ.items() if not k.startswith('PYTHON')}; subprocess.run([PY, AQ + '/fisicas.py', n, FI.pasta()], check=True, env=e)
    return dict(np.load(f))
def quat(U, semente=0):
    F, N = U.shape[:2]; g = np.random.default_rng(semente); x = U[0]; y = g.normal(size=(N, 3)); y -= x * (x * y).sum(1, keepdims=True); y /= np.linalg.norm(y, axis=1, keepdims=True); M = np.zeros((F, N, 3, 3), np.float32)
    for f in range(F): x = U[f]; y = y - x * (x * y).sum(1, keepdims=True); n = np.linalg.norm(y, axis=1, keepdims=True); y = np.where(n > 1e-4, y / (n + 1e-12), np.roll(x, 1, 1)); M[f] = np.stack([x, y, np.cross(x, y)], 2)
    return M
# ---------------------------------------------------------------- forma e cor do grão
def forma(tipo='cozido', an=9, sg=8):
    """grão no eixo x, meia medida 1 (o comprimento real entra depois); raio em metros"""
    r, cur, pt = dict(cru=(.00100, .0002, 2.6), cozido=(.00168, .0008, 3.6), curto=(.0016, .0002, 2.2), medio=(.0014, .0003, 2.3))[tipo]; X = np.sin(np.linspace(-1, 1, an) * math.pi / 2); P = [(-1., 0, 0)]
    for x in X[1:-1]:
        k = (1 - abs(x) ** pt) ** .5 * (1 + .05 * math.sin(3 * x + 1)); P += [(x, r * k * math.cos(a) * 1.06 + cur * (1 - x * x) - cur * .5, r * k * math.sin(a) * .92) for a in np.linspace(0, 2 * math.pi, sg, endpoint=False)]
    P.append((1., 0, 0)); m = an - 2; F = [(0, 1 + (k + 1) % sg, 1 + k) for k in range(sg)] + [(1 + i * sg + k, 1 + i * sg + (k + 1) % sg, 1 + (i + 1) * sg + (k + 1) % sg, 1 + (i + 1) * sg + k) for i in range(m - 1) for k in range(sg)] + [(1 + m * sg, 1 + (m - 1) * sg + k, 1 + (m - 1) * sg + (k + 1) % sg) for k in range(sg)]
    return np.array(P, np.float32), F
CORES = dict(cozido=((246, 243, 234), .30, .6), cru=((236, 231, 214), .34, .25), oleo=((232, 222, 188), .16, .8), integral=((158, 112, 70), .55, .1), parbo=((222, 184, 112), .40, .3), queimado=((26, 18, 14), .6, .15), tostado=((150, 92, 44), .5, .2), papa=((236, 231, 216), .30, .5))
def m_grao(cor='cozido'):
    n = 'grao_' + cor
    if n in D.materials: return D.materials[n]
    c, r, v = CORES[cor]; f = TX + f'g_{cor}.png'
    if not os.path.exists(f):
        g = np.random.default_rng(4); h, w = 32, 256; t = g.normal(0, 1, w); k = np.linspace(-1, 1, h)[:, None]; a = np.ones((h, w, 4), np.float32); b = np.array(c) / 255; va = dict(queimado=.35, tostado=.22, integral=.12, parbo=.08).get(cor, .035); a[..., :3] = np.clip(b * (1 + va * t[None, :, None] * .6) * (1 - .05 * np.abs(k[..., None]) ** 3) * (1 + .02 * np.stack([t * 0 + 1, t * 0, -np.roll(t, 7)], -1)[None]), 0, 1)
        i = D.images.new('g_' + cor, w, h); i.pixels.foreach_set(a.ravel()); i.filepath_raw = f; i.file_format = 'PNG'; i.save()
    return C.verniz(K.foto(n, f, r, .5), v, .10)
def _malha(nome, N, tipo, cor, semente):
    P, F = forma(tipo); nv = len(P); g = np.random.default_rng(semente); tri = np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)], np.int32); I = (tri[None] + (np.arange(N) * nv)[:, None, None]).reshape(-1, 3); me = D.meshes.new(nome); me.vertices.add(N * nv); me.loops.add(len(I) * 3); me.polygons.add(len(I)); me.loops.foreach_set('vertex_index', I.ravel()); me.polygons.foreach_set('loop_start', np.arange(0, len(I) * 3, 3)); me.polygons.foreach_set('use_smooth', np.ones(len(I), bool)); uv = me.uv_layers.new(name='UV'); u = np.repeat(g.random(N), nv); v = np.tile(P[:, 0] * .5 + .5, N); ix = I.ravel(); uv.data.foreach_set('uv', np.stack([u[ix], v[ix]], 1).astype(np.float32).ravel()); me.materials.append(m_grao(cor)); me.update(calc_edges=True); return me, P
def _verts(P, c, M, L, gr): Q = P[None] * np.stack([L, gr, gr], 1)[:, None]; return (np.einsum('nij,nvj->nvi', M, Q) + c[:, None]).astype(np.float32)
def graos(nome, Q, tipo='cozido', cor='cozido', desloca=(0, 0, 0), R=None, t0=0, semente=0, passa=None, fps=1, parado=None):
    """põe na cena os grãos de uma física: os que nunca se mexem viram malha parada, os outros se mexem por quadro. desloca/R = onde fica a panela; passa(quadro) -> quadro da física"""
    c, U, L = Q['c'], Q['u'], Q['L']; F, N = c.shape[:2]; g = np.random.default_rng(semente + 5); gr = g.normal(1, .06, N).clip(.85, 1.15).astype(np.float32); d = np.array(desloca, np.float32); R = np.eye(3, dtype=np.float32) if R is None else np.asarray(R, np.float32); M = quat(U, semente); me_ = np.abs(c - c[:1]).max((0, 2)) > .00012 if parado is None else np.full(N, not parado); vivo = c[..., 2].min(0) > -5; me_ |= ~vivo; O = []
    def cria(ix, nm):
        me, P = _malha(nm, len(ix), tipo, cor, semente); me.vertices.foreach_set('co', (_verts(P, c[0, ix], M[0, ix], L[ix], gr[ix]) @ R.T + d).ravel()); me.update(); o = q.obj(nm, me); return o, P
    ip, iv = np.where(~me_)[0], np.where(me_)[0]
    if len(ip): O.append(cria(ip, nome + '_p')[0])
    if len(iv):
        o, P = cria(iv, nome + '_v'); o['viva'] = 1; O.append(o); ult = [None]
        def f(fr):
            k = max(0, min(F - 1, (passa(fr) if passa else fr - t0))); a = int(k); w = k - a; b = min(F - 1, a + 1)
            if ult[0] == k: return
            ult[0] = k; cc = c[a, iv] * (1 - w) + c[b, iv] * w; mm = M[a, iv] if w < 1e-3 else M[a, iv] * (1 - w) + M[b, iv] * w; o.data.vertices.foreach_set('co', (_verts(P, cc, mm, L[iv], gr[iv]) @ R.T + d).ravel()); o.data.update()
        K.por_quadro(f); f(0)
    print('GRAOS', nome, 'parados', len(ip), 'vivos', len(iv), flush=True); return O
# ---------------------------------------------------------------- talheres
def garfo(nome='garfo'):
    """garfo de aço; mesmas medidas da física (formas.garfo_caps)"""
    R = raiz(nome); m = D.materials.get('metal_talher') or q.mat('metal_talher', (206, 206, 204), .30, 1, trugo=TX + 'dedos.webp', escala=(.12, .12)); n = 14; P, F = [], []
    def fita(S):                                                                               # secção arredondada varrida: S = [(centro, meia largura, meia espessura)]
        b = len(P); k = 12
        for i, (c, w, e) in enumerate(S):
            d = un(np.asarray(S[min(i + 1, len(S) - 1)][0]) - np.asarray(S[max(i - 1, 0)][0])); up = np.cross(d, [0, 1, 0]) * -1; up = un(up) * (1 if up[2] > 0 else -1)
            for a in np.linspace(0, 2 * math.pi, k, endpoint=False): ca, sa = math.cos(a), math.sin(a); P.append(tuple(np.asarray(c) + np.array([0, 1, 0]) * math.copysign(abs(ca) ** .8, ca) * w + up * math.copysign(abs(sa) ** .8, sa) * e))
        F.extend([(b + i * k + j, b + i * k + (j + 1) % k, b + (i + 1) * k + (j + 1) % k, b + (i + 1) * k + j) for i in range(len(S) - 1) for j in range(k)]); F.append(tuple(range(b, b + k))[::-1]); F.append(tuple(range(b + (len(S) - 1) * k, b + len(S) * k)))
    for y in FO.GY: fita([(FO.garfo_dente(u) + [0, y * (1 - .06 * u), 0], .00155 - .0006 * u ** 2, .00105 - .0005 * u ** 2) for u in np.linspace(-.03, 1, n)])
    fita([((.0002, 0, 0), .0104, .0010), ((.004, 0, .0002), .0109, .0012), ((.010, 0, .0009), .0100, .0013), ((.016, 0, .0018), .0074, .0014), ((.022, 0, .0028), .0046, .0015), ((.030, 0, .0038), .0033, .0016), ((.060, 0, .0062), .0032, .0016), ((.100, 0, .0085), .0046, .0015), ((.135, 0, .0100), .0066, .0014), ((.150, 0, .0104), .0066, .0013), ((.157, 0, .0104), .0040, .0011)])
    me = D.meshes.new(nome + '_m'); me.from_pydata(P, [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', (P[l.vertex_index][0], P[l.vertex_index][1])) for l in me.loops]; o = q.obj(nome + '_m', me, m, liso=True); return fim(R)
def segue(o, pose, N, desloca=(0, 0, 0), k=1.0, t0=0):
    """prende o objeto ao caminho da física: pose(t) -> (posição, matriz); k = velocidade (física em 72 q/s = 1/3)"""
    o.rotation_mode = 'QUATERNION'; ant = None
    for f in range(N):
        p, M = pose((f - t0) / 24 * k); qt = Matrix(np.asarray(M, float).tolist()).to_quaternion()
        if ant and ant.dot(qt) < 0: qt.negate()
        ant = qt.copy(); o.location = V(*p) + V(*desloca); o.rotation_quaternion = qt; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
def vapor(N, c, k=.09, sig=.55, dura=44, sub=1.6, n=26, semente=1, larg=.03, **o):
    """vapor fino saindo de c (ponto ou função do quadro), espalhado num círculo de raio larg"""
    g = np.random.default_rng(semente + 9); an, ra = g.uniform(0, 6.28, 4096), larg * np.sqrt(g.random(4096)); cc = c if callable(c) else (lambda f: c); return fumaca(N, lambda f: tuple(np.array(cc(f)) + [ra[int(f * 2 + 200) % 4096] * math.cos(an[int(f * 2 + 200) % 4096]), ra[int(f * 2 + 200) % 4096] * math.sin(an[int(f * 2 + 200) % 4096]), 0]), (0, 0), k=k, dura=dura, vento=o.pop('vento', (.0005, -.0002)), sig=sig, albedo=(.97, .97, .98), sub=sub, bufa=.75, semente=semente, **o)
def cam(N, planos):
    """câmera por planos: [(de, ate, pos0, pos1, alvo0, alvo1, lente ou (l0, l1), foco ou None ou função, abertura)] em segundos; movimento suave dentro de cada plano; corte seco entre eles"""
    cortes = []
    for j, (a, b, p0, p1, a0, a1, l, fo, ab) in enumerate(planos):
        fa, fb = int(round(a * 24)), min(N, int(round(b * 24))) if j < len(planos) - 1 else N; j and cortes.append(fa); l = l if isinstance(l, tuple) else (l, l)
        for f in range(fa, fb):
            u = (f - fa) / max(1, fb - 1 - fa); e = u * u * (3 - 2 * u) * .5 + u * .5; p, al = V(*p0).lerp(V(*p1), e), V(*a0).lerp(V(*a1), e); x = fo(f / 24) if callable(fo) else fo; x = al if x is None else V(*x); E.cam(f, p, al, l[0] + (l[1] - l[0]) * e, max(.03, (x - p).length), ab)
    cortes and E.corta(*cortes)
def miolo(P, z=None, cor=(176, 168, 148), r=None): z = FO.NIVEL - .021 if z is None else z; return q.torno('miolo', [(0, z), (r or RP - .004, z)], M_('miolo_a', cor, .9), 64, tuple(P))
def boca(k=0): x, y = BOCAS[k]; return np.array([x, y, ZG])
