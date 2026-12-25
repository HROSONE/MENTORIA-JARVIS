"""Outros lugares do filme (fora do quarto): peças para montar um cenário novo do zero e gente figurante.
Gente de cena real (laboratório, 1963) aparece sempre de costas, em silhueta ou só as mãos: nenhum rosto parecido com o de pessoas reais."""
import bpy, math, os, json, struct, random, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, atuar
D = bpy.data; PH = q.BIB + '/polyhaven/'; TEX = E.AQUI + '/tex/'
def novo(cubinho=.10, neblina=0.0, cor_neblina=(0, 0, 0), ceu=None, forca=.0, cor=(1, 1, 1), giro=0, sol=0, sol_cor=(1, .86, .68), sol_dir=(-1, .55, -.62)):
    """cena vazia. cubinho = tamanho (m) da luz guardada; neblina = quanto some por metro (.03 = fraca, .12 = grossa)"""
    bpy.app.handlers.frame_change_pre.clear(); bpy.ops.wm.read_factory_settings(use_empty=True); q.PASTA.clear(); q.PAI[0] = None; q.ATUAL[0] = 'cena'; s = bpy.context.scene; s.render.fps = E.FPS; E.AJUSTE[:] = [cubinho, 0, neblina, *cor_neblina, .55]; E.EXPO[:] = []; E.CORTES[:] = []; E.PISCAS[:] = []
    s.view_settings.view_transform = 'AgX'; q.ceu(PH + f"hdri/{ceu or 'kloofendal_misty_morning_puresky'}_2k.hdr", forca, math.radians(giro), cor=cor, sol=sol, sol_cor=sol_cor, sol_dir=sol_dir); return s
def por_quadro(f):
    """f(quadro) roda toda vez que o quadro muda: para malha que deforma por conta (gorila, tela que entorta)"""
    def h(sc, dg=None): f(sc.frame_current)
    bpy.app.handlers.frame_change_pre.append(h)
def tx(id_, escala=1.0, nome=None, rug=.7, relevo=.8, cor=(200, 200, 200), **k):
    d = PH + f'textura/{id_}/'; f = {t: d + x for x in os.listdir(d) for t in ('diff', 'nor_gl', 'rough') if f'_{t}_' in x and x.endswith('.jpg')}; return q.mat(nome or id_, cor, rug, tex=f.get('diff'), normal=f.get('nor_gl'), trugo=f.get('rough'), escala=escala, relevo=relevo, **k)
def cor(nome, c, rug=.5, metal=0, **k): return q.mat(nome, c, rug, metal, **k)
def foto(nome, arq, rug=.6, spec=.3):
    """material com uma imagem inteira na peça (UV 0..1): papel, capa, foto, mapa"""
    m = D.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = q.img(arq if os.path.isabs(arq) else TEX + arq); nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rug; b.inputs['Specular IOR Level'].default_value = spec; return m
def tela(nome, arq=None, forca=2.0, cor=(255, 255, 255)):
    """coisa que brilha sozinha (tela, lâmpada, janela acesa). O nome do material tem que começar com tela_ ou luz_; a peça tela_* com a propriedade 'on' pode piscar"""
    m = D.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Strength'].default_value = forca
    if arq: t = nt.nodes.new('ShaderNodeTexImage'); t.image = q.img(arq if os.path.isabs(arq) else TEX + arq); nt.links.new(t.outputs[0], b.inputs['Emission Color'])
    else: b.inputs['Emission Color'].default_value = q.lin(cor)
    return m
