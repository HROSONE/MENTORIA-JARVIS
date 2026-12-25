"""a avenida: prédios dos dois lados, tudo arrumado, tudo fechado, ninguém"""
import bpy, math, random, numpy as np
from mathutils import Vector
import estudio as E, quarto as q, cenarios as K, cidade3d as C
D = bpy.data; V = lambda *a: Vector(a); RUA, CALC = 7.0, 3.6                       # meia largura da rua e largura da calçada
def avenida(hora='dia', y0=-96, y1=132, cruz=30, forca=None, semente=3, cubinho=.4, perto=0, raio=22):
    """avenida ao longo de Y; cruzamento em y = cruz. hora: 'dia', 'tarde', 'noite' (apagada, só lua), 'madrugada'"""
    f = dict(dia=(3.6, 'kloofendal_48d_partly_cloudy_puresky', 9.0, (1, .94, .84), (-.17, .62, -.77)), tarde=(.62, 'belfast_sunset_puresky', 4.2, (1, .74, .46), (-.80, -.35, -.40)), noite=(.03, 'qwantani_night_puresky', .10, (.62, .76, 1), (.5, .3, -.8)), madrugada=(.35, 'kloofendal_misty_morning_puresky', .5, (1, .8, .62), (.75, -.5, -.18)))[hora]
    s = K.novo(cubinho, neblina=.0012 if hora != 'noite' else .0008, cor_neblina=dict(dia=(.62, .72, .82), tarde=(.80, .62, .46), noite=(.010, .016, .03), madrugada=(.46, .50, .58))[hora], ceu=f[1], forca=forca or f[0], sol=f[2], sol_cor=f[3], sol_dir=f[4]); M = C.materiais(); C.carrega_rua(); R = random.Random(semente); G = C.Malha(); X = RUA + CALC; cr0, cr1 = cruz - 6, cruz + 6
    # chão
    ch = C.Malha(); ch.folha('asf', (-RUA, y0 - 60, 0), (RUA, y0 - 60, 0), (RUA, y1 + 60, 0), (-RUA, y1 + 60, 0)); [ch.folha('asf', *p) for p in (((RUA, cr0, 0), (90, cr0, 0), (90, cr1, 0), (RUA, cr1, 0)), ((-90, cr0, 0), (-RUA, cr0, 0), (-RUA, cr1, 0), (-90, cr1, 0)))]
    for sx in (-1, 1):
        for a, b in ((y0 - 60, cr0), (cr1, y1 + 60)):
            c = (a + b) / 2; ch.caixa('calc', (sx * (RUA + .15 + CALC / 2), c, .075), (CALC - .3 + .3, b - a, .15), ('z0',)); ch.caixa('guia', (sx * (RUA + .09), c, .08), (.18, b - a + .02, .165), ('z0',)); ch.folha('laje', *[(sx * p[0], p[1], .14) for p in ((X, a), (90, a), (90, b), (X, b))][::sx])
    for y in np.arange(y0 - 58, y1 + 58, 6.0):
        if cr0 - 6 < y < cr1 + 6: continue
        [ch.caixa('fx', (x, y, .004), (.12, 2.4, .008), ('z0',)) for x in (-3.4, 3.4)]
    for a, b in ((y0 - 60, cr0 - 5), (cr1 + 5, y1 + 60)): [ch.caixa('fxa', (x, (a + b) / 2, .004), (.11, b - a, .008), ('z0',)) for x in (-.12, .12)]
    for yy in (cr0 - 2.4, cr1 + 2.4): [ch.caixa('fx', (x, yy, .004), (.42, 3.0, .008), ('z0',)) for x in np.arange(-RUA + .6, RUA - .2, .86)]
    for yy, sx in ((cr0 - 4.6, 1), (cr1 + 4.6, -1)): ch.caixa('fx', (sx * 3.5, yy, .004), (6.4, .38, .008), ('z0',))
    ch.cria('chao', M)
    # prédios
    L = []
    for sx in (-1, 1):
        y = y0; k = 0 if sx < 0 else 4
        while y < y1:
            if cr0 - 4 < y < cr1 + CALC: y = cr1 + CALC
            v = R.choice((3, 4, 4, 5, 6)); e = k % 9; w = C.ESTILOS[e]['w'] * v; lim = cr0 - CALC if y < cr0 else y1 + 30
            if y + w > lim: v = int((lim - y) / C.ESTILOS[e]['w']); w = v * C.ESTILOS[e]['w']
            if v < 2: y = cr1 + CALC if y < cr0 else y1 + 1; continue
            an = R.choice((2, 3, 5, 7, 8, 9, 11, 12, 14)) if abs(y) > 5 else R.choice((4, 7, 9)); C.predio(G, sx * X, y, -sx, e, v, R.uniform(11, 15), an, semente * 97 + k * 13 + (sx > 0), placa=k % 11); L.append((sx, y, w, an)); y += w + R.choice((0, 0, .8)); k += 1
        for i in range(7): C.predio(G, sx * (X + 26 + R.uniform(0, 8)), y0 + i * 34 + R.uniform(-4, 4), -sx, R.randrange(9), R.choice((5, 6, 7)), 14, R.choice((9, 12, 15, 18, 21)), 500 + i + 40 * (sx > 0), lojas=False)          # segunda fila, para o horizonte não ficar vazio
    for i in range(5): C.predio(G, -34 + i * 17, y1 + 66, 1, R.randrange(9), 4, 14, R.choice((8, 12, 16)), 800 + i, lojas=False); C.predio(G, -34 + i * 17, y0 - 82, 1, R.randrange(9), 4, 14, R.choice((8, 12, 16)), 900 + i, lojas=False)
    G.cria('cid', M)
    # carros parados, todos certinhos junto da guia
    for sx in (-1, 1):
        y = y0 - 20 + R.uniform(0, 3)
        while y < y1 + 30:
            k = R.choices(('hatchback', 'compact', 'sedan', 'suv', 'minivan', 'wagon', 'pickup', 'coupe'), (5, 4, 4, 3, 2, 2, 2, .6))[0]; y += 5.4 + R.choice((0, .3, .8, 6))
            if cr0 - 9 < y < cr1 + 9 or R.random() < .12: continue
            C.carro(k, R.choice(C.COR[k]), sx * (RUA - 1.18 + R.uniform(-.06, .06)), y, (180 if sx > 0 else 0) + R.uniform(-1, 1))
    # árvores com canteiro, postes e fios
    PT = C.Malha(); topo = {}
    for sx in (-1, 1):
        for i, y in enumerate(np.arange(y0 - 14, y1 + 40, 15.5)):
            if cr0 - 5 < y < cr1 + 5: continue
            if R.random() < .78: C.copia('arvore' if abs(y - perto) < raio else 'arvore_longe', (sx * (RUA + .95), y, .12), R.uniform(0, 360), R.uniform(.72, 1.08)); PT.caixa('terra', (sx * (RUA + .95), y, .152), (1.1, 1.1, .012), ('z0',))
        for y in np.arange(y0 - 22, y1 + 60, 31.0):
            x = sx * (RUA + .42); PT.caixa('laje', (x, y, 4.9), (.24, .24, 9.8)); [PT.caixa('laje', (x, y, h), (1.9, .10, .12)) for h in (9.3, 8.2)]; topo.setdefault(sx, []).append((x, y))
            if R.random() < .5: PT.caixa('ant', (x + sx * .1, y - .35, 7.4), (.55, .5, .8))
            PT.caixa('ant', (x - sx * .9, y, 8.7), (1.7, .06, .06)); PT.caixa('ant', (x - sx * 1.8, y, 8.68), (.62, .24, .10))
    PT.cria('poste', M); m = M['pre']
    for sx, P in topo.items():
        for (xa, ya), (xb, yb) in zip(P, P[1:]):
            for dx, h, b in ((-.85, 9.42, .35), (-.3, 9.42, .42), (.3, 9.42, .38), (.85, 9.42, .33), (-.5, 8.3, .5), (.5, 8.3, .55)): q.tubo('fio', C.fio(((xa + dx, ya, h), (xb + dx, yb, h)), barriga=b), .011, m)
            for h, b, r in ((6.7, .55, .022), (6.55, .75, .03), (6.4, .6, .018), (6.3, .9, .02)): q.tubo('fio', C.fio(((xa, ya, h), (xb, yb, h)), barriga=b), r, m)
            for _ in range(2): t = R.random(); q.tubo('fio', C.fio(((xa, ya, 6.6), (sx * X, ya + 4 + 20 * t, 4.4 + 2 * R.random())), barriga=.4), .010, m)
    # semáforos apagados no cruzamento
    SM = C.Malha()
    for sx, yy in ((1, cr0 - 1.0), (-1, cr1 + 1.0)):
        x = sx * (RUA + .5); SM.caixa('ant', (x, yy, 3.0), (.14, .14, 6.0)); SM.caixa('ant', (x - sx * 2.6, yy, 5.9), (5.2, .10, .10))
        for d in (5.0, .0): cx, cz = (x - sx * d, 5.35) if d else (x, 2.9); SM.caixa('pre', (cx, yy - sx * .12, cz), (.36, .20, 1.02)); [SM.caixa('esc', (cx, yy - sx * .225, cz + o), (.22, .02, .22)) for o in (-.31, 0, .31)]
    SM.cria('semaforo', M)
    # folhas que ninguém varreu
    r = np.random.default_rng(5); n = 26000; sx = r.choice((-1, 1), n); P = np.stack([sx * (RUA - .05 - np.abs(r.normal(0, .55, n))), r.uniform(y0 - 10, y1 + 10, n), np.full(n, .012)], 1); c = r.random(n) < .35; P[c, 0] = sx[c] * r.uniform(RUA + .3, X, c.sum()); P[c, 2] = .162; P[n - 2500:, 0] = r.uniform(-RUA, RUA, 2500); P[n - 2500:, 2] = .012; g = r.uniform(0, 2 * np.pi, n); t = r.uniform(.022, .042, n); u = np.stack([np.cos(g), np.sin(g), r.uniform(-.2, .2, n)], 1) * t[:, None]; w = np.stack([-np.sin(g), np.cos(g), r.uniform(-.2, .2, n)], 1) * (t * .5)[:, None]; F = np.stack([P - u - w, P + u - w, P + u + w, P - u + w], 1); fo = C.Malha(); v = r.random(n) < .86; uv = np.zeros((n, 4, 2)); fo.põe('folhas', F[v], uv[v]); fo.põe('folhas2', F[~v], uv[~v]); fo.cria('folhas', M)
    E.AJUSTE.append(1); s['expo'] = dict(dia=.05, tarde=0, noite=1.6, madrugada=.3)[hora]; return s, M, L
@E.cena('av', 6)
def av(cache):
    s, M, L = avenida('dia'); s.frame_start, s.frame_end = 0, 5; print('PREDIOS', L)
    for f, (p, a, l) in enumerate((((-4.5, -30, 1.6), (1.5, 20, 3.2), 26), ((9, -14, 1.55), (6, 10, 2.0), 30), ((0, -8, .5), (3, 8, 16), 18), ((4, -70, 38), (0, 0, 0), 28), ((-8.6, 12, 1.5), (3, 34, 4), 28), ((-2, -2, 1.5), (10.6, 4, 3.0), 28))): p, a = V(*p), V(*a); E.cam(f, p, a, l, (a - p).length, 11)
