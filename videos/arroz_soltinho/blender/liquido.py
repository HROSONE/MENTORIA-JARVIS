"""Água, óleo e sal: superfície viva com ondinhas, fio que cai do bico e pinga, respingos."""
from arroz import *
from mathutils import noise
AGUA = lambda: cristal('agua', 133, (246, 251, 252)); OLEO = lambda: cristal('oleo_s', 133, (252, 214, 96))
def tampo(nome, N, P, raio, nivel, m, onda=lambda t: 0., foco=(0, 0), nr=22, na=72, corpo=None, oval=1.0):
    """superfície de líquido em volta de P: raio(z) = raio do vaso naquela altura; nivel(t) altura; onda(t) = altura das ondinhas (m) saindo de foco"""
    V0 = [(0, 0)] + [((i / nr), j) for i in range(1, nr + 1) for j in range(na)]; r = np.array([v[0] for v in V0]); a = np.array([v[1] * 2 * math.pi / na for v in V0]); ux, uy = r * np.cos(a), r * np.sin(a); F = [(0, 1 + j, 1 + (j + 1) % na) for j in range(na)] + [(1 + i * na + j, 1 + (i + 1) * na + j, 1 + (i + 1) * na + (j + 1) % na, 1 + i * na + (j + 1) % na) for i in range(nr - 1) for j in range(na)]
    me = D.meshes.new(nome); me.from_pydata([(0, 0, 0)] * len(V0), [], F); o = q.obj(nome, me, m, liso=True); o['viva'] = 1; o.location = P
    def f(fr):
        t = fr / 24; z = float(nivel(t)); R = float(raio(z)); x, y = ux * R, uy * R * oval; A = float(onda(t)); d = np.hypot(x - foco[0], y - foco[1]); h = A * (np.sin(d * 520 - t * 46) * np.exp(-d * 34) + .35 * np.sin(x * 310 + t * 17) * np.sin(y * 270 - t * 13)) + .0011 * np.clip(r - .94, 0, 1) / .06
        me.vertices.foreach_set('co', np.stack([x, y, z + h], 1).astype(np.float32).ravel()); me.update()
    K.por_quadro(f); f(0); return o
def fio(nome, N, de, v0, alt, m, r=.0045, t0=0., t1=99., semente=1, g=9.8, n=60, k=14):
    """fio de líquido: sai de `de` (ponto ou função de t) com velocidade v0 (3) e cai até a altura alt(t); começa em t0 e acaba em t1 (a ponta de cima cai junto)"""
    P0 = de if callable(de) else (lambda t: de); al = alt if callable(alt) else (lambda t: alt); me = D.meshes.new(nome); F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]; me.from_pydata([(0, 0, -5)] * (n * k), [], F); o = q.obj(nome, me, m, liso=True); o['viva'] = 1; v0 = np.array(v0, float); an = np.arange(k) * 2 * math.pi / k
    def f(fr):
        t = fr / 24; p = np.array(P0(t), float); h = max(.001, p[2] - al(t)); T = (v0[2] + math.sqrt(v0[2] ** 2 + 2 * g * h)) / g; a, b = max(0, t - t1), min(T, t - t0)
        if b <= a + 1e-3: me.vertices.foreach_set('co', np.tile(np.float32([0, 0, -5]), n * k)); me.update(); return
        s = np.linspace(a, b, n); c = p + v0 * s[:, None] + np.array([0, 0, -.5 * g]) * (s ** 2)[:, None]; vel = np.sqrt(v0 @ v0 + (g * s) ** 2 + 1e-6); ra = r * np.clip(np.sqrt(max(.25, np.linalg.norm(v0)) / vel), .32, 1); w = np.array([noise.noise((x * 60 - t * 34, semente, 0)) for x in s]); ra = ra * (1 + .22 * w * np.clip(s / T * 2, 0, 1)); po = np.minimum(1, np.minimum((s - a) / .006 if a > 0 else 1e9, (b - s) / .006 if b < T else 1e9)); ra = ra * np.sqrt(np.clip(po, .02, 1)); d = v0 + np.stack([0 * s, 0 * s, -g * s], 1); d /= np.linalg.norm(d, axis=1, keepdims=True); u = np.cross(d, [.0, 1, .1]); u /= np.linalg.norm(u, axis=1, keepdims=True); e = np.cross(d, u)
        me.vertices.foreach_set('co', (c[:, None] + ra[:, None, None] * (u[:, None] * np.cos(an)[None, :, None] + e[:, None] * np.sin(an)[None, :, None])).astype(np.float32).ravel()); me.update()
    K.por_quadro(f); f(0); return o
