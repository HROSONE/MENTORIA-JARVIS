"""SEXTO E SÉTIMO DIA (g4, g8, h1, h2, h10, h11) e o fim no quarto (i7, i8, i9)."""
import bpy, math, os, random, numpy as np
import estudio as E, quarto as q, objetos as ob, cenarios as K
from atuar import curva, un, rot, suave
from captura import mistura
from poses import *
from poses import _D
from cenas_dia1 import CAMA, TOPO, chaves, pano, filma
from cenas_dia1b import sobrancelhas
from cenas_dia1c import noite, piscadas, olhos_agora, solta_objeto
from mathutils import Vector, Matrix
D = E.D; V = lambda *a: np.array(a, float); SK = os.environ.get('SK_GLB', '/tmp/claude-0/s/667494073717/scratchpad/sete_sk/glb/')
def gorila2(alt=1.0, loc=(0, 0, 0), giro=0, nome='gorila2'):
    """"Gorilla" (Filip) ou "Gorilla Figurine" (Tyler Jackson), Sketchfab, CC BY; pés em z = 0"""
    a = set(D.objects); bpy.ops.import_scene.gltf(filepath=SK + nome + '.glb'); n = [o for o in D.objects if o not in a]; M = [o for o in n if o.type == 'MESH']; bpy.context.view_layer.update(); P = []
    for o in M: dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = D.meshes.new_from_object(ev); me.transform(o.matrix_world); o.modifiers.clear(); o.parent = None; o.data = me; o.matrix_world.identity(); P.append(np.array([v.co for v in me.vertices]))
    T = np.concatenate(P); lo, hi = T.min(0), T.max(0); e = alt / (hi[2] - lo[2]); piv = ob.raiz('gor_piv'); q.PAI[0] = None
    for o, p in zip(M, P): o.data.vertices.foreach_set('co', ((p - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * e).astype('f4').ravel()); o.data.update(); o.parent = piv; o.name = 'gor_' + o.name
    [D.objects.remove(o, do_unlink=True) for o in n if o.type != 'MESH']; piv.location = loc; piv.rotation_euler.z = math.radians(giro); print('GORILA', nome, ((hi - lo) * e).round(2).tolist(), sum(len(p) for p in P)); return piv, M
@E.cena('_gor2', 3)
def _gor2(cache):
    s = K.novo(.05); q.ATUAL[0] = 'x'; q.caixa('chao', (0, 0, -.02), (6, 6, .04), K.cor('ch', (150, 150, 150), .6), bisel=0); gorila2(1.0, (-.9, 0, 0)); gorila2(1.0, (.9, 0, 0), nome='gorila'); K.luz('a', 'area', (-2, -3, 3), 260, (1, .95, .9), (0, 0, .5), 1.2); K.luz('b', 'area', (3, 1, 2), 90, (.8, .9, 1), (0, 0, .5), 1)
    for f, c in enumerate(((0, -4.2, 1), (-4.2, -1, 1), (3, -3, 1.2))): E.cam(f, c, (0, 0, .5), 34, 4, 8)
    E.corta(1, 2)
# ---------------------------------------------------------------- g4: a chave está na mão dele, mas ele não lembra o nome nem onde usa
@E.cena('g4', 289)
def g4(cache):
    N = 289; CA, CB = 100, 158; noite(N, '139:50', mesa=8, cabeceira=4, reb=((1.0, 3.3, 2.1), (1.6, 4.4, 1.1), 7, .8, (1, .88, .76))); E.move('mochila', (.9, 1.7, 0)); K.luz('luz_chave', 'area', (1.95, 4.45, 1.75), 2.6, (1, .90, .76), (1.62, 4.22, 1.0), .35, reflete=False); L = Lugar((1.56, 4.02), 180); A = E.ator((*L.pos, 0), L.giro); ch = ob.chave(); G = []; PN, SW = V(1.40, 4.615, 1.08), V(.985, 4.640, 1.12)
    def alvo(t):                                                                                            # onde a ponta da chave está: mão baixa, olhando a chave, porta, interruptor
        ps = [(0, L(.10, -.24, .80)), (3.9, L(.10, -.24, .80)), (4.7, L(.25, -.09, .98)), (7.1, L(.25, -.07, 1.03)), (7.75, PN), (8.75, PN + V(0, 0, .0)), (9.25, L(.30, .10, 1.06)), (9.85, SW), (10.9, SW), (11.5, L(.27, .06, .98)), (12.2, L(.26, .05, .96))]; p = V(*[float(curva(t, [(a, b[i]) for a, b in ps])) for i in range(3)])
        for a, b in ((7.75, 8.75), (9.85, 10.9)):
            if a < t < b: p = p + V(.016 * math.sin((t - a) * 19), -.004 * abs(math.sin((t - a) * 9)), .010 * math.sin((t - a) * 13 + 1))
        return p
    def pose(A, t, G=None):
        ap = float(curva(t, [(7.2, 0), (7.75, 1), (8.75, 1), (9.2, .35), (9.85, 1), (10.9, 1), (11.5, 0)])); r = corpo(A, L, t, .722, frente=4 + 7 * ap, lado=float(curva(t, [(9.2, 0), (9.85, 5), (10.9, 5), (11.5, 0)])), torce=float(curva(t, [(7.2, 0), (7.75, 10), (9.2, 8), (9.85, 22), (10.9, 22), (11.6, 0)])), baixa=curva(t, [(0, 3), (3.9, 3), (4.7, 27), (7.1, 27), (7.7, 12), (8.8, 12), (9.2, 25), (9.8, 10), (10.9, 12), (11.5, 34), (12.1, 38)]), vira=curva(t, [(0, 0), (4.7, -6), (7.2, -4), (7.75, 6), (9.85, 20), (10.9, 20), (11.6, 0)]), inclina=curva(t, [(0, 2), (4.9, 9), (6.9, -5), (7.8, 5), (8.9, -6), (10.4, 9), (11.8, 3)]), resp=1.0); pes_em_pe(A, L, abre=.10); A.solto('l', abre=17, frente=6, dobra=24)
        pt = alvo(t); mp = float(curva(t, [(3.9, 0), (4.7, 1)])); d = un(un(L.F * (.25 + .75 * ap) + L.E * .55 * (1 - ap) - Z * .1) * mp + un(L.F * .3 - Z * .95) * (1 - mp)); n = un(un(L.E * .8 - Z * .5) * mp + un(L.E * 1.0) * (1 - mp)); cab = pt - d * .038; A.braco('r', cab - d * .150 - n * .030, un(-L.E * .7 - Z * .9 - L.F * .2), d, n, pose=PINCA, ombro=4 + 5 * ap)
        if G is not None: g = lambda x: A.P(x); ind = g('index_03_r') + un(g('index_03_r') - g('index_02_r')) * .016; pol = g('thumb_03_r') + un(g('thumb_03_r') - g('thumb_02_r')) * .018; G.append(((ind + pol) / 2, d, n))
    A.gravar(0, N - 1, lambda t: pose(A, t, G)); [prende(ch, p, d, un(np.cross(d, n)), f) for f, (p, d, n) in enumerate(G)]
    piscadas(A, [(0, .45), (5, .5), (7.5, .4), (10, .5), (12, .7)], 1.4, 3.3, 5.8, 8.9, 11.2); chaves(A, 'dia6', [(0, 1)]); chaves(A, 'boca', [(0, .08), (6.5, .16), (9, .08), (12, .14)]); chaves(A, 'mouth-depression', [(8, .1), (9.2, .6)]); sobrancelhas(A, [(0, .4), (9, .9)], [(5, .1), (6.4, .5), (7.5, 0)]); [A.olhar(round(t * 24), Vector(alvo(max(4.7, t)))) for t in (4.6, 6, 7.7, 8.7, 9.3, 9.9, 10.9, 11.6)]; A.olhar(0, Vector((1.4, 4.7, 1.1))); A.estado(0, .8, .7); pano(A, cache, 'g4'); H = [Vector(olhos(A, L, pose, f / 24)) for f in range(N)]
    E.presenca([(0, (2.74, 4.70, 0))], 250, corpo=False, olhos=[(0, 0), (round(9.4 * 24), 0), (round(9.4 * 24) + 9, 1), (round(11.2 * 24), 1), (round(11.2 * 24) + 2, .06), (round(11.2 * 24) + 5, 1), (N - 1, 1)])
    for f in range(N):
        if f < CA: k = suave(f / (CA - 1)); c = Vector((1.98 - .10 * k, 2.42 + .20 * k, 1.42 - .10 * k)); E.cam(f, c, (1.50, 4.3, 1.06 - .16 * k), 26 + 2 * k, (H[f] - c).length, 4)
        elif f < CB: k = (f - CA) / (CB - CA); o = Vector(alvo(max(4.8, f / 24))); c = Vector(L(.52 - .03 * k, .20, 1.17)); E.cam(f, c, o - Vector(L.E) * .035 + Vector((0, 0, .045)), 62, (o - c).length, 8)
        else: k = suave((f - CB) / (N - 1 - CB)); c = Vector((.52 + .05 * k, 4.24, 1.28 - .03 * k)); E.cam(f, c, (1.85, 4.33, 1.08), 23 + 2 * k, (H[f] - c).length, 4.5)
    E.corta(CA, CB)
# ---------------------------------------------------------------- g8: em pé, e as janelas se apagando dentro dele
@E.cena('g8', 71)
def g8(cache):
    N = 71; noite(N, '143:20', mesa=3, cabeceira=0, reb=((.8, .7, 1.9), (1.7, 1.8, 1.1), 2.6, .9, (.70, .82, 1))); L = Lugar((1.72, 1.84), 268); A = E.ator((*L.pos, 0), L.giro); pose = lambda A, t: (corpo(A, L, t, .712, frente=11, baixa=13, inclina=5, resp=.12, vida=.12), pes_em_pe(A, L, abre=.10), [A.solto(l, abre=14, frente=12, dobra=12) for l in 'lr']); A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .62), (3, .72)], 1.9); chaves(A, 'dia6', [(0, 1)]); chaves(A, 'boca', [(0, .12)]); chaves(A, 'mouth-depression', [(0, .6)]); A.olhar(0, Vector((.6, 1.8, .6))); A.estado(0, .8, .7); pano(A, cache, 'g8'); H = Vector(olhos(A, L, pose, 1)); C0 = Vector((.18, 1.50, 1.06)); AL = Vector((1.72, 1.84, .93)); sc = bpy.context.scene; sc.frame_set(35); dg = bpy.context.evaluated_depsgraph_get(); z = (C0 - AL).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); y = z.cross(x); rd = random.Random(5); mt = [K.tela(f'luz_jan{i}', None, f_, c) for i, (f_, c) in enumerate(((1.5, (255, 200, 112)), (1.1, (255, 178, 88)), (1.2, (190, 218, 255))))]; mt = [setattr(m, 'name', 'tela_jan%d' % i) or m for i, m in enumerate(mt)]; n = 0; meu = {'corpo', 'camiseta', 'calca'}
    ps = [o for o in D.objects if o.type == 'MESH' and o.name in ('colisor',) and not o.hide_viewport]; [setattr(o, 'hide_viewport', True) for o in ps]; dg.update()
    for i in range(-12, 13):
        for j in range(-16, 13):
            p = AL + x * i * .046 + y * j * .056; d = (p - C0).normalized(); ok, h, nn, _, o, _ = sc.ray_cast(dg, C0, d)
            if not ok or o.name not in meu or rd.random() < .10 or abs(nn.dot(d)) < .35: continue
            if (h - H).length < .15 or h.z > H.z - .02: continue                                                              # o rosto fica livre
            w = K.quadro(f'tela_jan{n}', .017, .025, mt[rd.choice((0, 0, 1, 1, 2))]); w.matrix_world = Matrix((x, -z, y)).transposed().to_4x4(); w.matrix_world.translation = h - d * .022; g = math.sin(i * .9 + 1) + math.cos(j * .7); f0 = int(16 + 40 * (.5 + g / 4) * rd.uniform(.8, 1.15)); K.some(w, [(0, 1), (f0, 0), (f0 + 2, 1), (f0 + 4, 0)] if rd.random() < .93 else [(0, 1)]); n += 1
    print('JANELAS', n); [setattr(o, 'hide_viewport', False) for o in ps]
    for f in range(N): k = f / (N - 1); c = C0 + (AL - C0) * .07 * k; E.cam(f, c, AL, 30, (H - c).length, 4)
