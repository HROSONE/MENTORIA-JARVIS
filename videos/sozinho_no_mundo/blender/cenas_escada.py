"""CORREDOR E ESCADA: b2, b15 a b17, d4 a d7; volta no dia 47: k3, k4, k16, k17, l1, l2"""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, atuar, roupas
from poses import *
from captura import mistura
from cenas_dia1 import chaves
from cenas_chao import pano
from cenas_dia3 import passos
from cenas_hospital import pijama, TX
from cenas_predio import corredor, escada, SUBIDA, PISADA, N9
from cenas_cidade import qs, chave, voo
from cenas_mercado import caras, suave
from cenas_cozinha import agarra
from cenas_acorda import olhos_ja
from cenas_chao import garrafa, curativo
D = bpy.data; V = lambda *a: Vector(a); curva = atuar.curva; RL = N9 * PISADA; XC = -.20                      # XC = corrimão do lance que sobe
def paciente(cache, nome, N, pose, L, cansa=.4, mol=False):
    A = E.ator((*L.pos, 0), L.giro); pijama(); mol and roupas.moletom(A, (*L.pos, 0), L.giro); A.gravar(0, N - 1, lambda t: pose(A, t), **(dict(pre=0, segura=0) if mol else {})); A.estado(0, cansa, .1); atuar.piscadas(A, 0, N - 1, semente=len(nome) + N); return A
def pronto(A, cache, nome, pose, N, mol=False):
    if mol: A.ligar(); return
    pano(A, cache, nome); curativo(A, pose, N)
def zdeg(y, z0=0.0): return z0 + min(N9, max(0, math.floor(y / PISADA + 1e-6) + 1)) * SUBIDA if y > 0 else z0                  # altura do degrau do lance que sobe para +y
def fig_foco(A, L, pose): return lambda t: V(*olhos(A, L, pose, t))
@E.cena('b2', qs('b2'))
def b2(cache):
    """o fio de voz se perde no corredor comprido"""
    N = qs('b2'); T = N / 24; s = corredor(abertas=(5,)); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .55; voo(N, [(0, (-1.9, .28, 1.25)), (T, (1.4, .10, 1.2))], [(0, (6, 0, 1.15)), (T, (9, 0, 1.15))], [(0, 26), (T, 24)], 5)
@E.cena('b15', qs('b15'))
def b15(cache):
    """se arrasta pelo corredor, a mão correndo no corrimão"""
    N = qs('b15'); T = N / 24; s = corredor(abertas=(3,)); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .55; L = Lugar((-.55, -.80), 90); cm = lambda t: (.36 * t + .04 * math.sin(2 * math.pi * t / 1.25), .012 * math.sin(math.pi * t / .62)); K.luz('meio', 'area', (.4, .9, 2.3), 16, (.88, .95, 1), (.2, -.8, .9), 1.0, reflete=False)
    def pose(A, t):
        d, e = cm(t); fa = d / .23; corpo(A, L, t, .690 + .012 * math.cos(2 * math.pi * fa), frente=19, lado=7 * math.sin(math.pi * fa) - 5, baixa=24, vira=-4, desloca=(d + .115, e), resp=2, ritmo=1.9); passos(A, L, t, cm, .23, .03, .10); y = -1.18; p = np.array([L.pos[0] + d + .36, y, .885]); A.braco('r', p - np.array([.075, -.042, -.024]), un(-L.E * 1.0 - Z * .4 - L.F * .3), un(L.F * .95 - Z * .25), un(-Z * .8 - L.E * .5), pose='segura', ombro=7); A.solto('l', abre=17 + 6 * math.sin(math.pi * fa), frente=4 + 10 * math.sin(math.pi * fa), dobra=22, afasta=8)
    A = paciente(cache, 'b15', N, pose, L); A.olhar(0, V(6, -.6, .6)); pronto(A, cache, 'b15', pose, N)
    x = lambda t: L.pos[0] + cm(t)[0]; voo(N, [(t, (x(t) - 1.75 + .15 * t / T, .28, .62)) for t in np.linspace(0, T, 12)], [(t, (x(t) + .7, -.52, .86)) for t in np.linspace(0, T, 12)], 27, 4, lambda t: V(x(t), -.8, 1))
