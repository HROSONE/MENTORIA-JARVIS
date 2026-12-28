"""RAIO: abre um arquivo do Blender, calcula a luz no processador e entrega os quadros e o vídeo.
Roda dentro do Blender (não precisa de Python instalado): blender -b cena.blend --python raio.py -- [opções]
O comando `raio cena.blend [opções]` faz essa chamada. Opções: raio --ajuda"""
import bpy, sys, os, math, struct, subprocess, shutil, time, tempfile, json, numpy as np
from mathutils import Matrix, Vector
AQ = os.path.dirname(os.path.abspath(__file__)); WIN = os.name == 'nt'; D = bpy.data; T0 = time.time()
AJUDA = """RAIO: motor de luz por raios, no processador (sem placa de vídeo)

  raio cena.blend                     qualidade normal, todos os quadros da cena
  raio cena.blend --rascunho          metade do tamanho, bem rápido, para conferir
  raio cena.blend --final             qualidade máxima, para entregar

Opções
  --quadros 1-120     só esses quadros (ou um só: --quadros 40)
  --tamanho 1280x720  outro tamanho de imagem
  --saida pasta       onde gravar (padrão: pasta raio_<nome da cena>, ao lado do arquivo)
  --nucleos 4         quantos núcleos usar (padrão: todos)
  --sem-video         só as imagens, sem montar o MP4
  --sem-assar         não transforma cor calculada (ruído, degradê) em textura; abre mais rápido
Parou no meio? Rode o mesmo comando: ele continua de onde parou."""
AVISOS = []
def avisa(x):
    if x not in AVISOS: AVISOS.append(x)
def diz(*a): print('RAIO |', *a, flush=True)
class Erro(Exception): pass

# ---------------------------------------------------------------- texturas e materiais
TEX, IDX = [], {}; TMAX = 2048
def pontos(im):
    """imagem do Blender -> (altura, largura, 4) de 0 a 1, linha de cima primeiro, no máximo TMAX de lado"""
    w, h = im.size
    if not w or not h: return None
    b = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(b); b = b.reshape(h, w, 4)[::-1]; k = max(1, math.ceil(max(w, h) / TMAX))
    if k > 1: H, W = h // k, w // k; b = b[:H * k, :W * k].reshape(H, k, W, k, 4).mean((1, 3))
    return b
def textura(ch, faz, srgb):
    if ch in IDX: return IDX[ch]
    a = faz()
    if a is None: IDX[ch] = -1; return -1
    TEX.append((a.shape[1], a.shape[0], int(srgb), (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8).tobytes())); IDX[ch] = len(TEX) - 1; return IDX[ch]
def eh_srgb(im): return im.colorspace_settings.name.lower().startswith('srgb') and not im.is_float
def p_srgb(x): return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-9), 1 / 2.4) - .055)
def p_lin(x): return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
def corlin(im):
    a = pontos(im)
    if a is None: return None
    a = a.copy()
    if eh_srgb(im): a[..., :3] = p_lin(a[..., :3])
    return a
class V:                                                                                     # valor de uma entrada: constante c vezes a imagem (canal), com o encaixe da textura
    def __init__(s, c, im=None, no=None, canal=None, forca=1, calc=False): s.c = list(c); s.im = im; s.no = no; s.canal = canal; s.forca = forca; s.calc = calc
def tres(x):
    try: x = list(x)[:3]; return x if len(x) == 3 else [x[0]] * 3
    except TypeError: return [float(x)] * 3
def ent(no, *nomes):
    for n in nomes:
        for s in no.inputs:
            if s.name == n and s.enabled: return s
        for s in no.inputs:
            if s.name == n or s.identifier == n: return s
def media(im):
    if ('m', im.name) not in IDX: a = corlin(im); IDX[('m', im.name)] = [.5] * 3 if a is None else [float(x) for x in a[..., :3].mean((0, 1))]
    return IDX[('m', im.name)]
def le(s, pilha=(), fundo=0):
    """segue os fios de uma entrada até achar um valor ou uma imagem"""
    if s is None: return V([0, 0, 0])
    if not s.is_linked or fundo > 24:
        return V(tres(s.default_value)) if hasattr(s, 'default_value') else V([0, 0, 0])
    l = s.links[0]; n = l.from_node; t = n.type; o = l.from_socket; v = lambda x: le(x, pilha, fundo + 1)
    if n.mute and n.inputs: return v(n.inputs[0])
    if t == 'REROUTE': return v(n.inputs[0])
    if t == 'TEX_IMAGE':
        if not n.image or not n.image.size[0]: return V([.8, .8, .8], calc=False)
        return V([1, 1, 1], n.image, n, 'a' if o.name == 'Alpha' else None)
    if t == 'RGB': return V(tres(o.default_value))
    if t == 'VALUE': return V([o.default_value] * 3)
    if t == 'GROUP' and n.node_tree:
        g = next((x for x in n.node_tree.nodes if x.type == 'GROUP_OUTPUT' and x.is_active_output), None); e = g and next((x for x in g.inputs if x.identifier == o.identifier), None); return le(e, pilha + (n,), fundo + 1) if e else V([.5] * 3)
    if t == 'GROUP_INPUT' and pilha: return le(next((x for x in pilha[-1].inputs if x.identifier == o.identifier), None), pilha[:-1], fundo + 1)
    if t in ('MIX', 'MIX_RGB'):
        f, a, b = (ent(n, 'Factor', 'Fac'), *(([x for x in n.inputs if x.name == k and x.enabled] or [None])[0] for k in 'AB')) if t == 'MIX' else (n.inputs[0], n.inputs[1], n.inputs[2]); f, a, b = v(f), v(a), v(b); k = sum(f.c) / 3 if not f.im else .5
        if n.blend_type == 'MULTIPLY' and not f.im and not (a.im and b.im) and not a.calc and not b.calc:
            q, z = (a, b) if a.im or not b.im else (b, a); kk = k if q is a else 1
            return V([x * ((1 - kk) + kk * y) for x, y in zip(q.c, z.c)], q.im, q.no, q.canal, calc=k < 1 and q is b)
        if k <= .001 and not f.im: return a
        if k >= .999 and not f.im and n.blend_type == 'MIX': return b
        m = lambda q: [x * y for x, y in zip(q.c, media(q.im))] if q.im else q.c; return V([x * (1 - k) + y * k for x, y in zip(m(a), m(b))], calc=not (a.im is None and b.im is None and not f.calc and not a.calc and not b.calc and not f.im and n.blend_type == 'MIX'))
    if t in ('SEPARATE_COLOR', 'SEPRGB'): a = v(n.inputs[0]); i = [x.name for x in n.outputs].index(o.name); return V([a.c[i]] * 3, a.im, a.no, 'rgb'[i] if a.im else None, calc=a.calc)
    if t == 'NORMAL_MAP': a = v(n.inputs['Color']); a.forca = n.inputs['Strength'].default_value; return a
    if t == 'RGBTOBW': a = v(n.inputs[0]); a.canal = 'l' if a.im else None; a.c = [.2126 * a.c[0] + .7152 * a.c[1] + .0722 * a.c[2]] * 3; return a
    if t in ('HUE_SAT', 'BRIGHTCONTRAST', 'GAMMA', 'CURVE_RGB', 'INVERT', 'VALTORGB', 'MAP_RANGE', 'MATH', 'CLAMP'):
        a = v(ent(n, 'Color', 'Fac', 'Value')); c = [x * y for x, y in zip(a.c, media(a.im))] if a.im else a.c
        if t == 'VALTORGB': c = list(n.color_ramp.evaluate(min(1, max(0, sum(c) / 3))))[:3] if not a.calc else [sum(n.color_ramp.evaluate(i / 8)[j] for i in range(9)) / 9 for j in range(3)]
        return V(c, calc=True)
    if t in ('VERTEX_COLOR', 'ATTRIBUTE', 'BLACKBODY') or t.startswith('TEX_') or t in ('NEW_GEOMETRY', 'OBJECT_INFO', 'LAYER_WEIGHT', 'FRESNEL', 'AMBIENT_OCCLUSION', 'TEX_COORD', 'BUMP', 'WAVELENGTH'):
        c = [.5] * 3
        if t == 'TEX_CHECKER' and not n.inputs['Color1'].is_linked: c = [(x + y) / 2 for x, y in zip(tres(n.inputs['Color1'].default_value), tres(n.inputs['Color2'].default_value))]
        return V(c, calc=True)
    return V([.5] * 3, calc=True)
