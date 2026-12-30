"""Short do macaco na mala do carro: o que é comum às cenas (macaco com esqueleto, perua com tampa, cacho de banana, turista, sítio na estrada e casa). Usa as ajudas dos outros Shorts."""
import bpy, os, sys, math, random, json, importlib.util, numpy as np, bmesh
from mathutils import Vector, Matrix, Quaternion
AQ = os.path.dirname(os.path.abspath(__file__)); _j = json.load(open(AQ + '/../linha.json'))['cenas']; os.environ.setdefault('TORRE', '/tmp/claude-0/s/667494073717/scratchpad/macaco')
_s = importlib.util.spec_from_file_location('base_torre', AQ + '/../../torre_vendida/blender/base.py'); BT = importlib.util.module_from_spec(_s); _s.loader.exec_module(BT); BE, BB, BR = BT.BE, BT.BB, BT.BR
TX = AQ + '/tex/'; LI = _j; BT.LI = BR.LI = BB.BG.LI = BB.LI = BE.LI = LI; BT.TX = BR.TX = BB.TX = TX; globals().update({k: v for k, v in vars(BT).items() if not k.startswith('_') and k not in ('AQ', 'TX', 'LI')})
import atuar, estudio as E, cenarios as K, quarto as q, poses as PO
from atuar import rot, un, entre
rad = math.radians; Z = np.array([0, 0, 1.]); N3 = lambda *a: np.array(a, float); CINE = AQ + '/../../biblioteca3d/personagens/realistas/cinema/'
cor = lambda n, c, r=.6, m=0, **k: D.materials.get(n) or K.cor(n, c, r, m, **k)
def carrega(arq, so=None):
    """traz os objetos de um .blend pronto"""
    with bpy.data.libraries.load(f'{ES}/{arq}.blend') as (a, b): b.objects = [n for n in a.objects if so is None or so(n)]; b.actions = list(a.actions)
    [q.colecao('modelos').objects.link(o) for o in b.objects]; bpy.context.view_layer.update(); return {o.name: o for o in b.objects}
