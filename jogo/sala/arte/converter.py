"""PNGs do Blender → imagens da sala: python3 converter.py <pasta_png> [<pasta_png> …]
   fundos/<mapa>.webp 1600×900 e fundos/{pers,veic,local}-*.webp 1280×720 · cartas/mapa-*.webp 480×288 · cartas/{pers,veic,local}-*.webp 440×330"""
import sys, glob, os
from PIL import Image, ImageEnhance, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__)); C, F = AQUI + '/../cartas', AQUI + '/../fundos'
os.makedirs(C, exist_ok=True); os.makedirs(F, exist_ok=True)
def corta(im, w, h, cx=.5):
    r = w / h; W, H = im.size
    if W / H > r: n = int(H * r); x = int((W - n) * cx); im = im.crop((x, 0, x + n, H))
    else: n = int(W / r); y = (H - n) // 2; im = im.crop((0, y, W, y + n))
    return im.resize((w, h), Image.LANCZOS)
def trata(im): return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.14)).enhance(1.05)
for pasta in sys.argv[1:]:
    for f in sorted(glob.glob(pasta + '/*.png')):
        n = os.path.basename(f)[:-4]; im = trata(Image.open(f).convert('RGB'))
        if n.startswith('mapa_'):
            n = n[5:]; corta(im, 1600, 900).save(f'{F}/{n}.webp', quality=80, method=6); corta(im, 480, 288, .7).filter(ImageFilter.UnsharpMask(1, 60)).save(f'{C}/mapa-{n}.webp', quality=82, method=6)
            if n in ('lua', 'marte', 'selva'): corta(im, 440, 330, .6).save(f'{C}/local-{n}.webp', quality=82, method=6)
        elif n[:5] in ('pers-', 'veic-', 'local'): corta(im, 440, 330, 1.0 if n[0] != 'l' else .5).filter(ImageFilter.UnsharpMask(1, 60)).save(f'{C}/{n}.webp', quality=82, method=6); im.save(f'{F}/{n}.webp', quality=78, method=6)
print(len(os.listdir(C)), 'cartas ·', len(os.listdir(F)), 'fundos')
