# ATUAR: dá vida ao ator de cinema (ator.py) dentro de qualquer cena do Blender. Tudo é função do tempo: a cena pede poses e a classe grava quadro a quadro.
#   import atuar; A = atuar.Ator('davi_ator.blend'); A.base(...); A.gravar(f0, f1, funcao); A.cara(...); A.vestir(f0, f1); A.ligar(); (render)
# Esqueleto em numpy (rápido e sem depender da ordem do Blender): mãos e pés por cinemática inversa, coluna distribuída, torção do antebraço, dedos por pose.
import bpy, os, json, math, struct, numpy as np
from mathutils import Vector, Matrix, Quaternion
Z4 = np.eye(4)
def rot(eixo, g):                                                             # matriz 3x3 de giro (graus)
    e = np.asarray(eixo, float); n = np.linalg.norm(e)
    if n < 1e-9 or abs(g) < 1e-9: return np.eye(3)
    x, y, z = e / n; a = math.radians(g); c, s = math.cos(a), math.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
un = lambda v: np.asarray(v, float) / max(1e-9, np.linalg.norm(v))
def entre(a, b):                                                              # giro mínimo que leva a direção a até b
    a, b = un(a), un(b); c = np.cross(a, b); d = float(np.clip(a @ b, -1, 1)); n = np.linalg.norm(c)
    if n < 1e-8: return np.eye(3) if d > 0 else rot(np.cross(a, [1, 0, 0]) if abs(a[0]) < .9 else np.cross(a, [0, 1, 0]), 180)
    return rot(c, math.degrees(math.atan2(n, d)))
suave = lambda x: (lambda t: t * t * t * (t * (t * 6 - 15) + 10))(min(1.0, max(0.0, x)))      # mínimo solavanco: começa e termina parado
def curva(t, pontos):
    """valor no tempo t passando por [(tempo, valor), ...] sem solavanco; o valor pode ser número ou vetor"""
    if t <= pontos[0][0]: return np.asarray(pontos[0][1], float)
    for (a, va), (b, vb) in zip(pontos, pontos[1:]):
        if t <= b: k = suave((t - a) / max(1e-6, b - a)); return np.asarray(va, float) * (1 - k) + np.asarray(vb, float) * k
    return np.asarray(pontos[-1][1], float)
PANOS = None                                                                     # pasta com as camisetas já simuladas (.pano); o estudio.py preenche
class Vivo:
    """ruído lento e contínuo (corpo nunca fica 100% parado): soma de senos sem período comum"""
    def __init__(s, semente): r = np.random.default_rng(semente); s.f = r.uniform(.11, .75, (12, 5)); s.p = r.uniform(0, 6.28, (12, 5))
    def __call__(s, i, t): return float(np.sin(t * 6.283 * s.f[i] + s.p[i]).sum() / 3.2)

DEDOS = {'solta': dict(index=(12, 18, 10), middle=(16, 22, 13), ring=(20, 25, 15), pinky=(24, 27, 16), polegar=.35), 'plana': dict(index=(2, 4, 2), middle=(3, 4, 2), ring=(4, 5, 3), pinky=(6, 6, 4), polegar=.15),
         'mesa': dict(index=(14, 16, 8), middle=(16, 18, 9), ring=(19, 20, 10), pinky=(22, 22, 12), polegar=.3), 'punho': dict(index=(60, 92, 16), middle=(64, 92, 16), ring=(65, 93, 18), pinky=(65, 93, 20), polegar=1, pol=[(.70, .20, .62), (.48, -.80, .30), (.12, -.98, -.18)], junta=dict(ring=4, pinky=13)), 'segura': dict(index=(38, 42, 24), middle=(42, 46, 26), ring=(46, 48, 28), pinky=(50, 50, 30), polegar=.75)}

