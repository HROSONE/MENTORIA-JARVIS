"""provas de roupa num estúdio claro"""
import bpy, math, numpy as np
from mathutils import Vector
import estudio as E, quarto as q, cenarios as K, atuar, roupas
from poses import *
from cenas_hospital import pijama
D = bpy.data
@E.cena('mo', 5)
def mo(cache):
    s = K.novo(.10, forca=.5, ceu='kloofendal_misty_morning_puresky'); s.frame_start, s.frame_end = 0, 4; s['expo'] = .1; c = K.cor('est', (150, 180, 196), .8); q.caixa('chao', (0, 0, -.05), (6, 6, .1), c, bisel=0); q.caixa('fundo', (0, 2.2, 1.5), (6, .1, 3), c, bisel=0); q.caixa('banco', (0, .22, .23), (.5, .4, .46), K.cor('ban', (210, 214, 214), .6))
    K.luz('l1', 'area', (-1.8, -2.2, 2.4), 95, (1, .96, .9), (0, 0, .8), 1.4, reflete=False); K.luz('l2', 'area', (2.2, -.6, 1.8), 40, (.8, .9, 1), (0, 0, .8), 1.2, reflete=False); K.luz('l3', 'area', (1.2, 1.6, 2.4), 45, (.9, .95, 1), (0, 0, 1), 1, reflete=False)
    A = E.ator((0, 0, 0), 0); pijama(); roupas.moletom(A, (0, 0, 0), 0); L = Lugar((0, 0), 0); D.objects['banco'].location.z = -1
    def pose(A, t):
        f = round(t * 24)
        if f == 3: r = corpo(A, L, t, .60, frente=10, baixa=4); pes_sentado(A, L, frente=.36); nas_coxas(A, L, .60, r, t)
        else:
            corpo(A, L, t, .725, frente=2, vira=-10 if f == 4 else 0); pes_em_pe(A, L); [A.solto(l) for l in 'lr']
            if f == 4: A.braco('r', L(.12, -.30, 1.30), un(-L.E - Z * .4), Z, L.F, pose=ABERTA, ombro=8)
    A.gravar(0, 4, lambda t: pose(A, t), pre=0, segura=0); A.olhar(0, Vector((.3, -3, 1.3))); A.ligar()
    for f, (p, a, l) in enumerate((((.0, -2.3, 1.15), (0, 0, .92), 50), ((.9, 1.9, 1.35), (0, 0, .98), 50), ((-1.9, -.9, 1.2), (0, 0, .95), 50), ((1.0, -1.9, 1.15), (0, -.05, .75), 45), ((-.1, -1.9, 1.2), (-.05, 0, 1.05), 50))): p, a = Vector(p), Vector(a); E.cam(f, p, a, l, (a - p).length, 6)
@E.cena('gb', 72)
def gb(cache):
    """galinha e onça andando"""
    import bichos as B
    s = K.novo(.10, forca=.5, ceu='kloofendal_misty_morning_puresky'); s.frame_start, s.frame_end = 0, 71; s['expo'] = .1; c = K.cor('est', (150, 180, 196), .8); q.caixa('chao', (0, 0, -.05), (9, 6, .1), c, bisel=0); q.caixa('fundo', (0, 2.2, 1.5), (9, .1, 3), c, bisel=0)
    K.luz('l1', 'area', (-1.8, -2.4, 2.6), 150, (1, .96, .9), (0, 0, .4), 1.4); K.luz('l2', 'area', (2.4, -.8, 1.8), 60, (.8, .9, 1), (0, 0, .4), 1.2)
    g = B.Galinha([(.9, -1.0), (0, -1.0), (-.8, -1.0)], [(0, 0), (1.5, .55), (3, .55)]); g.K.update(bica=[(1.6, 0), (1.9, 1), (2.1, .8), (2.25, 1), (2.6, 0)], vira=[(2.6, 0), (2.8, 35)], inclina=[(2.6, 0), (2.8, 18)])
    o = B.Onca([(2.2, .5), (0, .5), (-2, .5)], [(0, 0), (3, 2.4)]); o.K['vira'] = [(1.5, 0), (2.2, -50)]
    for f in range(72): E.cam(f, Vector((.1, -4.2, .8)), Vector((.1, 0, .42)), 38, 3.8, 9)