ESC = Lugar((-.62, -.34), 180)                                                                           # de frente para os degraus que sobem (+y)
def sobe_(A, L, t, PS, tr=0.0, frente=14, baixa=-6, mao=True, cede=0.0, vira=0):
    """PS = [(t0, t1, pé, y do degrau novo)]; o corpo fica no meio dos pés, e a mão direita puxa no corrimão"""
    P = {'l': L.pos[1] + .02, 'r': L.pos[1] - .03}; H = {}; Zs = {}
    for l in 'lr': H[l] = 0; Zs[l] = zdeg(P[l])
    for a, b, l, y1 in PS:
        u = min(1, max(0, (t - a) / (b - a)))
        if u > 0: k = u * u * (3 - 2 * u); z0, z1 = Zs[l], zdeg(y1); Zs[l] = z0 + (z1 - z0) * min(1, 1.5 * k); H[l] = .07 * math.sin(math.pi * u ** .7); P[l] = P[l] + (y1 - P[l]) * min(1, max(0, (u - .12) / .88)) ** 1.5 * (2.5 - 1.5 * min(1, max(0, (u - .12) / .88)) ** 1.0) / 1.0
    ym = (P['l'] + P['r']) / 2; zm = (Zs['l'] + Zs['r']) / 2; zmin = min(Zs.values()); f = ym - L.pos[1]; alt = min(zmin + .725, zm + .665); r = corpo(A, L, t, alt - .10 * cede + tr * .006 * math.sin(t * 45), frente=frente + 10 * cede, baixa=baixa + 12 * cede, vira=vira, desloca=(f + .05, .0), resp=2, ritmo=1.8)
    for l, e in LADOS: A.perna(l, L(P[l] - L.pos[1] - .042, e * .095, Zs[l] + H[l] + .070), un(L.F + Z * .2 + L.E * e * (.12 + tr * .10 * math.sin(t * 41 + e))), un(L.F + L.E * e * .14))
    if mao: ph = f + .30; y = L.pos[1] + ph; zc = .92 + 1.5 * max(0, y) / RL; A.braco('r', np.array([XC - .052, y - .055, zc + .052]), un(-L.E * .75 - Z * .8 - L.F * .2), un(L.F * .85 + Z * .42), un(-Z * .7 - L.E * .7 + L.F * .3), pose='segura', ombro=8)
    return r, f, zm
@E.cena('b16', qs('b16'))
def b16(cache):
    """de cima: um degrau, dois, e a perna não obedece"""
    N = qs('b16'); T = N / 24; s = escada(); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .70; L = ESC; d = [.5 * PISADA, 1.5 * PISADA, 2.5 * PISADA]; PS = [(1.4, 2.0, 'l', d[0]), (2.4, 3.1, 'r', d[0]), (3.7, 4.3, 'l', d[1]), (4.7, 5.0, 'r', d[0] - .03), (5.2, 5.5, 'r', d[0] - .01)]; tr = suave([(4.6, 0), (5.4, 1)]); ce = suave([(5.4, 0), (6.1, 1), (T, .9)])
    def pose(A, t): sobe_(A, L, t, PS, tr(t), baixa=curva(t, [(0, -26), (1.2, -16), (3, 8), (4.6, 14), (6, 26), (T, -20)]), cede=ce(t)); A.solto('l', abre=16 + 10 * ce(t), frente=6, dobra=28, afasta=8)
    K.luz('esc_f', 'area', (-.9, 1.7, 2.6), 13, (.88, .95, 1), (-.7, -.1, .9), .7, reflete=False); A = paciente(cache, 'b16', N, pose, L); caras(A, sobe=[(0, .5), (6, .9)], boca=[(0, .1), (5, .2), (6, .32)]); A.olhar(0, V(-.4, 2.5, 3.0)); A.olhar(40, V(-.6, .5, .3)); A.olhar(150, V(-.6, .5, .3)); A.olhar(168, V(-.3, 2.5, 3.2)); pronto(A, cache, 'b16', pose, N)
    voo(N, [(0, (-1.12, 2.55, 2.75)), (T, (-1.05, 2.15, 2.35))], [(0, (-.60, -.1, .62)), (T, (-.58, .05, .75))], [(0, 24), (T, 29)], 5, fig_foco(A, L, pose))
