"""O FIM: os dois no telhado (m8), a cidade responde (m9), a tela final (n6) e o hospital de verdade (n3, n4)"""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, atuar, bichos as B
from poses import *
from cenas_cidade import qs, chave, voo
from cenas_mercado import caras, suave
from cenas_escola import garoto, fecha_
from cenas_onca import Lanterna, de_pe, lua, np3
from cenas_telhado import telhado, sinal, pisca_, caixotes, sentado_t, maos_colo, EU, RUMO, V
from cenas_predio import corredor
from cenas_hospital import hospital, recostado, LEITO, BOLSA, TOPO, pijama
from cenas_porteiro import pinta, mexe_bolsa, gota, dormindo, SEG, N3
from lucia import anda, lucia
D = bpy.data; un = atuar.un; curva = atuar.curva
from cenas_frente import outra
def segura_lanterna(g, lan, t, F, Lx):
    c = np3(lan.c(t)); d = un(np3(lan.alvo(t)) - c); x = un(-Lx * -.85 + F * .45 + Z * .35); x = un(x - d * (x @ d)); pa = np.cross(d, x); g.braco('r', c - x * .082 - pa * .030, un(-Lx * .55 - Z - F * .35), x, pa, 'segura')
def luzes(N, quando, n=130, semente=4, tam=(.20, .55), abre=46, olho=None, pronto=False):
    """pontinhos de luz espalhados nos prédios: cada um pisca TRÊS vezes e depois fica aceso. quando(i, azimute) = segundo em que começa"""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); r = np.random.default_rng(semente); o0 = olho or EU + V(0, 0, 4.2); m = [q.emissor(f'luz_cid{k}', c, 20) for k, c in enumerate(((255, 226, 176), (255, 206, 140), (236, 240, 255)))]; P = []
    fixos = [(-27, .8), (24, 1.2), (-3, .5)]; az = [a for a, _ in fixos] + list(r.uniform(-abre, abre, n * 3))
    for i, a in enumerate(az):
        if len(P) >= n: break
        b = math.atan2(-.917, -.40) * 0 - math.pi / 2 + math.radians(a); e = math.radians(fixos[i][1] if i < 3 else r.uniform(-1.4, 5.5) if r.random() < .8 else r.uniform(-1, 1)); d = V(math.cos(b) * math.cos(e), math.sin(b) * math.cos(e), math.sin(e)); ok, p, no, *_ = sc.ray_cast(dg, o0 + d * 16, d, distance=900)
        if not ok or (p - o0).length < 45: continue
        P.append((p - d * .5, (p - o0).length, a))
    P[3:] = sorted(P[3:], key=lambda x: r.random())
    for i, (p, dist, a) in enumerate(P):
        b = q.torno('ponto', [(0, 0), (r.uniform(*tam) * dist / 150 * (1.5 if i < 3 else 1), 0)], m[0 if i < 3 else r.integers(3)], 14); b.location = p; b.rotation_euler = (o0 - p).to_track_quat('Z', 'Y').to_euler(); t0 = quando(i, a); L = []
        for k in range(3): L += [(t0 + k * .5, 1), (t0 + k * .5 + .28, 0)]
        L.append((t0 + 1.75, .8)); b.scale = (.001,) * 3 if not pronto else (.8,) * 3; b.keyframe_insert('scale', frame=-1)
        if not pronto:
            for t, v in L:
                f = round(t * 24)
                if f < N + 2: b.scale = [.001 if v else 1] * 3; b.keyframe_insert('scale', frame=f - 1); b.scale = [max(.001, v)] * 3; b.keyframe_insert('scale', frame=f)
        if b.animation_data and b.animation_data.action:
            for c in b.animation_data.action.fcurves:
                for kp in c.keyframe_points: kp.interpolation = 'CONSTANT'
    print('LUZES', len(P)); return P
