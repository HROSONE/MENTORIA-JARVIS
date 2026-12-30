"""Junta a cena exportada pelo leva.py num arquivo só, pronto para o motor "raio": python3 prepara.py pasta_dos_dados
quarto.glb + mov.json + texturas do ator -> cena.raio (texturas, materiais, objetos em espaço local) e mov.raio (por quadro)"""
import sys, json, struct, io, os, math, numpy as np
from PIL import Image
d = sys.argv[1]; AQ = os.path.dirname(os.path.abspath(__file__)); TA = os.environ.get('ATOR_TEX', AQ + '/../../sete_dias_sem_dormir/three/ator') + '/'; b = open(d + '/quarto.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
TT = {5122: np.int16, 5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = TT[a['componentType']]; k = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); assert not v.get('byteStride') or v['byteStride'] == k * t().nbytes; return np.frombuffer(B, t, a['count'] * k, o).reshape(-1, k)
tex, idx = [], {}; TMAX = int(os.environ.get('TEXMAX', 2048))      # TEXMAX=4096: letra e chapa de perto sem borrar
def poe(ch, im, srgb):
    if ch in idx: return idx[ch]
    im = im.convert('RGBA'); m = max(im.size)
    if m > TMAX: im = im.resize([round(x * TMAX / m) for x in im.size], Image.LANCZOS)
    tex.append((im.size, srgb, im.tobytes())); idx[ch] = len(tex) - 1; return idx[ch]
def doglb(t, srgb):
    i = J['textures'][t['index']]; i = i['source'] if 'source' in i else i['extensions']['EXT_texture_webp']['source']; v = J['bufferViews'][J['images'][i]['bufferView']]; return poe(('g', i, srgb), Image.open(io.BytesIO(B[v.get('byteOffset', 0):][:v['byteLength']])), srgb)
COR = dict(parede=(.423, .539, .61), parede_vao=(.305, .402, .468), parede_corredor=(.107, .144, .175), teto=(.807, .791, .761))     # cores do quarto.py em luz linear (o .glb não leva cor com grão)
# material: cor3, aspereza, metal, espec, verniz, verniz_asp, emissão3, veludo, tex cor/asp/normal, tipo, uv(escala2, desloc2)
# tipo: 11 translúcido (grao_*) · 0 comum · 1 pele · 2 globo do olho · 3 córnea · 4 vidro da janela (invisível) · 10 cristal (vidro e água que entortam a luz) · 5 led · 6 olho da presença
mats = []
def mat(cor=(1, 1, 1), asp=.8, metal=0, espec=.5, vern=0, vasp=.1, emi=(0, 0, 0), vel=0, tc=-1, ta=-1, tn=-1, tipo=0, uv=(1, 1, 0, 0), tc2=-1, forca_n=1): mats.append([*cor, asp, metal, espec, vern, vasp, *emi, vel, tc, ta, tn, tipo, *uv, tc2, forca_n]); return len(mats) - 1
for m in J['materials']:
    p = m.get('pbrMetallicRoughness', {}); x = m.get('extensions', {}); nm = m['name']; k = dict(cor=p.get('baseColorFactor', [1, 1, 1])[:3], asp=p.get('roughnessFactor', 1), metal=p.get('metallicFactor', 1), espec=.5 * x.get('KHR_materials_specular', {}).get('specularFactor', 1), vern=x.get('KHR_materials_clearcoat', {}).get('clearcoatFactor', 0), vasp=x.get('KHR_materials_clearcoat', {}).get('clearcoatRoughnessFactor', .1), vel=max(x.get('KHR_materials_sheen', {}).get('sheenColorFactor', [0])))
    uvs = []
    for c, o, s in ((p.get('baseColorTexture'), 'tc', True), (p.get('metallicRoughnessTexture'), 'ta', False), (m.get('normalTexture'), 'tn', False)):
        if c: k[o] = doglb(c, s); tt = c.get('extensions', {}).get('KHR_texture_transform', {}); uvs.append((tuple(tt.get('scale', (1, 1))), tuple(tt.get('offset', (0, 0))), tt.get('rotation', 0)))
    if uvs: k['uv'] = (*uvs[0][0], *uvs[0][1]); len(set(uvs)) > 1 and print('AVISO: escalas de textura diferentes em', nm, uvs)
    if k['metal'] and 'ta' in k and not nm.startswith('metal_'): k['metal'] = 0          # metal_*: aço com mapa de aspereza (marca de dedo) continua metal
    if nm in COR: k['cor'] = COR[nm]
    if nm == 'vidro': k = dict(tipo=4)
    if nm.startswith('cristal'): k = dict(cor=k['cor'], tipo=10, asp=int(nm.split('_')[1]) / 100)                                   # cristal_100_x = vidro fino; cristal_99_x = vidro fino que não espelha as lâmpadas (raio X do corpo); cristal_133_x = água
    if nm.startswith('grao_'): k.update(tipo=11, vel=.0017 if 'cozido' in nm or 'papa' in nm else .0003 if 'queimado' in nm else .0014)      # grão que deixa a luz passar; vel = quanto ela anda lá dentro (m)
    if nm == 'led': k.update(tipo=5, emi=(1, .03, .012))
    if nm == 'brilho_olho': k = dict(cor=(0, 0, 0), tipo=6)
    if nm.startswith('sombra_'): k['tipo'] = 9                                   # peça que não aparece, só faz sombra
    if nm.startswith(('luz_', 'tela_')): e = m.get('emissiveFactor', [0, 0, 0]); q_ = x.get('KHR_materials_emissive_strength', {}).get('emissiveStrength', 1); c = m.get('emissiveTexture'); k = dict(cor=(1, 1, 1), tipo=8, emi=[v * q_ for v in e], **(dict(tc=doglb(c, True)) if c else {}))      # lâmpada, tela e janela acesa: brilho próprio
    if m.get('extras', {}).get('recorte') or (m.get('alphaMode') in ('MASK', 'BLEND') and 'baseColorTexture' in p): k['tipo'] = 7
    mats.append(None); mats.pop(); mat(**k)
nq = len(mats); T2B = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]); B2T = T2B.T; objs = []
def mtx(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
    x, y, z, w = n.get('rotation', (0, 0, 0, 1)); s = n.get('scale', (1, 1, 1)); t = n.get('translation', (0, 0, 0)); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); M = np.eye(4); M[:3, :3] = R * s; M[:3, 3] = t; return M