@E.cena('b17', qs('b17'))
def b17(cache):
    """o vão da escada para cima: toca, toca, para. ninguém"""
    N = qs('b17'); T = N / 24; s = escada(de=-1, ate=3); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .75
    for f in range(N): k = f / N; E.cam(f, V(.0, 1.16, -1.2 + .35 * k), V(0, 1.20 + .02 * k, 8), 20 + 3 * k, 6, 6, 9 - 14 * k)
@E.cena('d4', qs('d4'))
def d4(cache):
    """olha para baixo: três andares de degraus"""
    N = qs('d4'); T = N / 24; s = escada(de=-3, ate=1); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .70; L = Lugar((.52, -.30), 180); b = suave([(.8, 0), (1.9, 1)])
    def pose(A, t): corpo(A, L, t, .712 + .003 * math.sin(t * 40) * b(t), frente=6 + 15 * b(t), baixa=4 + 34 * b(t), vira=8 * math.sin(t * .8), resp=1.8, ritmo=2); pes_em_pe(A, L, abre=.10); A.braco('l', np.array([.20 + .053, -.075, .972]), un(-L.E * -.8 - Z * .8 - L.F * .4), un(L.F * .9 + Z * -.2), un(-Z * .7 + L.E * .7), pose='segura', ombro=8); A.solto('r', abre=15, frente=6, dobra=24, afasta=7)
    A = paciente(cache, 'd4', N, pose, L); caras(A, sobe=[(0, .3), (2, .9)], boca=[(0, .08), (2.4, .2)]); A.olhar(0, V(.8, 2, .6)); A.olhar(40, V(.8, 1.4, -2)); K.luz('esc_f', 'area', (1.1, 1.8, 1.7), 12, (.88, .95, 1), (.5, -.3, 1), .7, reflete=False); pronto(A, cache, 'd4', pose, N); c1 = int(2.5 * 24); E.CORTES.append(c1)
    for f in range(N):
        t = f / 24
        if f < c1: k = f / c1; o = V(*olhos(A, L, pose, t)); p = V(.98, 1.32, .92); E.cam(f, p, V(.50, -.2, .96), 32 + 2 * k, (o - p).length, 3)
        else: k = (f - c1) / (N - c1); p = V(-.02, 1.18, 1.75 - .1 * k); E.cam(f, p, V(.02, 1.24, -8), 20 + 2 * k, 4, 6, 8 * k)
