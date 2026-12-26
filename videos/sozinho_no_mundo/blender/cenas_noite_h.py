"""PARTE 3: a noite no hospital (c4 a c12) e, no fim do filme, o quarto de novo"""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, atuar
from poses import *
from captura import mistura
from cenas_dia1 import chaves
from cenas_chao import pano
from cenas_hospital import hospital, pijama, TX, BOLSA, recostado, LEITO, PX0, PX1
from cenas_cidade import qs, chave, voo
from cenas_mercado import caras, suave
from cenas_bib import dedo
from cenas_acorda import olhos_ja
from cenas_chao import cena_chao, menino_ch, liga, descansa, copos, garrafas, nota, balanca, solta_soro, curativo, CH, ALT, NOTA, risquinhos
D = bpy.data; V = lambda *a: Vector(a); curva = atuar.curva
def luar(forca=1.0, alvo=(.7, -.9, .5)):
    """lua entrando pela janela e um azul fraco que deixa ver o rosto"""
    K.luz('lua_j', 'area', (.35, 1.9, 1.75), 26 * forca, (.50, .68, 1), alvo, 1.9, 1.2, reflete=False); K.luz('lua_e', 'area', (-.75, -1.75, 1.75), 15 * forca, (.66, .79, 1), (alvo[0] + .15, alvo[1] - .05, .75), .55, reflete=False); K.luz('lua_d', 'area', (1.95, -1.6, 2.2), 4.5 * forca, (.55, .70, 1), (alvo[0] + .15, alvo[1], .7), .8, reflete=False)
def cabecear(A, t, **k): return t
@E.cena('c4', qs('c4'))
def c4(cache):
    """a torneira: um fio, três gotas, nada"""
    N = qs('c4'); T = N / 24; s = K.novo(.10, forca=.02); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .45; az = K.foto('azulejo_h', TX + 'c_azulejo.png', .22, .5) if False else K.cor('azulejo_h', (206, 216, 216), .18, spec=.6); re = K.cor('rejunte', (150, 160, 160), .8); lo = K.cor('louca', (236, 238, 234), .10, spec=.7); cr = K.cor('cromo', (206, 210, 214), .10, 1); pr = K.cor('ralo', (30, 32, 34), .5)
    q.caixa('fundo', (0, .06, 1.0), (3, .1, 2.4), re, bisel=0); [q.caixa('az', (-1.2 + i * .153, .004, .5 + j * .153), (.150, .012, .150), az, bisel=.002) for i in range(17) for j in range(9)]
    me = [(0, .772), (.03, .772), (.14, .785), (.185, .84), (.196, .90), (.215, .905), (.222, .895), (.215, .84), (.17, .765), (.06, .735), (0, .735)]; o = q.torno('pia', me, lo, 72, (0, -.23, 0)); q.caixa('pia_t', (0, -.035, .885), (.46, .10, .05), lo, bisel=.012); q.torno('ralo', [(0, .7735), (.020, .7735), (.022, .7745)], pr, 24, (0, -.23, 0))
    q.torno('base_t', [(0, .99), (.021, .985), (.024, .91), (.030, .905), (.030, .90)], cr, 32, (0, -.045, 0)); q.tubo('bica', [(0, -.045, .96), (0, -.07, .985), (0, -.13, .992), (0, -.175, .985), (0, -.187, .955)], .0095, cr, 16); q.torno('bico', [(0, -.012), (.0085, -.012), (.0115, -.010), (.0115, .012), (.009, .014)], cr, 28, (0, -.187, .955)); q.caixa('manopla', (0, -.050, 1.004), (.014, .085, .012), cr, bisel=.004)
    ag = K.cor('cristal_133_agua', (225, 240, 246), .02); fi = q.torno('fio', [(0, 0), (.0030, 0), (.0026, -.05), (.0021, -.12), (.0022, -.1685), (0, -.1685)], ag, 16, (0, -.187, .942)); afina = [(0, 1), (1.0, .95), (1.7, .55), (2.05, .25), (2.15, 0)]
    for f in range(N): t = f / 24; w = float(chave(afina, t)) * (1 + .12 * math.sin(t * 31)); fi.scale = (max(.001, w), max(.001, w), 1 if w > .03 else .001); fi.keyframe_insert('scale', frame=f)
    G = q.torno('gota', [(0, .0085), (.0012, .005), (.0032, 0), (.0036, -.0025), (.0026, -.005), (0, -.0060)], ag, 20); QS = [(2.35, 2.60), (3.0, 3.35), (3.75, 4.25)]                                   # cresce de a até b, depois cai
    for f in range(N):
        t = f / 24; z, e = 0, .001
        for a, b in QS:
            if a <= t < b: k = (t - a) / (b - a); z, e = .9425 - .004 * k, .25 + .75 * k
            elif b <= t < b + .19: u = t - b; z, e = .9385 - 4.9 * u * u, 1
        G.location = (0, -.187, z); G.scale = [e] * 3; G.keyframe_insert('location', frame=f); G.keyframe_insert('scale', frame=f)
    K.luz('jan', 'area', (-1.3, -1.2, 1.7), 26, (.86, .93, 1), (0, -.15, .9), .8); K.luz('ench', 'area', (1.4, -1.5, 1.2), 7, (.7, .84, 1), (0, -.15, .9), 1.2, reflete=False); voo(N, [(0, (.30, -.78, 1.05)), (T, (.23, -.62, 1.0))], [(0, (0, -.17, .90)), (T, (0, -.18, .905))], [(0, 50), (T, 56)], 3.2, lambda t: V(0, -.187, .93))
