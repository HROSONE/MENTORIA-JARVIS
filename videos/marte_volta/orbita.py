"""TRAJETÓRIA VERDADEIRA Terra → Marte: posições dos planetas pelos elementos orbitais do JPL (tabela aproximada, 1800-2050) e o arco da nave pelo problema de Lambert.
Varre as datas (ida de até 9 meses, como no roteiro) e escolhe a viagem que gasta menos impulso. Uso: python3 orbita.py → dados/orbita.json (posições em UA, eclíptica)."""
import json, os
from datetime import date, timedelta
import numpy as np
MU = 0.01720209895 ** 2   # UA³/dia²
EL = {'terra': ([1.00000261, .01671123, -.00001531, 100.46457166, 102.93768193, 0.], [.00000562, -.00004392, -.01294668, 35999.37244981, .32327364, 0.]),
      'marte': ([1.52371034, .09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891], [.00001847, .00007882, -.00813131, 19140.30268499, .44441088, -.29257343])}
jd = lambda d: d.toordinal() + 1721424.5
def pos(n, J):
    T = (J - 2451545.) / 36525; a, e, I, L, w, O = (np.array(EL[n][0]) + np.array(EL[n][1]) * T); I, L, w, O = np.radians([I, L, w, O]); M = (L - w + np.pi) % (2 * np.pi) - np.pi; E = M + e * np.sin(M)
    for _ in range(12): E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    x, y = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E); o = w - O; co, so, cO, sO, ci, si = np.cos(o), np.sin(o), np.cos(O), np.sin(O), np.cos(I), np.sin(I)
    return np.array([(co * cO - so * sO * ci) * x + (-so * cO - co * sO * ci) * y, (co * sO + so * cO * ci) * x + (-so * sO + co * cO * ci) * y, so * si * x + co * si * y])
vel = lambda n, J: (pos(n, J + .05) - pos(n, J - .05)) / .1
def st(z):
    if z > 1e-6: s = np.sqrt(z); return (1 - np.cos(s)) / z, (s - np.sin(s)) / s ** 3
    if z < -1e-6: s = np.sqrt(-z); return (np.cosh(s) - 1) / -z, (np.sinh(s) - s) / s ** 3
    return .5, 1 / 6
def lambert(r1, r2, dt):
    a, b = np.linalg.norm(r1), np.linalg.norm(r2); an = np.arccos(np.clip(r1 @ r2 / a / b, -1, 1)); an = 2 * np.pi - an if np.cross(r1, r2)[2] < 0 else an; A = np.sin(an) * np.sqrt(a * b / (1 - np.cos(an))); lo, hi = -30., 4 * np.pi ** 2 - .01
    for _ in range(70):
        z = (lo + hi) / 2; C, S = st(z); y = a + b + A * (z * S - 1) / np.sqrt(C)
        if y < 0: lo = z; continue
        t = ((y / C) ** 1.5 * S + A * np.sqrt(y)) / np.sqrt(MU); lo, hi = (z, hi) if t < dt else (lo, z)
    f, g, gd = 1 - y / a, A * np.sqrt(y / MU), 1 - y / b; return (r2 - f * r1) / g, (gd * r2 - r1) / g
def voa(r, v, dias):   # integra a queda em volta do Sol (RK4)
    P = [r.copy()]; ac = lambda q: -MU * q / np.linalg.norm(q) ** 3; h = .25
    for _ in range(dias):
        for _ in range(4):
            k1, l1 = v, ac(r); k2, l2 = v + h / 2 * l1, ac(r + h / 2 * k1); k3, l3 = v + h / 2 * l2, ac(r + h / 2 * k2); k4, l4 = v + h * l3, ac(r + h * k3); r = r + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4); v = v + h / 6 * (l1 + 2 * l2 + 2 * l3 + l4)
        P.append(r.copy())
    return np.array(P)
if __name__ == '__main__':
    KM = 149597870.7 / 86400; best = (1e9,); d0 = date(2026, 10, 1)
    for i in range(0, 110, 3):
        for T in range(170, 271, 4):
            J = jd(d0 + timedelta(i)); r1, r2 = pos('terra', J), pos('marte', J + T); v1, v2 = lambert(r1, r2, T); c = np.linalg.norm(v1 - vel('terra', J)) + np.linalg.norm(v2 - vel('marte', J + T))
            if c < best[0]: best = (c, i, T)
    c, i, T = best; s = d0 + timedelta(i); J = jd(s); r1, r2 = pos('terra', J), pos('marte', J + T); v1, v2 = lambert(r1, r2, T); N = voa(r1, v1, T)
    ang = lambda p: np.degrees(np.arctan2(p[1], p[0])); print('saída', s, 'chegada', s + timedelta(T), 'dias', T, 'impulso km/s %.2f' % (c * KM), 'erro na chegada (UA) %.2e' % np.linalg.norm(N[-1] - r2)); print('Marte na frente na saída: %.0f graus' % ((ang(pos('marte', J)) - ang(r1)) % 360), '| caminho %.0f milhões de km' % (np.linalg.norm(np.diff(N, axis=0), axis=1).sum() * 149.5979), '| distância Terra-Marte na saída %.0f e na chegada %.0f milhões de km' % (np.linalg.norm(r1 - pos('marte', J)) * 149.5979, np.linalg.norm(pos('terra', J + T) - r2) * 149.5979))
    R = lambda P: [[round(float(x), 5) for x in p] for p in P]; aqui = os.path.dirname(os.path.abspath(__file__))
    json.dump({'saida': str(s), 'chegada': str(s + timedelta(T)), 'dias': T, 'nave': R(N), 'terra': R([pos('terra', J + k) for k in range(T + 1)]), 'marte': R([pos('marte', J + k) for k in range(T + 1)]), 'orbitaTerra': R([pos('terra', J + k * 365.256 / 240) for k in range(240)]), 'orbitaMarte': R([pos('marte', J + k * 686.98 / 300) for k in range(300)])}, open(aqui + '/dados/orbita.json', 'w'), separators=(',', ':'))