# ---------------------------------------------------------------- h1, h2, h10, h11: o sétimo dia, no mesmo lugar da abertura
from cenas_abertura import L as LC, pose as poseA, CANTO, ALT
def breu(N, rel, expo=2.25):
    s = E.abre_quarto(); E.luz('breu'); s['expo'] = expo; D.objects['luz_janela'].data.energy = 62; E.vermelho([(0, 2.0)]); E.caderno_dia(7); q.relogio(rel); s.frame_start, s.frame_end = 0, N - 1; return s
def cara7(A, fim=5.0): chaves(A, 'dia7', [(0, 1)]); A.estado(0, 1.0, .8)
@E.cena('h1', 110)
def h1(cache):
    N = 110; breu(N, '160:00', 1.55); L = LC; A = E.ator((*L.pos, 0), L.giro); K.luz('luz_r1', 'area', (2.2, 2.3, 1.7), 5, (1, .84, .70), (1.2, 3.0, 1.1), .6, reflete=False)
    def pose(A, t): b = 2.6 * math.sin(t * 1.15); r = corpo(A, L, t, ALT, frente=20 + 1.5 * math.sin(t * .9), lado=b, baixa=curva(t, [(0, 16), (1.2, 8), (3.0, 11), (4.2, 20)]), vira=curva(t, [(0, -14), (1.4, -31), (4.6, -33)]), inclina=curva(t, [(0, 6), (1.8, -4), (3.4, 9), (4.6, 12)]), resp=1.4, ritmo=2.8); pes_sentado(A, L, frente=.37); na_beirada(A, L, TOPO, r, t, frente=.165, abre=.290, ombro=9)
    A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .5), (1.2, .12), (2.6, .32), (3.6, .18), (4.6, .5)], 2.1, rapido=.2); cara7(A); chaves(A, 'boca', [(0, .1), (.5, .12), (.8, .26), (1.1, .12), (1.7, .2), (2.05, .34), (2.4, .14), (2.75, .30), (3.1, .18), (3.45, .38), (3.8, .16), (4.1, .30), (4.6, .14)]); chaves(A, 'mouth-pursing', [(1.6, 0), (2.0, .4), (2.5, 0), (2.9, .5), (3.4, .1), (3.9, .45), (4.3, 0)]); chaves(A, 'mouth-depression', [(0, .3)]); sobrancelhas(A, [(0, .35), (3, .5)], [(1, .1), (2, .4), (3, .1)]); C = Vector((2.12, 2.48, 1.14)); A.olhar(0, Vector((2.0, 2.9, .6))); A.olhar(28, C); A.olhar(80, C + Vector((.1, .1, -.1))); pano(A, cache, 'h1', [(o, .004) for o in D.objects if o.name.startswith('cama_')]); H = [Vector(olhos(A, L, pose, f / 24)) for f in range(N)]; m = sum(H, Vector()) / N
    for f in range(N): k = f / (N - 1); c = C.lerp(m, .10 * k); E.cam(f, c, m.lerp(H[f], .5) + Vector((0, 0, -.03)), 46, (H[f] - c).length, 2.8, 2 * math.sin(f / 24 * 1.1))
