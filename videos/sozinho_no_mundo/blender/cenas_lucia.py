"""O QUE ACONTECEU (k5 a k15): a sala dos despertadores, o crachá, o caderno e os seis dias da enfermeira Lúcia (sempre de costas ou contra a luz)"""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, atuar, roupas
from poses import *
from cenas_dia1 import chaves
from cenas_cidade import qs, chave, voo
from cenas_mercado import caras, suave
from cenas_hospital import hospital, pijama, recostado, leito, LEITO, BOLSA, TOPO
from cenas_acorda import deitado, fecha
from cenas_bib import dedo
from cenas_telhado import sentado_t
from cenas_chao import garrafa, GAR
from cenas_predio import corredor
from lucia import *
D = bpy.data; V = lambda *a: Vector(a); curva = atuar.curva
CADERNO = .018; FOLHEIA = dict(index=(8, 14, 8), middle=(4, 10, 7), ring=(4, 10, 7), pinky=(5, 10, 7), polegar=.35)   # indicador na beira da folha, os outros acompanham abertos
POUSA = dict(index=(3, 9, 6), middle=(4, 10, 6), ring=(6, 11, 7), pinky=(8, 12, 7), polegar=.22)                      # mão aberta, deitada no papel
MESA = .7525; SENTA = (0.0, -.56)
def leitor(N, pose, olha, cansa=.1, sent=True):
    """ele sentado à mesa da copa, de moletom"""
    L = Lugar(SENTA, 180); A = E.ator((*L.pos, 0), 180); pijama(); roupas.moletom(A, (*L.pos, 0), 180, sentado=sent); A.gravar(0, N - 1, lambda t: pose(A, L, t), pre=0, segura=0); A.estado(0, cansa, .1); [A.olhar(f, V(*p)) for f, p in olha]; return A, L
def na_mesa(A, L, t, so=None, frente=13, baixa=24, **k):
    r = sentado_t(A, L, t, frente=frente, baixa=baixa, resp=1.1, ritmo=3.4, **k)
    for l, e in LADOS:
        if so and l != so: continue
        M0, sobe = A.M.copy(), 0
        for _ in range(3):                                                                # a ponta de cada dedo descansa em cima do papel ou da mesa, nunca dentro
            A.M = M0.copy(); A.braco(l, L(.335 + .01 * e, e * (.27 if e > 0 else .205), MESA + .041 + sobe), un(L.E * e * .9 - Z * .5 - L.F * .2), un(L.F * .55 - L.E * e * .75), -Z, pose=POUSA, ombro=6 + r)
            sobe += max(MESA + (CADERNO if e < 0 else 0) + .007 - (A.P(f'{d}_03_{l}') + un(A.P(f'{d}_03_{l}') - A.P(f'{d}_02_{l}')) * .017)[2] for d in ('index', 'middle', 'ring', 'pinky'))
    return r
def abre_caderno(loc, giro, N, t0, t1, folha=0):
    """a capa se abre: até lá só existe a metade da direita"""
    r, ex = caderno(loc, giro, folha, vira=folha); W, H = .155, .212; cp = K.cor('capa_cad', (32, 74, 112), .55); f0 = int(t0 * 24)
    for o in list(r.children):
        n = o.name.split('.')[0]
        if n == 'capa_c': o.hide_render = True
        if n == 'pag_e' or (n == 'miolo' and o.location.x < 0): o.hide_render = True
    for o in list(ex.children): o.hide_render = True
    q.PAI[0] = r; q.caixa('capa_d', (W * .5 + .002, 0, .0015), (W + .006, H + .008, .003), cp); q.PAI[0] = ex; q.caixa('capa_e', (W * .5 + .002, 0, .0245), (W + .006, H + .008, .0026), cp); K.quadro('guarda', W, H, K.cor('miolo', (236, 230, 212), .85), (W * .5 + .002, 0, .0230), (90, 0, 0)); K.quadro('etiqueta', .07, .035, K.cor('etiq', (238, 236, 226), .8), (W * .5, .05, .0262), (-90, 0, 0)); q.PAI[0] = None; ex.location.z = .0
    ab = suave([(t0, 0), (t1, 1)])
    for f in range(N): ex.rotation_euler = (0, -math.pi * ab(f / 24) * .985, 0); ex.location = (0, 0, .0285 * ab(f / 24)); ex.keyframe_insert('rotation_euler', frame=f); ex.keyframe_insert('location', frame=f)
    return r, ab
