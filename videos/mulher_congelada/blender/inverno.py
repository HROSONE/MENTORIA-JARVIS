"""Noite de inverno: chão de neve em relevo, estrada gelada com a vala, pinheiros carregados, casa de madeira acesa e lua."""
from base import *
_r = np.random.default_rng(11); _fa = [(_r.normal(0, 1, 2) * k, _r.uniform(0, 6.28), a) for k, a in ((.18, .16), (.35, .09), (.8, .045), (1.6, .022), (3.4, .010), (6.5, .005)) for _ in range(3)]
def onda(x, y): return sum(a * np.sin(k[0] * x + k[1] * y + p) for k, p, a in _fa)
def h_estrada(x, y):
    """estrada ao longo de Y (meia largura 2,6 m), barranco de neve, vala funda do lado +X e campo"""
    ax = np.abs(x); st = lambda v, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((v - a) / (b - a), 0, 1)); tr = sum(np.exp(-((x - c) / .16) ** 2) for c in (-1.62, -.28, .28, 1.62)) * -.022; est = tr + .010 * np.sin(y * 2.1 + x * 3) * .5; campo = onda(x, y) + .22; vala = -1.15 * st(x, 3.05, 3.9) * (1 - st(x, 5.1, 6.4)); barr = .30 * np.exp(-((ax - 2.95) / .34) ** 2) * (1 + .3 * np.sin(y * 1.7)) * (1 - .92 * np.exp(-((y + .2) / 2.3) ** 4) * (x > 0)); k = st(ax, 2.5, 3.3); return est * (1 - k) + campo * k * (.4 + .6 * st(ax, 4, 9)) + barr + vala + .8 * st(ax, 9, 26)
def malha_neve(nome, h, x0, x1, y0, y1, dx, mat, furos=None):
    xs, ys = np.arange(x0, x1 + dx, dx), np.arange(y0, y1 + dx, dx); X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = h(X, Y); Z = Z + (furos(X, Y) if furos else 0); nx, ny = X.shape; i = np.arange(nx * ny).reshape(nx, ny); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); me = D.meshes.new(nome); me.vertices.add(nx * ny); me.vertices.foreach_set('co', np.stack([X, Y, Z], -1).astype(np.float32).ravel()); me.loops.add(len(F) * 4); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, len(F) * 4, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), 4, np.int32)); me.update(calc_edges=True); me.materials.append(mat); return q.obj(nome, me, liso=True)
def m_neve(): return D.materials.get('neve') or K.cor('neve', (226, 236, 248), .62, spec=.35)
def pinheiro(semente=0, alto=7.0):
    """pinheiro de galhos em camadas com neve por cima; vira uma coleção para copiar"""
    n = f'pinheiro{semente}'
    if n in D.collections: return D.collections[n]
    r = np.random.default_rng(40 + semente); V_, F_, W_, G_ = [], [], [], []; mv = D.materials.get('agulha') or K.cor('agulha', (38, 66, 58), .8); mt = D.materials.get('tronco') or K.cor('tronco', (74, 56, 46), .85); cam_ = int(alto * 3.1)
    def folha(p, d, la, L, neve):
        Z_ = np.array([0, 0, 1.]); up = np.cross(la, d); up = up if up[2] > 0 else -up; b = len(W_) if neve else len(V_); A_, B_ = (W_, G_) if neve else (V_, F_); w = L * (.20 if neve else .30); pts = []
        for i in range(4): u = i / 3; c = p + d * L * u - Z_ * L * .24 * u ** 2 + (up * (.030 + .035 * L) if neve else 0) * (1 - u * .8); ww = w * (1 - u) ** .8 * (1.0 if u else .55); pts += [c - la * ww - Z_ * (.03 if neve else .06) * L, c + up * (.02 if neve else 0), c + la * ww - Z_ * (.03 if neve else .06) * L]
        A_.extend(pts)
        for i in range(3):
            for j in range(2): a = b + i * 3 + j; B_.append((a, a + 1, a + 4, a + 3))
    for c in range(cam_):
        u = c / cam_; z = alto * (.10 + .88 * u); L = (1 - u) ** .85 * alto * .235 + .10; k = int(13 - 6 * u); a0 = r.uniform(0, 6.28)
        for i in range(k):
            a = a0 + 6.283 * i / k + r.normal(0, .12); d = np.array([math.cos(a), math.sin(a), -.12 - .20 * (1 - u) + r.normal(0, .06)]); d /= np.linalg.norm(d); la = np.array([-math.sin(a), math.cos(a), 0]); l_ = L * r.uniform(.78, 1.12); p = np.array([0, 0, z + r.normal(0, .06)]); folha(p, d, la, l_, False)
            for e in (-1, 1): d2 = d + la * e * .75; d2 /= np.linalg.norm(d2); folha(p + d * l_ * .35, d2, np.cross(d2, [0, 0, 1.]), l_ * .52, False)
            if r.random() < .82: folha(p, d, la, l_ * .92, True); folha(p + d * l_ * .35, d, la, l_ * .5, True)
    col = D.collections.new(n)
    for nm, A_, B_, m in ((n + '_f', V_, F_, mv), (n + '_n', W_, G_, m_neve())): me = D.meshes.new(nm); me.from_pydata([tuple(p) for p in A_], [], B_); me.materials.append(m); [setattr(f, 'use_smooth', True) for f in me.polygons]; col.objects.link(D.objects.new(nm, me))
    t = q.torno(n + '_t', [(alto * .022, 0), (alto * .016, alto * .3), (.012, alto * .97), (0, alto * .98)], mt, 10); [c_.objects.unlink(t) for c_ in list(t.users_collection)]; col.objects.link(t); return col