@E.cena('h2', 56)
def h2(cache):
    N = 56; breu(N, '167:20'); A = E.ator((*LC.pos, 0), LC.giro); pose = lambda A, t: poseA(A, t + 3.2); A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .35), (1.2, .1), (2.3, .05)], .5); cara7(A); chaves(A, 'boca', [(0, .1)]); A.olhar(0, Vector(CANTO)); pano(A, cache, 'h2', [(o, .004) for o in D.objects if o.name.startswith('cama_')]); m = Vector(olhos(A, LC, pose, 1)); alvo = Vector(CANTO); v = (alvo - m); v.z = 0; v.normalize(); d_ = Vector((v.y, -v.x, 0)); c0 = m - v * .30 + d_ * .92; c0.z = 1.20
    for f in range(N): k = suave(max(0, (f - 6) / (N - 7))) ; c = c0 + Vector((0, 0, .02 * k)); a = (m - c0).normalized().lerp((alvo - c0).normalized(), k); E.cam(f, c, c + a * 2, 38 + 6 * k, (m - c).length + ((alvo - c).length - (m - c).length) * suave(min(1, k * 1.5)), 2.8)
GP, GG = (2.06, 4.05), -42
def gorila_quieto(N, congela=9e9):
    """o gorila sentado no canto: respira fundo, pisca devagar, inclina a cabeça"""
    piv, M = gorila2(1.22, (0, 0, 0)); g = math.radians(GG); R = np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]]); P = [np.array([v.co for v in o.data.vertices]) for o in M]
    for o in M:
        o.parent = None; o['viva'] = 1
        for m in o.data.materials: b = m.node_tree.nodes.get('Principled BSDF'); b and [b.inputs['Roughness'].links and m.node_tree.links.remove(b.inputs['Roughness'].links[0]), setattr(b.inputs['Roughness'], 'default_value', .78)]
    def quadro(f):
        t = min(f, congela) / 24; r = math.sin(t * 2 * math.pi / 4.2); tl = math.radians(float(curva(t, [(0, 0), (4.8, 0), (6.4, 10), (9, 11)]))); bx = math.radians(3 * math.sin(t * .7) - 5)
        for o, p in zip(M, P):
            a = p.copy(); w = np.clip((p[:, 2] - .30) / .45, 0, 1) * np.clip((1.15 - p[:, 2]) / .25, 0, 1); a[:, 1] -= .013 * r * w; a[:, 0] *= 1 + .016 * r * w; a[:, 2] += .010 * r * np.clip((p[:, 2] - .4) / .5, 0, 1); h = np.clip((p[:, 2] - .90) / .10, 0, 1)[:, None]; c = np.array([0, -.05, .93]); q_ = a - c; ry = np.array([[math.cos(tl), 0, math.sin(tl)], [0, 1, 0], [-math.sin(tl), 0, math.cos(tl)]]); rx = np.array([[1, 0, 0], [0, math.cos(bx), -math.sin(bx)], [0, math.sin(bx), math.cos(bx)]]); a = a * (1 - h) + (q_ @ (ry @ rx).T + c) * h
            a = a @ R.T + [GP[0], GP[1], 0]; o.data.vertices.foreach_set('co', a.astype('f4').ravel()); o.data.update()
    K.por_quadro(quadro); quadro(0); return M
