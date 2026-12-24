# Linha do tempo de "5 casos reais em que um animal era a pista" (16:9, voz do dono).
# Cada plano começa numa PALAVRA do roteiro (âncora), não num tempo: antes da voz chegar o tempo é estimado; com palavras.json
# (transcrição com tempos da voz cortada) os mesmos planos caem no lugar certo sozinhos. As âncoras são procuradas em ordem, sempre para a frente.
#   S('esse tubarão', 'aquario_agita', ini=0)  cena 3D (js/c_*.js), quadros em midia/<cena>; ini/fim = quadros usados; pb=1 preto e branco; vel
#   F('ancora', 'dingo_7', 'in')               foto com movimento lento      G('ancora', 'mapa', ...)  gráfico 2D (js/g_casos.js)
#   T('ancora', 'TÍTULO', 'sub', 'nome')       título grande                 M(...)  marcas de silêncio e efeitos (som.py)
# d= atraso em segundos em relação à palavra (negativo = antes). sec = número do caso; tr='chicote' troca de caso; p=1 perigo.
import json, os, re, sys, difflib, unicodedata
AQUI = os.path.dirname(os.path.abspath(__file__)); J = lambda f: os.path.join(AQUI, f)
nor = lambda s: re.sub(r'[^a-z0-9]', '', ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c)))

# ------------------------------------------------------------------ palavras do roteiro, com tempo
def fala():
    s = open(J('falado.md' if os.path.exists(J('falado.md')) else 'roteiro.md')).read(); s = s[s.index('### Abertura'):s.index('## Nomes para buscar')]
    return [l.strip() for l in s.split('\n') if l.strip() and l[0] not in '>#-']
PAR = fala(); PAL = []            # [palavra normalizada, texto, início]
t = 0.35
for l in PAR:
    for w in l.split():
        n = nor(w)
        if not n: continue
        PAL.append([n, w, round(t, 3)]); t += 0.17 + 0.030 * len(n) + (0.42 if w[-1] in '.?!”' else 0.18 if w[-1] in ',:' else 0)
    t += 0.30
FIM = round(t + 1.2, 2); REAL = os.path.exists(J('palavras.json'))
if REAL:                          # encaixa o roteiro na transcrição; palavra que não bateu ganha tempo entre as vizinhas
    d = json.load(open(J('palavras.json'))); W = [(nor(x[0]), x[1]) for x in d['P'] if nor(x[0])]; FIM = d['fim']; ok = {}
    for b in difflib.SequenceMatcher(None, [p[0] for p in PAL], [w[0] for w in W], autojunk=False).get_matching_blocks():
        for k in range(b.size): ok[b.a + k] = W[b.b + k][1]
    I = sorted(ok); print(f'{len(ok)}/{len(PAL)} palavras do roteiro achadas na voz')
    for i, p in enumerate(PAL):
        if i in ok: p[2] = ok[i]; continue
        a = max((k for k in I if k < i), default=None); b = min((k for k in I if k > i), default=None)
        p[2] = ok[b] if a is None else ok[a] + .2 * (i - a) if b is None else ok[a] + (ok[b] - ok[a]) * (i - a) / (b - a)
def achar(frase, de):
    q = [nor(x) for x in frase.split()]; q = [x for x in q if x]
    for i in range(de, len(PAL) - len(q) + 1):
        if all(PAL[i + k][0] == q[k] for k in range(len(q))): return i
    if os.environ.get('TODAS'): print('SEM ÂNCORA:', frase, '| perto de:', ' '.join(p[1] for p in PAL[de:de + 14])); return de   # lista todas de uma vez, não grava
    raise SystemExit(f'âncora não achada depois da palavra {de} ({" ".join(p[1] for p in PAL[de:de + 8])}...): {frase}')
P, TT, MK, cur, curT = [], [], [], 0, 0
def _a(anc, d):
    global cur
    i = achar(anc, cur) if anc else 0; cur = i; d['t0'] = round(max(0, (PAL[i][2] if anc else 0) + d.pop('d', -0.08)), 3); P.append(d)