# ================================================================ o macaco
PALP = 40
class Macaco:
    """macaco escaneado com esqueleto (Arif, CC BY). M = matrizes dos ossos no mundo; mistura as animações do modelo, põe no lugar, mira mãos e pés e grava tudo em chaves"""
    def __init__(s, esc=1.12, nome='mc'):
        O = carrega('macaco'); s.v = O['macaco']; s.arm = O['mc_arm']; s.O = O; s.esc = esc; s.arm.animation_data_clear(); b = [x for x in s.arm.data.bones]; or_ = []
        def desce(x): or_.append(x); [desce(c) for c in x.children]
        [desce(x) for x in b if x.parent is None]; s.b = or_; s.nm = [x.name for x in or_]; curto = lambda n: n.rsplit('_', 1)[0]; s.ix = {curto(n): i for i, n in enumerate(s.nm)}; s.pai = [s.nm.index(x.parent.name) if x.parent else -1 for x in or_]; s.R0 = np.array([np.array(x.matrix_local) for x in or_]); s.rl = np.array([np.linalg.inv(s.R0[p]) @ s.R0[i] if p >= 0 else s.R0[i] for i, p in enumerate(s.pai)])
        s.desc = [[i] for i in range(len(or_))]; [s.desc[p].extend(s.desc[i]) for i in range(len(or_) - 1, -1, -1) if (p := s.pai[i]) >= 0]; s.ac = {a.name: a for a in D.actions if '|' not in a.name}; s.cv_ = {}; s.K = {}; s.M = s.R0.copy()
        for n in ('mc_pele', 'mc_pelo', 'mc_olho', 'mc_boca'):
            o = O[n]; o['viva'] = 1; m = o.data.materials[0]
            if n == 'mc_pelo': m['recorte'] = 1
            while len(o.data.uv_layers) > 1: o.data.uv_layers.remove(o.data.uv_layers[-1])
        for n, (r_, sp) in dict(mc_pele=(.52, .4), mc_pelo=(.62, .35), mc_olho=(.06, .7), mc_boca=(.28, .5)).items():
            nt = O[n].data.materials[0].node_tree; b_ = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); [nt.links.remove(l) for l in list(b_.inputs['Roughness'].links) + list(b_.inputs['Metallic'].links)]; b_.inputs['Roughness'].default_value = r_; b_.inputs['Metallic'].default_value = 0; b_.inputs['Specular IOR Level'].default_value = sp
        s.pal = {l: np.linalg.inv(s.R0[s.ix['Hand.' + l]][:3, :3]) @ N3(0, 0, -1) for l in 'LR'}; s.dd = {l: np.linalg.inv(s.R0[s.ix['Hand.' + l]][:3, :3]) @ un(s.R0[s.ix['Middle1.' + l]][:3, 3] - s.R0[s.ix['Hand.' + l]][:3, 3]) for l in 'LR'}
    # ---- animações do modelo
    def _cur(s, a):
        if a not in s.cv_:
            d = {}
            for f in s.ac[a].fcurves: n = f.data_path.split('"')[1]; d.setdefault((s.nm.index(n), f.data_path.rsplit('.', 1)[1]), {})[f.array_index] = f
            s.cv_[a] = d
        return s.cv_[a]
    def amostra(s, a, t, laco=True):
        """pose local (deslocamento, giro, escala) da animação a no tempo t (s)"""
        n = len(s.nm); f0, f1 = s.ac[a].frame_range; f = t * 24; f = f0 + (f % (f1 - f0)) if laco else min(max(f, f0), f1); L, Q, S = np.zeros((n, 3)), np.tile([1., 0, 0, 0], (n, 1)), np.ones((n, 3))
        for (i, c), d in s._cur(a).items():
            A = L if c == 'location' else Q if c == 'rotation_quaternion' else S if c == 'scale' else None
            if A is not None:
                for k, fc in d.items(): A[i, k] = fc.evaluate(f)
        Q /= np.linalg.norm(Q, axis=1, keepdims=True)
        if not hasattr(s, 'lid'): s.lid = None; r = s.amostra('SITTING_IDLE', .5); s.lid = [(i, r[0][i].copy(), r[1][i].copy(), r[2][i].copy()) for i in (s.ix[k + l] for k in ('LidUp.', 'LidLow.') for l in 'LR')]      # as animações piscam sozinhas: a pálpebra fica só com o rosto()
        for i, l_, q_, e_ in s.lid or (): L[i], Q[i], S[i] = l_, q_, e_
        return L, Q, S
    @staticmethod
    def mistura(a, b, k):
        q0, q1 = a[1], b[1] * np.sign((a[1] * b[1]).sum(1, keepdims=True) + 1e-9); Q = q0 * (1 - k) + q1 * k; return a[0] * (1 - k) + b[0] * k, Q / np.linalg.norm(Q, axis=1, keepdims=True), a[2] * (1 - k) + b[2] * k
    def poe(s, pose, pos=(0, 0, 0), giro=0, incl=0, rola=0, piv=(0, 0, .30), parado=True, quadril=False):
        """pose -> mundo. pos = ponto do chão entre os pés; giro 0 olha para -Y; incl levanta o peito em volta do piv; parado tira o passeio da animação"""
        L, Q, S = pose; w, x, y, z = Q.T; R = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3) * S[:, None, :]; B = np.tile(np.eye(4), (len(L), 1, 1)); B[:, :3, :3] = R; B[:, :3, 3] = L; M = np.empty_like(B); W = s.rl @ B
        for i, p in enumerate(s.pai): M[i] = M[p] @ W[i] if p >= 0 else W[i]
        if parado: c = M[s.ix['Pelvis']][:3, 3] - s.R0[s.ix['Pelvis']][:3, 3]; M[:, 0, 3] -= c[0]; M[:, 1, 3] -= c[1] + (s.R0[s.ix['Pelvis']][1, 3] if quadril else 0)      # quadril: pos passa a ser o ponto embaixo do quadril (sentado, pendurado)
        T = np.array(Matrix.Translation(pos) @ Matrix.Rotation(rad(giro), 4, 'Z') @ Matrix.Scale(s.esc, 4) @ Matrix.Translation(piv) @ Matrix.Rotation(rad(-incl), 4, 'X') @ Matrix.Rotation(rad(rola), 4, 'Y') @ Matrix.Translation(-Vector(piv))); s.M = T @ M; s.g = giro; return s
    # ---- mexer nos ossos (tudo no mundo)
    def P(s, n): return s.M[s.ix[n]][:3, 3].copy()
    def rlocal(s, n): R = s.M[s.ix[n]][:3, :3] / np.linalg.norm(s.M[s.ix[n]][:3, 0]); R0 = s.R0[s.ix[n]][:3, :3]; return R @ np.linalg.inv(R0)                       # giro do osso em relação ao repouso
    def gira(s, n, R): i = s.desc[s.ix[n]]; c = s.P(n); T = np.eye(4); T[:3, :3] = R; T[:3, 3] = c - R @ c; s.M[i] = T @ s.M[i]
    def anda(s, n, v): s.M[s.desc[s.ix[n]], :3, 3] += np.asarray(v, float)
    def dois(s, a, b, c, alvo, polo):
        """leva a ponta c ao alvo dobrando a-b para o lado do polo (direção)"""
        A, B, C, T = s.P(a), s.P(b), s.P(c), np.asarray(alvo, float); l1, l2 = np.linalg.norm(B - A), np.linalg.norm(C - B); d = T - A; D_ = min(np.linalg.norm(d), (l1 + l2) * .995); d = un(d); p = np.asarray(polo, float); p = un(p - d * (p @ d)); ca = (l1 * l1 + D_ * D_ - l2 * l2) / (2 * l1 * D_); ca = max(-1, min(1, ca)); nb = A + d * l1 * ca + p * l1 * math.sqrt(1 - ca * ca); s.gira(a, np.array(entre(B - A, nb - A))); s.gira(b, np.array(entre(s.P(c) - s.P(b), A + d * D_ - s.P(b)))); return s
    def mao(s, l, alvo, polo, dedos=None, palma=None, fecha=0, pol=None):
        """mão no alvo (punho); dedos = direção; palma = para onde olha; fecha 0..1"""
        s.dois('UpperArm.' + l, 'Forearm.' + l, 'Hand.' + l, alvo, polo); n = 'Hand.' + l
        if dedos is not None:
            R = s.M[s.ix[n]][:3, :3] / np.linalg.norm(s.M[s.ix[n]][:3, 0]); a0, b0 = un(R @ s.dd[l]), R @ s.pal[l]; b0 = un(b0 - a0 * (b0 @ a0)); a1 = un(np.asarray(dedos, float)); b1 = np.asarray(palma, float); b1 = un(b1 - a1 * (b1 @ a1)); B0, B1 = np.stack([a0, b0, np.cross(a0, b0)], 1), np.stack([a1, b1, np.cross(a1, b1)], 1); s.gira(n, B1 @ B0.T)
        s.dedos(l, fecha, pol); return s
    def cabo(s, l, c, eixo, palma, polo, fecha=.9, raio=.018):
        """segura um cabo: c = meio da mão no cabo; eixo = para onde fica o lado do indicador; palma = para onde olha a palma"""
        a = un(np.asarray(eixo, float)); p = np.asarray(palma, float); p = un(p - a * (p @ a)); m = np.cross(a, p) * (1 if l == 'L' else -1); return s.mao(l, np.asarray(c, float) - m * .062 * s.esc - p * (raio + .008) * s.esc, polo, m, p, fecha)
    def boca_(s): return (s.P('LipCorner.L') + s.P('LipCorner.R')) / 2 + s.rlocal('Head') @ N3(0, -.012, -.002) * s.esc
    def fr(s): R = s.rlocal('Head'); return R @ N3(0, -1, 0), R @ N3(0, 0, 1), R @ N3(1, 0, 0)             # frente, cima e lado esquerdo da cabeça
    def dedos(s, l, k, pol=None, partes=(62, 78, 52)):
        """fecha os dedos da mão (0 aberta como na animação, 1 punho em volta de um cabo)"""
        if not k: return
        R = s.M[s.ix['Hand.' + l]][:3, :3] / np.linalg.norm(s.M[s.ix['Hand.' + l]][:3, 0]); pa, d = un(R @ s.pal[l]), un(R @ s.dd[l]); ex = un(np.cross(d, pa))
        for f in ('Index', 'Middle', 'Ring', 'Pinky'): [s.gira(f'{f}{j + 1}.{l}', rot(ex, g * k)) for j, g in enumerate(partes)]
        [s.gira(f'Thumb{j}.{l}', rot(ex, g * (k if pol is None else pol))) for j, g in ((1, 26), (2, 34), (3, 30))]
    def pe(s, l, alvo, polo): s.dois('Thigh.' + l, 'Shin.' + l, 'Foot.' + l, alvo, polo); return s
    def olha(s, alvo, k=1.0, lim=70, pescoco=.4, inclina=0):
        """vira pescoço e cabeça para o alvo"""
        for n, f in (('Neck2', pescoco), ('Head', 1.0)):
            R = s.rlocal('Head'); d = un(R @ N3(0, -1, 0)); a = un(np.asarray(alvo, float) - s.P('Head')); e = np.cross(d, a); g = math.degrees(math.atan2(np.linalg.norm(e), d @ a)); g = min(g, lim)
            if g > .5: s.gira(n, rot(un(e), g * k * f))
        R = s.rlocal('Head'); up = R @ N3(0, 0, 1); d = R @ N3(0, -1, 0); alv = un(Z - d * (Z @ d)); up = un(up - d * (up @ d)); g = math.degrees(math.atan2(np.cross(up, alv) @ d, up @ alv)); s.gira('Head', rot(d, g * k + inclina)); return s
    def rosto(s, boca=0, sorri=0, arregala=0, franze=0, fecha=0):
        """boca 0..1 abre o queixo; sorri puxa os cantos; arregala sobe pálpebra e sobrancelha; fecha pisca"""
        R = s.rlocal('Head'); X, F, U = R @ N3(1, 0, 0), R @ N3(0, -1, 0), R @ N3(0, 0, 1); e = s.esc; s.gira('Jaw', rot(X, 24 * boca)) if boca else 0
        for l, sx in (('L', 1), ('R', -1)):
            s.anda('LipCorner.' + l, (X * sx * .0042 + U * .0052 - F * .002) * sorri * e); s.anda('Brow.' + l, U * (.0052 * arregala - .0040 * franze) * e); s.anda('Cheek.' + l, U * .003 * sorri * e); k = PALP * (fecha - .50 * max(0, arregala))
            if k: s.gira('LidUp.' + l, rot(X, k)); s.gira('LidLow.' + l, rot(X, -k * .45))
        return s
    def engorda(s, k=1.0):
        """barrigão de quem comeu a penca inteira: incha o tronco (pele e pelo juntos) na pose de repouso, só onde os ossos do tronco mandam; bochecha e coxa crescem um pouco"""
        for n in ('mc_pele', 'mc_pelo'):
            o = s.O[n]; me = o.data = o.data.copy(); N = len(me.vertices); P = np.empty(N * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); G = {g.index: g.name for g in o.vertex_groups}
            tr = {i for i, g in G.items() if g.startswith(('Pelvis', 'Spine1', 'Spine2', 'Chest'))}; cx = {i for i, g in G.items() if g.startswith('Thigh')}; ca = {i for i, g in G.items() if g.startswith(('Head', 'Cheek', 'Jaw', 'LipCorner'))}
            W = np.zeros((N, 3), np.float32)
            for i, v in enumerate(me.vertices):
                for g in v.groups: j = g.group; W[i] += (g.weight * (j in tr), g.weight * (j in cx), g.weight * (j in ca))
            x, y, z = P.T.copy(); g = np.exp(-(np.abs(y - .045) / .108) ** 2.6) * W[:, 0] * k; h = z - .335; Q = P.copy()
            Q[:, 0] = x * (1 + 1.25 * g); Q[:, 2] = .335 + h * np.where(h < 0, 1 + 1.15 * g, 1 + .15 * g)
            t = .28 * k * np.exp(-((y - .10) / .10) ** 2) * W[:, 1]; Q[:, 0] += np.sign(x) * (.024 * W[:, 1] + (np.abs(x) - .045) * t); b = np.exp(-(((np.abs(x) - .030) / .018) ** 2 + ((y + .225) / .030) ** 2 + ((z - .388) / .022) ** 2)) * W[:, 2] * k; Q[:, 0] += np.sign(x) * min(.016, .011 * k) * b / max(k, .1); Q[:, 2] -= .004 * b / max(k, .1)
            me_ = (np.abs(y - .045) < .03) & (W[:, 0] > .8)
            if n == 'mc_pele': s.pan = (float(np.abs(Q[me_, 0]).max()), float(.335 - Q[me_, 2].min())); print('PANCA', s.pan)
            me.vertices.foreach_set('co', Q.astype(np.float32).ravel()); me.update()
        return s
    def barriga(s, lado=0., alto=0.):
        """ponto da pele na frente do barrigão, no mundo (lado -1..1, alto -1..1), e a direção para fora"""
        R = s.rlocal('Spine1'); c = (s.P('Spine1') + s.P('Spine2')) / 2; l_ = un(N3(lado * .9, 0, -1)); r = s.esc / math.hypot(l_[0] / s.pan[0], l_[2] / s.pan[1]); d = un(R @ N3(l_[0] / s.pan[0] ** 2, -alto * 3, l_[2] / s.pan[1] ** 2)); return c + R @ (l_ * r + N3(0, -alto * .06, 0)), d
    def rabo(s, t, amp=10, fase=0):
        X = s.rlocal('Pelvis') @ N3(1, 0, 0); [s.gira(f'Tail0{j}', rot(Z, amp * .5 * math.sin(t * 3.1 + fase - j * .5)) @ rot(X, amp * .5 * math.sin(t * 2.3 + fase - j * .6))) for j in range(2, 10)]; return s
    def grava(s, f): s.K[f] = s.M.copy()
    def ligar(s):
        """passa tudo para chaves do Blender (uma por quadro)"""
        F = sorted(s.K); a = D.actions.new('mc_final'); s.arm.animation_data_create().action = a; M = np.stack([s.K[f] for f in F]); I = np.linalg.inv(s.rl); n = len(s.nm); s.v.scale = (1, 1, 1)
        for i, p in enumerate(s.pai):
            B = I[i] @ (np.linalg.inv(M[:, p]) @ M[:, i] if p >= 0 else M[:, i]); L, Q, S, ant = [], [], [], None
            for b in B: l, q_, e = Matrix(b.tolist()).decompose(); ant and ant.dot(q_) < 0 and q_.negate(); ant = q_.copy(); L.append(l); Q.append(q_); S.append(e)
            for c, A_, m in (('location', L, 3), ('rotation_quaternion', Q, 4), ('scale', S, 3)):
                A_ = np.array([x[:] for x in A_])
                for k in range(m):
                    fc = a.fcurves.new(f'pose.bones["{s.nm[i]}"].{c}', index=k); fc.keyframe_points.add(len(F)); fc.keyframe_points.foreach_set('co', np.stack([F, A_[:, k]], 1).astype(np.float32).ravel()); [setattr(x, 'interpolation', 'LINEAR') for x in fc.keyframe_points]
        for b in s.arm.pose.bones: b.rotation_mode = 'QUATERNION'
        return s
    def anima(s, N, pose):
        """pose(t, f) deixa s.M pronto em cada quadro"""
        for f in range(N): pose(f / 30, f); s.grava(f)
        return s.ligar()