def encaixe(no):
    """de onde vem o UV da imagem: (nome da camada, escala, deslocamento, giro)"""
    r = (None, (1, 1), (0, 0), 0)
    if no is None: return r
    s = no.inputs[0]; esc, des, gir, cam = [1, 1], [0, 0], 0, None; f = 0
    while s and s.is_linked and f < 9:
        f += 1; n = s.links[0].from_node
        if n.type == 'MAPPING':
            q = n.inputs; esc = list(q['Scale'].default_value)[:2]; gir = q['Rotation'].default_value[2]; des = list(q['Location'].default_value)[:2]; s = q['Vector']; continue
        if n.type == 'UVMAP': cam = n.uv_map or None
        elif n.type == 'TEX_COORD' and s.links[0].from_socket.name not in ('UV',): cam = '*' + s.links[0].from_socket.name
        elif n.type == 'REROUTE': s = n.inputs[0]; continue
        break
    if getattr(no, 'projection', 'FLAT') == 'BOX': cam = '*Box'
    return (cam, tuple(esc), tuple(des), gir)
PAD = dict(cor=[.8] * 3, asp=.5, metal=0, espec=.5, vern=0, vasp=.1, emi=[0] * 3, vel=0, tc=-1, ta=-1, tn=-1, tipo=0, fn=1)
MAT, MIDX = [], {}
def linha(k): MAT.append([*k['cor'], k['asp'], k['metal'], k['espec'], k['vern'], k['vasp'], *k['emi'], k['vel'], k['tc'], k['ta'], k['tn'], k['tipo'], 1, 1, 0, 0, -1, k['fn']]); return len(MAT) - 1
def achasai(arv):
    o = [n for n in arv.nodes if n.type == 'OUTPUT_MATERIAL' and n.target in ('ALL', 'CYCLES', 'EEVEE')]; return next((n for n in o if n.is_active_output), o[0] if o else None)
def shader(s, pilha=(), f=0):
    """acha o material principal; devolve (nó, pilha, transparência recortada, emissão extra)"""
    if s is None or not s.is_linked or f > 20: return None, pilha, None
    l = s.links[0]; n = l.from_node; t = n.type
    if t == 'REROUTE': return shader(n.inputs[0], pilha, f + 1)
    if t == 'GROUP' and n.node_tree:
        g = next((x for x in n.node_tree.nodes if x.type == 'GROUP_OUTPUT' and x.is_active_output), None); e = g and next((x for x in g.inputs if x.identifier == l.from_socket.identifier), None); return shader(e, pilha + (n,), f + 1)
    if t == 'GROUP_INPUT' and pilha: return shader(next((x for x in pilha[-1].inputs if x.identifier == l.from_socket.identifier), None), pilha[:-1], f + 1)
    if t == 'MIX_SHADER':
        k = le(n.inputs[0], pilha); a, b = shader(n.inputs[1], pilha, f + 1), shader(n.inputs[2], pilha, f + 1)
        for x, y, inv in ((a, b, False), (b, a, True)):
            if x[0] and x[0].type == 'BSDF_TRANSPARENT' and y[0]: return y[0], y[1], (k, inv)
        q = sum(k.c) / 3 if not k.im else .5
        if k.calc or k.im: avisa('material com mistura de dois tipos: ficou só o principal')
        z = b if q > .5 else a; return z if z[0] else (a if a[0] else b)
    if t == 'ADD_SHADER': a, b = shader(n.inputs[0], pilha, f + 1), shader(n.inputs[1], pilha, f + 1); return b if a[0] and a[0].type == 'EMISSION' and b[0] else a
    return n, pilha, None
