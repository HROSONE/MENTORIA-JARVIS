#!/usr/bin/env python3
"""MOTOR DE PIANO E BANDA: entra um arquivo de texto com as notas, sai a música pronta (mp3 e wav).

    python3 piano.py musicas/minha-musica.txt

Precisa de: python3, numpy e ffmpeg. O jeito de escrever as notas está no LEIA-ME.md.
O piano mora aqui. Violino, sopros, bateria e os outros instrumentos moram no banda.py.
"""
import json, os, re, subprocess, sys, unicodedata
from fractions import Fraction
from functools import lru_cache
import numpy as np
import banda

SR = 48000
AQUI = os.path.dirname(os.path.abspath(__file__))
SONS = os.path.join(AQUI, 'sons')
FORCA = {'ppp': 16, 'pp': 30, 'p': 45, 'mp': 58, 'mf': 72, 'f': 92, 'ff': 110, 'fff': 122}
LETRA = {'c': 0, 'd': 2, 'e': 4, 'f': 5, 'g': 7, 'a': 9, 'b': 11}
NOMES = {'do': 0, 're': 2, 'mi': 4, 'fa': 5, 'sol': 7, 'la': 9, 'si': 11}
ACORDES = {'': (0, 4, 7), 'm': (0, 3, 7), 'dim': (0, 3, 6), 'aug': (0, 4, 8), '7': (0, 4, 7, 10), 'maj7': (0, 4, 7, 11),
           'm7': (0, 3, 7, 10), 'm7b5': (0, 3, 6, 10), 'dim7': (0, 3, 6, 9), 'sus2': (0, 2, 7), 'sus4': (0, 5, 7),
           'add9': (0, 4, 7, 14), 'madd9': (0, 3, 7, 14), '6': (0, 4, 7, 9), 'm6': (0, 3, 7, 9), '9': (0, 4, 7, 10, 14),
           'mmaj7': (0, 3, 7, 11), '5': (0, 7, 12), 'm9': (0, 3, 7, 10, 14), 'maj9': (0, 4, 7, 11, 14), '7sus4': (0, 5, 7, 10)}
APELIDO = {'M': '', 'maj': '', 'major': '', 'maior': '', 'min': 'm', '-': 'm', 'minor': 'm', 'menor': 'm', '°': 'dim', 'º': 'dim', '+': 'aug',
           '7M': 'maj7', 'M7': 'maj7', 'Maj7': 'maj7', 'Δ': 'maj7', 'Δ7': 'maj7', 'min7': 'm7', '-7': 'm7', 'ø': 'm7b5', 'ø7': 'm7b5', 'm7(b5)': 'm7b5',
           '°7': 'dim7', 'º7': 'dim7', 'sus': 'sus4', 'add2': 'add9', '2': 'sus2', '4': 'sus4', 'm(maj7)': 'mmaj7', 'mM7': 'mmaj7', 'm7M': 'mmaj7',
           '7M9': 'maj9', 'min9': 'm9', 'min6': 'm6', '#5': 'aug'}
SALAS = {'seco': None, 'quarto': (.45, -15), 'sala': (1.1, -12.5), 'salao': (2.1, -10.5), 'catedral': (4.2, -8.5)}
SONORIDADES = ('normal', 'abafado', 'brilhante')
DESENHOS = ('bloco', 'rolado', 'arpejo', 'onda', 'balanco', 'pulsa', 'valsa', 'marcha')
OPCAO = {'titulo': 'titulo', 'title': 'titulo', 'nome da musica': 'titulo', 'andamento': 'andamento', 'bpm': 'andamento', 'tempo': 'andamento',
         'velocidade': 'andamento', 'compasso': 'compasso', 'formula de compasso': 'compasso', 'time signature': 'compasso', 'sala': 'sala',
         'ambiente': 'sala', 'eco': 'sala', 'reverb': 'sala', 'som': 'som', 'timbre': 'som', 'pedal': 'pedal', 'dura': 'dura', 'duracao': 'duracao',
         'comeca': 'comeca', 'repete': 'repete', 'repeticoes': 'repete', 'transpor': 'transpor', 'humano': 'humano', 'final': 'final', 'volume': 'volume'}
IGNORA = set('tom tonalidade key escala emocao clima humor mood estilo genero style instrumento instrument dica dicas obs observacao observacoes nota notas autor autora compositor composer artista estrutura progressao formato legenda descricao'.split())
SO_GERAL, SO_PARTE = {'titulo', 'final', 'volume', 'humano'}, {'dura', 'comeca', 'repete'}
PALAVRA_TEMPO = [('prestissimo', 180), ('presto', 165), ('vivace', 150), ('allegretto', 112), ('allegro', 132), ('moderato', 100), ('moderad', 100),
                 ('andante', 80), ('adagio', 66), ('largo', 50), ('lento', 58), ('lenta', 58), ('devagar', 62), ('rapid', 140), ('medi', 95)]
PALAVRA_FORCA = [('pianissimo', 'pp'), ('fortissimo', 'ff'), ('mezzo piano', 'mp'), ('mezzo forte', 'mf'), ('muito forte', 'ff'), ('muito fra', 'pp'),
                 ('suave', 'p'), ('piano', 'p'), ('fra', 'p'), ('leve', 'p'), ('forte', 'f'), ('medi', 'mf')]
F = Fraction
DUR_NOME = {'semibreve': F(4), 'minima': F(2), 'seminima': F(1), 'semicolcheia': F(1, 4), 'colcheia': F(1, 2), 'w': F(4), 'h': F(2), 'q': F(1), 'e': F(1, 2), 's': F(1, 4)}


class Erro(Exception):
    pass


def sem_acento(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if not '\u0300' <= c <= '\u036f')


# ---------------------------------------------------------------- leitura do texto
# A página "Piano das emoções" lê igual, em JavaScript (guia/leitor.js).
# Mudou uma regra aqui, muda lá também, e roda guia/testes/compara.py.

A_, I_ = re.A, re.A | re.I
RE_NOTA = re.compile(r'^(do|re|mi|fa|sol|la|si|[a-g])(##|bb|#|b)?(\d)?$', I_)
RE_FIM = re.compile(r"^(.*?)(?::([\d./]+))?(?:x(\d+))?(?:~([a-z]+)(?:/(\d+))?)?([!']*)$", I_)
RE_PECA = re.compile(r'\[[^\]]*\]\S*|\([^)]*\)\S*|\S+')
RE_PAUSA = re.compile(r'^(-+|_+|pausa|silencio|rest|r|z)$', I_)
RE_TITULO = re.compile(r'^(parte|secao|intro|introducao|verso|refrao|ponte|final|coda|desfecho|comeco|abertura|meio|fim|climax|tema|section|part|verse|chorus|bridge|ending|outro)\b', I_)
RE_PARTE = re.compile(r'^(parte|secao|intro|introducao|verso|refrao|ponte|section|part|verse|chorus|bridge|outro)\b', I_)
RE_MAO = re.compile(r'^(mao )?(direita|esquerda)( mao)?$|^(right|left)( hand)?$|^(rh|lh|md|me)$|^(melodia|melody|baixo|bass|acordes|chords|harmonia|acompanhamento|cifras?)$', A_)
MAO = {'right': 'direita', 'right hand': 'direita', 'rh': 'direita', 'md': 'direita', 'mao direita': 'direita', 'melody': 'melodia', 'left': 'esquerda',
       'left hand': 'esquerda', 'lh': 'esquerda', 'me': 'esquerda', 'mao esquerda': 'esquerda', 'bass': 'baixo', 'chords': 'acordes'}
