"""PARTE 2: cai da cama e, sentado no chão, descobre as pistas (b4, b5, b8 a b14)"""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, atuar, mercado as ME
from poses import *
from captura import mistura
from cenas_dia1 import chaves
from cenas_dia1c import olhos_agora
from cenas_hospital import hospital, pijama, TX, BOLSA
from cenas_cidade import qs, chave, voo
from cenas_mercado import caras, suave
from cenas_cozinha import agarra
from cenas_bib import dedo
from cenas_onca import no_chao
from cenas_acorda import po, fiapos, L_, olhos_ja
D = bpy.data; V = lambda *a: Vector(a); curva = atuar.curva
CH = Lugar((.86, -.96), 0); ALT = .088; NOTA = V(.86, -1.972, 1.12); PLACA = V(1.98, -.678, .93)
def pano(A, cache, nome, extras=()):
    """tecido da camisa com o nome amarrado à pose: se a pose mudar, calcula de novo sozinho"""
    import hashlib, os
    h = hashlib.md5(); [h.update(np.round([k.co[1] for k in fc.keyframe_points][::6], 3).tobytes()) for fc in A.arm.animation_data.action.fcurves]; os.environ.get('SEM_PANO') or A.vestir(cache + f'/{nome}_{h.hexdigest()[:8]}.pc2', extras=list(extras)); A.ligar()
def copinho(nome, loc, giro=(0, 0, 0), cafe=0.0, marrom=None):
    """copinho de café de papel; cafe = altura do restinho seco"""
    m = K.cor('copo_papel', (232, 228, 218), .72); c = K.cor('cafe_seco', (58, 34, 20), .35); R, r, h = .034, .0245, .076; o = q.torno(nome, [(0, .003), (r, .003), (r + .0005, 0), (r + .001, .003), (R, h - .002), (R + .0018, h - .001), (R + .0012, h + .001), (R - .0008, h), (r - .0006, .0045), (0, .0045)], m, 40, loc, giro)
    f = q.torno(nome + '_b', [(0, .0052 + cafe), (r - .0010 + (R - r) * cafe / h, .0052 + cafe)], c, 32, loc, giro); z = .010 + cafe * 1.6; a = q.torno(nome + '_a', [(r - .0008 + (R - r) * z / h, z), (r - .0008 + (R - r) * (z + .006) / h, z + .006)], K.cor('cafe_anel', (124, 82, 50), .6), 40, loc, giro); return o, f, a
def copos(n=44, semente=8, livre=((.35, 1.32, -1.35, -.72),), area=(1.34, 2.22, -1.02, -.70)):
    """dezenas de copinhos entre a cama e o criado, alguns empilhados, outros tombados"""
    r = random.Random(semente); L = []; k = 0
    while k < n:
        x, y = r.uniform(area[0], area[1]), r.uniform(area[2], area[3])
        if any((x - a) ** 2 + (y - b) ** 2 < .076 ** 2 for a, b in L) or (x > 1.72 and y < -1.02): L.append((99, 99)); L.pop(); k += .02; continue
        L.append((x, y)); t = r.random(); k += 1
        if t < .16: copinho('copo', (x, y, .034), (math.pi / 2 - .13, 0, r.uniform(0, 6.3)))
        elif t < .34: [copinho('copo', (x + r.uniform(-.001, .001), y, .0125 * i), (0, 0, r.uniform(0, 6))) for i in range(r.choice((2, 3, 5, 7)))]
        else: copinho('copo', (x, y, 0), (0, 0, r.uniform(0, 6)), r.choice((0, .002, .006, .012)))
    return L
def garrafa(nome, loc, giro=0, tampa=True):
    P, F, U = ME.f_garrafa(.066, .232, .066); P = np.asarray(P, float); F = np.asarray(F); U = np.asarray(U).reshape(len(F), -1, 2)
    if not tampa: fica = P[F][:, :, 2].min(1) < .912 * .232; F, U = F[fica], U[fica]
    o = ME.malha(nome, P, F, U.reshape(-1, 2), K.foto('m_agua_h', TX + 'm_agua.png', .10, .6)); o.location = loc; o.rotation_euler = (0, 0, math.radians(giro)); return o