RECADO = {}
def anda(i, P):
    n = J['nodes'][i]; G = P @ mtx(n)
    if 'mesh' in n:
        nm = n.get('extras', {}).get('n') or n['name']
        for p in J['meshes'][n['mesh']]['primitives']:
            if nm.startswith('MATG_'): RECADO[nm[5:]] = p['material']; continue
            A = p['attributes']; V = acc(A['POSITION']); N = acc(A['NORMAL']); U = acc(A['TEXCOORD_0']).astype(np.float32).copy() if 'TEXCOORD_0' in A else np.zeros((len(V), 2), np.float32); s = mats[p['material']][16:20]; U = U * [s[0], s[1]] + [s[2], s[3]]; U[:, 1] = 1 - U[:, 1]; r = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1).astype(np.float32); objs.append((nm, p['material'], T2B @ G @ B2T, r(V), r(N), U.astype(np.float32), acc(p['indices']).astype(np.uint32).reshape(-1, 3)))
    for c in n.get('children', []): anda(c, G)
for r in J['scenes'][J.get('scene', 0)]['nodes']: anda(r, np.eye(4))
# ---- ator
mv = json.load(open(d + '/mov.json')); TA = mv['ator_tex'] + '/' if mv.get('ator_tex') else TA; MENINO = any(m['nome'] == 'corpo' for m in mv['malhas']); t = lambda f, s=True: -1 if not MENINO else poe(f, Image.open(os.path.join(TA, f)), s); PELE = mat(tc=t('pele0.webp'), tc2=t('pele1.webp'), tn=t('pele_n.webp', False), asp=.50, espec=.4, vern=.07, vasp=.24, tipo=1, forca_n=.45); CAM = mat(tc=t(os.path.join(TA, mv.get('camisa') or 'camiseta.webp')), asp=.86, espec=.22, vel=.16); CAL = mat(tc=t(os.path.join(TA, mv.get('calca') or 'roupa.webp')), tn=t('male_casualsuit04_normal.webp', False), asp=.92, espec=.2, vel=.08); SAP = mat(tc=t(os.path.join(TA, mv.get('sapatos') or 'sapatos.webp')), asp=.6); GLO = mat(tc=t('olho_descansado.webp'), tc2=t('olho_cansado.webp'), asp=.35, espec=.15, tipo=2); COR_ = mat(cor=(0, 0, 0), asp=.01, tipo=3); DEN = mat(cor=(.8, .755, .66), asp=.16); LIN = mat(cor=(.62, .3, .3), asp=.4); RUG = poe('rugas', Image.open(TA + 'rugas.webp'), False) if MENINO else -1; MUC = mat(cor=(.60, .33, .28), asp=.12)
MA = dict(corpo=PELE, camiseta=CAM, calca=CAL, sapatos=SAP, dentes=DEN, lingua=LIN, mucosa=MUC, olhoD_g=GLO, olhoE_g=GLO, olhoD_f=GLO, olhoE_f=GLO, olhoD_c=COR_, olhoE_c=COR_)
# ---- gente e bicho (malha viva): material do .glb de origem, com a transparência do cabelo; sem origem, o do quarto.glb
FO = {}
def fonte(f):
    if f not in FO: b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); FO[f] = (j, b[28 + n:])
    return FO[f]
