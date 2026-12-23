# Prepara as fotos usadas em linha.json como "placas" 2304x1296 (16:9, 20% maiores que o quadro para o movimento lento).
# Foto deitada: corte 16:9 no ponto de interesse (FOCO). Foto em pé ou quadrada: a foto inteira no centro sobre ela mesma desfocada.
# uso: python3 placas.py <pasta das fotos baixadas>   (i:nome -> fotos/<pasta>/<nome>.jpg, w:nome -> wp/full/<nome>.jpg)
import sys, os, json
from PIL import Image, ImageFilter, ImageOps, ImageEnhance
AQUI = os.path.dirname(os.path.abspath(__file__)); FONTE = sys.argv[1]
OUT = os.path.join(AQUI, 'midia', 'placas'); os.makedirs(OUT, exist_ok=True)
W, H = 2304, 1296
FOCO = {'i:polvo_00': (0.55, 0.5), 'i:cone_14': (0.5, 0.45), 'i:pedra_17': (0.5, 0.62), 'i:morcego_15': (0.4, 0.5),
        'i:morcego_14': (0.6, 0.5), 'i:morcego_13': (0.6, 0.5), 'w:Great_white_shark_07': (0.55, 0.45)}

def origem(ref):
    tipo, nome = ref.split(':', 1)
    return os.path.join(FONTE, 'wp', 'full', nome + '.jpg') if tipo == 'w' else os.path.join(FONTE, 'fotos', nome.rsplit('_', 1)[0], nome + '.jpg')

def cobrir(im, w, h, fx=0.5, fy=0.5):
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = min(max(0, round(fx * im.width - w / 2)), im.width - w); y = min(max(0, round(fy * im.height - h / 2)), im.height - h)
    return im.crop((x, y, x + w, y + h))

def placa(ref):
    dst = os.path.join(OUT, ref.replace(':', '_') + '.jpg')
    if os.path.exists(dst): return
    im = ImageOps.exif_transpose(Image.open(origem(ref))).convert('RGB')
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

def mascara_aneis(ref):
    """Máscara dos anéis azuis (pixels azuis saturados) para o brilho pulsante do gráfico 'aneis'."""
    import numpy as np
    a = np.asarray(Image.open(os.path.join(OUT, ref.replace(':', '_') + '.jpg')).convert('RGB')).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = np.clip((b - np.maximum(r, g) - 12) / 40, 0, 1) * np.clip((b - 60) / 60, 0, 1)
    im = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(2))
    rgba = Image.new('RGBA', im.size, (90, 170, 255, 0)); rgba.putalpha(im)
    rgba.save(os.path.join(OUT, ref.replace(':', '_') + '_aneis.png'))

if __name__ == '__main__':
    d = json.load(open(os.path.join(AQUI, 'linha.json')))
    refs = set()
    for p in d['planos']:
        for k in ('f', 'a', 'b', 'c'):
            v = p.get(k)
            if isinstance(v, str) and ':' in v: refs.add(v)
    for r in ['i:polvo_04', 'i:cone_14', 'i:pedra_03', 'i:lonlarva_08', 'i:carrapato_00', 'i:morcego_00', 'i:polvo_00']: refs.add(r)  # quadro dos 7
    falta = [r for r in sorted(refs) if not os.path.exists(origem(r))]
    if falta: print('FALTAM:', falta)
    for r in sorted(refs):
        if r not in falta: placa(r)
    if 'i:polvo_00' in refs: mascara_aneis('i:polvo_00')
    print(len(refs) - len(falta), 'placas em', OUT)