@E.cena('d5', qs('d5'))
def d5(cache):
    """bate a garrafa no ferro com toda a força e espera"""
    N = qs('d5'); T = N / 24; s = escada(de=-2, ate=2); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .70; L = Lugar((-.66, -.44), 162); BT = [.95, 1.60, 2.25]; c1, c2 = int(3.55 * 24), int(6.6 * 24); E.CORTES.extend([c1, c2]); g = garrafa('garrafa_d', (0, 0, 0)); ALV = np.array([-.20, .02, .95]); ce = suave([(9.6, 0), (11.2, 1)])
    def arm(t):
        """1 = erguida, 0 = encostada no ferro"""
        v = chave([(0, .25), (BT[0] - .28, 1)], t)
        for i, b in enumerate(BT):
            if t >= b - .28: u = min(1, (t - b + .28) / .28); v = 1 - u ** 3
            if t >= b: v = chave([(0, 0), (.10, .16), (.36, 1 if i < 2 else .45)], t - b)
        return v
    def pose(A, t):
        a = arm(t); up = suave([(3.4, 0), (4.0, 1)])(t); corpo(A, L, t, .715 - .02 * (1 - a) * (t < 2.6), frente=8 + 9 * (1 - a) * (t < 2.8) - 6 * up + 9 * ce(t), baixa=curva(t, [(0, 16), (3.4, 10), (4.0, -34), (9.2, -30), (11.2, 24)]), vira=curva(t, [(0, -14), (3.4, -10), (4.2, -8), (6.4, 10), (8.6, -12), (11.2, 6)]), torce=-10 * a * (t < 3), resp=1.4); pes_em_pe(A, L, abre=.11, dif=.05)
        w = 1 - suave([(3.0, 0), (4.6, 1)])(t); m1 = ALV + np.array([-.115, -.085, .06]) + a * np.array([-.13, -.12, .17]); ei = un(np.array([.60, .55, -.28]) * (1 - a) + np.array([.10, .15, 1.0]) * a); agarra(A, L, 'r', m1, ei, un(-L.E * -1.0 + L.F * .2), un(-L.E * .85 - Z * .5 - L.F * .4), ombro=8); Mb = A.M.copy()
        if w < 1: A.solto('r', abre=12, frente=8, dobra=34, afasta=6, pose='segura'); A.M = mistura(A, A.M.copy(), Mb, w)
        A.solto('l', abre=13, frente=5, dobra=26, afasta=6)
    A = paciente(cache, 'd5', N, pose, L); caras(A, junta=[(0, 0)], boca=[(0, .1), (.9, .3), (2.4, .35), (3.6, .12), (9.4, .10), (11, .02)], sobe=[(0, 0), (3.4, .4), (5, .9), (9.6, .9), (T, .7)]); A.olhar(0, V(*ALV)); A.olhar(82, V(*ALV)); A.olhar(92, V(.1, 1.6, 4)); A.olhar(230, V(-.1, 1.6, 4)); A.olhar(262, V(-.6, .3, .3)); K.luz('esc_f', 'area', (-1.1, 1.6, 2.4), 13, (.88, .95, 1), (-.6, -.3, 1), .7, reflete=False); pronto(A, cache, 'd5', pose, N)
    for f in range(N):
        t = f / 24; A.zera(); pose(A, t); c, d, n, la = palma(A, 'r'); p = c + n * .030; prende(g, Vector(p - la * .10), n, la, f)
        if f < c1: tr = sum(.012 * math.exp(-9 * (t - b)) * math.sin((t - b) * 60) for b in BT if t >= b); p = V(-1.22 + tr, .98, 1.34 + tr); a = V(-.44, -.20, 1.12); E.cam(f, p, a, 31, (V(*ALV) - p).length + .1, 2.8)
        elif f < c2: k = (f - c1) / (c2 - c1); E.cam(f, V(0, 1.18, .55 + .8 * k), V(.0, 1.22, 9), 22, 5, 6, 6 - 10 * k)
        else: k = (f - c2) / (N - c2); o = V(*olhos(A, L, pose, t)); p = V(-.95 + .10 * k, 1.05 - .20 * k, 1.42); E.cam(f, p, V(-.60, -.42, 1.10), 40 + 8 * k, (o - p).length, 2.6)
