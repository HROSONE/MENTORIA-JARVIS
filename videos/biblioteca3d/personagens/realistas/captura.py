"""CAPTURA: movimento de gente de verdade (CMU, via mocap/bvh2npz.py) no ator de cinema, dentro do Blender.
    c = Captura('113_23', de=0, ate=8.4); c.prepara(A, L, n_quadros)          # L = Lugar(pos, giro) da cena; acerta a frente dele com L.F no começo
    A.gravar(0, n, lambda t: c.aplica(A, t))                                   # ou misture: c.aplica(A, t); Ma = A.M; pose(A, t); A.M = mistura(A, Ma, A.M, w)
O corpo vai por giro (bacia, coluna, pescoço, cabeça); pés e mãos vão por posição, com a escala das pernas e dos braços do menino; pé no chão fica travado; mão e cotovelo nunca entram no corpo."""
import os, math, numpy as np
from mathutils import Matrix, Quaternion
from atuar import un, rot, entre, suave
AQUI = os.path.dirname(os.path.abspath(__file__)); PASTA = os.path.abspath(AQUI + '/../../mocap/giro')
C = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])                               # y para cima (captura) -> z para cima (Blender)
def _mat(q):
    w, x, y, z = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1), np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1), np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)], -2)
def _alisa(a, s):
    if s <= 0: return a
    r = int(math.ceil(s * 3)); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); b = np.concatenate([np.repeat(a[:1], r, 0), a, np.repeat(a[-1:], r, 0)]); return sum(k[i] * b[i:i + len(a)] for i in range(2 * r + 1))
def _orto(R):
    u, _, v = np.linalg.svd(R); return u @ v
def mistura(A, Ma, Mb, w):
    """junta duas poses inteiras do esqueleto (w = 0 fica a, 1 fica b), osso por osso, sem encolher"""
    if w <= 0: return Ma.copy()
    if w >= 1: return Mb.copy()
    M = Ma.copy()
    for i in range(len(M)):
        p = A.pai[i]; la, lb = (Ma[i], Mb[i]) if p < 0 else (np.linalg.inv(Ma[p]) @ Ma[i], np.linalg.inv(Mb[p]) @ Mb[i]); q = Matrix(_orto(la[:3, :3]).tolist()).to_quaternion().slerp(Matrix(_orto(lb[:3, :3]).tolist()).to_quaternion(), w); l = np.eye(4); l[:3, :3] = np.array(q.to_matrix()); l[:3, 3] = la[:3, 3] * (1 - w) + lb[:3, 3] * w; M[i] = l if p < 0 else M[p] @ l
    return M