GAR = [(.42 - i * .085, -.80 + .012 * (i % 2)) for i in range(4)]
def garrafas(tira=None): return [garrafa(f'garrafa{i}', (x, y, 0), 20 + 40 * i) for i, (x, y) in enumerate(GAR) if i != tira]
def nota():
    """o bilhete colado na parede, na altura dos olhos de quem está no chão; a ponta solta mexe"""
    r = q.vazio('nota', tuple(NOTA + V(0, 0, .058))); f = K.quadro('nota_f', .165, .125, K.foto('m_bilhete', TX + 'i_bilhete.png', .85, .2), (0, 0, 0), (0, 0, 180), .010, 14); f.parent = r; f.location = (0, 0, -.0625); fita = K.cor('fita', (206, 190, 138), .35)
    for x, g in ((-.062, .5), (.055, -.35)): q.caixa('fita', tuple(NOTA + V(x, .0035, .056)), (.045, .0008, .017), fita, bisel=0, giro=(0, g, 0))
    return r
def balanca(r, N, forca=1.0):
    for f in range(0, N, 2): t = f / 24; r.rotation_euler = (forca * .055 * (1 + math.sin(t * 2.1) * math.sin(t * .83 + 1)), 0, .006 * math.sin(t * 1.7)); r.keyframe_insert('rotation_euler', frame=f)
def risquinhos():
    """seis riscos de caneta numa plaquinha da grade"""
    q.caixa('placa_grade', tuple(PLACA), (.27, .006, .075), K.cor('placa_b', (232, 233, 228), .45), bisel=.003); t = K.cor('tinta_caneta', (26, 38, 96), .4); r = random.Random(4)
    for i in range(6): x = PLACA.x - .095 + i * .038; q.tubo('risco', [(x + r.uniform(-.003, .003), PLACA.y - .0033, PLACA.z - .024 + r.uniform(-.003, .003)), (x + r.uniform(-.002, .002), PLACA.y - .0033, PLACA.z), (x + r.uniform(-.003, .004), PLACA.y - .0033, PLACA.z + .024 + r.uniform(-.003, .004))], .0011, t, 6)
def solta_soro():
    """o tubinho saiu do braço: fica pendurado na bolsa"""
    for o in [o for o in D.objects if o.name.startswith('tubinho')]: D.objects.remove(o)
    b = BOLSA - V(0, 0, .30); q.tubo('tubinho_s', [b, (1.62, 1.01, 1.0), (1.60, .99, .55), (1.57, .95, .18), (1.50, .88, .02), (1.38, .84, .006), (1.24, .90, .006)], .0026, D.materials['bolsa_soro'])
def curativo(A, pose, N):
    """gaze colada no dorso da mão direita: nasce chapada e assenta na pele do primeiro quadro, então acompanha a curva da mão"""
    from mathutils.bvhtree import BVHTree
    o = q.obj('curativo', D.meshes.new('curativo')); o.data.materials.append(K.cor('esparadrapo', (240, 240, 236), .8)); fica = []
    for f in range(N):
        A.zera(); pose(A, f / 24); c, d, n, la = palma(A, 'r'); prende(o, Vector(c - n * .0112 + d * .003), d, -n, f)
    sc = bpy.context.scene; sc.frame_set(0); dg = bpy.context.evaluated_depsgraph_get(); e = D.objects['corpo'].evaluated_get(dg); m = e.to_mesh(); W_ = e.matrix_world; bv = BVHTree.FromPolygons([W_ @ v.co for v in m.vertices], [x.vertices for x in m.polygons]); e.to_mesh_clear(); M = o.evaluated_get(dg).matrix_world.copy(); I = M.inverted(); ux, uy, uz = [M.to_3x3().col[k].normalized() for k in range(3)]; V_, F = [], []; a, b = 11, 13
    for i in range(a):
        for j in range(b):
            x, y = (i / (a - 1) - .5) * 2, (j / (b - 1) - .5) * 2; k = math.sqrt(max(0, 1 - (abs(x * y)) ** 6 * .12)); p = M.translation + ux * (x * k * .014) + uy * (y * k * .018); h = bv.ray_cast(p + uz * .03, -uz, .07)[0]; borda = i in (0, a - 1) or j in (0, b - 1); V_.append(I @ ((h if h is not None else p) + uz * (-.0006 if borda else .0013)))
    for i in range(a - 1):
        for j in range(b - 1): F.append((i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1))
    o.data.from_pydata(V_, [], F); o.data.polygons.foreach_set('use_smooth', [True] * len(F)); o.data.update(); z = [v.z for v in V_]; print('CURATIVO altura', round(min(z), 4), round(max(z), 4))
