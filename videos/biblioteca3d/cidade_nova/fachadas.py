"""ATLAS DE FACHADAS da cidade nova: 8 estilos (linhas) x 8 peças (colunas), modelados e fotografados de frente no Cycles.
Cada célula mede 3,2 x 3,2 m (um vão por um andar). No jogo cada vão vira 1 quadrado com esta foto: fachada rica com pouquíssimo peso.
uso: blender -b --python fachadas.py -- <saida.png> [--px 4096] [--am 24] [--luz] [--linhas 0-7]
colunas: 0-2 janelas | 3 porta-janela de sacada | 4 parede lisa | 5 loja | 6 entrada do prédio | 7 coroamento (platibanda)"""
import bpy, sys, math, random
A = sys.argv[sys.argv.index('--') + 1:]; arg = lambda n, d: A[A.index(n) + 1] if n in A else d
PX, AM, LUZ = int(arg('--px', 4096)), int(arg('--am', 24)), '--luz' in A
l0, l1 = [int(v) for v in arg('--linhas', '0-7').split('-')]
C = 3.2
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = random.Random(7)
lin = lambda h: tuple((((int(h[i:i+2], 16) / 255) + .055) / 1.055) ** 2.4 if int(h[i:i+2], 16) > 10 else int(h[i:i+2], 16) / 255 / 12.92 for i in (0, 2, 4)) + (1,)
MATS = {}
def mat(cor, tipo='reboco', forca=1.0):
    k = (cor, tipo, forca)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(f'{tipo}_{cor}'); m.use_nodes = True; n = m.node_tree.nodes; L = m.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .85; c = lin(cor); b.inputs['Base Color'].default_value = c
    if LUZ:
        n.clear(); o = n.new('ShaderNodeOutputMaterial'); e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = c if tipo == 'luz' else (0, 0, 0, 1); e.inputs[1].default_value = forca if tipo == 'luz' else 0
        if tipo == 'vidro': t = n.new('ShaderNodeBsdfTransparent'); L.new(t.outputs[0], o.inputs[0])
        elif tipo in ('dentro', 'vitrine'): e.inputs[0].default_value = tuple(v * w for v, w in zip(c[:3], (1, .72, .42))) + (1,); e.inputs[1].default_value = 1.1; L.new(e.outputs[0], o.inputs[0])
        else: L.new(e.outputs[0], o.inputs[0])
        MATS[k] = m; return m
    if tipo == 'luz': b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = forca
    elif tipo in ('dentro', 'vitrine'): b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = .16 if tipo == 'dentro' else .62
    elif tipo == 'vidro':
        n.clear(); o = n.new('ShaderNodeOutputMaterial'); mx = n.new('ShaderNodeMixShader'); t = n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = c; g = n.new('ShaderNodeEmission')
        tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, .6, 0); w = n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = .55; w.inputs['Detail'].default_value = 1.5; r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .38; r.color_ramp.elements[0].color = (.10, .20, .34, 1); r.color_ramp.elements[1].position = .66; r.color_ramp.elements[1].color = (.62, .80, .95, 1)
        L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], w.inputs['Vector']); L.new(w.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], g.inputs[0]); mx.inputs[0].default_value = .38 * forca; L.new(t.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    elif tipo == 'metal': b.inputs['Metallic'].default_value = .55; b.inputs['Roughness'].default_value = .42
    elif tipo in ('reboco', 'concreto', 'tijolo', 'madeira', 'pedra'):
        tc = n.new('ShaderNodeTexCoord'); no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = {'reboco': 1.3, 'concreto': 2.2, 'tijolo': 2, 'madeira': 3, 'pedra': 1.6}[tipo]; no.inputs['Detail'].default_value = 9
        ob = tc.outputs['Object']
        if tipo == 'madeira': mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, 9, .7); L.new(ob, mp.inputs[0]); ob2 = mp.outputs[0]
        else: ob2 = ob
        L.new(ob2, no.inputs['Vector']); hs = n.new('ShaderNodeMix'); hs.data_type = 'RGBA'; hs.blend_type = 'MULTIPLY'; hs.inputs['Factor'].default_value = {'reboco': .30, 'concreto': .5, 'tijolo': .4, 'madeira': .65, 'pedra': .5}[tipo]
        rp = n.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = .3; rp.color_ramp.elements[0].color = (.5, .46, .42, 1); rp.color_ramp.elements[1].position = .62; L.new(no.outputs['Fac'], rp.inputs[0]); L.new(rp.outputs[0], hs.inputs['B'])
        if tipo in ('tijolo', 'pedra'):
            sx = n.new('ShaderNodeSeparateXYZ'); cb = n.new('ShaderNodeCombineXYZ'); L.new(ob, sx.inputs[0]); L.new(sx.outputs[0], cb.inputs[0]); L.new(sx.outputs[2], cb.inputs[1])
            br = n.new('ShaderNodeTexBrick'); L.new(cb.outputs[0], br.inputs['Vector']); br.inputs['Scale'].default_value = 1; e = tipo == 'tijolo'; br.inputs['Brick Width'].default_value = .25 if e else .8; br.inputs['Row Height'].default_value = .08 if e else .4; br.inputs['Mortar Size'].default_value = .008 if e else .012
            br.inputs['Color1'].default_value = c; br.inputs['Color2'].default_value = tuple(v * .68 for v in c[:3]) + (1,); br.inputs['Mortar'].default_value = (.42, .39, .35, 1) if e else tuple(v * .45 for v in c[:3]) + (1,); L.new(br.outputs['Color'], hs.inputs['A'])
        else: hs.inputs['A'].default_value = c
        L.new(hs.outputs['Result'], b.inputs['Base Color'])
    MATS[k] = m; return m