ALT = {'#': 1, 'b': -1, '##': 2, 'bb': -2}
RE_NUM = re.compile(r'^\(?(\d+(?:\.\d+)?(?:/\d+)?)\s*(?:tempos?|batidas?|beats?|t|b)?\)?$', I_)


def nota(txt, oit):
    """'Dó#4' -> (número da tecla, oitava), ou None."""
    m = RE_NOTA.match(re.sub(r'^(do|re|mi|fa|sol|la|si|[a-g])(\d)(#|b)$', r'\1\3\2', sem_acento(txt), flags=I_))
    if not m:
        return None
    n = m[1].lower()
    o = int(m[3]) if m[3] else oit
    return 12 * (o + 1) + (NOMES[n] if n in NOMES else LETRA[n]) + ALT.get((m[2] or '').lower(), 0), o


def tipo(q):
    q = q.strip()
    for x in (q, re.sub(r'[\s()]', '', sem_acento(q))):
        if x in ACORDES:
            return x
        if x in APELIDO:
            return APELIDO[x]
    return None


def cifra(txt, oit):
    """'Am', 'Lám7', 'Am/E' -> notas a partir da oitava, ou None."""
    txt = txt.strip()
    c = txt.find('/', 1)
    corpo, baixo = (txt[:c], txt[c + 1:]) if c > 0 else (txt, '')
    raiz = q = None
    m = re.match(r'^([A-G])(#|b)?(.*)$', corpo)
    if m:
        q = tipo(m[3])
        if q is not None:
            raiz = LETRA[m[1].lower()] + ALT.get(m[2], 0)
    if raiz is None:
        m = re.match(r'^(do|re|mi|fa|sol|la|si)(#|b)?(.*)$', sem_acento(corpo), I_)
        if m:
            q = tipo(m[3])
            if q is not None:
                raiz = NOMES[m[1].lower()] + ALT.get(m[2], 0)
    if raiz is None:
        return None
    ns = [12 * (oit + 1) + raiz + i for i in ACORDES[q]]
    if baixo:
        b = nota(baixo.strip(), oit)
        if not b:
            return None
        x = b[0]
        while x >= ns[0]:
            x -= 12
        ns = [x] + ns
    return ns


def desenho(ns, jeito, passos, dur):
    """Espalha um acorde no tempo. Devolve [(quando, quanto dura, notas, peso)]."""
    q = F(1, passos)
    n = max(1, int(F(dur) / q))
    esc = ns if len(ns) > 3 else ns + [ns[0] + 12]
    if jeito == 'bloco':
        return [(F(0), dur, ns, 0)]
    if jeito == 'rolado':
        return [(F(i, 12), max(F(1, 20), dur - F(i, 12)), [x], i) for i, x in enumerate(ns)]
    if jeito == 'arpejo':
        seq = esc + esc[-2:0:-1]
    elif jeito == 'onda':
        r = ns[0]; k = ns[2] if len(ns) > 2 else r + 7; t = ns[1] if len(ns) > 1 else r + 4
        seq = [r, k, r + 12, t + 12, r + 12, k]
    elif jeito == 'balanco':
        k = esc[2] if len(esc) > 2 else esc[1]
        seq = [esc[0], k, esc[1], k]
    elif jeito == 'pulsa':
        return [(i * q, q, ns, 0 if i else 6) for i in range(n)]
    elif jeito == 'valsa':
        return [(i * q, q, [x + 12 for x in ns] if i % 3 else [ns[0]], -10 if i % 3 else 4) for i in range(n)]
    else:
        return [(i * q, q, [x + 12 for x in ns] if i % 2 else [ns[0]], -6 if i % 2 else 4) for i in range(n)]
    return [(i * q, q, [seq[i % len(seq)]], 0 if i else 5) for i in range(n)]


def fracao(t):
    p = re.sub(r'\.$', '', t or '').split('/')
    try:
        if len(p) > 2 or not all(re.match(r'^\d*\.?\d+$|^\d+\.$', x, A_) for x in p):
            return None
        v = F(p[0]) / F(p[1]) if len(p) > 1 else F(p[0])
    except (ValueError, ZeroDivisionError):
        return None
    return v if 0 < v <= 256 else None


def pedacos(v):
    """Arruma o texto de uma linha de notas e quebra em peças."""
    for a, b, f in [(r'\s+sustenid[oa]\b', '#', I_), (r'\s+bemol\b', 'b', I_), (r'\s+(maior|menor|major|minor)\b', r'\1', I_),
                    (r'\((-+|pausa|sil[eê]ncio|rest)\)', r'\1', re.I), (r'\|:|:\|', '|', 0), (r'→|->', ' ', 0),
                    (r'([:=(/]\s*\d+),(\d)', r'\1.\2', A_), (r'[;]|,', ' ', 0), (r'[{<]([^}>]*)[}>]', r'[\1]', 0),
                    (r"([\w#\])°+!'])\s*[:=]\s*(?=[\d.])", r'\1:', A_), (r'([\w#\])]):\s+(?=[a-z]+\b)', r'\1:', I_), (r'\|+', ' | ', 0),
                    (r'(\d)-(?=[A-Za-zÀ-ú])', r'\1 ', A_)]:
        v = re.sub(a, b, v, flags=f)
    ps = RE_PECA.findall(v)
    seg = [[]]                                  # "C4 - D4 - E4": aqui o tracinho só separa
    for p in ps:
        if p == '|':
            seg += [['|'], []]
        else:
            seg[-1].append(p)
    ps = [p for g in seg for p in (g if g.count('-') < 2 or any((p == '-') != (i % 2 == 1) for i, p in enumerate(p for p in g if p[0] != '@')) else [p for p in g if p != '-'])]
    ps = [re.sub(r'([^.])[.]+$', r'\1', p) for p in ps]
    return [p for p in ps if p and p != '.']


def limpa(p):
    """Deixa a peça no jeito do motor."""
    p = re.sub(r'^([^\s(\[]+)\((\d[\d./]*)\)', r'\1:\2', p, count=1, flags=A_).replace('=', ':')
    p = re.sub(r'([\w#])_(?=\d)', r'\1:', p, count=1, flags=A_).replace('×', 'x')
    p = re.sub(r"^(\[[^\]]*\]\d?|\([^)]*\)\d?|[^:!'~]+)([!'^]+)(:.*)$", lambda m: m[1] + m[3] + m[2].replace('^', '!', 1), p, count=1, flags=A_).replace('^', '!')
    p = re.sub(r":([a-zà-ú]+)(?=$|[!'~])", lambda m: f':{float(DUR_NOME[sem_acento(m[1]).lower()]):g}' if sem_acento(m[1]).lower() in DUR_NOME else m[0], p, count=1, flags=re.I)
    p = re.sub(r":([\d./]+)(?:segundos?|seg|tempos?|batidas?|beats?|s|t|b)(?=$|[!'~])", r':\1', p, count=1, flags=I_)
    p = re.sub(r"~(?=$|[!'])", '', p, count=1)
    return re.sub(r"~([^/!']+)", lambda m: '~' + sem_acento(m[1]).lower(), p, count=1)


