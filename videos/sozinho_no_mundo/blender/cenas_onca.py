"""NOITE NO PORTÃO (i1 a i10): lanterna, onça-parda, o grito, o riso que vira choro"""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, escola as ES, atuar, bichos as B
from cenas_cidade import voo, qs, chave
from cenas_dia1 import chaves
from cenas_mercado import caras, suave
from cenas_escola import garoto, fecha_
from poses import *
D = bpy.data; V = lambda *a: Vector(a); np3 = lambda v: np.asarray(v, float)
class Lanterna:
    """lanterna na mão: c(t) = onde fica o punho, alvo(t) = para onde aponta, forca(t) 0..1. A mão fecha em volta do cabo com o polegar do lado da luz."""
    def __init__(s, N, c, alvo, forca=lambda t: 1, energia=900, cone=26, l='r', nome='lanterna'):
        s.l, s.c, s.alvo = l, c, alvo; pr, az = K.cor('lant_c', (26, 27, 30), .4), K.cor('lant_b', (44, 46, 52), .35); s.vidro = q.emissor('luz_v_' + nome, (255, 236, 200), 12); P = [q.torno(nome, [(0, -.072), (.0155, -.072), (.0165, -.060), (.0155, -.055), (.0155, .035), (.024, .058), (.0245, .078), (.0225, .078), (.0215, .066)], pr, 28), q.torno(nome, [(.0158, .030), (.0175, .033), (.0175, .038), (.0158, .041)], az, 28), q.torno(nome, [(0, .071), (.0212, .071)], s.vidro, 24)]
        L = D.lights.new(nome, 'SPOT'); L.color = (1, .90, .74); L.spot_size = math.radians(cone); L.spot_blend = .55; L.shadow_soft_size = .018; s.luz = o = D.objects.new(nome + '_luz', L); q.colecao('luzes').objects.link(o); o.visible_glossy = False
        for f in range(N):
            t = f / 24; a = np3(c(t)); d = un(np3(alvo(t)) - a); R = Vector(d).to_track_quat('Z', 'Y'); k = forca(t)
            for x in P: x.rotation_mode = 'QUATERNION'; x.location = a; x.rotation_quaternion = R; x.keyframe_insert('location', frame=f); x.keyframe_insert('rotation_quaternion', frame=f)
            o.rotation_mode = 'QUATERNION'; o.location = a + d * .085; o.rotation_quaternion = Vector(d).to_track_quat('-Z', 'Y'); L.energy = max(.001, energia * 5 * k); P[2].scale = [max(.001, k)] * 3; P[2].keyframe_insert('scale', frame=f); [o.keyframe_insert(x, frame=f) for x in ('location', 'rotation_quaternion')]; L.keyframe_insert('energy', frame=f)
    def pega(s, A, L, t, cot=.55, ombro=3, sobe=.35):
        e = 1 if s.l == 'l' else -1; c = np3(s.c(t)); d = un(np3(s.alvo(t)) - c); x = un(-L.E * e * .85 + L.F * .45 + Z * sobe); x = un(x - d * (x @ d)); pa = np.cross(d, x) * -e; A.braco(s.l, c - x * .082 - pa * .030, un(L.E * e * cot - Z - L.F * .35), x, pa, pose='segura', ombro=ombro)
def portao(hora='noite', abre=(0, 0), N=1, **k):
    X = ES.escola(hora, **k); s = X['s']; s.frame_start, s.frame_end = 0, N - 1; [setattr(o.rotation_euler, 'z', math.radians(g)) for o, g in zip(X['folhas'], abre)]; return X
def balanca(X, N, tempos, amp=.9):
    for i, o in enumerate(X['folhas']):
        z0 = o.rotation_euler.z
        for f in range(N): t = f / 24; o.rotation_euler.z = z0 + math.radians(sum(amp * math.exp(-4.5 * (t - a)) * math.sin((t - a) * 34 + i) * (.7 + .3 * i) for a in tempos if t > a)); o.keyframe_insert('rotation_euler', frame=f)
def marcha(pas, l, t, base, L):
    """pé plantado com passos marcados: pas = [(t0, t1, pé, metros para a frente)]; devolve (avanço, altura) do pé"""
    x, h = 0, 0
    for a, b, p, d in pas:
        if p == l: u = min(1, max(0, (t - a) / (b - a))); x += d * sv(u); h += .045 * math.sin(math.pi * u)
    return x, h