def gotas(nome, N, nasce, m, r=.0016, g=9.8, chao=None):
    """respingos: nasce = [(t, pos, vel, raio)]; somem ao tocar chao"""
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1.0); bv = np.array([v.co for v in b.verts]); bf = [tuple(v.index for v in f.verts) for f in b.faces]; b.free(); nb_, ng = len(bv), len(nasce); me = D.meshes.new(nome); me.from_pydata([(0, 0, -5)] * (nb_ * ng), [], [tuple(i * nb_ + k for k in f) for i in range(ng) for f in bf]); o = q.obj(nome, me, m, liso=True); o['viva'] = 1; T_ = np.array([x[0] for x in nasce]); P = np.array([x[1] for x in nasce], float); W = np.array([x[2] for x in nasce], float); R = np.array([x[3] if len(x) > 3 else r for x in nasce])
    def f(fr):
        s = fr / 24 - T_; c = P + W * s[:, None] + np.array([0, 0, -.5 * g]) * (s ** 2)[:, None]; off = (s < 0) | ((c[:, 2] < chao) if chao is not None else (s > 1.5)); c[off] = (0, 0, -5); me.vertices.foreach_set('co', (c[:, None] + bv[None] * R[:, None, None]).astype(np.float32).ravel()); me.update()
    K.por_quadro(f); f(0); return o
def respinga(g, t0, t1, n, p, forca=.7, r=.0012):
    a = g.uniform(0, 6.28, n); s = forca * g.uniform(.4, 1, n); return [(float(t), (p[0], p[1], p[2]), (s[i] * .45 * math.cos(a[i]), s[i] * .45 * math.sin(a[i]), s[i] * 1.0), r * g.uniform(.6, 1.6)) for i, t in enumerate(np.sort(g.uniform(t0, t1, n)))]
def pilha_sal(nome, N, P, a, b, z0, alto, rasa, corte=None, n=70):
    """montinho de sal na colher (elipse a x b): altura cheia que vira rasa conforme corte(t) (posição x do fio que nivela) passa"""
    g = np.random.default_rng(3); xs = np.linspace(-1, 1, n); X, Y = np.meshgrid(xs, xs); r = np.hypot(X, Y); k = np.maximum(1, np.maximum(abs(X), abs(Y)) / np.maximum(r, 1e-6) * 0 + 1); d = np.maximum(abs(X), abs(Y)); q_ = np.where(r > 0, d / np.maximum(r, 1e-9), 1); U, V_ = X * q_, Y * q_; ru = np.hypot(U, V_); ruido = g.normal(0, .00022, X.shape) + np.array([[.0009 * noise.noise((x * 4, y * 4, 1)) for x in xs] for y in xs]); cheio = alto * np.clip(1 - ru ** 1.5, 0, 1) + ruido * (ru < .98); me = D.meshes.new(nome); F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]; me.from_pydata([(0, 0, 0)] * (n * n), [], F); o = q.obj(nome, me, C.verniz(M_('grao_sal', (252, 252, 250), .5), .4, .15), liso=True); o['viva'] = 1; o.location = P; uv = me.uv_layers.new(name='UV')
    def f(fr):
        t = fr / 24; c = corte(t) if corte else 1e9; x = U * a; plano = rasa + ruido * .35; h = np.where(x > c, cheio, np.minimum(cheio, plano)) if corte else cheio; h = h + (np.exp(-((x - c - .0025) / .0016) ** 2) * .0011 * (ru < .97) if corte and abs(c) < a else 0); me.vertices.foreach_set('co', np.stack([x, V_ * b, z0 + h], 2).astype(np.float32).reshape(-1)); me.update()
    K.por_quadro(f); f(0); return o

