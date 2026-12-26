#!/usr/bin/env python3
"""EDIÇÃO de "Sozinho no mundo": junta os quadros das cenas (1280x720), amplia para 1920x1080 e põe títulos, o selo VIDA REAL, a contagem dos dias e os efeitos.
uso: $S/cvenv/bin/python edita.py foto <saida.jpg> t1,t2,...  |  cena <saida.jpg> a1:20,b3:50,...  |  filme <saida.mp4> [de_s ate_s]
FILME = pasta com as cenas prontas; as prévias k_<cena> entram só nas fotos, para cena que ainda não saiu."""
import json, os, re, sys, math, glob, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)) + '/'; S = os.environ.get('S', '/tmp/claude-0/s/667494073717/scratchpad') + '/'; FILME = os.environ.get('FILME', S + 'filme_s/'); PREV = S + 'hib/'
W, H, FPS = 1920, 1080, 24
L = json.load(open(AQ + 'linha.json')); CENAS = L['cenas']; C = {c['id']: c for c in CENAS}; PAL = json.load(open(AQ + 'palavras.json')); TOTAL = round(L['fim'] * FPS); ORD = dict(l.split() for l in open(AQ + 'ordem_final.txt'))
def pausa_antes(c, v): return sum(k for v_, k in c['pausa'] if c['v0'] + v_ <= v + .001 and not abs(c['v0'] + v_ - c['v1']) < .001)
for i, c in enumerate(CENAS): c['f0'] = round(c['t0'] * FPS); c['f1'] = round(c['t1'] * FPS); c['pal'] = [(re.sub(r"[^\w']", '', w[0]).lower(), w[1] - c['v0'] + pausa_antes(c, w[1])) for w in PAL if c['v0'] - .02 <= w[1] < c['v1']]
FONT = AQ + '../biblioteca3d/fontes/'; F = functools.lru_cache(None)(lambda n, t: ImageFont.truetype(FONT + n + '.ttf', t))
CREME, VERM, CINZA, AZUL = (244, 238, 226), (222, 44, 32), (196, 190, 180), (118, 196, 240)
cl = lambda x, a=0., b=1.: max(a, min(b, x)); sai = lambda x: 1 - (1 - cl(x)) ** 4; suave = lambda x: (lambda k: k * k * (3 - 2 * k))(cl(x))
def quando(cena, pal, n=0):
    """segundo (dentro da cena) em que a palavra é dita"""
    r = [t for w, t in C[cena]['pal'] if w.startswith(pal.lower())]
    if len(r) <= n: raise SystemExit(f'palavra "{pal}" não achada em {cena}: {[w for w, _ in C[cena]["pal"]]}')
    return r[n]
# ------------------------------------------------------------------ quadros
CORTE = json.load(open(AQ + 'cortes.json')); GAMA = {'f3': (1.5, .055, 1.5), 'g9': (.85, 0, 1)}               # (gama, preto, ganho): clareia ou escurece a cena inteira
FALTAM = set(); PARTES = {'c1': ['c1t'], 'n1': ['n6'], 'n2b': ['n2']}
for c in CENAS: PARTES.setdefault(c['id'], [c['id']] if c['id'] in ORD else sorted(k for k in ORD if re.fullmatch(c['id'] + '[a-e]', k)))
@functools.lru_cache(8)
def quadro(p, f):
    if f in CORTE.get(p, ()): f += 1                                                  # o 1º quadro depois de um corte traz sombra do plano anterior
    a = f'{FILME}{p}/f{f:05d}.jpg'
    if not os.path.exists(a):
        g = [x for x in glob.glob(f'{FILME}{p}/f*.jpg') + glob.glob(f'{PREV}k_{p}/f0*.jpg') if re.search(r'f\d{5}\.jpg$', x)]; FALTAM.add(p)
        if not g: return np.zeros((H, W, 3), np.uint8)
        a = min(g, key=lambda x: abs(int(x[-9:-4]) - f))
    im = cv2.resize(cv2.imread(a), (W, H), interpolation=cv2.INTER_LANCZOS4); im = cv2.LUT(im, (255 * np.clip((np.arange(256) / 255 - GAMA[p][1]) * GAMA[p][2], 0, 1) ** (1 / GAMA[p][0])).astype(np.uint8)) if p in GAMA else im; b = cv2.GaussianBlur(im, (0, 0), 1.5); return cv2.addWeighted(im, 1.32, b, -.32, 0)
