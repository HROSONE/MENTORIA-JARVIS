"""MONSTRO DO LADO ESCURO DA LUA ("Musgão"): gorila-réptil verde coberto de pelo, com chifres curvos, placas dorsais de réptil
das costas até a ponta da cauda, guelras no pescoço e olhos verdes que brilham. Feito pela imagem de referência do dono,
na mesma pose: em pé sobre os nós dos dedos, peito alto, braços enormes e pernas curtas. Tudo por script:

  1. CORPO: ~80 peças arredondadas (elipsoides e cones de pontas redondas) fundidas numa pele só pelo Remesh por voxel,
     suavizadas, com ruído de músculo e decimadas para o orçamento do jogo (cabeça, mãos e pés perdem menos detalhe).
  2. ESQUELETO de gorila (coluna, pescoço, cabeça, mandíbula, braços, mãos, dedos, pernas, pés, artelhos e 6 ossos de cauda).
     Pesos pela distância até a cápsula de cada osso.
  3. COR por vértice: verde-musgo escuro sob o pelo, peito e barriga de pele verde-oliva, rosto nu, cauda com escamas por baixo.
     Textura de fios curtos (numpy) multiplicada pela cor, em projeção de caixa. SEM mapa de normais: em projeção de caixa ele
     cria manchas poligonais claras e escuras na pele (testado e descartado).
  4. PELO: milhares de cartões com textura de mecha (raiz escura, ponta amarelada) que caem para baixo; nos redemoinhos ficam em pé.
  5. DETALHES RÍGIDOS: chifres anelados, placas dorsais, unhas, presas e dentes, mandíbula com língua, olhos, guelras.
  6. ANIMAÇÕES (animar_monstro.py): Parado, Andar, Correr, Rugir, Atacar, Cansado, Cair, Deitado, Comer, Feliz, Sentado.

Uso: blender -b -P criar_monstro.py -- [--glb monstro_lunar.glb] [--previa pasta] [--blend x.blend]
                                        [--voxel 0.03] [--tufos 5200] [--alvo 20000] [--sem-anim] [--amostras 32] [--res 756x1344]
O GLB sai com esqueleto e animações; olha para +Z (Blender -Y), Y para cima, esquerda do monstro em +X. Altura ~2,6 m (3 m com chifres)."""
import bpy, bmesh, sys, os, math, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils import noise as mnoise

AQUI = os.path.dirname(os.path.abspath(__file__))
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opc(n, p=None): return arg[arg.index('--' + n) + 1] if '--' + n in arg else p
SAIDA = opc('glb', os.path.join(AQUI, 'monstro_lunar.glb')); PREVIA = opc('previa'); BLEND = opc('blend')
VOXEL = float(opc('voxel', 0.03)); TUFOS = int(opc('tufos', 5200)); ALVO = int(opc('alvo', 20000))
AMOSTRAS = int(opc('amostras', 32)); RES = [int(x) for x in opc('res', '756x1344').split('x')]
ANIM = '--sem-anim' not in arg
random.seed(7); np.random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene
def log(*a): print('[monstro]', *a, flush=True)
V = lambda *a: Vector(a)

# ================================================================================================== ESQUELETO (pose de repouso = pose da referência)
# nome, pai, cabeça, cauda, raio de influência (m), suavidade do peso (m). x>0 = lado ESQUERDO do monstro (ele olha para -Y).
OSSOS = [
    ('Raiz', None, (0, 0.35, 0.0), (0, 0.35, 0.25), 0.0, 0.0),
    ('Quadril', 'Raiz', (0, 0.42, 0.98), (0, 0.16, 1.26), 0.36, 0.14),
    ('Coluna1', 'Quadril', (0, 0.16, 1.26), (0, -0.02, 1.56), 0.42, 0.16),
    ('Coluna2', 'Coluna1', (0, -0.02, 1.56), (0, -0.14, 1.86), 0.48, 0.16),
    ('Peito', 'Coluna2', (0, -0.14, 1.86), (0, -0.26, 2.12), 0.50, 0.14),
    ('Pescoco', 'Peito', (0, -0.26, 2.12), (0, -0.44, 2.22), 0.28, 0.08),
    ('Cabeca', 'Pescoco', (0, -0.44, 2.24), (0, -0.82, 2.24), 0.28, 0.06),
    ('Mandibula', 'Cabeca', (0, -0.52, 2.10), (0, -0.88, 1.98), 0.10, 0.03),
]
OMB, COT, PUN, NOD = (0.62, -0.25, 2.00), (0.80, -0.42, 1.18), (0.76, -0.66, 0.36), (0.76, -0.76, 0.12)
QUA, JOE, TOR, PEA = (0.36, 0.40, 0.96), (0.56, 0.04, 0.58), (0.48, 0.38, 0.16), (0.48, 0.08, 0.06)
def L_(p, sg): return (p[0] * sg, p[1], p[2])
for s, sg in (('L', 1), ('R', -1)):
    OSSOS += [
        ('Ombro.' + s, 'Peito', (0.14 * sg, -0.20, 2.04), L_(OMB, sg), 0.26, 0.08),
        ('Braco.' + s, 'Ombro.' + s, L_(OMB, sg), L_(COT, sg), 0.26, 0.07),
        ('Antebraco.' + s, 'Braco.' + s, L_(COT, sg), L_(PUN, sg), 0.22, 0.06),
        ('Mao.' + s, 'Antebraco.' + s, L_(PUN, sg), L_(NOD, sg), 0.16, 0.05),
        ('Dedos.' + s, 'Mao.' + s, L_(NOD, sg), (0.76 * sg, -0.92, 0.05), 0.06, 0.03),
        ('Coxa.' + s, 'Quadril', L_(QUA, sg), L_(JOE, sg), 0.28, 0.07),
        ('Canela.' + s, 'Coxa.' + s, L_(JOE, sg), L_(TOR, sg), 0.18, 0.06),
        ('Pe.' + s, 'Canela.' + s, L_(TOR, sg), L_(PEA, sg), 0.13, 0.05),
        ('Artelhos.' + s, 'Pe.' + s, L_(PEA, sg), (0.48 * sg, -0.14, 0.035), 0.05, 0.03),
    ]
CAUDA = [((0, 0.62, 0.98), 0.24), ((0, 1.10, 0.70), 0.19), ((0.04, 1.58, 0.42), 0.15), ((0.14, 2.02, 0.22), 0.115),
         ((0.32, 2.42, 0.13), 0.085), ((0.58, 2.74, 0.10), 0.065), ((0.90, 2.92, 0.10), 0.045)]
for i in range(6):
    OSSOS.append((f'Cauda{i + 1}', 'Quadril' if i == 0 else f'Cauda{i}', CAUDA[i][0], CAUDA[i + 1][0], CAUDA[i][1], 0.12))
IDX = {o[0]: i for i, o in enumerate(OSSOS)}
DEFORMAM = [o[0] for o in OSSOS if o[0] != 'Raiz']

