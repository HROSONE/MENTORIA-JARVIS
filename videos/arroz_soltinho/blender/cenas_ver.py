"""só para conferir cenário e luz"""
from coisas import *
import sys; sys.path.append(q.BIB + '/raio')
from fumaca import fumaca
def vapor(N, c, k=.16, sig=2.2, **o): return fumaca(N, lambda f: c, (0, 0), k=k, dura=o.pop('dura', 40), vento=(.0006, -.0003), sig=sig, albedo=(.97, .97, .98), sub=o.pop('sub', 1.6), bufa=.25, **o)
VIS = [((-1.05, -1.90, 1.34), (.28, 1.0, 1.08), 30, (.1, 1.5, 1.0), 4), ((-.42, .62, 1.24), (.30, 1.62, 1.08), 40, (.1, 1.46, 1.0), 2.8), ((1.45, .95, 1.42), (-1.2, -1.1, .95), 26, (-.2, -.1, .95), 3.5), ((-.58, -.95, 1.10), (.16, .25, .97), 48, (-.02, -.12, .96), 2.8), ((1.16, -.2, 1.42), (1.93, 1.2, 1.50), 46, (1.95, 1.13, 1.47), 4), ((.45, .10, 1.25), (-1.75, -1.62, .92), 34, (-1.5, -1.5, .8), 4)]
@E.cena('ver', 60)
def ver(cache):
    c = cozinha(60); x, y = BOCAS[0]; panela('panela', (x, y, ZG)); T = tampa('tampa', (x, y, ZG + HP)); T.location += V(.016, .012, .006); T.rotation_euler = (rad(-5), rad(6), 0); chaleira('chaleira', (*BOCAS[3], ZG), 205); vapor(60, (x - .07, y - .03, ZG + HP + .01), k=.075, sig=.55)
    z = BA + .0005; pacote((-.36, .02, z), 8); xicara('xicara', (-.02, -.14, z), -35); oleo((.24, .08, z), -60); saleiro((.34, -.12, z), -80)
    for i, (p, a, l, fo, ab) in enumerate(VIS): [E.cam(f, V(*p) + V(.0, 0, 0), V(*a), l, (V(*fo) - V(*p)).length, ab) for f in (i * 10, i * 10 + 9)]
    E.corta(*[i * 10 for i in range(1, len(VIS))])
