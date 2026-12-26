"""CENAS DE MESA E DE EXPLICAÇÃO (a8, a10, b5, c4, c8, c12, f6, g1, g2, g5, g6, g7, i1, i2, i3, i5, i6)."""
import bpy, math, os, random, numpy as np
import estudio as E, quarto as q, objetos as ob, cenarios as K
from atuar import curva, un, rot, suave
from mathutils import Vector, Matrix
D = E.D; V = lambda *a: np.array(a, float); Z = V(0, 0, 1); SK = os.environ.get('SK_GLB', '/tmp/claude-0/s/667494073717/scratchpad/sete_sk/glb/')
def carrega(arq, comp, eixo=None, loc=(0, 0, 0), giro=0, nome='mod'):
    """.glb da Sketchfab: centra, pés em z = 0, tamanho = maior lado (ou o eixo pedido) em metros"""
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=arq); n = [o for o in D.objects if o not in a]; bpy.context.view_layer.update(); M = [o for o in n if o.type == 'MESH']; P = np.array([o.matrix_world @ Vector(c) for o in M for c in o.bound_box]); lo, hi = P.min(0), P.max(0); e = comp / ((hi - lo).max() if eixo is None else (hi - lo)[eixo]); piv = ob.raiz(nome); q.PAI[0] = None; T = Matrix.Scale(e, 4) @ Matrix.Translation(-Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])))
    for o in M: w = o.matrix_world.copy(); o.parent = piv; o.matrix_parent_inverse.identity(); o.matrix_basis = T @ w
    [D.objects.remove(o, do_unlink=True) for o in n if o.type != 'MESH']; piv.location = loc; piv.rotation_euler.z = math.radians(giro); print('MODELO', nome, ((hi - lo) * e).round(3).tolist()); return piv, M
@E.cena('_ver', 4)
def _ver(cache):
    s = K.novo(.05); q.ATUAL[0] = 'x'; q.caixa('chao', (0, 0, -.02), (6, 6, .04), K.cor('ch', (150, 150, 150), .6), bisel=0); carrega(SK + 'maquina.glb', .40, loc=(-.35, 0, 0), nome='maq'); r = K.modelo('street_rat', (.35, 0, 0), 0); bpy.context.view_layer.update(); mm = [o for o in r.children_recursive if o.type == 'MESH']; bb = np.array([o.matrix_world @ Vector(c) for o in mm for c in o.bound_box]); print('MODELO rato', (bb.max(0) - bb.min(0)).round(3).tolist(), [(o.name, len(o.data.vertices)) for o in mm]); K.luz('a', 'area', (-1, -1.5, 1.6), 40, (1, .95, .9), (0, 0, 0), .8); K.luz('b', 'area', (1.5, 1, 1.2), 14, (.8, .9, 1), (0, 0, 0), .8)
    for f, (c, a) in enumerate((((-.35, -1.0, .45), (-.35, 0, .1)), ((-.35, 0, 1.2), (-.35, .01, 0)), ((.35, -.7, .2), (.35, 0, .06)), ((1.0, 0, .2), (.35, 0, .06)))): E.cam(f, c, a, 40, 1.0, 8)
    E.corta(1, 2, 3)
def letrinha(nome, txt, m, tam, prof=.0004):
    """letra pequena e nítida (nasce grande e encolhe, para o bisel não engordar), em pé olhando para -Y"""
    from cenas_dia3 import letra
    o, w = letra(nome, txt, m, .30); e = tam / .30; o.data.transform(Matrix.Diagonal((e, e, prof / .0122, 1))); o.data.transform(Matrix.Rotation(math.radians(90), 4, 'X')); return o, w * e
TX = K.TEX; MD = lambda: D.materials.get('mesa_m') or K.tx('wood_floor', 1.1, 'mesa_m', .38, .6)
def base(N, quente=36, frio=10, fundo=(22, 28, 40), tampo=None, expo=.15):
    """tampo de mesa grande (z = 0) num estúdio escuro azulado, com luz quente de abajur e contorno frio"""
    s = K.novo(.05); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = expo; q.ATUAL[0] = 'mesa'; q.PAI[0] = None; q.caixa('tampo', (0, 0, -.03), (3.4, 2.4, .06), (tampo or MD)(), bisel=.004); q.caixa('fundo', (0, 2.6, .6), (9, .1, 4.4), K.cor('fundo_m', fundo, .95), bisel=0); q.caixa('piso', (0, 0, -.8), (9, 9, .1), K.cor('piso_m', (26, 26, 30), .8), bisel=0)
    if quente: K.luz('luz_quente', 'area', (-.75, .55, 1.15), quente, (1, .82, .60), (0, 0, 0), .32, reflete=False)
    if frio: K.luz('luz_fria', 'area', (1.2, 1.1, .85), frio, (.55, .74, 1), (0, 0, 0), .7, reflete=False)
    K.luz('luz_geral', 'area', (.2, -1.5, 1.7), 9, (.86, .92, 1), (0, 0, 0), 1.1, reflete=False); return s