# ================================================================================================== PEÇAS DO CORPO (união por voxel)
bm = bmesh.new()
def ell(c, rx, ry, rz, rot=(0, 0, 0), seg=18, rings=10):
    M = Matrix.Translation(c) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((rx, ry, rz, 1))
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0, matrix=M)
def rcone(p0, p1, r0, r1, ex=1.0, ey=1.0, seg=14, ncap=4, alvo=None):
    B = alvo or bm
    p0 = Vector(p0); p1 = Vector(p1); ax = p1 - p0; L = ax.length; ax /= L
    ref = Vector((1, 0, 0)) if abs(ax.x) < 0.85 else Vector((0, 1, 0))
    u = (ref - ax * ref.dot(ax)).normalized(); v = ax.cross(u)
    rings = []
    for i in range(1, ncap + 1):
        th = i * (math.pi / 2) / (ncap + 1); rings.append((-r0 * math.cos(th), r0 * math.sin(th)))
    rings += [(0.0, r0), (L, r1)]
    for i in range(ncap, 0, -1):
        th = i * (math.pi / 2) / (ncap + 1); rings.append((L + r1 * math.cos(th), r1 * math.sin(th)))
    pole0 = B.verts.new(p0 - ax * r0); pole1 = B.verts.new(p1 + ax * r1)
    rv = []
    for s, rho in rings:
        rv.append([B.verts.new(p0 + ax * s + u * (math.cos(2 * math.pi * k / seg) * rho * ex) + v * (math.sin(2 * math.pi * k / seg) * rho * ey)) for k in range(seg)])
    for k in range(seg): B.faces.new((pole0, rv[0][(k + 1) % seg], rv[0][k]))
    for i in range(len(rv) - 1):
        for k in range(seg): B.faces.new((rv[i][k], rv[i][(k + 1) % seg], rv[i + 1][(k + 1) % seg], rv[i + 1][k]))
    for k in range(seg): B.faces.new((pole1, rv[-1][k], rv[-1][(k + 1) % seg]))
def lerpv(a, b, t): return Vector(a).lerp(Vector(b), t)

# tronco inclinado (~58°): pelve baixa atrás, peito de barril alto na frente, corcunda dos trapézios atrás da cabeça
ell(V(0, 0.44, 1.00), 0.36, 0.30, 0.30)                                     # pelve
rcone((0, 0.30, 1.12), (0, 0.00, 1.56), 0.38, 0.45, ey=0.88)                # barriga e lombar
ell(V(0, -0.10, 1.76), 0.54, 0.42, 0.50)                                    # caixa torácica
ell(V(0, -0.04, 2.20), 0.46, 0.33, 0.28)                                    # corcunda dos trapézios
rcone((0, -0.20, 2.10), (0, -0.45, 2.20), 0.32, 0.27)                       # pescoço grosso
for sg in (1, -1):
    ell(V(0.23 * sg, -0.40, 1.84), 0.25, 0.15, 0.23, rot=(-28, 0, 10 * sg))  # peitorais (olham para a frente)
    ell(V(0.40 * sg, 0.08, 1.70), 0.20, 0.34, 0.36, rot=(30, 0, 0))          # dorsais largos
    ell(V(0.64 * sg, -0.26, 2.02), 0.30, 0.30, 0.32)                         # deltoides
    for t in (0.22, 0.50, 0.78):                                             # gomos da barriga (na frente/embaixo do cone)
        c = lerpv((0, 0.30, 1.12), (0, 0.00, 1.56), t) + Vector((0, -0.83, -0.55)) * (0.36 + 0.05 * t)
        ell(V(0.10 * sg, c.y, c.z), 0.11, 0.08, 0.10, rot=(-34, 0, 0))
    # braço: deltoide → bíceps/tríceps → antebraço pesado → mão fechada apoiada nos nós dos dedos
    o, c, p_, n_ = L_(OMB, sg), L_(COT, sg), L_(PUN, sg), L_(NOD, sg)
    rcone(o, c, 0.27, 0.21)
    ell(V(0.71 * sg, -0.46, 1.62), 0.18, 0.15, 0.30)                         # bíceps
    ell(V(0.75 * sg, -0.20, 1.56), 0.18, 0.17, 0.30)                         # tríceps
    rcone(c, p_, 0.22, 0.15)
    ell(V(0.80 * sg, -0.50, 0.94), 0.21, 0.20, 0.30)                         # massa do antebraço
    ell(V(0.76 * sg, -0.74, 0.22), 0.15, 0.14, 0.15)                         # mão
    for dx in (-0.09, -0.03, 0.03, 0.09):                                    # dedos dobrados (apoio nos nós)
        rcone(((0.76 + dx) * sg, -0.82, 0.20), ((0.76 + dx * 1.15) * sg, -0.90, 0.06), 0.055, 0.05, seg=10, ncap=3)
    rcone(((0.76 - 0.13) * sg, -0.70, 0.22), ((0.76 - 0.18) * sg, -0.81, 0.10), 0.05, 0.04, seg=10, ncap=3)   # polegar
    # perna curta e dobrada: glúteo, coxa, joelho, panturrilha, pé de gorila com dedão
    ell(V(0.28 * sg, 0.56, 1.00), 0.24, 0.20, 0.26)
    rcone(L_(QUA, sg), L_(JOE, sg), 0.30, 0.21)
    ell(V(0.57 * sg, 0.02, 0.58), 0.15, 0.14, 0.15)
    rcone(L_(JOE, sg), L_(TOR, sg), 0.20, 0.13)
    ell(V(0.53 * sg, 0.30, 0.42), 0.15, 0.15, 0.20)
    ell(V(0.48 * sg, 0.16, 0.07), 0.15, 0.28, 0.08)
    ell(V(0.48 * sg, 0.42, 0.10), 0.11, 0.11, 0.10)
    for dx in (-0.06, 0.0, 0.06, 0.11):
        rcone(((0.48 + dx) * sg, -0.02, 0.06), ((0.48 + dx * 1.2) * sg, -0.15, 0.035), 0.048, 0.04, seg=10, ncap=3)
    rcone(((0.48 - 0.13) * sg, 0.12, 0.07), ((0.48 - 0.22) * sg, -0.02, 0.045), 0.055, 0.045, seg=10, ncap=3)   # dedão
for i in range(len(CAUDA) - 1):                                              # cauda
    rcone(CAUDA[i][0], CAUDA[i + 1][0], CAUDA[i][1], CAUDA[i + 1][1], ex=1.0, ey=0.9, seg=12, ncap=3)
# cabeça de gorila: crânio com crista sagital, arcada pesada, nariz achatado, focinho curto (prognata), bochechas, lábio superior
ell(V(0, -0.55, 2.34), 0.30, 0.30, 0.26)
ell(V(0, -0.48, 2.56), 0.06, 0.24, 0.10)
ell(V(0, -0.82, 2.395), 0.26, 0.11, 0.075)
for sg in (1, -1):
    ell(V(0.14 * sg, -0.81, 2.39), 0.11, 0.08, 0.06, rot=(0, 0, 12 * sg))
    ell(V(0.22 * sg, -0.66, 2.22), 0.12, 0.15, 0.13)                         # bochechas
    ell(V(0.30 * sg, -0.52, 2.32), 0.04, 0.06, 0.08)                         # orelhas
