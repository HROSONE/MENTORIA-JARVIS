"""Forma do protótipo HRYZ (só numpy): usada pelo Blender (malha) e pela pintura (textura).
s = metros a partir do bico (0..L), x = lateral (-1..1), z = altura.
Medidas gerais do regulamento LMDh/LMH: até 5,10 m de comprimento, 2,00 m de largura e 3,15 m de entre-eixos."""
import numpy as np
L, LARG, EE = 5.0, 2.0, 3.15
S_DIANT = 1.02; S_TRAS = S_DIANT + EE
R_RODA, X_RODA_D, X_RODA_T = 0.355, 0.82, 0.80

def _i(s, pts): p = np.array(pts, float); return np.interp(s, p[:, 0], p[:, 1])
def _suave(s, pts, n=9, dx=0.05):
    s = np.asarray(s, float); return np.mean([_i(s + k * dx, pts) for k in np.linspace(-1.6, 1.6, n)], axis=0)
def smax(a, b, k): h = np.clip(0.5 + 0.5 * (a - b) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)

def meia_largura(s):   # planta: bico mais fino, cintura nas portas, traseira cheia
    return _suave(s, [(0, .90), (.25, .955), (.7, .995), (1.5, .985), (2.0, .93), (2.7, .915), (3.4, .97), (4.0, 1.0), (4.8, .985), (5.0, .965)])
def recuo_bico(x): return 0.20 * np.abs(x) ** 2.4          # bico arredondado visto de cima

def cabine(s, x):
    topo = _suave(s, [(0, .1), (1.25, .30), (1.45, .55), (1.95, .90), (2.25, 1.045), (2.65, 1.06), (3.1, .99), (3.8, .82), (4.5, .64), (5, .52)])
    larg = _suave(s, [(1.2, .50), (1.7, .56), (2.3, .55), (2.9, .47), (3.6, .30), (4.4, .17), (5, .12)])
    q = np.clip(np.abs(x) / larg, 0, 1.6)
    return topo * np.clip(1 - np.clip(q, 0, 1) ** 3.2 * 0.62, 0, 1) - np.clip(q - 1, 0, 1) * 1.6
def paralama(s, x, xc, larg, pts):
    topo = _suave(s, pts); q = np.abs(np.abs(x) - xc) / larg
    return topo - 0.26 * q ** 3.4
def altura(s, x):
    s = np.asarray(s, float); x = np.asarray(x, float)
    base = _suave(s, [(0, .235), (.35, .30), (1.0, .43), (1.6, .52), (2.0, .50), (3.2, .53), (4.2, .58), (4.8, .56), (5, .52)])
    canal = 0.10 * np.exp(-((np.abs(x) - .47) / .12) ** 2) * np.exp(-((s - 1.1) / .62) ** 2)      # canal de ar entre o bico e o para-lama
    h = base - canal
    pod = _suave(s, [(1.75, .1), (1.95, .50), (2.3, .585), (3.2, .60), (3.7, .56), (4.2, .2)]) - 0.22 * np.clip((np.abs(x) - .72) / .3, 0, 2) ** 3
    h = smax(h, pod, .06)
    h = smax(h, paralama(s, x, .80, .25, [(0, .27), (.25, .40), (.62, .70), (.98, .835), (1.25, .82), (1.6, .68), (2.0, .44), (2.4, .1)]), .055)
    h = smax(h, paralama(s, x, .79, .27, [(2.9, .1), (3.2, .50), (3.65, .75), (4.05, .855), (4.4, .85), (4.8, .75), (5, .69)]), .055)
    return smax(h, cabine(s, x), .05)
def eh_cabine(s, x): return cabine(s, x) > altura(s, x) - .055

def vidro(s, x, z, lado):
    """para-brisa e janelas: máscara 0/1 por posição (a mesma para o topo e para o lado, então as bordas casam)"""
    c = np.abs(x) < 0.62
    para = (s > 1.52 + .10 * (x / .5) ** 2) & (s < 2.20 + .02 * (x / .5) ** 2) & c
    jan = (s > 2.0) & (s < 2.86 - (z - .66) * .5) & (z > .665 + (s - 2.0) * .045) & (z < .955 - np.clip(s - 2.45, 0, 1) * .16)
    m = (para & eh_cabine(s, x) & (z > .575)) | (jan & eh_cabine(s, x) & (np.abs(x) > .33))
    colA = np.abs(s - (2.02 + (0.95 - z) * -.55)) < .035                                      # coluna entre o para-brisa e a janela
    return m & ~(colA & (np.abs(x) > .36))
