"""Estúdio do filme: abre o quarto, põe o Henrizinho, cuida de luz, câmera e do render que continua de onde parou.
uso (aqui ou no Colab):  blender -b --python estudio.py -- --cena teste --saida pasta [--placa 1] [--larg 1920 --alt 1080 --am 192] [--de 0 --ate 119 --passo 1] [--threads 4] [--cache pasta]
As cenas ficam em cenas_*.py: cada uma é uma função registrada com @cena('nome', quadros) que monta tudo e devolve a câmera por quadro."""
import bpy, sys, os, math, json, time, random, importlib, glob
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
AQUI = os.path.dirname(os.path.abspath(__file__)); PERS = os.path.abspath(AQUI + '/../../biblioteca3d/personagens/realistas'); sys.path[:0] = [AQUI, PERS]
import atuar, quarto as q
FPS = 24; CENAS = {}; EXPO = []; D = bpy.data; HDRI = q.BIB + '/polyhaven/hdri/suburban_garden_2k.hdr'
def cena(nome, n):
    def r(f): CENAS[nome] = (f, n); return f
    return r
def abre_quarto():
    bpy.ops.wm.open_mainfile(filepath=os.environ.get('QUARTO', AQUI + '/quarto.blend')); s = bpy.context.scene; s.render.fps = FPS; return s
def ator(pos, giro): return atuar.Ator(PERS + '/cinema/davi_ator.blend', pos, giro)
def move(nome, loc=None, giro=None):
    o = D.objects[nome]
    if loc is not None: o.location = loc
    if giro is not None: o.rotation_euler = (o.rotation_euler.x, o.rotation_euler.y, math.radians(giro))
    return o
def caderno_dia(n): D.materials['caderno'].node_tree.nodes[[k.name for k in D.materials['caderno'].node_tree.nodes if k.type == 'TEX_IMAGE'][0]].image = D.images.get(f'caderno{n}.jpg') or D.images.load(AQUI + f'/tex/caderno{n}.jpg')
# ---- luz: cada hora do dia é um conjunto pronto (o dono não quer cena escura: a noite também tem que dar para ver)
def luz(hora, mesa=0, cabeceira=0, led=1.0, giro=40):
    if hora == 'dia': q.ceu(HDRI, 9, math.radians(giro), sol=16, janela=420); e = 0
    elif hora == 'manha': q.ceu(HDRI, 6, math.radians(giro), cor=(1, .86, .7), sol=13, sol_cor=(1, .74, .5), sol_dir=(-1, .42, -.40), janela=300, janela_cor=(1, .93, .86)); e = .1
    elif hora == 'frio': q.ceu(HDRI, 5, math.radians(giro), cor=(.7, .84, 1), janela=190, janela_cor=(.72, .84, 1)); e = .5
    elif hora == 'noite': q.ceu(HDRI, .10, math.radians(giro), cor=(.28, .45, 1), janela=84, janela_cor=(.46, .63, 1)); e = 1.6
    elif hora == 'breu': q.ceu(HDRI, .04, math.radians(giro), cor=(.25, .42, 1), janela=20, janela_cor=(.38, .56, 1)); e = 1.9
    q.acende('mesa', mesa); q.acende('cabeceira', cabeceira); D.objects['luz_relogio'].data.energy = 1.1 * led if hora in ('noite', 'breu') else .2 * led; D.materials['led'].node_tree.nodes['forca'].inputs[1].default_value = 2.4 if hora in ('noite', 'breu') else 2.2; return e
def cam(f, pos, alvo, lente, foco, abertura=2.8, inclina=0.0):
    c = q.camera(pos, alvo, lente, foco=foco, f=abertura)
    if inclina: c.rotation_euler = (c.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(inclina), 3, 'Z')).to_euler()
    for p in ('location', 'rotation_euler'): c.keyframe_insert(p, frame=f)
    c.data.keyframe_insert('lens', frame=f); c.data.dof.keyframe_insert('focus_distance', frame=f); c.data.dof.keyframe_insert('aperture_fstop', frame=f); return c
def corta(*fs):
    """corte seco da câmera entre f-1 e f (pode passar vários): sem desfoque atravessando o corte (chaves em degrau)"""
    for a in (D.objects['cam'].animation_data.action, D.cameras['cam'].animation_data.action):
        for fc in a.fcurves:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if any(abs(k.co[0] - (f - 1)) < .1 for f in fs) else 'LINEAR'
# ---- coisas que mexem no quarto (chaves = [(quadro, valor), ...])
def _degrau(dono): [setattr(k, 'interpolation', 'CONSTANT') for fc in dono.animation_data.action.fcurves for k in fc.keyframe_points]
def exposicao(chaves): EXPO[:] = chaves
def expoe(s, f): s.view_settings.exposure = float(np.interp(f, [c[0] for c in EXPO], [c[1] for c in EXPO])) if EXPO else s.get('expo', 0.0)
def porta(chaves):
    """graus de abertura; abre para o corredor, puxada pelo lado de lá"""
    o = D.objects['porta_piv']
    for f, g in chaves: o.rotation_euler.z = -math.radians(g); o.keyframe_insert('rotation_euler', frame=f)
