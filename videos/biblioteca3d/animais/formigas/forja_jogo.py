"""Transforma a formiga do Short (fonte/formiga.py + fonte/anda.py) em modelo de JOGO: malha leve + andar gravado, para 6 espécies.
Uso: python3 forja_jogo.py [pasta_do_agx.lut]   ->  jogo/bruto_* (a malha ainda sem simplificar), jogo/ossos.bin e as texturas .webp
Depois: node simplifica.mjs  ->  jogo/formiga.bin + jogo/formiga.json
Eixos no jogo: frente = +z, cima = +y, 1 unidade = 1 cm. Cada peça do corpo é rígida; cada quadro gravado guarda 38 matrizes 3x4."""
import sys, os, json, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI + '/fonte'); os.chdir(AQUI + '/fonte')
import formiga as F, anda as A
from PIL import Image
SAI = AQUI + '/jogo/'; NP = len(A.NOMES); IX = A.IX
# cab/gas/tor/man = tamanho da cabeça, do abdome, do tórax e das mandíbulas; perna = comprimento das pernas
ESPECIES = dict(
    cortadeira=dict(cab=1.24, gas=.82, tor=1.05, man=1.15, perna=1.06, cores=dict(cab=0x8a3d1c, tor=0x7d3418, gas=0x5e2412, perna=0x94451f, mand=0x3a140a, ant=0xa8552a)),
    lavape=dict(cab=.94, gas=.98, tor=.94, man=.9, perna=.92, cores=dict(cab=0xa8361a, tor=0xb23d1c, gas=0x24100c, perna=0xb84a22, mand=0x4a160a, ant=0xc45a2c)),
    domestica=dict(cab=.92, gas=1.02, tor=.86, man=.75, perna=1.04, cores=dict(cab=0x2e1c14, tor=0x4a3020, gas=0xd8b887, perna=0xd9bd8e, mand=0x6a4a30, ant=0xdcc296)),
    correicao=dict(cab=1.2, gas=.84, tor=.98, man=1.75, perna=1.16, cores=dict(cab=0xc98a48, tor=0x5a2c16, gas=0x7a3d1c, perna=0x6e3a1c, mand=0x2c0e06, ant=0x8a4a24)),
    tecela=dict(cab=1.0, gas=.86, tor=.86, man=1.1, perna=1.24, cores=dict(cab=0xc4742a, tor=0xc87a2e, gas=0x9aa83c, perna=0xd08a3c, mand=0x6a2c10, ant=0xd89a4c)),
    carpinteira=dict(cab=1.14, gas=1.14, tor=1.06, man=1.05, perna=1.02, cores=dict(cab=0x15110f, tor=0x1c1512, gas=0x0f0c0c, perna=0x2a1812, mand=0x0c0808, ant=0x3a2018)))
MATS = ['quit_cab', 'quit_tor', 'quit_gas', 'quit_perna', 'quit_mand', 'quit_ant', 'olho']
EIXO = np.array([[-1., 0, 0], [0, 0, 1], [0, 1, 0]])
CLIPES = [('andar', 20), ('carregar', 20), ('parado', 28), ('trabalhar', 16), ('agitar', 14), ('agarrar', 16)]
def grava(nome, n, b, e):
    """matrizes [n, NP, 3, 4] de um ciclo que emenda"""
    anda = nome in ('andar', 'carregar', 'agitar'); per = 1.; vel = A.Bando.PASSO / per; T = np.linspace(-6, 12, 1801); X = np.zeros((1, len(T))); Y = (T * vel if anda else T * 0)[None]
    b.trilho(T, X, Y, X * 0); D = per if anda else (2.4 if nome == 'parado' else 1.0); M = []
    for i in range(2 * n):
        t = i / n * D; w = 2 * np.pi * i / n; c = np.zeros((1, 2)); k = {}
        if nome == 'carregar': c[:] = [[.42, 0]]; k = dict(mand=np.array([.34]))
        if nome == 'trabalhar': c[:] = [[-.10 + .30 * np.sin(w), .10 * np.sin(w * 2)]]; k = dict(mand=np.array([.28 + .28 * np.sin(w * 2)]), alt=np.array([-.03 + .02 * np.sin(w)]))
        if nome == 'agitar': k = dict(alt=np.array([.17]), mand=np.array([.2 + .2 * np.sin(w)]))
        if nome == 'agarrar': k = dict(alt=np.array([-.085]))
        k['alt'] = k.get('alt', np.zeros(1)) + .05 * (e['perna'] - 1) * 3; b.quadro(t, cab=c, **k); R, P = b.R[0].copy(), b.P[0].copy(); P[:, 1] -= np.interp(t, T, Y[0]) if anda else 0
        pc, hs = P[IX['cabeca']].copy(), e['cab']
        for q in A.NOMES:                                                              # proporções da espécie
            j = IX[q]
            if q == 'cabeca': R[j] *= hs
            elif q.startswith('mand'): P[j] = pc + (P[j] - pc) * hs; R[j] = R[j] * hs * np.array([1 if e['man'] <= 1.2 else 1.05, e['man'], 1])[None]
            elif q[:-1] in ('escapo', 'fun0', 'fun1', 'fun2'): P[j] += R[IX['cabeca']] @ (F.ANT * [1 if q[-1] == 'D' else -1, 1, 1]) * (1 - 1 / hs)
            elif q == 'gaster': R[j] *= e['gas']
            elif q == 'torax': R[j] *= e['tor']
            elif q[:5] in ('femur', 'tibia', 'tarso'): R[j] = R[j] * np.array([1, e['perna'], 1])[None]
        M.append(np.concatenate([EIXO @ R, (P @ EIXO.T)[..., None]], -1))
    M = np.array(M); s = (np.arange(n) / n)[:, None, None, None]; s = s * s * (3 - 2 * s); return M[n:] * (1 - s) + M[:n] * s      # fim de um ciclo derrete no começo: sem salto