def folha(nome, m, x, y, giro=0, larg=.21, alt=.297, z=.0012, dobra=.004):
    """folha de papel deitada na mesa, texto virado para quem olha de -Y"""
    v = ob.raiz('p_' + nome); n = 10; Vt, F, U = [], [], []; f_ = random.Random(nome); a, b = f_.uniform(0, 6), f_.uniform(.5, 1)
    for j in range(n + 1):
        for i in range(n + 1): u, w = i / n, j / n; Vt.append(((u - .5) * larg, (w - .5) * alt, dobra * b * (abs(2 * u - 1) ** 3 * (.6 + .4 * math.sin(a + w * 5)) + .3 * abs(2 * w - 1) ** 4))); U.append((u, w))
    for j in range(n):
        for i in range(n): k = j * (n + 1) + i; F.append((k, k + 1, k + n + 2, k + n + 1))
    me = D.meshes.new(nome); me.from_pydata(Vt, [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; o = q.obj(nome, me, m, liso=True); o.parent = v; o.matrix_parent_inverse.identity(); v.location = (x, y, z); v.rotation_euler.z = math.radians(giro); q.PAI[0] = None; return v
def decalque(nome, arq, larg, alt):
    m = D.materials.get('dq_' + arq) or K.foto('dq_' + arq, arq, .7); m['recorte'] = 1; o = K.quadro(nome, larg, alt, m, rot=(-90, 0, 0)); o.data.transform(Matrix.Rotation(math.radians(-90), 4, 'X')); o.rotation_euler = (0, 0, 0); return o
def carimbo(nome, arq, x, y, z, giro, fr, larg=.115, alt=.044):
    """carimbo de madeira: desce, bate no quadro fr, sobe; a tinta aparece no papel"""
    v = ob.raiz('car_' + nome); q.PAI[0] = v; mad, ponta = D.materials.get('car_mad') or K.cor('car_mad', (118, 62, 32), .30), D.materials.get('car_bor') or K.cor('car_bor', (150, 40, 34), .6); q.caixa('cb', (0, 0, .004), (larg, alt, .008), ponta, bisel=.001); q.caixa('cm', (0, 0, .020), (larg + .006, alt + .006, .024), mad, bisel=.004, seg=4); q.torno('cp', [(0, .122), (.010, .121), (.018, .112), (.0195, .100), (.015, .088), (.009, .072), (.008, .055), (.012, .040), (.018, .032), (.018, .030)], mad, 40); q.PAI[0] = None; g = giro
    for f, dz, dy, t in ((fr - 16, .34, -.10, -18), (fr - 5, .11, -.02, -7), (fr, 0, 0, 0), (fr + 5, 0, 0, 0), (fr + 9, .05, -.01, -4), (fr + 20, .36, -.16, -20)): K.anima(v, f, loc=(x, y + dy, z + dz), rot=(t, 0, g))
    K.some_tudo = None
    for o in v.children_recursive:
        if o.type == 'MESH': K.some(o, [(0, 0), (max(1, fr - 16), 1), (fr + 20, 0)])
    d = decalque('tinta_' + nome, arq, larg, alt); d.location = (x, y, z + .0016); d.rotation_euler.z = math.radians(g); K.some(d, [(0, 0), (fr, 1)]); return v
def curva_cam(N, chaves_, lente, abert=5, corte=None):
    """câmera por chaves [(t, pos, alvo, lente?)] com aceleração suave"""
    for f in range(N):
        t = f / 24; K_ = chaves_ if corte is None else [k for k in chaves_ if (k[0] < corte / 24) == (f < corte)]; g = lambda i, j: float(curva(t, [(k[0], k[i][j]) for k in K_])); c = Vector([g(1, j) for j in range(3)]); a = Vector([g(2, j) for j in range(3)]); E.cam(f, c, a, lente if len(chaves_[0]) < 4 else float(curva(t, [(k[0], k[3]) for k in K_])), (a - c).length, abert)
def poeira(n, f0, raio, esp, seed=1, z=.006):
    """anel de poeira que sai para os lados"""
    r = random.Random(seed); m = K.cor('po', (206, 194, 172), .95); b = q.torno('po_m', [(0, .001), (.0008, .0005), (.0008, -.0005), (0, -.001)], m, 6, (0, 0, -5))
    for i in range(n):
        o = D.objects.new(f'po{i}', b.data); bpy.context.scene.collection.objects.link(o); a = r.uniform(0, 2 * math.pi); e = V(math.cos(a) * raio[0], math.sin(a) * raio[1], 0); d = V(math.cos(a), math.sin(a), 0) * r.uniform(.05, esp) + Z * r.uniform(.01, .09); T = r.randint(18, 44); K.some(o, [(0, 0), (f0, 1), (f0 + T, 0)])
        for k in range(5): u = k / 4; K.anima(o, f0 + round(T * u), loc=tuple(e + d * (1 - (1 - u) ** 2.6) + Z * (z - .03 * u * u * (d[2] < .05))), esc=r.uniform(.5, 1.3) * (1 - .8 * u))
# ---------------------------------------------------------------- a8: o livro dos recordes bate na mesa
@E.cena('a8', 88)
def a8(cache):
    N, B, C = 88, 13, 58; base(N, quente=48, frio=20); cp, pg = K.foto('capa', 'capa_livro.jpg', .42), K.cor('miolo', (232, 222, 196), .85); vm = K.cor('capa_l', (92, 24, 24), .45); v = ob.raiz('livro'); q.PAI[0] = v; q.caixa('miolo', (.004, 0, .030), (.222, .312, .046), pg, bisel=.001); q.caixa('capa_b', (0, 0, .004), (.240, .330, .006), vm, bisel=.002); q.caixa('capa_c', (0, 0, .057), (.240, .330, .006), vm, bisel=.002); q.caixa('lomb', (-.119, 0, .030), (.007, .330, .058), vm, bisel=.003); t = K.quadro('capa_f', .232, .320, cp, (0, 0, .0605)); t.data.transform(Matrix.Rotation(math.radians(-90), 4, 'X')); q.PAI[0] = None
    for i in range(18): z = .010 + i * .0024; q.PAI[0] = v; q.caixa('fl', (.1156, 0, z), (.0006, .310, .0005), K.cor('fl_m', (180, 168, 140), .9) if i == 0 else D.materials['fl_m'], bisel=0)
    q.PAI[0] = None; [K.anima(v, f, loc=(0, 0, z), rot=(rx, ry, -9 + g)) for f, z, rx, ry, g in ((0, .52, 9, -7, 5), (5, .40, 7, -5, 3.5), (9, .20, 4, -3, 1.5), (B, 0, 0, 0, 0), (B + 3, .012, -1, 1, 0), (B + 6, 0, 0, 0, 0), (N, 0, 0, 0, 0))]; K.linear(v) if hasattr(K, 'linear') else None; poeira(150, B, (.13, .17), .34); carimbo('enc', 'selo_enc.png', .002, -.108, .0612, -6, C, .20, .0763)
    tr = lambda f: .010 * math.exp(-(f - B) / 4) * math.sin((f - B) * 2.1) if f >= B else 0
    for f in range(N): k = suave(f / (N - 1)); c = Vector((.10 - .10 * k, -.62 + .12 * k, .46 + .16 * k + tr(f))); a = Vector((0, -.015 - .035 * k, .05)); E.cam(f, c, a, 40 + 4 * k, (a - c).length, 4)
# ---------------------------------------------------------------- a10: estudos reais e os dois selos do vídeo
@E.cena('a10', 245)
def a10(cache):
    N = 245; base(N, quente=46, frio=12, expo=.1); P = [(-.46, .10, 7), (-.20, -.02, -5), (.08, .07, 4), (.36, -.03, -6), (.63, .10, 8), (.86, -.06, -3)]
    for i, (x, y, g) in enumerate(P): folha(f'est{i}', K.foto(f'est{i}', f'est_{i}.jpg', .85), x, y, g, z=.0012 + .0010 * (i % 2)); folha(f'esb{i}', D.materials['est%d' % (i - 1)] if i else K.foto('est9', 'est_4.jpg', .85), x + .05, y + .29, -g * 1.6, z=.0006)
    ob_ = K.modelo('magnifying_glass_01', (.22, -.24, .004), 40, 1.0) if os.path.isdir(K.PH + 'modelo/magnifying_glass_01') or True else None; h = folha('ficha', K.cor('ficha_m', (244, 238, 220), .85), .50, -.235, -4, .16, .10, z=.003, dobra=.001); K.foto('placa_f', 'placa_hryz.png'); pl = K.quadro('placa_fq', .10, .025, D.materials['placa_f'], (-.38, -.13, .003)); pl.data.transform(Matrix.Rotation(math.radians(-90), 4, 'X')); carimbo('real', 'selo_real.png', -.195, -.085, .0042, -11, 49); carimbo('imag', 'selo_imag.png', .50, -.235, .0052, 5, 197, .125, .048); curva_cam(N, [(0, (-.34, -.36, .56), (-.32, .03, 0), 34), (1.9, (-.24, -.36, .44), (-.21, -.04, 0), 38), (3.4, (-.12, -.34, .50), (-.10, .0, 0), 36), (6.4, (.42, -.36, .60), (.42, .02, 0), 34), (8.0, (.50, -.52, .36), (.50, -.20, 0), 38), (10.2, (.50, -.50, .32), (.50, -.215, 0), 41)], 34, 4)
# ---------------------------------------------------------------- c4: a máquina de escrever, dia 2, dia 3, dia 4
@E.cena('c4', 102)
def c4(cache):
    from cenas_dia3 import letra
    N = 102; base(N, quente=26, frio=9, tampo=lambda: K.tx('wood_floor_worn', 1.2, 'mesa_med', .4, .6), expo=.35); carrega(SK + 'maquina.glb', .40, nome='maq'); pp = K.cor('papel_mq', (240, 233, 212), .9); W = .230; X0, Y0, Z0 = 0, .044, .300; inc = math.radians(-14); v = q.vazio('papel_v', (X0, Y0, Z0), (inc, 0, 0)); q.PAI[0] = v; K.quadro('pap', W, .26, pp, (0, 0, .110)).parent = v; q.PAI[0] = None; tinta = K.cor('tinta_mq', (24, 22, 26), .8); verm = K.cor('tinta_mv', (150, 26, 22), .8); L = ['DIA 2: OLHO SEM FOCO', 'DIA 3: ENJOO, HUMOR RUIM', 'DIA 4: VISÕES']; f = 8; pas = .0076; batidas = []
    alt = [(0, 0)]
    for l, tx_ in enumerate(L):
        x = -W / 2 + .020; n = len(tx_); dur = 24 if l < 2 else 20
        for k, ch in enumerate(tx_):
            fr = f + round(k * dur / n)
            if ch != ' ': o, _ = letrinha(f'le{l}_{k}', ch, verm if k < 5 else tinta, .0104, .00012); o.parent = v; o.location = (x, -.0006, .050 + (2 - l) * .021 - .0); K.some(o, [(0, 0), (max(1, fr), 1)]); batidas.append(fr)
            x += pas
        f += dur + 7; alt.append((f - 5, l + 1))
    K.luz('luz_papel', 'area', (-.30, -.42, .62), 5.5, (1, .92, .80), (0, .05, .37), .28, reflete=False); tb = K.cor('tipo_mq', (150, 150, 156), .3, 1); b = q.vazio('tipo_v', (0, -.040, .232)); q.PAI[0] = b; q.caixa('tipo', (0, 0, .040), (.0022, .0022, .080), tb, bisel=0); q.caixa('tipo_c', (0, .002, .080), (.006, .006, .008), tb, bisel=.001); q.PAI[0] = None
    for k, fr in enumerate(sorted(set(batidas))): gy = ((k * 37) % 21 - 10) * 2.2; K.anima(b, fr - 1, rot=(62, 0, gy)); K.anima(b, fr, rot=(-24, 0, gy * .1))
    for f in range(N): k = suave(f / (N - 1)); t_ = min((f - x for x in batidas if x <= f), default=9); s = .0010 * math.exp(-t_ / 1.2); c = Vector((.13 - .10 * k, -.30 + .03 * k, .47 - .02 * k + s)); a = Vector((-.012 + .008 * k, .052, .362 + s)); E.cam(f, c, a, 50, (a - c).length, 3.2)
# ---------------------------------------------------------------- cérebro (BodyParts3D, CC BY-SA 2.1 JP)
def cerebro(tam=.17, faces=None):
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=os.path.abspath(q.BIB + '/anatomia/anatomia.glb') if hasattr(q, 'BIB') else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../biblioteca3d/anatomia/anatomia.glb')); n = [o for o in D.objects if o not in a]; bpy.context.view_layer.update(); c = next(o for o in n if o.name.startswith('orgao__cerebro')); w = c.matrix_world.copy(); c.parent = None; c.data.transform(w); c.matrix_world = Matrix.Identity(4); [D.objects.remove(o, do_unlink=True) for o in n if o is not c]; P = np.array([v.co for v in c.data.vertices]); lo, hi = P.min(0), P.max(0); e = tam / (hi - lo).max(); P = (P - (lo + hi) / 2) * e; c.data.vertices.foreach_set('co', P.astype('f4').ravel()); c.data.update(); c.name = 'cerebro'; print('CEREBRO', len(P), ((hi - lo) * e).round(3).tolist()); return c
@E.cena('_cer', 3)
def _cer(cache):
    K.novo(.05); q.ATUAL[0] = 'x'; q.caixa('chao', (0, 0, -.2), (3, 3, .04), K.cor('ch', (60, 64, 70), .6), bisel=0); c = cerebro(); c.data.materials.clear(); c.data.materials.append(K.cor('carne', (214, 150, 140), .4)); K.luz('a', 'area', (-.5, -.6, .7), 14, (1, .95, .9), (0, 0, 0), .4); K.luz('b', 'area', (.6, .5, .5), 9, (.6, .8, 1), (0, 0, 0), .4)
    for f, p in enumerate(((0, -.5, .02), (-.5, 0, .02), (0, -.05, .5))): E.cam(f, p, (0, 0, 0), 50, .4, 8)
    E.corta(1, 2)
# ---------------------------------------------------------------- c8: o cérebro transparente e a área da emoção 60% mais forte
AMI = [(-.021, .010, -.014), (.021, .010, -.014)]                                                          # amígdalas: fundo do lobo temporal, dos dois lados (posição aproximada)
def cerebro_vidro(cor=(90, 176, 255), forca=.42, faces=.20):
    c = cerebro(); md = c.modifiers.new('d', 'DECIMATE'); md.ratio = faces; w = c.modifiers.new('w', 'WIREFRAME'); w.thickness = .00042; w.use_even_offset = False; dg = bpy.context.evaluated_depsgraph_get(); me = D.meshes.new_from_object(c.evaluated_get(dg)); o = D.objects.new('cer_fio', me); bpy.context.scene.collection.objects.link(o); me.materials.clear(); me.materials.append(K.tela('luz_cer', None, forca, cor)); D.objects.remove(c, do_unlink=True); print('FIOS', len(me.vertices)); return o
def bola(nome, r, m, loc, esc=(1, 1, 1), seg=24): o = q.torno(nome, [(0, r)] + [(r * math.sin(a), r * math.cos(a)) for a in [math.pi * k / 14 for k in range(1, 14)]] + [(0, -r)], m, seg, loc); o.scale = esc; return o
@E.cena('c8', 250)
def c8(cache):
    from cenas_dia3 import letra
    N = 250; T1, T2 = round(4.2 * 24), round(7.3 * 24); base(N, quente=0, frio=0, fundo=(16, 24, 40), tampo=lambda: K.cor('tampo_c8', (20, 24, 32), .18), expo=.2); piv = q.vazio('cer_v', (-.075, 0, .150)); o = cerebro_vidro(); o.parent = piv
    for i, a in enumerate(AMI):
        for nm, r, cor, fo, fr0 in (('a', .0062, (255, 120, 40), 2.0, 0), ('b', .0096, (255, 60, 16), 4.0, T2)):
            b = bola(f'ami_{nm}{i}', r, K.tela(f'luz_ami{nm}{i}', None, fo, cor), a, (1, 1.35, 1)); b.parent = piv
            K.some(b, [(0, 0), (T1, 1), (T2, 0)] if nm == 'a' else [(0, 0), (T2, 1)]); [K.anima(b, f, esc=e * V(1, 1.35, 1)) for f, e in ([(T1, .1), (T1 + 6, 1.15), (T1 + 10, 1), (T2, 1)] if nm == 'a' else [(T2, .6), (T2 + 7, 1.12), (T2 + 13, 1)] + [(T2 + 13 + 9 * k, 1.0 + .09 * (k % 2)) for k in range(1, 7)])]
    K.energia(K.luz('luz_ami', 'ponto', (-.075, -.02, .118), 0, (1, .42, .16), raio=.02), [(0, 0), (T1, 0), (T1 + 6, .55), (T2, .55), (T2 + 7, 1.5), (N, 1.4)]); [K.anima(piv, f, rot=(0, 0, 118 - 84 * f / N)) for f in (0, N)]; K.linear(piv)
    pl = K.cor('coluna_b', (34, 42, 58), .3)
    for i, (x, h, nome, co, m0) in enumerate(((.120, .100, 'DORMIU', (70, 160, 255), T1), (.205, .160, '35 H SEM DORMIR', (255, 74, 20), T2))):
        q.caixa(f'pe{i}', (x, 0, .003), (.066, .050, .006), pl, bisel=.001); b = q.caixa(f'tela_col{i}', (0, 0, .5), (.046, .030, 1), K.tela(f'luz_col{i}', None, .8, co), bisel=0); v = q.vazio(f'cv{i}', (x, 0, .006)); b.parent = v; K.some(b, [(0, 0), (m0, 1)]); [K.anima(v, f, esc=(1, 1, max(.0005, z))) for f, z in ((m0, .001), (m0 + 9, h * 1.07), (m0 + 14, h))]
        if 0: l, w = letrinha(f'tela_nm{i}', nome, D.materials.get('luz_nm') or K.tela('luz_nm', None, .9, (226, 232, 240)), .0125 if i == 0 else .0072); l.location = (x, -.034, .016)  # os nomes das colunas entram na edição
    l, w = letrinha('tela_p60', '+60%', K.tela('luz_p60', None, 2.0, (255, 214, 160)), .034, .004); l.location = (.205, -.004, .196); K.some(l, [(0, 0), (T2 + 8, 1)]); [K.anima(l, f, esc=e) for f, e in ((T2 + 8, .3), (T2 + 13, 1.12), (T2 + 17, 1))]
    curva_cam(N, [(0, (-.10, -.34, .20), (-.070, 0, .145)), (3.8, (-.05, -.42, .19), (-.030, 0, .135)), (5.2, (.05, -.60, .18), (.045, 0, .118)), (10.4, (.075, -.545, .165), (.055, 0, .118))], 42, 6)
# ---------------------------------------------------------------- f6: dois estudos lado a lado que não contam a mesma história
@E.cena('f6', 124)
def f6(cache):
    N = 124; base(N, quente=44, frio=12, expo=.1); folha('e1', K.foto('est1', 'est_1.jpg', .85), -.135, 0, 3); folha('e2', K.foto('est2', 'est_2.jpg', .85), .135, .004, -3)
    def seta(nome, cor_, loc, vira, f0):
        v = ob.raiz(nome); pts = [(-.018, 0), (.018, 0), (.018, .075), (.042, .075), (0, .128), (-.042, .075), (-.018, .075)]; me = D.meshes.new(nome); n = len(pts); e = .016; me.from_pydata([(x, y - .064, 0) for x, y in pts] + [(x, y - .064, e) for x, y in pts], [], [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); me.uv_layers.new(name='UV'); o = q.obj(nome + 'm', me, K.cor(nome, cor_, .28)); o.parent = v; o.matrix_parent_inverse.identity(); b = o.modifiers.new('b', 'BEVEL'); b.width = .0028; b.segments = 3; K.some(o, [(0, 0), (f0, 1)]); [K.anima(v, f, loc=(loc[0], loc[1], z), rot=(rx, 0, vira + g), esc=s) for f, z, rx, g, s in ((f0, .26, 40, 50, .8), (f0 + 9, .010, 0, 0, 1), (f0 + 12, .022, 0, 0, 1), (f0 + 15, .010, 0, 0, 1))]
        for k in range(1, 6): K.anima(v, f0 + 15 + 14 * k, loc=(loc[0], loc[1] + (.007 if k % 2 else 0) * (1 if vira == 0 else -1), .010))
    seta('set_a', (36, 150, 84), (-.135, -.035), 0, 24); seta('set_b', (196, 40, 32), (.135, -.031), 180, 42); curva_cam(N, [(0, (0, -.40, .56), (0, .0, 0), 36), (5.2, (.0, -.30, .50), (0, -.012, 0), 39)], 36, 4)
# ---------------------------------------------------------------- g1, g2: o mapa quase em branco e os oito peões
MAPL, MAPA = 1.60, .40
def relevo(x, y):
    h = 0
    for k in range(5): cx = -MAPL / 2 + (260 + k * 430) / 4096 * MAPL; cy = (.5 - (470 + 90 * math.sin(k * 2.1)) / 1024) * MAPA; d = np.hypot(x - cx, (y - cy) * 1.05); h = h + np.array([.050, .042, .062, .070, .054])[k] * np.exp(-(d / .042) ** 2) * (1 + .10 * np.sin(18 * np.arctan2(y - cy, x - cx) + d * 90))
    return h
def mapa(N, **k):
    s = base(N, tampo=lambda: K.tx('wood_floor_worn', 1.2, 'mesa_mapa', .4, .6), **k); nx, ny = 400, 100; x, y = np.meshgrid(np.linspace(-MAPL / 2, MAPL / 2, nx + 1), np.linspace(-MAPA / 2, MAPA / 2, ny + 1)); z = relevo(x, y) + .0035 + .010 * np.clip((np.abs(x) - .72) / .08, 0, 1) ** 2; Vt = np.dstack([x, y, z]).reshape(-1, 3); a = np.arange(nx * ny) + np.repeat(np.arange(ny), nx); F = np.stack([a, a + 1, a + nx + 2, a + nx + 1], 1); me = D.meshes.new('mapa'); me.from_pydata(Vt.tolist(), [], F.tolist()); uv = me.uv_layers.new(name='UV'); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); U = np.stack([x.ravel() / MAPL + .5, y.ravel() / MAPA + .5], 1); uv.data.foreach_set('uv', U[vi].astype('f4').ravel()); q.obj('mapa', me, K.foto('mapa_f', 'mapa_dias.jpg', .85), liso=True); return s
PERFIL = [(0, .052), (.0045, .0515), (.0080, .049), (.0095, .0445), (.0080, .040), (.0052, .0375), (.0085, .0355), (.0085, .0340), (.0050, .0325), (.0056, .022), (.0088, .012), (.0125, .0085), (.0135, .0050), (.0135, 0), (0, 0)]
PEOES = [(.300, .045), (.352, -.050), (.402, .070), (.442, -.010), (.500, .050), (.522, -.055), (.590, .015), (.640, -.045)]
def peao(i, m): return q.torno(f'peao{i}', PERFIL, m, 40, (*PEOES[i], .0035))
@E.cena('g1', 230)
def g1(cache):
    N = 230; mapa(N, quente=30, frio=16, expo=.12); D.objects['luz_quente'].location.x = -.2; K.luz('luz_rasa', 'area', (-1.1, .5, .32), 22, (1, .80, .56), (0, 0, 0), .3, reflete=False); mm = [K.cor(f'pe{k}', c, .30) for k, c in enumerate(((176, 42, 34), (36, 74, 128), (222, 176, 74), (46, 116, 84)))]
    for i in range(8): o = peao(i, mm[i % 4]); f0 = round(7.45 * 24) + i * 3; x, y = PEOES[i]; K.some(o, [(0, 0), (f0, 1)]); [K.anima(o, f, loc=(x, y, .0035 + z), rot=(rx, 0, 0)) for f, z, rx in ((f0, .16, 14), (f0 + 6, 0, 0), (f0 + 8, .010, -3), (f0 + 11, 0, 0))]
    curva_cam(N, [(0, (-.98, -.23, .15), (-.62, .0, .03), 30), (2.6, (-.52, -.25, .13), (-.22, .01, .035), 30), (4.9, (.0, -.27, .15), (.28, .0, .01), 31), (6.6, (.32, -.36, .22), (.46, .0, .005), 33), (9.6, (.42, -.33, .19), (.468, .0, .018), 35)], 30, 3.5)
@E.cena('g2', 130)
def g2(cache):
    N = 130; mapa(N, quente=0, frio=0, expo=.12); m = K.cor('peb', (120, 124, 132), .45); r = K.cor('per', (196, 44, 34), .28); [peao(i, r if i == 3 else m) for i in range(8)]; x, y = PEOES[3]; g = D.objects['luz_geral']; K.energia(g, [(0, 9), (24, 9), (44, 1.6), (N, 1.6)]); K.energia(K.luz('luz_foco', 'foco', (x - .10, y + .18, .62), 0, (1, .86, .62), (x, y, .02), cone=17, borda=.35, raio=.015), [(0, 0), (28, 0), (31, 16), (34, 5), (38, 22), (N, 22)]); K.energia(K.luz('luz_c', 'area', (1.2, .8, .5), 9, (.5, .7, 1), (x, y, 0), .5, reflete=False), [(0, 12), (24, 12), (44, 4), (N, 4)]); curva_cam(N, [(0, (x - .02, y - .33, .19), (x + .01, y, .018), 35), (5.4, (x - .055, y - .175, .072), (x, y, .029), 42)], 35, 3)
# ---------------------------------------------------------------- b5, c12: ponto de vista de quem dirige (sem pessoa em cena)
def carro(farol=(190, 190)):
    """interior simples e escuro: painel, volante, colunas, teto e capô. Olha para -Y; motorista em (0, 0, 0) do pivô, chão da rua em z = -1,16"""
    v = ob.raiz('carro'); q.PAI[0] = v; pr, pl = K.cor('car_plast', (30, 31, 35), .55), K.cor('car_liso', (18, 18, 21), .30); q.caixa('painel', (-.36, -.86, -.36), (1.56, .56, .26), pr, bisel=.07, seg=6); q.caixa('painel_t', (-.02, -.74, -.235), (.44, .34, .10), pr, bisel=.045, seg=6); q.caixa('mostr', (-.02, -.575, -.255), (.30, .006, .085), K.cor('car_vid', (6, 7, 9), .12), bisel=.002)
    for i, x in enumerate((.055, -.095)): K.quadro(f'mst{i}', .078, .078, K.tela(f'luz_mst{i}', TX + 'mostrador.jpg', .9), (x, -.5705, -.255), (0, 0, 180)); a = q.caixa(f'agu{i}', (0, 0, .014), (.0024, .0012, .028), K.tela(f'luz_agu{i}', None, 2.4, (255, 70, 40)), bisel=0); a.location = (x, -.568, -.260); a.rotation_euler.y = (-.9, .7)[i]
    vol = q.vazio('volante', (0, -.42, -.20), (math.radians(24), 0, 0)); vol.parent = v; q.PAI[0] = vol; n = 40; q.tubo('aro', [(.185 * math.cos(2 * math.pi * k / n), 0, .185 * math.sin(2 * math.pi * k / n)) for k in range(n)], .0155, pl, 4, True); q.caixa('cubo', (0, -.018, -.008), (.135, .035, .10), pl, bisel=.016, seg=5); [q.caixa('raio', c, s, pl, bisel=.008) for c, s in (((.115, -.012, 0), (.13, .016, .032)), ((-.115, -.012, 0), (.13, .016, .032)), ((0, -.012, -.11), (.040, .016, .15)))]; q.PAI[0] = v
    for x, d in ((.42, 1), (-1.14, -1)): o = q.caixa('coluna', (0, 0, 0), (.075, .05, .95), pr, bisel=.02, seg=4); o.location = (x, -.92, .16); o.rotation_euler = (math.radians(-33), math.radians(-7 * d), 0)
    q.caixa('teto_c', (-.36, -.10, .50), (1.6, 1.3, .06), pr, bisel=.03); q.caixa('capo', (-.36, -1.85, -.32), (1.44, 1.35, .10), K.cor('car_tinta', (26, 52, 92), .22, .3), bisel=.05, seg=5); q.caixa('retro', (-.36, -.55, .36), (.24, .02, .062), pl, bisel=.02, seg=4)
    p = K.quadro('pl_h', .20, .05, D.materials.get('placa_c') or K.foto('placa_c', 'placa_hryz.png', .5), (-.52, -.576, -.30), (0, 0, 180)); s = K.quadro('tela_seta', .020, .016, K.tela('luz_seta', None, 4, (70, 255, 110)), (-.020, -.568, -.225), (0, 0, 180)); q.PAI[0] = None
    L = [K.luz('luz_painel', 'area', (-.02, -.50, -.10), .16, (.5, .75, 1), (0, -.7, -.3), .2, reflete=False), K.luz('luz_int', 'area', (-.3, .3, .40), 3.2, (.55, .68, 1), (-.1, -.8, -.2), .5, reflete=False)] + [K.luz(f'luz_far{i}', 'foco', (x, -2.65, -.52), farol[i], (1, .92, .78), (x - .1, -13, -1.25), cone=58, borda=.7, raio=.06) for i, x in enumerate((.18, -.90))]
    for o in L: o.parent = v
    return v, vol, s
@E.cena('b5', 134)
def b5(cache):
    from cenas_rua import rua
    N = 134; s = rua(neblina=.030, placa=False); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = 1.15; q.ATUAL[0] = 'rua'; v, vol, st = carro((2600, 2600)); v.location = (-3.75, 3.2, 1.03); K.liga(st, [(0, 0)] + [(6 + 9 * k, 1 - k % 2) for k in range(14)]); pisca = [q.caixa('par_c', (-6.6, -9 - 9 * k, .42), (1.7, 4.1, .72), K.cor(f'cc{k}', c, .3, .2), bisel=.25, seg=5) for k, c in enumerate(((120, 30, 28), (60, 66, 74), (30, 60, 90)))]
    for k in range(3):
        q.caixa('cab_c', (-6.6, -8.8 - 9 * k, .95), (1.45, 2.1, .52), D.materials['car_vid'], bisel=.2, seg=5); [K.quadro(f'lan{k}{i}', .30, .12, K.tela(f'luz_lan{k}{i}', None, 1.6, (255, 40, 26)), (-6.6 + x, -6.94 - 9 * k, .52), (0, 0, 180)) for i, x in enumerate((-.62, .62))]
    P = V(-3.75, 3.2, 1.03); [K.anima(vol, f, rot=(24, 5 * math.sin(f / 19), 0)) for f in range(0, N, 6)]
    for f in range(N): t = f / 24; k = f / N; c = Vector(P + V(.012 * math.sin(t * 1.1), .10 - .10 * k, .06 + .010 * math.sin(t * 1.7))); a = Vector(P + V(-.12 + .10 * math.sin(t * .8), -6, -.62 + .10 * math.sin(t * .6 + 1))); E.cam(f, c, a, 24, 5.5, 4, 2.4 * math.sin(t * .9))
@E.cena('c12', 96)
def c12(cache):
    N = 96; s = K.novo(.30, neblina=.030, cor_neblina=(.012, .018, .028), ceu='qwantani_night_puresky', forca=.045, cor=(.5, .7, 1)); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = 1.35; q.ATUAL[0] = 'estrada'; gr = K.tx('sparse_grass', 2.2, 'mato', .95, 1.2); q.caixa('mato', (20, -60, -.04), (160, 170, .06), gr, bisel=0); asf = q.mat('asfalto_e', (58, 58, 62), .62, tex=TX + 'asfalto.jpg', escala=2.4, spec=.5); YC, R = -36.0, 46.0
    def eixo(u): return (V(0, -u, 0), V(1., 0, 0)) if u < -YC else (V(R - R * math.cos((u + YC) / R), YC - R * math.sin((u + YC) / R), 0), V(math.cos((u + YC) / R), math.sin((u + YC) / R), 0))
    def fita(nome, a, b, z, m, u0=-14, u1=112, passo=1.0, traco=None):
        Vt, F, U = [], [], []; u = u0
        while u < u1:
            w = min(u + passo, u1)
            if traco is None or (u % traco[0]) < traco[1]:
                k = len(Vt)
                for x in (u, w): c, l = eixo(x); [Vt.append(tuple(c + l * d + Z * z)) or U.append((d / 2.4, x / 2.4)) for d in (a, b)]
                F.append((k, k + 1, k + 3, k + 2))
            u += passo
        me = D.meshes.new(nome); me.from_pydata(Vt, [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; o = q.obj(nome, me, m); bpy.context.view_layer.update()
        if me.polygons[0].normal.z < 0: me.flip_normals()
    am, br = K.cor('fx_am', (226, 178, 52), .6), K.cor('fx_br', (222, 222, 216), .6); fita('pista', -2.6, 4.6, .002, asf); fita('fx_c', .93, 1.07, .012, am, traco=(6, 3.0)); [fita(f'fx_{x}', x, x + .13, .012, br) for x in (-2.35, 4.2)]
    r = random.Random(7); cas = K.cor('tronco', (96, 82, 66), .9); fol = K.cor('folha', (44, 66, 34), .9); tr = q.torno('tronco_m', [(.20, 0), (.15, 1.2), (.12, 4), (.08, 9)], cas, 12, (0, 0, -30)); ar = []
    import bmesh
    for k in range(3):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.6); rr = random.Random(k)
        for vv in bm.verts: vv.co *= rr.uniform(.72, 1.18); vv.co.z = vv.co.z * .72 + .30
        me = D.meshes.new(f'arb{k}'); bm.to_mesh(me); bm.free(); me.uv_layers.new(name='UV'); ar.append(q.obj(f'arb{k}', me, fol)); ar[-1].location = (0, 0, -30)
    def livre(x, y): return min(abs(np.hypot(*(eixo(u)[0][:2] - V(x, y)))) for u in range(-14, 112, 2)) > 7.2
    n = 0
    for i in range(420):
        x, y = r.uniform(-24, 34), r.uniform(-92, 6)
        if not livre(x, y) or (abs(x + .2) < 2.0 and y > -62): continue
        o = D.objects.new(f'v{n}', tr.data if i % 5 < 2 else r.choice(ar).data); bpy.context.scene.collection.objects.link(o); o.location = (x, y, 0); e = r.uniform(.6, 1.5); o.scale = (e, e, e * r.uniform(.8, 1.2)); o.rotation_euler.z = r.uniform(0, 6.3); n += 1
    o = D.objects.new('v_fim', tr.data); bpy.context.scene.collection.objects.link(o); o.location = (-.5, -66, 0); o.scale = (1.9, 1.9, 1.2); [K.luz(f'luz_lc{i}', 'area', (x, y, 11), 420, (.45, .62, 1), (x * .5, y - 12, 0), 5, reflete=False) for i, (x, y) in enumerate(((14, -6), (-12, -40)))]
    v, vol, st = carro((9000, 9000)); K.liga(st, [(0, 0)]); Y = lambda t: 2.0 - 11.5 * t - .75 * t * t; H = []
    for f in range(N):
        t = f / 24; y = Y(t); m = max(0, min(1, (YC - 3 - y) / 3)); z = 1.16 + m * (.035 * math.sin(t * 31) + .022 * math.sin(t * 47 + 1)); K.anima(v, f, loc=(-.35 - .012 * f * m, y, z), rot=(m * .5 * math.sin(t * 27), m * 1.3 * math.sin(t * 22), 0)); H.append((y, z, m)); K.anima(vol, f, rot=(24, 1.5 * math.sin(t * 2.0) + m * 8 * math.sin(t * 13), 0))
    K.linear(v); K.linear(vol)
    for f, (y, z, m) in enumerate(H): t = f / 24; b = float(curva(t, [(0, 0), (.9, .15), (1.5, -.55), (2.3, -.6), (2.75, .1), (4, .0)])); x = -.35 - .012 * f * m; E.cam(f, (x + .01 * math.sin(t * 2), y + .10, z + .06 - .05 * abs(b)), (x - .10, y - 10, z - .9 + b * 1.6), 24, 9, 5, 1.2 * math.sin(t * 1.3) + m * 2 * math.sin(t * 19))
# ---------------------------------------------------------------- g5: o cérebro é um prédio à noite
@E.cena('g5', 78)
def g5(cache):
    N = 78; base(N, quente=0, frio=0, fundo=(12, 18, 32), tampo=lambda: K.cor('tampo_g5', (16, 20, 28), .16), expo=.2); D.objects['luz_geral'].data.energy = 1.5; c = cerebro(.19); c.data.materials.clear(); c.data.materials.append(K.cor('cer_pred', (52, 64, 88), .45)); c.data.transform(Matrix.Translation((0, 0, .118)) @ Matrix.Rotation(math.radians(62), 4, 'Z')); K.luz('luz_b1', 'area', (.5, .4, .5), 18, (.45, .65, 1), (0, 0, .1), .3, reflete=False); K.luz('luz_b2', 'area', (-.6, -.3, .4), 8, (.6, .7, 1), (0, 0, .1), .4, reflete=False); C0, AL = Vector((0, -.62, .16)), Vector((0, 0, .118)); sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); r = random.Random(4); mt = [K.tela(f'luz_jan{i}', None, f_, c_) for i, (f_, c_) in enumerate(((2.0, (255, 200, 110)), (1.5, (255, 176, 80)), (1.5, (186, 216, 255))))]; n = 0
    for i in range(-17, 18):
        for j in range(-13, 13):
            p = AL + Vector((i * .0068, -.2, j * .0088)); ok, h, nn, _, o, _ = sc.ray_cast(dg, p, Vector((0, 1, 0)))
            if not ok or o.name != 'cerebro' or abs(nn.y) < .30 or r.random() < .16: continue
            w = K.quadro(f'tela_jan{n}', .0036, .0052, mt[r.choice((0, 0, 1, 1, 2))]); w.location = h + Vector((0, -.0016, 0)); f0 = r.randint(0, 70); on = r.random() < .72; ch = [(0, int(on))]
            for _ in range(r.randint(1, 3)): on = not on; ch.append((f0, int(on))); f0 += r.randint(9, 26)
            K.some(w, ch); n += 1
    print('JANELAS', n); curva_cam(N, [(0, (.02, -.58, .17), (0, 0, .116)), (3.2, (-.015, -.31, .135), (-.012, 0, .122))], 42, 4)
# ---------------------------------------------------------------- g6, g7: o rato de laboratório
def caixa_lab(N):
    s = base(N, quente=0, frio=0, fundo=(56, 74, 92), tampo=lambda: K.cor('tampo_lab', (150, 166, 176), .30), expo=.1); r = random.Random(2); m = [K.cor(f'ser{k}', c, .95) for k, c in enumerate(((214, 186, 138), (190, 156, 106)))]; b = [q.caixa(f'ser_m{k}', (0, 0, -5), (.010, .0036, .0012), m[k], bisel=0) for k in (0, 1)]; q.caixa('band', (0, 0, .002), (.62, .36, .004), K.cor('band_m', (206, 178, 132), .95), bisel=0); vb = K.cor('band_b', (222, 230, 236), .22); q.caixa('bf', (0, .19, .022), (.66, .012, .044), vb, bisel=.003); [q.caixa('bl', (sx * .325, 0, .022), (.012, .38, .044), vb, bisel=.003) for sx in (-1, 1)]
    for i in range(900): o = D.objects.new(f's{i}', b[i % 2].data); bpy.context.scene.collection.objects.link(o); o.location = (r.uniform(-.31, .31), r.uniform(-.17, .18), .0046 + r.uniform(0, .0035)); o.rotation_euler = (r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 6.3)); o.scale = (r.uniform(.5, 1.3),) * 3
    q.caixa('par_lab', (0, .62, .3), (2.6, .02, 1.0), K.cor('par_lab_m', (56, 94, 128), .9), bisel=0); K.luz('luz_par', 'area', (-.1, .30, .62), 3.2, (.75, .88, 1), (-.1, .62, .10), .5, reflete=False); K.luz('luz_l1', 'area', (-.45, -.55, .62), 7.5, (1, .94, .86), (0, 0, .03), .30, reflete=False); K.luz('luz_l2', 'area', (.6, .45, .45), 5, (.62, .82, 1), (0, 0, .03), .35, reflete=False); return s
def rato(loc, giro, tam=1.55):
    v = K.modelo('street_rat', (0, 0, 0), 0); bpy.context.view_layer.update(); o = next(x for x in v.children_recursive if x.type == 'MESH'); W = np.array(o.matrix_world); P = np.array([p.co for p in o.data.vertices]); P = P @ W[:3, :3].T + W[:3, 3]; P *= tam; o.parent = None; o.matrix_world = Matrix.Identity(4); o['viva'] = 1; P[:, 0] -= P[:, 0].mean(); y0 = P[:, 1].min(); P[:, 1] -= y0; P[:, 2] -= P[:, 2].min(); g = math.radians(giro); R = np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]])   # focinho em y = 0, corpo para +y
    for m in o.data.materials: m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .25
    L = P[(P[:, 2] < .006) & (P[:, 1] < .10)]; print('RATO', P.min(0).round(3), P.max(0).round(3), 'patas y', np.unique(L[:, 1].round(2)))
    def poe(P2): o.data.vertices.foreach_set('co', (P2 @ R.T + np.asarray(loc)).astype('f4').ravel()); o.data.update()
    return o, P, poe
