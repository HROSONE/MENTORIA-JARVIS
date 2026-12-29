"""Cenas b10 a b19: o ladrão de trem, a funerária e os falsos irmãos"""
from base import *
from lugares import *
import atuar, importlib.util as _iu
from captura import mistura
_t = _iu.spec_from_file_location('torre_b', AQ + '/../../torre_vendida/blender/cenas_b.py')
def ponto_c(A, p): i = A.ix['head']; return (A.M[i] @ np.linalg.inv(A.R0[i]) @ np.append(np.array((ossoT(A) @ Vector(p))[:]), 1.0))[:3]
def figurante(quem, nome, pos, giro, N, cab=lambda t: (4, 0, 0), rosto=None, frente=4, br=None, pose=None, **k):
    A = terno(quem, pos, giro, **k)
    def p_(t): pose_pe(A, t, pos=pos[:2], giro=giro, frente=frente(t) if callable(frente) else frente, cabeca=cab(t), vivo=.9); [A.solto(l, abre=12, frente=6, dobra=22, afasta=5) for l in 'lr'] if br is None else br(A, t)
    A.gravar(0, N - 1, (lambda t: pose(A, t)) if pose else p_, pre=0, segura=0); return vira_malha(A, nome, 'roupa', rosto_(rosto))
SOLB = dict(sol_dir=(.55, -.62, -.30))
def calmo(A, abre=13): [A.solto(l, abre=abre, frente=5, dobra=22, afasta=6) for l in 'lr']
N10 = n_('b10')
@E.cena('b10', N10)
def b10(cache):
    """corte casado: o mesmo rosto, agora vivo, de chapéu, no velho oeste"""
    s, ch = oeste(trilho=(6,)); locomotiva((9, 6, .19), 180); fumaca(N10, lambda f: (3.62, 6, 4.5), (.012, 0), sub=1.25); A = terno('elmer', (0, 0, 0), 0, chap=False); chapeu_cow(A); e = A.OLHO.z; el = pal('b10', 'elmer'); A.gravar(0, N10 - 1, lambda t: (pose_pe(A, t, pos=(0, 0), frente=2, cabeca=(14 - 14 * sm((t * 30 - 3) / 9), -6 + 6 * sm((t * 30 - 3) / 9), 5 * sm((t * 30 - 9) / 8)), vivo=.8), calmo(A)), pre=0, segura=0); caras(A, [(0, x_(desce=.4, aperta=.3)), (el - 2, x_(desce=.4, aperta=.3)), (el + 5, {**x_(aperta=.25, mouth_corner_puller=.8), 'eyebrows_left_up': .8}), (N10 - 1, {**x_(aperta=.25, mouth_corner_puller=.9), 'eyebrows_left_up': .8})]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(0, -3, .8)), (7, V(.1, -3, e)), (N10 - 1, V(.05, -3, e)))]; A.ligar(); K.luz('l_r', 'area', (.8, -1.5, e + .3), 26, (1, .90, .74), (0, -.05, e - .05), .6, reflete=False)
    cam_(N10, cv([(0, V(.16, -.62, e)), (N10 - 1, V(-.36, -1.22, e - .20))]), cv([(0, V(0, -.03, e + .03)), (N10 - 1, V(.02, 0, e - .04))]), cv([(0, 34), (N10 - 1, 36)]), ab=8, inclina=cv([(0, 8), (N10 - 1, -4)]), foco=lambda f: V(0, -.09, e))