class Captura:
    def __init__(s, cod, de=0, ate=None, vel=1.0, espelha=False, alisa=1.0):
        d = np.load(cod if os.path.exists(cod) else f'{PASTA}/{cod}.npz'); s.J = [str(x) for x in d['juntas']]; a, b = int(de * 30), int(ate * 30) + 1 if ate else None; q, p = d['q'][a:b].astype(float), d['p'][a:b].astype(float); s.vel = vel; s.rep = d['repouso'].astype(float)
        P = _alisa(p @ C.T, alisa); R = C @ _mat(_alisa(q, alisa)) @ C.T; s.rep = s.rep @ C.T
        if espelha:                                                             # troca esquerda e direita
            E = np.diag([-1., 1, 1]); tr = [s.J.index(n.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right') if 'Left' in n or 'Right' in n else ('R' + n[1:] if n.startswith(('LHip', 'LThumb')) else 'L' + n[1:] if n.startswith(('RHip', 'RThumb')) else n)) for n in s.J]; P = P[:, tr] @ E; R = E @ R[:, tr] @ E; s.rep = s.rep[tr] @ E
        s.P, s.R, s.n, s.dura = P, np.array([[_orto(x) for x in y] for y in R]) if len(R) < 400 else R, len(P), (len(P) - 1) / 30 / vel
    def i(s, n): return s.J.index(n)
    def ciclo(s, vezes=6, minimo=.45, emenda=4):
        """repete a passada sem emenda: acha os dois quadros mais parecidos, tira o desvio e encadeia (corrida, caminhada)"""
        h = s.i('Hips'); rel = s.P - s.P[:, h:h + 1] * [1, 1, 0]; m = int(minimo * 30); melhor = min(((np.linalg.norm(rel[a] - rel[b], axis=1).mean() + .4 * np.linalg.norm((rel[a + 1] - rel[a]) - (rel[b] - rel[b - 1]), axis=1).mean(), a, b) for a in range(1, s.n - m - 1) for b in range(a + m, s.n)), key=lambda x: x[0]); _, a, b = melhor; L = b - a; dd = (s.P[b, h] - s.P[a, h]) * [1, 1, 0]; P, R = s.P[a:b].copy(), s.R[a:b].copy()
        dif = s.P[a] + dd - s.P[b]                                                    # o que sobra na emenda se espalha pela passada
        for k in range(L): P[k] += dif * (k / L)
        qa = [Matrix(x.tolist()).to_quaternion() for x in s.R[a]]; qb = [Matrix(x.tolist()).to_quaternion() for x in s.R[b]]
        for k in range(L):
            for j in range(len(s.J)): c = qb[j].rotation_difference(qa[j]); c = Quaternion().slerp(c, k / L); R[k, j] = np.array(Matrix(R[k, j].tolist()).to_quaternion().to_matrix() @ c.to_matrix()) if False else np.array((qa[j] @ qb[j].inverted()).to_matrix().to_quaternion().slerp(Quaternion(), 1 - k / L).to_matrix()) @ R[k, j]
        s.P = np.concatenate([P + dd * v for v in range(vezes)]); s.R = np.concatenate([R] * vezes); s.n = len(s.P); s.dura = (s.n - 1) / 30 / s.vel; print('CICLO', a, b, 'erro', round(melhor[0], 4), 'anda', np.round(np.linalg.norm(dd), 2), 'm por passada de', round(L / 30, 2), 's'); return s
    def _em(s, X, t): x = min(max(t * s.vel, 0), (s.n - 1) / 30) * 30; k = min(int(x), s.n - 2); u = x - k; return X[k] * (1 - u) + X[k + 1] * u
    def prepara(s, A, L, n, fps=24, frente=0.0, solta_pes=False, fecha=1.0):
        """frente = giro extra (graus) em relação a L.F; fecha < 1 aproxima os pés; solta_pes = não trava no chão (pulo, queda)"""
        i = s.i; s.A, s.L = A, L; m = lambda a, b: float(np.median(np.linalg.norm(s.P[:, i(a)] - s.P[:, i(b)], axis=1))); d = lambda a, b: float(np.linalg.norm(A.R0[A.ix[a]][:3, 3] - A.R0[A.ix[b]][:3, 3]))
        s.k = (d('thigh_l', 'calf_l') + d('calf_l', 'foot_l')) / (m('LeftUpLeg', 'LeftLeg') + m('LeftLeg', 'LeftFoot')); s.kb = (d('upperarm_l', 'lowerarm_l') + d('lowerarm_l', 'hand_l')) / (m('LeftArm', 'LeftForeArm') + m('LeftForeArm', 'LeftHand')); s.hp = {l: float(np.percentile(s.P[:, i(N + 'Foot'), 2], 8)) for l, N in (('l', 'Left'), ('r', 'Right'))}; s.ha = (s.hp['l'] + s.hp['r']) / 2
        f = s.R[0, i('Hips')] @ np.array([0, -1., 0]); yaw = math.degrees(math.atan2(f[0], -f[1])); s.G = rot([0, 0, 1], L.giro - yaw + frente); s.gir = rot([0, 0, 1], -L.giro); q0 = (s.P[0, i('LeftUpLeg')] + s.P[0, i('RightUpLeg')]) / 2; s.q0 = np.array([q0[0], q0[1], 0])
        s.mundo = lambda p: s.G @ ((np.asarray(p) - s.q0) * s.k - np.array([0, 0, s.ha * s.k])) + L.o + np.array([0, 0, .057])
        # sola do pé parado = chão reto (cada pessoa capturada tem um desvio)
        T = [q / fps for q in range(n + 2)]; s.pes = {}
        for l, N in (('l', 'Left'), ('r', 'Right')):
            pz = np.array([s.mundo(s._em(s.P[:, i(N + 'Foot')], t)) for t in T]); pz[:, 2] -= (s.hp[l] - s.ha) * s.k; R = np.array([s._em(s.R[:, i(N + 'Foot')], t) for t in T]); v = np.linalg.norm(np.gradient(pz, axis=0), axis=1) * fps; chao = (v < .16) & (pz[:, 2] < .057 + .045); ca = R[chao] if chao.any() else R; cima = un((ca @ np.array([0, 0, 1.])).mean(0)); K = entre(cima, [0, 0, 1.]); R = np.array([K @ r for r in R]); trava = np.zeros(len(T)); of = np.zeros((len(T), 3))
            if not solta_pes:
                k = 0
                while k < len(T):
                    if chao[k]:
                        j = k
                        while j + 1 < len(T) and chao[j + 1] and np.linalg.norm(pz[j + 1, :2] - pz[k, :2]) < .055: j += 1
                        if j - k >= 2:
                            c = pz[k:j + 1].mean(0); c[2] = max(.057, c[2] - .012)
                            for u in range(max(0, k - 5), min(len(T), j + 6)): w = 1 if k <= u <= j else suave(1 - (k - u if u < k else u - j) / 6); alvo = (c - pz[min(max(u, k), j)]) * w; of[u] = alvo if w >= trava[u] else of[u]; trava[u] = max(trava[u], w)
                        k = j + 1
                    else: k += 1
            s.pes[l] = (pz + _alisa(of, .8), R, trava)
        s.fps = fps; s.fecha = fecha; return s
    def aplica(s, A, t, dedos='solta', extra=None, bracos=True, pernas=True, cabeca=1.0, tronco=1.0):
        """monta A.M no segundo t. extra(A, t) = acertos por cima do corpo antes de braços e pernas (ex.: curvar mais); tronco < 1 endireita o corpo (a pessoa capturada pendia para um lado)"""
        i = s.i; A.zera(); G = s.G; g = lambda n: G @ _orto(s._em(s.R[:, i(n)], t)) @ s.gir; h = s.mundo((s._em(s.P[:, i('LeftUpLeg')], t) + s._em(s.P[:, i('RightUpLeg')], t)) / 2)
        def poe(n, R): c = A.M[A.ix[n]][:3, :3] @ np.linalg.inv(A.R0[A.ix[n]][:3, :3]); A.gira(n, R @ np.linalg.inv(c))
        Rb, Rp = g('Hips'), g('Spine1')
        if tronco < 1:                                                          # tira só a inclinação, o giro em volta de si fica
            def reto(R): f = R @ np.array([0, -1., 0]); yaw = math.degrees(math.atan2(f[0], -f[1])); a = Matrix(rot([0, 0, 1], yaw).tolist()).to_quaternion(); return np.array(a.slerp(Matrix(R.tolist()).to_quaternion(), tronco).to_matrix())
            Rb, Rp = reto(Rb), reto(Rp)
        poe('pelvis', Rb); A.anda('pelvis', h - (A.P('thigh_l') + A.P('thigh_r')) / 2); qa, qb = Matrix(Rb.tolist()).to_quaternion(), Matrix(Rp.tolist()).to_quaternion()
        for n, w in (('spine_01', .30), ('spine_02', .66), ('spine_03', 1.0)): poe(n, np.array(qa.slerp(qb, w).to_matrix()))
        Rc = Matrix(g('Head').tolist()).to_quaternion(); Rc = qb.slerp(Rc, cabeca); poe('neck_01', np.array(qb.slerp(Rc, .45).to_matrix())); poe('head', np.array(Rc.to_matrix()))
        if extra: extra(A, t)
        X, Y = A._eixos(); x = min(t * s.fps, len(s.pes['l'][0]) - 1.001); a = int(x); u = x - a
        if pernas:
            for l, N in (('l', 'Left'), ('r', 'Right')):
                pz, R, tr = s.pes[l]; p = pz[a] * (1 - u) + pz[a + 1] * u; r = _orto(R[a] * (1 - u) + R[a + 1] * u); r = G @ r; q, j, e = (s.mundo(s._em(s.P[:, i(N + x_)], t)) for x_ in ('UpLeg', 'Leg', 'Foot')); of = j - (q + e) / 2; ponta, sola = r @ np.array([0, -1., 0]), r @ np.array([0, 0, 1.]); pit = math.degrees(math.asin(np.clip(-ponta[2], -1, 1)))
                p = p.copy(); p[2] = max(p[2], .057 + .098 * math.sin(math.radians(max(0, pit)))); A.perna(l, p, un(of * 6 + Y * .35 + (X if l == 'l' else -X) * .05), ponta, sola)
                if pit > 4 and p[2] < .16: ax = un(np.cross(ponta, sola)); A.gira('ball_' + l, rot(ax, min(48, pit * .85)))      # calcanhar sobe, os dedos ficam no chão
        if bracos:
            for l, N, sx in (('l', 'Left', 1), ('r', 'Right', -1)):
                o, c, m = (G @ s._em(s.P[:, i(N + x_)], t) for x_ in ('Arm', 'ForeArm', 'Hand')); S0 = A.P('upperarm_' + l); peito = A.M[A.ix['spine_03']][:3, :3] @ np.linalg.inv(A.R0[A.ix['spine_03']][:3, :3]) @ rot([0, 0, 1], s.L.giro); ex, ey, ez = peito @ [1., 0, 0], peito @ [0, -1., 0], peito @ [0, 0, 1.]
                mao = S0 + (m - o) * s.kb; cot = S0 + (c - o) * s.kb; ct = A.P('spine_02'); sobe = float((G @ (s._em(s.P[:, i(N + 'Arm')], t) - s._em(s.P[:, i('Neck')], t))) @ ez)
                def livra(p, minimo):                                          # distância mínima do tronco (elipse), com transição suave
                    v = p - ct; vx, vy, vz = float(v @ ex) * sx, float(v @ ey), float(v @ ez)
                    if vz > .30: return p
                    e = math.hypot(vx / minimo, vy / (minimo * .78)); w = suave((.30 - vz) / .08)
                    if e >= 1.25: return p
                    n = un(ex * sx * max(vx, .02) / minimo ** 2 + ey * vy / (minimo * .78) ** 2) if vx > .02 or vy > .02 else ex * sx; return p + n * (1.0 + .25 * suave(e / 1.25) - e if e < 1 else (1.25 - e) * .25) * minimo * w
                mao, cot = livra(mao, .185), livra(cot, .200); of = cot - (S0 + mao) / 2; polo = un(of * 8 + (ex * sx * .30 - ez * .25 - ey * .30) * .5); rm = G @ _orto(s._em(s.R[:, i(N + 'Hand')], t)); dd, pa = rm @ np.array([sx, 0, 0.]), rm @ np.array([0, 0, -1.])
                A.braco(l, mao, polo, dd, pa, pose=(dedos.get(l, 'solta') if isinstance(dedos, dict) and l in dedos else dedos), ombro=max(-4, min(16, (sobe / s.alt_ombro() - 1) * 60)) if s.alt_ombro() else 0)
        return A
    def alt_ombro(s):
        if not hasattr(s, '_ao'): s._ao = 0
        return s._ao
