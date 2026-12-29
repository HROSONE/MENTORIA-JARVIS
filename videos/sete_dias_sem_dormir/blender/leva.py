"""Leva uma cena montada no Blender (cenas_*.py) para o Three.js: o quarto parado vira um .glb e tudo o que se mexe vira um arquivo por quadro.
uso: blender -b --python leva.py -- cena pasta de ate [passo]
  quarto.glb        quarto como está nesta cena (sem ator)
  ator.json/.bin    malhas do ator: triângulos, uv e tamanho (parte fixa)
  fios.bin          cabelo, sobrancelha e cílios (pontos no espaço da cabeça)
  q00000.bin        posições (float16) + normais (int8) de cada malha do ator
  mov.json          por quadro: câmera, luzes, exposição, matriz dos objetos que se mexem, traços do relógio, cabeça"""
import bpy, math, sys, os, json, time, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import estudio as E
a = sys.argv[sys.argv.index('--') + 1:]; nome, sai, de, ate = a[0], a[1], int(a[2]), int(a[3]); passo = int(a[4]) if len(a) > 4 else 1; DIV = int(os.environ.get('DIV', 1)); os.makedirs(sai, exist_ok=True); D = bpy.data
E.carrega(); f, n = E.CENAS[nome]; f(os.environ.get('CACHE', '/tmp/cache')); s = bpy.context.scene; ate = min(ate, n - 1)
def calca_lisa(o):
    """frente da calça esticada entre as coxas, como pano de verdade: sentado, a malha fazia um volume ali"""
    import numpy as np
    arm = o.find_armature()
    if not arm or 'thigh_l' not in arm.data.bones: return
    h = lambda b: np.array(arm.matrix_world @ arm.data.bones[b].head_local); m = (h('thigh_l') + h('thigh_r')) / 2; e = h('thigh_l') - h('thigh_r'); e /= np.linalg.norm(e); g = o.vertex_groups.new(name='liso')
    for v in o.data.vertices:
        d = np.array(o.matrix_world @ v.co) - m; k = max(0, min(1, (.095 - abs(d @ e)) / .045)) * max(0, min(1, (.17 - abs(d[2] + .02)) / .06))
        if k > 0: g.add([v.index], float(k), 'REPLACE')
    x = o.modifiers.new('liso', 'SMOOTH'); x.factor, x.iterations, x.vertex_group = .5, 40, 'liso'; i = max(j for j, y in enumerate(o.modifiers) if y.type != 'SUBSURF' and y.name != 'liso'); o.modifiers.move(len(o.modifiers) - 1, i + 1)
[calca_lisa(o) for o in D.objects if o.type == 'MESH' and o.name.startswith('calca') and not o.get('sem_liso')]
MALHAS = [m for m in ('corpo', 'camiseta', 'calca', 'sapatos', 'dentes', 'lingua', 'mucosa', 'olhoD_g', 'olhoD_c', 'olhoE_g', 'olhoE_c', 'olhoD_f', 'olhoE_f') if m in D.objects]; MENINO = 'corpo' in D.objects; VIVAS = [o.name for o in D.objects if o.type == 'MESH' and o.get('viva')]; BASE = len(MALHAS); MALHAS += VIVAS; FIOS = dict(cabelo=(1, 6), sobrancelha=(1, 5), cilio=(1, 6)) if MENINO else {}; ATOR = set(MALHAS) | set(FIOS) | {'penugem', 'esqueleto', 'colisor', 'mira', 'olhoD_piv', 'olhoE_piv'}
uvc = np.fromfile((bpy.context.scene.get('ator_tex') or AQUI + '/../three/ator') + '/camiseta_uv.bin', np.float32).reshape(-1, 2); me = D.objects['camiseta'].data if MENINO else None
if MENINO and 'UV' not in me.uv_layers and len(me.loops) == len(uvc): me.uv_layers.new(name='UV').data.foreach_set('uv', uvc.ravel())
for m in MALHAS[:BASE]:
    for x in D.objects[m].modifiers:
        if x.type == 'SUBSURF': x.levels = 1 if m in ('corpo', 'calca', 'camiseta') else 0
        x.show_viewport = x.show_render