N11 = n_('b11')
@E.cena('b11', N11)
def b11(cache):
    """o trem passa rugindo atrás dele"""
    s, ch = oeste(trilho=(3.0,)); VL = .42; tr = q.vazio('trem'); l = locomotiva((0, 0, 0), 0, N11, VL); l.parent = tr; w = vagao((-15.2, 0, -.17)); w.parent = tr; X = lambda f: -7.5 + VL * f; [K.anima(tr, f, (X(f), 3.0, .19)) for f in range(N11)]; fumaca(N11, lambda f: (X(f) + 5.38, 3.0, 4.5), (-.02, 0), dura=32); A = terno('elmer', (0, 0, 0), 0, chap=False); chapeu_cow(A); e = A.OLHO.z
    A.gravar(0, N11 - 1, lambda t: (pose_pe(A, t, pos=(0, 0), giro=-20, frente=3, cabeca=(3, 28 - 20 * sm(t * 30 / 16), -3), vivo=.8), calmo(A, 16)), pre=0, segura=0); caras(A, [(0, x_(desce=.5, aperta=.4, mouth_corner_puller=.4))]); A.estado(0, 0, 0); [A.olhar(f, V(3.0 - 2.6 * f / 20, -4, 1.6)) for f in (0, 20)]; A.ligar(); K.luz('l_r', 'area', (-1.2, -2.0, 1.9), 34, (1, .88, .70), (0, 0, 1.4), .8, reflete=False)
    cam_(N11, cv([(0, V(1.1, -2.35, .80)), (N11 - 1, V(-.30, -1.80, 1.10))]), cv([(0, V(.1, 1, 1.95)), (N11 - 1, V(.10, 1, 1.78))]), cv([(0, 24), (N11 - 1, 26)]), ab=11, inclina=cv([(0, -9), (N11 - 1, 5)]))
def poeira(c, n, f0, N, cor_=(206, 160, 116), v=1.4, tam=.10, semente=1, dura=22):
    """nuvem de pó que abre em volta de uma pancada"""
    r = np.random.default_rng(semente); m = cor('po_%d' % cor_[0], cor_, .98); b = _bola_po(m)
    for i in range(n):
        o = D.objects.new('po', b); q.colecao('po').objects.link(o); a = r.uniform(0, 2 * math.pi); d = np.array([math.cos(a), math.sin(a), r.uniform(.05, .35)]) * r.uniform(.4, 1) * v; k = r.uniform(.5, 1.2) * tam
        for f in range(N): u = (f - f0) / 30; w = u * 30 / dura; K.anima(o, f, V(*c) + V(*(d * (1 - math.exp(-5 * max(0, u))) / 3)) + V(0, 0, .12 * max(0, u)), (90 * w * (i % 3), 0, 60 * w), k * (.35 + w) * (1 - w) * 1.6 if 0 < w < 1 else 0.0001)
def _bola_po(m):
    if 'bola_po' not in D.meshes:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        for v in bm.verts: d = v.co.normalized(); v.co = d * (1 + .18 * math.sin(d.x * 5 + 1) * math.sin(d.y * 6) + .12 * math.sin(d.z * 9 + d.x * 7))
        me = D.meshes.new('bola_po'); [setattr(f, 'smooth', True) for f in bm.faces]; bm.to_mesh(me); bm.free(); me.uv_layers.new(name='UV'); me.materials.append(m)
    return D.meshes['bola_po']
N12 = n_('b12')
@E.cena('b12', N12)
def b12(cache):
    """o chapéu cai na poeira e 1911 bate no chão"""
    s, ch = oeste(trilho=(14,), **dict(sol_dir=(-.62, .22, -.34))); m = K.tx('stained_pine', .7, 'mad_n', .6, cor=(206, 120, 74)); f0 = pal('b12', '1911'); x = -.86; L = []
    for k, c in enumerate('1911'): o, w = solta_no(c, .92, m, prof=.20); L.append([o, w])
    tw = sum(w for _, w in L) + .10 * 3; x = -tw / 2
    for k, (o, w) in enumerate(L):
        c = V(x + w / 2, .55, 0); x += w + .10; ff = f0 - 2 + 4 * k
        for f in range(N12): h = quica(f, ff, 3.2, 6); K.anima(o, f, c + V(0, 0, h if f > ff - 8 else 60), (0, (4 if k % 2 else -4) * min(1, h * 6), 0))
        poeira((c.x, c.y - .1, .03), 90, ff, N12, semente=k, tam=.020, v=2.6)
    v, M = peca('chapeu_cow', .42, 'x'); pq = 11
    for f in range(N12): u = min(1, f / pq); h = 1.5 * (1 - u * u) if f <= pq else quica(f, pq, 1.5); K.anima(v, f, (-.12 + .22 * (1 - u), -.42 - .10 * (1 - u), .012 + h), (18 * (1 - u) + 7 * math.exp(-max(0, f - pq) * .3) * math.cos(f * 1.2) * (f > pq), -26 * (1 - u), 30 + 210 * (1 - u)))
    poeira((-.12, -.42, .02), 70, pq, N12, tam=.013, v=1.6, semente=9); K.luz('l_r', 'area', (.9, -2.0, 1.6), 30, (1, .86, .66), (0, 0, .4), .8, reflete=False)
    cam_(N12, cv([(0, V(.45, -1.55, .75)), (14, V(.20, -1.35, .20)), (N12 - 1, V(-.24, -1.78, .40))]), cv([(0, V(-.05, -.3, .75)), (14, V(-.05, .1, .36)), (N12 - 1, V(0, .4, .55))]), cv([(0, 30), (N12 - 1, 28)]), ab=9, inclina=cv([(0, 9), (N12 - 1, -4)]))
