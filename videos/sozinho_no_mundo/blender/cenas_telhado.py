"""CORRIDA NO PÁTIO (h6, h7, n5) e TELHADO À NOITE (f9, f10, l7 a l12)"""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, cidade3d as C, escola as ES, atuar, bichos as B, chuva as CH
from cenas_cidade import voo, qs, chave
from cenas_dia1 import chaves
from cenas_mercado import caras, suave
from cenas_escola import garoto, fecha_
from cenas_onca import Lanterna, de_pe, lua, sv, balanca, no_chao
from captura import Captura, mistura
from poses import *
from cenas_dia1c import olhos_agora
D = bpy.data; V = lambda *a: Vector(a); np3 = lambda v: np.asarray(v, float)
def quadril(c, t): i = c.i; return c.mundo((c._em(c.P[:, i('LeftUpLeg')], t) + c._em(c.P[:, i('RightUpLeg')], t)) / 2)
@E.cena('h6', qs('h6'))
def h6(cache):
    """cadeira largada com a galinha em cima; a mão solta o corrimão; DIA 30: ele corre com ela atrás"""
    N = qs('h6'); T = N / 24; X = ES.escola('tarde'); s, M = X['s'], X['M']; s.frame_start, s.frame_end = 0, N - 1; c1, c2 = int(3.9 * 24), int(6.6 * 24)
    from veiculos import pega; P = pega('cad_corpo', 'cad_roda_e', 'cad_roda_d'); Mc = Matrix.Translation((9.0, 21.2, 0)) @ Matrix.Rotation(math.radians(-35), 4, 'Z')
    for o in P.values(): o.matrix_world = Mc @ Matrix.Translation(Vector(o['piv']))
    g0 = B.Galinha([(8.95, 21.25)], giro=-30); g0.K.update(altura=[(0, .50)], agacha=[(0, .05)], vira=[(0, 0), (.8, 0), (.95, 35), (1.8, 35), (1.95, -20), (3, -20)], inclina=[(2.4, 0), (2.5, 20)])
    o = g0.O[0]; c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); c.name = 'diretora_2'; g0.O = [c]; g0.K['altura'] = [(0, .50), (c1 / 24 + .2, .50), (c1 / 24 + .21, -40)]
    fe = M['pt']; q.tubo('corrimao', [(-7, 27.55, .92), (3.2, 27.55, .92)], .021, fe); [q.tubo('corr_p', [(x, 27.55, 0), (x, 27.55, .92)], .016, fe) for x in (-7, -4.5, -2, .5, 3.2)]
    A, L = garoto((-6.3, 28.02), 90); w = Captura('113_10', .5, 5.0, vel=1.0); w.prepara(A, L, N, frente=15); LR = Lugar((-9.5, 8.2), 90); r = Captura('09_02', 0, None, vel=.88).ciclo(9); r.prepara(A, LR, N, solta_pes=True); t1, t2 = c1 / 24, c2 / 24
    def pose(A, t):
        if t < t2:
            u = max(0, t - t1); w.aplica(A, u); a = A.M.copy(); h = quadril(w, u); k = float(chave([(1.15, 0), (1.75, 1)], u)); m = np3((h[0] + .16, 27.55, .955 + .10 * k)); A.braco('r', m, un(-L.E * .8 - Z - L.F * .3), un(L.F * .85 - Z * .15 - L.E * .1), -Z, pose='mesa', ombro=3); A.M = mistura(A, A.M, a, k)
        else: r.aplica(A, t - t2 + .05)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); caras(A, sorriso=[(t2, .3), (t2 + 1, .9)], boca=[(t2, .15), (T, .35)], sobe=[(t2, .3)]); A.olhar(0, V(3, 27.6, .9)); A.olhar(c2, V(30, 8, 1.2)); fecha_(A, N, 7); E.CORTES.extend([c1, c2])
    px = lambda t: float(quadril(r, max(0, t - t2) + .05)[0]); x0 = px(t2) - 1.7; tr = [(0, 0), (t2, 0)] + [(t, px(t) - 1.55 - .25 * math.sin(t * 1.3) - x0) for t in np.arange(t2 + .1, T + .2, .1)]; g = B.Galinha([(x0, 8.75), (x0 + 30, 8.55)], tr); g.PASSO = .55; g.ALTO = .07; g.K.update(asas=[(0, .5), (t2 + 1, .9), (t2 + 2, .4), (t2 + 3, 1), (T, .6)], corpo=[(0, 10)])
    for f in range(N):
        t = f / 24
        if f < c1: k = f / c1; p, al, l = V(7.2 + .25 * k, 18.6, .95), V(9.0, 21.2, .55), 36
        elif f < c2: k = (f - c1) / (c2 - c1); x = float(quadril(w, max(0, t - t1))[0]); p, al, l = V(x + 1.55, 28.55, 1.12), V(x, 27.86, .98), 32
        else: x = px(t); p, al, l = V(x + .9, 4.5, .85), V(x - .35, 8.4, .78), 32
        E.cam(f, p, al, l, (al - p).length, 5)