PIS = [(4.15 + i * .44, .24) for i in range(6)]
@E.cena('m8', qs('m8'))
def m8(cache):
    """de costas: agora são dois, duas lanternas e uma galinha"""
    N, T, A, L = sinal('m8', 'estrelas', PIS, pos=(.42, 28.75), galinha=False); G = Lugar((-.46, 28.70), 0); g = outra((-.46, 28.70), 0); on = pisca_(PIS); ap = suave([(3.4, 0), (4.0, 1), (T, 1)])
    lan = Lanterna(N, lambda t: G(.34 + .04 * ap(t), -.15 - .14 * ap(t), .92 + .22 * ap(t)), lambda t: G(.34, -.30, 1.10) + np3((6 * ap(t), -40, -22 * (1 - ap(t)) + 2.0)), on, 16000, 20, nome='lant_2')
    def pl(t): g.em_pe(t, (-.46, 28.70), 0, frente=3, cabeca=(-2, 22 * chave([(.6, 0), (1.3, 1), (2.6, 1), (3.3, 0)], t), 0)); segura_lanterna(g, lan, t, g.F, g.E); g.solto('l', abre=10, frente=5, dobra=18, afasta=4)
    g.gravar(0, N - 1, pl); h = B.Galinha([(.98, 27.49)], giro=-8); h.K.update(altura=[(0, .915)], vira=[(0, 0), (.9, 0), (1.0, 32), (2.4, 32), (2.5, -28), (3.6, -28), (3.7, 0)]); voo(N, [(0, (.10, 32.1, 1.62)), (T, (.05, 31.5, 1.56))], [(0, (-.10, 24, 1.42)), (T, (-.10, 24, 1.48))], [(0, 28), (T, 29)], 4, lambda t: V(0, 28.7, 1.2))
@E.cena('m9', qs('m9'))
def m9(cache):
    """três à esquerda, três à direita, três no fundo; o escuro se enche de luz e a câmera sobe"""
    N = qs('m9'); T = N / 24; X = telhado(N); s = X['s']; E.AJUSTE[2] = .0012; r = np.random.default_rng(9); lua((0, 28.7, 1), 150, .9); P = luzes(N, lambda i, a: (1.25, 2.15, 3.05)[i] if i < 3 else 3.6 + 3.9 * (i / 130) ** .62 + r.uniform(0, .3))
    A, L = garoto((.42, 28.75), 0); A.gravar(0, N - 1, lambda t: (de_pe(A, L, t, frente=1, baixa=-4 - 5 * chave([(3, 0), (5, 1)], t), vira=curva(t, [(0, 0), (1.3, 0), (1.7, 16), (2.2, 16), (2.6, -14), (3.2, 0), (T, 0)]), ritmo=3), [A.solto(l, abre=10, frente=5, dobra=18, afasta=4) for l in 'lr']) and None, pre=0, segura=0); A.olhar(0, V(-20, -60, 6)); fecha_(A, N, 3)
    g = outra((-.46, 28.70), 0); g.gravar(0, N - 1, lambda t: (g.em_pe(t, (-.46, 28.70), 0, frente=1, cabeca=(-5, curva(t, [(0, 0), (1.3, 0), (1.7, 16), (2.2, 16), (2.6, -14), (3.2, 0), (T, 0)]), 0)), [g.solto(l, abre=10, frente=5, dobra=18, afasta=4) for l in 'lr']) and None); h = B.Galinha([(.98, 27.49)], giro=-8); h.K.update(altura=[(0, .915)], vira=[(1.2, 0), (1.3, -30), (2.1, -30), (2.2, 30), (3, 0)], asas=[(4, 0), (4.4, .7), (5.2, 0)])
    voo(N, [(0, (.10, 32.0, 1.60)), (3.0, (.08, 32.6, 1.75)), (T, (0, 40.6, 4.9))], [(0, (-.10, 24, 1.50)), (3.0, (-.08, 22, 1.70)), (T, (0, 10, 2.9))], [(0, 28), (T, 24)], 5, lambda t: V(0, 10, 3))
@E.cena('n6', qs('n6'))
def n6(cache):
    """tela final: os dois sentados embaixo, a cidade acesa e o céu livre para os cartões"""
    N = qs('n6'); T = N / 24; X = telhado(N); E.AJUSTE[2] = .0012; lua((0, 29, 1), 150, .9); luzes(N, lambda i, a: 0, pronto=True); caixotes(.44, 29.02); caixotes(-.50, 29.02, -5); A, L = garoto((.44, 29.0), 0)
    def pose(A, t): r = sentado_t(A, L, t, frente=6, baixa=-4, vira=10 * math.sin(t * .5), ritmo=3.6); maos_colo(A, L, r, t)
    A.gravar(0, N - 1, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, V(0, -60, 6)); fecha_(A, N, 3); g = outra((-.50, 29.0), 0); G = Lugar((-.50, 29.0), 0)
    def pl(t): g.sentado(t, (-.50, 29.0, .50), 0, frente=7, cabeca=(-3, 8 * math.sin(t * .43 + 1), 0), vivo=.8); [g.braco(l, N3(G(.27, e * .11, .58)), un(G.E * e * .9 - Z * .5), un(G.F * .8 - G.E * e * .4 - Z * .2), -Z, SEG) for l, e in LADOS]
    g.gravar(0, N - 1, pl); h = B.Galinha([(.98, 27.49)], giro=6); h.K.update(altura=[(0, .915)], agacha=[(0, .05)], vira=[(0, 0), (1.8, 0), (1.9, 26), (4, 26), (4.1, -20), (6.5, -20), (6.6, 8)]); voo(N, [(0, (0, 33.4, 2.15)), (T, (0, 34.2, 2.35))], [(0, (0, 20, 3.45)), (T, (0, 20, 3.60))], 22, 6, lambda t: V(0, 20, 3))