# ================================================================ a perua
AZUL = (10, 66, 168)
def carro(tampa=0, pos=(0, 0, 0), giro=0, cor_=AZUL):
    """perua (geyges, Free Standard) com tampa e rodas em eixos próprios. frente -Y, traseira +Y. Devolve dict com 'v' (raiz), 'mala' (tampa: rotation_x), rodas"""
    O = carrega('carro'); v = O['carro_r']; v.location = pos; v.rotation_euler = (0, 0, rad(giro))
    def p(m, c=None, r=None, me=None, coat=None, a=None):
        b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); ls = m.node_tree.links
        if c: [ls.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = q.lin(c)
        for k, x in (('Roughness', r), ('Metallic', me), ('Coat Weight', coat), ('Alpha', 1)):
            if x is not None: [ls.remove(l) for l in list(b.inputs[k].links)] if k != 'Alpha' or not c is None else 0; b.inputs[k].default_value = x
        b.inputs['Emission Strength'].default_value = 0; b.inputs['Coat Roughness'].default_value = .03; return m
    for m in {m for o in O.values() if o.type == 'MESH' for m in o.data.materials}:
        n = m.name.lower()
        if n.startswith('e_carpaint'): p(m, cor_, .30, .55, 1.0)
        elif n.startswith('e_glass_red'): p(m, (190, 10, 14), .08, 0, 1.0)
        elif n.startswith('e_glass_darken'): p(m, (214, 222, 226), .0); m.name = 'cristal_100_fume'
        elif n.startswith(('e_glass.', 'e_glass_af', 'clip')): p(m, (238, 244, 246), .0); m.name = 'cristal_100_' + n.replace('.', '')
        elif n.startswith('e_glass_blinker'): p(m, (226, 130, 40), .1)
        elif n.startswith(('e_light_rear',)): p(m, (200, 14, 16), .2)
        elif n.startswith(('e_light', 'ambient', 'e_glass_aqua')): p(m, (240, 244, 250), .25)
        elif n.startswith(('e_chrome.', 'e_lens', 'e_parabola')): p(m, (214, 218, 222), .10, 1)
        elif n.startswith('flatblack'): p(m, (12, 12, 13), .7, 0)
        elif n.startswith(('i_leather', 'i_plastic_black', 'i_plastic_k2u', 'i_plastic_k8m', 'i_plastic_texture.')): p(m, (44, 44, 48), .62, 0)
        elif n.startswith('i_carpet'): p(m, (74, 74, 80), .95, 0)
        elif n.startswith(('leather_perf', 'i_fabric', 'i_plastic_k31')): p(m, (92, 92, 98), .7, 0)
        elif n.startswith(('text', 'i_central', 'i_mib', 'i_deco')): p(m, (26, 27, 30), .3, 0)
        else: b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None); b and setattr(b.inputs['Emission Strength'], 'default_value', 0)
    pl = K.foto('placa_c', TX + 'placa.png', .35, .4); ve = q.PAI[0]; a = K.quadro('placa_t', .52, .17, pl); a.parent = O['c_mala']; a.rotation_euler = (rad(13), 0, rad(180)); a.location = (0, 2.292 - 1.56, .80 - 1.365); b = K.quadro('placa_f', .52, .17, pl); b.parent = O['carro']; b.location = (0, -2.352, .405); O['c_mala'].rotation_euler = (rad(tampa), 0, 0); forra(O); return dict(v=v, mala=O['c_mala'], rodas=[O[k] for k in ('c_roda_te', 'c_roda_td', 'c_roda_fe', 'c_roda_fd')], O=O)
def forra(O):
    """porta-malas de verdade: tira a tampa retrátil que fechava em cima e põe assoalho, laterais e fundo de carpete"""
    o = O['carro_m']; me = o.data; n = len(me.polygons); C = np.empty(n * 3, np.float32); me.polygons.foreach_get('center', C); C = C.reshape(-1, 3); r = (np.abs(C[:, 0]) < .80) & (C[:, 1] > 1.24) & (C[:, 1] < 2.12) & (C[:, 2] > .97) & (C[:, 2] < 1.13) & ~((np.abs(C[:, 0]) > .62)); pin = {i for i, x in enumerate(me.materials) if x and x.name.startswith('e_')}; r &= ~np.isin(np.array([p.material_index for p in me.polygons]), list(pin)); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.where(r)[0]], context='FACES'); bm.to_mesh(me); bm.free(); L = O['c_mala_m']; bm = bmesh.new(); bm.from_mesh(L.data); W_ = L.matrix_world.copy(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (lambda c: .39 < c.x < .56 and .70 < c.z < .728 and c.y > 2.19)(W_ @ f.calc_center_median()) and L.data.materials[f.material_index].name.startswith('E_Chrome')], context='FACES'); bm.to_mesh(L.data); bm.free()      # nome do modelo
    m = K.tx('fabric_pattern_07', .5, 'carpete_m', .95, cor=(150, 150, 156)) if 0 else cor('carpete_m', (92, 92, 98), .95); ve = q.PAI[0]; v = q.vazio('forro'); v.parent = O['carro_r']; q.PAI[0] = v
    q.caixa('f_piso', (0, 1.66, .585), (1.10, .90, .03), m, bisel=.008); q.caixa('f_fundo', (0, 1.225, .80), (1.12, .03, .44), m, giro=(rad(-14), 0, 0), bisel=.01); [q.caixa('f_lado', (x * .575, 1.65, .80), (.03, .88, .44), m, giro=(0, rad(x * 5), 0), bisel=.01) for x in (-1, 1)]; q.caixa('f_soleira', (0, 2.135, .595), (.94, .07, .03), cor('soleira', (30, 30, 34), .5), bisel=.01); [q.caixa('f_coluna', (x * .555, 2.09, .84), (.05, .05, .50), cor('soleira', (30, 30, 34), .5), bisel=.02) for x in (-1, 1)]; q.caixa('f_vao', (0, 2.16, .528), (.98, .14, .07), cor('soleira', (30, 30, 34), .5), bisel=.01); q.caixa('f_teto', (0, 1.28, 1.335), (1.0, .42, .02), cor('teto_c', (92, 92, 94), .95), giro=(rad(-3), 0, 0), bisel=.005); q.PAI[0] = ve
