#!/usr/bin/env python3
"""EDIÇÃO de "7 dias sem dormir": junta os quadros das cenas (1280x720), amplia para 1920x1080 e põe títulos, selos, bateria de energia e efeitos.
uso: $S/cvenv/bin/python edita.py foto <saida.jpg> t1,t2,...            folha para conferir (tempo do filme em segundos)
     $S/cvenv/bin/python edita.py filme <saida.mp4> [de_s ate_s]        vídeo sem som (x264), um pedaço por processo
FILME = pasta com as cenas prontas; PREV = pasta das prévias k_<cena> (só no modo foto, para cena que ainda não saiu)."""
import json, os, re, sys, math, glob, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)) + '/'; S = os.environ.get('S', '/tmp/claude-0/s/667494073717/scratchpad') + '/'; FILME = os.environ.get('FILME', S + 'filme/'); PREV = S + 'hib/'
W, H, FPS = 1920, 1080, 24
L = json.load(open(AQ + 'linha.json')); CENAS = L['cenas']; C = {c['id']: c for c in CENAS}; PAL = json.load(open(AQ + 'palavras.json'))['P']; VID = json.load(open(AQ + 'edicao_vidros.json')); TOTAL = round(L['fim'] * FPS)
for i, c in enumerate(CENAS): c['f0'] = round(c['t0'] * FPS); c['f1'] = round(c['t1'] * FPS); c['pal'] = [(re.sub(r'[^\w,%º-]', '', w[0]).lower().strip(','), w[1] - c['v0']) for w in PAL if c['v0'] - .01 <= w[1] < c['v1']]
FONT = AQ + '../biblioteca3d/fontes/'; F = functools.lru_cache(None)(lambda n, t: ImageFont.truetype(FONT + n + '.ttf', t))
CREME, VERM, CINZA = (244, 238, 226), (222, 44, 32), (196, 190, 180)
cl = lambda x, a=0., b=1.: max(a, min(b, x)); sai = lambda x: 1 - (1 - cl(x)) ** 4; suave = lambda x: (lambda k: k * k * (3 - 2 * k))(cl(x))
def quando(cena, pal, n=0):
    """segundo (dentro da cena) em que a palavra é dita"""
    r = [t for w, t in C[cena]['pal'] if w.startswith(pal.lower())]
    if len(r) <= n: raise SystemExit(f'palavra "{pal}" não achada em {cena}: {[w for w, _ in C[cena]["pal"]]}')
    return r[n]
# ------------------------------------------------------------------ quadros
PASTA = {'b2': ['b2a', 'b2b', 'b2c', 'b2d', 'b2e', 'b2f'], 'h8': ['h8a', 'h8b'], 'i9': ['i9a', 'i9b'], 'd1': ['teste']}; CORTES = {'b2': [18, 17, 25, 62, 62, 63], 'h8': [98, None], 'i9': [175, 73]}
FALTAM = set()
@functools.lru_cache(8)
def quadro(pasta, f):
    a = f'{FILME}{pasta}/f{f:05d}.jpg'
    if not os.path.exists(a):
        g = [x for x in glob.glob(f'{FILME}{pasta}/f*.jpg') + glob.glob(f'{PREV}k_{pasta}/f0*.jpg') if re.search(r'f\d{5}\.jpg$', x)]; FALTAM.add(pasta)
        if not g: return np.zeros((H, W, 3), np.uint8)
        a = min(g, key=lambda x: abs(int(x[-9:-4]) - f))
        if abs(int(a[-9:-4]) - f) <= 2 and pasta in os.listdir(FILME): FALTAM.discard(pasta)
    im = cv2.imread(a); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(im, (0, 0), 1.5); return cv2.addWeighted(im, 1.38, b, -.38, 0)
def base(c, k):
    i = c['id']
    if i in ('a1', 'a2'): return quadro('abertura', k + (0 if i == 'a1' else c['f0']))
    if i in CORTES:
        for p, n in zip(PASTA[i], CORTES[i]):
            if n is None or k < n: return quadro(p, k)
            k -= n
        return quadro(p, n - 1)
    return quadro(PASTA.get(i, [i])[0], k)
