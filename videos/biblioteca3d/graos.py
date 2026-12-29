"""FÍSICA DE GRÃOS: arroz, feijão, sal grosso... cada grão é um bastão (3 bolinhas) que cai, bate, rola e se apoia nos outros. Python com numba.
    from graos import Mundo
    m = Mundo(L=.0072, r=.0011); m.poe(posições, direções); m.plano(z=0); m.torno(perfil, esp, pose); m.capsulas(caps, pose); Q = m.roda(quadros)  -> dict(c, u, q)
pose = função do tempo (s) -> (posição (3), matriz 3x3); None = parado. Nascimento: poe(..., nasce=segundos).
Método: dinâmica por posições (PBD) com atrito; muitos passos curtos por quadro."""
import numpy as np, numba as nb, math
I3 = np.eye(3)
@nb.njit(cache=True, fastmath=True)
def _seg(px, pz, A):
    """distância 2D até a linha do perfil e o vetor para fora dela"""
    b = 1e9; nx = 0.; nz = 1.
    for i in range(len(A) - 1):
        ax, az, bx, bz = A[i, 0], A[i, 1], A[i + 1, 0], A[i + 1, 1]; dx, dz = bx - ax, bz - az; l = dx * dx + dz * dz; t = 0. if l < 1e-14 else ((px - ax) * dx + (pz - az) * dz) / l; t = min(1., max(0., t)); ex, ez = px - ax - dx * t, pz - az - dz * t; d = math.sqrt(ex * ex + ez * ez)
        if d < b: b = d; nx, nz = (ex / d, ez / d) if d > 1e-9 else (-dz / math.sqrt(l + 1e-14), dx / math.sqrt(l + 1e-14))
    return b, nx, nz
