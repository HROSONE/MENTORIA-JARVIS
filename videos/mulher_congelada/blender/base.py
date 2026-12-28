"""Short da mulher congelada: o que é comum às cenas. Aproveita o estúdio azul, as câmeras e as ajudas do Short do raio (../../raio_cabeca/blender/base.py)."""
import bpy, os, sys, math, random, json, importlib.util, numpy as np
from mathutils import Vector, Matrix
AQ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('base_raio', AQ + '/../../raio_cabeca/blender/base.py'); BR = importlib.util.module_from_spec(_s); _s.loader.exec_module(BR)
TX = AQ + '/tex/'; LI = json.load(open(AQ + '/../linha.json'))['cenas']; BR.LI, BR.TX = LI, TX; globals().update({k: v for k, v in vars(BR).items() if not k.startswith('_') and k not in ('AQ', 'TX', 'LI', 'ATOR', 'ATEX', 'homem', 'ROSTOS', 'OLHO')})
sys.path.append(AQ + '/../../sozinho_no_mundo/blender')
G_ = os.environ.get('GELO', '/tmp/claude-0/s/667494073717/scratchpad/gelo'); ATOR = os.environ.get('LIA', E.PERS + '/cinema/lia_ator.blend'); ROSTOS = G_ + '/rosto_tex'; OLHO = 1.533; PELE = lambda n: ROSTOS + '/' + n
def jaqueta(A, neve=False):
    """veste a jaqueta acolchoada (faz_casaco.py) e recolhe a pele e a camiseta que ficam por baixo"""
    with D.libraries.load(AQ + '/casaco.blend') as (a, b): b.objects = ['casaco']
    r = b.objects[0]; r.name = 'jaqueta'; bpy.context.scene.collection.objects.link(r); next(m for m in r.modifiers if m.type == 'ARMATURE').object = A.arm; r.parent = A.arm; r.matrix_parent_inverse = Matrix(); r.matrix_basis = Matrix(); r['viva'] = 1; r.data.materials.clear(); r.data.materials.append(K.foto('jaqueta_n' if neve else 'jaqueta_l', ROSTOS + ('/jaqueta_neve.png' if neve else '/jaqueta.png'), .55, .35)); A.O['jaqueta'] = r
    vg = r.vertex_groups.new(name='axila'); T = Matrix.Translation(Vector(A.pos0)) @ Matrix.Rotation(math.radians(A.giro), 4, 'Z')
    for v in r.data.vertices:
        c = T.inverted() @ A.arm.matrix_world @ v.co; w = max(0, 1 - max(0, math.hypot(abs(c.x) - .165, (c.z - 1.245) / 1.2) - .05) / .06)
        if w > 0: vg.add([v.index], w, 'REPLACE')
    cs = r.modifiers.new('axila', 'CORRECTIVE_SMOOTH'); cs.factor, cs.iterations, cs.smooth_type, cs.vertex_group = .5, 10, 'LENGTH_WEIGHTED', 'axila'
    ca = A.O['calca']; me = ca.data; import bmesh; Wc = T.inverted() @ ca.matrix_world; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if min((Wc @ v.co).z for v in f.verts) > .905], context='FACES'); bm.to_mesh(me); bm.free()      # o cós some debaixo da jaqueta
    sg = r.vertex_groups.new(name='saia')
    for v in r.data.vertices:
        c = T.inverted() @ A.arm.matrix_world @ v.co
        if abs(c.x) < .27 and c.z < 1.02: sg.add([v.index], sm((1.02 - c.z) / .09), 'REPLACE')
    x = r.modifiers.new('saia', 'SHRINKWRAP'); x.target = ca; x.wrap_method, x.wrap_mode, x.offset, x.vertex_group = 'NEAREST_SURFACEPOINT', 'OUTSIDE', .016, 'saia'; x = r.modifiers.new('saia2', 'SMOOTH'); x.factor, x.iterations, x.vertex_group = .5, 5, 'saia'
    o = A.O['camiseta']; me = o.data; [o.modifiers.remove(m_) for m_ in list(o.modifiers) if m_.type != 'ARMATURE']; c = o.matrix_world.inverted() @ (T @ V(0, .02, 1.0)); B = [c + v.co * 1e-4 for v in me.vertices]; K_ = me.shape_keys.key_blocks if me.shape_keys else []
    for v, b_ in zip(me.vertices, B): v.co = b_
    for k in K_: [setattr(k.data[i], 'co', b_) for i, b_ in enumerate(B)]
    o.vertex_groups.clear(); o.vertex_groups.new(name='pelvis').add(list(range(len(B))), 1, 'REPLACE')
    o = A.O['corpo']; me = o.data; gi = {g.index: g.name for g in o.vertex_groups}; w = []
    for v in me.vertices: g = {gi[x.group]: x.weight for x in v.groups}; livre = sum(p for n, p in g.items() if n.startswith(('head', 'neck', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb'))); w.append(max(0, 1 - 1.6 * livre / (sum(g.values()) or 1)))
    N_ = [v.normal.copy() for v in me.vertices]; esc = o.matrix_world.to_scale().x
    for k in me.shape_keys.key_blocks:
        for i, p in enumerate(w):
            if p > 0: k.data[i].co = k.data[i].co - N_[i] * (.017 * p / esc)
    return r
def moca(pos=(0, 0, 0), giro=0, tex='normal', casaco=True, neve=False, colado=False):
    A = atuar.Ator(ATOR, pos, giro); A.pos0 = pos; bpy.context.scene['ator_tex'] = PELE(tex); rabo_na_frente(A, colado=colado)
    if casaco: jaqueta(A, neve)
    return A
def cristais(nome, P, N, tam, mat, r, fino=.35):
    """um cristalzinho (octaedro achatado) em cada ponto P, com a base na superfície"""
    n = len(P); a = r.normal(0, 1, (n, 3)); N = N + a * .55; N /= np.linalg.norm(N, axis=1)[:, None]; X = np.cross(N, a); X /= np.linalg.norm(X, axis=1)[:, None] + 1e-9; Y = np.cross(N, X); t = (tam * r.uniform(.45, 1.3, n))[:, None]; f = fino * r.uniform(.6, 1.3, (n, 1)); C = P + N * t * .25
    Q = np.stack([C + N * t, C + X * t * f, C + Y * t * f, C - X * t * f, C - Y * t * f, C - N * t * .6], 1).reshape(-1, 3); F = np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)]); F = (F[None] + np.arange(n)[:, None, None] * 6).reshape(-1, 3)
    me = D.meshes.new(nome); me.from_pydata(Q.tolist(), [], F.tolist()); return q.obj(nome, me, mat)
