"""s1 (gancho) e s8 (caminho do raio): o raio X"""
from base import *
def gap(A=None, noite=0, forca=1.0, luz_f=1.0, frente=(.5, -1), fora=2, lados=(-1, 1)):
    s = estudio(14, 7, noite=noite, forca=forca); M = mats(); vao(M, fora=fora, lados=lados); luzes(V(0, -.02, OLHO), luz_f, frente); letreiro((-6.94, -1.2, 3.75), 90, 3.0); return s, M
def em_pe(A, N, cab=lambda t: (0, 0, 0), frente=2, vivo=.6, br=None, pre=0):
    def pose(t): pose_pe(A, t, frente=frente, cabeca=cab(t), vivo=vivo); [A.solto(l, abre=11, frente=5, dobra=18, afasta=4) for l in 'lr'] if br is None else br(t)
    A.gravar(0, N - 1, pose, pre=0, segura=0)
CAM1 = (62, .60, .02)                                                      # ângulo, distância e altura em que o vídeo começa (e termina)
def cam_s1(N): camera(N, lambda u: orb((0, -.012, OLHO - .02), lerp(CAM1[0], 100, u * .35 + .65 * sm(u)), lerp(CAM1[1], .70, sm(u)), CAM1[2]), lambda u: V(0, -.012, OLHO - .045), 50, foco=lambda u: lerp(CAM1[1], .70, sm(u)) - .05, ab=9, inclina=lambda u: lerp(0, -4, sm(u)))
N1 = n_('s1')
@E.cena('s1', N1)
def s1(cache):
    s, M = gap(); A = homem(); em_pe(A, N1, vivo=0); caras(A, [(0, x_()), (N1 - 26, x_()), (N1 - 22, x_(abre=.5, sobe=.3)), (N1 - 16, x_(fecha=1)), (N1 - 11, x_(sobe=.4, abre=.3)), (N1 - 1, x_(sobe=.5, dentro=.3))]); A.estado(0, 0, .1); [A.olhar(f, V(.0, -3, OLHO)) for f in (0, N1 - 1)]; A.ligar(); cam_s1(N1); feixes_fora(M, N1)
def feixes_fora(M, N, some=None):
    a, b = NUCA - RUMO * 3.0, NARIZ + RUMO * 3.0; f = [feixe('fx_a', a, NUCA + RUMO * .10), feixe('fx_b', NARIZ, b)]; k = some or N - 24; [K.some(o, [(0, 1), (k, 0)]) for o in f]
    for n, p in (('gl_a', NUCA + V(.05, .10, 0)), ('gl_b', NARIZ + V(.05, -.10, 0))): L = K.luz(n, 'ponto', p, 1.6, (1, .62, .28), raio=.02); K.energia(L, [(0, 1.6), (k - 1, 1.6), (k, 0)])
@E.cena('s1x', N1)
def s1x(cache):
    s, M = gap(); A = homem(); em_pe(A, N1, vivo=0); A.estado(0, 0, .1); bpy.context.scene.frame_set(0); raiox(A); cam_s1(N1); feixe('raio_t', NUCA - RUMO * 3, NARIZ + RUMO * 3, .0036); L = K.luz('lz', 'ponto', NUCA.lerp(NARIZ, .45) + V(.05, 0, .01), .9, (1, .55, .25), raio=.01); L = K.luz('lz2', 'ponto', NARIZ + V(.03, -.05, 0), 1.6, (1, .62, .28), raio=.01); L = K.luz('lz3', 'ponto', NUCA + V(.03, .06, 0), 1.6, (1, .62, .28), raio=.01)
N8 = n_('s8')
@E.cena('s8', N8)
def s8(cache):
    s, M = gap(); A = homem(); em_pe(A, N8, vivo=0); A.estado(0, 0, .1); bpy.context.scene.frame_set(0); raiox(A); nu, ce, na = pal('s8', 'nuca'), pal('s8', 'cérebro'), pal('s8', 'nariz'); C = NUCA.lerp(NARIZ, .5)
    a = NUCA - RUMO * .9; d = (NARIZ - a).length; dn = (NUCA - a).length; o = feixe('raio_t', a, a + RUMO, .0036); ponta = q.torno('luz_ponta_o', [(0, -.012), (.0045, -.007), (.0062, 0), (.0045, .007), (0, .012)], K.tela('luz_ponta', None, 90, (255, 226, 170)), 24); lz = K.luz('lz', 'ponto', a, 1.5, (1, .56, .24), raio=.01)
    pos = lambda f: atuar.curva([(0, .10), (nu - 3, dn - .012), (nu + 7, dn + .004), (ce + 6, dn + (d - dn) * .62), (na - 1, d - .012), (na + 7, d + .02), (N8 - 1, d + .42)], f) if False else float(np.interp(f, [0, nu - 3, nu + 7, ce + 8, na, na + 6, N8 - 1], [.10, dn - .010, dn + .006, dn + (d - dn) * .66, d - .010, d + .06, d + .75]))
    for f in range(N8): L = pos(f); o.scale = (1, 1, L); o.keyframe_insert('scale', frame=f); p = a + RUMO * L; ponta.location = p; ponta.rotation_mode = 'QUATERNION'; ponta.rotation_quaternion = rumo_q(RUMO); ponta.keyframe_insert('location', frame=f); ponta.keyframe_insert('rotation_quaternion', frame=f); lz.location = p + V(.035, 0, .012); lz.keyframe_insert('location', frame=f)
    ang = lambda u: float(np.interp(u, *ANG)); un = nu / N8; uc = (ce + 6) / N8; ue = na / N8; T_ = np.linspace(0, 1, 200); cru = lambda x, y: np.convolve(np.pad(np.interp(T_, x, y), 24, 'edge'), np.hanning(49) / np.hanning(49).sum(), 'valid')[:200]
    ANG = (T_, cru([0, un, uc, ue, 1], [158, 142, 88, 46, 24])); DIS = (T_, cru([0, un, uc, ue, 1], [.80, .42, .40, .44, .66])); AY = (T_, cru([0, un, uc, ue, 1], [.05, .075, -.005, -.075, -.075])); RO = (T_, cru([0, un, uc, ue, 1], [10, 4, -2, -5, 3]))
    g = lambda c, u: float(np.interp(u, *c)); camera(N8, lambda u: orb((0, g(AY, u), OLHO), g(ANG, u), g(DIS, u), .045), lambda u: V(.01, g(AY, u), OLHO - .012 - .02 * u), 50, foco=lambda u: g(DIS, u) - .03, ab=11, inclina=lambda u: g(RO, u))