# ------------------------------------------------------------------ texto (RGBA guardado) e colagem
@functools.lru_cache(400)
def letra(txt, fonte, tam, cor=CREME, esp=0, sombra=True):
    """texto liso; esp = espaço entre letras; sombra macia só para ler em fundo claro (sem contorno nem brilho)"""
    f = F(fonte, tam); xs, x = [], 0
    for ch in txt: xs.append(x); x += f.getlength(ch) + esp
    m = 26; a, d = f.getmetrics(); w, h = int(x) + 2 * m, a + d + 2 * m; al = Image.new('L', (w, h)); dr = ImageDraw.Draw(al)
    if esp: [dr.text((m + xx, m), ch, font=f, fill=255) for ch, xx in zip(txt, xs)]
    else: dr.text((m, m), txt, font=f, fill=255)
    al = np.asarray(al, np.float32) / 255; o = np.zeros((h, w, 4), np.float32); o[..., :3] = cor[::-1]
    if sombra: s = np.clip(cv2.GaussianBlur(al, (0, 0), 7) * .75, 0, 1); A = al + s * (1 - al); o[..., :3] *= (al / np.maximum(A, 1e-4))[..., None]; o[..., 3] = A
    else: o[..., 3] = al
    return o
def cola(im, o, x, y, a=1., y0=None, y1=None):
    """cola RGBA em (x,y) do canto do texto (sem a margem de 26); y0/y1 = janela de revelação"""
    x = int(round(x - 26)); y = int(round(y - 26)); h, w = o.shape[:2]; X0, Y0, X1, Y1 = max(0, x), max(0, y, int(y0) if y0 is not None else 0), min(W, x + w), min(H, y + h, int(y1) if y1 is not None else H)
    if X1 <= X0 or Y1 <= Y0 or a <= 0: return
    p = o[Y0 - y:Y1 - y, X0 - x:X1 - x]; k = p[..., 3:] * a; r = im[Y0:Y1, X0:X1]; r[:] = (r * (1 - k) + p[..., :3] * k + .5).astype(np.uint8)
def larg(txt, fonte, tam, esp=0): return sum(F(fonte, tam).getlength(c) + esp for c in txt) if esp else F(fonte, tam).getlength(txt)
def ret(im, x0, y0, x1, y1, cor, a=1.):
    x0, y0, x1, y1 = [int(round(v)) for v in (max(0, x0), max(0, y0), min(W, x1), min(H, y1))]
    if x1 > x0 and y1 > y0 and a > 0: r = im[y0:y1, x0:x1]; r[:] = (r * (1 - a) + np.array(cor[::-1], np.float32) * a + .5).astype(np.uint8)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
SOMBRAS = {'be': np.clip(1.15 - np.hypot(XX / 1250, (H - YY) / 560), 0, 1), 'bd': np.clip(1.15 - np.hypot((W - XX) / 1250, (H - YY) / 560), 0, 1), 'td': np.clip(1.15 - np.hypot((W - XX) / 1250, YY / 620), 0, 1), 'c': np.full((H, W), .75, np.float32), 'te': np.clip(1.15 - np.hypot(XX / 1250, YY / 620), 0, 1), 'd': np.clip(1.2 - (W - XX) / 1100, 0, 1), 'e': np.clip(1.2 - XX / 1100, 0, 1)}
def escurece(im, pos, a):
    if a > 0: im[:] = (im * (1 - SOMBRAS[pos][..., None] * a)).astype(np.uint8)
