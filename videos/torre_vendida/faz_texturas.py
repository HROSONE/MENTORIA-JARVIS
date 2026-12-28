"""Papéis de 1925 do Short da Torre Eiffel: jornal, papel timbrado falso, carimbo, etiquetas, nota, placa do hotel (tudo inventado, com a marca do canal)"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
A = os.path.dirname(os.path.abspath(__file__)); T = A + '/blender/tex/'; FO = A + '/../biblioteca3d/fontes/'; LS = '/usr/share/fonts/truetype/liberation/LiberationSerif-'; r = np.random.default_rng(3)
F = lambda n, t: ImageFont.truetype(FO + n + '.ttf' if not n.startswith('/') else n + '.ttf', t)
def papel(w, h, c, forca=9, borda=.10):
    g = r.normal(0, 1, (h // 4 + 1, w // 4 + 1)); g = np.asarray(Image.fromarray(g.astype(np.float32)).resize((w, h), Image.BICUBIC)); m = np.asarray(Image.fromarray(r.normal(0, 1, (9, 7)).astype(np.float32)).resize((w, h), Image.BICUBIC)); y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - x) / w, np.minimum(y, h - y) / h); b = np.clip(1 - e / .06, 0, 1) ** 2 * borda
    return Image.fromarray(np.clip(np.array(c)[None, None] * (1 - b[..., None]) + (g * forca * .5 + m * forca * .6)[..., None], 0, 255).astype(np.uint8))
def cabe(txt, fonte, larg, t=400):
    while F(fonte, t).getlength(txt) > larg: t -= 4
    return F(fonte, t)
def meio(d, x, y, txt, f, c): d.text((x, y), txt, font=f, fill=c, anchor='mm')
def falso(d, x, y, w, n, passo, c, alt=5):
    for k in range(n): d.rectangle((x, y + k * passo, x + w * (r.uniform(.86, 1) if (k + 1) % 6 else r.uniform(.3, .7)), y + k * passo + alt), fill=c)
P = (38, 32, 28)
def jornal(nome, titulo, sub, foto=True, vazio=False):
    w, h = 1500, 2000; im = papel(w, h, (226, 212, 180)); d = ImageDraw.Draw(im); f = cabe('JORNAL HRYZ ANIMATION', 'PlayfairDisplay', w - 160); meio(d, w / 2, 120, 'JORNAL HRYZ ANIMATION', f, P); d.rectangle((70, 205, w - 70, 213), fill=P); meio(d, w / 2, 243, 'PARIS, 1925          EDIÇÃO DA MANHÃ          20 CENTAVOS', F(LS + 'Bold', 34), P); d.rectangle((70, 274, w - 70, 278), fill=P)
    y = 380
    for t in titulo: fz = cabe(t, 'AbrilFatface', w - 150, 230); meio(d, w / 2, y, t, fz, P); y += int(fz.size * .92)
    meio(d, w / 2, y - 20, sub, cabe(sub, LS + 'Italic', w - 260, 64), P); y += 40
    if foto:
        b = Image.new('RGB', (860, 900)); g = np.linspace(214, 176, 900)[:, None, None] * np.array([1, .95, .84]); b = Image.fromarray(np.broadcast_to(g, (900, 860, 3)).astype(np.uint8)); t = Image.open('/tmp/claude-0/s/667494073717/scratchpad/eiffel/torre_foto.png'); t = t.crop(t.getbbox()); k = 860 / t.height; t = t.resize((int(t.width * k), 860)); L = np.asarray(t.convert('L'), np.float32) * .9 + 14; t2 = Image.fromarray(np.stack([L, L * .92, L * .80], -1).clip(0, 255).astype(np.uint8)); b.paste(t2, ((860 - t.width) // 2, 36), t.split()[3])
        yy, xx = np.mgrid[0:900, 0:860]; rt = (np.sin((xx + yy) * .62) * np.sin((xx - yy) * .62)) * 15; b = Image.fromarray((np.asarray(b, np.float32) + rt[..., None]).clip(0, 255).astype(np.uint8)); im.paste(b, ((w - 860) // 2, y)); d.rectangle(((w - 860) // 2, y, (w + 860) // 2, y + 900), outline=P, width=5); [falso(d, x, y, 230, 40, 22.5, (92, 82, 70)) for x in (70, w - 300)]; y += 930
        [falso(d, 70 + k * 350, y, 310, 14, 22, (92, 82, 70)) for k in range(4)]
    else: [falso(d, 70 + k * 350, y + 20 + (260 if k in (1, 2) else 0), 310, int((1900 - y - (260 if k in (1, 2) else 0)) / 22), 22, (92, 82, 70)) for k in range(4)]; meio(d, w / 2, y + 130, 'PREVISÃO DO TEMPO: SOL', F('AbrilFatface', 50), P)
    im.save(T + nome + '.png')
jornal('jornal', ['TORRE EIFFEL', 'VELHA E CARA'], 'Ferrugem, pintura e conserto: a conta não para de crescer')
jornal('jornal_nada', ['PÃO SOBE', 'DE PREÇO'], 'Padeiros culpam o preço da farinha', foto=False)
_a = Image.open(T + 'jornal_nada.png').convert('RGB'); _a.crop((0, 0, _a.width, int(_a.width * .75))).save(T + 'jornal_dob.png')          # o mesmo jornal dobrado (só a metade de cima), para a pilha da t16
def ofic():
    w, h = 1200, 1600; im = papel(w, h, (240, 232, 210), 6, .06); d = ImageDraw.Draw(im); c = (30, 40, 74); d.rectangle((60, 60, w - 60, h - 60), outline=c, width=5); d.rectangle((76, 76, w - 76, h - 76), outline=c, width=2)
    for k, cc in enumerate(((34, 62, 140), (244, 240, 230), (190, 36, 44))): d.ellipse((w / 2 - 78 + k * 26, 120 + k * 26, w / 2 + 78 - k * 26, 276 - k * 26), fill=cc, outline=c, width=3)
    for t, y, z in (('GOVERNO DA FRANÇA', 340, 84), ('MINISTÉRIO DOS CORREIOS', 430, 60)): meio(d, w / 2, y, t, cabe(t, 'PlayfairDisplay', w - 260, z), c)
    d.rectangle((200, 480, w - 200, 484), fill=c); meio(d, w / 2, 570, 'VENDA DA TORRE EIFFEL', cabe('VENDA DA TORRE EIFFEL', 'AbrilFatface', w - 240, 96), P); d.text((170, 640), 'SIGILOSO', font=F('SpecialElite', 58), fill=(176, 34, 40)); falso(d, 170, 740, w - 340, 14, 34, (96, 90, 84), 7); d.text((170, 1290), 'HRYZ ANIMATION', font=F('SpecialElite', 42), fill=c); d.line([(170 + k * 6, 1400 + 34 * np.sin(k * .5) * np.exp(-k / 60) + 10 * np.sin(k * .17)) for k in range(70)], fill=(24, 34, 90), width=7, joint='curve'); im.save(T + 'oficio.png')
    a = im.copy(); s = Image.new('RGBA', im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(s); R = 175; ds.ellipse((0, 0, 0, 0)); st = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); e = ImageDraw.Draw(st); v = (178, 30, 38, 235); e.ellipse((12, 12, 388, 388), outline=v, width=13); e.ellipse((40, 40, 360, 360), outline=v, width=5); e.text((200, 165), 'OFICIAL', font=cabe('OFICIAL', 'Anton', 270, 110), fill=v, anchor='mm'); e.text((200, 262), 'HRYZ ANIMATION', font=cabe('HRYZ ANIMATION', 'Anton', 240, 60), fill=v, anchor='mm'); n = Image.fromarray((np.clip(np.asarray(Image.fromarray(r.normal(.86, .22, (200, 200)).astype(np.float32)).resize((400, 400), Image.BICUBIC)), 0, 1) * 255).astype(np.uint8)); st.putalpha(ImageChops.multiply(st.split()[3], n)); st = st.rotate(0); a.paste(st, (w // 2 + 110, 1140), st); a.save(T + 'oficio_c.png'); st.transpose(Image.FLIP_LEFT_RIGHT).save(T + 'carimbo.png')
ofic()
def etiq(nome, t, c):
    w, h = 900, 520; im = papel(w, h, c, 5, .05); d = ImageDraw.Draw(im); b = (255, 246, 226); d.rounded_rectangle((26, 26, w - 26, h - 26), 40, outline=b, width=9); meio(d, w / 2 + 20, 215, t, cabe(t, 'Anton', w - 190, 300), b); meio(d, w / 2 + 20, 415, 'HRYZ ANIMATION', cabe('HRYZ ANIMATION', 'Anton', 430, 90), (255, 214, 96)); im.save(T + nome + '.png')
etiq('vendida', 'VENDIDA', (196, 34, 40)); etiq('vendese', 'VENDE-SE', (196, 34, 40))
def nota():
    w, h = 1000, 560; im = papel(w, h, (186, 204, 176), 5, .10); d = ImageDraw.Draw(im); c = (36, 78, 66); d.rectangle((24, 24, w - 24, h - 24), outline=c, width=8); d.rectangle((44, 44, w - 44, h - 44), outline=c, width=3)
    for k in range(26): d.ellipse((w / 2 - 170 + 6 * np.cos(k), 90 + k * 1.5, w / 2 + 170 + 6 * np.cos(k), h - 90 - k * 1.5), outline=(90, 140, 122), width=1)
    meio(d, w / 2, h / 2 - 20, '1000', F('AbrilFatface', 170), c); meio(d, w / 2, h / 2 + 90, 'FRANCOS', F('PlayfairDisplay', 50), c); [meio(d, x, y, '1000', F('AbrilFatface', 54), c) for x in (130, w - 130) for y in (90, h - 90)]; meio(d, w / 2, 84, 'HRYZ ANIMATION', F('PlayfairDisplay', 40), c); im.save(T + 'nota.png')
nota()
def placa(nome, t, s, fundo, letra, w=1600, h=420):
    im = Image.new('RGB', (w, h), fundo); d = ImageDraw.Draw(im); d.rectangle((22, 22, w - 22, h - 22), outline=letra, width=8); meio(d, w / 2, h * .42, t, cabe(t, 'PlayfairDisplay', w - 180, 210), letra); meio(d, w / 2, h * .78, s, cabe(s, 'PlayfairDisplay', w * .5, 66), letra); im.save(T + nome + '.png')
placa('hotel', 'HOTEL HRYZ ANIMATION', 'PARIS', (18, 40, 84), (238, 200, 110)); placa('garagem', 'HRYZ ANIMATION', 'CHICAGO', (30, 46, 60), (240, 214, 150))
def envelope():
    w, h = 900, 560; im = papel(w, h, (236, 226, 200), 5, .06); d = ImageDraw.Draw(im); d.line([(0, 0), (w / 2, h * .56), (w, 0)], fill=(170, 156, 124), width=6); d.ellipse((w / 2 - 62, h * .5 - 40, w / 2 + 62, h * .5 + 84), fill=(168, 28, 34)); d.ellipse((w / 2 - 44, h * .5 - 22, w / 2 + 44, h * .5 + 66), outline=(120, 16, 22), width=5); meio(d, w / 2, h * .5 + 22, 'H', F('AbrilFatface', 60), (120, 16, 22)); im.save(T + 'envelope.png')
envelope(); f = Image.new('RGB', (1024, 1024)); y, x = np.mgrid[0:1024, 0:1024]; k = r.normal(0, 1, (64, 64)); g = np.asarray(Image.fromarray(k.astype(np.float32)).resize((1024, 1024), Image.BICUBIC)); g2 = np.asarray(Image.fromarray(r.normal(0, 1, (300, 300)).astype(np.float32)).resize((1024, 1024), Image.BICUBIC)); m = np.clip(g * .5 + g2 * .35 + .45, 0, 1)[..., None]; Image.fromarray((np.array([124, 92, 66]) * (1 - m) + np.array([176, 88, 40]) * m).clip(0, 255).astype(np.uint8)).save(T + 'ferrugem.png')
[Image.open(T + n).convert('RGBA' if n == 'carimbo.png' else 'RGB').save(T + n[:-3] + 'webp', quality=90) for n in os.listdir(T) if n.endswith('.png')]