def geada(A, n=26000, neve=9000, forca=1.0, semente=3, cima=(0, 0, 1)):
    """gelo no corpo PARADO (chamar com a pose já aplicada): cristais nos cílios, sobrancelhas, cabelo e pele; flocos no que está virado para cima"""
    r = np.random.default_rng(semente); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); m = K.cor('geada', (236, 244, 252), .35, spec=.5); U_ = np.array(cima, float); out = []
    def amostra(o, k, peso):
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); Pv = np.array([e.matrix_world @ v.co for v in me.vertices]); T = np.array([t.vertices for t in me.loop_triangles]); a, b, c = Pv[T[:, 0]], Pv[T[:, 1]], Pv[T[:, 2]]; nn = np.cross(b - a, c - a); ar = np.linalg.norm(nn, axis=1); nn /= ar[:, None] + 1e-12; w = ar * peso((a + b + c) / 3, nn); e.to_mesh_clear()
        if w.sum() <= 0: return np.zeros((0, 3)), np.zeros((0, 3))
        i = r.choice(len(T), k, p=w / w.sum()); u, v = r.random(k), r.random(k); s = u + v > 1; u[s], v[s] = 1 - u[s], 1 - v[s]; return a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * v[:, None], nn[i]
    ol = np.array((D.objects['olhoE_piv'].matrix_world.translation + D.objects['olhoD_piv'].matrix_world.translation) / 2); oe = [np.array(D.objects[f'olho{l}_piv'].matrix_world.translation) for l in 'ED']; ix = A.arm.pose.bones['head']; H = (A.arm.matrix_world @ ix.matrix) @ (A.arm.matrix_world @ ix.bone.matrix_local).inverted(); H3 = np.array(H.to_3x3())
    longe = lambda P, d: np.min([np.linalg.norm(P - o, axis=1) for o in oe], 0) > d
    P, N = amostra(A.O['corpo'], int(n * .32), lambda p, nn: longe(p, .029) * (np.linalg.norm(p - ol, axis=1) < .20) * (.25 + np.clip(nn @ U_, 0, 1) * 1.2)); out.append(cristais('gelo_pele', P, N, .0011 * forca, m, r))
    return out