from atuar import suave as sv
def de_pe(A, L, t, pas=(), alt=.722, abre=.095, dif=(.02, -.03), **kw):
    m = {l: marcha(pas, l, t, 0, L) for l, _ in LADOS}; av = (m['l'][0] + m['r'][0]) / 2; r = corpo(A, L, t, alt - .10 * (m['l'][0] - m['r'][0]) ** 2, desloca=(av, 0), **kw)
    for (l, e), d in zip(LADOS, dif): A.perna(l, L(m[l][0] + d, e * abre, .057 + m[l][1]), L.F + L.E * e * .12, un(L.F + L.E * e * .20 - Z * m[l][1] * 3))
    return av
def brilho(g, N, forca=lambda t: 1, tam=.0105):
    """o fundo do olho da onça devolve a luz da lanterna (tapetum), verde-claro"""
    m = q.emissor('luz_olho_onca', (150, 255, 170), 5); O = []
    for i in range(2): o = q.torno(f'olho_b{i}', [(0, 0), (tam, 0)], m, 20); O.append(o)
    def f(fr):
        cam = np3(bpy.context.scene.camera.matrix_world.translation) if bpy.context.scene.camera else np.zeros(3)
        for o, p in zip(O, g.olhos(fr)): v = un(cam - np3(p)); o.location = np3(p) + v * .030; o.rotation_euler = Vector(v).to_track_quat('Z', 'Y').to_euler(); o.scale = [max(.001, forca(fr / 24))] * 3
    K.por_quadro(f); return O
def lua(alvo, giro=215, forca=1.0):
    """recorte azul de lado, para ele não sumir no escuro"""
    g = math.radians(giro); a = V(*alvo); K.luz('lua_rec', 'area', a + V(math.sin(g) * 4.2, -math.cos(g) * 4.2, 3.0), 95 * forca, (.50, .68, 1), a, 1.6, reflete=False); K.luz('lua_ench', 'area', a + V(-math.sin(g) * 3.2, math.cos(g) * 3.2, 2.2), 26 * forca, (.55, .70, 1), a, 2.2, reflete=False)
@E.cena('i1', qs('i1'))
def i1(cache):
    """de costas para o portão: o ferro balança, para, balança; a Diretora foge"""
    N = qs('i1'); T = N / 24; X = portao('noite', N=N); balanca(X, N, (.7, 2.6, 2.95)); A, L = garoto((.35, 4.6), 0); lua((.35, 4.6, 1), 150); pas = [(3.5, 4.2, 'l', .30), (4.35, 5.1, 'r', .46), (5.2, 6.0, 'l', .46)]
    av = lambda t: (marcha(pas, 'l', t, 0, L)[0] + marcha(pas, 'r', t, 0, L)[0]) / 2; tr = lambda t: .006 * math.sin(t * 9); lan = Lanterna(N, lambda t: L(.30 + av(t), -.13, 1.02 + tr(t)), lambda t: (.15 + .5 * math.sin(t * .9), 0, 1.15 + .12 * math.sin(t * 1.7) + 4 * tr(t)), suave([(.25, 0), (.3, 1)]), 700)
    def pose(A, t):
        s_ = max(math.exp(-6 * (t - a)) if t > a else 0 for a in (.72, 2.62)); de_pe(A, L, t, pas, frente=6 - 4 * s_, baixa=4, torce=-4, resp=1.6, ritmo=2.0); lan.pega(A, L, t, ombro=5 + 8 * s_); A.solto('l', abre=10, frente=8, dobra=30, afasta=5)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(0, 0, 1.1)); fecha_(A, N, 2)
    g = B.Galinha([(-.75, 2.9), (-.95, 3.9), (-1.2, 6.2), (-1.4, 9.5)], [(0, 0), (.85, 0), (1.5, .5), (3.2, 6.2), (T, 8)]); g.K.update(asas=[(.7, 0), (.8, 1), (2.6, .8), (3.0, .3)], vira=[(0, 0), (.4, 20), (.7, 0)])
    voo(N, [(0, (1.15, 6.9, 1.45)), (T, (.95, 6.2, 1.42))], [(0, (0, 0, 1.15)), (T, (0, 0, 1.2))], [(0, 30), (T, 32)], 4, lambda t: V(0, .4, 1.2))
