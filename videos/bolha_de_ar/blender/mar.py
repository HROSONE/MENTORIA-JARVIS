"""o mar: água azul com neblina, superfície que mexe lá em cima (faz a luz dançar no casco e na areia), fundo de areia, peixes"""
from base import *
AGUA = (.022, .200, .370)
def dentro(sup=6.5, fundo=-1.6, nev=.075, sol=20, forca=.80, expo=.0, claro=1.0, sol_dir=(.30, .42, -.86), areia=True, lado=30, cen=(0, 0)):
    s = K.novo(.16, neblina=nev, cor_neblina=tuple(c * claro for c in AGUA), forca=0); q.ceu(TX + 'mar.hdr', forca * claro, 0, sol=sol, sol_cor=(.42, .86, 1), sol_dir=sol_dir); s['expo'] = expo; E.AJUSTE[:] = [.16, 0, nev, *(c * claro for c in AGUA), .55, 1]
    D.objects['sol'].data.angle = .0035                                                      # sol pequeno: as linhas de luz ficam nítidas
    if sup is not None: superficie(sup, cen=cen)
    if areia: chao_areia(fundo, lado, cen)
    return s
def superficie(z=6.5, lado=22, cel=.46, fecha=.92, semente=2, cen=(0, 0)):
    """folha de placas claras que dançam; o sol passa pelas frestas e desenha as linhas de luz da água"""
    r = np.random.default_rng(semente); n = int(lado / cel); g = np.stack(np.meshgrid(np.arange(n), np.arange(n), indexing='ij'), -1).astype(float); P0 = (g + r.uniform(.05, .95, g.shape) - n / 2) * cel; a = r.uniform(0, 6.28, P0.shape); w = r.uniform(1.2, 2.6, P0.shape); K1 = 20; FE = r.uniform(0, .10, (n, n)); th = np.linspace(0, 2 * np.pi, K1, endpoint=False); U_ = np.stack([np.cos(th), np.sin(th)], 1); viz = [(x, y) for x in (-2, -1, 0, 1, 2) for y in (-2, -1, 0, 1, 2) if x or y]
    def malha(f):
        """célula de cada ponto: em cada direção, até a metade do caminho para o vizinho mais perto"""
        P = P0 + .20 * cel * np.sin(a + w * f / 30); R_ = np.full((n, n, K1), cel * .9)
        for x, y in viz: d = np.roll(P, (-x, -y), (0, 1)) - P; m = np.hypot(d[..., 0], d[..., 1]); c = (d @ U_.T) / m[..., None]; R_ = np.minimum(R_, np.where((c > .05) & (m[..., None] < cel * 4), m[..., None] / 2 / np.maximum(c, .05), cel * .9))
        R_ = (R_ * 4 + np.roll(R_, 1, 2) + np.roll(R_, -1, 2)) / 6 * (fecha - FE[..., None]); X = np.concatenate([P[..., None, :] + R_[..., None] * U_ + np.array(cen), np.full((n, n, K1, 1), z)], -1); return X.reshape(-1, 3)
    F_ = [(i * K1, i * K1 + k, i * K1 + k + 1) for i in range(n * n) for k in range(1, K1 - 1)]; o = viva('sup', K.cor('sup_m', (30, 140, 205), .9, spec=0), malha(0), F_); K.por_quadro(lambda f: (o.data.vertices.foreach_set('co', malha(f).astype(np.float32).ravel()), o.data.update())); return o
def chao_areia(z=-1.6, lado=30, cen=(0, 0), n=150, semente=4, buraco=None):
    x = np.linspace(-lado / 2, lado / 2, n); X, Y = np.meshgrid(x + cen[0], x + cen[1]); h = .10 * np.sin(X * .7 + .5 * np.sin(Y * .6)) + .07 * np.sin(Y * .9 + X * .3) + .022 * np.sin((X * .8 + Y * .5) * 9 + 1.2 * np.sin(Y * 1.7)); me = D.meshes.new('areia'); me.from_pydata([(a, b, z + c) for a, b, c in zip(X.ravel(), Y.ravel(), h.ravel())], [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]); u = me.uv_layers.new(name='UV'); [setattr(u.data[l.index], 'uv', (me.vertices[l.vertex_index].co.x / 2.2, me.vertices[l.vertex_index].co.y / 2.2)) for l in me.loops]
    o = q.obj('areia', me, K.tx('coast_sand_01', 2.2, 'areia_m', .9, 1.0), liso=True); r = np.random.default_rng(semente)
    m = K.tx('rocky_terrain_02', 1.2, 'pedra_m', .9, 1.0)
    for i in range(16): a, d = r.uniform(0, 6.28), r.uniform(2.2, lado * .36); pedra(f'pedra{i}', (cen[0] + math.cos(a) * d, cen[1] + math.sin(a) * d, z), r.uniform(.12, .5), m, i)
    return o