@E.cena('h7', qs('h7'))
def h7(cache):
    """fim de tarde: ele para de correr, três batidas no ferro"""
    N = qs('h7'); T = N / 24; X = ES.escola('tarde'); s = X['s']; s.frame_start, s.frame_end = 0, N - 1; bat = (3.3, 3.85, 4.4); balanca(X, N, bat, 1.1); X['bola'].location = (-3.2, 8.4, X['bola'].location.z); A, L = garoto((3.9, 6.2), 270); c = Captura('16_08', 0, 2.0, vel=.92); c.prepara(A, L, N, solta_pes=True); fim = 1.95; h = quadril(c, fim); L2 = Lugar((float(h[0]) - .02, float(h[1])), 270)
    def pose(A, t):
        k = float(chave([(1.55, 0), (2.25, 1)], t)); v = float(chave([(3.32, 0), (3.75, 1)], t)); c.aplica(A, min(t, fim)); a = A.M.copy()
        if k > 0: de_pe(A, L2, t, frente=9 - 5 * min(1, max(0, t - 2.5)), baixa=6, torce=26 * v, vira=44 * v, resp=2.2, ritmo=1.0); [A.solto(l, abre=11, frente=6, dobra=26, afasta=5) for l, _ in LADOS]; A.M = mistura(A, a, A.M, k)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(-6, 6, 1)); A.olhar(80, V(-6, 6, 1)); A.olhar(88, V(0, 0, 1.1)); caras(A, sorriso=[(0, .8), (3.2, .5), (3.7, 0)], boca=[(0, .4), (3.3, .3), (T, .14)], sobe=[(3.3, .1), (3.8, .8)]); fecha_(A, N, 8); g = B.Galinha([(6.2, 6.6), (2.6, 6.9)], [(0, 0), (1.9, 3.3), (2.3, 3.5), (3.35, 3.5), (4.3, 3.5), (T, 3.5)]); g.K.update(vira=[(3.3, 0), (3.45, 40)], asas=[(0, .6), (2, .3), (2.4, 0), (4.4, 0), (4.5, .6), (5, 0)])
    foco = suave([(2.9, 0), (3.6, 1)]); voo(N, [(0, (.9, 10.6, 1.18)), (T, (.75, 10.0, 1.16))], [(0, (.55, 4, .95)), (T, (.35, 3, 1.0))], [(0, 30), (T, 33)], 2.8, lambda t: V(L2.pos[0], 6.2, .9) * (1 - foco(t)) + V(0, 0, 1.0) * foco(t))
# -------------------------------------------------------------- telhado
RUMO = V(-.40, -.917, 0)                                                         # para onde fica a "estrela" baixinha
EU = V(0, 29.0, 0)
def telhado(N, hora='estrelas', **k):
    """a escola inteira desce 7,2 m: o piso do telhado vira o z = 0 e os atores funcionam igual"""
    X = ES.escola(hora, **k); s = X['s']; s.frame_start, s.frame_end = 0, N - 1; dz = Matrix.Translation((0, 0, -ES.TETO - .02))
    bpy.context.view_layer.update()
    for o in list(D.objects):
        if o.parent is None and o.type != 'CAMERA': o.matrix_world = dz @ o.matrix_world
    bpy.context.view_layer.update(); return X