@E.cena('h10', 211)
def h10(cache):
    N = 211; breu(N, '167:40'); K.energia(K.luz('luz_sobe', 'area', (1.25, 3.35, 2.25), 0, (1, .90, .78), (2.0, 4.0, .6), .9, reflete=False), [(0, 0), (30, .6), (150, 26), (N, 30)]); K.energia(K.luz('luz_olho', 'area', (1.55, 3.45, 1.15), 0, (1, .93, .84), (2.0, 4.0, 1.05), .22), [(0, 0), (60, 0), (150, 3.2), (N, 3.6)]); K.energia(K.luz('luz_contra', 'area', (2.3, 4.55, 2.2), 0, (.62, .78, 1), (2.0, 3.9, .8), .5, reflete=False), [(0, .4), (140, 9), (N, 10)]); A = E.ator((*LC.pos, 0), LC.giro); pose = lambda A, t: poseA(A, min(t, 6) * .3 + 4.6); A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .05), (9, .1)], 3.0, 6.4); cara7(A); chaves(A, 'boca', [(0, .14)]); sobrancelhas(A, [(0, .8), (5, 1)], []); A.olhar(0, Vector((GP[0], GP[1] - .1, 1.1))); pano(A, cache, 'h10', [(o, .004) for o in D.objects if o.name.startswith('cama_')]); gorila_quieto(N); m = Vector(olhos(A, LC, pose, 2)); al = Vector((GP[0] - .05, GP[1] - .10, .98)); v = al - m; v.z = 0; v.normalize(); d_ = Vector((v.y, -v.x, 0)); c0 = m - v * .78 + d_ * .30; c0.z = 1.24; c1 = m + v * .12 + d_ * .34; c1.z = 1.08
    for f in range(N): k = suave(f / (N - 1)); c = c0.lerp(c1, k); E.cam(f, c, al + Vector((0, 0, -.10 + .06 * k)) - d_ * .10 * (1 - k), 32 + 10 * k, (al - c).length - .15, 2.8 + k)
    E.EXPO[:] = [(0, 2.25), (40, 2.0), (150, .55), (N, .45)]