# ================================================================ bananas
def cacho(alt=.62, loc=(0, 0, 0), rot_=(0, 0, 0), nome='cacho'):
    """cacho inteiro maduro (escaneado por Zoltanfood, CC BY). origem no meio do cacho"""
    v, M = importa(GL + 'cachob.glb', nome); P = np.concatenate([np.array([x.co[:] for x in o.data.vertices]) for o in M]); a, b = P.min(0), P.max(0); k = alt / (b - a)[2]; T_ = Matrix.Scale(k, 4) @ Matrix.Translation(-Vector((a + b) / 2)); m = D.materials.get('cacho_m') or K.foto('cacho_m', TX + 'cacho_maduro.jpg', .52, .4)
    for o in M: o.data.transform(T_); o.data.materials.clear(); o.data.materials.append(m); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    v.location = loc; v.rotation_euler = [rad(x) for x in rot_]; v['dim'] = list((b - a) * k); return v
def _tubo_curvo(n, seg, raio, comp, curva):
    t = np.linspace(0, 1, n); a = curva * (t - .5); R = comp / curva; C = np.stack([np.zeros(n), -R * (np.cos(a) - 1), R * np.sin(a)], 1); T = np.stack([np.zeros(n), np.sin(a), np.cos(a)], 1); Y = np.stack([np.zeros(n), np.cos(a), -np.sin(a)], 1); X = N3(1, 0, 0); g = np.linspace(0, 2 * np.pi, seg, endpoint=False); r = raio(t); fa = 1 + .035 * np.cos(5 * g)[None]; return (C[:, None] + (X * np.cos(g)[None, :, None] + Y[:, None] * np.sin(g)[None, :, None]) * (r[:, None] * fa)[..., None]).reshape(-1, 3), C, T, Y
def banana(comp=.17, r=.0185, nome='banana'):
    """banana inteira com casca: ponta e cabinho escuros. eixo Z, origem no meio"""
    n, sg = 40, 20; ra = lambda t: r * np.clip(np.minimum(np.sin(np.pi * np.clip(t * 1.02, 0, 1)) ** .42, 1), .28, 1) * np.where(t > .88, .55, 1); V_, *_ = _tubo_curvo(n, sg, ra, comp, 1.0); return malha_(nome, V_.tolist(), [(j * sg + i, j * sg + (i + 1) % sg, (j + 1) * sg + (i + 1) % sg, (j + 1) * sg + i) for j in range(n - 1) for i in range(sg)] + [tuple(range(sg))[::-1], tuple((n - 1) * sg + i for i in range(sg))], cor('banana_c', (246, 200, 44), .48, spec=.4))
def banana_aberta(resto=.75, comp=.165, r=.0165, nome='banana_ab', petalas=4, abre=1.0):
    """banana descascada pela metade: a carne creme em cima (resto = quanto sobra, 0..1) e as tiras de casca caídas. origem onde a mão segura; ponta para +Z"""
    v = q.vazio(nome); c1, c2, c3 = cor('banana_c', (246, 200, 44), .48, spec=.4), cor('banana_carne', (250, 234, 186), .55), cor('banana_dentro', (244, 226, 160), .7); n, sg = 26, 18; F_ = lambda n, sg: [(j * sg + i, j * sg + (i + 1) % sg, (j + 1) * sg + (i + 1) % sg, (j + 1) * sg + i) for j in range(n - 1) for i in range(sg)]
    b, *_ = _tubo_curvo(n, sg, lambda t: r * 1.10 * np.clip(np.sin(np.pi * (.06 + .5 * t)) ** .5, .3, 1), comp * .5, .45); o = malha_(nome + '_base', (b - [0, 0, comp * .02]).tolist(), F_(n, sg) + [tuple(range(sg))[::-1]], c1); o.parent = v; h = comp * .72 * resto
    if resto > .04: k = np.random.default_rng(3); t_ = np.linspace(0, 1, n); b, *_ = _tubo_curvo(n, sg, lambda t: r * np.where(t > .82, np.sqrt(np.clip(1 - ((t - .82) / .19) ** 2, .02, 1)), 1), h, .35 * resto + .02); b = b + k.normal(0, .0006, b.shape) * (b[:, 2:] > h * .3); o = malha_(nome + '_carne', (b + [0, 0, comp * .22 + h / 2]).tolist(), F_(n, sg) + [tuple((n - 1) * sg + i for i in range(sg))], c2); o.parent = v
    for p in range(petalas):
        g = 2 * math.pi * (p + .25) / petalas; m = 14; VV = []; w0 = r * 1.15
        for j in range(m):
            t = j / (m - 1); a = (2.75 * t ** .8) * abre + .1 * math.sin(p * 3); L = comp * .62 * t; rr = r * 1.08 + .040 * math.sin(min(a, math.pi) * .62) * t ** .5; z = comp * .23 + .022 * math.sin(min(a, 1.6) * 1.9) - max(0, t - .32) * comp * .72 * abre; w = w0 * (1 - .75 * t ** 1.6)
            for s_ in (-1, -.5, 0, .5, 1): VV.append((math.cos(g) * rr - math.sin(g) * w * s_, math.sin(g) * rr + math.cos(g) * w * s_, z - .003 * s_ * s_))
        o = malha_(nome + '_tira', VV, [(j * 5 + i, j * 5 + i + 1, (j + 1) * 5 + i + 1, (j + 1) * 5 + i) for j in range(m - 1) for i in range(4)], c1); x = o.modifiers.new('esp', 'SOLIDIFY'); x.thickness = .0022; o.data.materials.append(c3); x.material_offset = 1; o.parent = v
    return v
def cascas(n, area, z=0.0, semente=2, fora=None):
    """cascas caídas em volta: estrelas de 4 tiras, cada uma de um jeito"""
    r = np.random.default_rng(semente); L = []
    for i in range(n):
        for _ in range(30):
            x, y = r.uniform(area[0], area[1]), r.uniform(area[2], area[3])
            if (fora is None or not fora(x, y)) and all(math.hypot(x - a, y - b) > .055 for a, b in L): break
        L.append((x, y)); v = casca_chao(r, f'casca{i}'); v.location = (x, y, z + .002 + .008 * (i % 4)); v.rotation_euler = (r.uniform(-.25, .25), r.uniform(-.25, .25), r.uniform(0, 6.28)); v.scale = (r.uniform(.85, 1.15),) * 3
    return L
