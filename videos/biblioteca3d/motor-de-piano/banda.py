"""A BANDA do motor: violino, sopros, bateria e os outros instrumentos.

Quem usa é o piano.py. Aqui ficam: os nomes que o texto aceita, a leitura das linhas de
bateria, e o som. As gravações estão em sons/<instrumento>/ e a tabela em sons/banda.json.
"""
import json, os, re, subprocess, unicodedata
from fractions import Fraction as F
from functools import lru_cache
import numpy as np

SR = 48000
SONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sons')

# nome: (nota mais grave, mais aguda, oitava quando o texto não diz, lugar no palco -1 esquerda .. 1 direita, quanto demora pra calar)
INST = {
    'violino': (55, 100, 4, -.22, .14), 'violinos': (55, 89, 4, -.38, .2), 'viola': (48, 89, 4, .16, .2),
    'violoncelo': (36, 79, 3, .32, .2), 'contrabaixo': (28, 62, 2, .3, .16), 'harpa': (24, 103, 4, -.4, .9),
    'flauta': (59, 98, 5, -.12, .1), 'oboe': (58, 91, 4, .1, .09), 'clarinete': (50, 91, 4, -.18, .09), 'fagote': (34, 74, 3, .18, .09),
    'trompete': (52, 86, 4, .22, .1), 'trompa': (33, 79, 3, -.3, .13), 'trombone': (34, 68, 3, .34, .11), 'tuba': (28, 64, 2, .24, .12),
    'sinos': (77, 108, 5, -.26, 1.5), 'xilofone': (65, 108, 5, .2, .4), 'timpano': (38, 58, 2, .05, .5),
}
# grupo: cada nota vai pro instrumento da altura dela
GRUPO = {'cordas': ((36, 'contrabaixo'), (53, 'violoncelo'), (65, 'viola'), (999, 'violinos')),
         'metais': ((40, 'tuba'), (53, 'trombone'), (65, 'trompa'), (999, 'trompete')),
         'madeiras': ((50, 'fagote'), (62, 'clarinete'), (74, 'oboe'), (999, 'flauta'))}
NOME = [('contrabaixo|baixo acustico|double bass|contrabass|upright bass', 'contrabaixo'), ('violoncelos?|cellos?|celos?', 'violoncelo'), ('violinos|violins', 'violinos'),
        ('violino|violin|fiddle', 'violino'), ('violas?', 'viola'), ('harpa|harp', 'harpa'), ('flautas?|flutes?', 'flauta'), ('oboes?', 'oboe'),
        ('clarinetes?|clarinetas?|clarinets?', 'clarinete'), ('fagotes?|bassoons?', 'fagote'), ('trompetes?|trumpets?|pistao', 'trompete'),
        ('trompas?|french horns?|horns?', 'trompa'), ('trombones?', 'trombone'), ('tubas?', 'tuba'), ('sinos?|sininhos?|glockenspiel|carrilhao', 'sinos'),
        ('xilofone|xylophone', 'xilofone'), ('timpanos?|timpani', 'timpano'), ('cordas|strings|orquestra de cordas', 'cordas'), ('metais|brass', 'metais'), ('madeiras|woodwinds?|sopros', 'madeiras')]
NOME = [(re.compile(rf'\b(?:{a})\b'), b) for a, b in NOME]
JEITO = {'pizz': 'pizz', 'pizzicato': 'pizz', 'pizzicatto': 'pizz', 'beliscado': 'pizz', 'dedilhado': 'pizz', 'trem': 'trem', 'tremolo': 'trem', 'tremulo': 'trem', 'tremendo': 'trem',
         'arco': 'longo', 'longo': 'longo', 'ligado': 'longo', 'legato': 'longo', 'staccato': 'curto', 'stacato': 'curto', 'spiccato': 'curto', 'curto': 'curto'}
NAO_TEM = re.compile(r'\b(sax\w*|guitarr?a\w*|violao|cavaquinho|ukulele|banjo|sanfona|acordeao|gaita|orgao|sintetizador|synth\w*|coral|coro|voz|vocal|choir|baixo eletrico|electric bass|guitar)\b')