@E.cena('c6', qs('c6'))
def c6(cache):
    """luz da lua: ele entende que alguém cuidou dele; olha a bolsa, as garrafas"""
    N = qs('c6'); T = N / 24; c1, c2 = int(3.3 * 24), int(6.6 * 24); s = cena_chao(N, .95, 'noite'); luar(); pose = lambda A, L, t: descansa(A, L, t, frente=curva(t, [(0, -4), (3, -6), (5, 2)]), vira=curva(t, [(0, 0), (1.5, 4), (3.2, 34), (6.6, 34), (7.4, -38), (8.8, -34), (9.8, 0)]), baixa=curva(t, [(0, 14), (1.2, 26), (2.4, 10), (3.4, -10), (6.6, -8), (7.6, 22), (9.8, 2)]), resp=1.7)
    A = menino_ch(cache, 'c6', N, pose); caras(A, sobe=[(0, .2), (3.4, .7), (T, .6)], boca=[(0, .08), (1.2, .02), (3.6, .18), (T, .06)]); atuar.piscadas(A, 0, N - 1, semente=6, cansado=.2); A.olhar(0, V(.7, -1.8, .2)); A.olhar(60, V(.7, -1.8, .2)); A.olhar(78, BOLSA); A.olhar(160, BOLSA); A.olhar(176, V(.3, -.8, .1)); A.olhar(214, V(.3, -.8, .1)); A.olhar(232, V(.4, -2.2, 1.0)); liga(A, cache, 'c6', pose, CH, N); E.CORTES.extend([c1, c2])
    for f in range(N):
        t = f / 24; o = V(*olhos(A, CH, lambda A, t: pose(A, CH, t), t))
        if f < c1: k = f / c1; p = V(1.36 - .05 * k, -1.88, .72); E.cam(f, p, V(o.x + .02, o.y, .72), 48 + 4 * k, (o - p).length, 2.6)
        elif f < c2: k = (f - c1) / (c2 - c1); p = V(.72, -1.12 + .10 * k, .86 + .05 * k); a = BOLSA - V(0, 0, .12); E.cam(f, p, a, 40 + 6 * k, (a - p).length, 3)
        else: k = (f - c2) / (N - c2); p = V(.18 + .06 * k, -1.80, .62); E.cam(f, p, V(o.x - .02, o.y, .70), 46 + 5 * k, (o - p).length, 2.6)
