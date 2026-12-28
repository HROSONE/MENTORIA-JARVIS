"""junta as texturas de cada ator (pele assada + olho, rugas e pano do nilo): faz_atores.py pasta_ator nome..."""
import sys, os, shutil, numpy as np
from PIL import Image
A = sys.argv[1]; NI = os.path.dirname(os.path.abspath(__file__)) + '/../biblioteca3d/personagens/realistas/cinema/nilo_tex'
for n in sys.argv[2:]:
    d = f'{A}/tex_{n}'; c = np.asarray(Image.open(d + '/pele0.png').convert('RGB'), np.float32) / 255; k, sat = dict(conde=(1.12, 1.0), comprador=(1.10, 1.05), chefao=(1.10, 1.0))[n]; m = c.mean(2, keepdims=True); c = np.clip((m + (c - m) * sat) * k, 0, 1); im = Image.fromarray((c * 255).astype(np.uint8))
    for f in ('rugas.webp', 'male_casualsuit04_normal.webp', 'sapatos.webp', 'camiseta_n.webp', 'pele_n.webp', 'olho_descansado.webp', 'olho_cansado.webp', 'camiseta.webp', 'roupa.webp'): shutil.copy(f'{NI}/{f}', d)
    [im.save(f'{d}/{p}.webp', quality=95) for p in ('pele0', 'pele1')]; print(n, 'pele média', (c[c.sum(2) > .2].mean(0) * 255).round())
