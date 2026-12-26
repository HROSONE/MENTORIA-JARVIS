"""a avenida: prédios dos dois lados, tudo arrumado, tudo fechado, ninguém"""
import bpy, math, random, numpy as np
from mathutils import Vector
import json, os
import estudio as E, quarto as q, cenarios as K, cidade3d as C, roupas, atuar, veiculos as W, bichos as B
from cenas_hospital import pijama
from bichos import chave
D = bpy.data; V = lambda *a: Vector(a); RUA, CALC = 7.0, 3.6                       # meia largura da rua e largura da calçada
def avenida(hora='dia', y0=-96, y1=132, cruz=30, forca=None, semente=3, cubinho=.4, perto=0, raio=22, abandono=0):
    """avenida ao longo de Y; cruzamento em y = cruz. hora: 'dia', 'tarde', 'noite' (apagada, só lua), 'madrugada'"""
    f = dict(dia=(3.6, 'kloofendal_48d_partly_cloudy_puresky', 9.0, (1, .94, .84), (-.17, .62, -.77)), tarde=(2.0, 'belfast_sunset_puresky', 6.0, (1, .70, .40), (.12, -.93, -.34)), noite=(1.2, 'qwantani_night_puresky', 1.1, (.50, .68, 1), (.14, .50, -.85)), madrugada=(2.6, 'kloofendal_misty_morning_puresky', 1.6, (1, .66, .50), (.10, -.95, -.27)))[hora]
    s = K.novo(cubinho, neblina=.0012 if hora != 'noite' else .0008, cor_neblina=dict(dia=(.62, .72, .82), tarde=(.80, .62, .46), noite=(.020, .034, .062), madrugada=(.62, .58, .66))[hora], ceu=f[1], forca=forca or f[0], sol=f[2], sol_cor=f[3], sol_dir=f[4]); M = C.materiais(); C.carrega_rua(); R = random.Random(semente); G = C.Malha(); X = RUA + CALC; cr0, cr1 = cruz - 6, cruz + 6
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
    for sx in (-1, 1):                                                              # a rua que cruza também termina em prédios
        for i in range(3): C.predio(G, sx * (84 + 5 * (i % 2)), cr0 - 34 + i * 26, -sx, (i * 2 + (sx > 0)) % 9, 7, 13, (11, 8, 13)[i], 700 + i + 40 * (sx > 0), lojas=False)
        for x in np.arange(18, 80, 11.0): [C.copia('arvore_longe', (sx * (x + R.uniform(-2, 2)), yy, .12), R.uniform(0, 360), R.uniform(.7, 1.0)) for yy in (cr0 - 1.6, cr1 + 1.6) if R.random() < .8]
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
    if abandono: C.empoeira(abandono); C.mato(M, RUA, y0 - 20, y1 + 20, (0, 0))
    E.AJUSTE.append(1); s['expo'] = dict(dia=.05, tarde=.35, noite=.6, madrugada=.4)[hora]; return s, M, L
@E.cena('av', 6)
def av(cache):
    s, M, L = avenida('dia'); s.frame_start, s.frame_end = 0, 5; print('PREDIOS', L)
    for f, (p, a, l) in enumerate((((-4.5, -30, 1.6), (1.5, 20, 3.2), 26), ((9, -14, 1.55), (6, 10, 2.0), 30), ((0, -8, .5), (3, 8, 16), 18), ((4, -70, 38), (0, 0, 0), 28), ((-8.6, 12, 1.5), (3, 34, 4), 28), ((-2, -2, 1.5), (10.6, 4, 3.0), 28))): p, a = V(*p), V(*a); E.cam(f, p, a, l, (a - p).length, 11)