def gx(P, a, c):                                                                                         # gira pontos em volta do eixo X que passa por c
    ca, sa = np.cos(a), np.sin(a); d = P - c; return np.stack([P[:, 0], c[1] + d[:, 1] * ca - d[:, 2] * sa, c[2] + d[:, 1] * sa + d[:, 2] * ca], 1)
def gz(P, a, c): ca, sa = np.cos(a), np.sin(a); d = P - c; return np.stack([c[0] + d[:, 0] * ca - d[:, 1] * sa, c[1] + d[:, 0] * sa + d[:, 1] * ca, P[:, 2]], 1)
def farejar(P, t, sobe=0.0, vira=0.0, k=1.0):
    """respira, fareja (cabeça) e balança a ponta do rabo"""
    yc = .040; w = np.clip((yc + .020 - P[:, 1]) / .034, 0, 1); w = w * w * (3 - 2 * w); c = np.array([0, yc + .008, .030]); a = P.copy(); b = np.exp(-((P[:, 1] - .085) / .030) ** 2) * np.clip((P[:, 2] - .008) / .02, 0, 1); a[:, 0] *= 1 + .040 * math.sin(t * 9) * b; a = gx(a, w * (math.radians(-sobe) + k * .035 * math.sin(t * 34) * (.5 + .5 * math.sin(t * 2.3))), c); a = gz(a, w * math.radians(vira), c); r = np.clip((P[:, 1] - .135) / .09, 0, 1) ** 1.5; a[:, 0] += .012 * r * math.sin(t * 1.9 + 1); return a
