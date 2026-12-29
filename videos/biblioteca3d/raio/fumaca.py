"""Fumaça, vapor e poeira com volume para cenas do Blender que vão para o RAIO (o desenho fica em fumaca.h).
Na cena:  sys.path.append('<projeto>/videos/biblioteca3d/raio'); from fumaca import fumaca
          fumaca(N, lambda f: (x, y, z), (-.02, 0))        # N quadros, boca da chaminé em cada quadro, arrasto por quadro
O resultado fica em estudio.FUMACA e o leva.py grava fumaca.raio junto da cena. Pode chamar mais de uma vez na mesma cena: as nuvens se somam.
Cor: albedo claro = vapor, escuro = carvão. A luz vem do sol da cena (lâmpada SUN)."""
import bpy, math, struct, numpy as np
from mathutils import Vector
import estudio as E
D = bpy.data; V = lambda *a: Vector(a)
def fumaca(N, chamine, vel, n=26, semente=1, f0=0, dura=34, k=1.0, vento=(-.02, .01), bufa=.55, sig=5.0, albedo=(.84, .67, .53), sub=1.0, luz=None):
    """fumaça de verdade (fumaca.h): bolos que saem da chaminé em bufadas, sobem, crescem e ralam. chamine(f) -> ponto; vel = arrasto por quadro; bufa = força do pulso; sub = altura que ganha; luz = (cor do sol na nuvem, céu, chão) para não depender do sol da cena (vapor dentro de casa)"""
    bpy.context.view_layer.update(); sol = next((o for o in D.objects if o.type == 'LIGHT' and o.data.type == 'SUN'), None); ds = (sol.matrix_world.to_3x3() @ V(0, 0, 1)).normalized() if sol else V(.5, -.4, .6).normalized(); e = sol.data.energy / math.pi if sol else 1; cs = [c * e * .62 for c in sol.data.color] if sol else (1, 1, 1); f_ = bpy.context.scene.get('ceu_forca', 1.0); ceu_, chao_ = [c * f_ for c in (.30, .27, .34)], [c * f_ for c in (.34, .19, .11)]
    if luz: cs, ceu_, chao_ = luz
    b = struct.pack('<19f', sig, .35, *ds, *cs, *ceu_, *chao_, *albedo, .95, .05); r = np.random.default_rng(semente); dt = .5; M = int((N + dura) / dt); P_ = [dict(nasc=f0 - dura + i * dt + r.uniform(-.2, .2), s=r.uniform(0, 40), lado=r.normal(0, 1, 2), k=r.uniform(.8, 1.2), pul=1 - bufa * (.5 + .5 * math.cos(2 * math.pi * i * dt / 6.0))) for i in range(M)]
    b += struct.pack('<i', N)
    for f in range(N):
        L = []
        for p in P_:
            u = f - p['nasc']
            if not 0 <= u < dura: continue
            t = u / dura; o = V(*chamine(p['nasc']));
            if o.z < -5: continue  # 'desligada': bolo escondido embaixo do chão esticava a nuvem e deixava o vapor granulado
            z = sub * k * (1.7 * (1 - math.exp(-4 * t)) + .8 * t); R = k * (.20 + 1.05 * t ** .62) * p['k'] * (.8 + .35 * p['pul']); c = o + V(vel[0] * u + vento[0] * u + p['lado'][0] * .30 * t * k, vento[1] * u + p['lado'][1] * .55 * t * k, z + .05 * min(1, k * 2.5))
            L.append(struct.pack('<8f', *c, R, p['pul'] * min(1, (1 - t) * 2.2) * (1 - .72 * t) * min(1, .35 + u / 2), p['s'], t, 0))
        b += struct.pack('<2i', f, len(L)) + b''.join(L)
    E.FUMACA = junta(E.FUMACA, b, N) if getattr(E, 'FUMACA', None) else b

def junta(a, b, N):
    """duas ou mais nuvens na mesma cena: soma os bolos quadro a quadro (a cor é a da primeira; a força de cada uma é mantida)"""
    def abre(x):
        q, i = {}, 80
        for _ in range(N): f, n = struct.unpack_from('<2i', x, i); i += 8; q[f] = np.frombuffer(x, '<f4', n * 8, i).reshape(-1, 8).copy(); i += n * 32
        return q
    qa, qb = abre(a), abre(b); r = struct.unpack_from('<f', b)[0] / struct.unpack_from('<f', a)[0]; o = a[:80]
    for f in range(N): y = qb[f]; y[:, 4] *= r; z = np.concatenate([qa[f], y]); o += struct.pack('<2i', f, len(z)) + z.astype('<f4').tobytes()
    return o
