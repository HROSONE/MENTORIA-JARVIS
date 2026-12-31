"""Lê o roteiro de voz: quem fala, com que jeito, e o quê. Só texto, sem modelo nenhum, pra poder testar rápido."""
import os, re, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
JEITOS = ('narrador', 'conversa', 'alegre', 'triste', 'bravo', 'medo', 'sussurro', 'suspense', 'canta')
SEMI = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}


class Erro(Exception):
    pass


def simples(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c)).strip()


def vozes():
    d = os.path.join(AQUI, 'vozes')
    return sorted({f.split('_')[0] for f in os.listdir(d) if f.endswith('.wav')}) if os.path.isdir(d) else []


def midi(nota):
    m = re.fullmatch(r'([A-Ga-g])([#b]?)(-?\d)', nota)
    if not m:
        raise Erro(f'não entendi a nota "{nota}" (é assim: A3, C#4, Bb3)')
    return 12 * (int(m[3]) + 1) + SEMI[m[1].lower()] + {'#': 1, 'b': -1, '': 0}[m[2]]


def pedacos(texto, maximo=230):
    """Corta a fala em frases, juntando as curtas, pra voz não se perder em texto comprido."""
    frases = [f.strip() for f in re.findall(r'[^.!?…]+[.!?…]*["”»)]*\s*', texto) if f.strip()]
    saida = []
    for f in frases:
        while len(f) > maximo:                                   # frase gigante: corta na última vírgula que couber
            c = max(f.rfind(x, 0, maximo) for x in (', ', '; ', ': '))
            c = c + 1 if c > 40 else (f.rfind(' ', 0, maximo) if ' ' in f[:maximo] else maximo)
            saida.append(f[:c].strip()); f = f[c:].strip()
        if saida and len(saida[-1]) + len(f) + 1 <= maximo and saida[-1][-1] in '.!?…':
            saida[-1] += ' ' + f
        elif f:
            saida.append(f)
    return saida


def canto(corpo, n):
    if corpo.count('|') != 1:
        raise Erro(f'linha {n}: no canto por notas vai a letra, uma barra | só, e as notas')
    letra, notas = (x.split() for x in corpo.split('|'))
    silabas = [(s, i == 0) for p in letra for i, s in enumerate(p.split('-')) if s]
    ns = []
    for x in notas:
        a, _, b = x.partition(':')
        try:
            t = float(b or 1)
        except ValueError:
            raise Erro(f'linha {n}: não entendi "{x}" (é assim: A3:1, com as batidas depois dos dois pontos)')
        if not 0 < t <= 32:
            raise Erro(f'linha {n}: "{x}" tem uma duração estranha')
        ns.append((None if a == '-' else midi(a), t))
    if sum(a is not None for a, _ in ns) != len(silabas):
        raise Erro(f'linha {n}: são {len(silabas)} sílabas e {sum(a is not None for a, _ in ns)} notas; tem que ser uma nota pra cada sílaba')
    return silabas, ns


def le(texto):
    """Devolve (dados, linhas). Cada linha: {tipo: fala|pausa|canto, voz, jeito, ...}"""
    dados, linhas, tem = {'titulo': 'voz', 'pausa': .45}, [], vozes()
    voz, jeito = None, 'narrador'
    for n, bruta in enumerate(texto.splitlines(), 1):
        l = bruta.split('#', 1)[0].strip() if bruta.lstrip().startswith('#') else bruta.strip()
        if not l:
            continue
        m = re.match(r'^([\wÀ-ÿ]+)\s*(?:\(([^)]*)\))?\s*:\s*(.*)$', l)
        nome = simples(m[1]) if m else ''
        if nome == 'titulo':
            dados['titulo'] = m[3]; continue
        if nome == 'pausa':
            try:
                s = float(m[3].replace(',', '.').rstrip('s '))
            except ValueError:
                raise Erro(f'linha {n}: a pausa é em segundos, assim: pausa: 1.5')
            if not 0 <= s <= 60:
                raise Erro(f'linha {n}: pausa de 0 a 60 segundos')
            linhas.append({'tipo': 'pausa', 'segundos': s, 'linha': n}); continue
        if nome in tem or (m and m[2] is not None):
            if nome not in tem:
                raise Erro(f'linha {n}: não tenho a voz "{m[1]}". Tenho: {", ".join(tem)}')
            voz, corpo = nome, m[3]
            js = [simples(x) for x in (m[2] or '').split(',') if x.strip()]
            bpm = 80.
            jeito = 'narrador'
            for j in js:
                b = re.fullmatch(r'(?:bpm\s*)?(\d+)(?:\s*bpm)?', j)
                if b:
                    bpm = float(b[1])
                elif j in JEITOS:
                    jeito = j
                else:
                    raise Erro(f'linha {n}: não tenho o jeito "{j}". Tenho: {", ".join(JEITOS)}')
            if not 30 <= bpm <= 240:
                raise Erro(f'linha {n}: o andamento vai de 30 a 240')
            if jeito == 'canta' and '|' in corpo:                # sem notas, é canto livre: a voz inventa a melodia
                s, ns = canto(corpo, n)
                linhas.append({'tipo': 'canto', 'voz': voz, 'jeito': 'canta', 'silabas': s, 'notas': ns, 'bpm': bpm, 'linha': n})
                voz = None
                continue
            l = corpo
        if voz is None:
            raise Erro(f'linha {n}: diz quem fala, assim: {tem[0] if tem else "davi"} (narrador): {l[:30]}')
        if l:                                                    # linha sem nome continua a fala de cima
            if linhas and linhas[-1]['tipo'] == 'fala' and not (m and nome in tem):
                linhas[-1]['texto'] += ' ' + l
            else:
                linhas.append({'tipo': 'fala', 'voz': voz, 'jeito': jeito, 'texto': l, 'linha': n})
    if not any(x['tipo'] != 'pausa' for x in linhas):
        raise Erro('o roteiro está vazio')
    return dados, linhas