def cena_chao(N, expo=.62, hora='tarde', coisas=True, tira=None, **k):
    s = hospital(hora, **k); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = expo; solta_soro(); r = nota(); balanca(r, N); risquinhos()
    if coisas: copos(); garrafas(tira)
    if hora == 'tarde': K.luz('luz_chao', 'area', (-.6, -1.75, 1.9), 24, (.94, .96, 1), (.86, -.95, .5), .9, reflete=False); K.luz('luz_chao2', 'area', (1.9, -1.8, 2.0), 9, (.90, .95, 1), (.9, -.95, .5), .8, reflete=False)
    return s
def menino_ch(cache, nome, N, pose, L=CH, cansa=.45, extras=()):
    A = E.ator((*L.pos, 0), L.giro); pijama(); A.gravar(0, N - 1, lambda t: pose(A, L, t)); A.estado(0, cansa, .1); return A
def liga(A, cache, nome, pose, L, N): pano(A, cache, nome); curativo(A, lambda A, t: pose(A, L, t), N)
JOELHO = dict(index=(8, 14, 9), middle=(9, 15, 10), ring=(11, 17, 11), pinky=(13, 18, 11), polegar=.25)                # palma aberta por cima do joelho
def pontos_mao(A, l):
    """juntas e pontas dos dedos, mais o dorso"""
    R = []
    for d in ('index', 'middle', 'ring', 'pinky'):
        a, b, c = (A.P(f'{d}_0{k}_{l}') for k in (1, 2, 3)); R += [a, b, c, c + un(c - b) * .018]
    return R
def folga_ponto(p, q, j, t, rq=.070, rc=.062, dedo=.008):
    """distância de um dedo até a calça (coxa q-j, canela j-t); negativo = entrou"""
    def d(a, b): u = b - a; k = np.clip((p - a) @ u / (u @ u), 0, 1); return np.linalg.norm(p - a - u * k)
    return min(d(q, j) - rq, d(j, t) - rc) - dedo
def descansa(A, L, t, so=None, **k):
    """sentado no chão, costas na cama, antebraços apoiados nos joelhos e as mãos soltas para a frente"""
    k = dict(alt=ALT, frente=-4, joelho=.40, abre=.13) | k; r = no_chao(A, L, t, **k)
    for l, e in LADOS:
        if so and l != so: continue
        j, q_, t_ = A.P('calf_' + l), A.P('thigh_' + l), A.P('foot_' + l); M0, sobe = A.M.copy(), .075
        for _ in range(7):                                                              # o antebraço desce até só encostar na calça
            A.M = M0.copy(); A.braco(l, j + L.F * .085 + L.E * e * .010 + Z * (sobe + .002 * A.vivo(6 + e, t)), un(L.E * e * .8 + Z * .15 - L.F * .4), un(L.F * .62 - Z * .78 - L.E * e * .12), un(-L.F * .78 - Z * .62), pose='solta', ombro=4 + r)
            C, W = A.P('lowerarm_' + l), A.P('hand_' + l); fb = min(folga_ponto(C * (1 - x) + W * x, q_, j, t_, dedo=.036 - .010 * x) for x in np.linspace(.2, 1, 9)); fm = min(folga_ponto(p, q_, j, t_) for p in pontos_mao(A, l)); f = min(fb, fm)
            if -.002 < f < .006: break
            sobe -= .8 * (f - .002)
        descansa.folga = getattr(descansa, 'folga', {}); descansa.folga[l] = (round(fb * 100, 1), round(fm * 100, 1), round(sobe * 100, 1), round(float(np.linalg.norm(W - (j + L.F * .085 + L.E * e * .010 + Z * sobe))) * 100, 1))
    return r