N13 = n_('b13')
@E.cena('b13', N13)
def b13(cache):
    """do alto: ele corre para o trem de passageiros enquanto o trem do ouro vai embora"""
    s, ch = oeste(trilho=(-1.6, 6.0)); vagao((-6.6, -1.6, .02), nome='v1'); vagao((14.6, -1.6, .02), nome='v2'); tr = q.vazio('ouro'); l = locomotiva((0, 0, 0), 0, N13, .16); l.parent = tr
    for k in range(3): w = vagao((-15.2 - 11.6 * k, 0, -.17), (188, 134, 34), 'ouro', nome=f'o{k}'); w.parent = tr
    X = lambda f: 15.5 + .16 * f; [K.anima(tr, f, (X(f), 6.0, .19)) for f in range(N13)]; fumaca(N13, lambda f: (X(f) + 5.38, 6.0, 4.5), (-.03, 0), k=1.15); ol = pal('b13', 'errou'); A = terno('elmer', (0, 0, 0), 0, chap=False); chapeu_cow(A)
    def pose(t): anda(A, t, [(-4.2, -9.8, 0), (-2.0, -3.6, 0)], vel=4.4, passo=.95, frente=13, cabeca=(-6, 0, 0), braco=1.9)
    A.gravar(0, N13 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.5, mouth_open=.3))]); A.estado(0, 0, 0); A.olhar(0, V(-1, -1, 1.6)); A.ligar(); cam_(N13, cv([(0, V(-7.4, -14.6, 6.4)), (22, V(-5.0, -10.4, 4.3)), (N13 - 1, V(-3.3, -7.4, 3.0))]), cv([(0, V(-2.4, -3.0, .6)), (22, V(-1.4, -1.6, 1.4)), (N13 - 1, V(.7, 2.0, 1.7))]), cv([(0, 26), (N13 - 1, 25)]), ab=12, inclina=cv([(0, -8), (N13 - 1, 6)]))