@E.cena('g6', 185)
def g6(cache):
    N = 185; caixa_lab(N); o, P, poe = rato((-.075, -.02, .0062), 68); passo = lambda t: float(curva(t, [(0, 0), (3.0, 0), (3.7, .030), (4.1, .030), (4.6, .046), (9, .046)])); d = V(math.sin(math.radians(68)), -math.cos(math.radians(68)), 0)
    def quadro(f): t = f / 24; a = farejar(P, t, float(curva(t, [(0, 4), (1.2, 16), (2.6, 2), (3.8, 18), (5.2, 10), (8, 14)])), float(curva(t, [(0, 0), (1.4, 14), (2.7, -16), (4.0, 4), (5.0, -8), (8, 6)]))); mv = abs(passo(t + .04) - passo(t - .04)) > .0005; a[:, 2] += (.0022 * abs(math.sin(t * 16)) * np.clip(1 - P[:, 1] / .15, 0, 1) if mv else 0); poe(a); o.data.vertices.foreach_get('co', B_ := np.empty(len(P) * 3, 'f4')); o.data.vertices.foreach_set('co', (B_.reshape(-1, 3) + d * passo(t)).astype('f4').ravel()); o.data.update()
    K.por_quadro(quadro); quadro(0); r = random.Random(9); lit = [K.tela(f'luz_ne{k}', None, 2.6, c) for k, c in enumerate(((120, 210, 255), (150, 255, 214), (255, 214, 130)))]; apg = K.cor('ne_apg', (46, 60, 78), .5); b1 = [bola(f'ne_m{k}', .0020, lit[k], (0, 0, -5), seg=14) for k in range(3)]; b0 = bola('ne_a', .0016, apg, (0, 0, -5), seg=12); fio = K.tela('luz_fio', None, .35, (150, 200, 240)); G = [(-.095, .112), (-.045, .136), (.012, .126), (.068, .138), (.044, .096), (-.040, .097)]; T_ = [(3, 5.3, 6.2), (0, 5.55, 6.5), (4, 5.9, 6.8), (1, 6.2, 7.0), (5, 6.75, 7.7), (2, 7.0, 7.9)]; pts = []
    for k, (gx_, gz_) in enumerate(G):
        ta, tb = next((a, b) for g_, a, b in T_ if g_ == k)
        for i in range(17):
            a, rr = r.uniform(0, 6.3), .024 * math.sqrt(r.random()); p = (gx_ + rr * 1.15 * math.cos(a), .075 + r.uniform(-.012, .012), gz_ + rr * math.sin(a)); pts.append(p); f1, f2 = round((ta + r.uniform(0, .10)) * 24), round((tb + r.uniform(0, .12)) * 24); z = D.objects.new(f'ne{k}_{i}', b1[k % 3].data); w = D.objects.new(f'na{k}_{i}', b0.data); [bpy.context.scene.collection.objects.link(x) for x in (z, w)]; z.location = w.location = p; nasce = round(r.uniform(3.8, 4.7) * 24); K.some(z, [(0, 0), (nasce, 1), (f1, 0), (f2, 1)]); K.some(w, [(0, 0), (nasce, 1)])
    for i, p in enumerate(pts):
        for j in sorted(range(len(pts)), key=lambda j: (V(*pts[j]) - V(*p)) @ (V(*pts[j]) - V(*p)))[1:3]:
            if j > i or True: a, b = Vector(p), Vector(pts[j]); x = b - a; e = q.caixa(f'lig{i}_{j}', (a + b) / 2, (.0005, .0005, x.length), fio, bisel=0); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = x.to_track_quat('Z', 'Y'); K.some(e, [(0, 0), (112, 1)])
    curva_cam(N, [(0, (-.02, -.235, .060), (-.035, 0, .034), 44), (2.4, (.02, -.26, .070), (-.015, 0, .040), 40), (4.6, (.01, -.36, .085), (-.015, .02, .070), 39), (7.7, (-.015, -.34, .088), (-.018, .02, .073), 39)], 40, 4)