# ------------------------------------------------------------------ vida real
AZUL = dict(roupa=(.30, .62, 2.3, 1.0))
def acende(s, w=30):
    m = q.emissor('luz_painel', (255, 250, 240), 6); q.caixa('luz_painel_c', (.6, .2, 2.735), (1.2, .6, .02), m, bisel=0); return K.luz('luz_teto', 'area', (.6, .2, 2.70), w, (1, .96, .90), (.6, .2, 0), 1.2, .6, reflete=False)
def lencol(N, ate=.62, mexe=None):
    """lençol azul-claro sobre as pernas: superfície que cai dos lados; ate(t) = até onde (x) ele cobre"""
    nx, ny = 46, 34; me = D.meshes.new('cobertor'); F = [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]; me.from_pydata([(0, 0, 0)] * (nx * ny), [], F); me.materials.append(K.tx('rough_linen', .7, nome='manta_real', cor=(150, 178, 200), rug=.95) if False else K.cor('manta_real', (138, 172, 200), .95)); o = D.objects.new('cobertor', me); bpy.context.scene.collection.objects.link(o); o['viva'] = 1; [setattr(p, 'use_smooth', True) for p in me.polygons]; rr = np.random.default_rng(3); on = [(rr.uniform(3, 11), rr.uniform(4, 14), rr.uniform(0, 6), rr.uniform(.0015, .004)) for _ in range(12)]
    U, W = np.meshgrid(np.linspace(0, 1, nx), np.linspace(-1, 1, ny), indexing='ij')
    def f(fr):
        t = fr / 24; x1 = ate(t) if callable(ate) else ate; x = .34 + (x1 - .34) * U; y = W * .62; a = np.abs(y); per = .115 * np.exp(-((a - .105) / .10) ** 4) * np.clip((x - .62) / .2, 0, 1) + .19 * np.exp(-((x - .60) / .13) ** 2) * np.exp(-(a / .30) ** 4); z = TOPO + .034 + per * 1.12 + .17 * np.exp(-(a / .37) ** 6) * np.clip((x - .72) / .22, 0, 1) + sum(h * np.sin(p * x * 3 + k * y * 2 + s_) for p, k, s_, h in on); z = np.where(a > .47, z - (a - .47) * 2.2, z); y = np.where(a > .47, np.sign(y) * (.47 + (a - .47) * .35), y); z = z + .02 * np.clip((U - .93) / .07, 0, 1); me.vertices.foreach_set('co', np.stack([x, y, z], 2).ravel().astype(np.float32)); me.update()
    K.por_quadro(f); f(0); return o