def forca(p):
    m = re.match(r'^\(?(?:@?(ppp|pp|p|mp|mf|ff|fff)|@(f))\)?$', p)
    return (m[1] or m[2]) if m else None


def quebra(s):
    return [x for x in re.split(r'[\s+,/-]+', s) if x]


def jeitao(p):
    """3 = com certeza é música, 1 = pode ser, 0 = não é."""
    if p == '|' or p[0] == '@' or RE_NUM.match(p) or forca(p):
        return 1
    m = RE_FIM.match(limpa(p))
    if not m or not m[1]:
        return 0
    b = m[1]
    if RE_PAUSA.match(sem_acento(b)):
        return 3 if m[2] else 1
    if b[0] in '[(':
        d = quebra(re.sub(r'[\])]\d?$', '', b[1:], flags=A_))
        if cifra(re.sub(r'\)\d?$|\]$', '', b[1:], flags=A_), 3) and re.search('[A-G]', b):
            return 3
        return 3 if d and all(nota(x.split(':')[0], 4) for x in d) else 0
    if nota(b, 4):
        return 3 if re.search(r'\d', b, A_) or m[2] else .5 if re.match(r'^[a-g]$|^(do|mi|si|la|re)$', b) else 2
    if re.match('[A-G]', b) and cifra(b, 3) or re.search(r'\d$', b, A_) and cifra(b[:-1], 3) or re.match(r'^(do|ré|re|mi|fá|fa|sol|lá|la|si)(#|b)?m?7?$', b, re.I) and cifra(b, 3):
        return 2
    s = re.split(r'[+/]', b)
    if len(s) > 1 and all(re.search(r'\d', x, A_) and nota(x, 4) for x in s):
        return 3
    return 3 if re.match(r'^([A-G][#b]?\d){2,}$', b, A_) else 0


def musical(v):
    j = [jeitao(p) for p in pedacos(v) if p != '|']
    if not j:
        return dict(n=0, r=0, f=0, s=0)
    return dict(n=len(j), r=sum(x >= 1 for x in j) / len(j), f=j.count(3), s=sum(x >= 2 for x in j))


def num(x):
    return f'{round(float(x), 2):g}'.replace('.', ',')


def marca_forca(p, t):
    """'@p>f:8' -> marca de força pra linha da bateria."""
    v = Voz('x'); v.t = t; ruim = []
    v.peca(p, None, lambda *a: None, 0, False, ruim)
    return v.forca[-1] if len(v.forca) > 1 else None


class Voz:
    def __init__(s, nome):
        s.nome, s.t, s.oit, s.dur, s.ev, s.forca = nome, F(0), None, F(1), [], [[F(0), 'mf', None, 0]]
        s.b0, s.barras, s.ult, s.deu = F(0), [F(0)], None, False
        s.inst, s.jeito = banda.instrumento(nome)
        s.modos = []                           # [quando, 'pizz'|'trem'|'longo'|'curto']

    def oitava(s):
        if s.oit is not None:
            return s.oit
        if s.inst != 'piano':
            return banda.oitava(s.inst)
        if s.nome == 'baixo' or 'grave' in s.nome:
            return 2
        return 3 if re.search('esquerda|baixo|acompanhamento', s.nome) else 4

    def barra(s, comp, av, l):
        if s.t == s.b0:
            return
        if comp and s.t - s.b0 != comp:
            av(l, 'compasso', f'na linha "{s.nome}", um pedaço entre as barras | tem {num(s.t - s.b0)} batidas e devia ter {num(comp)}')
        s.b0 = s.t
        s.barras.append(s.t)

    def ler(s, texto, comp, av, l):
        ps, rep = pedacos(texto), 1
        m = re.match(r'^\(?(?:x(\d+)|(\d+)x)\)?$', ps[-1], I_) if ps else None
        if m:
            rep = min(16, int(m[1] or m[2])); ps.pop()
        # linha só de acordes: "Am F C G" (letra sozinha também é acorde)
        js = []
        for p in ps:
            if p != '|' and p[0] != '@':
                m = RE_FIM.match(limpa(p)); js.append(m[1] if m else p)
        cif = bool(re.match(r'^(acordes|harmonia|cifras?)$', s.nome)) or (
            any(re.match(r'^[A-G](#|b)?(m|maj|min|dim|sus|add|°)', b) and cifra(b, 3) for b in js)
            and all(RE_PAUSA.match(b) or re.match(r'^\d', b, A_) or (re.match('[A-G]', b) and cifra(b, 3)) for b in js))
        # nenhuma duração escrita: as notas dividem por igual o espaço entre as barras
        conta = ['|' if p == '|' else '' if p[0] == '@' or forca(p) or re.match(r'^\(?(x\d+|\d+x)\)?$', p, I_) else 'n' for p in ps]
        igual = comp and not s.deu and '|' in conta and all(p == '|' or p[0] == '@' or not RE_NUM.match(p) and not (RE_FIM.match(limpa(p)) or [0] * 3)[2] for p in ps)
        nao = []
        for _ in range(rep):
            for i, p in enumerate(ps):
                if igual and (i == 0 or p == '|'):
                    c, k = 0, i + 1 if p == '|' else 0
                    while k < len(ps) and conta[k] != '|':
                        c += conta[k] == 'n'; k += 1
                    if p == '|':
                        s.peca(p, comp, av, l, cif, nao)
                    if c:
                        s.dur = comp / c
                    if p == '|':
                        continue
                s.peca(p, comp, av, l, cif, nao)
        if nao:
            av(l, 'peca', 'não entendi ' + ', '.join(f'"{x}"' for x in list(dict.fromkeys(nao))[:4]))

    def peca(s, p, comp, av, l, cif, nao):
        if p == '|':
            return s.barra(comp, av, l)
        if re.match(r'^\(?(x\d+|\d+x)\)?$', p, I_):
            nao.append(p); return
        if p[0] == '@':
            x = sem_acento(p[1:]).lower()
            if x in banda.JEITO:
                if s.inst == 'piano':
                    av(l, 'jeito', f'"{p}" é jeito de tocar da banda; no piano não muda nada')
                s.modos.append([s.t, banda.JEITO[x]])
                return
            m = re.match(r'^\(?([pmf]+)\)?(?:[><]([pmf]+)(?::([\d./]+))?)?$', x, A_)
            if m and m[1] in FORCA and (not m[2] or m[2] in FORCA):
                s.forca.append([s.t, m[1], m[2], (fracao(m[3] or '4') or 4) if m[2] else 0])
                return
            w = next((q for k, q in PALAVRA_FORCA if re.sub('[_-]', ' ', x).startswith(k)), None)
            if w:
                s.forca.append([s.t, w, None, 0])
            else:
                nao.append(p)
            return
        if forca(p):
            s.forca.append([s.t, forca(p), None, 0])
            return
        m = RE_NUM.match(p)
        if m:                                  # "C4 1": o número solto é a duração da nota de trás
            d = fracao(m[1])
            if s.ult and d:
                s.deu = True
                s.t, i, faz = s.ult; del s.ev[i:]; s.ult = None; faz(d)
            else:
                nao.append(p)
            return
        m = RE_FIM.match(limpa(p))
        if not m or not m[1]:
            nao.append(p)
            return
        corpo, dur, vezes, jeito, passos, marca = m.groups()
        d = s.dur
        if dur is not None:
            s.deu, d = True, fracao(dur)
            if d is None:
                nao.append(p); d = s.dur
        if RE_PAUSA.match(sem_acento(corpo)):
            t = s.t

            def faz(x):
                s.dur, s.t = x, t + x
            faz(d); s.ult = (t, len(s.ev), faz)
            return
        ns = s.notas(corpo, cif)
        s.dur = d
        if not ns:
            nao.append(p); s.t += d; s.ult = None
            return
        if jeito:
            jeito = jeito.lower()
            if jeito not in DESENHOS:
                nao.append('~' + jeito); jeito = 'bloco'
            if len(ns) < 2:
                jeito = None
        if any(not 21 <= n <= 108 for n in ns):
            av(l, 'fora', f'"{p}" passa da ponta do piano; toquei a mesma nota mais pro meio')
            ns = [no_piano(n) for n in ns]
        elif s.inst != 'piano' and any(n != banda.cabe(s.inst, n) for n in ns):
            av(l, 'fora', f'"{p}" passa do alcance (instrumento: {s.inst}); toquei a mesma nota em outra oitava')
        extra, curto, t, i = 14 if '!' in marca else 0, "'" in marca, s.t, len(s.ev)

        def faz(d):
            if jeito:
                tq = desenho(ns, jeito, min(16, max(1, int(passos or (1 if jeito in ('valsa', 'marcha', 'pulsa') else 2)))), d)
            else:
                k = min(64, max(1, int(vezes or 1)))
                tq = [(d * i / k, d / k, ns, 0) for i in range(k)]
            for q, dd, nn, peso in tq:
                s.ev.append([t + q, dd, [no_piano(n) for n in nn], peso + extra, curto])
            s.dur, s.t = d, t + d
        faz(d); s.ult = (t, i, faz)

    def notas(s, corpo, cif):
        def lista(xs):
            ns = []
            for x in xs:
                r = nota(re.sub(r':[\d./]*$', '', x, flags=A_), s.oitava())
                if not r:
                    return None
                s.oit = r[1]; ns.append(r[0])
            return list(dict.fromkeys(ns)) or None
        if corpo[0] == '(':
            m = re.match(r'^\((.*)\)(\d)?$', corpo, A_)
            if not m:
                return None
            k = int(m[2]) if m[2] else s.oit if s.oit is not None else 3
            c = cifra(m[1], k)
            eh_nota = re.match(r'^\D+\d$', m[1], A_) and nota(m[1], 4) and not m[2] and not cif and re.search('[^679]$', m[1])   # (C4) é nota; (C7) é acorde
            if c and not eh_nota:
                s.oit = k
                return c
            return lista(quebra(m[1]))
        if corpo[0] == '[':
            m = re.match(r'^\[([^\]]*)\](\d)?$', corpo, A_)
            if not m:
                return None
            salva = s.oit
            r = lista(quebra(m[1]))
            if r:
                return r
            s.oit = salva
            k = int(m[2]) if m[2] else s.oit if s.oit is not None else 3
            c = cifra(m[1], k)
            if c:
                s.oit = k
            return c
        if cif:
            c = cifra(corpo, 3)
            if c:
                return c
        n = nota(corpo, s.oitava())
        if n:
            s.oit = n[1]
            return [n[0]]
        if re.match(r'^([A-G][#b]?\d){2,}$', corpo, A_):
            return lista(re.findall(r'[A-G][#b]?\d', corpo, A_))
        x = re.split(r'[+/]', corpo)
        if len(x) > 1 and all(nota(q, 4) for q in x) and ('+' in corpo or all(re.search(r'\d', q, A_) for q in x)):
            return lista(x)
        c = cifra(corpo, 3)
        if not c and re.search(r'\d$', corpo, A_):
            c = cifra(corpo[:-1], int(corpo[-1]))
        return c

    def vel(s, t):
        a = [f for f in s.forca if f[0] <= t][-1]
        v = FORCA[a[1]]
        if a[2]:
            v += (FORCA[a[2]] - v) * float(min(1, (t - a[0]) / a[3]))
        return v


