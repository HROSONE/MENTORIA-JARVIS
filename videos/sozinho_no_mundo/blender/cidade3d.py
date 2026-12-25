"""Gerador de rua paulistana: prédios com janela recuada e cortina FECHADA, comércio de porta baixada, postes com fiação, figueiras, carros parados.
Tudo vira poucas malhas grandes (uma por material). Medidas em metros."""
import bpy, os, math, random, numpy as np, cenarios as K, quarto as q
from mathutils import Vector, Matrix
D = bpy.data; AQ = os.path.dirname(os.path.abspath(__file__)); T = AQ + '/tex/'
class Malha:
    """junta retângulos por material: q4 = (n, 4, 3) pontos, uv = (n, 4, 2)"""
    def __init__(s): s.Q = {}
    def põe(s, m, q4, uv): s.Q.setdefault(m, []).append((np.asarray(q4, np.float32).reshape(-1, 4, 3), np.asarray(uv, np.float32).reshape(-1, 4, 2)))
    def folha(s, m, a, b, c, d, uv=None):
        P = np.array([a, b, c, d], float); w, h = np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[3] - P[0]); s.põe(m, P, uv or [(0, 0), (w, 0), (w, h), (0, h)])
    def caixa(s, m, c, t, sem=()):
        x, y, z = c; a, b, e = t[0] / 2, t[1] / 2, t[2] / 2; F = dict(y0=((-a, -b, -e), (a, -b, -e), (a, -b, e), (-a, -b, e)), y1=((a, b, -e), (-a, b, -e), (-a, b, e), (a, b, e)), x0=((-a, b, -e), (-a, -b, -e), (-a, -b, e), (-a, b, e)), x1=((a, -b, -e), (a, b, -e), (a, b, e), (a, -b, e)), z1=((-a, -b, e), (a, -b, e), (a, b, e), (-a, b, e)), z0=((-a, b, -e), (a, b, -e), (a, -b, -e), (-a, -b, -e)))
        for k, f in F.items():
            if k not in sem: s.folha(m, *[(x + p[0], y + p[1], z + p[2]) for p in f])
    def junta(s, o, M):
        """copia outra Malha com a matriz M (4x4), ou uma lista delas"""
        Ms = np.asarray(M, float).reshape(-1, 4, 4)
        for m, L in o.Q.items():
            P = np.concatenate([a for a, _ in L]); U = np.concatenate([u for _, u in L]); X = np.einsum('kij,nvj->knvi', Ms[:, :3, :3], P) + Ms[:, None, None, :3, 3]; s.põe(m, X.reshape(-1, 4, 3), np.tile(U, (len(Ms), 1, 1)))
    def cria(s, nome, mats):
        O = []
        for m, L in s.Q.items():
            P = np.concatenate([a for a, _ in L]).reshape(-1, 3); U = np.concatenate([u for _, u in L]).reshape(-1, 2); n = len(P) // 4; me = D.meshes.new(f'{nome}_{m}'); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel()); me.loops.add(len(P)); me.loops.foreach_set('vertex_index', np.arange(len(P), dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, len(P), 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(n, 4, np.int32)); uv = me.uv_layers.new(name='UV'); uv.data.foreach_set('uv', U.ravel()); me.update(calc_edges=True); O.append(q.obj(f'{nome}_{m}', me, mats[m]))
        return O
def desl(x=0, y=0, z=0): M = np.eye(4); M[:3, 3] = x, y, z; return M
def lado(o, s_, n):
    """matriz do lado de um prédio: x = ao longo da fachada, y = para DENTRO, z = altura; o = canto, s_ = direção, n = para fora"""
    M = np.eye(4); M[:3, 0] = *s_, 0; M[:3, 1] = -n[0], -n[1], 0; M[:3, 3] = o; return M
