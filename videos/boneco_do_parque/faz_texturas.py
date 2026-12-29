"""Letreiros, murais e papéis do Short do boneco do parque (tudo inventado, com a marca do canal)"""
import sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from scipy.ndimage import gaussian_filter as G, zoom
A = os.path.dirname(os.path.abspath(__file__)); T = A + '/blender/tex/'; FO = A + '/../biblioteca3d/fontes/'; os.makedirs(T, exist_ok=True); r = np.random.default_rng(3)
F = lambda n, t: ImageFont.truetype(FO + n + '.ttf', t)
def ru(w, h, k, s): a = np.random.default_rng(s).normal(0, 1, (max(2, h * k // max(w, h)) + 2, max(2, w * k // max(w, h)) + 2)).astype(np.float32); return np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC))
def cabe(t, f, larg, z=700):
    while F(f, z).getlength(t) > larg: z -= 4
    return F(f, z)
def gasta(im, forca=.35, s=1):
    a = np.asarray(im.convert('RGB'), np.float32) / 255; h, w = a.shape[:2]; m = np.clip((ru(w, h, 40, s) + .7 * ru(w, h, 160, s + 1) - 1.1) / .3, 0, 1)[..., None]; v = 1 + .07 * ru(w, h, 12, s + 2)[..., None] + .04 * ru(w, h, 220, s + 3)[..., None]; a = a * v * (1 - m * forca) + np.array([.30, .22, .16]) * m * forca; return Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8))
def texto(d, x, y, t, f, c, borda=0, cb=(0, 0, 0)): d.text((x, y), t, font=f, fill=c, anchor='mm', stroke_width=borda, stroke_fill=cb)
# letreiro principal
w, h = 2000, 620; im = Image.new('RGB', (w, h), (58, 14, 74)); d = ImageDraw.Draw(im); g = np.linspace(0, 1, h)[:, None, None]; im = Image.fromarray((np.array([86, 18, 100]) * (1 - g) + np.array([28, 8, 52]) * g).repeat(w, 1).astype(np.uint8)); d = ImageDraw.Draw(im); f = cabe('TREM FANTASMA', 'Creepster', w - 190); texto(d, w / 2 + 8, 268, 'TREM FANTASMA', f, (20, 4, 26), 26, (20, 4, 26)); texto(d, w / 2, 256, 'TREM FANTASMA', f, (255, 196, 40), 14, (188, 30, 24)); texto(d, w / 2, 515, 'HRYZ ANIMATION', cabe('HRYZ ANIMATION', 'Anton', 900), (150, 226, 255), 8, (18, 34, 80)); gasta(im, .25, 1).save(T + 'trem_fantasma.png')
# mural de dentro do túnel, em tinta que brilha
def mural(nome, s, w=2048, h=1400):
    q = np.random.default_rng(s); im = Image.new('RGB', (w, h), (40, 24, 74)); d = ImageDraw.Draw(im); cor = [(60, 255, 150), (255, 60, 190), (70, 190, 255), (255, 220, 50), (190, 90, 255)]
    for k in range(16): x, y = q.uniform(0, w), q.uniform(0, h * .62); R = q.uniform(60, 200); [d.arc((x - R * a, y - R * a, x + R * a, y + R * a), q.uniform(0, 360), q.uniform(200, 700), fill=tuple(int(v * .75) for v in cor[k % 5]), width=9) for a in np.arange(.15, 1, .17)]
    d.polygon([(0, h)] + [(x, h - 90 - 60 * math.sin(x / 170 + s) - 30 * math.sin(x / 61)) for x in range(0, w + 40, 40)] + [(w, h)], fill=(38, 92, 60))
    for k in range(7):
        x = (k + .5) * w / 7 + q.uniform(-50, 50); t = (k + s) % 4; c = cor[(k * 2 + s) % 5]; y = h * (.60 if k % 2 else .40) + q.uniform(-60, 40)
        if t == 0:                                                                        # fantasma
            p = [(x + 110 * math.sin(a) * (1 if a < 0 else 1), y - 130 * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 30)] + [(x + 110 - i * 220 / 8, y + 230 + (38 if i % 2 else 0)) for i in range(9)]; d.polygon(p, fill=(226, 240, 255)); [d.ellipse((x + e - 24, y - 50, x + e + 24, y + 14), fill=(16, 10, 30)) for e in (-42, 42)]; d.ellipse((x - 26, y + 40, x + 26, y + 104), fill=(16, 10, 30))
        elif t == 1:                                                                      # caveira
            d.ellipse((x - 130, y - 140, x + 130, y + 110), fill=c); d.rounded_rectangle((x - 78, y + 60, x + 78, y + 180), 22, fill=c); [d.ellipse((x + e - 40, y - 50, x + e + 40, y + 36), fill=(14, 8, 26)) for e in (-58, 58)]; d.polygon([(x, y + 26), (x - 22, y + 74), (x + 22, y + 74)], fill=(14, 8, 26)); [d.line((x + e, y + 104, x + e, y + 178), fill=(14, 8, 26), width=9) for e in (-48, -16, 16, 48)]
        elif t == 2:                                                                      # lápide
            d.rounded_rectangle((x - 95, y - 60, x + 95, y + 330), 90, fill=(120, 132, 158)); texto(d, x, y + 70, 'R.I.P.', F('Creepster', 92), (24, 20, 44))
        else:                                                                             # olhos no escuro
            [(d.ellipse((x + e - 62, y - 44, x + e + 62, y + 44), fill=c), d.ellipse((x + e - 14, y - 40, x + e + 14, y + 40), fill=(10, 6, 18))) for e in (-80, 80)]; d.arc((x - 150, y - 40, x + 150, y + 190), 20, 160, fill=c, width=22)
    b = im.filter(ImageFilter.GaussianBlur(16)); im = ImageChops.add(im, Image.fromarray((np.asarray(b) * .45).astype(np.uint8))); gasta(im, .5, s).save(T + nome + '.png')
mural('mural_a', 1); mural('mural_b', 2)
# cartazes
def papel(w, h, c, s=1, borda=.22): y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - x) / w, np.minimum(y, h - y) / h); b = np.clip(1 - e / .09, 0, 1) ** 2 * borda; a = np.array(c, np.float32)[None, None] * (1 - b[..., None]) + (ru(w, h, 12, s) * 7 + ru(w, h, 300, s + 1) * 5)[..., None]; return Image.fromarray(a.clip(0, 255).astype(np.uint8))
PT = (44, 30, 22)
def cartaz(nome, linhas, w=1000, h=1400, c=(222, 200, 154), s=3):
    im = papel(w, h, c, s); d = ImageDraw.Draw(im); d.rectangle((44, 44, w - 44, h - 44), outline=PT, width=9); d.rectangle((62, 62, w - 62, h - 62), outline=PT, width=3)
    for t, y, f, cor, mx in linhas: texto(d, w / 2, y, t, cabe(t, f, w - 190, mx), cor)
    gasta(im, .22, s).save(T + nome + '.png')
