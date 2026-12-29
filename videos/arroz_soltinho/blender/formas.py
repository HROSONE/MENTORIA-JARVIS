"""Medidas e caminhos que o desenho (Blender) e a física (numba) usam iguais. Só numpy."""
import numpy as np, math
RP, HP, FP = .092, .098, .0075                                                                  # panela: raio de dentro, altura, fundo de dentro
NIVEL = .074                                                                                    # altura do arroz pronto dentro da panela
Z = np.array([0, 0, 1.])
def un(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
def su(L):
    """curva suave por pontos [(t, v)]; v pode ser vetor"""
    T = np.array([p[0] for p in L], float); W = np.array([p[1] for p in L], float); D = np.zeros_like(W); n = len(T)
    for i in range(1, n - 1): a, b = (W[i] - W[i - 1]) / (T[i] - T[i - 1]), (W[i + 1] - W[i]) / (T[i + 1] - T[i]); D[i] = np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
    def f(t):
        if t <= T[0]: return W[0]
        if t >= T[-1]: return W[-1]
        i = int(np.searchsorted(T, t, 'right') - 1); h = T[i + 1] - T[i]; u = (t - T[i]) / h; return (2 * u ** 3 - 3 * u ** 2 + 1) * W[i] + (u ** 3 - 2 * u ** 2 + u) * h * D[i] + (-2 * u ** 3 + 3 * u ** 2) * W[i + 1] + (u ** 3 - u ** 2) * h * D[i + 1]
    return f
def giro(eixo, g):
    a = math.radians(g); x, y, z = un(eixo); c, s = math.cos(a), math.sin(a); C = 1 - c; return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
def base(x, z): z = un(z); x = np.asarray(x, float); x = un(x - z * (x @ z)); return np.stack([x, np.cross(z, x), z], 1)
P_PANELA = [(0, FP - .002), (RP * .90, FP - .002), (RP * .965 + .001, .0095), (RP + .002, .022), (RP + .002, HP)]
P_XIC = [(0, .0030), (.043 * .66, .0032), (.043 * .84 - .001, .0145), (.043 * .97 - .0012, .036), (.043 - .0012, .078)]
P_PRATO = [(0, .0040), (.078, .0040), (.094, .0085), (.128, .0190), (.133, .0195)]             # prato raso fundo largo
P_FUNDO = [(0, .0045), (.050, .0050), (.075, .014), (.092, .033), (.100, .048), (.112, .051)]   # prato fundo / travessa
# ---- garfo: origem na raiz dos dentes; dentes para -x, cabo para +x, z para cima (barriga para baixo)
def garfo_dente(u): return np.array([-.046 * u, 0, -.0070 * math.sin(math.pi * min(1, u * .95)) + .0050 * u * u])
GY = (-.0092, -.0031, .0031, .0092)
def garfo_caps():
    C = []; n = 5
    for y in GY: p = [garfo_dente(i / n) + [0, y * (1 - .06 * i / n), 0] for i in range(n + 1)]; C += [(p[i], p[i + 1], .00125 - .0004 * i / n) for i in range(n)]
    C += [((.001, GY[0], 0), (.001, GY[3], 0), .0016), ((.006, -.0082, .0004), (.006, .0082, .0004), .0018), ((.012, -.0065, .0012), (.012, .0065, .0012), .0018), ((.018, -.004, .0024), (.018, .004, .0024), .0018), ((.018, 0, .0024), (.150, 0, .012), .0026)]; return C
