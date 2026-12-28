"""METADE DA FRENTE do casco do corte (y<0), que some para mostrar as salas. Mesmo perfil de corte.py. blender -b --python capa.py -- capa.glb"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pecas import *
limpa(); casco, det, metal = mat('casco', (34, 37, 40), .62), mat('detalhe', (24, 26, 28), .55), mat('metal', (128, 130, 128), .35, .9); RR = 5.2
def rx(x): return RR * (max(0, 1 - ((x - 20) / 11.) ** 2.2) ** (1 / 2.05)) if x > 20 else (RR * (1 - .86 * ((-21 - x) / 17.) ** 1.6) if x < -21 else RR)
xs = [-38 + k * .7 for k in range(25)] + [-21 + k * 1.025 for k in range(1, 41)] + [20 + 11 * math.sin(k / 22 * math.pi / 2) for k in range(1, 23)]; NA = 48; w = NA + 1
v = [(x, -rx(x) * math.sin(math.pi * k / NA), rx(x) * math.cos(math.pi * k / NA)) for x in xs for k in range(w)]; novo('casca', v, [(i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k) for i in range(len(xs) - 1) for k in range(NA)][::1], casco, True)
def perfil(x0, comp, larg, z0, z1, n=40):   # metade da frente da vela, com quina
    v = []
    for h, s in ((0, 1.05), (.12, 1), (.9, 1), (.97, .98), (1, .9)):
        for k in range(n + 1): c = .5 * (1 - math.cos(math.pi * k / n)); t = 5 * (.2969 * math.sqrt(c) - .126 * c - .3516 * c * c + .2843 * c ** 3 - .1036 * c ** 4); v.append((x0 - ((c - .5) * s) * comp, -t * larg * s, z0 + (z1 - z0) * h))
    m = n + 1; f = [(i * m + k, (i + 1) * m + k, (i + 1) * m + k + 1, i * m + k + 1) for i in range(4) for k in range(n)] + [tuple(4 * m + k for k in range(m))]; return novo('vela', v, f, casco, True)
perfil(14, 6.8, 1.6, RR - .5, RR + 3.3); caixa((16.0, -2.1, RR + 2.35), (1.2, 2.6, .16), casco, .07, 3)
caixa((-33.5, -2.2, 0), (2.8, 4.2, .28), casco, .1, 3); roda((-38.4, 0, 0), [(1.4, -1.4), (1.55, -1.4), (1.65, .2), (1.5, 1.2), (1.4, 1.2)], (1, 0, 0), det, 48)
for k in range(20): caixa((12 - k * 1.55, -RR * .80, RR * .585), (.8, .10, .16), mat('vao', (6, 7, 8), .9), .03, rot=(.62, 0, 0))
for x in (24, 8, -4, -16): caixa((x, -.5, RR * .995), (.5, .5, .12), det, .03)
for o in D.objects: C.view_layer.objects.active = o; o.select_set(True)
bpy.ops.object.convert(target='MESH'); bpy.ops.export_scene.gltf(filepath=sys.argv[sys.argv.index('--') + 1], export_yup=True, export_apply=True); print('CAPA', len(D.objects))