def base(c, k):
    """quadro k da cena; se a cena foi atuada mais curta do que a fala, o tempo estica por igual"""
    P = PARTES[c['id']]; n = [int(ORD[p]) for p in P]; tem = sum(n); pre = c['f1'] - c['f0']
    if tem < pre: k = int(k * tem / pre)
    for p, m in zip(P, n):
        if k < m: return quadro(p, k)
        k -= m
    return quadro(P[-1], n[-1] - 1)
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
    ret(im, x - 30, y + 10, x - 20, y + 10 + (h - 20) * sai(t / .28), AZUL, s)
    for i, l in enumerate(L_):
        k = sai((t - .05 - .07 * i) / ENT); y1 = y + i * alt; cola(im, letra(l, 'Anton', tam), x, y1 - tam * .22 + (1 - k) * alt * 1.05, s, y1 - 20, y1 + alt + 14)
    if sub: n = int(cl((t - .32) * 34, 0, len(sub))); n and cola(im, letra(sub[:n], 'SpecialElite', 38), x + 2, y + len(L_) * alt + 10, s)
def nota(im, t, d, txt, x, y, tam=38, cor=CREME, centro=False):
    s = 1 - cl((t - d + SAIDA) / SAIDA); n = int(cl(t * 34, 0, len(txt))); x -= larg(txt, 'SpecialElite', tam) / 2 if centro else 0; n and cola(im, letra(txt[:n], 'SpecialElite', tam, cor), x, y, s)
def grande(im, t, d, txt, x, y, tam, cor=CREME, fonte='Anton'):
    k = sai(t / .22); s = 1 - cl((t - d + .15) / .15); o = letra(txt, fonte, tam, cor); z = 1.35 - .35 * k; o = cv2.resize(o, None, fx=z, fy=z, interpolation=cv2.INTER_LINEAR) if z > 1.004 else o; cola(im, o, x - o.shape[1] / 2 + 26, y - o.shape[0] / 2 + 26, k * s)
@functools.lru_cache(40)
def carimbo(linhas, cor, tam):
    """carimbo de borracha: moldura e letras gastas, torto"""
    L_ = linhas.split('|'); f = F('Anton', tam); w = int(max(f.getlength(l) + 5 * len(l) for l in L_)) + 70; h = int(len(L_) * tam * 1.18) + 46; al = Image.new('L', (w + 60, h + 60)); d = ImageDraw.Draw(al); d.rounded_rectangle((30, 30, 30 + w, 30 + h), 14, outline=255, width=9)
    for i, l in enumerate(L_):
        x = 30 + (w - sum(f.getlength(c) + 5 for c in l)) / 2
        for ch in l: d.text((x, 30 + 14 + i * tam * 1.18 - tam * .16), ch, font=f, fill=255); x += f.getlength(ch) + 5
    r = np.random.default_rng(5); a = np.asarray(al.rotate(5, Image.BICUBIC, expand=True), np.float32) / 255; n = cv2.GaussianBlur(r.random(a.shape).astype(np.float32), (0, 0), 1.4); g = cv2.GaussianBlur(r.random(a.shape).astype(np.float32), (0, 0), 16); n = (n - n.mean()) / n.std(); g = (g - g.mean()) / g.std(); a = a * np.clip(1.25 + .42 * n + .35 * g, .10, 1); o = np.zeros((*a.shape, 4), np.float32); o[..., :3] = cor[::-1]; o[..., 3] = a; return o
