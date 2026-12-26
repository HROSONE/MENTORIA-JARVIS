"""ESTÚDIO DO ROSTO: não entra no filme. Cada quadro é uma expressão, de frente e de lado, para conferir pele, sobrancelha e movimento do rosto.
A lista EXPR também é o cardápio de expressões prontas (use E.cara_de / copie os pesos)."""
import math, numpy as np
import estudio as E, atuar
from mathutils import Vector
def _x(sobe=0, dentro=0, desce=0, fecha=0, abre=0, aperta=0, **o): return {**{f'eyebrows_{l}_up': sobe for l in ('left', 'right')}, **{f'eyebrows_{l}_inner_up': dentro for l in ('left', 'right')}, **{f'eyebrows_{l}_down': desce for l in ('left', 'right')}, 'pisca': fecha, **{f'eye_{l}_opened_up': abre for l in ('left', 'right')}, **{f'eye_{l}_slit': aperta for l in ('left', 'right')}, **o}
EXPR = [_x(), _x(dia1=1, bochecha=.5, aperta=.25), _x(dentro=1.1, sobe=.35, abre=.9, boca=.16, dia3=.3), _x(sobe=1.0, dentro=.35, abre=.85, boca=.30, mouth_pursing=.25), _x(desce=1.5, aperta=.7, nariz_franze=1.3, mouth_compression=.8, mouth_depression=.35, fecha=.10, queixo=.4), _x(dentro=1.2, desce=.45, aperta=.5, bochecha=.6, queixo=1, mouth_depression=.6), _x(fecha=1), _x(dia7=1, dentro=.6, fecha=.35)]          # neutro, sorriso, medo, susto, raiva, choro, sono, exausto
@E.cena('rosto', 2 * len(EXPR))
def rosto(cache):
    s = E.abre_quarto(); s['expo'] = E.luz('dia') - .45; A = E.ator((1.35, 1.75, 0), 60); s.frame_start, s.frame_end = 0, 2 * len(EXPR) - 1; nomes = sorted({k for e in EXPR for k in e})
    A.gravar(0, 2 * len(EXPR) - 1, lambda t: A.anda('pelvis', np.zeros(3)), pre=0, segura=0); g = math.radians(60 - 90); fr = Vector((math.cos(g), math.sin(g), 0)); la = Vector((-fr.y, fr.x, 0)); o = Vector((1.35, 1.75, 1.30)) + fr * .06
    E.preenche('janelao', o + fr * 1.3 + la * 1.0 + Vector((0, 0, .7)), o, 15, .9); E.preenche('contra', o + fr * .8 - la * 1.4, o, 6, .8, (.8, .9, 1))
    for f in range(2 * len(EXPR)):
        e = EXPR[f // 2]; [A.cara(f, **{n: e.get(n, 0)}) for n in nomes]; c = o + (fr if f % 2 == 0 else fr * .72 + la * .69) * .95 + Vector((0, 0, .02)); A.olhar(f, np.array(o + fr * 1.5)); E.cam(f, c, o + Vector((0, 0, -.005)), 85, (c - o).length - .08, 8)
    A.estado(0, 0, 0); A.O['corpo']['vida'] = 0.0; A.ligar()
