from base import *
@E.cena('prova', 6)
def prova(cache):
    s = estudio(12, 7); A = homem(); N = 6; s.frame_start, s.frame_end = 0, 5
    def pose(t): pose_pe(A, t); [A.solto(l, abre=10, frente=6, dobra=18, afasta=4) for l in 'lr']
    A.gravar(0, 5, pose, pre=0, segura=0); caras(A, [(0, x_()), (5, x_())]); A.estado(0, .05, .1); A.ligar(); ol = A.P('head'); print('PROVA cabeça', ol, 'olho', A.D['olho'], [tuple(round(x, 3) for x in D.objects[n].matrix_world.translation) for n in ('olhoE_piv', 'olhoD_piv')])
    M = mats(); vao(M); o = V(0, 0, OLHO); luzes(o); C = [(V(-.45, -.9, 0), 45, -.08), (V(.8, -.65, 0), 60, 0), (V(1.0, 0, 0), 60, 0), (V(.6, .85, 0), 60, 0), (V(3.2, -5.4, .3), 30, -.5), (V(2.6, -1.0, .1), 32, 0)]
    for f, (d, l, z) in enumerate(C): A.olhar(f, o + V(0, -3, 0)); E.cam(f, o + d + V(0, 0, z), o + V(0, 0, z * .3 - .03), l, d.length - .08, 5.6)