def na_coxa(A, L, l, e, t, onde=.66):
    """sentado: a palma pousa na coxa; a mão desce até a polpa dos dedos encostar na calça"""
    q_, j, t_ = A.P('thigh_' + l), A.P('calf_' + l), A.P('foot_' + l); d = un(j - q_); up = un(Z - d * (Z @ d)); M0, sobe = A.M.copy(), .105
    for _ in range(8):
        A.M = M0.copy(); A.braco(l, q_ + (j - q_) * onde - d * .085 + up * (sobe + .0015 * A.vivo(6 + e, t)), un(L.E * e * .7 - L.F * .6), un(d * .97 - L.E * e * .16), un(-up - L.E * e * .10), pose=COXA, ombro=2)
        f = min(folga_ponto(p, q_, j, t_, rq=.074) for p in pontos_mao(A, l))
        if -.001 < f < .004: break
        sobe -= .85 * (f - .001)
    na_coxa.folga = getattr(na_coxa, 'folga', {}); na_coxa.folga[l] = (round(f * 100, 2), round(sobe * 100, 1))
COXA = dict(index=(5, 9, 6), middle=(6, 10, 7), ring=(8, 11, 8), pinky=(10, 12, 8), polegar=.3)
# ---------------------------------------------------------------- b4 e b5: pisa, faz força e cai
BE = Lugar((1.02, -.66), 0)
def colchao(x, y):
    """altura medida do colchão do hospital na beirada da porta"""
    Y = [-.70, -.62, -.58, -.54, -.50, -.46, -.42, -.35]; a, b = np.interp(y, Y, [.60, .656, .682, .705, .721, .733, .740, .742]), np.interp(y, Y, [.64, .700, .724, .744, .759, .768, .772, .780]); return a + (b - a) * min(1, max(0, (x - .75) / .54))
def beira(A, L, t, desce, forca=0.0, bal=0.0):
    """na beirada; desce 0 = pés no ar, 1 = pés no chão com o peso ainda nas mãos"""
    alt = .780 - .080 * desce; f = .20 * desce - .155 * (1 - desce); tr = forca * .0035 * math.sin(t * 47); r = corpo(A, L, t, alt + tr, frente=8 + 16 * desce - 12 * forca, baixa=26, desloca=(f, bal), resp=1.4)
    for l, e in LADOS: s_ = .03 * math.sin(t * 2.1 + e) * (1 - desce); A.perna(l, L((.275 + s_) * (1 - desce) + .34 * desce, e * .105, (.36 + .012 * e) * (1 - desce) + .057 * desce), un(L.F + Z * .4 + L.E * e * (.12 + .02 * math.sin(t * 40) * forca)), un(L.F + L.E * e * .16 - Z * .35 * (1 - desce)))
    for l, e in LADOS:                                                              # a palma desce até as pontas dos dedos encostarem no colchão
        al = L(-.115 + .02 * desce, e * (.27 + .02 * desce), 0); topo = colchao(al[0], al[1]); M0, h = A.M.copy(), topo + .05
        for _ in range(6):
            A.M = M0.copy(); A.braco(l, np.array([al[0], al[1], h]), L.E * e - L.F * .8, un(L.F * .55 - Z * .20 + L.E * e * .75), un(-Z - L.F * .12), pose=dict(index=(4, 9, 6), middle=(5, 10, 7), ring=(7, 11, 8), pinky=(9, 12, 8), polegar=.35), ombro=8 + 6 * forca); g = min(p[2] - colchao(p[0], p[1]) for p in pontos_mao(A, l)); h -= .9 * (g + .010)
        beira.folga = getattr(beira, 'folga', {}); beira.folga[l] = round(g * 100, 2)
    return r
@E.cena('b4', qs('b4'))
def b4(cache):
    """rente ao chão: os pés descem e tocam o piso frio; ele faz força"""
    N = qs('b4'); T = N / 24; s = cena_chao(N, coisas=False); garrafas(); d = suave([(2.5, 0), (3.9, 1)]); fo = suave([(4.6, 0), (5.3, 1)]); pose = lambda A, L, t: beira(A, L, t, d(t), fo(t)); A = menino_ch(cache, 'b4', N, pose, BE); caras(A, junta=[(0, 0)], boca=[(0, .05), (4.8, .1), (5.4, .25)]); A.olhar(0, V(1.0, -1.3, .1)); liga(A, cache, 'b4', pose, BE, N)
    voo(N, [(0, (.36, -1.78, .16)), (T, (.44, -1.70, .10))], [(0, (1.02, -.95, .44)), (2.6, (1.02, -.95, .42)), (3.9, (1.02, -.98, .22)), (T, (1.02, -.98, .24))], [(0, 30), (T, 34)], 3.2)
