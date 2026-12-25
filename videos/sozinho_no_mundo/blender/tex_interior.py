"""Texturas da biblioteca e da cozinha: mapa do Brasil (contornos do IBGE; vizinhos do Natural Earth), lombadas, livro de montanha, lousa, livro de chamada.
uso: python tex_interior.py <pasta com uf.json e paises.json>"""
import json, math, os, random, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AQ = os.path.dirname(os.path.abspath(__file__)); T = AQ + '/tex/'; FT = AQ + '/../../biblioteca3d/fontes/'; F = lambda n, t: ImageFont.truetype(FT + n, int(t)); R = random.Random(3); G = sys.argv[1] + '/'
def ruido(w, h, e, k, sem=1): r = np.random.default_rng(sem); return (np.asarray(Image.fromarray((r.random((h // e + 2, w // e + 2)) * 255).astype('u1')).resize((w, h), Image.BICUBIC), np.float32) / 255 - .5) * k
def papel(im, forca=9, sem=1):
    a = np.asarray(im, np.float32); h, w = a.shape[:2]; n = ruido(w, h, 180, forca, sem) + ruido(w, h, 24, forca * .5, sem + 1) + ruido(w, h, 3, forca * .5, sem + 2); return Image.fromarray(np.clip(a + n[..., None], 0, 255).astype('u1'))
# ---------- mapa: 42,6 graus de largura por 42 de altura, 1 grau = PX pixels
LO0, LO1, LA0, LA1 = -76.0, -30.4, -35.4, 7.2; PX = 128; W, H = int((LO1 - LO0) * PX), int((LA1 - LA0) * PX); xy = lambda lo, la: ((lo - LO0) * PX, (LA1 - la) * PX)
def aneis(g): return [p for p in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'])]
def mapa():
    m = Image.new('RGB', (W, H), (164, 200, 214)); d = ImageDraw.Draw(m)
    for k in range(-80, -29, 5): x, _ = xy(k, 0); d.line([(x, 0), (x, H)], fill=(146, 184, 200), width=3)
    for k in range(-40, 11, 5): _, y = xy(0, k); d.line([(0, y), (W, y)], fill=(146, 184, 200), width=3)
    U = json.load(open(G + 'uf.json'))['features']; Pz = json.load(open(G + 'paises.json'))['features']
    for f in Pz:
        for p in aneis(f['geometry']): d.polygon([xy(*c[:2]) for c in p[0]], fill=(222, 214, 192), outline=(150, 142, 124))
    # praia clara em volta da costa
    cost = Image.new('L', (W // 4, H // 4)); dc = ImageDraw.Draw(cost)
    for f in U + [f for f in Pz if f['properties'].get('CONTINENT') == 'South America']:
        for p in aneis(f['geometry']): dc.polygon([(a / 4, b / 4) for a, b in (xy(*c[:2]) for c in p[0])], fill=255)
    cost = np.asarray(cost.filter(ImageFilter.GaussianBlur(14)).resize((W, H)), np.float32) / 255; a = np.asarray(m, np.float32); mar = (a[..., 2] > a[..., 0] + 15)[..., None]; m = Image.fromarray(np.where(mar, np.clip(a + cost[..., None] * [52, 40, 30], 0, 255), a).astype('u1')); d = ImageDraw.Draw(m)
    NOME = {'11': ('RO', 'Rondônia'), '12': ('AC', 'Acre'), '13': ('AM', 'Amazonas'), '14': ('RR', 'Roraima'), '15': ('PA', 'Pará'), '16': ('AP', 'Amapá'), '17': ('TO', 'Tocantins'), '21': ('MA', 'Maranhão'), '22': ('PI', 'Piauí'), '23': ('CE', 'Ceará'), '24': ('RN', 'Rio Grande do Norte'), '25': ('PB', 'Paraíba'), '26': ('PE', 'Pernambuco'), '27': ('AL', 'Alagoas'), '28': ('SE', 'Sergipe'), '29': ('BA', 'Bahia'), '31': ('MG', 'Minas Gerais'), '32': ('ES', 'Espírito Santo'), '33': ('RJ', 'Rio de Janeiro'), '35': ('SP', 'São Paulo'), '41': ('PR', 'Paraná'), '42': ('SC', 'Santa Catarina'), '43': ('RS', 'Rio Grande do Sul'), '50': ('MS', 'Mato Grosso do Sul'), '51': ('MT', 'Mato Grosso'), '52': ('GO', 'Goiás'), '53': ('DF', '')}
    COR = dict(AM=0, PA=1, MT=2, RO=3, AC=1, RR=1, AP=2, TO=3, MA=0, PI=2, CE=1, RN=0, PB=2, PE=3, AL=1, SE=0, BA=1, MG=3, ES=0, RJ=2, SP=1, PR=0, SC=3, RS=1, MS=0, GO=0, DF=2); TOM = [(238, 206, 130), (170, 204, 148), (236, 172, 146), (204, 178, 208)]; cen = {}
    for f in U:
        s, n = NOME[f['properties']['codarea']]; P = aneis(f['geometry'])
        for p in P: d.polygon([xy(*c[:2]) for c in p[0]], fill=TOM[COR[s]])
        g = max((p[0] for p in P), key=len); X = np.array([c[:2] for c in g]); x, y = X.T; k = x * np.roll(y, -1) - np.roll(x, -1) * y; cen[s] = (((x + np.roll(x, -1)) * k).sum() / (3 * k.sum()), ((y + np.roll(y, -1)) * k).sum() / (3 * k.sum()), n)
    for f in U:
        for p in aneis(f['geometry']): q = [xy(*c[:2]) for c in p[0]]; d.line(q + q[:1], fill=(122, 92, 74), width=6, joint='curve')
    for s, (lo, la, n) in cen.items():
        if s in ('DF', 'SE', 'AL', 'RN', 'PB', 'PE', 'ES', 'RJ'): continue
        la += dict(MS=1.0, CE=.3).get(s, 0)
        t = dict(CE=44, AP=48, AC=54, RR=54, SC=48, PI=50).get(s, 74); x, y = xy(lo, la); d.text((x, y), n.upper().replace(' DO ', '\nDO '), font=F('BarlowCondensed-Medium.ttf', t), fill=(96, 72, 60), anchor='mm', align='center', spacing=2)
    for s, dx, dy in (('RN', 1.9, .4), ('PB', 2.6, .1), ('PE', 3.9, -.1), ('AL', 1.7, -.5), ('SE', 1.4, -.9), ('ES', 1.5, 0)): lo, la, n = cen[s]; d.text(xy(lo + dx, la + dy), n, font=F('BarlowCondensed-Medium.ttf', 50), fill=(70, 86, 100), anchor='lm')
    cid = [('São Paulo', -46.63, -23.55, 1), ('Rio de Janeiro', -43.2, -22.9, 1), ('Brasília', -47.9, -15.8, 2), ('Salvador', -38.5, -12.97, 1), ('Fortaleza', -38.5, -3.73, 1), ('Recife', -34.9, -8.05, 1), ('Belém', -48.5, -1.45, 1), ('Manaus', -60.0, -3.1, 1), ('Porto Alegre', -51.2, -30.0, 1), ('Curitiba', -49.27, -25.43, 1), ('Belo Horizonte', -43.94, -19.92, 1), ('Vitória', -40.3, -20.3, 1), ('Natal', -35.2, -5.8, 1), ('São Luís', -44.3, -2.53, 1), ('Cuiabá', -56.1, -15.6, 1), ('Goiânia', -49.25, -16.7, 1), ('Campo Grande', -54.6, -20.45, 1), ('Florianópolis', -48.55, -27.6, 1), ('Santos', -46.33, -23.96, 0), ('Paraty', -44.71, -23.22, 0), ('Angra', -44.32, -23.0, 3), ('Campos', -41.32, -21.75, 0), ('Campinas', -47.06, -22.9, 0)]
    MAR = dict(Santos=(26, 46), Paraty=(-26, 96), Angra=(20, 184))                      # nomes no mar, com um fio até a cidade
    for n, lo, la, k in cid:
        x, y = xy(lo, la); r = (9, 13, 17, 15)[k]; d.ellipse((x - r, y - r, x + r, y + r), fill=(176, 40, 34) if k == 3 else (250, 246, 232), outline=(60, 44, 38), width=5)
        if n in MAR: dx, dy = MAR[n]; d.line([(x, y + r), (x + dx, y + dy)], fill=(90, 74, 66), width=4); fo = F('BarlowCondensed-Bold.ttf', 60) if k == 3 else F('BarlowCondensed-Medium.ttf', 34); d.text((x + dx + 6, y + dy + 2), 'ANGRA DOS REIS' if k == 3 else n, font=fo, fill=(150, 30, 26) if k == 3 else (52, 40, 36), anchor='lm')
        else: b = n in ('Rio de Janeiro', 'São Paulo', 'Vitória', 'Brasília'); d.text((x + r + 8, y - (22 if n == 'Rio de Janeiro' else 0)) if n not in ('São Paulo', 'Campinas', 'Curitiba') else (x - r - 8, y), n, font=F('BarlowCondensed-Bold.ttf' if b else 'BarlowCondensed-Medium.ttf', 46 if b else (34 if k == 0 else 42)), fill=(40, 30, 28), anchor='lm' if n not in ('São Paulo', 'Campinas', 'Curitiba') else 'rm')
    for n, lo, la, t, g in (('OCEANO ATLÂNTICO', -36.4, -24.5, 118, 0), ('ARGENTINA', -64.5, -31, 70, 0), ('BOLÍVIA', -65.0, -17.2, 70, 0), ('PERU', -73.4, -10.8, 70, 0), ('PARAGUAI', -58.8, -22.9, 54, 0), ('COLÔMBIA', -72.2, 2.8, 66, 0), ('VENEZUELA', -65.2, 6.2, 60, 0), ('URUGUAI', -56, -32.8, 50, 0)): d.text(xy(lo, la), n, font=F('BarlowCondensed-Medium.ttf', t), fill=(92, 134, 154) if g == 0 and 'OCEANO' in n else (150, 140, 122), anchor='mm')
    x0, y0 = xy(-40.4, -29.2); d.rectangle((x0, y0, x0 + 1180, y0 + 560), fill=(246, 240, 222), outline=(110, 84, 68), width=8); d.text((x0 + 590, y0 + 170), 'BRASIL', font=F('Anton.ttf', 220), fill=(44, 82, 112), anchor='mm'); d.text((x0 + 590, y0 + 350), 'MAPA ESCOLAR', font=F('BarlowCondensed-Bold.ttf', 104), fill=(110, 84, 68), anchor='mm'); d.text((x0 + 590, y0 + 470), 'HRYZ ANIMATION', font=F('BarlowCondensed-Medium.ttf', 80), fill=(110, 84, 68), anchor='mm')
    b = 90; M = Image.new('RGB', (W + 2 * b, H + 2 * b), (240, 234, 216)); M.paste(m, (b, b)); ImageDraw.Draw(M).rectangle((b - 10, b - 10, W + b + 10, H + b + 10), outline=(80, 66, 56), width=10); a = np.asarray(papel(M, 10), np.float32); h, w = a.shape[:2]
    for k in (1, 2, 3): c = w * k / 4; x = np.arange(w); a *= (1 - .16 * np.exp(-((x - c) / 7) ** 2) + .05 * np.exp(-((x - c - 22) / 14) ** 2) - .045 * ((x > c) & (k % 2 == 1) & (x < w * (k + 1) / 4)))[None, :, None]
    for k in (1, 2): c = h * k / 3; y = np.arange(h); a *= (1 - .16 * np.exp(-((y - c) / 7) ** 2) + .05 * np.exp(-((y - c - 22) / 14) ** 2))[:, None, None]
    Image.fromarray(np.clip(a, 0, 255).astype('u1')).save(T + 'i_mapa.png'); json.dump(dict(W=w, H=h, b=b, PX=PX, LO0=LO0, LA1=LA1), open(T + 'i_mapa.json', 'w')); print('mapa', w, h)
# ---------- lombadas: 12 x 5 numa folha só, última linha = capa/páginas
def lombadas():
    n, m, cw, ch = 12, 5, 256, 1024; im = Image.new('RGB', (n * cw, m * ch)); d = ImageDraw.Draw(im); C = [(120, 34, 38), (30, 62, 104), (36, 86, 66), (182, 132, 48), (70, 48, 96), (196, 184, 156), (40, 42, 48), (160, 78, 44), (74, 120, 140), (146, 150, 146), (92, 60, 40), (190, 74, 82), (208, 196, 120), (52, 100, 120)]
    N = 'HISTÓRIA DO BRASIL|GEOGRAFIA|CIÊNCIAS|MATEMÁTICA|CONTOS|POESIA|DICIONÁRIO|ATLAS|ASTRONOMIA|PLANTAS|ANIMAIS|PRIMEIROS SOCORROS|HORTA EM CASA|ELETRICIDADE|O CORPO HUMANO|FÁBULAS|MÚSICA|QUÍMICA|FÍSICA|REDAÇÃO|GRAMÁTICA|MITOLOGIA|DINOSSAUROS|OCEANOS|VULCÕES|MONTANHAS|RÁDIO E CÓDIGOS|XADREZ|FOLCLORE|CORDEL|TEATRO|ARTE|INVENÇÕES|O CÉU À NOITE|INSETOS|AVES|RECEITAS|ANATOMIA|VIAGENS|AVENTURAS|ENIGMAS|FILOSOFIA|ESPORTES|JOGOS|CRÔNICAS|LENDAS|MAPAS|CLIMA'.split('|')
    for k in range(48):
        x, y = (k % n) * cw, (k // n) * ch; c = C[k * 5 % len(C)]; cl = sum(c) > 400; t = (50, 36, 30) if cl else (232, 214, 168); d.rectangle((x, y, x + cw, y + ch), fill=c); e = k % 4
        if e == 0: [d.rectangle((x, y + v, x + cw, y + v + 14), fill=t) for v in (70, 104, 900, 934)]
        elif e == 1: d.rectangle((x, y + 60, x + cw, y + 240), fill=tuple(int(v * .6) for v in c)); d.rectangle((x, y + 800, x + cw, y + 820), fill=t)
        elif e == 2: d.rectangle((x + 40, y + 250, x + cw - 40, y + 870), fill=(238, 230, 208)); t = (50, 36, 30)
        tx = Image.new('L', (600, 150)); dt = ImageDraw.Draw(tx); f = F(('BarlowCondensed-Bold.ttf', 'Anton.ttf', 'PlayfairDisplay.ttf', 'Oswald.ttf')[e], 96)
        while dt.textlength(N[k], font=f) > 580: f = f.font_variant(size=f.size - 4)
        dt.text((300, 75), N[k], font=f, fill=255, anchor='mm'); tx = tx.rotate(-90, expand=True); im.paste(t, (x + cw // 2 - 75, y + 260), tx); d.rectangle((x + 70, y + 950, x + 186, y + 1004), fill=(236, 232, 218)); d.text((x + 128, y + 977), str(100 + k * 17), font=F('BarlowCondensed-Medium.ttf', 40), fill=(40, 40, 40), anchor='mm')
    a = np.asarray(im, np.float32).copy(); h, w = a.shape[:2]; u = (np.arange(w) % cw) / cw * 2 - 1; a[:4 * ch] *= (1 - .32 * np.abs(u) ** 4)[None, :, None]; a[4 * ch:] = np.array([224, 212, 184]) - 26 * (np.random.default_rng(2).random((ch, 1)) ** 2)[..., None]; Image.fromarray(np.clip(a + ruido(w, h, 6, 16)[..., None] + ruido(w, h, 70, 14, 5)[..., None], 0, 255).astype('u1')).save(T + 'i_lombadas.png')
# ---------- livro aberto: MONTANHAS, com o alpinista e o sinal
def montanha():
    W_, H_ = 2800, 1900; m = Image.new('RGB', (W_, H_), (240, 230, 206)); d = ImageDraw.Draw(m); tx = (54, 44, 38)
    x0, y0, x1, y1 = 1500, 150, 2690, 1180; g = np.linspace(0, 1, y1 - y0)[:, None, None]; m.paste(Image.fromarray((np.array([28, 40, 74]) * (1 - g) + np.array([86, 108, 142]) * g).repeat(x1 - x0, 1).astype('u1')), (x0, y0))
    for _ in range(150): x, y, r = R.uniform(x0, x1), R.uniform(y0, y0 + 620), R.choice((2, 2, 3, 4)); d.ellipse((x - r, y - r, x + r, y + r), fill=(232, 236, 244))
    d.polygon([(1500, 900), (1720, 640), (1860, 760), (2140, 380), (2330, 620), (2450, 540), (2690, 820), (2690, 1180), (1500, 1180)], fill=(110, 130, 158)); d.polygon([(2140, 380), (2058, 494), (2110, 540), (2160, 486), (2220, 560), (2262, 534)], fill=(238, 242, 248)); d.polygon([(1500, 1010), (1800, 860), (2060, 960), (2320, 800), (2690, 1010), (2690, 1180), (1500, 1180)], fill=(58, 74, 104))
    px, py = 2310, 806; d.ellipse((px - 20, py - 176, px + 20, py - 136), fill=(214, 170, 130)); d.pieslice((px - 25, py - 184, px + 25, py - 136), 180, 360, fill=(196, 60, 44)); d.rounded_rectangle((px - 27, py - 134, px + 27, py - 54), 14, fill=(208, 74, 50)); d.rounded_rectangle((px + 20, py - 128, px + 50, py - 60), 10, fill=(70, 96, 74)); d.line([(px - 12, py - 56), (px - 18, py)], fill=(40, 44, 54), width=19); d.line([(px + 12, py - 56), (px + 18, py)], fill=(40, 44, 54), width=19); d.line([(px - 18, py - 120), (px - 58, py - 196)], fill=(208, 74, 50), width=18)
    br = Image.new('RGBA', m.size); db = ImageDraw.Draw(br); lx, ly = px - 62, py - 206; db.polygon([(lx, ly), (x0, ly - 250), (x0, ly - 40)], fill=(255, 236, 160, 120)); [db.ellipse((lx - r, ly - r, lx + r, ly + r), fill=(255, 240, 170, a)) for r, a in ((70, 40), (44, 90), (20, 255))]; m.paste(br, (0, 0), br); d = ImageDraw.Draw(m); d.rectangle((x0, y0, x1, y1), outline=tx, width=6)
    d.text((2095, 1290), 'PEDIDO DE SOCORRO', font=F('BarlowCondensed-Bold.ttf', 116), fill=(150, 40, 34), anchor='mm'); d.text((2095, 1390), 'com lanterna, apito ou espelho', font=F('PlayfairDisplay.ttf', 60), fill=tx, anchor='mm')
    for k in range(6): cx = 1690 + k * 134; [d.line([(cx + math.cos(a) * 44, 1530 + math.sin(a) * 44), (cx + math.cos(a) * 60, 1530 + math.sin(a) * 60)], fill=(196, 136, 30), width=7) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]; d.ellipse((cx - 34, 1496, cx + 34, 1564), fill=(244, 196, 70), outline=tx, width=5)
    d.text((2360 + 134, 1530), '6x', font=F('Anton.ttf', 90), fill=tx, anchor='lm'); d.text((2095, 1690), '6 sinais em 1 minuto, 1 minuto de pausa, repetir', font=F('PlayfairDisplay.ttf', 54), fill=tx, anchor='mm')
    d.text((700, 250), 'CAPÍTULO 9', font=F('BarlowCondensed-Bold.ttf', 70), fill=(150, 40, 34), anchor='mm'); d.text((700, 370), 'Perdido na montanha', font=F('PlayfairDisplay.ttf', 116), fill=tx, anchor='mm')
    for k in range(20):
        y = 540 + k * 58
        if k % 7 == 6: continue
        x = 140 + (60 if k % 7 == 0 else 0); fim = 1250 - (R.randrange(100, 600) if k % 7 == 5 else 0)
        while x < fim: w = R.randrange(40, 150); d.rounded_rectangle((x, y - 11, min(x + w, fim), y + 7), 6, fill=(134, 122, 106)); x += w + 18
    for x, n in ((140, '148'), (2690, '149')): d.text((x, 1810), n, font=F('PlayfairDisplay.ttf', 50), fill=tx, anchor='lm' if x < 999 else 'rm')
    a = np.asarray(papel(m, 10, 4), np.float32); u = np.abs(np.arange(W_) - W_ / 2) / 170; Image.fromarray(np.clip(a * (1 - .5 * np.exp(-u ** 1.3))[None, :, None], 0, 255).astype('u1')).save(T + 'i_montanha.png')
def capas():
    m = Image.new('RGB', (900, 1240), (34, 70, 108)); d = ImageDraw.Draw(m); d.rectangle((0, 0, 70, 1240), fill=(24, 48, 78)); d.rounded_rectangle((180, 210, 790, 620), 18, fill=(238, 230, 206)); d.text((485, 330), 'LIVRO DE', font=F('BarlowCondensed-Bold.ttf', 120), fill=(40, 44, 60), anchor='mm'); d.text((485, 480), 'CHAMADA', font=F('Anton.ttf', 150), fill=(160, 40, 36), anchor='mm'); d.text((485, 720), 'Escola Municipal HRYZ', font=F('BarlowCondensed-Medium.ttf', 66), fill=(226, 220, 196), anchor='mm'); [d.line([(250, 860 + 80 * k), (720, 860 + 80 * k)], fill=(120, 150, 176), width=4) for k in range(3)]; d.text((260, 850), 'Diretora', font=F('PermanentMarker.ttf', 74), fill=(240, 236, 220), anchor='ls'); papel(m, 14, 7).save(T + 'i_chamada.png')
    m = Image.new('RGB', (2400, 1000), (38, 74, 60)); d = ImageDraw.Draw(m); a = np.asarray(m, np.float32); g = ruido(2400, 1000, 90, 26, 8) + ruido(2400, 1000, 14, 10, 9); m = Image.fromarray(np.clip(a + g[..., None] + 10, 0, 255).astype('u1')); d = ImageDraw.Draw(m); giz = (226, 230, 222)
    d.text((120, 90), 'REGRAS DA CASA', font=F('PermanentMarker.ttf', 110), fill=giz); [d.text((130, 260 + 120 * k), t, font=F('PermanentMarker.ttf', 78), fill=giz if k != 2 else (244, 216, 130)) for k, t in enumerate(('1. não abrir a geladeira', '2. ferver a água', '3. dar milho pra Diretora', '4. portão fechado de noite'))]
    for k in range(9): x = 1580 + (k % 8) * 74; y = 300; d.line([(x, y), (x + 4, y + 110)], fill=giz, width=9)
    [d.line([(1560 + 370 * i, 390), (1900 + 370 * i, 320)], fill=giz, width=8) for i in (0,)]; d.text((1570, 190), 'dias aqui', font=F('PermanentMarker.ttf', 70), fill=giz, anchor='lm'); d.ellipse((1960, 620, 2160, 780), outline=giz, width=9); d.ellipse((2130, 540, 2230, 640), outline=giz, width=9); d.polygon([(2226, 580), (2270, 596), (2226, 612)], outline=(244, 196, 90)); d.line([(2030, 780), (2030, 850)], fill=giz, width=8); d.line([(2090, 780), (2090, 850)], fill=giz, width=8); d.arc((1900, 560, 2010, 700), 60, 200, fill=giz, width=9); m.save(T + 'i_lousa.png')
    m = Image.new('RGB', (1000, 760), (236, 226, 196)); d = ImageDraw.Draw(m)
    for t, y, s in (('Se acordar, não durma.', 190, 78), ('Eu volto.', 350, 96)): d.text((90, y), t, font=F('PermanentMarker.ttf', s), fill=(36, 40, 74), anchor='lm')
    d.text((760, 560), 'L.', font=F('PermanentMarker.ttf', 210), fill=(36, 40, 74), anchor='mm'); papel(m, 14, 9).save(T + 'i_bilhete.png')
def capas5():
    im = Image.new('RGB', (5 * 700, 980)); D_ = [('MATEMÁTICA', (30, 62, 104), (232, 214, 168)), ('CORDEL', (206, 172, 92), (60, 36, 26)), ('QUÍMICA', (36, 86, 66), (236, 230, 206)), ('LENDAS', (112, 40, 52), (240, 214, 150)), ('HORTA\nEM CASA', (196, 184, 146), (52, 84, 44))]
    for k, (t, c, u) in enumerate(D_):
        m = Image.new('RGB', (700, 980), c); d = ImageDraw.Draw(m); cx, cy = 350, 610; d.rectangle((36, 36, 664, 944), outline=u, width=8); d.text((cx, 230), t, font=F('Anton.ttf', 118 if len(t) < 9 else 108), fill=u, anchor='mm', align='center')
        if k == 0: d.polygon([(cx - 190, cy + 170), (cx + 190, cy + 170), (cx - 190, cy - 140)], outline=u, width=14); d.arc((cx - 40, cy - 60, cx + 210, cy + 190), 200, 340, fill=(214, 90, 70), width=14)
        elif k == 1: [d.ellipse((cx - 150 + 6 * j, cy - 150 + 6 * j, cx + 150 - 6 * j, cy + 150 - 6 * j), outline=u, width=5) for j in range(0, 20, 5)]; [d.line([(cx + math.cos(a) * 160, cy + math.sin(a) * 160), (cx + math.cos(a) * 214, cy + math.sin(a) * 214)], fill=u, width=16) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
        elif k == 2: d.polygon([(cx - 40, cy - 180), (cx + 40, cy - 180), (cx + 40, cy - 40), (cx + 150, cy + 190), (cx - 150, cy + 190), (cx - 40, cy - 40)], outline=u, width=14); d.polygon([(cx - 88, cy + 60), (cx + 88, cy + 60), (cx + 140, cy + 180), (cx - 140, cy + 180)], fill=(220, 160, 60))
        elif k == 3: d.ellipse((cx - 130, cy - 170, cx + 130, cy + 90), fill=(240, 214, 150)); d.polygon([(100, cy + 200), (240, cy - 10), (330, cy + 90), (450, cy - 60), (600, cy + 200)], fill=(56, 20, 30))
        else: [(d.line([(cx + o, cy + 190), (cx + o * .8, cy - 60 + abs(o) * .5)], fill=u, width=14), d.ellipse((cx + o * .8 - 70, cy - 120 + abs(o) * .5, cx + o * .8 + 6, cy - 50 + abs(o) * .5), fill=u), d.ellipse((cx + o * .8 - 6, cy - 150 + abs(o) * .5, cx + o * .8 + 70, cy - 80 + abs(o) * .5), fill=u)) for o in (-170, 0, 170)]
        im.paste(m, (k * 700, 0))
    papel(im, 14, 12).save(T + 'i_capas.png')
if __name__ == '__main__':
    for f in (mapa, lombadas, montanha, capas, capas5): f() if len(sys.argv) < 3 or f.__name__ in sys.argv[2:] else None
