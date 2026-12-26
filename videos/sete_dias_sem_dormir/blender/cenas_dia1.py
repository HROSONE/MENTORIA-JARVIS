"""PRIMEIRO DIA (a5 a b8). Movimento de captura real (biblioteca3d/mocap/giro) misturado com poses; ele nunca fica parado nem com o braço colado.
CASA = o lugar onde ele fala com a câmera: de costas para a escrivaninha, relógio atrás, à esquerda da imagem, janela à direita."""
import math, os, numpy as np
import estudio as E, quarto as q, objetos as ob
from atuar import curva, un, rot, suave
from captura import Captura, mistura
from poses import *
from mathutils import Vector
CASA = Lugar((1.93, 1.86), 270); CAMARA = np.array([.26, 1.44, 1.16])
def chaves(A, n, pts, fps=24): [A.cara(int(round(t * fps)), **{n: x}) for t, x in pts]
def pano(A, cache, nome, extras=()): os.environ.get('SEM_PANO') or A.vestir(cache + f'/{nome}.pc2', extras=list(extras)); A.ligar()
def filma(A, L, pose, n, traj, de=0):
    """traj(k, rosto) -> (posição, alvo, lente, abertura, inclina); foco sempre no olho"""
    R = [Vector(olhos(A, L, pose, f / 24)) for f in range(n)]
    for f in range(n): p, a, l, ab, inc = traj(f / max(1, n - 1), R[f], R); E.cam(de + f, Vector(p), Vector(a), l, (R[f] - Vector(p)).length, ab, inc)
    return R
# ---------------------------------------------------------------- a5: o relógio volta de 168:00 a 00:00, a noite vira manhã e ele, zerado, acena: "Calma, não sou eu de verdade. É o Henrizinho, da simulação."
@E.cena('a5', 156)
def a5(cache):
    N = 156; s = E.abre_quarto(); s.frame_start, s.frame_end = 0, N - 1; VOLTA = 58
    for f in range(0, VOLTA + 1): h = 168 * (1 - suave(f / VOLTA)); q.relogio(f'{int(h)}:{int((h % 1) * 60):02d}' if f < VOLTA else '00:00', f)
    horas = ['breu', 'frio', 'dia', 'tarde', 'anoitecer', 'noite']; ch = [(0, 'breu')]; f = 0                    # sete dias de trás para a frente: cada vez mais devagar
    dias = [suave(k / 7) for k in range(8)]; ch = [(0, 'breu')]
    for d in range(6):
        a = VOLTA * (d + .5) / 7; b = VOLTA * (d + 1) / 7; ch += [(round(a), 'dia', dict(expo=.0)), (round(b), 'noite')]
    E.luz_anima(ch + [(VOLTA, 'manha'), (N - 1, 'manha')]); E.preenche('reb', (.35, .70, 1.75), (1.93, 1.86, 1.2), 9, 1.1)
    A = E.ator((*CASA.pos, 0), CASA.giro); c = Captura('113_27', 0, 3.0); c.prepara(A, CASA, 110); T0 = (VOLTA + 4) / 24
    def pose(A, t):
        k = float(curva(t, [(0, 0), (.4, 0), (VOLTA / 24, 1)]))                                                  # do corpo destruído ao corpo descansado
        def cansado(): corpo(A, CASA, t, .700, frente=24 - 20 * k, lado=3 * (1 - k), baixa=12 * (1 - k), vira=0, inclina=6 * (1 - k), resp=1.2, ritmo=2.7); pes_em_pe(A, CASA, dif=.03); [A.solto(l, abre=13 + 2 * k, frente=16 - 10 * k, dobra=14 + 6 * k, afasta=5, ombro=4 - 4 * k) for l in 'lr']
        cansado()
        if t > T0 - .35:
            Ma = A.M.copy(); c.aplica(A, max(0, min(c.dura - .05, t - T0 + .25)), tronco=.35, cabeca=.25); A.cabeca(baixa=-2, inclina=curva(t, [(T0, 0), (T0 + .5, -5), (T0 + 1.7, 3)])); A.M = mistura(A, Ma, A.M, suave((t - T0 + .35) / .45))
            fim = T0 - .25 + 1.95                                                                              # depois do aceno a mão desce e descansa (sem congelar no fim da captura)
            if t > fim: Mb = A.M.copy(); A.zera(); corpo(A, CASA, t, .722, frente=3, baixa=-1, vira=2, inclina=curva(t, [(fim, 0), (fim + .8, 5), (6.5, 3)])); pes_em_pe(A, CASA, dif=.03); [A.solto(l, abre=15, frente=6, dobra=20, afasta=5) for l in 'lr']; A.M = mistura(A, Mb, A.M, suave((t - fim) / .7))
    A.gravar(0, N - 1, lambda t: pose(A, t)); F = VOLTA / 24
    chaves(A, 'dia7', [(0, 1), (F * .5, .5), (F, 0)]); A.estado(0, 1, .8); A.estado(VOLTA, 0, .1)
    chaves(A, 'pisca', [(0, .22), (F - .15, .1), (F, 1), (F + .16, 0), (F + 1.5, 0), (F + 1.58, 1), (F + 1.72, 0), (5.3, 0), (5.38, 1), (5.52, 0), (6.5, 0)])
    chaves(A, 'mouth-corner-puller', [(0, 0), (F, 0), (F + .5, .42), (4.4, .40), (5.2, .25), (6.5, .30)]); chaves(A, 'boca', [(0, .12), (F, .02), (F + .5, .05), (6.5, .02)])
    for n in ('eyebrows-left-up', 'eyebrows-right-up'): chaves(A, n, [(0, 0), (F, .0), (F + .3, .45), (F + 1.2, .2), (6.5, .25)])
    for n in ('eyebrows-left-inner-up', 'eyebrows-right-inner-up'): chaves(A, n, [(0, .6), (F, .0)])
    A.olhar(0, (.6, 1.6, .7)); A.olhar(VOLTA, tuple(CAMARA)); A.olhar(N - 1, tuple(CAMARA)); pano(A, cache, 'a5')
    filma(A, CASA, pose, N, lambda k, r, R: (CAMARA + np.array([.10, 0, 0]) * suave((k * N - VOLTA) / (N - VOLTA)), (2.6, 2.13, 1.27), 27, 4.0, 0))