def sem_acento(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if not '\u0300' <= c <= '\u036f')


def instrumento(nome):
    """'violinos pizzicato' -> ('violinos', 'pizz'); nome que não é da banda -> ('piano', None)."""
    n = sem_acento(nome).lower()
    if re.search(r'\bpiano\b', n):
        return 'piano', None
    q = next((b for a, b in NOME if a.search(n)), None)
    if not q:
        return 'piano', None
    j = next((JEITO[p] for p in re.split(r'\W+', n) if p in JEITO), 'longo')
    return q, j


def so_instrumento(nome):
    """O nome inteiro é um instrumento ('violino 2', 'trompa solo'), e não uma parte ('solo de violino')."""
    q, _ = instrumento(nome)
    if q == 'piano':
        return False
    s = nome
    for a, _ in NOME:
        s = a.sub(' ', s)
    return all(p in JEITO or re.fullmatch(r'\d+|i{1,3}|solo|primeiro|segundo|grave|agudo', p) for p in s.split())


def quem(inst, n):
    return next(q for teto, q in GRUPO[inst] if n < teto) if inst in GRUPO else inst


def alcance(inst):
    if inst in GRUPO:
        qs = [q for _, q in GRUPO[inst]]
        return min(INST[q][0] for q in qs), max(INST[q][1] for q in qs)
    return INST[inst][:2] if inst in INST else (21, 108)


def cabe(inst, n):
    """Leva a nota pra dentro do alcance do instrumento, de oitava em oitava."""
    a, b = alcance(inst)
    while n < a:
        n += 12
    while n > b:
        n -= 12
    return n


def oitava(inst):
    return {'cordas': 4, 'metais': 3, 'madeiras': 4}.get(inst) or INST[inst][2]


# ---------------------------------------------------------------- leitura da bateria

FORCA = {'ppp': 16, 'pp': 30, 'p': 45, 'mp': 58, 'mf': 72, 'f': 92, 'ff': 110, 'fff': 122}     # igual ao piano.py

PECA = [('chimbal-aberto', 'chimbal aberto|contratempo aberto|hi ?hat aberto|open hi ?hat|open hat'), ('chimbal-pe', 'chimbal (?:com o |no |de )?pe|pedal hi ?hat'),
        ('chimbal', 'chimbal(?: fechado)?|contratempo|hi ?hat|closed hi ?hat|hh|hat'), ('tom-agudo', 'tom ?(?:agudo|alto|1)|high tom|hi tom'),
        ('tom-grave', 'tom ?(?:grave|baixo|2)|surdo|floor tom|low tom|tom|tons|toms'), ('bumbo', 'bumbo|zabumba|kick|bass drum|bombo'), ('caixa', 'caixa|snare|tarol'),
        ('aro', 'aro|cross ?stick|rim ?shot|rim'), ('prato', 'pratos?|crash|ataque|cymbal'), ('conducao', 'conducao|prato (?:de )?conducao|ride'), ('cupula', 'cupula|sino do prato|ride bell'),
        ('chocalho', 'chocalho|ganza|shaker|maracas?'), ('pandeiro', 'pandeiro|pandeirola|meia ?lua|tambourine'), ('triangulo-abafado', 'triangulo (?:abafado|fechado)|muted triangle'),
        ('triangulo', 'triangulo(?: aberto)?|triangle'), ('cowbell', 'cowbell|sineta|campana|agogo'), ('claves', 'claves?|bloco|wood ?block|clique|click')]