# ------------------------------------------------------------------ títulos: linha que sobe de trás de uma régua vermelha; a fonte é batida à máquina
ENT, SAIDA = .34, .20
def titulo(im, t, d, pos, linhas, sub='', tam=150, forca=.62):
    e = sai(t / ENT); s = 1 - cl((t - d + SAIDA) / SAIDA); escurece(im, pos, forca * cl(t / .2) * s); L_ = linhas.split('|'); alt = tam * 1.06; h = len(L_) * alt + (58 if sub else 0) + 20
    y = {'b': H - 96 - h, 't': 170, 'c': H / 2 - h / 2, 'd': H / 2 - h / 2, 'e': H / 2 - h / 2}[pos[0]]; lm = max(larg(l, 'Anton', tam) for l in L_); lm = max(lm, larg(sub, 'SpecialElite', 38) if sub else 0); x = {'e': 118, 'd': W - 118 - lm}[pos[-1]] if pos != 'c' else W / 2 - lm / 2
    ret(im, x - 30, y + 10, x - 20, y + 10 + (h - 20) * sai(t / .28), VERM, s)
    for i, l in enumerate(L_):
        k = sai((t - .05 - .07 * i) / ENT); y1 = y + i * alt; cola(im, letra(l, 'Anton', tam), x, y1 - tam * .22 + (1 - k) * alt * 1.05, s, y1 - 20, y1 + alt + 14)
    if sub: n = int(cl((t - .32) * 34, 0, len(sub))); n and cola(im, letra(sub[:n], 'SpecialElite', 38), x + 2, y + len(L_) * alt + 10, s)
def cartao_dia(im, t, d, n):
    """abertura do dia: número enorme e a fita das 168 horas andando"""
    s = 1 - cl((t - d + .28) / .28); escurece(im, 'e', .78 * cl(t / .16) * s); k = sai(t / .42); x, y = 118, 250
    cola(im, letra('DIA', 'BarlowCondensed-Bold', 92, CREME, 26), x + 6, y - 92, s * cl(t / .15)); cola(im, letra(str(n), 'Anton', 560), x - 4, y - 118 + (1 - k) * 600, s, y - 40, y + 560)
    h = f'DE {24 * (n - 1)} A {24 * n} HORAS' if n > 1 else 'AS PRIMEIRAS 24 HORAS'; q = int(cl((t - .35) * 30, 0, len(h))); q and cola(im, letra(h[:q], 'SpecialElite', 46), x + 4, y + 560, s)
    x0, y0, w = x + 4, y + 650, 98
    for i in range(7):
        ret(im, x0 + i * w, y0, x0 + (i + 1) * w - 8, y0 + 12, (255, 255, 255), .22 * s); c = cl((n - 1 + sai((t - .3) / .8)) - i) if i == n - 1 else float(i < n - 1); ret(im, x0 + i * w, y0, x0 + i * w + (w - 8) * c, y0 + 12, VERM if i == n - 1 else CREME, s)
def nota(im, t, d, txt, x, y, tam=38, cor=CREME, centro=False):
    s = 1 - cl((t - d + SAIDA) / SAIDA); n = int(cl(t * 34, 0, len(txt))); x -= larg(txt, 'SpecialElite', tam) / 2 if centro else 0; n and cola(im, letra(txt[:n], 'SpecialElite', tam, cor), x, y, s)
def grande(im, t, d, txt, x, y, tam, cor=CREME, fonte='Anton'):
    k = sai(t / .22); s = 1 - cl((t - d + .15) / .15); o = letra(txt, fonte, tam, cor); z = 1.35 - .35 * k; o = cv2.resize(o, None, fx=z, fy=z, interpolation=cv2.INTER_LINEAR) if z > 1.004 else o; cola(im, o, x - o.shape[1] / 2 + 26, y - o.shape[0] / 2 + 26, k * s)
