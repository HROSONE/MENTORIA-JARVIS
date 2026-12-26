import os
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RDIR = os.path.join(AQUI, 'renders')
REF_PATH = '/home/antigravity/upload/e40022cb-7d82-40fc-81e7-c33169b9789f/photo-20261225-234549-opjugd.jpg'


def get_font(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
              '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def compose():
    views = ['front', 'side_r', 'back', 'side_l']
    labels = ['FRENTE', 'PERFIL DIREITO', 'COSTAS', 'PERFIL ESQUERDO']
    imgs = [Image.open(os.path.join(RDIR, f'{v}.png')).convert('RGB') for v in views]
    w, h = imgs[0].size
    bg = imgs[0].getpixel((4, 4))
    pad = 30
    sheet = Image.new('RGB', (w * 4 + pad * 2, h + 58), bg)
    for i, im in enumerate(imgs):
        sheet.paste(im, (pad + i * w, 0))
    dr = ImageDraw.Draw(sheet)
    font = get_font(22)
    for i, txt in enumerate(labels):
        cx = pad + i * w + w // 2
        bb = dr.textbbox((0, 0), txt, font=font)
        dr.text((cx - (bb[2] - bb[0]) // 2, h + 14), txt, fill=(215, 212, 205), font=font)
    turn_p = os.path.join(RDIR, 'turnaround_4views.png')
    sheet.save(turn_p)
    print('[SAVED]', turn_p)

    if os.path.exists(REF_PATH):
        ref = Image.open(REF_PATH).convert('RGB')
        tw = 1600
        rh = int(ref.height * tw / ref.width)
        sh = int(sheet.height * tw / sheet.width)
        comp = Image.new('RGB', (tw, rh + sh + 10), (24, 26, 30))
        comp.paste(ref.resize((tw, rh), Image.Resampling.LANCZOS), (0, 0))
        comp.paste(sheet.resize((tw, sh), Image.Resampling.LANCZOS), (0, rh + 10))
        cp = os.path.join(RDIR, 'comparacao_4views.png')
        comp.save(cp)
        print('[SAVED]', cp)


if __name__ == '__main__':
    compose()
