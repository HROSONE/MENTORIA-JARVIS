"""provas dos atores"""
from base import *
@E.cena('pm', 60)
def pm(cache):
    s = estudio(14, 7); parede_casco(y=.9, x=.1); luzes(V(0, 0, 1.6), 1.0, (.5, -1)); A = pessoa('mergulhador', roupa='mergulho')
    def pose(t): pose_pe(A, t, frente=3, cabeca=(0, 6, 0)); A.solto('r', abre=16, frente=10, dobra=20, afasta=8); A.braco('l', V(.30, -.42, 1.28), un(np.array([.8, .2, -.7])), un(np.array([-.2, -.9, .3])), un(np.array([-.2, .2, -.9])), pose='solta')
    A.gravar(0, 59, pose, pre=0, segura=0); caras(A, [(0, x_())]); A.estado(0, 0, 0); A.olhar(0, V(.3, -3, 1.7)); A.ligar(); umbilical(A, lambda f: V(-.9, 1.2, 3.4)); on, ra = sopro(lambda f: V(.12, -.16, 1.70)); bolhas('bol', 40, on, ra)
    for f in range(60): c, a, l = ((V(.75, -1.5, 1.72), V(0, -.05, 1.62), 50), (V(-1.5, -2.6, 1.3), V(0, .05, 1.05), 38), (V(-1.0, .75, 1.7), V(0, .05, 1.5), 32), (V(.10, -.80, 1.80), V(0, -.1, 1.78), 50))[min(3, f // 15)]; E.cam(f, c, a, l, (a - c).length, 9)
@E.cena('ph', 60)
def ph(cache):
    s = estudio(14, 7); luzes(V(0, 0, 1.6), 1.0, (.5, -1)); A = pessoa('harrison', roupa='cueca')
    def pose(t): pose_pe(A, t, frente=1, cabeca=(0, 4, 0)); [A.solto(l, abre=14, frente=6, dobra=18, afasta=6) for l in 'lr']
    A.gravar(0, 59, pose, pre=0, segura=0); caras(A, [(0, x_(sobe=.2, mouth_corner_puller=.35))]); A.estado(0, 0, 0); A.olhar(0, V(.3, -3, 1.7)); A.ligar()
    for f in range(60): c, a, l = ((V(.35, -.95, 1.74), V(0, -.05, 1.72), 50), (V(-1.2, -2.9, 1.3), V(0, .0, .98), 38), (V(1.3, 1.2, 1.7), V(0, .0, 1.5), 45), (V(.0, -1.5, 1.2), V(0, 0, 1.05), 50))[min(3, f // 15)]; E.cam(f, c, a, l, (a - c).length, 9)

@E.cena('pa', 60)
def pa(cache):
    """o aperto parado, visto de quatro lados"""
    import cenas_a as c; s, M, H = c.dupla(); luzes(V(-.1, -.1, 1.55), .9, (-.9, .35)); PM, PH, e = c.aperto(M, H, c.C_)
    H.gravar(0, 59, lambda t: c.mao_h(H, c.C_ + [-e['g'], e['av'], e['z']], 0, (0, -1, -e['inc']), (1, 0, e['rol']), PH), pre=0, segura=0); M.gravar(0, 59, lambda t: (c.corpo_m(M, 0), c.mao_m(M, c.C_ + [e['g'], -e['av'], e['z']], (0, 1, -e['inc']), (-1, 0, e['rol']), PM)), pre=0, segura=0); so_malha(H, 'har', 'harrison_frio'); M.estado(0, 0, 0); M.olhar(0, V(0, .4, 1.36)); M.ligar(); a = V(0, .28, 1.32)
    for f in range(60): p = (a + V(-.42, 0, .12), a + V(.42, -.02, .10), a + V(-.10, -.05, .45), a + V(-.12, .02, -.42))[min(3, f // 15)]; E.cam(f, p, a, 55, (p - a).length, 11)

@E.cena('pc', 40)
def pc(cache):
    """cueca de perto"""
    s = estudio(14, 7); luzes(V(0, 0, 1.0), 1.0, (.3, -1)); A = pessoa('harrison', roupa='cueca')
    def pose(t): pose_pe(A, t, frente=2, cabeca=(0, 4, 0)); [A.solto(l, abre=20, frente=6, dobra=26, afasta=12) for l in 'lr']
    A.gravar(0, 39, pose, pre=0, segura=0); caras(A, [(0, x_())]); A.estado(0, 0, 0); A.olhar(0, V(.3, -3, 1.7)); A.ligar()
    for f in range(40): c = (V(.2, -.7, .85), V(0, -.6, .55), V(-.5, .6, .95), V(.1, -.8, 1.15))[f // 10]; E.cam(f, c, V(0, 0, .93), 40, .7, 14)