def bate(im, o, cx, cy, t, a=1.):
    """o carimbo cai: grande e transparente -> no lugar, com um tranco"""
    k = sai(t / .16); z = 1.7 - .7 * k; z *= 1 + .03 * math.exp(-14 * max(0, t - .12)) * math.sin(t * 60); p = cv2.resize(o, None, fx=z, fy=z, interpolation=cv2.INTER_LINEAR) if abs(z - 1) > .004 else o; cola(im, p, cx - p.shape[1] / 2 + 26, cy - p.shape[0] / 2 + 26, a * k)
# (cena, começo [segundo ou começo da palavra], duração, posição, linhas, linha de baixo, tamanho)
T = [('a8', 'três', 2.4, 'be', '3 SEMANAS', 'em coma', 170), ('b2', 'voz', 1.5, 'be', 'SEM VOZ', '', 160), ('b3', 'rouco', 3.2, 'be', 'ROUQUIDÃO', 'melhora em poucos dias', 140), ('b6', 'músculos', 4.2, 'be', '-17,7%', 'do músculo da coxa em 10 dias de UTI', 210), ('b7', 'poucos', 4.6, 'te', 'AOS POUCOS', 'semanas ou meses de recuperação', 120),
 ('b12', 'acordar', 3.0, 'be', 'NÃO DURMA', 'assinado: L.', 150), ('b13', 'esse', 2.0, 'bd', 'QUEM É L.?', '', 160), ('c4', 'bomba', 2.4, 'be', 'SEM LUZ,|SEM ÁGUA', '', 130), ('c5', 'vinte', 3.4, 'te', '24 HORAS', 'de combustível: a regra para hospital', 150), ('c6', 'poucos', 2.0, 'bd', 'POUCOS DIAS', 'é quanto se aguenta sem água', 130),
 ('d1', 'diaze', 4.4, 'te', '19 POR DIA', 'incêndios em imóveis no estado, em 2024', 150), ('d3', 'quatro', 2.0, 'be', '4 QUARTEIRÕES', '', 140), ('d6', 'três', 3.6, 'be', '3 ANDARES', 'de bumbum', 150), ('e5', 'completamente', 2.6, 'be', 'CADÊ O CAFÉ?', '', 140), ('e7', 'não', 1.7, 'be', 'NÃO DURMAM', '', 170),
 ('f1', 'onde', 2.6, 'be', 'PARA ONDE|VOCÊ IRIA?', '', 140), ('g1', 'regra', 3.0, 'be', 'REGRA Nº 1', 'não abrir a geladeira', 160), ('g4', 'estufada', 4.0, 'be', 'VAI PRO LIXO', 'estufada, vazando ou muito amassada', 140), ('g5', 'água', 2.6, 'be', 'O PROBLEMA|É A ÁGUA', '', 140), ('g8', 'coar', 2.0, 'be', '1. COAR', 'com um pano limpo', 150), ('g8', 'cinco', 3.6, 'be', '2. FERVER 5 MIN', 'contados depois que borbulha', 140),
 ('h1', 'rápidos', 3.0, 'be', 'RABANETE', 'pronto em 25 a 30 dias', 150), ('h4', 'diretura', 2.4, 'be', 'DIRETORA', 'a primeira moradora', 160), ('i3', 'uma', 1.6, 'be', 'ONÇA-PARDA', '', 160), ('i6', 'essa', 2.0, 'be', 'NÃO CORRA', '', 170), ('i7', 'não', 2.6, 'be', 'SEM VIRAR|AS COSTAS', '', 130), ('i8', 'levanta', 2.4, 'be', 'FIQUE GRANDE|E GRITE', '', 130),
 ('j2', 'dois', 3.4, 'be', '2 A 3 MESES', 'e a gasolina estraga', 160), ('j3', 'angra', 2.4, 'be', 'ANGRA', 'usinas nucleares, no litoral do Rio', 170), ('j5', 'dois', 3.0, 'te', '2009', 'apagão: as duas usinas se desligaram sozinhas', 170), ('j5', 'resfriamento', 2.6, 'te', 'RESFRIAMENTO', 'precisa mesmo desligada', 120), ('k6', 'lucia', 2.8, 'bd', 'LÚCIA', 'enfermeira. O "L." do bilhete', 170), ('k10', 'comma', 2.8, 'be', 'COMA|NÃO É SONO', '', 140),
 ('l5', 'seis', 3.2, 'be', '6 LUZES', 'pedido de ajuda', 160), ('l6', 'três', 2.0, 'be', '3 LUZES', '', 160), ('l6', 'vi', 1.2, 'be', '"EU TE VI"', '', 150), ('m6', 'porteiro', 2.6, 'bd', 'O PORTEIRO', '', 150), ('n2', 'dormir', 2.6, 'be', 'DORMIR FAZ BEM', 'aqui fora é o contrário', 140), ('n5', 'primeira', 3.2, 'be', 'CONTA NOS|COMENTÁRIOS', 'qual seria a primeira coisa?', 120), ('n6', 2.4, 6.6, 'c', 'HRYZ ANIMATION', 'até a próxima', 170)]