def malha(nivel):
    m = A.Modelo(nivel).m; V, N, J, K, I = [], [], [], [], []; k = 0
    for nm in MATS:
        if nm not in m: continue
        v, n, u, i, j = m[nm]; V.append(v); N.append(n); J.append(j); K.append(np.full(len(v), MATS.index(nm))); I.append(i + k); k += len(v)
    return [np.concatenate(q) for q in (V, N, J, K, I)]
def ossos():
    fem, tib, tar, rep = list(F.FEM), list(F.TIB), list(F.TAR), A.Bando.REPOUSO.copy(); saida = []
    for nome, e in ESPECIES.items():
        F.FEM, F.TIB, F.TAR = ([x * e['perna'] for x in L] for L in (fem, tib, tar)); A.Bando.REPOUSO = rep * e['perna']; b = A.Bando(2, 1, lambda x, y: np.zeros_like(np.asarray(x, float)), seed=3); b.tam[:] = 1; b.fase[:] = 0
        for c, n in CLIPES: saida.append(grava(c, n, b, e))
    return np.concatenate(saida)
def texturas(lut):
    os.environ['HOME'] = '/tmp/forja_formiga'; os.makedirs('/tmp/forja_formiga/.local/share/raio/bin', exist_ok=True); open('/tmp/forja_formiga/.local/share/raio/bin/agx.lut', 'wb').write(open(lut, 'rb').read()); import cenario as C
    t, n = C.tex_terra(1024); Image.fromarray(t).save(SAI + 'terra.webp', quality=82); Image.fromarray(n).resize((512, 512), Image.LANCZOS).save(SAI + 'terra_n.webp', quality=70); Image.fromarray(C.tex_capim(256)).save(SAI + 'capim.webp', quality=84)
    W = Image.new('RGB', (256 * 5, 512)); [W.paste(Image.open(f'tex/seca{i}.jpg').convert('RGB').resize((256, 512), Image.LANCZOS), (256 * i, 0)) for i in range(5)]; W.save(SAI + 'secas.webp', quality=84)
    c = C.ceu_jardim(1024, 512); c = c / (1 + c * .28); el = (90 - (np.arange(512) + .5) / 512 * 180)[:, None, None]; k = np.clip((3 - el) / 5, 0, 1); c = c * (1 - k) + C.lin(0xb9c8a2) * k; Image.fromarray(C.srgb8(c)).save(SAI + 'ceu.webp', quality=88)
if __name__ == '__main__':
    os.makedirs(SAI, exist_ok=True); O = ossos(); L = np.concatenate([O, np.zeros(0).reshape(0, NP, 3, 4)]).astype(np.float16); L.tofile(SAI + 'ossos.bin'); a, b = malha(1), malha(2)
    for nm, q in (('perto', a), ('longe', b)):
        for k, arr, t in zip(('v', 'n', 'j', 'm', 'i'), q, (np.float32, np.float32, np.uint8, np.uint8, np.uint32)): arr.astype(t).tofile(f'{SAI}bruto_{nm}_{k}')
    ini = 0; cl = {}
    for c, n in CLIPES: cl[c] = [ini, n]; ini += n
    json.dump(dict(pecas=A.NOMES, clipes=cl, quadros=ini, passo=A.Bando.PASSO, especies=list(ESPECIES), cores={k: [e['cores'][q] for q in ('cab', 'tor', 'gas', 'perna', 'mand', 'ant')] + [0x050404] for k, e in ESPECIES.items()}), open(SAI + 'formiga.json', 'w')); print(O.shape, len(a[4]), len(b[4])); texturas(sys.argv[1] if len(sys.argv) > 1 else AQUI + '/../../raio/agx.lut')