@E.cena('i2', qs('i2'))
def i2(cache):
    """a mão empurra a folha e o facho corre a rua"""
    N = qs('i2'); T = N / 24; X = portao('noite', (0, 4), N); o = X['folhas'][1]; ab = suave([(.15, -4), (1.3, -86)]); [(setattr(o.rotation_euler, 'z', math.radians(ab(f / 24))), o.keyframe_insert('rotation_euler', frame=f)) for f in range(N)]; A, L = garoto((.55, 1.0), 0); lua((.55, 1.0, 1), 150); al = suave([(0, 1.5), (1.0, 5.5), (1.7, 4.5), (T, -1.2)]); lan = Lanterna(N, lambda t: L(.34, -.16, 1.06), lambda t: (al(t), -7.5, .55 + .25 * math.sin(t * 2)), energia=1500)
    def pose(A, t):
        de_pe(A, L, t, frente=8, baixa=5, vira=-6 * (al(t) - 1), resp=1.4); lan.pega(A, L, t); g_ = math.radians(ab(t)); p = np3((2.0 + 1.55 * -math.cos(g_), 1.55 * -math.sin(g_) + .06, 1.12)); w = float(chave([(.7, 1), (1.3, 0)], t)); A.solto('l', abre=12, frente=22, dobra=34, afasta=5)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); fecha_(A, N, 3); voo(N, [(0, (.95, 2.75, 1.46)), (T, (.75, 1.95, 1.48))], [(0, (.9, -4, 1.05)), (T, (.2, -6, 1.0))], [(0, 26), (T, 26)], 5.6, lambda t: V(0, -4, 1))
@E.cena('i3', qs('i3'))
def i3(cache):
    """dois pontos verdes; o facho sobe e ela aparece inteira"""
    N = qs('i3'); T = N / 24; X = portao('noite', (80, -80), N); al = suave([(0, -2.6), (1.0, -2.0), (1.8, 0), (T, 0)]); z = suave([(0, .05), (1.1, .12), (2.0, .62), (T, .60)]); lan = Lanterna(N, lambda t: V(.22, -.35, 1.05), lambda t: (al(t) + .02 * math.sin(t * 8), -7.6, z(t)), energia=1300, cone=19); g = B.Onca([(0, -8.0)], giro=180); g.K.update(altura=[(0, -.02)], cabeca=[(0, 10), (T, 6)], chicote=[(0, .2), (T, .5)], abaixa=[(0, .03)], orelha=[(0, .1)]); brilho(g, N, tam=.012); lua((0, -8, .5), 60, .45)
    voo(N, [(0, (0, -.6, 1.12)), (T, (0, -1.25, 1.05))], [(0, (0, -8, .66)), (T, (0, -8, .60))], [(0, 66), (1.6, 66), (T, 58)], 3.2, lambda t: V(0, -7.4, .7))
@E.cena('i6', qs('i6'))
def i6(cache):
    """o pé quer virar, ele segura: close do pé e do rosto suado"""
    N = qs('i6'); T = N / 24; c = int(N * .42); X = portao('noite', (80, -80), N); A, L = garoto((0, -1.0), 0); lua((0, -1, 1.1), 235, 1.2); lan = Lanterna(N, lambda t: L(.36, -.15, 1.00 + .003 * math.sin(t * 38)), lambda t: (0, -8, .62), energia=900); K.luz('volta', 'area', (0, -2.4, .55), 14, (1, .92, .8), (0, -1, 1.2), .6, reflete=False); gi = suave([(.35, 0), (1.0, 1), (1.35, .9), (1.9, 0)])
    def pose(A, t):
        s_ = .5 * math.sin(t * 2 * math.pi * 1.9); k = gi(t); corpo(A, L, t, .716, frente=5 - 3 * k, torce=-9 * k, baixa=2, vira=0, resp=2.4, ritmo=1.05); A.perna('l', L(.02, .095, .057), L.F + L.E * .12, L.F + L.E * .18); a = math.radians(-62 * k); A.perna('r', L(-.03, -.10, .057 + .022 * math.sin(math.pi * min(1, k)) * (k < .99)), un(L.F * math.cos(a * .6) + L.E * math.sin(a * .6)), un(L.F * math.cos(a) + L.E * (math.sin(a) - .15))); lan.pega(A, L, t); A.solto('l', abre=9, frente=4, dobra=24, afasta=5, )
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(0, -8, .6)); A.estado(0, 0, .95); caras(A, sobe=[(0, .7)], boca=[(0, .16), (3, .22), (T, .12)]); A.ligar(); E.CORTES.append(c); m = V(*olhos(A, L, pose, 3.2))
    for f in range(N):
        k = f / N; p, al, l = ((V(-.75, -1.75, .20), V(-.06, -1.0, .10), 40) if f < c else (V(-.34 + .06 * k, -1.92 + .10 * k, m.z - .03), m + V(0, 0, -.035), 62)); E.cam(f, p, al, l, (al - p).length, 3.2)
