"""Texturas dos dois atores: Harrison (pele, pele fria da mão na água, roupa de mergulho) e o mergulhador (roupa, luva azul). Colete, dólmã de cozinheiro, camiseta e cueca com a marca.
uso: faz_texturas.py pasta_ator(okoro.npz, nemo.npz, tex_*/pele0.png) saida    -> saida/<nome>/ (pasta pronta para ator_tex)"""
import sys, os, shutil, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, distance_transform_edt
A, O = sys.argv[1:3]; N = 2048; AQ = os.path.dirname(os.path.abspath(__file__)); CIN = AQ + '/../biblioteca3d/personagens/realistas/cinema/'; F = lambda n, t: ImageFont.truetype(AQ + f'/../biblioteca3d/fontes/{n}.ttf', int(t))
st = lambda v, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((v - a) / (b - a), 0, 1)); g = lambda d, s: np.exp(-(d / s) ** 2)
def ruido(f, s, n=N): i = Image.fromarray((np.random.default_rng(s).random((f, f)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC); return np.asarray(i, np.float32) / 255
abre = lambda f: np.asarray(Image.open(f).convert('RGB'), np.float32) / 255; salva = lambda c, f: Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(f, quality=95)
def mapa(n):
    c = f'{A}/{n}_pos.npy'
    if os.path.exists(c): return np.load(c)
    Z = np.load(f'{A}/{n}.npz'); P, T, L, U = Z['P'], Z['T'], Z['L'], Z['U']; POS = np.full((N, N, 3), np.nan, np.float32); uv = U * N; uv[:, 1] = N - uv[:, 1]; TP = P[L[T]]; TU = uv[T]
    for p, (a, b, c_) in zip(TP, TU):
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c_)).astype(int) - 1; x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c_)).astype(int) + 1; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(N, x1), min(N, y1); d = (b[1] - c_[1]) * (a[0] - c_[0]) + (c_[0] - b[0]) * (a[1] - c_[1])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); w0 = ((b[1] - c_[1]) * (X - c_[0]) + (c_[0] - b[0]) * (Y - c_[1])) / d; w1 = ((c_[1] - a[1]) * (X - c_[0]) + (a[0] - c_[0]) * (Y - c_[1])) / d; w2 = 1 - w0 - w1; m = (w0 > -.06) & (w1 > -.06) & (w2 > -.06); POS[y0:y1, x0:x1][m] = (w0[..., None] * p[0] + w1[..., None] * p[1] + w2[..., None] * p[2])[m]
    np.save(c, POS); return POS
R = [ruido(f, i) for i, f in enumerate((22, 90, 420, 1300))]
def neoprene(c, n, luva):
    """roupa preta com painéis azuis, costura, joelheira; luva azul com palma escura; bota"""
    Z = np.load(f'{A}/{n}.npz'); B = dict(zip(Z['ossos'], Z['ossos_p'])); POS = mapa(n); M = np.isfinite(POS[..., 0]); x, y, z = [np.nan_to_num(POS[..., i]) for i in range(3)]; ax = np.abs(x); q = np.stack([ax, y, z], -1); b = lambda k: B[k] * np.array([1, 1, 1.])
    gr = (.88 + .16 * R[0] + .22 * (R[3] - .5) + .10 * (R[2] - .5))[..., None]; o = np.ones_like(c) * np.array([.050, .055, .064]) * gr
    om, co, pu = b('upperarm_l'), b('lowerarm_l'), b('hand_l'); e1 = (pu - co) / np.linalg.norm(pu - co); t = (q - pu) @ e1; braco = ax > .235 - 0 * z
    pn = (co - om) / np.linalg.norm(co - om); s_ = (q - om) @ pn; per = (q - om) - s_[..., None] * pn; cima = per[..., 2] / (np.linalg.norm(per, axis=-1) + 1e-6)
    az = np.array([.16, .52, .80]); k = ((s_ > .02) & (s_ < .20) & (ax > .20) & (cima > .35)).astype(np.float32); k = gaussian_filter(k, 1.2)[..., None]; o = o * (1 - k) + az * gr * k                                     # painel azul no ombro
    lat = ((z < b('thigh_l')[2] - .02) & (z > .16) & (ax > np.interp(z, [.08, .56, 1.0], [.245, .215, .195]))).astype(np.float32); lat = gaussian_filter(lat, 1.2)[..., None]; o = o * (1 - lat) + az * .9 * gr * lat
    for zc in (b('calf_l')[2] + .07, b('calf_l')[2] - .07): o *= 1 - .55 * g(z - zc, .0022)[..., None] * (y < 0)[..., None]
    jo = (np.abs(z - b('calf_l')[2]) < .068) & (y < -.02) & (ax < .3); o = np.where(jo[..., None], np.array([.11, .118, .13]) * gr * (1 - .35 * (g(((z * 60) % 1) - .5, .13))[..., None]), o)
    luva_ = (t > -.045) & (ax > .3); cor = np.array([.10, .56, .86]); ma, mi, an = b('middle_01_l'), b('index_01_l'), b('pinky_01_l'); pal = np.cross(ma - pu, mi - an); pal /= np.linalg.norm(pal); hh = (q - pu) @ pal; pk = abre(A + '/tex_okoro/pele0.png').mean(2); lado = np.where(gaussian_filter(pk, 5) > .30, 1.0, -1.0)      # a palma é a parte clara da pele do Harrison (mesma folha de uv)
    gl = cor * (.92 + .12 * R[2] + .10 * (R[3] - .5))[..., None]; gl = np.where((lado > .006)[..., None], np.array([.055, .075, .10]) * (.9 + .5 * (R[3] > .5))[..., None], gl); gl = np.where((np.abs(t + .030) < .012)[..., None], np.array([.95, .80, .12]), gl)
    o = np.where(luva_[..., None], gl, o); bo = z < .125; o = np.where(bo[..., None], np.array([.07, .075, .085]) * gr, o); o = np.where((np.abs(z - .118) < .007)[..., None], np.array([.95, .80, .12]), o)
    gola = z > b('neck_01')[2] + .035; cab = (z > b('neck_01')[2] - .02) & (ax < .15); o = np.where((cab & gola)[..., None], c, o); i_ = distance_transform_edt(~M, return_distances=False, return_indices=True); return o[i_[0], i_[1]]                   # a cor passa da borda de cada pedaço: sem isso aparece um fio de pele na emenda
