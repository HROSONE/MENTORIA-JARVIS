"""provas dos adultos e cenas da outra pessoa e do porteiro"""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
import estudio as E, quarto as q, cenarios as K
import atuar
from poses import *
D = bpy.data; REAL = E.PERS + '/cinema/'; V = lambda *a: Vector(a)
def fila(nomes):
    s = K.novo(.14, ceu='kloofendal_48d_partly_cloudy_puresky', forca=2.2, sol=4, sol_dir=(-.4, .6, -.8)); s.frame_start, s.frame_end = 0, 1; q.caixa('chao', (0, 0, -.05), (20, 9, .1), K.cor('ch', (150, 158, 164), .8), bisel=0)
    for i, n in enumerate(nomes):
        g = K.Gente(n, (-1.6 + i * .8, 0, 0), 0); print('GENTE', n, sorted(g.O)); x = -1.6 + i * .8; g.gravar(0, 1, lambda t, g=g, x=x: (g.em_pe(t, (x, 0), 0), [g.solto(l) for l in 'lr']) and None)
    K.luz('fr', 'area', (0, -5, 3), 120, (1, 1, 1), (0, 0, 1), 3, reflete=False); K.luz('tr', 'area', (0, 5, 3), 120, (1, 1, 1), (0, 0, 1), 3, reflete=False)
    E.cam(0, V(0, -9.2, 1.35), V(0, 0, .95), 78, 9, 11); E.cam(1, V(0, 9.2, 1.35), V(0, 0, .95), 78, 9, 11)
@E.cena('cg1', 2)
def cg1(cache): fila(('visitante_a', 'visitante_b', 'professora', 'mae_au', 'maratonista'))
@E.cena('cg2', 2)
def cg2(cache): fila(('vizinha_mi', 'mendes', 'rocha', 'campista_au', 'marido_mi'))
def nina(pos, giro):
    """a outra pessoa, no mesmo sistema do Henrizinho (uma cena só pode ter UM ator de cinema; o outro entra como K.Gente)"""
    A = atuar.Ator(REAL + 'nina_ator.blend', (*pos, 0), giro); bpy.context.scene['ator_tex'] = REAL + 'nina_tex'; sem_fiapo(); encolhe(A); return A, Lugar(pos, giro)
def encolhe(A, d=.009):
    """a pele debaixo do casaco recua, para não furar a manga"""
    o = A.O['corpo'] if 'corpo' in getattr(A, 'O', {}) else D.objects['corpo']; me = o.data; G_ = {g.index: g.name for g in o.vertex_groups}; w = np.zeros(len(me.vertices)); na = [v.normal.copy() for v in me.vertices]; mao = [A.P('hand_l'), A.P('hand_r')]
    for v in me.vertices:
        w[v.index] = sum(g.weight for g in v.groups if any(k in G_.get(g.group, '') for k in ('upperarm', 'lowerarm', 'clavicle', 'spine', 'breast'))) * min(1, max(0, min(np.linalg.norm(np.array(o.matrix_world @ v.co) - m) for m in mao) - .045) / .05)
    for kb in ([k.data for k in me.shape_keys.key_blocks] if me.shape_keys else [me.vertices]):
        for i in np.nonzero(w > .05)[0]: kb[i].co = kb[i].co - na[i] * d * w[i]
    print('ENCOLHE', int((w > .05).sum()))
def sem_fiapo():
    """os fios soltos na frente da orelha viravam uma risca clara no sol: encolhe esses fios até a raiz"""
    c = D.objects['cabelo'].data; n = len(c.points); v = np.empty(n * 3, np.float32); a = c.attributes['position'].data; a.foreach_get('vector', v); v = v.reshape(-1, 3); f = 0
    P = [(k.first_point_index, k.points_length) for k in c.curves]; R = np.array([v[i] for i, _ in P]); print('FIOS', len(P), R.min(0), R.max(0))
    for (i, m), r in zip(P, R):
        if abs(r[0]) > .045 and v[i + m - 1][2] < r[2] - .02 and v[i:i + m, 1].max() < -.035 and v[i:i + m, 2].min() < 1.335: v[i:i + m] = r; f += 1
    a.foreach_set('vector', v.astype(np.float32).ravel()); c.update_tag(); print('FIAPOS', f)
@E.cena('cn', 5)
def cn(cache):
    s = K.novo(.14, ceu='kloofendal_misty_morning_puresky', forca=1.6, sol=3.5, sol_cor=(1, .84, .66), sol_dir=(.7, .5, -.5)); s.frame_start, s.frame_end = 0, 4; q.caixa('chao', (0, 0, -.05), (20, 20, .1), K.cor('ch', (150, 158, 164), .8), bisel=0); K.luz('fr', 'area', (-.8, -1.6, 1.8), 14, (1, .96, .9), (0, 0, 1.25), .8, reflete=False); K.luz('tr', 'area', (.9, 1.4, 2.0), 16, (.9, .95, 1), (0, 0, 1.25), .8, reflete=False); A, L = nina((0, 0), 0); import roupas; roupas.moletom(A, (0, 0, 0), 0, sentado=False)
    def pose(A, t): corpo(A, L, t, .74); pes_em_pe(A, L); [A.solto(l, abre=11, frente=6, dobra=20, afasta=5) for l, _ in LADOS]
    A.gravar(0, 4, lambda t: pose(A, t), pre=0, segura=0); m = V(*olhos(A, L, pose, 0)); print('OLHOS', m); A.olhar(0, V(0, -3, m.z)); atuar.piscadas(A, 0, 4, semente=1); A.ligar()
    for f, (p, a, l) in enumerate((((0, -.95, 0), (0, 0, -.03), 70), ((-.62, -.72, .02), (0, 0, -.03), 70), ((.95, -.05, 0), (0, 0, -.03), 70), ((.1, .95, .05), (0, 0, -.08), 60), ((0, -3.2, -.4), (0, 0, -.62), 50))): E.cam(f, m + V(*p), m + V(*a), l, V(*p).length, 8)