@E.cena('b5', qs('b5'))
def b5(cache):
    """a perna dobra: cai de joelhos, as mãos batem no chão, e ele levanta o rosto para nós"""
    N = qs('b5'); T = N / 24; s = cena_chao(N, coisas=False); garrafas(); cai = suave([(.35, 0), (.85, 1)]); mao = suave([(.62, 0), (1.02, 1)]); ergue = suave([(2.0, 0), (2.9, 1)])
    def quatro(A, L, t):
        e_ = ergue(t); amort = .035 * math.exp(-max(0, t - .95) * 6) * math.cos(max(0, t - .95) * 22); r = corpo(A, L, t, .375 - amort, frente=68 - 14 * e_, baixa=38 - 40 * e_ + 30 * amort, vira=-34 * e_, inclina=6 * e_, desloca=(.16, 0), resp=2.0, ritmo=2.0)
        for l, e in LADOS: A.perna(l, L(-.13 + .03 * e, e * .115, .055), un(L.F - Z * .9 + L.E * e * .1), un(-L.F + Z * -.1), un(L.F * -.9 + Z * .5))
        for l, e in LADOS: A.braco(l, L(.60 + .03 * e, e * .19, .055), un(L.E * e * .9 - L.F * .5 + Z * .2), un(L.F * .9 + L.E * e * .35), -Z, pose='mesa', ombro=5)
    def pose(A, L, t):
        beira(A, L, t, 1, 1 - cai(t), .03 * chave([(0, 0), (.4, 1)], t)); a = A.M.copy(); A.zera(); quatro(A, L, t); b = A.M.copy(); A.M = mistura(A, a, b, .5 * cai(t) + .5 * mao(t)); fundo = max(max(.060 - A.P('foot_' + l)[2], .034 - A.P('ball_' + l)[2], .030 - (A.P('ball_' + l) + un(A.P('ball_' + l) - A.P('foot_' + l)) * .075)[2], .066 - A.P('calf_' + l)[2]) for l in 'lr'); fundo > 0 and A.anda('pelvis', Z * fundo)
    A = menino_ch(cache, 'b5', N, pose, BE); caras(A, sobe=[(0, .3), (.5, .9), (T, .8)], boca=[(0, .25), (.5, .5), (1.1, .3), (2.4, .12), (T, .18)]); chaves(A, 'pisca', [(0, .1), (.75, .2), (.95, 1), (1.4, .7), (1.9, .3), (2.6, .1), (3.4, .1), (3.5, 1), (3.62, .1)]); A.olhar(0, V(1.0, -1.4, .1)); A.olhar(44, V(1.0, -1.4, .1)); A.olhar(64, V(.36, -1.8, .14)); liga(A, cache, 'b5', pose, BE, N)
    for f in range(N): t = f / 24; k = chave([(0, 0), (.95, 1)], t); im = .010 * math.exp(-max(0, t - .95) * 7) * math.sin(max(0, t - .95) * 40); p = V(.40, -1.76, .12 + im); o = V(*olhos(A, BE, lambda A, t: pose(A, BE, t), t)); k2 = chave([(1.1, 0), (2.6, 1)], t); a = V(1.0, -1.02, .32 + .04 * k).lerp(V(o.x + .10, o.y, o.z - .20), k2); E.cam(f, p, a, 25, (o - p).length if t > .8 else (a - p).length, 4)