def box(x0, x1, y0, y1, z0, z1, m, bev=.012):
    me = bpy.data.meshes.new('b'); v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m)
    o = bpy.data.objects.new('b', me); sc.collection.objects.link(o)
    if bev and min(x1 - x0, y1 - y0, z1 - z0) > bev * 3: d = o.modifiers.new('v', 'BEVEL'); d.width = bev; d.segments = 2; d.limit_method = 'NONE'
    return o
def bola(x, y, z, r, m):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(x, y, z)); o = bpy.context.object; o.data.materials.append(m)
    for v in o.data.vertices: v.co *= 1 + R.uniform(-.22, .22)
    return o
def texto(s, x, y, z, t, m, larg=None):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = t; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .015; o = bpy.data.objects.new('t', c); o.data.materials.append(m); o.location = (x, y, z); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o); bpy.context.view_layer.update()
    if larg and o.dimensions.x > larg: o.scale.x = o.scale.y = larg / o.dimensions.x
def parede(x, z, vao, m, esp=.28):
    """parede da célula com um vão (x0,x1,z0,z1 relativos)"""
    if not vao: box(x, x + C, 0, esp, z, z + C, m, 0); return
    a, b, c, d = vao
    for r in ((0, a, 0, C), (b, C, 0, C), (a, b, 0, c), (a, b, d, C)):
        if r[1] - r[0] > .001 and r[3] - r[2] > .001: box(x + r[0], x + r[1], 0, esp, z + r[2], z + r[3], m, 0)
VID = lambda f=1: mat('dcebf2', 'vidro', f)
def comodo(x, z, v, tom=None, cortina=None, tipo=0):
    """quarto atrás do vidro: parede, abajur, quadro, planta e cortina"""
    a, b, c, d = v; p = mat(tom or R.choice(['c9b79a', 'b9a58c', 'a8b2b0', 'c4a99a', '9fa9b8']), 'dentro'); y = 1.5
    box(x + a - .3, x + b + .3, y, y + .05, z + c - .3, z + d + .3, p, 0); box(x + a - .3, x + b + .3, .3, y, z + d, z + d + .05, mat('e8e2d6', 'dentro'), 0); box(x + a - .3, x + b + .3, .3, y, z + c - .05, z + c, mat('6e4e34', 'dentro'), 0)
    w = b - a; q = R.random()
    if q < .5: box(x + a + w * .55, x + a + w * .85, y - .06, y, z + c + (d - c) * .5, z + c + (d - c) * .8, mat(R.choice(['3d6f8e', 'a5533a', '46705a']), 'dentro'), 0)
    if q > .3: box(x + a + w * .12, x + a + w * .3, y - .5, y - .1, z + c, z + c + (d - c) * .75, mat('54402e', 'dentro'), 0)
    bola(x + a + w * R.uniform(.35, .7), 1.0, z + d - .35, .12, mat('ffd9a0', 'luz', 2.4))
    if cortina:
        m = mat(cortina, 'dentro')
        for l in (0, 1):
            t = w * R.uniform(.12, .34); n = max(3, int(t / .07))
            for i in range(n):
                xx = x + a + t * i / n if not l else x + b - t * (i + 1) / n; box(xx, xx + t / n * .8, .30 + .03 * (i % 2), .36 + .03 * (i % 2), z + c, z + d, m, 0)
