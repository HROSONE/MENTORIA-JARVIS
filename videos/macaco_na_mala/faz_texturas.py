"""Placa, camisas, bananas maduras, mochila sem marca, palha e a placa da barraca (tudo com a marca do canal). faz_texturas.py [pasta de trabalho]"""
import sys, os, io, json, math, struct, shutil, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter as G
A = os.path.dirname(os.path.abspath(__file__)); T = A + '/blender/tex/'; FO = A + '/../biblioteca3d/fontes/'; CI = A + '/../biblioteca3d/personagens/realistas/cinema/'; W = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/667494073717/scratchpad/macaco'; os.makedirs(T, exist_ok=True); r = np.random.default_rng(5)
F = lambda n, t: ImageFont.truetype(FO + n + '.ttf', t); NAVY = (18, 48, 102)
def texto(d, x, y, t, f, c, **k): d.text((x, y), t, font=f, fill=c, anchor='mm', **k)
def cabe(t, f, larg, z=700):
    while F(f, z).getlength(t) > larg: z -= 4
    return F(f, z)
# placa do carro
im = Image.new('RGB', (1024, 334), (244, 246, 248)); d = ImageDraw.Draw(im); d.rounded_rectangle((6, 6, 1017, 327), 34, outline=(24, 26, 32), width=9); d.rectangle((14, 14, 1009, 84), fill=(22, 66, 156)); texto(d, 512, 50, 'HRYZ ANIMATION', cabe('HRYZ ANIMATION', 'Anton', 460), (255, 255, 255)); texto(d, 512, 204, 'HRY 2A27', cabe('HRY 2A27', 'Anton', 760, 230), (20, 24, 34)); im.save(T + 'placa.png')
# camisetas: o recorte (frente e costas) vem do ator
def base_camisa(q): return np.asarray(Image.open(CI + q + '_tex/camiseta.webp').convert('RGB'), np.float32)
def pasta(q, novo, cam):
    p = f'{W}/ator/tex_{novo}'; os.makedirs(p, exist_ok=True); [shutil.copy(CI + q + '_tex/' + f, p) for f in os.listdir(CI + q + '_tex')]; cam.save(p + '/camiseta.webp', quality=95)