N14 = n_('b14')
@E.cena('b14', N14)
def b14(cache):
    """de dentro do cofre: ele abre, olha e a alegria acaba"""
    s, ch = oeste(trilho=(3.4,), pedras=True); vagao((1.0, 3.4, .02)); Z = .72; mc = K.tx('stained_pine', .8, 'mad_cf', .5, cor=(150, 96, 62)); fe = q.mat('ferro_cf', (70, 66, 66), .4, .9); q.caixa('caixote', (0, 0, Z / 2 - .01), (1.0, .72, Z), mc, bisel=.01)
    W_, P_, H_ = .62, .42, .30; [q.caixa('cf', p, sz, mc, bisel=.004) for p, sz in (((0, 0, Z + .012), (W_, P_, .024)), ((0, P_ / 2, Z + H_ / 2), (W_, .024, H_)), ((-W_ / 2, 0, Z + H_ / 2), (.024, P_, H_)), ((W_ / 2, 0, Z + H_ / 2), (.024, P_, H_)))]; [q.caixa('cf_f', (x, P_ / 2 - .013, Z + H_ / 2), (.035, .006, H_), fe, bisel=.002) for x in (-.2, .2)]
    r = np.random.default_rng(5); mn = K.foto('nota10_m', TX + 'nota10.png', .8, .2); C = V(0, .02, Z + .026)
    for k, (x, y, g) in enumerate(((-.10, .03, 12), (.08, .06, -20), (-.02, -.03, 40), (.13, -.02, 75), (-.17, -.05, -35))): o = K.quadro(f'n{k}', .155, .070, mn, curva=.010 + .006 * (k % 2)); o.location = C + V(x, y, .004 + .003 * k); o.rotation_euler = (rad(-86), rad(3), rad(g))
    ma = q.mat('moeda_p', (206, 200, 190), .25, 1); [q.torno('moeda', [(0, 0), (.015, 0), (.0155, .001), (.0155, .0022), (.0135, .0022), (.013, .0018), (0, .0018)], ma, 36, C + V(x, y, .002), (.12 * k, 0, 0)) for k, (x, y) in enumerate(((.02, -.11), (.055, -.12), (.17, -.10), (-.06, -.115), (.20, .08), (-.22, .02)))]
    A = terno('elmer', (0, .62, 0), 0, chap=False); chapeu_cow(A); q4 = pal('b14', '46'); K.luz('l_cf', 'ponto', (.18, -.10, Z + .22), 1.6, (1, .82, .55), raio=.06, reflete=False); K.luz('l_r', 'area', (-.7, -.9, 1.35), 13, (1, .90, .76), (0, .35, 1.45), .5, reflete=False)
    A.gravar(0, N14 - 1, lambda t: (pose_pe(A, t, pos=(0, .66), frente=lerp(16, 30, sm(t * 30 / 14)), cabeca=(lerp(10, 20, sm(t * 30 / 14)), 9 * math.sin(max(0, t * 30 - q4 - 4) * .32) * sm((t * 30 - q4 - 3) / 6), 5 * sm((t * 30 - q4) / 9)), vivo=.7), [A.solto(l, abre=26, frente=2, dobra=30, afasta=10) for l in 'lr']), pre=0, segura=0)
    caras(A, [(0, x_(sobe=.8, abre=.7, mouth_corner_puller=1.0, mouth_open=.3)), (q4 - 5, x_(sobe=.8, abre=.7, mouth_corner_puller=1.0, mouth_open=.25)), (q4 + 5, x_(dentro=.8, abre=.2, mouth_open=.25, mouth_corner_depressor=.4)), (N14 - 1, x_(dentro=1, fecha=.15, mouth_depression=.9))]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(0, 0, Z)), (q4 + 8, V(0, 0, Z)), (q4 + 16, V(.02, -.5, 1.05)), (N14 - 1, V(.02, -.5, 1.05)))]; A.ligar()
    cam_(N14, cv([(0, V(.10, -.40, Z + .13)), (N14 - 1, V(-.10, -.52, Z + .20))]), cv([(0, V(0, .32, 1.08)), (N14 - 1, V(0, .30, 1.10))]), cv([(0, 24), (N14 - 1, 29)]), ab=13, inclina=cv([(0, 7), (N14 - 1, -5)]))