def vira_mao(A, L, l, c, ang, w, alto=.012):
    """a mão pega a beira da folha: c = lombada, ang = 0 (direita) a pi (esquerda)"""
    p = np.array(c) + np.array([math.cos(ang) * .150, -.055, alto + math.sin(ang) * .150]) + np.array([math.sin(ang), 0, -math.cos(ang)]) * .034 * math.sin(ang); dedo(A, L, l, p + Z * .004, un(np.array([-.45, .82, -.20])), un(np.array([-.30, -.2, -.93])), w=w, ombro=4, pose=FOLHEIA)
# ---------------------------------------------------------------- hoje: a sala
@E.cena('k5', qs('k5'))
def k5(cache):
    """entra devagar pela porta: trinta despertadores, todos parados e todos virados para quem chega"""
    N = qs('k5'); T = N / 24; s = sala(); s.frame_start, s.frame_end = 0, N - 1; voo(N, [(0, (.02, -3.25, 1.42)), (T, (-.05, -1.30, 1.22))], [(0, (0, .6, 1.02)), (T, (-.18, .7, .84))], [(0, 21), (T, 24)], 5, lambda t: V(0, .1, .9))
@E.cena('k6', qs('k6'))
def k6(cache):
    """o crachá; o dedo dele encosta no L"""
    N = qs('k6'); T = N / 24; s = sala(cadeira=None); s.frame_start, s.frame_end = 0, N - 1; c = V(.02, -.10, MESA); cracha(tuple(c), 6); caderno_f = abre_caderno((.235, -.08, MESA), -7, N, 90, 91); w = suave([(3.1, 0), (4.3, 1)]); AL = np.array([c.x - .020, c.y - .010, MESA + .003]); L = Lugar((.27, -.56), 176)
    def pose(A, t):
        r = corpo(A, L, t, .700, frente=24 + 5 * w(t), baixa=26, vira=2, resp=1.1); pes_em_pe(A, L, abre=.11); A.solto('l', abre=12, frente=16, dobra=30, afasta=5); A.solto('r', abre=11, frente=22, dobra=60, afasta=4); w(t) > 0 and dedo(A, L, 'r', AL + np.array([.12, -.08, .09]) * (1 - w(t)), un(np.array([-.72, .52, -.42])), un(np.array([-.25, -.35, -.9])), w=w(t))
    A = E.ator((*L.pos, 0), 180); pijama(); roupas.moletom(A, (*L.pos, 0), 180); A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, c); A.ligar()
    K.luz('mesa_l', 'area', (-.7, -.2, 1.6), 4, (.95, .97, 1), tuple(c), .5, reflete=False); voo(N, [(0, (-.10, -.42, MESA + .33)), (T, (-.10, -.32, MESA + .27))], [(0, (.05, -.09, MESA)), (T, (.018, -.105, MESA))], [(0, 45), (T, 58)], 3.2, lambda t: c)
@E.cena('k7', qs('k7'))
def k7(cache):
    """senta e abre o caderno: por cima do ombro"""
    N = qs('k7'); T = N / 24; s = sala(cadeira=SENTA); s.frame_start, s.frame_end = 0, N - 1; C = (.02, -.115, MESA); cracha((-.26, -.06, MESA), 10); r, ab = abre_caderno(C, 0, N, 1.75, 2.75); w = suave([(.6, 0), (1.5, 1), (2.15, 1), (2.75, 0)])
    def pose(A, L, t): na_mesa(A, L, t, frente=15, baixa=22 + 5 * ab(t)); w(t) > 0 and vira_mao(A, L, 'r', C, math.pi * ab(t) * .97, w(t), .034)
    A, L = leitor(N, pose, [(0, V(*C))]); A.ligar(); K.luz('mesa_l', 'area', (-.9, .1, 1.7), 5, (.95, .97, 1), C, .5, reflete=False)
    voo(N, [(0, (.66, -.92, 1.50)), (T, (.58, -.84, 1.46))], [(0, (.02, -.10, .80)), (T, (.02, -.10, .80))], [(0, 34), (T, 37)], 4, lambda t: V(*C))