def estrelinha(N, forca=lambda t: 1, dist=205, tam=.24):
    """o pontinho de luz do outro hospital: logo acima do que tapa a vista naquela direção"""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); o0 = EU + V(0, 0, 1.25); e = 14.0
    while e > .3:
        d = RUMO * math.cos(math.radians(e)) + V(0, 0, math.sin(math.radians(e))); ok, *_ = sc.ray_cast(dg, o0, d, distance=1500)
        if ok: break
        e -= .15
    e += .55; p = o0 + (RUMO * math.cos(math.radians(e)) + V(0, 0, math.sin(math.radians(e)))) * dist; m = q.emissor('luz_estrela', (255, 226, 176), 16); b = q.torno('estrela', [(0, 0), (tam, 0)], m, 16); b.location = p; b.rotation_euler = (o0 - p).to_track_quat('Z', 'Y').to_euler(); print('ESTRELA', round(e, 2), 'graus', [round(x, 1) for x in p])
    for f in range(N): b.scale = [max(.001, forca(f / 24))] * 3; b.keyframe_insert('scale', frame=f)
    return p
def caixotes(x, y, giro=4):
    """dois caixotes de feira empilhados: o banco dele no telhado"""
    m, m2 = K.cor('caixote', (44, 108, 176), .5), K.cor('caixote2', (196, 60, 46), .5)
    for z0, mt, g in ((0, m2, giro + 6), (.205, m, giro)):
        R = Matrix.Translation((x, y, z0)) @ Matrix.Rotation(math.radians(g), 4, 'Z'); P = [q.caixa('cxt', (0, 0, .195), (.50, .34, .012), mt)]
        for sx, sy, tx, ty in ((0, -1, .50, .014), (0, 1, .50, .014), (-1, 0, .014, .34), (1, 0, .014, .34)): P += [q.caixa('cxt', (sx * .243, sy * .163, .03 + i * .056), (tx, ty, .036), mt) for i in range(4)]
        P += [q.caixa('cxt', (a * .24, b * .16, .1), (.03, .03, .2), mt) for a in (-1, 1) for b in (-1, 1)]
        bpy.context.view_layer.update()
        for o in P: o.matrix_world = R @ o.matrix_world
def sentado_t(A, L, t, frente=6, **k):
    r = corpo(A, L, t, .50, frente=frente, **k); pes_sentado(A, L, frente=.34, abre=.125); return r
def maos_colo(A, L, r, t, so=None): nas_coxas(A, L, .50, r, t, frente=.23, abre=.13, so=so)
@E.cena('f9', qs('f9'))
def f9(cache):
    """a Via Láctea inteira sobre a cidade apagada"""
    N = qs('f9'); T = N / 24; telhado(N); estrelinha(N); caixotes(0, 29.02); A, L = garoto((0, 29.0), 0); lua((0, 29, 1), 140, .7); up = suave([(1.0, 0), (3.2, 1)])
    def pose(A, t): r = sentado_t(A, L, t, frente=8 - 12 * up(t), baixa=10 - 44 * up(t), vira=8 * math.sin(t * .45) * up(t), ritmo=3.6); maos_colo(A, L, r, t)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(0, 10, 0)); A.olhar(70, V(0, 0, 26)); fecha_(A, N, 3)
    voo(N, [(0, (.62, 31.2, 1.30)), (T, (.40, 32.0, 1.12))], [(0, (-.6, 22, 1.55)), (2.0, (-.6, 22, 1.9)), (8, (-1.0, 22, 4.9)), (T, (-1.0, 22, 5.1))], [(0, 24), (T, 17)], 5, lambda t: V(0, 20, 3))