def deitado(loc=(0, 0, 0), giro=0, h=.0, nome='cx_d'):
    """caixão fechado deitado: comprido em Y, tampa com a cruz para cima, base em z=0"""
    v, M = peca('caixao', 1.95, filtro=lambda n: 'low3' in n, nome=nome); T_ = Matrix.Translation((0, .975, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Rotation(0, 4, 'Z')
    for o in M: o.data.transform(T_); P = np.array([x.co[:] for x in o.data.vertices]); a, b = P.min(0), P.max(0); o.data.transform(Matrix.Translation((0, -(a[1] + b[1]) / 2, -a[2]))); 
    v.location = loc; v.rotation_euler = (0, 0, rad(giro)); print('DEITADO', a.round(2), b.round(2)); return v
def cavalete(y, h=.62):
    m = D.materials.get('cavm') or K.tx('stained_pine', .8, 'cavm', .6, cor=(120, 80, 60)); q.caixa('cav', (0, y, h - .03), (.95, .09, .06), m, bisel=.008); [q.caixa('cavp', (sx * .40, y + sy * .11, h / 2 - .03), (.05, .05, h * 1.01), m, bisel=.006, giro=(rad(-14 * -sy), 0, 0)) for sx in (-1, 1) for sy in (-1, 1)]
N15 = n_('b15')
@E.cena('b15', N15)
def b15(cache):
    """o caixão sozinho; as cadeiras vazias e a luz do dia passando"""
    s = funeraria(cadeiras=False, luzf=.8); [cavalete(y) for y in (-.1, 1.0)]; deitado((0, .45, .62)); [K.modelo('painted_wooden_chair_01', (x, y, 0), 0 + g) for x, y, g in ((-1.55, -1.0, 172), (-.75, -1.05, 184), (.75, -1.02, 176), (1.55, -.98, 187), (-1.55, -1.9, 180), (1.5, -1.95, 175))]; K.modelo('mantel_clock_01', (2.3, 2.1, 1.2), 0, 1.2) if False else None; g = K.luz('l_sol', 'area', (-2.7, -.5, 2.4), 260, (1, .78, .46), (0, .4, .6), .5, 1.0, reflete=False)
    for f in range(N15): k = f / (N15 - 1); al = V(lerp(1.6, -1.2, k), lerp(-.8, 1.4, k), .3); g.location = V(-2.7, lerp(.9, -1.4, k), 2.5); g.rotation_euler = (al - g.location).to_track_quat('-Z', 'Y').to_euler(); g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_euler', frame=f)
    cam_(N15, cv([(0, V(1.55, -2.3, 2.45)), (N15 - 1, V(.38, -1.55, 1.25))]), cv([(0, V(0, .25, .80)), (N15 - 1, V(0, .9, 1.02))]), cv([(0, 24), (N15 - 1, 27)]), ab=10, inclina=cv([(0, 7), (N15 - 1, -5)]))
def elmer_caixao(loc=(0, 1.30, .02), giro=0, quem='elmer_cera', rifle=True, rosto=dict(pisca=1.0), **k):
    """Elmer embalsamado em pé no caixão aberto, com a espingarda ao lado"""
    c = caixao_em_pe(loc, giro, incl=-5); B = boneco(quem, (loc[0], loc[1] + .16, loc[2] + .035), giro, cab=(3, 0, 4), frente=-1, rosto=rosto, br=lambda A: [A.solto(l, abre=3, frente=3, dobra=12, afasta=1) for l in 'lr'], **k); v = junta_(B, V(loc[0], loc[1], loc[2])); v.rotation_euler.x = rad(-5)
    if rifle: g = mosquete(); g.scale = (.78,) * 3; g.location = V(loc[0] + .47, loc[1] - .02, 1.27); g.rotation_euler = (rad(90), rad(-84), 0); print('RIFLE', [round(x, 2) for x in g.dimensions])
    return B
def junta_(B, piv):
    v = q.vazio('piv_b', tuple(piv)); bpy.context.view_layer.update()
    for o in [o for k, o in B.items() if isinstance(o, bpy.types.Object)] + B.get('extra', []) + B.get('ossos', []):
        if o.parent is None: o.parent = v; o.matrix_parent_inverse = v.matrix_world.inverted()
    return v
N16 = n_('b16')
@E.cena('b16', N16)
def b16(cache):
    """o dono da funerária estende a mão: tem que pagar"""
    s = funeraria(); elmer_caixao((-.22, 1.45, .02)); A = terno('chefao', (.72, .35, 0), 0, chap=False); e = A.OLHO.z; co = pal('b16', 'cobrava'); PLM = dict(index=(8, 8, 4), middle=(8, 9, 5), ring=(11, 11, 6), pinky=(15, 13, 7), polegar=.15)
    def pose(t):
        f = t * 30; k = sm((f - 12) / 10); g = -14; pose_pe(A, t, pos=(.62, .30), giro=g, frente=3 + 4 * k, cabeca=(4 + 2 * math.sin(f * .3) * k, -4 + 8 * (1 - k), 5 * k), vivo=.8); calmo(A); M0 = A.M.copy(); u = 1 + .10 * math.sin(max(0, f - co) * .7) * (f > co); A.braco('r', np.array([.30, -.12, 1.10 + .025 * (u - 1) * 10]), un(np.array([-.55, .55, -.6])), un(np.array([-.35, -1.0, .06])), un(np.array([.1, .05, 1.])), pose=PLM, ombro=3); A.M = mistura(A, M0, A.M, k)
    A.gravar(0, N16 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.2)), (14, x_(sobe=.4, mouth_corner_puller=.6)), (co, {**x_(aperta=.35, mouth_corner_puller=1.15), 'eyebrows_left_up': .9}), (N16 - 1, {**x_(aperta=.35, mouth_corner_puller=1.25), 'eyebrows_left_up': .9})]); A.estado(0, 0, 0); A.olhar(0, V(.0, -3, e)); A.ligar(); K.luz('l_r', 'area', (1.2, -1.6, e + .4), 42, (1, .90, .74), (.6, .3, e - .1), .6, reflete=False)
    cam_(N16, cv([(0, V(-1.15, -1.25, 1.70)), (N16 - 1, V(.04, -1.35, 1.46))]), cv([(0, V(.05, 1.0, 1.42)), (N16 - 1, V(.24, .5, 1.42))]), cv([(0, 26), (N16 - 1, 27)]), ab=9, inclina=cv([(0, -8), (N16 - 1, 4)]))