# ---------------------------------------------------------------- o caderno: dia por dia
@E.cena('k8', qs('k8'))
def k8(cache):
    """primeiro dia: todos saem depressa na direção da câmera, ela anda contra eles e fica"""
    N = qs('k8'); T = N / 24; s = corredor(abertas=(3, 6)); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .15; K.luz('fundo', 'area', (8.5, 0, 1.7), 260, (.92, .96, 1), (0, 0, 1), 2.2, 2.0, reflete=False); K.luz('lado', 'area', (-1.2, 1.0, 2.4), 7, (.88, .95, 1), (.4, 0, 1.1), .8, reflete=False)
    g = lucia((-1.6, .05), 90, N); P = [(-1.55, .02), (.6, .0), (2.2, .06)]; vai = suave([(0, 0), (4.6, 2.05), (5.3, 2.18), (T, 2.18)])
    def pl(t):
        d = vai(t); anda(g, d, P, 1.0, .52, frente=4, cabeca=(6, 20 * chave([(5.3, 0), (6.2, 1)], t), 0))
        if t > 5.1: k = chave([(5.1, 0), (5.7, 1)], t); [g.solto(l, abre=9, frente=4, dobra=18, afasta=4) for l in 'lr'] if k > .5 else None
    g.gravar(0, N - 1, pl)
    G = [('maratonista', 1.80, dict(roupa=(.55, .60, .75, .9)), [(4.6, .62), (-1.0, .60), (-6, .55)], 1.45, 0), ('professora', 1.63, dict(roupa=(.9, .86, .8, .9)), [(6.2, -.62), (.4, -.66), (-6, -.6)], 1.55, .2), ('visitante_b', 1.66, dict(roupa=(.5, .42, .45, .9)), [(8.4, .55), (1.0, .66), (-6, .6)], 1.6, 0), ('marido_mi', 1.76, dict(roupa=(.45, .5, .55, .9)), [(9.8, -.40), (2.0, -.62), (-6, -.6)], 1.7, .3)]
    for a, h, c, p, v, t0 in G: x = K.Gente(a, (*p[0], 0), -90, h, c); x.gravar(0, N - 1, lambda t, x=x, p=p, v=v, t0=t0: anda(x, t + t0, p, v, .68, frente=7, braco=1.25))
    voo(N, [(0, (-4.0, .16, 1.36)), (T, (-2.35, .10, 1.42))], [(0, (0, .02, 1.22)), (T, (.8, .02, 1.28))], [(0, 38), (T, 42)], 1.8, lambda t: V(-1.6 + vai(t), 0, 1.3))