cartaz('cartaz_bandido', [('VENHA VER', 200, 'AbrilFatface', PT, 190), ('O BANDIDO', 440, 'AbrilFatface', (168, 26, 22), 260), ('QUE NÃO', 700, 'AbrilFatface', PT, 210), ('SE RENDEU', 920, 'AbrilFatface', PT, 230), ('1 MOEDA', 1190, 'Anton', (168, 26, 22), 200)])
cartaz('cartaz_museu', [('MUSEU', 210, 'AbrilFatface', PT, 260), ('DE CERA', 450, 'AbrilFatface', (168, 26, 22), 240), ('ENTRE', 780, 'Anton', PT, 230), ('HRYZ ANIMATION', 1190, 'Anton', (24, 60, 110), 130)], s=5)
def placa(nome, t, w, h, fundo, cor, f='AbrilFatface', borda=None, s=7, sub=None):
    im = Image.fromarray((np.array(fundo, np.float32)[None, None] * (1 + .05 * ru(w, h, 90, s))[..., None]).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.rounded_rectangle((16, 16, w - 16, h - 16), 26, outline=borda or cor, width=9); y = h / 2 if not sub else h * .38; texto(d, w / 2, y, t, cabe(t, f, w - 120, int(h * (.62 if not sub else .5))), cor)
    if sub: texto(d, w / 2, h * .79, sub, cabe(sub, 'Anton', w - 300, int(h * .2)), borda or cor)
    gasta(im, .2, s).save(T + nome + '.png')
placa('funeraria', 'FUNERÁRIA', 1600, 360, (30, 34, 30), (222, 182, 96)); placa('cera', 'BONECO DE CERA', 1200, 300, (120, 84, 34), (250, 236, 200)); placa('feira', 'GRANDE FEIRA', 1600, 460, (176, 28, 34), (255, 226, 140), 'AbrilFatface', (255, 240, 200), sub='HRYZ ANIMATION'); placa('museu', 'MUSEU DO CRIME', 1600, 360, (22, 26, 40), (226, 188, 104)); placa('botao', 'INSCREVA-SE', 1600, 420, (214, 24, 30), (255, 255, 255), 'Anton'); placa('banco_nada', 'ERRADO', 1000, 300, (190, 30, 30), (255, 255, 255), 'Anton'); placa('ouro', 'OURO', 1000, 420, (40, 34, 26), (255, 206, 70), 'Anton'); placa('passageiros', 'PASSAGEIROS', 1600, 260, (120, 18, 22), (250, 222, 150), 'AbrilFatface'); placa('hryz_trem', 'HRYZ ANIMATION', 1400, 280, (126, 20, 24), (246, 214, 130), 'AbrilFatface'); placa('caixa', '1 MOEDA', 800, 300, (60, 38, 22), (246, 214, 130), 'AbrilFatface')
# dinheiro antigo (inventado)
w, h = 1200, 520; im = papel(w, h, (196, 206, 168), 9, .12); d = ImageDraw.Draw(im); V_ = (34, 74, 48); d.rectangle((24, 24, w - 24, h - 24), outline=V_, width=10); [d.arc((x - 120 + k * 9, 60 + k * 9, x + 120 - k * 9, 460 - k * 9), 0, 360, fill=V_, width=3) for x in (190, w - 190) for k in range(12)]; [texto(d, x, h / 2, '10', F('AbrilFatface', 150), V_, 10, (206, 214, 180)) for x in (190, w - 190)]; texto(d, w / 2, 120, 'DEZ DÓLARES', cabe('DEZ DÓLARES', 'AbrilFatface', 500), V_); d.ellipse((w / 2 - 110, 175, w / 2 + 110, 425), outline=V_, width=6); texto(d, w / 2, 300, 'HRYZ', F('AbrilFatface', 72), V_); gasta(im, .2, 11).save(T + 'nota10.png')
os.system(f'cp {A}/../torre_vendida/blender/tex/letreiro.webp {A}/../torre_vendida/blender/tex/grade.webp {T}'); [Image.open(T + f).save(T + f[:-5] + '.png') for f in ('letreiro.webp', 'grade.webp')]
L = sorted(f for f in os.listdir(T) if f.endswith('.png')); o = Image.new('RGB', (1800, 1200)); 
for k, f in enumerate(L): i = Image.open(T + f).convert('RGB'); i.thumbnail((355, 290)); o.paste(i, (360 * (k % 5), 300 * (k // 5)))
o.save('/tmp/claude-0/s/667494073717/scratchpad/z2.jpg')
