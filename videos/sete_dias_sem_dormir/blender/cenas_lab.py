"""LABORATÓRIO DOS ANOS 60 (estudo real, publicado em 1968): 4 homens, 205 horas. Todos de costas, em silhueta ou só as mãos.
O homem senta em (0, 0) olhando para -Y; a tela redonda fica em y = -1,22; a porta, atrás dele, em y = 3,1; o canto do gorila é o da frente, à direita da imagem (x 2,1, y -2,5)."""
import bpy, math, numpy as np
from mathutils import Vector
import estudio as E, quarto as q, cenarios as K, atuar
from cenarios import un_
un = un_; suave = atuar.suave; curva = atuar.curva; V = lambda *a: np.array(a, float)
CANTO = (2.02, -2.42); TELA = (0, -1.215, 1.17); R_TELA = .205
def lab(noite=True, homem=True, papel=True):
    s = K.novo(.10, forca=.02 if noite else .0, cor=(.4, .6, 1)); par = K.tx('painted_plaster_wall', 2.2, 'parede_lab', .8, .5); verde = K.cor('meia_lab', (86, 128, 134), .42); q.MB = verde
    chao = q.mat('piso_lab', (150, 160, 160), .38, tex=K.TEX + 'piso_lab.jpg', escala=.61, spec=.5); teto = K.cor('teto_lab', (206, 208, 200), .9); rod = K.cor('rodape_lab', (46, 58, 62), .5)
    K.sala(-2.7, 2.7, -2.9, 3.1, 2.85, par, chao, teto, abertas=('y1',), barra=rod, meia=(1.18, verde))
    # parede da porta com vão (porta em x -.45..,45)
    for n, c, b in (('pe', (-1.575, 3.16, 1.425), (2.25, .12, 2.85)), ('pd', (1.575, 3.16, 1.425), (2.25, .12, 2.85)), ('pc', (0, 3.16, 2.48), (.9, .12, .74))): q.caixa('parede_' + n, c, b, par, bisel=0)
    mp = K.cor('madeira_porta', (120, 92, 62), .45); q.PAI[0] = piv = q.vazio('porta_lab', (-.45, 3.12, 0)); q.caixa('porta_folha', (.45, 0, 1.05), (.88, .045, 2.09), mp, grao='z'); q.torno('macaneta', [(0, 0), (.028, .003), (.03, .02), (.012, .03), (.012, .055), (0, .056)], K.cor('latao', (196, 160, 90), .3, 1), 24, (.82, -.02, 1.02), (math.pi / 2, 0, 0)); q.PAI[0] = None
    for x in (-.49, .49): q.caixa('batente', (x, 3.08, 1.06), (.07, .06, 2.14), rod)
    q.caixa('batente_c', (0, 3.08, 2.14), (1.05, .06, .07), rod); q.caixa('corredor_chao', (0, 4.6, -.05), (3, 2.8, .1), chao, bisel=0); q.caixa('corredor_fundo', (0, 5.6, 1.4), (4, .1, 2.8), par, bisel=0); [q.caixa('corredor_l', (x, 4.4, 1.4), (.1, 2.6, 2.8), par, bisel=0) for x in (-1.5, 1.5)]; q.caixa('corredor_t', (0, 4.4, 2.85), (3, 2.6, .1), teto, bisel=0)
    # aparelho: gabinete com a tela redonda, mostradores, botões e luzinhas
    ci = K.cor('gabinete', (92, 104, 108), .42, .2); pr = K.cor('painel_preto', (26, 29, 32), .38); al = K.cor('aluminio', (190, 192, 192), .32, 1); bq = K.cor('baquelite', (14, 14, 15), .25)
    q.caixa('gab', (0, -1.55, .95), (1.02, .62, 1.05), ci, bisel=.018); q.caixa('gab_pe', (0, -1.55, .21), (.92, .54, .42), pr); q.caixa('gab_painel', (0, -1.232, 1.0), (.92, .02, .92), pr, bisel=.006)
    K.disco('tela_radar', R_TELA, K.tela('tela_radar', 'radar.jpg', .34), TELA, (0, 0, 180), curva=.022); q.torno('aro_tela', [(R_TELA - .004, 0), (R_TELA + .006, .022), (R_TELA + .03, .024), (R_TELA + .036, 0)], al, 72, (0, -1.225, 1.17), (-math.pi / 2, 0, 0)); K.disco('vidro_tela', R_TELA, q.D.materials.get('vd') or q.mat('vd', (8, 14, 12), .05, spec=.6), (0, -1.2205, 1.17), (0, 0, 180), curva=.021)
    D = q.D; r = q.RND
    for i in range(5):
        x = -.36 + i * .18; q.torno('botao', [(0, .0), (.024, 0), (.024, .018), (.016, .024), (0, .024)], bq, 24, (x, -1.222, .68), (-math.pi / 2, 0, 0)); q.caixa('risco', (x + .006, -1.195, .695), (.003, .003, .016), al, giro=(0, .4 * (i - 2), 0))
    for i in range(6): q.torno('luz_piloto', [(0, .010), (.006, .008), (.009, 0)], K.tela('luz_piloto%d' % i, None, 1.6 if i % 2 else .8, ((255, 60, 30), (255, 170, 50))[i % 2]), 16, (.30 + (i % 3) * .05, -1.222, 1.40 - (i // 3) * .05), (-math.pi / 2, 0, 0))
    q.caixa('placa', (-.31, -1.219, 1.42), (.24, .004, .04), al)
    for z in (1.10, 1.28): q.torno('medidor', [(0, .002), (.058, .002), (.062, .014), (.07, .014), (.07, 0)], K.cor('mostrador', (228, 222, 200), .5), 40, (-.355, -1.222, z), (-math.pi / 2, 0, 0)); q.caixa('ponteiro', (-.345, -1.212, z + .012), (.002, .002, .05), bq, giro=(0, .5 if z > 1.2 else -.3, 0))
    # registrador do coração em cima de uma mesa de metal
    mesa = K.modelo('metal_office_desk', (-1.62, -1.75, 0), 0); q.caixa('reg', (-1.35, -1.55, .88), (.62, .44, .17), ci, bisel=.014); q.caixa('reg_tampa', (-1.35, -1.46, .968), (.56, .24, .008), pr)
    pc = K.foto('papel_coracao', 'papel_coracao.jpg', .8)
    if papel: fita(pc, 'fita', [(-1.08, -1.46, .977), (-1.62, -1.46, .977), (-1.70, -1.46, .955), (-1.735, -1.46, .86), (-1.76, -1.46, .80)], .20, .30, .62)
    K.modelo('hanging_industrial_lamp', (0, -.15, 2.85 - .0), 0) if False else None
    q.caixa('prateleira', (-2.1, -2.70, 1.55), (1.1, .28, .03), mp); [q.caixa('livro_lab', (-2.55 + i * .052, -2.70, 1.565 + .11 + r.uniform(-.01, .01)), (.036, .19, r.uniform(.2, .25)), K.cor('lombada%d' % i, ((92, 40, 36), (40, 62, 92), (72, 82, 60), (150, 130, 90))[i % 4], .6)) for i in range(14)]
    K.modelo('steel_frame_shelves_01', (-2.38, -.4, 0), 90, .1)
    relogio(par)
    cad = K.modelo('dining_chair_02', (0, .02, 0), 0, nome='cadeira_lab')
    if noite: K.luz('luz_tela', 'area', (0, -1.13, 1.17), 4.5, (.35, 1, .62), (0, 0, 1.12), .34, reflete=False); K.luz('luz_corredor', 'area', (0, 5.0, 2.5), 70, (1, .86, .66), (0, 1.5, .4), .9, .5); K.luz('luz_fria', 'area', (-2.2, 1.6, 2.55), 34, (.42, .62, 1), (.4, -1.2, .4), 1.6, reflete=False); K.luz('luz_canto', 'area', (2.3, .5, 2.6), 13, (.40, .62, 1), (1.9, -2.6, .7), .9, reflete=False)
    else: K.luz('luz_teto1', 'area', (-.9, -.4, 2.80), 62, (1, .97, .90), (-.9, -.4, 0), 1.3, .3); K.luz('luz_teto2', 'area', (.9, -.4, 2.80), 62, (1, .97, .90), (.9, -.4, 0), 1.3, .3); [q.caixa('tela_tubo%d' % (x > 0), (x, -.4, 2.80), (1.3, .16, .05), K.tela('luz_tubo%d' % (x > 0), None, 5, (255, 250, 236))) for x in (-.9, .9)]; K.luz('luz_frente', 'area', (0, 2.6, 2.3), 20, (.86, .93, 1), (0, -1, .9), 1.6, reflete=False)
    return s
def relogio(m):
    q.torno('relogio_aro', [(0, 0), (.17, 0), (.17, .03), (.155, .036), (.15, .02), (0, .02)], K.cor('aro_relogio', (30, 30, 32), .3), 48, (-.95, -2.885, 2.18), (-math.pi / 2, 0, 0)); K.disco('relogio_face', .15, K.cor('face', (236, 232, 218), .5), (-.95, -2.862, 2.18), (0, 0, 180))
    for a in range(12): t = math.radians(a * 30); q.caixa('hora', (-.95 + .125 * math.sin(t), -2.860, 2.18 + .125 * math.cos(t)), (.007, .003, .024), K.D.materials['painel_preto'], giro=(0, t, 0))
    for g, l in ((155, .075), (20, .11)): t = math.radians(g); q.caixa('ponteiro_r', (-.95 + l / 2 * math.sin(t), -2.858, 2.18 + l / 2 * math.cos(t)), (.007, .003, l), K.D.materials['painel_preto'], giro=(0, t, 0))
def fita(m, nome, pts, larg, u0, u1, lado=(0, 1, 0)):
    """tira de papel que segue uma linha de pontos; u0..u1 = trecho do papel do coração"""
    P = [Vector(p) for p in pts]; N = 8; Q = []
    for a, b in zip(P, P[1:]): Q += [a.lerp(b, k / N) for k in range(N)]
    Q.append(P[-1]); L = [0]; [L.append(L[-1] + (b - a).length) for a, b in zip(Q, Q[1:])]; w = Vector(lado) * larg / 2; Vt, U, F = [], [], []
    for p, l in zip(Q, L): u = u0 + (u1 - u0) * l / L[-1]; Vt += [p - w, p + w]; U += [(u, 0), (u, 1)]
    for k in range(len(Q) - 1): F.append((2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1))
    me = K.D.meshes.new(nome); me.from_pydata(Vt, [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; return q.obj(nome, me, m, liso=True)
def ponto(chaves, forca=3.5):
    """o pontinho de luz verde na tela: chaves = [(quadro, x, z)] em -1..1 da tela"""
    o = q.torno('tela_ponto', [(0, .002), (.005, .0015), (.007, 0)], K.tela('tela_ponto', None, forca, (90, 255, 150)), 20, rot=(-math.pi / 2, 0, 0)); o['on'] = 1.0; p = lambda x, z: (-x * R_TELA, TELA[1] + .024 - .022 * min(1, x * x + z * z), TELA[2] + z * R_TELA)
    for f, x, z in chaves: o.location = p(x, z); o.keyframe_insert('location', frame=f)
    return o
def fios(A, f0, f1, solta=None):
    """fios do peito e do braço até o registrador (parados; o corpo quase não se mexe)"""
    m = K.cor('fio_lab', (24, 24, 26), .5); [q.tubo('fio', [(-.12 - .03 * i, -.15, 1.12 - .05 * i), (-.32, -.42 - .06 * i, .84), (-.70, -.95, .72 + .03 * i), (-1.08, -1.38, .86)], .0032, m) for i in range(3)]
def paciente(f1, cabeca=lambda t: (0, 0, 0), giro=0, pose=None, frente=lambda t: 5):
    A = K.Gente('marido_india', (0, .05, 0), 0); PV = V(0, .07, .555)
    def p(t):
        A.sentado(t, PV, giro, frente=frente(t), cabeca=cabeca(t))
        for l, sx in (('l', 1), ('r', -1)): j = A.P('calf_' + l) * .62 + A.P('thigh_' + l) * .38 + V(sx * .03, 0, .105); A.braco(l, j, V(sx * .75, .55, -.45), V(-sx * .28, -.93, -.22), V(0, .1, -1), 'mesa')
        pose and pose(A, t)
    A.gravar(0, f1, p); return A
# ------------------------------------------------------------ a3: "Num laboratório, com um homem que tava acordado fazia 168 horas"
@E.cena('a3', 169)
def a3(cache):
    s = lab(); paciente(168, lambda t: (4 + 3 * suave((t - 3.5) / 1.4) - 2 * suave((t - 5.6) / .6), 0, 1.5)); fios(None, 0, 168); ponto([(0, -.5, .1), (60, .35, .22), (120, .1, -.3), (168, -.4, .1)]); K.D.objects['porta_lab'].rotation_euler.z = math.radians(-96)
    for f, y, x in ((0, 4.75, .34), (168, 2.05, .16)): E.cam(f, (x, y, 1.42), (.02, -1.1, 1.12), 32, y + .1, 3.2)
    E.EXPO[:] = [(0, 1.2)]
# ------------------------------------------------------------ a4: o pontinho treme; o foco vai para o canto; corta antes
@E.cena('a4', 116)
def a4(cache):
    s = lab(); r = np.random.default_rng(3); ponto([(f, -.15 + .3 * f / 115 + (.035 * r.normal() if 24 < f < 60 else .006 * r.normal()), .05 + (.035 * r.normal() if 24 < f < 60 else .006 * r.normal())) for f in range(0, 116, 2)]); a = K.D.objects['cadeira_lab']; a.location = (0, .55, 0)
    for f, foc in ((0, 1.02), (58, 1.02), (84, 2.95), (115, 2.95)): E.cam(f, (-.62 + .05 * f / 115, -.42, 1.24), ((.20 if f < 60 else .98), -1.9, 1.10 - .06 * f / 115), 30, foc, 1.6)
    E.EXPO[:] = [(0, 1.3)]; olhos_canto([(0, 0), (107, 1)])
# ------------------------------------------------------------ o gorila: modelo parado + esqueleto simples feito aqui (só aparece como vulto)
SK = E.os.environ.get('SK_GLB', '/tmp/claude-0/s/667494073717/scratchpad/sete_sk/glb/')          # "Gorilla Figurine" (Tyler Jackson) e "Gorilla" (Filip), Sketchfab, CC BY
def olho_g(nome, r=.011): o = q.torno(nome, [(0, r), (r * .5, r * .87), (r * .87, r * .5), (r, 0), (r * .87, -r * .5), (0, -r)], K.D.materials.get('tela_olho') or K.tela('tela_olho', None, 1.5, (255, 176, 84)), 16); o['on'] = 1.0; return o
def olhos_canto(chaves, z=1.02, larg=.085, pos=CANTO):
    """só dois pontos no canto escuro"""
    c = Vector((*pos, z)); d = Vector((-.62, .78, 0)); l = Vector((d.y, -d.x, 0)); O = []
    for k in (-1, 1): o = olho_g('tela_olho%d' % k); o.location = c + l * k * larg / 2; K.some(o, [(0, 0)] + chaves if chaves[0][0] else chaves); O.append(o)
    return O
class Gorila:
    """anda apoiado nos punhos: ossos por região, pés e punhos em sequência cruzada (mão esquerda, pé direito, mão direita, pé esquerdo)"""
    PES = dict(ml=(-.0, 0), mr=(.5, 0), pr=(.25, 0), pl=(.75, 0))
    def __init__(s, alt=1.32):
        a = set(K.D.objects); bpy.ops.import_scene.gltf(filepath=SK + 'gorila.glb'); n = [o for o in K.D.objects if o not in a]; M = [o for o in n if o.type == 'MESH']; bpy.context.view_layer.update(); P = []
        for o in M: W = o.matrix_world.copy(); o.parent = None; o.data.transform(W); o.matrix_world.identity(); P.append(np.array([v.co for v in o.data.vertices]))
        for o in n:
            if o.type != 'MESH': K.D.objects.remove(o, do_unlink=True)
        T = np.concatenate(P); lo, hi = T.min(0), T.max(0); e = alt / (hi[2] - lo[2]); s.M = M; s.P = [(p - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * e for p in P]; s.dim = (hi - lo) * e
        for o, p in zip(M, s.P): o.data.vertices.foreach_set('co', p.astype(np.float32).ravel()); o['viva'] = 1; o.data.update()
        for m in {m for o in M for m in o.data.materials}: b = m.node_tree.nodes.get('Principled BSDF'); b.inputs['Roughness'].default_value = .75
        s.T0 = T0 = [s._pesos(p) for p in s.P]; s.olhos = [olho_g('tela_olho%d' % k) for k in (0, 1)]; K.por_quadro(s.quadro); s.lugar = lambda f: (0, 0, 0, 0); s.abre = [(0, 1)]; T = np.concatenate(s.P); C = T[(T[:, 1] < -.55) & (np.abs(T[:, 2] - .93) < .05)]; mx = float(np.median(C[:, 0])); s.OL = []
        for sx in (-1, 1): k = (np.abs(T[:, 0] - mx - sx * .047) < .014) & (np.abs(T[:, 2] - 1.03) < .014) & (T[:, 1] < -.4); s.OL.append((mx + sx * .047, float(T[k][:, 1].min()) - .001, 1.03))
        s.OL = np.array(s.OL); print('OLHOS', s.OL.round(3).tolist())
    PIV = dict(ml=(.29, -.27, .93), mr=(-.29, -.27, .93), pl=(.24, .47, .60), pr=(-.24, .47, .60)); DOBRA = dict(m=.46, p=.33)
    def _pesos(s, p):
        sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); x, y, z = p.T; W = {}
        for k, (px, py, pz) in s.PIV.items():
            lado = sm(-.03, .10, x * np.sign(px)); W[k] = lado * (sm(.02, -.12, y) * sm(1.0, .60, z) * np.maximum(sm(.08, .20, np.abs(x)), sm(.42, .30, z)) if k[0] == 'm' else sm(.16, .32, y) * sm(.66, .36, z))
        return W, sm(-.18, -.42, y) * sm(.80, 1.02, z)
    def quadro(s, f):
        """lugar(f) = (x, y, giro, metros andados); a passada sai dos metros andados, então o punho não patina"""
        X, Y, g, d = s.lugar(f); t = f / 24; PAS = .86; fase = d / PAS; vivo = min(1.0, 1.0); bal = math.sin(2 * math.pi * fase); resp = .010 * math.sin(t * 2 * math.pi / 2.6)
        A = {}
        for k in s.PIV:
            u = (fase + s.PES[k][0]) % 1.0; a = 17.0 if k[0] == 'm' else 20.0
            if u < .62: th, le = a * (1 - 2 * u / .62), 0.0
            else: v = (u - .62) / .38; th, le = -a + 2 * a * suave(v), math.sin(math.pi * v)
            A[k] = (math.radians(th), le)
        cab = math.radians(5 * math.sin(4 * math.pi * fase + .6) + 2 * math.sin(t * 1.3)); viraf = math.radians(3 * math.sin(t * .9))
        def rx(p, c, a): y, z = p[:, 1] - c[1], p[:, 2] - c[2]; o = p.copy(); o[:, 1] = c[1] + y * math.cos(a) - z * math.sin(a); o[:, 2] = c[2] + y * math.sin(a) + z * math.cos(a); return o
        def faz(p, W, wc):
            o = p.copy(); o[:, 0] *= 1 + resp * 1.2; o[:, 2] += .018 * math.cos(4 * math.pi * fase) + .02 * np.clip(-p[:, 0] * bal * 3, -1, 1) * (p[:, 1] < .2)
            for k, c in s.PIV.items():
                th, le = A[k]; q_ = p.copy(); j = s.DOBRA[k[0]]; b = np.clip((j + .06 - p[:, 2]) / .12, 0, 1)[:, None]; dob = rx(q_, (0, c[1] + (.02 if k[0] == 'm' else -.05), j), (-.42 if k[0] == 'm' else -.5) * le); q_ = q_ * (1 - b) + dob * b; q_ = rx(q_, c, -th); q_[:, 2] += .03 * le; w = W[k][:, None]; o = o * (1 - w) + q_ * w
            h = rx(o, (0, -.34, .86), cab); cz, sz = math.cos(viraf), math.sin(viraf); hx, hy = h[:, 0].copy(), h[:, 1] + .34; h[:, 0], h[:, 1] = hx * cz - hy * sz, hx * sz + hy * cz - .34; o = o + (h - o) * wc[:, None]; c_, s_ = math.cos(math.radians(g)), math.sin(math.radians(g)); return np.stack([X + o[:, 0] * c_ - o[:, 1] * s_, Y + o[:, 0] * s_ + o[:, 1] * c_, o[:, 2]], 1)
        for o, p, (W, wc) in zip(s.M, s.P, s.T0): o.data.vertices.foreach_set('co', faz(p, W, wc).astype(np.float32).ravel()); o.data.update()
        E_ = s.OL; e = faz(E_, {k: np.zeros(2) for k in s.PIV}, np.ones(2)); ab = float(curva(f, s.abre))
        for o, p in zip(s.olhos, e): o.location = p; o.scale = (1, 1, max(ab, .01)); o.hide_render = ab < .05
def fala_sentado(): pass
@E.cena('_gorila', 60)
def gorila_teste(cache):
    s = K.novo(ceu='kloofendal_misty_morning_puresky', forca=1.2); g = Gorila(); g.lugar = lambda f: (0, 1.0 - .03 * f, 0, .03 * f); q.caixa('chao', (0, 0, -.05), (6, 6, .1), K.cor('ch', (150, 150, 150)), bisel=0); K.luz('l', 'area', (2, -2, 4), 300, alvo=(0, 0, .5), tam=2)
    for f in range(0, 60): E.cam(f, (4.2, 1.0 - .03 * f, .8), (0, 1.0 - .03 * f, .65), 45, 4, 8)
# ------------------------------------------------------------ f2: quatro homens, de dia; um levanta cheio de energia
def senta_levanta(A, t, t0, xy, giro=0, dura=1.05):
    """levanta da cadeira: pés parados, tronco vai à frente e sobe"""
    k = suave((t - t0) / dura); F = V(math.sin(math.radians(giro)), -math.cos(math.radians(giro)), 0); L = V(math.cos(math.radians(giro)), math.sin(math.radians(giro)), 0); P = V(xy[0], xy[1], .555); h = A.R0[A.ix['pelvis']][2, 3] - .02; a = suave((t - t0) / (dura * .45)); pel = P + F * (.10 * math.sin(math.pi * min(1, a * .9)) + .42 * suave((t - t0 - .15) / (dura * .8))); pel[2] = P[2] + (h - P[2]) * suave((t - t0 - .28) / (dura * .72)); return k, pel, F, L
@E.cena('f2', 178)
def f2(cache):
    s = lab(noite=False); [K.D.objects.remove(o, do_unlink=True) for o in list(K.D.objects) if o.name.startswith(('dining_chair', 'cadeira_lab', 'fio'))]; X = (-1.35, -.45, .45, 1.35); Q = ('marido_india', 'dorminhoco', 'rastreador_au', 'maratonista'); T0 = 4.55
    for i, (x, n) in enumerate(zip(X, Q)):
        K.modelo('dining_chair_02', (x, .95, 0), 0, nome='cad%d' % i); g = (4, -3, 3, -5)[i]; A = K.Gente(n, (x, 1.0, 0), 0)
        def p(t, A=A, i=i, x=x, g=g):
            if i != 2:
                A.sentado(t, V(x, 1.02, .555), g, frente=(9, 14, 0, 6)[i], cabeca=((10, 16, 0, 5)[i] - (7 * suave((t - 5.1) / .8)), (0, 0, 0, 24)[i] * suave((t - 5.2) / .6) + (-26 * suave((t - 5.0) / .6) if i == 0 else 22 * suave((t - 5.1) / .6) if i == 1 else 0), (2, -5, 0, 4)[i]))
                for l, sx in (('l', 1), ('r', -1)): j = A.P('calf_' + l) * .60 + A.P('thigh_' + l) * .40 + V(sx * .03, 0, .105); A.braco(l, j, V(sx * .75, .55, -.45), V(-sx * .3, -.93, -.2), V(0, .1, -1), 'mesa')
                return
            k, pel, F, L = senta_levanta(A, t, T0, (x, 1.02), 0); A.anda('pelvis', pel - A.P('pelvis')); m = math.sin(math.pi * min(1, max(0, (t - T0) / 1.0))); A.tronco(7 * (1 - k) + 34 * m - 5 * k, 0, 6 * k * math.sin((t - T0) * 5)); A.cabeca(8 * (1 - k) - 6 * k, 14 * k * math.sin((t - T0 - .6) * 3), 0); z = A.R0[A.ix['foot_l']][2, 3]
            for l, sx in (('l', 1), ('r', -1)): A.perna(l, V(x + sx * .13, .60, z), un(V(sx * .1, -1, .5 * (1 - k))), un(V(sx * .14, -1, 0)), (0, 0, 1))
            e = suave((t - T0 - .75) / .7)                                                  # espreguiça: braços abrem para cima e para os lados
            for l, sx in (('l', 1), ('r', -1)):
                j = A.P('calf_' + l) * .5 + A.P('thigh_' + l) * .5 + V(sx * .05, -.02, .10); o = A.P('upperarm_' + l); c = V(o[0] + sx * .33, o[1] - .16, o[2] + .10 - .02 * math.sin((t - T0) * 6)); a = j * (1 - e) + c * e; A.braco(l, a, un(V(sx * .8, .5, -.4 - .5 * e)), un(V(-sx * .3 * (1 - e) - sx * .35 * e, -.93 * (1 - e) - .1 * e, -.2 + 1.2 * e)), un(V(0, .1 - 1.1 * e, -1 * (1 - e))), 'punho' if e > .5 else 'mesa')
        A.gravar(0, 177, p)
    for f, x, y in ((0, -1.75, 3.0), (110, .55, 3.02), (177, .62, 3.03)): E.cam(f, (x, y, 1.36), (x * .72, -.4, 1.02), 30, y - 1.0, 4)
    E.EXPO[:] = [(0, .35)]
# ------------------------------------------------------------ h3: um deles senta na sala; a luz apaga
def apaga(f):
    for o in K.D.objects:
        if o.name in ('luz_teto1', 'luz_teto2', 'luz_frente'): w = o.data.energy; K.energia(o, [(0, w), (f - 1, w), (f, 0.0)])
        if o.name.startswith('tela_tubo'): K.liga(o, [(0, 1), (f, 0)])
@E.cena('h3', 180)
def h3(cache):
    s = lab(noite=False); A = K.Gente('marido_india', (0, .05, 0), 0); T0 = .25; ponto([(0, 0, 0), (179, 0, 0)]); K.luz('luz_tela', 'area', (0, -1.13, 1.17), 4.5, (.35, 1, .62), (0, 0, 1.12), .34, reflete=False); K.luz('luz_fria', 'area', (-2.2, 1.6, 2.55), 34, (.42, .62, 1), (.4, -1.2, .4), 1.6, reflete=False); K.luz('luz_canto', 'area', (2.3, .5, 2.6), 13, (.40, .62, 1), (1.9, -2.6, .7), .9, reflete=False); F0 = 150; apaga(F0)
    def p(t):
        k, pel, F, L = senta_levanta(A, 1.55 - t, .15, (0, .07), 0); A.anda('pelvis', pel - A.P('pelvis')); m = math.sin(math.pi * min(1, max(0, (1.55 - t - .15) / 1.0))); A.tronco(5 * (1 - k) + 32 * m + .6 * A.vivo(0, t), 0, 0); A.cabeca(4 + A.vivo(3, t) + 9 * suave((t - 4.6) / .8) - 9 * suave((t - 6.4) / .4), 0, 0); z = A.R0[A.ix['foot_l']][2, 3]
        for l, sx in (('l', 1), ('r', -1)): A.perna(l, V(sx * .13, -.37, z), un(V(sx * .1, -1, .5 * (1 - k))), un(V(sx * .14, -1, 0)), (0, 0, 1))
        for l, sx in (('l', 1), ('r', -1)): j = A.P('calf_' + l) * (.62 - .2 * k) + A.P('thigh_' + l) * (.38 + .2 * k) + V(sx * (.03 + .09 * k), -.02 * k, .105); A.braco(l, j, V(sx * .75, .55, -.45), V(-sx * .28, -.93, -.22 - .5 * k), V(-sx * .4 * k, .1, -1), 'mesa')
    A.gravar(0, 179, p)
    for f, y in ((0, 3.0), (179, 2.45)): E.cam(f, (.95 - .35 * f / 179, y, 1.55), (.12, -.9, 1.0), 28, y, 4)
    E.EXPO[:] = [(0, .35), (F0 - 1, .35), (F0 + 14, 1.3)]
# ------------------------------------------------------------ h4: segue o pontinho; a tela começa a entortar
@E.cena('h4', 157)
def h4(cache):
    s = lab(); K.D.objects['cadeira_lab'].location = (0, .9, 0); K.D.objects.remove(K.D.objects['tela_radar'], do_unlink=True); K.D.objects.remove(K.D.objects['vidro_tela'], do_unlink=True); T = K.disco('tela_radar', R_TELA, K.D.materials['tela_radar'], TELA, (0, 0, 180), curva=.022, aneis=26); T['viva'] = 1; b = np.empty(len(T.data.vertices) * 3, np.float32); T.data.vertices.foreach_get('co', b); b = b.reshape(-1, 3).copy(); P = ponto([(0, 0, 0)])
    P.animation_data_clear(); cam = lambda t: (.62 * math.sin(t * 1.25 - .4), .42 * math.sin(t * 1.9 + .5))
    def dob(x, z, t):
        k = suave((t - 5.0) / 1.5); r = np.sqrt(x * x + z * z) / R_TELA; a = k * 1.15 * np.exp(-(r * 1.5) ** 2) * math.sin(1.2 + t * .9) + k * .55 * (1 - np.clip(r, 0, 1)); w = k * .022 * np.sin(z / R_TELA * 5 + t * 5) * np.clip(1 - r, 0, 1) * 2; return x * np.cos(a) - z * np.sin(a) + w, x * np.sin(a) + z * np.cos(a), k * .05 * np.clip(1 - r * r, 0, 1) * (.5 + .5 * math.sin(t * 4))
    def qd(f):
        t = f / 24; x, z, y = dob(b[:, 0], b[:, 2], t); T.data.vertices.foreach_set('co', np.stack([x, b[:, 1] - y * 1.2, z], 1).astype(np.float32).ravel()); T.data.update(); u, v = cam(t); x, z, y = dob(np.array([u * R_TELA]), np.array([v * R_TELA]), t); P.location = (-float(x[0]), TELA[1] + .026 - .022 * min(1, u * u + v * v) + float(y[0]) * 1.2 + .002, TELA[2] + float(z[0]))
    K.por_quadro(qd)
    for f, d in ((0, .98), (156, .60)): E.cam(f, (.13 * (1 - f / 156) - .02, TELA[1] + d, 1.20), (0, TELA[1], 1.17), 40, d, 2.8)
    E.EXPO[:] = [(0, 1.1)]
# ------------------------------------------------------------ h5: dois pontos, a silhueta, e ele vem
@E.cena('h5', 191)
def h5(cache):
    s = lab(papel=False); [K.D.objects.remove(o, do_unlink=True) for o in list(K.D.objects) if o.name.startswith(('metal_office', 'reg', 'dining_chair', 'cadeira_lab'))]; g = Gorila(1.36); A0, B0 = V(1.95, -2.05), V(.55, -.02); d = un(B0 - A0); gi = math.degrees(math.atan2(d[0], -d[1])); comp = float(np.linalg.norm(B0 - A0))
    def lugar(f): t = f / 24; k = suave((t - 2.3) / 5.4) * .55 + .45 * min(1, max(0, (t - 2.6) / 5.3)); p = A0 + (B0 - A0) * k; return p[0], p[1], gi, comp * k
    g.lugar = lugar; g.abre = [(0, 0), (26, 0), (32, 1), (62, 1), (64, .05), (67, 1), (190, 1)]
    K.luz('luz_contra', 'area', (2.2, -2.7, 2.5), 26, (.45, .66, 1), (1.0, -.6, .7), .8, reflete=False); K.energia(K.D.objects['luz_contra'], [(0, .6), (44, .6), (96, 26), (190, 26)]); K.D.objects['luz_canto'].data.energy = 3
    for f, p in ((0, (-.62, 1.42, .78)), (190, (-.50, 1.55, .62))): E.cam(f, p, (1.35 - .75 * f / 190, -1.6 + 1.1 * f / 190, .82 + .12 * f / 190), 27, 3.6 - 1.7 * f / 190, 2.4)
    E.EXPO[:] = [(0, 1.0)]
# ------------------------------------------------------------ h6: a agulha dispara; a mão aperta o joelho com o vulto ao fundo
@E.cena('h6', 112)
def h6(cache):
    s = lab(papel=False); K.D.objects['cadeira_lab'].location = (0, .02, 0); y = np.load(K.TEX + 'papel_coracao.npy'); W, H = 8192, 512; LP = 3.2; LA = .20; Z = .985; x0 = -1.36; u0 = 18.9 * 170 / W; v = 170 / W * 1.25
    ti = K.quadro('papel', LP, LA, K.foto('papel_coracao', 'papel_coracao.jpg', .8), (0, -1.46, Z), (90, 0, 0)); ti.rotation_euler = (math.radians(-90), 0, 0)
    ti.rotation_euler = (math.radians(-90), 0, math.pi); ne = q.caixa('agulha', (0, 0, 0), (.0024, .105, .0024), K.cor('ag', (210, 60, 40), .3)); q.caixa('ponte', (x0, -1.335, Z + .024), (.12, .03, .026), K.D.materials['baquelite']); q.caixa('tampa_papel', (x0 - .155, -1.46, Z + .012), (.30, .25, .03), K.D.materials['gabinete'], bisel=.006)
    def qd(f):
        t = f / 24; u = u0 + v * t; ti.location.x = x0 + (u - .5) * LP; py = -1.46 + (.5 - y[int(u * W)] / H) * -LA; a, b = Vector((x0, -1.345, Z + .02)), Vector((x0, py, Z + .003)); ne.location = (a + b) / 2; ne.rotation_mode = 'QUATERNION'; ne.rotation_quaternion = (b - a).to_track_quat('Y', 'Z'); ne.scale = (1, (b - a).length / .105, 1)
    K.por_quadro(qd); K.luz('luz_papel', 'area', (-1.7, -.9, 1.7), 4, (1, .9, .74), (-1.3, -1.46, 1), .3); q.caixa('reg_apoio', (.10, -1.46, Z - .012), (3.2, .23, .016), K.D.materials['painel_preto']); [K.D.objects.remove(o, do_unlink=True) for o in list(K.D.objects) if o.name.startswith('metal_office')]; q.caixa('reg_mesa', (-1.62, -1.75, .39), (2, .9, .78), K.D.materials['gabinete'])
    A = K.Gente('marido_india', (0, .05, 0), 0)
    def p(t):
        k = suave((t - 3.1) / .35); A.sentado(t, V(0, .07, .555), 0, frente=5 - 9 * k, cabeca=(2, 0, 0))
        for l, sx in (('l', 1), ('r', -1)): j = A.P('calf_' + l) * .72 + A.P('thigh_' + l) * .28 + V(sx * .02, .02, .092) + V(*(np.random.default_rng(int(t * 24)).normal(0, .0011, 3) * k)); A.braco(l, j, V(sx * .8, .5, -.4), V(-sx * .2, -.95, -.22), V(0, .1, -1), dict(index=(14 + 34 * k, 16 + 30 * k, 8), middle=(16 + 34 * k, 18 + 32 * k, 9), ring=(19 + 32 * k, 20 + 32 * k, 10), pinky=(22 + 30 * k, 22 + 30 * k, 12), polegar=.3 + .3 * k))
    A.gravar(0, 111, p); g = Gorila(1.36); g.lugar = lambda f: (1.30 - .20 * f / 111, -1.42 + .21 * f / 111, -137, .32 * f / 111); K.D.objects['luz_canto'].data.energy = 8; [setattr(o, 'hide_render', False) for o in g.M]
    F = 74; c = [o for o in K.D.objects if o.name.startswith(('metal_office', 'reg', 'papel', 'agulha', 'ponte', 'tampa_papel'))]; [K.some(o, [(0, 1), (F, 0)]) for o in c]; [K.some(o, [(0, 0), (F, 1)]) for o in g.M]; g.abre = [(0, 0), (F - 1, 0), (F, 1), (111, 1)]
    E.cam(0, (-1.18, -1.13, 1.20), (-1.30, -1.465, .985), 44, .40, 4); E.cam(F - 1, (-1.21, -1.16, 1.17), (-1.31, -1.465, .985), 44, .36, 4); E.cam(F, (-.70, -.02, .92), (.24, -.70, .76), 26, .62, 2.4); E.cam(111, (-.66, -.05, .90), (.27, -.72, .79), 26, .58, 2.4); K.luz('luz_mao', 'area', (-.9, -.9, 1.5), 3.2, (.62, .80, 1), (-.13, -.33, .6), .35, reflete=False); E.corta(F)
    E.EXPO[:] = [(0, .9)]

# ------------------------------------------------------------ h7: ele sai correndo; a luz acende; o canto está vazio
@E.cena('h7', 190)
def h7(cache):
    s = lab(papel=False); F1 = 104; po = K.D.objects['porta_lab']; A = K.Gente('marido_india', (0, .05, 0), 0); cad = K.D.objects['cadeira_lab']; PV = V(0, .07, .555); T0 = .42; vel = 3.1
    def caminho(t): return 0 if t < T0 + .55 else vel * (t - T0 - .55) * suave((t - T0 - .40) / .5)
    def p(t):
        if t < T0 + .30: A.sentado(t, PV, 0, frente=5 - 16 * suave((t - .1) / .4), cabeca=(-6, 0, 0)); [A.solto(l, abre=16, frente=20, dobra=60, pose='punho') for l in 'lr']; return
        k = suave((t - T0 - .30) / .38); gi = 180 * k; an = caminho(t); F = V(math.sin(math.radians(gi)), -math.cos(math.radians(gi)), 0); L = V(math.cos(math.radians(gi)), math.sin(math.radians(gi)), 0); h = A.R0[A.ix['pelvis']][2, 3]; fase = an / 1.15; y = .02 + an; pel = V(.32 * k, y, PV[2] + (h - .07 - PV[2]) * suave((t - T0 - .28) / .32) + .03 * math.cos(4 * math.pi * fase)); A.gira('pelvis', atuar.rot([0, 0, 1], gi)); A.anda('pelvis', pel - A.P('pelvis')); A.tronco(17, 0, 10 * math.sin(2 * math.pi * fase) * k); A.cabeca(-4, 0, 0); z0 = A.R0[A.ix['foot_l']][2, 3]; anda = suave((t - T0 - .5) / .35)
        for l, sx in (('l', 1), ('r', -1)):
            u = (fase + (0 if l == 'l' else .5)) % 1; av = (.36 * (1 - 2 * u / .42) if u < .42 else -.36 + .72 * suave((u - .42) / .58)) * anda; al = (0 if u < .42 else .30 * math.sin(math.pi * (u - .42) / .58) + .06) * anda; pe = V(pel[0], pel[1], z0 + al) + F * av + L * sx * .09; pit = 38 * math.sin(math.pi * min(1, max(0, (u - .30) / .5))) * anda; A.perna(l, pe, un(F + L * sx * .1), un(F * math.cos(math.radians(pit)) - V(0, 0, 1) * math.sin(math.radians(pit))), un(V(0, 0, 1) * math.cos(math.radians(pit)) + F * math.sin(math.radians(pit)))); A.solto(l, abre=14, frente=(-38 if u < .5 else 38) * math.cos(2 * math.pi * u) * (1 if u < .5 else -1) * anda, dobra=78, pose='punho')
    A.gravar(0, 60, p)
    for o in A.O.values(): K.some(o, [(0, 1), (46, 0)])
    for f in range(0, 40):                                                             # a cadeira tomba para o lado quando ele salta dela
        t = f / 24 - T0 - .18; k = min(1, max(0, t / .42)); K.anima(cad, f, (-.16 * suave(k), .02 - .20 * suave(k), .20 * k * k), (0, -88 * k * k + (5 * math.sin((t - .42) * 26) * math.exp(-(t - .42) * 7) if t > .42 else 0), 14 * k))
    for f, g in ((0, 96), (36, 96), (44, 104), (52, 104), (66, 4), (68, 0), (70, 3), (73, 0)): K.anima(po, f, rot=(0, 0, -g))
    fi = [o for o in K.D.objects if o.name.startswith('fio')]; fios(None, 0, 1); [K.some(o, [(0, 1), (17, 0)]) for o in K.D.objects if o.name.startswith('fio')]; m = K.D.materials['fio_lab']
    for i in range(3): o = q.tubo('solto', [(-1.08, -1.38, .86), (-.86 + .1 * i, -1.2, .52), (-.70 + .05 * i, -.98 + .1 * i, .03), (-.44 + .1 * i, -.76 + .16 * i, .012), (-.22 - .1 * i, -.60 + .2 * i, .012)], .0032, m); K.some(o, [(0, 0), (17, 1)])
    ponto([(f, .5 * math.sin(f / 19), .4 * math.sin(f / 13)) for f in range(0, 190, 4)])
    # corte: o canto vazio; a luz do teto pisca e acende
    luzes = [K.luz('luz_teto1', 'area', (-.9, -.4, 2.80), 62, (1, .97, .90), (-.9, -.4, 0), 1.3, .3), K.luz('luz_teto2', 'area', (.9, -.4, 2.80), 62, (1, .97, .90), (.9, -.4, 0), 1.3, .3)]; tb = [q.caixa('tela_tubo%d' % (x > 0), (x, -.4, 2.80), (1.3, .16, .05), K.tela('luz_tubo%d' % (x > 0), None, 5, (255, 250, 236))) for x in (-.9, .9)]; P = [(0, 0), (F1 + 11, 0), (F1 + 12, .7), (F1 + 14, .05), (F1 + 19, .05), (F1 + 20, 1), (F1 + 22, .3), (F1 + 24, 1), (189, 1)]
    [K.energia(l, [(f, 62 * v) for f, v in P]) for l in luzes]; [K.liga(o, P, False) for o in tb]
    E.cam(0, (.95, 2.2, .52), (.05, -.3, .72), 26, 2.4, 3.2); E.cam(30, (.90, 2.25, .50), (.10, .1, .66), 26, 2.2, 3.2); E.cam(52, (.80, 1.9, .62), (.02, 3.0, .85), 26, 1.7, 3.2); E.cam(F1 - 1, (.78, 1.86, .62), (.02, 3.0, .86), 26, 1.7, 3.2); E.cam(F1, (-1.1, 1.25, 1.42), (1.95, -2.4, .72), 27, 4.2, 4); E.cam(189, (-.86, .98, 1.36), (2.0, -2.4, .74), 27, 4.0, 4); E.corta(F1)
    E.EXPO[:] = [(0, 1.0), (F1 + 11, 1.2), (F1 + 26, .35)]
# ------------------------------------------------------------ h8: o papel comprido no chão; uma criança sentada na cama, de costas
@E.cena('h8a', 151)
def h8a(cache):
    s = lab(noite=False, papel=False); [K.D.objects.remove(o, do_unlink=True) for o in list(K.D.objects) if o.name.startswith(('fio', 'dining_chair', 'cadeira_lab'))]; pc = K.foto('papel_coracao', 'papel_coracao.jpg', .8); pts = [(-1.66, -1.46, .975), (-1.70, -1.40, .95), (-1.62, -1.10, .72), (-1.45, -.98, .30), (-1.38, -.94, .12), (-1.28, -.90, .03), (-1.10, -.84, .010), (-.6, -.72, .016), (-.1, -.62, .008), (.4, -.50, .022), (.9, -.42, .008), (1.5, -.34, .02), (2.1, -.26, .008)]; fita(pc, 'fita', pts, .22, .28, 1.0, lado=(.14, 1, 0))
    for f, x in ((0, -1.30), (150, .95)): E.cam(f, (x - .10, .02 + .05 * f / 150, .52), (x + .12, -.70 + .20 * f / 150, .0), 34, .86, 4)
    E.EXPO[:] = [(0, .2)]
def quarto_crianca():
    s = K.novo(.10, forca=.05, cor=(.35, .55, 1)); par = K.cor('parede_c', (96, 134, 164), .85); chao = K.tx('wood_floor_worn', 2.0, 'chao_c', .5); teto = K.cor('teto_c', (180, 186, 190), .9); rod = K.cor('rod_c', (200, 206, 208), .5); K.sala(-2, 2, -2.2, 2.2, 2.6, par, chao, teto, abertas=('y0',), barra=rod)
    ja = K.cor('caixilho', (206, 212, 214), .4); q.caixa('noite', (0, -2.20, 1.4), (1.2, .02, 1.3), K.tela('luz_noite', None, .5, (70, 110, 190)), bisel=0); [q.caixa('parede_j', c, z, par, bisel=0) for c, z in (((-1.32, -2.2, 1.3), (1.36, .1, 2.6)), ((1.32, -2.2, 1.3), (1.36, .1, 2.6)), ((0, -2.2, .36), (1.3, .1, .72)), ((0, -2.2, 2.34), (1.3, .1, .54)))]; [q.caixa('cx', c, z, ja) for c, z in (((0, -2.16, 1.4), (.04, .05, 1.36)), ((0, -2.16, 1.4), (1.28, .05, .04)), ((-.64, -2.14, 1.4), (.06, .07, 1.42)), ((.64, -2.14, 1.4), (.06, .07, 1.42)), ((0, -2.14, .72), (1.4, .12, .05)), ((0, -2.14, 2.08), (1.34, .07, .06)))]
    co = K.tx('rough_linen', .5, 'colcha', .95, cor=(180, 190, 200)); q.caixa('colchao', (0, -.2, .40), (1.05, 1.95, .26), co, bisel=.07, seg=5); fe = K.cor('ferro', (190, 196, 200), .35, .2)
    for y, h in ((.80, 1.0), (-1.20, .72)): [q.caixa('pe_cama', (x, y, h / 2), (.045, .045, h), fe) for x in (-.54, .54)]; [q.caixa('barra_c', (0, y, z), (1.08, .035, .035), fe) for z in (h - .03, .42)]; [q.caixa('grade', (x, y, (h + .40) / 2), (.018, .018, h - .42), fe) for x in (-.36, -.18, 0, .18, .36)]
    K.luz('luz_lua', 'area', (.2, -2.05, 1.5), 34, (.72, .84, 1), (0, .1, .6), 1.1, 1.2, reflete=False); K.luz('luz_fundo', 'area', (-1.6, 1.8, 2.3), 5, (.55, .66, 1), (0, -.2, .7), 1.2, reflete=False); return s
@E.cena('h8b', 144)
def h8b(cache):
    s = quarto_crianca(); A = K.Gente('menino_fr', (0, -.1, 0), 0, cores=dict(roupa=(1.6, 1.7, 1.9)))
    def p(t):
        PV = V(0, .02, .60); A.anda('pelvis', PV - A.P('pelvis')); m = A.vivo(0, t); A.tronco(24 + .6 * m + 1.2 * math.sin(t * 5.2), 1.0 * A.vivo(1, t), 0); A.cabeca(6 + A.vivo(3, t) - 10 * suave((t - 2.0) / .5), 16 * suave((t - 2.0) / .5) - 16 * suave((t - 3.0) / .4), 0)
        for l, sx in (('l', 1), ('r', -1)): A.perna(l, V(sx * .10, -.32, .60), un(V(sx * .10, -.35, 1)), un(V(sx * .1, -1, 0)), (0, 0, 1))
        for l, sx in (('l', 1), ('r', -1)): A.braco(l, V(-sx * .02, -.36, .80 + .012 * sx), un(V(sx * .9, .1, -.4)), un(V(-sx, -.1, -.05)), un(V(0, 1, 0)), 'segura')
    A.gravar(0, 143, p)
    for f, y in ((0, 2.02), (143, 1.62)): E.cam(f, (-.36 + .10 * f / 143, y, 1.16), (.02, -.4, .92), 32, y + .05, 2.4)
    E.EXPO[:] = [(0, 1.1)]
# ------------------------------------------------------------ h9: as mãos dos colegas no ombro dele; ele continua
@E.cena('h9', 120)
def h9(cache):
    s = lab(noite=False); fios(None, 0, 1); ponto([(f, .5 * math.sin(f / 19), .4 * math.sin(f / 13)) for f in range(0, 120, 4)]); A = paciente(119, lambda t: (22 - 20 * suave((t - 2.0) / 1.2) + .5 * math.sin(t * 3), 0, 0), frente=lambda t: 17 - 11 * suave((t - 1.8) / 1.2) + 1.1 * math.sin(t * 2.1)); C = []
    for n, sx, atraso in (('visitante_b', 1, 0), ('rastreador_au', -1, .5)):
        B = K.Gente(n, (sx * .56, .42, 0), 0)
        def p(t, B=B, sx=sx, at=atraso):
            A.zera(); fr = 17 - 11 * suave((t - 1.8) / 1.2) + 1.1 * math.sin(t * 2.1); A.sentado(t, V(0, .07, .555), 0, frente=fr, cabeca=(0, 0, 0)); om = A.P('upperarm_' + ('l' if sx > 0 else 'r')) + V(-sx * .055, .05, .085); g = sx * -24; B.em_pe(t, (sx * .60, .46), g, frente=9, cabeca=(18, 0, 0)); l = 'r' if sx > 0 else 'l'; o = 'l' if sx > 0 else 'r'; k = suave((t - .35 - at) / .7); r = V(sx * .52, .22, .86); m = r + (om - r) * k + V(0, 0, .10 * math.sin(math.pi * k)) + V(0, 0, .008 * max(0, math.sin((t - 2.2 - at) * 7)) * (t > 2.2 + at) * (t < 3.6 + at)); B.braco(l, m, un(V(sx * .5, .7, -.6)), un(V(-sx * .75, -.62, -.12)), un(V(0, .12, -1)), 'plana' if k > .5 else 'solta'); B.solto(o, abre=11, frente=5)
        B.gravar(0, 119, p)
    for f, y in ((0, 2.25), (119, 1.90)): E.cam(f, (.10 - .10 * f / 119, y, 1.18), (0, -.6, 1.02), 40, y - .05, 2.8)
    E.EXPO[:] = [(0, .35)]