@E.cena('g7', 206)
def g7(cache):
    N = 206; caixa_lab(N); ac = K.cor('prat', (92, 142, 196), .25); q.caixa('prateleira', (.093, -.018, .0235), (.062, .070, .005), ac, bisel=.0015); q.caixa('pe_p', (.118, -.018, .013), (.006, .060, .018), ac, bisel=.001); x0, zt = .0735, .026; rb = .0062; pel = bola('bolinha', rb, K.cor('racao', (150, 92, 44), .8), (0, 0, 0), seg=30); tal = [bola(f'racao{i}', rb * .95, D.materials['racao'], (.100 + .013 * (i % 2), -.036 + .017 * i, zt + rb), seg=24) for i in range(3)]; TQ = 4.55; o, P, poe = rato((.070, -.018, .0062), 90, 1.5); pd = P[(P[:, 2] < .008) & (P[:, 1] < .075) & (P[:, 0] < 0)]; c0 = pd.mean(0) if len(pd) else np.array([-.012, .05, .003]); print('PATA', c0.round(4), len(pd)); wp = np.clip((.027 - P[:, 2]) / .021, 0, 1); wp = wp * wp * (3 - 2 * wp) * np.exp(-((P[:, 0] - c0[0]) / .0092) ** 2 * (P[:, 0] > c0[0])) * np.clip((.058 - P[:, 1]) / .012, 0, 1); alc = np.array([.001, -.0175, .0235])
    def quadro(f):
        t = f / 24; s = float(curva(t, [(0, 2), (.9, 10), (1.5, 20), (2.7, 12), (3.4, 24), (5.2, 20), (5.9, -8), (8, -12)])); a = farejar(P, t, s, float(curva(t, [(0, 8), (1.4, -8), (2.8, 6), (3.6, 0), (5.3, 0), (6.1, -16), (8.5, -10)])), .8); av = float(curva(t, [(0, -.022), (1.8, -.022), (3.1, 0), (4.3, .003), (5.6, -.010), (8, -.012)])); k = float(curva(t, [(0, 0), (3.35, 0), (3.75, .85), (4.0, .70), (4.25, 1.0), (4.45, .92), (4.62, 1.06), (4.9, .85), (5.7, 0)])); lado = .010 * math.sin((t - 3.7) * 9) * (3.7 < t < 4.6); a = a + wp[:, None] * (alc + np.array([lado * .5, 0, .008 * math.sin(math.pi * min(1, max(0, (t - 3.35) / .5)))])) * k; lv = np.clip((.085 - P[:, 1]) / .06, 0, 1); a[:, 2] += .006 * lv * float(curva(t, [(2.6, 0), (3.3, 1), (4.8, 1), (5.6, 0)])) * (1 - wp); a[:, 1] -= av; poe(a)
    K.por_quadro(quadro); quadro(0)
    def bol(t):
        if t < TQ: return V(x0, -.022, zt + rb), 0
        u = t - TQ; x = x0 - .055 * u; bx = .062 - rb * .3
        if x > bx: return V(x, -.022 - .012 * u, zt + rb), -u * .055 / rb
        ue = (x0 - bx) / .055; w = u - ue; z = zt + rb; h = z - (.0062 + rb); g = .9; T0 = math.sqrt(2 * h / g); y = -.022 - .012 * u - .050 * w; e = [1, .5, .27, .12]; tt = w
        if tt < T0: z = z - .5 * g * tt * tt
        else:
            tt -= T0; z = .0062 + rb
            for c in e[1:]:
                v_ = math.sqrt(2 * g * h) * c; d = 2 * v_ / g
                if tt < d: z = .0062 + rb + v_ * tt - .5 * g * tt * tt; break
                tt -= d
        w2 = min(w, 1.3); y = -.022 - .012 * ue - .062 * (w2 - .24 * w2 * w2); return V(bx - .010 * w2, y, z), -u * 7 if w < 1.3 else -(ue + 1.3) * 7
    for f in range(N): p, r_ = bol(f / 24); K.anima(pel, f, loc=tuple(p), rot=(math.degrees(-r_) * .5, math.degrees(r_), 0))
    K.linear(pel); curva_cam(N, [(0, (-.03, -.27, .070), (.015, -.01, .032), 42), (3.0, (.030, -.225, .064), (.046, -.015, .032), 45), (4.6, (.040, -.200, .060), (.052, -.018, .031), 47), (5.4, (.040, -.215, .056), (.050, -.035, .022), 45), (8.6, (.034, -.21, .050), (.042, -.045, .020), 46)], 44, 4)