# (cena, começo [segundo ou palavra], duração, posição, linhas, linha de baixo, tamanho)
T = [('a1', .25, 2.5, 'be', '7 DIAS SEM DORMIR', '', 132), ('a3', 'fazia', 2.2, 'bd', '168 HORAS', 'acordado, num laboratório', 160), ('a5', 'henrizinho', 2.0, 'be', 'HENRIZINHO', 'o da simulação', 150), ('a7', 'perigoso', 1.35, 'be', 'É PERIGOSO', '', 150), ('a8', 'parou', 2.0, 'bd', 'RECORDE|ENCERRADO', 'Guinness World Records', 120),
 ('b3', '17', 1.6, 'be', '17 HORAS', 'acordado', 150), ('b4', '0', 1.9, 'be', '0,05%', 'de álcool no sangue: a comparação do NIOSH (EUA)', 210), ('b5', 'comparação', 2.6, 'be', '0,10%', '24 horas acordado', 210), ('b7', .3, 0, 'be', '', '', 1),
 ('c2', 'randy', 2.6, 'bd', 'RANDY GARDNER', '17 anos, dezembro de 1963', 128), ('c4', 'publicou', 2.4, 'be', 'DIA APÓS DIA', 'John Ross, Marinha dos EUA, 1965', 120), ('c11', 'microssono', 2.6, 'be', 'MICROSSONO', 'o cérebro dorme por alguns segundos', 160),
 ('d2', 'dificuldade', 1.8, 'be', 'TRAVA-LÍNGUA', '', 140), ('d5', '21', 2.8, 'be', '21 ESTUDOS', 'revisão de Waters e colegas, 2018', 150),
 ('f2', 'ganhado', 1.8, 'be', 'SEGUNDO FÔLEGO', 'Kales e colegas, 1970', 128), ('f5', 'ponto', 2.6, 'bd', 'PONTO|DE VIRADA', '', 150),
 ('g1', '8', 2.4, 'bd', 'SÓ 8 PESSOAS', 'passaram do quinto dia', 140), ('g6', 'neurônios', 2.4, 'bd', 'NEURÔNIOS|DESLIGANDO', 'estudo com ratos, 2011', 120), ('g8', .5, 2.2, 'be', 'DORMINDO|AOS PEDAÇOS', '', 120),
 ('h3', '168', 2.4, 'be', 'HORA 168', 'sete dias acordado', 170), ('h6', 'dispara', 1.3, 'be', '160', 'batimentos por minuto', 230), ('h8', 'terror', 2.2, 'be', 'TERROR NOTURNO', '', 130),
 ('i1', 'achou', 2.4, 'be', 'NENHUM|ESTUDO', 'com gente prova o dia exato', 120), ('i3', 'ratos', 2.0, 'bd', '32 DIAS', 'o máximo, em ratos (1989)', 160), ('i6', 'insônia', 2.2, 'be', 'INSÔNIA', 'décadas depois', 170), ('i8', 'procura', 2.0, 'be', 'PROCURE|UM MÉDICO', '', 130)]