def verniz(m, c=.9, r=.03): b = m.node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value = c; b.inputs['Coat Roughness'].default_value = r; return m
def tinge(id_, cor, nome):
    """textura de foto do Poly Haven repintada (a parede pintada de outra cor, com a mesma sujeira)"""
    f = T + f'tinta_{nome}.png'
    if not os.path.exists(f):
        d = K.PH + f'textura/{id_}/'; i = D.images.load(d + next(x for x in os.listdir(d) if '_diff_' in x)); v = np.empty(len(i.pixels), np.float32); i.pixels.foreach_get(v); v = v.reshape(-1, 4); l = v[:, :3].mean(1); v[:, :3] = np.clip(np.array(cor)[None] / 255 * (l / np.median(l))[:, None], 0, 1); o = D.images.new(nome, *i.size); o.pixels.foreach_set(v.ravel()); o.filepath_raw = f; o.file_format = 'PNG'; o.save(); D.images.remove(o)
    return f
def materiais():
    PT = K.PH + 'textura/'; n_ = lambda i: next(PT + i + '/' + x for x in os.listdir(PT + i) if '_nor_gl_' in x); M = {}
    for k, c in dict(creme=(214, 200, 166), branco=(216, 214, 206), azulado=(150, 178, 192), rosado=(204, 160, 140), cinza=(160, 162, 160), ocre=(198, 158, 92), verde=(142, 164, 142)).items(): M['p_' + k] = q.mat('par_' + k, rug=.88, tex=tinge('plastered_wall_04', c, k), normal=n_('plastered_wall_04'), escala=3.6, relevo=.5, spec=.3)
    for k in ('azul', 'bege', 'verde', 'branca', 'tijolo'): M['p_past_' + k] = q.mat('past_' + k, rug=.32, tex=T + f'past_{k}.png', escala=1.28, spec=.5)
    M['p_concreto'] = K.tx('concrete_wall_006', 3.2, rug=.85); M['p_tijolo'] = K.tx('red_brick', 1.6, rug=.88); M['cort'] = verniz(K.foto('cortina_vidro', T + 'cortinas.png', .8, .3), .95, .02); M['placa'] = K.foto('placas', T + 'placas.png', .45, .4)
    for k in ('cinza', 'azul', 'verde', 'bege', 'vinho'): M['r_' + k] = q.mat('rolo_' + k, rug=.5, tex=T + f'rolo_{k}.png', escala=1.0, spec=.5)
    M['alu'] = K.cor('alu_c', (176, 178, 178), .38, .8); M['pre'] = K.cor('ferro_c', (26, 27, 29), .45); M['brc'] = K.cor('esquadria_b', (218, 218, 212), .45); M['laje'] = K.tx('grey_plaster_02', 2.4, rug=.9); M['esc'] = K.cor('escuro_c', (10, 11, 12), .8); M['vid'] = verniz(K.cor('vidro_c', (22, 30, 34), .1), 1, .02); M['ac'] = K.cor('ar_c', (206, 206, 200), .55); M['cx'] = K.cor('caixa_agua', (52, 104, 160), .5); M['ant'] = K.cor('antena', (120, 122, 124), .4, .6)
    M['asf'] = K.tx('asphalt_02', 3.0, rug=.9, relevo=1); M['calc'] = q.mat('calcada_sp', rug=.8, tex=T + 'calcada_sp.png', escala=1.2, spec=.35); M['calc2'] = K.tx('concrete_pavers', 2.0, rug=.88); M['guia'] = K.cor('guia', (150, 148, 142), .85); M['fx'] = K.cor('faixa_r', (206, 206, 198), .7); M['fxa'] = K.cor('faixa_a', (206, 160, 40), .7); M['folhas'] = K.cor('petala', (158, 128, 204), .8); M['folhas2'] = K.cor('folha_verde', (88, 104, 44), .8); M['terra'] = K.cor('terra_c', (70, 52, 38), .95); return M
