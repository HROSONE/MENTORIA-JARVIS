"""Estúdio do filme: abre o quarto, põe o Henrizinho, cuida de luz, câmera e do render que continua de onde parou.
uso (aqui ou no Colab):  blender -b --python estudio.py -- --cena teste --saida pasta [--placa 1] [--larg 1920 --alt 1080 --am 192] [--de 0 --ate 119 --passo 1] [--threads 4] [--cache pasta]
As cenas ficam em cenas_*.py: cada uma é uma função registrada com @cena('nome', quadros) que monta tudo e devolve a câmera por quadro."""
import bpy, sys, os, math, json, time, random, importlib, glob
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
AQUI = os.path.dirname(os.path.abspath(__file__)); PERS = os.path.abspath(AQUI + '/../../biblioteca3d/personagens/realistas'); sys.path[:0] = [AQUI, PERS]
import atuar, quarto as q
FPS = 24; AJUSTE = []; CENAS = {}; EXPO = []; CORTES, PISCAS = [], []; D = bpy.data; HDRI = q.BIB + '/polyhaven/hdri/suburban_garden_2k.hdr'
def cena(nome, n):
    def r(f):
        pc = os.path.abspath(os.environ['CENAS']) + os.sep if os.environ.get('CENAS') else None; meu = lambda g: os.path.abspath(g.__code__.co_filename).startswith(pc)
        if not (pc and nome in CENAS and meu(CENAS[nome][0]) and not meu(f)): CENAS[nome] = (f, n)      # nomes iguais em dois filmes: vale o do filme que está em CENAS
        return f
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
# força do céu e do sol, cor, direção do sol, luz da janela e exposição de cada hora
HORAS = dict(dia=dict(forca=9, cor=(1, 1, 1), sol=16, sol_cor=(1, .86, .68), sol_dir=(-1, .55, -.62), janela=420, janela_cor=(.86, .93, 1), e=0),
             manha=dict(forca=6, cor=(1, .86, .7), sol=13, sol_cor=(1, .74, .5), sol_dir=(-1, .42, -.40), janela=300, janela_cor=(1, .93, .86), e=.6),
             tarde=dict(forca=4.5, cor=(1, .70, .46), sol=13, sol_cor=(1, .50, .24), sol_dir=(-1, -.22, -.30), janela=240, janela_cor=(1, .80, .62), e=.3),
             frio=dict(forca=5, cor=(.7, .84, 1), sol=0, sol_cor=(1, .86, .68), sol_dir=(-1, .55, -.62), janela=190, janela_cor=(.72, .84, 1), e=.5),
             anoitecer=dict(forca=1.1, cor=(.60, .56, 1), sol=0, sol_cor=(1, .5, .3), sol_dir=(-1, -.3, -.2), janela=135, janela_cor=(.62, .64, 1), e=1.0),
             noite=dict(forca=.10, cor=(.28, .45, 1), sol=0, sol_cor=(1, .86, .68), sol_dir=(-1, .55, -.62), janela=84, janela_cor=(.46, .63, 1), e=1.6),
             breu=dict(forca=.04, cor=(.25, .42, 1), sol=0, sol_cor=(1, .86, .68), sol_dir=(-1, .55, -.62), janela=20, janela_cor=(.38, .56, 1), e=1.9))
def luz(hora, mesa=0, cabeceira=0, led=1.0, giro=40, **muda):
    h = {**HORAS[hora], **muda}; e = h.pop('e'); h['sol_dir'] = tuple(h['sol_dir']); q.ceu(HDRI, h.pop('forca'), math.radians(giro), **h); escuro = hora in ('noite', 'breu', 'anoitecer')
    q.acende('mesa', mesa); q.acende('cabeceira', cabeceira); D.objects['luz_relogio'].data.energy = 1.1 * led if escuro else .2 * led; D.materials['led'].node_tree.nodes['forca'].inputs[1].default_value = 2.4 if escuro else 2.2; return e
