"""Procura mão ou braço atravessando perna e tronco em cada cena, sem renderizar (só a atuação).
blender -b --python audita.py -- cena1,cena2…   ->  FOLGA <cena> <parte> <cm, negativo = atravessou> <quadro>"""
import sys, os, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, AQUI + '/../../sete_dias_sem_dormir/blender']; os.environ.setdefault('CENAS', AQUI)
import estudio as E
E.carrega(); import atuar
class Chega(Exception): pass
AT = next(c for c in vars(atuar).values() if isinstance(c, type) and hasattr(c, 'gravar')); NOME = ['']
def seg(p, a, b): u = b - a; k = np.clip((p - a) @ u / (u @ u), 0, 1); return k, np.linalg.norm(p - a - u * k)
def mede(A, f0, f1, pose, *a, **kw):
    R = {}; fps = A.cena.render.fps
    for f in range(f0, f1 + 1, 4):
        A.zera(); pose((f - f0) / fps); P = A.P; pe, pk = P('pelvis'), P('neck_01')
        for l in 'lr':
            C, M, D = P('lowerarm_' + l), P('hand_' + l), P('middle_02_' + l); br = [(C * (1 - k) + M * k, .036 - .010 * k) for k in np.linspace(.25, 1, 7)]; ma = [(M * (1 - k) + D * k, .015) for k in np.linspace(.25, 1, 5)]
            for q, pts in (('braço', br), ('mão', ma)):
                for c in 'lr':
                    q_, j, t = P('thigh_' + c), P('calf_' + c), P('foot_' + c)
                    for p, r in pts:
                        k1, d1 = seg(p, q_, j); _, d2 = seg(p, j, t); d = min(d1 - r - (.072 - .022 * k1), d2 - r - .045); n = f'{q}_{l}>perna_{c}'
                        if d < R.get(n, (9, 0))[0]: R[n] = (d, f)
                for p, r in pts:
                    _, d = seg(p, pe, pk); d -= r + .078; n = f'{q}_{l}>tronco'
                    if d < R.get(n, (9, 0))[0]: R[n] = (d, f)
    for n, (d, f) in sorted(R.items(), key=lambda x: x[1][0]):
        if d < -.012: print('FOLGA', NOME[0], n, round(d * 100, 1), f, flush=True)
    raise Chega
AT.gravar = mede
import bpy
for c in sys.argv[sys.argv.index('--') + 1].split(','):
    if c not in E.CENAS: print('SEM', c); continue
    NOME[0] = c
    try: E.CENAS[c][0]('/tmp/nada_' + c); print('SEMATOR', c, flush=True)
    except Chega: print('VIU', c, flush=True)
    except Exception as e: print('FALHOU', c, repr(e)[:140], flush=True)