def quadro(nome, larg, alt, m, loc=(0, 0, 0), rot=(0, 0, 0), curva=0.0, n=1):
    """folha em pé no plano XZ olhando para -Y, UV 0..1; curva = barriga para a frente (m)"""
    V, F, U = [], [], []; n = max(n, 12 if curva else 1)
    for j in range(n + 1):
        for i in range(n + 1): u, v = i / n, j / n; V.append(((u - .5) * larg, -curva * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), (v - .5) * alt)); U.append((u, v))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1))
    me = D.meshes.new(nome); me.from_pydata(V, [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; o = q.obj(nome, me, m, liso=bool(curva)); o.location = loc; o.rotation_euler = [math.radians(x) for x in rot]; return o
def disco(nome, r, m, loc=(0, 0, 0), rot=(0, 0, 0), curva=0.0, seg=64, aneis=8):
    """disco no plano XZ olhando para -Y, UV 0..1 (tela redonda)"""
    V = [(0, -curva, 0)]; U = [(.5, .5)]; F = []; A = aneis
    for a in range(1, A + 1):
        for k in range(seg): t = 2 * math.pi * k / seg; x, z = math.cos(t) * a / A, math.sin(t) * a / A; V.append((x * r, -curva * (1 - (a / A) ** 2), z * r)); U.append((.5 + x / 2, .5 + z / 2))
    for k in range(seg): F.append((0, 1 + k, 1 + (k + 1) % seg))
    for a in range(1, A):
        for k in range(seg): p, g = 1 + (a - 1) * seg, 1 + a * seg; k2 = (k + 1) % seg; F.append((p + k, g + k, g + k2, p + k2))
    me = D.meshes.new(nome); me.from_pydata(V, [], F); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; o = q.obj(nome, me, m, liso=True); o.location = loc; o.rotation_euler = [math.radians(x) for x in rot]; return o
def modelo(id_, loc=(0, 0, 0), giro=0, escala=1.0, nome=None):
    """móvel ou objeto do Poly Haven (pés em z = 0 do arquivo); devolve o vazio que segura tudo"""
    d = PH + f'modelo/{id_}/'; a = set(D.objects); bpy.ops.import_scene.gltf(filepath=d + next(x for x in os.listdir(d) if x.endswith('.gltf'))); return junta(nome or id_, set(D.objects) - a, loc, giro, escala)
def junta(nome, novos, loc=(0, 0, 0), giro=0, escala=1.0):
    v = q.vazio(nome); bpy.context.view_layer.update()
    for o in novos:
        if o.parent not in novos: o.parent = v
    v.location = loc; v.rotation_euler = (0, 0, math.radians(giro)); v.scale = (escala,) * 3; return v
def luz(nome, tipo, loc, energia, cor=(1, 1, 1), alvo=None, tam=.5, tam_y=None, cone=60, borda=.5, raio=.03, reflete=True):
    L = D.lights.new(nome, dict(area='AREA', foco='SPOT', ponto='POINT', sol='SUN')[tipo]); L.energy = energia; L.color = cor
    if tipo == 'area':
        L.size = tam
        if tam_y: L.shape = 'RECTANGLE'; L.size_y = tam_y
    if tipo == 'foco': L.spot_size = math.radians(cone); L.spot_blend = borda
    if tipo in ('foco', 'ponto'): L.shadow_soft_size = raio
    o = D.objects.new(nome, L); q.colecao('luzes').objects.link(o); o.location = loc; o.visible_glossy = reflete; o.visible_camera = False
    if alvo is not None: o.rotation_euler = (Vector(alvo) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
def energia(o, chaves):
    for f, w in chaves: o.data.energy = w; o.data.keyframe_insert('energy', frame=f)
    for fc in o.data.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def liga(o, chaves, seco=True):
    """acende e apaga uma tela_*: chaves = [(quadro, brilho)]"""
    for f, v in chaves: o['on'] = float(v); o.keyframe_insert('["on"]', frame=f)
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if seco else 'LINEAR'
def some(o, chaves):
    """mostra (1) ou esconde (0) uma peça a partir do quadro"""
    for f, v in chaves: o.hide_render = not v; o.keyframe_insert('hide_render', frame=f)
def anima(o, f, loc=None, rot=None, esc=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = [math.radians(x) for x in rot]; o.keyframe_insert('rotation_euler', frame=f)
    if esc is not None: o.scale = (esc,) * 3 if isinstance(esc, (int, float)) else esc; o.keyframe_insert('scale', frame=f)
def linear(o):
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def sala(x0, x1, y0, y1, h, parede, chao, teto, abertas=(), barra=None, meia=None):
    """sala retangular com paredes grossas; abertas = lados sem parede ('x0','x1','y0','y1','teto'); meia = (altura, material) da parte de baixo pintada"""
    L, P, e = x1 - x0, y1 - y0, .12; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; q.caixa('chao', (cx, cy, -.05), (L + .3, P + .3, .1), chao, grao='y', bisel=0)
    if 'teto' not in abertas: q.caixa('teto', (cx, cy, h + .05), (L + .3, P + .3, .1), teto, bisel=0)
    for n, c, s in (('x0', (x0 - e / 2, cy, h / 2), (e, P + .3, h)), ('x1', (x1 + e / 2, cy, h / 2), (e, P + .3, h)), ('y0', (cx, y0 - e / 2, h / 2), (L + .3, e, h)), ('y1', (cx, y1 + e / 2, h / 2), (L + .3, e, h))):
        if n in abertas: continue
        g = 'y' if n[0] == 'x' else 'x'; q.caixa('parede_' + n, c, s, parede, grao=g, bisel=0)
        d = Vector((1, 0, 0)) if n == 'x0' else Vector((-1, 0, 0)) if n == 'x1' else Vector((0, 1, 0)) if n == 'y0' else Vector((0, -1, 0)); k = Vector(c) + d * (e / 2)
        if meia: q.caixa('meia_' + n, (k.x + d.x * .004, k.y + d.y * .004, meia[0] / 2), (.012, P, meia[0]) if n[0] == 'x' else (L, .012, meia[0]), meia[1], grao=g, bisel=0); q.caixa('friso_' + n, (k.x + d.x * .008, k.y + d.y * .008, meia[0]), (.022, P, .035) if n[0] == 'x' else (L, .022, .035), barra or meia[1], grao=g)
        if barra: q.caixa('rodape_' + n, (k.x + d.x * .012, k.y + d.y * .012, .05), (.022, P, .10) if n[0] == 'x' else (L, .022, .10), barra, grao=g)
class Gente(atuar.Ator):
    """figurante realista da biblioteca (.glb): mesmos comandos de pose do Henrizinho (tronco, cabeca, perna, braco, solto, dedos, gravar), sem pano simulado nem cabelo de fio"""
    N = 0
    def __init__(s, arq, pos=(0, 0, 0), giro=0, altura=None, cores={}, sem=()):
        f = E.PERS + f'/{arq}.glb'; a = set(D.objects); bpy.ops.import_scene.gltf(filepath=f, bone_heuristic='TEMPERANCE'); nv = [o for o in D.objects if o not in a]; s.arm = next(o for o in nv if o.type == 'ARMATURE'); k = Gente.N; Gente.N += 1; s.cena = bpy.context.scene; s.O = {}; s.vivo = atuar.Vivo(11 + k)
        J = json.loads((lambda b: b[20:20 + struct.unpack('<I', b[12:16])[0]])(open(f, 'rb').read())); nomes = [m['name'] for m in J['meshes']]
        for o in nv:
            if o.type != 'MESH': continue
            n = o.data.name.split('.')[0]; n = n if n in nomes else o.name.split('.')[0]
            if o.find_armature() is None or n not in nomes or n in sem: D.objects.remove(o, do_unlink=True); continue
            o.name = f'g{k}_{n}'; o['viva'] = 1; o['fonte'] = f; o['malha'] = n; s.O[n] = o
            if n in cores: o['cor'] = list(cores[n])
        s.arm.name = f'g{k}_esq'; r = s.arm
        while r.parent: r = r.parent
        for pb in s.arm.pose.bones: pb.rotation_mode = 'QUATERNION'
        if s.arm.animation_data: s.arm.animation_data_clear()
        bpy.context.view_layer.update(); bs = s.arm.data.bones; h0 = (s.arm.matrix_world @ bs['head'].tail_local).z; e = (altura / (h0 + .02)) if altura else 1.0
        r.matrix_world = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(math.radians(giro), 4, 'Z') @ Matrix.Scale(e, 4) @ r.matrix_world; s.giro = giro; bpy.context.view_layer.update()
        W = np.array(s.arm.matrix_world); esc = np.linalg.norm(W[:3, 0]); s.MW = W; s.IW = np.linalg.inv(W); s.nomes = [b.name for b in bs]; s.ix = {n: i for i, n in enumerate(s.nomes)}; s.pai = [s.ix[b.parent.name] if b.parent else -1 for b in bs]
        s.R0 = np.stack([W @ np.array(b.matrix_local) for b in bs]); s.R0[:, :3, :3] /= esc; s.esc = esc; s.desc = {i: [j for j in range(len(bs)) if s._sobe(j, i)] for i in range(len(bs))}; s.M = s.R0.copy(); s.cp = s.O['corpo']; s.chaves = []
    def grava(s, f):
        E_ = np.eye(4); E_[:3, :3] *= s.esc; L, L0 = s.IW @ (s.M @ E_), s.IW @ (s.R0 @ E_)
        for i, n in enumerate(s.nomes):
            p = s.pai[i]; b = np.linalg.inv(L0[i]) @ (L[i] if p < 0 else L0[p] @ np.linalg.inv(L[p]) @ L[i]); pb = s.arm.pose.bones[n]; g = Matrix(b[:3, :3].tolist()).to_quaternion(); u = s.__dict__.setdefault('_uq', {}).get(n)
            if u and u.dot(g) < 0: g.negate()
            s._uq[n] = g.copy(); pb.rotation_quaternion = g; pb.location = Vector(b[:3, 3].tolist()); pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
    def gravar(s, f0, f1, pose, **_):
        s._uq = {}; s.arm.animation_data_clear()
        for f in range(f0, f1 + 1): s.zera(); pose((f - f0) / E.FPS); s.grava(f)
        for fc in s.arm.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    def sentado(s, t, assento, giro, pes=None, frente=8, cabeca=(0, 0, 0), vivo=1.0):
        """senta: assento = ponto do quadril (x, y, z); pes = [(x, y), (x, y)] dos tornozelos esquerdo e direito"""
        F = np.array([math.sin(math.radians(giro)), -math.cos(math.radians(giro)), 0]); Lx = np.array([math.cos(math.radians(giro)), math.sin(math.radians(giro)), 0]); v = s.vivo
        s.gira('pelvis', atuar.rot([0, 0, 1], giro - s.giro)); s.anda('pelvis', np.asarray(assento, float) - s.P('pelvis')); s.tronco(frente + .7 * vivo * v(0, t), .5 * vivo * v(1, t), .6 * vivo * v(2, t)); s.cabeca(cabeca[0] + 1.1 * vivo * v(3, t), cabeca[1] + 1.4 * vivo * v(4, t), cabeca[2] + .8 * vivo * v(5, t))
        z = s.R0[s.ix['foot_l']][2, 3]
        for l, sx in (('l', 1), ('r', -1)): p = np.asarray(assento, float) + F * .44 + Lx * sx * .13 if pes is None else np.array([*pes[0 if l == 'l' else 1], 0.]); p[2] = z; s.perna(l, p, un_(F + np.array([0, 0, .5]) + Lx * sx * .12), un_(F + Lx * sx * .15), (0, 0, 1))
        s.F, s.E = F, Lx
    def em_pe(s, t, pos, giro, frente=0, cabeca=(0, 0, 0), vivo=1.0, afasta=.10):
        F = np.array([math.sin(math.radians(giro)), -math.cos(math.radians(giro)), 0]); Lx = np.array([math.cos(math.radians(giro)), math.sin(math.radians(giro)), 0]); v = s.vivo; h = s.R0[s.ix['pelvis']][2, 3] - .012; s.gira('pelvis', atuar.rot([0, 0, 1], giro - s.giro)); s.anda('pelvis', np.array([pos[0], pos[1], h]) + Lx * .008 * v(6, t * .5) + F * .005 * v(7, t * .5) - s.P('pelvis')); s.tronco(frente + .6 * vivo * v(0, t), .5 * vivo * v(1, t), .8 * vivo * v(2, t)); s.cabeca(cabeca[0] + 1.2 * vivo * v(3, t), cabeca[1] + 1.8 * vivo * v(4, t), cabeca[2] + .8 * vivo * v(5, t)); z = s.R0[s.ix['foot_l']][2, 3]
        for l, sx in (('l', 1), ('r', -1)): p = np.array([pos[0], pos[1], 0]) + Lx * sx * afasta - F * .02; p[2] = z; s.perna(l, p, un_(F + Lx * sx * .1), un_(F + Lx * sx * .2), (0, 0, 1))
        s.F, s.E = F, Lx
un_ = atuar.un
