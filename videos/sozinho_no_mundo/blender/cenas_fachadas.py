"""rua e fachadas: a queda (a8), a noite que não acende (c1), quartel vazio (d2), fumaça na janela (d3), saída do hospital (d7), uma semana antes (e8, e9), casa e shopping (f2, f3), a chuva apaga o fogo (g10)"""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, cidade3d as C, atuar, veiculos as W, bichos as B
from poses import *
from cenas_cidade import qs, chave, voo, avenida, menino, mira
from cenas_mercado import caras, suave
from cenas_escola import garoto, fecha_
from cenas_onca import de_pe, np3
from lucia import anda
D = bpy.data; V = lambda *a: Vector(a); un = atuar.un; curva = atuar.curva; rnd = np.random.default_rng
def quadros(s, N): s.frame_start, s.frame_end = 0, N - 1; return N / 24
@E.cena('a8', qs('a8'))
def a8(cache):
    """três semanas antes, a rua ainda viva: pedala sem capacete, a roda acha o buraco; corte seco para a roda girando no céu"""
    N = qs('a8'); s, M, _ = avenida('dia', perto=-24); T = quadros(s, N); c1 = int(4.35 * 24); E.CORTES.append(c1)
    an = [(0, 1), (4.35, 1 + 4.35 * 4.1), (T, 1 + 4.35 * 4.1 + .3)]; A, v = menino('Bicicleta', [(-.6, -48), (-.2, -34), (.1, -20), (.2, -8)], an, N, casa=True, K=dict(olha=[(.6, 0), (1.5, -22), (2.7, -24), (3.5, 0)], baixa=[(3.2, 0), (4.0, 10)])); mira(A, v, N, [(0, None), (.9, (7, -30, 1.4)), (3.1, None)]); caras(A, sorriso=[(0, .55), (3.6, .6), (4.0, .1)], boca=[(0, .16), (3.8, .12), (4.1, .55)], sobe=[(3.8, 0), (4.1, 1)]); A.ligar()
    o = lambda t: v.onde(t)[1]; b = v.onde(4.42)[1]; bu = K.cor('buraco', (16, 15, 14), .95); bo = K.cor('buraco_b', (58, 56, 54), .95); r = rnd(2)
    for nm, R0, m, z in (('buraco_b', .52, bo, .006), ('buraco', .40, bu, .009)):
        P = [(b[0] + math.cos(a) * R0 * (1 + .16 * math.sin(3 * a + 1) + .08 * math.sin(7 * a)), b[1] + .35 + math.sin(a) * R0 * .8 * (1 + .14 * math.sin(4 * a)), z) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]; me = D.meshes.new(nm); me.from_pydata(P, [], [list(range(40))]); me.materials.append(m); D_ = D.objects.new(nm, me); s.collection.objects.link(D_)
    for x, y, g, vv, qm in ((8.9, -38, 180, .9, 'visitante_a'), (-8.8, -22, 0, .8, 'vizinha_mi')): p = K.Gente(qm, (x, y, .15), g, 1.7); p.gravar(0, N - 1, lambda t, p=p, x=x, y=y, g=g, vv=vv: anda(p, t, [(x, y), (x, y + (6 if g else -6)), (x, y + (12 if g else -12))], vv, .56))
    P = {k.split('.')[0]: v_ for k, v_ in W.pega('bic_quadro', 'bic_roda_f', 'bic_roda_t', 'bic_pedivela').items()}; M0 = Matrix.Translation((0, -6, 14)) @ Matrix.Rotation(math.radians(78), 4, 'Y') @ Matrix.Rotation(math.radians(8), 4, 'X')
    for n, ob in P.items():
        pv = Vector(ob['piv']); ob.rotation_mode = 'XYZ'; piv = q.vazio('tomb_' + n); piv.matrix_world = M0 @ Matrix.Translation(pv); ob.parent = piv; ob.location = (0, 0, 0)
        for f in range(c1, N): ob.rotation_euler = (-.52 * (f - c1) * math.exp(-.012 * (f - c1)) if n == 'bic_roda_f' else 0, 0, 0); ob.keyframe_insert('rotation_euler', frame=f)
    ce = M0 @ Vector(P['bic_roda_f']['piv']); tt = np.linspace(0, T, 40)
    for f in range(N):
        t = f / 24
        if f < c1: k = t / 4.35; p = V(o(t)[0] + 2.9 - .5 * k, o(t)[1] + 1.7 + .5 * k, 1.05 - .35 * k ** 3); E.cam(f, p, V(o(t)[0], o(t)[1] - .1, .92 - .18 * k ** 3), 31, (V(*o(t), 1.1) - p).length, 4)
        else: k = (f - c1) / (N - c1); p = ce + V(.25, .10, -1.5); E.cam(f, p, ce + V(.02, 0, 0), 42 - 3 * k, 1.5, 6)