@E.cena('h11', 113)
def h11(cache):
    N = 113; FZ, FQ, FL = 16, 40, 84; breu(N, '167:59'); q.relogio('167:59', 0); q.relogio('168:00', 10); K.energia(K.luz('luz_sobe', 'area', (1.25, 3.35, 2.25), 30, (1, .90, .78), (2.0, 4.0, .6), .9, reflete=False), [(0, 30), (FL, 30), (FL + 2, 6)]); K.energia(K.luz('luz_teto', 'area', (1.3, 2.0, 2.38), 0, (1, .95, .88), (1.3, 2.4, 0), 1.6, reflete=False), [(0, 5), (FL - 1, 5), (FL, 60), (FL + 2, 20), (FL + 4, 95), (N, 95)]); A = E.ator((*LC.pos, 0), LC.giro); pose = lambda A, t: poseA(A, 6.4 + min(t, FZ / 24) * .3); A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .1)]); cara7(A); chaves(A, 'boca', [(0, .14)]); A.olhar(0, Vector((GP[0], GP[1] - .1, 1.1))); pano(A, cache, 'h11', [(o, .004) for o in D.objects if o.name.startswith('cama_')]); M = gorila_quieto(N, FZ); P = np.concatenate([np.array([v.co for v in o.data.vertices]) for o in M]); LADO = .058; cel = {}
    for p in P: cel.setdefault(tuple(np.floor(p / LADO).astype(int)), []).append(p)
    old = K.CENA_F[-1] if hasattr(K, 'CENA_F') else None
    base = [o for o in M]; q.ATUAL[0] = 'objetos'; mt = [K.cor('cubo_a', (30, 29, 31), .7), K.cor('cubo_b', (46, 43, 43), .7), K.tela('luz_cubo', None, 2.6, (110, 205, 255))]; rd = random.Random(3); cb = [q.caixa('cubo_m%d' % i, (0, 0, -5), (LADO * .96,) * 3, m, bisel=0) for i, m in enumerate(mt)]; n = 0; zm = max(c[2] for c in cel)
    for c, ps in cel.items():
        o = D.objects.new(f'cubo{n}', cb[rd.choices((0, 1, 2), (.55, .38, .07))[0]].data); bpy.context.scene.collection.objects.link(o); n += 1; p0 = (np.array(c) + .5) * LADO; f0 = round(FQ + 6 + 30 * (1 - c[2] / zm) + rd.uniform(0, 9)); d = V(rd.uniform(-.25, .25), rd.uniform(-.25, .25), rd.uniform(.25, .8)); K.some(o, [(0, 0), (FQ, 1)])
        K.anima(o, 0, loc=tuple(p0), rot=(0, 0, 0), esc=1); K.anima(o, f0, loc=tuple(p0), rot=(0, 0, 0), esc=1); K.anima(o, f0 + 16, loc=tuple(p0 + d), rot=[rd.uniform(-160, 160) for _ in range(3)], esc=.02); K.some(o, [(f0 + 16, 0)])
    print('CUBOS', n)
    def some_g(f):
        if f >= FQ: [(o.data.vertices.foreach_set('co', np.full(len(o.data.vertices) * 3, -9., 'f4')), o.data.update()) for o in M]
    K.por_quadro(some_g)
    for f in range(N): k = suave(f / (N - 1)); c = Vector((-.50 + .06 * k, 2.86 - .04 * k, 1.66)); E.cam(f, c, (2.0, 3.34, 1.16), 21 + .8 * k, 3.0, 6)
    E.EXPO[:] = [(0, .6), (FL - 1, .6), (FL + 4, -.1), (N, -.1)]
