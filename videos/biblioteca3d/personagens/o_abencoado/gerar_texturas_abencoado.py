#!/usr/bin/env python3
"""Gera texturas PBR 2K sob medida para o personagem 'O Abençoado' (bordados dourados exatos, olhos âmbar anime, tecidos)."""
import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TEX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
os.makedirs(TEX_DIR, exist_ok=True)
rng = np.random.default_rng(108)


def fbm_2d(h, w, octaves=(4, 8, 16, 32), weights=(0.45, 0.28, 0.17, 0.10)):
    out = np.zeros((h, w), dtype=np.float32)
    for freq, wt in zip(octaves, weights):
        gh, gw = max(2, freq), max(2, int(freq * w / h))
        grid = rng.random((gh, gw), dtype=np.float32)
        im = Image.fromarray((grid * 255).astype(np.uint8)).resize((w, h), Image.Resampling.BICUBIC)
        out += (np.asarray(im, dtype=np.float32) / 255.0) * wt
    return (out - out.min()) / (out.max() - out.min() + 1e-6)


def save_rgb(name, arr):
    Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), 'RGB').save(os.path.join(TEX_DIR, name))


def save_gray(name, arr):
    Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), 'L').save(os.path.join(TEX_DIR, name))


# 1. Tecido preto-carvão nobre (túnica, sobretudo, calça) com trama acetinada fina
def gen_black_cloth():
    h = w = 1024
    n = fbm_2d(h, w, (6, 16, 32, 64), (0.45, 0.25, 0.20, 0.10))
    yy, xx = np.mgrid[0:h, 0:w]
    weave = 0.5 + 0.5 * np.sin((xx + yy) * 1.35) * np.cos((xx - yy) * 0.85)
    base = np.array([0.042, 0.044, 0.050])[None, None, :]
    rgb = base * (0.86 + 0.24 * n[..., None]) * (0.94 + 0.10 * weave[..., None])
    save_rgb('cloth_black.png', rgb)
    save_gray('cloth_black_bump.png', 0.42 + 0.32 * weave + 0.20 * n)


# 2. Tecido branco-marfim nobre (estola, capuz, faixas e painéis) com brilho suave de seda
def gen_ivory_cloth():
    h = w = 1024
    n = fbm_2d(h, w, (6, 16, 32, 64), (0.45, 0.25, 0.20, 0.10))
    yy, xx = np.mgrid[0:h, 0:w]
    weave = 0.5 + 0.5 * np.sin(xx * 1.6) * np.sin(yy * 1.6)
    base = np.array([0.92, 0.90, 0.84])[None, None, :]
    rgb = base * (0.95 + 0.07 * n[..., None]) * (0.97 + 0.04 * weave[..., None])
    save_rgb('cloth_ivory.png', rgb)
    save_gray('cloth_ivory_bump.png', 0.45 + 0.28 * weave + 0.18 * n)


# 3. Textura UV do sobretudo longo (borda dourada + estrelas geométricas nas pontas + fenda traseira!)
def gen_coat_skirt_uv():
    w, h = 2048, 1024  # u = 0..1 ao redor (0 = frente esq, 0.5 = costas centro, 1 = frente dir); v = 0 (baixo/barra) .. 1 (cintura)
    col = Image.new('RGB', (w, h), (14, 15, 19))
    met = Image.new('L', (w, h), 0)
    dr_c = ImageDraw.Draw(col)
    dr_m = ImageDraw.Draw(met)

    gold = (224, 188, 108)
    gold_hi = (246, 218, 146)
    gold_dk = (172, 138, 72)

    def line_g(pts, width=10, c=gold):
        dr_c.line(pts, fill=c, width=width)
        dr_m.line(pts, fill=248, width=width)

    def poly_g(pts, width=8):
        for i in range(len(pts)):
            line_g([pts[i], pts[(i + 1) % len(pts)]], width=width)

    # Em PIL y=0 é topo (v=1 cintura), y=h é baixo (v=0 barra)!
    # Borda dourada dupla ao longo de toda a barra inferior (y perto de h)
    line_g([(0, h - 26), (w, h - 26)], width=24, c=gold)
    line_g([(0, h - 54), (w, h - 54)], width=7, c=gold_hi)
    # Bordas douradas verticais nas aberturas frontais (u=0 e u=1) e na fenda traseira (u=0.5)
    for bx in (24, w - 24):
        line_g([(bx, 0), (bx, h)], width=24, c=gold)
        line_g([(bx + (28 if bx < 100 else -28), 0), (bx + (28 if bx < 100 else -28), h - 42)], width=7, c=gold_hi)

    # Fenda central traseira (u=0.5 -> x=1024) com bico em losango dourado no topo da abertura!
    cx = w // 2
    line_g([(cx - 18, int(h * 0.28)), (cx - 18, h)], width=18, c=gold)
    line_g([(cx + 18, int(h * 0.28)), (cx + 18, h)], width=18, c=gold)
    poly_g([(cx, int(h * 0.14)), (cx + 34, int(h * 0.26)), (cx, int(h * 0.36)), (cx - 34, int(h * 0.26))], width=12)

    # Ornamentos geométricos em estrela/losango nas 4 pontas (frente esq/dir e costas esq/dir!)
    for ox in (150, cx - 185, cx + 185, w - 150):
        yb = h - 44
        # Losango grande + linhas cruzadas afiadas estilo anime-fantasia
        poly_g([(ox, yb - 240), (ox + 72, yb - 95), (ox, yb), (ox - 72, yb - 95)], width=11)
        poly_g([(ox, yb - 175), (ox + 42, yb - 88), (ox, yb - 20), (ox - 42, yb - 88)], width=6)
        line_g([(ox, yb - 270), (ox, yb)], width=7, c=gold_hi)
        line_g([(ox - 82, yb - 95), (ox + 82, yb - 95)], width=6, c=gold_dk)

    # Costuras douradas sutis descendo da cintura nas laterais (u=0.25 e u=0.75)
    for sx in (int(w * 0.24), int(w * 0.76)):
        line_g([(sx, 0), (sx, h - 30)], width=7, c=gold_dk)

    col.save(os.path.join(TEX_DIR, 'coat_skirt_albedo.png'))
    met.save(os.path.join(TEX_DIR, 'coat_skirt_metal.png'))