def quarto_noite(N, chapa):
    """a janela do quarto dele por dentro, a cidade lá fora (chapa pintada pelo próprio motor)"""
    from cenas_hospital import hospital
    s = hospital('noite', ventilador=False); quadros(s, N); m = K.tela('tela_' + chapa, C.T + chapa + '.png', 1.0); K.quadro('tela_cidade', 26, 26 * 9 / 16, m, (0, 14, 3.6)); return s
for nm, h, y in (('plt', 'tarde', 0), ('pln', 'noite', 0)):
    @E.cena(nm, 1)
    def _p(cache, h=h):
        s, M, _ = avenida(h, perto=-20, cruz=60); quadros(s, 1); s['expo'] = dict(tarde=.35, noite=1.0)[h]; E.cam(0, V(3.4, -84, 25), V(1.0, 40, 16.5), 26, 90, 11)
def _c1(cache, hora):
    """em silhueta na janela: o sol some e a cidade não acende (tarde e noite saem em duas fitas e a edição funde uma na outra)"""
    N = qs('c1'); T = N / 24; s = quarto_noite(N, 'cidade_tarde' if hora else 'cidade_noite'); s['expo'] = 1.0 if hora else 1.9; pos = (-.42, 1.18); A, L = garoto(pos, 180) if False else (None, None); A = E.ator((*pos, 0), 180); L = Lugar(pos, 180); __import__('cenas_hospital').pijama()
    def pose(A, t): corpo(A, L, t, .735, frente=4, baixa=-2, vira=curva(t, [(0, 10), (2.0, 14), (4.0, -14), (T, -4)]), resp=1.3, ritmo=3.4); pes_em_pe(A, L); [A.braco(l, np.array([pos[0] - e * .20, 1.90, 1.02]), un(-L.E * -e * .5 - Z), un(L.F * .9 + Z * .05), -Z, pose='mesa', ombro=3) for l, e in LADOS]
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(1, 12, 3)); A.ligar()
    K.luz('contra', 'area', (-.2, 2.7, 1.9), 34 if hora else 7.5, (1, .62, .34) if hora else (.42, .58, 1), (-.4, 0, 1.0), 1.9, 1.2, reflete=False)
    for f in range(N): k = f / N; E.cam(f, V(.30 - .10 * k, -1.45 + .12 * k, 1.50), V(-.12, 2.0, 1.52), 27, 2.6, 5)
