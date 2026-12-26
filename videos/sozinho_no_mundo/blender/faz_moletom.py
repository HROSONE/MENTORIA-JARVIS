"""Moletom roxo do Henrizinho: casca larga feita do corpo dele (colisor), manga até o pulso, punhos e barra canelados, capuz caído nas costas, bolso canguru e cordões. Segue o esqueleto, sem simular pano.
uso: blender -b davi_ator.blend --python faz_moletom.py -- saida.blend"""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector, noise
from mathutils.kdtree import KDTree
sai = sys.argv[-1]; D = bpy.data; col = D.objects['colisor']; arm = next(o for o in D.objects if o.type == 'ARMATURE'); M = col.matrix_world; osso = lambda n: arm.matrix_world @ arm.data.bones[n].head_local; G = {g.index: g.name for g in col.vertex_groups}
W = [{G[g.group]: g.weight for g in v.groups if g.weight > .001} for v in col.data.vertices]; P = [M @ v.co for v in col.data.vertices]; dono = [max(w, key=w.get) if w else '' for w in W]
quad = osso('thigh_l').z; pesc = osso('neck_01'); BR = {l: (osso('upperarm_' + l), osso('lowerarm_' + l), osso('hand_' + l)) for l in 'lr'}; TR = ('spine_01', 'spine_02', 'spine_03', 'pelvis', 'clavicle_l', 'clavicle_r', 'neck_01', 'thigh_l', 'thigh_r')
bm = bmesh.new(); bm.from_mesh(col.data); bm.transform(M); bm.verts.ensure_lookup_table(); bm.verts.layers.deform.remove(bm.verts.layers.deform.verify())          # sem os pesos antigos: os índices não combinam com os grupos novos
idc = bm.verts.layers.int.new('i')
for v in bm.verts: v[idc] = v.index + 1
BARRA = quad - .040
def no_braco(i): return any(k in dono[i] for k in ('upperarm', 'lowerarm', 'hand')) 
fora = []
for v in bm.verts:
    d = dono[v.index]
    if no_braco(v.index): a, b, c = BR[d[-1]]; ok = 'hand' not in d and (v.co - c).dot((c - b).normalized()) < .03
    else: ok = d in TR and v.co.z > BARRA - .05 and (v.co - pesc).dot(Vector((0, -.45, .89))) < .012
    if not ok: fora.append(v)
bmesh.ops.delete(bm, geom=fora, context='VERTS')
def corta(co, no, geo=None): bmesh.ops.bisect_plane(bm, geom=geo or (bm.verts[:] + bm.edges[:] + bm.faces[:]), dist=1e-6, plane_co=co, plane_no=no, clear_outer=True)
for l in 'lr':
    a, b, c = BR[l]; ax = (c - b).normalized(); pl = c - ax * .048; fs = [f for f in bm.faces if all((v.co - pl).dot(ax) > -.06 and ((v.co - c) - ax * (v.co - c).dot(ax)).length < .09 for v in f.verts)]; corta(pl, ax, fs + list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts}))
corta(Vector((0, 0, BARRA)), Vector((0, 0, -1)))
vistos, ilhas = set(), []
for v in bm.verts:
    if v in vistos: continue
    pil, il = [v], []; vistos.add(v)
    while pil:
        x = pil.pop(); il.append(x)
        for e in x.link_edges:
            o = e.other_vert(x)
            if o not in vistos: vistos.add(o); pil.append(o)
    ilhas.append(il)
ilhas.sort(key=len); bmesh.ops.delete(bm, geom=[v for il in ilhas[:-1] for v in il], context='VERTS'); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.002)
def param(co):
    """(parte, 0..1 ao longo): braço 0 = ombro, 1 = pulso; tronco 0 = gola, 1 = barra"""
    l = 'l' if co.x > 0 else 'r'; a, b, c = BR[l]; t1 = (co - a).dot(b - a) / (b - a).length_squared; t2 = (co - b).dot(c - b) / (c - b).length_squared; p = a + (b - a) * max(0, min(1, t1)) if t1 < 1 else b + (c - b) * max(0, min(1.1, t2)); dist = (co - p).length
    if t1 > .12 and dist < .075: return 'b', .5 * min(1, t1) if t1 < 1 else .5 + .5 * max(0, t2)
    return 't', (pesc.z - co.z) / (pesc.z - BARRA)
bm.normal_update(); P0 = {v: v.co.copy() for v in bm.verts}; N0 = {v: v.normal.copy() for v in bm.verts}; alvo = {}
for v in bm.verts: k, t = param(v.co); alvo[v] = (.013 + .012 * min(1, t * 1.6) if k == 'b' else .010 + .034 * max(0, min(1, (t - .05) * 1.3)))
for v in bm.verts: v.co = P0[v] + N0[v] * alvo[v]
for _ in range(26):
    n = {v: sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) for v in bm.verts if not v.is_boundary}
    for v, c in n.items():
        v.co = v.co.lerp(c, .5); f = (v.co - P0[v]).dot(N0[v]) - alvo[v] * .8
        if f < 0: v.co -= N0[v] * f