T = [(c, q if isinstance(q, (int, float)) else max(0, quando(c, q) - .08), *r) for c, q, *r in T if r[0] > 0]
T = [(c, q, min(d, (C[c]['f1'] - C[c]['f0']) / FPS - q), *r) for c, q, d, *r in T]
DIAS = {'b1': 1, 'c1': 2, 'd1': 3, 'e1': 4, 'f1': 5, 'g1': 6, 'h1': 7}
# ------------------------------------------------------------------ selo (o que é simulação, o que é estudo) e bateria
IMAG = {'a1', 'a2', 'd6', 'd9', 'e5', 'e6', 'f8', 'f9', 'h2', 'h10', 'h11'}; ESTUDO = set('a3 a4 f2 h3 h4 h5 h6 h7 h8 h9'.split()); DADO = set('a8 b4 b5 c8 d5 d7 d8 f5 g1 g5 g6 g7 g8 i1 i2 i3'.split()); RANDY = set('c2 c3 c4 c5 e1 e2 e3 e4 f3 f7 g2 g3 i4 i5 i6'.split()); SEM = {'a7', 'i8', 'i9', 'a10', 'f6'}
def selo(i): return None if i in SEM else ('IMAGINAÇÃO DA SIMULAÇÃO', VERM) if i in IMAG else ('CASO REAL · RECONSTITUIÇÃO', CREME) if i in RANDY else ('ESTUDO REAL · RECONSTITUIÇÃO', CREME) if i in ESTUDO else ('DADO DE FONTE REAL', CREME) if i in DADO else ('SIMULAÇÃO', (96, 176, 236))
ENERG = [(C['a11']['t0'], 100), (C['b1']['t0'], 100), (C['c1']['t0'], 90), (C['d1']['t0'], 70), (C['e1']['t0'], 50), (C['f1']['t0'], 35), (C['f1']['t0'] + 3, 45), (C['f5']['t0'], 45), (C['g1']['t0'], 25), (C['h1']['t0'], 12), (C['h2']['t0'], 1), (C['h11']['t1'], 1), (C['i7']['t0'], 1), (C['i7']['t1'], 100), (C['i9']['t1'], 100)]
def energia(t): return float(np.interp(t, [a for a, _ in ENERG], [b for _, b in ENERG]))
TOPO = (1 - .42 * np.linspace(1, 0, 150, dtype=np.float32) ** 1.2)[:, None, None]
def painel(im, t, c, k):
    """canto de cima: dia e selo à esquerda; bateria à direita só quando o Henrizinho está em cena"""
    i = c['id']; n = next((DIAS[x['id']] for x in reversed(CENAS[:CENAS.index(c) + 1]) if x['id'] in DIAS), 0) if i[0] in 'bcdefgh' else 0; x = 64
    if i in DIAS and k / FPS < 2.5: n = 0
    im[:150] = (im[:150] * TOPO).astype(np.uint8)
    if n: cola(im, letra(f'DIA {n}', 'Anton', 46), x, 44); cola(im, letra('/7', 'BarlowCondensed-Medium', 40, CINZA), x + larg(f'DIA {n}', 'Anton', 46) + 6, 58); x += larg(f'DIA {n}', 'Anton', 46) + 66
    s = selo(i)
    if s and not (i in DIAS and k / FPS < 2.5): a = cl(k / FPS / .2) if (CENAS.index(c) == 0 or selo(CENAS[CENAS.index(c) - 1]['id']) != s) else 1.; ret(im, x, 62, x + 14, 90, s[1], a); cola(im, letra(s[0], 'BarlowCondensed-Bold', 32, CREME, 3), x + 28, 55, a * .92)
    if s and s[1] != CREME and t >= C['a11']['t0'] and i not in ('c9', 'c10', 'c12', 'e6'):
        e = energia(t); p = e <= 12 and (t * 2.2) % 1 > .55 or i in ('f4',) and (t * 3) % 1 > .7; X, Y, w, h = W - 64 - 150, 56, 150, 38; cor = CREME if e > 40 else (240, 170, 60) if e > 20 else VERM
        for a in ((X, Y, X + w, Y + 3), (X, Y + h - 3, X + w, Y + h), (X, Y, X + 3, Y + h), (X + w - 3, Y, X + w, Y + h), (X + w + 3, Y + 12, X + w + 9, Y + h - 12)): ret(im, *a, CREME, .9)
        ret(im, X + 3, Y + 3, X + w - 3, Y + h - 3, (10, 10, 12), .35); p or ret(im, X + 8, Y + 8, X + 8 + (w - 16) * max(.03, e / 100), Y + h - 8, cor); tx = f'{e:.0f}%'; cola(im, letra(tx, 'BarlowCondensed-Bold', 38), X - 18 - larg(tx, 'BarlowCondensed-Bold', 38), Y - 5)
# ------------------------------------------------------------------ efeitos por cena
def dobra(im, d, a=.5):
    M = lambda x, y: cv2.warpAffine(im, np.float32([[1, 0, x], [0, 1, y]]), (W, H), borderMode=cv2.BORDER_REPLICATE); return cv2.addWeighted(M(-d, d * .12), 1 - a, M(d, -d * .12), a, 0)
def zoom(im, z, cx=.5, cy=.5): M = np.float32([[z, 0, W * cx * (1 - z)], [0, z, H * cy * (1 - z)]]); return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def rebobina(im, k, a):
    r = np.random.default_rng(k); o = im.copy()
    for _ in range(5): y = int(r.integers(0, H - 60)); h = int(r.integers(8, 60)); o[y:y + h] = np.roll(o[y:y + h], int(r.integers(-90, 90) * a), 1)
    y = int((k * 47) % (H + 160)) - 80; ya, yb = max(0, y), min(H, y + 70)
    if yb > ya: o[ya:yb] = np.clip(o[ya:yb] * .7 + r.integers(0, 150, (yb - ya, W, 1)) * a, 0, 255).astype(np.uint8)
    return cv2.addWeighted(im, 1 - a, o, a, 0)