def luz_anima(chaves, giro=40):
    """o tempo passando: chaves = [(quadro, hora, {mudanças}), ...]; anima céu, sol, janela, abajures, relógio e exposição"""
    luz(chaves[0][1], giro=giro); nt = bpy.context.scene.world.node_tree; mx = next(n for n in nt.nodes if n.type == 'MIX'); mt = next(n for n in nt.nodes if n.type == 'MATH'); so, ja = D.objects['sol'], D.objects['luz_janela']; so.hide_render = ja.hide_render = False; EXPO[:] = []
    for c in chaves:
        f, hora, m = c[0], c[1], (c[2] if len(c) > 2 else {}); h = {**HORAS[hora], **m}; escuro = hora in ('noite', 'breu', 'anoitecer')
        for a, v in ((mt.inputs[1], -h['forca']), (mt.inputs[2], h['forca']), (mx.inputs[7], (*h['cor'], 1))): a.default_value = v; a.keyframe_insert('default_value', frame=f)
        for o, w, k in ((so.data, h['sol'], h['sol_cor']), (ja.data, h['janela'], h['janela_cor'])): o.energy = w; o.color = k; o.keyframe_insert('energy', frame=f); o.keyframe_insert('color', frame=f)
        so.rotation_euler = Vector(h['sol_dir']).to_track_quat('-Z', 'Y').to_euler(); so.keyframe_insert('rotation_euler', frame=f); L = D.objects['luz_relogio'].data; L.energy = (1.1 if escuro else .2) * m.get('led', 1); L.keyframe_insert('energy', frame=f)
        for n in ('mesa', 'cabeceira'): q.acende(n, m.get(n, 0)); D.lights['luz_' + n].keyframe_insert('energy', frame=f); D.materials['lampada_' + n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
        EXPO.append((f, h['e'] + m.get('expo', 0)))
def preenche(nome, pos, alvo, energia, tam=.9, cor=(1, .96, .92)):
    """rebatedor: luz grande e macia que não aparece na imagem (para o rosto nunca ficar escuro)"""
    L = D.lights.new(nome, 'AREA'); L.shape = 'DISK'; L.size = tam; L.energy = energia; L.color = cor; o = D.objects.new(nome, L); bpy.context.scene.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = o.visible_glossy = o.visible_transmission = False; return o
def persiana(chaves):
    """[(quadro, 0 recolhida .. 1 descida), ...]: a base sobe juntando as lâminas uma a uma"""
    L = sorted([o for o in D.objects if o.name.split('.')[0] == 'persiana'], key=lambda o: -o.location.z); base = D.objects['persiana_base']; x, y = L[0].location.x, L[0].location.y; topo = L[0].location.z; W = L[0].data.materials[0]
    for o in L[:17]: c = D.objects.new('persiana_x', o.data); L[0].users_collection[0].objects.link(c); c.location = o.location; L.append(c)
    n = len(L); F = [q.caixa('persiana_fio2', (x - .006, y + d, 0), (.0012, .0012, 1), W, 'z', 0) for d in (-.45, .45)]; [setattr(o, 'hide_render', True) for o in D.objects if o.name.split('.')[0] == 'persiana_fio']; f0, f1 = chaves[0][0], chaves[-1][0]
    for f in range(int(f0), int(f1) + 1):
        v = float(np.interp(f, [c[0] for c in chaves], [c[1] for c in chaves])); zb = topo - n * .0063 - .008 - v * (1.372 - n * .0063)
        for k, o in enumerate(L): solto = topo - k * .0400; preso = zb + .010 + (n - 1 - k) * .0063; z = max(solto, preso) if v > 0 else topo - k * .0063; a = .20 + .92 * min(1, max(0, (solto - preso) / .05 + (1 if v > .98 else 0))); o.location.z = min(topo - k * .0063, z); o.rotation_euler.y = a; o.keyframe_insert('location', index=2, frame=f); o.keyframe_insert('rotation_euler', index=1, frame=f)
        base.location.z = zb; base.keyframe_insert('location', index=2, frame=f)
        for o in F: h = topo + .02 - zb; o.scale.z = h; o.location.z = zb + h / 2; o.keyframe_insert('scale', frame=f); o.keyframe_insert('location', frame=f)
def janela_abre(chaves):
    """folha de baixo da janela de guilhotina: [(quadro, metros aberta)]"""
    for o in D.objects:
        if o.name.split('.')[0] in ('folha', 'pinazio', 'vidro') and abs(o.location.x - (q.X1 + .040)) < .008:
            z = o.location.z
            for f, v in chaves: o.location.z = z + v; o.keyframe_insert('location', index=2, frame=f)
def cam(f, pos, alvo, lente, foco, abertura=2.8, inclina=0.0):
    velho = D.objects['cam'].rotation_euler.copy() if 'cam' in D.objects else None; c = q.camera(pos, alvo, lente, foco=foco, f=abertura)
    if inclina: c.rotation_euler = (c.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(inclina), 3, 'Z')).to_euler()
    if velho is not None: x = c.rotation_euler.copy(); x.make_compatible(velho); c.rotation_euler = x                    # sem dar a volta quando o rumo passa de 180 para -180
    for p in ('location', 'rotation_euler'): c.keyframe_insert(p, frame=f)
    c.data.keyframe_insert('lens', frame=f); c.data.dof.keyframe_insert('focus_distance', frame=f); c.data.dof.keyframe_insert('aperture_fstop', frame=f); return c