ell(V(0, -0.80, 2.17), 0.22, 0.15, 0.11)                                     # focinho
ell(V(0, -0.88, 2.31), 0.05, 0.04, 0.06)                                     # ponte do nariz
ell(V(0, -0.935, 2.235), 0.105, 0.06, 0.07)                                    # nariz largo
ell(V(0, -0.90, 2.11), 0.145, 0.07, 0.05)                                     # lábio superior
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new('corpo'); bm.to_mesh(me); bm.free()
CORPO = bpy.data.objects.new('corpo', me); cena.collection.objects.link(CORPO)
bpy.context.view_layer.objects.active = CORPO; CORPO.select_set(True)
log('peças unidas:', len(me.vertices), 'vértices')

rm = CORPO.modifiers.new('rm', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = VOXEL; rm.adaptivity = 0.0
bpy.ops.object.modifier_apply(modifier='rm')
sm = CORPO.modifiers.new('sm', 'LAPLACIANSMOOTH'); sm.lambda_factor = 0.5; sm.iterations = 3; sm.use_volume_preserve = True
bpy.ops.object.modifier_apply(modifier='sm')
log('após voxel:', len(CORPO.data.polygons), 'faces')
tx = bpy.data.textures.new('rugas', 'CLOUDS'); tx.noise_scale = 0.30; tx.noise_depth = 2
dp = CORPO.modifiers.new('dp', 'DISPLACE'); dp.texture = tx; dp.texture_coords = 'OBJECT'; dp.strength = 0.035; dp.mid_level = 0.5
bpy.ops.object.modifier_apply(modifier='dp')
tx2 = bpy.data.textures.new('rugas_finas', 'VORONOI'); tx2.noise_scale = 0.06; tx2.distance_metric = 'DISTANCE'
dp2 = CORPO.modifiers.new('dp2', 'DISPLACE'); dp2.texture = tx2; dp2.texture_coords = 'OBJECT'; dp2.strength = 0.010; dp2.mid_level = 0.5   # escamas/rugas finas na geometria
bpy.ops.object.modifier_apply(modifier='dp2')
def protegido(c): return (c.y < -0.38 and c.z > 1.95) or (c.z < 0.32 and c.y < -0.55) or (c.z < 0.16 and -0.25 < c.y < 0.5)
if len(CORPO.data.polygons) * 2 > ALVO:
    vgd = CORPO.vertex_groups.new(name='detalhe')                      # peso = quanto decimar (cabeça, mãos e pés quase nada)
    for v in CORPO.data.vertices: vgd.add([v.index], 0.10 if protegido(v.co) else 1.0, 'REPLACE')
    for passo in range(3):
        atual = sum(len(p_.vertices) - 2 for p_ in CORPO.data.polygons)
        if atual <= ALVO * 1.04: break
        dc = CORPO.modifiers.new('dc', 'DECIMATE'); dc.ratio = max(0.05, min(1.0, ALVO / atual * (0.9 if passo == 0 else 1.0))); dc.use_collapse_triangulate = True
        dc.vertex_group = 'detalhe'; dc.vertex_group_factor = 1.0
        bpy.ops.object.modifier_apply(modifier='dc')
    CORPO.vertex_groups.remove(CORPO.vertex_groups['detalhe'])
bpy.ops.object.shade_smooth()
me = CORPO.data
log('corpo final:', len(me.vertices), 'vértices', sum(len(p.vertices) - 2 for p in me.polygons), 'triângulos')

# ================================================================================================== ARMATURA
arm_d = bpy.data.armatures.new('Monstro'); ARM = bpy.data.objects.new('Monstro', arm_d); cena.collection.objects.link(ARM)
bpy.context.view_layer.objects.active = ARM; bpy.ops.object.mode_set(mode='EDIT')
for n, pai, h, t, rw, tau in OSSOS:
    eb = arm_d.edit_bones.new(n); eb.head = h; eb.tail = t; eb.roll = 0
for n, pai, *_ in OSSOS:
    if pai: arm_d.edit_bones[n].parent = arm_d.edit_bones[pai]
bpy.ops.object.mode_set(mode='OBJECT')
for b in arm_d.bones: b.use_deform = b.name != 'Raiz'

# ================================================================================================== PESOS (distância até a cápsula de cada osso)
def pesos_por_posicao(P, sem=()):
    """P: (n,3). Devolve (n,4) índices em OSSOS e (n,4) pesos normalizados. 'sem': ossos que não podem pegar estes pontos."""
    n = len(P); nb = len(OSSOS); D = np.full((n, nb), 1e9)
    for i, (nome, pai, h, t, rw, tau) in enumerate(OSSOS):
        if nome == 'Raiz' or nome in sem: continue
        a = np.array(h); b = np.array(t); ab = b - a; L2 = ab @ ab
        u = np.clip(((P - a) @ ab) / L2, 0, 1); C = a + u[:, None] * ab
        D[:, i] = np.linalg.norm(P - C, axis=1) - rw
    dmin = D.min(axis=1)
    taus = np.array([max(o[5], 1e-3) for o in OSSOS])
    W = np.exp(-np.maximum(D - dmin[:, None], 0) / taus[None, :])
    W[:, IDX['Raiz']] = 0
    for nome in sem: W[:, IDX[nome]] = 0
    top = np.argsort(-W, axis=1)[:, :4]
    w = np.take_along_axis(W, top, 1); w /= w.sum(axis=1, keepdims=True)
    return top, w

P = np.array([v.co[:] for v in me.vertices])
TOP, WT = pesos_por_posicao(P, sem=('Mandibula',))          # a pele do focinho fica na cabeça; a mandíbula é peça própria
KD = KDTree(len(P)); [KD.insert(Vector(p), i) for i, p in enumerate(P)]; KD.balance()
def aplicar_pesos(obj, top, w):
    for nome in DEFORMAM: obj.vertex_groups.new(name=nome)
    for vi in range(len(top)):
        for k in range(4):
            if w[vi, k] > 0.002: obj.vertex_groups[OSSOS[top[vi, k]][0]].add([vi], float(w[vi, k]), 'REPLACE')
def pesos_do_vizinho(Q):
    idx = [KD.find(Vector(q))[1] for q in Q]
    return TOP[idx], WT[idx]
def pesos_de_osso(n, nome):
    top = np.zeros((n, 4), int); top[:, 0] = IDX[nome]; w = np.zeros((n, 4)); w[:, 0] = 1
    return top, w

# ================================================================================================== COR DA PELE POR VÉRTICE
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
N = np.array([v.normal[:] for v in me.vertices])
ruido = lambda p, e: np.array([mnoise.noise(Vector(q) * e) for q in p])
r1 = ruido(P, 3.1); r2 = ruido(P + 5.3, 9.0); r3 = ruido(P + 11.7, 1.4)
x, y, z = P[:, 0], P[:, 1], P[:, 2]
_ed = np.array([[e.vertices[0], e.vertices[1]] for e in me.edges])
def suavizar(a, it=4):
    a = np.array(a, float)
    for _ in range(it):
        acc = np.zeros_like(a); cnt = np.zeros(len(a))
        np.add.at(acc, _ed[:, 0], a[_ed[:, 1]]); np.add.at(acc, _ed[:, 1], a[_ed[:, 0]]); np.add.at(cnt, _ed[:, 0], 1); np.add.at(cnt, _ed[:, 1], 1)
        a = 0.5 * a + 0.5 * acc / np.maximum(cnt, 1).reshape((-1,) + (1,) * (a.ndim - 1))
    return a
N = suavizar(N, 6); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)     # normais cruas têm ruído do tamanho do voxel
# fator de pelo (1 = peludo): quase tudo, menos rosto, peito/barriga, palmas, sola, ponta dos dedos e a cauda depois da base
fur = sstep(-0.70, -0.15, N[:, 2])
rosto = sstep(-0.62, -0.74, y) * sstep(1.98, 2.06, z) * sstep(2.44, 2.36, z) * sstep(0.30, 0.18, np.abs(x))
fur *= 1 - rosto
peito = sstep(0.40, 0.22, np.abs(x)) * sstep(-0.15, -0.55, N[:, 1]) * sstep(1.00, 1.20, z) * sstep(2.08, 1.95, z)
fur *= 1 - 0.85 * peito
fur *= 1 - sstep(1.25, 1.75, y) * (z < 1.0)                                              # cauda: pelo só na base
fur = np.clip(fur * (0.85 + 0.3 * r3), 0, 1)
fur[(z < 0.26) & (y < -0.55)] = 0                                                       # mãos
fur[(z < 0.13) & (y > -0.25) & (y < 0.55)] = 0                                          # pés
fur = np.clip(suavizar(fur, 8), 0, 1)
v1 = (0.90 + 0.12 * np.clip(r1, -1, 1))[:, None]                                         # só variação larga: ruído fino vira triângulos na malha decimada
pele = np.array([0.046, 0.086, 0.026])[None, :] * v1                                     # pele verde-oliva (peito, rosto)
pele = pele + np.array([0.016, 0.010, -0.003])[None, :] * sstep(0.2, 0.9, r3)[:, None]
musgo = np.array([0.034, 0.072, 0.017])[None, :] * (0.85 + 0.25 * np.clip(r1 * 0.5 + 0.5, 0, 1))[:, None]   # sob o pelo: escuro
barriga_cauda = sstep(0.0, -0.6, N[:, 2]) * sstep(1.0, 1.4, y)                            # escamas claras sob a cauda
pele = pele * (1 - barriga_cauda[:, None]) + np.array([0.10, 0.12, 0.05])[None, :] * barriga_cauda[:, None]
COR = suavizar(pele * (1 - fur[:, None]) + musgo * fur[:, None], 3)
COR *= (0.78 + 0.22 * sstep(0.05, 0.95, z / 2.4))[:, None]
for sg_ in (1, -1):
    d_ = np.linalg.norm(P - np.array([0.11 * sg_, -0.84, 2.30]), axis=1); COR *= (1 - 0.80 * sstep(0.10, 0.035, d_))[:, None]     # órbitas fundas
    d_ = np.linalg.norm(P - np.array([0.045 * sg_, -0.985, 2.215]), axis=1); COR *= (1 - 0.92 * sstep(0.045, 0.015, d_))[:, None]  # narinas