@E.cena('c1t', qs('c1'))
def c1t(cache): _c1(cache, 1)
@E.cena('c1n', qs('c1'))
def c1n(cache): _c1(cache, 0)
@E.cena('d2', qs('d2'))
def d2(cache):
    """quartel vazio: capacetes no gancho, botas alinhadas, o telefone e o caminhão parado"""
    N = qs('d2'); s = K.novo(.12, forca=.06); T = quadros(s, N); s['expo'] = 1.15; pa, ch, te = K.tx('painted_plaster_wall', 2.2, 'par_q', .85), K.tx('concrete_floor_worn_001', 2.4, 'chao_q', .55, .4), K.cor('teto_q', (150, 152, 150), .9); K.sala(-6, 8, -3.2, 4.2, 4.4, pa, ch, te, barra=None); ve = K.cor('verm_q', (150, 12, 12), .22, spec=.6); cr = K.cor('cromo_q', (205, 208, 212), .14, 1); pr = K.cor('preto_q', (16, 16, 18), .55); bo = K.cor('borracha_q', (22, 22, 24), .40); am = K.cor('amar_q', (226, 178, 30), .5); br = K.cor('branco_q', (228, 226, 220), .4); vi = K.cor('vidro_q', (12, 18, 24), .05, spec=.8); q.caixa('faixa_q', (1, 4.19, .55), (14, .012, 1.1), K.cor('faixa_vm', (128, 24, 20), .6), bisel=0)
    q.caixa('banco', (-1.9, 3.72, .44), (5.4, .42, .05), K.tx('oak_veneer_01', 1.2, 'mad_q', .5)); [q.caixa('banco_p', (x, 3.72, .21), (.06, .34, .42), pr) for x in (-4.3, -2.7, -1.1, .5)]; q.caixa('regua', (-1.9, 4.16, 1.72), (5.4, .03, .12), K.tx('oak_veneer_01', 1.2, 'mad_q2', .5))
    for i in range(7):
        x = -4.2 + .78 * i
        for d in (-.085, .085):                                                   # botas em pé, bico para a frente
            q.torno('cano', [(0, 0), (.056, 0), (.058, .05), (.052, .14), (.060, .30), (.066, .36), (.060, .365), (.052, .33), (.046, .16), (0, .15)], bo, 28, (x + d, 3.30, .02)); q.caixa('bico', (x + d, 3.215, .052), (.098, .20, .085), bo, bisel=.034, seg=5); q.caixa('sola', (x + d, 3.245, .012), (.108, .285, .024), pr, bisel=.010); q.torno('friso', [(.0665, .335), (.0685, .345), (.0665, .355)], am, 28, (x + d, 3.30, .02))
        q.tubo('gancho', [(x, 4.14, 1.72), (x, 4.03, 1.70), (x, 4.0, 1.75)], .009, cr); c = V(x, 3.96, 1.60); q.torno('capac', [(0, .150), (.05, .145), (.10, .115), (.128, .055), (.134, 0), (.185, -.012), (.188, -.004), (.135, .012)], ve if i % 3 else br, 40, tuple(c), (math.radians(28), 0, 0)); q.caixa('crista', tuple(c + V(0, -.03, .125)), (.018, .20, .035), ve if i % 3 else br, bisel=.008, giro=(math.radians(28), 0, 0)); q.caixa('frente_c', tuple(c + V(0, -.135, .03)), (.062, .008, .07), am, bisel=.012, giro=(math.radians(10), 0, 0))
    q.caixa('tel_b', (2.02, 4.13, 1.42), (.20, .07, .27), ve, bisel=.018); q.caixa('tel_f', (1.965, 4.075, 1.43), (.050, .05, .23), ve, bisel=.018); [q.caixa('tel_c', (1.965, 4.060, z), (.060, .062, .062), ve, bisel=.022) for z in (1.335, 1.525)]; [q.caixa('tecla', (2.045 + .024 * i, 4.092, 1.47 - .026 * j), (.018, .008, .018), br, bisel=.004) for i in range(3) for j in range(4)]; q.tubo('fio_t', [(1.965 + .010 * math.cos(a), 4.07 + .010 * math.sin(a), 1.30 - .0042 * a + .0008 * a * a * .12) for a in np.linspace(0, 44, 240)], .0028, ve)
    x0 = 3.35; q.caixa('cab', (x0 + 1.7, .55, 1.75), (3.4, 2.4, 2.1), ve, bisel=.10, seg=5); q.caixa('corpo_c', (x0 + 5.6, .55, 1.7), (4.4, 2.45, 2.5), ve, bisel=.05); q.caixa('parachoque', (x0 - .10, .55, .62), (.34, 2.5, .42), cr, bisel=.05, seg=4); q.caixa('grade_f', (x0 - .012, .55, 1.12), (.03, 1.25, .42), pr, bisel=.01); [q.caixa('lam', (x0 - .035, .55, .96 + .062 * i), (.02, 1.2, .022), cr, bisel=.004) for i in range(6)]; q.caixa('para_b', (x0 - .006, .55, 2.10), (.03, 2.05, .92), vi, bisel=.05, seg=4); q.caixa('coluna_v', (x0 - .025, .55, 2.10), (.02, .04, .92), ve); q.caixa('janela_v', (x0 + .75, 1.752, 2.15), (.95, .02, .72), vi, bisel=.05); q.caixa('faixa_c', (x0 + 3.7, 1.765, 1.32), (7.2, .012, .20), br, bisel=0); le = K.quadro('nome_c', 1.75, .325, K.foto('m_bomb', C.T + 'bombeiros.png', .35), (x0 - .020, .55, 1.52)); le.rotation_euler = (0, 0, -math.pi / 2)
    for y in (-.38, 1.48): q.torno('farol', [(0, .05), (.09, .045), (.125, .02), (.135, -.01), (.135, -.05)], K.cor('farol_q', (196, 206, 214), .06, spec=.8), 36, (x0 - .02, y, 1.10), (0, -math.pi / 2, 0)); q.torno('aro_f', [(.133, .03), (.152, .02), (.150, -.03), (.133, -.03)], cr, 36, (x0 - .02, y, 1.10), (0, -math.pi / 2, 0))
    q.caixa('giro_b', (x0 + .75, .55, 2.88), (.42, 1.7, .10), pr, bisel=.02); [q.caixa('giro_l', (x0 + .75, y, 2.99), (.34, .52, .14), K.cor('giro_v', (120, 10, 10), .08, spec=.8), bisel=.04, seg=4) for y in (0, 1.1)]
    for xx in (x0 + 1.05, x0 + 5.8):
        for y in (1.62, -.52): q.torno('pneu', [(.24, .14), (.42, .15), (.50, .11), (.52, 0), (.50, -.11), (.42, -.15), (.24, -.14)], bo, 48, (xx, y, .52), (math.pi / 2, 0, 0)); q.torno('roda_q', [(0, .10), (.08, .11), (.12, .06), (.20, .05), (.25, .12), (.25, -.10), (0, -.10)], cr, 40, (xx, y, .52), (-math.pi / 2, 0, 0))
    K.quadro('marca_q', .62, .155, K.foto('m_hryz_q', 'placa_hryz.png' if __import__('os').path.exists(K.TEX + 'placa_hryz.png') else 'placa_hryz.jpg', .5), (2.75, 4.185, 2.35)); K.luz('porta_l', 'area', (-5.2, -2.6, 3.0), 210, (.80, .90, 1), (0, 3, 1), 2.4, 2.4, reflete=False); K.luz('alto_l', 'area', (1.0, .8, 4.2), 60, (1, .95, .86), (1, 3, 0), 3.0, 1.2, reflete=False)
    voo(N, [(0, (-4.3, -.2, .95)), (T, (-1.0, -.9, 1.30))], [(0, (-2.7, 3.7, .86)), (T, (2.75, 2.4, 1.28))], [(0, 28), (T, 23)], 7, lambda t: V(-2.6 + 4.6 * t / T, 3.4, 1.0))