import bmesh
if MENINO: bm_ = bmesh.new(); bm_.from_mesh(D.objects['corpo'].data); n_ = len(bm_.verts); bmesh.ops.remove_doubles(bm_, verts=bm_.verts[:], dist=1e-6); print('SOLDA', n_, '->', len(bm_.verts)); bm_.to_mesh(D.objects['corpo'].data); bm_.free()          # a pele tem pontos repetidos na emenda da textura: sem soldar, a suavização abre fenda (pulso). Soldar na malha, não por modificador: o modificador solda pontos diferentes quando o olho fecha
def malha(o, dg):
    e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); return e, m
def pega(m, k, n, t=np.float32): v = np.empty(n, t); return v
T0 = time.time(); s.frame_set(de); dg = bpy.context.evaluated_depsgraph_get(); info, bruto, MAPA = [], [], {}; pos = 0
for nm in MALHAS:
    e, m = malha(D.objects[nm], dg); L = len(m.loops); vi = np.empty(L, np.int32); m.loops.foreach_get('vertex_index', vi); uv = np.zeros(L * 2, np.float32)
    if m.uv_layers: m.uv_layers.active.data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2); ch = np.concatenate([vi[:, None].astype(np.int64), np.round(uv * 8192).astype(np.int64)], 1); _, prim, inv = np.unique(ch, axis=0, return_index=True, return_inverse=True); tri = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('loops', tri); ind = inv.ravel()[tri].astype(np.uint32); MAPA[nm] = vi[prim]
    U = uv[prim].astype(np.float32); info.append(dict(nome=nm, v=len(prim), i=len(ind), oi=pos, ou=pos + ind.nbytes, **({'viva': 1, 'fonte': D.objects[nm].get('fonte', ''), 'malha': D.objects[nm].get('malha', ''), 'cor': list(D.objects[nm].get('cor', (1, 1, 1)))} if nm in VIVAS else {}))); bruto += [ind.tobytes(), U.tobytes()]; pos += ind.nbytes + U.nbytes; e.to_mesh_clear()
def sombra_cabelo(V, N):
    """quanto cabelo existe logo acima de cada ponto da pele (0..1): contagem em cubinhos de 4 mm, espalhada"""
    o = D.objects['cabelo']; c = o.data; P = np.empty(len(c.points) * 3, np.float32); c.attributes['position'].data.foreach_get('vector', P); M = np.array(o.evaluated_get(dg).matrix_world); P = P.reshape(-1, 3)[::3] @ M[:3, :3].T + M[:3, 3]; lo = P.min(0) - .03; n = (np.ceil((P.max(0) + .03 - lo) / .004)).astype(int); G = np.zeros(n, np.float32); np.add.at(G, tuple(((P - lo) / .004).astype(int).T), 1)
    for _ in range(5):
        for ax in range(3): G = (np.roll(G, 1, ax) + G + np.roll(G, -1, ax)) / 3
    s_ = np.zeros(len(V), np.float32)
    for d in (.003, .007): k = ((V + N * d - lo) / .004).astype(int); ok = ((k >= 0) & (k < n)).all(1); s_[ok] = np.maximum(s_[ok], G[tuple(k[ok].T)])
    return np.clip(s_ / 9.0, 0, 1)