linha = sstep(0.02, 0.0, np.abs(z - 2.065)) * (y < -0.78) * (np.abs(x) < 0.20)
COR *= (1 - 0.7 * linha)[:, None]
COR = np.clip(COR, 0, 1)
ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[COR, np.ones(len(COR))].astype(np.float32).ravel())
me.color_attributes.active_color = ca
aplicar_pesos(CORPO, TOP, WT)

# ================================================================================================== MATERIAIS
def material(nome, rough=0.6, metal=0.0, vcol=True, cor=(1, 1, 1), emis=None, normal=None, nforca=1.0, dupla=False, spec=0.4, albedo=None, textura=None, recorte=False):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec
    if vcol:
        vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; nt.links.new(vc.outputs['Color'], b.inputs['Base Color'])
        img_ = albedo or textura
        if img_ is not None:
            ta = nt.nodes.new('ShaderNodeTexImage'); ta.image = img_; ta.interpolation = 'Linear'
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
            nt.links.new(vc.outputs['Color'], mx.inputs[6]); nt.links.new(ta.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
            if recorte: nt.links.new(ta.outputs['Alpha'], b.inputs['Alpha'])
    else: b.inputs['Base Color'].default_value = (*cor, 1)
    if emis: b.inputs['Emission Color'].default_value = (*emis[:3], 1); b.inputs['Emission Strength'].default_value = emis[3]
    if normal is not None:
        ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = normal; ti.interpolation = 'Linear'
        mp = nt.nodes.new('ShaderNodeNormalMap'); mp.inputs['Strength'].default_value = nforca; nt.links.new(ti.outputs['Color'], mp.inputs['Color']); nt.links.new(mp.outputs['Normal'], b.inputs['Normal'])
    m.use_backface_culling = not dupla
    if recorte: m.blend_method = 'CLIP'; m.alpha_threshold = 0.5
    return m
def textura_fios(tam=512):
    """albedo de pelo curto para a pele: milhares de fios verticais (que se repetem sem emenda). Com a UV em caixa, o eixo V
    aponta para baixo nos lados e na frente e para trás no alto: o pelo pintado 'escorre' na mesma direção dos cartões."""
    rng = np.random.default_rng(9); img = np.full((tam, tam), 0.80, np.float32)
    for _ in range(5200):
        x0 = rng.uniform(0, tam); y0 = rng.uniform(0, tam); L = rng.uniform(18, 70); br = rng.uniform(0.55, 1.30)
        sl = rng.uniform(-0.12, 0.12); wd = rng.choice((1, 1, 2))
        ts = np.arange(int(L)); xs = (x0 + sl * ts).astype(int) % tam; ys = (y0 + ts).astype(int) % tam
        val = br * (0.75 + 0.35 * ts / L)                                   # raiz mais escura, ponta mais clara
        img[ys, xs] = val
        if wd == 2: img[ys, (xs + 1) % tam] = val * 0.92
    from numpy.fft import fft2, ifft2
    k = np.zeros((tam, tam)); k[:2, :2] = 1; img = np.real(ifft2(fft2(img) * fft2(k) / 4))   # amacia 1 px
    img = 0.72 + (img - img.mean()) * 0.55 + 0.28
    ia = bpy.data.images.new('fios', tam, tam); ia.pixels = np.stack([img * 1.02, img, img * 0.88, np.ones_like(img)], -1).astype(np.float32).ravel(); ia.pack()
    return ia
ALBEDO_FIOS = textura_fios()
M_PELE = material('Pele', 0.78, spec=0.18, albedo=ALBEDO_FIOS)    # sem mapa de normais: com a UV em caixa ele quebrava a luz em retalhos
def textura_pelo(w=256, h=512):
    """mecha de pelo: fibras finas e separadas que afinam até a ponta, cada uma começa numa altura diferente (raiz irregular,
    sem a borda reta do cartão) e vai do escuro na raiz ao claro amarelado na ponta. Só numpy."""
    rng = np.random.default_rng(21); SS = 3; W, H = w * SS, h * SS
    A = np.zeros((H, W), np.float32); G = np.zeros((H, W), np.float32)
    for lock in range(7):
        cx = (lock + 0.5) / 7 * W + rng.normal(0, W * 0.02); alc = rng.uniform(0.55, 1.0)
        for f in range(34):
            x0 = cx + rng.normal(0, W * 0.035); y0 = rng.uniform(0.0, 0.30) * H; L = alc * rng.uniform(0.6, 1.0) * (H - y0)
            sw = rng.uniform(-0.07, 0.07) * W; fase = rng.uniform(0, 6.28); br = rng.uniform(0.6, 1.0); n = 80
            for i in range(n):
                t = i / (n - 1); yv = y0 + t * L; xv = x0 + sw * t + 0.01 * W * math.sin(fase + t * 5) * t
                r = (1.0 - 0.80 * t) * 2.0 * SS * 0.55 + 0.30 * SS * 0.5
                x0i, x1i, y0i, y1i = max(0, int(xv - r - 1)), min(W, int(xv + r + 2)), max(0, int(yv - r - 1)), min(H, int(yv + r + 2))
                if x1i <= x0i or y1i <= y0i: continue
                yy, xx = np.mgrid[y0i:y1i, x0i:x1i]; m = (xx - xv) ** 2 + (yy - yv) ** 2 <= r * r
                A[y0i:y1i, x0i:x1i][m] = 1.0; G[y0i:y1i, x0i:x1i][m] = br * (0.22 + 0.78 * t ** 0.9)
    Gs = (G * (A > 0)).reshape(h, SS, w, SS).mean((1, 3)); A = A.reshape(h, SS, w, SS).mean((1, 3)); G = Gs / np.maximum(A, 1e-3)
    a = np.stack([G * 1.02, G, G * 0.80, A], -1); a = np.flipud(np.clip(a, 0, 1)).astype(np.float32)     # ponta puxa para o amarelo
    ib = bpy.data.images.new('mecha', w, h, alpha=True); ib.pixels = a.ravel(); ib.alpha_mode = 'STRAIGHT'; ib.pack(); return ib
TEX_PELO = textura_pelo()
M_PELO = material('Pelo', 0.9, dupla=True, spec=0.08, textura=TEX_PELO, recorte=True)
M_OSSO = material('Espinhos', 0.55, spec=0.25)
M_DENTE = material('Dentes', 0.35, vcol=False, cor=(0.60, 0.55, 0.40))
M_OLHO = material('Olhos', 0.2, vcol=False, cor=(0.5, 0.9, 0.1), emis=(0.45, 1.0, 0.04, 1.4))
M_BOCA = material('Boca', 0.45, vcol=False, cor=(0.42, 0.06, 0.08))
M_FENDA = material('Fendas', 0.5, vcol=False, cor=(0.025, 0.02, 0.018), emis=(0.0, 0.0, 0.0, 0.0))
CORPO.data.materials.append(M_PELE)
# UV só para as escamas (a cor vem dos vértices). Projeção em caixa por face (eixo dominante da normal): o "smart project" deixava ilhas
# degeneradas no topo dos ombros, e o mapa de normais virava uma cratera preta ali.
def uv_caixa(ob, rep=0.45):
    me_ = ob.data; uv_ = me_.uv_layers.new(name='UVMap'); me_.uv_layers.active = uv_
    np_ = len(me_.polygons); lt = np.zeros(np_, int); me_.polygons.foreach_get('loop_total', lt)
    pn = np.zeros(np_ * 3); me_.polygons.foreach_get('normal', pn); pn = pn.reshape(-1, 3)
    lv = np.zeros(len(me_.loops), int); me_.loops.foreach_get('vertex_index', lv)
    co = np.zeros(len(me_.vertices) * 3); me_.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    ax = np.abs(pn).argmax(1)[np.repeat(np.arange(np_), lt)]; Q = co[lv] / rep      # uma repetição do mapa = 0,45 m
    u = np.where(ax == 0, Q[:, 1], Q[:, 0]); v = np.where(ax == 2, Q[:, 1], Q[:, 2])
    uv_.data.foreach_set('uv', np.stack([u, v], 1).ravel().astype(np.float32))
uv_caixa(CORPO)

# ================================================================================================== PEÇAS SOLTAS (mesclam por material)
def nova_peca(nome, mat):
    b = bmesh.new(); return {'bm': b, 'nome': nome, 'mat': mat}
def fechar_peca(pc, osso=None, cor_fixa=None, cores=None):
    b = pc['bm']; bmesh.ops.recalc_face_normals(b, faces=b.faces)
    msh = bpy.data.meshes.new(pc['nome']); b.to_mesh(msh); b.free()
    ob = bpy.data.objects.new(pc['nome'], msh); cena.collection.objects.link(ob)
    n = len(msh.vertices); pos = np.array([v.co[:] for v in msh.vertices]) if n else np.zeros((0, 3))
    if cores is None: cores = np.tile(np.array(cor_fixa if cor_fixa else (1, 1, 1)), (n, 1))
    ca = msh.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[cores, np.ones(n)].astype(np.float32).ravel())
    msh.color_attributes.active_color = ca
    top, w = pesos_de_osso(n, osso) if osso else pesos_do_vizinho(pos)
    aplicar_pesos(ob, top, w); msh.materials.append(pc['mat']); ob.data.polygons.foreach_set('use_smooth', [True] * len(ob.data.polygons))
    return ob

