"""SUBMARINO por fora, genérico (nenhuma marinha), 150 m. Proa em +x, z=0 no eixo do casco, linha d'água em z=+3,1. blender -b --python fora.py -- fora.glb
Materiais: casco (placas de borracha no shader), detalhe, metal, vidro, hélice. Escotilha da cena final: (20, 0) no convés."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pecas import *
import numpy as np
limpa(); casco, det, metal, borr, vao = mat('casco', (34, 37, 40), .62), mat('detalhe', (24, 26, 28), .55), mat('metal', (128, 130, 128), .35, .9), mat('borracha', (18, 19, 20), .7), mat('vao', (6, 7, 8), .9)
L, RR = 150., 6.4; LP, LS = 17., 46.   # comprimento, raio, proa, popa
def raio(x):
    if x > L / 2 - LP: u = (x - (L / 2 - LP)) / LP; return RR * max(0, 1 - abs(u) ** 2.3) ** (1 / 2.1)
    if x < -L / 2 + LS: u = (-L / 2 + LS - x) / LS; return RR * (1 - .86 * u ** 1.75)
    return RR
def topo(x):  # convés mais plano em cima (caixa corrida)
    a = max(0, min(1, (x + 40) / 12)) * max(0, min(1, (60 - x) / 12)); return a * a * (3 - 2 * a)
xs = np.concatenate([np.linspace(-L / 2, -L / 2 + LS, 60), np.linspace(-L / 2 + LS, L / 2 - LP, 74)[1:], L / 2 - LP + LP * np.sin(np.linspace(0, math.pi / 2, 40))[1:]]); NA = 96; v, f = [], []
for x in xs:
    r, t = raio(x), topo(x)
    for k in range(NA):
        a = 2 * math.pi * k / NA; y, z = r * math.sin(a), r * math.cos(a)
        if t > 0: # convés: sobe 1,1 m e achata; ombro arredondado
            w = max(0, 1 - (abs(a if a < math.pi else 2 * math.pi - a) / 1.02) ** 6); alvo = r + 1.05 - .035 * y * y; z = z + t * w * (min(alvo, z + 1.9) - z)
        v.append((float(x), y, z))
n = len(xs); f = [(i * NA + k, (i + 1) * NA + k, (i + 1) * NA + (k + 1) % NA, i * NA + (k + 1) % NA) for i in range(n - 1) for k in range(NA)] + [tuple(range(NA))]; novo('casco', v, f, casco, True)
Z = RR + 1.05  # altura do convés
# vela: perfil de asa, com quina arredondada
def vela(x0, comp, larg, z0, z1, m, aft=.0, n=60):
    P = []
    for k in range(n): a = 2 * math.pi * k / n; c = .5 * (1 + math.cos(a)); e = larg / 2 * 2.97 * (.6 * math.sqrt(max(c, 0)) - .10 * c - .50 * c ** 2) if True else 0; P.append((c * comp, math.copysign(max(0, 5 * .2 * (.2969 * math.sqrt(c) - .126 * c - .3516 * c * c + .2843 * c ** 3 - .1036 * c ** 4)) * larg / .2, math.sin(a))))
    v, H = [], [(0, 1.05), (.12, 1.0), (.9, 1.0), (.97, .985), (1.0, .93)]
    for h, s in H:
        for u, w in P: v.append((x0 - (.5 + (u / comp - .5) * s) * comp + aft * h, w * s, z0 + (z1 - z0) * h))
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(H) - 1) for k in range(n)] + [tuple((len(H) - 1) * n + k for k in range(n))]; return novo('vela', v, f, m, True)
vela(43, 14.5, 3.3, Z - .7, Z + 6.4, casco)
def asa(P0, comp, span, esp, dirv, m, afila=.62, flecha=.9):
    """leme: raiz em P0 (bordo de ataque), corda para -x, envergadura em dirv"""
    d = Vector(dirv); q = Vector((1, 0, 0)).cross(d); n = 28; v = []
    for h, s in ((0, 1), (.94, 1 - (1 - afila) * .94), (1, afila * .93)):
        for k in range(n): a = 2 * math.pi * k / n; c = .5 * (1 - math.cos(a)); t = esp / .2 * (.2969 * math.sqrt(c) - .126 * c - .3516 * c * c + .2843 * c ** 3 - .1036 * c ** 4); p = Vector(P0) + Vector((-(c * comp * s) - flecha * h, 0, 0)) + d * span * h + q * t * comp * s * (.25 if h == 1 else 1) * (1 if a < math.pi else -1) * 1.; v.append(tuple(p))
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(2) for k in range(n)] + [tuple(2 * n + k for k in range(n))]; return novo('leme', v, f, m, True)
for s in (-1, 1): asa((58, s * 5.9, 1.2), 4.4, 4.6, .13, (0, s, 0), casco)
XT = -L / 2 + 15.5
for d in ((0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)): r0 = raio(XT - 3) - .25; asa((XT, d[1] * r0, d[2] * r0), 6.6, 6.6 if d[2] == 0 else (6.4 if d[2] > 0 else 5.0), .14, d, casco, .66, 1.4)
# propulsor com anel
roda((-L / 2 - .2, 0, 0), [(2.55, -2.3), (2.75, -1.0), (2.80, .6), (2.55, 1.9), (2.35, 1.9), (2.45, .5), (2.38, -1.0), (2.52, -2.3)], (1, 0, 0), det, 64, 'anel'); roda((-L / 2 - .2, 0, 0), [(0, -2.6), (.35, -2.2), (.8, -1.0), (.92, .4)], (1, 0, 0), metal, 36)
for k in range(9):
    a = 2 * math.pi * k / 9; ca, sa = math.cos(a), math.sin(a); v = []
    for i in range(7): r = .8 + 1.55 * i / 6; tw = .95 - .10 * i; w = .5 + .25 * math.sin(i / 6 * 3); [v.append((-L / 2 - .5 + e * w * math.cos(tw), ca * r - sa * e * w * math.sin(tw) - 0 * r, sa * r + ca * e * w * math.sin(tw))) for e in (-1, 1)]
    o = novo('pa', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(6)], metal, True); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .06
for d in ((0, .7071, .7071), (0, -.7071, .7071), (0, .7071, -.7071), (0, -.7071, -.7071)): asa((-L / 2 + 2.1, d[1] * .9, d[2] * .9), 1.2, 1.7, .10, d, det, .9, .1)
# convés: tampas dos tubos, escotilhas, cunhos, frisos, aberturas laterais
for i in range(6):
    for s in (-1, 1): roda((20 - i * 5.4, s * 1.55, Z - .10), [(0, .055), (1.08, .055), (1.14, .02), (1.14, -.3)], (0, 0, 1), casco, 40); toro((20 - i * 5.4, s * 1.55, Z - .055), 1.16, .02, (0, 0, 1), det, 40, 6); caixa((20 - i * 5.4, s * 2.84, Z - .22), (.7, .16, .10), det, .02)
def esco(x, aberta=False): roda((x, 0, Z - .02), [(.52, -.4), (.52, .16), (.60, .16), (.60, -.4)], (0, 0, 1), det, 40, 'gola'); None if aberta else roda((x, 0, Z + .14), [(0, .09), (.42, .07), (.57, .03), (.57, 0)], (0, 0, 1), metal, 40)
esco(25.4, True); esco(-22); esco(46)
for x in (45, 18, 0, -18, -25): [(caixa((x, s * 2.5, Z - .02), (.7, .14, .05), det, .02), [cano([(x + a * .16, s * 2.5, Z), (x + a * .16, s * 2.5, Z + .16), (x + a * .34, s * 2.5, Z + .18)], .045, det, 10, .05) for a in (-1, 1)]) for s in (-1, 1)]
for k in range(29): x = 45 - k * 2.5; [caixa((x, s * 3.93, Z - 1.0), (1.35, .10, .26), vao, .05, rot=None) for s in (-1, 1)]
for s in (-1, 1): cano([(44, s * 2.95, Z - .30), (-25, s * 2.95, Z - .30)], .03, det, 6)
# mastros da vela, ponte com janelas, luzes
for x, h, r in ((37.5, 3.4, .16), (36.2, 2.2, .22), (34.9, 4.0, .11), (33.6, 1.5, .26)): cano([(x, 0, Z + 6.2), (x, 0, Z + 6.4 + h)], r, det, 18); roda((x, 0, Z + 6.4 + h), [(0, .20), (r * .9, .14), (r * 1.25, 0), (r * 1.25, -.35), (r, -.4)], (0, 0, 1), det, 20)
for k in range(-3, 4): a = k * .30; caixa((42.55 - .55 * k * k * .16, k * .36, Z + 5.45), (.05, .27, .30), mat('vidro', (120, 160, 180), .1), .02)
for o in list(D.objects): o.select_set(True)
sai = sys.argv[sys.argv.index('--') + 1]
for o in D.objects:
    if o.type == 'MESH': C.view_layer.objects.active = o
bpy.ops.object.convert(target='MESH'); ms = {}
for o in D.objects: ms.setdefault(o.data.materials[0].name, []).append(o)
for k, L_ in ms.items():
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L_]; C.view_layer.objects.active = L_[0]; bpy.ops.object.join(); L_[0].name = k
print('OBJETOS', len(D.objects), 'TRI', sum(len(o.data.polygons) for o in D.objects), 'TOPO', Z); bpy.ops.wm.save_as_mainfile(filepath=sai.replace('.glb', '.blend')); bpy.ops.export_scene.gltf(filepath=sai, export_yup=True, export_apply=True)