@E.cena('i7', qs('i7'))
def i7(cache):
    """os dois no quadro, de lado: ele recua devagar, ela avança um passo"""
    N = qs('i7'); T = N / 24; X = portao('noite', (80, -80), N); A, L = garoto((0, -1.9), 0); lua((0, -1.9, 1), 215); lua((0, -7.2, .5), 320, .8); pas = [(4.0, 4.9, 'r', -.26), (4.7, 5.5, 'l', -.26), (6.0, 6.9, 'r', -.26), (6.7, 7.5, 'l', -.26)]; av = lambda t: (marcha(pas, 'l', t, 0, L)[0] + marcha(pas, 'r', t, 0, L)[0]) / 2
    g = B.Onca([(0, -7.6), (0, -6.4)], [(0, 0), (7.5, 0), (8.9, .52), (T, .54)]); g.K.update(altura=[(0, -.02)], cabeca=[(0, 8), (7.4, 8), (8.6, 16)], abaixa=[(0, .02), (7.4, .03), (8.8, .07)], chicote=[(0, .3), (T, .8)], orelha=[(7, .1), (8.6, .5)]); brilho(g, N, tam=.009)
    lan = Lanterna(N, lambda t: L(.36 + av(t), -.15, 1.0 + .003 * math.sin(t * 30)), lambda t: (0, g.trilho.em(g.trilho.d(t))[0][1] + .6, .60), energia=1000, cone=24)
    def pose(A, t): de_pe(A, L, t, pas, alt=.715, frente=4, baixa=3, resp=1.7, ritmo=2.6); lan.pega(A, L, t); A.solto('l', abre=13 + 3 * math.sin(t), frente=6, dobra=26, afasta=6)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(0, -7.5, .6)); caras(A, sobe=[(0, .6)], boca=[(0, .1)]); fecha_(A, N, 6)
    voo(N, [(0, (5.6, -5.0, .95)), (T, (5.1, -4.6, .92))], [(0, (0, -4.45, .80)), (T, (0, -4.2, .78))], [(0, 27), (T, 28)], 6.3, lambda t: V(0, -4.4, .8))
@E.cena('i8', qs('i8'))
def i8(cache):
    """braços abertos, o maior que consegue, e grita; a onça vira e some"""
    N = qs('i8'); T = N / 24; c = int(8.6 * 24); X = portao('noite', (80, -80), N); A, L = garoto((0, -1.3), 0); lua((0, -1.3, 1), 215, 1.2); up = suave([(1.2, 0), (2.3, 1), (11.4, 1), (12.6, .15)]); gr = lambda t: max(0, min(1, (t - 3.0) / .25)) * (1 if t < 6.0 else max(0, 1 - (t - 6.0) / .5)) + (.0 if t < 6.7 else min(1, (t - 6.7) / .2) * max(0, min(1, (9.8 - t) / .5)))
    g = B.Onca([(0, -7.2), (.15, -7.45), (1.3, -7.6), (3.8, -8.2), (9, -9.4), (20, -10)], [(0, 0), (9.0, 0), (9.8, .5), (10.8, 2.3), (12.2, 7), (T, 14)]); g.K.update(altura=[(0, -.02)], cabeca=[(0, 14), (3.0, 14), (3.4, 26), (9, 24), (10, 6)], abaixa=[(0, .06), (3.2, .10), (9, .10), (10, .02)], orelha=[(3, .3), (3.3, 1), (10, .8)], vira=[(9, 0), (9.4, 40), (10, 0)], chicote=[(0, .8)]); brilho(g, N, suave([(9.1, 1), (9.5, 0)]), tam=.009)
    la = lambda t: np3(L(.36, -.15, 1.0)) * (1 - up(t)) + np3(L(.10, -.50, 1.42)) * up(t); lan = Lanterna(N, la, lambda t: (np3((0, -7.4, .6)) * (1 - up(t)) + np3((-1.2, -8, 2.2)) * up(t)) if t < 8.6 else (np3((-1.2, -8, 2.2)) * (1 - sv((t - 8.6) / 1.2)) + np3((min(9, 1.5 + (t - 9) * 2.2), -8.6, .6)) * sv((t - 8.6) / 1.2)), energia=1000, cone=26)
    def pose(A, t):
        k, h = up(t), gr(t); de_pe(A, L, t, abre=.095 + .05 * k, alt=.722 - .012 * k, frente=5 - 9 * k + 7 * h, baixa=2 - 14 * k + 6 * h, resp=1.6 - h, ritmo=1.8); tr_ = .012 * math.sin(t * 41) * h
        lan.pega(A, L, t, cot=.55 + .4 * k, sobe=.35 + 1.4 * k, ombro=3 + 13 * k); M = A.M.copy(); A.solto('l', abre=10, frente=6, dobra=26, afasta=5); a = A.M.copy(); A.M = M; A.braco('l', L(.08, .50 + tr_, 1.44), un(L.E * .9 - Z * .5), un(Z * .72 + L.E * .55 + L.F * .15), un(L.F + L.E * -.1), pose=dict(ABERTA, leque=9), ombro=16); b = A.M.copy(); A.M = mistura(A, a, b, k)
    from captura import mistura
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(0, -7.3, .6)); P = [(f / 24, gr(f / 24)) for f in range(0, N, 3)]; caras(A, sobe=[(0, .5), (3, .1)], boca=[(t, .10 + .85 * h) for t, h in P]); chaves(A, 'pisca', [(t, .30 * h) for t, h in P]); A.ligar(); E.CORTES.append(c)
    for f in range(N):
        t = f / 24
        if f < c: k = sv(f / c); p, al, l = V(.55 - .15 * k, -3.75 + .55 * k, .42 + .05 * k), V(0, -1.3, 1.02 + .10 * k), 27
        else: k = (f - c) / (N - c); p, al, l = V(1.0, .55 + .25 * k, 1.62), V(.6 + 1.2 * k, -6.8, .75), 27
        E.cam(f, p, al, l, (al - p).length, 4)