def pele(c, n, claro, frio=0):
    Z = np.load(f'{A}/{n}.npz'); B = dict(zip(Z['ossos'], Z['ossos_p'])); POS = mapa(n); x, y, z = [np.nan_to_num(POS[..., i]) for i in range(3)]; EY = Z['olho']; c = c * claro; zq = B['pelvis'][2]
    k = (st(z, zq - .16, zq - .10) * (1 - st(z, zq + .09, zq + .15)) * (np.abs(x) < .24) * np.isfinite(POS[..., 0]))[..., None]; v = c[(z > zq + .16) & (z < zq + .2) & (y < 0)].mean(0); c = c * (1 - k) + v * k                                          # por baixo da cueca: pele lisa, sem nada desenhado
    la = np.isfinite(POS[..., 0]) * st(-y, .02, .06)
    if n == 'okoro': m = la * g(np.hypot(x / .029, (z - EY[2] + .073) / .012), 1.0) * .35; c = c * (1 - m[..., None]) + np.array([.52, .27, .24]) * m[..., None]
    if frio: cz = c.mean(2, keepdims=True); c = (c * (1 - frio) + cz * frio * np.array([.93, 1.02, 1.12])) * (1 + .15 * frio)
    return c
def estampa(tipo, W=2048):
    """roupa de cima: uv com a frente em 0..,5 e as costas em ,5..1; 1 m = k pontos"""
    e, lo, hi = .7571, .985, 1.682; k = W * .49 / e; px = lambda X, Z, c=0: ((.25 + .5 * c + X / e * .49 * (1 if c == 0 else -1)) * W, (1 - (.02 + (Z - lo) / e * .96)) * W); r = [ruido(f, 20 + i, W) for i, f in enumerate((24, 200, 900))]
    base = dict(colete=(236, 92, 22), dolma=(236, 238, 240), azul=(86, 164, 218))[tipo]; c = np.ones((W, W, 3), np.float32) * np.array(base) / 255 * (.92 + .09 * r[0] + .07 * (r[1] - .5) + .06 * (r[2] - .5))[..., None]; im = Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    def ret(x0, z0, x1, z1, cor, lado=0, rx=.004): a, b = px(x0, z1, lado), px(x1, z0, lado); d.rounded_rectangle([min(a[0], b[0]), a[1], max(a[0], b[0]), b[1]], rx * k, fill=cor)
    def txt(t, X, Z, alt, cor, lado=0, fonte='Anton', fundo=None):
        f = F(fonte, alt * k); p = px(X, Z, lado)
        if fundo: b = d.textbbox(p, t, font=f, anchor='mm'); u = .010 * k; d.rounded_rectangle([b[0] - u, b[1] - u, b[2] + u, b[3] + u], u * .6, fill=fundo)
        d.text(p, t, font=f, fill=cor, anchor='mm')
    if tipo == 'colete':
        pr, ci = (22, 24, 28), (196, 202, 208)
        for l in (0, 1):
            for s in (-1, 1): ret(s * .118 - .021, .90, s * .118 + .021, 1.75, pr, l); [ret(s * .118 - .017, z, s * .118 + .017, z + .0016, (70, 74, 82), l, 0) for z in np.arange(1.0, 1.66, .018)]
            for z in (1.06, 1.25, 1.42): ret(-.5, z - .019, .5, z + .019, pr, l); [ret(-.5, z + w, .5, z + w + .0014, (80, 84, 92), l, 0) for w in (-.015, .0136)]
        for z in (1.06, 1.25, 1.42): ret(-.040, z - .026, .040, z + .026, ci, 0, .008); ret(-.030, z - .016, .030, z + .016, (40, 43, 50), 0, .005); ret(-.004, z - .026, .004, z + .026, ci, 0, .002)
        ret(-.003, .9, .003, 1.75, (60, 26, 10)); txt('HRYZ', .062, 1.335, .036, (250, 250, 250), fundo=(16, 60, 120)); txt('ANIMATION', -.062, 1.335, .019, (250, 250, 250), fundo=(16, 60, 120)); txt('HRYZ', 0, 1.34, .075, (250, 250, 250), 1); [ret(s * .19 - .02, 1.14, s * .19 + .02, 1.18, (240, 240, 210)) for s in (-1, 1)]
    elif tipo == 'dolma':
        d.line([px(-.052, 1.60), px(-.066, .98)], fill=(176, 184, 194), width=int(.0028 * k)); d.line([px(.03, 1.62), px(-.052, 1.50)], fill=(176, 184, 194), width=int(.0028 * k))
        for z in np.arange(1.06, 1.52, .085):
            for s in (-1, 1): a = px(s * .045, z); u = .0085 * k; d.ellipse([a[0] - u, a[1] - u + 3, a[0] + u, a[1] + u + 3], fill=(170, 178, 188)); d.ellipse([a[0] - u, a[1] - u, a[0] + u, a[1] + u], fill=(34, 86, 150)); d.ellipse([a[0] - u * .3, a[1] - u * .3, a[0] + u * .3, a[1] + u * .3], fill=(20, 50, 96))
        txt('HRYZ', .112, 1.395, .024, (24, 84, 156)); txt('ANIMATION', .112, 1.370, .0115, (24, 84, 156)); [ret(-.5, 1.62 + 0 * z, .5, 1.75, (226, 230, 234)) for z in (0,)]
    else: txt('HRYZ', 0, 1.36, .058, (250, 252, 255)); txt('ANIMATION', 0, 1.302, .026, (250, 252, 255))
    return im