def cone_curvo(b, base, direc, comp, rb, curva=Vector((0, 0, 0)), seg=5, nan=5):
    """lâmina cônica curva (garra, dente, espinho). Devolve os vértices."""
    d = Vector(direc).normalized(); ref = Vector((1, 0, 0)) if abs(d.x) < 0.85 else Vector((0, 1, 0))
    u = (ref - d * ref.dot(d)).normalized(); v = d.cross(u); vs = []; rows = []
    for i in range(nan):
        t = i / (nan - 1); r = rb * (1 - t) ** 0.9 + 0.001; c = Vector(base) + d * comp * t + Vector(curva) * (t * t)
        row = [b.verts.new(c + u * math.cos(2 * math.pi * k / seg) * r + v * math.sin(2 * math.pi * k / seg) * r) for k in range(seg)]
        rows.append(row); vs += row
    tip = b.verts.new(Vector(base) + d * comp + Vector(curva)); vs.append(tip)
    for i in range(nan - 1):
        for k in range(seg): b.faces.new((rows[i][k], rows[i][(k + 1) % seg], rows[i + 1][(k + 1) % seg], rows[i + 1][k]))
    for k in range(seg): b.faces.new((rows[-1][(k + 1) % seg], rows[-1][k], tip))
    b.faces.new(list(reversed(rows[0])))
    return vs

def placa(b, base, cima, longo, alt, meio_comp, meio_esp, seg=10, nan=5):
    """placa dorsal de réptil: lâmina achatada (fina de lado, larga ao longo da coluna) que afina e se curva para trás."""
    up = Vector(cima).normalized(); a = Vector(longo); a = (a - up * a.dot(up)).normalized(); s = up.cross(a).normalized()
    rows = []; vs = []
    for i in range(nan):
        t = i / (nan - 1); c = Vector(base) + up * alt * t + a * (alt * 0.38 * t * t)
        la = meio_comp * (1 - t) ** 0.75 + 0.004; le = meio_esp * (1 - t) ** 0.6 + 0.002
        row = []
        for k in range(seg):
            th = 2 * math.pi * k / seg; lob = 1.0 + 0.18 * math.sin(th * 3)        # borda levemente serrilhada
            row.append(b.verts.new(c + a * math.cos(th) * la * lob + s * math.sin(th) * le))
        rows.append(row); vs += row
    tip = b.verts.new(Vector(base) + up * alt * 1.06 + a * alt * 0.45); vs.append(tip)
    for i in range(nan - 1):
        for k in range(seg): b.faces.new((rows[i][k], rows[i][(k + 1) % seg], rows[i + 1][(k + 1) % seg], rows[i + 1][k]))
    for k in range(seg): b.faces.new((rows[-1][(k + 1) % seg], rows[-1][k], tip))
    b.faces.new(list(reversed(rows[0])))
    return vs

