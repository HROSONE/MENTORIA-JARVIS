"""Gera todas as texturas PBR e decalques fiéis à folha de referência do soldado HRYZ."""
import os
import math
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
os.makedirs(OUT, exist_ok=True)


def find_font(size, bold=True):
    candidates = [
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
        '/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf',
        '/usr/share/fonts/truetype/freefont/FreeSansBold.ttf',
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def add_weathering_scuffs(img, seed=42, strength=1.0, scratches=120, smudges=28, dark_nicks=14):
    rng = random.Random(seed)
    w, h = img.size
    overlay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Soft grime smudges
    sm = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sm)
    for _ in range(smudges):
        cx = rng.randint(0, w)
        cy = rng.randint(0, h)
        rx = rng.randint(int(w * 0.03), int(w * 0.14))
        ry = rng.randint(int(h * 0.02), int(h * 0.10))
        alpha = int(rng.randint(10, 26) * strength)
        col = rng.choice([(78, 82, 78, alpha), (95, 92, 84, alpha), (62, 68, 74, alpha)])
        ds.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col)
    sm = sm.filter(ImageFilter.GaussianBlur(radius=max(6, w // 48)))
    overlay = Image.alpha_composite(overlay, sm)
    d = ImageDraw.Draw(overlay)

    # Fine combat scratches
    for _ in range(scratches):
        x0 = rng.randint(0, w)
        y0 = rng.randint(0, h)
        ang = rng.uniform(0, math.tau)
        ln = rng.uniform(w * 0.008, w * 0.055)
        x1 = x0 + math.cos(ang) * ln
        y1 = y0 + math.sin(ang) * ln
        al = int(rng.randint(25, 75) * strength)
        d.line((x0, y0, x1, y1), fill=(52, 56, 62, al), width=rng.choice([1, 1, 2]))

    # Small chip/nick specks
    for _ in range(dark_nicks):
        cx = rng.randint(0, w)
        cy = rng.randint(0, h)
        r = rng.uniform(1.5, 4.5)
        al = int(rng.randint(45, 95) * strength)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(42, 46, 52, al))

    return Image.alpha_composite(img.convert('RGBA'), overlay)


def make_ceramic_white():
    S = 1024
    rng = random.Random(101)
    base = Image.new('RGBA', (S, S), (208, 212, 216, 255))
    px = base.load()
    # Subtle micro-grain
    for y in range(S):
        for x in range(S):
            n = rng.randint(-5, 5)
            px[x, y] = (208 + n, 212 + n, 216 + n, 255)
    base = add_weathering_scuffs(base, seed=105, strength=1.25, scratches=220, smudges=44, dark_nicks=36)
    base.convert('RGB').save(os.path.join(OUT, 'armor_white.png'))

    # Roughness map (mostly 0.42, rougher on smudges/scuffs)
    rough = Image.new('L', (S, S), 108)
    dr = ImageDraw.Draw(rough)
    for _ in range(45):
        cx, cy = rng.randint(0, S), rng.randint(0, S)
        rx, ry = rng.randint(20, 120), rng.randint(20, 120)
        dr.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=rng.randint(120, 165))
    rough = rough.filter(ImageFilter.GaussianBlur(radius=14))
    rough.save(os.path.join(OUT, 'armor_white_rough.png'))

    # Subtle bump map
    bump = Image.new('L', (S, S), 128)
    db = ImageDraw.Draw(bump)
    for _ in range(180):
        x0, y0 = rng.randint(0, S), rng.randint(0, S)
        ang = rng.uniform(0, math.tau)
        ln = rng.uniform(8, 42)
        db.line((x0, y0, x0 + math.cos(ang) * ln, y0 + math.sin(ang) * ln), fill=rng.randint(88, 112), width=1)
    bump = bump.filter(ImageFilter.GaussianBlur(radius=0.8))
    bump.save(os.path.join(OUT, 'armor_white_bump.png'))


def make_cobalt_blue():
    S = 512
    base = Image.new('RGBA', (S, S), (45, 98, 184, 255))
    base = add_weathering_scuffs(base, seed=202, strength=0.65, scratches=60, smudges=16, dark_nicks=10)
    base.convert('RGB').save(os.path.join(OUT, 'armor_blue.png'))


def make_undersuit_ripstop():
    S = 512
    rng = random.Random(303)
    img = Image.new('RGB', (S, S), (34, 38, 43))
    d = ImageDraw.Draw(img)
    bump = Image.new('L', (S, S), 128)
    db = ImageDraw.Draw(bump)
    step = 8
    for i in range(0, S, step):
        d.line((i, 0, i, S), fill=(44, 49, 55), width=1)
        d.line((0, i, S, i), fill=(44, 49, 55), width=1)
        db.line((i, 0, i, S), fill=158, width=1)
        db.line((0, i, S, i), fill=158, width=1)
    # Subtle diagonal ballistic weave + fabric folds
    for _ in range(30):
        y = rng.randint(0, S)
        c = rng.randint(26, 46)
        d.line((0, y, S, y + rng.randint(-12, 12)), fill=(c, c + 2, c + 4), width=rng.randint(2, 5))
    img = img.filter(ImageFilter.GaussianBlur(radius=0.5))
    img.save(os.path.join(OUT, 'undersuit_albedo.png'))
    bump.save(os.path.join(OUT, 'undersuit_bump.png'))


def make_canvas_brown():
    S = 512
    rng = random.Random(404)
    img = Image.new('RGB', (S, S), (96, 82, 62))
    d = ImageDraw.Draw(img)
    bump = Image.new('L', (S, S), 128)
    db = ImageDraw.Draw(bump)
    for i in range(0, S, 4):
        v = rng.randint(-6, 6)
        d.line((i, 0, i, S), fill=(96 + v, 82 + v, 62 + v), width=1)
        d.line((0, i, S, i), fill=(90 + v, 76 + v, 57 + v), width=1)
        db.line((i, 0, i, S), fill=138 + v, width=1)
        db.line((0, i, S, i), fill=118 + v, width=1)
    # Slight darker edge grime
    img = add_weathering_scuffs(img, seed=409, strength=0.55, scratches=35, smudges=18, dark_nicks=6).convert('RGB')
    img.save(os.path.join(OUT, 'canvas_brown.png'))
    bump.save(os.path.join(OUT, 'canvas_brown_bump.png'))


def make_hryz_chest_decal():
    """Decalque transparente com HRYZ em azul-marinho/grafite escuro + leve desgaste."""
    W, H = 1024, 384
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    font = find_font(215, bold=True)
    text = 'HRYZ'
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (W - tw) // 2 - bbox[0]
    ty = (H - th) // 2 - bbox[1]
    # Dark slate-navy matching reference chest typography
    d.text((tx, ty), text, font=font, fill=(36, 52, 74, 245))

    # Add subtle paint chips on letters
    rng = random.Random(505)
    for _ in range(32):
        x0 = rng.randint(int(W * 0.12), int(W * 0.88))
        y0 = rng.randint(int(H * 0.18), int(H * 0.82))
        ln = rng.randint(4, 18)
        ang = rng.uniform(0, math.tau)
        d.line((x0, y0, x0 + math.cos(ang) * ln, y0 + math.sin(ang) * ln), fill=(220, 224, 228, 120), width=2)
    img.save(os.path.join(OUT, 'decal_hryz_chest.png'))


def make_hryz_back_decal():
    """Decalque transparente HRYZ para o centro da mochila."""
    W, H = 768, 256
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    font = find_font(148, bold=True)
    text = 'HRYZ'
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((W - tw) // 2 - bbox[0], (H - th) // 2 - bbox[1]), text, font=font, fill=(42, 54, 70, 235))
    img.save(os.path.join(OUT, 'decal_hryz_back.png'))


def make_shoulder_pauldron_tex():
    """Textura completa da ombreira (lado de fora): branco gasto + faixa azul vertical central + friso azul na borda + emblema circular + HRYZ."""
    W, H = 1024, 1024
    img = Image.new('RGBA', (W, H), (214, 219, 224, 255))
    d = ImageDraw.Draw(img)

    # Central vertical cobalt blue stripe (centered on outer face, like SIDE view!)
    bx0, bx1 = int(W * 0.36), int(W * 0.64)
    d.rectangle((bx0, 0, bx1, H), fill=(42, 94, 180, 255))
    # Subtle cobalt blue trim along lower-front & lower-back outer corners (visible in FRONT/BACK views!)
    d.polygon([(0, 0), (int(W * 0.08), 0), (int(W * 0.05), H), (0, H)], fill=(42, 94, 180, 255))
    d.polygon([(int(W * 0.92), 0), (W, 0), (W, H), (int(W * 0.95), H)], fill=(42, 94, 180, 255))

    # Subtle dark panel outline around the central blue stripe
    d.line((bx0, 0, bx0, H), fill=(44, 52, 64, 185), width=5)
    d.line((bx1, 0, bx1, H), fill=(44, 52, 64, 185), width=5)
    # Subtle lower rim dark panel line
    d.rectangle((0, int(H * 0.89), W, int(H * 0.915)), fill=(48, 54, 62, 175))

    # Circular HRYZ emblem in the middle-upper section of the blue stripe
    cx, cy = W // 2, int(H * 0.40)
    r_out = int(W * 0.125)
    d.ellipse((cx - r_out, cy - r_out, cx + r_out, cy + r_out), fill=(64, 132, 214, 255), outline=(238, 242, 247, 255), width=13)
    # Stylized Y/shield icon inside the circle (matches side reference)
    poly = [
        (cx - 54, cy - 30),
        (cx + 54, cy - 30),
        (cx + 15, cy + 12),
        (cx + 12, cy + 58),
        (cx - 12, cy + 58),
        (cx - 15, cy + 12),
    ]
    d.polygon(poly, fill=(242, 246, 250, 255))

    # Crisp HRYZ text band interrupting the blue stripe directly below emblem
    d.rectangle((int(W * 0.27), int(H * 0.56), int(W * 0.73), int(H * 0.70)), fill=(216, 221, 226, 255))
    font = find_font(106, bold=True)
    text = 'HRYZ'
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text((cx - tw // 2 - bbox[0], int(H * 0.63) - th // 2 - bbox[1]), text, font=font, fill=(38, 86, 168, 255))

    # Small battle impact scuff mark on front-upper white quadrant (like reference FRONT view!)
    d.ellipse((int(W * 0.75), int(H * 0.43), int(W * 0.80), int(H * 0.48)), fill=(42, 46, 52, 235))
    d.ellipse((int(W * 0.20), int(H * 0.43), int(W * 0.25), int(H * 0.48)), fill=(42, 46, 52, 235))
    img = add_weathering_scuffs(img, seed=606, strength=1.2, scratches=150, smudges=32, dark_nicks=24)
    img.convert('RGB').save(os.path.join(OUT, 'pauldron_side_hryz.png'))


def make_visor_tex():
    """Gradiente metálico azul-safira/ciano profundo para a viseira do capacete."""
    W, H = 512, 256
    img = Image.new('RGB', (W, H), (14, 58, 112))
    px = img.load()
    for y in range(H):
        v = y / (H - 1)
        for x in range(W):
            u = (x / (W - 1)) * 2.0 - 1.0  # -1..1
            edge = min(1.0, abs(u) ** 1.6)
            band = math.exp(-((v - 0.34) * 3.8) ** 2) * (1.0 - 0.55 * edge)
            bot_dark = max(0.0, (v - 0.65) / 0.35)
            r = int(max(4, min(255, 10 + 95 * band - 10 * edge - 8 * bot_dark)))
            g = int(max(22, min(255, 76 + 148 * band - 42 * edge - 32 * bot_dark)))
            b = int(max(48, min(255, 148 + 102 * band - 58 * edge - 45 * bot_dark)))
            px[x, y] = (r, g, b)
    img.save(os.path.join(OUT, 'visor_cyan.png'))


if __name__ == '__main__':
    make_ceramic_white()
    make_cobalt_blue()
    make_undersuit_ripstop()
    make_canvas_brown()
    make_hryz_chest_decal()
    make_hryz_back_decal()
    make_shoulder_pauldron_tex()
    make_visor_tex()
    print('Texturas geradas em', OUT)