# ---------------------------------------------------------------- a6: sentado na beirada da cama, sério: "Hoje eu vou te mostrar uma coisa que ninguém deve fazer na vida real. Ficar sete dias sem dormir."
CAMA = Lugar((1.255, 3.02), 100); TOPO = .570
@E.cena('a6', 146)
def a6(cache):
    N = 146; s = E.abre_quarto(); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = E.luz('manha'); q.relogio('00:00'); A = E.ator((*CAMA.pos, 0), CAMA.giro); L = CAMA; E.preenche('reb', (2.0, 1.2, 1.7), (1.4, 3.0, .95), 7, 1.0)
    def pose(A, t):
        co = float(curva(t, [(0, 0), (.15, 0), (.70, 1), (1.75, 1), (2.35, 0)])); se = float(curva(t, [(3.85, 0), (4.50, 1), (5.75, 1), (6.1, .92)]))          # conversa com a mão direita; depois mostra o sete (cinco + dois)
        r = corpo(A, L, t, .605, frente=curva(t, [(0, 8), (.7, 13), (2.4, 9), (4.4, 7), (6.1, 9)]), torce=curva(t, [(0, 0), (.7, 5), (2.4, 0), (4.6, -2)]), baixa=curva(t, [(0, -4), (2.3, -4), (2.6, 3), (3.0, -5), (4.4, -4), (6.1, -3)]), vira=curva(t, [(0, 3), (2.45, 3), (2.75, 11), (3.05, -6), (3.35, 8), (3.7, 2), (6.1, 3)]), inclina=curva(t, [(0, 0), (4.4, 4), (6.1, 2)]))
        pes_sentado(A, L, frente=.37); nas_coxas(A, L, TOPO + .035, r, t, frente=.225)
        g = math.sin(max(0, t - .7) * 2 * math.pi / .85); mao_alta(A, L, 'r', (.300, -.195 - .012 * g, .925 + .014 * g), L.F * .9 + Z * .28 - L.E * .22, L.E * .55 + Z * .75, CONVERSA, co, cot=.6)
        mao_alta(A, L, 'r', (.215, -.205, 1.010 + .007 * math.sin(t * 6)), Z + L.F * .06 - L.E * .10, L.F + L.E * .10, ABERTA, se); mao_alta(A, L, 'l', (.215, .205, 1.000 + .007 * math.sin(t * 6 + .6)), Z + L.F * .06 + L.E * .08, L.F - L.E * .10, DOIS, se)
    A.gravar(0, N - 1, lambda t: pose(A, t)); C0 = lambda k: Vector((*(L.o + L.F * (1.42 - .10 * k) + L.E * (.12 - .34 * k))[:2], 1.17))
    chaves(A, 'pisca', [(0, 0), (1.05, 0), (1.13, 1), (1.27, 0), (2.42, 0), (2.5, 1), (2.64, 0), (4.0, 0), (4.08, 1), (4.22, 0), (6.1, 0)]); chaves(A, 'mouth-corner-puller', [(0, .22), (2.2, .16), (2.7, 0), (4.3, 0), (5.2, .10), (6.1, .05)]); chaves(A, 'boca', [(0, .03), (.8, .10), (1.6, .03), (2.6, .08), (3.6, .02), (4.6, .10), (6.1, .02)])
    for n in ('eyebrows-left-up', 'eyebrows-right-up'): chaves(A, n, [(0, .1), (.7, .45), (2.2, .15), (4.3, .1), (4.7, .5), (6.1, .35)])
    for f in range(0, N, 6): A.olhar(f, C0(f / N))
    A.estado(0, 0, .1); pano(A, cache, 'a6', [(o, .004) for o in E.D.objects if o.name.startswith('cama_')])
    filma(A, L, pose, N, lambda k, r, R: (C0(k), Vector(R[0]) * .5 + r * .5 + Vector((0, 0, -.085)), 46, 2.8, 0))