@E.cena('gc', 4)
def gc(cache):
    import bichos as B
    s = K.novo(.10, forca=.5, ceu='kloofendal_misty_morning_puresky'); s.frame_start, s.frame_end = 0, 3; s['expo'] = .1; c = K.cor('est', (150, 180, 196), .8); q.caixa('chao', (0, 0, -.05), (9, 6, .1), c, bisel=0); q.caixa('fundo', (0, 2.2, 1.5), (9, .1, 3), c, bisel=0)
    K.luz('l1', 'area', (-1.8, -2.4, 2.6), 150, (1, .96, .9), (0, 0, .4), 1.4); K.luz('l2', 'area', (2.4, -.8, 1.8), 60, (.8, .9, 1), (0, 0, .4), 1.2)
    g = B.Galinha([(-.55, -1.2)], giro=20); g.K['bica'] = [(.10, 0), (.12, 1)]; o = B.Onca([(.6, .5), (-2, .2)], [(0, .3), (3, 2.4)]); o.K.update(orelha=[(.05, 0), (.08, 1)], abaixa=[(.05, 0), (.08, .16)], cabeca=[(.05, 8), (.08, 22)])
    for f, (p, a, l) in enumerate((((-1.6, -.6, .9), (-.2, .42, .66), 60), ((-.95, -1.95, .35), (-.55, -1.2, .2), 60), ((-2.4, -1.6, .8), (.3, .45, .45), 42), ((-.4, -2.0, .4), (-.55, -1.15, .16), 60))): p, a = Vector(p), Vector(a); E.cam(f, p, a, l, (a - p).length, 9)
def estudio(n): s = K.novo(.10, forca=.5, ceu='kloofendal_misty_morning_puresky'); s.frame_start, s.frame_end = 0, n - 1; s['expo'] = .1; c = K.cor('est', (150, 180, 196), .8); q.caixa('chao', (0, 0, -.05), (9, 9, .1), c, bisel=0); q.caixa('fundo', (0, 3.2, 1.5), (9, .1, 3), c, bisel=0); K.luz('l1', 'area', (-1.8, -2.4, 2.6), 150, (1, .96, .9), (0, 0, .6), 1.4, reflete=False); K.luz('l2', 'area', (2.4, -.8, 1.8), 60, (.8, .9, 1), (0, 0, .6), 1.2, reflete=False); return s
def prova_veiculo(V, n, vistas, **k):
    import veiculos as W; estudio(n); A = E.ator((0, 0, 0), 0); pijama(); roupas.moletom(A, (0, 0, 0), 0); V == 'Bicicleta' and (roupas.capacete(A), roupas.mochila(A)); v = getattr(W, V)(A, W.Trilho([(0, .8), (0, 0), (0, -.8)], [(0, 0), (n / 24, k.pop('anda', .8))])); v.K.update(k); v.anima(0, n - 1); A.gravar(0, n - 1, lambda t: v.pose(A, t), pre=0, segura=0); [A.olhar(f, Vector((0, -5, 1.0))) for f in (0, n - 1)]; A.ligar()
    for f in range(n): _, p, _ = v.onde(f / 24); p = Vector((*p, 0)); c, a, l = vistas[f * len(vistas) // n]; c, a = Vector(c) + p, Vector(a) + p; E.cam(f, c, a, l, (a - c).length, 8)
VIS = (((1.9, -1.7, 1.2), (0, 0, .62), 42), ((-2.3, .1, 1.0), (0, 0, .62), 42), ((.7, 2.2, 1.5), (0, 0, .62), 42), ((1.0, -.9, 1.1), (.15, .1, .6), 42))
VI2 = (((1.9, -1.9, 1.35), (0, 0, .85), 38), ((-2.4, .1, 1.1), (0, 0, .85), 38), ((-1.3, 1.6, 1.5), (0, .05, 1.05), 55), ((.75, -1.15, 1.35), (.1, -.25, 1.05), 40), ((-.2, -1.5, 1.5), (0, 0, 1.3), 50), ((1.4, .7, 1.5), (0, .05, 1.1), 50))
@E.cena('pc', 24)
def pc(cache): prova_veiculo('Cadeira', 24, VIS)
@E.cena('pb', 24)
def pb(cache): prova_veiculo('Bicicleta', 24, VI2, anda=2.4)
@E.cena('pd', 48)
def pd(cache):
    import bichos as B
    estudio(48); B.Cao([(.9, 0), (0, 0), (-.9, 0)], [(0, 0), (2, 1.8)]).K['vira'] = [(1, 0), (1.5, -40)]
    for f in range(48): p, a = (Vector((-.6, -2.6, .7)), Vector((0, 0, .3))) if f < 30 else (Vector((-1.3, -1.5, .6)), Vector((-.65, 0, .38))); E.cam(f, p, a, 45, (a - p).length, 9)