def tfonte(f, c, srgb, cinza=0):
    j, b = fonte(f); q = j['textures'][c['index']]; i = q.get('source', q.get('extensions', {}).get('EXT_texture_webp', {}).get('source')); v = j['bufferViews'][j['images'][i]['bufferView']]; im = Image.open(io.BytesIO(b[v.get('byteOffset', 0):][:v['byteLength']]))
    if cinza: A_ = np.asarray(im.convert('RGBA')).astype(np.float32); y_ = A_[..., :3].mean(2, keepdims=True); A_[..., :3] = A_[..., :3] * (1 - cinza) + y_ * cinza; im = Image.fromarray(A_.clip(0, 255).astype(np.uint8))
    return poe((f, i, srgb, cinza), im, srgb)
for m in mv['malhas']:
    if not m.get('viva'): continue
    if not m['fonte']:
        MA[m['nome']] = RECADO[m['nome']]; continue
    j, _ = fonte(m['fonte']); g = next(x for x in j['meshes'] if x['name'] == m['malha']); g = j['materials'][g['primitives'][0]['material']]; p = g.get('pbrMetallicRoughness', {}); nm = g['name']; c = [a * b for a, b in zip(p.get('baseColorFactor', [1, 1, 1])[:3], m['cor'])]; k = dict(cor=c, asp=max(.3, p.get('roughnessFactor', .8)), espec=.3)
    if 'baseColorTexture' in p: k['tc'] = tfonte(m['fonte'], p['baseColorTexture'], True, m['cor'][3] if len(m['cor']) > 3 else 0)
    if 'normalTexture' in g: k['tn'] = tfonte(m['fonte'], g['normalTexture'], False)
    if nm == 'pele': k.update(tipo=1, asp=.52, espec=.4)
    elif nm == 'olho': k.update(asp=.12, espec=.5, vern=.6, vasp=.03)
    elif nm in ('roupa', 'cabelo'): k.update(asp=.88, espec=.2, vel=.08 if nm == 'roupa' else 0)
    if g.get('alphaMode') in ('BLEND', 'MASK') and 'tc' in k: k['tipo'] = 7
    MA[m['nome']] = mat(**k)