# ---------------------------------------------------------------- b8: percebe o quarto
@E.cena('b8', qs('b8'))
def b8(cache):
    N = qs('b8'); T = N / 24; s = cena_chao(N); pose = lambda A, L, t: descansa(A, L, t, vira=curva(t, [(0, 0), (.9, -8), (1.6, -42), (2.5, -40), (3.3, 38), (T, 44)]), baixa=curva(t, [(0, 16), (1.6, 12), (2.6, 8), (3.4, 18), (T, 20)]))
    A = menino_ch(cache, 'b8', N, pose); caras(A, sobe=[(0, .1), (2, .4), (3.6, .8)], boca=[(0, .1), (3.4, .1), (4, .22)]); chaves(A, 'pisca', [(0, .1), (1.2, .1), (1.32, 1), (1.45, .1), (2.8, .1), (2.92, 1), (3.05, .1)]); A.olhar(0, V(.8, -2, .4)); A.olhar(28, V(-.4, -1.4, .3)); A.olhar(60, V(-.4, -1.4, .3)); A.olhar(74, V(1.8, -1.0, .05)); liga(A, cache, 'b8', pose, CH, N)
    voo(N, [(0, (1.80, -1.90, .72)), (T, (1.64, -2.00, .68))], [(0, (.92, -.98, .47)), (T, (.96, -.98, .47))], [(0, 30), (T, 32)], 3.2, lambda t: V(*olhos(A, CH, lambda A, t: pose(A, CH, t), t)))
@E.cena('b9', qs('b9'))
def b9(cache):
    """rente ao chão, copinho atrás de copinho; um rola"""
    N = qs('b9'); T = N / 24; s = cena_chao(N, coisas=False); L = copos(46, 8, area=(1.02, 2.20, -1.06, -.72)); garrafas(); o, b, a = copinho('copo_rola', (0, 0, 0), (0, 0, 0)); an = suave([(1.3, 0), (3.0, 1)])
    for f in range(N):
        k = an(f / 24); g = 5.2 * k
        for x in (o, b, a): x.rotation_mode = 'XYZ'; x.location = (1.30 - .16 * k + .05 * math.sin(g * .5), -1.17 - .06 * k, .0335); x.rotation_euler = (math.pi / 2 - .13, g, .35 + .5 * k); x.keyframe_insert('location', frame=f); x.keyframe_insert('rotation_euler', frame=f)
    voo(N, [(0, (.72, -1.26, .10)), (T, (1.16, -1.36, .25))], [(0, (1.5, -.90, .035)), (T, (1.75, -.86, .03))], [(0, 38), (T, 34)], 2.0, lambda t: V(chave([(0, 1.16), (T, 1.62)], t), -.95, .05))
