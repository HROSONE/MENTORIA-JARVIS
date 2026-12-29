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
VARIA = 6
def brilha(o): o.visible_glossy = True; return o                                  # luz pequena que aparece no reflexo: é o que dá o molhado do grão
def forma(tipo='cozido', an=9, sg=8, k=0):
    """grão no eixo x, meia medida 1 (o comprimento real entra depois); raio em metros. k = variante: cozido é um bastão fino de largura constante, com pontas cortadas, lombadas e às vezes uma ponta aberta"""
    g = np.random.default_rng(100 + k); r, cur, pt = dict(cru=(.00098, .00015, 3.2), cozido=(.00114, .0006, 5.6), curto=(.0015, .0002, 2.6), medio=(.0013, .0003, 3.4))[tipo]; coz = tipo == 'cozido'; X = np.array([-1, -.965, -.84, -.48, 0, .48, .84, .965, 1]) if an == 9 else np.sin(np.linspace(-1, 1, an) * math.pi / 2)
    cur = cur * g.uniform(-.3, 1.8); f1, f2, f3 = g.uniform(0, 6.28, 3); la = g.uniform(.86, 1.10); P = [(-1., 0, 0)]; aberta = coz and k % 3 == 1; fina = g.uniform(.62, .92)
    for x in X[1:-1]:
        kx = (1 - abs(x) ** pt) ** (1 / 2.2) if coz else (1 - abs(x) ** pt) ** .5; kx *= 1 + (.07 * math.sin(2.6 * x + f1) + .05 * math.sin(5.1 * x + f2) if coz else .03 * math.sin(3 * x + f1)); kx *= fina + (1 - fina) * (1 - max(0, x)) if coz else 1
        if aberta and x > .7: kx *= 1.22
        for a in np.linspace(0, 2 * math.pi, sg, endpoint=False): rr = r * kx * (1 + (.17 * math.cos(2 * a + f3 + .5 * x) + .07 * math.cos(3 * a + f1 + 1.4 * x) if coz else .05 * math.cos(2 * a)) + (g.normal(0, .075 + .16 * (aberta and x > .7)) if coz else 0)); P.append((x + (g.normal(0, .018) if coz and abs(x) > .9 else 0), rr * math.cos(a) * la + cur * (1 - x * x) - cur * .5 + (.00016 * math.sin(3.1 * x + f2) if coz else 0), rr * math.sin(a) / la))
    P.append((1. - (.03 if aberta else 0), 0, 0)); m = len(X) - 2; F = [(0, 1 + (k_ + 1) % sg, 1 + k_) for k_ in range(sg)] + [(1 + i * sg + k_, 1 + i * sg + (k_ + 1) % sg, 1 + (i + 1) * sg + (k_ + 1) % sg, 1 + (i + 1) * sg + k_) for i in range(m - 1) for k_ in range(sg)] + [(1 + m * sg, 1 + (m - 1) * sg + k_, 1 + (m - 1) * sg + (k_ + 1) % sg) for k_ in range(sg)]
    return np.array(P, np.float32), F
CORES = dict(cozido=((252, 249, 241), .30, .55), cru=((238, 232, 214), .40, .15), oleo=((240, 230, 200), .16, .8), integral=((158, 112, 70), .55, .1), parbo=((222, 184, 112), .40, .3), queimado=((26, 18, 14), .6, .15), tostado=((150, 92, 44), .5, .2), papa=((246, 242, 230), .30, .5))
def m_grao(cor='cozido'):
    """cor com riscos finos ao comprido, miolo mais branco e pontas mais transparentes; relevo dos mesmos riscos. u = volta do grão (cada um pega um pedaço), v = comprimento"""
    n = 'grao_' + cor
    if n in D.materials: return D.materials[n]
    c, r, v = CORES[cor]; f, fn = TX + f'g_{cor}.png', TX + f'gn_{cor}.png'
    if not os.path.exists(fn):
        g = np.random.default_rng(4); h, w = 128, 1024; ker = lambda a, m, e: np.apply_along_axis(lambda x: np.convolve(np.pad(x, m, 'wrap'), np.hanning(2 * m + 3)[1:-1] / np.hanning(2 * m + 3)[1:-1].sum(), 'valid'), e, a); z = lambda a: (a - a.mean()) / a.std(); ris = z(ker(ker(g.normal(0, 1, (h, w)), 1, 1), 26, 0)); man = z(ker(ker(g.normal(0, 1, (h, w)), 14, 1), 10, 0)); tom = z(ker(g.normal(0, 1, (1, w)), 9, 1)); k = np.linspace(-1, 1, h)[:, None]; va = dict(queimado=.30, tostado=.20, integral=.12, parbo=.08).get(cor, .045); q_ = 1 + va * (.8 * tom + .55 * man + .45 * ris) - .03 * np.abs(k) ** 4; am = .014 * (man - tom); a = np.ones((h, w, 4), np.float32); a[..., :3] = np.clip(np.array(c) / 255 * np.stack([q_, q_ * (1 - .3 * am), q_ * (1 - am)], -1), 0, 1)
        al = ris * .9 + man * 1.4; gy, gx = np.gradient(al); no = np.stack([-gx * .55, -gy * .8, np.ones_like(gx)], -1); no /= np.linalg.norm(no, axis=-1, keepdims=True); b = np.ones_like(a); b[..., :3] = no * .5 + .5
        for nm, x, y in (('g_', f, a), ('gn_', fn, b)): i = D.images.new(nm + cor, w, h); i.pixels.foreach_set(y.astype(np.float32).ravel()); i.filepath_raw = x; i.file_format = 'PNG'; i.save()
    return C.verniz(q.mat(n, rug=r, tex=f, normal=fn, relevo=.8, spec=.5), v, .14)