def esquadria(x, z, v, m, cols=2, rows=1, e=.05, y=.10, f=1):
    a, b, c, d = v; box(x + a, x + b, y + .02, y + .03, z + c, z + d, VID(f), 0)
    for r in ((a, b, c, c + e), (a, b, d - e, d), (a, a + e, c, d), (b - e, b, c, d)): box(x + r[0], x + r[1], y - .03, y + .05, z + r[2], z + r[3], m, .006)
    for i in range(1, cols): xx = x + a + (b - a) * i / cols; box(xx - e / 2, xx + e / 2, y - .02, y + .05, z + c, z + d, m, .006)
    for i in range(1, rows): zz = z + c + (d - c) * i / rows; box(x + a, x + b, y - .02, y + .05, zz - e / 2, zz + e / 2, m, .006)
def moldura(x, z, v, m, l=.12, p=.06, peitoril=True, topo=None):
    a, b, c, d = v; box(x + a - l, x + a, -p, .05, z + c, z + d, m); box(x + b, x + b + l, -p, .05, z + c, z + d, m); box(x + a - l * 1.4, x + b + l * 1.4, -p * 1.3, .05, z + d, z + d + l * 1.2, m)
    if topo: box(x + a - l * 2, x + b + l * 2, -p * 2.6, .05, z + d + l * 1.2, z + d + l * 1.8, m)
    if peitoril: box(x + a - l * 1.5, x + b + l * 1.5, -p * 2.4, .08, z + c - .09, z + c, m)
def veneziana(x, z, a, b, c, d, m):
    box(x + a, x + b, -.045, .0, z + c, z + d, m, .008); n = int((d - c - .16) / .075)
    for i in range(n): zz = z + c + .09 + i * .075; o = box(x + a + .05, x + b - .05, -.062, -.03, zz, zz + .045, m, 0)
def floreira(x, z, a, b, c, m):
    box(x + a, x + b, -.24, -.02, z + c, z + c + .17, m)
    for i in range(int((b - a) / .085)):
        xx = x + a + .06 + i * .085; bola(xx, -.14 + R.uniform(-.05, .05), z + c + .22, .085, mat(R.choice(['3f7a35', '56923f', '2f6430']), 'liso'))
        if R.random() < .6: bola(xx, -.21, z + c + .27 + R.uniform(-.03, .05), .036, mat(R.choice(['e0394b', 'f2a5bd', 'f5c945', 'ffffff']), 'liso'))
def arcond(x, z, a, c): box(x + a, x + a + .72, -.28, 0, z + c, z + c + .5, mat('d9dbd8', 'liso')); [box(x + a + .06, x + a + .5, -.292, -.27, z + c + .08 + i * .05, z + c + .1 + i * .05, mat('7d8285', 'liso'), 0) for i in range(7)]
def faixa(x, z, h, m, p=.1, z0=0): box(x, x + C, -p, .02, z + z0, z + z0 + h, m, 0)
def toldo(x, z, a, b, c, c1, c2):
    n = 9
    for i in range(n):
        xa, xb = x + a + (b - a) * i / n, x + a + (b - a) * (i + 1) / n; m = mat(c1 if i % 2 == 0 else c2, 'liso'); me = bpy.data.meshes.new('t'); me.from_pydata([(xa, 0, z + c + .5), (xb, 0, z + c + .5), (xb, -.75, z + c + .1), (xa, -.75, z + c + .1), (xb, -.75, z + c - .08), (xa, -.75, z + c - .08)], [], [(0, 1, 2, 3), (3, 2, 4, 5)]); me.materials.append(m); o = bpy.data.objects.new('t', me); sc.collection.objects.link(o)