class Ator:
    def __init__(s, blend, pos=(0, 0, 0), giro=0):
        with bpy.data.libraries.load(os.path.abspath(blend)) as (de, para): para.objects = list(de.objects)
        s.O = {o.name.split('.')[0]: o for o in para.objects if o}; s.cena = bpy.context.scene; [s.cena.collection.objects.link(o) for o in s.O.values()]
        s.arm = s.O['esqueleto']; s.D = dict(np.load(os.path.splitext(os.path.abspath(blend))[0] + '.npz')); s.chaves = list(s.D['nomes']); s.cp = s.O['corpo']; s.vivo = Vivo(3)
        bpy.context.view_layer.update(); T = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(math.radians(giro), 4, 'Z'); soltos = [o for o in s.O.values() if o.parent is None]; print('ATOR peças soltas', [o.name for o in soltos]); W0 = [T @ o.matrix_world.copy() for o in soltos]; [setattr(o, 'matrix_world', w) for o, w in zip(soltos, W0)]; s.giro = giro; bpy.context.view_layer.update(); s.MW = np.array(s.arm.matrix_world); s.IW = np.linalg.inv(s.MW)
        bs = s.arm.data.bones; s.nomes = [b.name for b in bs]; s.ix = {n: i for i, n in enumerate(s.nomes)}; s.pai = [s.ix[b.parent.name] if b.parent else -1 for b in bs]; s.R0 = np.stack([s.MW @ np.array(b.matrix_local) for b in bs]); s.desc = {}
        for i in range(len(bs)): s.desc[i] = [j for j in range(len(bs)) if s._sobe(j, i)]
        s.M = s.R0.copy(); s.altura = float(s.D['olho'][2])
    def _sobe(s, j, i):
        while j != -1:
            if j == i: return True
            j = s.pai[j]
        return False
    # ---- esqueleto
    def zera(s): s.M = s.R0.copy(); return s
    def P(s, n): return s.M[s.ix[n]][:3, 3].copy()
    def gira(s, n, R, soltos=()):                                             # gira o osso e tudo o que vem depois dele em volta da cabeça do osso
        i = s.ix[n]; c = s.M[i][:3, 3].copy(); T = np.eye(4); T[:3, :3] = R; T[:3, 3] = c - R @ c; k = s.desc[i]; s.M[k] = T @ s.M[k]
    def anda(s, n, v): s.M[s.desc[s.ix[n]], :3, 3] += np.asarray(v, float)
    def rumo(s, n, filho, d, f=1.0): q = Matrix(entre(s.P(filho) - s.P(n), d).tolist()).to_quaternion(); q = Quaternion().slerp(q, f); s.gira(n, np.array(q.to_matrix()))
    def dirc(s, a, b): return un(s.P(b) - s.P(a))
    def dois_ossos(s, a, b, c, alvo, polo):
        """cinemática inversa de dois ossos: leva c até o alvo com a dobra apontando para o polo"""
        A, L1, L2 = s.P(a), np.linalg.norm(s.P(b) - s.P(a)), np.linalg.norm(s.P(c) - s.P(b)); v = np.asarray(alvo, float) - A; d = min(np.linalg.norm(v), (L1 + L2) * .9985); v = un(v); an = math.acos(np.clip((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)); p = np.asarray(polo, float); p = un(p - v * (p @ v))
        s.rumo(a, b, v * math.cos(an) + p * math.sin(an)); ax = s.dirc(a, b); tira = lambda q: q - ax * (q @ ax); d0, d1 = tira(s.dirc(b, c)), tira(un(A + v * d - s.P(b)))
        if np.linalg.norm(d0) > .2 and np.linalg.norm(d1) > .03: g = math.degrees(math.atan2(np.cross(un(d0), un(d1)) @ ax, un(d0) @ un(d1))); s.gira(a, rot(ax, g))      # o osso de cima gira junto com a dobra (cotovelo não torce a pele)
        s.rumo(b, c, A + v * d - s.P(b))
    def tronco(s, frente=0, lado=0, torce=0, eixo=None):
        """dobra a coluna distribuindo entre as três vértebras do esqueleto (graus; frente positivo = curva para a frente)"""
        X, Y = s._eixos()
        for n, k in (('spine_01', .30), ('spine_02', .36), ('spine_03', .34)): s.gira(n, rot(X, frente * k) @ rot(Y, lado * k) @ rot([0, 0, 1], torce * k))
    def _eixos(s): R = s.M[s.ix['pelvis']][:3, :3] @ np.linalg.inv(s.R0[s.ix['pelvis']][:3, :3]) @ rot([0, 0, 1], s.giro); return R @ np.array([1., 0, 0]), R @ np.array([0, -1., 0])
    def cabeca(s, baixa=0, vira=0, inclina=0):
        """baixa > 0 = queixo para o peito; vira > 0 = para a esquerda dele; pescoço leva 40%, cabeça 60%"""
        X, Y = s._eixos()
        for n, k in (('neck_01', .4), ('head', .6)): s.gira(n, rot([0, 0, 1], vira * k) @ rot(X, baixa * k) @ rot(Y, inclina * k))
    def perna(s, l, pe, joelho=(0, -1, 0), ponta=None, sola=None):
        """pe = posição do tornozelo; ponta = direção para onde o pé aponta; sola = normal da sola (para cima no chão)"""
        s.dois_ossos('thigh_' + l, 'calf_' + l, 'foot_' + l, pe, joelho)
        if ponta is not None: s.orienta('foot_' + l, 'ball_' + l, ponta, sola if sola is not None else (0, 0, 1))
    def orienta(s, n, filho, d, cima):
        """osso aponta para d e a face que em repouso olhava para cima (z) continua olhando para 'cima'"""
        i = s.ix[n]; z = s.M[i][:3, :3] @ np.linalg.inv(s.R0[i][:3, :3]); f0 = s.R0[s.ix[filho]][:3, 3] - s.R0[i][:3, 3]; f0[2] = 0; f0 = un(f0); B0 = np.stack([np.cross([0, 0, 1.], f0), f0, [0, 0, 1.]], 1); u = un(cima); d = un(np.asarray(d, float) - u * (np.asarray(d, float) @ u)); B1 = np.stack([np.cross(u, d), d, u], 1); s.gira(n, B1 @ B0.T @ np.linalg.inv(z))
    def ombro(s, l, v, extra=0.0, _=False):
        """clavícula: cai com o braço pendurado, sobe um terço do que o braço sobe e avança quando ele vai para a frente. extra > 0 encolhe o ombro"""
        if extra is None: return
        sx = 1 if l == 'l' else -1; X, Y = s._eixos(); v = un(v); e = math.degrees(math.acos(np.clip(-v[2], -1, 1))); s.gira('clavicle_' + l, rot([0, 0, 1], -sx * 14 * max(0, float(v @ Y))) @ rot(Y, sx * (-8 + .26 * max(0, e - 25) + extra)))
    def braco(s, l, mao, cotovelo, dedos_para=None, palma=None, pose='solta', ombro=0.0):
        """mao = posição do punho; cotovelo = para onde ele aponta; dedos_para = direção dos dedos; palma = para onde a palma olha. O giro da palma é repartido no antebraço"""
        sx = 1 if l == 'l' else -1; s.ombro(l, np.asarray(mao, float) - s.P('upperarm_' + l), ombro)
        s.dois_ossos('upperarm_' + l, 'lowerarm_' + l, 'hand_' + l, mao, cotovelo)
        if dedos_para is not None:
            ei = s.dirc('lowerarm_' + l, 'hand_' + l); m0 = s.dirc('hand_' + l, 'middle_01_' + l); lado = un(s.P('index_01_' + l) - s.P('pinky_01_' + l)); pa = np.cross(m0, lado) * (1 if l == 'l' else -1); B0 = np.stack([m0, un(pa - m0 * (pa @ m0)), np.cross(m0, un(pa - m0 * (pa @ m0)))], 1); m1 = un(dedos_para); p1 = np.asarray(palma, float); p1 = un(p1 - m1 * (p1 @ m1)); B1 = np.stack([m1, p1, np.cross(m1, p1)], 1); R = B1 @ B0.T
            q = Matrix(R.tolist()).to_quaternion(); pr = Vector((q.x, q.y, q.z)).dot(Vector(ei)); g = math.degrees(2 * math.atan2(pr, q.w)); g = (g + 180) % 360 - 180; s.gira('hand_' + l, R)
            for n, k in (('lowerarm_tw1_', .5), ('lowerarm_tw2_', 1.)) if 'lowerarm_tw1_' + l in s.ix else (): i = s.ix[n + l]; c = s.M[i][:3, 3].copy(); T = np.eye(4); r = rot(ei, g * k); T[:3, :3] = r; T[:3, 3] = c - r @ c; s.M[i] = T @ s.M[i]
        s.dedos(l, pose)
    def solto(s, l, abre=9, frente=4, dobra=13, afasta=3, pose='solta', ombro=0.0):
        """braço pendurado, afastado do corpo (nunca encosta): graus de abertura, para a frente, dobra do cotovelo e afastamento do antebraço"""
        sx = 1 if l == 'l' else -1; X, Y = s._eixos(); z = np.array([0, 0, -1.]); r = math.radians; u = un(X * sx * math.sin(r(abre)) + Y * math.sin(r(frente)) + z * math.cos(r(abre)) * math.cos(r(frente))); f = un(rot(np.cross(u, Y), dobra) @ u + X * sx * math.tan(r(afasta)))
        s.ombro(l, u * L1 + f * L2 if (L1 := np.linalg.norm(s.P('lowerarm_' + l) - s.P('upperarm_' + l))) and (L2 := np.linalg.norm(s.P('hand_' + l) - s.P('lowerarm_' + l))) else u, ombro, True)
        A, L1, L2 = s.P('upperarm_' + l), np.linalg.norm(s.P('lowerarm_' + l) - s.P('upperarm_' + l)), np.linalg.norm(s.P('hand_' + l) - s.P('lowerarm_' + l)); s.braco(l, A + u * L1 + f * L2, un(u * L1 - (u * L1 + f * L2) * .5 - Y * .05), un(f + X * -sx * .06 + z * .22), un(-X * sx + Y * -.30), pose, None)
    def dedos(s, l, pose):
        h = s.ix['hand_' + l]; dd_ = [i for i in s.desc[h] if i != h]; s.M[dd_] = (s.M[h] @ np.linalg.inv(s.R0[h])) @ s.R0[dd_]      # dedos partem sempre do repouso: sem isto a dobra SOMA com a do gesto anterior
        P = DEDOS[pose] if isinstance(pose, str) else pose; m_ = s.dirc('hand_' + l, 'middle_01_' + l); lado = un(s.P('index_01_' + l) - s.P('pinky_01_' + l)); palma = np.cross(m_, lado) * (1 if l == 'l' else -1); ex = np.cross(m_, palma)
        md = s.dirc('middle_01_' + l, 'middle_02_' + l)
        for k in ('index', 'ring', 'pinky'): a = s.dirc(f'{k}_01_{l}', f'{k}_02_{l}'); s.rumo(f'{k}_01_{l}', f'{k}_02_{l}', a * .45 + md * .55)
        for k in ('index', 'middle', 'ring', 'pinky'):
            if P.get('leque'): s.gira(f'{k}_01_{l}', rot(palma, P['leque'] * dict(index=-1.0, middle=-.15, ring=.75, pinky=1.7)[k] * (1 if l == 'l' else -1)))      # dedos abertos em leque
            if P.get('junta', {}).get(k): s.gira(f'{k}_01_{l}', rot(palma, P['junta'][k] * (1 if l == 'l' else -1)))      # junta: graus por dedo (negativo = encosta no médio)
            for q, g in zip('123', P[k]): s.gira(f'{k}_0{q}_{l}', rot(ex, g))
        if P.get('pol'):                                                                       # polegar por direção: (dedos, lado do indicador, palma) de cada osso; é o que fecha a mão de verdade
            for q, (a, b, c) in zip('123', P['pol']):
                n = f'thumb_0{q}_{l}'; d0, d1 = un(s.M[s.ix[n]][:3, 1]), un(m_ * a + lado * b + palma * c); e = np.cross(d0, d1); g = math.degrees(math.atan2(np.linalg.norm(e), d0 @ d1)); g > .01 and s.gira(n, rot(un(e), g))
            return
        t = P['polegar']; s.rumo('thumb_01_' + l, 'thumb_02_' + l, m_ * (.80 - .15 * t) + lado * (.52 - .45 * t) + palma * (.18 + .75 * t), .85); s.rumo('thumb_02_' + l, 'thumb_03_' + l, m_ * .95 + lado * (.22 - .55 * t) + palma * (.10 + .55 * t), .8)
    # ---- gravação
    def grava(s, f):
        L = s.IW @ s.M; L0 = s.IW @ s.R0
        for i, n in enumerate(s.nomes):
            p = s.pai[i]; b = np.linalg.inv(L0[i]) @ (L[i] if p < 0 else L0[p] @ np.linalg.inv(L[p]) @ L[i]); pb = s.arm.pose.bones[n]; q = Matrix(b[:3, :3].tolist()).to_quaternion(); u = s._uq.get(n) if hasattr(s, '_uq') else None
            if u and u.dot(q) < 0: q.negate()
            s.__dict__.setdefault('_uq', {})[n] = q.copy(); pb.rotation_quaternion = q; pb.location = Vector(b[:3, 3].tolist()); pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
    def gravar(s, f0, f1, pose, pre=44, segura=12):
        """grava a atuação (pose(t em segundos) monta s.M) e, antes de f0, a passagem do repouso até a primeira pose, para o tecido cair direito"""
        fps = s.cena.render.fps; s.f0, s.f1, s.pre = f0, f1, pre; s._uq = {}; s.zera(); s.grava(f0 - pre); s.zera(); pose(0.0); s.grava(f0 - segura); s.grava(f0)
        for f in range(f0, f1 + 1): s.zera(); pose((f - f0) / fps); s.grava(f)
        for fc in s.arm.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = 'LINEAR' if k.co[0] >= f0 else 'BEZIER'
    def cara(s, f, **v):
        """expressão no quadro f: nomes das chaves (dia1..dia7, eye-left-closure...) ou atalhos pisca, olhos (fechar), boca (abrir)"""
        for k, x in v.items():
            for n in {'pisca': ('eye-left-closure', 'eye-right-closure'), 'boca': ('mouth-open',)}.get(k, (k.replace('_', '-'),)):
                for o in s.O.values():
                    kb = o.data.shape_keys.key_blocks if o.type == 'MESH' and o.data.shape_keys else {}
                    if n in kb: kb[n].slider_max = 1.5; kb[n].value = x; kb[n].keyframe_insert('value', frame=f)
    def olhar(s, f, p): s.O['mira'].location = p; s.O['mira'].keyframe_insert('location', frame=f)
    def estado(s, f, cansaco=0.0, oleo=0.0):
        for o in s.O.values():
            for n, v in (('cansaco', cansaco), ('oleo', oleo)):
                if n in o: o[n] = float(v); o.keyframe_insert(f'["{n}"]', frame=f)
    # ---- tecido
    def _pinos(s, manga=.62, axila=.80):
        """a manga acompanha o braço por molas fracas e a dobra da axila anda com a pele (fora das colisões): sem isso o braço levado à frente fura o tecido e a manga sobe. As costas ganham folga de pano (grupo 'folga'): sem ela, os dois braços à frente esticam o tecido através do corpo"""
        cs = s.O['camiseta']; me = cs.data; n = len(me.vertices); G = {g.index: g.name for g in cs.vertex_groups}; M = np.array(cs.matrix_world); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; w = np.zeros(n); W = {l: np.zeros(n) for l in 'lr'}
        for v in me.vertices:
            for g in v.groups:
                m = G[g.group]
                if m == 'pino': w[v.index] = max(w[v.index], g.weight)
                elif m[:-1] in ('upperarm_', 'lowerarm_'): W[m[-1]][v.index] += g.weight
        pn = cs.vertex_groups['pino']; sc = cs.vertex_groups.get('sem_colisao') or cs.vertex_groups.new(name='sem_colisao'); s._axila = np.zeros(n, bool)
        for l in 'lr':
            a0, a1 = [np.array(s.arm.matrix_world @ s.arm.data.bones[k + l].head_local) for k in ('upperarm_', 'lowerarm_')]; L = np.linalg.norm(a1 - a0); ax = (a1 - a0) / L; d = co - a0; h = d @ ax; b = W[l]; k = np.clip((b - .30) / .45, 0, 1); w = np.maximum(w, manga * k * k * (3 - 2 * k)); baixo = -(d - h[:, None] * ax)[:, 2]
            cr = (b > .10) & (b < .93) & (baixo > .018) & (h < .42 * L); w = np.where(cr, np.maximum(w, axila * np.clip((baixo - .010) / .022, 0, 1)), w); s._axila |= cr & (w > .45)
        [pn.add([i], float(x), 'REPLACE') for i, x in enumerate(w) if x > .01]; sc.add([int(i) for i in np.where(s._axila)[0]], 1.0, 'REPLACE'); s._bracos = W; q = np.empty(n * 3, np.float32); me.attributes['rest'].data.foreach_get('vector', q); q = q.reshape(-1, 3); k = np.clip(q[:, 1] / .04, 0, 1) * np.clip((q[:, 2] - .88) / .08, 0, 1) * np.clip((.17 - np.abs(q[:, 0])) / .04, 0, 1); fg = cs.vertex_groups.get('folga') or cs.vertex_groups.new(name='folga'); [fg.add([i], float(1 - x), 'REPLACE') for i, x in enumerate(k)]
    def _confere(s, v, bv, f, R):
        """mede a roupa no quadro: pontos dentro do corpo e altura da barra da manga no braço (0 = ombro, 1 = cotovelo)"""
        d = np.array([(Vector(p) - q[0]).dot(q[1]) for p in v.tolist() for q in [bv.find_nearest(Vector(p))]]); x = np.empty(len(v), np.float32); s.O['camiseta'].data.attributes['barra_d'].data.foreach_get('value', x); H = []
        for l in 'lr': a0, a1 = [np.array(s.arm.matrix_world @ s.arm.pose.bones[k + l].head) for k in ('upperarm_', 'lowerarm_')]; L = np.linalg.norm(a1 - a0); H.append((v[(s._bracos[l] > .6) & (x < .012)] - a0) @ (a1 - a0) / L / L)
        ok = ~s._axila; R.append((f, int((d[ok] < -.001).sum()), float(d[ok].min() * 1000), float(np.concatenate(H).min()), float(np.concatenate(H).max())))
    def _combina(s, arquivo, passo=12):
        from mathutils.bvhtree import BVHTree
        b = open(arquivo, 'rb').read(); n, _, _, q = struct.unpack('<iffi', b[16:32]); X = np.frombuffer(b, '<f4', offset=32).reshape(q, n, 3); col = s.O['colisor']; s._pinos(); R = []
        if q != s.f1 - s.f0 + 1 or n != len(s.O['camiseta'].data.vertices): return False
        for f in range(s.f0, s.f1 + 1, passo): s.cena.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ec = col.evaluated_get(dg); mc = ec.to_mesh(); u = np.empty(len(mc.vertices) * 3, np.float32); mc.vertices.foreach_get('co', u); W = np.array(col.matrix_world); s._confere(X[f - s.f0], BVHTree.FromPolygons((u.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]).tolist(), [p.vertices[:] for p in mc.polygons]), f, R); ec.to_mesh_clear()
        return max(r[1] for r in R) <= 12 and min(r[3] for r in R) > .38 and max(r[4] for r in R) < 1.02
    def vestir(s, arquivo, extras=(), qualidade=10):
        """simula a camiseta de f0 - pre até f1 e grava em .pc2 (com a cache pronta, só liga)"""
        cs = s.O['camiseta']; f0, f1 = s.f0, s.f1; arquivo = os.path.abspath(arquivo); leve = os.path.join(PANOS or '', os.path.basename(arquivo)[:-4] + '.pano')
        if PANOS and not os.path.exists(arquivo) and os.path.exists(leve):       # já veio simulada junto com o projeto: abre e confere se combina com este movimento
            import pano_leve; pano_leve.solta(leve, arquivo); r = s._combina(arquivo); print('ROUPA', 'OK (veio pronta)' if r else 'pronta não combina com o movimento: simulando de novo', flush=True); r or os.remove(arquivo)
        if not os.path.exists(arquivo):
            from mathutils.bvhtree import BVHTree
            col = s.O['colisor']; s._pinos(); R = []
            for o, e in [(col, .0035), (s.O['calca'], .002)] + list(extras):
                if not any(m.type == 'COLLISION' for m in o.modifiers): o.modifiers.new('col', 'COLLISION')
                o.collision.thickness_outer = e; o.collision.cloth_friction = 8; o.collision.damping = .5
            c = cs.modifiers.new('pano', 'CLOTH'); st = c.settings; st.quality = qualidade; st.mass = .16; st.tension_stiffness = st.compression_stiffness = 14; st.shear_stiffness = 6; st.bending_stiffness = .035; st.vertex_group_shrink = 'folga'; st.shrink_max = -.035; st.shrink_min = -.16; st.shrink_max = -.035; st.tension_damping = 6; st.air_damping = 1.5; st.vertex_group_bending = 'bainha'; st.bending_stiffness_max = 5; st.vertex_group_structural_stiffness = 'bainha'; st.tension_stiffness_max = 45; st.compression_stiffness_max = 45; st.vertex_group_mass = 'pino'; st.pin_stiffness = 20
            c.collision_settings.collision_quality = 5; c.collision_settings.distance_min = .002; c.collision_settings.vertex_group_object_collisions = 'sem_colisao'; c.collision_settings.use_self_collision = False; c.point_cache.frame_start = f0 - s.pre; c.point_cache.frame_end = f1; Q = []
            for f in range(f0 - s.pre, f1 + 1):
                s.cena.frame_set(f)
                if f >= f0: dg = bpy.context.evaluated_depsgraph_get(); e = cs.evaluated_get(dg); me = e.to_mesh(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); W = np.array(cs.matrix_world); Q.append((v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]).astype(np.float32)); e.to_mesh_clear()
                if f >= f0 and (f - f0) % 6 == 0: ec = col.evaluated_get(dg); mc = ec.to_mesh(); u = np.empty(len(mc.vertices) * 3, np.float32); mc.vertices.foreach_get('co', u); W = np.array(col.matrix_world); s._confere(Q[-1], BVHTree.FromPolygons((u.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]).tolist(), [p.vertices[:] for p in mc.polygons]), f, R); ec.to_mesh_clear()
            pior = max(R, key=lambda r: r[1]); lo, hi = min(r[3] for r in R), max(r[4] for r in R); print('ROUPA', 'OK' if pior[1] <= 12 and lo > .38 and hi < 1.02 else 'FALHA', f'pontos dentro do corpo (pior quadro {pior[0]}): {pior[1]}, {min(r[2] for r in R):.1f} mm; barra da manga entre {lo:.2f} e {hi:.2f} do braço', flush=True)
            with open(arquivo, 'wb') as h: h.write(struct.pack('<12siiffi', b'POINTCACHE2\0', 1, len(Q[0]), float(f0), 1.0, len(Q))); h.write(np.stack(Q).tobytes())
            cs.modifiers.remove(c); [o.modifiers.remove(m) for o in [col, s.O['calca']] + [x[0] for x in extras] for m in list(o.modifiers) if m.type == 'COLLISION']
        [cs.modifiers.remove(m) for m in list(cs.modifiers)]; cs.parent = None; cs.matrix_world = Matrix(); m = cs.modifiers.new('cache', 'MESH_CACHE'); m.cache_format = 'PC2'; m.filepath = arquivo; m.interpolation = 'LINEAR'; m.frame_start = f0
        so = cs.modifiers.new('esp', 'SOLIDIFY'); so.thickness = .0017; so.offset = 0; sb = cs.modifiers.new('sub', 'SUBSURF'); sb.levels = 0; sb.render_levels = 2; return s
    # ---- pelos do rosto acompanham a pele (chamado a cada quadro, inclusive nos meios-quadros do desfoque de movimento)
    def _doador(s, I, W3):
        """para cada cílio, de qual cílio vizinho copiar o movimento: alguns nasceram num ponto da pálpebra que desce menos e ficavam atravessados nela com o olho fechado"""
        if getattr(s, '_doa', None) is None:
            w = np.zeros(len(s.chaves)); w[[s.chaves.index('eye-left-closure'), s.chaves.index('eye-right-closure')]] = 1; d = np.tensordot(w, s.D['DE'], 1); dz = (d[I] * W3[..., None]).sum(1)[:, 2]; o = (s.D['B'][I] * W3[..., None]).sum(1); s._doa = np.arange(len(I)); cima = s.D['cilio_p'][:, -1, 2] > s.D['cilio_p'][:, 0, 2]
            for lado in (1, -1):
                k = np.where((o[:, 0] * lado > 0) & cima)[0]; k = k[np.argsort(o[k, 0])]; z = dz[k]; piso = np.array([np.percentile(z[max(0, j - 22):j + 23], 25) for j in range(len(k))]); bom = z < piso + .0011; b = np.where(bom)[0]
                for j in np.where(~bom)[0]: s._doa[k[j]] = k[b[np.abs(b - j).argmin()]]
        return s._doa
    def pelos(s, *_):
        kb = s.cp.data.shape_keys.key_blocks; w = np.array([kb[n].value for n in s.chaves], np.float32)
        if getattr(s, '_w', None) is not None and np.abs(w - s._w).max() < 1e-5: return
        s._w = w; B = s.D['B']; N = B + np.tensordot(w, s.D['DE'], 1)
        for n in ('sobrancelha', 'cilio', 'penugem'):
            I, W3, P0 = s.D[n + '_i'], s.D[n + '_w'], s.D[n + '_p']
            def quadro(V): a, b, c = V[I[:, 0]], V[I[:, 1]], V[I[:, 2]]; o = (V[I] * W3[..., None]).sum(1); x = b - a; x /= np.linalg.norm(x, axis=1)[:, None]; z = np.cross(x, c - a); z /= np.linalg.norm(z, axis=1)[:, None]; return o, np.stack([x, np.cross(z, x), z], 2)
            o0, R0 = quadro(B); o1, R1 = quadro(N); Rg = R1 @ R0.transpose(0, 2, 1)
            if n == 'cilio': o1 = o0 + (o1 - o0)[s._doador(I, W3)]                              # fio plantado acima da borda não ficava para trás na piscada
            if n == 'cilio':                                                                    # o cílio gira com a pálpebra em volta do olho
                c = np.where(o0[:, :1] > 0, s.D['mucosa_c'][0], s.D['mucosa_c'][1]); a0, a1 = o0 - c, o1 - c; g = np.arctan2(a1[:, 2], -a1[:, 1]) - np.arctan2(a0[:, 2], -a0[:, 1]); g *= 1.25; Rg = np.zeros((len(g), 3, 3)); Rg[:, 0, 0] = 1; Rg[:, 1, 1] = Rg[:, 2, 2] = np.cos(g); Rg[:, 1, 2], Rg[:, 2, 1] = np.sin(g), -np.sin(g)
            P = np.einsum('nij,nkj->nki', Rg, P0 - o0[:, None]) + o1[:, None]; cv = s.O[n].data; cv.position_data.foreach_set('vector', P.astype(np.float32).ravel()); cv.update_tag()
        # mucosa: a borda anda com a pálpebra e o anel de dentro escorrega no globo
        I, W3, L0 = s.D['mucosa_i'], s.D['mucosa_w'], s.D['mucosa_l']; L = (N[I] * W3[..., None]).sum(1) - (B[I] * W3[..., None]).sum(1) + L0; n = len(L) // 2; V = s.D['mucosa_v'].copy(); q = 0; M_ = (L - L0).reshape(2, n, 3); L = L0 + (sum(np.roll(M_, k_, 1) for k_ in range(-4, 5)) / 9).reshape(-1, 3)
        for e in range(2): l, l0 = L[e * n:(e + 1) * n], L0[e * n:(e + 1) * n]; c, r = s.D['mucosa_c'][e], s.D['mucosa_r'][e]; d = l - c; d /= np.linalg.norm(d, axis=1)[:, None]; V[q:q + n] += l - l0; V[q + n:q + 2 * n] += l - l0; V[q + 2 * n:q + 3 * n] = c + d * r * 1.002; q += 3 * n
        me = s.O['mucosa'].data; me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.update()
    def vida(s, f0, f1, forca=1.0):
        """rosto nunca parado: a testa, a sobrancelha e a bochecha tremem de leve, e um lado nunca faz igual ao outro"""
        kb = s.cp.data.shape_keys.key_blocks; ac = s.cp.data.shape_keys.animation_data and s.cp.data.shape_keys.animation_data.action; r = np.random.default_rng(11)
        for n, a in (('eyebrows-left-inner-up', .10), ('eyebrows-right-inner-up', .08), ('eyebrows-left-down', .07), ('eyebrows-right-down', .09), ('eyebrows-left-up', .06), ('eyebrows-right-up', .05), ('bochecha', .08), ('nariz-franze', .06), ('queixo', .10), ('eye-left-slit', .06), ('eye-right-slit', .05)):
            if n not in kb: continue
            fc = ac and ac.fcurves.find(f'key_blocks["{n}"].value'); base = [fc.evaluate(f) if fc else kb[n].value for f in range(f0, f1 + 1)]; w = r.uniform(.25, 1.1, 3); p = r.uniform(0, 6.28, 3); lado = 1 if 'left' in n else r.uniform(.82, .95)
            for f, b in zip(range(f0, f1 + 1), base): t = f / 24; kb[n].value = max(0, b * lado + forca * a * (.35 + .5 * sum(np.sin(6.283 * t * w + p)) / 3)); kb[n].keyframe_insert('value', frame=f)
    def ligar(s):
        c_ = bpy.context.scene; s.vida(c_.frame_start, c_.frame_end, s.O['corpo'].get('vida', 1.0)); s._h = lambda *a: s.pelos(); bpy.app.handlers.frame_change_post.append(s._h); s.pelos(); s.O['colisor'].hide_render = True; return s