PECA = [(p, re.compile(rf'^(?:{r})$')) for p, r in PECA]
PECAS = [p for p, _ in PECA]
RE_KIT = re.compile(r'^(bateria|batera|drums?|drum ?kit|percussao|percussion|ritmo|batida|beat)( \d+)?$')
RE_GRADE = re.compile(r'^[xXoO.\-_*|\s\d×@a-zA-Z<>:]+$')
# x normal, X forte, o fraquinho. Cada batida tem 4 quadradinhos (jazz: 3; valsa: compasso de 3 batidas)
RITMO = {
    'rock': (4, {'chimbal': 'X.x.X.x.X.x.X.x.', 'caixa': '....X.......X...', 'bumbo': 'X.......X.x.....'}),
    'pop': (4, {'chimbal': 'X.x.X.x.X.x.X...', 'chimbal-aberto': '..............x.', 'caixa': '....X.......X...', 'bumbo': 'X.....x.X.......'}),
    'balada': (4, {'chimbal': 'x.o.x.o.x.o.x.o.', 'aro': '....x.......x...', 'bumbo': 'x.......x.o.....'}),
    'disco': (4, {'chimbal': 'x.o.x.o.x.o.x.o.', 'chimbal-aberto': '..x...x...x...x.', 'caixa': '....X.......X...', 'bumbo': 'X...X...X...X...'}),
    'funk': (4, {'chimbal': 'X.xxX.x.X.xxX.x.', 'caixa': '....X..o.o..X..o', 'bumbo': 'X.x.......x..x..'}),
    'samba': (4, {'chocalho': 'XoxxXoxxXoxxXoxx', 'caixa': 'x.ox.o.xo.x.xo.x', 'bumbo': 'x..oX..ox..oX..o', 'tom-grave': '....x.......X...'}),
    'bossa': (4, {'chimbal': 'x.o.x.o.x.o.x.o.', 'aro': 'x..x..x...x..x..', 'bumbo': 'x..ox..ox..ox..o'}),
    'baiao': (4, {'triangulo-abafado': 'xo.oxo.oxo.oxo.o', 'triangulo': '..x...x...x...x.', 'bumbo': 'X..x....X..x....', 'aro': '......x.......x.'}),
    'marcha': (4, {'caixa': 'X.ooX.o.X.ooXoxo', 'bumbo': 'X...x...X...x...', 'prato': '................'}),
    'epico': (4, {'tom-grave': 'X..x..x.X..x..x.', 'tom-agudo': '......x.......xx', 'bumbo': 'X.......X.......'}),
    'metronomo': (4, {'claves': 'X...x...x...x...'}),
    'jazz': (3, {'conducao': 'x..X.xx..X.x', 'chimbal-pe': '...x.....x..', 'bumbo': 'o..o..o..o..', 'caixa': '.....o......'}),
    'valsa': (4, {'bumbo': 'X...........', 'aro': '....x...x...', 'chimbal': 'x...o.o.o.o.'}),
    'virada': (4, {'caixa': 'X.xxXxxx........', 'tom-agudo': '........XxXx....', 'tom-grave': '............XxXX', 'bumbo': 'X...X...X...X...'}),
    'pausa': (4, {}),
}
APELIDO_RITMO = {'silencio': 'pausa', 'waltz': 'valsa', 'swing': 'jazz', 'bossa nova': 'bossa', 'bossanova': 'bossa', 'forro': 'baiao', 'xote': 'baiao', 'ballad': 'balada', 'march': 'marcha', 'epic': 'epico',
                 'fill': 'virada', 'metronome': 'metronomo', 'click': 'metronomo', 'reggae': 'balada', 'lenta': 'balada', 'dance': 'disco', 'eletronica': 'disco'}
PESO = {'x': 0, 'X': 20, 'O': 20, '*': 0, 'o': -26}


def peca(nome):
    n = re.sub(r'[\s_-]+', ' ', sem_acento(nome).lower()).strip()
    return next((p for p, r in PECA if r.match(n)), None)


def eh_grade(v):
    v = re.sub(r'@\S+|\s*[x×]\d+\s*$|\b\d+x\s*$', '', v).strip()
    return bool(v) and bool(re.fullmatch(r'[xXoO.\-_*|\s]+', v)) and bool(re.search('[xXoO*]', v))


