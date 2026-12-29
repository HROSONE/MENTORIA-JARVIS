"""As três fases do Elmer: vivo (elmer), embalsamado (elmer_cera) e pintado de laranja que brilha (elmer_neon). faz_atores.py pasta_trabalho"""
import sys, os, shutil, json, struct, io, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as DT, zoom
B = sys.argv[1]; R_ = os.path.dirname(os.path.abspath(__file__)) + '/../biblioteca3d/personagens/realistas'; NI = R_ + '/cinema/nilo_tex'; r = np.random.default_rng(7)
def ruido(n, k, s=1): return zoom(np.random.default_rng(s).normal(0, 1, (k + 1, k + 1)), n / (k + 1) + .001, order=3)[:n, :n].astype(np.float32)
c = np.asarray(Image.open(f'{B}/ator/tex_elmer/pele0.png').convert('RGB'), np.float32) / 255; N = c.shape[0]; dentro = c.sum(2) > .06; l = c.mean(2); base = G(l, 40) / np.maximum(G(dentro.astype(np.float32), 40), 1e-3); det = np.where(dentro, l / np.maximum(base, .02), 1)
def rachas(k, larg, s):
    """rede de rachaduras finas: fronteiras de células tortas"""
    q = np.random.default_rng(s); p = q.uniform(0, N, (k, 2)); y, x = np.mgrid[0:N, 0:N].astype(np.float32); x = x + ruido(N, 60, s) * 5; y = y + ruido(N, 60, s + 1) * 5
    from scipy.spatial import cKDTree
    d, _ = cKDTree(p).query(np.stack([x.ravel(), y.ravel()], 1), k=2); e = (d[:, 1] - d[:, 0]).reshape(N, N); return np.clip(1 - e / larg, 0, 1)
def salva(nome, im):
    d = f'{B}/ator/tex_{nome}'; os.makedirs(d, exist_ok=True); i = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
    for f in ('rugas.webp', 'male_casualsuit04_normal.webp', 'sapatos.webp', 'camiseta_n.webp', 'pele_n.webp', 'olho_descansado.webp', 'olho_cansado.webp', 'camiseta.webp', 'roupa.webp'): shutil.copy(f'{NI}/{f}', d)
    shutil.copy(f'{B}/ator/tex_elmer/camiseta_uv.bin', d) if nome != 'elmer' else 0
    [i.save(f'{d}/{p}.webp', quality=95) for p in ('pele0', 'pele1')]