def fios_gelo(A, forca=1.0, semente=5):
    """cristais ao longo dos fios (cílios, sobrancelhas e a franja): usa os fios de repouso levados pela cabeça"""
    r = np.random.default_rng(semente); m = D.materials.get('geada') or K.cor('geada', (236, 244, 252), .35, spec=.5); b = A.arm.pose.bones['head']; bpy.context.view_layer.update(); H = np.array((A.arm.matrix_world @ b.matrix) @ (A.arm.matrix_world @ b.bone.matrix_local).inverted()); out = []
    for nome, k, t, ate in (('cilio', 160, .0004, 1.0), ('sobrancelha', 1500, .0007, 1.0), ('cabelo', 13000, .0011, .6)):
        c = A.O.get(nome) or D.objects[nome]; pt = np.empty(len(c.data.points) * 3, np.float32); c.data.attributes['position'].data.foreach_get('vector', pt); pt = pt.reshape(-1, 3); Mw = np.array(A.arm.matrix_world @ b.bone.matrix_local @ (A.arm.matrix_world @ b.bone.matrix_local).inverted() @ c.matrix_world) if False else np.array(c.matrix_world); nc = len(c.data.curves); kk = len(pt) // nc; i = r.integers(0, nc, k) * kk + (r.random(k) * (kk - 1) * ate).astype(int); p = pt[i] + (pt[np.minimum(i + 1, len(pt) - 1)] - pt[i]) * r.random((k, 1)); p = p @ Mw[:3, :3].T + Mw[:3, 3]; out.append((nome, p, t * forca))
    return [cristais('gelo_' + n, p @ H[:3, :3].T + H[:3, 3] if not n.startswith('x') else p, r.normal(0, 1, (len(p), 3)), t, m, r, .5) for n, p, t in out]
def viva(nome, mat, V0, F0):
    me = D.meshes.new(nome); me.from_pydata(np.asarray(V0).tolist(), [], np.asarray(F0).tolist()); me.materials.append(mat); o = q.obj(nome, me); o['viva'] = 1; return o
OCT = np.array([(0, 0, 1), (.6, 0, 0), (0, .6, 0), (-.6, 0, 0), (0, -.6, 0), (0, 0, -1.)]); OCF = np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)])
def particulas(nome, n, mat, onde, tam, semente=1):
    """n pedrinhas de gelo ou flocos; onde(f) -> (n, 3) posições no quadro f (NaN = escondida)"""
    r = np.random.default_rng(semente); t = np.broadcast_to(tam, (n,)) * r.uniform(.5, 1.4, n); Qr = np.linalg.qr(r.normal(size=(n, 3, 3)))[0]; base = np.einsum('nij,kj->nki', Qr, OCT) * t[:, None, None]; Fc = (OCF[None] + np.arange(n)[:, None, None] * 6).reshape(-1, 3)
    def pos(f): p = onde(f); ok = np.isfinite(p).all(1); return (np.where(ok[:, None, None], base, 0) + np.where(ok[:, None], p, (0, 0, -30.))[:, None]).reshape(-1, 3)
    o = viva(nome, mat, pos(0), Fc); K.por_quadro(lambda f: (o.data.vertices.foreach_set('co', pos(f).astype(np.float32).ravel()), o.data.update())); return o
def neve_caindo(centro, n=1500, lado=5, alto=4, vel=1.0, vento=(.5, .1), tam=.0035, semente=2, chao=0.0, livre=None, quadros=0):
    """flocos em volta de centro(f) = (x, y): dão a volta na caixa sem pular. livre(f) = (câmera, rosto): nenhum floco cruza essa linha (raio de 9 cm)"""
    r = np.random.default_rng(semente); U_ = r.random((n, 3)); m = D.materials.get('floco') or K.tela('luz_floco', None, .55, (214, 230, 250)); v = vel * r.uniform(.7, 1.3, n); a = r.uniform(0, 6.28, n)
    def onde(f):
        t = f / 30; c = centro(f) if callable(centro) else centro; x = U_[:, 0] * lado + vento[0] * t + .06 * np.sin(t * 2.2 + a); y = U_[:, 1] * lado + vento[1] * t + .06 * np.cos(t * 1.9 + a); z = U_[:, 2] * alto - v * t; return np.stack([c[0] + (x - c[0]) % lado - lado / 2, c[1] + (y - c[1]) % lado - lado / 2, chao + z % alto], 1)
    if livre:
        fora = np.zeros(n, bool)
        for f in np.arange(0, quadros, .5):
            p0, p1 = (np.array(k[:]) for k in livre(f)); d = p1 - p0; P = onde(f) - p0; k = np.clip(P @ d / (d @ d), 0, 1); fora |= np.linalg.norm(P - k[:, None] * d, axis=1) < .09
        U_, v, a = U_[~fora], v[~fora], a[~fora]; n = len(U_); print('FLOCOS tirados da frente', int(fora.sum()), flush=True)
    return particulas('neve_cai', n, m, onde, tam, semente)