def eh_bateria(nome, v):
    """A linha 'nome: v' é da bateria? (tom: Am é a tonalidade, tom: x..x é o tambor)"""
    if peca(nome):
        return eh_grade(v) or not v.strip()
    return bool(RE_KIT.match(nome)) and (not v.strip() or eh_grade(v) or any(_ritmo(p) or peca(p.rstrip('!').split(':')[0].split('+')[0]) for p in _palavras(v)))


def _ritmo(p):
    p = sem_acento(p).lower().rstrip('!')
    p = APELIDO_RITMO.get(p, p)
    return p if p in RITMO else None


def _palavras(v):
    v = re.sub(r'bossa nova', 'bossa', sem_acento(v), flags=re.I)
    v = re.sub(r'(chimbal|tom|triangulo)[ _](aberto|fechado|abafado|agudo|grave)', r'\1-\2', v, flags=re.I)
    return [q for q in (re.sub("['^]+$", '', p) for p in re.split(r'[\s,;]+', v.replace('|', ' '))) if q]      # o ! fica: é o acento


class Bateria:
    """Uma linha de bateria. Mais curta que a parte, ela se repete até o fim da parte."""
    inst = 'bateria'

    def __init__(s, nome):
        s.nome, s.t, s.ev, s.forca, s.modos, s.barras = nome, F(0), [], [[F(0), 'mf', None, 0]], [], [F(0)]
        s.comp, s.volta = F(4), []

    def vel(s, t):
        a = [f for f in s.forca if f[0] <= t][-1]
        v = FORCA[a[1]]
        return v + (FORCA[a[2]] - v) * float(min(1, (t - a[0]) / a[3])) if a[2] else v

    def bate(s, t, d, p, peso):
        s.ev.append([t, d, [PECAS.index(p)], peso, False])

    def ler(s, texto, comp, av, l, forca):
        s.comp = comp or F(4)
        rep, v = 1, texto.strip()
        m = re.search(r'(?:^|\s)(?:[x×](\d+)|(\d+)x)\s*$', v)
        so = peca(s.nome)
        if m and (so or not _ritmo(_palavras(v)[0]) or len(v[:m.start()].split()) > 1):
            q = re.sub(r'@\S+', '', v[:m.start()]).split()
            if so or not _ritmo(q[-1]):            # "rock x3 virada": aí o x3 é só do rock
                rep, v = min(64, int(m[1] or m[2])), v[:m.start()]
        for _ in range(rep):
            if eh_grade(v):
                s.grade(v, so or 'bumbo', comp, av, l, forca)
            else:
                s.nomes(v, comp, av, l, forca)

    def grade(s, v, p, comp, av, l, forca):
        for i, bar in enumerate(v.split('|')):
            pal = bar.split(); n = sum(len(x) for x in pal if x[0] != '@')
            if not n:
                continue
            passo = F(comp) / n if comp and '|' in v else F(1, 4)
            if comp and '|' in v and n not in (F(comp) * 4, F(comp) * 3, F(comp) * 2, F(comp), F(comp) * 8, F(comp) * 6):
                av(l, 'compasso', f'na linha "{s.nome}", um compasso tem {n} quadradinhos; dividi por igual (o normal é {int(F(comp) * 4)})')
            for x in pal:
                if x[0] == '@':
                    s.muda(x, forca, av, l); continue
                for c in x:
                    if c in PESO:
                        q = 'chimbal-aberto' if p == 'chimbal' and c in 'oO' else p
                        s.bate(s.t, passo, q, 0 if c == 'o' and q != p else PESO[c])
                    s.t += passo
            s.barras.append(s.t)

    def muda(s, x, forca, av, l):
        f = forca(x, s.t)
        if f:
            s.forca.append(f)
        else:
            av(l, 'peca', f'não entendi "{x}"')

    def nomes(s, v, comp, av, l, forca):
        """'rock x3 virada' (ritmos prontos, um compasso cada) ou 'bumbo:1 caixa+chimbal:.5' (peça por peça)."""
        ps, c, nao, dur = _palavras(v), F(comp or 4), [], F(1)
        i = 0
        while i < len(ps):
            p = ps[i]; i += 1
            if p[0] == '@':
                s.muda(p, forca, av, l); continue
            r = _ritmo(p)
            if r:
                k = 1
                m = i < len(ps) and re.fullmatch(r'[x×](\d+)|(\d+)x', ps[i])
                if m:
                    k = min(64, max(1, int(m[1] or m[2]))); i += 1
                por, linhas = RITMO[r]
                for _ in range(k):
                    if s.volta and s.volta[-1] == s.t and r not in ('virada', 'pausa'):
                        s.bate(s.t, F(1), 'prato', 6)
                    for q, g in linhas.items():
                        for j in range(int(c * por)):
                            x = g[j % len(g)]
                            if x in PESO:
                                s.bate(s.t + F(j, por), F(1, por), q, PESO[x])
                    s.t += c; s.barras.append(s.t)
                    if r == 'virada':
                        s.volta.append(s.t)
                continue
            m = re.fullmatch(r'([^:]+?)(?::([\d./]+))?(?:x(\d+))?(!*)', p)
            try:
                d = F(m[2]) if m and m[2] and '/' in m[2] else F(m[2]) if m and m[2] else dur
            except (ValueError, ZeroDivisionError):
                d = dur
            corpo = m[1] if m else p
            if re.fullmatch(r'-+|_+|pausa|silencio|\.+', corpo):
                dur = d; s.t += d; continue
            qs = [peca(x) for x in corpo.split('+')]
            if not all(qs) or not 0 < d <= 64:
                nao.append(p); continue
            dur, k = d, min(64, max(1, int(m[3] or 1)))
            for j in range(k):
                for q in qs:
                    s.bate(s.t + d * j / k, d / k, q, 14 if '!' in m[4] else 0)
            s.t += d
        if nao:
            av(l, 'peca', 'não entendi ' + ', '.join(f'"{x}"' for x in list(dict.fromkeys(nao))[:4]) + ' na bateria')

    def enche(s, L):
        """Repete a linha até a parte acabar."""
        if not s.t or s.t >= L:
            return
        c = s.t if s.t % s.comp == 0 else (s.t // s.comp + 1) * s.comp
        ev, fs, k = list(s.ev), list(s.forca), 1
        while k * c < L:
            if s.volta and s.volta[-1] == c:
                s.bate(k * c, F(1), 'prato', 6)
            s.ev += [[t + k * c, d, n, p, x] for t, d, n, p, x in ev if t + k * c < L]
            if any(f[0] > 0 for f in fs):
                s.forca += [[f[0] + k * c] + f[1:] for f in fs[1 if len(fs) > 1 and fs[1][0] == 0 else 0:]]
            k += 1
        s.t = L


# ---------------------------------------------------------------- som

@lru_cache(None)
def tabela():
    with open(os.path.join(SONS, 'banda.json')) as a:
        return json.load(a)


@lru_cache(None)
def abre(arq):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(SONS, arq + '.opus'), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True)
    if r.returncode or not r.stdout:
        raise RuntimeError(f'não consegui abrir o som {arq}: ' + r.stderr.decode()[:200])
    return np.frombuffer(r.stdout, 'f4').reshape(-1, 2)


