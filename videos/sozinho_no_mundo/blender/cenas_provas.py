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