def no_piano(n):
    while n < 21:
        n += 12
    while n > 108:
        n -= 12
    return n


def opcao(k, v, av, l):
    """Valor arrumado, ou None pra ignorar."""
    s = re.sub('[*`"“”]', '', sem_acento(v).lower()).strip()
    n = re.search(r'-?\d+(?:[.,]\d+)?', s, A_)
    x = float(n[0].replace(',', '.')) if n else None
    g = lambda q: f'{q:g}'

    def ruim(e):
        av(l, 'opcao', f'não entendi "{k}: {v}"; {e}')
    if k == 'instrumento':
        q, _ = banda.instrumento(s)
        return av(l, 'opcao', f'para tocar com {q}, escreve "{q}:" no começo da linha das notas') if q != 'piano' else None
    if k == 'titulo':
        return re.sub('[*`"“”]', '', v).strip()
    if k == 'andamento':
        lim = lambda q: g(min(300, max(20, float(q))))
        m = re.search(r'(\d+(?:\.\d+)?)\s*(?:bpm)?\s*(?:>|→|->|ate|para)\s*(\d+(?:\.\d+)?)', s, A_)
        if m:
            return lim(m[1]) + '>' + lim(m[2])
        m = re.search(r'=\s*(\d+)', s, A_)
        if m:
            return lim(m[1])
        if x is not None and x > 0:
            return lim(x)
        w = next((q for p, q in PALAVRA_TEMPO if p in s), None)
        return str(w) if w else ruim('põe um número, como andamento: 90')
    if k == 'compasso':
        if re.search('livre|free', s):
            return 'livre'
        m = re.search(r'(\d+)\s*/\s*(\d+)', s, A_)
        if m:
            c = F(int(m[1]) * 4, int(m[2]) or 1)
            return str(c) if 0 < c <= 16 else None
        return g(x) if x and 0 < x <= 16 else ruim('usa compasso: 4 ou compasso: 3')
    pal = re.split(r'[\s,(]+', s)[0]
    acha = lambda ops: next((r for p, r in ops if re.search(p, s)), None)
    if k == 'sala':
        return pal if pal in SALAS else acha([('igreja|catedral|church', 'catedral'), ('salao|hall|grande|teatro|concerto', 'salao'), ('quarto|pequen', 'quarto'),
                                              ('sec|sem', 'seco'), ('sala|room|medi', 'sala')]) or ruim('as salas são: seco, quarto, sala, salao, catedral')
    if k == 'som':
        return pal if pal in SONORIDADES else acha([('abafad|suave|maci|doce|quente|escur', 'abafado'), ('brilh|clar', 'brilhante'),
                                                    ('normal|piano|natural', 'normal')]) or ruim('os sons são: normal, abafado, brilhante')
    if k == 'pedal':
        r = acha([('^(sim|yes|on|compasso|ligado|com)', 'sim'), ('^(nao|no|off|sem|desligado)', 'nao'), ('^preso', 'preso')])
        d = fracao(s)
        return r or (str(d) if d else ruim('usa pedal: sim ou pedal: nao'))
    if k in ('dura', 'comeca'):
        if re.search('compass|batid|tempo', s):
            return None
        m = re.search(r'(\d+):(\d\d)', s, A_)
        q = int(m[1]) * 60 + int(m[2]) if m else x
        return g(q) if q is not None and (q > 0 or k == 'comeca' and q >= 0) and q <= 600 else ruim('põe só os segundos, como dura: 8')
    if x is None:
        return None
    if k == 'repete':
        return str(min(16, max(1, int(x + .5))))
    if k == 'transpor':
        return str(int(x)) if abs(x) <= 36 else None
    if k == 'humano':
        return g(min(1, max(0, x)))
    if k == 'final':
        return g(min(12, max(0, x)))
    return g(x) if -40 <= x <= -8 else None      # volume