@E.cena('d3', qs('d3'))
def d3(cache):
    """teleobjetiva por cima dos telhados: a coluna de fumaça entra na edição, entre os prédios"""
    N = qs('d3'); s, M, _ = avenida('dia', perto=-200, raio=1, cruz=60); T = quadros(s, N); voo(N, [(0, (3.2, -92, 26)), (T, (3.2, -92, 26.4))], [(0, (-1.0, 60, 23)), (T, (-1.6, 60, 23.6))], [(0, 58), (T, 66)], 11)
@E.cena('g10', qs('g10'))
def g10(cache):
    """do telhado, depois da chuva: do outro lado do bairro a fumaça vira vapor (edição)"""
    from cenas_telhado import telhado
    N = qs('g10'); T = N / 24; telhado(N, 'chuva'); voo(N, [(0, (-1.0, 31.0, 1.75)), (T, (-.5, 30.7, 1.70))], [(0, (-10, -40, 8.0)), (T, (-10, -40, 8.6))], [(0, 46), (T, 52)], 11)
@E.cena('d7', qs('d7'))
def d7(cache):
    """de costas: o apoio dos pés empurra a porta, a luz estoura e a cidade aparece"""
    N = qs('d7'); s, M, _ = avenida('dia', perto=-18, raio=26); T = quadros(s, N); y0 = -38.0; pa, ch = K.cor('hall_p', (92, 104, 110), .8), K.tx('terrazzo_tiles', 1.4, 'hall_c', .35); al = K.cor('hall_al', (70, 76, 82), .35, 1); q.caixa('hall_chao', (0, y0 - 3.2, .012), (4.2, 6.4, .024), ch, bisel=0); K.luz('hall_l', 'area', (0, y0 - 5.9, 2.5), 26, (.70, .84, 1), (0, y0, .8), 1.4, reflete=False); q.caixa('hall_teto', (0, y0 - 3.2, 2.72), (4.4, 6.6, .12), pa, bisel=0); [q.caixa('hall_par', (x, y0 - 3.2, 1.35), (.14, 6.6, 2.75), pa, bisel=0) for x in (-2.1, 2.1)]; q.caixa('hall_fun', (0, y0 - 6.5, 1.35), (4.4, .14, 2.75), pa, bisel=0); [q.caixa('hall_fr', (x, y0, 1.35), (1.02, .14, 2.75), pa, bisel=0) for x in (-1.56, 1.56)]; q.caixa('hall_ver', (0, y0, 2.46), (2.2, .14, .52), pa, bisel=0)
    ab = suave([(.75, 0), (1.9, 1)]); fo = K.cor('porta_fosca', (150, 164, 170), .5)
    for e in (-1, 1):
        pv = q.vazio(f'piv{e}', (e * 1.05, y0, 0)); q.PAI[0] = pv; q.caixa('folha_d', (-e * .52, 0, 1.10), (1.02, .045, 2.16), fo, bisel=.006); q.caixa('barra_a', (-e * .52, -.055, 1.02), (.80, .035, .05), al, bisel=.01); q.caixa('chapa', (-e * .52, -.026, .22), (.98, .006, .36), al, bisel=0); q.PAI[0] = None
        for f in range(N): pv.rotation_euler = (0, 0, -e * math.radians(-88) * ab(f / 24)) if False else (0, 0, e * math.radians(-86) * ab(f / 24)); pv.keyframe_insert('rotation_euler', frame=f)
    A, v = menino('Cadeira', [(0, y0 - 2.2), (0, y0 - .4), (0, y0 + 3)], [(0, .1), (.75, .95), (1.5, 1.5), (T, 2.4)], N, K=dict(frente=[(0, 14), (.9, 20), (1.8, 6)], baixa=[(0, 12), (.9, 12), (1.8, -8)])); mira(A, v, N, [(0, None)]); A.ligar(); E.EXPO[:] = [(0, .9), (20, 1.0), (32, 2.2), (N - 8, .55), (N, .5)]; voo(N, [(0, (.10, y0 - 4.7, 1.30)), (T, (.06, y0 - 3.6, 1.36))], [(0, (0, y0, 1.12)), (T, (0, y0 + 6, 1.5))], 25, 5, lambda t: V(0, y0 - 1, 1))