@E.cena('c7', qs('c7'))
def c7(cache):
    """do corredor escuro, pela porta entreaberta: ele olha para cá; o foco vem para a porta"""
    N = qs('c7'); T = N / 24; s = cena_chao(N, .95, 'noite', porta=100); luar(); K.luz('corr', 'area', (-2.9, -3.4, 2.3), 7, (.5, .66, 1), (-1.9, -2.0, 1.2), .6, reflete=False); pose = lambda A, L, t: descansa(A, L, t, vira=curva(t, [(0, -20), (1.0, -50), (T, -54)]), torce=-14, baixa=curva(t, [(0, 10), (1, -8), (T, -10)]), inclina=curva(t, [(2.5, 0), (4, 5)]))
    A = menino_ch(cache, 'c7', N, pose); caras(A, sobe=[(0, .5), (3, .9)], boca=[(0, .1), (3.5, .14)]); atuar.piscadas(A, 0, N - 1, semente=4); A.olhar(0, V(-2.0, -2.4, 1.15)); liga(A, cache, 'c7', pose, CH, N); foco = suave([(2.7, 0), (3.5, 1)])
    for f in range(N): t = f / 24; k = f / N; p = V(-2.12 + .06 * k, -2.50 + .03 * k, 1.0); a = V(.70, -1.02, .74); o = V(*olhos(A, CH, lambda A, t: pose(A, CH, t), t)); E.cam(f, p, a, 44, (o - p).length * (1 - foco(t)) + 1.1 * foco(t), 2.0)
@E.cena('c8', qs('c8'))
def c8(cache):
    """para não dormir: se belisca, conta os azulejos, canta sem voz"""
    N = qs('c8'); T = N / 24; c1, c2 = int(3.75 * 24), int(6.35 * 24); E.CORTES.extend([c1, c2]); s = cena_chao(N, .95, 'noite'); luar(); bel = lambda t: max(0, math.exp(-((t - 2.95) / .16) ** 2)); vai = suave([(1.6, 0), (2.4, 1)]); X = [-.03, .12, .27, .42]
    def pose(A, L, t):
        if t < c1 / 24:
            b = bel(t); descansa(A, L, t, frente=2 - 6 * b, baixa=curva(t, [(0, 0), (1.5, 24), (2.7, 26), (3.0, 4), (3.7, 10)]), vira=curva(t, [(0, 0), (1.6, 14), (3.0, -6)]), inclina=8 * b); A.braco('l', L(.33, .13, .42), un(L.E * .95 - Z * .5), un(-L.E * .55 + L.F * .8), un(-Z), pose='mesa', ombro=3 + 9 * b); al = A.P('lowerarm_l') * .45 + A.P('hand_l') * .55 + Z * .034
            pinca(A, L, 'r', al + Z * (.05 * (1 - vai(t)) + .012 * b) - L.E * .13 * (1 - vai(t)), un(L.E * .80 - Z * .45 + L.F * .34), un(-L.E * .22 - Z * .95 + L.F * .05), pose=PAPEL, eixo=un(L.F), cot=3.0, w=1, ombro=6, diz='belisca'); f_ = int(t * 24 + .5); f_ % 20 == 10 and print('PUNHO', f_, round(float(np.degrees(np.arccos(np.clip(A.dirc('lowerarm_r', 'hand_r') @ A.dirc('hand_r', 'middle_01_r'), -1, 1))))), 'cotovelo', np.round(A.P('lowerarm_r'), 2), 'ombro', np.round(A.P('upperarm_r'), 2))
        elif t < c2 / 24:
            u = t - c1 / 24; k = min(3, int(u / .62)); g = min(1, (u - k * .62) / .24); g = g * g * (3 - 2 * g); x0 = X[max(0, k - 1)] if k else X[0] - .1; x = x0 + (X[k] - x0) * g; descansa(A, L, t, so='l', frente=9, baixa=30, vira=-8 + 5 * k); dedo(A, L, 'r', np.array([.50 + x * .9, -1.46, .24 + .05 * math.sin(math.pi * g)]), un(L.F * .75 - Z * .62 + L.E * (x - .2) * .5), un(-Z * .75 - L.F * .6), ombro=5)
        else:
            w = math.sin((t - c2 / 24) * 2 * math.pi * 1.15); descansa(A, L, t, frente=-3, lado=7 * w, inclina=9 * w, baixa=-10 + 3 * abs(w), vira=5 * w, resp=.6)
    A = menino_ch(cache, 'c8', N, pose); caras(A, junta=[(0, 0)], sobe=[(0, .3), (2.8, .3), (2.98, 1), (3.7, .5), (6.4, .8)], boca=[(0, .05), (2.8, .06), (2.98, .5), (3.4, .2), (4, .1), (5, .14), (6.4, .1)] + [(6.55 + i * .21, .5 if i % 2 == 0 else .16) for i in range(10)]); chaves(A, 'pisca', [(0, .35), (2.8, .4), (2.96, 0), (3.6, .1), (4.4, .25), (6.3, .3), (T, .45)]); A.olhar(0, V(.9, -1.3, .4)); A.olhar(c1 - 1, V(.9, -1.3, .4)); A.olhar(c1, V(.45, -1.5, 0)); A.olhar(c2 - 1, V(.95, -1.5, 0)); A.olhar(c2, V(.7, -2, 1.7)); liga(A, cache, 'c8', pose, CH, N)
    for f in range(N):
        t = f / 24; o = V(*olhos(A, CH, lambda A, t: pose(A, CH, t), t))
        if f < c1: k = f / c1; p = V(1.30, -1.86, .84); E.cam(f, p, V(.88, -1.05, .57), 40 + 3 * k, (o - p).length, 3.2)
        elif f < c2: k = (f - c1) / (c2 - c1); p = V(1.30 + .04 * k, -.86, 1.12); E.cam(f, p, V(.68, -1.50, .22), 26, (V(.7, -1.5, .3) - p).length, 4)
        else: k = (f - c2) / (N - c2); p = V(.80, -1.90, .74); E.cam(f, p, V(.86, -.95, .70), 36, (o - p).length, 2.8)