def perfil(N, T): return [(0, (.98, 30.05, 1.24)), (T, (.90, 29.95, 1.24))], [(0, (.12, 28.1, 1.17)), (T, (.10, 28.1, 1.17))]
@E.cena('f10', qs('f10'))
def f10(cache):
    """ele sorri para a estrela baixinha e boceja"""
    N = qs('f10'); T = N / 24; telhado(N); estrelinha(N); caixotes(0, 29.02); A, L = garoto((0, 29.0), 0); lua((0, 29, 1), 150, 1.0); b = suave([(4.3, 0), (4.95, 1), (5.9, 1), (6.6, 0)])
    def pose(A, t):
        k = b(t); r = sentado_t(A, L, t, frente=4 - 7 * k, baixa=-3 - 13 * k, vira=-20, inclina=4 * k, ritmo=3.6); maos_colo(A, L, r, t, so='l'); M = A.M.copy(); maos_colo(A, L, r, t, so='r'); a = A.M.copy()
        if k > 0: A.M = M; h = olhos_agora(A, L); A.braco('r', h + L.F * .115 - L.E * .10 - Z * .13, un(-L.E * .7 - Z), un(Z * .55 + L.E * .75), un(-L.F * .9 + L.E * .1), pose='solta', ombro=5); A.M = mistura(A, a, A.M, k)
    pass
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, EU + RUMO * 200 + V(0, 0, 12)); caras(A, sorriso=[(0, .2), (2.8, .3), (3.5, .85), (4.4, .6), (4.8, 0), (6.4, .35)], boca=[(4.4, .04), (5.0, .85), (5.8, .8), (6.5, .05)], pisca=[(4.5, .05), (5.1, .85), (6.0, .8), (6.8, .25)]); A.ligar(); P, Al = perfil(N, T); c1, c2 = int(2.9 * 24), int(6.45 * 24); E.CORTES.extend([c1, c2]); K.luz('ench_f', 'area', (-1.4, 27.7, 1.7), 7, (.62, .76, 1), (0, 28.9, 1.15), .7, reflete=False)
    voo(N, P, Al, [(0, 42), (T, 42)], 2.6, lambda t: V(0, 28.9, 1.2) if t < 2 else V(P[0][1][0] - .4 * 40, 30 - .917 * 40, 6))
    m = V(*olhos(A, L, pose, 3.6))
    for f in range(c1, c2): k = (f - c1) / (c2 - c1); p = V(-.62 + .05 * k, 27.96, 1.13); E.cam(f, p, m + V(.02, .02, -.045), 46, (m - p).length, 2.4)
@E.cena('l10', qs('l10'))
def l10(cache):
    """mesmo quadro de f10: agora o foco vai para a estrela"""
    N = qs('l10'); T = N / 24; telhado(N); p = estrelinha(N, tam=.34); caixotes(0, 29.02); A, L = garoto((0, 29.0), 0); lua((0, 29, 1), 150, 1.0); v = suave([(.8, 0), (1.9, 1)])
    def pose(A, t): r = sentado_t(A, L, t, frente=16 - 10 * v(t), baixa=20 - 24 * v(t), vira=-22 * v(t), ritmo=3.8); maos_colo(A, L, r, t)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(0, 27.5, 0)); A.olhar(30, EU + RUMO * 200 + V(0, 0, 12)); caras(A, sobe=[(2, .1), (4, .45)]); fecha_(A, N, 5); P, Al = perfil(N, T); fo = suave([(2.6, 0), (4.2, 1)]); voo(N, P, Al, [(0, 42), (T, 44)], 2.6, lambda t: V(0, 28.9, 1.2) if fo(t) < .01 else V(*P[0][1]) + (V(0, 28.9, 1.2) - V(*P[0][1])).normalized() * (1.5 / max(.02, 1 - .985 * fo(t))))
@E.cena('l11', qs('l11'))
def l11(cache):
    """teleobjetiva no pontinho: apaga"""
    N = qs('l11'); T = N / 24; telhado(N); p = estrelinha(N, suave([(1.30, 1), (1.36, 0)]), tam=.42); a = EU + V(0, 0, 1.25)
    for f in range(N): k = f / N; E.cam(f, a, p + V(0, 0, -2.6), 150 + 10 * k, 300, 8)