a = base_camisa('nilo'); h, w = a.shape[:2]; l = a.mean(2, keepdims=True); m = l > 12; rel = np.where(m, l / np.median(l[m]), 1); c = np.array([240, 238, 230.]) * rel ** .8; y = np.arange(h)[:, None, None]; f = ((y // int(h * .021)) % 2 == 0) & (y > h * .24) & (y < h * .44); c = np.where(f, np.array([34, 74, 150.]) * rel ** .8, c); im = Image.fromarray(np.where(m, c, c * 0 + np.array([226, 224, 216])).clip(0, 255).astype(np.uint8)); pasta('nilo', 'homem', im)
a = base_camisa('comprador'); l = a.mean(2, keepdims=True); m = l > 12; rel = np.where(m, l / np.median(l[m]), 1)
im = Image.new('RGB', (2048, 2048), (232, 92, 44)); d = ImageDraw.Draw(im)                              # camisa florida do turista
for k in range(330):
    x, y = r.uniform(0, 2048, 2); R = r.uniform(34, 62); g = r.uniform(0, 6.28)
    if k % 3 == 0:
        for j in range(7): e = g - .9 + j * .3; d.line((x, y, x + math.cos(e) * R * 2.1, y + math.sin(e) * R * 2.1), fill=(22, 104, 92) if j % 2 else (30, 134, 110), width=9)
    else:
        cc = [(255, 236, 214), (255, 206, 60), (250, 150, 170)][k % 3 if k % 2 else 0]
        for j in range(5): e = g + j * 1.2566; px, py = x + math.cos(e) * R * .62, y + math.sin(e) * R * .62; d.ellipse((px - R * .5, py - R * .5, px + R * .5, py + R * .5), fill=cc)
        d.ellipse((x - R * .22, y - R * .22, x + R * .22, y + R * .22), fill=(214, 60, 40))
c = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) * np.clip(rel, .6, 1.3); pasta('comprador', 'turista', Image.fromarray(c.clip(0, 255).astype(np.uint8)))
# texturas dos modelos escaneados: banana verde vira madura; mochila perde a etiqueta
def imagens(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; return j, [Image.open(io.BytesIO(B[j['bufferViews'][i['bufferView']].get('byteOffset', 0):][:j['bufferViews'][i['bufferView']]['byteLength']])) for i in j['images']]
j, I = imagens(W + '/sk/glb/cachob.glb'); print('cacho', [i.size for i in I], j['materials'][0].get('pbrMetallicRoughness')); a = np.asarray(I[0].convert('RGB'), np.float32) / 255; mx = a.max(2); mn = a.min(2); s = (mx - mn) / (mx + 1e-4); verde = np.clip((a[..., 1] - a[..., 2] - .04) / .12, 0, 1)[..., None]; L = a @ np.array([.3, .59, .11]); t = np.clip(L / np.percentile(L[verde[..., 0] > .5], 92), 0, 1.25)[..., None]; am = np.array([.98, .80, .16]) * t ** .75; am = am * (1 - np.clip(.42 - t, 0, .42) * np.array([.2, .5, .6])); o = a * (1 - verde) + am * verde; Image.fromarray((o.clip(0, 1) * 255).astype(np.uint8)).resize((2048, 2048), Image.LANCZOS).save(T + 'cacho_maduro.jpg', quality=93)
j, I = imagens(W + '/sk/glb/mochila.glb'); print('mochila', [i.size for i in I]); im = I[0].convert('RGB'); d = ImageDraw.Draw(im); a = np.asarray(im, np.float32); y, x = np.mgrid[0:1024, 0:1024]; m = (np.abs(x - 180) < 62) & (np.abs(y - 556) < 62) & (a.max(2) < 120); m = G(m.astype(np.float32), 5) > .12; a[m] = (18, 40, 96); Image.fromarray(a.astype(np.uint8)).save(T + 'mochila.jpg', quality=92)             # a etiqueta de fábrica vira um retalho azul
# palha trançada do chapéu
n = 1024; yy, xx = np.mgrid[0:n, 0:n]; u, v = xx // 32, yy // 32; k = (u + v) % 2; g = np.where(k == 0, np.abs((yy % 32) - 16), np.abs((xx % 32) - 16)) / 16; a = (1 - .42 * g ** 2) * (1 + .10 * r.normal(0, 1, (32, 32))[v, u]); a = a[..., None] * np.array([226, 190, 122.]); Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(T + 'palha.png')
# placa da barraca, madeira pintada
im = Image.new('RGB', (1600, 520), (250, 206, 52)); d = ImageDraw.Draw(im); d.rectangle((18, 18, 1581, 501), outline=(22, 92, 58), width=16); texto(d, 800, 205, 'BANANA DA ROÇA', cabe('BANANA DA ROÇA', 'Anton', 1380), (22, 92, 58)); texto(d, 800, 418, 'HRYZ ANIMATION', cabe('HRYZ ANIMATION', 'Anton', 620), (196, 40, 34)); a = np.asarray(im, np.float32) * (1 + .05 * np.repeat(G(r.normal(0, 1, (520, 90)), (40, 0)), 18, 1)[:, :1600, None] * 6 * .5); Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(T + 'barraca.png')
# folha de bananeira: nervura clara e estrias
h, w = 1024, 512; y, x = np.mgrid[0:h, 0:w]; e = np.abs(x / w - .5) * 2; es = np.sin((y + e * 60) / 7.) * .5 + np.sin((y + e * 60) / 2.7) * .25; a = np.array([70, 128, 38.]) * (1 + .13 * es[..., None]) * (1 - .12 * e[..., None]); nv = np.exp(-(e / .035) ** 2)[..., None]; a = a * (1 - nv) + np.array([176, 200, 104.]) * nv; b = np.clip((e - .93) / .07, 0, 1)[..., None] * .7; a = a * (1 - b) + np.array([150, 120, 50.]) * b; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(T + 'folha_ban.png'); print('ok')
# mapa do turista (duas folhas)
for n, sem in (('mapa', 5), ('mapa2', 6)):
    g = np.random.default_rng(sem); im = Image.new('RGB', (840, 1200), (238, 232, 208)); d = ImageDraw.Draw(im)
    for _ in range(9): x, y = g.uniform(0, 840), g.uniform(0, 1200); a = g.uniform(90, 220); d.ellipse((x - a, y - a * .7, x + a, y + a * .7), fill=(186, 214, 160))
    P = [(g.uniform(-50, 890), y) for y in range(-50, 1300, 170)]; d.line(P, fill=(120, 176, 220), width=46, joint='curve')
    for w_, c_ in ((26, (150, 120, 60)), (18, (248, 208, 90))):
        h_ = np.random.default_rng(sem + 40)
        for _ in range(6): a = (h_.uniform(0, 840), -10); b = (h_.uniform(0, 840), 600); c = (h_.uniform(0, 840), 1210); d.line((a, b, c), fill=c_, width=w_, joint='curve')
    d.line((60, 1100, 300, 760, 420, 640, 700, 260), fill=(214, 40, 40), width=16, joint='curve'); d.ellipse((668, 228, 732, 292), fill=(214, 40, 40)); d.rectangle((0, 0, 839, 110), fill=(22, 66, 156)); texto(d, 420, 56, 'HRYZ ANIMATION' if sem == 5 else 'MAPA DA ROÇA', cabe('HRYZ ANIMATION', 'Anton', 620), (255, 255, 255)); im.save(T + n + '.png')
im = Image.new('RGB', (620, 300), (24, 74, 160)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, 611, 291), 26, outline=(250, 250, 250), width=8); texto(d, 310, 110, '27', cabe('27', 'Anton', 300, 170), (255, 255, 255)); texto(d, 310, 240, 'HRYZ ANIMATION', cabe('HRYZ ANIMATION', 'Anton', 460), (255, 220, 70)); im.save(T + 'casa27.png')