if MENINO: e, m = malha(D.objects['corpo'], dg); V = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', V); N = np.empty_like(V); m.vertex_normals.foreach_get('vector', N); W = np.array(e.matrix_world); sc = sombra_cabelo(V.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3], N.reshape(-1, 3) @ np.linalg.inv(W[:3, :3]))[MAPA['corpo']].astype(np.float32); e.to_mesh_clear(); info[0]['os'] = pos; bruto.append(sc.tobytes()); pos += sc.nbytes
open(sai + '/ator.bin', 'wb').write(b''.join(bruto)); arm = D.objects.get('esqueleto') if MENINO else None; fb, fi, p0 = [], [], 0
def limita_olhar(lado=28, cima=9, baixo=24):
    """o olho de verdade gira pouco: sem limite, um alvo alto ou atrás some com a íris e sobra só o branco"""
    m = D.objects.get('mira'); arm = next((o for o in D.objects if o.type == 'ARMATURE' and 'head' in o.pose.bones and o.data.bones), None); pv = D.objects.get('olhoE_piv'); pd = D.objects.get('olhoD_piv')
    if not (m and pv and pd): return
    arm = pv.parent; dg = bpy.context.evaluated_depsgraph_get(); ae = arm.evaluated_get(dg); H = (ae.matrix_world @ ae.pose.bones['head'].matrix @ arm.data.bones['head'].matrix_local.inverted()).to_3x3().normalized(); c = (pv.evaluated_get(dg).matrix_world.translation + pd.evaluated_get(dg).matrix_world.translation) / 2; v = m.evaluated_get(dg).matrix_world.translation - c; d = max(v.length, .25); l = (H.inverted() @ v) / max(v.length, 1e-6)
    g = math.degrees(math.atan2(l.x, -l.y)); e = math.degrees(math.asin(max(-1, min(1, l.z)))); q_ = math.hypot(g / lado, e / (cima if e > 0 else baixo)); k_ = 1 if q_ < .7 else (.7 + .3 * math.tanh((q_ - .7) / .3)) / q_; g2, e2 = g * k_, e * k_; kb = D.objects['corpo'].data.shape_keys; fe = max([kb.key_blocks[k].value for k in ('eye-left-closure', 'eye-right-closure') if k in kb.key_blocks] or [0]) if kb else 0; e2 = min(e2, 9 - 34 * fe)                       # pálpebra caindo: o olho desce junto, senão sobra só o branco
    if abs(g - g2) + abs(e - e2) < .05: return
    a, b = math.radians(g2), math.radians(e2); m.location = c + H @ type(c)((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))) * d; bpy.context.view_layer.update()
def fio(nm, pula, np_, cab):
    o = D.objects[nm]; c = o.data; P = np.empty(len(c.points) * 3, np.float32); c.attributes['position'].data.foreach_get('vector', P); R = np.empty(len(c.points), np.float32); c.attributes['radius'].data.foreach_get('value', R); k = len(c.points) // len(c.curves); P = P.reshape(-1, k, 3)[::pula]; R = R.reshape(-1, k)[::pula]
    M = np.linalg.inv(cab) @ np.array(o.evaluated_get(dg).matrix_world); w = np.linspace(0, k - 1, np_); i0 = np.floor(w).astype(int).clip(0, k - 2); g = (w - i0)[None, :, None]; Q = P[:, i0] * (1 - g) + P[:, i0 + 1] * g; Rq = R[:, i0] * (1 - g[..., 0]) + R[:, i0 + 1] * g[..., 0]; Q = Q @ M[:3, :3].T + M[:3, 3]
    return np.concatenate([Q, Rq[..., None]], 2).astype(np.float32)
cab0 = np.array(arm.matrix_world @ arm.pose.bones['head'].matrix) if MENINO else np.eye(4)
for nm, (pula, np_) in FIOS.items():
    if MENINO and nm == 'cabelo': _c = D.objects[nm].data; _k = len(_c.points) // len(_c.curves); np_ = _k if _k > 20 else np_                    # fio comprido (rabo de cavalo) precisa de todos os pontos, senão corta caminho por dentro da cabeça
    A = fio(nm, pula, np_, cab0); fb.append(A.tobytes()); fi.append(dict(nome=nm, fios=A.shape[0], pontos=np_, o=p0)); p0 += A.nbytes
def no_osso(o):
    """peça presa a um osso (capacete, garrafa): o esqueleto sai da cena antes do .glb, então o lugar dela vai também no primeiro quadro"""
    while o: 
        if o.parent_type == 'BONE': return True
        o = o.parent
    return False