open(d + '/ajuste.txt', 'w').write(' '.join(str(x) for x in mv.get('ajuste') or [.08, 1, 0, 0, 0, 0, .55]))
with open(d + '/cena.raio', 'wb') as f:
    w = lambda *a: f.write(struct.pack('<' + 'i' * len(a), *a)); w(len(tex), len(mats), len(objs), len(mv['malhas']), len(mv['fios']), RUG)
    for (W, H), s, by in tex: w(W, H, int(s)); f.write(by)
    f.write(np.array(mats, np.float32).tobytes())
    for nm, m, M, V, N, U, I in objs: f.write(nm.encode()[:47].ljust(48, b'\0')); w(m, len(V), len(I)); f.write(M.astype(np.float32).tobytes() + V.tobytes() + N.tobytes() + U.tobytes() + I.tobytes())
    for m in mv['malhas']: f.write(m['nome'].encode().ljust(48, b'\0')); w(MA[m['nome']], m['v'], m['i'] // 3, m['oi'], m['ou'], m.get('os', -1))
    for m in mv['fios']: f.write(m['nome'].encode().ljust(48, b'\0')); w(m['fios'], m['pontos'], m['o'])
nomes = {}; [nomes.setdefault(o[0], []).append(i) for i, o in enumerate(objs)]; vivo = {}
with open(d + '/mov.raio', 'wb') as f:
    Q = sorted(mv['quadros'], key=int); f.write(struct.pack('<i', len(Q)))
    for q in Q:
        r = mv['quadros'][q]; vivo.update(r['obj']); c = r.get('ceu', dict(forca=.1, cor=[.28, .45, 1], giro=40)); L = [(i, l) for i, l in enumerate(sorted(r['luz'].items())) if l[1]['w'] > 0]; x = [*sum(r['cam'], []), r['lente'], r['sensor'], r['foco'], r['f'], r['expo'], r['cansaco'], *sum(r['cabeca'], []), c['forca'], *c['cor'], math.radians(c['giro']), r.get('led_forca', 2.4), *r.get('rugas', [0, 0, 0, 0])]
        lz = []
        for i, (nm, l) in L: lz += [i, dict(AREA=0, SPOT=1, POINT=2, SUN=3)[l['t']], l['w'], *l['cor'], *sum(l['m'], []), l['a'], l['b'] or l['a'], l.get('raio', .026), l.get('cone', math.radians(150)), l.get('borda', .6), l.get('reflete', 0 if nm == 'luz_janela' else 1)]
        mo = [(i, M) for nm, M in vivo.items() for i in nomes.get(nm, [])]; so = [i for nm in r['some'] for i in nomes.get(nm, [])]; le = [(i, v) for nm, v in r['led'].items() for i in nomes.get(nm, [])]
        f.write(struct.pack('<5i', int(q), len(L), len(mo), len(so), len(le)) + np.array(x + lz, np.float32).tobytes()); [f.write(struct.pack('<i', i) + np.array(M, np.float32).tobytes()) for i, M in mo]; f.write(np.array(so, np.int32).tobytes()); [f.write(struct.pack('<if', i, v)) for i, v in le]
# céu: imagem .hdr reduzida (1024 x 512), luz linear
hd = next((mv['quadros'][q]['ceu'].get('img') for q in mv['quadros'] if mv['quadros'][q].get('ceu', {}).get('img')), '')
def le_hdr(f):
    b = open(f, 'rb').read(); i = b.index(b'\n\n') + 2; j = b.index(b'\n', i); _, h, _, w = b[i:j].split(); h, w = int(h), int(w); d = np.frombuffer(b, np.uint8, offset=j + 1); o = np.empty((h, w, 4), np.uint8); k = 0
    for y in range(h):
        k += 4
        for c in range(4):
            x = 0
            while x < w:
                n = int(d[k]); k += 1
                if n > 128: n -= 128; o[y, x:x + n, c] = d[k]; k += 1
                else: o[y, x:x + n, c] = d[k:k + n]; k += n
                x += n
    return o[..., :3].astype(np.float32) * np.exp2(o[..., 3:].astype(np.float32) - 136) * (o[..., 3:] > 0)
if hd and os.path.exists(hd):
    im = le_hdr(hd); k = 1 if 'vialactea' in hd else im.shape[1] // 1024                              # estrelas precisam da imagem inteira
    if k > 1: im = im[:512 * k, :1024 * k].reshape(512, k, 1024, k, 3).mean((1, 3))
    open(d + '/ceu.raio', 'wb').write(struct.pack('<ii', im.shape[1], im.shape[0]) + im.astype(np.float32).tobytes())
print('PRONTO', len(tex), 'texturas', len(mats), 'materiais', len(objs), 'objetos', sum(len(o[6]) for o in objs), 'triângulos', len(Q), 'quadros', os.path.getsize(d + '/cena.raio') >> 20, 'MB')