# ------------------------------------------------------------------ uma semana antes
def vultos(quem, alt, n=8):
    """silhuetas chatas de uma pessoa de verdade andando de lado (n fases) + parada com telefone + parada com caneca"""
    g = K.Gente(quem, (0, 0, 0), 90, alt); L = []; m = D.materials.get('vulto') or K.cor('vulto', (34, 20, 12), .95)
    def tel(t): g.em_pe(t, (0, 0), 90, frente=3, cabeca=(8, 0, 0)); h = g.P('head'); g.braco('r', h + g.F * .03 - g.E * .10 + Z * .02, un(-g.E * .4 - Z + g.F * .5), un(Z * .8 - g.F * .3), un(g.E), 'segura'); g.solto('l', abre=10, frente=5, dobra=25, afasta=5)
    def can(t): g.em_pe(t, (0, 0), 90, frente=2, cabeca=(12, 0, 0)); h = g.P('spine_03'); [g.braco(l, h + g.F * .27 + g.E * e * .05 + Z * .10, un(g.E * e * .7 - Z), un(g.F * .3 + Z * .4 - g.E * e * .7), un(-g.E * e), 'segura') for l, e in LADOS]
    for i in range(n + 2):
        t = i * (1.16 / 1.05) / n; g.gravar(0, 1, (lambda _: anda(g, t, [(-4, 0), (0, 0), (6, 0)], 1.05, .58)) if i < n else (lambda _: tel(0)) if i == n else (lambda _: can(0))); bpy.context.scene.frame_set(0); dg = bpy.context.evaluated_depsgraph_get(); P, F, k = [], [], 0; ox = g.P('pelvis')[0]
        for o in g.O.values():
            e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation); tr = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', tr); P.append(co); F.append(tr.reshape(-1, 3) + k); k += len(co); e.to_mesh_clear()
        P = np.concatenate(P); F = np.concatenate(F); P[:, 0] -= ox; P[:, 1] *= .01; me = D.meshes.new(f'vulto_{quem}{i}'); me.from_pydata(P.tolist(), [], F.tolist()); me.materials.append(m); L.append(me)
    for o in list(g.O.values()): D.objects.remove(o, do_unlink=True)
    r = g.arm
    while r.parent: r = r.parent
    for o in [x for x in D.objects if x == g.arm or x == r]: D.objects.remove(o, do_unlink=True)
    return L