@E.cena('d6', qs('d6'))
def d6(cache):
    """desce de bumbum, um degrau por vez, cara séria"""
    N = qs('d6'); T = N / 24; s = escada(de=-2, ate=1); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .70; L = Lugar((.84, .15), 180); PER = 1.02; T0 = .9; Q0 = L.pos[1]
    def desce(t):
        """degraus descidos (contínuo) e o pulinho"""
        if t < T0: return 0.0, 0.0
        u = (t - T0) / PER; n = math.floor(u); w = u - n; k = min(1, max(0, (w - .30) / .32)); return n + k * k * (3 - 2 * k), math.sin(math.pi * k)
    def pose(A, t):
        d, p = desce(t); y = d * PISADA; bate = math.exp(-((t - T0) % PER - .62 * PER) * 9) * 1.0 if t > T0 and (t - T0) % PER > .62 * PER else 0; z = -d * SUBIDA + .030 * p - .012 * bate
        r = corpo(A, L, t, .090 + z, frente=10 + 8 * p - 5 * bate, baixa=8 + 4 * math.sin(t * .9) + 5 * bate, vira=6 * math.sin(t * .7), inclina=3 * math.sin(math.pi * d), desloca=(y, 0), resp=1.5)
        for l, e in LADOS:
            n = 0; fr = 1.0                                                                             # o pé desce antes, o bumbum vem depois
            if t > T0: u = (t - T0) / PER; n = math.floor(u); fr = min(1, max(0, (u - n - (0 if l == 'l' else .08)) / .22)) if n else 1.0
            ky = sm_(min(1, fr * 1.4)); kz = sm_(max(0, fr * 1.4 - .4)); g = n + ky; h = n + kz; A.perna(l, L(PISADA * g + .245, e * .085, -SUBIDA * (1 + h) + .057 + .035 * math.sin(math.pi * fr)), un(L.F * .5 + Z + L.E * e * .06), un(L.F + L.E * e * .10))
        for l, e in LADOS: A.braco(l, L(y - .05 + .05 * p, e * .30, z + .078), un(L.E * e * .8 - L.F * .8 + Z * .1), un(L.F * .9 + L.E * e * .35 - Z * .15), -Z, pose='mesa', ombro=5 + 9 * (1 - p) * (t > T0))
    bpy.context.view_layer.update(); A = paciente(cache, 'd6', N, pose, L); caras(A, junta=[(0, 0)], boca=[(0, .03)], sobe=[(0, .2), (3, .1)]); A.olhar(0, V(.8, 4, -.8)); K.luz('esc_f', 'area', (1.05, 2.9, 1.0), 15, (.88, .95, 1), (.8, .6, -.1), .8, reflete=False); pronto(A, cache, 'd6', pose, N)
    for o in D.objects:
        if o.type in ('MESH', 'CURVE') and o.name.split('.')[0] in ('degrau', 'friso', 'patamar_e', 'corrimao', 'balaustre') and o.name in bpy.context.view_layer.objects:
            b = [o.matrix_world @ Vector(c) for c in o.bound_box]
            if max(v.x for v in b) < 0 and max(v.z for v in b) < 2.6 and min(v.z for v in b) > -3.2: o.hide_render = True                     # tira o outro lance da frente da câmera
    for f in range(N): t = f / 24; d = suave([(0, 0), (1.6, .25), (T, desce(T)[0] - .1)])(t); p = V(-1.18, .92 + d * PISADA, .22 - d * SUBIDA); E.cam(f, p, V(.84, .36 + d * PISADA, .16 - d * SUBIDA), 27, 2.1, 4)
sm_ = lambda k: k * k * (3 - 2 * k)
def moletom_(N, L): return L
@E.cena('k3', qs('k3'))
def k3(cache):
    """passa pela porta do quarto sem parar, agora firme"""
    N = qs('k3'); T = N / 24; s = corredor(abertas=(5, 7)); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .55; L = Lugar((-1.6, -.05), 90); cm = lambda t: (1.02 * t, .006 * math.sin(math.pi * 1.02 * t / .40)); K.luz('meio', 'area', (1.4, .9, 2.4), 14, (.88, .95, 1), (.8, -.1, .9), 1.0, reflete=False)
    def pose(A, t):
        d, e = cm(t); fa = d / .40; w = math.sin(math.pi * fa); corpo(A, L, t, .712 + .013 * math.cos(2 * math.pi * fa), frente=5, lado=1.6 * w, torce=6 * w, baixa=3, vira=curva(t, [(0, 0), (1.0, 0), (1.7, -34), (T, -20)]), desloca=(d + .20, e)); passos(A, L, t, cm, .40, .05, .075); [A.solto(l, abre=10, frente=5 - e_ * 19 * w, dobra=20 + 8 * abs(w), afasta=5) for l, e_ in LADOS]
    A = paciente(cache, 'k3', N, pose, L, .1, True); A.olhar(0, V(9, 0, 1.2)); A.olhar(34, V(1.5, -2.6, 1.0)); pronto(A, cache, 'k3', pose, N, True); x = lambda t: L.pos[0] + cm(t)[0]
    voo(N, [(t, (x(t) + 1.75, .62, 1.18)) for t in np.linspace(0, T, 10)], [(t, (x(t) + .1, -.16, .98)) for t in np.linspace(0, T, 10)], 30, 4, fig_foco(A, L, pose))