def casca_chao(r, nome):
    v = q.vazio(nome); c1, c3 = cor('banana_c', (246, 200, 44), .48, spec=.4), cor('banana_dentro', (244, 226, 160), .7); q_ = q.torno(nome + '_c', [(0, .040), (.0045, .040), (.0055, .024), (.011, .012), (.0155, .002), (.013, 0), (0, .003)], c1, 16); q_.parent = v
    for p in range(4):
        g = 2 * math.pi * p / 4 + r.uniform(-.25, .25); VV = []; m = 14; co = r.uniform(.10, .135); so = r.uniform(.008, .024); tw = r.uniform(-.5, .5)
        for j in range(m):
            t = j / (m - 1); rr = .010 + co * t; z = .010 * (1 - t) + so * math.sin(math.pi * t) + .004; w = .0165 * (1 - .7 * t ** 2); gg = g + tw * t
            for s_ in (-1, -.5, 0, .5, 1): VV.append((math.cos(gg) * rr - math.sin(gg) * w * s_, math.sin(gg) * rr + math.cos(gg) * w * s_, z + .006 * abs(s_) ** 2 * (1 if p % 2 else -.3)))
        o = malha_(nome + '_t', VV, [(j * 5 + i, j * 5 + i + 1, (j + 1) * 5 + i + 1, (j + 1) * 5 + i) for j in range(m - 1) for i in range(4)], c1 if p % 2 == 0 else c3); x = o.modifiers.new('esp', 'SOLIDIFY'); x.thickness = .0022; o.data.materials.append(c3 if p % 2 == 0 else c1); x.material_offset = 1; o.parent = v
    return v
# ================================================================ gente
def ator_(quem, tex, pos, giro):
    A = atuar.Ator(CINE + quem + '_ator.blend', pos, giro); A.pos0 = pos; A.quem = quem; 'ator_tex' in bpy.context.scene or bpy.context.scene.__setitem__('ator_tex', f'{ES}/ator/tex_{tex}'); A.bv, A.kd = pele_rep(A); A.OLHO = V(*[float(x) for x in A.D['olho']]); A.OLHO.y = -abs(A.OLHO.y); A.OLHO.x = 0; A.tex = f'{ES}/ator/tex_{tex}/'; o = A.O['camiseta']; [o.modifiers.remove(m) for m in list(o.modifiers) if m.type not in ('ARMATURE',)]; x = o.modifiers.new('alisa', 'CORRECTIVE_SMOOTH'); x.factor, x.iterations, x.smooth_type = .5, 14, 'LENGTH_WEIGHTED'; recolhe_calca(A); return A
def recolhe_calca(A):
    """a calça recolhe 2,5 cm debaixo da camiseta (sem isso o bolso jeans fura o tecido)"""
    o, c = A.O['calca'], A.O['camiseta']; me = o.data; W = o.matrix_world; barra = min((c.matrix_world @ v.co).z for v in c.data.vertices); N_ = [v.normal.copy() for v in me.vertices]; w = [sm(((W @ v.co).z - barra - .012) / .04) * .025 for v in me.vertices]
    for X in ([k.data for k in me.shape_keys.key_blocks] if me.shape_keys else [me.vertices]): [setattr(X[i], 'co', X[i].co - N_[i] * w[i]) for i in range(len(w)) if w[i] > 0]
    if me.shape_keys: [setattr(v, 'co', me.shape_keys.key_blocks[0].data[i].co) for i, v in enumerate(me.vertices)]
    return A
def homem_(pos=(0, 0, 0), giro=0): A = ator_('nilo', 'homem', pos, giro); solta_barra(A); return A
def solta_barra(A, z0=.92, z1=1.14):
    """a barra da camiseta cai reta: alisa só a parte de baixo, para o pano não entrar no corpo"""
    o = A.O['camiseta']; g = o.vertex_groups.new(name='barra'); Z = [v.co.z for v in o.data.vertices]
    for v in o.data.vertices:
        k = max(0, min(1, (z1 - v.co.z) / (z1 - z0) * 2))
        if k > 0: g.add([v.index], k, 'REPLACE')
    m = o.modifiers.new('barra', 'SMOOTH'); m.factor = .5; m.iterations = 90; m.vertex_group = 'barra'; print('DIZ camiseta z', round(min(Z), 2), round(max(Z), 2), [x.type for x in o.modifiers])
def turista_(pos=(0, 0, 0), giro=0, kit=True): A = ator_('comprador', 'turista', pos, giro); kit and equipa_t(A); return A
BT.CORES = CORES = {'nilo': (48, 32, 24), 'comprador': (92, 62, 38)}
def segundo(A, nome):
    """segundo ator da cena: vira malha comum que se mexe, com olhos, cabelo, camisa, calça e sapato. Chamar depois de gravar a pose"""
    BT.cabelo_malha(A, CORES); uvc = np.fromfile(A.tex + 'camiseta_uv.bin', np.float32); me = A.O['camiseta'].data
    if 'UV' not in me.uv_layers and len(uvc) == 2 * len(me.loops): me.uv_layers.new(name='UV').data.foreach_set('uv', uvc)
    mo = K.foto(nome + '_olho', A.tex + 'olho_descansado.webp', .08, .6)
    for n, o in list(A.O.items()):
        if n in ('esqueleto', 'mira') or n.endswith('_piv'): continue
        if n in ('corpo', 'camiseta', 'calca', 'sapatos'):
            if o.data.shape_keys: o.shape_key_clear()
            solda_(o.data) if n == 'corpo' else 0; o.data.materials.clear(); o.data.materials.append(K.foto(f'{nome}_{n}', A.tex + dict(corpo='pele0', camiseta='camiseta', calca='roupa', sapatos='sapatos')[n] + '.webp', dict(corpo=.52, sapatos=.45).get(n, .88), .35 if n == 'corpo' else .2)); o.name = f'{nome}_{n}'; o['viva'] = 1
            for x in o.modifiers:
                if x.type == 'SUBSURF': x.levels = 1
        elif n in ('olhoD_g', 'olhoE_g', 'dentes'): o.name = f'{nome}_{n}'; o['viva'] = 1; o.data.materials.clear(); o.data.materials.append(mo if n != 'dentes' else cor('dente_2', (226, 218, 200), .3))
        else: D.objects.remove(o, do_unlink=True); A.O.pop(n)
    A.arm.name = nome + '_esq'; return A
def equipa_t(A):
    """chapéu de palha, mochila e câmera no peito"""
    ya, yb, mx, z = _miolo(A); pa = q.mat('palha', rug=.8, tex=TX + 'palha.png', escala=6, spec=.2); fi = cor('fita_ch', (150, 34, 34), .7); s_ = (yb - ya + .020) / 2; v = q.vazio('chapeu_p'); per = [(0, .118), (.45, .116), (.80, .104), (.93, .080), (1.0, .010), (1.02, 0), (1.35, -.004), (1.78, -.014), (1.95, -.022), (1.95, -.026), (1.75, -.020), (1.3, -.009), (1.0, -.006), (.97, .010), (.90, .074), (.7, .096), (0, .108)]; o = q.torno('palha_c', [(r * s_, h) for r, h in per], pa, 96); o2 = q.torno('palha_f', [(1.005 * s_, .003), (1.022 * s_, .004), (1.0 * s_, .032), (.985 * s_, .032)], fi, 96)
    for x in (o, o2): x.data.transform(Matrix.Diagonal(((2 * mx + .020) / 2 / s_, 1, 1, 1))); x.parent = v
    no_osso(A, v, 'head', Matrix.Translation(V(0, (ya + yb) / 2, z - .004)) @ Matrix.Rotation(rad(-9), 4, 'X')); cabelo_baixo(A, z, ya, yb, mx)
    mochila_(A); return A
def so_tronco(A, o):
    """a alça não pode ir junto com o braço: só coluna e clavícula mandam nela"""
    ok = [g for g in o.vertex_groups if g.name.startswith(('spine', 'clavicle', 'neck', 'pelvis'))]; ks = {g.index for g in ok}; s3 = o.vertex_groups.get('spine_03') or o.vertex_groups.new(name='spine_03')
    for v in o.data.vertices:
        tot = sum(g.weight for g in v.groups if g.group in ks)
        for g in list(v.groups):
            if g.group not in ks: o.vertex_groups[g.group].remove([v.index])
        if tot < .999: s3.add([v.index], 1 - tot, 'ADD')