boca = np.clip((c[..., 0] - c[..., 1] * 1.55) / .12, 0, 1) * (G(c[..., 0] - c[..., 1], 3) > .33)            # língua, gengiva e lábio: continuam escuros
vivo = np.clip(l[..., None] + (c - l[..., None]) * .92, 0, 1) * 1.10; salva('elmer', vivo)
mc = ruido(N, 26, 3); cera = (np.array([.86, .75, .56]) * (np.clip(det, .35, 1.25) ** .9)[..., None]) * (1 + .05 * mc[..., None]); cera = cera * .80 + c * np.array([1.05, 1.0, .9]) * .24; salva('elmer_cera', cera)
ra = rachas(1500, 3.0, 11) * np.clip(ruido(N, 14, 12) * .8 + .35, 0, 1); fino = rachas(7000, 1.6, 21) * np.clip(ruido(N, 20, 13) * .8 + .2, 0, 1); desc = np.clip((ruido(N, 46, 5) + .6 * ruido(N, 140, 6) - 2.05) / .12, 0, 1); borda = np.clip(G(desc, 2.2) * 3, 0, 1) * (1 - desc)
neon = np.array([.95, .47, .13]) * (np.clip(det, .30, 1.22) ** 1.7)[..., None] * (1 + .07 * ruido(N, 60, 8)[..., None]); neon += np.array([.06, .07, .0]) * np.clip(ruido(N, 18, 9), 0, 1)[..., None]; neon = neon * (1 - .62 * ra[..., None]) * (1 - .30 * fino[..., None]); osso = np.array([.66, .50, .34]) * (np.clip(det, .4, 1.2))[..., None]; neon = neon * (1 - desc[..., None]) + osso * desc[..., None]; neon *= 1 - .45 * borda[..., None]; neon = neon * (1 - .55 * boca[..., None]); salva('elmer_neon', neon)
# terno: o pano do .glb, e a versão de 65 anos depois (desbotado, empoeirado, manchado)
b = open(f'{B}/terno/elmer/nilo_jaleco.glb', 'rb').read(); L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + L]); D_ = b[28 + L:]; m = next((m for m in j['materials'] if m['name'] == 'roupa'), j['materials'][0]); t = j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]; i = t.get('source', t.get('extensions', {}).get('EXT_texture_webp', {}).get('source')); w = j['bufferViews'][j['images'][i]['bufferView']]; o = w.get('byteOffset', 0); im = Image.open(io.BytesIO(D_[o:o + w['byteLength']])).convert('RGB'); im.save(f'{B}/terno/elmer/roupa.jpg', quality=95); a = np.asarray(im, np.float32) / 255; N2 = a.shape[0]; N = N2
g = a.mean(2, keepdims=True); v = (g + (a - g) * .55); po = np.clip(ruido(N, 14, 31) * .5 + ruido(N, 60, 32) * .3, 0, 1)[..., None]; man = np.clip((ruido(N, 20, 33) + .5 * ruido(N, 80, 34) - 1.0) / .3, 0, 1)[..., None]; v = v * .92 + np.array([.30, .26, .20]) * po * .30; v = v * (1 - .30 * man) + np.array([.12, .08, .05]) * man * .25; fi = (np.abs(ruido(N, 160, 35)) < .035)[..., None] * .10; v = v + fi
def glb_com(im, saida):
    """o mesmo paletó com outro pano: troca a imagem de dentro do .glb"""
    k = json.loads(json.dumps(j)); I = k['images'][i]; f = io.BytesIO(); Image.fromarray((im * 255).astype(np.uint8)).save(f, 'WEBP' if 'webp' in I.get('mimeType', '') else 'JPEG' if 'jp' in I['mimeType'] else 'PNG', quality=94); n = len(b) - 28 - L; D2 = bytearray(b[28 + L:28 + L + struct.unpack('<I', b[20 + L:24 + L])[0]]); D2 += b'\0' * (-len(D2) % 4); k['bufferViews'].append(dict(buffer=0, byteOffset=len(D2), byteLength=len(f.getvalue()))); I['bufferView'] = len(k['bufferViews']) - 1; D2 += f.getvalue(); D2 += b'\0' * (-len(D2) % 4); k['buffers'][0]['byteLength'] = len(D2); t_ = json.dumps(k).encode(); t_ += b' ' * (-len(t_) % 4); open(saida, 'wb').write(b'glTF' + struct.pack('<II', 2, 28 + len(t_) + len(D2)) + struct.pack('<I', len(t_)) + b'JSON' + t_ + struct.pack('<I', len(D2)) + b'BIN\0' + bytes(D2))
for q_ in ('elmer_cera', 'elmer_neon'):
    d = f'{B}/terno/{q_}'; os.makedirs(d, exist_ok=True); glb_com(np.clip(v if q_ == 'elmer_neon' else a * .95 + .02, 0, 1), d + '/nilo_jaleco.glb'); Image.fromarray((np.clip(v if q_ == 'elmer_neon' else a * .95 + .02, 0, 1) * 255).astype(np.uint8)).save(d + '/roupa.jpg', quality=94)
    for e in ('blend', 'npz'):
        f = f'{B}/ator/{q_}_ator.{e}'
        if not os.path.exists(f): os.symlink(f'elmer_ator.{e}', f)
print('ok', N2)
