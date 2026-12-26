"""frente do hospital na avenida: recuo com marquise, letreiro, canteiros e portas de vidro. Troca os prédios daquele trecho da calçada direita."""
import bpy, math, random, numpy as np, estudio as E, quarto as q, cenarios as K, cidade3d as C, bichos as B
from mathutils import Vector, Matrix
from cenas_cidade import avenida
D = bpy.data; FO = E.PERS.split('biblioteca3d')[0] + 'biblioteca3d/fontes/'; X0, XF = 10.6, 17.0; PISO = .15; MURO = (13.6, 6.4)        # onde ela senta: beira do canteiro
def letreiro(txt, loc, alt, m, fonte='Anton.ttf', giro=-90, fundo=.05, alinha='CENTER', esp=1.0):
    c = D.curves.new('letra', 'FONT'); c.body = txt; c.font = D.fonts.load(FO + fonte, check_existing=True); c.size = alt / .73; c.extrude = fundo; c.align_x = alinha; c.space_character = esp; o = D.objects.new('letra_t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = D.meshes.new_from_object(o); D.objects.remove(o); x = q.obj('letreiro', me, m); x.location = loc; x.rotation_euler = (math.pi / 2, 0, math.radians(giro)); return x
def hospital_frente(hora='madrugada', y0=-19, y1=17, nome='HOSPITAL', cor='p_azulado', queimado=None, expo=None, **k):
    """queimado = y a partir do qual a avenida está queimada"""
    P, A_, R = C.predio, C.copia, C.carro; vao_ = []; QM = C.Malha()
    def predio(G, x, y, nx, est, vaos, prof, andares, sem, **kk):
        L = vaos * C.ESTILOS[est % 9]['w']
        if nx < 0 and abs(x - X0) < .1 and y < y1 and y + L > y0: vao_.append((y, y + L)); return L
        if queimado is not None and y > queimado and abs(x) < 60: return P(QM, x, y, nx, est, vaos, prof, andares, sem, **kk)
        return P(G, x, y, nx, est, vaos, prof, andares, sem, **kk)
    C.predio = predio; C.copia = lambda col, loc, *a, **kk: None if col.startswith('arvore') and (loc[0] > 0 and -12 < loc[1] < 13 or queimado is not None and loc[1] > queimado) else A_(col, loc, *a, **kk); C.carro = lambda kk, c, x, y, g: None if x > 0 and -13 < y < 13 else R(kk, c, x, y, g)
    try: s, M, L = avenida(hora, **k)
    finally: C.predio, C.copia, C.carro = P, A_, R
    if QM.Q:                                                                      # fuligem: as mesmas fachadas, escuras e sem cortina
        S_ = {}
        for m in QM.Q:
            c = dict(cort=(9, 9, 10), vid=(9, 9, 10), esc=(5, 5, 5), pre=(24, 22, 21), alu=(52, 48, 46), brc=(58, 52, 48), laje=(44, 41, 39), placa=(30, 27, 26)).get(m)
            if c: S_[m] = K.cor('qm_' + m, c, .92); continue
            n = M[m].copy(); n.name = 'qm_' + m; b = n.node_tree.nodes['Principled BSDF']; l = [x for x in n.node_tree.links if x.to_socket == b.inputs['Base Color']]
            [n.node_tree.links.remove(x) for x in l]; g = random.Random(m).randint(13, 30); b.inputs['Base Color'].default_value = (*[(g * f / 255) ** 2.2 for f in (1.05, .96, .90)], 1); S_[m] = n
        QM.cria('qmd', S_)
    a, b = min(v[0] for v in vao_), max(v[1] for v in vao_); F = C.Malha(); T, H, N = 4.4, 3.35, 4; n = int((b - a) // 3.4); w = (b - a) / n; fr = C.lado((XF, b, 0), (0, -1), (-1, 0)); r = random.Random(6); W = {}
    F.folha('calc2', (X0 - .02, a, PISO), (XF, a, PISO), (XF, b, PISO), (X0 - .02, b, PISO)); ey = lambda y: b - y                         # ao longo da fachada
    for c in (0, 1, 3, 5): W[c] = C.vao('p_branco', w, H, (.28, w - .28, .95, 2.6), 'alu', c, barra=2)
    for f in range(N):
        for v in range(n): F.junta(W[r.choice((0, 0, 1, 3, 5))], fr @ C.desl(v * w, 0, T + f * H))
        F.junta(faixa(b - a, cor), fr @ C.desl(0, 0, T + f * H))
    lojas = C.vao('p_branco', w, T, (.28, w - .28, .75, 3.0), 'alu', 3, barra=2)
    for v in range(n):
        ym = b - (v + .5) * w
        if abs(ym) > 4.2: F.junta(lojas, fr @ C.desl(v * w, 0, 0))
    y_e = [b - v * w for v in range(n + 1) if not any(abs(b - (u + .5) * w) > 4.2 for u in (v - 1, v) if 0 <= u < n)]; e0, e1 = min(b - (v + 1) * w for v in range(n) if abs(b - (v + .5) * w) <= 4.2), max(b - v * w for v in range(n) if abs(b - (v + .5) * w) <= 4.2)
    F.folha('p_branco', (XF, e0, 3.0), (XF, e1, 3.0), (XF, e1, T), (XF, e0, T)); F.folha('esc', (XF + 2.6, e0, 0), (XF + 2.6, e1, 0), (XF + 2.6, e1, 3), (XF + 2.6, e0, 3)); F.folha('calc2', (XF, e0, PISO), (XF + 2.6, e0, PISO), (XF + 2.6, e1, PISO), (XF, e1, PISO)); F.folha('laje', (XF, e0, 3), (XF, e1, 3), (XF + 2.6, e1, 3), (XF + 2.6, e0, 3))
    for y in (e0, e1): F.folha('p_branco', (XF, y, 0), (XF + 2.6, y, 0), (XF + 2.6, y, 3), (XF, y, 3))
    nv = 6; lv = (e1 - e0) / nv
    for i in range(nv): F.caixa('vid', (XF + .12, e0 + (i + .5) * lv, 1.55), (.02, lv - .06, 2.8)); F.caixa('alu', (XF + .12, e0 + i * lv, 1.55), (.06, .06, 2.9)); F.caixa('fx', (XF + .10, e0 + (i + .5) * lv, 1.25), (.004, lv - .1, .06))
    F.caixa('alu', (XF + .12, (e0 + e1) / 2, 2.92), (.08, e1 - e0, .16))
    alto = T + N * H; F.caixa('p_branco', (XF + .1, (a + b) / 2, alto + .5), (.24, b - a, 1.0)); F.folha('laje', (XF, a, alto), (XF + 14, a, alto), (XF + 14, b, alto), (XF, b, alto)); [F.folha('p_branco', (XF, y, 0), (XF + 14, y, 0), (XF + 14, y, alto + 1), (XF, y, alto + 1)) for y in (a, b)]
    F.caixa(cor, (XF - .28, e0 - .55, alto / 2 + .8), (.56, 1.1, alto + 1.6)); az = K.cor('hosp_azul', (24, 84, 150), .4); br = K.cor('hosp_branco', (240, 242, 242), .45); vm = K.cor('hosp_verm', (190, 34, 34), .45)
    # marquise sobre a entrada, com o letreiro
    ym = (e0 + e1) / 2; lm = e1 - e0 + 1.4; q.caixa('marquise', (XF - 2.5, ym, 3.42), (5.0, lm, .16), br, bisel=.02); q.caixa('testeira', (XF - 5.02, ym, 3.52), (.10, lm + .06, .96), az, bisel=.01); letreiro(nome, (XF - 5.09, ym, 3.19), .68, br, esp=1.18)
    for y in (ym - lm / 2 + .7, ym + lm / 2 - .7): q.torno('coluna', [(.13, 0), (.13, 3.2)], br, 28, (XF - 4.5, y, PISO))
    q.caixa('totem', (X0 + .9, -9.4, PISO + 1.7), (.26, 1.5, 3.4), az, bisel=.02); letreiro('H', (X0 + .75, -9.4, PISO + 2.1), .95, br, fundo=.02); letreiro('PRONTO-SOCORRO', (X0 + .75, -9.4, PISO + 1.55), .15, br, fundo=.01); letreiro('ENTRADA', (X0 + .75, -9.4, PISO + 1.25), .15, br, fundo=.01)
    letreiro('H', (XF - .60, e0 - .55, alto - .4), .8, br, fundo=.03)
    # canteiros baixos dos dois lados da entrada
    G = C.Malha(); rr = np.random.default_rng(4)
    for y_a, y_b in ((MURO[1] - 1.1, b - 1.2), (a + 1.2, -MURO[1] - .2)):
        x0, x1 = MURO[0] - .16, XF - .9; [q.caixa('mureta', c, t, D.materials['calcada_conc'] if 'calcada_conc' in D.materials else K.cor('calcada_conc', (186, 184, 176), .8), bisel=.012) for c, t in (((x0 + .16, (y_a + y_b) / 2, PISO + .21), (.32, y_b - y_a, .42)), ((x1, (y_a + y_b) / 2, PISO + .21), (.2, y_b - y_a, .42)), (((x0 + x1) / 2, y_a + .1, PISO + .205), (x1 - x0, .2, .41)), (((x0 + x1) / 2, y_b - .1, PISO + .205), (x1 - x0, .2, .41)))]; F.folha('terra', (x0 + .3, y_a + .1, PISO + .34), (x1, y_a + .1, PISO + .34), (x1, y_b - .1, PISO + .34), (x0 + .3, y_b - .1, PISO + .34))
        m = 900; C.capim(G, np.stack([rr.uniform(x0 + .5, x1 - .2, m), rr.uniform(y_a + .3, y_b - .3, m), np.full(m, PISO + .33)], 1), rr, alto=(.18, .55), folhas=12)
    F.cria('hosp', {**M}); G.cria('hosp_mato', {**{'mato1': K.cor('mato_h1', (74, 104, 42), .8), 'mato2': K.cor('mato_h2', (104, 120, 58), .8)}})
    if expo is not None: s['expo'] = expo
    return s, M, dict(ent=(e0, e1), fachada=(a, b), alto=alto)
def faixa(w, cor):
    F = C.Malha(); F.caixa(cor, (w / 2, -.05, .28), (w, .10, .56), ('y1',)); return F
@E.cena('hf', 6)
def hf(cache):
    """provas da frente do hospital"""
    s, M, I = hospital_frente('madrugada', perto=0, abandono=.5); s.frame_start, s.frame_end = 0, 5; print('HOSP', I)
    for f, (p, a, l) in enumerate((((-5.5, 0, 1.6), (13, 1, 2.6), 26), ((4, -12, 1.5), (15, 4, 2.4), 28), ((9.5, 3.0, 1.4), (13.6, 6.4, .9), 34), ((-8, -16, 6), (15, 2, 7), 24), ((11, -4, 1.5), (14, 6, 1.2), 30), ((0, -40, 2), (4, 0, 4), 30))): p, a = Vector(p), Vector(a); E.cam(f, p, a, l, (a - p).length, 9)
import math as _m, atuar, roupas
from poses import *
from cenas_cidade import qs, voo, menino, mira, chave
from cenas_mercado import caras, suave
from cenas_telhado import sentado_t, maos_colo
from cenas_onca import Lanterna, np3
import veiculos as W
import cenas_gente as CG
V = lambda *a: Vector(a); curva = atuar.curva; PAR = (4.6, -2.2); ELA = (13.60, 6.35); GE = -62                 # onde ele para a bicicleta; onde ela senta e para onde olha
MOST = E.AQUI + '/tex/moletom_mostarda.png' if hasattr(E, 'AQUI') else C.T + 'moletom_mostarda.png'
def desce(dz):
    """abaixa o cenário inteiro: a calçada vira o z = 0 dos atores"""
    bpy.context.view_layer.update(); M_ = Matrix.Translation((0, 0, -dz))
    for o in list(D.objects):
        if o.parent is None and o.type != 'CAMERA': o.matrix_world = M_ @ o.matrix_world
    bpy.context.view_layer.update()
def manha(N, expo=.55, sol=5.5, **k):
    """sol nascendo no fim da avenida"""
    s, M, I = hospital_frente('madrugada', perto=0, abandono=.5, **k); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = expo; E.AJUSTE[2:6] = [.0016, .92, .70, .52]
    for o in D.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy = sol; o.data.color = (1, .70, .44); o.rotation_euler = V(.16, -.94, -.20).to_track_quat('-Z', 'Y').to_euler()
    return s, M, I
def moca(pos, giro, sentado=True):
    A, L = CG.nina(pos, giro); roupas.moletom(A, (*pos, 0), giro, sentado=sentado)['camisa'] = C.T + 'moletom_mostarda.png'; return A, L
def outra(pos, giro, z=0):
    """a mesma pessoa como figurante (quando o ator de cinema da cena é ele)"""
    g = K.Gente('mae_au', (*pos, z), giro, 1.56, dict(roupa=(.62, .72, 1.05, .8))); roupas.moletom_gente(g, C.T + 'moletom_mostarda.png'); return g
def lanterna_colo(N, L, aperta=None):
    return Lanterna(N, lambda t: L(.36, -.02, .70), lambda t: L(.72, .12, 1.7), lambda t: 1, 60, 30, nome='lant_ela')
def ela_sentada(A, L, t, lan, frente=16, baixa=4, vira=0, **k):
    r = sentado_t(A, L, t, frente=frente, baixa=baixa, vira=vira, ritmo=3.2, resp=1.3, **k); c = np3(lan.c(t)); d = un(np3(lan.alvo(t)) - c); x = un(L.F * .82 + L.E * .57); x = un(x - d * (x @ d)); pa = np.cross(d, x); A.braco('r', c - x * .082 - pa * .030, un(-L.E * .6 - Z - L.F * .3), x, pa, pose='segura', ombro=-1); maos_colo(A, L, r, t, so='l'); return r
@E.cena('m2', qs('m2'))
def m2(cache):
    """os dois nas pontas do quadro; a bicicleta para e ninguém se mexe"""
    N = qs('m2'); T = N / 24; s, M, I = manha(N); d = 7.4; t1 = 2.7; an = [(t, d * (1 - (1 - min(1, t / t1)) ** 1.8)) for t in np.linspace(0, T, 60)]
    A, v = menino('Bicicleta', [(PAR[0] - .1, PAR[1] - d - 4), (PAR[0], PAR[1] - d), PAR], [(t, x + 4) for t, x in an], N, capacete=True, mochila=True, K=dict(olha=[(0, 0), (1.2, 0), (2.4, -44)], baixa=[(0, 0), (2.4, -2)])); po0 = v.pose; ap = suave([(1.9, 0), (2.7, 1)])
    def pose(A, t):
        po0(A, t); k = ap(t)
        if k > 0: _, p, g = v.onde(t); L = Lugar(tuple(p), g); a = A.P('foot_r'); b = np.array(L(.02, -.33, .085)); A.perna('r', a + (b - a) * k, un(L.F - L.E * .35), un(L.F - L.E * .25))
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); mira(A, v, N, [(0, None), (1.0, (ELA[0], ELA[1], 1.1))]); A.ligar(); W.passageira(v, N)
    g = outra(ELA, GE, PISO); L = Lugar(ELA, GE); lan = Lanterna(N, lambda t: L(.33, -.05, .80), lambda t: L(1.3, -.12, .2), lambda t: 1, 60, 30)
    def pl(t):
        u = chave([(1.2, 0), (2.2, 1)], t); g.sentado(t, (*ELA, PISO + .53), GE, frente=22 - 14 * u, cabeca=(20 - 24 * u, 14 * u, 0), vivo=.5); c = np.array(L(.33, -.05, .80)); g.braco('r', c + un(-L.F) * .06 + Z * .03, un(-L.E * .8 - Z * .6), un(L.F + L.E * .3 - Z * .2), un(-Z + L.E * .3), 'segura'); g.braco('l', np.array(L(.30, .12, .80)), un(L.E * .8 - Z * .6), un(L.F - L.E * .5 - Z * .2), -Z, 'solta')
    g.gravar(0, N - 1, pl); voo(N, [(0, (-2.9, .35, 1.55)), (T, (-2.4, .40, 1.55))], [(0, (9, .45, 1.70)), (T, (9, .55, 1.70))], [(0, 28), (T, 30)], 6, lambda t: V(8, 0, 1.3))
@E.cena('m3a', 48)
def m3a(cache):
    """o rosto dele: dois meses sem ver gente"""
    N = 48; T = 2.0; s, M, I = manha(N, .55); A, v = menino('Bicicleta', [(PAR[0] - .1, PAR[1] - 11), PAR], [(0, 11 + .0), (T, 11.0)], N, capacete=True, mochila=True, K=dict(olha=[(0, -40)], baixa=[(0, -2)])); mira(A, v, N, [(0, (ELA[0], ELA[1], 1.1))]); caras(A, sobe=[(0, .5), (1.4, .95)], boca=[(0, .02), (1.5, .07)], junta=[(0, .2)]); A.ligar(); W.passageira(v, N); _, p, g = v.onde(1); o = V(p[0] + .02, p[1] + .20, 1.30); K.luz('rosto', 'area', o + V(1.6, .9, .6), 14, (1, .84, .68), o, .7, reflete=False); voo(N, [(0, tuple(o + V(1.02, .92, .06))), (T, tuple(o + V(.92, .84, .05)))], [(0, tuple(o))] * 2, 50, 2.8, lambda t: o)
@E.cena('m3b', qs('m3') - 48)
def m3b(cache):
    """a mão dela aperta a lanterna"""
    N = qs('m3') - 48; T = N / 24; s, M, I = manha(N, .5); desce(PISO); A, L = moca(ELA, GE); lan = lanterna_colo(N, L); sq = lambda t: chave([(.5, 0), (.9, 1), (1.5, .8)], t)
    A.gravar(0, N - 1, lambda t: (ela_sentada(A, L, t, lan, frente=16), A.anda('hand_r', np.array([0, 0, .002 * math.sin(t * 31) * sq(t)]))) and None, pre=0, segura=0); A.olhar(0, V(PAR[0], PAR[1], 1.2)); A.ligar(); c = V(*L(.34, -.04, .68)); K.luz('mao', 'area', c + V(-.8, -.3, .9), 5, (1, .86, .70), c, .5, reflete=False); voo(N, [(0, tuple(V(*L(1.10, -.50, 1.00)))), (T, tuple(V(*L(1.00, -.44, .95))))], [(0, tuple(c))] * 2, 48, 2.8, lambda t: c)
def conversa(N, bocas, expo=.5, sobe=((0, .4),), junta=((0, .1),), pisca=None, baixa=0):
    s, M, I = manha(N, expo); desce(PISO); A, L = moca(ELA, GE); lan = lanterna_colo(N, L); pose = lambda A, t: ela_sentada(A, L, t, lan, frente=15, baixa=baixa, vira=15); A.gravar(0, N - 1, lambda t: pose(A, t) and None, pre=0, segura=0); A.olhar(0, V(PAR[0], PAR[1], 1.15)); caras(A, boca=list(bocas), sobe=list(sobe), junta=list(junta)); A.estado(0, .5, .1); atuar.piscadas(A, 0, N - 1, semente=N); A.ligar(); o = V(*olhos(A, L, lambda A, t: ela_sentada(A, L, t, lan, frente=15, baixa=baixa, vira=15), 1)); K.luz('rosto', 'area', o + V(-1.5, -.5, .5), 13, (1, .84, .68), o, .7, reflete=False); return A, L, o
@E.cena('m4', qs('m4'))
def m4(cache):
    """abre a boca, a voz falha, tenta de novo"""
    N = qs('m4'); T = N / 24; A, L, o = conversa(N, [(0, .02), (.7, .05), (1.0, .32), (1.35, .30), (1.6, .03), (2.7, .04), (3.0, .26), (3.4, .12), (T, .2)], sobe=[(0, .3), (1.0, .7), (1.7, .4), (3.0, .8)]); voo(N, [(0, tuple(V(*L(1.45, -.30, o.z + .02)))), (T, tuple(V(*L(1.08, -.24, o.z + .01))))], [(0, tuple(o - V(0, 0, .13))), (T, tuple(o - V(0, 0, .07)))], 44, 2.8, lambda t: o)
@E.cena('m5', qs('m5'))
def m5(cache):
    """a pergunta, e três segundos de silêncio"""
    N = qs('m5'); T = N / 24; fa = [(0, .04)]
    for i, (t, a) in enumerate(((.15, .26), (.3, .08), (.5, .22), (.68, .10), (.95, .20), (1.2, .03), (1.45, .24), (1.62, .08), (1.8, .20), (2.0, .10), (2.2, .26), (2.4, .10), (2.6, .16), (2.8, .03), (4.6, .05))): fa.append((t, a))
    A, L, o = conversa(N, fa, sobe=[(0, .5), (2.4, .8), (4, .95)]); voo(N, [(0, tuple(V(*L(.80, -.20, o.z + .01)))), (T, tuple(V(*L(.70, -.17, o.z + .01))))], [(0, tuple(o - V(0, 0, .035)))] * 2, 48, 2.4, lambda t: o)
@E.cena('k2', qs('k2'))
def k2(cache):
    """o hospital dele continua lá; uma quadra adiante, a rua queimada"""
    N = qs('k2'); T = N / 24; s, M, I = hospital_frente('tarde', nome='HOSPITAL HRYZ', perto=0, abandono=.5, queimado=33); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .45; E.AJUSTE[2:6] = [.0004, .5, .42, .36]; voo(N, [(0, (-3.0, -7, 1.7)), (T, (-2.6, -3.6, 1.8))], [(0, (4.6, 26, 6.4)), (T, (4.4, 28, 6.6))], [(0, 23), (T, 24)], 8, lambda t: V(10, 10, 4))