def mochila_(A):
    """mochila encostada nas costas (sem as alças duras do modelo) e duas alças que passam por cima do ombro e por baixo do braço, coladas na camisa e dobrando com ela"""
    m, M = importa(GL + 'mochila.glb', 'mochila'); P = np.concatenate([np.array([x.co[:] for x in o.data.vertices]) for o in M]); a, b = P.min(0), P.max(0); k = .46 / (b - a)[2]; T_ = Matrix.Rotation(rad(120), 4, 'Z') @ Matrix.Scale(k, 4) @ Matrix.Translation(-Vector((a + b) / 2)); mt = K.foto('mochila_m', TX + 'mochila.jpg', .85, .2)
    for o in M: o.data.transform(T_); o.data.materials.clear(); o.data.materials.append(mt); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -.040 and f.calc_center_median().z < .17], context='FACES'); bm.to_mesh(o.data); bm.free()
    c = A.O['camiseta']; T0 = ossoT(A).inverted() @ c.matrix_world; gi = {g.index: g.name for g in c.vertex_groups}; me = c.data; C = [T0 @ v.co for v in me.vertices]; br = [sum(g.weight for g in v.groups if gi[g.group].startswith(('upperarm', 'lowerarm'))) / (sum(g.weight for g in v.groups) or 1) for v in me.vertices]; bv = BVHTree.FromPolygons(C, [tuple(p.vertices) for p in me.polygons if max(br[i] for i in p.vertices) < .55])
    def raio(o, d): h = bv.ray_cast(V(*o) + V(*d) * .6, -V(*d)); return (np.array(h[0]), np.array(d, float)) if h[0] is not None else None
    yc = max(raio((x, .02, z), (0, 1, 0))[0][1] for x in (-.08, 0, .08) for z in (1.12, 1.22, 1.32)); topo = max(raio((x, .0, 1.25), (0, 0, 1))[0][2] for x in (-.10, .10)); zc = topo - .235; print('DIZ costas', round(yc, 3), 'ombro', round(topo, 3)); A.moch = m; no_osso(A, m, 'spine_03', Matrix.Translation(V(0, yc + .034, zc)) @ Matrix.Rotation(rad(-4), 4, 'X')); mf = q.mat('alca_m', (96, 158, 178), .85, spec=.2)
    # um caminho só, medido do lado esquerdo e espelhado: as duas alças saem iguais
    L = [(np.array([.072, yc + .030, zc + .150]), N3(0, .4, 1)), (np.array([.076, yc + .012, zc + .185]), N3(0, .3, 1))]
    for g in range(50, -76, -9): h = raio((.082 + .030 * sm((50 - g) / 120), .005, 1.26), un(N3(0, math.sin(rad(g)), math.cos(rad(g))))); h is not None and L.append(h)
    Z0 = L[-1][0][2]
    for i, g in enumerate(range(-40, 52, 9)): h = raio((0, .005, Z0 - .020 - .150 * sm(i / 10)), un(N3(math.cos(rad(g)), math.sin(rad(g)), 0))); h is not None and L.append(h)
    L.append((np.array([.112, yc + .030, zc - .170]), N3(.7, .7, 0))); P = np.array([a for a, _ in L]); Nn = np.array([b for _, b in L]); n = 72
    for _ in range(5):                                                                          # alisa e volta a encostar na camisa
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T = np.linspace(0, d[-1], n); P = np.stack([np.interp(T, d, P[:, k_]) for k_ in range(3)], 1); Nn = np.stack([np.interp(T, d, Nn[:, k_]) for k_ in range(3)], 1)
        for _ in range(12): P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25; Nn[1:-1] = Nn[1:-1] * .5 + (Nn[:-2] + Nn[2:]) * .25
        Nn /= np.linalg.norm(Nn, axis=1, keepdims=True)
        for i in range(4, n - 6):
            h = bv.ray_cast(V(*(P[i] + Nn[i] * .12)), V(*-Nn[i]), .20)
            if h[0] is not None: P[i] = P[i] * .4 + np.array(h[0]) * .6
    for i in range(3, n - 4): h = bv.ray_cast(V(*(P[i] + Nn[i] * .12)), V(*-Nn[i]), .20); P[i] = np.array(h[0]) if h[0] is not None and (np.array(h[0]) - P[i]) @ Nn[i] > 0 else P[i]
    P[1:-1] = P[1:-1] * .4 + (P[:-2] + P[2:]) * .3; G = np.gradient(P, axis=0); G /= np.linalg.norm(G, axis=1, keepdims=True); La = np.cross(G, Nn); La /= np.linalg.norm(La, axis=1, keepdims=True); w = np.interp(np.linspace(0, 1, n), [0, .1, .42, .50, .56, 1], [.026, .028, .026, .022, .011, .011])
    for sx in (-1, 1):
        VV = [(P[i] + La[i] * w[i] * u_ + Nn[i] * h_) * [sx, 1, 1] for i in range(n) for u_, h_ in ((-1, .005), (-.92, .015), (0, .019), (.92, .015), (1, .005), (0, .002))]; o = malha_(f'alca{sx}', VV, grade_f(6, n), mf); na_pele(A, o); so_tronco(A, o)
    return m