JW, JH, VAO, AND = 1.75, 1.42, 3.05, 2.95
def fachada(N, cols, ands, fecha=None, expo=.55, sem=3):
    """parede de prédio à noite com janelas acesas; fecha[(c, a)] = segundo em que a cortina fecha (a luz apaga 1 s depois)"""
    s = K.novo(.16, neblina=.002, cor_neblina=(.02, .034, .062), ceu='qwantani_night_puresky', forca=1.0, cor=(.8, .9, 1), sol=.9, sol_cor=(.50, .68, 1), sol_dir=(.45, .55, -.72)); quadros(s, N); s['expo'] = expo; r = rnd(sem); T = N / 24; pa = K.tx('painted_plaster_wall', 2.6, 'par_f', .9, cor=(200, 196, 188)); pe = K.cor('peit', (150, 150, 146), .8); al = K.cor('alu_f', (176, 180, 184), .35, 1); pr = K.cor('pre_f', (24, 25, 28), .5); es = K.cor('escuro_f', (10, 11, 14), .9); X = lambda c: (c - (cols - 1) / 2) * VAO; Zb = lambda a: 4.4 + a * AND; Lt = cols * VAO + 3.0; topo = Zb(ands) - .1
    zs = [0] + [z for a in range(ands) for z in (Zb(a), Zb(a) + JH)] + [topo + .8]
    for i in range(0, len(zs), 2): q.caixa('par_h', (0, .11, (zs[i] + zs[i + 1]) / 2), (Lt, .22, zs[i + 1] - zs[i]), pa, bisel=0)
    xs = [-Lt / 2] + [x for c in range(cols) for x in (X(c) - JW / 2, X(c) + JW / 2)] + [Lt / 2]
    for a in range(ands):
        for i in range(0, len(xs), 2): q.caixa('par_v', ((xs[i] + xs[i + 1]) / 2, .11, Zb(a) + JH / 2), (xs[i + 1] - xs[i], .22, JH), pa, bisel=0)
        q.caixa('faixa_f', (0, -.02, Zb(a) - .62), (Lt, .06, .12), pe, bisel=.01)
    q.caixa('platib', (0, .02, topo + .84), (Lt + .1, .34, .10), pe, bisel=.01); VU = [vultos('visitante_a', 1.72), vultos('mae_au', 1.62), vultos('mendes', 1.78), vultos('vizinha_mi', 1.60)]; J = [(c, a) for a in range(ands) for c in range(cols)]
    for j, (c, a) in enumerate(J):
        x, z = X(c), Zb(a); q.caixa('peit', (x, -.05, z - .03), (JW + .18, .14, .06), pe, bisel=.008)
        for dx, dz, w, h in ((-JW / 2 + .025, JH / 2, .05, JH), (JW / 2 - .025, JH / 2, .05, JH), (0, JH / 2, .045, JH), (0, .025, JW, .05), (0, JH - .025, JW, .05)): q.caixa('esq', (x + dx, .06, z + dz), (w, .05, h), al, bisel=.004)
        im = int(r.integers(4)); fo = 1.0 * r.uniform(.75, 1.15); q.caixa('fundo_j', (x, .60, z + JH / 2), (JW + .3, .02, JH + .3), es, bisel=0); luzj = K.quadro(f'tela_j{j}', JW + .1, JH + .1, K.tela(f'tela_mj{j}', C.T + f'cort_luz{im}.png', 1.5 * fo), (x, .42, z + JH / 2)); tf = (fecha or {}).get((c, a)); fr = lambda t: max(0, round(t * 24))
        if tf is not None:
            K.liga(luzj, [(0, 1), (fr(tf), 1), (fr(tf + .75), .42), (fr(tf + 1.25), .42), (fr(tf + 1.25) + 1, 0)]); cm = K.tx('rough_linen', .6, f'pano_f{j % 3}', cor=((150, 120, 92), (120, 128, 140), (152, 138, 118))[j % 3])
            for e in (-1, 1):                                                     # duas folhas de cortina que correm até o meio
                n = 60; U = np.linspace(0, 1, n); P = [(u * (JW / 2 + .04), .022 * math.sin(u * 46), zz) for zz in (0, JH + .06) for u in U]; me = D.meshes.new('cort_f'); me.from_pydata(P, [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); me.materials.append(cm); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = D.objects.new('cort_f', me); s.collection.objects.link(o); o.location = (x + e * (JW / 2 + .03), .20, z - .03)
                for f, k in ((0, .16), (fr(tf - .1), .16), (fr(tf + .75), 1.0)): o.scale = (-e * k, 1, 1); o.keyframe_insert('scale', frame=f)
        P = VU[(j * 3 + a) % 4]; tipo = ('anda', 'anda', 'tel', 'anda', 'can', 'anda')[(j * 5 + 2 * a) % 6]; al_ = JW / 2 - .22; zp = z - .58; obs = []; fase = r.uniform(0, 4); vel = r.uniform(.42, .60)
        for i, me in enumerate(P):
            if (i < 8) != (tipo == 'anda') or (i == 8 and tipo != 'tel') or (i == 9 and tipo != 'can'): continue
            o = D.objects.new('vulto', me); s.collection.objects.link(o); obs.append(o)
        ult = None
        for f in range(N):
            t = f / 24 + fase; per = 4 * al_ / vel; u = (t % per) / per; dir_ = 1 if u < .5 else -1; px = al_ * (4 * u - 1 if u < .5 else 3 - 4 * u); k = int(t * vel / 1.16 * 8) % 8 if tipo == 'anda' else 0
            if tipo != 'anda': px = .16 * math.sin(t * .9); dir_ = 1 if (j % 2) else -1
            if tf is not None and f / 24 > tf - .3: w = min(1, (f / 24 - tf + .3) / .9); px = px + (0 - px) * w
            o = obs[k]; o.location = (x + px, .385, zp + .010 * math.sin(t * 7)); o.scale = (dir_, 1, 1); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
            if k != ult: [K.some(b, [(f, int(b is o))]) for b in obs] if len(obs) > 1 else None; ult = k
        if r.random() < .35: q.caixa('ar', (x + .2, -.22, z - .62), (.80, .32, .52), K.cor('ar_c', (206, 206, 200), .5), bisel=.02); q.torno('ar_v', [(0, 0), (.19, 0), (.19, .01), (0, .01)], pr, 32, (x + .06, -.385, z - .62), (math.pi / 2, 0, 0), liso=False)
    K.luz('rua_l', 'area', (-6, -9, 1.2), 160, (.45, .60, 1), (0, 0, 9), 5, reflete=False); return s, X, Zb
@E.cena('e8', qs('e8'))
def e8(cache):
    """silhuetas por trás das cortinas: todo mundo acordado, andando em círculo"""
    N = qs('e8'); T = N / 24; s, X, Zb = fachada(N, 6, 4); voo(N, [(0, (-5.2, -9.6, 7.0)), (T, (1.0, -8.4, 9.2))], [(0, (-3.4, 0, 7.9)), (T, (2.0, 0, 9.4))], [(0, 31), (T, 33)], 9)
@E.cena('e9', qs('e9'))
def e9(cache):
    """uma por uma fecham a cortina e a luz apaga; a última fica sozinha no meio do escuro"""
    N = qs('e9'); T = N / 24; r = rnd(8); J = [(c, a) for a in range(4) for c in range(6)]; ul = (3, 2); ou = [j for j in J if j != ul]; r.shuffle(ou); fe = {tuple(j): .5 + 4.4 * (i / 22) ** .8 for i, j in enumerate(ou)}; fe[ul] = T - 2.2
    s, X, Zb = fachada(N, 6, 4, fe, .55); m = V(X(3), 0, Zb(2) + .7); voo(N, [(0, (.6, -8.6, 8.6)), (T, (0, -17.5, 8.0))], [(0, (.6, 0, 9.6)), (T, (.4, 0, 9.4))], [(0, 38), (T, 36)], 9)
@E.cena('f2', qs('f2'))
def f2(cache):
    """a mão para a um palmo da maçaneta e volta"""
    N = qs('f2'); s, M, _ = avenida('dia', perto=-20, raio=18); T = quadros(s, N); s['expo'] = .95; K.luz('rebate_f2', 'area', (8.2, -17.2, 2.4), 60, (1, .95, .88), (10.4, -19, 1.1), 1.6, reflete=False); y = -19.0; x = 10.60; ma = K.tx('stained_pine', 1.1, 'mad_porta', .45, cor=(120, 66, 38)); la = K.cor('latao_f2', (190, 150, 78), .22, 1); q.caixa('p_folha', (x - .05, y, 1.10), (.06, .92, 2.16), ma, grao='z', bisel=.006); [q.caixa('p_almof', (x - .084, y + dy, z), (.016, .34, h), ma, grao='z', bisel=.010) for dy in (-.21, .21) for z, h in ((.52, .66), (1.52, .98))]; bra = K.cor('batente_f2', (226, 224, 216), .5); [q.caixa('batente', (x - .06, y + e * .51, 1.12), (.10, .10, 2.26), bra) for e in (-1, 1)]; q.caixa('batente', (x - .06, y, 2.29), (.10, 1.12, .10), bra); q.caixa('soleira', (x - .20, y, .165), (.36, 1.05, .05), K.tx('concrete_pavers', 1, 'sol_f2', .8)); q.torno('espelho', [(0, .012), (.030, .010), (.032, 0)], la, 36, (x - .080, y + .37, 1.08), (0, -math.pi / 2, 0)); q.torno('macaneta', [(0, .070), (.022, .066), (.031, .050), (.028, .034), (.013, .022), (.013, 0)], la, 36, (x - .080, y + .37, 1.08), (0, -math.pi / 2, 0)); q.caixa('fechadura', (x - .083, y + .37, .98), (.004, .034, .075), la, bisel=.006); q.torno('olho_m', [(0, .008), (.010, .007), (.012, 0)], la, 20, (x - .082, y, 1.58), (0, -math.pi / 2, 0))
    [q.caixa('cap', (x - .55 + .10 * i, y - .62, .162), (.5, .02, .004), K.tx('rough_linen', .5, 'cap_f2')) for i in range(0)]; pos = (x - .82, y + .28); A, L = garoto(pos, 90); al = np.array([x - .165, y + .36, 1.09]); vai = suave([(.5, 0), (1.9, 1), (3.0, 1), (4.2, 0)]); tr = lambda t: .004 * math.sin(t * 34) * vai(t)
    def pose(A, t):
        k = vai(t); r = corpo(A, L, t, .74, frente=3 + 5 * k, baixa=8 + 10 * k - 6 * (t > 3.4), vira=0, resp=1.5, ritmo=2.8); pes_em_pe(A, L); [A.solto(l, abre=10, frente=5, dobra=18, afasta=4) for l in 'lr']; M0 = A.M.copy(); dd = un(L.F + Z * .02 + L.E * .05); A.braco('r', al - dd * (.235 + .10 * (1 - k)) + np.array([0, tr(t), tr(t + 1)]), un(-L.E * .5 - Z), dd, un(-Z * .55 + L.E * .8), pose=atuar.POSES['solta'] if hasattr(atuar, 'POSES') and 'solta' in getattr(atuar, 'POSES', {}) else 'solta', ombro=5); A.M = mistura(A, M0, A.M, k)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(*al)); A.olhar(80, V(x, y, 1.55)); caras(A, sobe=[(0, .2), (2, .7)], boca=[(0, .05)]); fecha_(A, N, 5); voo(N, [(0, (x - .52, y + 1.12, 1.28)), (T, (x - .56, y + 1.20, 1.29))], [(0, (x - .30, y + .30, 1.10)), (T, (x - .33, y + .26, 1.12))], 30, 3.2, lambda t: V(x - .14, y + .37, 1.08))