# ---------------------------------------------------------------- i1: parede de telas com títulos inventados e o "?" que cai em cima
@E.cena('i1', 196)
def i1(cache):
    N = 196; TB = round(5.85 * 24); s = K.novo(.09); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .1; q.ATUAL[0] = 'telas'; q.caixa('chao', (0, -2, -.05), (9, 8, .1), K.cor('ch_i1', (24, 28, 36), .16), bisel=0); q.caixa('par', (0, .14, 1.8), (9, .1, 4.4), K.cor('pa_i1', (36, 46, 62), .8), bisel=0); L, A = 1.24, .6975; cx = K.cor('moldura', (12, 13, 16), .3); r = random.Random(3); ordem = [4, 0, 8, 2, 6, 1, 7, 3, 5]
    for k in range(9):
        i, j = k % 3, k // 3; x, z = (i - 1) * 1.34, 2.62 - j * .80; q.caixa('mold', (x, .045, z), (L + .05, .07, A + .05), cx, bisel=.008); t = K.quadro(f'tela_t{k}', L, A, K.tela(f'tela_mt{k}', f'tit_{k}.jpg', .95), (x, .006, z)); f0 = 6 + ordem.index(k) * 11; K.liga(t, [(0, 0), (f0, .7), (f0 + 2, .15), (f0 + 4, 1), (TB, 1), (TB + 1, .25), (TB + 4, .55), (TB + 7, .16)] + [(TB + 20 + r.randint(0, 24), .10)])
    o, w = letrinha('tela_int', '?', K.tela('luz_int_i1', None, .85, (255, 34, 16)), 2.5, .16); [K.anima(o, f, loc=(0, y, 1.80), rot=(0, 0, rz), esc=e) for f, y, rz, e in ((TB - 9, -5.4, -24, 1.25), (TB, -.13, 0, 1), (TB + 3, -.22, 1.5, 1), (TB + 6, -.13, 0, 1), (N, -.13, 0, 1))]; K.some(o, [(0, 0), (TB - 9, 1)]); K.energia(K.luz('luz_int', 'area', (0, -1.3, 1.8), 0, (1, .32, .22), (0, 0, 1.8), 1.4, reflete=False), [(0, 0), (TB - 1, 0), (TB, 60), (TB + 10, 26), (N, 24)]); K.luz('luz_amb', 'area', (-2.5, -3, 3.4), 40, (.6, .78, 1), (0, 0, 1.4), 1.6, reflete=False); tr = lambda f: .030 * math.exp(-(f - TB) / 5) * math.sin((f - TB) * 2.2) if f >= TB else 0
    for f in range(N): k = suave(min(1, f / 130)); c = Vector((-1.1 + 1.1 * k, -1.75 - 2.1 * k, 2.15 - .45 * k + tr(f))); a = Vector((-.55 + .55 * k, 0, 2.10 - .30 * k)); E.cam(f, c, a, 32, (a - c).length, 5)
# ---------------------------------------------------------------- i2: o pesquisador escreve a frase; a luz de alerta pisca
@E.cena('i2', 193)
def i2(cache):
    N = 193; s = K.novo(.08); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .55; q.ATUAL[0] = 'sala_i2'; K.sala(-2.2, 2.2, -2.6, 1.25, 2.7, K.cor('pa_i2', (92, 124, 146), .85), K.tx('wood_floor_worn', 2, 'ch_i2', .4), K.cor('te_i2', (200, 206, 208), .9), abertas=('y0',)); TP = .74; q.caixa('tampo', (0, .40, TP - .02), (1.6, .74, .04), K.tx('wood_floor', 1.1, 'mesa_i2', .35, .5), bisel=.006); [q.caixa('pe', (x, y, TP / 2 - .02), (.05, .05, TP - .04), K.cor('pe_i2', (60, 44, 32), .5), bisel=.004) for x in (-.74, .74) for y in (.08, .72)]; K.modelo('painted_wooden_chair_01', (0, -.20, 0), 180); K.modelo('binder_notebook', (-.55, .44, TP), 20) if os.path.isdir(K.PH + 'modelo/binder_notebook') else None; ab = K.modelo('desk_lamp_arm_01', (.60, .62, TP), -40)
    K.luz('luz_ab', 'foco', (.42, .52, TP + .46), 46, (1, .80, .54), (.03, .26, TP), cone=95, borda=.7, raio=.05); K.luz('luz_teto', 'area', (-1.2, -1.2, 2.5), 34, (.66, .82, 1), (0, .3, .9), 1.0, reflete=False); K.luz('luz_reb', 'area', (1.7, -1.8, 1.7), 13, (1, .90, .80), (0, 0, 1), .8, reflete=False)
    PX, PY, LA, AA = .045, .285, .21, .273; folha('frase', K.foto('frase_m', 'frase.jpg', .85), PX, PY, 0, LA, AA, z=TP + .0006, dobra=.001); cp = K.cor('tapa_m', (246, 240, 222), .85); linhas = [(176, 90, 760), (260, 90, 700), (344, 90, 660), (428, 90, 380)]; pt = lambda x, y: V(PX + (x / 1000 - .5) * LA, PY + (.5 - y / 1300) * AA, TP + .0016)
    for i, (y, xa, xb) in enumerate(linhas):                                                                 # a frase aparece conforme a caneta anda: um pedaço de papel liso encolhe para a direita
        w0 = (xb - xa + 40) / 1000 * LA; v = q.vazio(f'tv{i}', tuple(pt(xb + 40, y - 24))); q.PAI[0] = v; q.caixa(f'tapa{i}', (-w0 / 2, 0, 0), (w0, 76 / 1300 * AA, .0003), cp, bisel=0); q.PAI[0] = None; f0, f1 = 16 + i * 27, 16 + i * 27 + (24 if i < 3 else 14); [K.anima(v, f, esc=(e, 1, 1)) for f, e in ((0, 1), (f0, 1), (f1, .002))]; K.linear(v)
    def pena(t):
        f = t * 24
        for i, (y, xa, xb) in enumerate(linhas):
            f0, f1 = 16 + i * 27, 16 + i * 27 + (24 if i < 3 else 14)
            if f <= f1: k = max(0, (f - f0) / (f1 - f0)); up = .012 * math.sin(math.pi * min(1, max(0, (f0 - f) / 3))) if f < f0 and i else 0; return pt(xa + (xb - xa) * k + 6 * math.sin(f * 2.3), y - 14 + 13 * math.sin(f * 3.1)) + Z * up
        k = suave(min(1, (f - f1) / 26)); return pt(xb, y) * (1 - k) + V(.17, .17, TP + .02) * k
    G = K.Gente('cientista', (0, -.16, 0), 180, 1.76); cn = ob.raiz('caneta'); q.PAI[0] = cn; q.torno('can', [(0, 0), (.0012, .004), (.0042, .016), (.0045, .13), (.0030, .138), (0, .138)], K.cor('can_m', (22, 44, 96), .25), 20); q.PAI[0] = None
    def pose(t):
        o = float(curva(t, [(0, 18), (4.8, 18), (5.6, 2), (8, 0)])); G.sentado(t, V(0, -.17, .555), 180, pes=[(-.14, .26), (.16, .24)], frente=float(curva(t, [(0, 19), (4.8, 18), (5.8, 9), (8, 8)])), cabeca=(o, float(curva(t, [(0, -4), (5.0, -4), (5.7, 24), (8, 26)])), 3)); p = pena(t); d = pega_caneta(G, p); G.braco('l', V(-.20, .20, TP + .035), un(V(-.8, -.4, -.4)), un(V(.75, .6, -.05)), -Z, pose='mesa', ombro=2); PN.append((p, d))
    from poses import PINCA as PINCA_
    PN = []; G.gravar(0, N - 1, pose); PN = PN[-N:]; [ob_prende(cn, p, d, f) for f, (p, d) in enumerate(PN)]
    for x in (0,): q.caixa('al_base', (-.95, 1.22, 1.98), (.17, .05, .17), K.cor('al_m', (40, 42, 46), .4), bisel=.01); al = q.torno('tela_alerta', [(0, .10), (.030, .095), (.055, .07), (.062, .03), (.062, 0), (0, 0)], K.tela('luz_alerta', None, 5, (255, 40, 24)), 36, (-.95, 1.19, 1.98), (math.pi / 2, 0, 0))
    F0 = 136; ch = [(0, .02)] + [(F0 + 9 * k, 1 if k % 2 == 0 else .05) for k in range(7)]; K.liga(al, ch); K.energia(K.luz('luz_al', 'ponto', (-.95, 1.02, 1.98), 0, (1, .14, .08), raio=.06), [(0, 0), (F0 - 1, 0)] + [y for k in range(7) for y in ((F0 + 9 * k, 34 if k % 2 == 0 else 0), (F0 + 9 * k + 7, 26 if k % 2 == 0 else 0))]); K.quadro('pl_i2', .60, .15, K.foto('pl_i2m', 'placa_hryz.png', .5), (.10, 1.243, 1.86))
    curva_cam(N, [(0, (.20, .06, 1.30), (.075, .285, .74), 36), (4.9, (.175, .09, 1.24), (.065, .295, .74), 38), (5.0, (.60, -1.50, 1.52), (-.24, .60, 1.26), 30), (6.0, (.62, -1.55, 1.52), (-.24, .60, 1.26), 30), (8.1, (.66, -1.72, 1.53), (-.24, .60, 1.27), 30)], 34, 4, 120); E.corta(120)
    if os.environ.get('PERTO'): [E.cam(f, Vector(PN[f][0]) + Vector((-.22, .10, .16)), Vector(PN[f][0]) + Vector((.02, -.02, .04)), 40, .3, 16) for f in range(N)]