def corta(*fs):
    """corte seco da câmera entre f-1 e f (pode passar vários): sem desfoque atravessando o corte (chaves em degrau)"""
    CORTES[:] = sorted(set(CORTES) | set(fs))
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
    nt = D.materials['lampada_' + nome].node_tree; m = [f for f, _ in chaves if f > 0]; m and PISCAS.append((min(m) - 1, max(m) + 2))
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
    if a.get('corte'): r = s.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = (float(x) for x in a['corte'].split(','))      # só um pedaço da imagem (testes)
    s.render.use_persistent_data = True; s.cycles.max_bounces = 8; s.cycles.diffuse_bounces = 4; s.cycles.glossy_bounces = 3; s.cycles.sample_clamp_indirect = 6; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.cycles.use_light_tree = True
    s.render.image_settings.file_format = a.get('tipo', 'JPEG'); s.render.image_settings.quality = 96; ext = 'jpg' if s.render.image_settings.file_format == 'JPEG' else 'png'; os.makedirs(a['saida'], exist_ok=True); T = []
    json.dump(dict(cortes=CORTES, sem=PISCAS), open(f'{a["saida"]}/planos_{nome}.json', 'w'))      # o estabilizador nunca mistura planos nem a luz que falha
    fila = [f for f in range(de, ate + 1, passo) if not os.path.exists(f'{a["saida"]}/{nome}_{f:04d}.{ext}')]; print(f'FILA {nome}: {len(fila)} quadros', flush=True)
    for f in fila:
        t = time.time(); s.frame_set(f); expoe(s, f); p = f'{a["saida"]}/{nome}_{f:04d}.{ext}'; s.render.filepath = p[:-4] + '_parte.' + ext; bpy.ops.render.render(write_still=True); os.replace(s.render.filepath, p); T.append(time.time() - t); print(f'QUADRO {nome} {f} {T[-1]:.1f} s', flush=True)
    if T: json.dump(dict(cena=nome, quadros=len(T), primeiro=round(T[0], 1), media=round(float(np.mean(T[1:] or T)), 2), larg=larg, amostras=am, placa=placa), open(f'{a["saida"]}/tempo_{nome}.json', 'w')); print('MEDIA', round(float(np.mean(T[1:] or T)), 2), 's por quadro', flush=True)
def carrega():
    """registra as cenas; se um arquivo de cena não abrir (faltou alguma peça), avisa e segue com os outros"""
    PC = os.environ.get('CENAS', AQUI); PC in sys.path or sys.path.insert(0, PC)          # outro vídeo pode ter a própria pasta de cenas
    for f in sorted(glob.glob(PC + '/cenas_*.py')):
        try: importlib.import_module(os.path.basename(f)[:-3])
        except Exception as e: print('AVISO: não abri', os.path.basename(f), repr(e)[:160], flush=True)
def principal(A):
    a = {A[i][2:]: A[i + 1] for i in range(0, len(A), 2)}; carrega(); E = sys.modules.get('estudio') or sys.modules['__main__']; f, n = E.CENAS[a['cena']]; cache = os.path.abspath(a.get('cache', AQUI + '/cache')); os.makedirs(cache, exist_ok=True); atuar.PANOS = AQUI + '/panos'; t = time.time(); f(cache); print('CENA MONTADA', round(time.time() - t, 1), 's', flush=True)
    if a.get('salvar'): bpy.ops.wm.save_as_mainfile(filepath=a['salvar'], compress=True)
    if a.get('saida'): render(a, a['cena'], n, cache)
if __name__ == '__main__': sys.modules['estudio'] = sys.modules['__main__']; principal(sys.argv[sys.argv.index('--') + 1:])