PISCA6 = lambda t0, per=.62, lig=.30: [(t0 + i * per, lig) for i in range(6)]
def pisca_(lista): return lambda t: 1.0 if any(a <= t < a + d for a, d in lista) else 0.0
def sinal(cod, hora, tempos, pos=(0, 28.75), galinha=True, clima=None, cansado=0, L_=None):
    """de costas: ele pisca a lanterna para a cidade preta"""
    N = qs(cod) if isinstance(cod, str) else cod; T = N / 24; X = telhado(N, hora); estrelinha(N); A, L = garoto(pos, 0); lua((*pos, 1), 150, .8); on = pisca_(tempos); clima and clima(X, N); ap = suave([(tempos[0][0] - .7, 0), (tempos[0][0] - .1, 1), (tempos[-1][0] + 1.1, 1), (tempos[-1][0] + 2.0, .25)]) if tempos[0][0] > .9 else (lambda t: 1.0)
    lan = Lanterna(N, lambda t: L(.34 + .04 * ap(t), -.15 - .15 * ap(t), .86 + .20 * ap(t)), lambda t: L(.34, -.30, 1.06) + np3((-6 * ap(t), -40, -22 * (1 - ap(t)) + 2.0)), on, 16000, 20)
    if E.AJUSTE[2] < .004: E.AJUSTE[2] = .0018
    def pose(A, t): cl = max(0, math.sin((t - tempos[0][0]) / .62 * 2 * math.pi)) * on(t); de_pe(A, L, t, frente=3 + 6 * cansado, baixa=-2 + 16 * cansado, lado=1.2 * math.sin(t * .8), ritmo=3.2); lan.pega(A, L, t, ombro=2 + 3 * ap(t)); A.solto('l', abre=10, frente=5, dobra=18, afasta=4)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(-20, -60, 4)); fecha_(A, N, 4)
    if galinha: g = B.Galinha([(-.62, 28.9)], giro=-12); g.K.update(vira=[(0, 0), (1.2, 0), (1.3, 30), (2.6, 30), (2.7, -15), (4, -15), (4.1, 10)], inclina=[(2.8, 0), (2.9, 16), (3.8, 0)])
    return N, T, A, L
@E.cena('l7', qs('l7'))
def l7(cache):
    """seis piscadas, e a espera"""
    N, T, A, L = sinal('l7', 'estrelas', PISCA6(2.75, .62)); voo(N, [(0, (.75, 31.2, 1.55)), (T, (.60, 30.7, 1.50))], [(0, (-.35, 24, 1.55)), (T, (-.4, 24, 1.6))], [(0, 27), (T, 28)], 4, lambda t: V(0, 28.7, 1.2))
QUADRO8 = ([(0, (.70, 30.9, 1.50)), (9, (.70, 30.9, 1.50))], [(0, (-.38, 24, 1.58)), (9, (-.38, 24, 1.58))], [(0, 28), (9, 28)])
def lua_cheia(d=(-.10, -.955, .285), r=15):
    m = K.tela('luz_lua', C.T + 'e_lua.png', 2.2); o = q.obj('lua_ceu', _disco(r, m)); p = EU + V(0, 0, 1.4) + V(*d).normalized() * 900; o.location = p; o.rotation_euler = (EU - p).to_track_quat('Z', 'Y').to_euler()
def _disco(r, m):
    me = D.meshes.new('lua_ceu'); P = [(0, 0, 0)] + [(r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)]; me.from_pydata(P, [], [(0, 1 + k, 1 + (k + 1) % 64) for k in range(64)]); u = me.uv_layers.new(name='UV')
    for l in me.loops: x, y, _ = P[l.vertex_index]; u.data[l.index].uv = (.5 + .49 * x / r, .5 + .49 * y / r)
    me.materials.append(m); return me