# 4. Textura UV do painel das costas da túnica/capa (emblema geométrico dourado EXATO da vista COSTAS!)
def gen_back_emblem_uv():
    w, h = 1024, 1024
    col = Image.new('RGB', (w, h), (14, 15, 19))
    met = Image.new('L', (w, h), 0)
    dr_c = ImageDraw.Draw(col)
    dr_m = ImageDraw.Draw(met)
    gold = (228, 192, 112)
    gold_hi = (248, 222, 150)

    def lg(pts, width=10, c=gold):
        dr_c.line(pts, fill=c, width=width)
        dr_m.line(pts, fill=248, width=width)

    def pg(pts, width=10):
        for i in range(len(pts)):
            lg([pts[i], pts[(i + 1) % len(pts)]], width=width)

    cx = w // 2
    # Símbolo superior nas costas (cruz geométrica com 2 losangos laterais logo abaixo do capuz!)
    y1 = 280
    lg([(cx, y1 - 115), (cx, y1 + 120)], width=13, c=gold_hi)
    lg([(cx - 120, y1), (cx + 120, y1)], width=11)
    pg([(cx, y1 - 72), (cx + 60, y1), (cx, y1 + 72), (cx - 60, y1)], width=11)
    pg([(cx - 76, y1 - 32), (cx - 34, y1), (cx - 76, y1 + 32), (cx - 116, y1)], width=8)
    pg([(cx + 76, y1 - 32), (cx + 116, y1), (cx + 76, y1 + 32), (cx + 34, y1)], width=8)

    # Emblema grande na lombar (escudo/losango ornamental vazado dourado!)
    y2 = 640
    pg([(cx, y2 - 175), (cx + 132, y2 - 20), (cx, y2 + 175), (cx - 132, y2 - 20)], width=15)
    pg([(cx, y2 - 115), (cx + 76, y2 - 12), (cx, y2 + 115), (cx - 76, y2 - 12)], width=10)
    lg([(cx, y2 - 200), (cx, y2 + 200)], width=11, c=gold_hi)
    lg([(cx - 152, y2 - 20), (cx + 152, y2 - 20)], width=10)
    # Linhas diagonais laterais saindo para os flancos
    lg([(cx - 245, 75), (cx - 245, 960)], width=13)
    lg([(cx + 245, 75), (cx + 245, 960)], width=13)
    lg([(cx - 245, 815), (cx - 350, 960)], width=13)
    lg([(cx + 245, 815), (cx + 350, 960)], width=13)

    col.save(os.path.join(TEX_DIR, 'back_emblem_albedo.png'))
    met.save(os.path.join(TEX_DIR, 'back_emblem_metal.png'))


# 5. Textura UV dos painéis brancos-marfim e capuz com filigrana dourada nas bordas
def gen_ivory_gold_panel():
    w, h = 1024, 1024
    col = Image.new('RGB', (w, h), (234, 228, 214))
    met = Image.new('L', (w, h), 0)
    dr_c = ImageDraw.Draw(col)
    dr_m = ImageDraw.Draw(met)
    gold = (212, 176, 98)
    gold_soft = (196, 162, 92)

    def lg(pts, width=10, c=gold):
        dr_c.line(pts, fill=c, width=width)
        dr_m.line(pts, fill=240, width=width)

    def pg(pts, width=8):
        for i in range(len(pts)):
            lg([pts[i], pts[(i + 1) % len(pts)]], width=width)

    # Moldura dourada dupla nas bordas
    m = 36
    lg([(m, m), (w - m, m), (w - m, h - m), (m, h - m), (m, m)], width=18, c=gold)
    m2 = 72
    lg([(m2, m2), (w - m2, m2), (w - m2, h - m2), (m2, h - m2), (m2, m2)], width=6, c=gold_soft)
    # Filigrana de estrela/losango perto da ponta inferior (y perto de h)
    cx = w // 2
    yb = h - 180
    pg([(cx, yb - 135), (cx + 95, yb), (cx, yb + 120), (cx - 95, yb)], width=10)
    lg([(cx, yb - 175), (cx, yb + 145)], width=7)
    lg([(cx - 130, yb), (cx + 130, yb)], width=7)
    col.save(os.path.join(TEX_DIR, 'ivory_gold_albedo.png'))
    met.save(os.path.join(TEX_DIR, 'ivory_gold_metal.png'))