import pano
def no_chao(A, L, t, alt=.088, frente=-6, joelho=.40, abre=.11, recosta=20, **kw):
    r = corpo(A, L, t, alt, frente=frente, **kw)
    if recosta: pano.bacia(A, L, recosta)
    for l, e in LADOS: A.perna(l, L(joelho + e * .015, e * abre, .057), un(Z + L.F * .25 + L.E * e * .10), L.F + L.E * e * .15)
    return r
def chora(A, L, t, ri, cho, alt=.018, recosta=20):
    """ri e cho de 0 a 1: ombros pulando, cabeça para trás; depois a testa vai para os joelhos e os braços abraçam as pernas"""
    s_ = math.sin(t * 2 * math.pi * 3.4) * ri * (.6 + .4 * math.sin(t * 1.3)) + .8 * math.sin(t * 2 * math.pi * 1.55) * cho; no_chao(A, L, t, alt=alt, recosta=recosta, frente=-8 + 26 * cho + 1.6 * s_, baixa=-16 * ri + 40 * cho + 2.4 * s_, joelho=.36, resp=1.2, ritmo=2.4, lado=1.5 * math.sin(t * 1.2) * ri)
    for l, e in LADOS: A.braco(l, L(.40, e * (.115 - .075 * cho), .50 - .07 * cho + .006 * s_), un(L.E * e * (1.0 - .2 * cho) - Z * .45 - L.F * .15), un(-L.E * e * (.55 + .35 * cho) + L.F * (.65 - .5 * cho) - Z * .30), un(-L.F * (.1 + .8 * cho) - Z * (.9 - .7 * cho)), pose='mesa' if cho < .5 else 'solta', ombro=5 + 5 * s_ * .6 + 5 * cho)
