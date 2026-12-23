"""Pinturas do protótipo HRYZ: um atlas por equipe (topo, lado direito, lado esquerdo, barbatana e asa).
Uso: python3 pintar.py <pasta de saída>"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from forma import *
W = 2048; H_TOPO, H_LADO = 820, 492       # 5 m = 2048 px; 2 m = 820 px; 1,2 m = 492 px (escala igual nos três)
Y_TOPO, Y_DIR, Y_ESQ, Y_EXTRA = 0, 820, 1312, 1804; ALT_LADO = 1.2
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
EQUIPES = {   # base, meio, traseira, filete, número
    'hryz':    ('#f4f9ff', '#12a0f5', '#0a2a5e', '#ffd11a', '7'),
    'rubi':    ('#fff4ee', '#e6202e', '#4a0713', '#ffb300', '21'),
    'verde':   ('#f1ffd9', '#17b45a', '#06402a', '#ffe600', '54'),
    'laranja': ('#fff6e0', '#ff7a14', '#33211b', '#27d3ff', '88'),
}
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
def cor(eq, s, x, z, lado):
    b, m, t, f, _ = [hx(c) if c[0] == '#' else c for c in EQUIPES[eq]]
    ax = np.abs(x); d = s + ax * .55 - ((z - .55) * .42 if lado else 0)                                                # faixas diagonais que casam entre topo e lado
    c = np.empty(s.shape + (3,)); c[:] = b
    def pinta(mask, v): c[mask] = v
    pinta(d > 1.18, m); pinta((d > 1.02) & (d < 1.10), m)
    pinta(d > 3.02, f); pinta(d > 3.09, t); pinta((d > 3.22) & (d < 3.30), m)
    pinta((ax < .13) & (s < 1.42), m); pinta((ax < .15) & (ax > .13) & (s < 1.42), f)         # faixa central do bico
    pinta((z < .20) if lado else np.zeros_like(s, bool), hx('#10151d'))                       # saia de carbono
    if lado:
        boca = (s > 2.02) & (s < 2.30 + (z - .3) * .25) & (z > .27) & (z < .50); pinta(boca, hx('#0b0f16'))   # entrada de ar do radiador
        pinta((np.abs(s - 2.36) < .006) & (z > .24) & (z < .66), t * .6); pinta((np.abs(s - 3.02) < .006) & (z > .24) & (z < .66), t * .6)   # porta
        sai = (s > 1.52) & (s < 1.92) & (z > .24) & (z < .47 - (s - 1.5) * .10); pinta(sai, hx('#0b0f16'))      # saída de ar atrás da roda
    else:
        for k in range(5): pinta((np.abs(s - (.80 + k * .085)) < .024) & (np.abs(ax - .795) < .115), hx('#0d121a'))     # grelhas do para-lama
        for k in range(5): pinta((np.abs(s - (3.98 + k * .085)) < .024) & (np.abs(ax - .795) < .125), hx('#0d121a'))
        for k in range(4): pinta((np.abs(s - (3.35 + k * .11)) < .03) & (np.abs(ax - .47) < .09), hx('#0d121a'))
    v = vidro(s, x, z, lado); ref = np.clip(.5 + .5 * np.sin((s * 2.1 + z * 3.2) * 2.2), 0, 1)[..., None]
    moldura = np.zeros_like(v); r = 9
    for dy, dx in ((r, 0), (-r, 0), (0, r), (0, -r)): moldura |= np.roll(np.roll(v, dy, 0), dx, 1)
    pinta(moldura & ~v, hx('#0a0e15')); c[v] = (hx('#16222f') * (1 - ref * .55) + hx('#5b86a8') * ref * .55)[v]
    return c
def texto(im, t, cx, cy, alt, cor, rot=0, borda=None, larg=None):
    f = ImageFont.truetype(F, 200); bb = f.getbbox(t, stroke_width=12 if borda else 0); q = Image.new('RGBA', (bb[2] - bb[0], bb[3] - bb[1]), (0, 0, 0, 0))
    ImageDraw.Draw(q).text((-bb[0], -bb[1]), t, font=f, fill=cor, stroke_width=12 if borda else 0, stroke_fill=borda)
    k = alt / q.height; q = q.resize((int(q.width * k * (larg or 1)), int(alt)), Image.LANCZOS)
    q = q.transform((q.width + int(alt * .22), q.height), Image.AFFINE, (1, .22, -alt * .22, 0, 1, 0), Image.BICUBIC) if rot == 0 else q
    if rot: q = q.rotate(rot, expand=True)
    im.paste(q, (int(cx - q.width / 2), int(cy - q.height / 2)), q)
def pintar(eq, saida, lado_px):
    A = np.zeros((2048, W, 3)); u = (np.arange(W) + .5) / W * L
    s, x = np.meshgrid(u, (np.arange(H_TOPO) + .5) / H_TOPO * 2 - 1); A[Y_TOPO:Y_TOPO + H_TOPO] = cor(eq, s, x, altura(s, x), False)
    for y0, inv in ((Y_DIR, False), (Y_ESQ, True)):
        ss, z = np.meshgrid(u if not inv else L - u, ALT_LADO - (np.arange(H_LADO) + .5) / H_LADO * ALT_LADO)
        # x aproximado da superfície lateral naquela altura (para o vidro da cabine casar)
        xs = np.where(z > .60, .45, meia_largura(ss)); A[y0:y0 + H_LADO] = cor(eq, ss, xs, z, True)
    b, m, t, f, n = EQUIPES[eq]; im = Image.fromarray(np.clip(A, 0, 255).astype('uint8'))
    d = ImageDraw.Draw(im); px = W / L
    for y0, sg in ((Y_DIR, 1), (Y_ESQ, -1)):
        X = lambda s: (s if sg > 0 else L - s) * px; Z = lambda z: y0 + (ALT_LADO - z) / ALT_LADO * H_LADO
        texto(im, 'HRYZ', X(2.70), Z(.375), 78, '#ffffff', borda=t); d.ellipse([X(3.42) - 44, Z(.41) - 44, X(3.42) + 44, Z(.41) + 44], fill='#ffffff'); texto(im, n, X(3.42), Z(.41), 50, '#0a1626')
    yc = Y_TOPO + H_TOPO / 2
    d.ellipse([.93 * px - 74, yc - 74, .93 * px + 74, yc + 74], fill='#ffffff'); texto(im, n, .93 * px, yc, 88, '#0a1626', rot=-90)
    # faixa extra: barbatana (0..1024) e asa (1024..2048), 244 px de altura
    d.rectangle([0, Y_EXTRA, 1024, 2048], fill=m); d.polygon([(560, Y_EXTRA), (1024, Y_EXTRA), (1024, 2048), (470, 2048)], fill=t); d.polygon([(545, Y_EXTRA), (560, Y_EXTRA), (470, 2048), (455, 2048)], fill=f)
    texto(im, 'HRYZ ANIMATION', 512, Y_EXTRA + 62, 56, '#ffffff'); d.rectangle([1024, Y_EXTRA, 2048, 2048], fill=t); d.rectangle([1024, 2020, 2048, 2048], fill=f); texto(im, 'HRYZ ANIMATION', 1536, Y_EXTRA + 104, 76, '#ffffff')
    im.paste(im.crop((1024, Y_EXTRA, 2048, 2048)).rotate(180), (1024, Y_EXTRA))   # asa: marca legível para quem vem atrás (câmera da corrida)
    im.resize((lado_px, lado_px), Image.LANCZOS).save(saida, quality=88, method=6)
if __name__ == '__main__':
    o = sys.argv[1]
    for eq in EQUIPES: pintar(eq, f'{o}/pintura_{eq}.webp', 2048 if eq == 'hryz' else 1024)