def pasta(nome, ator, corpo, cima, olho='castanho'):
    d = f'{O}/{nome}'; os.makedirs(d, exist_ok=True); NI = CIN + 'nilo_tex'
    for f in ('rugas.webp', 'male_casualsuit04_normal.webp', 'sapatos.webp', 'camiseta_n.webp', 'pele_n.webp'): shutil.copy(f'{NI}/{f}', d)
    shutil.copy(f'{A}/{ator}_uv.bin', d + '/camiseta_uv.bin'); salva(corpo, d + '/pele0.webp'); shutil.copy(d + '/pele0.webp', d + '/pele1.webp'); estampa(cima).save(d + '/camiseta.webp', quality=95)
    for f in ('olho_descansado', 'olho_cansado'):
        i = abre(f'{NI}/{f}.webp'); v = i.mean(2, keepdims=True); k = st(i[..., 0] - i[..., 2], .05, .14)[..., None] * (v < .62); i = i * (1 - k) + np.clip(v * 1.45, 0, 1) * np.array([.72, .95, 1.10]) * k if olho == 'azul' else i; salva(i, f'{d}/{f}.webp')
    W = 1024; c = np.ones((W, W, 3), np.float32) * np.array([.12, .40, .70]) * (.9 + .12 * ruido(20, 3, W) + .08 * (ruido(400, 4, W) - .5))[..., None]; im = Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)); dr = ImageDraw.Draw(im); dr.rectangle([0, 0, W, W * .13], fill=(238, 242, 246)); dr.line([0, W * .13, W, W * .13], fill=(16, 50, 96), width=5)
    f = F('Anton', W * .075); [dr.text((W * (u + .125), W * .062), 'HRYZ', font=f, fill=(20, 70, 140), anchor='mm') for u in np.arange(0, 1, .25)]; im.save(d + '/roupa.webp', quality=95)                                             # cueca: elástico branco com a marca em volta
ok, ne = abre(A + '/tex_okoro/pele0.png'), abre(A + '/tex_nemo/pele0.png'); h = pele(ok, 'okoro', 1.42); pasta('harrison', 'okoro', h, 'dolma'); pasta('harrison_azul', 'okoro', h, 'azul'); fr = pele(ok, 'okoro', 1.5, .38); pasta('harrison_frio', 'okoro', fr, 'azul'); pasta('harrison_mergulho', 'okoro', neoprene(h, 'okoro', 1), 'colete'); pasta('mergulhador', 'nemo', neoprene(pele(ne, 'nemo', 1.0), 'nemo', 1), 'colete', 'azul'); print('TEXTURAS', os.listdir(O))