def piscadas(A, f0, f1, semente=1, media=3.2, cansado=0.0, base=0.0):
    """pisca em tempos irregulares: fecha em 3 quadros, abre em 5 (mais lento e mais fundo quando cansado)"""
    r = np.random.default_rng(semente); fps = A.cena.render.fps; f = f0 + r.uniform(.4, 1.6) * fps; A.cara(f0, pisca=base); k = 1 + 1.4 * cansado
    while f < f1 - 8: A.cara(int(f), pisca=base); A.cara(int(f + 3 * k), pisca=1.0); A.cara(int(f + 3 * k + 1 + 2 * cansado), pisca=1.0); A.cara(int(f + 8 * k + 2 * cansado), pisca=base); f += max(.7, r.normal(media, media * .35)) * fps
def render(cena, larg, alt, amostras, placa=False, threads=0, desfoque=True, ruido=.02):
    r = cena.render; r.engine = 'CYCLES'; cy = cena.cycles; cy.samples = amostras; cy.seed = int(os.environ.get('SEMENTE_FIXA', '0')); cy.use_animated_seed = 'SEMENTE_FIXA' not in os.environ; cy.use_adaptive_sampling = True; cy.adaptive_threshold = ruido; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.denoising_prefilter = 'ACCURATE'; r.resolution_x, r.resolution_y, r.resolution_percentage = larg, alt, 100; cy.transparent_max_bounces = 16; cy.sample_clamp_indirect = 6; r.use_motion_blur = desfoque; r.motion_blur_shutter = .45; r.motion_blur_position = 'START'; r.use_persistent_data = True; r.image_settings.file_format = 'PNG'
    if placa:
        pf = bpy.context.preferences.addons['cycles'].preferences
        for t in (os.environ.get('CYCLES_PLACA') or 'OPTIX,CUDA').split(','):
            try: pf.compute_device_type = t; pf.get_devices(); ds = [d for d in pf.devices if d.type == t]
            except Exception: ds = []
            if ds: [setattr(d, 'use', d.type == t) for d in pf.devices]; cy.device = 'GPU'; cy.denoising_use_gpu = True; print('PLACA', t, [d.name for d in ds]); break
    elif threads: r.threads_mode = 'FIXED'; r.threads = threads
    cena.view_settings.view_transform = 'AgX'; cena.view_settings.look = 'AgX - Medium High Contrast'

