"""A ESCOLA: portão, pátio e telhado"""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, cidade3d as C, atuar, escola as ES
from cenas_cidade import menino, mira, voo, qs, chave
from cenas_dia1 import chaves
from cenas_mercado import caras, suave, cadeira
from poses import *
D = bpy.data; V = lambda *a: Vector(a)
@E.cena('es', 6)
def es(cache):
    """prova da escola, sem ninguém"""
    X = ES.escola('tarde'); X['folhas'][0].rotation_euler.z = 1.2; s = X['s']; s.frame_start, s.frame_end = 0, 5
    for f, (p, a, l) in enumerate((((.6, -6, 1.6), (-.4, 20, 3.0), 24), ((5, 24, 2.0), (-6, 0, 1.6), 24), ((22, -14, 22), (-1, 20, 1), 26), ((6.2, 5.5, 1.5), (11, 15, .6), 26), ((3.5, 38.5, 8.9), (-4, 0, 7.5), 24), ((-2, 9, 1.5), (3, 27, 3.4), 24))): p, a = V(*p), V(*a); E.cam(f, p, a, l, (a - p).length, 11)
import json, os, roupas, bichos as B, chuva as CH
from cenas_hospital import pijama
from captura import Captura, mistura
from atuar import suave as sv
def garoto(pos, giro, chao=None):
    """chao=True: a cena inteira sentado no chão; chao=[(s, 0..1)]: senta durante a cena"""
    A = E.ator((*pos, 0), giro); pijama(); roupas.moletom(A, (*pos, 0), giro, sentado=chao is None); chao and roupas.barra_chao(A, None if chao is True else chao); return A, Lugar(pos, giro)
def fecha_(A, N, semente=1): atuar.piscadas(A, 0, N - 1, semente=semente); A.ligar()
def pontos(nome, P):
    """guarda onde cada ponto do mundo aparece na tela, quadro a quadro, para a edição prender ícones e títulos"""
    from bpy_extras.object_utils import world_to_camera_view as w; s = bpy.context.scene; R = {k: [] for k in P}
    for f in range(s.frame_start, s.frame_end + 1):
        s.frame_set(f)
        for k, p in P.items(): v = w(s, s.camera, Vector(p)); R[k].append([round(v.x, 4), round(1 - v.y, 4), round(v.z, 2)])
    json.dump(R, open(os.path.dirname(os.path.abspath(__file__)) + f'/../pontos_{nome}.json', 'w'))
@E.cena('f5', qs('f5'))
def f5(cache):
    """o portão encostado: ele empurra as duas folhas e o pátio aparece com sol"""
    N = qs('f5'); X = ES.escola('tarde'); s = X['s']; s.frame_start, s.frame_end = 0, N - 1; T = N / 24; and_ = [(0, 0), (.5, .15), (1.5, 1.05), (2.0, 1.36), (3.2, 2.35), (4.2, 2.75), (T, 2.85)]; y = lambda t: -1.95 + chave(and_, t) if False else -1.95 + float(np.interp(t, *zip(*and_))); solta = 2.75; mao = lambda t: y(t) + .575
    a0 = lambda t: math.degrees(math.atan(max(0, mao(t)) / 1.74)); aS = a0(solta); ang = lambda t: a0(t) if t < solta else aS + (82 - aS) * (1 - math.exp(-(t - solta) * 1.5)) * float(sv((t - solta) / .5 + .3)); [ (setattr(o, 'rotation_euler', (0, 0, math.radians(e * ang(f / 24)))), o.keyframe_insert('rotation_euler', frame=f)) for f in range(N) for o, e in zip(X['folhas'], (1, -1))]
    def prep(v):
        v.maos = 'colo'; w = suave([(.5, 0), (1.25, 1), (solta, 1), (solta + .8, 0)])
        def m(A, L, t):
            for l, e in LADOS: mao_alta(A, L, l, (.50, e * .24, 1.02), un(Z * .86 + L.F * .22 + L.E * e * .12), un(L.F - Z * .12), dict(ABERTA, leque=4), w(t), cot=.6, ombro=6)
        v.mao.append(m)
    A, v = cadeira([(0, -1.95), (0, .4), (0, 1.2)], and_, N, prep, K=dict(frente=[(0, 2), (1.2, 13), (2.4, 15), (3.4, 2)], baixa=[(0, 6), (1.2, 8), (3.2, 0)])); mira(A, v, N, [(0, (0, 0, 1.1)), (2.6, (1.3, 5.2, .3)), (3.6, (-1, 26, 4))]); caras(A, sobe=[(0, .2)], sorriso=[(2.6, 0), (3.6, .6)]); A.ligar()
    voo(N, [(0, (.75, -4.4, 1.55)), (2.4, (.70, -3.4, 1.70)), (T, (.95, -1.35, 1.95))], [(0, (-.05, 0, 1.15)), (2.4, (0, 3, 1.25)), (T, (-.5, 14, 1.6))], [(0, 28), (T, 24)], 7, lambda t: V(0, y(t), 1.1))