@E.cena('b10', qs('b10'))
def b10(cache):
    """a fila de garrafas ao alcance da mão: pega uma e bebe"""
    N = qs('b10'); T = N / 24; c1 = int(3.4 * 24); E.CORTES.append(c1); s = cena_chao(N, tira=0); g = garrafa('garrafa_m', (0, 0, 0)); ga = garrafa('garrafa_a', (0, 0, 0), tampa=False); bo = q.torno('boca_g', [(.0098, .205), (.0108, .212), (.0108, .2325), (.0092, .2325), (.0088, .206)], K.cor('pet_boca', (206, 222, 230), .15), 28); bo.parent = ga; K.some(g, [(0, 1), (c1, 0)]); [K.some(o, [(0, 0), (c1, 1)]) for o in (ga, bo)]; G0 = V(GAR[0][0], GAR[0][1], 0); vai = suave([(1.1, 0), (2.1, 1)]); leva = suave([(2.5, 0), (3.4, 1)]); beb = suave([(3.4, .55), (4.3, 1), (6.2, 1), (T, .35)]); est = {}
    def mao_g(A, L, t):
        """centro da garrafa na mão, para onde vai a tampa e a palma"""
        if t < c1 / 24: k = leva(t); m = np.array(G0) + Z * (.10 + .17 * k) + L.F * .10 * k + L.E * .10 * k; return m, un(Z + L.F * .1 * k), un(-L.E * .45 + L.F * .9)
        k = beb(t); o = olhos_ja(A, L); X, Y = A._eixos(); i = A.ix['head']; R = A.M[i][:3, :3] @ np.linalg.inv(A.R0[i][:3, :3]); F, U = R @ L.F, R @ Z; boca = o - U * .073 + F * .030; eixo = un(-F * 1.0 - U * (.10 - .85 * (1 - k))); b0 = boca - U * .10 * (1 - k) + F * .03 * (1 - k); return b0 - eixo * .128, eixo, un(L.E * .95 + F * .2)
    def pose(A, L, t):
        b = t >= c1 / 24; descansa(A, L, t, frente=curva(t, [(0, -4), (1.2, -2), (2.1, 4), (2.9, 0), (3.4, -4)]), vira=-46 * vai(t) * (1 - leva(t)) if not b else -6, baixa=(18 + 8 * vai(t)) if not b else 12 - 26 * beb(t), lado=0)
        if b: m, ei, pa = mao_g(A, L, t); agarra(A, L, 'r', m, ei, pa, un(-L.E * .75 - Z * .75 + L.F * .1), ombro=6, raio=.034); return
        a = A.M.copy(); m, ei, pa = mao_g(A, L, t); k = vai(t); fo = m + (L.E * .10 - L.F * .07 + Z * .05) * (1 - k); agarra(A, L, 'r', fo, ei, pa, un(-L.F * .7 - L.E * .3 + Z * .5), ombro=8, raio=.034); A.M = mistura(A, a, A.M, min(1, k * 1.6))
    A = menino_ch(cache, 'b10', N, pose); caras(A, boca=[(0, .05), (3.4, .16), (6.4, .16), (T, .05)], sorriso=[(6.3, 0), (T, .25)]); chaves(A, 'pisca', [(0, .1), (3.6, .2), (4.3, .75), (6.0, .8), (6.4, .1)]); A.olhar(0, G0 + V(0, 0, .15)); A.olhar(c1 - 1, G0 + V(0, 0, .15)); A.olhar(c1, V(.8, -2, 1.3)); liga(A, cache, 'b10', pose, CH, N)
    for f in range(N):
        t = f / 24; A.zera(); pose(A, CH, t)
        if t < 2.2: p, ei = G0, Z
        else:
            c, d, n, la = palma(A, 'r'); m, ei, _ = mao_g(A, CH, t); p = V(*(m - un(ei) * .10))
        [prende(x, Vector(p), un(np.cross(ei, CH.F + .001)), un(ei), f) for x in (g, ga)]
        if f < c1: k = f / c1; p = V(.20 - .02 * k, -1.36, .16 + .05 * k); a = V(.40 + .06 * k, -.84, .12 + .06 * k); E.cam(f, p, a, 34, (G0 + V(0, 0, .12) - p).length, 2.6)
        else: k = (f - c1) / (N - c1); o = V(*olhos_ja(A, CH)); p = V(1.62 - .06 * k, -1.62, .62); E.cam(f, p, V(o.x - .06, o.y - .06, o.z - .10), 48, (o - p).length, 3)
@E.cena('b11', qs('b11'))
def b11(cache):
    """o dedo passa por cada um dos seis risquinhos"""
    N = qs('b11'); T = N / 24; s = cena_chao(N, coisas=False); L = Lugar((2.04, -1.18), 180); X = [PLACA.x - .095 + i * .038 for i in range(6)]; P = [(0, X[0] - .03)] + [x for i in range(6) for x in ((.5 + i * .62, X[i]), (.5 + i * .62 + .34, X[i]))]
    def pose(A, L, t):
        corpo(A, L, t, .52, frente=14, baixa=10); [A.perna(l, L(-.16, e * .11, .055), un(L.F - Z * .6), un(-L.F), un(-L.F + Z * .5)) for l, e in LADOS]; A.solto('l', abre=16); x = chave(P, t); pul = .006 * abs(math.sin(math.pi * min(1, max(0, (t - .5 - .34) % .62 / .28)))) if t > .84 and (t - .84) % .62 < .28 else 0
        dedo(A, L, 'r', np.array([x, PLACA.y - .004 - pul, PLACA.z - .012]), un(L.F * .55 + Z * .62 - L.E * .35), un(L.F * .75 - Z * .55), ombro=6)
    A = menino_ch(cache, 'b11', N, pose, L); liga(A, cache, 'b11', pose, L, N)
    voo(N, [(0, (1.66, -1.00, 1.03)), (T, (1.73, -1.02, 1.05))], [(0, (X[1], PLACA.y, PLACA.z - .012)), (T, (X[4], PLACA.y, PLACA.z - .012))], [(0, 58), (T, 58)], 4, lambda t: V(chave(P, t), PLACA.y, PLACA.z))