@lru_cache(None)
def firme(arq, atq):
    """Gravação de nota longa com o volume mais parado: sem isso a emenda da nota comprida vira degrau."""
    x = abre(arq)
    B, W = 480, 34                                          # passos de 10 ms, janela de 0,34 s
    n = len(x) // B
    p = (x[:n * B] ** 2).sum(1).reshape(n, B).mean(1)
    w = np.hanning(W + 2)[1:-1]; w /= w.sum()
    e = np.sqrt(np.convolve(np.pad(p, W, mode='reflect'), w, 'same')[W:-W]) + 1e-9
    i = int((atq + .12) * 100)
    alvo = np.sqrt((e[i:i + 120] ** 2).mean())
    g = np.clip(alvo / e, .3, 3.5) ** .9
    g = 1 + (g - 1) * np.clip((np.arange(n) - atq * 100) / 20, 0, 1)
    return x * np.interp(np.arange(len(x)), np.arange(n) * B + B / 2, g)[:, None].astype('f4')


@lru_cache(None)
def sinc(T=24, fases=512):
    x = np.arange(T) - T // 2 + 1
    f = np.arange(fases + 1)[:, None] / fases
    w = np.sinc(x - f) * np.cos(np.pi * np.clip((x - f) / T, -.5, .5)) ** 2
    return (w / w.sum(1, keepdims=True)).astype('f4')