def nome_limpo(s):
    s = re.sub(r'\([^)]*\)', ' ', re.sub(r'[*_`#>•\[\]]', ' ', sem_acento(s).lower()))
    return re.sub(r'\s+', ' ', re.sub(r'^\s*\d+[.)]\s*', '', s, flags=A_)).strip()


def mus_boa(v):
    m = musical(v)
    return m['s'] and m['r'] >= .5


def classifica(raw):
    s = re.sub('[\u200b-\u200d\ufeff]', '', raw)
    for a, b in (('[\u00a0\t]', ' '), ('♯', '#'), ('♭', 'b'), ('[–—−]', '-'), ('[’‘´]', "'"), ('[¦║‖]', '|'), ('`', ''), (r'\*\*|__', ''), (r'(^|\s)//.*$', '')):
        s = re.sub(a, b, s)
    s = s.strip()
    if not s:
        return None
    cab = False
    m = re.match(r'^#{1,6}\s+(.*)$', s)
    if m:
        cab, s = True, m[1].strip()
    elif re.match(r'^\s*\*\*[^*]+\*\*:?\s*$', raw):
        cab = True
    s = re.sub(r'^>\s+', '', s)
    m = re.match(r'^(?:[-*•+]|\d+[.)])\s+(.*)$', s, A_)
    if m and (m[1][:1] == '[' or (re.match(r'^([^:|\[\]@~]{1,40}):', m[1]) and not nota(m[1].split(':')[0], 4))):
        s = m[1]
    s = re.sub(r'^\*(?=\S)|\*$', '', s).strip()
    if re.match(r'^\|?\s*((?:mao )?(?:direita|esquerda)|melodia|baixo|rh|lh|md|me)\s*\|(.*)$', sem_acento(s), I_):
        s = re.sub(r'^\|?\s*([^|]+?)\s*\|', r'\1: ', s, count=1)
    if not s:
        return None
    m = re.match(r'^\[([^\]]+)\]\s*(?:\([^)]*\)|-.*|x\d+|\d+x)?\s*:?$', s, I_)
    if m:
        d = nome_limpo(m[1].split(':')[0])
        if RE_MAO.match(d) or banda.so_instrumento(d):
            return dict(k='usa', nome=MAO.get(d, d))
        xs = [x for x in re.split(r'[\s,+]+', m[1]) if x]
        if not (len(xs) > 1 and all(re.search(r'\d', x, A_) and nota(x.split(':')[0], 4) for x in xs)):
            q = re.search(r'\(?(?:\bx(\d+)|\b(\d+)x)\)?\s*:?$', s.replace(']', ' ', 1), I_)
            return dict(k='sec', nome=m[1].strip(), rep=min(16, max(1, int(q[1] or q[2]))) if q else 0)
    m = re.match(r'^\[([^\]]+)\]\s*:?\s*(.+)$', s)
    if m and (RE_MAO.match(nome_limpo(m[1])) or banda.so_instrumento(nome_limpo(m[1]))):
        d = nome_limpo(m[1])
        return dict(k='voz', nome=MAO.get(d, d), v=m[2])
    m = re.match(r'^([DE]):\s+([^\d\s].*)$', s, A_)
    if m and musical(m[2])['r'] >= .5:
        return dict(k='voz', nome='direita' if m[1] == 'D' else 'esquerda', v=m[2])
    m = re.match(r'^([^:|\[\]@~]{1,48}):(.*)$', s)
    if m:
        nome, v = nome_limpo(m[1]), m[2].strip()
        if banda.eh_bateria(nome, v):
            return dict(k='voz', nome=nome, v=v, bat=True) if v else None
        eh_mus = v and re.match(r'^[\d.]', v, A_) and musical(m[1])['r'] == 1 or m[1].strip()[:1] == '('
        if not eh_mus and nome:
            mao = RE_MAO.match(nome) or banda.so_instrumento(nome)
            if not v:
                if mao:
                    return dict(k='usa', nome=MAO.get(nome, nome))
                if nome in OPCAO and nome != 'final' or not (cab or RE_TITULO.match(nome)):
                    return None
                return dict(k='cab', nome=re.sub('[*#]', '', m[1]).strip())
            if nome in ('instrumento', 'instrument') and banda.instrumento(v)[0] != 'piano' and 'piano' not in sem_acento(v).lower():
                return dict(k='op', nome='instrumento', v=v)
            if nome in IGNORA:
                return None
            if banda.NAO_TEM.search(nome) and mus_boa(v):
                return dict(k='nao_tem', nome=nome, v=v)
            mus = musical(v)
            if nome in OPCAO and not (mus['f'] and mus['r'] > .6):
                return dict(k='op', nome=OPCAO[nome], v=v)
            if re.match(r'^(compasso|compassos|bar|bars|measure|c|comp|linha)\.? ?\d+( ?(-|a|e) ?\d+)?$', nome, A_):
                return dict(k='mus', v='| ' + v + ' |') if mus['s'] else None
            if mus['s'] and (mus['r'] >= .5 or mao):
                if RE_PARTE.match(nome) and not re.search('direita|esquerda', nome):
                    return dict(k='secmus', nome=m[1].strip(), v=v)
                return dict(k='voz', nome=MAO.get(nome, nome), v=v)
            return dict(k='ruim', nome=nome, v=v) if mao else dict(k='prosa', f=0)
    mus = musical(s)
    if mus['r'] >= .6 and (mus['f'] or mus['s'] >= 3 and mus['r'] == 1):
        return dict(k='mus', v=s)
    if RE_MAO.match(nome_limpo(s)) or banda.so_instrumento(nome_limpo(s)):
        return dict(k='usa', nome=MAO.get(nome_limpo(s), nome_limpo(s)))
    if cab or RE_TITULO.match(nome_limpo(s)) and len(s.split()) <= 6:
        return dict(k='cab', nome=re.sub('[*#:]', '', s).strip())
    return dict(k='prosa', f=mus['f'])