LIN = {c['id']: c for c in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../linha.json'))['cenas']}
def qs(i, folga=.4): return round((LIN[i]['t1'] - LIN[i]['t0'] + folga) * 24)                                # quadros da cena, com um pouco de sobra para o corte
def menino(veic, pts, andado, N, capacete=False, mochila=False, casa=False, **k):
    A = E.ator((0, 0, 0), 0); casa or (pijama(), roupas.moletom(A, (0, 0, 0), 0)); capacete and roupas.capacete(A); mochila and roupas.mochila(A); v = getattr(W, veic)(A, W.Trilho(pts, andado)); v.K.update(k.pop('K', {})); [setattr(v, a, b) for a, b in k.items()]; v.anima(0, N - 1); A.gravar(0, N - 1, lambda t: v.pose(A, t), pre=0, segura=0); atuar.piscadas(A, 0, N - 1, semente=len(pts) + N); return A, v
def mira(A, v, N, L):
    """para onde ele olha: L = [(t, (x, y, z) no mundo ou None = reto em frente)]"""
    for f in range(0, N, 6):
        t = f / 24; p = L[0][1]
        for a, b in L:
            if t >= a: p = b
        if p is None: _, o, g = v.onde(t); g = math.radians(g); p = (o[0] + math.sin(g) * 9, o[1] - math.cos(g) * 9, 1.1)
        A.olhar(f, V(*p))
def voo(N, P, A_, lente, ab=8, foco=None, suave=True):
    """câmera por chaves: P e A_ = [(t, (x, y, z))]; lente = número ou [(t, mm)]"""
    v = lambda L, t: V(*[chave([(a, p[i]) for a, p in L], t) for i in range(3)])
    for f in range(N):
        t = f / 24; p, a = v(P, t), v(A_, t); l = chave(lente, t) if isinstance(lente, list) else lente; fo = (foco(t) - p).length if foco else (a - p).length; E.cam(f, p, a, l, fo, ab)
@E.cena('e1', qs('e1'))
def e1(cache):
    """a avenida inteira vazia, ele um pontinho no meio; um caramelo atravessa sem pressa"""
    N = qs('e1'); s, M, _ = avenida('dia', perto=-42); s.frame_start, s.frame_end = 0, N - 1; T = N / 24
    A, v = menino('Cadeira', [(-.4, -52), (-.4, -47), (-.4, -42)], [(0, 0), (T, 3.0)], N, K=dict(olha=[(1.5, 0), (3, -22)])); mira(A, v, N, [(0, None), (2.2, (2, -30, .5))]); A.ligar()
    B.Cao([(6.2, -33), (2, -32.6), (-2, -33.2), (-6, -33)], [(0, .5), (T, 4.6)], ).K['vira'] = [(2, 0), (3.2, 38)]
    voo(N, [(0, (-3.2, -88, 40)), (T * .92, (.9, -55.2, 2.3)), (T, (.9, -54.6, 2.2))], [(0, (0, -38, 0)), (T * .62, (-.3, -46, .8)), (T * .92, (-.5, -36, 1.3)), (T, (-.5, -36, 1.3))], [(0, 26), (T, 30)], 11, lambda t: V(-.4, -47, 1))
@E.cena('e2', qs('e2'))
def e2(cache):
    """carros bem estacionados, portas fechadas: a câmera anda do lado dele"""
    N = qs('e2'); s, M, _ = avenida('dia', perto=-20); s.frame_start, s.frame_end = 0, N - 1; T = N / 24
    A, v = menino('Cadeira', [(-2.6, -34), (-2.6, -24), (-2.6, -14)], [(0, 1), (T, 1 + T * .85)], N, K=dict(olha=[(.8, 0), (1.6, 42), (3.4, 48), (4.3, 5), (5.4, -30), (6.6, 36)], baixa=[(0, 2), (3, 6), (5, 0)])); mira(A, v, N, [(0, None), (1, (-7, -28, 1)), (4, None), (5, (6, -20, 2)), (6.2, (-7, -20, 1.6))]); A.ligar()
    y = lambda t: v.onde(t)[1][1]; voo(N, [(t, (1.5 - .5 * t / T, y(t) + 1.6 - .9 * t / T, 1.35)) for t in np.linspace(0, T, 30)], [(t, (-3.6, y(t) - .1, .95)) for t in np.linspace(0, T, 30)], 34, 4, lambda t: V(-2.6, y(t), 1))
@E.cena('e3', qs('e3'))
def e3(cache):
    """janelas e mais janelas, todas de cortina fechada, girando em volta dele"""
    N = qs('e3'); s, M, _ = avenida('dia', perto=-8); s.frame_start, s.frame_end = 0, N - 1; T = N / 24
    A, v = menino('Cadeira', [(0, -12), (0, -8)], [(0, .2), (1.2, 1.0), (T, 1.0)], N, maos='colo', K=dict(olha=[(1.0, 0), (2.6, 40), (4.2, 44), (6.4, -44)], baixa=[(.6, 0), (2.2, -30), (6, -32)])); mira(A, v, N, [(0, (-9, 2, 9)), (3.4, (0, 14, 14)), (5.0, (10, 2, 12))]); A.ligar()
    o = v.onde(T)[1]; voo(N, [(t, (o[0] + 1.75 * math.sin(math.radians(a)), o[1] + 1.75 * math.cos(math.radians(a)), .42)) for t, a in ((0, 40), (T, -62))], [(t, (o[0] - 3.6 * math.sin(math.radians(a)), o[1] - 3.6 * math.cos(math.radians(a)), 3.9)) for t, a in ((0, 40), (T, -62))], 17, 8, lambda t: V(*o, 1.1))
@E.cena('f1', qs('f1'))
def f1(cache):
    """no cruzamento, pensando para onde ir (os ícones entram na edição)"""
    N = qs('f1'); s, M, _ = avenida('dia', perto=30, raio=18); s.frame_start, s.frame_end = 0, N - 1; T = N / 24; s['expo'] = .15
    A, v = menino('Cadeira', [(0, 29.5)], None, N, maos='colo', K=dict(olha=[(.6, 0), (1.6, 50), (3.0, 52), (4.2, -48), (5.8, -50), (7.0, 0)], baixa=[(1, 0), (2, -10), (6, -8), (7.4, 6)])); mira(A, v, N, [(0, None), (1.2, (12, 24, 6)), (3.6, (-12, 24, 6)), (6.6, None)]); A.ligar()
    voo(N, [(t, (4.4 * math.sin(math.radians(a)), 29.5 - 4.4 * math.cos(math.radians(a)), z)) for t, a, z in ((0, -58, 1.9), (T / 2, 0, 1.5), (T, 58, 1.7))], [(0, (0, 29.6, 1.35)), (T, (0, 29.6, 1.35))], 26, 5)
@E.cena('i5', qs('i5'))
def i5(cache):
    """a onça anda no meio da avenida apagada, dona da rua; só a lua"""
    N = qs('i5', 1.2); s, M, _ = avenida('noite', perto=-10, raio=16); s.frame_start, s.frame_end = 0, N - 1; T = N / 24
    B.Onca([(.6, -26), (.2, -18), (-.3, -8)], [(0, 1.5), (T, 1.5 + T * 1.15)]).K.update(cabeca=[(0, 6), (2, 2)], vira=[(1.0, 0), (2.2, -24)])
    voo(N, [(0, (-2.6, -10.5, 7.4)), (T, (-1.6, -12.5, 5.2))], [(0, (.5, -23.5, .3)), (T, (.2, -20.5, .5))], 46, 9)
@E.cena('j2', qs('j2'))
def j2(cache):
    """carros que ninguém liga há quarenta dias: poeira, mato na roda (o frasco de gasolina entra em corte, na edição)"""
    N = qs('j2'); s, M, _ = avenida('dia', perto=-18, abandono=.5); s.frame_start, s.frame_end = 0, N - 1; T = N / 24
    voo(N, [(0, (-2.8, -37, .5)), (T * .55, (-3.0, -25, .75)), (T, (-2.4, -14, 1.5))], [(0, (-6.1, -31.5, .5)), (T * .55, (-6.2, -20.5, .65)), (T, (-5.8, -8, .9))], [(0, 30), (T, 34)], 5)
@E.cena('k1', qs('k1'))
def k1(cache):
    """dia 47: capacete apertado, bicicleta, a avenida com mato nas rachaduras"""
    N = qs('k1'); s, M, _ = avenida('dia', perto=-14, abandono=.55); s.frame_start, s.frame_end = 0, N - 1; T = N / 24
    A, v = menino('Bicicleta', [(-1.2, -44), (-.6, -28), (.5, -12), (0, 6)], [(0, 1), (T, 1 + T * 3.3)], N, capacete=True, mochila=True, K=dict(olha=[(2.2, 0), (3.2, 26), (4.6, 24), (5.6, -18), (7.0, 0)])); mira(A, v, N, [(0, None), (2.4, (7, -24, 2)), (5.0, None)]); A.ligar()
    o = lambda t: v.onde(t)[1]; tt = np.linspace(0, T, 40); voo(N, [(t, (o(t)[0] + 2.5 - 1.3 * t / T, o(t)[1] + 4.3 - .7 * t / T, 1.05 + .35 * t / T)) for t in tt], [(t, (o(t)[0], o(t)[1] - .1, 1.02)) for t in tt], 32, 4, lambda t: V(*o(t), 1.2))
@E.cena('l3', qs('l3'))
def l3(cache):
    """fim de tarde: em pé nos pedais, o mais rápido que ele consegue"""
    N = qs('l3'); s, M, _ = avenida('tarde', perto=-16, abandono=.55); s.frame_start, s.frame_end = 0, N - 1; T = N / 24
    A, v = menino('Bicicleta', [(.6, -58), (-.4, -36), (.3, -14), (0, 14)], [(0, 1), (T, 1 + T * 5.6)], N, capacete=True, mochila=True, K=dict(empe=[(.6, 0), (1.5, 1), (T, 1)], frente=[(0, 14), (2, 18)])); mira(A, v, N, [(0, None)]); A.ligar()
    o = lambda t: v.onde(t)[1]; tt = np.linspace(0, T, 50); voo(N, [(t, (o(t)[0] - 2.3 + .5 * math.sin(t * .8), o(t)[1] + 3.4 + .8 * math.sin(t * .5), .75 + .1 * t)) for t in tt], [(t, (o(t)[0] + .05, o(t)[1], 1.12)) for t in tt], 30, 4, lambda t: V(*o(t), 1.25))
@E.cena('m1', qs('m1'))
def m1(cache):
    """de madrugada, os dois atravessam a cidade: a Diretora na cestinha, com o vento nas penas"""
    N = qs('m1'); s, M, _ = avenida('madrugada', perto=-14, abandono=.55); s.frame_start, s.frame_end = 0, N - 1; T = N / 24; s['expo'] = .8
    tr = [(-.8, -48), (-.2, -30), (.3, -12), (0, 8)]; an = [(0, 1), (T, 1 + T * 3.7)]
    A, v = menino('Bicicleta', tr, an, N, capacete=True, mochila=True, K=dict(olha=[(3.2, 0), (4.2, 0), (5.0, 14), (6.4, 0)], baixa=[(3.4, 0), (4.4, 16), (6.0, 16), (7.0, 0)])); mira(A, v, N, [(0, None), (3.8, None)]); A.ligar(); W.passageira(v, N)
    o = lambda t: v.onde(t)[1]; tt = np.linspace(0, T, 40); voo(N, [(t, (o(t)[0] + 1.9 - 1.1 * t / T, o(t)[1] + 3.3 - .4 * t / T, 1.05 + .2 * t / T)) for t in tt], [(t, (o(t)[0], o(t)[1] + .15, 1.0)) for t in tt], 34, 4, lambda t: V(*o(t), 1.1) + V(0, .3, 0))
@E.cena('zc', 4)
def zc(cache):
    """prova de cor: rosto, cabelo e punho dele no sol"""
    s, M, _ = avenida('dia', perto=30, raio=18); s.frame_start, s.frame_end = 0, 3; A, v = menino('Cadeira', [(0, 29.5)], None, 4, maos='colo'); mira(A, v, 4, [(0, None)]); A.ligar()
    for f, (p, a, l) in enumerate((((1.1, 28.1, 1.45), (0, 29.45, 1.18), 60), ((-1.1, 28.1, 1.3), (0, 29.4, 1.15), 60), ((.5, 28.3, 1.05), (.12, 29.1, .66), 70), ((0, 27.4, 1.3), (0, 29.4, 1.0), 45))): p, a = V(*p), V(*a); E.cam(f, p, a, l, (a - p).length, 8)