def moeda(nome='moeda', r=.0155):
    m = D.materials.get('ouro_m') or q.mat('ouro_m', (255, 204, 96), .30, .25); v = q.vazio(nome); ve = q.PAI[0]; q.PAI[0] = v; e = r * .13; o = q.torno(nome + '_d', [(0, -e * .5), (r * .82, -e * .5), (r * .86, -e), (r * .97, -e), (r, -e * .7), (r, e * .7), (r * .97, e), (r * .86, e), (r * .82, e * .5), (0, e * .5)], m, 64)
    for s_ in (-1, 1): n = 10; VV = [(math.sin(math.pi * i / 5 + 0) * r * (.62 if i % 2 == 0 else .27), math.cos(math.pi * i / 5) * r * (.62 if i % 2 == 0 else .27), s_ * e * .5) for i in range(n)] + [(0, 0, s_ * e * 1.05)]; malha_(nome + '_e', VV, [(i, (i + 1) % n, n) if s_ > 0 else ((i + 1) % n, i, n) for i in range(n)], m, liso=False)
    q.PAI[0] = ve; return v
N17 = n_('b17')
@E.cena('b17', N17)
def b17(cache):
    """a moeda gira no ar, cai na caixinha e outras vêm atrás"""
    s = funeraria(); elmer_caixao((0, 1.45, .02)); Z = .98; T = V(0, -.55, Z); q.torno('mesinha', [(0, 0), (.20, 0), (.20, .03), (.035, .08), (.03, Z - .10), (.10, Z - .035), (.27, Z - .03), (.275, Z - .015), (.27, Z), (0, Z)], D.materials.get('mad_cx') or K.tx('stained_pine', .9, 'mad_mz', .4), 64, (T.x, T.y, 0)); mc = K.tx('stained_pine', .5, 'mad_cxm', .45, cor=(150, 92, 58)); W_, P_, H_ = .20, .14, .15; q.caixa('cxm', T + V(0, 0, H_ / 2), (W_, P_, H_), mc, bisel=.004); [q.caixa('cxt', T + V(0, sy * .0425, H_ + .008), (W_ + .02, .072, .016), mc, bisel=.004) for sy in (-1, 1)]; [q.caixa('cxt2', T + V(sx * .078, 0, H_ + .008), (.064, .015, .0158), mc, bisel=.001) for sx in (-1, 1)]; q.caixa('fenda', T + V(0, 0, H_ + .001), (.10, .013, .002), cor('fenda', (6, 5, 5), .9), bisel=0)
    K.quadro('cxr', .165, .115, K.foto('caixa_m', TX + 'caixa.png', .6, .3), T + V(0, -P_ / 2 - .0025, H_ / 2)); K.luz('l_cx', 'area', (.5, -1.3, 1.75), 26, (1, .90, .72), tuple(T + V(0, 0, .12)), .3, reflete=False); topo = Z + H_ + .016
    for k, f1 in enumerate((14, 24, 31, 37, 42)):
        o = moeda(f'm{k}', .027); vo = 11 if k else 20; r_ = np.random.default_rng(k); dx = r_.uniform(-.12, .12) if k else -.05
        for f in range(N17):
            u = (f - f1) / vo + 1; x = max(0, 1 - u); h = topo + .027 + .55 * x ** 1.15 if u < 1 else topo + .027 - .012 * (f - f1); K.anima(o, f, T + V(dx * x, -.10 * x * (1 if k else .6), h - Z) if u > 0 and h > topo - .05 else V(0, 0, -5), (90 + (1 - sm(u)) * 720 * (1 if k % 2 else -1), 0, (1 - sm(u)) * 200))
    cam_(N17, cv([(0, T + V(.10, -.42, .66)), (12, T + V(.07, -.40, .34)), (N17 - 1, T + V(-.12, -.62, .22))]), cv([(0, T + V(-.02, 0, .56)), (13, T + V(0, 0, .19)), (N17 - 1, T + V(0, .10, .20))]), cv([(0, 38), (N17 - 1, 30)]), ab=10, inclina=cv([(0, -10), (N17 - 1, 4)]))