# ---------------------------------------------------------------- i7: boa noite: cai na cama e dorme na hora
def deitado(A, L, t, T, aceno=1, mao=None):
    """sentado na ponta da cama; em T cai de costas no colchão"""
    c = float(curva(t, [(T, 0), (T + .52, 1)])); q_ = c + (.035 * math.exp(-5 * (t - T - .52)) * math.sin((t - T - .52) * 14) if t > T + .52 else 0); fr = 9 * (1 - q_) - 5 * q_; r = corpo(A, L, t, .605 + .062 * c, frente=fr, lado=0, baixa=(curva(t, [(0, 0), (2, 4), (T - .5, 20), (T, 12)])) * (1 - c) + 9 * c, vira=curva(t, [(0, -20), (T - .7, -16), (T, 0), (T + .5, 0), (T + 1.0, -24)]), inclina=curva(t, [(0, 4), (3, -4), (T - .4, 9), (T, 0), (T + .8, 6)]), resp=.9 + .3 * c, vida=1 - .9 * c, ritmo=3.4 + 1.2 * c); A.gira('pelvis', rot(A._eixos()[0], -80 * q_)); pes_sentado(A, L, frente=.37 + .08 * c)
    for l, s in LADOS:
        A.braco(l, L(.215, s * .15, TOPO + .115), L.E * s * .6 - L.F * .55 - Z * .2, un(L.F * .95 - L.E * s * .2 - Z * .2), -Z, pose='mesa', ombro=2) if mao is None else mao(A, L, l, s, t); Ms = A.M.copy()
        if s < 0 and aceno:
            w = float(curva(t, [(.05, 0), (.45, 1), (1.7, 1), (2.3, 0)]))
            if w > 0: b = math.sin(t * 9.5); A.braco('r', L(.20, -.30, 1.10), un(-L.E * .8 - Z), un(Z + L.E * (-.10 + .30 * b)), un(L.F - L.E * .5), pose=ABERTA, ombro=8); A.M = mistura(A, Ms, A.M, w); Ms = A.M.copy()
        if c > 0: ar = math.sin(math.pi * min(1, (t - T) / .6)) * .16; A.braco(l, L(-.38 - .05 * s, s * (.44 + .02 * s), TOPO + .075 + ar), un(L.E * s - Z * .2 + L.F * .4), un(-L.F * .75 + L.E * s * .5), Z, pose='solta', ombro=0); A.M = mistura(A, Ms, A.M, suave(min(1, c * 1.15)))
def quarto_calmo(N, rel=None):
    s = noite(N, rel, mesa=9, cabeceira=9, reb=((2.5, 1.7, 2.0), (1.0, 3.0, .7), 9, 1.1, (1, .86, .68))); E.move('cadeira_piv', (2.62, 2.42, 0), 0); E.move('mochila', (2.19, 3.55, 0)); return s
@E.cena('i7', 265)
def i7(cache):
    N = 265; T = 6.25; quarto_calmo(N); q.relogio('22:00'); rb = D.objects['reb']; K.energia(rb, [(0, 7), (150, 7), (230, 15), (N, 15)]); L = CAMA; A = E.ator((*L.pos, 0), L.giro); pose = lambda A, t: deitado(A, L, t, T); A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, .25), (3.5, .45), (5.6, .7), (T, .9), (T + .4, 1), (11, 1)], 1.6, 2.9, 4.4, rapido=.13); chaves(A, 'boca', [(0, .05), (.6, .22), (.8, .1), (1.0, .26), (1.2, .06), (3.9, .06), (4.5, .55), (5.0, .5), (5.5, .06), (T + 1, .12), (11, .10)]); chaves(A, 'mouth-corner-puller', [(0, .55), (2.4, .4), (3.8, .1), (5.6, .25), (7.4, .45), (11, .45)]); chaves(A, 'dia1', [(0, .5)]); sobrancelhas(A, [], [(0, .4), (1.8, .2), (4.4, .5), (5.6, 0)]); C0 = Vector((2.40, 1.86, 1.20)); A.olhar(0, C0); A.olhar(130, C0); A.olhar(148, Vector(L(.5, 0, 1.0))); A.estado(0, .1, .2); pano(A, cache, 'i7', [(o, .004) for o in D.objects if o.name.startswith('cama_')]); H = [Vector(olhos(A, L, pose, f / 24)) for f in range(N)]
    for f in range(N): k = suave(max(0, min(1, (f - 142) / (N - 1 - 142)))); c = C0.lerp(Vector((1.72, 1.92, 2.18)), k) + Vector((-.10, .06, 0)) * suave(min(1, f / 142)); al = Vector(L(.02, 0, .93)).lerp(Vector((.82, 3.02, .60)), k); E.cam(f, c, al, 30 - 3 * k, (H[f] - c).length, 3.5)