@nb.njit(cache=True, fastmath=True)
def _passo(P, V, viva, w3, r, L, dt, g, its, mu, mup, planos, TP, Tn, Te, Tpos, Trot, Tpos0, Trot0, Tesc, CA, CB, CR, CA0, CB0, amort, cola, colad, ar):
    """um passo: P (N,3,3) bolinhas"""
    N = P.shape[0]; Q = P.copy(); d = 2 * r
    for i in range(N):
        if not viva[i]: continue
        for k in range(3):
            for a in range(3): V[i, k, a] *= (1 - ar * dt)
            V[i, k, 2] -= g * dt
            for a in range(3): P[i, k, a] += V[i, k, a] * dt
    cel = d * 1.02; lo0 = lo1 = lo2 = 1e9; hi0 = hi1 = hi2 = -1e9
    for i in range(N):
        if viva[i]:
            for k in range(3): lo0 = min(lo0, P[i, k, 0]); lo1 = min(lo1, P[i, k, 1]); lo2 = min(lo2, P[i, k, 2])
    M = 1 << 16
    while M < N * 6: M <<= 1
    cab = np.full(M, -1, np.int32); prox = np.full(N * 3, -1, np.int32); cx = np.zeros((N * 3, 3), np.int32)
    for i in range(N):
        if not viva[i]: continue
        for k in range(3):
            j = i * 3 + k; cx[j, 0] = int((P[i, k, 0] - lo0) / cel); cx[j, 1] = int((P[i, k, 1] - lo1) / cel); cx[j, 2] = int((P[i, k, 2] - lo2) / cel); h = (cx[j, 0] * 73856093 ^ cx[j, 1] * 19349663 ^ cx[j, 2] * 83492791) & (M - 1); prox[j] = cab[h]; cab[h] = j
    for it in range(its):
        for i in range(N):
            if not viva[i]: continue
            for k in range(3):
                j = i * 3 + k
                for ox in range(-1, 2):
                    for oy in range(-1, 2):
                        for oz in range(-1, 2):
                            h = ((cx[j, 0] + ox) * 73856093 ^ (cx[j, 1] + oy) * 19349663 ^ (cx[j, 2] + oz) * 83492791) & (M - 1); m = cab[h]
                            while m >= 0:
                                if m > j:
                                    b = m // 3
                                    if b != i and cx[m, 0] == cx[j, 0] + ox and cx[m, 1] == cx[j, 1] + oy and cx[m, 2] == cx[j, 2] + oz:
                                        c = m - b * 3; e0 = P[i, k, 0] - P[b, c, 0]; e1 = P[i, k, 1] - P[b, c, 1]; e2 = P[i, k, 2] - P[b, c, 2]; s = e0 * e0 + e1 * e1 + e2 * e2
                                        if s < d * d and s > 1e-16:
                                            s = math.sqrt(s); q = .5 * (d - s) / s * .9; wi, wb = w3[i], w3[b]; sw = wi + wb
                                            if sw > 0:
                                                fi, fb = 2 * wi / sw, 2 * wb / sw; P[i, k, 0] += e0 * q * fi; P[i, k, 1] += e1 * q * fi; P[i, k, 2] += e2 * q * fi; P[b, c, 0] -= e0 * q * fb; P[b, c, 1] -= e1 * q * fb; P[b, c, 2] -= e2 * q * fb
                                                t0 = (P[i, k, 0] - Q[i, k, 0]) - (P[b, c, 0] - Q[b, c, 0]); t1 = (P[i, k, 1] - Q[i, k, 1]) - (P[b, c, 1] - Q[b, c, 1]); t2 = (P[i, k, 2] - Q[i, k, 2]) - (P[b, c, 2] - Q[b, c, 2]); n0, n1, n2 = e0 / s, e1 / s, e2 / s; dn = t0 * n0 + t1 * n1 + t2 * n2; t0 -= dn * n0; t1 -= dn * n1; t2 -= dn * n2; tl = math.sqrt(t0 * t0 + t1 * t1 + t2 * t2); pen = (d - s)
                                                if tl > 1e-12: f = min(1., mu * pen / tl) * .5; P[i, k, 0] -= t0 * f * fi; P[i, k, 1] -= t1 * f * fi; P[i, k, 2] -= t2 * f * fi; P[b, c, 0] += t0 * f * fb; P[b, c, 1] += t1 * f * fb; P[b, c, 2] += t2 * f * fb
                                m = prox[m]
        for i in range(N):
            if not viva[i] or w3[i] == 0: continue
            for k in range(3):
                x, y, z = P[i, k, 0], P[i, k, 1], P[i, k, 2]
                for zp in planos:
                    if z < zp + r and z > zp - .02:
                        pen = zp + r - z; z = zp + r; tx, ty = x - Q[i, k, 0], y - Q[i, k, 1]; tl = math.sqrt(tx * tx + ty * ty)
                        if tl > 1e-12: f = min(1., mup * pen / tl); x -= tx * f; y -= ty * f
                for a in range(len(Tn)):
                    R, c0 = Trot[a], Tpos[a]; q0, q1, q2 = x - c0[0], y - c0[1], z - c0[2]; l0 = (R[0, 0] * q0 + R[1, 0] * q1 + R[2, 0] * q2) / Tesc[a, 0]; l1 = (R[0, 1] * q0 + R[1, 1] * q1 + R[2, 1] * q2) / Tesc[a, 1]; l2 = R[0, 2] * q0 + R[1, 2] * q1 + R[2, 2] * q2; rh = math.sqrt(l0 * l0 + l1 * l1); D_, nx, nz = _seg(rh, l2, TP[a, :Tn[a]]); lim = Te[a] / 2 + r
                    if D_ < lim:
                        pen = lim - D_; ux, uy = (l0 / rh, l1 / rh) if rh > 1e-9 else (1., 0.); b0, b1, b2 = l0 * Tesc[a, 0] + ux * nx * pen, l1 * Tesc[a, 1] + uy * nx * pen, l2 + nz * pen
                        n0 = R[0, 0] * b0 + R[0, 1] * b1 + R[0, 2] * b2 + c0[0]; n1 = R[1, 0] * b0 + R[1, 1] * b1 + R[1, 2] * b2 + c0[1]; n2 = R[2, 0] * b0 + R[2, 1] * b1 + R[2, 2] * b2 + c0[2]
                        R0, k0 = Trot0[a], Tpos0[a]; w0 = R0[0, 0] * b0 + R0[0, 1] * b1 + R0[0, 2] * b2 + k0[0]; w1 = R0[1, 0] * b0 + R0[1, 1] * b1 + R0[1, 2] * b2 + k0[1]; w2 = R0[2, 0] * b0 + R0[2, 1] * b1 + R0[2, 2] * b2 + k0[2]
                        t0, t1, t2 = (n0 - Q[i, k, 0]) - (n0 - w0), (n1 - Q[i, k, 1]) - (n1 - w1), (n2 - Q[i, k, 2]) - (n2 - w2); dx, dy, dz = n0 - x, n1 - y, n2 - z; dl = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-12; dx /= dl; dy /= dl; dz /= dl; dn = t0 * dx + t1 * dy + t2 * dz; t0 -= dn * dx; t1 -= dn * dy; t2 -= dn * dz; tl = math.sqrt(t0 * t0 + t1 * t1 + t2 * t2); f = min(1., mup * pen / tl) if tl > 1e-12 else 0.; x, y, z = n0 - t0 * f, n1 - t1 * f, n2 - t2 * f
                for a in range(len(CR)):
                    A, B = CA[a], CB[a]; e0, e1, e2 = B[0] - A[0], B[1] - A[1], B[2] - A[2]; l = e0 * e0 + e1 * e1 + e2 * e2 + 1e-14; t = min(1., max(0., ((x - A[0]) * e0 + (y - A[1]) * e1 + (z - A[2]) * e2) / l)); c0, c1, c2 = A[0] + e0 * t, A[1] + e1 * t, A[2] + e2 * t; q0, q1, q2 = x - c0, y - c1, z - c2; s = math.sqrt(q0 * q0 + q1 * q1 + q2 * q2); lim = CR[a] + r
                    if s < lim and s > 1e-9:
                        pen = lim - s; q0 /= s; q1 /= s; q2 /= s; x += q0 * pen; y += q1 * pen; z += q2 * pen; m0 = c0 - (CA0[a, 0] + (CB0[a, 0] - CA0[a, 0]) * t); m1 = c1 - (CA0[a, 1] + (CB0[a, 1] - CA0[a, 1]) * t); m2 = c2 - (CA0[a, 2] + (CB0[a, 2] - CA0[a, 2]) * t); t0, t1, t2 = x - Q[i, k, 0] - m0, y - Q[i, k, 1] - m1, z - Q[i, k, 2] - m2; dn = t0 * q0 + t1 * q1 + t2 * q2; t0 -= dn * q0; t1 -= dn * q1; t2 -= dn * q2; tl = math.sqrt(t0 * t0 + t1 * t1 + t2 * t2)
                        if tl > 1e-12: f = min(1., mup * pen / tl); x -= t0 * f; y -= t1 * f; z -= t2 * f
                P[i, k, 0], P[i, k, 1], P[i, k, 2] = x, y, z
        for i in range(N):                                                                     # volta a ser bastão reto
            if not viva[i] or w3[i] == 0: continue
            c0 = (P[i, 0, 0] + P[i, 1, 0] + P[i, 2, 0]) / 3; c1 = (P[i, 0, 1] + P[i, 1, 1] + P[i, 2, 1]) / 3; c2 = (P[i, 0, 2] + P[i, 1, 2] + P[i, 2, 2]) / 3; u0, u1, u2 = P[i, 2, 0] - P[i, 0, 0], P[i, 2, 1] - P[i, 0, 1], P[i, 2, 2] - P[i, 0, 2]; l = math.sqrt(u0 * u0 + u1 * u1 + u2 * u2) + 1e-12; h = L[i] / l
            P[i, 0, 0], P[i, 0, 1], P[i, 0, 2] = c0 - u0 * h, c1 - u1 * h, c2 - u2 * h; P[i, 1, 0], P[i, 1, 1], P[i, 1, 2] = c0, c1, c2; P[i, 2, 0], P[i, 2, 1], P[i, 2, 2] = c0 + u0 * h, c1 + u1 * h, c2 + u2 * h
    vm = .9 * d / dt
    for i in range(N):
        if not viva[i]: continue
        s = 0.
        for k in range(3):
            for a in range(3): v = (P[i, k, a] - Q[i, k, a]) / dt * amort; V[i, k, a] = max(-vm * 6, min(vm * 6, v)); s += V[i, k, a] ** 2
        if s < 3 * (.0035 ** 2):                                                               # quase parado: fica parado (sem tremer)
            for k in range(3):
                for a in range(3): P[i, k, a] = Q[i, k, a] + (P[i, k, a] - Q[i, k, a]) * .2; V[i, k, a] *= .2