N18 = n_('b18')
@E.cena('b18', N18)
def b18(cache):
    """os dois 'irmãos' choram de mentira; um deles espia e sorri"""
    s = funeraria(); elmer_caixao((0, 1.55, .02), rifle=False); fi = pal('b18', 'fingiram'); ir = pal('b18', 'irmão'); figurante('comprador', 'irmao2', (-.52, .22, 0), 14, N18, lambda t: (20 + 3 * math.sin(t * 9), 6 + 2 * math.sin(t * 5), 5), x_(dentro=1, fecha=1, mouth_depression=.9), 7); A = terno('conde', (.42, 0, 0), 0); e = A.OLHO.z; P0 = (.36, -.02); MP = dict(index=(14, 12, 8), middle=(12, 12, 8), ring=(16, 14, 8), pinky=(22, 18, 10), polegar=.25)
    def pose(t):
        f = t * 30; k = sm((f - 6) / 9) * (1 - sm((f - ir + 5) / 8)); so = math.sin(f * 1.15) * k; pose_pe(A, t, pos=P0, giro=-6, frente=4 + 6 * k + .8 * so, cabeca=(6 + 9 * k + 1.5 * so, -2 - 6 * (1 - k) * sm((f - ir) / 6), 4 * (1 - k)), vivo=.7); calmo(A); Ma = A.M.copy(); alvo = np.array(ponto_c(A, V(.004, A.OLHO.y - .052, e - .004))); i = A.ix['head']; Rh = A.M[i][:3, :3] @ np.linalg.inv(A.R0[i][:3, :3]); up, fr = Rh @ np.array([0, 0, 1.]), Rh @ np.array([0, -1., 0]); d = un(np.array([.42, 0, 0]) + up * .90 + fr * .10); m_ = alvo - d * .10
        for _ in range(4): A.M = Ma.copy(); A.braco('r', m_, un(np.array([-.8, -.1, -.6])), d, -fr, pose=MP, ombro=8); c_ = (A.P('middle_01_r') + A.P('ring_01_r')) / 2; m_ = m_ + (alvo - c_)
        A.M = mistura(A, Ma, A.M, k)
    A.gravar(0, N18 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(dentro=.6)), (8, x_(dentro=1, fecha=1, mouth_depression=.9)), (ir - 5, x_(dentro=1, fecha=1, mouth_depression=.8)), (ir + 4, {**x_(aperta=.2, mouth_corner_puller=1.1), 'eyebrows_left_up': 1.0, 'eyebrows_right_down': .4}), (N18 - 1, {**x_(aperta=.2, mouth_corner_puller=1.3), 'eyebrows_left_up': 1.0, 'eyebrows_right_down': .4})]); A.estado(0, 0, 0); [A.olhar(f, p) for f, p in ((0, V(0, -1, .8)), (ir - 3, V(0, -1, .9)), (ir + 3, V(-.1, -3, 1.6)), (N18 - 1, V(-.15, -3, 1.55)))]; A.ligar(); K.luz('l_r', 'area', (.9, -1.9, e + .4), 40, (1, .90, .76), (.1, 0, e - .1), .7, reflete=False)
    cam_(N18, cv([(0, V(-.75, -2.0, 1.25)), (fi, V(-.25, -1.75, 1.5)), (N18 - 1, V(.12, -1.15, e - .03))]), cv([(0, V(0, .5, 1.35)), (fi, V(0, .2, 1.42)), (N18 - 1, V(.22, 0, e - .10))]), cv([(0, 26), (N18 - 1, 34)]), ab=9, inclina=cv([(0, 8), (N18 - 1, -5)]))