@E.cena('k9', qs('k9'))
def k9(cache):
    """segundo dia: ela segura a mão de quem não deu para salvar; as telas apagam uma a uma"""
    N = qs('k9'); T = N / 24; pose = lambda A, L, t: recostado(A, L, t, 0, resp=.6); s, A, L = deitado(cache, 'k9', N, pose, 1.95, 'noite', ventilador=False); fecha(A, cache, 'k9', pose, L, N); ap = [2.05, 3.7, 5.3]; cx = K.cor('maq', (206, 210, 208), .5)
    for i, (x, h) in enumerate(((-1.75, 1.02), (-.95, 1.16), (-.15, 1.05))):
        q.caixa('maquina', (x, 1.42, h / 2), (.40, .34, h), cx, bisel=.02); q.caixa('monitor', (x, 1.36, h + .17), (.44, .12, .33), cx, bisel=.02); q.caixa('vidro_m', (x, 1.297, h + .17), (.39, .006, .27), K.cor('vidro_m', (8, 12, 14), .1), bisel=0); P = []
        for k in range(60): u = k / 59; b = (u * 3 + i * .3) % 1; P.append((x - .17 + .34 * u, 1.291, h + .19 + (.07 * math.exp(-((b - .5) / .035) ** 2) - .025 * math.exp(-((b - .58) / .03) ** 2)))); 
        tl = q.tubo('tela_ecg', P, .0028, q.emissor('tela_ecg%d' % i, ((90, 255, 150), (120, 220, 255), (255, 214, 110))[i], 5)); t2 = q.caixa('tela_n', (x + .10, 1.291, h + .10), (.10, .003, .035), D.materials['tela_ecg%d' % i], bisel=0); fq = int(ap[i] * 24); lz = K.luz('luz_maq%d' % i, 'area', (x, 1.20, h + .17), 1.7, ((.4, 1, .6), (.5, .85, 1), (1, .84, .45))[i], (x, -1, .7), .36, .25, reflete=False); K.energia(lz, [(0, 1.7), (fq - 4, 1.7), (fq - 3, .4), (fq - 1, 1.4), (fq, 0), (N, 0)])
        for o in (tl, t2): K.some(o, [(0, 1), (fq - 3, 0), (fq - 2, 1), (fq, 0)])
    q.caixa('banco_v', (.72, .86, .30), (.34, .34, .60), cx, bisel=.02); ch = vela((.72, .86, .60)); lv = K.luz('luz_vela', 'ponto', (.72, .84, .80), 15, (1, .66, .34), raio=.03, reflete=False); tremula(ch, lv, N); K.luz('contra', 'area', (.4, 1.9, 2.3), 5, (.45, .62, 1), (.9, -.5, .9), 1.0, reflete=False)
    K.modelo('painted_wooden_chair_01', (.98, -.90, 0), 180); g = lucia((.98, -.90), 180, N); r_ = lambda t: .006 * math.sin(t * 1.5)
    def pl(t):
        k = chave([(5.0, 0), (6.8, 1)], t); g.sentado(t, (.98, -.90, .46), 180, frente=20 + 9 * k, cabeca=(18 + 12 * k, 8, 0), vivo=.7)
        m = np.array([1.16, -.235, TOPO + .075 + r_(t) * .3]); g.braco('r', m, un(np.array([.8, -.3, -.6])), un(np.array([-.25, .9, -.1])), un(np.array([0, .1, -1.0])), 'segura' if False else dict(index=(20, 26, 14), middle=(22, 28, 14), ring=(24, 30, 16), pinky=(26, 32, 18), polegar=.4)); g.braco('l', m + np.array([-.13, -.02, .012]), un(np.array([-.85, -.3, -.5])), un(np.array([.45, .85, -.1])), un(np.array([.15, .1, -1.0])), dict(index=(14, 20, 12), middle=(16, 22, 12), ring=(18, 24, 12), pinky=(20, 26, 14), polegar=.3))
    g.gravar(0, N - 1, pl); voo(N, [(0, (1.78, -1.02, 1.36)), (T, (1.70, -.86, 1.26))], [(0, (.30, .60, .92)), (3.5, (.42, .42, .90)), (T, (.92, -.06, .82))], [(0, 25), (T, 33)], 3.0, lambda t: V(1.1, -.24, .85))
@E.cena('k10', qs('k10'))
def k10(cache):
    """terceiro dia: por trás dela, ele respira sozinho; depois o rosto dele, e a pálpebra treme"""
    N = qs('k10'); T = N / 24; c1 = int(6.15 * 24); E.CORTES.append(c1); pose = lambda A, L, t: recostado(A, L, t, 0, resp=1.5); s, A, L = deitado(cache, 'k10', N, pose, .30, ventilador=False); chaves(A, 'pisca', [(0, 1), (11.3, 1), (11.42, .86), (11.55, 1), (11.75, .90), (11.9, 1), (T, 1)]); caras(A, junta=[(0, 0)], boca=[(0, .05)]); fecha(A, cache, 'k10', pose, L, N)
    g = lucia((-.02, -.52), 74, N)
    def pl(t): k = chave([(2.8, 0), (4.6, 1)], t); g.em_pe(t, (-.02, -.52), 74, frente=3 + 5 * k, cabeca=(12 + 6 * k, -4, 4 * k)); g.solto('l', abre=9, frente=8, dobra=26, afasta=4); g.solto('r', abre=9, frente=16, dobra=74, afasta=3)
    g.gravar(0, N - 1, pl)
    for f in range(N):
        t = f / 24
        if f < c1: k = f / c1; p = V(-1.30 + .14 * k, -.98 + .05 * k, 1.60); E.cam(f, p, V(1.10, .02, .98), 30 + 2 * k, (V(1.55, 0, 1.05) - p).length, 3.2)
        else: k = (f - c1) / (N - c1); o = V(*olhos(A, L, lambda A, t: pose(A, L, t), t)); p = V(1.02 + .06 * k, -.86 + .10 * k, 1.42); E.cam(f, p, o + V(-.06, 0, -.07 + .04 * k), 48 + 12 * k, (o - p).length, 2.4)