# 6. Olhos Anime Âmbar-Dourado brilhantes (1024x1024 — íris grande e olhar sereno marcante!)
def gen_anime_eye_gold():
    sz = 1024
    yy, xx = np.mgrid[0:sz, 0:sz]
    cx, cy = sz * 0.5, sz * 0.50
    rx, ry = sz * 0.40, sz * 0.46
    dx = (xx - cx) / rx
    dy = (yy - cy) / ry
    r = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)

    # Fundo esclera branca limpa com sombra superior suave de cílio
    arr = np.ones((sz, sz, 3), dtype=np.float32) * np.array([0.96, 0.95, 0.94])[None, None, :]
    top_sh = np.clip((0.40 - dy) / 1.15, 0.0, 1.0)
    arr *= (1.0 - 0.18 * (top_sh ** 1.5))[..., None]

    # Íris grande âmbar-dourada intensa (topo castanho-âmbar escuro -> base ouro quente vibrante!)
    m_iris = r <= 1.0
    t_v = np.clip((dy + 0.85) / 1.70, 0.0, 1.0)
    c_top = np.array([0.16, 0.08, 0.02])
    c_mid = np.array([0.76, 0.44, 0.07])
    c_bot = np.array([1.00, 0.78, 0.18])
    iris = np.where(
        t_v[..., None] < 0.48,
        c_top * (1.0 - t_v[..., None] / 0.48) + c_mid * (t_v[..., None] / 0.48),
        c_mid * (1.0 - (t_v[..., None] - 0.48) / 0.52) + c_bot * ((t_v[..., None] - 0.48) / 0.52),
    )
    rays = 0.5 + 0.5 * np.sin(ang * 26.0) * np.cos(ang * 9.0 + 0.5)
    iris *= (0.88 + 0.22 * rays[..., None])
    # Halo luminoso crescente na metade inferior da íris
    crescent = np.exp(-((r - 0.58) / 0.19) ** 2) * np.clip((dy - 0.08) / 0.65, 0.0, 1.0)
    iris = np.clip(iris + np.array([0.32, 0.24, 0.04]) * crescent[..., None], 0.0, 1.0)
    # Anel limbal escuro bem definido
    rim = np.clip((r - 0.80) / 0.20, 0.0, 1.0) ** 1.1
    iris = iris * (1.0 - rim[..., None]) + np.array([0.05, 0.03, 0.02]) * rim[..., None]
    arr[m_iris] = iris[m_iris]

    # Pupila oval preta bem nítida no centro
    m_pup = np.hypot(dx / 0.38, (dy + 0.04) / 0.44) <= 1.0
    arr[m_pup] = np.array([0.03, 0.02, 0.01])

    # Reflexos nítidos estilo anime (ponto principal + brilho secundário)
    hi1 = np.hypot((dx + 0.36) / 0.18, (dy + 0.32) / 0.18) <= 1.0
    hi2 = np.hypot((dx - 0.30) / 0.08, (dy - 0.28) / 0.08) <= 1.0
    arr[hi1] = np.array([1.0, 1.0, 1.0])
    arr[hi2] = np.array([1.0, 0.98, 0.85])

    save_rgb('eye_gold_anime.png', arr)


# 7. Pele anime limpa (bege pêssego quente e luminoso)
def gen_anime_skin():
    h = w = 512
    n = fbm_2d(h, w, (4, 8, 16), (0.5, 0.3, 0.2))
    base = np.array([0.96, 0.80, 0.67])[None, None, :]
    save_rgb('skin_anime.png', base * (0.98 + 0.03 * n[..., None]))


# 8. Cabelo preto grafite com micro-fios sutis (sem ruído áspero!)
def gen_hair_black():
    h = w = 512
    yy, xx = np.mgrid[0:h, 0:w]
    n = fbm_2d(h, w, (4, 8, 16), (0.5, 0.3, 0.2))
    strands = 0.5 + 0.5 * np.sin(xx * 0.38 + n * 5.0)
    base = np.array([0.036, 0.036, 0.042])[None, None, :]
    rgb = base * (0.82 + 0.34 * strands[..., None])
    save_rgb('hair_black.png', rgb)
    save_gray('hair_black_bump.png', 0.4 + 0.35 * strands)


if __name__ == '__main__':
    gen_black_cloth()
    gen_ivory_cloth()
    gen_coat_skirt_uv()
    gen_back_emblem_uv()
    gen_ivory_gold_panel()
    gen_anime_eye_gold()
    gen_anime_skin()
    gen_hair_black()
    print('[OK] Texturas de O Abençoado geradas:', sorted(os.listdir(TEX_DIR)))