T = [(c, q if isinstance(q, (int, float)) else max(0, quando(c, q) - .08), *r) for c, q, *r in T]; T = [(c, q, min(d, (C[c]['f1'] - C[c]['f0']) / FPS - q), *r) for c, q, d, *r in T]
# dia da história no canto; cartão grande quando o dia muda
ini = {'a1': 1, 'c10': 2, 'g1': 0, 'g6': 21, 'h1': 0, 'h6': 30, 'j1': 40, 'k1': 47, 'l8a': 0, 'l9': 63, 'm1': 0}; SEM_DIA = set('a8 a10 b3 b6 b7 c5 d1 e8 e9 g2 i4 j5 k8 k9 k10 k11 k12 k13 l5 l6 m6 n1 n2 n2b n3 n4 n5 n6'.split()); DIA = {}; d_ = 0
for c in CENAS: d_ = ini.get(c['id'], d_); DIA[c['id']] = 0 if c['id'] in SEM_DIA else d_
CARTAO = {'c10': 2, 'g6': 21, 'h6': (30, 'trinta'), 'j1': 40, 'k1': 47, 'l9': 63}; CADERNO = {'k8': 1, 'k9': 2, 'k10': 3, 'k11': 4, 'k12': 5, 'k13': 6}
FONTE = {'b3': 'Revista Brasileira de Anestesiologia', 'b6': 'estudo com 63 pacientes de UTI', 'b7': 'Healthdirect, governo da Austrália', 'c5': 'Anvisa, RDC 50 de 2002', 'd1': 'SBT News, 2024', 'g2': 'Secretaria da Saúde de São Paulo', 'g4': 'FSIS, governo dos EUA', 'g8': 'Ministério da Saúde', 'h1': 'Estado de Minas', 'i4': 'TNH1 (2022) e Midiamax (2026)', 'i7': 'Governo do Paraná', 'j2': 'Canaltech', 'j5': 'World Nuclear News', 'l5': 'código internacional de montanha', 'l6': 'código internacional de montanha', 'n3': ''}
TOPO = (1 - .40 * np.linspace(1, 0, 150, dtype=np.float32) ** 1.2)[:, None, None]
def cartao(im, t, d, n):
    s = 1 - cl((t - d + .25) / .25); escurece(im, 'e', .72 * cl(t / .16) * s); k = sai(t / .42); x, y = 118, 330; cola(im, letra('DIA', 'BarlowCondensed-Bold', 92, CREME, 26), x + 6, y - 92, s * cl(t / .15)); cola(im, letra(str(n), 'Anton', 460), x - 4, y - 96 + (1 - k) * 500, s, y - 30, y + 470); ret(im, x + 4, y + 486, x + 4 + 300 * sai((t - .15) / .5), y + 498, AZUL, s)