# ---------------------------------------------------------------- i8: conta para alguém de confiança
@E.cena('i8', 226)
def i8(cache):
    N = 226; noite(N, None, mesa=6, cabeceira=11, reb=((-.2, .5, 1.9), (.75, 2.7, 1.0), 6.5, 1.1, (1, .84, .66))); q.relogio('22:00'); L = Lugar((.58, 2.735), 4); A = E.ator((*L.pos, 0), L.giro); M = K.Gente('mae_au', (.97, 2.76, 0), -14, 1.66); AS = V(.96, 2.80, TOPO + .115); enc = lambda t: float(curva(t, [(6.7, 0), (7.9, 1), (9.4, 1)]))
    def pose(A, t):
        k = enc(t); r = corpo(A, L, t, .605, frente=curva(t, [(0, 16), (4, 13), (6.7, 11), (8, 5)]), lado=-15 * k, baixa=curva(t, [(0, 26), (2.4, 16), (4.2, 24), (6.4, 12), (7.8, 14)]), vira=curva(t, [(0, 4), (1.6, 28), (3.4, 30), (4.4, 6), (5.8, 28), (6.8, 18), (7.9, 2)]), inclina=curva(t, [(0, 0), (3, 4), (6.7, 0), (7.9, -25)]), resp=float(curva(t, [(0, .8), (7.6, .8), (8.4, 1.7)])), ritmo=3.8); pes_sentado(A, L, frente=.36); nas_coxas(A, L, .565, r, t, frente=.20, abre=.085)
    A.gravar(0, N - 1, lambda t: pose(A, t))
    def pm(t):
        k = enc(t); M.sentado(t, AS, -14, pes=[(1.21, 2.28), (.98, 2.24)], frente=curva(t, [(0, 13), (6.7, 11), (8, 5)]), cabeca=(curva(t, [(0, 14), (3, 10), (5, 15), (7.9, 16)]), curva(t, [(0, -32), (3, -26), (6.7, -33), (8.0, -18)]), curva(t, [(0, -4), (3, 3), (6.8, 0), (8.0, 14)]))); F, Lx = M.F, M.E
        M.braco('l', V(1.01, 2.52, TOPO + .235), un(Lx * .8 - F * .4 - Z * .3), un(-Lx * .85 + F * .4), -Z, pose='mesa', ombro=2); M.braco('r', V(.44, 2.86, .93 + .012 * math.sin(t * 1.6)), un(-Lx * .2 - F * 1.0 - Z * .5), un(-Lx * .8 + F * .45 - Z * .35), un(F * .7 + Lx * .5), pose='solta', ombro=6)
    M.gravar(0, N - 1, pm); piscadas(A, [(0, .35), (6.6, .4), (8.2, .85), (9.4, .9)], 1.3, 3.2, 5.2); chaves(A, 'dia3', [(0, .6), (9, .4)]); chaves(A, 'boca', [(0, .06), (1.0, .2), (1.3, .08), (1.7, .24), (2.1, .08), (2.9, .2), (3.2, .06), (5.0, .18), (5.4, .06), (9, .05)]); chaves(A, 'mouth-corner-puller', [(7.4, 0), (8.6, .4)]); sobrancelhas(A, [(0, .8), (6.5, .7), (8.6, .2)], []); [A.olhar(f, Vector(p)) for f, p in ((0, (.6, 1.9, .3)), (36, (1.05, 2.6, 1.3)), (90, (1.05, 2.6, 1.3)), (106, (.6, 1.9, .4)), (136, (1.05, 2.6, 1.3)), (170, (.7, 1.6, .6)))]; A.estado(0, .5, .4); pano(A, cache, 'i8', [(o, .004) for o in D.objects if o.name.startswith('cama_')]); H = Vector(olhos(A, L, pose, 4))
    for f in range(N): k = suave(f / (N - 1)); c = Vector((.98 - .06 * k, .62 + .22 * k, 1.12)); E.cam(f, c, (.82 - .02 * k, 2.72, .98 + .02 * k), 31 + 3 * k, (H - c).length, 3.2)