open(sai + '/fios.bin', 'wb').write(b''.join(fb)); mov = {}; ant = {}; OBJ = [o for o in D.objects if o.type in ('MESH', 'CURVE') and o.name not in ATOR and not o.get('viva')]
# DIV=2: 60 quadros por segundo de verdade (a cena continua escrita em 30; os quadros saem numerados de 0 a 2n-1)
for q in ([int(x) for x in os.environ['QUADROS'].split(',')] if os.environ.get('QUADROS') else range(de * DIV, (ate + 1) * DIV if DIV > 1 else ate + 1, passo)):
    s.frame_set(q // DIV, subframe=q % DIV / DIV); limita_olhar(); dg = bpy.context.evaluated_depsgraph_get(); E.expoe(s, q / DIV); b = []
    for nm in MALHAS:
        o = D.objects[nm]; e, m = malha(o, dg); V = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', V); N = np.empty(len(m.vertices) * 3, np.float32); m.vertex_normals.foreach_get('vector', N); W = np.array(e.matrix_world); V = V.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; N = N.reshape(-1, 3) @ np.linalg.inv(W[:3, :3]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; k = MAPA[nm]; b += [V[k].astype(np.float32).tobytes(), np.concatenate([N[k] * 127, np.zeros((len(k), 1))], 1).round().astype(np.int8).tobytes()]; e.to_mesh_clear()
    cq = np.array(arm.matrix_world @ arm.pose.bones['head'].matrix) if MENINO else np.eye(4); b += [fio(nm, *FIOS[nm], cq).tobytes() for nm in ('sobrancelha', 'cilio') if MENINO]           # acompanham a piscada e a testa
    open(f'{sai}/q{q:05d}.bin', 'wb').write(b''.join(b)); cm = s.camera; r = dict(cam=[list(l) for l in cm.matrix_world], lente=cm.data.lens, sensor=cm.data.sensor_width, foco=cm.data.dof.focus_distance, f=cm.data.dof.aperture_fstop, expo=s.view_settings.exposure, cabeca=cq.tolist(), cansaco=D.objects['corpo'].get('cansaco', 0) if MENINO else 0, luz={}, obj={}, led={}, some=[])
    for o in D.objects:
        if o.type == 'LIGHT' and not o.hide_render: r['luz'][o.name] = dict(t=o.data.type, w=o.data.energy, cor=list(o.data.color), m=[list(l) for l in o.matrix_world], a=getattr(o.data, 'size', 0), b=getattr(o.data, 'size_y', 0) if getattr(o.data, 'shape', '') in ('RECTANGLE', 'ELLIPSE') else 0, raio=getattr(o.data, 'shadow_soft_size', .026), cone=getattr(o.data, 'spot_size', 2.6), borda=getattr(o.data, 'spot_blend', .6), reflete=int(o.visible_glossy))
        if o.name.startswith('led_') or (o.name.startswith('tela_') and 'on' in o): r['led'][o.name] = float(o.evaluated_get(dg).get('on', 0))
    for o in OBJ:
        w = [round(x, 5) for l in o.evaluated_get(dg).matrix_world for x in l]
        if ant.get(o.name) != w: ant[o.name] = w; (q > de * DIV or no_osso(o)) and r['obj'].__setitem__(o.name, w)
        if o.hide_render: r['some'].append(o.name)
    if s.world and s.world.node_tree:                                                          # céu: imagem, força, cor e giro (quarto.ceu)
        nt = s.world.node_tree; mt = next((x for x in nt.nodes if x.type == 'MATH'), None); mx = next((x for x in nt.nodes if x.type == 'MIX'), None); mp = next((x for x in nt.nodes if x.type == 'MAPPING'), None); im = next((x.image for x in nt.nodes if x.type == 'TEX_ENVIRONMENT' and x.image), None)
        if mt and mx and mp: r['ceu'] = dict(forca=mt.inputs[2].default_value, cor=list(mx.inputs[7].default_value)[:3], giro=mp.inputs['Rotation'].default_value[2] * 57.29578, img=bpy.path.abspath(im.filepath) if im else '')
    fo = D.materials.get('led') and D.materials['led'].node_tree.nodes.get('forca'); kb = {k.name: k.value for k in D.objects['corpo'].data.shape_keys.key_blocks} if MENINO else {}; v = lambda *n: sum(kb.get(x, 0) for x in n) / len(n); sobe, desce = max(v('eyebrows-left-up', 'eyebrows-right-up'), .85 * v('eyebrows-left-inner-up', 'eyebrows-right-inner-up')), v('eyebrows-left-down', 'eyebrows-right-down')
    r['rugas'] = [min(1.2, sobe + .25 * kb.get('dia3', 0) + .2 * kb.get('dia7', 0)), min(1.2, desce + .45 * v('eyebrows-left-inner-up', 'eyebrows-right-inner-up') + .8 * kb.get('nariz-franze', 0)), min(1.2, .9 * kb.get('bochecha', 0) + .6 * v('eye-left-slit', 'eye-right-slit') + .5 * kb.get('mouth-corner-puller', 0) + .35 * kb.get('dia1', 0)), min(1.2, .9 * kb.get('mouth-corner-puller', 0) + .7 * kb.get('dia1', 0) + .4 * kb.get('bochecha', 0) + .7 * kb.get('nariz-franze', 0) + .3 * kb.get('dia7', 0))]      # testa, entre as sobrancelhas, canto do olho, lado da boca
    if s.get('ruga_lado') is not None: r['rugas'][3] = s['ruga_lado']                                  # 4º canal das rugas usado como textura própria (rosto velho de um lado só)
    r['led_forca'] = fo.inputs[1].default_value if fo else 2.4
    mov[q] = r
if getattr(E, 'FUMACA', None): open(sai + '/fumaca.raio', 'wb').write(E.FUMACA)                       # fumaça com volume (biblioteca3d/raio/fumaca.h)
json.dump(dict(ator_tex=bpy.context.scene.get('ator_tex', ''), ajuste=list(E.AJUSTE), camisa=D.objects['camiseta'].get('camisa', '') if MENINO else '', calca=D.objects['calca'].get('tex', '') if MENINO else '', sapatos=D.objects['sapatos'].get('tex', '') if MENINO else '', cena=nome, fps=E.FPS * DIV, malhas=info, fios=fi, quadros=mov), open(sai + '/mov.json', 'w')); print('QUADROS', len(mov), round(time.time() - T0, 1), 's', [(i['nome'], i['v']) for i in info], flush=True)
s.frame_set(de)
for nm in VIVAS:                                                                              # o material da malha viva vai num triângulo de recado, que o prepara.py joga fora
    o = D.objects[nm]
    if not o.get('fonte'): me = D.meshes.new('MATG_' + nm); me.from_pydata([(0, 0, 0), (.001, 0, 0), (0, .001, 0)], [], [(0, 1, 2)]); me.uv_layers.new(name='UV'); me.materials.append(o.data.materials[0] if o.data.materials else None); x = D.objects.new('MATG_' + nm, me); s.collection.objects.link(x)
for o in list(D.objects):
    if o.name in ATOR or o.get('viva') or o.type in ('LIGHT', 'CAMERA', 'ARMATURE'): D.objects.remove(o, do_unlink=True)
for o in D.objects: o.hide_viewport = False
for o in D.objects:
    if o.type == 'MESH' and not o.name.startswith(('led', 'presenca')): o['n'] = o.name
bpy.ops.export_scene.gltf(filepath=sai + '/quarto.glb', export_format='GLB', export_image_format='AUTO' if any(m.get('recorte') for m in D.materials) else 'JPEG', export_jpeg_quality=90, export_apply=True, export_lights=False, export_cameras=False, export_animations=False, export_current_frame=True, export_extras=True); print('EXPORTOU', os.path.getsize(sai + '/quarto.glb') // 1024, 'KB', round(time.time() - T0, 1), 's')