bvh = BVHTree.FromObject(CORPO, bpy.context.evaluated_depsgraph_get())
def superficie(o, d, longe=6.0):
    hit = bvh.ray_cast(Vector(o), Vector(d).normalized(), longe)
    return (hit[0], hit[1]) if hit[0] is not None else (None, None)

pc = nova_peca('detalhes', M_OSSO); GRUPOS = []          # (lista de vértices, tipo, parâmetro) para colorir depois
# ---- placas dorsais: da nuca à pelve (raio de cima), depois ao longo da cauda
ys = np.arange(-0.30, 0.78, 0.085)
for i, yy in enumerate(ys):
    p, n = superficie((0, yy, 4.0), (0, 0, -1))
    if p is None: continue
    t = (yy + 0.30) / 1.08
    alt = 0.16 + 0.15 * math.sin(math.pi * min(1, t * 1.25 + 0.15))          # maiores sobre a corcunda e o meio das costas
    up = (n * 0.75 + Vector((0, 0.35, 0.55))).normalized()
    GRUPOS.append((placa(pc['bm'], p - n * 0.03, up, Vector((0, 1, -0.4)), alt, 0.075 + 0.25 * alt, 0.022), 'placa', alt))
ac = 0.0; prox = 0.30
for i in range(len(CAUDA) - 1):
    a_, ra = Vector(CAUDA[i][0]), CAUDA[i][1]; b_, rb_ = Vector(CAUDA[i + 1][0]), CAUDA[i + 1][1]; Ls = (b_ - a_).length
    while prox <= ac + Ls:
        t = (prox - ac) / Ls; c = a_.lerp(b_, t); r = ra + (rb_ - ra) * t; tg = (b_ - a_).normalized()
        up = (Vector((0, 0, 1)) - tg * tg.z).normalized(); alt = 0.04 + 0.62 * r
        GRUPOS.append((placa(pc['bm'], c + up * r * 0.80, up, tg, alt, 0.05 + 0.25 * alt, 0.016), 'placa', alt))
        prox += 0.11 + 0.45 * r
    ac += Ls
for yy in (-0.16, -0.04, 0.08, 0.20, 0.32):                                   # espinhos menores ao lado das placas (como na referência)
    for sg in (1, -1):
        p, n = superficie((0.16 * sg, yy, 4.0), (0, 0, -1))
        if p is None: continue
        dr = (n * 0.8 + Vector((0.25 * sg, 0.5, 0.2))).normalized()
        GRUPOS.append((cone_curvo(pc['bm'], p - n * 0.02, dr, 0.10, 0.03, curva=Vector((0, 0.03, -0.01)), seg=5, nan=3), 'placa', 0.10))
# ---- chifres: anelados, saem do alto da cabeça, sobem, curvam para trás e a ponta volta para cima
def chifre(sg):
    pts = [V(0.19 * sg, -0.62, 2.50), V(0.31 * sg, -0.60, 2.73), V(0.37 * sg, -0.38, 2.86), V(0.31 * sg, -0.44, 3.03)]
    n = 22; seg = 8; rows = []
    def bez(t):
        a, b2, c, d = pts; return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b2 + 3 * (1 - t) * t * t * c + t ** 3 * d
    for i in range(n):
        t = i / (n - 1); c = bez(t); tg = (bez(min(1, t + 0.02)) - bez(max(0, t - 0.02))).normalized()
        ref = Vector((1, 0, 0)); u = (ref - tg * ref.dot(tg)).normalized(); v = tg.cross(u)
        r = (0.058 * (1 - t) ** 0.85 + 0.006) * (1 + 0.12 * math.sin(i * 1.8))
        rows.append([pc['bm'].verts.new(c + u * math.cos(2 * math.pi * k / seg) * r + v * math.sin(2 * math.pi * k / seg) * r) for k in range(seg)])
    for i in range(n - 1):
        for k in range(seg): pc['bm'].faces.new((rows[i][k], rows[i][(k + 1) % seg], rows[i + 1][(k + 1) % seg], rows[i + 1][k]))
    tip = pc['bm'].verts.new(bez(1.0) + (bez(1.0) - bez(0.96)).normalized() * 0.03)
    for k in range(seg): pc['bm'].faces.new((rows[-1][(k + 1) % seg], rows[-1][k], tip))
    pc['bm'].faces.new(list(reversed(rows[0])))
    GRUPOS.append(([v for r in rows for v in r] + [tip], 'chifre', 0))
chifre(1); chifre(-1)
# ---- unhas das mãos (dedos dobrados) e dos pés
for sg in (1, -1):
    for dx in (-0.09, -0.03, 0.03, 0.09):
        GRUPOS.append((cone_curvo(pc['bm'], V((0.76 + dx * 1.15) * sg, -0.93, 0.075), V(0, -0.8, -0.55), 0.06, 0.03, Vector((0, -0.005, -0.012)), seg=5, nan=3), 'unha', 0))
    GRUPOS.append((cone_curvo(pc['bm'], V((0.76 - 0.18) * sg, -0.84, 0.095), V(-0.2 * sg, -0.8, -0.5), 0.05, 0.026, seg=5, nan=3), 'unha', 0))
    for dx in (-0.06, 0.0, 0.06, 0.11):
        GRUPOS.append((cone_curvo(pc['bm'], V((0.48 + dx * 1.2) * sg, -0.175, 0.04), V(0, -1, -0.35), 0.055, 0.028, Vector((0, 0, -0.01)), seg=5, nan=3), 'unha', 0))
    GRUPOS.append((cone_curvo(pc['bm'], V((0.48 - 0.22) * sg, -0.06, 0.05), V(-0.35 * sg, -0.9, -0.25), 0.055, 0.03, seg=5, nan=3), 'unha', 0))
b = pc['bm']; b.verts.ensure_lookup_table(); b.verts.index_update()
cores = np.zeros((len(b.verts), 3))
for vs, tipo, par in GRUPOS:
    base = vs[0].co.copy()
    for v in vs:
        if tipo == 'placa':
            t = float(np.clip((v.co - base).length / max(par, 0.05), 0, 1)); cores[v.index] = np.array([0.022, 0.040, 0.016]) * (1 - t) + np.array([0.11, 0.12, 0.075]) * t
        elif tipo == 'chifre':
            t = float(np.clip((v.co.z - 2.50) / 0.50, 0, 1)); cores[v.index] = np.array([0.030, 0.036, 0.020]) * (1 - t) + np.array([0.20, 0.17, 0.11]) * t
        else:
            cores[v.index] = (0.05, 0.045, 0.03) if (v.co - base).length < 0.015 else (0.20, 0.18, 0.13)
