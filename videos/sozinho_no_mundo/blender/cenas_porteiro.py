"""O OUTRO HOSPITAL (m6), as duas bolsas (m7a a m7d) e o hospital de verdade (n3, n4)"""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K, atuar
from poses import *
from cenas_cidade import qs, chave, voo
from cenas_mercado import caras, suave
from cenas_hospital import hospital, recostado, LEITO, BOLSA, TOPO
from cenas_acorda import deitado, fecha
from cenas_dia1 import chaves
from lucia import lucia, anda, vela, tremula
from cenas_hospital import pijama
import cenas_gente as CG
D = bpy.data; V = lambda *a: Vector(a); curva = atuar.curva; un = atuar.un; N3 = np.array
SEG = dict(index=(26, 34, 18), middle=(28, 36, 18), ring=(30, 38, 20), pinky=(32, 40, 22), polegar=.5)
def pinta(nome, c): m = D.materials.get(nome); m and setattr(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'], 'default_value', (*[(x / 255) ** 2.2 for x in c], 1))
def outro(N, expo=.9, hora='noite'):
    """quarto do outro hospital: parede creme e faixa verde"""
    s = hospital(hora, ventilador=False, porta=104); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = expo; pinta('parede_h', (226, 214, 190)); pinta('faixa_h', (120, 158, 116)); pinta('rodape_h', (92, 112, 84)); pinta('cortina_h', (206, 190, 140)); return s
def porteiro(pos, giro, N): return K.Gente('marido_mi', (*pos, 0), giro, 1.86, dict(roupa=(3.0, 3.8, 5.2, 1.0)))
def dormindo(N, quem='nina', alt=1.56, cores={}):
    A, L = CG.nina(LEITO.pos, LEITO.giro); pijama(); A.gravar(0, N - 1, lambda t: recostado(A, LEITO, t, 0, resp=1.4), pre=0, segura=0); A.estado(0, .5, .1); chaves(A, 'pisca', [(0, 1)]); caras(A, junta=[(0, 0)], boca=[(0, .04)]); A.ligar(); return A
def lampiao(loc, N, w=14):
    """lampião de acampamento a pilha, em pé"""
    x, y, z = loc; q.torno('lamp_base', [(0, 0), (.055, 0), (.058, .012), (.050, .034), (.044, .040)], K.cor('lamp_v', (40, 92, 66), .4), 32, loc); q.torno('lamp_tampa', [(.044, .150), (.052, .156), (.040, .182), (0, .188)], K.cor('lamp_v', (40, 92, 66), .4), 32, loc); q.torno('lamp_luz', [(0, .044), (.026, .044), (.026, .146), (0, .146)], q.emissor('luz_lamp', (255, 214, 150), 9), 24, loc); [q.tubo('lamp_h', [(x + .046 * math.cos(a), y + .046 * math.sin(a), z + .036), (x + .046 * math.cos(a), y + .046 * math.sin(a), z + .154)], .0022, K.cor('lamp_a', (170, 172, 174), .3, .9)) for a in (.8, 2.37, 3.94, 5.5)]; q.tubo('lamp_alca', [(x + .05 * math.cos(a), y, z + .165 + .075 * math.sin(a)) for a in np.linspace(0, math.pi, 14)], .0022, K.cor('lamp_a', (170, 172, 174), .3, .9))
    return K.luz('luz_lampiao', 'ponto', (x, y, z + .26), w, (1, .74, .44), raio=.05, reflete=False)
def mexe_bolsa(g, t, pos, giro, k=1.0, alto=1.44, frente=6, um='r'):
    """de pé, as duas mãos na bolsa"""
    aj = .012 * math.sin(t * 4.2) * k; g.em_pe(t, pos, giro, frente=frente * k, cabeca=(4 - 12 * k, 0, 0)); F, Lx = g.F, g.E
    for l, e in (('l', 1), ('r', -1)):
        alvo = N3([BOLSA.x, BOLSA.y, alto - .03 * (e > 0) + aj * e]) - F * .075 + Lx * e * .075; b = N3([pos[0], pos[1], 1.02]) + F * .28 + Lx * e * .20; m = b + (alvo - b) * k
        g.braco(l, m, un(Lx * e * .8 - Z), un(F * .6 + Z * .75), un(-Lx * e), SEG)
@E.cena('m6', qs('m6'))
def m6(cache):
    """o porteiro: entra com o lampião; a última enfermeira ensina; depois ele troca sozinho, até não aguentar mais"""
    N = qs('m6'); T = N / 24; c1, c2, c3 = int(4.35 * 24), int(8.25 * 24), int(10.1 * 24); E.CORTES.extend([c1, c2, c3]); s = outro(N, 1.75); dormindo(N); K.modelo('painted_wooden_chair_01', (.98, 1.18, 0), 20); L1 = lampiao((1.98, -1.28, .735), N, 20); lp = K.luz('contra', 'area', (.2, 1.9, 2.4), 7, (.50, .66, 1), (1, .2, 1), 1.0, reflete=False); K.luz('corr', 'area', (-1.3, -4.2, 2.5), 5, (.5, .66, 1), (-1.4, -2.4, 1), .8, reflete=False); K.luz('lb', 'area', (.95, .35, 1.95), 3, (1, .78, .50), tuple(BOLSA), .4, reflete=False)
    g = porteiro((-1.5, -3.3), 180, N); P = [(-1.5, -3.55), (-1.42, -2.2), (-1.0, -1.05), (-.7, -.75)]
    def pl(t):
        f = t * 24
        if f < c1 - .5: anda(g, t * .62, P, 1.0, .60, frente=4, cabeca=(8, 0, 0))
        elif f < c2 - .5: k = chave([(4.4, .2), (5.6, 1)], t); mexe_bolsa(g, t, (.88, .92), 92, k, 1.45)
        elif f < c3 - .5: mexe_bolsa(g, t, (.88, .92), 92, 1.0, 1.45)
        else:
            k = chave([(10.4, 0), (11.4, .75), (11.6, .25), (12.4, 1)], t); g.sentado(t, (.98, 1.18, .46), 20, frente=16 + 14 * k, cabeca=(10 + 30 * k, 6 * k, 4 * k), vivo=.7); F, Lx = g.F if hasattr(g, 'F') else None, None
            a = math.radians(20); F, Lx = N3([math.sin(a), -math.cos(a), 0]), N3([math.cos(a), math.sin(a), 0]); [g.braco(l, N3([.98, 1.18, .60]) + F * .30 + Lx * e * .13, un(Lx * e * .9 - Z * .5), un(F * .7 - Lx * e * .6 - Z * .2), un(-Z), SEG) for l, e in (('l', 1), ('r', -1))]
    g.gravar(0, N - 1, pl); h = K.Gente('professora', (2.18, 1.15, 0), -84, 1.62, dict(roupa=(.95, .55, .62, 1.0)))
    def pe(t):
        if not c1 - .5 <= t * 24 < c2 - .5: h.em_pe(t, (30, 30), 0); return
        k = chave([(4.4, .4), (5.0, 1), (7.2, 1), (8.2, .55)], t); h.em_pe(t, (2.18, 1.15), -84, frente=5, cabeca=(-2, 8 - 10 * k, 0))      # ao lado do suporte: o rosto dela aparece
        F, Lx = h.F, h.E; m = N3([BOLSA.x, BOLSA.y, 1.40 - .16 * (1 - k)]); h.braco('r', m - F * .13 + Lx * -.02 - Z * .02, un(-Lx - Z), un(F * .85 + Z * .45), un(Lx * .8 - Z * .3), SEG); h.solto('l', abre=10, frente=14, dobra=60, afasta=4)
    h.gravar(0, N - 1, pe); lan = K.luz('mao_l', 'ponto', (-1.4, -2.6, 1.1), 7, (1, .74, .44), raio=.05, reflete=False)
    for f in range(0, N, 2):
        t = f / 24; q_ = anda.__name__; d = t * .62; lan.location = (-1.25 + .5 * min(1, d / 2.6), -3.0 + d * .85, 1.0); lan.keyframe_insert('location', frame=f)
    K.energia(lan, [(0, 22), (c1 - 1, 22), (c1, 0), (N, 0)])
    for f in range(N):
        if f < c1: k = f / c1; p, a, l, fo = V(-1.28 + .06 * k, -4.38 + .45 * k, 1.60), V(-.70, 0, 1.18), 26, 2.6
        elif f < c2: k = (f - c1) / (c2 - c1); p, a, l, fo = V(.36 + .04 * k, -.24, 1.52), V(1.46, 1.12, 1.43), 29, 1.7
        elif f < c3: k = (f - c2) / (c3 - c2); p, a, l, fo = V(.40 + .04 * k, -.24, 1.52), V(1.46, 1.10, 1.43), 29, 1.7
        else: k = (f - c3) / (N - c3); p, a, l, fo = V(-.62 + .10 * k, -.95, 1.30), V(1.15, .42, .92), 30, 2.4
        E.cam(f, p, a, l, fo, 3.0)
def gota(g, t, pos, giro, perto=0.0):
    """uma mão ampara a bolsa por trás, a outra regula o conta-gotas"""
    a = .5 + .5 * math.sin(t * 3.1); g.em_pe(t, pos, giro, frente=8, cabeca=(6, 0, 0)); F, Lx = g.F, g.E; c = N3([BOLSA.x - .012, BOLSA.y - .012, BOLSA.z - .27]); g.braco('l', N3([BOLSA.x - .115 + .045 * perto, BOLSA.y + .075 - .020 * perto, BOLSA.z - .10]), un(Lx * .6 - Z), un(F * .9 + Z * .35), un(-Lx * .9 + F * .1), dict(index=(8, 12, 8), middle=(8, 12, 8), ring=(10, 14, 8), pinky=(12, 16, 10), polegar=.2)); pinca(g, Lugar(pos, giro), 'r', c, un(F * .9 + Z * .30), un(Lx * .8 - Z * .35), eixo=un(Lx + F * .2 * a), diz='gota', ombro=2)
def bolsa_perto(N):
    for f in range(N): k = f / 66; p = V(1.10 + .03 * k, .22 + .05 * k, 1.47); E.cam(f, p, V(1.56, 1.02, 1.475), 48 + 2 * k, .92, 3.4)
@E.cena('m7a', 64)
def m7a(cache):
    """a bolsa dele, as mãos da Lúcia"""
    N = 64; s = hospital('tarde', ventilador=False); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = .30; g = lucia((1.06, 1.12), 96, N); g.gravar(0, N - 1, lambda t: gota(g, t, (1.06, 1.12), 96)); bolsa_perto(N)
@E.cena('m7b', 66)
def m7b(cache):
    """a bolsa dela, as mãos do porteiro: mesmo quadro"""
    N = 66; s = outro(N, 1.15); lampiao((1.98, -1.28, .735), N, 12); K.luz('lb', 'area', (.95, .35, 1.95), 8, (1, .78, .50), tuple(BOLSA), .4, reflete=False); K.luz('contra', 'area', (.4, 1.9, 2.3), 6, (.50, .66, 1), (1.6, 1, 1.4), .8, reflete=False); g = porteiro((1.04, 1.13), 96, N); g.gravar(0, N - 1, lambda t: gota(g, t, (1.04, 1.13), 96)); bolsa_perto(N)
def vigia(g, t, fecha, ap=(1.10, 1.14), giro=8, z=.46):
    """sentado ao lado da cama, brigando com o sono: a cabeça cai e volta"""
    k = chave(fecha, t); a = math.radians(giro); F, Lx = N3([math.sin(a), -math.cos(a), 0]), N3([math.cos(a), math.sin(a), 0]); g.sentado(t, (*ap, z), giro, frente=14 + 8 * k, cabeca=(6 + 26 * k, 5 * k, 0), vivo=.8); o = N3([*ap, z + .14]); [g.braco(l, o + F * .30 + Lx * e * .12, un(Lx * e * .9 - Z * .5), un(F * .7 - Lx * e * .6 - Z * .2), un(-Z), SEG) for l, e in (('l', 1), ('r', -1))]
def por_tras(N):
    for f in range(N): k = f / 94; p = V(.10 + .08 * k, 1.78, 1.52); E.cam(f, p, V(1.46, -.10, .92), 28 + 2 * k, 1.5, 3.0)
@E.cena('m7c', 88)
def m7c(cache):
    """Lúcia acordada ao lado dele"""
    N = 88; pose = lambda A, L, t: recostado(A, L, t, 0, resp=1.4); s, A, L = deitado(cache, 'm7c', N, pose, 1.45, 'noite', ventilador=False); chaves(A, 'pisca', [(0, 1)]); fecha(A, cache, 'm7c', pose, L, N); K.modelo('painted_wooden_chair_01', (1.10, 1.14, 0), 8); g = lucia((1.10, 1.14), 8, N); g.gravar(0, N - 1, lambda t: vigia(g, t, [(0, 0), (.6, 0), (1.5, 1), (1.7, 0), (2.6, .1), (3.6, .5)])); ch = vela((1.98, -1.28, .735)); lv = K.luz('luz_vela', 'ponto', (1.92, -1.22, .95), 12, (1, .66, .34), raio=.03, reflete=False); tremula(ch, lv, N); K.luz('luar', 'area', (-.5, 1.7, 2.4), 9, (.48, .64, 1), (1.2, .2, .9), 1.0, reflete=False); por_tras(N)
@E.cena('m7d', qs('m7') - 64 - 66 - 88)
def m7d(cache):
    """o porteiro acordado ao lado dela: mesmo quadro"""
    N = qs('m7') - 64 - 66 - 88; s = outro(N, 1.45); dormindo(N); K.modelo('painted_wooden_chair_01', (1.10, 1.14, 0), 8); g = porteiro((1.10, 1.14), 8, N); g.gravar(0, N - 1, lambda t: vigia(g, t, [(0, .2), (.8, .9), (1.0, .05), (2.6, .1), (T_(N), .3)])); lampiao((1.98, -1.28, .735), N, 14); K.luz('luar', 'area', (-.5, 1.7, 2.4), 9, (.48, .64, 1), (1.2, .2, .9), 1.0, reflete=False); por_tras(N)
def T_(N): return N / 24