F6 = dict(cozinha=(-10, 30, 2.0), despensa=(-5.2, 30, 2.0), caixa=(-9, 35.8, 10.3), muro=(XP_ := 15.1, 9, 2.7), terra=(10.4, 13, .5), telhado=(1.5, 33, 7.4))
@E.cena('f6', qs('f6'))
def f6(cache):
    """sobrevoo da escola inteira: cada lugar acende conforme a fala (os selos entram na edição, presos em pontos_f6.json)"""
    N = qs('f6'); X = ES.escola('tarde', arvores=True); s = X['s']; s.frame_start, s.frame_end = 0, N - 1; X['folhas'][0].rotation_euler.z = 1.3; X['folhas'][1].rotation_euler.z = -1.35; v = cadeira([(-1.2, 7.0)], None, N, lambda v: None, giro=200)[0]; v.ligar(); c = V(-.5, 20, 2)
    for f in range(N): k = f / (N - 1); g = math.radians(-34 + 72 * k); d = 37 - 5 * math.sin(math.pi * k); p = c + V(math.sin(g) * d, -math.cos(g) * d, 21 - 3 * math.sin(math.pi * k)); E.cam(f, p, c, 27, (c - p).length, 16)
    pontos('f6', F6)
def vasilhas(M, L, N, t0, r):
    """panelas, baldes e bacias da escola inteira no pátio, com a água pingando dentro"""
    al = K.cor('aluminio', (188, 190, 192), .28, 1); c = [K.cor(f'plast{i}', x, .4) for i, x in enumerate(((196, 52, 44), (40, 96, 176), (238, 238, 232), (228, 178, 50), (54, 140, 96)))]; O = []
    for i, (x, y, k) in enumerate(L):
        R_, h = ((.17, .19), (.145, .27), (.24, .11), (.12, .10))[k]; m = al if k in (0, 3) else c[i % 5]; b = .80 if k == 1 else (.7 if k == 2 else 1); q.torno('vasilha', [(0, 0), (R_ * b, 0), (R_ * b + .004, .006), (R_, h), (R_ + .008, h + .003), (R_ + .006, h - .004), (R_ - .004, h - .004), (R_ * b - .004, .008), (0, .008)], m, 40, (x, y, .006))
        if k == 0: [q.tubo('asa', [(x + e * (R_ - .002), y - .04, h * .82), (x + e * (R_ + .045), y - .035, h * .84), (x + e * (R_ + .045), y + .035, h * .84), (x + e * (R_ - .002), y + .04, h * .82)], .006, al) for e in (-1, 1)]
        if k == 1: q.tubo('alca_b', [(x + math.cos(t) * (R_ + .006), y + math.sin(t) * .5 * R_ * .0 - .05 * math.sin(t), h * .97 - .11 * math.sin(t) * 1.0 + .0) for t in np.linspace(0, math.pi, 13)], .003, al)
        zz = h * .42; rr = R_ * (b + (1 - b) * .42) - .006; n = int((N / 24 - t0) * 5); CH.agua(rr, (x, y, zz), gotas=[(t0 + r.uniform(0, N / 24 - t0), r.uniform(-.6, .6) * rr, r.uniform(-.6, .6) * rr) for _ in range(n)] + ([(1.55, .02, -.01), (2.3, -.05, .04), (2.7, .06, .05)] if i == 0 else []), nome=f'agua{i}')