def derrete(im, t):
    """a legenda da fala dele escorre"""
    q = t - 2.9
    if q < 0: return
    tx = 'eu tô ótim... ótiiimmmo'; n = int(cl(q * 18, 0, len(tx))); o = letra(tx[:n], 'SpecialElite', 74); h, w = o.shape[:2]; m = suave((q - .45) / 1.0); E_ = 170; b = np.zeros((h + E_, w, 4), np.float32); g = .5 + .5 * np.sin(np.arange(w) * .035 + 1) * np.sin(np.arange(w) * .0131 + 2); mx, my = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h + E_, dtype=np.float32)); my = my / (1 + m * 1.5 * g[None].astype(np.float32)) ; b = cv2.remap(o, mx, my.astype(np.float32), cv2.INTER_LINEAR, borderValue=0); escurece(im, 'c', .0); cola(im, b, W / 2 - larg(tx, 'SpecialElite', 74) / 2, 850, 1 - .3 * m)
def efeito(im, c, k, t):
    i = c['id']; s = k / FPS; n = c['f1'] - c['f0']
    if i == 'a5':
        fim = 1.75
        if s < fim: im = rebobina(im, k, .85 * (1 - suave((s - 1.2) / .55)))
    if i == 'c5': d = 34 * (1 - suave((s - 4.6) / 1.0)) * (.75 + .25 * math.sin(s * 1.7)); im = dobra(im, d, .5) if d > .8 else im
    if i == 'b5': im = dobra(im, 6 + 26 * suave(s / 2.2) * (.8 + .2 * math.sin(s * 1.3)), .46)
    if i == 'b4': im = dobra(im, 12 * math.sin(math.pi * cl((s - 1.2) / 1.6)), .4) if 1.2 < s < 2.8 else im
    if i == 'e3':
        A = quadro('e1', 150 + min(k, 97)); B = quadro('e2', min(174, 40 + int(k * .62))); al = suave((s - 2.6) / .3) * (1 - suave((s - 5.7) / .3)); de = max(suave((s - 5.75) / .3), suave((s - 1.2) / .3) * (1 - suave((s - 2.6) / .3))); im = im.copy(); m = W // 2
        im[:, :m] = np.clip(A[:, 700:700 + m].astype(np.float32) * (1.25 - .85 * de), 0, 255).astype(np.uint8); im[:, m:] = np.clip(B[:, 560:560 + m].astype(np.float32) * (1.45 - 1.0 * al), 0, 255).astype(np.uint8); ret(im, m - 4, 0, m + 4, H, CREME)
        for x, tt, su, q in ((0, 'ALUCINAÇÃO', 'ver ou ouvir o que não existe', 2.75), (m, 'DELÍRIO', 'acreditar no que não é real', 1.8)):
            if s > q: ret(im, x + (0 if x == 0 else 4), 770, x + m - 4, 1010, (8, 8, 10), .55 * cl((s - q) / .2)); kk = sai((s - q) / ENT); cola(im, letra(tt, 'Anton', 128), x + m / 2 - larg(tt, 'Anton', 128) / 2, 755 + (1 - kk) * 140, 1, 760, 930); z = 5.9 if x else q; nota(im, s - z - .3, 99, su, x + m / 2, 936, 38, centro=True) if s > z + .3 else None
    if i == 'f8' and k >= 157:                                                          # o reflexo no vidro continua olhando para trás
        r = quadro('f8r', k)[:, ::-1].astype(np.float32); m = np.zeros((H, W), np.uint8); [cv2.fillConvexPoly(m, np.int32([[x * W, y * H] for x, y in P]), 255) for P in VID[str(min(k, 251))]]; a = (cv2.GaussianBlur(m, (0, 0), 1.2).astype(np.float32) / 255 * .62 * suave((k - 157) / 6))[..., None]; b = im.astype(np.float32); so = np.clip((b[..., 0] - b[..., 2] + 6) / 10, 0, 1) * np.clip((165 - b.max(-1)) / 30, 0, 1); so = cv2.GaussianBlur(cv2.morphologyEx(so, cv2.MORPH_OPEN, np.ones((9, 9))), (0, 0), 1.5); a = a * so[..., None]; im = (255 - (255 - b) * (255 - r * a) / 255).astype(np.uint8)
    if i == 'd6' or i == 'd5': pass
    if i == 'c9' and s > 1.75: im = np.zeros_like(im)
    if i == 'c10' and k < 3: im = np.zeros_like(im)
    if i == 'c12' and k >= n - 9: im = np.zeros_like(im)
    if i in DIAS and k < 6: im = zoom(im, 1 + .16 * (1 - sai(k / 6)))                    # entrada de cada dia: soco curto de lente
    if i == 'i9' and k >= n - 14: im = (im * (1 - (k - n + 14) / 13)).astype(np.uint8)
    return im