def vao(P, w, h, jan, esq, cort, base=0, fundo=.16, barra=1):
    """um vão de fachada (w x h) com janela recuada. jan = (s0, s1, z0, z1)"""
    F = Malha(); a, b, c, d = jan; f = lambda s0, s1, z0, z1, y=0, m=P: F.folha(m, (s0, y, z0), (s1, y, z0), (s1, y, z1), (s0, y, z1), [(s0, z0), (s1, z0), (s1, z1), (s0, z1)])
    f(0, w, 0, c); f(0, w, d, h); f(0, a, c, d); f(b, w, c, d); e = fundo
    F.folha(P, (a, 0, c), (a, e, c), (a, e, d), (a, 0, d)); F.folha(P, (b, e, c), (b, 0, c), (b, 0, d), (b, e, d)); F.folha(P, (a, e, d), (b, e, d), (b, 0, d), (a, 0, d)); F.folha('laje', (a, 0, c), (b, 0, c), (b, e, c), (a, e, c))
    k = cort / 8; F.folha('cort', (a, e, c), (b, e, c), (b, e, d), (a, e, d), [(k + .004, 0), (k + .121, 0), (k + .121, 1), (k + .004, 1)]); t = .05; y = e - .02
    for x0, x1, z0, z1 in ((a, b, c, c + t), (a, b, d - t, d), (a, a + t, c, d), (b - t, b, c, d), *(((a + b) / 2 - t / 2 + (b - a) * o, (a + b) / 2 + t / 2 + (b - a) * o, c, d) for o in ((0,) if barra == 1 else (-.17, .17)))): F.caixa(esq, ((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, .045, z1 - z0), ('y1',))
    if c > .3: F.caixa('laje', ((a + b) / 2, -.03, c - .035), (b - a + .16, .10, .07), ('y1',))
    return F
def lisa(P, w, h): F = Malha(); F.folha(P, (0, 0, 0), (w, 0, 0), (w, 0, h), (0, 0, h), [(0, 0), (w, 0), (w, h), (0, h)]); return F
def sacada(w, tipo, P):
    """laje de 1,1 m com guarda-corpo: 'grade', 'vidro' ou 'mureta'"""
    F = Malha(); p = 1.10; a, b = .10, w - .10; F.caixa('laje', ((a + b) / 2, -p / 2, .0), (b - a, p, .14)); m = P if tipo == 'mureta' else 'pre'
    if tipo == 'mureta': F.caixa(P, ((a + b) / 2, -p + .06, .52), (b - a, .12, .92)); [F.caixa(P, (x, -p / 2, .52), (.12, p, .92)) for x in (a + .06, b - .06)]
    else:
        F.caixa(m, ((a + b) / 2, -p + .03, 1.06), (b - a, .05, .05)); [F.caixa(m, (x, -p / 2, 1.06), (.05, p, .05)) for x in (a + .025, b - .025)]
        if tipo == 'grade':
            for x in np.arange(a + .06, b, .13): F.caixa(m, (x, -p + .03, .56), (.018, .018, .98), ('z0', 'z1'))
            for y in np.arange(-p + .16, -.02, .13): [F.caixa(m, (x, y, .56), (.018, .018, .98), ('z0', 'z1')) for x in (a + .025, b - .025)]
        else: F.caixa('vid', ((a + b) / 2, -p + .03, .56), (b - a - .06, .014, .92)); [F.caixa('vid', (x, -p / 2, .56), (.014, p - .1, .92)) for x in (a + .025, b - .025)]
    return F
ESTILOS = [dict(p='p_past_azul', p2='p_branco', w=3.3, jan=(.55, 2.75, 1.0, 2.35), sac='grade', cols=2, esq='alu'), dict(p='p_creme', p2='p_creme', w=3.0, jan=(.6, 2.4, 1.0, 2.3), sac=None, cols=0, esq='brc'), dict(p='p_past_bege', p2='p_ocre', w=3.6, jan=(.4, 3.2, .9, 2.4), sac='vidro', cols=2, esq='pre', barra=2), dict(p='p_concreto', p2='p_concreto', w=3.4, jan=(.2, 3.2, .85, 2.45), sac='mureta', cols=1, esq='alu', barra=2),
    dict(p='p_past_tijolo', p2='p_rosado', w=3.2, jan=(.7, 2.5, 1.0, 2.3), sac='grade', cols=1, esq='brc'), dict(p='p_branco', p2='p_azulado', w=3.2, jan=(.5, 2.7, .95, 2.35), sac='mureta', cols=2, esq='alu'), dict(p='p_past_verde', p2='p_branco', w=3.0, jan=(.5, 2.5, 1.0, 2.35), sac='grade', cols=1, esq='brc'), dict(p='p_tijolo', p2='p_tijolo', w=3.3, jan=(.7, 2.6, 1.0, 2.35), sac=None, cols=0, esq='pre'), dict(p='p_past_branca', p2='p_cinza', w=3.4, jan=(.35, 3.05, .9, 2.4), sac='vidro', cols=2, esq='alu', barra=2)]
def predio(G, x, y, nx, est, vaos, prof, andares, semente, placa=None, h=2.95, terreo=4.0, lojas=True):
    """prédio com a frente virada para nx (+1 = olha para +X, -1 = para -X); (x, y) = canto da frente no menor y. Devolve o comprimento em y."""
    R = random.Random(semente); e = ESTILOS[est % len(ESTILOS)]; w = e['w']; L = vaos * w; P, P2 = e['p'], e['p2']; alto = terreo + andares * h
    frente = lado((x, y if nx > 0 else y + L, 0), (0, 1 if nx > 0 else -1), (nx, 0)); fundo = lado((x - nx * prof, y + L if nx > 0 else y, 0), (0, -1 if nx > 0 else 1), (-nx, 0)); la = lado((x - nx * prof if nx > 0 else x, y, 0), (1, 0), (0, -1)); lb = lado((x if nx > 0 else x - nx * prof, y + L, 0), (-1, 0), (0, 1))
    jan = e['jan']; bar = e.get('barra', 1); porta = (max(.3, jan[0] - .1), min(w - .3, jan[1] + .1), .06, 2.3); C = set() if not e['sac'] else set(R.sample(range(vaos), min(vaos, max(1, round(vaos * e['cols'] / 4))))) if vaos > 2 else {0}; tj = {}
    for c in range(8): tj[c] = vao(P, w, h, jan, e['esq'], c, barra=bar); tj[c, 's'] = vao(P2, w, h, porta, e['esq'], c, barra=bar)
    S_ = e['sac'] and sacada(w, e['sac'], P2); pos = {}; ac = Malha(); ac.caixa('ac', (0, -.17, 0), (.78, .30, .54)); ac.caixa('esc', (-.10, -.325, 0), (.44, .006, .42), ('y1',))
    for f in range(andares):
        for v in range(vaos):
            c = R.choice((0, 0, 1, 2, 3, 3, 4, 5, 5, 6, 7)); m = desl(v * w, 0, terreo + f * h)
            if v in C: pos.setdefault((c, 's'), []).append(frente @ m); G.junta(S_, frente @ m)
            else:
                pos.setdefault(c, []).append(frente @ m)
                if R.random() < .22: G.junta(ac, frente @ desl(v * w + (jan[0] + jan[1]) / 2 + R.uniform(-.4, .4), 0, terreo + f * h + jan[2] - .42))
            pos.setdefault(R.choice((0, 1, 3, 5)), []).append(fundo @ m)
    nl = max(1, int(prof // 3.6)); wl = prof / nl; tl = {c: vao(P2, wl, h, (wl / 2 - .5, wl / 2 + .5, 1.2, 2.1), e['esq'], c) for c in (0, 3, 5)}; cega = lisa(P2, wl, h); pl = {}
    for k, l_ in ((0, la), (1, lb)):
        tem = [R.random() < .55 for _ in range(nl)]
        for f in range(andares):
            for v in range(nl): pl.setdefault(R.choice((0, 3, 5)) if tem[v] else 'x', []).append(l_ @ desl(v * wl, 0, terreo + f * h))
    for c, ms in pos.items(): G.junta(tj[c], ms)
    for c, ms in pl.items(): G.junta(cega if c == 'x' else tl[c], ms)
    # térreo: lojas de porta baixada e uma portaria com grade
    F = Malha(); pt = R.randrange(vaos); rolo = R.choice(('r_cinza', 'r_azul', 'r_verde', 'r_bege', 'r_vinho', 'r_cinza')); n = placa if placa is not None else R.randrange(11)
    for v in range(vaos):
        a, b = v * w, (v + 1) * w; F.caixa(P2, (a, .10, terreo / 2), (.36, .36, terreo)); F.folha(P2, (a, 0, 3.0), (b, 0, 3.0), (b, 0, terreo), (a, 0, terreo))
        if v == pt or not lojas:
            F.folha('vid', (a + .18, .7, 0), (b - .18, .7, 0), (b - .18, .7, 3), (a + .18, .7, 3)); F.folha('laje', (a, .7, 3), (b, .7, 3), (b, 0, 3), (a, 0, 3)); F.caixa('pre', ((a + b) / 2, .06, 2.4), (w - .36, .04, .05)); F.caixa('pre', ((a + b) / 2, .06, .12), (w - .36, .04, .05)); [F.caixa('pre', (s, .06, 1.26), (.022, .022, 2.3), ('z0', 'z1')) for s in np.arange(a + .25, b - .2, .125)]; F.caixa('alu', ((a + b) / 2, .68, 1.1), (.05, .03, 2.2))
        else: F.folha(rolo, (a + .18, .14, 0), (b - .18, .14, 0), (b - .18, .14, 3), (a + .18, .14, 3), [(0, 0), (w - .36, 0), (w - .36, 3), (0, 3)]); F.caixa('pre', ((a + b) / 2, .11, .05), (w - .36, .05, .08))
    F.caixa(P2, (L, .10, terreo / 2), (.36, .36, terreo)); F.caixa('laje', (L / 2, -.12, terreo - .06), (L + .2, .34, .16))
    grupos = [(0, pt), (pt + 1, vaos)] if lojas else []
    for a, b in grupos:
        if b <= a: continue
        c, lar, alt = (a + b) / 2 * w, min(7.6, (b - a) * w - .4), .72; F.caixa('pre', (c, -.05, 3.46), (lar + .06, .14, alt + .06)); v0 = 1 - (n % 12 + 1) / 12; F.folha('placa', (c - lar / 2, -.125, 3.46 - alt / 2), (c + lar / 2, -.125, 3.46 - alt / 2), (c + lar / 2, -.125, 3.46 + alt / 2), (c - lar / 2, -.125, 3.46 + alt / 2), [(.02, v0 + .002), (.98, v0 + .002), (.98, v0 + 1 / 12 - .002), (.02, v0 + 1 / 12 - .002)]); n = (n + 5) % 11
    G.junta(F, frente); T_ = Malha(); T_.folha(P2, (0, 0, 0), (L, 0, 0), (L, 0, terreo), (0, 0, terreo)); G.junta(T_, fundo); T_ = Malha(); T_.folha(P2, (0, 0, 0), (prof, 0, 0), (prof, 0, terreo), (0, 0, terreo)); G.junta(T_, [la, lb])
    # topo: platibanda, laje, casa de máquinas, caixa-d'água e antenas
    cx, cy = x - nx * prof / 2, y + L / 2; G.folha('laje', (cx - prof / 2, y, alto), (cx + prof / 2, y, alto), (cx + prof / 2, y + L, alto), (cx - prof / 2, y + L, alto))
    for c, t in (((cx - prof / 2 + .08, cy, alto + .45), (.18, L + .1, 1.0)), ((cx + prof / 2 - .08, cy, alto + .45), (.18, L + .1, 1.0)), ((cx, y + .08, alto + .45), (prof, .18, 1.0)), ((cx, y + L - .08, alto + .45), (prof, .18, 1.0))): G.caixa(P2, c, t)
    if andares > 3: G.caixa(P2, (cx + R.uniform(-1, 1), cy + R.uniform(-1, 1), alto + 1.6), (3.6, min(4.4, L * .5), 3.2)); G.caixa('laje', (cx, cy, alto + 3.25), (4.0, min(4.8, L * .55), .14))
    for _ in range(2 if andares < 6 else 1): G.caixa('cx', (cx + R.uniform(-2.5, 2.5), y + R.uniform(1.4, L - 1.4), alto + .8), (1.3, 1.3, 1.3))
    for _ in range(R.randint(1, 3)): ax, ay = cx + R.uniform(-3, 3), y + R.uniform(1, L - 1); hz = R.uniform(1.8, 3.4); G.caixa('ant', (ax, ay, alto + hz / 2), (.035, .035, hz)); [G.caixa('ant', (ax, ay, alto + hz - .12 * i), (.7 - .08 * i, .014, .014)) for i in range(5)]
    return L
def carrega_rua():
    if not any(c.name == 'arvore' for c in D.collections):
        with D.libraries.load(AQ + '/rua.blend') as (f, t): t.collections = list(f.collections); t.materials = [m for m in f.materials if m.startswith('lataria_')]
        with D.libraries.load(AQ + '/arvore.blend') as (f, t): t.collections = ['arvore', 'arvore_longe']
COR = dict(compact=('branco', 'vermelho', 'prata'), hatchback=('prata', 'branco', 'cinza'), coupe=('cinza',), minivan=('branco', 'preto'), sedan=('prata', 'preto', 'branco'), wagon=('cinza', 'azul'), suv=('preto', 'branco'), pickup=('branco', 'cinza'))
def copia(col, loc, giro, esc=1.0, troca=None):
    v = q.vazio('v_' + col, loc, (0, 0, math.radians(giro))); v.scale = (esc,) * 3
    for o in D.collections[col].objects:
        c = o.copy(); q.colecao('rua').objects.link(c); c.parent = v
        if troca and '_Body' in o.name: c.data = troca[1](o)
    return v
MC = {}
def carro(k, cor, x, y, giro):
    def malha(o):
        if (k, cor) not in MC or MC[k, cor].name not in D.meshes: m = o.data.copy(); m.name = f'lat_{k}_{cor}'; m.materials.clear(); m.materials.append(D.materials[f'lataria_{k}_{cor}']); MC[k, cor] = m
        return MC[k, cor]
    return copia('carro_' + k, (x, y, 0), giro, troca=(cor, malha))
def fio(P, n=9, r=.012, barriga=.5): a, b = P; return [tuple(Vector(a).lerp(Vector(b), i / (n - 1)) - Vector((0, 0, barriga * (1 - (2 * i / (n - 1) - 1) ** 2)))) for i in range(n)]

def empoeira(forca=.5):
    """semanas sem ninguém lavar: poeira na lataria e nos vidros"""
    r = np.random.default_rng(8); bege = np.array([.50, .45, .37])
    for m in D.materials:
        b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
        if not b: continue
        if m.name.startswith('Glass'): b.inputs['Base Color'].default_value = (.15, .135, .11, 1); b.inputs['Roughness'].default_value = .55; b.inputs['Coat Weight'].default_value = .25; b.inputs['Coat Roughness'].default_value = .35
        if m.name.startswith('lataria_') and m.users:
            t = next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'); i = t.image; w, h = i.size; v = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(v); v = v.reshape(h, w, 4); g = r.normal(0, 1, (h // 32, w // 32)).repeat(32, 0).repeat(32, 1)[:h, :w]
            for _ in range(3): g = (g + np.roll(g, 9, 0) + np.roll(g, 9, 1) + np.roll(g, -9, 0) + np.roll(g, -9, 1)) / 5
            k = np.clip(forca + g * .22 + r.normal(0, .05, (h, w)), .1, .85)[..., None]; v[..., :3] = v[..., :3] * (1 - k) + bege * k; n = D.images.new(i.name + '_po', w, h); n.pixels.foreach_set(v.ravel()); n.pack(); t.image = n; b.inputs['Coat Weight'].default_value = .12; b.inputs['Coat Roughness'].default_value = .4; b.inputs['Roughness'].default_value = .7
def capim(F, P, r, alto=(.08, .24), folhas=11):
    """tufos de mato: P = (n, 3) pontos no chão; cada folha é uma lâmina dobrada em duas"""
    n = len(P); a = r.uniform(0, 2 * np.pi, (n, folhas)); h = r.uniform(*alto, (n, 1)) * r.uniform(.55, 1.1, (n, folhas)); dx = np.stack([np.cos(a), np.sin(a), 0 * a], 2); la = np.stack([-np.sin(a), np.cos(a), 0 * a], 2) * .0045; b = P[:, None] + dx * r.uniform(0, .035, (n, folhas, 1)); m = b + dx * (h * .22)[..., None]; m[..., 2] += h * .62; t = b + dx * (h * .62)[..., None]; t[..., 2] += h; q1 = np.stack([b - la, b + la, m + la * .8, m - la * .8], 2).reshape(-1, 4, 3); q2 = np.stack([m - la * .8, m + la * .8, t + la * .1, t - la * .1], 2).reshape(-1, 4, 3); c = r.random(len(q1)) < .7
    for q_ in (q1, q2): F.põe('mato1', q_[c], np.zeros((c.sum(), 4, 2))); F.põe('mato2', q_[~c], np.zeros(((~c).sum(), 4, 2)))
def mato(M, x_guia, y0, y1, evita=(0, 0), semente=9):
    """mato na junta da guia, em volta das rodas e saindo das rachaduras do asfalto"""
    r = np.random.default_rng(semente); F = Malha(); M['mato1'] = K.cor('mato1', (92, 122, 44), .75); M['mato2'] = K.cor('mato2', (146, 142, 70), .8); ok = lambda P: P[(P[:, 1] < evita[0]) | (P[:, 1] > evita[1])]; n = int((y1 - y0) * 9); sx = r.choice((-1, 1), n); G = np.stack([sx * (x_guia - .03 - np.abs(r.normal(0, .05, n))), r.uniform(y0, y1, n), np.full(n, .004)], 1); G = G[np.sin(G[:, 1] * 1.3 + G[:, 0]) + .6 * np.sin(G[:, 1] * 3.1) > -.5]; capim(F, ok(G), r, (.08, .30)); R = []
    for _ in range(int((y1 - y0) / 1.1)):
        x, y, g = r.uniform(-x_guia + 1, x_guia - 1), r.uniform(y0, y1), r.uniform(0, 6.28)
        for _ in range(r.integers(14, 44)): g += r.normal(0, .35); x += math.cos(g) * .13; y += math.sin(g) * .13; r.random() < .8 and R.append((x + r.normal(0, .02), y + r.normal(0, .02), .004))
    R = np.array(R); R = R[np.abs(R[:, 0]) < x_guia - .2]; capim(F, ok(R), r, (.05, .19), 9); C_ = np.stack([r.choice((-1, 1), n) * r.uniform(x_guia + .3, x_guia + 3.5, n), r.uniform(y0, y1, n), np.full(n, .165)], 1); C_[:, 0] = np.sign(C_[:, 0]) * (x_guia + .2 + np.round((np.abs(C_[:, 0]) - x_guia) / .6) * .6); capim(F, ok(C_[: n // 2]), r, (.05, .16), 7); return F.cria('mato', M)