@E.cena('k4', qs('k4'))
def k4(cache):
    """o mesmo quadro da primeira vez; agora ele sobe sem parar até a câmera"""
    N = qs('k4'); T = N / 24; s = escada(); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .70; L = ESC; per = .50; t0 = 1.9; PS = [(t0 + i * per, t0 + (i + .92) * per, 'lr'[i % 2], (i + .5) * PISADA) for i in range(8)] + [(t0 + 8 * per, t0 + 9 * per, 'l', 8.8 * PISADA)]
    def pose(A, t): sobe_(A, L, t, PS, 0, frente=9, baixa=curva(t, [(0, 8), (1.0, -18), (2.2, 4), (T, 0)])); w = math.sin(math.pi * (t - t0) / per) * (t > t0); A.solto('l', abre=11, frente=6 + 15 * w, dobra=30, afasta=6)
    K.luz('esc_f', 'area', (-.9, 1.7, 2.6), 13, (.88, .95, 1), (-.7, -.1, .9), .7, reflete=False); A = paciente(cache, 'k4', N, pose, L, .1, True); caras(A, boca=[(0, .08)], sobe=[(0, .5), (2, .2)]); A.olhar(0, V(-.6, .3, .4)); A.olhar(26, V(-.4, 2.5, 3.0)); pronto(A, cache, 'k4', pose, N, True)
    voo(N, [(0, (-1.12, 2.55, 2.75)), (T, (-1.12, 2.60, 2.70))], [(0, (-.60, -.1, .62)), (2, (-.60, .0, .7)), (T, (-.62, 1.4, 1.75))], [(0, 24), (T, 24)], 5, fig_foco(A, L, pose))
def papel_porta():
    o = K.quadro('papel_carta', .21, .297, K.foto('m_porta', TX + 'h_porta.png', .85, .2), (0, 0, 0), (0, 0, 180), .0, 1); return o
PT = 9                                                                                                 # porta fechada do lado y-, em x = 3
def fim_corredor(N, expo=.6):
    s = corredor(abertas=(3,)); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = expo; o = papel_porta(); o.location = (3.0, -1.262, 1.36); K.luz('fresta', 'area', (3.0, -1.21, .012), .55, (1, .86, .62), (3.0, 0, 0), .8, .02, reflete=False); return s
@E.cena('k16', qs('k16'))
def k16(cache):
    """andando até a porta fechada; o papel chega perto até dar para ler"""
    N = qs('k16'); T = N / 24; fim_corredor(N); voo(N, [(0, (.2, .45, 1.28)), (2.4, (2.3, .15, 1.28)), (T, (2.92, -.72, 1.34))], [(0, (3.2, -1.1, 1.2)), (2.4, (3.0, -1.26, 1.3)), (T, (3.0, -1.262, 1.35))], [(0, 26), (T, 36)], 4)