def por_cima(im, c, k, t):
    i = c['id']; s = k / FPS
    if i == 'g3':
        for a, b, x, y in ((.7, 85 / 24, 1360, 760), (4.1, 151 / 24, 480, 820), (6.7, 192 / 24, 520, 560)):
            if a < s < b: grande(im, s - a, b - a, '???', x, y, 190)
    if i == 'c8':
        for q, x, tt in ((4.4, 1230, 'DORMIU'), (7.5, 1577, '35 H SEM DORMIR')):
            if s > q: nota(im, s - q, 99, tt, x, 1022, 34, centro=True)
        if s > 7.9: nota(im, s - 7.9, 99, 'Universidade de Berkeley, 2007', 118, 1022, 30, CINZA)
    if i == 'i4' and s > 2.3: e = suave((s - 2.3) / 2.2) * 885; d = c['f1'] - c['f0']; titulo(im, s - 2.3, d / FPS - 2.3, 'bd', f'{int(e // 60)} H {int(e % 60):02d}', 'de sono seguido', 190)
    if i == 'h1': derrete(im, s)
    for cc, q, d, p, l, su, tam in T:
        if cc == i and q <= s < q + d: titulo(im, s - q, d, p, l, su, tam)
    if i in DIAS and s < 2.6: cartao_dia(im, s, 2.6, DIAS[i])
def desenha(f):
    t = f / FPS; c = next(c for c in CENAS if c['f0'] <= f < c['f1']); k = f - c['f0']; im = np.zeros((H, W, 3), np.uint8) if c['id'] == 'e3' else base(c, k); im = efeito(im, c, k, t).copy(); preto = c['id'] == 'c9' and k / FPS > 1.75 or c['id'] == 'c12' and k >= c['f1'] - c['f0'] - 9
    if not preto: painel(im, t, c, k); por_cima(im, c, k, t)
    return im
if __name__ == '__main__':
    m, out = sys.argv[1:3]; cv2.setNumThreads(1)
    if m == 'foto':
        fs = [min(TOTAL - 1, round(float(x) * FPS)) if not x[0].isalpha() else C[x.split('+')[0]]['f0'] + round(float((x.split('+') + ['1'])[1]) * FPS) for x in sys.argv[3].split(',')]; n = int(sys.argv[4]) if len(sys.argv) > 4 else 3; w, h = 1920 // n, 1080 // n; o = np.zeros((h * ((len(fs) + n - 1) // n), 1920, 3), np.uint8)
        for j, f in enumerate(fs): o[j // n * h:(j // n + 1) * h, j % n * w:(j % n + 1) * w] = cv2.resize(desenha(f), (w, h), interpolation=cv2.INTER_AREA)
        cv2.imwrite(out, o, [cv2.IMWRITE_JPEG_QUALITY, 88])
    else:
        a, b = (round(float(sys.argv[3]) * FPS), min(TOTAL, round(float(sys.argv[4]) * FPS))) if len(sys.argv) > 4 else (0, TOTAL)
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,eq=contrast=1.02:saturation=1.05:gamma=1.07,vignette=PI/12,noise=c0s=3:c0f=t', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-maxrate', '5600k', '-bufsize', '11200k', '-g', '48', '-threads', '1', out], stdin=subprocess.PIPE)
        for f in range(a, b): p.stdin.write(desenha(f).tobytes()); (f - a) % 240 == 0 and print(f'{f - a}/{b - a}', flush=True)
        p.stdin.close(); p.wait(); print('PRONTO', out, 'cenas incompletas:', sorted(FALTAM))