def ler_texto(texto):
    """Lê o script, mesmo bagunçado. Devolve (opções, partes, avisos)."""
    avisos, visto = [], set()

    def av(l, tp, msg):
        c = (tp, l, '' if tp == 'compasso' else msg)
        if c not in visto:
            visto.add(c); avisos.append(dict(l=l, tipo=tp, msg=msg))
    itens, dentro = [], False
    for i, x in enumerate(re.split(r'\r\n|\r|\n', texto[:200000]), 1):
        if re.match(r'^\s*(```|~~~)', x):       # bloco de código do ChatGPT
            dentro = not dentro
            continue
        c = classifica(x)
        if c:
            itens.append({**c, 'l': i, 'dentro': dentro})
    eh_nota = lambda i: i['k'] in ('voz', 'mus', 'secmus', 'nao_tem')
    if any(i['dentro'] and eh_nota(i) for i in itens):
        itens = [i for i in itens if i['dentro']]
    # título solto ("Parte A:", "## Refrão"): vira parte quando vem nota depois
    tem_sec, titulo, ficam = any(i['k'] == 'sec' for i in itens), '', []
    if tem_sec:
        for i in itens:
            if i['k'] == 'secmus':
                i.update(k='voz', nome=nome_limpo(i['nome']))
    for i, it in enumerate(itens):
        if it['k'] == 'cab':
            if tem_sec:
                continue
            j = i + 1
            while j < len(itens) and itens[j]['k'] in ('op', 'prosa'):
                j += 1
            if j >= len(itens) or not (eh_nota(itens[j]) or itens[j]['k'] == 'usa'):
                continue
            if not any(x['k'] not in ('prosa', 'cab') for x in ficam) and any(x['k'] == 'op' for x in itens[i + 1:j]):
                titulo = titulo or it['nome']
                continue
            it = {**it, 'k': 'sec'}
        ficam.append(it)
    geral = {'andamento': '80', 'compasso': '4', 'sala': 'sala', 'som': 'normal', 'pedal': 'sim', 'humano': '1', 'final': '4', 'volume': '-17', 'transpor': '0', 'titulo': ''}
    partes, sobra, atual, usa = [], {}, None, None

    def nova(nome, l):
        nonlocal atual, usa
        atual, usa = {'nome': nome, 'op': {k: v for k, v in geral.items() if k != 'titulo'}, 'vozes': {}, 'linha': l}, None
        partes.append(atual)

    def voz(nome, v, l, bat=False):
        nonlocal usa
        if not atual:
            nova('música', l); atual['op'].update(sobra)
        c = atual['op']['compasso']
        c = None if c == 'livre' else F(c)
        if bat:                                    # bateria tem leitura própria; a mão que estava valendo continua
            atual['vozes'].setdefault(nome, banda.Bateria(nome)).ler(v, c, av, l, marca_forca)
            return
        atual['vozes'].setdefault(nome, Voz(nome)).ler(v, c, av, l)
        usa = nome
    for it in ficam:
        k, l = it['k'], it['l']
        if k == 'sec':  # [nome] x2 repete
            nova(it['nome'], l)
            if it.get('rep'):
                atual['op']['repete'] = str(it['rep'])
        elif k == 'secmus':
            nova(it['nome'], l); voz('direita', it['v'], l)
        elif k == 'op':
            n = it['nome']
            if n == 'duracao':
                if not atual:
                    continue
                n = 'dura'
            v = opcao(n, it['v'], av, l)
            if v is not None:
                (geral if n in SO_GERAL else atual['op'] if atual else sobra if n in SO_PARTE else geral)[n] = v
        elif k == 'usa':
            usa = it['nome']
        elif k in ('voz', 'nao_tem'):
            if k == 'nao_tem':
                av(l, 'instrumento', f'ainda não tenho "{it["nome"]}"; toquei no piano')
            voz(it['nome'], it['v'], l, it.get('bat'))
        elif k == 'mus':
            voz(usa or 'direita', it['v'], l)
        elif k == 'ruim':
            av(l, 'linha', f'não achei nenhuma nota na linha "{it["nome"]}"')
        elif it['f'] > 1:
            av(l, 'linha', 'tem notas no meio de outras palavras; pulei esta linha')
    geral['titulo'] = geral['titulo'] or titulo
    boas = []                                  # parte vazia com nome de outra que já tocou = repete a outra
    for p in partes:
        if p['vozes']:
            boas.append(p)
            continue
        o = next((q for q in boas if nome_limpo(q['nome']) == nome_limpo(p['nome'])), None)
        if o:
            boas.append({**o, 'linha': p['linha']})
    boas = [p for p in boas if any(v.t > 0 for v in p['vozes'].values())]
    feitas = set()
    for p in boas:
        if id(p['vozes']) not in feitas:
            feitas.add(id(p['vozes'])); alinha(p, av)
    if not any(v.ev for p in boas for v in p['vozes'].values()):
        boas = []
    avisos.sort(key=lambda a: a['l'])
    return geral, boas, avisos


def alinha(p, av):
    """As mãos andam juntas: se um pedaço ficou com batida a mais ou a menos, a barra | acerta as duas de novo."""
    bat = [v for v in p['vozes'].values() if v.inst == 'bateria']
    vs = [v for v in p['vozes'].values() if v.inst != 'bateria']
    if bat:                                    # a bateria se repete até a parte acabar
        if vs:
            alinha({**p, 'vozes': {v.nome: v for v in vs}}, av)
        L = max(v.t for v in p['vozes'].values())
        for v in bat:
            v.enche(L)
        return
    b = [v.barras + [v.t] if v.t > v.barras[-1] else v.barras for v in vs]
    if len(vs) > 1 and p['op']['compasso'] != 'livre' and all(len(x) == len(b[0]) > 2 for x in b):
        ini = [F(0)]
        for k in range(1, len(b[0])):
            ini.append(ini[-1] + max(x[k] - x[k - 1] for x in b))
        for v, x in zip(vs, b):
            def mov(t):
                k = len(x) - 2
                while k > 0 and t < x[k]:
                    k -= 1
                return ini[k] + t - x[k]
            for e in v.ev:
                e[0] = mov(e[0])
            for f in v.forca + v.modos:
                f[0] = mov(f[0])
            v.t = ini[-1]
    L = max(v.t for v in vs)
    for v in vs:
        if L - v.t > F(1, 100):
            av(p['linha'], 'curta', f'em "{p["nome"]}", a linha "{v.nome}" acaba antes: tem {num(v.t)} batidas e a maior tem {num(L)}')


def ler(arquivo):
    with open(arquivo, encoding='utf-8') as a:
        geral, partes, avisos = ler_texto(a.read())
    for a in avisos:
        print(f'   AVISO linha {a["l"]}: {a["msg"]}')
    if not partes:
        raise Erro('não achei nenhuma nota neste arquivo')
    return geral, partes


# ---------------------------------------------------------------- do papel pro relógio

def relogio(op, tempos):
    """Função que diz em que segundo cai cada tempo da parte, e a duração dela."""
    a, _, b = op['andamento'].partition('>')
    a = float(a); b = float(b) if b.strip() else a
    L = float(tempos)
    f = (lambda x: 60 * x / a) if abs(a - b) < 1e-6 else (lambda x: 60 * L / (b - a) * np.log(1 + (b - a) * x / (L * a)))
    if op.get('dura'):
        k = float(op['dura']) / f(L)
        return (lambda x: k * f(x)), float(op['dura'])
    return f, f(L)