def painel(im, c, k):
    i, t = c['id'], k / FPS; n = DIA[i]; x = 64; q = CARTAO.get(i); q0 = quando(i, q[1]) - .1 if isinstance(q, tuple) else 0
    if n and not (q and q0 <= t < q0 + 2.3): im[:150] = (im[:150] * TOPO).astype(np.uint8); cola(im, letra(f'DIA {n}', 'Anton', 46), x, 44)
    if q and q0 <= t < q0 + 2.2: cartao(im, t - q0, 2.2, q[0] if isinstance(q, tuple) else q)
    if i in CADERNO and t < 2.0: s = 1 - cl((t - 1.75) / .25); escurece(im, 'te', .45 * cl(t / .2) * s); nota(im, t, 2.0, f'caderno da Lúcia, {CADERNO[i]}º dia', 96, 84, 54)
    if i in FONTE:                                                                    # selo VIDA REAL: carimba no começo da cena e fica pequeno no canto
        t0 = .25 if i != 'n3' else quando(i, 'real') - .1; fim = (c['f1'] - c['f0']) / FPS
        if t >= t0: a = 1 - cl((t - fim + .2) / .2); esq = i == 'g2'; escurece(im, 'te' if esq else 'td', .55 * a * cl((t - t0) / .2)); bate(im, carimbo('VIDA REAL', VERM, 62), 250 if esq else W - 250, 128, t - t0, a);   # na geladeira os relógios ficam à direita
        FONTE[i] and t > t0 + .35 and cola(im, letra('fonte: ' + FONTE[i], 'SpecialElite', 28), 74 if esq else W - 74 - larg('fonte: ' + FONTE[i], 'SpecialElite', 28), 212, a * cl((t - t0 - .35) / .2))
# ------------------------------------------------------------------ efeitos por cena
def zoom(im, z, cx=.5, cy=.5): M = np.float32([[z, 0, W * cx * (1 - z)], [0, z, H * cy * (1 - z)]]); return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
@functools.lru_cache(2)
def nuvem(sem=3):
    """ruído que emenda nas bordas, para fumaça e vapor"""
    r = np.random.default_rng(sem); n = 1024; fy, fx = np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]; e = np.hypot(fx, fy); e[0, 0] = 1; a = np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * e ** -1.75 * (e > 2.5 / n))); a = (a - a.mean()) / a.std(); return np.clip(.5 + .24 * a, 0, 1).astype(np.float32)
def amostra(u, v): return cv2.remap(nuvem(), (u % 1023).astype(np.float32), (v % 1023).astype(np.float32), cv2.INTER_LINEAR)
def coluna(im, t, x0, y0, larg0, abre, topo, cor, forca, mascara=None, vento=.12):
    """coluna de fumaça que sobe de (x0,y0) e abre com a altura; mascara = onde ela pode aparecer (céu)"""
    h = np.clip((y0 - YY) / (y0 - topo), -.05, 1.2); m = larg0 + abre * np.clip(h, 0, 1.2) ** .8; xc = x0 + vento * W * np.clip(h, 0, 1.2) ** 1.5; u = (XX - xc) / m; n = amostra(XX * .7 - xc * .4, YY * .8 + t * 90) * .6 + amostra(XX * 1.7 + 300, YY * 1.8 + t * 150) * .4; a = np.clip(1.25 - np.abs(u) - .9 * (1 - n) + .15, 0, 1) * np.clip((h + .01) * 9, 0, 1) * np.clip((1.12 - h) * 2.2, 0, 1) * forca
    if mascara is not None: a = a * mascara
    a = np.clip(a * 1.5, 0, .93)[..., None]; lz = (.72 + .5 * n)[..., None]; return (im * (1 - a) + np.array(cor[::-1], np.float32) * lz * a).clip(0, 255).astype(np.uint8)