@E.cena('c9', qs('c9'))
def c9(cache):
    """três, quatro, cinco da manhã: a cabeça cai (a tela preta entra na edição)"""
    N = qs('c9'); T = N / 24; c1, c2 = int(2.0 * 24), int(4.3 * 24); E.CORTES.extend([c1, c2]); s = cena_chao(N, .95, 'noite'); luar(); q_ = [(0, 6), (1.0, 12), (1.6, 17), (1.95, 12), (2.0, 8), (2.9, 20), (3.35, 40), (3.5, 41), (3.68, 6), (4.25, 10), (4.3, 14), (5.4, 24), (6.2, 32), (T, 34)]
    pose = lambda A, L, t: descansa(A, L, t, frente=curva(t, [(0, -2), (4.3, 2), (6.2, 9), (T, 11)]), baixa=curva(t, q_), inclina=curva(t, [(0, 0), (1.6, 6), (2.0, 0), (3.4, -8), (3.68, 2), (4.3, 4), (6.2, 13), (T, 14)]), vira=curva(t, [(0, 0), (4.3, 0), (6.2, 8)]), resp=1.5, ritmo=4.4)
    A = menino_ch(cache, 'c9', N, pose, cansa=.75); caras(A, boca=[(0, .04), (3.3, .16), (3.7, .05), (6.4, .2)], sobe=[(0, .2), (3.62, .2), (3.7, .8), (4.2, .3)]); chaves(A, 'pisca', [(0, .4), (.7, .75), (1.0, .45), (1.7, .85), (1.95, .5), (2.0, .55), (2.9, .95), (3.35, 1), (3.6, 1), (3.7, .08), (4.2, .35), (4.3, .6), (4.9, .95), (5.2, .7), (5.6, 1), (T, 1)]); A.olhar(0, V(.8, -2.0, .6)); liga(A, cache, 'c9', pose, CH, N)
    for f in range(N):
        t = f / 24; o = V(*olhos(A, CH, lambda A, t: pose(A, CH, t), t)); i = (f >= c1) + (f >= c2); k = (f - (0, c1, c2)[i]) / ((c1, c2, N)[i] - (0, c1, c2)[i]); p = (V(1.50, -1.84, .66), V(.20, -1.78, .74), V(1.12, -1.66, .46))[i]; a = (V(.88, -.95, .66), V(.90, -.95, .68), V(.90, -1.02, .68))[i]; E.cam(f, p, a, (40, 50, 58)[i] + 4 * k, (o - p).length, 2.6)
def manha(N, expo=.30, **k):
    """sol baixo que entra pela janela e chega no rosto dele, do outro lado da cama"""
    s = cena_chao(N, expo, 'tarde', sol=(.02, -1, -.285), forca_sol=3.6, **k); return s