def S(anc, src, ini=0, **o): _a(anc, dict(k='seq', src=src, ini=ini, **o))
def F(anc, f, kb='in', **o): _a(anc, dict(k='foto', f='i:' + f, kb=kb, **o))
def G(anc, g, **o): _a(anc, dict(k='g', g=g, **o))
def T(anc, txt, sub='', tipo='termo', dur=2.8, d=0.0):
    global curT
    curT = achar(anc, curT); TT.append(dict(t0=round(PAL[curT][2] + d, 2), dur=dur, txt=txt, sub=sub, tipo=tipo))
curM = 0
def M(anc, tipo, d=0.0, fim=None, **o):          # marca de som: tipo 'silencio' (até a âncora fim) ou nome de efeito
    global curM
    curM = achar(anc, curM); m = dict(t=round(PAL[curM][2] + d, 3), tipo=tipo, **o)
    if fim: m['t1'] = round(PAL[achar(fim, curM + 1)][2] - 0.05, 3)
    MK.append(m)
MU, curU = [], 0
def MUS(anc, faixa, de=0, d=0.0):          # troca de trilha nesta palavra (faixa = arquivo mp3, de = segundo em que entra; None = sem música)
    global curU
    curU = achar(anc, curU) if anc else 0; MU.append(dict(t=round(max(0, PAL[curU][2] + d) if anc else 0, 2), faixa=faixa, de=de))
C = 'chicote'
exec(open(J('planos.py')).read())
P.sort(key=lambda p: p['t0'])
for a, b in zip(P, P[1:] + [dict(t0=FIM)]): a['t1'] = b['t0']
P[0]['t0'] = 0; sec = 0
for p in P: sec = p.get('sec', sec); p['sec'] = sec
for i, x in enumerate(TT): x['t1'] = round(min(x['t0'] + x['dur'], TT[i + 1]['t0'] - 0.1 if i + 1 < len(TT) else FIM), 2)
for x in TT:                                   # o título sai junto com a cena dele, se já deu tempo de ler (1,6 s)
    c = [q['t0'] for q in P if x['t0'] + 1.6 <= q['t0'] < x['t1']]
    if c: x['t1'] = round(c[-1], 2)
if os.environ.get('TODAS'): sys.exit()
json.dump(dict(fim=FIM, planos=P, titulos=TT, marcas=MK, musica=MU, real=REAL), open(J('linha.json'), 'w'), ensure_ascii=False, indent=0)
if __name__ == '__main__':
    print(len(P), 'planos;', len(TT), 'títulos; fim', FIM, 's; média', round(FIM / len(P), 2), '| voz real' if REAL else '| tempo estimado')
    print('curtos (<1.4 s):', [(p.get('src') or p.get('f') or p['g'], round(p['t0'], 1), round(p['t1'] - p['t0'], 1)) for p in P if p['t1'] - p['t0'] < 1.4])
    print('longos (>7.5 s):', [(p.get('src') or p.get('f') or p['g'], round(p['t0'], 1), round(p['t1'] - p['t0'], 1)) for p in P if p['t1'] - p['t0'] > 7.5])
    DUR = {m[0]: float(m[1]) for f in os.listdir(J('js')) if f.startswith('c_') for m in re.findall(r'^  ([a-z0-9_]+): \{ dur: ([0-9.]+)', open(J('js/' + f)).read(), re.M)}
    DUR.update({f'mesa_caso{k}': 6 for k in range(1, 6)})
    lento = []
    for p in P:
        if p['k'] != 'seq': continue
        n = (p.get('fim') or DUR.get(p['src'], 6) * 30) - p['ini']; v = n / 30 / (p['t1'] - p['t0'])
        if v < 0.72: lento.append((p['src'], round(p['t0'], 1), round(p['t1'] - p['t0'], 1), round(v, 2)))
    print('câmera lenta demais (<0.72x):', lento)
