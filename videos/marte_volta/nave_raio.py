"""Leva a nave para o motor RAIO: python3 nave_raio.py cameras.json terra|marte pasta_dos_dados
A nave fica parada e a câmera anda (assim a memória entre quadros funciona). O planeta entra como céu, para refletir no casco."""
import sys, json, struct, os, math, subprocess, shutil, numpy as np
from PIL import Image
cj, pla, D = sys.argv[1:4]; AQ = os.path.dirname(os.path.abspath(__file__)); os.makedirs(D, exist_ok=True); Q = json.load(open(cj)); T2B = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]); col = lambda e: np.array(e).reshape(4, 4).T; Image.MAX_IMAGE_PIXELS = None
b = open(AQ + '/../biblioteca3d/veiculos/nave_viagem/nave_viagem.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); R = J['scenes'][0]['nodes']; J['nodes'].append(dict(name='giro', matrix=Q[0]['nave'], children=R)); J['scenes'][0]['nodes'] = [len(J['nodes']) - 1]
for m in J['materials']:
    if m['name'] == 'janela': m['name'] = 'luz_janela'
j = json.dumps(J).encode(); j += b' ' * (-len(j) % 4); r = b[20 + n:]; open(D + '/quarto.glb', 'wb').write(b[:8] + struct.pack('<II', 20 + len(j) + len(r), len(j)) + b'JSON' + j + r)
L = lambda M: [[float(x) for x in l] for l in M]; quadros = {}
def olha(d, p=(0, 0, 0)):   # matriz de lâmpada com o eixo Z para d
    z = np.array(d) / np.linalg.norm(d); x = np.cross([.1, .2, 1.], z); x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, p; return M
for i, q in enumerate(Q):
    s = T2B[:3, :3] @ np.array(q['sol']); fogo = (T2B @ col(q['nave']) @ np.array([0, 0, 33, 1.]))[:3]; lz = dict(sol=dict(t='SUN', w=5.2, cor=[1, .95, .88], m=L(olha(s, s * 60)), a=1, b=1))
    if any(x['fogo'] > 0 for x in Q): lz['z_fogo'] = dict(t='POINT', w=9000. * q['fogo'] + 1e-3, cor=[.50, .70, 1.], m=L(olha([0, 0, 1], fogo)), a=1, b=1, raio=1.2, reflete=1)
    quadros[str(i)] = dict(cam=L(T2B @ col(q['cam'])), lente=18 / (math.tan(math.radians(q['fov'] / 2)) * 16 / 9), sensor=36., foco=40., f=1e4, expo=0., cansaco=0., cabeca=L(np.eye(4)), ceu=dict(forca=1., cor=[1, 1, 1], giro=0.), luz=lz, obj={}, some=[], led={}); open(D + f'/q{i:05d}.bin', 'wb').close()
json.dump(dict(malhas=[], fios=[], quadros=quadros, ajuste=[.5, 0, 0, 0, 0, 0, .55, 1]), open(D + '/mov.json', 'w')); [open(D + '/' + f, 'wb').close() for f in ('ator.bin', 'fios.bin')]
subprocess.run([sys.executable, AQ + '/../biblioteca3d/raio/prepara.py', D], check=True)
# céu do RAIO: o planeta visto da nave (cor real, luz do Sol, nuvens e a faixa azul do ar)
W, H = 1024, 512; u, v = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H); a, e = (.5 - u) * 2 * np.pi, (.5 - v) * np.pi; d = np.stack([np.cos(e) * np.cos(a), np.sin(e), -np.cos(e) * np.sin(a)], -1); q = Q[len(Q) // 2]; oc = np.array(q['oc']); S = np.array(q['sol']); B = d @ oc; K = B * B - (oc @ oc - 1); ok = (K > 0) & (B < 0); t = -B - np.sqrt(np.maximum(K, 0)); p = oc + d * t[..., None]; l = p @ np.array(q['rot']).reshape(3, 3); uu = np.arctan2(-l[..., 2], l[..., 0]) / (2 * np.pi) + .5; vv = .5 - np.arcsin(np.clip(l[..., 1], -1, 1)) / np.pi
def tex(n, w=2048): i = Image.open(f'{AQ}/midia/{n}.jpg'); m = np.asarray(i.convert('RGB').resize((w, w // 2), Image.BOX), np.float32) / 255; return m[np.clip((vv * w / 2).astype(int), 0, w // 2 - 1), (uu * w).astype(int) % w]
lin = lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); dif = np.clip(p @ S, 0, 1)[..., None]; vista = np.clip(-(p * d).sum(-1), 0, 1)[..., None]
if pla == 'terra': c = lin(tex('terra_cor')) + tex('terra_mar') * np.array([.005, .02, .05]); nu = np.clip((tex('terra_nuvens') - .17) / .75, 0, 1); c = c * (1 - nu) + .8 * nu; im = c * dif * 2.3 + np.array([.05, .13, .34]) * dif * (1.1 - vista) ** 1.5 * 1.6 + np.array([.03, .07, .17]) * dif
else: im = lin(tex('marte_cor')) * dif * 2.9
im = np.where(ok[..., None], im, .012 if pla == 'terra' else np.array([.10, .085, .075]))      # em Marte, um pouco de luz no lado da sombra para a marca ser lida
im = im.astype(np.float32); open(D + '/ceu.raio', 'wb').write(struct.pack('<ii', W, H) + im.tobytes()); Image.fromarray((np.clip(im, 0, 1) ** .4545 * 255).astype(np.uint8)).save(D + '/ceu.png'); print('CEU', im.max(), ok.mean())