def pega_caneta(G, p, voltas=4):
    """mão direita escrevendo de verdade: a caneta passa entre as pontas do polegar e do indicador e descansa na dobra entre os dois; a mão é que se ajeita para a ponta cair em p. Devolve a direção da caneta."""
    from poses import PINCA; M0 = G.M.copy(); m = np.asarray(p, float) + V(.045, -.060, .058); bs = G.arm.data.bones
    pta = lambda n: G.P(n) + un(G.M[G.ix[n]][:3, 1]) * bs[n].length * G.esc
    for k in range(voltas):
        G.M = M0.copy(); G.braco('r', m, un(V(.8, -.5, -.5)), un(V(-.42, .80, -.34)), un(V(-.80, -.30, -.52)), pose=PINCA, ombro=3); tp, ti = pta('thumb_03_r'), pta('index_03_r'); g = (tp + ti) / 2; junta, pol = G.P('index_01_r'), G.P('thumb_02_r'); n = np.cross(junta - G.P('hand_r'), G.P('pinky_01_r') - G.P('hand_r')); fora = un(junta - G.P('pinky_01_r')); w = junta * .62 + pol * .38 + fora * .016; d = un(w - g); m = m + (np.asarray(p, float) - (g - d * .030))
    if not getattr(G, 'dito', 0): G.dito = 1; print('PEGADA', 'abertura', np.round(np.linalg.norm(tp - ti), 4), 'ponta-dobra', np.round(np.linalg.norm(w - g), 4), 'direção', np.round(d, 2), 'punho', np.round(G.P('hand_r') - p, 3), 'pinky', np.round(pta('pinky_03_r') - p, 3))
    return d
def ob_prende(o, p, d, f): o.rotation_mode = 'QUATERNION'; o.location = p; o.rotation_quaternion = Vector(d).to_track_quat('Z', 'Y'); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
# ---------------------------------------------------------------- i3: dia 32, gaiola vazia, e a porta escura do ser humano
@E.cena('i3', 186)
def i3(cache):
    N = 186; s = K.novo(.09); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .95; q.ATUAL[0] = 'sala_i3'; pa = K.tx('painted_plaster_wall', 2.0, 'pa_i3', .85, .5, cor=(150, 170, 180)); X0, X1, DX = -2.6, 5.2, 3.0; q.caixa('chao', (1.3, -1.6, -.05), (8.6, 3.6, .1), K.tx('wood_floor_worn', 2, 'ch_i3', .4), bisel=0); q.caixa('par1', ((X0 + DX - .46) / 2, .08, 1.4), (DX - .46 - X0, .16, 2.8), pa, bisel=0); q.caixa('par2', ((DX + .46 + X1) / 2, .08, 1.4), (X1 - DX - .46, .16, 2.8), pa, bisel=0); q.caixa('par3', (DX, .08, 2.45), (.92, .16, .70), pa, bisel=0); K.quadro('calend', 1.02, .935, K.foto('cal_m', 'calend32.jpg', .85), (-.95, -.006, 1.52)); [q.torno('prego', [(0, .006), (.008, .004), (.009, 0)], K.cor('prego_m', (190, 160, 90), .3, 1), 16, (-.95 + x, -.010, 1.955), (math.pi / 2, 0, 0)) for x in (-.46, .46)]
    TP = .78; q.caixa('tampo', (1.02, -.36, TP - .02), (1.30, .56, .04), K.tx('wood_floor', 1.1, 'mesa_i3', .4, .5), bisel=.006); [q.caixa('pe', (1.02 + x, -.36 + y, TP / 2 - .02), (.05, .05, TP - .04), K.cor('pe_i3', (66, 48, 34), .5), bisel=.004) for x in (-.6, .6) for y in (-.23, .23)]; me = K.cor('arame', (176, 184, 190), .28, 1); gx0, gy0, L, P_, H_ = 1.02, -.36, .50, .30, .27; q.caixa('g_base', (gx0, gy0, TP + .012), (L + .03, P_ + .03, .024), K.cor('g_plast', (44, 92, 132), .35), bisel=.006); q.caixa('g_ser', (gx0, gy0, TP + .027), (L - .01, P_ - .01, .008), K.cor('g_serr', (206, 178, 128), .95), bisel=.002)
    b = q.torno('vareta', [(.0016, 0), (.0016, 1)], me, 8, (0, 0, -5)); n = 0
    def vara(a, c): nonlocal_ = Vector(c) - Vector(a); o = D.objects.new(f'va{random.random()}', b.data); bpy.context.scene.collection.objects.link(o); o.location = a; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = nonlocal_.to_track_quat('Z', 'Y'); o.scale = (1, 1, nonlocal_.length)
    z0, z1 = TP + .024, TP + .024 + H_; nx, ny = 26, 16; abre = lambda x: .06 < x - gx0 < .20
    for i in range(nx + 1):
        x = gx0 - L / 2 + L * i / nx; vara((x, gy0 + P_ / 2, z0), (x, gy0 + P_ / 2, z1)); vara((x, gy0 - P_ / 2, z1), (x, gy0 + P_ / 2, z1)); vara((x, gy0 - P_ / 2, z0 + (.17 if abre(x) else 0)), (x, gy0 - P_ / 2, z1)); abre(x) and vara((x, gy0 - P_ / 2, z0), (x, gy0 - P_ / 2, z0 + .02))
    for j in range(ny + 1): y = gy0 - P_ / 2 + P_ * j / ny; [vara((gx0 + sx * L / 2, y, z0), (gx0 + sx * L / 2, y, z1)) for sx in (-1, 1)]
    for z in (z0 + .02, z0 + .17, z1): vara((gx0 - L / 2, gy0 + P_ / 2, z), (gx0 + L / 2, gy0 + P_ / 2, z)); [vara((gx0 + sx * L / 2, gy0 - P_ / 2, z), (gx0 + sx * L / 2, gy0 + P_ / 2, z)) for sx in (-1, 1)]; vara((gx0 - L / 2, gy0 - P_ / 2, z), (gx0 + L / 2, gy0 - P_ / 2, z)) if z != z0 + .02 or 1 else 0
    pv = q.vazio('g_porta', (gx0 + .20, gy0 - P_ / 2, z0 + .02), (0, 0, math.radians(62))); q.PAI[0] = pv; [q.caixa('gp', (-.0175 * i, 0, .075), (.003, .003, .15), me, bisel=0) for i in range(9)]; [q.caixa('gp', (-.07, 0, z), (.143, .003, .003), me, bisel=0) for z in (0, .15)]; q.PAI[0] = None; q.torno('bebed', [(0, 0), (.030, .002), (.030, .10), (.012, .115), (.012, .125), (0, .125)], ob.vidro('vd_beb') if callable(getattr(ob, 'vidro', None)) and 0 else K.cor('beb_m', (120, 180, 220), .1), 32, (gx0 - .16, gy0 - P_ / 2 - .035, TP + .14)); q.torno('pote', [(0, .004), (.030, .004), (.036, .022), (.039, .022), (.034, 0), (0, 0)], K.cor('pote_m', (226, 226, 220), .3), 40, (gx0 - .10, gy0 + .04, TP + .031))
    q.caixa('esc_f', (DX, 2.6, 1.3), (4, .1, 3), K.cor('esc_m', (8, 9, 12), 1), bisel=0); [q.caixa('esc_l', (DX + x, 1.4, 1.3), (.1, 2.5, 3), D.materials['esc_m'], bisel=0) for x in (-.9, .9)]; q.caixa('esc_t', (DX, 1.4, 2.6), (2, 2.6, .1), D.materials['esc_m'], bisel=0); q.caixa('esc_c', (DX, 1.4, -.02), (2, 2.6, .04), D.materials['esc_m'], bisel=0); br = K.cor('bat_i3', (214, 220, 226), .5); [q.caixa('bat', (DX + x, -.012, 1.06), (.09, .03, 2.12), br) for x in (-.50, .50)]; q.caixa('bat', (DX, -.012, 2.14), (1.09, .03, .09), br); po = K.cor('porta_i3', (74, 52, 40), .45); pp = q.vazio('p_i3', (DX - .45, .02, 0)); q.PAI[0] = pp; q.caixa('p_f', (.44, 0, 1.04), (.86, .045, 2.06), po, bisel=.004); q.torno('mac3', [(0, .06), (.02, .056), (.026, .042), (.010, .018), (.010, 0), (0, 0)], K.cor('lat3', (206, 170, 100), .25, 1), 32, (.80, -.024, 1.0), (math.pi / 2, 0, 0)); q.PAI[0] = None; [K.anima(pp, f, rot=(0, 0, a)) for f, a in ((0, 8), (100, 8), (150, 84), (N, 90))]
    o, w = letrinha('tela_q3', '?', K.tela('luz_q3', None, 2.2, (150, 214, 255)), .62, .05); o.location = (DX + .02, 1.15, 1.36); K.liga(o, [(0, 0), (132, .5), (134, .1), (137, 1)]); K.energia(K.luz('luz_q3l', 'ponto', (DX + .02, .80, 1.36), 0, (.5, .8, 1), raio=.12), [(0, 0), (131, 0), (137, 9), (N, 9)]); K.luz('luz_c3', 'foco', (-.95, -1.5, 2.6), 120, (1, .86, .66), (-.95, 0, 1.45), cone=58, borda=.7, raio=.08); K.luz('luz_g3', 'foco', (.72, -1.35, 2.3), 105, (1, .90, .74), (1.02, -.36, .85), cone=42, borda=.7, raio=.05); K.luz('luz_a3', 'area', (1.5, -3.2, 2.5), 95, (.74, .87, 1), (1.5, 0, 1.1), 2.2, reflete=False)
    curva_cam(N, [(0, (-1.05, -1.40, 1.56), (-.95, 0, 1.52), 40), (1.9, (-.80, -1.30, 1.42), (-.72, 0, 1.40), 40), (4.0, (.98, -1.50, 1.16), (1.04, -.34, .90), 40), (5.0, (1.90, -1.90, 1.24), (2.35, 0, 1.15), 34), (7.8, (2.88, -2.05, 1.34), (3.02, .2, 1.26), 32)], 38, 4)