@E.cena('b12', qs('b12'))
def b12(cache):
    """o bilhete na parede, chegando devagar até dar para ler"""
    N = qs('b12'); T = N / 24; s = cena_chao(N, coisas=False); s['expo'] = .30
    voo(N, [(0, (.98, -.62, .80)), (2.2, (.93, -1.10, 1.0)), (T, (.875, -1.70, 1.115))], [(0, tuple(NOTA)), (T, tuple(NOTA))], [(0, 30), (2.2, 38), (T, 44)], 4)
@E.cena('b13', qs('b13'))
def b13(cache):
    """lê de novo, olha para a cama atrás dele, volta para o papel"""
    N = qs('b13'); T = N / 24; s = cena_chao(N); pose = lambda A, L, t: descansa(A, L, t, frente=curva(t, [(0, 4), (2.2, 0), (4.0, 2)]), vira=curva(t, [(0, 0), (2.0, 2), (2.9, 62), (3.9, 60), (4.8, 2)]), baixa=curva(t, [(0, -14), (2.2, -12), (3.0, -4), (4.6, -14)]), torce=curva(t, [(2.0, 0), (2.9, 16), (3.9, 15), (4.8, 0)]), inclina=curva(t, [(0, 0), (1.2, 7), (2.2, 5), (4.8, -8)]))
    A = menino_ch(cache, 'b13', N, pose); caras(A, sobe=[(0, .3), (1.2, .1), (4.9, .7)], boca=[(0, .1), (2.0, .05), (4.8, .14)]); chaves(A, 'eyebrows-left-down', [(0, 0)]) if False else None; chaves(A, 'pisca', [(0, .12), (.8, .28), (1.8, .28), (2.3, .1), (2.42, 1), (2.55, .1), (4.1, .1), (4.22, 1), (4.35, .1)]); A.olhar(0, NOTA); A.olhar(56, NOTA); A.olhar(68, V(1.7, -.2, .85)); A.olhar(94, V(1.7, -.2, .85)); A.olhar(108, NOTA); liga(A, cache, 'b13', pose, CH, N)
    voo(N, [(0, (.72, -1.90, .93)), (T, (.78, -1.78, .92))], [(0, (.88, -.95, .68)), (T, (.88, -.95, .70))], [(0, 42), (T, 50)], 2.6, lambda t: V(*olhos(A, CH, lambda A, t: pose(A, CH, t), t)))
@E.cena('b14', qs('b14'))
def b14(cache):
    """silêncio; toca um despertador lá em cima; ele congela e olha para o teto (para nós)"""
    N = qs('b14'); T = N / 24; s = cena_chao(N); u = suave([(2.45, 0), (3.1, 1)]); pose = lambda A, L, t: descansa(A, L, t, frente=-4 - 7 * u(t), baixa=22 - 74 * u(t), vira=curva(t, [(0, 14), (2.35, 12), (2.5, -10), (3.0, 4)]), inclina=curva(t, [(3.4, 0), (4.4, 6), (5.8, -5)]), resp=1 - .7 * u(t) * (t < 4.6))
    A = menino_ch(cache, 'b14', N, pose); caras(A, sobe=[(0, .3), (2.35, .3), (2.7, 1), (T, .9)], boca=[(0, .05), (2.4, .05), (2.9, .30), (T, .22)]); chaves(A, 'pisca', [(0, .25), (2.28, .3), (2.4, 0), (4.6, .02), (4.72, 1), (4.86, .04)]); A.olhar(0, V(.9, -1.4, .1)); A.olhar(55, V(.9, -1.4, .1)); A.olhar(66, V(.80, -1.40, 2.75)); liga(A, cache, 'b14', pose, CH, N)
    voo(N, [(0, (.62, -1.50, 2.62)), (2.3, (.66, -1.48, 2.55)), (T, (.74, -1.36, 1.98))], [(0, (.92, -.98, .40)), (T, (.88, -.92, .55))], [(0, 22), (T, 34)], 4, lambda t: V(*olhos(A, CH, lambda A, t: pose(A, CH, t), t)))