# ---------------------------------------------------------------- i9: três portas com ?; e o último susto
@E.cena('i9a', 175)
def i9a(cache):
    from cenas_dia3 import letra
    N = 175; s = K.novo(.06, neblina=.05, cor_neblina=(.02, .03, .05)); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .35; q.ATUAL[0] = 'corredor'; pa, ch = K.cor('parede_p', (44, 58, 86), .85), K.tx('wood_floor_worn', 1.6, 'm_chao', .35, .4); q.caixa('chao', (0, 0, -.05), (9, 8, .1), ch, bisel=0); Y0 = 1.2; X = (-1.55, 0, 1.55); W, Hh = .92, 2.06; Cc = ((255, 190, 90), (120, 200, 255), (255, 110, 100)); xs = [-4.5] + [x + d for x in X for d in (-W / 2, W / 2)] + [4.5]
    for i in range(0, 8, 2): q.caixa('par', ((xs[i] + xs[i + 1]) / 2, Y0 + .08, 1.5), (xs[i + 1] - xs[i], .16, 3.0), pa, bisel=0)
    for i, x in enumerate(X):
        q.caixa('par_c', (x, Y0 + .08, (Hh + 3.0) / 2), (W, .16, 3.0 - Hh), pa, bisel=0); br = K.cor(f'porta_{i}', ((150, 98, 52), (58, 92, 140), (140, 54, 50))[i], .42); piv = q.vazio(f'pp{i}', (x - W / 2 + .01, Y0 + .03, 0)); q.PAI[0] = piv; q.caixa('folha', (W / 2 - .01, 0, Hh / 2), (W - .03, .045, Hh - .02), br, bisel=.004)
        for zc, hz in ((.52, .74), (1.48, .92)):
            for xx, ww in ((W / 2 - .01, W * .62),): q.caixa('almof', (xx, -.026, zc), (ww, .012, hz), br, bisel=.006)
        q.torno('mac', [(0, .06), (.018, .058), (.026, .044), (.020, .026), (.010, .018), (.010, 0), (0, 0)], K.cor('latao_p', (214, 178, 104), .25, 1), 32, (W - .12, -.024, 1.0), (math.pi / 2, 0, 0)); q.PAI[0] = None
        l, _ = letra(f'tela_int{i}', '?', K.tela(f'tela_mint{i}', None, 3.0, Cc[i]), .74); l.parent = piv; l.location = (W / 2 - .01, -.040, 1.46); l.rotation_euler = (math.pi / 2, 0, 0); f0 = round((.9 + .42 * i) * 24); K.liga(l, [(0, 0), (f0, .5), (f0 + 2, .1), (f0 + 4, 1), (N, 1)])
        q.caixa('marco', (x - W / 2 - .04, Y0 - .012, Hh / 2 + .02), (.08, .03, Hh + .10), K.cor('marco_p', (206, 212, 222), .5)); q.caixa('marco', (x + W / 2 + .04, Y0 - .012, Hh / 2 + .02), (.08, .03, Hh + .10), D.materials['marco_p']); q.caixa('marco', (x, Y0 - .012, Hh + .05), (W + .16, .03, .10), D.materials['marco_p'])
        K.energia(K.luz(f'luz_i{i}', 'area', (x, Y0 - .30, 1.5), 0, tuple(c / 255 for c in Cc[i]), (x, -2, .3), .6, reflete=False), [(0, 0), (f0 + 3, 0), (f0 + 5, 12), (N, 12)]); K.luz(f'luz_tr{i}', 'area', (x, Y0 + 1.0, 1.4), 55, tuple(c / 255 for c in Cc[i]), (x, -1, .4), .8, 1.6)
        ab = lambda f: float(curva(f / 24, [(3.3 + .25 * i, 0), (4.3 + .25 * i, 11 + 3 * i), (7.3, 15 + 4 * i)]))
        for f in range(0, N, 3): K.anima(piv, f, rot=(0, 0, ab(f)))
    q.caixa('fundo_p', (0, Y0 + 2.6, 1.5), (9, .1, 3), K.cor('fd', (30, 36, 50), .9), bisel=0); K.luz('luz_topo', 'area', (0, -2.2, 2.9), 60, (.75, .84, 1), (0, 1, 1), 2.2, reflete=False); h = K.quadro('marca', .9, .225, K.foto('m_marca', 'placa_hryz.png' if os.path.exists(K.TEX + 'placa_hryz.png') else 'placa_hryz.jpg', .5), (0, Y0 - .02, 2.52))
    for f in range(N): k = suave(f / (N - 1)); c = Vector((.35 - .35 * k, -4.6 + 1.3 * k, 1.30)); E.cam(f, c, (0, Y0, 1.24), 30, Y0 - c.y, 5)
@E.cena('i9b', 73)
def i9b(cache):
    N = 73; quarto_calmo(N); q.relogio('23:40'); E.falha('mesa', [(0, 0), (N, 0)]); E.falha('cabeceira', [(0, 5), (N, 5)]); D.objects['reb'].data.energy = 5; L = CAMA; A = E.ator((*L.pos, 0), L.giro); pose = lambda A, t: deitado(A, L, t + 9, 0, 0); A.gravar(0, N - 1, lambda t: pose(A, t)); piscadas(A, [(0, 1)]); chaves(A, 'boca', [(0, .10)]); chaves(A, 'mouth-corner-puller', [(0, .4)]); A.estado(0, .1, .1); pano(A, cache, 'i9b', [(o, .004) for o in D.objects if o.name.startswith('cama_')]); E.presenca([(0, (2.80, 4.82, 0))], -20, corpo=False, olhos=[(0, 0), (40, 0), (43, 1), (53, 1), (55, 0), (N, 0)]); m = Vector((.45, 3.02, .70))
    for f in range(N): k = f / (N - 1); c = Vector((-.28 + .05 * k, 1.72 + .05 * k, 1.36)); E.cam(f, c, (1.50, 3.80, 1.00), 31, (m - c).length + 1.0 * suave(max(0, min(1, (f - 20) / 22))), 4)