def garoa(X, N): CH.chuva(lambda t: (0, 27), lambda t: .8, lado=11, alto=5); CH.molha('laje') if 'laje' in D.materials else None
def nevoa(X, N): E.AJUSTE[2:6] = [.020, .034, .044, .062]
@E.cena('l8a', 60)
def l8a(cache): N, T, A, L = sinal(60, 'estrelas', [(.25 + i * .34, .17) for i in range(6)]); voo(N, *QUADRO8, 4, lambda t: V(0, 28.7, 1.2))
@E.cena('l8b', 66)
def l8b(cache): N, T, A, L = sinal(66, 'tempestade', [(.25 + i * .34, .17) for i in range(6)], clima=garoa); voo(N, *QUADRO8, 4, lambda t: V(0, 28.7, 1.2))
@E.cena('l8c', 66)
def l8c(cache): N, T, A, L = sinal(66, 'estrelas', [(.25 + i * .34, .17) for i in range(6)], clima=nevoa); voo(N, *QUADRO8, 4, lambda t: V(0, 28.7, 1.2))
@E.cena('l8d', 74)
def l8d(cache): N, T, A, L = sinal(74, 'luacheia', [(.25 + i * .34, .17) for i in range(6)], galinha=False, cansado=.7); lua_cheia(); voo(N, *QUADRO8, 4, lambda t: V(0, 28.7, 1.2))
@E.cena('l9', qs('l9'))
def l9(cache):
    """seis piscadas sem vontade, sentado, ombro caído"""
    N = qs('l9'); T = N / 24; telhado(N); estrelinha(N); caixotes(0, 29.02); A, L = garoto((0, 29.0), 0); lua((0, 29, 1), 150, 1.0); P = [(.9 + i * .52, .24) for i in range(6)]; ca = suave([(4.2, 0), (5.3, 1)]); lan = Lanterna(N, lambda t: L(.40, -.16, .74 - .12 * ca(t)), lambda t: L(.40, -.16, .7) + np3((-3, -30, 1 - 26 * ca(t))), pisca_(P), 220, 24)
    def pose(A, t): r = sentado_t(A, L, t, frente=20 + 6 * ca(t), baixa=14 + 14 * ca(t), lado=2, ritmo=4.0, resp=1.4); lan.pega(A, L, t, cot=.5, ombro=-2); maos_colo(A, L, r, t, so='l')
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(-10, -30, 0)); caras(A, pisca=[(0, .35)]); fecha_(A, N, 6)
    voo(N, [(0, (2.9, 32.2, 1.9)), (T, (2.5, 31.6, 1.8))], [(0, (-.6, 27, 1.15)), (T, (-.6, 27, 1.1))], [(0, 25), (T, 26)], 5, lambda t: V(0, 29, .9))
@E.cena('n5', qs('n5'))
def n5(cache):
    """ele fala com a gente e a Diretora sobe no ombro dele"""
    N = qs('n5'); T = N / 24; X = ES.escola('tarde'); s = X['s']; s.frame_start, s.frame_end = 0, N - 1; A, L = garoto((-1.0, 11.0), 20); ge = suave([(1.0, 0), (1.6, 1), (3.4, 1), (4.2, 0)]); po = 8.2; ch = suave([(po - .05, 0), (po + .15, 1), (po + .9, .25)])
    def pose(A, t):
        r = de_pe(A, L, t, frente=2, baixa=1, lado=-3.2 * ch(t) + 1.2 * math.sin(t * .9), vira=3 * math.sin(t * .7) - 16 * float(chave([(po + .5, 0), (po + 1.1, 1), (po + 2.2, 1), (po + 2.8, 0)], t)), inclina=3 * math.sin(t * .8) + 3 * ch(t)); A.solto('r', abre=10, frente=5, dobra=18, afasta=4); a0 = A.M.copy(); A.solto('l', abre=10, frente=5, dobra=18, afasta=4); a = A.M.copy(); k = ge(t)
        if k > 0: A.M = a0; A.braco('l', L(.36, .22, 1.02 + .03 * math.sin(t * 4)), un(L.E * .7 - Z), un(L.F * .7 + L.E * .3 + Z * .5), un(Z * .8 - L.E * .3), pose=CONVERSA, ombro=3); A.M = mistura(A, a, A.M, k)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); fala = [(t, max(0, .10 + .22 * abs(math.sin(t * 7.3)) * (.6 + .4 * math.sin(t * 2.1)))) for t in np.arange(.2, 11.8, .125)]; caras(A, boca=[(0, .02)] + fala + [(12.0, .03)], sorriso=[(0, .35), (po, .35), (po + .8, .9)], sobe=[(0, .2), (4, .35), (6, .1), (po, .2), (po + .3, .8), (po + 1.4, .2)]); m = V(*olhos(A, L, pose, 3.0)); omb = V(*L(.001, -.128, 0)); C0 = m + V(*(L.F * 1.75)) + V(0, 0, -.06)
    [A.olhar(f, C0 if not (po + .6) * 24 < f < (po + 2.4) * 24 else V(omb.x, omb.y, 1.35)) for f in range(0, N, 12)]; fecha_(A, N, 9)
    g = B.Galinha([(omb.x, omb.y)], giro=20); g.PES = dict(l=(.021, -.012), r=(-.021, .012)); alt = lambda t: 1.142 if t > po else (0.35 + .792 * sv((t - po + .55) / .55) + .10 * math.sin(math.pi * min(1, max(0, (t - po + .55) / .55)))); g.K.update(altura=[(t, alt(t)) for t in np.arange(po - .6, po + .2, 1 / 24)], asas=[(po - .6, 1), (po + .2, 1), (po + .7, 0)], agacha=[(po, 0), (po + .3, .035)], vira=[(po + .5, 0), (po + .7, 28), (po + 1.8, 28), (po + 1.9, 0), (po + 2.8, 0), (po + 2.9, -20)], inclina=[(po + 2, 0), (po + 2.1, 18)])
    voo(N, [(0, tuple(C0)), (T, tuple(C0 + V(*(L.F * .12))))], [(0, tuple(m + V(0, 0, -.12))), (po, tuple(m + V(0, 0, -.12))), (T, tuple(m + V(*(-L.E * .04)) + V(0, 0, -.08)))], [(0, 44), (T, 44)], 3.2, lambda t: m)

