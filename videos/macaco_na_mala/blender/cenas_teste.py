"""Cenas de conferência (não entram no vídeo)"""
from base import *
@E.cena('tmac', 60)
def tmac(cache):
    """macaco de perto em quatro poses"""
    s = K.novo(.1, ceu='kloofendal_48d_partly_cloudy_puresky', forca=1.5, sol=5, sol_dir=(-.5, .6, -.6)); s['expo'] = .1; q.caixa('chao', (0, 0, -.05), (20, 20, .1), K.tx('dry_ground_rocks', 2.6, 'terra_m', .92, cor=(205, 160, 120)), bisel=0); m = Macaco()
    def pose(t, f):
        k = f // 15
        if k == 0: m.poe(m.amostra('SITTING_IDLE', .5)); m.olha((.4, -2, .5)); m.rosto(arregala=1)
        if k == 1: m.poe(m.amostra('SITTING_IDLE', .5)); m.olha((0, -2, .5)); m.rosto(boca=.8, sorri=1); m.mao('R', m.P('Chest') + N3(-.10, -.20, .05), (-1, 0, -.6), (.1, -.2, 1), (1, -.2, 0), 1)
        if k == 2: m.poe(m.amostra('RUN_FORWARD', .2), giro=60)
        if k == 3: m.poe(m.amostra('JUMP_FORWARD', .6), giro=60, incl=30, pos=(0, 0, .3))
    m.anima(60, pose); b = banana_aberta(.8); b.location = (.45, -.1, .2); b2 = banana(); b2.location = (.6, -.1, .2); cascas(3, (-.7, -.4, -.4, .1)); cacho(.5, (-.75, .4, .25))
    cam_(60, lambda f: V(.0, -1.9, .55), lambda f: V(0, 0, .28), 45, ab=8)