def dormido(A, L, t, k, ergue=0.0, **kw): return descansa(A, L, t, frente=11 - 14 * k, baixa=45 - 34 * k, inclina=14 * (1 - k), vira=8 * (1 - k), **kw)
@E.cena('c10', qs('c10'))
def c10(cache):
    """sol na cara: acorda amassado e coça a cabeça"""
    N = qs('c10'); T = N / 24; s = manha(N); k = suave([(.35, 0), (1.3, 1)]); c = suave([(1.4, 0), (2.0, 1), (3.3, 1), (3.9, .2)])
    def pose(A, L, t): dormido(A, L, t, k(t), resp=1.5); o = olhos_ja(A, L); mao_alta(A, L, 'r', tuple((o + Z * .085 - L.E * (.105 + .008 * math.sin(t * 30)) - L.F * (.02 + .012 * math.sin(t * 30)) - L.o) @ e for e in (L.F, L.E, Z)), un(L.E * .8 + Z * .55), un(-Z * .5 + L.E * .5 - L.F * .3), 'solta', c(t), .95, 8)
    A = menino_ch(cache, 'c10', N, pose, cansa=.35); caras(A, boca=[(0, .2), (.8, .06), (1.6, .32), (2.4, .10)], sobe=[(0, 0), (1.0, .5), (T, .3)]); chaves(A, 'pisca', [(0, 1), (.5, 1), (.75, .55), (.95, .9), (1.3, .45), (1.7, .6), (2.4, .35), (T, .25)]); A.olhar(0, V(.7, -2, .8)); liga(A, cache, 'c10', pose, CH, N)
    voo(N, [(0, (1.42, -1.84, .60)), (T, (1.36, -1.80, .62))], [(0, (.88, -.95, .66)), (T, (.86, -.95, .68))], [(0, 42), (T, 40)], 3, lambda t: V(*olhos(A, CH, lambda A, t: pose(A, CH, t), t)))
@E.cena('c11', qs('c11'))
def c11(cache):
    """o bilhete no fundo; ele dá de ombros"""
    N = qs('c11'); T = N / 24; s = manha(N); d = suave([(.7, 0), (1.05, 1), (1.6, 1), (2.0, 0)])
    def pose(A, L, t):
        k = d(t); descansa(A, L, t, frente=-2, baixa=-8, inclina=9 * k, vira=4 + 26 * suave([(1.7, 0), (2.2, 1)])(t))
        for l, e in LADOS: mao_alta(A, L, l, (.34, e * (.24 + .05 * k), .43 + .13 * k), un(L.F * .6 + L.E * e * .8), un(Z - L.F * .1), CONVERSA, k, .6, 3 + 14 * k)
    A = menino_ch(cache, 'c11', N, pose, cansa=.35); A.olhar(0, NOTA); liga(A, cache, 'c11', pose, CH, N); voo(N, [(0, (1.30, .02, 1.12)), (T, (1.24, -.02, 1.10))], [(0, (.85, -1.5, .74)), (T, (.85, -1.5, .74))], [(0, 30), (T, 31)], 4, lambda t: V(.86, -.98, .8))
@E.cena('c12', qs('c12'))
def c12(cache):
    """fareja e vira devagar para a janela; o foco vai para lá (a fumaça entra na edição)"""
    N = qs('c12'); T = N / 24; s = manha(N); v_ = suave([(2.9, 0), (4.4, 1)]); far = lambda t: sum(math.exp(-((t - a) / .10) ** 2) for a in (2.1, 2.42, 2.74))
    pose = lambda A, L, t: descansa(A, L, t, frente=-2 + 5 * v_(t), torce=26 * v_(t), vira=6 + 54 * v_(t), baixa=6 - 8 * suave([(1.7, 0), (2.1, 1)])(t) - 3 * far(t) - 8 * v_(t), resp=1 + far(t))
    A = menino_ch(cache, 'c12', N, pose, cansa=.35); caras(A, sobe=[(0, .2), (2.2, .4), (4.4, .9)], boca=[(0, .1), (2, .02), (4.3, .22)]); atuar.piscadas(A, 0, N - 1, semente=9); A.olhar(0, V(.6, -2, .9)); A.olhar(70, V(.6, -2, .9)); A.olhar(98, V(.8, 1.6, 1.6)); liga(A, cache, 'c12', pose, CH, N); foco = suave([(4.6, 0), (5.4, 1)])
    for f in range(N): t = f / 24; k = f / N; p = V(1.52 - .04 * k, -1.86, .60 + .02 * k); o = V(*olhos(A, CH, lambda A, t: pose(A, CH, t), t)); E.cam(f, p, V(.55, .2, .98 + .06 * v_(t)), 28, (o - p).length * (1 - foco(t)) + 3.9 * foco(t), 2.0)