def _malha(nome, N, tipo, cor, semente):
    VP = [forma(tipo, k=k) for k in range(VARIA)]; F = VP[0][1]; P = np.stack([p for p, _ in VP]); nv = P.shape[1]; g = np.random.default_rng(semente); var = g.integers(0, VARIA, N); tri = np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)], np.int32); I = (tri[None] + (np.arange(N) * nv)[:, None, None]).reshape(-1, 3); me = D.meshes.new(nome); me.vertices.add(N * nv); me.loops.add(len(I) * 3); me.polygons.add(len(I)); me.loops.foreach_set('vertex_index', I.ravel()); me.polygons.foreach_set('loop_start', np.arange(0, len(I) * 3, 3)); me.polygons.foreach_set('use_smooth', np.ones(len(I), bool)); uv = me.uv_layers.new(name='UV')
    sg = 8; ang = np.concatenate([[.5], np.tile(np.abs(np.arange(sg) / sg * 2 - 1), (nv - 2) // sg), [.5]]) * .045; u = (g.random(N)[:, None] + ang[None]).ravel(); v = np.tile(P[0][:, 0] * .5 + .5, N); ix = I.ravel(); uv.data.foreach_set('uv', np.stack([u[ix], v[ix]], 1).astype(np.float32).ravel()); me.materials.append(m_grao(cor)); me.update(calc_edges=True); return me, P[var]
def _verts(P, c, M, L, gr): Q = P * np.stack([L, gr, gr], 1)[:, None]; return (np.einsum('nij,nvj->nvi', M, Q) + c[:, None]).astype(np.float32)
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
def segue_um(o, p, x, f, z=(0, 0, 1)):
    """põe o objeto em p com o eixo X dele em x (o cabo) e o Z o mais perto possível de z, no quadro f"""
    x = un(x); z = np.asarray(z, float); z = z - x * (z @ x)
    if np.linalg.norm(z) < 1e-3: z = np.array([0, 1., 0]) - x * x[1]
    z = un(z); y = np.cross(z, x); o.rotation_mode = 'QUATERNION'; qt = Matrix(np.stack([x, y, z], 1).tolist()).to_quaternion()
    if o.get('_f') is not None and o.rotation_quaternion.dot(qt) < 0: qt.negate()
    o['_f'] = f; o.location = V(*p); o.rotation_quaternion = qt; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
def vapor(N, c, k=.09, sig=.55, dura=44, sub=1.6, n=26, semente=1, larg=.03, **o):
    """vapor fino saindo de c (ponto ou função do quadro), espalhado num círculo de raio larg"""
    g = np.random.default_rng(semente + 9); an, ra = g.uniform(0, 6.28, 4096), larg * np.sqrt(g.random(4096)); cc = c if callable(c) else (lambda f: c); return fumaca(N, lambda f: tuple(np.array(cc(f)) + [ra[int(f * 2 + 200) % 4096] * math.cos(an[int(f * 2 + 200) % 4096]), ra[int(f * 2 + 200) % 4096] * math.sin(an[int(f * 2 + 200) % 4096]), 0]), (0, 0), k=k, dura=dura, vento=o.pop('vento', (.0005, -.0002)), sig=sig, albedo=(.98, .98, .98), sub=sub, bufa=.75, semente=semente, luz=o.pop('luz', ((2.1, 2.02, 1.90), (.74, .77, .82), (.56, .54, .52))), **o)
def cam(N, planos):
    """câmera por planos: [(de, ate, pos0, pos1, alvo0, alvo1, lente ou (l0, l1), foco ou None ou função, abertura)] em segundos; movimento suave dentro de cada plano; corte seco entre eles"""
    cortes = []
    for j, (a, b, p0, p1, a0, a1, l, fo, ab) in enumerate(planos):
        fa, fb = int(round(a * 24)), min(N, int(round(b * 24))) if j < len(planos) - 1 else N; j and cortes.append(fa); l = l if isinstance(l, tuple) else (l, l)
        for f in range(fa, fb):
            u = (f - fa) / max(1, fb - 1 - fa); e = u * u * (3 - 2 * u) * .5 + u * .5; p, al = V(*p0).lerp(V(*p1), e), V(*a0).lerp(V(*a1), e); x = fo(f / 24) if callable(fo) else fo; x = al if x is None else V(*x); E.cam(f, p, al, l[0] + (l[1] - l[0]) * e, max(.03, (x - p).length), ab)
    print('CORTES', N, cortes); cortes and E.corta(*cortes)
def miolo(P, z=None, cor=(176, 168, 148), r=None): z = FO.NIVEL - .021 if z is None else z; return q.torno('miolo', [(0, z), (r or RP - .004, z)], M_('miolo_a', cor, .9), 64, tuple(P))
def boca(k=0): x, y = BOCAS[k]; return np.array([x, y, ZG])