@E.cena('tcar', 60)
def tcar(cache):
    """perua aberta e fechada, sítio"""
    s = sitio(); c = carro(0); K.luz('l_mala', 'area', (0, 1.7, 1.28), 5, (1, .97, .92), (0, 1.75, .6), .5, reflete=False); [K.anima(c['mala'], f, None, (0 if f < 30 else 74, 0, 0)) for f in range(60)]; cacho(.62, (.1, 1.9, .95), (80, 0, 20)); E.corta(15, 30, 45) if 0 else 0
    P = [(V(3.2, 5.2, 1.5), V(0, .6, .7), 32), (V(-3.4, -5.6, 1.3), V(0, 0, .7), 32), (V(-.6, 4.7, 1.5), V(0, 1.5, .8), 28), (V(.25, 1.32, 1.02), V(-.05, 3, .85), 18)]; cam_(60, lambda f: P[f // 15][0], lambda f: P[f // 15][1], lambda f: P[f // 15][2], ab=8)
@E.cena('tgen', 60)
def tgen(cache):
    """homem e turista"""
    s = sitio(perto=False); H = homem_((-.45, 0, 0), 10); T = turista_((.5, .1, 0), -15); [A.gravar(0, 59, lambda t, A=A: (pose_pe(A, t, pos=A.pos0[:2], giro=A.giro), [A.solto(l, abre=13, frente=6, dobra=20, afasta=6) for l in 'lr']), pre=0, segura=0) for A in (H, T)]; caras(T, [(0, x_(sobe=.5, mouth_corner_puller=.8))]); caras(H, [(0, x_(sobe=.4, mouth_corner_puller=.6))]); H.estado(0, 0, 0); H.olhar(0, V(0, -4, 1.6)); H.ligar(); T.ligar(); segundo(T, 'tur')
    P = [(V(0, -3.6, 1.35), V(0, 0, 1.0), 34), (V(.5, -1.6, 1.65), V(.42, 0, 1.6), 50), (V(-.5, -1.5, 1.6), V(-.45, 0, 1.55), 50), (V(1.6, 2.4, 1.6), V(.3, 0, 1.2), 40)]; cam_(60, lambda f: P[f // 15][0], lambda f: P[f // 15][1], lambda f: P[f // 15][2], ab=8)

@E.cena('tolho', 60)
def tolho(cache):
    """pálpebras: qual lado abre"""
    s = K.novo(.1, ceu='kloofendal_48d_partly_cloudy_puresky', forca=1.5, sol=5, sol_dir=(-.5, .6, -.6)); s['expo'] = .1; q.caixa('chao', (0, 0, -.05), (20, 20, .1), cor('c', (200, 170, 130), .9), bisel=0); m = Macaco()
    def pose(t, f): k = f // 15; m.poe(m.amostra('SITTING_IDLE', .5), quadril=True); m.olha((0, -2, .5)); m.rosto(fecha=(0, 1, -.35, -1)[k], arregala=(0, 0, 1, 0)[k], boca=(0, .5, 1, 0)[k], sorri=(0, 1, 0, 0)[k])
    m.anima(60, pose); cam_(60, lambda f: V(.1, -1.35, .55), lambda f: V(0, -.1, .46), 85, ab=8)
@E.cena('tkit', 60)
def tkit(cache):
    """peças do kit de cidade na luz da cena"""
    s = sitio(perto=False, barr=False); CI_ = AQ + '/../../biblioteca3d/cidade/'; L = [('casas/casa-colonial', -12), ('casas/casa-simples', -4), ('casas/casa-sobrado', 5), ('casas/casa-moderna', 14), ('predios/predio-loja-3', 26)]
    for n, x in L: v, M = importa(f'{CI_}{n}.glb', n.split('/')[1], (x, -24, 0)); P = np.array([o.matrix_world @ c.co for o in M for c in o.data.vertices][::40]); print('DIZ', n, P.min(0).round(1), P.max(0).round(1), [m.name for o in M for m in o.data.materials][:8])
    importa(f'{CI_}energia/poste-energia.glb', 'poste', (0, -14, 0)); importa(GL + 'uno.glb', 'uno', (4, -14, 0))
    P = [(V(-4, -2, 3), V(-4, -24, 3), 28), (V(9, -2, 3), V(9, -24, 3), 28), (V(26, 0, 4), V(26, -24, 4), 28), (V(6.5, -9.5, 1.6), V(4, -14, .7), 32)]; cam_(60, lambda f: P[f // 15][0], lambda f: P[f // 15][1], lambda f: P[f // 15][2], ab=11)

@E.cena('tvila', 60)
def tvila(cache):
    """a vila em quatro direções"""
    s = sitio(); c = carro(0); v, M = importa(CI_ + 'energia/fio-vao-24.glb', 'fv', (0, 0, -80)); P = np.array([x.co[:] for o in M for x in o.data.vertices]); print('DIZ fio', P.min(0), P.max(0)); v, M = importa(CI_ + 'energia/poste-energia.glb', 'pv', (0, 0, -80)); P = np.array([x.co[:] for o in M for x in o.data.vertices]); print('DIZ poste', P.min(0), P.max(0))
    P = [(V(4.5, 9, 1.8), V(4.8, -4, 1.5), 26), (V(2.4, -6.5, 1.8), V(3.4, 6, 1.4), 26), (V(1.5, 4, 1.6), V(12, -4, 2.0), 26), (V(1.8, 5.2, 1.5), V(-6, 0, 1.2), 26)]; cam_(60, lambda f: P[f // 15][0], lambda f: P[f // 15][1], lambda f: P[f // 15][2], ab=11)
@E.cena('tmoch', 60)
def tmoch(cache):
    """mochila sozinha, quatro lados"""
    s = K.novo(.1, ceu='kloofendal_48d_partly_cloudy_puresky', forca=1.6, sol=3, sol_dir=(-.5, .6, -.6)); s['expo'] = .2; q.caixa('chao', (0, 0, -.6), (20, 20, .1), cor('c', (200, 170, 130), .9), bisel=0); m, M = importa(GL + 'mochila.glb', 'mochila'); P = np.concatenate([np.array([x.co[:] for x in o.data.vertices]) for o in M]); a, b = P.min(0), P.max(0); k = .46 / (b - a)[2]; T_ = Matrix.Scale(k, 4) @ Matrix.Translation(-Vector((a + b) / 2)); mt = K.foto('mochila_m', TX + 'mochila.jpg', .85, .2); print('DIZ', a, b, (b - a) * k)
    for o in M:
        o.data.transform(T_); o.data.materials.clear(); o.data.materials.append(mt); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); L = []; vis = set()
        for v in bm.verts:
            if v in vis: continue
            pi = [v]; vis.add(v); I = []
            while pi:
                x = pi.pop(); I.append(x)
                for e in x.link_edges:
                    y = e.other_vert(x)
                    if y not in vis: vis.add(y); pi.append(y)
            Q = np.array([x.co[:] for x in I]); L.append((len(I), Q.min(0).round(2).tolist(), Q.max(0).round(2).tolist()))
        [print('DIZ ilha', *x) for x in sorted(L, key=lambda x: -x[0])[:14]]; bm.free()
    cam_(60, lambda f: V(1.2 * math.sin(f // 15 * math.pi / 2), -1.2 * math.cos(f // 15 * math.pi / 2), .25), lambda f: V(0, 0, 0), 60, ab=11)

@E.cena('ttur', 60)
def ttur(cache):
    """turista e mochila de quatro lados, com o braço levantado"""
    s = sitio(perto=False, vila_=False); T = turista_((0, 0, 0), 0)
    T.gravar(0, 59, lambda t: (pose_pe(T, t, pos=(0, 0), giro=0, frente=6), T.solto('l', abre=13, frente=6, dobra=20, afasta=6), T.solto('r', abre=70, frente=30, dobra=60, afasta=6)), pre=0, segura=0); caras(T, [(0, x_(sobe=.5, mouth_corner_puller=.8))]); T.estado(0, 0, 0); T.olhar(0, V(0, -4, 1.5)); T.ligar(); K.luz('l_h', 'area', (.8, -2.4, 1.9), 40, (1, .93, .82), (0, 0, 1.4), .9, reflete=False)
    cam_(60, lambda f: V(1.75 * math.sin(f // 15 * 1.25 + .25), -1.75 * math.cos(f // 15 * 1.25 + .25), 1.5), lambda f: V(0, .06, 1.27), 38, ab=11)
