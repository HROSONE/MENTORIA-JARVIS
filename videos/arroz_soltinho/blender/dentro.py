"""DENTRO DO GRÃO: túnel de grânulos de amido, grãos gigantes e os fios que grudam. Fica longe da cozinha (z = -20), com luz própria."""
from corte import *
from poses import _D
OD = np.array([0, 0, -20.])
def pedras(nome, C, R, m, semente=1, lados=3, giros=True, vivo=None):
    """grânulos arredondados de muitas faces, um por ponto C com raio R (malha única)"""
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=lados, radius=1.0); bv = np.array([v.co for v in b.verts]); bf = np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); g = np.random.default_rng(semente); n = len(C); D_ = g.normal(size=(n, 9, 3)); D_ /= np.linalg.norm(D_, axis=2, keepdims=True); h = g.uniform(.72, .95, (n, 9)); V_ = np.repeat(bv[None], n, 0)
    for k in range(9): p = np.einsum('nvj,nj->nv', V_, D_[:, k]) - h[:, k:k + 1]; V_ = V_ - np.maximum(p, 0)[..., None] * D_[:, k][:, None] * .55        # facetas: cada grânulo encosta nos vizinhos
    B_ = V_; W = (B_ * np.asarray(R)[:, None, None] + np.asarray(C)[:, None]).astype(np.float32); F = (bf[None] + (np.arange(n) * len(bv))[:, None, None]).reshape(-1, 3); me = D.meshes.new(nome); me.vertices.add(W.shape[0] * W.shape[1]); me.loops.add(F.size); me.polygons.add(len(F)); me.vertices.foreach_set('co', W.ravel()); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.uv_layers.new(name='UV'); me.materials.append(m); me.update(calc_edges=True); o = q.obj(nome, me); return o
def cristais(nome, C, R, m, semente=1, tipos=14):
    """grânulos de amido de arroz como são no microscópio: poliedros de faces planas, com a quina levemente quebrada"""
    g = np.random.default_rng(semente); n = len(C); W, F, base = [], [], 0; qual = g.integers(0, tipos, n)
    for k in range(tipos):
        p = g.normal(size=(15, 3)); p /= np.linalg.norm(p, axis=1, keepdims=True); p *= g.uniform(.86, 1.08, (15, 1)); b = bmesh.new(); [b.verts.new(x) for x in p]; r_ = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.dissolve_limit(b, angle_limit=.30, verts=b.verts, edges=b.edges); bmesh.ops.bevel(b, geom=list(b.edges), offset=.045, segments=2, profile=.6, affect='EDGES'); bmesh.ops.triangulate(b, faces=b.faces); b.verts.index_update(); v = np.array([x.co for x in b.verts]); f = np.array([[x.index for x in y.verts] for y in b.faces]); b.free()
        ix = np.where(qual == k)[0]; Q_ = g.normal(size=(len(ix), 4)); Q_ /= np.linalg.norm(Q_, axis=1, keepdims=True); w, x, y, z = Q_.T; M_r = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)
        V_ = np.einsum('nij,vj->nvi', M_r, v) * np.asarray(R)[ix, None, None] + np.asarray(C)[ix, None]; W.append(V_.reshape(-1, 3)); F.append((f[None] + (np.arange(len(ix)) * len(v))[:, None, None]).reshape(-1, 3) + base); base += len(ix) * len(v)
    W, F = np.concatenate(W).astype(np.float32), np.concatenate(F); me = D.meshes.new(nome); me.vertices.add(len(W)); me.loops.add(F.size); me.polygons.add(len(F)); me.vertices.foreach_set('co', W.ravel()); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3)); me.polygons.foreach_set('use_smooth', np.zeros(len(F), bool)); me.uv_layers.new(name='UV'); me.materials.append(m); me.update(calc_edges=True); return q.obj(nome, me)
def m_amido(n, cor, rug=.3, v=.5): return D.materials.get('grao_' + n) or C.verniz(q.mat('grao_' + n, cor, rug, spec=.5), v, .10)
def tunel(comp=9.0, raio=.62, semente=3):
    """parede de grânulos em volta do eixo x; curva suave. eixo(x) = centro"""
    g = np.random.default_rng(semente); eixo = lambda x: OD + np.array([x, .28 * math.sin(x * .55), .16 * math.sin(x * .8 + 1)]); C_, R_ = [], []
    for k in range(5200): x = g.uniform(-.6, comp); a = g.uniform(0, 6.283); r = g.uniform(.085, .165) * (1 if g.random() > .25 else .6); d = raio * (1 + .10 * math.sin(3 * a + x * 1.7) + g.uniform(0, .55)); C_.append(eixo(x) + [0, d * math.cos(a), d * math.sin(a)]); R_.append(r)
    C_, R_ = np.array(C_), np.array(R_); t = g.choice(4, len(C_), p=(.40, .28, .20, .12)); [cristais(f'gra{k}', C_[t == k], R_[t == k] * 1.08, cristal('amido', 133, (255, 236, 200)) if k == 3 else m_amido(f'am{k}', c, .20, .8), k + 1) for k, c in enumerate(((255, 252, 244), (255, 247, 232), (244, 250, 255), None))]    # 1 em cada 8 é cristal transparente: brilha sem pesar
    n_, m_ = 90, 40; ex = [eixo(-1.0 + (comp + 1.3) * i / n_) for i in range(n_ + 1)]; P_ = [tuple(e + [0, 1.32 * math.cos(6.28318 * j / m_), 1.32 * math.sin(6.28318 * j / m_)]) for e in ex for j in range(m_)]; mt = D.meshes.new('casca'); mt.from_pydata(P_, [], [(i * m_ + j, (i + 1) * m_ + j, (i + 1) * m_ + (j + 1) % m_, i * m_ + (j + 1) % m_) for i in range(n_) for j in range(m_)]); q.obj('casca', mt, q.emissor('luz_casca', (255, 150, 52), .85), liso=True)    # luz dourada que escapa pelas frestas
    for x in (-1.0, comp + .3): q.torno(f'tampa{x}', [(0, 0), (1.6, 0)], q.emissor(f'luz_fim{x}', (255, 226, 176), 2.6), 32, tuple(eixo(x))).rotation_euler = (0, math.pi / 2, 0)
    return eixo