def falha(nome, chaves):
    """abajur que pisca e morre: watts em degrau"""
    nt = D.materials['lampada_' + nome].node_tree
    for f, w in chaves: q.acende(nome, w); D.lights['luz_' + nome].keyframe_insert('energy', frame=f); nt.nodes['Principled BSDF'].inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    _degrau(D.lights['luz_' + nome]); _degrau(nt)
def vermelho(chaves):
    L = D.objects['luz_relogio'].data
    for f, w in chaves: L.energy = w; L.keyframe_insert('energy', frame=f)
    _degrau(L)
def presenca(lugar, giro=0, some=(), olhos=(), corpo=True, tomba=()):
    """a coisa do canto: lugar = [(quadro, (x, y, z))]; some = [(quadro, 1 aparece / 0 some)]; olhos = [(quadro, 0 fechado .. 1 aberto)]; tomba = [(quadro, graus)] inclina a cabeça; corpo=False deixa só os dois pontos"""
    p = D.objects['presenca']; p.rotation_euler.z = math.radians(giro); ol = [D.objects['pr_olho1'], D.objects['pr_olho2']]; P0 = [o.location.copy() for o in ol]; m = (P0[0] + P0[1]) / 2
    for f, l in lugar: p.location = l; p.keyframe_insert('location', frame=f)
    for o in p.children:
        if o not in ol and not corpo: o.hide_render = o.hide_viewport = True; continue
        o.hide_viewport = False
        for f, v in some or ((0, 1),): o.hide_render = not v; o.keyframe_insert('hide_render', frame=f)
    for o, p0 in zip(ol, P0):
        for f, v in olhos: o.scale = (1, 1, max(v, .001)) if v > .01 else (.001,) * 3; o.keyframe_insert('scale', frame=f)
        for f, g in tomba: o.location = m + Matrix.Rotation(math.radians(g), 3, 'Y') @ (p0 - m); o.rotation_euler.y = math.radians(g); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
def na_mao(A, o, l, p0, eixo, f):
    """prende um objeto (eixo Z dele) à mão, quadro a quadro: p0 = ponta, eixo = direção."""
    z = Vector(eixo).normalized(); o.rotation_mode = 'QUATERNION'; o.location = p0; o.rotation_quaternion = z.to_track_quat('Z', 'Y'); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
def render(a, nome, n, cache):
    s = bpy.context.scene; larg, alt, am = int(a.get('larg', 1920)), int(a.get('alt', 1080)), int(a.get('am', 192)); de, ate, passo = int(a.get('de', 0)), int(a.get('ate', n - 1)), int(a.get('passo', 1)); placa = a.get('placa') == '1'
    atuar.render(s, larg, alt, am, placa=placa, threads=int(a.get('threads', 0)), desfoque=a.get('desfoque', '1') == '1', ruido=float(a.get('ruido', .02)))
    s.render.use_persistent_data = True; s.cycles.max_bounces = 8; s.cycles.diffuse_bounces = 4; s.cycles.glossy_bounces = 3; s.cycles.sample_clamp_indirect = 6; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.cycles.use_light_tree = True
    s.render.image_settings.file_format = a.get('tipo', 'JPEG'); s.render.image_settings.quality = 96; ext = 'jpg' if s.render.image_settings.file_format == 'JPEG' else 'png'; os.makedirs(a['saida'], exist_ok=True); T = []
    fila = [f for f in range(de, ate + 1, passo) if not os.path.exists(f'{a["saida"]}/{nome}_{f:04d}.{ext}')]; print(f'FILA {nome}: {len(fila)} quadros', flush=True)
    for f in fila:
        t = time.time(); s.frame_set(f); expoe(s, f); p = f'{a["saida"]}/{nome}_{f:04d}.{ext}'; s.render.filepath = p[:-4] + '_parte.' + ext; bpy.ops.render.render(write_still=True); os.replace(s.render.filepath, p); T.append(time.time() - t); print(f'QUADRO {nome} {f} {T[-1]:.1f} s', flush=True)
    if T: json.dump(dict(cena=nome, quadros=len(T), primeiro=round(T[0], 1), media=round(float(np.mean(T[1:] or T)), 2), larg=larg, amostras=am, placa=placa), open(f'{a["saida"]}/tempo_{nome}.json', 'w')); print('MEDIA', round(float(np.mean(T[1:] or T)), 2), 's por quadro', flush=True)
def principal(A):
    a = {A[i][2:]: A[i + 1] for i in range(0, len(A), 2)}; [importlib.import_module(os.path.basename(f)[:-3]) for f in glob.glob(AQUI + '/cenas_*.py')]; E = sys.modules.get('estudio') or sys.modules['__main__']; f, n = E.CENAS[a['cena']]; cache = os.path.abspath(a.get('cache', AQUI + '/cache')); os.makedirs(cache, exist_ok=True); t = time.time(); f(cache); print('CENA MONTADA', round(time.time() - t, 1), 's', flush=True)
    if a.get('salvar'): bpy.ops.wm.save_as_mainfile(filepath=a['salvar'], compress=True)
    if a.get('saida'): render(a, a['cena'], n, cache)
if __name__ == '__main__': sys.modules['estudio'] = sys.modules['__main__']; principal(sys.argv[sys.argv.index('--') + 1:])