@E.cena('k11', qs('k11'))
def k11(cache):
    """quarto dia: ela dá corda em um por um; toca, e ela desce correndo"""
    N = qs('k11'); T = N / 24; c1 = int(4.75 * 24); E.CORTES.append(c1); s = sala(cadeira=None, expo=.05); s.frame_start, s.frame_end = 0, N - 1
    for o in D.objects:
        if o.name.startswith('eixo_m') and hash(o.name) % 1 == 0: a0 = o.rotation_euler.y; [setattr(o, 'rotation_euler', (0, a0 + f / 24 * .006, 0)) or o.keyframe_insert('rotation_euler', frame=f) for f in (0, N)]
    g = lucia((-1.42, -.05), -90, N); tq = suave([(0, 0), (1.5, 0), (2.1, .42), (3.6, .42), (4.2, .84)])
    def pl(t):
        y = -.05 + tq(t); mv = abs(tq(t + .05) - tq(t - .05)) > .01; g.em_pe(t, (-1.42, y), -90, frente=15, cabeca=(20, 4, 0), afasta=.12 if mv else .09); c = np.array([-1.80, y + .02, 1.02]); a = t * 9 * (not mv)
        g.braco('r', c + np.array([.05, .06, .01 + .006 * math.sin(a)]), un(np.array([.5, .8, -.5])), un(np.array([-.9, -.35, .1])), un(np.array([0, -.9, -.2 + .4 * math.sin(a)]))); g.braco('l', c + np.array([.05, -.07, -.01]), un(np.array([.5, -.8, -.5])), un(np.array([-.9, .35, .1])), un(np.array([0, .9, -.2])))
    if True: g.gravar(0, N - 1, lambda t: pl(t) if t < c1 / 24 - .001 else g.em_pe(t, (0, 40), 0))
    K.luz('contra', 'area', (-1.0, 2.2, 1.9), 34, (.90, .95, 1), (-1.5, .2, 1.1), .9, reflete=False)
    for f in range(c1): k = f / c1; p = V(-.15 + .05 * k, -1.35 + .75 * k, 1.16); E.cam(f, p, V(-1.75, .22 + .55 * k, 1.02), 30, (V(-1.8, .1 + .5 * k, 1.0) - p).length, 2.6)
    for f in range(c1, N): k = (f - c1) / (N - c1); p = V(.30 - .05 * k, .62, .93 + .02 * k); E.cam(f, p, V(.36 - .36 * k, -1.2, 1.0), 26, .42, 2.4)
    despertador(0, (.33, .22, MESA), 175, (5, 0), CORD[0], 'toca'); r = D.objects['toca']
    for f in range(c1, c1 + 26): r.rotation_euler = (0, .07 * math.sin(f * 2.7), math.radians(175) + .04 * math.sin(f * 3.9)); r.keyframe_insert('rotation_euler', frame=f)
    g2 = lucia((-.6, -.55), 0, N); g2.gravar(0, N - 1, lambda t: g2.em_pe(t, (3, 40), 0) if t < c1 / 24 - .001 else anda(g2, max(0, t - 5.35), [(-.55, -.75), (-.05, -1.5), (0, -2.4), (.2, -4.2)], 1.9, .66, frente=8, braco=1.4))