def tx(v, srgb, extra=None):
    """textura de um valor; extra = imagem com a transparência"""
    im = v.im
    if v.canal is None and extra is None and not (im.is_float and srgb): return textura((im.name, srgb), lambda: pontos(im), srgb and eh_srgb(im))
    def faz():
        a = pontos(im)
        if a is None: return None
        a = a.copy()
        if v.canal in ('r', 'g', 'b'): a[..., :3] = a[..., 'rgb'.index(v.canal)][..., None]
        elif v.canal == 'a': a[..., :3] = a[..., 3:]
        elif v.canal == 'l': a[..., :3] = (a[..., :3] @ np.float32([.2126, .7152, .0722]))[..., None]
        if im.is_float and srgb: a[..., :3] = p_srgb(np.clip(a[..., :3], 0, 1))
        if extra is not None:
            e, inv = extra; b = pontos(e.im); c = b[..., 3] if e.canal == 'a' else b[..., :3].mean(2); c = c[(np.arange(a.shape[0]) * c.shape[0] // a.shape[0])][:, (np.arange(a.shape[1]) * c.shape[1] // a.shape[1])]; a[..., 3] = 1 - c if inv else c
        return a
    return textura((im.name, srgb, v.canal, extra and (extra[0].im.name, extra[0].canal, extra[1])), faz, srgb and (eh_srgb(im) or im.is_float))
ASSADO = {}                                                                                  # (objeto, material) -> imagem com a cor calculada
def material(m, fechado=True, ob=''):
    """nós do Blender -> material do motor. Devolve (índice, encaixe do UV)"""
    ch = (m.name if m else None, fechado, ob if (ob, m.name if m else '') in ASSADO else '')
    if ch in MIDX: return MIDX[ch]
    k = {x: (list(y) if isinstance(y, list) else y) for x, y in PAD.items()}; enc = encaixe(None)
    if m and not (m.use_nodes and m.node_tree and achasai(m.node_tree)): k['cor'] = list(m.diffuse_color)[:3]; k['asp'] = m.roughness; k['metal'] = m.metallic
    elif m:
        n, pilha, rec = shader(ent(achasai(m.node_tree), 'Surface')); r = lambda *a: le(ent(n, *a), pilha); num = lambda v: sum(x * y for x, y in zip(v.c, media(v.im))) / 3 if v.im else sum(v.c) / 3; t = n.type if n else None; cor = None; alfa = None
        if n is None: k['cor'] = [0, 0, 0]; k['tipo'] = -1
        elif t == 'BSDF_PRINCIPLED':
            cor = r('Base Color'); a = r('Roughness'); k['metal'] = num(r('Metallic')); i = num(r('IOR')) or 1.45; k['espec'] = min(2, ((i - 1) / (i + 1)) ** 2 / .08 * 2 * num(r('Specular IOR Level', 'Specular'))); k['vern'] = num(r('Coat Weight', 'Clearcoat')); k['vasp'] = max(.02, num(r('Coat Roughness', 'Clearcoat Roughness'))); k['vel'] = .16 * num(r('Sheen Weight', 'Sheen'))
            if a.im and not a.calc: k['ta'] = tx(a, False); k['asp'] = sum(a.c) / 3
            else: k['asp'] = num(a)
            nm = ent(n, 'Normal')
            if nm and nm.is_linked:
                q = nm.links[0].from_node
                if q.type == 'BUMP': q = q.inputs['Normal'].links[0].from_node if q.inputs['Normal'].is_linked else None; avisa('relevo por altura (Bump) não entra; use mapa normal')
                if q and q.type == 'NORMAL_MAP':
                    v = le(q.inputs['Color'], pilha)
                    if v.im: k['tn'] = tx(v, False); k['fn'] = q.inputs['Strength'].default_value
            e = r('Emission Color', 'Emission'); fe = num(r('Emission Strength'))
            if fe > 0 and max(e.c) > 0:
                k['emi'] = [x * fe for x in e.c]; k['tipo'] = 8; cor = V([1, 1, 1], e.im, e.no) if e.im else V([1, 1, 1])
            tr = num(r('Transmission Weight', 'Transmission'))
            if tr > .5 and k['tipo'] != 8: k['tipo'] = 10; k['asp'] = max(1.0, i) if fechado else 1.0; k['cor'] = [x * y for x, y in zip(cor.c, media(cor.im))] if cor.im else cor.c; cor = None
            al = r('Alpha')
            if al.im: rec = (al, False)
            elif sum(al.c) / 3 < .98 and not rec: alfa = sum(al.c) / 3
        elif t == 'EMISSION': cor = r('Color'); f = num(r('Strength')); k['emi'] = [x * f for x in cor.c]; k['tipo'] = 8; cor = V([1, 1, 1], cor.im, cor.no) if cor.im else V([1, 1, 1])
        elif t in ('BSDF_GLASS', 'BSDF_REFRACTION'): k['tipo'] = 10; k['cor'] = r('Color').c; k['asp'] = num(r('IOR')) if fechado else 1.0
        elif t == 'BSDF_TRANSPARENT': k['tipo'] = -1
        elif t in ('BSDF_GLOSSY', 'BSDF_ANISOTROPIC', 'BSDF_METALLIC'): cor = r('Color', 'Base Color'); k['metal'] = 1; k['asp'] = num(r('Roughness'))
        else: cor = r('Color', 'Base Color') if ent(n, 'Color', 'Base Color') else V([.5] * 3); k['asp'] = .9; k['espec'] = 0 if t == 'BSDF_DIFFUSE' else .3
        ass = ASSADO.get((ob, m.name))
        if rec and not rec[0].im and k['tipo'] in (0, -1): alfa = sum(rec[0].c) / 3; alfa = 1 - alfa if rec[1] else alfa; rec = None
        if cor is not None:
            if ass: k['cor'] = [1, 1, 1]; k['tc'] = textura(('ass', ass.name), lambda: pontos(ass), True); enc = ('raio_uv', (1, 1), (0, 0), 0)
            elif cor.im:
                k['cor'] = cor.c; k['tc'] = tx(cor, True, rec if rec and rec[0].im and not (rec[0].im == cor.im and rec[0].canal == 'a' and not rec[1]) else None); enc = encaixe(cor.no)
            else:
                k['cor'] = cor.c
                if cor.calc: avisa(f'cor calculada por nós em "{m.name}": usada a cor média')
        if not ass and k['tc'] < 0:
            for q in ('Roughness', 'Normal'):
                s = ent(n, q) if n else None
                if s and s.is_linked:
                    v = le(s, pilha) if q == 'Roughness' else le(s.links[0].from_node.inputs['Color'], pilha) if s.links[0].from_node.type == 'NORMAL_MAP' else V([0] * 3)
                    if v.no: enc = encaixe(v.no); break
        if rec and rec[0].im and k['tc'] >= 0 and k['tipo'] == 0: k['tipo'] = 7
        elif rec and rec[0].im and k['tipo'] == 0: b = V([1, 1, 1], rec[0].im, rec[0].no); k['tc'] = textura(('soalfa', rec[0].im.name, rec[0].canal, rec[1]), lambda: so_alfa(rec), False); k['tipo'] = 7; enc = encaixe(rec[0].no)
        if alfa is not None and k['tipo'] == 0: k.update(tipo=-1) if alfa < .02 else k.update(tipo=10, asp=1.0, cor=[1 - alfa + alfa * x for x in k['cor']], tc=-1)
        if enc[0] and enc[0].startswith('*') and enc[0] != '*Generated': avisa(f'textura presa em "{enc[0][1:]}" em "{m.name}": usado o UV do objeto')
    k['asp'] = min(max(k['asp'], .03), 1) if k['tipo'] != 10 else k['asp']; r = (linha(k) if k['tipo'] >= 0 else -1, enc); MIDX[ch] = r; return r
def so_alfa(rec):
    a = pontos(rec[0].im)
    if a is None: return None
    c = a[..., 3] if rec[0].canal == 'a' else a[..., :3].mean(2); o = np.ones_like(a); o[..., 3] = 1 - c if rec[1] else c; return o

# ---------------------------------------------------------------- cor calculada por nós -> textura
def precisa_assar(m):
    if not (m and m.use_nodes and m.node_tree and achasai(m.node_tree)): return False
    n, p, _ = shader(ent(achasai(m.node_tree), 'Surface'))
    if not n: return False
    s = ent(n, 'Base Color', 'Color') if n.type != 'EMISSION' else None
    if not s or not s.is_linked: return False
    if n.type == 'BSDF_PRINCIPLED' and (sum(le(ent(n, 'Transmission Weight', 'Transmission'), p).c) / 3 > .5): return False
    v = le(s, p); return v.calc or bool(v.im and (encaixe(v.no)[0] or '').startswith('*') and encaixe(v.no)[0] != '*Generated')
def assar(limite=60):
    """liga a cor do material numa emissão e pede ao Blender uma textura dela, por objeto"""
    al = []; vis = {o.name for o in bpy.context.view_layer.objects}; vistos = set()
    for o in D.objects:
        if o.type != 'MESH' or o.hide_render or o.name not in vis or not o.data.polygons or o.library: continue
        if any(precisa_assar(s.material) for s in o.material_slots): al.append(o)
    if not al: return
    if len(al) > limite: avisa(f'{len(al)} objetos com cor calculada: só os {limite} maiores viraram textura'); al.sort(key=lambda o: -o.dimensions.length); al = al[:limite]
    diz(f'transformando cor calculada em textura ({len(al)} objetos)...'); s = bpy.context.scene; ant = s.render.engine; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 1; s.cycles.use_denoising = False; s.render.bake.margin = 4; t0 = time.time()
    for o in al:
        if time.time() - t0 > 240: avisa('tempo de preparar texturas acabou: o resto ficou com a cor média'); break
        try:
            if o.data.users > 1: o.data = o.data.copy()
            bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.hide_select = False; o.select_set(True); bpy.context.view_layer.objects.active = o; u = o.data.uv_layers
            if len(u) >= 8: avisa(f'"{o.name}" já usa todas as camadas de UV: cor média'); continue
            at, rd = u.active.name if u.active else None, next((x.name for x in u if x.active_render), None); un = u.new(name='raio_uv')
            if un is None: continue
            un.name = 'raio_uv'; u.active = u['raio_uv']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.reveal(); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT'); lado = 512 if o.dimensions.length < 1 else 1024; volta, novos = [], []
            for sl in o.material_slots:
                m = sl.material
                if not m: continue
                if not m.use_nodes: m.use_nodes = True
                sl.material = c = m.copy(); volta.append((sl, m)); nt = c.node_tree; im = D.images.new(f'raio_{len(ASSADO)}', lado, lado); im.colorspace_settings.name = 'sRGB'; q = nt.nodes.new('ShaderNodeTexImage'); q.image = im; [setattr(x, 'select', False) for x in nt.nodes]; q.select = True; nt.nodes.active = q; novos.append((m, im)); sai = achasai(nt); n = shader(ent(sai, 'Surface'))[0] if sai else None; b = ent(n, 'Base Color', 'Color') if n else None
                if b is None or n.id_data != nt: continue                                      # dentro de um grupo: assa como cor difusa
                e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(e.outputs[0], ent(sai, 'Surface'))
                if b.is_linked: nt.links.new(b.links[0].from_socket, e.inputs[0])
                else: e.inputs[0].default_value = b.default_value
            bpy.ops.object.bake(type='EMIT', use_clear=True, uv_layer='raio_uv')
            for (sl, m) in volta: c = sl.material; sl.material = m; D.materials.remove(c)
            for m, im in novos:
                if precisa_assar(m): ASSADO[(o.name, m.name)] = im
            if at: u.active = u[at]
            if rd: u[rd].active_render = True
        except Exception as x: avisa(f'não deu para transformar a cor de "{o.name}" em textura ({str(x).strip()[:80]})'); bpy.context.object and bpy.context.object.mode != 'OBJECT' and bpy.ops.object.mode_set(mode='OBJECT')
    s.render.engine = ant

# ---------------------------------------------------------------- malhas
def lemalha(ob):
    m = ob.to_mesh(preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()) if ob.type in ('MESH', 'CURVE', 'SURFACE', 'FONT', 'META') else None
    if m is None or not len(m.polygons): ob.to_mesh_clear(); return None
    m.calc_loop_triangles(); return m
def normais(m):
    L = len(m.loops); N = np.empty(L * 3, np.float32)
    if hasattr(m, 'corner_normals'): m.corner_normals.foreach_get('vector', N)
    else: m.calc_normals_split(); m.loops.foreach_get('normal', N)
    return N.reshape(-1, 3)
def cantos(m, n, t=np.float32): v = np.empty(n, t); return v
def pecas(ob):
    """malha -> uma peça por material: pontos, normais, uv e triângulos (e quais pontos/cantos da malha eles são)"""
    m = lemalha(ob)
    if m is None: return []
    nv, nl, nt = len(m.vertices), len(m.loops), len(m.loop_triangles); P = np.empty(nv * 3, np.float32); m.vertices.foreach_get('co', P); P = P.reshape(-1, 3); vi = np.empty(nl, np.int32); m.loops.foreach_get('vertex_index', vi); tr = np.empty(nt * 3, np.int32); m.loop_triangles.foreach_get('loops', tr); tr = tr.reshape(-1, 3); mi = np.empty(nt, np.int32); m.loop_triangles.foreach_get('material_index', mi); N = normais(m); UVS = {}
    e = np.sort(vi[tr][:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1); q = np.unique(e[:, 0].astype(np.int64) * nv + e[:, 1], return_counts=True)[1]; fechado = bool((q == 2).mean() > .98); rd = next((x.name for x in m.uv_layers if x.active_render), None); r = []
    def uv(nome):
        nome = nome if nome and nome in m.uv_layers else rd
        if nome not in UVS:
            U = np.zeros(nl * 2, np.float32)
            if nome: m.uv_layers[nome].data.foreach_get('uv', U)
            UVS[nome] = U.reshape(-1, 2)
        return UVS[nome]
    sl = ob.material_slots; mi = np.minimum(mi, max(0, len(sl) - 1))
    for k in np.unique(mi):
        mt = sl[k].material if len(sl) else None; idm, enc = material(mt.original if mt else None, fechado, ob.original.name)
        if idm < 0: continue
        T = tr[mi == k]; c = np.unique(T); U = uv(enc[0])[c]
        if enc[0] == '*Generated': lo, hi = P.min(0), P.max(0); U = ((P[vi[c]] - lo) / np.maximum(hi - lo, 1e-6))[:, :2]
        if enc[1:] != ((1, 1), (0, 0), 0): U = U * enc[1]; cg, sg = math.cos(enc[3]), math.sin(enc[3]); U = np.stack([U[:, 0] * cg - U[:, 1] * sg + enc[2][0], U[:, 0] * sg + U[:, 1] * cg + enc[2][1]], 1)
        U = U - np.floor(U.min(0)) if len(U) else U; ch = np.empty((len(c), 8), np.int64); ch[:, 0] = vi[c]; ch[:, 1:3] = np.round(U * 16384); ch[:, 3:6] = np.round(N[c] * 64); ch[:, 6:] = 0; _, pr, inv = np.unique(ch, axis=0, return_index=True, return_inverse=True); mapa = np.zeros(nl, np.uint32); mapa[c] = inv.ravel(); cc = c[pr]
        r.append(dict(mat=idm, V=P[vi[cc]].copy(), N=N[cc].copy(), U=U[pr].astype(np.float32), I=mapa[T].astype(np.uint32), vi=vi[cc], lo=cc, nv=nv, nl=nl))
    ob.to_mesh_clear(); return r
PARADO = {'SUBSURF', 'BEVEL', 'SOLIDIFY', 'MIRROR', 'ARRAY', 'TRIANGULATE', 'EDGE_SPLIT', 'WEIGHTED_NORMAL', 'DECIMATE', 'REMESH', 'WELD', 'WIREFRAME', 'SCREW', 'SKIN', 'MASK', 'UV_PROJECT', 'UV_WARP', 'DATA_TRANSFER', 'NORMAL_EDIT', 'MULTIRES', 'VERTEX_WEIGHT_EDIT', 'VERTEX_WEIGHT_MIX', 'VERTEX_WEIGHT_PROXIMITY', 'PARTICLE_SYSTEM', 'COLLISION'}
def pode_mudar(o):
    if o.type not in ('MESH', 'CURVE', 'SURFACE', 'FONT', 'META'): return False
    k = getattr(o.data, 'shape_keys', None); return any(m.type not in PARADO and m.show_render for m in o.modifiers) or bool(k and k.animation_data) or bool(o.data.animation_data) or o.type == 'META' or bool(o.animation_data and o.animation_data.action and any('modifiers' in f.data_path or 'data.' in f.data_path for f in curvas(o.animation_data)))
def curvas(ad):
    try: return list(ad.action.fcurves) + list(ad.drivers)
    except Exception: return list(ad.drivers)
def prepara_objetos():
    for o in D.objects:
        try:
            for m in o.modifiers:
                m.show_viewport = m.show_render
                if m.type == 'SUBSURF': m.levels = min(m.render_levels, 3)
                if m.type == 'MULTIRES': m.levels = m.render_levels
            if o.hide_viewport and not o.hide_render: o.hide_viewport = False
            if not o.hide_render and o.name in bpy.context.view_layer.objects: o.hide_set(False)
            o.display_type = 'TEXTURED' if o.display_type in ('BOUNDS', 'WIRE') and not o.hide_render else o.display_type
        except Exception: pass

# ---------------------------------------------------------------- céu e cor final
def ceu(pasta, s):
    """fotografa o céu da cena em 360 graus com o próprio Blender (serve para HDRI, céu calculado, degradê...); sol muito forte vira lâmpada de sol"""
    w = s.world; W, H = 1024, 512
    if w is None: A = np.zeros((2, 4, 3), np.float32)
    elif not (w.use_nodes and w.node_tree): A = np.ones((2, 4, 3), np.float32) * np.float32(w.color)
    else:
        n = next((x for x in w.node_tree.nodes if x.type == 'OUTPUT_WORLD' and x.is_active_output), None); l = n and n.inputs[0].is_linked and n.inputs[0].links[0].from_node; b = l and l.type == 'BACKGROUND' and not l.inputs[0].is_linked and not l.inputs[1].is_linked
        if not l: A = np.zeros((2, 4, 3), np.float32)
        elif b: A = np.ones((2, 4, 3), np.float32) * np.float32(l.inputs[0].default_value[:3]) * l.inputs[1].default_value
        else:
            t = D.scenes.new('raio_ceu'); t.world = w; c = D.cameras.new('raio_ceu'); c.type = 'PANO'
            try: c.panorama_type = 'EQUIRECTANGULAR'
            except Exception: c.cycles.panorama_type = 'EQUIRECTANGULAR'
            o = D.objects.new('raio_ceu', c); o.rotation_euler = (math.pi / 2, 0, -math.pi / 2); t.collection.objects.link(o); t.camera = o; t.render.engine = 'CYCLES'; t.cycles.device = 'CPU'; t.cycles.samples = 8; t.cycles.use_denoising = False; t.cycles.use_adaptive_sampling = False; t.render.resolution_x, t.render.resolution_y, t.render.resolution_percentage = W, H, 100; t.render.image_settings.file_format = 'OPEN_EXR'; t.render.image_settings.color_depth = '32'; t.render.film_transparent = False; f = os.path.join(pasta, 'ceu.exr'); t.render.filepath = f; t.render.use_file_extension = False; bpy.ops.render.render(write_still=True, scene=t.name); i = D.images.load(f); A = np.empty(W * H * 4, np.float32); i.pixels.foreach_get(A); A = np.nan_to_num(A.reshape(H, W, 4)[::-1, :, :3].copy(), posinf=1e4).clip(0, 1e5); D.images.remove(i); D.scenes.remove(t)
    sol = None; h, w_ = A.shape[:2]
    if h > 2:
        th = (np.arange(h) + .5) / h * math.pi; om = (np.sin(th) * (math.pi / h) * (2 * math.pi / w_))[:, None]; y = A.mean(2); lim = max(8 * float((y * om).sum() / (4 * math.pi)), 1e-3); lim = max(lim, float(np.percentile(y, 99.5)) * 3); q = y > lim; ex = np.where(q[..., None], A - lim, 0)
        if q.any() and (ex.mean(2) * om).sum() > .15 * (y * om).sum() and (om * q).sum() < .12:
            E = (ex * om[..., None]).sum((0, 1)); az = math.pi - (np.arange(w_) + .5) / w_ * 2 * math.pi; dx = np.sin(th)[:, None] * np.cos(az)[None]; dy = np.sin(th)[:, None] * np.sin(az)[None]; dz = np.cos(th)[:, None] * np.ones(w_)[None]; p = ex.mean(2) * om; v = Vector([float((p * d).sum()) for d in (dx, dy, dz)]).normalized(); f = float(E.max()); sol = (f, [float(x / f) for x in E], v); A = np.where(q[..., None], A * np.minimum(1, lim / np.maximum(y, 1e-6))[..., None], A)
    open(os.path.join(pasta, 'ceu.raio'), 'wb').write(struct.pack('<ii', w_, h) + A.astype(np.float32).tobytes()); return sol, float(A.mean())
def tabela(pasta, s):
    """copia a cor final escolhida na cena (AgX, Filmic, Standard, contraste, curvas) para a tabela do motor"""
    N = 48; e = 2.0 ** (np.linspace(0, 1, N) * 20 - 12); e[0] = 0; b, g, r = np.meshgrid(e, e, e, indexing='ij'); P = np.stack([r, g, b, np.ones_like(r)], -1).reshape(-1, 4).astype(np.float32); W, H = N * N, N; f = os.path.join(pasta, 'cor.png'); v = s.view_settings; ex = v.exposure; ims = s.render.image_settings; g_ = (ims.file_format, ims.color_mode, ims.color_depth); v.exposure = 0; im = D.images.new('raio_cor', W, H, float_buffer=True, alpha=True)
    for n in ('Linear Rec.709', 'Linear', 'Non-Color'):
        try: im.colorspace_settings.name = n; break
        except TypeError: pass
    im.pixels.foreach_set(P.ravel()); im.update()
    try: ims.media_type = 'IMAGE'
    except Exception: pass
    ims.file_format = 'PNG'; ims.color_mode = 'RGB'; ims.color_depth = '16'; im.save_render(f, scene=s); o = D.images.load(f); o.colorspace_settings.name = 'Non-Color'; q = np.empty(W * H * 4, np.float32); o.pixels.foreach_get(q); q.reshape(-1, 4)[:, :3].astype(np.float32).tofile(os.path.join(pasta, 'cor.lut')); v.exposure = ex; D.images.remove(o); D.images.remove(im)
    try: ims.file_format, ims.color_mode, ims.color_depth = g_
    except TypeError: pass

# ---------------------------------------------------------------- exportar
def linhas(M): return [x for l in M for x in l]
def exporta(pasta, de, ate, W, H, assa):
    s = bpy.context.scene
    if s.camera is None: raise Erro('a cena não tem câmera')
    if s.camera.data.type != 'PERSP': raise Erro('só câmera em perspectiva por enquanto')
    prepara_objetos(); s.frame_set(de)
    if assa: assar()
    s.frame_set(de); tabela(pasta, s); sol, claro = ceu(pasta, s); fis = any(m.type in ('CLOTH', 'SOFT_BODY', 'FLUID') for o in D.objects for m in o.modifiers) or bool(s.rigidbody_world); dg = bpy.context.evaluated_depsgraph_get()
    # tamanho do mundo: distância típica do que a câmera vê. O motor pensa em metros; cena minúscula ou gigante é trazida para perto de 5 m
    cm = s.camera.evaluated_get(dg); M = cm.matrix_world; ds = []; cd = cm.data
    for i in range(12):
        for j in range(8):
            v = M.to_3x3() @ Vector(((i + .5) / 12 - .5, ((j + .5) / 8 - .5) * H / W, -cd.lens / cd.sensor_width)); h = s.ray_cast(dg, M.translation, v.normalized()); h[0] and ds.append((h[1] - M.translation).length)
    med = float(np.median(ds)) if ds else 5.; K = 1. if .4 < med < 80 else 5 / med; lado = min(1., max(.02, med * K * .025)); KM = Matrix.Scale(K, 4)
    if K != 1: diz(f'cena fora da escala comum: trazida para perto de 5 m (x{K:.3g})')
    OBJ, NOME, VIVA, VN, QD, QL, LU, FIOS, ruins = [], {}, [], {}, [], [], {}, {}, set(); ult = {}; tmp = os.path.join(pasta, 'vivas'); os.makedirs(tmp, exist_ok=True); t1 = time.time(); ini = min(s.frame_start, de) if fis and ate > de else de; CACHE = {}
    for q in range(ini, ate + 1):
        s.frame_set(q)
        if q < de: continue
        dg = bpy.context.evaluated_depsgraph_get(); mo, vistos, luz = [], set(), []; feitas = set()
        for it in dg.object_instances:
            ob = it.object; o = ob.original
            if it.is_instance:
                if not it.show_self: continue
            elif o.hide_render: continue
            t = ob.type
            if t == 'LIGHT':
                l = ob.data; ch = (o.name, tuple(it.persistent_id) if it.is_instance else ()); mw = it.matrix_world.copy(); es = mw.to_scale(); mw = KM @ mw; R = mw.to_3x3().normalized().to_4x4(); R.translation = mw.translation; a = getattr(l, 'size', 0) * abs(es.x) * K; b = getattr(l, 'size_y', 0) * abs(es.y) * K if getattr(l, 'shape', '') in ('RECTANGLE', 'ELLIPSE') else a * abs(es.y) / max(1e-9, abs(es.x))
                if getattr(l, 'shape', '') in ('DISK', 'ELLIPSE'): a *= .8862; b *= .8862
                w = l.energy * 2 ** getattr(l, 'exposure', 0); luz.append((ch, [dict(AREA=0, SPOT=1, POINT=2, SUN=3)[l.type], w if l.type == 'SUN' else w * K * K, *l.color, *linhas(R), max(a, 1e-3), max(b, 1e-3), getattr(l, 'shadow_soft_size', .03) * K, getattr(l, 'spot_size', 2.6), getattr(l, 'spot_blend', .6), float(o.visible_glossy)])); continue
            if t == 'CURVES' and not it.is_instance: cabelo(ob, q, de, KM, FIOS, tmp); continue
            if t not in ('MESH', 'CURVE', 'SURFACE', 'FONT', 'META'): continue
            ch = (o.name, tuple(it.persistent_id) if it.is_instance else ()); mw = KM @ it.matrix_world; viva = ate > de and not it.is_instance and pode_mudar(o); vistos.add(ch)
            if viva:
                if ch not in VN:
                    VN[ch] = []
                    for p in pecas(ob): f = open(os.path.join(tmp, f'v{len(VIVA)}'), 'wb'); VIVA.append(dict(p, nome=o.name, f=f, ch=ch, de=q, muda=False, ant=None, n=0)); VN[ch].append(VIVA[-1])
                if not VN[ch]: continue
                m = lemalha(ob); p0 = VN[ch][0]
                if m is None or len(m.vertices) != p0['nv'] or len(m.loops) != p0['nl']:
                    ruins.add(o.name)
                    for p in VN[ch]: enche_viva(p, q, de)
                else:
                    P = np.empty(p0['nv'] * 3, np.float32); m.vertices.foreach_get('co', P); N = normais(m); A = np.array(mw, np.float32); P = P.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]; N = N @ np.linalg.inv(A[:3, :3]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
                    for p in VN[ch]:
                        enche_viva(p, q - 1, de); v = P[p['vi']].astype(np.float32); p['muda'] |= p['ant'] is not None and not np.array_equal(v, p['ant']); p['ant'] = v; p['blo'] = v.tobytes() + np.concatenate([N[p['lo']] * 127, np.zeros((len(v), 1))], 1).round().astype(np.int8).tobytes(); p['f'].write(p['blo']); p['n'] += 1
                ob.to_mesh_clear(); continue
            if ch not in NOME:
                cc = (o.name, it.is_instance and tuple(it.persistent_id)[1:2])
                if cc not in CACHE: CACHE[cc] = pecas(ob)
                NOME[ch] = []
                for p in CACHE[cc]: NOME[ch].append(len(OBJ)); OBJ.append((o.name, p, linhas(mw)))
            r = tuple(round(x, 6) for x in linhas(mw))
            if ult.get(ch) != r: ult[ch] = r
        cm = s.camera.evaluated_get(dg); c = cm.data; mw = KM @ cm.matrix_world; R = mw.to_3x3().normalized().to_4x4(); R.translation = mw.translation; fit = c.sensor_fit if c.sensor_fit != 'AUTO' else 'HORIZONTAL' if W >= H else 'VERTICAL'; sw = c.sensor_width if fit == 'HORIZONTAL' else (c.sensor_height if c.sensor_fit == 'VERTICAL' else c.sensor_width) * W / H; df = c.dof; foco = 0
        if abs(c.shift_x) + abs(c.shift_y) > .001: avisa('deslocamento da lente (Shift) não entra')
        if df.use_dof: foco = df.focus_distance * K if not df.focus_object else abs((R.inverted() @ (KM @ df.focus_object.evaluated_get(dg).matrix_world).translation).z)
        if sol: luz.append((('*sol',), [3, sol[0], *sol[1], *linhas(sol[2].to_track_quat('Z', 'Y').to_matrix().to_4x4()), .1, .1, .1, 1, 1, 1.]))
        for chl, l in luz:
            if chl not in LU: LU[chl] = (l[0] != 3, -l[1] * (1 if l[0] == 3 else .01))
        QD.append(dict(q=q, cam=linhas(R), lente=c.lens, sensor=sw, foco=foco, f=df.aperture_fstop / K if df.use_dof and foco > 0 else 0, expo=s.view_settings.exposure, luz=luz, m={k: ult[k] for k in vistos if k in ult}, vistos=vistos))
        if (q - de) % 20 == 19: diz(f'lendo a cena: quadro {q} de {ate}')
    for p in VIVA: enche_viva(p, ate, de); p['f'].close()
    for x in FIOS.values(): x['f'].close()
    ORD = {k: i for i, k in enumerate(sorted(LU, key=lambda k: LU[k]))}
    if len(ORD) > 8: avisa(f'{len(ORD)} lâmpadas: a luz rebatida usa as 8 mais fortes (a luz direta usa todas)')
    if ruins: avisa('malha que muda de quantidade de pontos ficou parada: ' + ', '.join(sorted(ruins)[:4]))
    if any(ps.settings.type == 'HAIR' and ps.settings.render_type == 'PATH' for o in D.objects for ps in o.particle_systems if not o.hide_render): avisa('cabelo de partículas não entra; converta para Curvas de cabelo')
    # malha que podia mudar e não mudou: vira cenário parado
    fica = []
    for i, p in enumerate(VIVA):
        if p['muda'] or p['de'] != de: fica.append((i, p)); continue
        k = (p['nome'], '=', i); NOME[k] = [len(OBJ)]; v = np.frombuffer(p['blo'], np.float32, len(p['vi']) * 3).reshape(-1, 3); n = np.frombuffer(p['blo'], np.int8, len(p['vi']) * 4, len(v) * 12).reshape(-1, 4)[:, :3] / 127.; OBJ.append((p['nome'], dict(p, V=v, N=n.astype(np.float32)), linhas(Matrix.Identity(4))))
        for r in QD:
            if p['ch'] in r['vistos']: r['vistos'].add(k)
    if len(fica) > 4000: raise Erro('mais de 4000 malhas que mudam de forma')
    if not OBJ and not fica: raise Erro('nada para mostrar: todos os objetos estão escondidos no render')
    w = lambda f, *a: f.write(struct.pack('<%di' % len(a), *a)); fios = list(FIOS.values()); pos = 0
    with open(os.path.join(pasta, 'cena.raio'), 'wb') as f, open(os.path.join(pasta, 'ator.bin'), 'wb') as g, open(os.path.join(pasta, 'fios.bin'), 'wb') as h:
        w(f, len(TEX), len(MAT), len(OBJ), len(fica), len(fios), -1)
        for a, b, c, d in TEX: w(f, a, b, c); f.write(d)
        f.write(np.array(MAT, np.float32).tobytes())
        for nm, p, M in OBJ: f.write(nm.encode()[:47].ljust(48, b'\0')); w(f, p['mat'], len(p['V']), len(p['I'])); f.write(np.array(M, np.float32).tobytes() + p['V'].astype(np.float32).tobytes() + p['N'].tobytes() + p['U'].tobytes() + p['I'].tobytes())
        for i, p in fica: f.write(p['nome'].encode()[:47].ljust(48, b'\0')); a, b = p['I'].tobytes(), p['U'].tobytes(); w(f, p['mat'], len(p['vi']), len(p['I']), pos, pos + len(a), -1); g.write(a + b); pos += len(a) + len(b)
        pos = 0
        for x in fios: f.write(('pelo:%.4f:%.4f:%.4f' % tuple(x['cor'])).encode().ljust(48, b'\0')); w(f, x['n'], x['p'], pos); h.write(x['prim']); pos += len(x['prim'])
    fv = [open(p['f'].name, 'rb') for _, p in fica]; ff = [open(x['f'].name, 'rb') for x in fios]
    with open(os.path.join(pasta, 'mov.raio'), 'wb') as f:
        w(f, len(QD))
        for r in QD:
            with open(os.path.join(pasta, 'q%05d.bin' % r['q']), 'wb') as g: [g.write(a.read(len(p['vi']) * 16)) for a, (_, p) in zip(fv, fica)]; [g.write(a.read(x['n'] * x['p'] * 16)) for a, x in zip(ff, fios)]
            L = sorted((ORD[k], l) for k, l in r['luz'] if l[1] > 0); lz = [z for i, l in L for z in [i, *l]]; mo = [(i, M) for k, M in r['m'].items() for i in NOME.get(k, [])]; so = [i for k, ii in NOME.items() if k not in r['vistos'] for i in ii]; x = [*r['cam'], r['lente'], r['sensor'], r['foco'], r['f'], r['expo'], 0, *linhas(Matrix.Identity(4)), 1, 1, 1, 1, 0, 0, 0, 0, 0, 0]
            f.write(struct.pack('<5i', r['q'], len(L), len(mo), len(so), 0) + np.array(x + lz, np.float32).tobytes()); [f.write(struct.pack('<i', i) + np.array(M, np.float32).tobytes()) for i, M in mo]; f.write(np.array(so, np.int32).tobytes())
    [a.close() for a in fv + ff]; shutil.rmtree(tmp, ignore_errors=True); open(os.path.join(pasta, 'ajuste.txt'), 'w').write(f'{lado:.4f} 0 0 0 0 0 .55 1'); diz(f'cena pronta em {time.time() - T0:.0f} s: {len(OBJ) + len(fica)} peças, {(sum(len(o[1]["I"]) for o in OBJ) + sum(len(p["I"]) for _, p in fica)) / 1e3:.0f} mil triângulos, {len(TEX)} texturas, {len(ORD)} luzes, {len(fica)} malhas que se mexem')
def enche_viva(p, q, de):
    """garante um bloco por quadro até q (repete o último quando a malha some ou muda de tamanho)"""
    if 'blo' not in p: p['blo'] = p['V'].astype(np.float32).tobytes() + np.concatenate([p['N'] * 127, np.zeros((len(p['V']), 1))], 1).round().astype(np.int8).tobytes()
    while p['n'] < q - de + 1: p['f'].write(p['blo']); p['n'] += 1
def cabelo(ob, q, de, KM, FIOS, tmp):
    """Curvas de cabelo: fios com o mesmo número de pontos"""
    c = ob.data; n = len(c.curves)
    if not n: return
    k = ob.original.name; P = np.empty(len(c.points) * 3, np.float32); c.attributes['position'].data.foreach_get('vector', P); P = P.reshape(-1, 3); A = np.array(KM @ ob.matrix_world, np.float32)
    if k not in FIOS:
        o = np.empty(n, np.int32); c.curves.foreach_get('points_length', o); i = np.concatenate([[0], np.cumsum(o)[:-1]]); np_ = int(min(12, max(2, np.median(o)))); w = np.linspace(0, 1, np_)[None] * (o[:, None] - 1); a = np.floor(w).astype(int); a = np.minimum(a, np.maximum(0, o[:, None] - 2)); g = (w - a)[..., None]; mt = ob.material_slots[0].material if ob.material_slots else None; cor = [.03, .015, .008]
        if mt and mt.use_nodes and achasai(mt.node_tree):
            m, pl, _ = shader(ent(achasai(mt.node_tree), 'Surface'))
            if m:
                e = ent(m, 'Base Color', 'Color'); v = le(e, pl) if e else None
                if v: cor = [x * y for x, y in zip(v.c, media(v.im))] if v.im else v.c
        R = np.full(len(P), .0005, np.float32); 'radius' in c.attributes and c.attributes['radius'].data.foreach_get('value', R); FIOS[k] = dict(n=n, p=np_, i=(i[:, None] + a), j=np.minimum(i[:, None] + a + 1, (i + o - 1)[:, None]), g=g, R=R * float(np.cbrt(abs(np.linalg.det(A[:3, :3])))), cor=cor, f=open(os.path.join(tmp, f'c{len(FIOS)}'), 'wb'), tot=len(P), prim=None)
    x = FIOS[k]
    if len(P) == x['tot']: P = P @ A[:3, :3].T + A[:3, 3]; g = x['g']; Q = P[x['i']] * (1 - g) + P[x['j']] * g; r = x['R'][x['i']] * (1 - g[..., 0]) + x['R'][x['j']] * g[..., 0]; x['b'] = np.concatenate([Q, r[..., None]], 2).astype(np.float32).tobytes()
    x['prim'] = x['prim'] or x['b']; x['f'].write(x['b'])

# ---------------------------------------------------------------- motor e vídeo
def motor():
    """escolhe o programa certo para este processador"""
    if WIN:
        import ctypes
        if not ctypes.windll.kernel32.IsProcessorFeaturePresent(40): raise Erro('este processador é antigo demais (falta AVX2, de 2013 em diante)')
        return os.path.join(AQ, 'bin', 'raio-avx2.exe')
    f = set(open('/proc/cpuinfo').read().split('flags', 1)[1].split('\n', 1)[0].split())
    if not {'avx2', 'fma', 'f16c', 'bmi2'} <= f: raise Erro('este processador é antigo demais (falta AVX2, de 2013 em diante)')
    return os.path.join(AQ, 'bin', 'raio-avx512' if {'avx512f', 'avx512bw', 'avx512dq', 'avx512vl', 'avx512cd'} <= f and not os.environ.get('RAIO_COMUM') else 'raio-avx2')
def video(pasta, sai, de, n, fps):
    ff = shutil.which('ffmpeg')
    if ff: subprocess.run([ff, '-v', 'error', '-y', '-framerate', f'{fps:g}', '-start_number', str(de), '-i', os.path.join(pasta, 'f%05d.jpg'), '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-movflags', '+faststart', sai], check=True); return
    s = D.scenes.new('raio_video'); e = s.sequence_editor_create(); q = getattr(e, 'strips', None) or e.sequences; f = [f'f{de + i:05d}.jpg' for i in range(n)]; t = q.new_image('v', os.path.join(pasta, f[0]), 1, 1); [t.elements.append(x) for x in f[1:]]; i = D.images.load(os.path.join(pasta, f[0])); r = s.render; r.resolution_x, r.resolution_y = i.size[0] // 2 * 2, i.size[1] // 2 * 2; r.resolution_percentage = 100; r.fps = max(1, round(fps)); s.frame_start, s.frame_end = 1, n; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    try: r.image_settings.media_type = 'VIDEO'
    except Exception: pass
    r.image_settings.file_format = 'FFMPEG'; r.ffmpeg.format = 'MPEG4'; r.ffmpeg.codec = 'H264'; r.ffmpeg.constant_rate_factor = 'HIGH'; r.ffmpeg.audio_codec = 'NONE'; r.filepath = sai; r.use_file_extension = False; bpy.ops.render.render(animation=True, scene=s.name)
def principal():
    global TMAX
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; o = dict(modo='normal', video=True, assa=True); i = 0
    while i < len(a):
        x = a[i]; prox = lambda: a[i + 1] if i + 1 < len(a) else (_ for _ in ()).throw(Erro(f'falta o valor de {x}'))
        if x in ('--ajuda', '--help', '-h'): print('\n'.join('RAIO | ' + l for l in AJUDA.split('\n')), flush=True); return
        if x in ('--rascunho', '--final', '--normal'): o['modo'] = x[2:]
        elif x == '--sem-video': o['video'] = False
        elif x == '--sem-assar': o['assa'] = False
        elif x in ('--quadros', '--tamanho', '--saida', '--nucleos'): o[x[2:]] = prox(); i += 1
        elif x == '--teste': o['teste'] = True
        else: raise Erro(f'opção desconhecida: {x} (veja raio --ajuda)')
        i += 1
    if o.get('teste'): exec(open(os.path.join(AQ, 'cena_teste.py'), encoding='utf-8').read(), {'__name__': 'teste'})
    elif not D.filepath: raise Erro('o arquivo não abriu; confira o nome')
    s = bpy.context.scene; r = s.render; de, ate = s.frame_start, s.frame_end
    try:
        if 'quadros' in o: v = o['quadros'].split('-'); de, ate = int(v[0]), int(v[-1])
        W, H = (int(x) for x in o['tamanho'].lower().split('x')) if 'tamanho' in o else (round(r.resolution_x * r.resolution_percentage / 100), round(r.resolution_y * r.resolution_percentage / 100))
    except ValueError: raise Erro('escreva assim: --quadros 1-120  --tamanho 1280x720')
    if ate < de: raise Erro('o último quadro vem antes do primeiro')
    if o['modo'] == 'rascunho': W, H, TMAX = W // 2, H // 2, 1024
    if W < 32 or H < 32 or W > 8192 or H > 8192: raise Erro(f'tamanho de imagem fora do limite: {W}x{H}')
    nome = os.path.splitext(os.path.basename(D.filepath))[0] or 'teste'; base = os.path.abspath(o.get('saida') or os.path.join(os.path.dirname(D.filepath) or os.getcwd(), 'raio_' + nome)); sai = os.path.join(base, o['modo']); os.makedirs(sai, exist_ok=True); fps = r.fps / r.fps_base; exe = motor()
    marca = json.dumps([W, H, D.filepath, os.path.getmtime(D.filepath) if D.filepath else 0]); fm = os.path.join(sai, 'cena.json')
    if os.path.exists(fm) and open(fm).read() != marca:                                       # a cena mudou: quadro velho não serve
        [os.remove(os.path.join(sai, x)) for x in os.listdir(sai) if len(x) == 10 and x[0] == 'f' and x.endswith('.jpg')]
    open(fm, 'w').write(marca); falta = [q for q in range(de, ate + 1) if not os.path.exists(os.path.join(sai, f'f{q:05d}.jpg'))]; diz(f'{nome}: {o["modo"]}, {W}x{H}, quadros {de} a {ate}' + (f' (faltam {len(falta)})' if len(falta) < ate - de + 1 else ''))
    if falta:
        d2 = max(de, falta[0] - 2); pasta = tempfile.mkdtemp(prefix='raio_', dir=os.environ.get('RAIO_TMP')); vol = os.path.join(sai, 'aquece') if d2 < falta[0] else None
        try:
            exporta(pasta, falta[0], ate, W, H, o['assa']); [print('RAIO | aviso:', x) for x in AVISOS]; sp, mf = dict(rascunho=(1, 1), normal=(1, 3), final=(3, 4))[o['modo']]; am = dict(os.environ, LUT=os.path.join(pasta, 'cor.lut'), MF=str(mf), GLIBC_TUNABLES='glibc.malloc.hugetlb=1')
            if o['modo'] == 'final': am['FINO'] = '1'
            if 'nucleos' in o: am['NUCLEOS'] = str(int(o['nucleos']))
            if WIN: bl = os.path.dirname(bpy.app.binary_path); am['PATH'] = os.pathsep.join([os.path.join(AQ, 'lib'), os.path.join(bl, 'blender.crt'), bl, am.get('PATH', '')])      # as bibliotecas do Visual C++ que o Blender já traz servem se o Windows não tiver
            t = time.time(); n0 = len(falta); p = subprocess.Popen([exe, pasta, sai, str(falta[0]), str(ate), str(W), str(H), str(sp)], env=am, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE); ul = 0
            while p.poll() is None:
                time.sleep(.2)
                if time.time() - ul > 5: ul = time.time(); f = sum(os.path.exists(os.path.join(sai, f'f{q:05d}.jpg')) for q in falta); f and diz(f'{f} de {n0} quadros, {(ul - t) / f:.1f} s cada, faltam {(n0 - f) * (ul - t) / f / 60:.0f} min')
            er = p.stderr.read().decode(errors='replace').strip(); f = sum(os.path.exists(os.path.join(sai, f'f{q:05d}.jpg')) for q in falta)
            if p.returncode or f < n0: raise Erro(f'o motor parou (código {p.returncode}, {f} de {n0} quadros). {er[-400:]}')
            diz(f'{n0} quadros em {time.time() - t:.0f} s ({(time.time() - t) / n0:.2f} s cada)')
        finally:
            if os.environ.get('RAIO_GUARDA'): diz('dados em', pasta)
            else: shutil.rmtree(pasta, ignore_errors=True)
    if o['video'] and ate > de: v = os.path.join(base, f'{nome}_{o["modo"]}.mp4'); video(sai, v, de, ate - de + 1, fps); diz('vídeo:', v)
    diz('imagens:', sai)
if __name__ == '__main__':
    try: principal(); sys.stdout.flush(); os._exit(0)
    except Erro as x: print('RAIO | ERRO:', x, flush=True); os._exit(2)
    except Exception as x: import traceback; traceback.print_exc(); print('RAIO | ERRO inesperado:', x, flush=True); os._exit(3)
