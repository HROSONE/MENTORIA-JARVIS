"""embalagens, placas, etiquetas e jornal do mercado (marcas inventadas; o chocolate é HRYZ). uso: python tex_mercado.py  -> tex/m_*.png"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os, math
A = os.path.dirname(os.path.abspath(__file__)); F = A + '/../../biblioteca3d/fontes/'; T = A + '/tex/'; os.makedirs(T, exist_ok=True); r = np.random.default_rng(4)
def fo(n, t): return ImageFont.truetype(F + n + '.ttf', t)
def cen(d, x, y, t, n, tam, cor, larg=None, borda=0, cb=None):
    f = fo(n, tam)
    while larg and d.textlength(t, font=f) > larg: tam -= 2; f = fo(n, tam)
    d.text((x, y), t, font=f, fill=cor, anchor='mm', stroke_width=borda, stroke_fill=cb)
def graos(d, cx, cy, w, h, cores, n, a, b):
    for _ in range(n):
        x, y = cx + r.normal(0, w / 2.6), cy + r.normal(0, h / 2.6); g = r.uniform(0, math.pi); p = [(x + math.cos(k) * a * math.cos(g) - math.sin(k) * b * math.sin(g), y + math.cos(k) * a * math.sin(g) + math.sin(k) * b * math.cos(g)) for k in np.linspace(0, 6.28, 12)]; d.polygon(p, fill=tuple(cores[r.integers(len(cores))]))
def base(c1, c2, W=512, H=720):
    y = np.linspace(0, 1, H)[:, None, None]; v = np.array(c1)[None, None] * (1 - y) + np.array(c2)[None, None] * y; i = Image.fromarray(np.broadcast_to(v, (H, W, 3)).astype(np.uint8).copy()); return i, ImageDraw.Draw(i)
def saco(nome, marca, prod, sub, peso, c1, c2, faixa, letra, gr, ga, gb):
    """saco com janela transparente mostrando o grão"""
    i, d = base(c1, c2); fundo, e = base(gr[0], gr[1]); graos(e, 256, 360, 640, 900, gr, 5200, ga, gb); m = Image.new('L', i.size, 0); ImageDraw.Draw(m).ellipse((50, 400, 462, 690), fill=255); i.paste(fundo, (0, 0), m); d = ImageDraw.Draw(i); d.ellipse((50, 400, 462, 690), outline=faixa, width=8)
    d.polygon([(0, 210), (512, 170), (512, 350), (0, 390)], fill=faixa); cen(d, 256, 105, marca, 'AbrilFatface', 92, faixa, 460, 5, (255, 255, 255)); cen(d, 256, 262, prod, 'Anton', 116, letra, 450); cen(d, 256, 336, sub, 'BarlowCondensed-Bold', 38, letra, 440); d.rounded_rectangle((330, 640, 490, 706), 14, fill=faixa); cen(d, 410, 672, peso, 'Anton', 46, letra); i.save(T + f'm_{nome}.png')
saco('arroz', 'Grão Bom', 'ARROZ', 'BRANCO · TIPO 1', '5 kg', (250, 250, 246), (222, 232, 240), (28, 78, 160), (255, 255, 255), [(244, 240, 226), (232, 226, 208), (252, 250, 240)], 13, 4)
saco('arroz2', 'Dona Lia', 'ARROZ', 'PARBOILIZADO', '1 kg', (246, 214, 60), (240, 190, 40), (188, 30, 34), (255, 250, 230), [(240, 218, 150), (226, 200, 126), (250, 232, 176)], 13, 4)
saco('feijao', 'Da Roça', 'FEIJÃO', 'CARIOCA · TIPO 1', '1 kg', (250, 246, 232), (238, 220, 180), (30, 110, 60), (255, 255, 255), [(196, 150, 104), (168, 116, 74), (214, 176, 132)], 15, 9)
saco('feijao2', 'Da Roça', 'FEIJÃO', 'PRETO · TIPO 1', '1 kg', (250, 246, 232), (232, 214, 190), (150, 30, 40), (255, 255, 255), [(38, 30, 34), (24, 20, 24), (62, 50, 54)], 15, 9)
saco('massa', 'Nonna Rita', 'MACARRÃO', 'ESPAGUETE Nº 8', '500 g', (30, 66, 140), (20, 44, 104), (232, 180, 44), (24, 40, 90), [(240, 208, 120), (228, 190, 98), (248, 222, 148)], 60, 3)
def caixinha(nome, marca, prod, sub, c1, c2, faixa, letra, W=512, H=720, fig=None):
    i, d = base(c1, c2, W, H); fig and fig(d, W, H); cen(d, W / 2, H * .15, marca, 'AbrilFatface', int(W * .19), letra, W * .9); d.rectangle((0, H * .25, W, H * .43), fill=faixa); cen(d, W / 2, H * .335, prod, 'Anton', int(W * .22), (255, 255, 255), W * .92); cen(d, W / 2, H * .94, sub, 'BarlowCondensed-Bold', int(W * .085), letra, W * .9); i.save(T + f'm_{nome}.png')
def leitef(d, W, H): d.ellipse((-80, H * .62, W + 80, H * 1.3), fill=(96, 170, 84)); d.polygon([(W * .36, H * .5), (W * .64, H * .5), (W * .60, H * .78), (W * .40, H * .78)], fill=(250, 252, 255), outline=(150, 180, 210))
def bolf(d, W, H):
    for x, y in ((.32, .62), (.62, .58), (.48, .76)): R = W * .17; d.ellipse((W * x - R, H * y - R, W * x + R, H * y + R), fill=(206, 150, 82), outline=(150, 96, 44), width=6); [d.ellipse((W * x + a * R - 6, H * y + b * R - 6, W * x + a * R + 6, H * y + b * R + 6), fill=(120, 74, 34)) for a, b in ((0, 0), (.45, .1), (-.45, .1), (.1, .5), (-.1, -.5))]
def espf(d, W, H): graos(d, W * .5, H * .66, W * .8, H * .3, [(250, 244, 226), (255, 255, 255)], 900, 7, 6)
caixinha('leite', 'Vale Verde', 'LEITE', 'INTEGRAL · 1 LITRO', (236, 246, 252), (190, 222, 244), (24, 104, 180), (20, 70, 130), fig=leitef); caixinha('biscoito', 'Croc!', 'BISCOITO', 'MAIZENA · 200 g', (252, 226, 150), (246, 196, 96), (196, 40, 40), (150, 30, 30), fig=bolf); caixinha('sabao', 'Brisa', 'LAVA ROUPAS', 'EM PÓ · 800 g', (120, 210, 230), (30, 120, 200), (244, 130, 30), (255, 255, 255), fig=espf); caixinha('aveia', 'Bom Dia', 'AVEIA', 'EM FLOCOS · 170 g', (236, 244, 214), (190, 214, 140), (70, 120, 50), (60, 90, 40), fig=lambda d, W, H: graos(d, W * .5, H * .66, W * .9, H * .3, [(226, 200, 150), (206, 176, 122), (240, 220, 176)], 1400, 13, 8))
# chocolate HRYZ
i, d = base((92, 44, 150), (54, 22, 98), 512, 1000); d.rectangle((0, 0, 512, 34), fill=(222, 178, 80)); d.rectangle((0, 966, 512, 1000), fill=(222, 178, 80)); cen(d, 256, 190, 'HRYZ', 'Anton', 190, (255, 255, 255), 440); d.rectangle((60, 300, 452, 306), fill=(222, 178, 80)); cen(d, 256, 360, 'CHOCOLATE', 'BarlowCondensed-Bold', 92, (246, 214, 130), 420); cen(d, 256, 436, 'AO LEITE', 'BarlowCondensed-Medium', 60, (255, 255, 255))
for a in range(3):
    for b in range(3): x, y = 116 + a * 98, 540 + b * 112; d.polygon([(x, y), (x + 88, y), (x + 88, y + 102), (x, y + 102)], fill=(98, 52, 28)); d.polygon([(x + 12, y + 12), (x + 76, y + 12), (x + 76, y + 90), (x + 12, y + 90)], fill=(126, 70, 38)); d.line((x, y, x + 88, y), fill=(156, 94, 54), width=4)
cen(d, 256, 920, '90 g', 'BarlowCondensed-Bold', 50, (255, 255, 255)); i.save(T + 'm_choco.png')
# rótulos de garrafa e de lata: a folha dá a volta (u = ângulo)
def volta(nome, W, H, corpo, y0, y1, c1, c2, marca, prod, cor, tampa):
    i = Image.new('RGB', (W, H), corpo); d = ImageDraw.Draw(i); d.rectangle((0, 0, W, H * .115), fill=tampa) if tampa else None; e, f = base(c1, c2, W, int(H * (y1 - y0))); h = e.height
    for k in range(2): x = W * (.25 + .5 * k); cen(f, x, h * .34, marca, 'AbrilFatface', int(h * .34), cor, W * .42); cen(f, x, h * .72, prod, 'BarlowCondensed-Bold', int(h * .25), cor, W * .42)
    i.paste(e, (0, int(H * y0))); i.save(T + f'm_{nome}.png')
volta('agua', 1024, 1024, (176, 214, 232), .42, .72, (30, 120, 210), (14, 74, 160), 'Fonte Clara', 'ÁGUA MINERAL 1,5 L', (255, 255, 255), (24, 90, 190)); volta('oleo', 1024, 1024, (236, 190, 60), .35, .80, (250, 236, 170), (240, 206, 90), 'Sol Nascente', 'ÓLEO DE SOJA', (170, 60, 20), (200, 40, 30)); volta('milho', 1024, 420, (196, 198, 200), .06, .94, (250, 214, 50), (44, 140, 60), 'Horta Viva', 'MILHO VERDE', (20, 80, 40), None); volta('molho', 1024, 420, (196, 198, 200), .06, .94, (214, 40, 34), (150, 16, 20), 'Horta Viva', 'MOLHO DE TOMATE', (255, 250, 230), None)
# etiquetas de preço em fila (1 m de trilho)
def trilho(nome, itens, fundo=(246, 246, 240)):
    i = Image.new('RGB', (2048, 80), (206, 208, 206)); d = ImageDraw.Draw(i)
    for k, (n, p) in enumerate(itens): x = 40 + k * 2048 // len(itens); d.rectangle((x, 6, x + 300, 74), fill=fundo, outline=(150, 150, 146)); d.text((x + 10, 10), n, font=fo('BarlowCondensed-Bold', 26), fill=(30, 30, 34)); d.text((x + 288, 74), p, font=fo('Anton', 36), fill=(180, 26, 26), anchor='rs')
    i.save(T + f'm_trilho_{nome}.png')
trilho('geral', [('OFERTA DO DIA', 'R$ 5,49'), ('LEVE 3 PAGUE 2', 'R$ 7,90'), ('PREÇO BAIXO', 'R$ 3,29'), ('UNIDADE', 'R$ 4,75')]); trilho('cafe', [('CAFÉ TORRADO 500 g', 'R$ 18,90'), ('CAFÉ EXTRA FORTE', 'R$ 19,90'), ('CAFÉ SOLÚVEL', 'R$ 14,50'), ('CAFÉ TRADICIONAL', 'R$ 17,90')], (255, 236, 120))
# placas penduradas
for n, t in dict(arroz='ARROZ E FEIJÃO', agua='ÁGUA', doces='DOCES', cafe='CAFÉ', massas='MASSAS', limpeza='LIMPEZA', leite='LEITE', frios='FRIOS E CARNES').items():
    i, d = base((34, 116, 176), (22, 88, 144), 1200, 340); d.rectangle((0, 300, 1200, 340), fill=(250, 200, 40)); cen(d, 600, 150, t, 'Anton', 200 if len(t) < 8 else 150, (255, 255, 255), 1100); i.save(T + f'm_placa_{n}.png')
# jornal
W, H = 1500, 2100; i = Image.new('RGB', (W, H), (226, 219, 200)); d = ImageDraw.Draw(i); tn = (26, 24, 24); cen(d, W / 2, 130, 'Diário da Cidade', 'PlayfairDisplay', 150, tn, W * .86); d.line((70, 222, W - 70, 222), fill=tn, width=5); d.line((70, 274, W - 70, 274), fill=tn, width=2); cen(d, W / 2, 249, 'EDIÇÃO EXTRA', 'BarlowCondensed-Bold', 38, tn); f = fo('Anton', 420)
for k, t in enumerate(('NÃO', 'DURMAM')): tam = 560; f = fo('Anton', tam); w = d.textlength(t, font=f); esc = (W - 160) / w; im = Image.new('L', (int(w) + 40, 760), 0); ImageDraw.Draw(im).text((20, 0), t, font=f, fill=255); bb = im.getbbox(); im = im.crop(bb).resize((W - 160, (470, 560)[k]), Image.LANCZOS); i.paste(tn, (80, (330, 850)[k]), im)
for c in range(4):
    x0 = 80 + c * 340; y = 1480
    if c == 1: d.rectangle((x0, y, x0 + 660, y + 330), fill=(120, 116, 108)); g = np.asarray(i.crop((x0, y, x0 + 660, y + 330))).astype(float); yy, xx = np.mgrid[0:330, 0:660]; ruas = 70 + 60 * (np.sin(xx / 23.0) > .2) * (yy < 200 + 40 * np.sin(xx / 60.)) + 40 * (yy > 240); i.paste(Image.fromarray(np.stack([ruas * 1.05, ruas, ruas * .92], 2).astype(np.uint8)), (x0, y)); d = ImageDraw.Draw(i)
    y = 1840 if c in (1, 2) else 1480
    while y < H - 80: d.line((x0, y, x0 + (310 if r.random() < .85 else r.integers(120, 260)), y), fill=(92, 88, 82), width=7); y += 21
g = np.asarray(i).astype(float); n = np.asarray(Image.fromarray((r.random((H // 4, W // 4)) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))).astype(float) / 255; Image.fromarray(np.clip(g * (.93 + .12 * n[..., None]), 0, 255).astype(np.uint8)).save(T + 'm_jornal.png')
i = Image.new('RGB', (W, H), (222, 214, 194)); d = ImageDraw.Draw(i); cen(d, W / 2, 120, 'CIDADE', 'PlayfairDisplay', 90, tn); d.line((70, 190, W - 70, 190), fill=tn, width=4)
for c in range(4):
    y = 230
    while y < H - 70:
        if r.random() < .05: y += 40; d.rectangle((80 + c * 340, y, 390 + c * 340, y + 26), fill=(50, 46, 44)); y += 56; continue
        d.line((80 + c * 340, y, 80 + c * 340 + (310 if r.random() < .88 else r.integers(100, 260)), y), fill=(98, 94, 88), width=7); y += 21
i.save(T + 'm_jornal2.png')
# carne passada, bandeja
i, d = base((120, 60, 50), (96, 56, 44), 512, 360); a = np.asarray(i).astype(float); yy, xx = np.mgrid[0:360, 0:512]; v = np.sin(xx / 30. + 3 * np.sin(yy / 40.)) * .5 + r.normal(0, .12, (360, 512)); a += v[..., None] * [34, 18, 14]; gd = (np.sin(xx / 52. + yy / 21. + 2 * np.sin(xx / 77.)) > .86)[..., None]; a = np.where(gd, [196, 178, 132], a); vd = np.clip(np.sin(xx / 90. + 1) * np.sin(yy / 60.) - .45, 0, 1)[..., None] * 1.4; a = a * (1 - vd) + np.array([92, 106, 66]) * vd; i = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)); i.save(T + 'm_carne.png')
print(len([x for x in os.listdir(T) if x.startswith('m_')]), 'texturas')