def loja(x, z, par, nome, corn, cort, esq, tipo):
    v = (.22, C - .22, .42, 2.38); parede(x, z, v, par); comodo(x, z, v, 'd8c7a4'); box(x + .1, x + C - .1, 1.12, 1.16, z + .3, z + 2.5, mat('e6d3ab', 'vitrine'), 0); m = mat(esq, 'metal')
    for k in range(3):                                                             # prateleiras com produtos na vitrine
        zz = z + .55 + k * .55; box(x + .35, x + C - .35, .75, 1.1, zz, zz + .04, mat('7a5636', 'vitrine'), 0); xx = x + .4
        while xx < x + C - .5:
            w = R.uniform(.09, .2); h = R.uniform(.14, .38); cr = {'pao': ['c98a45', 'e0b26a', '9c5f2c'], 'livro': ['a33b32', '2f5f86', '3f7350', 'd8a83c', 'e8e0d0'], 'cafe': ['5a3a26', 'e8dcc8', 'b0703a'], 'flor': ['e0394b', 'f2a5bd', 'f5c945', '56923f'], 'roupa': ['2f4b73', 'd05c4a', 'e9e4da', '3b3b44'], 'tec': ['222a33', '3f8fd0', 'd7dde2'], 'fruta': ['e2762c', '6ea03a', 'c9302c', 'f0c23a'], 'farm': ['ffffff', '2f9a6a', 'd6e6ee', 'd23c3c']}[tipo]
            box(xx, xx + w * .85, .72, .95, zz + .04, zz + .04 + h, mat(R.choice(cr), 'vitrine'), 0); xx += w + .02
    esquadria(x, z, v, m, 3, 1, .06, .06, .28); box(x + .12, x + C - .12, -.05, .05, z + .02, z + .42, mat(cort, 'madeira')); box(x + .12, x + C - .12, -.12, .02, z + 2.5, z + 3.05, mat(corn, 'liso')); texto(nome, x + C / 2, -.14, z + 2.775, .36, mat('fff6e0', 'luz', 1.0), C - .7); toldo(x, z, .15, C - .15, 1.98, cort, 'f4efe4') if tipo in ('pao', 'cafe', 'flor', 'fruta') else None
def entrada(x, z, par, porta, det, num):
    v = (.75, C - .75, .06, 2.45); parede(x, z, v, par); comodo(x, z, v, 'd9c8a8'); esquadria(x, z, v, mat(porta, 'metal'), 2, 1, .09, .08, .8); moldura(x, z, v, mat(det, 'pedra'), .2, .1, False, True); box(x + .2, x + C - .2, -.7, 0, z + 2.72, z + 2.82, mat(det, 'liso')); [bola(x + a, -.12, z + 1.95, .1, mat('ffe2ad', 'luz', 3)) for a in (.36, C - .36)]; box(x + .45, x + C - .45, -.09, .02, z + 2.86, z + 3.14, mat('22282d', 'liso')); texto(num, x + C / 2, -.105, z + 3.0, .2, mat('f3dfae', 'luz', .9), 2.0); [box(x + C / 2 + s * .07 - .015, x + C / 2 + s * .07 + .015, .0, .05, z + .9, z + 1.5, mat('d4b25e', 'metal'), .004) for s in (-1, 1)]
    box(x + .5, x + C - .5, -.35, .02, z, z + .06, mat('8d8a84', 'pedra'))
