# Prepara as fotos usadas em linha.json como "placas" 2304x1296 (16:9, 20% maiores que o quadro para o movimento lento).
# Foto deitada: corte 16:9 no ponto de interesse (FOCO). Foto em pé ou quadrada: a foto inteira no centro sobre ela mesma desfocada.
# uso: python3 placas.py <pasta das fotos baixadas>   (i:nome -> <pasta>/nome.jpg)
import sys, os, json
from PIL import Image, ImageFilter, ImageOps, ImageEnhance
AQUI = os.path.dirname(os.path.abspath(__file__)); FONTE = sys.argv[1]
OUT = os.path.join(AQUI, 'midia', 'placas'); os.makedirs(OUT, exist_ok=True)
W, H = 2304, 1296
FOCO = {}
CORTE = {'i:girafa_07': (0, 0, 0.84, 0.84)}   # fração usada da foto (esta tem a data da câmera no canto)
def origem(ref): return os.path.join(FONTE, ref.split(':', 1)[1] + '.jpg')

def cobrir(im, w, h, fx=0.5, fy=0.5):
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = min(max(0, round(fx * im.width - w / 2)), im.width - w); y = min(max(0, round(fy * im.height - h / 2)), im.height - h)
    return im.crop((x, y, x + w, y + h))

def placa(ref):
    dst = os.path.join(OUT, ref.replace(':', '_') + '.jpg')
    if os.path.exists(dst): return
    im = ImageOps.exif_transpose(Image.open(origem(ref))).convert('RGB')
    if ref in CORTE: a, b, c, d = CORTE[ref]; im = im.crop((round(a * im.width), round(b * im.height), round(c * im.width), round(d * im.height)))
    # contraste suave: metade do autocontraste, para fotos lavadas de água rasa
    im = Image.blend(im, ImageOps.autocontrast(im, cutoff=0.6), 0.5); im = ImageEnhance.Color(im).enhance(1.08)
    fx, fy = FOCO.get(ref, (0.5, 0.5))
    if im.width / im.height >= 1.3:
        out = cobrir(im, W, H, fx, fy)
    else:
        fundo = cobrir(im, W, H).filter(ImageFilter.GaussianBlur(48)); fundo = ImageEnhance.Brightness(fundo).enhance(0.42)
        s = H / im.height; fg = im.resize((round(im.width * s), H), Image.LANCZOS)
        sombra = Image.new('L', (W, H), 0); x0 = (W - fg.width) // 2
        sombra.paste(255, (x0 - 10, 0, x0 + fg.width + 10, H)); sombra = sombra.filter(ImageFilter.GaussianBlur(30))
        fundo = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), fundo, sombra.point(lambda v: v * 0.6))
        fundo.paste(fg, (x0, 0)); out = fundo
    out.filter(ImageFilter.UnsharpMask(1.2, 40, 2)).save(dst, quality=90)

if __name__ == '__main__':
    d = json.load(open(os.path.join(AQUI, 'linha.json'))); refs = {p['f'] for p in d['planos'] if p.get('f')} | {v for v in json.load(open(os.path.join(AQUI, "cartoes.json"))).values() if ":" in v}
    falta = [r for r in sorted(refs) if not os.path.exists(origem(r))]; print('FALTAM:', falta)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as e: list(e.map(placa, [r for r in sorted(refs) if r not in falta]))
    print(len(refs) - len(falta), 'placas em', OUT)