def ceu(im):
    """onde é céu: claro, sem cor e sem prédio embaixo (desce de cima até o primeiro obstáculo)"""
    p = cv2.GaussianBlur(im, (0, 0), 2).astype(np.float32); ok = (p.min(-1) > 150) & (p.max(-1) - p.min(-1) < 34) & (np.hypot(cv2.Sobel(p[..., 1], cv2.CV_32F, 1, 0), cv2.Sobel(p[..., 1], cv2.CV_32F, 0, 1)) < 9); ok = np.cumprod(ok, 0).astype(np.uint8); ok = cv2.morphologyEx(np.pad(ok, ((60, 0), (60, 60)), mode='edge'), cv2.MORPH_OPEN, np.ones((9, 71), np.uint8))[60:, 60:-60]; return cv2.GaussianBlur(cv2.medianBlur(ok * 255, 9).astype(np.float32) / 255, (0, 0), 1.6)
def palpebras(im, a, borra=0):
    """olho abrindo: a = 0 fechado, 1 aberto"""
    if a >= .995: return im
    im = cv2.GaussianBlur(im, (0, 0), 1 + 22 * borra) if borra > .02 else im; ab = a * H * .78; c = 1 - ((XX - W / 2) / (W * .72)) ** 2; m = np.clip((ab * c - np.abs(YY - H / 2)) / (30 + 70 * a) + .5, 0, 1)[..., None]; return (im * m + np.array([6, 8, 20], np.float32) * (1 - m) * .8).astype(np.uint8)
