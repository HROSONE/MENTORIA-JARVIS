"""Jaqueta acolchoada (gomos com costura) feita em cima do corpo da atriz: blender -b lia_ator.blend --python faz_casaco.py -- casaco.blend
Nasce do 'colisor' (corpo inteiro com pesos do esqueleto), afastada da pele, alisada, com gola alta, barra e punhos de volta para dentro. UV de frente (metade esquerda) e costas (metade direita)."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector
sai = sys.argv[sys.argv.index('--') + 1]; D = bpy.data; arm = D.objects['esqueleto']; src = D.objects['colisor']; B = lambda n: np.array(arm.matrix_world @ arm.data.bones[n].head_local)
o = src.copy(); o.data = src.data.copy(); o.name = 'casaco'; bpy.context.scene.collection.objects.link(o); o.hide_viewport = o.hide_render = False; [o.modifiers.remove(m) for m in list(o.modifiers)]; me = o.data; o.shape_key_clear() if me.shape_keys else None; me.transform(o.matrix_world); o.parent = None; o.matrix_world.identity()
gi = {g.index: g.name for g in o.vertex_groups}; peso = lambda v, ks: sum(g.weight for g in v.groups if gi[g.group].startswith(ks))
PUL = {l: B('hand_' + l) for l in 'lr'}; COT = {l: B('lowerarm_' + l) for l in 'lr'}; OMB = {l: B('upperarm_' + l) for l in 'lr'}; zp = B('thigh_l')[2]; HEM = zp - .035; zn = B('neck_01')[2]; GOLA = zn - .004; yn = B('neck_01')[1]
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def ao_longo(p):
    l = 'l' if p[0] > 0 else 'r'; a, b, c = OMB[l], COT[l], PUL[l]; d1, d2 = np.linalg.norm(b - a), np.linalg.norm(c - b); u1, u2 = (b - a) / d1, (c - b) / d2; m = (u1 + u2) / np.linalg.norm(u1 + u2); return (p - a) @ u1 if (p - b) @ m < 0 else d1 + (p - b) @ u2, d1 + d2
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); W = [peso(v, ('upperarm', 'lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb')) for v in me.vertices]
def corta(co, no, sel):
    g = [f for f in bm.faces if all(sel(v.co) for v in f.verts)]; es = {e for f in g for e in f.edges}; vs = {v for f in g for v in f.verts}; r = bmesh.ops.bisect_plane(bm, geom=g + list(es) + list(vs), dist=1e-5, plane_co=co, plane_no=no); return [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMVert)]
L_tot = ao_longo(PUL['l'])[1]; FIM = L_tot - .012
corta((0, 0, HEM), (0, 0, 1), lambda c: abs(c.x) < .27 and c.z < HEM + .15)
GN = np.array([0, -.42, .9075])                                    # o decote desce na frente
corta((0, yn, GOLA), tuple(GN), lambda c: abs(c.x) < .16 and c.z > zn - .14)
for l in 'lr': u = (PUL[l] - COT[l]) / np.linalg.norm(PUL[l] - COT[l]); corta(PUL[l] - u * .012, u, lambda c, l=l: (c.x > .25) if l == 'l' else (c.x < -.25))
fora = []
for v in bm.verts:
    p = np.array(v.co); l = 'l' if p[0] > 0 else 'r'; u = (PUL[l] - COT[l]) / np.linalg.norm(PUL[l] - COT[l])
    if (abs(p[0]) < .27 and p[2] < HEM - 1e-4) or (abs(p[0]) < .16 and p[2] > zn - .16 and (p - [0, yn, GOLA]) @ GN > 1e-4) or p[2] > zn + .10 or (abs(p[0]) > .25 and (p - PUL[l] + u * .012) @ u > 1e-4): fora.append(v)
bmesh.ops.delete(bm, geom=fora, context='VERTS'); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
# só o pedaço maior
bm.verts.ensure_lookup_table(); visto = {}; k = 0
for v in bm.verts:
    if v in visto: continue
    k += 1; pilha = [v]; visto[v] = k
    while pilha:
        a = pilha.pop()
        for e in a.link_edges:
            b = e.other_vert(a)
            if b not in visto: visto[b] = k; pilha.append(b)
from collections import Counter
g = Counter(visto.values()).most_common(1)[0][0]; bmesh.ops.delete(bm, geom=[v for v in bm.verts if visto[v] != g], context='VERTS')
def alisa(P, viz, n, f=.5, trava=None):
    for _ in range(n):
        S_ = np.zeros_like(P); np.add.at(S_, viz[:, 0], P[viz[:, 1]]); np.add.at(S_, viz[:, 1], P[viz[:, 0]]); Q = S_ / gr[:, None]; Q = P + (Q - P) * f
        if trava is not None: Q[trava] = P[trava]
        P = Q
    return P
bm.normal_update(); bm.to_mesh(me); bm.free()
def grafo(): global gr; e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); gr = np.bincount(e.ravel(), minlength=len(me.vertices)).astype(float); return e
def leP(): P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', P); return P.reshape(-1, 3)
def poeP(P): me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.update()
def nor(): N = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('normal', N); return N.reshape(-1, 3)
def borda():
    c = Counter(tuple(sorted(e)) for p in me.polygons for e in p.edge_keys); return np.unique(np.array([e for e, n in c.items() if n == 1]))
# gola alta: um anel que sobe em volta do pescoço, folgado, com dois gomos
def gola():
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.layers.deform.verify(); be = [x for x in bm.edges if x.is_boundary and all(abs(v.co.x) < .16 and v.co.z > zn - .16 for v in x.verts)]
    for i in range(6):
        r_ = bmesh.ops.extrude_edge_only(bm, edges=be); nv = [x for x in r_['geom'] if isinstance(x, bmesh.types.BMVert)]; be = [x for x in r_['geom'] if isinstance(x, bmesh.types.BMEdge) and x.is_boundary]; k = (i + 1) / 6
        for v in nv: a = math.atan2(v.co.y - (yn - .018), v.co.x); fr = max(0, -math.sin(a)); alvo = Vector((math.cos(a) * .088, (yn - .018) + math.sin(a) * .092, zn + .058 - .020 * fr)); ba = v.co.copy(); v.co = v.co.lerp(alvo, 1 / (6 - i))
    bm.normal_update(); bm.to_mesh(me); bm.free()
gola()
# afasta e alisa: some a anatomia, fica o volume da roupa
gi = {g_.index: g_.name for g_ in o.vertex_groups}; BRA = np.array([sum(x.weight for x in v.groups if gi[x.group].startswith(('upperarm', 'lowerarm', 'hand'))) > .35 for v in me.vertices])      # manga alisa pouco: tubo fino encolhe e a pele fura
e = grafo(); P = leP(); P = alisa(P, e, 5); poeP(P)
for _ in range(3): P = leP() + nor() * .0075; poeP(P); P = alisa(P, e, 6); poeP(P); P = alisa(P, e, 9 * _, .5, BRA); poeP(P)
P = leP(); P0 = P.copy()
# a barra cai reta: abaixo da cintura segue o quadril, sem afinar embaixo
bpy.context.view_layer.objects.active = o; o.select_set(True)
m = o.modifiers.new('s', 'SUBSURF'); m.levels = 2; m.boundary_smooth = 'PRESERVE_CORNERS'; bpy.ops.object.modifier_apply(modifier='s'); me = o.data; gi = {g_.index: g_.name for g_ in o.vertex_groups}
P = leP(); e = grafo(); BO = borda(); w = np.array([sum(x.weight for x in v.groups if gi[x.group].startswith(('upperarm', 'lowerarm', 'hand'))) for v in me.vertices]); s = np.array([ao_longo(p)[0] for p in P]); z = P[:, 2]
PT, PB = .062, .052; frente = P[:, 1] < yn - .01; onda = .010 * np.cos(P[:, 0] * 9) * 1.0
ft = (z - HEM + onda) / PT; fb = s / PB; gomo = lambda f: np.abs(np.sin(np.pi * f)) ** .55; br = w > .55; costura_ombro = np.clip(np.abs(w - .55) / .16, 0, 1) ** .5
h = np.where(br, gomo(fb), gomo(ft)) * costura_ombro; dg_ = np.where(z > zn - .13, (P - [0, yn, GOLA]) @ GN, -1); gola_ = sm(-.002, .012, dg_) * (np.abs(P[:, 0]) < .14) * (z > zn - .13); h = h * (1 - gola_) + gola_ * gomo(dg_ / .036) * .62; h = h * np.where((np.abs(P[:, 0]) < .14) & (z > zn - .13), np.clip(np.abs(dg_) / .010, 0, 1) ** .5, 1)
ziper = np.clip(np.abs(P[:, 0]) / .012, 0, 1) ** .5; h = np.where((P[:, 1] < yn) & ~br, h * ziper, h)
r = np.random.default_rng(3); ru = np.zeros(len(P)); G = np.stack([np.where(br, s * 26, P[:, 0] * 30), np.where(br, np.arctan2(P[:, 1], P[:, 2]) * 7, P[:, 1] * 30), z * 34], 1)
for _ in range(14): k_ = r.normal(0, 1, 3) * r.uniform(.5, 1.8); ru += np.sin(G @ k_ + r.uniform(0, 6.28)) / 14 ** .5
h = h * (1 + .16 * ru); N = nor(); P = P + N * (h * .017)[:, None]; P[BO] = P[BO]; poeP(P); P = alisa(P, e, 1, .35); poeP(P)
# beiras viradas para dentro (espessura) com forro
bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.verify(); bm.normal_update(); be = [x for x in bm.edges if x.is_boundary]
for passo, (dn, dt) in enumerate(((-.010, .0), (-.012, .028), (.002, .05))):
    r_ = bmesh.ops.extrude_edge_only(bm, edges=be); nv = [x for x in r_['geom'] if isinstance(x, bmesh.types.BMVert)]; be = [x for x in r_['geom'] if isinstance(x, bmesh.types.BMEdge) and x.is_boundary]
    for v in nv:
        p = np.array(v.co); l = 'l' if p[0] > 0 else 'r'
        if abs(p[0]) > .25 and p[2] < OMB['l'][2]: eixo = -(PUL[l] - COT[l]) / np.linalg.norm(PUL[l] - COT[l]); c = PUL[l]; q_ = p - c; ra = q_ - eixo * (q_ @ eixo)
        elif p[2] > zn - .05: eixo = np.array([0, 0, -1.]); ra = p - np.array([0, yn - .018, p[2]])
        else: eixo = np.array([0, 0, 1.]); ra = p - np.array([0, yn, p[2]])
        ra = ra / (np.linalg.norm(ra) + 1e-9); v.co = Vector(p + ra * dn + eixo * dt * .8)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
P = leP(); [me.uv_layers.remove(u) for u in list(me.uv_layers)]; uv = me.uv_layers.new(name='UV'); lo, hi = P.min(0), P.max(0); ee = max(hi[0] - lo[0], hi[2] - lo[2]) * 1.02; ix = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', ix); U = np.zeros((len(ix), 2), np.float32)
for p in me.polygons: m_ = 0 if p.normal.y <= 0 else 1; li = list(p.loop_indices); x = P[ix[li], 0] / ee; U[li, 0] = .25 + .5 * m_ + x * .49 * (1 if m_ == 0 else -1); U[li, 1] = .02 + (P[ix[li], 2] - lo[2]) / ee * .96
uv.data.foreach_set('uv', U.ravel()); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.clear(); [p.__setattr__('material_index', 0) for p in me.polygons]; o['uv'] = [float(ee), float(lo[2])]
x = o.modifiers.new('esq', 'ARMATURE'); x.object = arm; x.use_deform_preserve_volume = True; o.data.transform(arm.matrix_world.inverted()); print('CASACO', len(me.vertices), len(me.polygons), P.min(0).round(3), P.max(0).round(3), 'uv', ee, lo[2]); x.object = None
D.libraries.write(sai, {o}, fake_user=True)