def gigante(nome, N, pose, cor=(250, 246, 234), esc=1.0, gordo=1.0, semente=1):
    """grão de arroz do tamanho de um travesseiro, com sulcos e miolo branco. pose(t) -> (centro, eixo x, escala)"""
    n, m_ = 150, 90; g = random.Random(semente); f_ = [g.uniform(0, 6) for _ in range(6)]; P, F = [], []
    for i in range(n + 1):
        x = -1 + 2 * i / n; kx = max(0, 1 - abs(x) ** 5.0) ** .45
        for j in range(m_): a = 2 * math.pi * j / m_; r = .215 * gordo * kx * (1 + .10 * math.cos(2 * a + f_[0]) + .045 * math.cos(3 * a + f_[1] + x) + .012 * math.sin(17 * a + f_[2] + x * 2) + .05 * noise.noise((x * 2.2, math.cos(a) * 1.2, math.sin(a) * 1.2 + semente)) + .012 * noise.noise((x * 9, math.cos(a) * 6, math.sin(a) * 6))); P.append((x, r * math.cos(a) + .05 * (1 - x * x) - .025, r * math.sin(a)))
    F = [(i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) * m_ + (j + 1) % m_, (i + 1) * m_ + j) for i in range(n) for j in range(m_)]; me = D.meshes.new(nome); me.from_pydata(P, [], F); o = q.obj(nome, me, m_amido('gig', cor, .34, .45), liso=True)
    for f in range(N): p, x, e = pose(f / 24); segue_um(o, OD + p, x, f, (0, 0, 1)); o.scale = (e * esc,) * 3; o.keyframe_insert('scale', frame=f)
    return o
def luz_dentro(c, k=1.0, cor=(1, .80, .52)):
    c = np.array(c, float); s = bpy.context.scene; brilha(E.preenche('d1', tuple(c + [.6, 2.6, 1.8]), tuple(c), 150 * k, .8, (1, .93, .82))); E.preenche('d2', tuple(c + [-2.2, -1.6, .4]), tuple(c), 60 * k, 1.4, (.62, .82, 1)); E.preenche('d3', tuple(c + [1.8, -1.8, -.6]), tuple(c), 45 * k, 1.0, cor)
def fios_amido(nome, N, A, B, forca, n=26, semente=2):
    """fios brilhantes entre dois pontos móveis A(t), B(t) (centro das faces que se olham); forca(t) 0..1 = quanto já esticaram"""
    g = np.random.default_rng(semente); k_, m_ = 7, 26; oa, ob_ = g.normal(size=(n, 3)) * [.40, .02, .09], g.normal(size=(n, 3)) * [.40, .02, .09]; ra = g.uniform(.0035, .010, n); at = g.uniform(0, .5, n); fa = g.uniform(0, 6.28, (n, 2)); me = D.meshes.new(nome); F = [(i * m_ * k_ + j * k_ + l, i * m_ * k_ + j * k_ + (l + 1) % k_, i * m_ * k_ + (j + 1) * k_ + (l + 1) % k_, i * m_ * k_ + (j + 1) * k_ + l) for i in range(n) for j in range(m_ - 1) for l in range(k_)]; me.from_pydata([(0, 0, 0)] * (n * m_ * k_), [], F); o = q.obj(nome, me, q.emissor('luz_fio', (255, 214, 140), 1.6), liso=True); o['viva'] = 1; s = np.linspace(0, 1, m_); an = np.arange(k_) * 2 * math.pi / k_
    def f(fr):
        t = fr / 24; a, b = np.array(A(t)), np.array(B(t)); w = np.clip((forca(t) - at) / .5, 0, 1); p0, p1 = a + oa, b + ob_; p1 = p0 + (p1 - p0) * w[:, None]; c = p0[:, None] + (p1 - p0)[:, None] * s[None, :, None]; ond = np.sin(np.pi * s)[None] * .05; c[..., 2] += ond * np.sin(fa[:, :1] + s * 7 + t * 2.2) - .05 * np.sin(np.pi * s); c[..., 0] += ond * np.cos(fa[:, 1:] + s * 6 - t * 1.7); r = ra[:, None] * (1 + 1.6 * (2 * s - 1) ** 6) * (w[:, None] > .01); y = np.zeros_like(c); y[..., 0] = 1; z = np.zeros_like(c); z[..., 2] = 1; v = c[:, :, None] + r[..., None, None] * (y[:, :, None] * np.cos(an)[None, None, :, None] + z[:, :, None] * np.sin(an)[None, None, :, None]); me.vertices.foreach_set('co', (v + OD).astype(np.float32).ravel()); me.update()
    K.por_quadro(f); f(0); return o