def parado(A, t, peso=1.0, olha=(0, 0, 0), bracos=((9, 4, 13, 4), (10, -3, 11, 4))):
    """em pé, vivo: o peso cai numa perna, o peito respira, a cabeça flutua"""
    v = A.vivo; resp = math.sin(t * 2 * math.pi / 3.9); X, Y = A._eixos(); pes = {l: A.P('foot_' + l) for l in 'lr'}; A.anda('pelvis', X * (.012 * peso + .004 * v(0, t)) + np.array([0, 0, -.010])); A.gira('pelvis', rot(Y, 1.8 * peso + .3 * v(1, t)) @ rot([0, 0, 1], 3 * peso))
    A.tronco(frente=.6 * v(2, t) - .5 * resp, lado=-2.2 * peso + .4 * v(3, t), torce=-4 * peso); pass
    a, b = ('l', 'r') if peso >= 0 else ('r', 'l'); q = {'l': 1, 'r': -1}
    meio = (pes['l'] + pes['r']) / 2; A.perna(a, meio * [1, 1, 1] + X * q[a] * .070, Y + X * q[a] * .10, Y + X * q[a] * .14); A.perna(b, meio + X * q[b] * .125 + Y * .045, Y + X * q[b] * .25, Y + X * q[b] * .32)
    for l, (ab, fr, do, af) in zip('lr', bracos): A.solto(l, ab + .5 * v(4 if l == 'l' else 5, t), fr + 1.0 * v(6 if l == 'l' else 7, t), do, af, ombro=1.2 * resp)
    A.cabeca(baixa=olha[0] + .8 * v(8, t), vira=olha[1] + 1.2 * v(9, t), inclina=olha[2] + .8 * v(10, t))