def pedra(nome, c, t, m, semente):
    from mathutils import noise
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    for v in bm.verts: k = 1 + .5 * noise.noise(v.co * 1.1 + V(semente * 7, 0, 0)) + .16 * noise.noise(v.co * 3.1 + V(0, semente * 5, 0)); v.co = V(v.co.x * k * 1.2, v.co.y * k, max(-.4, v.co.z * k * .62)) * t + Vector(c)
    me = D.meshes.new(nome); bm.to_mesh(me); bm.free(); u = me.uv_layers.new(name='UV'); [setattr(u.data[l.index], 'uv', (me.vertices[l.vertex_index].co.x + me.vertices[l.vertex_index].co.z * .6, me.vertices[l.vertex_index].co.y + me.vertices[l.vertex_index].co.z * .6)) for l in me.loops]; return q.obj(nome, me, m, liso=True)
def peixes(n, caminho, tam=.11, abre=.55, semente=1, cor=(196, 212, 222), dorso=(48, 84, 116)):
    """cardume: caminho(t) = centro no segundo t; cada peixe bate o rabo e segue a direção do cardume"""
    s = np.linspace(0, 1, 9); alt = np.array([.02, .10, .155, .17, .15, .11, .06, .035, .17]); esp = np.array([.01, .05, .07, .07, .06, .04, .02, .008, .004]); k_ = 8; an = np.linspace(0, 2 * np.pi, k_, endpoint=False); B = np.array([[(.5 - a, e * math.sin(t), h * math.cos(t)) for t in an] for a, h, e in zip(s, alt, esp)]); B[8, :, 0] -= .06; B[8, 0, 0] -= .05; B[8, 4, 0] -= .05; B = B.reshape(-1, 3)
    F1 = [(i * k_ + j, i * k_ + (j + 1) % k_, (i + 1) * k_ + (j + 1) % k_, (i + 1) * k_ + j) for i in range(8) for j in range(k_)]; r = np.random.default_rng(semente); O_ = r.normal(0, abre, (n, 3)) * (1, .7, .55); a = r.uniform(0, 6.28, n); T_ = tam * r.uniform(.75, 1.25, n); nb = len(B)
    def pos(f):
        t = f / 30; c, c2 = np.array(caminho(t)), np.array(caminho(t + .05)); d = un(c2 - c); L = un(np.cross([0, 0, 1.], d)); U = np.cross(d, L); X = np.repeat(B[None], n, 0); w = np.sin(t * 13 + a)[:, None]; X[:, :, 1] += .10 * w * (np.clip(.35 - X[:, :, 0], 0, 1) ** 1.6) + .02 * np.cos(t * 13 + a)[:, None]; X *= T_[:, None, None]; O = O_ + .05 * np.sin(t * 1.4 + a)[:, None]; return (c + O[:, None] + X[..., :1] * d + X[..., 1:2] * L + X[..., 2:] * U).reshape(-1, 3)
    m1 = K.cor('peixe', cor, .30, .25); m2 = K.cor('peixe_d', dorso, .4, .1); out = []
    for nm, m, sel in (('px_a', m1, [f for f in F1 if (B[list(f), 2].mean() <= .035)]), ('px_b', m2, [f for f in F1 if B[list(f), 2].mean() > .035])): o = viva(f'{nm}{semente}', m, pos(0), [tuple(v + i * nb for v in f) for i in range(n) for f in sel]); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; K.por_quadro(lambda f, o=o: (o.data.vertices.foreach_set('co', pos(f).astype(np.float32).ravel()), o.data.update())); out.append(o)
    return out
def luz_agua(c, f=1.0, frente=(0, -1)):
    """luz de cinema dentro d'água: principal suave e fria, contraluz do sol"""
    F = V(frente[0], frente[1], 0).normalized(); L = V(-F.y, F.x, 0); c = Vector(c); K.luz('principal', 'area', c + F * 1.5 + L * 1.0 + V(0, 0, 1.0), 30 * f, (.86, .96, 1), c, .9, reflete=False); K.luz('contra', 'area', c - F * 1.3 - L * .9 + V(0, 0, 1.2), 26 * f, (.55, .86, 1), c, .7, reflete=False)
def placa(loc, giro, larg=.9): K.quadro('placa_n', larg, larg * .375, K.foto('placa_n', TX + 'placa.png', .5, .4), loc, (0, 0, giro))