def lacos():
    r, vis = [], set()
    for e in bm.edges:
        if not e.is_boundary or e in vis: continue
        pil, l = [e], []
        while pil:
            x = pil.pop()
            if x in vis: continue
            vis.add(x); l.append(x); [pil.append(y) for v in x.verts for y in v.link_edges if y.is_boundary and y not in vis]
        r.append(l)
    return r
for l in lacos():                                                                        # contorno liso
    vs = {v for e in l for v in e.verts}
    for _ in range(8):
        n = {v: sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary), Vector()) / 2 for v in vs if sum(e.is_boundary for e in v.link_edges) == 2}
        for v, c in n.items(): v.co = v.co.lerp(c, .4)
faixa = bm.verts.layers.float.new('canela'); lcap = bm.verts.layers.float.new('capuz')
for l in lacos():                                                                        # punho e barra: aperta, desce reto e dobra para dentro
    vs = {v for e in l for v in e.verts}; ce = sum((v.co for v in vs), Vector()) / len(vs); z = ce.z; gola = z > pesc.z - .08; lado = abs(ce.x) > .15
    if gola: continue
    d = ((BR['l' if ce.x > 0 else 'r'][2] - BR['l' if ce.x > 0 else 'r'][1]).normalized() if lado else Vector((0, 0, -1))); es = l
    for passo, (av, ap) in enumerate(((.006, .90 if lado else .965), (.016, 1.0), (.016, 1.0), (.003, .97), (-.010, .98))):
        g = bmesh.ops.extrude_edge_only(bm, edges=es)['geom']; vn = [v for v in g if isinstance(v, bmesh.types.BMVert)]; es = [e for e in g if isinstance(e, bmesh.types.BMEdge)]; c2 = sum((v.co for v in vn), Vector()) / len(vn)
        for v in vn: v.co = c2 + (v.co - c2) * ap + d * av; v[faixa] = 1.0
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .016], cuts=1, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.normal_update()
des = {}
for v in bm.verts:                                                                       # dobras do tecido: anéis no cotovelo, no punho e acima da barra; pregas largas no tronco
    if v[faixa] > .5 or v.is_boundary: continue
    k, t = param(v.co); q = v.co
    if k == 'b': w = math.exp(-((t - .5) / .12) ** 2) + 1.1 * math.exp(-((t - .92) / .10) ** 2) + .25; des[v] = .0060 * w * noise.noise(Vector((q.x * 34, q.y * 11, q.z * 16)))
    else: w = .35 + 1.3 * math.exp(-((t - .90) / .13) ** 2); des[v] = .0075 * w * noise.noise(Vector((q.x * 9, q.y * 9 + 4, q.z * 26)))
for v, d in des.items(): v.co += v.normal * d
from mathutils.bvhtree import BVHTree
arvs = []                                                                                # nada de calça ou pulso furando a barra e o punho
for n in ('calca', 'colisor'): x = D.objects[n]; x.data.calc_loop_triangles(); arvs.append(BVHTree.FromPolygons([x.matrix_world @ v.co for v in x.data.vertices], [tuple(t.vertices) for t in x.data.loop_triangles]))
for _ in range(3):
    for v in bm.verts:
        k, t = param(v.co); perto = k == 'b' and t > .80 or k == 't' and t > .70
        if not perto: continue
        for a_, m_ in zip(arvs, (.012, .0065)):
            if k == 'b' and a_ is arvs[0]: continue
            h = a_.find_nearest(v.co)
            if h[0] and (v.co - h[0]).dot(h[1]) < m_ and h[3] < .05: v.co = h[0] + h[1] * m_
    n = {v: sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) for v in bm.verts if v[faixa] > .5 or param(v.co)[1] > .85}
    for v, c in n.items():
        if not v.is_boundary: v.co = v.co.lerp(c, .25)
base = len(bm.verts); bm.verts.index_update()
def fita(anel, passos):                                                                  # superfície de anéis abertos: usada no capuz
    pass
# capuz caído: meia-lua grossa em volta da nuca, com a boca aberta para cima
nu, nv = 44, 16; ce = Vector((0, pesc.y + .018, pesc.z + .006)); grade = []
for i in range(nu + 1):
    a = math.radians(-168 + 336 * i / nu); fre = (1 - math.cos(a)) / 2                    # a = 0 atrás (y+), ±168 na frente
    row = []
    for j in range(nv + 1):
        b = 2 * math.pi * j / nv; gr = .030 * (1 - .72 * fre ** 1.4) + .003; r = .073 + .030 * (1 - fre) ** 1.2; cai = -.060 * (1 - fre) ** 1.6 - .020 * fre; al = 1.0 + .75 * (1 - fre)
        dr = math.cos(b) * gr * (1.0 + .5 * (1 - fre)); dz = math.sin(b) * gr * al; p = ce + Vector((math.sin(a) * (r + dr) * 1.0, math.cos(a) * (r + dr) * .92, cai + dz)); p += Vector((0, 0, 1)) * .006 * noise.noise(p * 22); row.append(bm.verts.new(p))
    grade.append(row)
