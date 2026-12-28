"""e13 (a lambida, vista de dentro), e14 (a cara dele), e15 (vai embora), e16 (seis pares de botina), e17 (envelhece), e18 (o caixão fechado ao sol), e19 (o médico não aguenta), e20 (digestão e volta ao começo)"""
from base import *
import cenarios as K, quarto as q, poses as PO
from cenas_a import madeira, loja_azul, ele, bracos_vivos, CAM1
from cenas_b import tora, cena_vidro
N13 = n_('e13')
def lingua(fn, larg=.0172, esp=.0062, nome='lingua_v'):
    """língua que se estica por uma curva: fn(f) -> pontos da raiz à ponta"""
    n, seg = 30, 20; w = np.array([(1 - .28 * (i / (n - 1))) * math.sqrt(max(0, 1 - max(0, (i / (n - 1) - .80) / .2) ** 2)) for i in range(n)]); a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    def malha(f):
        P = np.asarray(fn(f), float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; X = np.array([[1., 0, 0]] * n); Y = np.cross(T, X); Y /= np.linalg.norm(Y, axis=1)[:, None]; sul = .0016 * np.exp(-(np.sin(a - np.pi / 2) - 0) ** 2 * 0) * np.exp(-(np.cos(a) / .28) ** 2) * (np.sin(a) > 0); return (P[:, None] + X[:, None] * (np.cos(a)[None] * larg * w[:, None])[..., None] + Y[:, None] * ((np.sin(a) * esp - sul)[None] * (w[:, None] * .8 + .2 * (w[:, None] > 0)))[..., None]).reshape(-1, 3)
    m = q.mat('lingua_m', (222, 96, 100), .22, tex=TX + 'mucosa.png', escala=.12, spec=.7); o = viva(nome, m, malha(0), grade_f(seg, n)); u = o.data.uv_layers[0] if o.data.uv_layers else o.data.uv_layers.new(name='UV'); [setattr(u.data[l.index], 'uv', ((l.vertex_index % seg) / seg * .4, (l.vertex_index // seg) / n * .6)) for l in o.data.loops]; [setattr(p, 'use_smooth', True) for p in o.data.polygons]; K.por_quadro(lambda f: (o.data.vertices.foreach_set('co', malha(f).astype(np.float32).ravel()), o.data.update())); return o
@E.cena('e13', N13)
def e13(cache):
    """de dentro: a boca do médico encosta no buraco e a língua entra e lambe a parede"""
    s = estudio(14, 7); estomago_dentro(); luzes_dentro(.9); la = pal('e13', 'lambeu'); BZ = 1.644; K.luz('l_med', 'area', (.35, -.42, HF + .30), 14, (1, .95, .88), (0, -.16, HF), .35); A = doutor((0, 0, HF - BZ), 180); yb = cv([(0, .42), (la - 10, .24), (la - 3, .176), (N13 - 1, .172)])
    def pose(t): f = t * 30; k = sm((f - la + 8) / 8); pose_pe(A, t, pos=(0, -yb(f)), giro=180, frente=0, cabeca=(-3 * k + 1.5 * math.sin(max(0, f - la) * .42) * k, 0, 5 * (1 - k)), vivo=.25)
    A.gravar(0, N13 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.4)), (la - 9, x_(sobe=.4)), (la - 2, x_(fecha=.6, mouth_open=.85)), (N13 - 1, x_(fecha=.6, mouth_open=.85))]); A.estado(0, 0, .1); A.olhar(0, V(0, .1, HF)); A.ligar()
    av = cv([(0, -.055), (la - 4, -.050), (la + 2, .030), (N13 - 1, .034)]); sz = cv([(0, 0), (la + 2, 0), (la + 6, -.044), (la + 11, -.036), (la + 16, -.050), (la + 21, -.036), (N13 - 1, -.050)]); sx = cv([(0, 0), (la + 5, .004), (la + 10, .024), (la + 17, -.022), (la + 24, .022), (N13 - 1, .004)])
    def fn(f): t = av(f); z = sz(f); k = min(1, abs(z) / .046); fo = sm((t + .02) / .05); return bez((0, -.060, HF - .006), (0, lerp(-.04, .016, fo), HF - .003), (sx(f) * .5, lerp(t - .01, .046, k * fo), HF + z * .62), (sx(f), lerp(t, .0125, k), HF + z), 30)
    lingua(fn); L = [(pao(.016), (.040, .095, -.046), 2), (carne(.015), (-.040, .090, -.045), 3)]
    for o, p, k in L:
        for f in range(N13): t = f / 30; anima_(o, f, (p[0], p[1], HF + p[2] + .0025 * math.sin(t * 3 + k * 2)), (20 * k + 8 * math.sin(t * 1.8 + k), 35 * k, 60 * k + 6 * t))
    cam_(N13, cv([(0, V(.020, .180, HF + .018)), (la, V(.040, .140, HF + .012)), (N13 - 1, V(.074, .112, HF + .014))]), cv([(0, V(0, 0, HF - .012)), (N13 - 1, V(0, .006, HF - .004))]), cv([(0, 30), (N13 - 1, 33)]), ab=15, inclina=cv([(0, -7), (N13 - 1, 8)]), foco=lambda f: V(0, max(-.02, av(f)), HF))
N14 = n_('e14')
@E.cena('e14', N14)
def e14(cache):
    s = loja_azul(); A = canoeiro(); em_pe(A, N14, lambda t: (8 - 12 * sm(t * 5), 10 * math.sin(t * 9) * .3, 6 * sm(t * 4)), frente=lambda t: -4 * sm(t * 5), vivo=1.2, br=bracos_vivos(A)); caras(A, [(0, x_(sobe=.6, dentro=.6, abre=.5)), (5, x_(desce=.5, dentro=.9, aperta=.75, mouth_open=.30, mouth_corner_depressor=.9, upperlip_up=.6)), (N14 - 1, x_(desce=.55, dentro=1, aperta=.9, mouth_open=.34, mouth_corner_depressor=1))]); A.estado(0, 0, 0); A.olhar(0, V(.06, -.5, 1.0)); A.olhar(5, V(.3, -1.4, 1.6)); A.ligar(); cam_(N14, cv([(0, V(.50, -.86, 1.66)), (N14 - 1, V(.22, -.52, 1.64))]), cv([(0, V(0, -.06, 1.57)), (N14 - 1, V(0, -.07, 1.585))]), 45, ab=10, inclina=cv([(0, 8), (N14 - 1, -4)]), foco=lambda f: V(0, -.12, 1.65))
# ---------------------------------------------------------------- campo
def campo(casa=True, sol_dir=(-.50, .58, -.64), expo=.22, giro=40):
    """clareira de 1822 em dia de sol: grama de verdade, pinheiros e a cabana com a placa"""
    s = K.novo(.2, neblina=.0025, cor_neblina=(.56, .72, .88), ceu='kloofendal_48d_partly_cloudy_puresky', forca=1.35, giro=giro, sol=5.2, sol_cor=(1, .94, .82), sol_dir=sol_dir); s['expo'] = expo; E.AJUSTE[:] = [.25, 0, .0025, .56, .72, .88, .55, 1]; r = np.random.default_rng(5); m = K.tx('forrest_ground_01', 1.8, 'campo_c', .9); n = 90; VV, U_ = [], []; alt = lambda x, y: .05 * np.sin(x * .7 + 1) * np.cos(y * .6) * np.minimum(1, np.hypot(x, y) / 4) - .012
    for j in range(n):
        for i in range(n): x, y = (i / (n - 1) - .5) * 60, (j / (n - 1) - .30) * 60; VV.append((x, y, float(alt(x, y)) + max(0, math.hypot(x, y) - 14) * .035)); U_.append((x / 1.8, y / 1.8))
    malha_('campo', VV, grade_f(n, n, False), m, U_)
    for c, (cor_, qtd) in enumerate((((96, 134, 48), 15000), ((128, 158, 62), 12000), ((70, 108, 44), 9000))):                # folhas de grama: três verdes
        x = r.uniform(-5.5, 5.5, qtd); y = -2.6 + 11 * r.random(qtd) ** 1.35; ok = ~((np.abs(x) < .30 + .12 * np.sin(y * 2)) & (y < 7)) if casa else np.ones(qtd, bool); x, y = x[ok], y[ok]; h = r.uniform(.05, .15, len(x)) * (1 + .5 * np.sin(x * 2.1) * np.cos(y * 1.7)); a = r.uniform(0, 6.28, len(x)); w = r.uniform(.003, .006, len(x)); de = r.uniform(.2, .8, len(x)) * h; z = alt(x, y); dx, dy = np.cos(a), np.sin(a); P = np.stack([np.stack([x - dy * w, y + dx * w, z], 1), np.stack([x + dy * w, y - dx * w, z], 1), np.stack([x + dx * de * .35 + dy * w * .7, y + dy * de * .35 - dx * w * .7, z + h * .6], 1), np.stack([x + dx * de * .35 - dy * w * .7, y + dy * de * .35 + dx * w * .7, z + h * .6], 1), np.stack([x + dx * de, y + dy * de, z + h], 1)], 1).reshape(-1, 3)
        F_ = [t for i in range(len(x)) for t in ((5 * i, 5 * i + 1, 5 * i + 2, 5 * i + 3), (5 * i + 3, 5 * i + 2, 5 * i + 4))]; me = D.meshes.new(f'grama{c}'); me.from_pydata(P.tolist(), [], F_); q.obj(f'grama{c}', me, K.cor(f'grama_m{c}', cor_, .8))
    K.cor('agulha', (58, 96, 58), .8); K.cor('tronco', (98, 72, 54), .85); import importlib; inv = sys.modules.get('inverno') or (sys.path.append(AQ + '/../../mulher_congelada/blender'), importlib.import_module('inverno'))[1]
    for x, y, e, k in ((-7.5, 11, 1.15, 0), (-4.2, 14, 1.25, 1), (-1.6, 12, 1.0, 2), (1.2, 15, 1.3, 0), (3.4, 11.5, 1.05, 1), (5.6, 9, .95, 2), (8.0, 12, 1.2, 0), (-10, 8, 1.1, 1), (10.5, 8.5, 1.1, 2), (-6, 17, 1.4, 2), (4.6, 18, 1.4, 0), (-.2, 19, 1.4, 1), (7.4, 5.2, .85, 1), (12, 15, 1.4, 1), (-12, 14, 1.4, 0), (-9, -7, 1.1, 0), (9, -6, 1.1, 2)):
        v = q.vazio('pin', (x, y, -.1), (0, 0, x * 3)); v.scale = (e,) * 3
        for o in inv.pinheiro(k).objects:
            if not o.name.split('.')[0].endswith('_n'): c = o.copy(); q.colecao('mata').objects.link(c); c.parent = v
    if casa:
        t = K.tx('coated_pine', .8, 'tora', .75); [tora('t', -5.6, -1.7, 4.0, .11 + .215 * i, .112, t) for i in range(11)]; [tora('t', 4.0, 7.4, -1.85, .11 + .215 * i, .112, t, 'y') for i in range(11)]; tl = K.tx('stained_pine', 1.2, 'telha', .8); q.caixa('telhado', (-3.65, 4.75, 2.86), (4.7, 2.9, .09), tl, bisel=0, giro=(math.radians(28), 0, 0)); K.quadro('placa_c', 1.75, .46, K.foto('placa_c', TX + 'loja.png', .7, .2), (-2.95, 3.86, 1.72), (0, 0, 0)); q.caixa('porta_c', (-4.75, 3.88, .95), (.80, .05, 1.90), tl, bisel=.01)
    return s
N15 = n_('e15')
@E.cena('e15', N15)
def e15(cache):
    """ele vai embora pela trilha, trouxa nas costas, e acena sem olhar para trás"""
    s = campo(); fo = pal('e15', 'foi'); A = canoeiro((0, 0, 0), 180, camisa=True, furo=False, sapato=True); m = K.cor('manta', (62, 98, 150), .95); m2 = K.cor('manta2', (236, 226, 204), .95); v = q.vazio('trouxa'); ve = q.PAI[0]; q.PAI[0] = v; q.torno('rolo', [(0, -.21), (.055, -.21), (.072, -.20), (.076, -.10), (.072, 0), (.076, .10), (.072, .20), (.055, .21), (0, .21)], m, 32, (0, 0, 0), (0, math.pi / 2, 0)); [q.torno('faixa_r', [(.0775, -.012), (.0795, -.010), (.0795, .010), (.0775, .012)], m2, 32, (x, 0, 0), (0, math.pi / 2, 0)) for x in (-.13, -.07, .07, .13)]; q.PAI[0] = ve; no_osso(A, v, 'spine_03', Matrix.Translation(V(0, .185, 1.36)))
    def pose(t):
        f = t * 30; anda(A, t, [(0, 0), (.05, 1.2), (.35, 4.0)], vel=1.25, passo=.66, frente=4, cabeca=(2, 0, 0)); k = sm((f - fo + 4) / 7)
        if k > 0: from captura import mistura; Ma = A.M.copy(); p = A.P('upperarm_r'); A.braco('r', p + np.array([.20 + .07 * math.sin(f * .75), .06, .42]), un(np.array([1, .1, -.3])), un(np.array([.25 * math.sin(f * .75), .05, 1])), un(np.array([0, -1, .1])), pose='solta', ombro=10); A.M = mistura(A, Ma, A.M, k)
    A.gravar(0, N15 - 1, pose, pre=0, segura=0); A.estado(0, 0, 0); A.olhar(0, V(.4, 9, 1.6)); A.ligar(); cam_(N15, cv([(0, V(-.55, -1.9, 1.05)), (N15 - 1, V(.45, -1.75, 1.75))]), cv([(0, V(0, .3, 1.15)), (N15 - 1, V(.08, 1.6, 1.22))]), cv([(0, 32), (N15 - 1, 36)]), ab=8, inclina=cv([(0, 6), (N15 - 1, -3)]), foco=cv([(0, V(0, 0, 1.2)), (N15 - 1, V(.05, 1.1, 1.2))]))
N16 = n_('e16')
@E.cena('e16', N16)
def e16(cache):
    """seis pares de botina, do maior ao menor, caem na tábua um por um"""
    s = campo(casa=True); m = K.tx('stained_pine', 1.1, 'tabua', .6); q.caixa('tabua', (0, 0, .42), (1.95, .46, .07), m, bisel=.012, seg=3); [q.torno('toco', [(0, 0), (.15, 0), (.14, .385), (0, .385)], D.materials.get('tora') or m, 24, (x, 0, 0)) for x in (-.72, .72)]; a = set(D.objects); bpy.ops.import_scene.gltf(filepath=AQ + '/../../biblioteca3d/personagens/realistas/alexo.glb'); nv = [o for o in D.objects if o not in a]; sp = next(o for o in nv if o.type == 'MESH' and 'sapatos' in o.name.lower()); P = np.array([(sp.matrix_world @ v.co)[:] for v in sp.data.vertices]); F_ = [tuple(f.vertices) for f in sp.data.polygons]; [D.objects.remove(o, do_unlink=True) for o in nv]; pes = []
    for sg in (1, -1):
        ok = P[:, 0] * sg > 0; ix = np.cumsum(ok) - 1; pp = P[ok].copy(); c = (pp.max(0) + pp.min(0)) / 2; g = math.radians(-9 * sg); pp[:, :2] = (pp[:, :2] - c[:2]) @ np.array([[math.cos(g), math.sin(g)], [-math.sin(g), math.cos(g)]]); pp[:, 2] -= pp[:, 2].min(); pp[:, 0] += sg * .062; pes.append((pp, [tuple(ix[i] for i in f) for f in F_ if all(ok[i] for i in f)]))
    cores = ((92, 54, 30), (60, 38, 26), (120, 72, 38), (74, 46, 32), (134, 58, 40), (104, 66, 42)); X = -.86; esc = (1.0, .88, .76, .64, .52, .42)
    for k, e in enumerate(esc):
        v = q.vazio(f'par{k}'); ve = q.PAI[0]; q.PAI[0] = v; mm = K.cor(f'couro{k}', cores[k], .42, spec=.5)
        for pp, ff in pes: o = malha_(f'pe{k}', pp, ff, mm); solda_(o.data)
        q.PAI[0] = ve; l = .27 * e + .045; x = X + l / 2; X += l
        for f in range(N16): f0 = 5 + 3 * k; z = quica(f, f0, 1.0, 5); u = f - f0; sq = 1 - .22 * math.exp(-u / 1.8) * math.cos(u * 1.2) if u >= 0 else 1.06; anima_(v, f, (x, 0, .456 + z), (0, 0, (10 - 4 * k) + (20 * (f0 - f) / 5 if u < 0 else 0)), (e * (2 - sq) ** .5, e * (2 - sq) ** .5, e * sq))
    cam_(N16, cv([(0, V(-.62, -.78, .66)), (18, V(.38, -.80, .70)), (N16 - 1, V(1.02, -.52, .80))]), cv([(0, V(-.60, 0, .585)), (18, V(.16, 0, .55)), (N16 - 1, V(.02, 0, .545))]), cv([(0, 34), (N16 - 1, 33)]), ab=7, inclina=cv([(0, -8), (18, 5), (N16 - 1, -4)]), foco=cv([(0, V(-.6, 0, .55)), (N16 - 1, V(.25, 0, .55))]))
N17 = n_('e17')
def rosto17(velho):
    s = campo(sol_dir=(-.62, .50, -.60)); K.luz('l_ro', 'area', (.9, -1.5, 2.1), 26, (1, .95, .88), (0, -.08, 1.62), .8); A = canoeiro(camisa=True, furo=False, tex='velho' if velho else 'moco'); envelhece2(A) if velho else None; em_pe(A, N17, lambda t: (3 + 4 * sm(t * .9), -10 + 14 * sm(t / 1.6), 3), frente=4, vivo=.5, br=bracos_vivos(A)); caras(A, [(0, x_(mouth_corner_puller=.35, sobe=.15)), (22, x_(mouth_corner_puller=.35, sobe=.15)), (25, x_(fecha=1, mouth_corner_puller=.4)), (29, x_(mouth_corner_puller=.55, sobe=.35)), (N17 - 1, x_(mouth_corner_puller=.7, sobe=.4))]); A.estado(0, 0, 0); A.olhar(0, V(.1, -2.0, 1.66)); A.ligar(); cam_(N17, cv([(0, V(-.62, -.62, 1.60)), (26, V(-.10, -.84, 1.66)), (N17 - 1, V(.26, -.66, 1.68))]), cv([(0, V(0, -.05, 1.555)), (N17 - 1, V(0, -.05, 1.58))]), 45, ab=8, inclina=cv([(0, -6), (N17 - 1, 4)]), foco=lambda f: V(0, -.12, 1.66))
@E.cena('e17', N17)
def e17(cache): rosto17(False)
@E.cena('e17b', N17)
def e17b(cache): rosto17(True)
def caixao(p, giro=0):
    """caixão de tábuas simples, fechado, sobre dois troncos"""
    m = K.tx('stained_pine', .9, 'caixao_m', .6); me_ = q.mat('prego', (70, 68, 66), .45, 1); v = q.vazio('caixao', p); v.rotation_euler = (0, 0, math.radians(giro)); ve = q.PAI[0]; q.PAI[0] = v; W_ = lambda w, k: [(-.23 * k, -.95 * k ** .3), (.23 * k, -.95 * k ** .3), (.33 * k, -.45), (.33 * k, -.40), (.20 * k, .95 * k ** .3), (-.20 * k, .95 * k ** .3), (-.33 * k, -.40), (-.33 * k, -.45)]
    def prisma(nome, k, z0, z1): P = W_(0, k); n = len(P); return q.obj(nome, (lambda me: (me.from_pydata([(x, y, z0) for x, y in P] + [(x, y, z1) for x, y in P], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]), [setattr((me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UV')).data[l].__class__, 'x', None) if False else None for l in ()], me)[-1])(D.meshes.new(nome)), m)
    for nome, k, z0, z1 in (('corpo_cx', 1, 0, .34), ('tampa_cx', 1.05, .345, .385), ('tampa2_cx', .82, .386, .405)):
        o = prisma(nome, k, z0, z1); me = o.data; u = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UV')
        for pl in me.polygons:
            for l in pl.loop_indices: c = me.vertices[me.loops[l].vertex_index].co; u.data[l].uv = (c.x / .9, c.y / .9) if abs(pl.normal.z) > .5 else ((c.z + .3 * pl.index) / .9, (c.y if abs(pl.normal.x) > .5 else c.x) / .9)
    [q.torno('prego', [(0, .004), (.007, .003), (.009, 0)], me_, 12, (x * .97, y * .97, .385)) for x, y in ((-.20, -.90), (.20, -.90), (.32, -.42), (-.32, -.42), (.26, .20), (-.26, .20), (.18, .92), (-.18, .92))]; al = q.mat('ferro_al', (60, 58, 58), .5, 1)
    for sx in (-1, 1):
        for y in (-.15, .45): xx = sx * (.285 if y < 0 else .245); q.tubo('alca_cx', [(xx, y - .07, .20), (xx + sx * .035, y - .06, .17), (xx + sx * .035, y + .06, .17), (xx, y + .07, .20)], .007, al)
    q.PAI[0] = ve; return v
def base_caixao(): t = D.materials.get('tora') or K.tx('coated_pine', .8, 'tora', .7); [tora('apoio', -.55, .55, y, .13, .13, t) for y in (-.55, .55)]; return caixao((0, 0, .262))
def moscas(N, centro, n=26, semente=2, raio=(.55, .95, .35)):
    r = np.random.default_rng(semente); a = r.uniform(0, 6.28, (n, 6)); w = r.uniform(.05, .16, (n, 3)); m = K.cor('mosca', (18, 18, 22), .3, spec=.7); onde = lambda f: np.array(centro) + np.stack([raio[i] * (.62 * np.sin(f * w[:, i] + a[:, i]) + .38 * np.sin(f * w[:, i] * 2.7 + a[:, i + 3])) for i in range(3)], 1); particulas('moscas', n, m, onde, .0062, 3)
N18 = n_('e18')
@E.cena('e18', N18)
def e18(cache):
    """o caixão fechado, largado ao sol, cercado de moscas; a câmera gira por cima dele"""
    s = campo(); base_caixao(); moscas(N18, (0, 0, .95), 70); cam_(N18, cv([(0, V(1.45, -2.05, .55)), (30, V(.80, -2.0, 1.45)), (N18 - 1, V(-.75, -1.35, 1.60))]), cv([(0, V(.02, .10, .62)), (30, V(0, .10, .60)), (N18 - 1, V(0, -.05, .66))]), cv([(0, 32), (N18 - 1, 34)]), ab=8, inclina=cv([(0, 7), (N18 - 1, -8)]))
N19 = n_('e19')
def pote_vidro(nome='pote'):
    v = q.vazio(nome); ve = q.PAI[0]; q.PAI[0] = v; q.torno('pote_v', [(0, .004), (.038, .004), (.043, .010), (.043, .125), (.034, .142), (.034, .158)], cristal('pote', (226, 242, 246), 100), 48); q.torno('pote_r', [(.036, .150), (.038, .150), (.038, .160), (.033, .160)], cristal('pote2', (206, 230, 236), 100), 48); q.torno('rolha', [(0, .185), (.031, .185), (.033, .180), (.032, .148), (0, .148)], K.cor('rolha', (196, 150, 98), .85), 32); n = 24; VV = [(math.sin(a) * .0437, -math.cos(a) * .0437, z) for z in (.040, .108) for a in np.linspace(-1.15, 1.15, n)]; malha_('rot_p', VV, grade_f(n, 2, False), K.foto('rotulo_p', TX + 'rotulo.png', .7, .2), [(i % n / (n - 1), i // n) for i in range(2 * n)]); q.PAI[0] = ve; return v
@E.cena('e19', N19)
def e19(cache):
    """o médico chega com o pote e não aguenta o cheiro: recua com a mão na frente do rosto"""
    s = campo(); base_caixao(); moscas(N19, (0, 0, .95), 60, 6); K.luz('l_dr', 'area', (.7, -.9, 2.0), 60, (1, .95, .88), (0, 1.0, 1.55), .8); me_, lv = pal('e19', 'médico'), pal('e19', 'levar'); A = doutor((0, 1.45, 0), 0); P_, Mc = pega(A, 'l', .0445); pt = pote_vidro(); no_osso(A, pt, 'hand_l', Mc @ Matrix.Translation(V(0, 0, -.075)))
    def pose(t):
        f = t * 30; k = sm((f - me_ + 3) / 7); y = 1.45 - .30 * sm(f / (me_ - 2)) + .26 * k; pose_pe(A, t, pos=(0, y), frente=lerp(9, -9, k), cabeca=(lerp(10, -4, k), lerp(0, 34, k) + 3 * math.sin(f * .9) * k, lerp(0, 8, k)), vivo=.7); A.braco('l', np.array([.20, y - .33, 1.24 + .02 * k]), un(np.array([.8, .4, -.6])), un(np.array([-.25, -.95, .15])), un(np.array([-1, .2, 0])), pose=P_, ombro=3)
        A.solto('r', abre=15, frente=8, dobra=26, afasta=8); from captura import mistura; Ma = A.M.copy(); hb = A.P('head'); A.braco('r', np.array([-.115, y - .30, 1.47]), un(np.array([-.8, .1, -.7])), un(np.array([.35, -.25, .95])), un(np.array([.10, -1, -.1])), pose=PO.ABERTA, ombro=6); A.M = mistura(A, Ma, A.M, k)
    A.gravar(0, N19 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.4, mouth_corner_puller=.35)), (me_ - 4, x_(sobe=.4, mouth_corner_puller=.35)), (me_ + 4, x_(desce=.7, dentro=.5, aperta=.95, fecha=.45, mouth_corner_depressor=1)), (N19 - 1, x_(desce=.7, dentro=.6, aperta=1, fecha=.55, mouth_corner_depressor=1))]); A.estado(0, 0, .1); [A.olhar(f, p) for f, p in ((0, V(0, 0, .7)), (me_ - 2, V(0, 0, .7)), (me_ + 5, V(1.5, -1.2, 1.5)), (N19 - 1, V(1.5, -1.2, 1.5)))]; A.ligar()
    cam_(N19, cv([(0, V(-.62, -.80, 1.42)), (me_, V(-.10, -.30, 1.46)), (N19 - 1, V(.36, .06, 1.50))]), cv([(0, V(0, .85, 1.12)), (me_, V(.03, 1.0, 1.30)), (N19 - 1, V(.03, 1.15, 1.40))]), cv([(0, 34), (N19 - 1, 38)]), ab=8, inclina=cv([(0, -6), (N19 - 1, 5)]), foco=lambda f: V(0, 1.2, 1.6))
N20 = n_('e20')
def cam20(C, Nn):
    c1, a1 = CAM1(C, Nn); cam_(N20, cv([(0, V(-.42, -.70, 1.36)), (26, V(.38, -.56, 1.20)), (50, C + V(.10, -.46, .07)), (N20 - 5, c1), (N20 - 1, c1)]), cv([(0, V(.03, 0, 1.24)), (28, C + V(0, .02, .025)), (52, C + V(0, 0, .010)), (N20 - 5, a1), (N20 - 1, a1)]), cv([(0, 40), (N20 - 1, 45)]), ab=9, inclina=cv([(0, 10), (40, -4), (N20 - 4, -9), (N20 - 1, -9)]))
@E.cena('e20', N20)
def e20(cache):
    """corpo de vidro: a comida gira e se desfaz no estômago; a câmera vai para o buraco"""
    s, C, Nn, P, est = cena_vidro(); c = V(.040, float(est[:, 1].mean()) + .004, 1.172); L = [carne(.015, 1, 'c1'), pao(.016, 2, 'p1'), cenoura(.014, 3, 'n1'), repolho(.016, 4, 'r1'), carne(.012, 5, 'c2'), pao(.012, 6, 'p2')]; r = np.random.default_rng(3); a0 = r.uniform(0, 6.28, 6); w = r.uniform(.055, .085, 6)
    for k, o in enumerate(L):
        for f in range(N20): a = a0[k] + f * w[k]; e = max(.12, 1 - .011 * f * (1 + .1 * k)); anima_(o, f, c + V(.024 * math.cos(a), .014 * math.sin(a), .026 * math.sin(a * 1.3 + k)), (f * 6 + 50 * k, f * 4, 60 * k), (e, e, e))
    n = 150; r2 = r.uniform(0, 6.28, (n, 3)); nas = r.uniform(0, 60, n); m = K.cor('migalha', (214, 158, 96), .6); particulas('migalhas', n, m, lambda f: np.where((f > nas)[:, None], np.array(c) + np.stack([.030 * np.sin(r2[:, 0] + f * .05), .016 * np.sin(r2[:, 1] + f * .061), .034 * np.sin(r2[:, 2] + f * .043)], 1), np.nan), .0017, 4); cam20(C, Nn)
@E.cena('e20x', N20)
def e20x(cache):
    s = loja_azul(); A = canoeiro(); luz_furo(A); em_pe(A, N20, lambda t: (0, 0, 0), vivo=0, br=lambda t: [A.solto(l, abre=20, frente=6, dobra=26, afasta=9) for l in 'lr']); A.estado(0, 0, 0); A.olhar(0, V(.1, -2, 1.6)); A.ligar(); agora(A); cam20(*[Vector(v) for v in A.furo[:2]])
