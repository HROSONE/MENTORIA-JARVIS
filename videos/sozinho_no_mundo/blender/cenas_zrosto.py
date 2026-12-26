"""ESTÚDIO DO ROSTO (zr): bochecha atual, um pouco mais fina e bem mais fina, de frente, de três quartos e de lado"""
import bpy, numpy as np
from mathutils import Vector
import estudio as E, quarto as q, cenarios as K, atuar
from cenas_mercado import caras
from poses import *
D = bpy.data; V = lambda *a: Vector(a)


def afina(o, mm, nome='rosto-fino'):
    """leva a bochecha e a mandíbula para dentro (mm no ponto mais cheio), sem mexer em boca, nariz, olho e orelha"""
    kb = o.data.shape_keys.key_blocks; n = len(o.data.vertices); b = np.empty(n * 3, np.float32); kb[0].data.foreach_get('co', b); b = b.reshape(-1, 3); W = np.array(o.matrix_world); w = b @ W[:3, :3].T + W[:3, 3]
    s_ = lambda x, a, c: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (c - a), 0, 1)); ax = np.abs(w[:, 0])
    k = s_(w[:, 2], 1.185, 1.215) * (1 - s_(w[:, 2], 1.262, 1.300)) * s_(ax, .026, .052) * (1 - s_(w[:, 1], -.082, -.064)); d = np.zeros_like(w); d[:, 0] = -np.sign(w[:, 0]) * k * mm / 1000; d[:, 1] = k * mm / 1000 * .35
    r = o.shape_key_add(name=nome, from_mix=False); r.data.foreach_set('co', (b + d @ np.linalg.inv(W[:3, :3]).T).astype(np.float32).ravel()); return r


@E.cena('zr', 9)
def zr(cache):
    s = K.novo(.14, ceu='kloofendal_misty_morning_puresky', forca=1.6, sol=3.5, sol_cor=(1, .84, .66), sol_dir=(.7, .5, -.5)); s.frame_start, s.frame_end = 0, 8; q.caixa('chao', (0, 0, -.05), (20, 20, .1), K.cor('ch', (150, 158, 164), .8), bisel=0); K.luz('fr', 'area', (-.8, -1.6, 1.8), 14, (1, .96, .9), (0, 0, 1.25), .8, reflete=False); K.luz('la', 'area', (1.8, .3, 1.7), 14, (1, .97, .92), (0, 0, 1.25), .8, reflete=False); K.luz('lb', 'area', (-1.8, .6, 1.7), 10, (1, .97, .92), (0, 0, 1.25), .8, reflete=False); K.luz('tr', 'area', (.2, 1.8, 2.0), 16, (.9, .95, 1), (0, 0, 1.25), .8, reflete=False); A = E.ator((0, 0, 0), 0); L = Lugar((0, 0), 0); import roupas; roupas.moletom(A, (0, 0, 0), 0, sentado=False)
    def pose(A, t): corpo(A, L, t, .74); pes_em_pe(A, L); [A.solto(l, abre=11, frente=6, dobra=20, afasta=5) for l, _ in LADOS]
    r = afina(D.objects['corpo'], 1.0); r.slider_max = 10
    A.gravar(0, 8, lambda t: pose(A, t), pre=0, segura=0); m = V(*olhos(A, L, pose, 0)); caras(A, sorriso=[(0, .15)]); A.olhar(0, V(0, -3, m.z)); A.ligar()
    for f in range(6):
        r.value = 0; r.keyframe_insert('value', frame=f); p = ((0, -.95, 0), (-.62, -.72, .02), (.95, -.05, 0), (.70, .62, .03), (0, .95, .03), (-.70, .62, .03))[f % 6]; E.cam(f, m + V(*p), m + V(0, 0, -.03), 70, V(*p).length, 8)
    for c in D.objects['corpo'].data.shape_keys.animation_data.action.fcurves: [setattr(k, 'interpolation', 'CONSTANT') for k in c.keyframe_points]