def planta(semente, x, y, z, esc=1.0, giro=0):
    v = q.vazio('pin', (x, y, z), (0, 0, math.radians(giro))); v.scale = (esc,) * 3
    for o in pinheiro(semente).objects: c = o.copy(); q.colecao('mata').objects.link(c); c.parent = v
    return v
def mata(P, h, semente=5):
    r = random.Random(semente); [planta(r.randrange(3), x, y, float(h(np.array(x), np.array(y))) - .08, r.uniform(.75, 1.35), r.uniform(0, 360)) for x, y in P]
def noite(neblina=.010, lua=(-.55, .35, -.75), forca=2.9, expo=.35, ceu='rogland_moonlit_night', fc=.62):
    s = K.novo(.18, ceu=ceu, forca=fc, cor=(.50, .70, 1.0), sol=forca, sol_cor=(.60, .76, 1.0), sol_dir=lua, neblina=neblina, cor_neblina=(.10, .17, .30)); s['expo'] = expo; return s
def casa(x, y, z=0.0, giro=0):
    """casinha de madeira com varanda, porta azul-clara, janelas acesas, neve no telhado e no corrimão. A porta fica em (x, y) olhando para -Y (antes do giro)"""
    v = q.vazio('casa', (x, y, z), (0, 0, math.radians(giro))); velho = q.PAI[0]; q.PAI[0] = v; w = K.cor('tabua_casa', (142, 62, 48), .7); br = K.cor('branco_casa', (226, 230, 234), .5); po = K.cor('porta_casa', (120, 176, 214), .42); deck = K.cor('deck', (128, 104, 86), .75); esc = K.cor('telha', (58, 62, 72), .8); lat = q.mat('latao', (212, 172, 92), .25, 1); n = m_neve(); jan = K.tela('luz_janela', None, 5.5, (255, 190, 104))
    for i in range(24): q.caixa('tabua', (0, 0.10 + .012 * (i % 2 == 0) * 0, .45 + i * .118), (6.4, .10, .112), w, bisel=.006) if not (.45 + i * .118 < 2.52) else [q.caixa('tabua', ((a + b) / 2, .10, .45 + i * .118), (b - a, .10, .112), w, bisel=.006) for a, b in ((-3.2, -2.35), (-1.15, -.50), (.50, 1.25), (2.45, 3.2))] if 1.15 < .45 + i * .118 else [q.caixa('tabua', ((a + b) / 2, .10, .45 + i * .118), (b - a, .10, .112), w, bisel=.006) for a, b in ((-3.2, -.50), (.50, 3.2))]
    for sx in (-1, 1): q.caixa('lateral', (sx * 3.17, 2.6, 1.80), (.10, 5.0, 2.8), w, bisel=.01)
    q.caixa('fundo_c', (0, 5.0, 1.8), (6.4, .10, 2.8), w); q.caixa('folha_porta', (0, .09, 1.42), (.94, .055, 2.02), po, bisel=.008); [q.caixa('almofada', (sx * .21, .058, zz), (.30, .02, hh), po, bisel=.008) for sx in (-1, 1) for zz, hh in ((.92, .74), (1.55, .30))]; q.caixa('vidro_p', (0, .058, 2.08), (.62, .012, .38), jan, bisel=.004); q.torno('macaneta', [(0, .05), (.022, .046), (.030, .030), (.022, .012), (.010, 0)], lat, 24, (.36, .062, 1.38), (math.pi / 2, 0, 0))
    for sx in (-1, 1): q.caixa('batente', (sx * .53, .05, 1.45), (.10, .12, 2.14), br, bisel=.006)
    q.caixa('batente_t', (0, .05, 2.54), (1.24, .13, .13), br, bisel=.006); q.caixa('tapete', (0, -.42, .425), (.92, .52, .018), K.cor('tapete', (74, 88, 104), .95), bisel=.006)
    for cx in (-1.75, 1.85):
        q.caixa('vidro_j', (cx, .12, 1.80), (1.10, .02, 1.20), jan, bisel=0); [q.caixa('mold', (cx + sx * .58, .045, 1.80), (.09, .09, 1.36), br, bisel=.005) for sx in (-1, 1)]; [q.caixa('mold', (cx, .045, zz), (1.24, .10, .09), br, bisel=.005) for zz in (1.16, 2.44)]; q.caixa('pinz', (cx, .07, 1.80), (.035, .05, 1.20), br); q.caixa('pinz', (cx, .07, 1.80), (1.10, .05, .035), br); q.caixa('neve_j', (cx, .0, 1.235), (1.22, .16, .07), n, bisel=.03, seg=3)
    q.caixa('deck', (0, -.75, .36), (6.4, 1.65, .10), deck, bisel=.006); [q.caixa('degrau', (0, -1.72 - i * .28, .26 - i * .13), (1.5, .30, .06), deck, bisel=.006) for i in range(2)]; q.caixa('neve_d', (-2.0, -.80, .43), (2.4, 1.55, .06), n, bisel=.028, seg=3); q.caixa('neve_d', (2.0, -.80, .43), (2.4, 1.55, .06), n, bisel=.028, seg=3)
    for sx in (-3.1, -.85, .85, 3.1): q.caixa('poste', (sx, -1.5, 1.55), (.12, .12, 2.35), br, bisel=.008)
    for a, b in ((-3.1, -.85), (.85, 3.1)): q.caixa('corrimao', ((a + b) / 2, -1.5, 1.22), (b - a, .08, .06), br); q.caixa('neve_c', ((a + b) / 2, -1.5, 1.285), (b - a - .12, .12, .075), n, bisel=.035, seg=3); [q.caixa('balaustre', (a + .16 + i * .16, -1.5, .82), (.035, .035, .80), br) for i in range(int((b - a - .2) / .16))]
    q.caixa('saia_d', (0, -1.55, .10), (6.4, .06, .50), deck); [q.caixa('saia_l', (sx * 3.17, -.75, .10), (.06, 1.65, .50), deck) for sx in (-1, 1)]; q.caixa('base_c', (0, 2.6, .20), (6.3, 4.9, .55), esc); [q.caixa('monte', (sx * 2.0, -1.72, .05), (2.5, .55, .34), n, bisel=.15, seg=5) for sx in (-1, 1)]
    T_i = math.radians(27); L = 3.9
    q.caixa('forro', (0, -.75, 2.78), (6.6, 1.75, .06), br)
    for sx in (-1, 1): a = q.caixa('telhado', (sx * 1.72, 1.7, 3.72), (L, 7.2, .10), esc); a.rotation_euler = (0, sx * T_i, 0); a = q.caixa('neve_t', (sx * 1.74, 1.7, 3.88), (L - .1, 7.15, .26), n, bisel=.11, seg=5); a.rotation_euler = (0, sx * T_i, 0)
    me = D.meshes.new('oitao'); me.from_pydata([(-3.2, .06, 3.2), (3.2, .06, 3.2), (0, .06, 4.9)], [], [(0, 1, 2)]); q.obj('oitao', me, w); q.caixa('chamine', (1.5, 2.6, 4.7), (.6, .6, 1.8), K.cor('tijolo', (120, 70, 60), .85)); q.caixa('neve_ch', (1.5, 2.6, 5.66), (.68, .68, .16), n, bisel=.07, seg=4)
    q.torno('arandela', [(0, .16), (.05, .15), (.075, .10), (.075, -.02), (.05, -.05), (0, -.05)], K.tela('luz_arandela', None, 14, (255, 214, 150)), 24, (.82, .0, 2.12)); q.PAI[0] = velho
    M_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(giro), 4, 'Z'); K.luz('l_porta', 'ponto', M_ @ V(.80, -.32, 2.05), 34, (1, .74, .42), raio=.07); K.luz('l_jan', 'area', M_ @ V(-1.75, -.1, 1.8), 26, (1, .70, .38), M_ @ V(-1.9, -4, .2), 1.1, reflete=False); return v
CH = {}
def sedan(cor='azul'):
    """carro grande da biblioteca com faróis; devolve o vazio (frente em -Y)"""
    import cidade3d as C; C.carrega_rua(); return C.carro('wagon', cor, 0, 0, 0)