@E.cena('k12', qs('k12'))
def k12(cache):
    """quinto dia: conta histórias com as mãos, contra a luz; o dedo dele mexe e ela não vê"""
    N = qs('k12'); T = N / 24; c1 = int(4.15 * 24); E.CORTES.append(c1); mx = lambda t: chave([(4.85, 0), (5.0, 1), (5.15, .2), (5.3, .9), (5.5, 0)], t)
    def pose(A, L, t):
        recostado(A, L, t, 0, resp=1.4); k = mx(t)
        if k > .01: pr = dict(index=(14 - 24 * k, 16 - 8 * k, 8), middle=(16, 18, 9), ring=(19, 20, 10), pinky=(22, 22, 12), polegar=.3); r = 0; A.braco('l', L(.13, .275, TOPO + .040), un(L.E * .9 - L.F * .5), un(L.F - L.E * .22 - Z * .06), -Z, pose=pr, ombro=1)
    s, A, L = deitado(cache, 'k12', N, pose, .22, ventilador=False); chaves(A, 'pisca', [(0, 1)]); caras(A, junta=[(0, 0)], boca=[(0, .05)]); fecha(A, cache, 'k12', pose, L, N); K.modelo('painted_wooden_chair_01', (1.12, 1.02, 0), 0); g = lucia((1.12, 1.02), 0, N)
    def pl(t):
        a, b = math.sin(t * 2.3), math.sin(t * 1.7 + 1); g.sentado(t, (1.12, 1.02, .46), 14, frente=12 + 3 * a, cabeca=(8 + 4 * b, 10 + 5 * a, 3 * b), vivo=1); m = np.array([1.20, .62, .95]); g.braco('l', m + np.array([.13 + .04 * a, .02, -.10 + .04 * b]), un(np.array([.7, .5, -.6])), un(np.array([.1, -.7, .5 + .3 * a])), un(np.array([-.8, 0, .4]))); g.braco('r', m + np.array([-.15 - .03 * b, .02, -.10 + .04 * a]), un(np.array([-.7, .5, -.6])), un(np.array([-.1, -.7, .5 + .3 * b])), un(np.array([.8, 0, .4])))
    g.gravar(0, N - 1, pl)
    for f in range(N):
        if f < c1: k = f / c1; p = V(.42 + .08 * k, -1.62, 1.22); E.cam(f, p, V(1.32, .36, .99), 28 + 2 * k, (V(1.2, .3, 1) - p).length, 4)
        else: k = (f - c1) / (N - c1); a = V(1.18, -.28, TOPO + .05); p = V(.93, -.80, 1.02); E.cam(f, p, a, 55 + 5 * k, (a - p).length, 3.0)
@E.cena('k13', qs('k13'))
def k13(cache):
    """sexto dia, amanhecendo: troca a bolsa, deixa a água, sai pela porta; a luz fica"""
    N = qs('k13'); T = N / 24; c1 = int(5.05 * 24); E.CORTES.append(c1); s = hospital('tarde', porta=100, ventilador=False, sol=(-.55, -1, -.30), forca_sol=5); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .18; D.lights['luz_janela'].color = (1, .80, .60); [garrafa(f'gar{i}', (x, y, 0), 20 + 40 * i) for i, (x, y) in enumerate(GAR)]
    g = lucia((1.12, 1.22), 78, N); P = [(-.15, -1.10), (-.7, -1.16), (-1.45, -1.7), (-1.5, -3.4)]
    def pl(t):
        if t < c1 / 24:
            k = chave([(.3, 0), (1.5, 1), (3.9, 1), (4.7, 0)], t); aj = .012 * math.sin(t * 4.2) * k; g.em_pe(t, (1.12, 1.22), 78, frente=6 * k, cabeca=(6 - 16 * k, 0, 0)); g.solto('l', abre=9, frente=8, dobra=30, afasta=4); m = np.array([1.52, 1.10, 1.42 + aj]); b = np.array([1.36, 1.02, 1.02]); m = b + (m - b) * k; g.braco('r', m, un(np.array([.2, -.7, -.8])), un(np.array([.5, -.1, .85])), un(np.array([.75, -.3, -.3]))); g.braco('l', m + np.array([-.02, .12, -.16]), un(np.array([.1, .8, -.7])), un(np.array([.6, -.25, .75])), un(np.array([.6, -.7, 0])))
        else: anda(g, max(0, t - 6.6), P, .95, .56, frente=3)
    g.gravar(0, N - 1, pl); gx = sum(x for x, _ in GAR) / len(GAR); gy = sum(y for _, y in GAR) / len(GAR)
    for f in range(N):
        if f < c1: k = f / c1; p = V(.22 + .06 * k, .86, 1.56); E.cam(f, p, V(1.62, 1.08, 1.40 - .02 * k), 36 + 3 * k, (BOLSA - p).length, 2.8)
        else: k = (f - c1) / (N - c1); t = f / 24; p = V(gx + .62, gy - .28 + .03 * k, .30 + .06 * k); fo = chave([(6.6, 0), (7.6, 1)], t); a = V(gx, gy, .16).lerp(V(-1.0, -1.55, .72), fo); E.cam(f, p, a, 27, ((V(gx, gy, .1) - p).length) * (1 - fo) + (V(-1.4, -1.8, .9) - p).length * fo, 2.8)