@E.cena('n3', qs('n3'))
def n3(cache):
    """hospital de verdade, hoje à noite: a profissional troca a bolsa, ajeita o cobertor e apaga a luz"""
    N = qs('n3'); T = N / 24; c1 = int(5.0 * 24); E.CORTES.append(c1); s = hospital('noite', ventilador=False, porta=104); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .15; te = acende(s); pinta('parede_h', (222, 226, 222)); co = K.luz('luz_corr', 'area', (-1.4, -3.4, 2.6), 26, (1, .95, .86), (-1.4, -3.0, 0), 1.2, reflete=False); K.luz('cab', 'area', (2.2, -.1, 1.75), 2.2, (1, .82, .58), (1.3, 0, .8), .5, .1, reflete=False)
    ap = round((T - .75) * 24); K.energia(te, [(0, 30), (ap - 1, 30), (ap, 0), (N, 0)]); pai = [o for o in D.objects if o.name.startswith('luz_painel_c')][0]; K.some(pai, [(0, 1), (ap, 0)]); dormindo(N); so = suave([(6.2, 0), (7.4, 1)]); lencol(N, lambda t: 1.24 + .30 * so(t)); g = lucia((1.02, 1.24), 84, N, cor=AZUL)
    def pl(t):
        if t * 24 < c1 - .5: k = chave([(0, .7), (1, 1), (4, 1), (5, .5)], t); gota(g, t, (1.14, 1.12), 96, perto=1)
        else:
            u = so(t); vai = chave([(7.9, 0), (8.7, 1)], t); x = 1.02 + .26 * u; y = .80 + .22 * vai; g.em_pe(t, (x, y), 4, frente=30 * (1 - vai) + 3, cabeca=(12 * (1 - vai), 0, 0)); F, Lx = g.F, g.E; xb = 1.24 + .30 * u
            for l, e in LADOS: m = N3([xb - .03, .40, TOPO + .20]) if e > 0 else N3([xb - .30, .42, TOPO + .18]); g.braco(l, m + (N3([x, y, .825]) + F * .05 + Lx * e * .215 - m) * vai + F * .10 * math.sin(math.pi * vai), un((Lx * e * .8 + Z * .2 - F * .3) * (1 - vai) + (Lx * e * .35 - F) * vai), un((F + Lx * e * .05 - Z * .2) * (1 - vai) + (F * .16 - Z) * vai), un(-Z * (1 - vai) - Lx * e * vai), SEG)
    g.gravar(0, N - 1, pl)
    for f in range(N):
        if f < c1: k = f / c1; p = V(.02 + .10 * k, -.02, 1.52); E.cam(f, p, V(1.36, 1.10, 1.40), 32 + 2 * k, 1.7, 3.6)
        else: k = (f - c1) / (N - c1); p = V(.20 + .05 * k, -1.72, 1.40); E.cam(f, p, V(.70, .30, 1.13), 31 + 1.5 * k, 2.1, 4)
@E.cena('n4', qs('n4'))
def n4(cache):
    """ela segue para o próximo quarto, pelo corredor aceso"""
    N = qs('n4'); T = N / 24; s = corredor(abertas=(3, 6)); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .25; [(K.luz(f'luz_t{i}', 'area', (x, 0, 2.62), 26, (1, .95, .86), (x, 0, 0), 1.2, .5, reflete=False)) for i, x in enumerate((-1.5, 2.5, 6.5))]; g = lucia((0, 0), 90, N, cor=AZUL); g.gravar(0, N - 1, lambda t: anda(g, t, [(-1.2, .1), (1.4, .05), (3.4, -.25), (6, -.4)], 1.15, .58, frente=3)); voo(N, [(0, (-3.6, .15, 1.45)), (T, (-3.0, .12, 1.45))], [(0, (0, .05, 1.25)), (T, (1.5, 0, 1.25))], [(0, 32), (T, 34)], 4, lambda t: V(-1.2 + 1.15 * t, 0, 1.2))
@E.cena('n2', qs('n2'))
def n2(cache):
    """em casa, no quarto dele: boceja e cai na cama"""
    import cenas_dia7 as D7; N = qs('n2'); T0 = 3.75; s = D7.quarto_calmo(N); s['expo'] = s.get('expo', 0) - .18; q.relogio('22:00'); D.objects['reb'].data.energy = 5; D.objects['reb'].data.color = (1, .80, .58); L = D7.CAMA; A = E.ator((*L.pos, 0), L.giro); pose = lambda A, t: D7.deitado(A, L, t, T0, aceno=0, mao=__import__('cenas_chao').na_coxa); A.gravar(0, N - 1, lambda t: pose(A, t)); caras(A, pisca=[(0, .2), (1.2, .3), (1.9, .85), (2.9, .5), (3.7, .9), (4.2, 1)], boca=[(0, .05), (1.5, .06), (2.1, .75), (2.7, .65), (3.2, .06), (4.6, .03)], sorriso=[(0, .30), (1.4, .1), (3.4, .15), (4.6, .28)]); C0 = V(2.40, 1.86, 1.20); A.olhar(0, C0); A.estado(0, .2, .2); __import__('cenas_chao').pano(A, cache, 'n2', [(o, .004) for o in D.objects if o.name.startswith('cama_')])
    for f in range(N): t = f / 24; k = chave([(3.4, 0), (N / 24, 1)], t); c = C0.lerp(V(1.90, 1.90, 1.80), k); al = V(*L(.02, 0, .93)).lerp(V(.82, 3.02, .60), k); h = V(*olhos(A, L, pose, t)); E.cam(f, c, al, 30, (h - c).length, 3.5)