def montar(geral, partes):
    """Lista de toques: (segundo, solta em, nota, força, barramento) e o mapa das partes."""
    rng = np.random.default_rng(7)
    hum = float(geral['humano'])
    toques, mapa, agora = [], [], 0.0
    for pt in partes:
        op = pt['op']
        L = max(v.t for v in pt['vozes'].values())
        seg, dur = relogio(op, L)
        comp = Fraction(op['compasso']) if op['compasso'] != 'livre' else Fraction(4)
        ped = sem_acento(op['pedal']).lower()
        for rep in range(int(op.get('repete', 1))):
            if op.get('comeca') and rep == 0:
                agora = max(agora, float(op['comeca']))
            t0 = agora
            if ped in ('nao', 'preso'):
                trocas = [Fraction(0), L]
            else:
                passo = comp if ped in ('sim', 'compasso') else Fraction(ped)
                trocas = [k * passo for k in range(int(L / passo) + 1)]
                if trocas[-1] < L:
                    trocas.append(L)
            sobe = [t0 + seg(float(x)) for x in trocas]
            ultima = pt is partes[-1] and rep == int(op.get('repete', 1)) - 1
            if ultima:
                sobe[-1] += float(geral['final'])     # no fim da música o pé fica no pedal até o som morrer
            for v in pt['vozes'].values():
                if v.inst != 'piano':
                    continue
                for (t, d, ns, peso, curto) in v.ev:
                    ini, fim = t0 + seg(float(t)), t0 + seg(float(min(L, t + d)))
                    solta = ini + (min(.18, .45 * (fim - ini)) if curto else (fim - ini) * .97)
                    if ped != 'nao':
                        # pé no pedal: a corda só abafa na próxima troca (o pé sobe junto do acorde novo e desce 0,1 s depois)
                        if not any(s - 1e-6 <= solta <= s + .10 for s in sobe[:-1]):
                            solta = next((s + .02 for s in sobe if s > solta), sobe[-1] + .02)
                    if ultima and t + d == L and not curto:
                        solta = fim + float(geral['final'])      # o último acorde fica soando até morrer
                    forca = v.vel(t) + peso
                    if (t % comp) == 0:
                        forca += 3 * hum
                    junto = rng.normal(0, .005) * hum
                    for k, n in enumerate(sorted(ns)):
                        n = no_piano(n + int(op['transpor']))
                        f = forca + (0 if len(ns) == 1 else (4 if k == len(ns) - 1 else -4)) + rng.normal(0, 2.2) * hum
                        atraso = junto + (k * .006 + abs(rng.normal(0, .002))) * hum * (len(ns) > 1)
                        toques.append([max(0, ini + atraso), max(solta, ini + atraso + .05), n, float(np.clip(f, 4, 127)), (op['som'], op['sala'])])
            mapa.append((pt['nome'], t0, t0 + dur))
            agora = t0 + dur
    toques.sort(key=lambda x: x[0])
    return toques, mapa


# ---------------------------------------------------------------- som

@lru_cache(None)
def tabela():
    d = json.load(open(os.path.join(SONS, 'sons.json')))
    d['notas'] = np.array(d['notas'])
    return d


VEL_CAMADA = [14, 40, 56, 76, 100, 120]


@lru_cache(None)
def decodifica(m, c):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(SONS, f'{m:03d}_{c:02d}.opus'), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True)
    if r.returncode or not r.stdout:
        raise Erro('não consegui abrir os sons do piano: ' + r.stderr.decode()[:200])
    return np.frombuffer(r.stdout, 'f4').reshape(-1, 2)


@lru_cache(None)
def sinc(taps=24, fases=512):
    x = np.arange(taps) - taps // 2 + 1
    f = np.arange(fases + 1)[:, None] / fases
    w = np.sinc(x - f) * np.cos(np.pi * np.clip((x - f) / taps, -.5, .5)) ** 2
    return (w / w.sum(1, keepdims=True)).astype('f4')


@lru_cache(400)
def corda(n, c, segundos=20):
    """O som da nota n na camada c, afinado (a gravação mais próxima muda no máximo 1 semitom)."""
    d = tabela()
    m = int(d['notas'][np.argmin(np.abs(d['notas'] - n))])
    x = decodifica(m, c)[:int(segundos * SR * 1.1)]
    r = 2 ** ((n - m + d['afina'][str(m)] / 100) / 12)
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


def ganho(n, v, troca=False):
    """Escolhe a gravação pela força do toque e acerta o volume fino. Nota repetida depressa alterna duas gravações."""
    d = tabela(); cs = d['camadas']
    j = int(np.argsort(np.abs(np.array(VEL_CAMADA) - v))[1 if troca else 0]); c = cs[j]
    alvos = [np.interp(n, d['notas'], d['alvo'][str(k)]) for k in cs]
    alvo = np.interp(v, VEL_CAMADA, alvos)
    m = int(d['notas'][np.argmin(np.abs(d['notas'] - n))])
    return c, 10 ** ((alvo - d['nivel'][f'{m}_{c}']) / 20)


def abafador(n):
    """Quanto tempo a corda leva pra calar quando solta (as agudas do fim não têm abafador)."""
    return 1.6 if n >= 90 else float(np.interp(n, [21, 45, 60, 89], [.20, .12, .08, .05]))


def tocar(toques, acaba, cauda):
    total = acaba + cauda
    N = int(total * SR)
    buses = {}
    prox, antes = {}, {}
    for t in reversed(toques):           # mesma tecla de novo: a corda antiga cala
        t.append(prox.get(t[2])); prox[t[2]] = t[0]
    for ini, solta, n, v, bus, denovo in toques:
        ult, alt = antes.get(n, (-9, False))
        alt = ini - ult < .5 and not alt
        antes[n] = (ini, alt)
        c, g = ganho(n, v, alt)
        a = int(ini * SR)
        tau = abafador(n)
        fim = solta
        if denovo is not None and denovo < solta:
            fim, tau = denovo, .05
        quanto = fim - ini + 9 * tau
        x = corda(n, c, next((q for q in (2, 5, 10) if quanto < q), 20))
        dur = min(len(x), int((fim - ini + 9 * tau) * SR), N - a)
        if dur <= 0:
            continue
        y = x[:dur] * g
        k = max(1, int((fim - ini) * SR))
        if k < dur:
            e = np.exp(-np.arange(dur - k) / (tau * SR)).astype('f4')
            m = min(256, dur - k)
            e[-m:] *= np.linspace(1, 0, m, dtype='f4')
            y[k:] *= e[:, None]
        elif a + dur >= N:
            m = min(len(y), 4800); y[-m:] *= np.linspace(1, 0, m, dtype='f4')[:, None]
        b = buses.setdefault(bus, np.zeros((N, 2), 'f4'))
        b[a:a + dur] += y
    return buses, N