# ---------------------------------------------------------------- i5: folhas do calendário voam; os exames ganham um certo
@E.cena('i5', 148)
def i5(cache):
    N = 148; base(N, quente=42, frio=12, expo=.1); q.caixa('bl_cal', (-.19, 0, .008), (.142, .162, .016), K.cor('bl_m', (236, 230, 214), .85), bisel=.001); r = random.Random(5)
    for k in range(5, 0, -1):
        v = folha(f'fc{k}', K.foto(f'fc_m{k}', f'fcal_{k}.jpg', .85), -.19, 0, 0, .14, .16, z=.0168 + (5 - k) * .0005, dobra=.0008); z = .0168 + (5 - k) * .0005; f0 = 6 + (k - 1) * 14
        if k < 5: gx_, gy_, gz_ = r.uniform(-.5, .1), r.uniform(.25, .5), r.uniform(.22, .38); [K.anima(v, f0 + round(26 * u), loc=(-.19 + gx_ * u ** 1.3, gy_ * u ** 1.5, z + gz_ * math.sin(u * 1.9)), rot=(70 * u + 14 * math.sin(u * 7), 40 * u * (1 if k % 2 else -1), 60 * u * (-1) ** k)) for u in [i / 8 for i in range(9)]]; K.anima(v, 0, loc=(-.19, 0, z), rot=(0, 0, 0)); [K.some(o, [(0, 1), (f0 + 26, 0)]) for o in v.children_recursive if o.type == 'MESH']
    LE, AE = .21, .273; folha('ex', K.foto('ex_m', 'exames.jpg', .85), .16, 0, -2, LE, AE); a = math.radians(-2)
    for i in range(5):
        x, y = (816 / 1000 - .5) * LE, (.5 - (260 + i * 190) / 1300) * AE; d = decalque(f'ok{i}', 'certo.png', .032, .032); d.location = (.16 + x * math.cos(a) - y * math.sin(a) + .003, x * math.sin(a) + y * math.cos(a) + .003, .0044); d.rotation_euler.z = a; f0 = round(4.55 * 24) + i * 6; K.some(d, [(0, 0), (f0, 1)])
    K.modelo('stationery_supplies', (.40, .10, 0), 20, 1.0) if 0 else None; curva_cam(N, [(0, (-.19, -.24, .40), (-.18, .01, 0), 38), (2.6, (-.14, -.24, .42), (-.12, .01, 0), 38), (3.9, (.15, -.27, .40), (.155, .0, 0), 38), (6.2, (.165, -.23, .36), (.165, -.002, 0), 39)], 38, 4)
# ---------------------------------------------------------------- i6: décadas depois, insônia; duas peças de dominó que não se encostam
@E.cena('i6', 161)
def i6(cache):
    N = 161; s = K.novo(.09, ceu='qwantani_night_puresky', forca=.05, cor=(.5, .7, 1)); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .95; q.ATUAL[0] = 'sala_i6'; pa = K.cor('pa_i6', (86, 106, 132), .88); q.caixa('chao', (0, -.6, -.05), (5.4, 5.2, .1), K.tx('wood_floor_worn', 2, 'ch_i6', .4), bisel=0); JX, JL, JZ0, JZ1 = -.55, 1.30, .78, 2.12
    for c, t in (((-1.95, 1.56, 1.35), (1.5, .12, 2.7)), ((1.40, 1.56, 1.35), (2.6, .12, 2.7)), ((JX, 1.56, JZ0 / 2), (JL, .12, JZ0)), ((JX, 1.56, (JZ1 + 2.7) / 2), (JL, .12, 2.7 - JZ1)), ((2.70, -.5, 1.35), (.12, 4.4, 2.7)), ((-2.70, -.5, 1.35), (.12, 4.4, 2.7))): q.caixa('parede', c, t, pa, bisel=0)
    br = K.cor('br_i6', (190, 198, 208), .5); [q.caixa('cx', c, t, br) for c, t in (((JX, 1.52, (JZ0 + JZ1) / 2), (.035, .04, JZ1 - JZ0)), ((JX, 1.52, 1.50), (JL, .04, .035)), ((JX - JL / 2, 1.49, 1.45), (.08, .06, 1.42)), ((JX + JL / 2, 1.49, 1.45), (.08, .06, 1.42)), ((JX, 1.47, JZ0), (JL + .16, .14, .04)), ((JX, 1.49, JZ1), (JL + .16, .06, .08)))]; q.caixa('ceu_n', (JX, 5.0, 1.8), (9, .1, 6), K.tela('luz_ceu', None, .22, (70, 120, 210)), bisel=0)
    K.modelo('GothicBed_01', (0, 0, 0), 0) if 0 else None; q.caixa('cama', (-.75, -.10, .30), (2.5, 1.05, .22), K.cor('colchao', (166, 178, 196), .95), bisel=.06, seg=6); q.caixa('cama_e', (-.75, -.10, .12), (2.5, 1.0, .16), K.cor('estr', (58, 42, 32), .5), bisel=.01); q.caixa('coberta', (-1.2, -.12, .425), (1.5, 1.10, .05), K.tx('rough_linen', .5, 'cob_i6', .95, .8, cor=(110, 130, 170)), bisel=.022, seg=5)
    M = K.Gente('marido_mi', (-.30, .30, 0), 180, 1.72, dict(cabelo=(1.6, 1.6, 1.7, 1), roupa=(1.5, 1.6, 1.8, .8))); M.gravar(0, N - 1, lambda t: (M.sentado(t, V(-.30, .27, .515), 180, frente=20 + 1.5 * math.sin(t * .8), cabeca=(float(curva(t, [(0, 10), (2.4, 22), (4.5, 24)])), float(curva(t, [(0, 6), (2.6, -4), (6, -2)])), 0)), M.braco('l', V(-.45, .52, .60), un(V(-.7, -.6, -.3)), un(V(.2, .9, -.2)), un(V(.3, -.2, -1)), pose='mesa', ombro=3), M.braco('r', V(-.15, .52, .60), un(V(.7, -.6, -.3)), un(V(-.2, .9, -.2)), un(V(-.3, -.2, -1)), pose='mesa', ombro=3)))
    K.luz('luz_lua', 'area', (JX - .3, 2.3, 2.5), 230, (.50, .70, 1), (-.2, -1.0, .3), 1.0, reflete=False); K.luz('luz_r6', 'area', (1.8, -2.6, 2.2), 9, (.6, .74, 1), (0, 0, .8), 1.4, reflete=False)
    v = q.vazio('rel6', (.98, 1.485, 1.72)); q.PAI[0] = v; K.disco('rl_f', .17, K.foto('rl_m', 'relogio3.jpg', .6), (0, -.012, 0)); q.torno('rl_a', [(.168, 0), (.182, .006), (.186, .030), (.172, .034), (.168, .020)], K.cor('rl_am', (120, 82, 48), .35), 72, (0, 0, 0), (math.pi / 2, 0, 0)); pt = K.cor('rl_p', (20, 20, 24), .4)
    for nm, l_, w_, a0 in (('h', .080, .010, 90.4), ('m', .118, .006, 6)): p = q.vazio('rl_' + nm, (0, -.018, 0)); p.parent = v; q.PAI[0] = p; q.caixa('po', (0, 0, l_ / 2 - .012), (w_, .002, l_), pt, bisel=0); q.PAI[0] = v; K.anima(p, 0, rot=(0, a0, 0)); K.anima(p, N, rot=(0, a0 + (.4 if nm == 'h' else 3), 0))
    q.PAI[0] = None; K.luz('luz_rel', 'area', (.9, .5, 2.3), 5, (.9, .92, 1), (.98, 1.5, 1.72), .35, reflete=False); TP = .62; DX, DY = .80, -1.52; q.caixa('criado', (DX, DY + .02, TP / 2), (.62, .46, TP), K.tx('wood_floor', .9, 'criado_m', .35, .6), bisel=.01, seg=4); do, pi = K.cor('dom', (236, 230, 214), .25), K.cor('dom_p', (24, 22, 24), .4); LG, AT, ES = .030, .060, .0085; T0 = round(4.3 * 24)
    for i, (x, n1, n2) in enumerate(((-.075, 5, 2), (.060, 3, 6))):
        p = q.vazio(f'dom{i}', (DX + x + (ES / 2 if i == 0 else 0), DY - .06, TP)); q.PAI[0] = p; ox = -ES / 2 if i == 0 else 0; q.caixa('dm', (ox, 0, AT / 2), (ES, LG, AT), do, bisel=.0016, seg=3)
        for lado in (-1, 1):
            xx = ox + lado * (ES / 2 + .0001); q.caixa('ri', (xx, 0, AT / 2), (.0004, LG * .8, .0009), pi, bisel=0)
            for zc, n_ in ((AT * .25, n1), (AT * .75, n2)):
                for a, b in {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 5: [(-1, -1), (1, 1), (0, 0), (-1, 1), (1, -1)], 6: [(-1, -1), (1, 1), (-1, 1), (1, -1), (-1, 0), (1, 0)]}[n_]: q.torno('pip', [(0, .0004), (.0021, .0003), (.0023, 0)], pi, 16, (xx, a * .0076, zc + b * .0076), (0, math.pi / 2 * lado, 0))
        q.PAI[0] = None
        if i == 0: [K.anima(p, f, rot=(0, g, 0)) for f, g in ((0, 0), (T0, 0), (T0 + 5, 9), (T0 + 10, 38), (T0 + 14, 90), (T0 + 16, 86), (T0 + 18, 90), (N, 90))]
    K.luz('luz_dom', 'area', (DX + .35, DY - .5, 1.15), 3.4, (1, .84, .62), (DX, DY - .06, TP), .22, reflete=False); curva_cam(N, [(0, (.45, -2.75, 1.42), (.10, .40, 1.18), 32), (3.0, (.52, -2.45, 1.22), (.22, .40, 1.08), 33), (4.2, (.66, -2.05, .82), (.78, -1.55, .660), 38), (6.7, (.70, -1.98, .78), (.79, -1.57, .648), 40)], 34, 3.2)