def afina(x, r):
    """Toca a gravação r vezes mais rápido (muda a altura)."""
    if abs(r - 1) < 1e-5:
        return x
    T = 24; S = sinc(T)
    pos = np.arange(int((len(x) - 1) / r)) * r
    i = pos.astype(int); fr = np.rint((pos - i) * 512).astype(int)
    y = np.pad(x, ((T // 2 - 1, T), (0, 0)))
    out = np.zeros((len(pos), 2), 'f4')
    for k in range(T):
        out += y[i + k] * S[fr, k][:, None]
    return out


def estica(x, e, n):
    """Nota mais comprida que a gravação: volta num ponto em que a onda é parecida, com emenda suave."""
    a, b, X = int(e['a'] * SR), int(e['b'] * SR), int(e['x'] * SR)
    X = min(X, len(x) - b, b - a)
    if n <= b + X or X < 100:
        return x[:n]
    w = np.linspace(0, 1, X, dtype='f4')
    g = 1 / np.sqrt(w ** 2 + (1 - w) ** 2 + 2 * max(0, e['par']) * w * (1 - w))
    emenda = x[b:b + X] * ((1 - w) * g)[:, None] + x[a:a + X] * (w * g)[:, None]
    volta = np.concatenate([emenda, x[a + X:b]])
    k = int(np.ceil((n - b) / len(volta)))
    return np.concatenate([x[:b]] + [volta] * k)[:n]


FORTE = ([16, 30, 45, 58, 72, 92, 110, 122], [-17, -12.5, -8.5, -5, -2, 1.5, 4, 5.5])         # força do toque -> dB
BATE = ([10, 16, 30, 45, 58, 72, 92, 110, 124], [-28, -24, -17, -12, -8, -4.5, -1, 1.5, 3])
SECAO = ('violinos', 'viola', 'violoncelo')
PECA_DB = {'bumbo': 0, 'caixa': -2, 'aro': -8, 'chimbal': -14, 'chimbal-aberto': -13, 'chimbal-pe': -15, 'tom-agudo': -2, 'tom-grave': -1, 'prato': -8, 'conducao': -14, 'cupula': -13,
           'chocalho': -15, 'pandeiro': -14, 'triangulo': -19, 'triangulo-abafado': -20, 'cowbell': -14, 'claves': -14}
MENOS_SALA = {'catedral': 'salao', 'salao': 'sala', 'sala': 'quarto'}      # bateria com eco demais vira lama


def palco(lado, onde):
    """Ganho de cada ouvido: desfaz o lado da gravação e põe o instrumento no lugar dele."""
    a = (onde + 1) * np.pi / 4
    return np.array([np.cos(a) * 10 ** (-lado / 40), np.sin(a) * 10 ** (lado / 40)], 'f4') * np.sqrt(2).astype('f4')


def acha(inst, jeito, n, camada, vez):
    """A gravação mais perto da nota, na força pedida. Nota repetida alterna duas gravações."""
    d = tabela()['instrumentos'][inst][jeito]
    e = min(d['sons'], key=lambda e: (abs(e['n'] - n) + (0 if e['c'] == camada else 2.5), e['r'] != vez % 2))
    return e, d['lado'], f'{inst}/{jeito}_{e["n"]:03d}_{e["c"]}{"ab"[e["r"]]}'


def soma(b, a, y):
    if a < 0:
        y, a = y[-a:], 0
    y = y[:max(0, len(b) - a)]
    b[a:a + len(y)] += y


def toca_nota(b, q, vez):
    inst, n, v = q['i'], q['n'], q['v']
    _, _, _, onde, cala = INST[inst]
    tem = tabela()['instrumentos'][inst]
    jeito, dur = q['jeito'], q['solta'] - q['ini']
    if 'toque' in tem:
        jeito = 'toque'
    elif jeito not in tem:
        jeito = 'longo'
    elif jeito == 'longo' and dur < .15 and not q['liga'] and not q['ligou']:
        jeito = 'curto'
    vol = tem[jeito].get('vol', 0)
    if jeito in ('longo', 'trem') and inst in SECAO:       # naipe: as duas forças se misturam
        w = float(np.clip((v - 42) / 55, 0, 1)); w = w * w * (3 - 2 * w)
        cam = [(1, np.cos(w * np.pi / 2)), (2, np.sin(w * np.pi / 2))]
    else:
        cam = [(2 if v >= 62 else 1, 1.)]
    for c, peso in cam:
        if peso < .03:
            continue
        e, lado, arq = acha(inst, jeito, n, c, vez)
        x, r = firme(arq, e['atq']) if jeito in ('longo', 'trem') else abre(arq), 2 ** ((n - e['n'] - e['cent'] / 100) / 12)
        g = 10 ** ((-18 - e['nivel'] + vol + np.interp(v, *FORTE)) / 20) * peso
        if jeito in ('longo', 'trem'):
            atq = e['atq'] / r
            pula = atq + .1 if q['ligou'] else atq * .5 if dur < .35 else 0
            antes = .02 if q['ligou'] else min(.09, (atq - pula) * .6)
            sai = .05 if q['liga'] else cala + (q['resto'] if q['resto'] else 0)
            m = int((dur + antes + sai) * SR)
            p0 = int(pula * r * SR)
            y = afina(estica(x, e, p0 + int(m * r) + 40)[p0:], r)[:m].copy()
            m = len(y); k = min(int((.05 if q['ligou'] else .012 if pula else .002) * SR), m // 2)
            y[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None] ** (1 if q['ligou'] else 2)
            s = min(int(sai * SR), m)
            y[-s:] *= np.cos(np.linspace(0, np.pi / 2, s))[:, None] ** (1 if q['liga'] else 3)
            if abs(q['v2'] - v) > 1:                        # cresce ou diminui dentro da nota
                y *= 10 ** (np.linspace(0, np.interp(q['v2'], *FORTE) - np.interp(v, *FORTE), m) / 20)[:, None]
            a = q['ini'] - antes
        else:
            y = afina(x, r)
            a = q['ini'] - min(.03, e['atq'] * .5)
            if jeito == 'toque':
                k = int((dur + q['resto']) * SR)
                if k < len(y):
                    y = y[:k + int(6 * cala * SR)].copy()
                    y[k:] *= np.exp(-np.arange(len(y) - k) / (cala * SR))[:, None]
                    z = min(480, len(y)); y[-z:] = y[-z:] * np.linspace(1, 0, z)[:, None]
        soma(b, int(a * SR), (y * g * palco(lado, onde)).astype('f4'))


def toca_peca(b, q, vez, fecha):
    p, v = PECAS[q['n']], q['v']
    d = tabela()['bateria'][p]; C = max(e['c'] for e in d)
    c = 1 + vez % 2 if p == 'chocalho' else int(np.clip(np.rint(np.interp(v, [20, 112], [1, C])), 1, C))
    es = [e for e in d if e['c'] == c]; e = es[vez % len(es)]
    x = abre(f'bateria/{p}_{c}{"abcd"[e["r"]]}')
    y = x * 10 ** ((PECA_DB[p] - 10 - e['nivel'] + np.interp(v, *BATE)) / 20)
    if fecha is not None:                                   # o chimbal aberto cala quando fecha
        k = int((fecha - q['ini']) * SR)
        if 0 < k < len(y):
            y = y[:k + 2400].copy(); m = len(y) - k; y[k:] *= np.linspace(1, 0, m)[:, None] ** 2
    soma(b, int(q['ini'] * SR), y.astype('f4'))


def tocar(toques, buses, N):
    """Põe os toques da banda por cima do que o piano já gravou em buses."""
    vez = {}
    chim = sorted(q['ini'] for q in toques if q['i'] == 'bateria' and PECAS[q['n']].startswith('chimbal'))
    for q in toques:
        k = (q['i'], q['n']); vez[k] = vez.get(k, -1) + 1
        bat = q['i'] == 'bateria'
        bus = ('normal', MENOS_SALA.get(q['sala'], q['sala']) if bat else q['sala'])
        b = buses.setdefault(bus, np.zeros((N, 2), 'f4'))
        if bat:
            fecha = next((t for t in chim if t > q['ini'] + .03), None) if PECAS[q['n']] == 'chimbal-aberto' else None
            toca_peca(b, q, vez[k], fecha)
        else:
            toca_nota(b, q, vez[k])


def montar(geral, partes, mapa, relogio):
    """Lista de toques da banda, no relógio que o piano já marcou (mapa)."""
    rng = np.random.default_rng(23)
    hum = float(geral['humano'])
    toques, k = [], 0
    for pt in partes:
        op = pt['op']
        L = max(v.t for v in pt['vozes'].values())
        seg, _ = relogio(op, L)
        comp = F(op['compasso']) if op['compasso'] != 'livre' else F(4)
        reps = int(op.get('repete', 1))
        for rep in range(reps):
            t0 = mapa[k][1]; k += 1
            ultima = pt is partes[-1] and rep == reps - 1
            for v in pt['vozes'].values():
                if v.inst == 'piano':
                    continue
                bat = v.inst == 'bateria'
                evs = sorted(v.ev, key=lambda e: e[0])
                ligou = False
                for i, (t, d, ns, peso, curto) in enumerate(evs):
                    ini, fim = t0 + seg(float(t)), t0 + seg(float(min(L, t + d)))
                    f1, f2 = v.vel(t) + peso, v.vel(t + d * F(9, 10)) + peso
                    if bat:
                        ini += rng.normal(0, .0025) * hum
                        for n in ns:
                            toques.append(dict(i='bateria', n=n, v=float(np.clip(f1 + rng.normal(0, 3) * hum, 5, 124)), ini=max(0, ini), solta=fim, sala=op['sala']))
                        continue
                    if t % comp == 0:
                        f1 += 2 * hum
                    jeito = [m for m in v.modos if m[0] <= t]
                    jeito = 'curto' if curto else jeito[-1][1] if jeito else v.jeito
                    prox = evs[i + 1] if i + 1 < len(evs) else None
                    # ligado: a próxima nota começa onde esta acaba, é outra nota e ninguém pediu curto
                    liga = bool(jeito == 'longo' and prox and prox[0] == t + d and not prox[4] and set(prox[2]) != set(ns) and len(ns) == len(prox[2]) and fim - ini > .09)
                    solta = fim if liga else ini + (fim - ini) * (.97 if fim - ini > .6 else .92)
                    resto = 0
                    if ultima and t + d == L and not curto:
                        resto = min(2.5, .45 * float(geral['final']))
                    solo = rng.normal(0, .006) * hum
                    for n in sorted(ns):
                        n = cabe(v.inst, n + int(op['transpor']))
                        q = quem(v.inst, n)
                        x = rng.normal(0, 2) * hum
                        toques.append(dict(i=q, n=cabe(q, n), v=float(np.clip(f1 + x, 6, 125)), v2=float(np.clip(f2 + x, 6, 125)), ini=max(0, ini + solo + abs(rng.normal(0, .003)) * hum * (len(ns) > 1)),
                                           solta=max(solta, ini + .05), jeito=jeito, liga=liga, ligou=ligou, resto=resto, sala=op['sala']))
                    ligou = liga
    toques.sort(key=lambda q: q['ini'])
    return toques