def filtra(x, curva):
    n = 1 << int(np.ceil(np.log2(len(x) + SR // 10)))
    f = np.fft.rfftfreq(n, 1 / SR)
    return np.fft.irfft(np.fft.rfft(x, n, axis=0) * curva(np.maximum(f, 1))[:, None], n, axis=0)[:len(x)].astype('f4')


@lru_cache(None)
def resposta(sala):
    """Eco da sala, feito por conta: reflexões curtas e uma cauda em que o agudo morre antes do grave."""
    rt, _ = SALAS[sala]
    rng = np.random.default_rng(11)
    n = int(SR * rt * 1.25); t = np.arange(n) / SR
    f = np.fft.rfftfreq(n, 1 / SR)
    ir = np.zeros((n, 2))
    bandas = [(120, 1.1), (300, 1.1), (700, 1.0), (1600, .9), (3500, .65), (8000, .4)]
    for ch in (0, 1):
        R = np.fft.rfft(rng.normal(size=n))
        for fc, k in bandas:
            w = np.exp(-(np.log2(np.maximum(f, 1) / fc) / .75) ** 2)
            ir[:, ch] += np.fft.irfft(R * w, n) * 10 ** (-3 * t / (rt * k))
        pre = int(SR * min(.028, .008 + .008 * rt))
        s = np.minimum(1, np.maximum(0, np.arange(n) - pre) / (SR * .015))
        ir[:, ch] *= s
        for q in range(7):
            p = int(SR * (.006 + .045 * min(1, rt) * rng.random())); ir[p, ch] += rng.choice([-1, 1]) * .8 * np.abs(ir[:, ch]).max() * (1 - q / 9)
    return ir / np.sqrt((ir ** 2).sum(0))


def ecoa(x, sala):
    if SALAS[sala] is None:
        return x
    ir = resposta(sala)
    n = 1 << int(np.ceil(np.log2(len(x) + len(ir))))
    y = filtra(x, lambda f: 1 / np.sqrt(1 + (170 / f) ** 4) / np.sqrt(1 + (f / 7000) ** 4))
    w = np.fft.irfft(np.fft.rfft(y, n, axis=0) * np.fft.rfft(ir, n, axis=0), n, axis=0)[:len(x)]
    return x + (10 ** (SALAS[sala][1] / 20) * w).astype('f4')


CURVAS = {
    'normal': lambda f: np.ones_like(f),
    'abafado': lambda f: 1.35 * (1 / (1 + (f / 1500) ** 2) ** .62) * (1 + .25 * np.exp(-(np.log2(f / 260) / 1.1) ** 2)),
    'brilhante': lambda f: 10 ** ((5 / (1 + (2600 / f) ** 2) - 2 * np.exp(-(np.log2(f / 250) / 1.0) ** 2)) / 20),
}


def mede(x):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'], input=x.astype('f4').tobytes(), capture_output=True)
    s = r.stderr.decode()[-900:]
    return float(re.search(r'I:\s+(-?[\d.]+|-inf)', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+|-inf)', s)[1])


def segura(x, teto):
    """Segura só os picos que passariam do teto, olhando 5 ms na frente, sem estalo."""
    p = np.abs(x).max(1); g = np.minimum(1, teto / np.maximum(p, 1e-9))
    if g.min() >= 1:
        return x, 0.0
    B = 48; m = int(np.ceil(len(g) / B)); gb = np.pad(g, (0, m * B - len(g)), constant_values=1).reshape(m, B).min(1)
    J = 7; gm = np.lib.stride_tricks.sliding_window_view(np.pad(gb, J, constant_values=1), 2 * J + 1).min(1)
    solto = gm.copy()                      # volta devagar (120 ms)
    k = np.exp(-B / (SR * .12))
    for i in range(1, m):
        solto[i] = min(gm[i], 1 - (1 - solto[i - 1]) * k)
    jan = np.hanning(2 * 4 + 3)[1:-1]; jan /= jan.sum()
    liso = np.convolve(np.pad(solto, 4, mode='edge'), jan, 'valid')
    gg = np.interp(np.arange(len(g)), np.arange(m) * B + B / 2, liso)
    return x * np.minimum(gg, g)[:, None].astype('f4'), -20 * np.log10(gg.min())


def acabamento(buses, N, volume):
    x = np.zeros((N, 2), 'f4')
    for (som, sala), b in buses.items():
        x += ecoa(filtra(b, CURVAS[som]) if som != 'normal' else b, sala)
    x = filtra(x, lambda f: 1 / np.sqrt(1 + (28 / f) ** 6))
    meio, lado = x.mean(1), (x[:, 0] - x[:, 1]) / 2 * .8       # abre um pouco menos: bom no celular
    x = np.stack([meio + lado, meio - lado], 1)
    lufs, pico = mede(x)
    db = min(volume - lufs, -1.5 - pico + 3)                   # nunca segura mais que uns 3 dB de pico
    x, segurou = segura(x * 10 ** (db / 20), 10 ** (-1.5 / 20))
    return x, segurou


def grava(x, saida, titulo):
    cru = x.astype('f4').tobytes()
    base = ['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-']
    meta = ['-metadata', 'title=' + titulo] if titulo else []
    subprocess.run(base + ['-c:a', 'pcm_s24le', saida + '.wav'], input=cru, check=True)
    subprocess.run(base + meta + ['-c:a', 'libmp3lame', '-b:a', '256k', saida + '.mp3'], input=cru, check=True)


def fazer(arquivo, saida=None, quer_notas=False):
    geral, partes = ler(arquivo)
    toques, mapa = montar(geral, partes)
    lista = [dict(t=round(t[0], 3), fim=round(t[1], 3), n=t[2], v=round(t[3])) for t in toques]
    da_banda = banda.montar(geral, partes, mapa, relogio) if any(v.inst != 'piano' for p in partes for v in p['vozes'].values()) else []
    lista += [dict(t=round(q['ini'], 3), fim=round(q['solta'], 3), n=banda.PECAS[q['n']] if q['i'] == 'bateria' else q['n'], v=round(q['v']), i=q['i']) for q in da_banda]
    lista.sort(key=lambda q: q['t'])
    buses, N = tocar(toques, max(p[2] for p in mapa), float(geral['final']))
    if da_banda:
        banda.tocar(da_banda, buses, N)
    x, segurou = acabamento(buses, N, float(geral['volume']))
    # cauda: some de vez no fim
    m = min(N, int(SR * min(1.5, max(.05, float(geral['final']) / 2)))); x[-m:] *= ((np.cos(np.linspace(0, np.pi, m)) + 1) / 2)[:, None]
    saida = saida or os.path.splitext(arquivo)[0]
    grava(x, saida, geral['titulo'])
    if quer_notas:
        json.dump({'titulo': geral['titulo'], 'dura': round(N / SR, 2), 'partes': [(a, round(b, 2), round(c, 2)) for a, b, c in mapa], 'notas': lista}, open(saida + '.json', 'w'), ensure_ascii=False)
    lufs, pico = mede(x)
    print(f'{geral["titulo"] or os.path.basename(arquivo)}: {N / SR:.1f} s, {len(lista)} notas, volume {lufs:.1f} LUFS, pico {pico:.1f} dB (segurou {segurou:.1f} dB)')
    if da_banda:
        print('   instrumentos: ' + ', '.join((['piano'] if toques else []) + sorted({q['i'] for q in da_banda})))
    for nome, a, b in mapa:
        print(f'   {a:6.2f} s até {b:6.2f} s   {nome}')
    print('   pronto:', saida + '.mp3', 'e .wav')


if __name__ == '__main__':
    arg = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not arg:
        print(__doc__); sys.exit(1)
    try:
        for a in arg:
            fazer(a, quer_notas='--notas' in sys.argv)
    except Erro as e:
        print('ERRO:', e); sys.exit(1)
    except FileNotFoundError as e:
        print('ERRO: não achei', e.filename); sys.exit(1)