OB_ESP = fechar_peca(pc, cores=cores)
posE = np.array([v.co[:] for v in OB_ESP.data.vertices])
for i, p in enumerate(posE):                                                # chifres e unhas seguem o osso certo
    alvo = None
    if p[2] > 2.47 and p[1] < -0.35 and 0.12 < abs(p[0]) < 0.5: alvo = 'Cabeca'
    elif p[2] < 0.16 and p[1] < -0.78 and abs(p[0]) > 0.45: alvo = 'Dedos.' + ('L' if p[0] > 0 else 'R')
    elif p[2] < 0.10 and -0.30 < p[1] < 0.0 and abs(p[0]) > 0.2: alvo = 'Artelhos.' + ('L' if p[0] > 0 else 'R')
    if alvo:
        for g in OB_ESP.vertex_groups: g.remove([i])
        OB_ESP.vertex_groups[alvo].add([i], 1.0, 'REPLACE')

# ---- dentes: presas grandes, incisivos e molares (os de baixo seguem a mandíbula). Boca entreaberta no repouso.
pcd_c = nova_peca('dentes_cabeca', M_DENTE); pcd_m = nova_peca('dentes_mandibula', M_DENTE)
for sg in (1, -1):
    cone_curvo(pcd_c['bm'], V(0.092 * sg, -0.91, 2.075), V(0.03 * sg, -0.12, -1), 0.13, 0.026, Vector((0, -0.012, 0)), seg=6, nan=4)
    cone_curvo(pcd_m['bm'], V(0.105 * sg, -0.89, 1.965), V(0.0, -0.15, 1), 0.105, 0.024, Vector((0, -0.015, 0)), seg=6, nan=4)
    for i in range(3):
        cone_curvo(pcd_c['bm'], V((0.022 + 0.026 * i) * sg, -0.955 + 0.006 * i * i, 2.07), V(0, -0.1, -1), 0.042, 0.014, seg=5, nan=3)
        cone_curvo(pcd_m['bm'], V((0.022 + 0.025 * i) * sg, -0.925 + 0.006 * i * i, 1.965), V(0, -0.1, 1), 0.036, 0.013, seg=5, nan=3)
        cone_curvo(pcd_c['bm'], V(0.12 * sg, -0.84 + 0.05 * i, 2.08), V(0, 0, -1), 0.035, 0.016, seg=5, nan=3)
        cone_curvo(pcd_m['bm'], V(0.115 * sg, -0.82 + 0.05 * i, 1.975), V(0, 0, 1), 0.032, 0.016, seg=5, nan=3)
OB_DC = fechar_peca(pcd_c, osso='Cabeca'); OB_DM = fechar_peca(pcd_m, osso='Mandibula')
# ---- mandíbula (peça própria, gira na dobradiça) com lábio de baixo e língua
pcj = nova_peca('mandibula', M_PELE)
for sg in (1, -1): rcone((0.14 * sg, -0.56, 2.04), (0.09 * sg, -0.85, 1.93), 0.06, 0.062, ex=1.0, ey=0.8, alvo=pcj['bm'], seg=12, ncap=3)
rcone((0.095, -0.87, 1.93), (-0.095, -0.87, 1.93), 0.064, 0.064, ex=1.0, ey=0.8, alvo=pcj['bm'], seg=12, ncap=3)
bmesh.ops.create_uvsphere(pcj['bm'], u_segments=14, v_segments=8, radius=1.0, matrix=Matrix.Translation((0, -0.90, 1.92)) @ Matrix.Diagonal((0.12, 0.07, 0.05, 1)))
bmesh.ops.create_uvsphere(pcj['bm'], u_segments=14, v_segments=8, radius=1.0, matrix=Matrix.Translation((0, -0.91, 1.955)) @ Matrix.Diagonal((0.13, 0.05, 0.03, 1)))
bmesh.ops.create_uvsphere(pcj['bm'], u_segments=14, v_segments=8, radius=1.0, matrix=Matrix.Translation((0, -0.72, 1.99)) @ Matrix.Diagonal((0.10, 0.16, 0.035, 1)))   # língua
jm = bpy.data.meshes.new('mandibula_m'); bmesh.ops.recalc_face_normals(pcj['bm'], faces=pcj['bm'].faces); pcj['bm'].to_mesh(jm); pcj['bm'].free()
OB_J = bpy.data.objects.new('mandibula', jm); cena.collection.objects.link(OB_J)
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = OB_J; OB_J.select_set(True)
rj = OB_J.modifiers.new('rj', 'REMESH'); rj.mode = 'VOXEL'; rj.voxel_size = VOXEL * 0.6; rj.adaptivity = 0.0
bpy.ops.object.modifier_apply(modifier='rj'); bpy.ops.object.shade_smooth()
nj = len(OB_J.data.vertices); pj = np.array([v.co[:] for v in OB_J.data.vertices])
cj = np.tile(np.array([0.046, 0.086, 0.026]), (nj, 1))
cj[(pj[:, 2] > 1.975) & (np.abs(pj[:, 0]) < 0.13) & (pj[:, 1] > -0.88)] = np.array([0.30, 0.045, 0.06])   # língua
caj = OB_J.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); caj.data.foreach_set('color', np.c_[cj, np.ones(nj)].astype(np.float32).ravel()); OB_J.data.color_attributes.active_color = caj
tj, wj = pesos_de_osso(nj, 'Mandibula'); aplicar_pesos(OB_J, tj, wj); OB_J.data.materials.append(M_PELE); uv_caixa(OB_J)
# ---- fundo da boca, olhos e guelras
pcg = nova_peca('boca_fundo', M_BOCA)
bmesh.ops.create_uvsphere(pcg['bm'], u_segments=12, v_segments=8, radius=1.0, matrix=Matrix.Translation((0, -0.74, 2.03)) @ Matrix.Diagonal((0.15, 0.14, 0.05, 1)))
OB_G = fechar_peca(pcg, osso='Cabeca', cor_fixa=(1, 1, 1))
pco = nova_peca('olhos', M_OLHO)
for sg in (1, -1): bmesh.ops.create_uvsphere(pco['bm'], u_segments=14, v_segments=10, radius=1.0, matrix=Matrix.Translation((0.11 * sg, -0.84, 2.30)) @ Matrix.Diagonal((0.024, 0.020, 0.019, 1)))
OB_O = fechar_peca(pco, osso='Cabeca', cor_fixa=(1, 1, 1))
pcf = nova_peca('fendas', M_FENDA); pcl = nova_peca('labios', M_PELE)
for sg in (1, -1):
    for k in range(0 if '--sem-fendas' in arg else 5):                     # 5 fendas verticais lado a lado na lateral do pescoço
        hit = bvh.find_nearest(Vector((0.38 * sg, -0.44 + 0.055 * k, 2.13 - 0.012 * k)))
        if hit[0] is None: continue
        p, n = hit[0], hit[1]
        ax = Vector((0, 0.30, 1.0)).normalized()
        side = n.cross(ax).normalized(); axs = side.cross(n).normalized()
        M = Matrix(((side.x, axs.x, n.x, p.x), (side.y, axs.y, n.y, p.y), (side.z, axs.z, n.z, p.z), (0, 0, 0, 1)))
        bmesh.ops.create_uvsphere(pcf['bm'], u_segments=10, v_segments=6, radius=1.0, matrix=M @ Matrix.Translation((0, 0, 0.004)) @ Matrix.Diagonal((0.010, 0.070, 0.016, 1)))
        bmesh.ops.create_uvsphere(pcl['bm'], u_segments=12, v_segments=6, radius=1.0, matrix=M @ Matrix.Translation((0, 0, -0.012)) @ Matrix.Diagonal((0.024, 0.085, 0.026, 1)))