@E.cena('g7', qs('g7'))
def g7(cache):
    """a primeira gota numa panela, o temporal, ele dança rindo"""
    N = qs('g7'); X = ES.escola('chuva'); s, M = X['s'], X['M']; s.frame_start, s.frame_end = 0, N - 1; T = N / 24; r = np.random.default_rng(5); c1, c2 = 74, 176; forca = suave([(1.2, 0), (2.6, .10), (c1 / 24 - .05, .25), (c1 / 24, .85), (T, 1)]); CH.chuva(lambda t: (-1, 9) if t > c1 / 24 else (0, 7.4), forca)
    P = [(0, 7.4, 0)]; [P.append((x, y, int(r.integers(0, 4)))) for x, y in ((-.62, 7.2, ), (.55, 7.7), (.15, 6.75), (-.45, 8.1), (1.3, 6.9), (-1.5, 7.6), (2.3, 8.2), (-2.6, 8.7), (-3.4, 7.4), (3.2, 7.2), (1.9, 11.6), (-3.0, 11.9), (-.6, 12.4), (3.6, 10.6), (-4.4, 10.2))]; vasilhas(M, P, N, 2.4, r); CH.molha('painted_concrete_02', 'quadra_v') if 'painted_concrete_02' in D.materials else None
    K.luz('ench_ch', 'area', (-2.2, 6.2, 2.0), 90, (.90, .95, 1), (0, 9.8, .9), 2.2, reflete=False); A, L = garoto((0, 9.8), 8); a = Captura('79_69', .2, 6.6, vel=1.0); b = Captura('113_04', .6, 7.8, vel=1.0); t1 = c1 / 24; t2 = c2 / 24; a.prepara(A, L, N); b.prepara(A, L, N)
    def pose(A, t):
        if t < t2: a.aplica(A, max(0, t - t1 + .3), dedos='solta')
        else: b.aplica(A, t - t2 + .2, dedos='solta')
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); caras(A, sorriso=[(0, .8), (T, 1)], boca=[(t1, .2), (t1 + 1, .55), (t1 + 2.6, .3), (t2 + 1, .6), (T, .5)], pisca=[(t1, .15), (T, .25)]); [A.olhar(f, V(.5, 2, 3.4 if (f // 40) % 2 else 1.4)) for f in range(0, N, 20)]; fecha_(A, N, 3); E.CORTES.extend([c1, c2])
    for f in range(N):
        t = f / 24
        if f < c1: k = f / c1; p, al, l = V(.10, 6.96 - .10 * k, .74 - .10 * k), V(0, 7.40, .10), 42
        elif f < c2: k = (f - c1) / (c2 - c1); p, al, l = V(-.35 + .5 * k, 5.75, .26 + .06 * k), V(0, 9.7, .80), 27
        else: k = (f - c2) / (N - c2); g = math.radians(-20 + 34 * k); p, al, l = V(0, 9.8, .9) + V(math.sin(g) * 2.7, -math.cos(g) * 2.7, .25), V(0, 9.8, .98), 30
        E.cam(f, p, al, l, (al - p).length if f >= c1 else (V(0, 7.4, .08) - p).length, 5 if f < c1 else 4)
def rabanetes(M, linhas, n=16, x0=8.75, alto=(.05, .10), semente=2):
    r = np.random.default_rng(semente); F = C.Malha(); M['folha_r'] = K.cor('folha_rab', (74, 132, 52), .6); M['rab'] = K.cor('rabanete', (186, 34, 74), .35)
    for x in linhas:
        for y in np.linspace(9.5, 16.5, n):
            if r.random() < .08: continue
            for _ in range(r.integers(3, 6)): a = r.uniform(0, 6.28); h = r.uniform(*alto); d = np.array([math.cos(a), math.sin(a), 0]); w = np.array([-math.sin(a), math.cos(a), 0]) * h * .24; p0 = np.array([x + r.normal(0, .012), y + r.normal(0, .02), .335]); p1, p2, p3 = p0 + d * h * .25 + [0, 0, h * .55], p0 + d * h * .6 + [0, 0, h * .95], p0 + d * h * .95 + [0, 0, h * .85]; F.folha('folha_r', p0 - w * .08, p0 + w * .08, p1 + w * .7, p1 - w * .7); F.folha('folha_r', p1 - w * .7, p1 + w * .7, p2 + w, p2 - w); F.folha('folha_r', p2 - w, p2 + w, p3 + w * .15, p3 - w * .15)
    F.cria('rab', M)
@E.cena('h1', qs('h1'))
def h1(cache):
    """rente à terra: ele planta; atrás, desfocada, uma galinha observa"""
    N = qs('h1'); X = ES.escola('manha'); s, M = X['s'], X['M']; s.frame_start, s.frame_end = 0, N - 1; T = N / 24; rabanetes(M, (9.72, 10.4, 11.08), alto=(.04, .09)); A, L = garoto((7.93, 13.1), 90); per = 1.55; q.caixa('envelope', (8.27, 12.62, .386), (.10, .075, .006), K.cor('env', (236, 226, 196), .7), giro=(0, 0, 20)); K.quadro('env_f', .072, .095, K.foto('env_t', C.T + 'e_sementes.png', .6), (8.27, 12.62, .3905), (-90, 0, 110))
    def pose(A, t):
        r = ajoelha(A, L, t, 40 + 3 * math.sin(2 * math.pi * t / per), alt=.30, baixa=float(chave([(0, 48), (6.2, 48), (7.2, 6), (T, 4)], t)), vira=float(chave([(6.3, 0), (7.2, -52)], t)), torce=float(chave([(6.3, 0), (7.4, -16)], t))); u = (t / per) % 1; i = int(t / per); yy = -.22 + .14 * (i % 4); fura = math.sin(math.pi * min(1, u / .45)) ** 2 if u < .45 else 0; pla = math.sin(math.pi * (u - .42) / .58) ** 2 if u > .42 else 0
        pinca(A, L, 'r', L(.575 + .01 * pla, -.03 - .085 * (i % 3), .43 - .085 * fura), un(-Z * .80 + L.F * .58 + L.E * .10), un(-L.F * .7 - Z * .4 + L.E * .4), cot=.45, ombro=5)
        A.braco('l', L(.52, .17 + .01 * math.sin(t * 2), .425 - .02 * pla), L.E * .75 - Z * .55 - L.F * .4, un(L.F * .75 - Z * .55 - L.E * .30), un(-Z - L.F * .25), pose='mesa', ombro=5)
    from cenas_dia2 import ajoelha
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); [A.olhar(f, V(8.65, 13.1, .36) if f / 24 < 6.4 else V(4.7, 14.6, .4)) for f in range(0, N, 6)]; caras(A, sobe=[(0, .15), (6.4, .15), (7, .5)], sorriso=[(0, .15)]); fecha_(A, N, 4)
    g = B.Galinha([(1.6, 16.4), (3.4, 15.4), (4.9, 14.5)], [(0, 0), (1.2, .9), (1.7, .95), (3.6, 2.8), (4.4, 3.7), (T, 3.75)]); g.K.update(vira=[(0, 0), (1.3, 30), (1.7, 0), (4.6, 0), (4.8, -28), (6.2, -28), (6.4, 20)], inclina=[(5, 0), (5.2, 22), (6.6, 22), (6.8, -8)], bica=[(2.2, 0), (2.4, 1), (2.6, 0)])
    voo(N, [(0, (9.62, 13.62, .475)), (T, (9.50, 13.40, .52))], [(0, (7.9, 13.06, .74)), (T, (7.8, 13.2, .80))], [(0, 26), (T, 28)], 2.2, lambda t: V(8.3, 13.1, .75) * (1 - float(chave([(3.6, 0), (4.4, 1), (6.0, 1), (6.6, 0)], t))) + V(4.9, 14.5, .3) * float(chave([(3.6, 0), (4.4, 1), (6.0, 1), (6.6, 0)], t)))
@E.cena('h2', qs('h2'))
def h2(cache):
    """duelo de faroeste entre ele e a galinha"""
    N = qs('h2'); X = ES.escola('tarde'); s, M = X['s'], X['M']; s.frame_start, s.frame_end = 0, N - 1; T = N / 24; A, L = garoto((5.0, 12.2), 270); from cenas_dia2 import ajoelha
    def pose(A, t):
        r = ajoelha(A, L, t, 9, alt=.30, baixa=2 + 5 * chave([(6.6, 0), (7.6, 1)], t), inclina=float(chave([(6.8, 0), (7.4, 9)], t)))
        for l, e in LADOS: A.braco(l, L(.235, e * .19, .405), L.E * e * .85 - L.F * .3, un(L.F * .9 - Z * .3 - L.E * e * .25), -Z, pose=dict(CONVERSA, leque=3 + 3 * math.sin(t * 6 + e) * (t < 6)), ombro=3)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); C_ = [0, int(N * .17), int(N * .33), int(N * .55), int(N * .70), int(N * .85)]; hx = 2.55; [A.olhar(f, V(hx, 12.2, .33)) for f in (0, N)]; caras(A, pisca=[(0, .1), (C_[1] / 24, .35), (T - 1.4, .42), (T - 1, .1)], sobe=[(0, 0), (T - 1.2, .1), (T - .8, .6)], **{'eyebrows-left-down': [(0, .5), (T - 1.2, .5), (T - .8, 0)], 'eyebrows-right-down': [(0, .5), (T - 1.2, .5), (T - .8, 0)]} if 'eyebrows-left-down' in A.chaves else {}); A.ligar()
    g = B.Galinha([(hx, 12.2)], giro=90); g.K.update(vira=[(0, 0), (1.2, 0), (1.3, 22), (1.9, 22), (2.0, 0), (T - 2.6, 0), (T - 2.5, -30), (T - 1.6, -30), (T - 1.5, 0)], inclina=[(2.4, 0), (2.5, 18), (3.6, 18), (3.7, 0), (T - 1.2, 0), (T - 1.05, 28)], corpo=[(0, -5)], asas=[(T - 1.7, 0), (T - 1.6, .7), (T - 1.1, .7), (T - .9, 0)]); fo = D.meshes.new('folhinha'); fo.from_pydata([(-.03, -.018, 0), (.03, -.012, .006), (.034, .014, .01), (-.026, .02, .004)], [], [(0, 1, 2, 3)]); fo.materials.append(M['folhas2']); fo = q.obj('folhinha', fo)
    for f in range(N): u = f / 24 - C_[3] / 24; fo.location = (3.1 + u * 1.0, 11.35 + .25 * math.sin(u * 2), .035 + .05 * abs(math.sin(u * 7))); fo.rotation_euler = (u * 9, u * 4, u * 3); fo.keyframe_insert('location', frame=f); fo.keyframe_insert('rotation_euler', frame=f)
    E.CORTES.extend(C_[1:]); olho = V(5.0 - .16, 12.2, .80)
    for f in range(N):
        i = max(k for k in range(6) if f >= C_[k]); a, b = C_[i], (C_ + [N])[i + 1]; k = (f - a) / (b - a)
        if i == 0: p, al, l, ab = V(hx + .92 - .12 * k, 12.2 + .10, .33), V(hx, 12.2, .30), 50, 4
        elif i == 1: p, al, l, ab = olho + V(-1.10 + .12 * k, .06, .02), olho + V(0, 0, -.02), 55, 4
        elif i == 2: p, al, l, ab = V(hx + .50 - .08 * k, 12.24, .345), V(hx + .05, 12.2, .335), 62, 5
        elif i == 3: p, al, l, ab = V(3.75, 9.2 + .2 * k, .42), V(3.75, 12.2, .55), 30, 8
        elif i == 4: p, al, l, ab = olho + V(-.62 + .06 * k, .04, .0), olho + V(0, 0, .0), 62, 5
        else: p, al, l, ab = V(5.7, 12.75, 1.05), V(hx + .3, 12.2, .30 + .1 * k), 34, 5
        E.cam(f, p, al, l, (al - p).length if i != 5 else (V(hx, 12.2, .3) - p).length, ab)