@E.cena('l12', qs('l12'))
def l12(cache):
    """macro do olho: três luzes, uma por palavra, e a lágrima"""
    N = qs('l12'); T = N / 24; telhado(N); A, L = garoto((0, 29.0), 0); lua((0, 29, 1.1), 150, 1.2); on = pisca_([(.45, .45), (1.25, .45), (2.05, .45)])
    def pose(A, t): de_pe(A, L, t, frente=2, baixa=-3, vida=.15, resp=.3)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); o = V(*olhos(A, L, pose, 1)) + V(*(L.E * .031)); A.olhar(0, V(o.x - .25, 20, 1.45)); caras(A, sobe=[(0, .3), (2.4, .7)], pisca=[(0, .02), (2.6, .02), (2.72, .95), (2.86, .05), (T, .12)]); A.estado(0, .15, .2); A.ligar()
    p = o + V(-1.75, -1.75, 1.35); z = K.luz('resp', 'area', p, 3, (1, .86, .62), o, .16, reflete=False); K.luz('ench', 'area', o + V(.6, -1.0, .5), 3.0, (.55, .70, 1), o, .5, reflete=False); m = q.emissor('luz_resp', (255, 226, 176), 26); d = q.torno('resp_d', [(0, 0), (.75, 0)], m, 24); d.location = p; d.rotation_euler = (o - p).to_track_quat('Z', 'Y').to_euler()
    # a lágrima: uma gota que nasce na pálpebra e desce colada na pele (o ponto certo vem de um raio contra o rosto em cada quadro)
    sc = bpy.context.scene; g = q.torno('lagrima', [(0, -.0021), (.0013, -.0016), (.0017, -.0004), (.0013, .0010), (.0005, .0024), (0, .0030)], K.cor('gota_l', (214, 176, 160), .03), 20)
    H = {}; g.location = (0, 0, -30)
    for f in range(int(2.95 * 24) + 1, N):
        u = f / 24 - 2.95; s_ = .019 * (1 - math.exp(-u * .75)) + .0015 * u; sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ok, h, n, _i, ob, _m = sc.ray_cast(dg, V(o.x + .003 + .10 * s_, o.y - .10, o.z - .0135 - s_), V(0, 1, 0))
        if ok: H[f] = (h + n * .0007, min(1, u / .5))
    print('LAGRIMA', len(H), 'pontos')
    for f in range(N): p_, e_ = H.get(f, (V(0, 0, -30), .01)); g.location = p_; g.scale = [e_] * 3; g.keyframe_insert('location', frame=f); g.keyframe_insert('scale', frame=f)
    for f in range(N): k = on(f / 24); z.data.energy = .001 + 2.2 * k; z.data.keyframe_insert('energy', frame=f); d.scale = [max(.001, k)] * 3; d.keyframe_insert('scale', frame=f); E.cam(f, o + V(.05, -.36 + .012 * f / N, .012), o + V(.004, 0, -.002), 100, .345, 7)