@E.cena('k17', qs('k17'))
def k17(cache):
    """a mão na porta, a testa na porta. "Obrigado." """
    N = qs('k17'); T = N / 24; s = fim_corredor(N, .6); L = Lugar((3.02, -.76), 0); m = suave([(.9, 0), (2.0, 1)]); te = suave([(3.0, 0), (4.4, 1)]); D.objects['papel_carta'].location = (3.0, -1.262, 1.56)
    def pose(A, t):
        k = te(t); corpo(A, L, t, .712 - .012 * k, frente=3 + 15 * k, baixa=curva(t, [(0, -14), (1.8, 2), (3.2, 6), (4.6, 22), (T, 24)]), vira=0, desloca=(.02 * k, 0), resp=1.3); pes_em_pe(A, L, abre=.09); mao_alta(A, L, 'r', (.405 - .02 * k, -.17, 1.02 + .02 * k), un(Z * .98 - L.E * .12), L.F, dict(ABERTA, leque=4), m(t), .8, 5); m(t) < 1 and None; A.solto('l', abre=10, frente=4, dobra=16, afasta=5)
    A = paciente(cache, 'k17', N, pose, L, .1, True); f0 = 8.5; caras(A, boca=[(0, .05), (f0 - .1, .05), (f0, .28), (f0 + .2, .12), (f0 + .38, .38), (f0 + .62, .22), (f0 + .9, .04)], sobe=[(0, .4), (4.4, .9)]); chaves(A, 'pisca', [(0, .1), (3.6, .2), (4.6, 1), (7.9, 1), (8.3, .4), (9.6, .4), (10.1, 1)]); A.olhar(0, V(3.0, -1.26, 1.5)); K.luz('perfil', 'area', (4.6, .2, 1.9), 15, (.86, .94, 1), (3, -.9, 1.1), .7, reflete=False); pronto(A, cache, 'k17', pose, N, True)
    voo(N, [(0, (4.25, -.35, 1.12)), (T, (3.92, -.58, 1.10))], [(0, (3.02, -.98, .98)), (T, (3.02, -1.02, 1.04))], [(0, 34), (T, 48)], 3, fig_foco(A, L, pose))
def folha(N): r = K.quadro('folha_solta', .148, .21, K.foto('m_carta', TX + 'h_carta.png', .85, .2), (0, 0, 0), (0, 0, 0), .02, 12); return r
@E.cena('l1', qs('l1'))
def l1(cache):
    """o papel solto escapa do caderno e desce girando no vão da escada"""
    N = qs('l1'); T = N / 24; s = escada(de=-1, ate=2); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .70; o = folha(N); v = K.quadro('folha_v', .148, .21, K.cor('papel_v', (232, 226, 206), .85), (0, .0012, 0), (0, 0, 0), .02, 12); v.parent = o; o.rotation_mode = 'XYZ'; K.luz('esc_f', 'area', (.5, 1.9, 2.8), 9, (.9, .95, 1), (0, 1.2, 1.6), .6, reflete=False)
    for f in range(N): t = f / 24; b = math.sin(t * 2.3); o.location = (.075 * b, 1.18 + .05 * math.cos(t * 1.7), 3.15 - .52 * t); o.rotation_euler = (-1.15 + .38 * math.sin(t * 2.3 + 1.1), .42 * b, .5 + .75 * t); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    voo(N, [(0, (.05, .98, 4.2)), (T, (.02, 1.06, 2.5))], [(0, (0, 1.18, 2.9)), (T, (0, 1.18, .9))], [(0, 24), (T, 26)], 3.5, lambda t: V(0, 1.18, 3.15 - .52 * t))
@E.cena('l2', qs('l2'))
def l2(cache):
    """a folha no patamar, com a letra dela"""
    N = qs('l2'); T = N / 24; s = escada(de=-1, ate=1); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .55; o = folha(N); o.location = (-.55, -.62, .004); o.rotation_euler = (-math.pi / 2, 0, math.radians(8)); K.luz('esc_f', 'area', (-1.2, .6, 1.5), 8, (.92, .96, 1), (-.55, -.62, 0), .5, reflete=False)
    voo(N, [(0, (-.58, -1.08, .52)), (T, (-.555, -.80, .30))], [(0, (-.55, -.60, 0)), (T, (-.55, -.62, 0))], [(0, 36), (T, 40)], 5)