from captura import mistura
@E.cena('f3', qs('f3'))
def f3(cache):
    """da porta do shopping: a escada rolante parada some no breu"""
    N = qs('f3'); s = K.novo(.14, neblina=.045, cor_neblina=(.004, .006, .010), forca=.004); T = quadros(s, N); s['expo'] = 1.9; ch = K.tx('terrazzo_tiles', 1.6, 'chao_s', .12, .2); pa, te = K.cor('par_s', (120, 124, 130), .6), K.cor('teto_s', (60, 62, 66), .9); pr = K.cor('borr_s', (14, 14, 16), .35); al = K.cor('alu_s', (180, 184, 188), .28, 1); vd = K.cor('vid_s', (60, 78, 84), .04, spec=.9); q.caixa('chao', (0, 8, -.05), (16, 30, .1), ch, bisel=0); q.caixa('teto', (0, 2.0, 5.2), (16, 14, .2), te, bisel=0); [q.caixa('par', (x, 8, 5), (.2, 30, 10), pa, bisel=0) for x in (-7.9, 7.9)]; q.caixa('mez', (0, 16.6, 4.35), (16, 7, .5), pa, bisel=0)
    p, h, n = .40, .20, 23; dy0 = 3.2
    for ex in (-.82, .82):
        for i in range(n): y, z = dy0 + i * p, (i + 1) * h; q.caixa('deg', (ex, y + p / 2, z - .03), (1.0, p, .06), al, bisel=.004); q.caixa('esp', (ex, y + .012, z - h / 2), (1.0, .02, h), al, bisel=0); [q.caixa('ran', (ex + .031 * k, y + p / 2, z + .003), (.012, p - .02, .008), pr, bisel=0) for k in range(-15, 16)] if i < 9 else None; q.caixa('amar', (ex, y + .010, z + .006), (.98, .022, .004), K.cor('am_s', (214, 170, 30), .5), bisel=0)
        q.caixa('chapa_s', (ex, dy0 - .55, .012), (1.04, 1.1, .024), al, bisel=.003)
    a = math.atan2(h, p); Lh = n * math.hypot(p, h); cy, cz = dy0 + n * p / 2, n * h / 2
    for x in (-1.46, -.18, .18, 1.46):
        q.caixa('lat', (x, cy, cz + .16), (.10, Lh, .34), al, bisel=.01, giro=(a, 0, 0)); q.caixa('vidro_g', (x, cy, cz + .64), (.018, Lh, .66), vd, bisel=.004, giro=(a, 0, 0)); q.caixa('lat0', (x, dy0 - .62, .12), (.10, 1.3, .24), al, bisel=.01); q.caixa('vid0', (x, dy0 - .50, .55), (.018, 1.0, .66), vd, bisel=.10, seg=6)
        q.tubo('corr', [(x, dy0 - .2, .30), (x, dy0 - .80, .32), (x, dy0 - 1.08, .48), (x, dy0 - 1.10, .72), (x, dy0 - .86, .93), (x, dy0 - .1, .97), (x, dy0 + .5, 1.18)] + [(x, dy0 + .5 + i * p, 1.18 + i * h) for i in range(1, n)], .040, pr, 14)
    le = K.quadro('nome_s', 3.6, .54, K.foto('m_shop', C.T + 'shopping.png', .4), (0, 13.05, 4.36)); [(q.torno('vaso', [(0, 0), (.24, 0), (.30, .46), (.27, .48), (.25, .42), (0, .40)], K.cor('vaso_s', (150, 146, 138), .7), 36, (x, 2.2, 0)), [q.tubo('folha_s', [(x, 2.2, .42), (x + .16 * math.cos(b), 2.2 + .16 * math.sin(b), .80 + .1 * (i % 3)), (x + .42 * math.cos(b), 2.2 + .42 * math.sin(b), .74 + .16 * (i % 4))], .010, K.cor('seca', (104, 88, 44), .8)) for i, b in enumerate(np.linspace(0, 6.28, 15))]) for x in (-2.7, 2.7)]
    K.luz('porta_s', 'area', (0, -3.6, 2.0), 95, (.80, .90, 1), (0, 6, .8), 3.4, 2.6, reflete=False); voo(N, [(0, (.42, -1.7, 1.18)), (T, (.30, -.2, 1.20))], [(0, (0, 7, 1.9)), (T, (0, 7, 2.2))], 24, 7, lambda t: V(0, 3.4, .8))