# ---------------------------------------------------------------- a7: perto, dedo e cabeça dizendo não: "E não tenta isso em casa, combinado? É perigoso."
@E.cena('a7', 80)
def a7(cache):
    N = 80; s = E.abre_quarto(); s.frame_start, s.frame_end = 0, N - 1; s['expo'] = E.luz('manha'); q.relogio('00:00'); A = E.ator((*CAMA.pos, 0), CAMA.giro); L = CAMA; E.preenche('reb', (2.0, 1.2, 1.7), (1.4, 3.0, .95), 6, 1.0)
    def pose(A, t):
        w = float(curva(t, [(0, .55), (.25, 1), (1.45, 1), (2.05, 0)])); bal = math.sin(min(t, 1.45) * 2 * math.pi / .46) * w                     # o dedo balança com o punho e um pouco do antebraço
        r = corpo(A, L, t, .605, frente=curva(t, [(0, 12), (1.4, 15), (2.3, 11), (3.3, 12)]), baixa=curva(t, [(0, -3), (1.5, 1), (2.1, 5), (2.5, -3), (3.3, 0)]), vira=2 + 4.5 * math.sin(t * 2 * math.pi / .92) * float(curva(t, [(0, 1), (1.2, 1), (1.6, 0)])), inclina=curva(t, [(0, 3), (1.6, 7), (3.3, 2)]))
        pes_sentado(A, L, frente=.37); nas_coxas(A, L, TOPO + .035, r, t, frente=.225)
        mao_alta(A, L, 'r', (.255, -.118 - .010 * bal, 1.010), rot(L.F, 17 * bal) @ (Z + L.F * .10), L.F + L.E * .18, APONTA, w)
    A.gravar(0, N - 1, lambda t: pose(A, t)); alvo0 = Vector(olhos(A, L, pose, 0)); C0 = Vector(em_volta(alvo0, L, -9, 0, .98))
    chaves(A, 'pisca', [(0, 0), (.55, 0), (.63, 1), (.77, 0), (2.0, 0), (2.08, 1), (2.22, 0), (3.3, 0)]); chaves(A, 'boca', [(0, .05), (.4, .10), (1.3, .03), (1.6, .09), (2.2, .02), (2.6, .08), (3.3, .02)]); chaves(A, 'mouth-corner-puller', [(0, 0), (1.45, .05), (1.8, .30), (2.2, .12), (2.6, 0), (3.3, 0)])
    for n in ('eyebrows-left-up', 'eyebrows-right-up'): chaves(A, n, [(0, .15), (1.4, .2), (1.7, .55), (2.2, .1), (3.3, .1)])
    for n in ('eyebrows-left-inner-up', 'eyebrows-right-inner-up'): chaves(A, n, [(0, .1), (2.2, .2), (2.6, .55), (3.3, .5)])
    A.olhar(0, C0); A.estado(0, 0, .1); pano(A, cache, 'a7', [(o, .004) for o in E.D.objects if o.name.startswith('cama_')])
    filma(A, L, pose, N, lambda k, r, R: (C0 + (alvo0 - C0) * .07 * k, Vector(R[0]) * .4 + r * .6 + Vector((0, 0, -.045)), 62, 2.8, 0))