def _miolo(A): return BT._miolo(A)
def pose_anda(A, t, P, **k): return anda(A, t, P, **k)
# ================================================================ o sítio na beira da estrada
def folha_ban(comp, larg, cai, r, m):
    n, k = 22, 6; VV, F_, U = [], [], []; ras = r.uniform(0, 1, (n, 2)) < .28
    for i in range(n):
        t = i / (n - 1); a = .95 - cai * t ** 1.3; x = comp * (t - .16 * cai * t * t); z = comp * (math.sin(.95) * t - cai * .62 * t ** 2); w = larg * math.sin(math.pi * min(1, .06 + .94 * t) ** .8) ** .7
        for j in range(-k, k + 1): s_ = j / k; rr = 1 - (.20 * abs(s_) if ras[i, int(j > 0)] else 0); VV.append((x - (.05 * comp * abs(s_)) * (1 if i % 3 else .6), w * s_ * rr, z - w * .45 * abs(s_) ** 1.5 + .012 * math.sin(i * 2.4) * abs(s_))); U.append((.5 + .5 * s_, t))
    q_ = 2 * k + 1; me = D.meshes.new('folha_b'); F_ = [(i * q_ + j, i * q_ + j + 1, (i + 1) * q_ + j + 1, (i + 1) * q_ + j) for i in range(n - 1) for j in range(2 * k) if not (ras[i, int(j >= k)] and (j < 2 or j >= 2 * k - 2) and i % 3 == 0)]; me.from_pydata(VV, [], F_); uv = me.uv_layers.new(name='UV'); [setattr(uv.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]; return me
def bananeiras(L, semente=3):
    """bananeiras: caule, folhas grandes que caem e, em algumas, um cacho verde. L = [(x, y, altura, giro)]"""
    r = np.random.default_rng(semente); m = D.materials.get('folha_bm') or K.foto('folha_bm', TX + 'folha_ban.png', .55, .35); ca = cor('caule_b', (128, 142, 74), .7); FO = [folha_ban(c, w, k, r, m) for c, w, k in ((1.9, .27, .9), (2.1, .30, 1.25), (1.6, .24, .55), (2.0, .28, 1.6))]
    for x, y, h, g in L:
        v = q.vazio('bananeira', (x, y, 0), (0, 0, rad(g))); ve = q.PAI[0]; q.PAI[0] = v; q.torno('caule', [(.13, 0), (.11, h * .4), (.075, h * .9), (.05, h * 1.05), (0, h * 1.06)], ca, 14)
        for i in range(9): o = D.objects.new('fb', FO[i % 4]); q.colecao('plantas').objects.link(o); o.parent = v; o.location = (0, 0, h * (.93 + .012 * i)); o.rotation_euler = (r.uniform(-.2, .2), -.10 - .09 * (i % 4), i * 2.4 + r.uniform(-.2, .2)); o.scale = (r.uniform(.8, 1.05),) * 3
        q.PAI[0] = ve
def tora(nome, P0, P1, r, mat, fase=0, no=.0, na=28, nz=14):
    """tora roliça de cerca: casca riscada no comprimento, leve tortura, pontas chanfradas; a textura corre ao longo do veio"""
    P0, P1 = Vector(P0), Vector(P1); L = (P1 - P0).length; F = (P1 - P0) / L; A = F.cross(Vector((0, 0, 1)) if abs(F.z) < .9 else Vector((1, 0, 0))).normalized(); B = F.cross(A)
    me = D.meshes.new(nome); P, U, Q = [], [], []; pa = [(0, .0), (0, .80), (.012 / L, 1)] + [(k / nz, 1) for k in range(1, nz)] + [(1 - .012 / L, 1), (1, .80), (1, .0)]
    for t, e in pa:
        c = P0 + F * (L * t) + (A * math.sin(t * 5.1 + fase) + B * math.sin(t * 3.7 + fase * 2)) * r * .16
        for a_ in range(na + 1): a = 2 * math.pi * a_ / na; k = e * (1 + .035 * math.sin(a * 7 + 2 * math.sin(t * 9 + fase)) + .025 * math.sin(a * 3 + fase) + .05 * math.sin(t * 6 + fase)); P.append(tuple(c + (A * math.cos(a) + B * math.sin(a)) * r * k)); U.append((fase * .21 + a * r * 1.3, fase * .37 + L * t * .9))
    for t in range(len(pa) - 1):
        for a_ in range(na): b = t * (na + 1) + a_; Q.append((b, b + na + 1, b + na + 2, b + 1))
    me.from_pydata(P, [], Q); u = me.uv_layers.new(name='UV'); [setattr(u.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; me.materials.append(mat); [setattr(f, 'use_smooth', True) for f in me.polygons]; o = D.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); return o
def cerca(x0, x1, y, h=1.12, passo=2.0):
    """cerca rústica de três travessas de tora; as emendas se cruzam no moirão, uma acima da outra"""
    md = D.materials.get('cerca_m') or K.tx('brown_planks_03', 1.4, 'cerca_m', .9, cor=(190, 160, 130)); r = np.random.default_rng(8); alt = (.30, .66, 1.00)
    for x in np.arange(x0, x1 + .01, passo): tora('moirao', (float(x), y + .035, -.05), (float(x) + r.uniform(-.02, .02), y + .035, h + .13), .058, md, float(r.uniform(0, 6)))
    for z in alt:
        for n, x in enumerate(np.arange(x0, x1 - .01, passo)): d = .0 if n % 2 else .010; tora('travessa', (float(x) - .10, y - .038 - d * 2, z + d), (float(x) + passo + .10, y - .038 - d * 2, z + d), .033, md, float(r.uniform(0, 6)))
    return alt
def barraca(loc, giro=0):
    """barraca de beira de estrada com bananas"""
    v = q.vazio('barraca', loc, (0, 0, rad(giro))); ve = q.PAI[0]; q.PAI[0] = v; md = D.materials.get('barr_m') or K.tx('brown_planks_03', 1.4, 'barr_m', .85, cor=(170, 130, 96)); [q.caixa('b_pe', (x, y, 1.1 + (.12 if y > 0 else 0)), (.09, .09, 2.2 + (.24 if y > 0 else 0)), md, bisel=.006) for x in (-1.15, 1.15) for y in (-.5, .55)]; q.caixa('b_tampo', (0, 0, .82), (2.4, 1.05, .05), md, bisel=.006); q.caixa('b_frente', (0, -.5, .45), (2.3, .03, .70), md, bisel=.006); t = q.vazio('b_teto', (0, .02, 2.36), (rad(9), 0, 0)); ve2 = q.PAI[0]; t.parent = v; q.PAI[0] = t
    [q.caixa('b_lona', (-1.3 + (i + .5) * 2.6 / 9, 0, 0), (2.6 / 9 + .002, 1.6, .025), cor('lona_a', (232, 232, 224), .8) if i % 2 else cor('lona_b', (34, 128, 78), .8), bisel=0) for i in range(9)]; q.PAI[0] = ve2; o = K.quadro('b_placa', 1.9, .62, K.foto('b_placa_m', TX + 'barraca.png', .7, .2), (0, -.56, 1.86)); o.parent = v
    for x, z, g in ((-.72, 1.02, 10), (-.15, 1.02, 80), (.45, 1.02, 200)): c = cacho(.46, (x, -.02, z), (84, 0, g), f'cb{x}'); c.parent = v
    q.PAI[0] = ve; return v
_CX = {}
def inst(arq, loc, giro=0, esc=1.0, limpa=(), cores={}):
    """peça de biblioteca repetida: a malha entra uma vez só e as cópias dividem a mesma"""
    if arq not in _CX or not _CX[arq] or any(o.name not in D.objects for o in _CX[arq]):
        v, M = importa(arq, 'mod_' + os.path.basename(arq)); M = [o for o in M if not (any(m and m.name.startswith(limpa) for m in o.data.materials) if limpa else 0) or D.objects.remove(o, do_unlink=True)]; _CX[arq] = M; v.location = (0, 0, -60)
        for o in M:
            for m in o.data.materials:
                b = m and next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
                if b and m.name.split('.')[0] in cores: [m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = q.lin(cores[m.name.split('.')[0]])
    v = q.vazio('i_' + os.path.basename(arq)[:12], loc, (0, 0, rad(giro))); v.scale = (esc,) * 3
    for o in _CX[arq]: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = v; c.matrix_basis = o.matrix_basis.copy()
    return v
def figurante(arq, pos, giro, bracos=((13, 6, 20), (13, 6, 20)), cabeca=(4, 0, 0), alt=None):
    """morador parado ao fundo (realista, sem custo por quadro)"""
    g = K.Gente(arq, (*pos, 0), giro, alt); g.zera(); g.em_pe(.7, (*pos, 0), giro, 3, cabeca, .5); [g.solto(l, abre=a, frente=f, dobra=d_, afasta=5) for l, (a, f, d_) in zip('lr', bracos)]; g.grava(0); bpy.context.scene.frame_set(0)
    for n, o in list(g.O.items()):
        bpy.context.view_layer.update(); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); q.obj('fig_' + n, me, None, liso=False) if 0 else bpy.context.scene.collection.objects.link(D.objects.new(f'fig_{arq}_{n}', me)); D.objects.remove(o, do_unlink=True)
    D.objects.remove(g.arm, do_unlink=True)
CI_ = AQ + '/../../biblioteca3d/cidade/'
def vila(gente=True, moto=False):
    """a rua da vila: casas coloridas dos dois lados, postes com fio, venda, carros parados e moradores"""
    H_ = ['casas/casa-simples', 'casas/casa-colonial', 'casas/casa-sobrado', 'predios/predio-loja-3', 'casas/casa-moderna']; h = lambda i, x, y, g, e=1.0: inst(f'{CI_}{H_[i]}.glb', (x, y, -.02), g, e)
    [h(i, 16.2, y, -90) for i, y in ((1, -46), (0, -34.5), (3, -22.5), (2, -11), (0, .5), (1, 12), (4, 24), (2, 36), (0, 48))]; [h(i, x, y, 90) for i, x, y in ((2, -6.6, -15), (1, -6.4, -26.5), (0, -6.8, -38), (3, -6.8, -50))]; h(1, -3, 30, 0); h(0, -14.5, 27, 0); h(2, -19, 8, 90); h(0, -19, -4, 90)
    q.caixa('calc_d', (10.6, 0, .03), (2.0, 130, .14), K.tx('concrete_pavers', 1.6, 'calc_m', .85), bisel=0); q.caixa('calc_e', (-.9, -33, .03), (1.8, 46, .14), D.materials['calc_m'], bisel=0)
    for y in (-54, -30, -6, 18, 42): inst(CI_ + 'energia/poste-energia.glb', (10.2, y, .05), 90)
    for y in (-54, -30, -6, 18): inst(CI_ + 'energia/fio-vao-24.glb', (10.2, y + FIO[0], .05 + FIO[1]), FIO[2])
    un_c = dict(cores=dict(LATARIA=(196, 198, 200), CALOTAS=(150, 152, 156)), limpa=('ADESIVOS', 'PLACA')); inst(GL + 'uno.glb', (8.75, -13.5, .01), 180, **un_c); inst(GL + 'uno.glb', (8.75, 13.5, .01), 180, **un_c)
    if gente: figurante('mae_au', (10.6, -3.6), -70); figurante('pai', (10.9, -4.5), -110, ((15, 20, 70), (13, 6, 20))); figurante('visitante_a', (10.5, 7.4), -100); figurante('professora', (-5.35, 2.05), 78, ((14, 16, 60), (14, 16, 55)))
FIO = (0, 0, 90)
def sitio(sol_dir=(-.55, -.50, -.62), expo=.20, giro=40, barr=True, forca=1.5, perto=True, cerca_y=6.6, vila_=True, gente=True):
    """beira de estrada de terra: a perua para na origem, a cerca fica atrás dela (y = cerca_y) e as bananeiras depois da cerca"""
    s = K.novo(.16, neblina=.0010, cor_neblina=(.66, .78, .90), ceu='kloofendal_48d_partly_cloudy_puresky', forca=forca, giro=giro, sol=5.2, sol_cor=(1, .92, .78), sol_dir=sol_dir); s['expo'] = expo; E.AJUSTE[:] = [.18, 0, .0010, .66, .78, .90, .55, 1]
    q.caixa('grama', (0, 30, -.075), (260, 260, .1), K.tx('sparse_grass', 3.0, 'grama_m', .95, cor=(176, 226, 120)), bisel=0); q.caixa('terra', (1.2, -10, -.055), (15, 34.6, .1), K.tx('dry_ground_rocks', 2.6, 'terra_m', .92, cor=(205, 160, 120)), bisel=0); q.caixa('asfalto', (6.4, 0, -.045), (6.2, 260, .1), K.tx('asphalt_02', 2.6, 'asf_m', .8), bisel=0); [q.caixa('faixa_a', (6.4, y, .0065), (.12, 2.2, .003), cor('faixa_am', (236, 190, 40), .7), bisel=0) for y in range(-60, 100, 5)]; q.caixa('faixa_b', (3.55, 0, .0065), (.11, 260, .003), cor('faixa_br', (232, 232, 226), .7), bisel=0)
    cerca(-15, 3.0, cerca_y); r = np.random.default_rng(11); B = [(-1.9, cerca_y + 2.1, 2.3, 30), (1.5, cerca_y + 2.6, 2.7, 140), (-4.3, cerca_y + 2.4, 2.5, 250), (-6.9, cerca_y + 2.0, 2.2, 10)] + [(float(r.uniform(-15, 3)), cerca_y + float(r.uniform(3.6, 11)), float(r.uniform(2.1, 3.1)), float(r.uniform(0, 360))) for _ in range(20)]; bananeiras(B)
    T = [arvore(j) for j in (1, 2)]
    for i, (x, y, e) in enumerate(((-9, 22, 1.2), (2.2, 25, 1.1), (11.6, 6.4, .62), (11.6, -16.7, .66), (11.6, 30, .7), (-13, 12, 1.0), (-14, -8, 1.2), (-9.5, -9, .9), (-12, -20, 1.3), (-24, 20, 1.4), (24, -18, 1.3), (25, 6, 1.4), (24, 30, 1.4), (-13, -44, 1.4), (24, -40, 1.4), (4, -72, 1.6), (12, -70, 1.6), (6, 74, 1.6))):
        v = q.vazio('arv', (x, y, 0), (0, 0, i * 1.7)); v.scale = (e,) * 3
        for o in T[i % 2]: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = v; c.location = (0, 0, 0)
    if perto:
        for i in range(34): x, y = float(r.uniform(-9, 3)), float(cerca_y + r.choice([-1, 1]) * r.uniform(.15, 1.5)); K.modelo('grass_medium_01', (x, y, -.03), float(r.uniform(0, 360)), float(r.uniform(.7, 1.3)))
    if barr: barraca((-4.4, 2.3, 0), 78)
    if vila_: vila(gente)
    for o in D.objects:
        if o.type == 'MESH' and (not o.data.materials or any(m is None for m in o.data.materials)): (o.data.materials.append(cor('sem_cor', (150, 146, 140), .8)) if not o.data.materials else [o.data.materials.__setitem__(i, cor('sem_cor', (150, 146, 140), .8)) for i, m in enumerate(o.data.materials) if m is None])
    return s

def senta(A, t, assento, giro, pes, frente=8, cabeca=(0, 0, 0), vivo=.6): K.Gente.sentado(A, t, assento, giro, pes, frente, cabeca, vivo)
def anda_(A, t, P, **k):
    import types
    if not hasattr(A, 'em_pe'): A.em_pe = types.MethodType(K.Gente.em_pe, A)
    return anda(A, t, P, **k)
def mata(M):
    """matriz -> (lugar, graus) para K.anima"""
    e = Matrix(M.tolist() if hasattr(M, 'tolist') else M); return tuple(e.translation), tuple(math.degrees(x) for x in e.to_euler())
def eixos(z, x, o):
    """matriz com Z = z, X perto de x e origem o"""
    z = un(np.asarray(z, float)); x = np.asarray(x, float); x = un(x - z * (x @ z)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, o; return M
LONGE = lambda i: (30 + i * 1.3, 60, -20)
def mostra(o, f0, f1, N, i=0, onde=None):
    """o objeto só existe entre f0 e f1 (fora disso fica embaixo do chão, longe)"""
    for f in range(N): (loc, r_) = mata(onde(f)) if onde and f0 <= f < f1 else (LONGE(i), (0, 0, 0)); (f0 <= f < f1 or f in (0, f0 - 1, f1, N - 1)) and K.anima(o, f, loc, r_)
    K.linear(o)
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if f0 - 1.5 < k.co[0] < f0 - .5 or f1 - 1.5 < k.co[0] < f1 - .5 else 'LINEAR'
def toco(x, y, h, r=.17):
    """toco de tronco: casca riscada de alto a baixo (nervuras de verdade) e topo serrado claro"""
    nz, na = 26, 120; me = D.meshes.new('toco'); P, U, F = [], [], []
    for i in range(nz + 1):
        z = -.03 + (h + .024) * i / nz
        for j in range(na + 1): a = 2 * math.pi * j / na; k = 1 + .050 * abs(math.sin(a * 13 + 1.3 * math.sin(z * 21))) + .03 * math.sin(a * 5 + 2) + .10 * max(0, 1 - max(z, 0) / .09); P.append((x + r * k * math.cos(a), y + r * k * math.sin(a), z)); U.append((a * r * 1.2, z * 1.2))
    for i in range(nz):
        for j in range(na): b = i * (na + 1) + j; F.append((b, b + 1, b + na + 2, b + na + 1))
    me.from_pydata(P, [], F); u = me.uv_layers.new(name='UV'); [setattr(u.data[l.index], 'uv', U[l.vertex_index]) for l in me.loops]; me.materials.append(K.tx('brown_planks_03', 1.4, 'casca_m', .95, cor=(150, 118, 92))); [setattr(p, 'use_smooth', True) for p in me.polygons]; bpy.context.scene.collection.objects.link(D.objects.new('toco', me))
    q.torno('toco_t', [(r * .97, 0), (r * .95, .008), (0, .010)], cor('serrado', (196, 158, 112), .85), 48, (x, y, h - .010))
def lampada_mala(w=5): return K.luz('l_mala', 'area', (0, 1.75, 1.30), w, (1, .97, .92), (0, 1.75, .6), .55, reflete=False)
XM, YC = 1.30, 6.6                                                                              # onde o macaco espia e a linha da cerca
def espia(m, t, pos=(XM, YC + .30, .40), olho=(0, 2.4, 1.0), sobe=0, boca=0, arreg=.8, sorri=0, giro=0, incl=8):
    """sentado no toco atrás da cerca, mãos na travessa do meio, cabeça entre as travessas"""
    m.poe(m.amostra('SITTING_IDLE', .5 + t * .6), pos=(pos[0], pos[1], pos[2] + sobe), giro=giro, incl=-incl, quadril=True); m.olha(olho, lim=80, pescoco=.55); m.rosto(boca, sorri, arreg)
    for l, sx in (('L', 1), ('R', -1)): m.cabo(l, (pos[0] + sx * .125, YC - .035, .66 + .034), (-sx, .0, .0), (0, .25, -1), (sx * .8, .5, -.8), .62, .030)
    return m.rabo(t)
def mao_cabo(A, l, c, eixo, palma, raio, pose, cotovelo, ao_longo=.080, ombro=4):
    """leva a mão até o cabo: c = ponto do cabo no meio da mão; eixo = para onde aponta o lado do indicador; palma = para onde olha a palma"""
    a = un(np.asarray(eixo, float)); p = np.asarray(palma, float); p = un(p - a * (p @ a)); m = np.cross(a, p) * (1 if l == 'l' else -1); A.braco(l, np.asarray(c, float) - m * ao_longo - p * (raio + .0165), un(np.asarray(cotovelo, float)), m, p, pose=pose, ombro=ombro)
