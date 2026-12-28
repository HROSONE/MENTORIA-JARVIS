from base import *
@E.cena('prova', 4)
def prova(cache):
    s = estudio(14, 7); luzes(V(0, 0, 1.3), 1.0, (.4, -1)); A = moca(); A.gravar(0, 3, lambda t: pose_pe(A, t, vivo=.3) or [A.solto(l, abre=16, frente=6, dobra=20, afasta=5) for l in 'lr'], pre=0, segura=0); A.estado(0, 0, .1); A.olhar(0, V(0, -3, 1.5)); A.ligar()
    for f, (p, a, l) in enumerate((((.5, -2.6, 1.2), (0, 0, .84), 40), ((.25, -.85, 1.55), (0, -.03, 1.49), 50), ((-1.6, 1.9, 1.3), (0, 0, 1.0), 45), ((.55, -.45, 1.52), (0, -.03, 1.49), 50))): E.cam(f, V(*p), V(*a), l, (V(*a) - V(*p)).length - .05, 9)
@E.cena('provag', 3)
def provag(cache):
    s = estudio(14, 7); luzes(V(0, 0, 1.3), 1.0, (.4, -1)); A = moca(tex='gelo', neve=True); A.gravar(0, 2, lambda t: pose_pe(A, 0, vivo=0) or [A.solto(l, abre=16, frente=6, dobra=20, afasta=5) for l in 'lr'], pre=0, segura=0); A.estado(0, 0, 0); A.olhar(0, V(0, -3, 1.5)); A.ligar(); bpy.context.scene.frame_set(0); geada(A); fios_gelo(A)
    for f, (p, a, l) in enumerate((((.5, -2.6, 1.2), (0, 0, .84), 40), ((.22, -.62, 1.55), (0, -.03, 1.505), 50), ((.12, -.36, 1.56), (.01, -.05, 1.52), 55))): E.cam(f, V(*p), V(*a), l, (V(*a) - V(*p)).length - .05, 9)