for i in range(nu):
    for j in range(nv): bm.faces.new((grade[i][j], grade[i + 1][j], grade[i + 1][(j + 1) % nv], grade[i][(j + 1) % nv])) if True else None
for row in grade: bm.verts.remove(row[nv])
for row in grade:
    for v in row[:nv]: v[lcap] = 1.0
for ponta in (grade[0], grade[-1]): bm.faces.new(ponta[:nv])
def frente(x, z):                                                                        # y da frente do moletom num ponto (x, z)
    h = arv.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0))); return h[0].y if h[0] else -.1
from mathutils.bvhtree import BVHTree
bm.faces.ensure_lookup_table(); arv = BVHTree.FromBMesh(bm); zb = quad + .005; B = []
for i in range(25):                                                                      # bolso canguru
    for j in range(13): u, w = i / 24 * 2 - 1, j / 12; L = .118 * (1 - .34 * max(0, w - .25) / .75); x = u * L; z = zb + .015 + w * .125; bor = min(1, (1 - abs(u)) * 9, w * 9, (1 - w) * 9); B.append(bm.verts.new((x, frente(x, z) - .003 - .006 * bor, z)))
for i in range(24):
    for j in range(12): a = i * 13 + j; bm.faces.new((B[a], B[a + 13], B[a + 14], B[a + 1]))
for sx in (-1, 1):                                                                       # cordões
    pts = [Vector((sx * (.030 + .004 * math.sin(k * .9)), 0, pesc.z - .045 - k * .0125)) for k in range(12)]; pts = [Vector((p.x, frente(p.x, p.z) - .005, p.z)) for p in pts]; an = []
    for k, p in enumerate(pts): r = .0036 if k < 10 else .0048; an.append([bm.verts.new(p + Vector((math.cos(t) * r, math.sin(t) * r, 0))) for t in [2 * math.pi * m / 8 for m in range(8)]])
    for k in range(11): [bm.faces.new((an[k][m], an[k][(m + 1) % 8], an[k + 1][(m + 1) % 8], an[k + 1][m])) for m in range(8)]
    bm.faces.new(an[-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); uv = bm.loops.layers.uv.new('UV'); z0, z1 = quad - .16, pesc.z + .07; bm.normal_update()
for f in bm.faces:                                                                       # frente na metade esquerda, costas na direita, 1 m = 1 unidade
    tr = f.normal.y > .05
    for l in f.loops: c = l.vert.co; l[uv].uv = (.25 + .5 * tr + (-1 if tr else 1) * c.x * .55, (c.z - z0) / (z1 - z0))
    f.smooth = True
me = D.meshes.new('moletom'); bm.to_mesh(me); can = np.array([v[faixa] for v in bm.verts]); cap = [v[lcap] > .5 for v in bm.verts]; bm.free(); o = D.objects.new('moletom', me); bpy.context.scene.collection.objects.link(o)
kd = KDTree(len(P)); [kd.insert(p, i) for i, p in enumerate(P) if W[i] and 'hand' not in dono[i]]; kd.balance(); vg = {}
for v in me.vertices:
    c = v.co; ps = {}; lado = None if abs(c.x) < .02 else ('l' if c.x > 0 else 'r'); capuz = cap[v.index]
    if capuz: ps = {'spine_03': .75, 'neck_01': .25}
    else:
        for _, j, d in kd.find_n(c, 6):
            for n, w in W[j].items():
                if n.startswith('thigh'): n, w = 'pelvis', w                             # a barra segue a bacia, não a coxa
                if n.startswith('hand'): continue
                ps[n] = ps.get(n, 0) + w / (d + .004)
    t = sum(ps.values())
    for n, w in ps.items():
        if w / t > .01: vg.setdefault(n, o.vertex_groups.new(name=n) if n not in vg else vg[n]).add([v.index], w / t, 'REPLACE')
m = o.modifiers.new('rig', 'ARMATURE'); m.object = arm; m.use_deform_preserve_volume = True; mt = D.materials.new('moletom'); me.materials.append(mt); print('MOLETOM', len(me.vertices), 'pontos', len(me.polygons), 'faces', [round(x, 3) for x in o.dimensions], 'z', round(min(v.co.z for v in me.vertices), 3), round(max(v.co.z for v in me.vertices), 3), 'canelado', int(can.sum()))
np.savez_compressed(sai.replace('.blend', '.npz'), v=np.array([v.co for v in me.vertices], np.float32), z=np.array([z0, z1])); D.libraries.write(sai, {o}, compress=True)