CLIPE = os.environ.get('CLIPE', S + 'n2b/')
SURGE = {'c10', 'g1', 'h1', 'j1', 'k1', 'l9', 'n2'}
def efeito(im, c, k):
    i, s, n = c['id'], k / FPS, c['f1'] - c['f0']; fim = n / FPS
    if i == 'a1': a = float(np.interp(s, [0, .45, .85, 1.1, 1.3, 1.65, 1.8, 2.15], [0, 0, .34, .05, .07, .78, .62, 1])); im = palpebras(im, a, (1 - cl((s - .7) / 1.4)) * (s < 2.4))
    if i == 'c1': im = cv2.addWeighted(im, 1 - suave((s - 1.2) / 2.2), quadro('c1n', min(k, int(ORD['c1n']) - 1)), suave((s - 1.2) / 2.2), 0)
    if i == 'm6' and 192 <= k < 211: im = cv2.addWeighted(quadro('m6', min(k, 197)), 1 - suave((k - 191) / 20), quadro('m6', max(k, 211)), suave((k - 191) / 20), 0)      # a enfermeira some numa fusão: passou o tempo
    if i == 'c9':
        h = [('3', quando(i, 'três')), ('4', quando(i, 'quatro')), ('5', quando(i, 'cinco'))]; m = [x for x in h if s >= x[1]]
        if s > fim - 1.75: return np.zeros_like(im)
        if m: escurece(im, 'be', .5); grande(im, s - m[-1][1], 9, m[-1][0] + ' DA MANHÃ', 118 + larg('5 DA MANHÃ', 'Anton', 130) / 2, H - 170, 130)
    if i == 'd3': im = coluna(im, s + 3, W * .50, H * .52, 70, 210, -60, (62, 58, 56), 1.0, ceu(im))
    if i == 'c12' and s > .8: im = coluna(im, s, W * .62, H * .80, 60, 260, 40, (84, 78, 74), .34 * cl((s - .8) / 2.5), None, .06)
    if i == 'g10': g = suave((s - 1.5) / 3.5); im = coluna(im, s + 3, W * .50, H * .46, 70, 200 + 120 * g, -40, tuple(int(a + (b - a) * g) for a, b in zip((54, 50, 48), (204, 210, 216))), 1.0 - .15 * g, ceu(im), .16)
    if i == 'i4' and k >= int(ORD['i4a']):                                             # câmera do mato: preto e branco, granulado, com data
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32); g = np.clip((g / 255) ** .72 * 285 - 14, 0, 255) * (1.06 - .42 * np.clip(np.hypot((XX - W / 2) / W, (YY - H / 2) / H) * 1.6 - .25, 0, 1)); r = np.random.default_rng(k); g = g + cv2.resize(r.normal(0, 11, (H // 2, W // 2)).astype(np.float32), (W, H)); im = np.repeat(np.clip(g, 0, 255)[..., None], 3, 2).astype(np.uint8); ret(im, 0, H - 70, W, H, (10, 10, 10), .8); cola(im, letra('HRYZ ANIMATION   CÂMERA DO MATO   (SIMULAÇÃO)', 'BarlowCondensed-Bold', 38, CREME, 2), 60, H - 62)
    if i == 'f6':
        for w, tx, j in (('cozinha', 'COZINHA', 0), ('dispensa', 'DESPENSA', 1), ('cacha', "CAIXA D'ÁGUA", 2), ('muruo', 'MURO ALTO', 3), ('pate', 'PÁTIO COM TERRA', 4), ('telhado', 'TELHADO', 5)):
            q = s - quando(i, w)
            if q > 0: a = 1 - cl((s - fim + .25) / .25); kk = sai(q / .3); y = 300 + j * 104; ret(im, 96, y + 6, 96 + 12, y + 80, AZUL, a * kk); cola(im, letra(tx, 'Anton', 74), 134 - 60 * (1 - kk), y - 14, a * kk)
    if i in ('f2', 'f3', 'f4', 'f5'):
        t0 = {'f2': .1, 'f3': .7, 'f4': .9}.get(i); tx = {'f2': 'CASA', 'f3': 'SHOPPING', 'f4': 'MERCADO', 'f5': 'ESCOLA'}[i]; t0 = quando(i, 'escola') - .1 if i == 'f5' else t0; q = s - t0
        if q > 0:
            escurece(im, 'be', .6 * cl(q / .2)); kk = sai(q / .3); lw = larg(tx, 'Anton', 170); cola(im, letra(tx, 'Anton', 170), 118, H - 300 + (1 - kk) * 180, 1, H - 290, H - 60); r = s - (fim - 1.25)
            if i != 'f5' and r > 0: ret(im, 96, H - 176, 96 + (lw + 50) * sai(r / .22), H - 160, VERM, .95)
    if i == 'g2':
        for w, tx, x, y in (('quatro', '4 HORAS', .715, .69), ('dia', '1 DIA', .715, .335)):
            q = s - quando(i, w); q > 0 and grande(im, q, 99, tx, W * x + 90, H * y, 108)
    if i == 'l7':
        for w, x in zip(('uma', 'duas', 'três', 'quatro', 'cinco', 'seis'), range(6)):
            q = s - quando(i, w); q > 0 and ret(im, 118 + x * 74, H - 150, 118 + x * 74 + 54, H - 96, CREME if q > .25 else (255, 255, 255), .92)
    if i in ('l8a', 'l8b', 'l8c'): grande(im, s, 9, {'l8a': 'NOITE 2', 'l8b': 'NOITE 10', 'l8c': 'NOITE 15'}[i], 118 + larg('NOITE 15', 'Anton', 120) / 2, H - 160, 120)
    if i == 'a10':
        q = s - .15; im = (im * (1 - .30 * cl(q / .4))).astype(np.uint8)
        if q > 0: kk = sai(q / .5); [cola(im, letra(tx, 'Anton', 230), W / 2 - larg(tx, 'Anton', 230) / 2, y + (1 - kk) * 240, 1, y - 10, y + 270) for tx, y in (('SOZINHO', 230), ('NO MUNDO', 480))]; ret(im, W / 2 - 330 * kk, 800, W / 2 + 330 * kk, 812, AZUL); nota(im, q - .3, 99, 'história inventada. O selo VIDA REAL marca o que é fato', W / 2, 838, 38, centro=True) if q > .3 else None
    if i == 'n2b':
        a = sorted(glob.glob(CLIPE + '*.jpg'))
        if a: im = cv2.resize(cv2.imread(a[min(k, len(a) - 1)]), (W, H), interpolation=cv2.INTER_AREA); cola(im, letra('7 DIAS SEM DORMIR', 'Anton', 100), 118, H - 190); cola(im, letra('já no canal', 'SpecialElite', 40), 122, H - 250)
    if i == 'n1':                                                                     # TV antiga desligando: vira uma linha e depois um ponto
        g = quadro('m9', int(ORD['m9']) - 1); q = s / fim; o = np.zeros_like(im); hh = max(3, int(H * (1 - sai(q / .5)))); ww = max(4, int(W * (1 - sai((q - .45) / .45)))) if q > .45 else W; p = cv2.resize(g, (ww, hh), interpolation=cv2.INTER_AREA).astype(np.float32) * (1 + 2.5 * cl(q / .5)); y, x = (H - hh) // 2, (W - ww) // 2; o[y:y + hh, x:x + ww] = np.clip(p + 120 * cl(q * 2 - .4), 0, 255); im = o
    if i == 'n6' and s > 2.2: im = (im * (1 - .45 * cl((s - 2.2) / .8))).astype(np.uint8)
    if i in SURGE and k < 10: im = (im * suave((k + 1) / 11)).astype(np.uint8)
    if i == 'n6' and n - k <= 24: im = (im * cl((n - k - 1) / 23)).astype(np.uint8)
    return im
def desenha(F_):
    c = next(x for x in reversed(CENAS) if x['f0'] <= F_); k = F_ - c['f0']; im = efeito(base(c, k).copy(), c, k)
    if not (c['id'] == 'c9' and not im.any()): painel(im, c, k)
    for i, q, d, *r in T:
        if i == c['id'] and q <= k / FPS < q + d: titulo(im, k / FPS - q, d, *r)
    return im
def folha(sai_, Q, col=4):
    I = []
    for q in Q: a = cv2.resize(desenha(q), (640, 360), interpolation=cv2.INTER_AREA); c = next(x for x in reversed(CENAS) if x['f0'] <= q); cv2.putText(a, f"{c['id']}:{q - c['f0']}", (6, 352), 0, .5, (0, 255, 255), 1); I.append(a)
    while len(I) % col: I.append(np.zeros_like(I[0]))
    cv2.imwrite(sai_, np.vstack([np.hstack(I[i:i + col]) for i in range(0, len(I), col)]), [1, 90]); print('faltam (prévia no lugar):', sorted(FALTAM))
if __name__ == '__main__':
    if sys.argv[1] == 'foto': folha(sys.argv[2], [round(float(t) * FPS) for t in sys.argv[3].split(',')])
    elif sys.argv[1] == 'cena': folha(sys.argv[2], [C[x.split(':')[0]]['f0'] + int(x.split(':')[1]) for x in sys.argv[3].split(',')])
    else:
        a, b = (round(float(sys.argv[3]) * FPS), min(TOTAL, round(float(sys.argv[4]) * FPS))) if len(sys.argv) > 4 else (0, TOTAL)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', '-threads', '2', sys.argv[2]], stdin=subprocess.PIPE)
        for f in range(a, b): p.stdin.write(desenha(f).tobytes()); (f - a) % 240 == 0 and print(f, FALTAM or '', flush=True)
        p.stdin.close(); p.wait(); print('FIM', sys.argv[2], sorted(FALTAM), flush=True)