@E.cena('k14', qs('k14'))
def k14(cache):
    """vira a folha: em branco"""
    N = qs('k14'); T = N / 24; s = sala(cadeira=SENTA); s.frame_start, s.frame_end = 0, N - 1; C = (.02, -.115, MESA); r, ex = caderno(C, 0, 2, vira=3); ab = suave([(.5, 0), (1.35, 1)]); w = suave([(-.1, 0), (.35, 1), (.88, 1), (1.45, 0)])
    for f in range(N): ex.rotation_euler = (0, -math.pi * ab(f / 24) * .99, 0); ex.location = (0, 0, .0006 + .0345 * ab(f / 24)); ex.keyframe_insert('rotation_euler', frame=f); ex.keyframe_insert('location', frame=f)
    def pose(A, L, t): na_mesa(A, L, t, frente=15, baixa=26); w(t) > 0 and vira_mao(A, L, 'r', C, math.pi * ab(t) * .97, w(t), .014)
    A, L = leitor(N, pose, [(0, V(*C))]); A.ligar(); K.luz('mesa_l', 'area', (-.9, .1, 1.7), 5, (.95, .97, 1), C, .5, reflete=False)
    voo(N, [(0, (.30, -.42, 1.24)), (T, (.24, -.38, 1.18))], [(0, (.02, -.10, MESA)), (T, (.02, -.10, MESA))], [(0, 38), (T, 40)], 4, lambda t: V(*C))
@E.cena('k15', qs('k15'))
def k15(cache):
    """ele entende: os olhos sobem para o despertador; era o dela"""
    N = qs('k15'); T = N / 24; c1, c2 = int(4.55 * 24), int(6.75 * 24); E.CORTES.extend([c1, c2]); s = sala(cadeira=SENTA); s.frame_start, s.frame_end = 0, N - 1; C = (.02, -.115, MESA); caderno(C, 0, 3); DE = V(-.42, .16, MESA); despertador(0, tuple(DE), 24, (6, 47), CORD[0], 'dela'); up = suave([(2.3, 0), (3.1, 1), (6.8, 1), (7.7, 0)])
    def pose(A, L, t): na_mesa(A, L, t, frente=14, baixa=25 - 17 * up(t), vira=-3 + 13 * up(t) if False else 15 * up(t))
    A, L = leitor(N, pose, [(0, V(*C)), (54, V(*C)), (66, DE + V(0, 0, .07)), (c2, DE + V(0, 0, .07)), (c2 + 20, V(*C))]); caras(A, sobe=[(0, .2), (2.4, .3), (3.4, .9), (T, .8)], boca=[(0, .05), (3, .06), (3.7, .22), (6.8, .16), (8.4, .05)], sorriso=[(0, 0)]); atuar.piscadas(A, 0, N - 1, semente=5); A.ligar(); K.luz('mesa_l', 'area', (-.9, .1, 1.7), 6, (.95, .97, 1), (0, -.4, 1.1), .5, reflete=False)
    for f in range(N):
        t = f / 24; o = V(*olhos(A, L, lambda A, t: pose(A, L, t), t))
        if f < c1 or f >= c2: k = f / N; p = V(-.60 + .06 * k, .44 - .10 * k, 1.10); E.cam(f, p, o + V(.02, 0, -.05), 48 + 8 * k, (o - p).length, 2.6)
        else: k = (f - c1) / (c2 - c1); a = DE + V(0, 0, .072); p = a + V(.02, -.42 + .08 * k, .05); E.cam(f, p, a, 60, (a - p).length - .02, 3)