def poca(nome, N, P, R, m, esp=.0011, na=120, semente=3, cresce=lambda t: 1.):
    """poça rasa que se espalha: R(t) = raio; borda arredondada e contorno irregular que vai alisando"""
    g = random.Random(semente); fa = [g.uniform(0, 6.28) for _ in range(4)]; pr = [(0, 1), (.30, 1), (.60, 1), (.82, 1), (.92, .97), (.97, .82), (.99, .55), (1.0, .02)]; nr = len(pr); a = np.arange(na) * 2 * math.pi / na; F = [(i * na + j, (i + 1) * na + j, (i + 1) * na + (j + 1) % na, i * na + (j + 1) % na) for i in range(nr - 1) for j in range(na)]; me = D.meshes.new(nome); me.from_pydata([(0, 0, 0)] * (nr * na), [], F); o = q.obj(nome, me, m, liso=True); o['viva'] = 1; o.location = P; w = .10 * np.sin(3 * a + fa[0]) + .07 * np.sin(5 * a + fa[1]) + .05 * np.sin(8 * a + fa[2]); rr, zz = np.array(pr).T
    def f(fr): t = fr / 24; Rr = max(1e-4, R(t)); irr = 1 + w * max(0, 1 - (Rr / RP) ** 3) * 1.1; e = np.maximum(Rr * irr - (1 - rr[:, None]) * np.minimum(.010, Rr * .6) * 0, 0) * 1.0; x = np.maximum(0, Rr * irr[None] - (1 - rr[:, None]) * Rr * irr[None]); z = zz[:, None] * esp * np.ones(na)[None] * (1 if Rr > .002 else 0) + .00016 * np.sin(x * 190 - t * 7 + a[None] * 2) * zz[:, None]; me.vertices.foreach_set('co', np.stack([x * np.cos(a), x * np.sin(a), z], 2).astype(np.float32).ravel()); me.update()
    K.por_quadro(f); f(0); return o
def chiado(nome, N, P, pts, t0, m, por=9, r=(.0005, .0016), k=lambda t: 1., semente=4, lado=.0032):
    """borbulhas de fritura em volta de cada pedaço: nascem, incham e somem em um piscar. pts = (n,3) relativos a P; t0 = hora em que cada pedaço entra"""
    g = np.random.default_rng(semente); pts = np.asarray(pts, float); n = len(pts) * por; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1.0); bv = np.array([v.co for v in b.verts]); bf = [tuple(v.index for v in f.verts) for f in b.faces]; b.free(); nb_ = len(bv); me = D.meshes.new(nome); me.from_pydata([(0, 0, -5)] * (nb_ * n), [], [tuple(i * nb_ + k_ for k_ in f) for i in range(n) for f in bf]); o = q.obj(nome, me, m, liso=True); o['viva'] = 1; o.location = P; c0 = np.repeat(pts, por, 0); T0 = np.repeat(np.asarray(t0, float), por); vida, fase, R_ = g.uniform(.16, .5, n), g.uniform(0, 1, n), g.uniform(*r, n); an = g.uniform(0, 6.28, (n, 40)); im = g.random(n)
    def f(fr):
        t = fr / 24; u = (t - T0) / vida + fase; c_ = np.clip(np.floor(u).astype(int), 0, 39); s = u % 1; a_ = an[np.arange(n), c_]; viva = (t > T0) & (im < k(t)); d = lado * (1.0 + .35 * np.sin(a_ * 7)); c = c0 + np.stack([d * np.cos(a_), d * np.sin(a_), 0 * d], 1); c[:, 2] = .0009; rr = R_ * np.minimum(1, s * 3) * (s < .93) * (1 + .4 * s); c[~viva] = (0, 0, -5); me.vertices.foreach_set('co', (c[:, None] + bv[None] * rr[:, None, None]).astype(np.float32).ravel()); me.update()
    K.por_quadro(f); f(0); return o