N19 = n_('b19')
@E.cena('b19', N19)
def b19(cache):
    """contra o pôr do sol, os dois levam o caixão embora no carrinho"""
    s, ch = oeste(sol_dir=(.18, -.90, -.22), giro=180, trilho=(16,), pedras=True, expo=.25); VL = 1.35; X = lambda f: -1.4 + VL * f / 30; v, M = peca('carrinho', 1.2, 'z'); mt = q.mat('ferro_ca', (60, 58, 62), .5, .7); [(o.data.materials.clear(), o.data.materials.append(mt)) for o in M]; c, _ = peca('caixao', 1.80, filtro=lambda n: 'low3' in n, loc=(0, -.30, .06)); c.parent = v; TI = -24
    for f in range(N19): K.anima(v, f, (X(f), 0, .02 + .010 * abs(math.sin(f * .55))), (TI + .8 * math.sin(f * .55), 0, 90))
    A = terno('conde', (0, 0, 0), 90); PG = pega(A, 'r', .013)[0]; PL = pega(A, 'l', .013)[0]
    def pose(t):
        f = t * 30; xh = X(f) - math.sin(rad(-TI)) * 1.18; zh = 1.18 * math.cos(rad(TI)) + .03; anda(A, t, [(X(0) - 1.02, 0, 0), (X(0) + 6, 0, 0)], vel=VL, passo=.60, frente=9, cabeca=(2, 10 * math.sin(f * .12), 0), bracos=False)
        for l, s_ in (('l', 1), ('r', -1)): mao_cabo(A, l, np.array([xh, s_ * .10, zh]), np.array([0, -s_ * 1., 0]), un(np.array([.3, 0, -1.])), .013, PL if l == 'l' else PG, np.array([-.5, s_ * .7, -.6]))
    A.gravar(0, N19 - 1, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.3, mouth_corner_puller=1.0))]); A.estado(0, 0, 0); A.olhar(0, V(9, -2, 1.5)); A.ligar(); figurante('comprador', 'irmao2', (0, 0, 0), 90, N19, pose=lambda B, t: anda(B, t, [(X(0) + 1.55, .35, 0), (X(0) + 9, .35, 0)], vel=VL, passo=.62, frente=5, cabeca=(2, 26 * math.sin(t * 2.4 + 1), 0), t0=-.2), rosto=x_(sobe=.4)); K.luz('l_r', 'area', (.5, -3.6, 2.2), 190, (1, .80, .60), (.3, 0, 1.0), 1.6, reflete=False)
    cam_(N19, cv([(0, V(-.9, -3.3, .45)), (N19 - 1, V(1.25, -3.9, .75))]), cv([(0, V(-1.0, 0, 1.25)), (N19 - 1, V(.95, 0, 1.45))]), cv([(0, 27), (N19 - 1, 27)]), ab=12, inclina=cv([(0, -7), (N19 - 1, 4)]))
