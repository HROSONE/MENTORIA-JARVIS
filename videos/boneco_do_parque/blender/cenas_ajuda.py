from base import *
def cortina(nome, x, y, w, h, m, z0=.02, dobras=9, giro=0):
    n, k = dobras * 10, 12; VV = [((i / (n - 1) - .5) * w, .055 * math.sin(i / (n - 1) * dobras * 2 * math.pi) * (.6 + .4 * j / (k - 1)) + .012 * math.sin(i * .9 + j), z0 + h * (1 - j / (k - 1))) for j in range(k) for i in range(n)]; o = malha_(nome, VV, grade_f(n, k, False), m); o.location = (x, y, 0); o.rotation_euler = (0, 0, math.radians(giro)); return o