@E.cena('i9', qs('i9'))
def i9(cache):
    """tranca, escorrega até o chão, ri, e o riso vira choro; a Diretora encosta nele"""
    N = qs('i9'); T = N / 24; c = int(3.0 * 24); X = portao('noite', N=N); A, L = garoto((.0, .30), 180, chao=True); lua((0, .5, .6), 325, 1.5); K.luz('chao_l', 'area', (1.4, 2.4, 1.6), 20, (1, .86, .66), (0, .3, .5), .8, reflete=False); fe = K.cor('ferrolho', (176, 178, 180), .3, 1); [q.caixa('fer', (x, .055, 1.16), (.05, .035, .06), fe) for x in (-.16, -.05, .10)]; b0 = q.tubo('trinco_b', [(-.13, .062, 1.16), (.06, .062, 1.16), (.06, .11, 1.16)], .009, fe); mv = suave([(.7, -.10), (1.35, 0)]); [(setattr(b0.location, 'x', mv(f / 24)), b0.keyframe_insert('location', frame=f)) for f in range(N)]
    LF = Lugar((.0, .62), 0); ri = suave([(4.6, 0), (5.4, 1), (7.8, 1), (9.0, 0)]); ch = suave([(7.9, 0), (9.6, 1)]); des = suave([(3.0, 0), (4.4, 1)])
    def pose(A, t):
        if t < 3.0: A.zera(); de_pe(A, LF, t, frente=8, baixa=12, resp=1.6, ritmo=1.8); w = float(chave([(1.6, 1), (2.3, 0)], t)); p = np3((.06 + mv(t), .115, 1.16)); pinca(A, LF, 'r', p, un(LF.F * .8 + LF.E * .4), un(-LF.F), w=1, cot=.5, eixo=Z) if w > 0 else None; M = A.M.copy(); A.solto('r', abre=8, dobra=20, afasta=4); A.M = mistura(A, A.M, M, w); A.solto('l', abre=10, frente=6, dobra=24, afasta=5)
        else:                                                                   # pés firmes, as costas escorregam no portão até sentar
            k = des(t); chora(A, L, t, ri(t), ch(t), alt=.58 + (.018 - .58) * k, recosta=20 * k)
            if k < 1: M = A.M.copy(); [A.solto(l, abre=16, frente=10, dobra=26, afasta=7) for l, _ in LADOS]; A.M = mistura(A, A.M, M, max(0., (k - .72) / .28))
    from captura import mistura
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); pano.veste(A, 'i9', N - 1, de=c); caras(A, sorriso=[(4.4, 0), (5.3, .95), (7.8, .8), (9.0, 0)], boca=[(3, .15), (4.6, .15), (5.4, .55), (6.2, .35), (7, .55), (8.6, .2), (9.6, .3)], sobe=[(7.8, .2), (9.2, .9)], pisca=[(4.6, 0), (5.6, .5), (8, .4), (9.4, .9)]); chaves(A, 'mouth-depression', [(8.2, 0), (9.2, .9)]); A.olhar(0, V(0, 6, 1)); A.ligar(); E.CORTES.append(c)
    Lanterna(N, lambda t: V(.95, 1.15, .026), lambda t: V(-.30, .20, .30), suave([(3.0, 0), (3.05, 1)]), 60, 70)
    g = B.Galinha([(-2.4, 4.2), (-1.0, 2.0), (-.42, .85)], [(0, 0), (6.2, 0), (9.6, 3.4), (10.4, 3.95), (T, 3.97)]); g.K.update(vira=[(0, 0), (6.6, 20), (7, 0), (10.6, 0), (10.9, -35)], agacha=[(10.6, 0), (11.4, .05)], bica=[(8.2, 0), (8.4, .5), (8.6, 0)])
    for f in range(N):
        if f < c: k = f / c; p, al, l = V(.66 - .08 * k, .62, 1.36), V(-.02, .10, 1.16), 36
        else: k = (f - c) / (N - c); p, al, l = V(.75, 3.9 - .35 * k, .78), V(-.12, .35, .62), 32
        E.cam(f, p, al, l, (al - p).length, 4)
@E.cena('i10', qs('i10'))
def i10(cache):
    """ele e a galinha, pequenos, no pátio azul; a câmera sobe"""
    N = qs('i10'); T = N / 24; X = portao('noite', N=N); A, L = garoto((0, .30), 180); lua((0, .5, .6), 325, 1.5)
    def pose(A, t): chora(A, L, t, 0, float(chave([(0, .85), (4, .55), (T, .45)], t)) * .8)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); caras(A, pisca=[(0, .8), (3, .4)], sobe=[(0, .8), (6, .3)]); A.olhar(0, V(-.4, 2, .2)); A.olhar(100, V(0, 8, 2)); A.ligar(); Lanterna(N, lambda t: V(.95, 1.15, .026), lambda t: V(-.30, .20, .30), energia=60, cone=70); g = B.Galinha([(-.42, .72)], giro=150); g.K.update(agacha=[(0, .055)], vira=[(0, -20), (3, -20), (3.4, 25), (7, 25), (7.3, 0)])
    voo(N, [(0, (.55, 3.0, .85)), (4, (.7, 4.4, 1.5)), (T, (1.2, 13.5, 8.6))], [(0, (-.1, .4, .55)), (T, (0, 1.5, .4))], [(0, 32), (T, 27)], 5, lambda t: V(0, .5, .5))