def leva(A, T): A.M = np.einsum('ij,njk->nik', np.asarray(T, float), A.M)
def T_(R=None, p=(0, 0, 0)): M_ = np.eye(4); M_[:3, :3] = np.eye(3) if R is None else R; M_[:3, 3] = p; return M_
def dura(A, t=0, lado=0):
    """corpo reto e rígido, braços um pouco abertos e duros"""
    pose_pe(A, 0, frente=0, vivo=0); [A.solto(l, abre=13, frente=9, dobra=16, afasta=5) for l in 'lr']
def fala(A, f0, f1, semente=1, forca=1.0, ritmo=5.6, sorri=.25):
    """boca falando: sílabas de tamanhos diferentes, com vogais abertas, fechadas e arredondadas"""
    r = np.random.default_rng(semente); f = f0; N_ = ('mouth_open', 'mouth_pursing', 'mouth_retraction', 'mouth_corner_puller', 'mouth_parling'); A.cara(max(0, f0 - 2), **{n: (sorri if n == 'mouth_corner_puller' else 0) for n in N_})
    while f < f1 - 3:
        d = max(3, int(round(30 / ritmo * r.uniform(.75, 1.35)))); k = r.random(); ab = forca * (r.uniform(.42, .62) if k < .45 else r.uniform(.20, .34)); A.cara(f + d // 2, mouth_open=ab, mouth_pursing=.40 * (k > .72), mouth_retraction=.22 * (k < .3), mouth_corner_puller=sorri * r.uniform(.6, 1.2), mouth_parling=.12); A.cara(f + d, mouth_open=forca * r.uniform(.02, .12), mouth_pursing=.08, mouth_retraction=.05, mouth_corner_puller=sorri, mouth_parling=.05); f += d
    A.cara(f1, **{n: (sorri if n == 'mouth_corner_puller' else 0) for n in N_})
def rabo_na_frente(A, lado=1, comp=.31, K1=15, colado=False):
    """leva o rabo de cavalo por cima do ombro para a frente: de frente (deitada, no gelo) o cabelo preso aparece em vez de parecer cabeça raspada"""
    o = next(o for o in D.objects if o.type == 'CURVES' and o.name.split('.')[0] == 'cabelo'); at = o.data.attributes['position'].data; n = len(at); K_ = 30; v = np.zeros(n * 3, np.float32); at.foreach_get('vector', v); P = v.reshape(-1, K_, 3).astype(float)
    M = np.array(o.matrix_world) if False else np.eye(4); T0 = np.median(P[:, K1 - 1], 0); ok = np.linalg.norm(P[:, K1 - 1] - T0, axis=1) < .03; Q_ = P[ok][:, K1:]; ex = Q_.mean(0); zc = P[ok][:, 0]; alt = P[ok][:, :K1].max((0, 1)) - P[ok][:, :K1].min((0, 1))
    print('RABO', ok.mean().round(3), 'T0', T0.round(3), 'fim', ex[-1].round(3), 'cabeca', alt.round(3), flush=True)
    C = T0 + np.array([(0, 0, 0), (lado * .055, .012, -.012), (lado * .098, -.030, -.045), (lado * .112, -.085, -.095), (lado * .100, -.140, -.155), (lado * .088, -.165, -.235), (lado * .092, -.170, -.315)]); C = T0 + np.array([(0, 0, 0), (lado * .050, .010, -.022), (lado * .076, -.012, -.058), (lado * .072, -.034, -.105), (lado * .078, -.060, -.150), (lado * .098, -.105, -.195), (lado * .100, -.165, -.235)]) if colado else C      # colado = deitada de lado: assenta no pescoço
    t = np.linspace(0, len(C) - 1, 200); X = np.stack([np.interp(t, range(len(C)), C[:, k]) for k in range(3)], 1)
    for _ in range(60): X[1:-1] = (X[:-2] + 2 * X[1:-1] + X[2:]) / 4
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]); Tg = np.gradient(X, axis=0); Tg /= np.linalg.norm(Tg, axis=1)[:, None]; fr = np.array([0, -1.0, .35]); Nr = np.cross(Tg, fr); Nr /= np.linalg.norm(Nr, axis=1)[:, None]; Bn = np.cross(Tg, Nr)
    d = np.maximum(0, T0[2] - Q_[..., 2]); d = d / d.max() * comp; ox = Q_[..., 0] - ex[None, :, 0]; oy = Q_[..., 1] - ex[None, :, 1]; I = lambda Y: np.stack([np.interp(d, arc, Y[:, k]) for k in range(3)], -1)
    af = 1 - .55 * (d / comp) ** 2; P[np.where(ok)[0][:, None], np.arange(K1, K_)[None]] = I(X) + I(Nr) * (ox * af)[..., None] + I(Bn) * (oy * af * .8)[..., None]; at.foreach_set('vector', P.astype(np.float32).ravel()); o.data.update_tag()