OB_F = fechar_peca(pcf, cor_fixa=(1, 1, 1)); OB_L = fechar_peca(pcl, cor_fixa=(0.038, 0.072, 0.021)); uv_caixa(OB_L)

# ================================================================================================== PELO (cartões com textura de mecha)
def cartoes():
    random.seed(11)
    me2 = CORPO.data; me2.calc_loop_triangles()
    tris = me2.loop_triangles; Pv = P
    area = np.array([t.area for t in tris]); fm = np.array([fur[list(t.vertices)].mean() for t in tris])
    Ct = np.array([Pv[list(t.vertices)].mean(0) for t in tris])
    dens = np.where((np.abs(Ct[:, 0]) > 0.5) & (Ct[:, 2] < 1.3) & (Ct[:, 1] < 0.0), 0.65, 1.0)        # braços já cobrem fácil
    dens = np.where((Ct[:, 1] < -0.40) & (Ct[:, 2] > 2.0), 1.5, dens)                                  # cabeça: mais denso
    dens = np.where((np.abs(Ct[:, 0]) < 0.5) & (Ct[:, 2] > 1.1), dens * 1.35, dens)                    # tronco e corcunda
    prob = area * dens * (fm > 0.30) * (fm ** 1.2); prob /= prob.sum()
    escolhe = np.random.default_rng(5).choice(len(tris), size=TUFOS, p=prob)
    b = bmesh.new(); cores = []; lay = b.loops.layers.uv.new('UVMap')
    g = Vector((0, 0.35, -0.94)).normalized()                               # o pelo cai para baixo e um pouco para trás
    for ti in escolhe:
        t = tris[ti]; vi = list(t.vertices); w = np.random.dirichlet([1, 1, 1])
        p = sum((Vector(Pv[v]) * wi for v, wi in zip(vi, w)), Vector()); n = sum((Vector(N[v]) * wi for v, wi in zip(vi, w)), Vector()).normalized()
        f = float(np.array(fur[vi]).dot(w)); base = np.array(COR[vi]).T.dot(w)
        regiao = 1.0
        if p.y < -0.40 and p.z > 2.0: regiao = 0.75                                # cabeça: curto
        elif abs(p.x) > 0.55 and 0.3 < p.z < 1.25: regiao = 1.25                  # antebraços: desgrenhado
        elif abs(p.x) > 0.45 and p.z >= 1.25: regiao = 1.10                       # ombros e braços
        elif p.z < 0.9 and p.y > -0.2: regiao = 0.85                              # pernas
        L = random.uniform(0.09, 0.18) * regiao * (0.6 + 0.4 * f); Wd = L * random.uniform(0.6, 0.9)
        tg = (g - n * g.dot(n)); k = min(1.0, tg.length / 0.45); k = k * k * (3 - 2 * k)
        tg = tg.normalized() if tg.length > 1e-4 else Vector((0, 1, 0))
        # onde a direção do pelo some (redemoinho: no alto da cabeça e da corcunda) ele fica em pé para não deixar careca
        ru = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
        d = (tg * 0.80 * k + n * (0.55 + 0.55 * (1 - k)) + ru * (0.18 + 0.30 * (1 - k))).normalized()
        sd = n.cross(d)
        sd = sd.normalized() if sd.length > 1e-4 else Vector((1, 0, 0))
        p0 = p - n * 0.015; droop = Vector((0, 0.02, -0.08)) * (L / 0.15)
        rows = [(p0, 0.0), (p0 + d * L * 0.5 + droop * 0.25, 0.5), (p0 + d * L + droop, 1.0)]
        flip = random.random() < 0.5
        vs = []
        for (c, tt) in rows:
            ww = Wd * (0.5 - 0.18 * tt)
            vs.append((b.verts.new(c - sd * ww), b.verts.new(c + sd * ww), tt))
        for k in range(2):
            fa = b.faces.new((vs[k][0], vs[k][1], vs[k + 1][1], vs[k + 1][0]))
            for lp in fa.loops:
                vtx = lp.vert; tt = [vs[j][2] for j in range(3) if vtx in (vs[j][0], vs[j][1])][0]; lado = 0.0 if any(vtx == vs[j][0] for j in range(3)) else 1.0
                lp[lay].uv = ((1 - lado) if flip else lado, 1.0 - tt)
        tint = np.clip(base * np.array([2.5, 2.3, 1.7]) + np.array([0.022, 0.022, 0.0]) * random.uniform(0.5, 1.5), 0, 1)
        for (v0, v1, tt) in vs: cores += [tint, tint]
    return b, np.array(cores)
bf, cf = cartoes(); mf = bpy.data.meshes.new('pelo'); bf.to_mesh(mf); bf.free()
OB_PELO = bpy.data.objects.new('pelo', mf); cena.collection.objects.link(OB_PELO)
caf = mf.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); caf.data.foreach_set('color', np.c_[cf, np.ones(len(cf))].astype(np.float32).ravel()); mf.color_attributes.active_color = caf
posF = np.array([v.co[:] for v in mf.vertices]); tF, wF = pesos_do_vizinho(posF); aplicar_pesos(OB_PELO, tF, wF); mf.materials.append(M_PELO)
mf.polygons.foreach_set('use_smooth', [True] * len(mf.polygons))
log('pelo:', len(mf.polygons), 'quads')

# ================================================================================================== PARENTESCO COM A ARMADURA
TODOS = [CORPO, OB_PELO, OB_ESP, OB_DC, OB_DM, OB_J, OB_G, OB_O, OB_F, OB_L]
for ob in TODOS:
    ob.parent = ARM; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = ARM
    ob.matrix_parent_inverse = ARM.matrix_world.inverted()
tri = sum(len(o.data.polygons) for o in TODOS if o.type == 'MESH'); log('TOTAL de faces (triângulos aprox.):', tri)
for o, nm in ((CORPO, 'Corpo'), (OB_PELO, 'Pelo'), (OB_ESP, 'Detalhes'), (OB_J, 'Mandibula')): o.name = nm

# ================================================================================================== ANIMAÇÕES
if ANIM:
    exec(compile(open(os.path.join(AQUI, 'animar_monstro.py')).read(), 'animar_monstro.py', 'exec'))

# ================================================================================================== EXPORTAR
bpy.ops.object.select_all(action='DESELECT')
for o in [ARM] + TODOS: o.select_set(True)
bpy.context.view_layer.objects.active = ARM
bpy.ops.export_scene.gltf(filepath=SAIDA, use_selection=True, export_format='GLB', export_skins=True, export_animations=ANIM,
                          export_animation_mode='ACTIONS', export_force_sampling=True, export_optimize_animation_size=True,
                          export_normals=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_apply=False,
                          export_image_format='AUTO', export_yup=True)
log('GLB', SAIDA, round(os.path.getsize(SAIDA) / 1e6, 2), 'MB')
if BLEND: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(BLEND))

# ================================================================================================== PRÉVIAS (pedestal de ficção científica, fundo escuro)
if PREVIA:
    exec(compile(open(os.path.join(AQUI, 'previa_monstro.py')).read(), 'previa_monstro.py', 'exec'))