class Mundo:
    def __init__(s, comp=.0072, r=.0011, var=.12, semente=1, g=9.81, atrito=.55, atrito_p=.45, passos=10, its=4, amort=.997, ar=.25):
        s.comp, s.r, s.var, s.rng, s.g, s.mu, s.mup, s.passos, s.its, s.amort, s.ar = comp, r, var, np.random.default_rng(semente), g, atrito, atrito_p, passos, its, amort, ar; s.B = []; s.planos = []; s.T = []; s.C = []
    def poe(s, c, u=None, nasce=0., v=(0, 0, 0), preso=False):
        c = np.atleast_2d(np.asarray(c, float)); n = len(c)
        if u is None: u = s.rng.normal(size=(n, 3)); u[:, 2] *= .35
        u = np.asarray(u, float); u = u / np.linalg.norm(u, axis=1, keepdims=True); L = (s.comp / 2 - s.r) * s.rng.normal(1, s.var, n).clip(.72, 1.22); s.B.append((c, u, L, np.broadcast_to(np.asarray(nasce, float), n).copy(), np.broadcast_to(np.asarray(v, float), (n, 3)).copy(), np.full(n, 0. if preso else 1.))); return s
    def plano(s, z=0.): s.planos.append(z); return s
    def torno(s, perfil, esp=.004, pose=None, esc=(1, 1)):
        """casca de revolução: perfil [(raio, z)] pelo MEIO da parede, espessura esp; pose(t) -> (pos, matriz)"""
        s.T.append((np.asarray(perfil, float), esp, pose, esc)); return s
    def capsulas(s, caps, pose=None): s.C.append((np.array([c[0] for c in caps], float), np.array([c[1] for c in caps], float), np.array([c[2] for c in caps], float), pose)); return s
    def roda(s, quadros, fps=24, antes=0., diz=False):
        c, u, L, na, v0, w = (np.concatenate(x) for x in zip(*s.B)); N = len(c); P = c[:, None] + u[:, None] * (np.array([-1, 0, 1.])[None, :, None] * L[:, None, None]); V = np.repeat(v0[:, None], 3, 1); dt = 1 / fps / s.passos; nT = len(s.T); mp = max([len(t[0]) for t in s.T] + [2]); TP = np.zeros((nT, mp, 2)); Tn = np.array([len(t[0]) for t in s.T], np.int64); Te = np.array([t[1] for t in s.T], float); Tesc = np.array([t[3] for t in s.T], float).reshape(nT, 2)
        for a, t in enumerate(s.T): TP[a, :len(t[0])] = t[0]
        ps = lambda f, t: (np.zeros(3), I3) if f is None else tuple(np.asarray(x, float) for x in f(t))
        def cT(t): R = [ps(x[2], t) for x in s.T]; return (np.array([r_[0] for r_ in R]).reshape(nT, 3), np.array([r_[1] for r_ in R]).reshape(nT, 3, 3))
        def cC(t):
            A, B, R = [np.zeros((0, 3))], [np.zeros((0, 3))], [np.zeros(0)]
            for a, b, r_, f in s.C: p, M = ps(f, t); A.append(a @ M.T + p); B.append(b @ M.T + p); R.append(r_)
            return np.concatenate(A), np.concatenate(B), np.concatenate(R)
        t = -antes; p0, R0 = cT(t); A0, B0, _ = cC(t); S = []; nq = int(round(antes * fps)); viva = na <= t + 1e-9 if antes == 0 else na <= 0
        for f in range(-nq, quadros):
            if f >= 0: S.append(np.where(viva[:, None, None], P, np.array([0, 0, -9.]))[:, [0, 2]].copy())
            if f == quadros - 1: break
            for k in range(s.passos):
                t = (f + (k + 1) / s.passos) / fps; viva = na <= max(t, 0 if nq else t); p1, R1 = cT(t); A1, B1, r1 = cC(t); _passo(P, V, viva, w, s.r, L, dt, s.g, s.its, s.mu, s.mup, np.array(s.planos, float), TP, Tn, Te, p1, R1, p0, R0, Tesc, A1, B1, r1, A0, B0, s.amort, 0., 0., s.ar); p0, R0, A0, B0 = p1, R1, A1, B1
            if diz and f % 24 == 0: print('quadro', f, 'vivos', int(viva.sum()), 'vel', round(float(np.abs(V[viva]).max()) if viva.any() else 0, 3), flush=True)
        S = np.array(S); a, b = S[:, :, 0], S[:, :, 1]; U = b - a; U /= np.linalg.norm(U, axis=2, keepdims=True) + 1e-12; return dict(c=((a + b) / 2).astype(np.float32), u=U.astype(np.float32), L=(L + s.r).astype(np.float32), nasce=na.astype(np.float32))
def quat(U, semente=0):
    """direções (F, N, 3) -> matrizes (F, N, 3, 3) com o eixo x no grão, sem girar à toa entre quadros"""
    F, N = U.shape[:2]; g = np.random.default_rng(semente); x = U[0]; y = g.normal(size=(N, 3)); y -= x * (x * y).sum(1, keepdims=True); y /= np.linalg.norm(y, axis=1, keepdims=True); M = np.zeros((F, N, 3, 3), np.float32)
    for f in range(F):
        x = U[f]; y = y - x * (x * y).sum(1, keepdims=True); n = np.linalg.norm(y, axis=1, keepdims=True); y = np.where(n > 1e-4, y / (n + 1e-12), np.roll(x, 1, 1)); M[f] = np.stack([x, y, np.cross(x, y)], 2)
    return M