# ---- estilos: (parede, tipo, detalhe, esquadria, cortinas)
E = [
 dict(n='Art déco', p=('ecd9b0', 'reboco'), d='fbf3df', e='4d6f61', v='3f7a68', loja=('PADARIA', '7a3b22', 'b8432f', 'pao'), num='ED. AURORA'),
 dict(n='Vidro', p=('3c4a58', 'metal'), d='cfd6da', e='2b333b', v=None, loja=('TECH HRYZ', '16202b', '2b333b', 'tec'), num='HRYZ TOWER'),
 dict(n='Tijolo', p=('a4563b', 'tijolo'), d='d8c9ae', e='22282b', v=None, loja=('LIVRARIA', '1f3d36', '1f3d36', 'livro'), num='LOFT 48'),
 dict(n='Branco e madeira', p=('f1efe8', 'reboco'), d='b07a48', e='33383b', v=None, loja=('CAFÉ', '2c2320', '2f6d57', 'cafe'), num='VILA MAR'),
 dict(n='Colonial azul', p=('5f9cc4', 'reboco'), d='fffaf0', e='f7f4ea', v='1f4f86', loja=('FLORES', 'a83a62', 'd2688c', 'flor'), num='SOLAR'),
 dict(n='Concreto', p=('b7b4ac', 'concreto'), d='8e8b84', e='2c2f31', v=None, loja=('MODA', '1e1e22', '1e1e22', 'roupa'), num='ED. BRASIL'),
 dict(n='Terracota', p=('d98155', 'reboco'), d='f6e3c4', e='6b3f2a', v='7c4a30', loja=('FEIRA', '3f6b2c', '4f8a36', 'fruta'), num='TERRAÇO'),
 dict(n='Pedra clara', p=('cfc3ab', 'pedra'), d='ece4d2', e='3a4654', v=None, loja=('FARMÁCIA', '1d6b4b', 'e9efe9', 'farm'), num='ED. HRYZ'),
]
def linha(i):
    e = E[i]; z = (7 - i) * C; P = mat(*e['p']); D = mat(e['d'], 'reboco' if i not in (3,) else 'madeira'); S = mat(e['e'], 'metal' if i in (1, 2, 3, 5, 7) else 'liso'); V = mat(e['v'], 'liso') if e['v'] else None; X = lambda c: c * C
    cort = ['f3ead8', 'd9c7a6', '8fa7b5', 'c98f7a']
    for c in range(3):
        x = X(c); cc = cort[(c + i) % 4] if c != 1 or R.random() < .5 else None
        if i in (0, 4, 6):
            v = (.95, 2.25, .85, 2.55); parede(x, z, v, P); comodo(x, z, v, None, cort[(c + i) % 4]); esquadria(x, z, v, S, 2, 2 if i != 6 else 1); moldura(x, z, v, D, .13, .07, True, i != 6); 
            aberta = c != 2; w = .5
            if aberta: veneziana(x, z, .95 - .15 - w, .80, .85, 2.55, V); veneziana(x, z, 2.40, 2.40 + w, .85, 2.55, V)
            else: veneziana(x, z, .95, 1.6, .85, 2.55, V); veneziana(x, z, 1.6, 2.25, .85, 2.55, V)
            if c == 0: floreira(x, z, .9, 2.3, .62, mat('8a4b2e', 'liso'))
            if c == 1 and i == 6: arcond(x, z, .15, .15)
            if i == 0: faixa(x, z, .1, D, .07); faixa(x, z, .05, D, .05, .16)
            if i == 4: faixa(x, z, .14, D, .1); [box(x + a, x + a + .16, -.08, 0, z, z + C, D) for a in ((-.08,) if c == 0 else ())]
            if i == 6: faixa(x, z, .16, D, .06)
        elif i == 1:
            v = (.03, C - .03, .06, C - .5); parede(x, z, v, P); comodo(x, z, v, ['8ea0ad', 'a9a08c', '7f8f9b'][c], None); esquadria(x, z, v, S, 3 if c != 1 else 2, 1, .06, .02, 1.75); box(x, x + C, -.02, .1, z + C - .5, z + C, mat('55697a', 'metal')); box(x - .04, x + .04, -.16, .02, z, z + C, mat('cfd6da', 'metal')); faixa(x, z, .05, mat('cfd6da', 'metal'), .16, C - .06)
        elif i == 2:
            v = (.45, C - .45, .7, 2.7); parede(x, z, v, P); comodo(x, z, v, 'b58f6d', cc); esquadria(x, z, v, S, 4, 3, .045); box(x + .3, x + C - .3, -.05, .05, z + 2.7, z + 2.95, mat('8f4a33', 'tijolo')); box(x + .32, x + C - .32, -.14, .08, z + .6, z + .7, D); faixa(x, z, .12, D, .07)
            if c == 2: arcond(x, z, .5, .05)
            if c == 0: floreira(x, z, .5, 2.7, .7, mat('2c3134', 'liso'))
        elif i == 3:
            v = (.35, 2.05, .35, 2.75) if c != 1 else (.35, 2.85, 1.0, 2.75); parede(x, z, v, P); comodo(x, z, v, None, cc); esquadria(x, z, v, S, 2 if c != 1 else 3); a = 2.2
            if c != 1: [box(x + a + k * .11, x + a + k * .11 + .07, -.07, 0, z + .12, z + C - .12, D, .008) for k in range(8)]
            else: floreira(x, z, .35, 2.85, .8, mat('b07a48', 'madeira'))
            faixa(x, z, .12, mat('d5d2c8', 'reboco'), .16)
        elif i == 5:
            v = (.3, C - .3, .95, 2.65); parede(x, z, v, P); comodo(x, z, v, None, cc); esquadria(x, z, v, S, 3 if c else 2); [box(x + a, x + a + .16, -.42, 0, z, z + C, P, .01) for a in (0, C - .16)]; box(x + .16, x + C - .16, -.42, 0, z + 2.75, z + 2.9, P, .01); faixa(x, z, .3, mat('9d9a92', 'concreto'), .1)
            if c == 1: floreira(x, z, .3, 2.9, .72, P)
        else:
            v = (.65, C - .65, .7, 2.65); parede(x, z, v, P); comodo(x, z, v, None, cc); esquadria(x, z, v, S, 2, 2); moldura(x, z, v, mat('ece4d2', 'reboco'), .16, .09, True, c != 1); faixa(x, z, .16, mat('ece4d2', 'reboco'), .11)
            if c == 2: [box(x + .6 + k * .1, x + .625 + k * .1, -.24, -.21, z + .7, z + 1.45, S, 0) for k in range(21)]; box(x + .55, x + C - .55, -.26, -.19, z + 1.45, z + 1.5, S); box(x + .55, x + C - .55, -.28, 0, z + .62, z + .7, D)
    x = X(3); v = (.35, C - .35, .05, 2.6); parede(x, z, v, P); comodo(x, z, v, None, cort[i % 4]); esquadria(x, z, v, S, 3 if i in (1, 3, 5) else 4, 1, .06)
    if i in (0, 4, 6, 7): moldura(x, z, v, D if i != 7 else mat('ece4d2', 'reboco'), .13, .07, False, True)
    x = X(4); parede(x, z, None, P); faixa(x, z, {0: .1, 1: .06, 2: .12, 3: .12, 4: .14, 5: .3, 6: .16, 7: .16}[i], {1: mat('cfd6da', 'metal'), 3: mat('d5d2c8', 'reboco'), 5: mat('9d9a92', 'concreto'), 7: mat('ece4d2', 'reboco')}.get(i, D), .07)
    if i in (0, 5, 7): box(x + 1.55, x + 1.63, -.09, 0, z, z + C, mat('8d9090', 'metal'))
    nm, cn, ct, tp = e['loja']; loja(X(5), z, P if i != 1 else mat('27313a', 'metal'), nm, cn, ct, e['e'], tp); entrada(X(6), z, P, {0: '3b5a50', 4: '1f4f86', 6: '6b3f2a'}.get(i, '2b3136'), e['d'] if i not in (3,) else 'd5d2c8', e['num'])
    x = X(7); parede(x, z, None, P); DD = {1: mat('cfd6da', 'metal'), 5: mat('9d9a92', 'concreto'), 7: mat('ece4d2', 'reboco')}.get(i, D)
    faixa(x, z, .22, DD, .22, C - .22); faixa(x, z, .12, DD, .14, C - .42); faixa(x, z, .1, DD, .08, 1.3)
    if i in (0, 4, 6, 7, 2): [box(x + .1 + k * .4, x + .3 + k * .4, -.16, 0, z + C - .75, z + C - .42, DD) for k in range(8)]
    if i == 0: [box(x + 1.1 + k * .2, x + 1.2 + k * .2, -.06, 0, z + 1.6, z + 2.2 + .12 * (2 - abs(k - 2)), DD) for k in range(5)]
for i in range(l0, l1 + 1): linha(i)
# ---- luz: céu difuso e um sol alto e largo (as sombras ficam curtas, só embaixo dos peitoris); o sol de verdade é o do jogo
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1) if LUZ else (.93, .96, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0 if LUZ else .92
if not LUZ: s = bpy.data.lights.new('s', 'SUN'); s.energy = 1.15; s.angle = .7; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(38), 0, 0); sc.collection.objects.link(o)
n = l1 - l0 + 1; cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 8 * C; co = bpy.data.objects.new('c', cam); co.location = (4 * C, -30, (7 - l1) * C + n * C / 2); co.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = 4 if LUZ else AM; sc.cycles.use_denoising = not LUZ; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 6; sc.render.resolution_x = PX; sc.render.resolution_y = PX * n // 8; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.filepath = A[0]
bpy.ops.render.render(write_still=True)
