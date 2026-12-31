"""O leitor do aplicativo (JS) entende igual ao do motor (Python)?   python3 testes/compara.py"""
import glob, json, os, random, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
MOTOR = os.path.join(AQUI, '..', '..', 'motor-de-piano')
sys.path.insert(0, MOTOR)
import banda, piano

SOLTOS = [
    'Claro! Aqui está:\n```\ntitulo: X\ncompasso: 4\n[Parte 1]\n**Violino:** A4:2 B4:2 |\n- Flauta 1: C5:4 |\nCello: C3:4 |\nBateria: rock\n```\nEspero que goste!',
    '[a]\nviolino:\nA4:2 B4:2 |\n[trompa]\nC3:4 |', '[solo de violino]\nviolino: A4:4 |\n[entram os metais]\nmetais: C4:4 |',
    'tom: Am\ntonalidade: Dó maior\n[a]\ndireita: C4:4 |', '[a]\ntom: x..x..x.', '[a]\ndireita: C4:4 | C4:4 |\nbumbo: X... x... X... x...\nchimbal: x.o. x.o. x.o. x.o. x2',
    '[a]\ncaixa: | x..x..x..x.. |', '[a]\ndireita: C4:4 x8\nbateria: rock x3 virada', '[a]\ncompasso: 3\ndireita: C4:3 | C4:3 |\nbateria: valsa', '[a]\nbateria: jazz x2',
    '[a]\nbateria: bumbo+chimbal:1/2 chimbal caixa+chimbal! chimbal', '[a]\ndireita: C4:4 x4\nbumbo: @p>f:16 x...x...x...x...', '[a]\nviolinos: @pizz A4:1 B4 @arco C5 D5 |',
    'instrumento: violino\n[a]\nflauta: C2:4 |\nsaxofone: C4:4 |\nbateria: rock banana', '[a]\nbateria: rock! x2 pop\nclarinete: C5:1/2\' D5 E5 F5 |', 'andamento: 90 > 60\n[a] x2\ncordas: @trem [C3 G3 E4 C5]:4 | [F2 A3 C5]:4 |\ntimpano: C3:4x8 | C3:4 |',
    '[a]\ncompasso: livre\nviola: C4:3 D4:2.5\nbateria: samba', 'violino: do4 re4 mi4 fa4 | sol4:4 |\nviolao: C4:4 | C4:4 |', '[a]\nflauta: C5:1 D5 | E5:4 |\nviolino: C4:4 | C4:3 |\nbateria: bossa nova x1',
    '[verso]\nviolino: A4:4 |\nbateria: rock\n[refrão]\nmetais: @ff [C3 E4 G4]:4! |\nbateria: epico\n[verso]\n[refrão] x2', '[a]\nharpa: (Am)3:4~arpejo/4 | (F)3:4~onda |\nsinos: C6:4 | E9:1 - - - |', '[a]\nbateria: chimbal aberto:1 tom grave caixa -:1/2 bumbo:1/3 bumbo:1/0 xis',
    '| violino | A4:4 |', '[a]\nritmo: batida lenta\npiano: C4:4 |', 'Drums: kick:1 snare:1 kick:1 snare:1\nBass: C2:4 |\nTrumpet: C5:4 |', '[a]\ntrompete: @>f C5:4 | @muito_forte D5:4 |\nfagote: @p<f:4 C3:4 | C3:4 |', '', 'oi, tudo bem?',
]


def sorteia(rng):
    """Um texto de IA qualquer: às vezes certo, às vezes com erro."""
    t = [f'titulo: Teste {rng.randrange(99)}', f'andamento: {rng.choice(["90", "120 bpm", "70 > 100", "lento", "Allegro"])}', f'compasso: {rng.choice(["4", "3", "6/8", "4/4", "livre"])}']
    nomes = list(banda.INST) + list(banda.GRUPO) + ['direita', 'esquerda', 'piano', 'melodia', 'acordes', 'Cello', 'French Horn', 'sax', 'violino 2', 'violinos pizzicato']
    for k in range(rng.randint(1, 4)):
        t += ['', f'[parte {k}]' + rng.choice(['', '', ' x2'])]
        if rng.random() < .3: t.append('dura: %d' % rng.randint(4, 12))
        if rng.random() < .3: t.append('pedal: ' + rng.choice(['nao', 'sim', '2', 'preso']))
        for nome in rng.sample(nomes, rng.randint(1, 5)):
            bars = []
            for _ in range(rng.randint(1, 4)):
                b = []
                for _ in range(rng.randint(1, 5)):
                    n = lambda: rng.choice('CDEFGAB') + rng.choice(['', '', '#', 'b']) + str(rng.randint(1, 7))
                    p = rng.choice([n(), n(), n(), f'[{n()} {n()}]', '-', f'({rng.choice(["Am", "C", "G7", "Fmaj7"])}){rng.randint(2, 4)}'])
                    p += rng.choice(['', ':1', ':2', ':1/2', ':.5', ':1.5', ':3/4', ':2x4']) + rng.choice(['', '', '!', "'"])
                    b.append(rng.choice(['', '', '', '@p ', '@f ', '@mp>ff:4 ', '@pizz ', '@trem ', '@arco ', '@xyz ']) + p)
                bars.append(' '.join(b))
            t.append(f'{nome}: ' + ' | '.join(bars) + ' |')
        if rng.random() < .7:
            r = lambda: rng.choice(list(banda.RITMO) + ['swing', 'forró', 'banana'])
            t.append(rng.choice([f'bateria: {r()} x{rng.randint(1, 4)} {r()}', f'bateria: {r()}', 'bumbo: ' + ''.join(rng.choice('x..Xo ') for _ in range(rng.randint(3, 20))) + 'x', 'chimbal: |' + '|'.join(''.join(rng.choice('x.o') for _ in range(rng.choice([8, 12, 16, 7]))) for _ in range(2)) + '|',
                                 'bateria: bumbo:1 caixa+chimbal:1/2! chimbal ' + rng.choice(['', 'x2']), 'bateria: @p>f:8 ' + r() + ' x2 virada']))
    return '\n'.join(t)


def python(t):
    f = lambda x: round(float(x), 4)
    geral, partes, avisos = piano.ler_texto(t)
    o = dict(geral=geral, avisos=[[a['l'], a['tipo'], a['msg']] for a in avisos], partes=[dict(nome=p['nome'], op=p['op'], vozes=[dict(
        nome=v.nome, inst=v.inst, t=f(v.t), ev=sorted(([f(e[0]), f(e[1]), list(e[2]), e[3], bool(e[4])] for e in v.ev), key=lambda e: (e[0], e[2][0], e[3], e[1])),
        forca=[[f(x[0]), x[1], x[2] or None, f(x[3] or 0)] for x in v.forca], modos=[[f(m[0]), m[1]] for m in v.modos]) for v in p['vozes'].values()]) for p in partes])
    if partes:
        g = {**geral, 'humano': '0'}
        ts, mapa = piano.montar(g, partes)
        bs = banda.montar(g, partes, mapa, piano.relogio)
        ms = lambda x: int(x * 1e3 + .5)
        o['mapa'] = [[a, f(b), f(c)] for a, b, c in mapa]
        o['toques'] = sorted([['piano', q[2], ms(q[0]), ms(q[1]), round(q[3], 1), '', False] for q in ts] +
                             [[q['i'], q['n'], ms(q['ini']), ms(q['solta']), round(q['v'], 1), q.get('jeito', ''), bool(q.get('liga'))] for q in bs], key=lambda q: (q[2], q[0], q[1], q[4], q[3]))
    return o


def perto(a, b, onde=''):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b: return f'{onde}.{k} falta de um lado'
            r = perto(a[k], b[k], f'{onde}.{k}')
            if r: return r
        return
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b): return f'{onde}: {len(a)} e {len(b)} itens'
        for i, (x, y) in enumerate(zip(a, b)):
            r = perto(x, y, f'{onde}[{i}]')
            if r: return r
        return
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        lim = 1.01 if onde.startswith('.toques') and not onde.endswith('[1]') else 2e-4
        return None if abs(a - b) <= lim else f'{onde}: {a} e {b}'
    return None if a == b else f'{onde}: {a!r} e {b!r}'


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    arqs = sorted(glob.glob(os.path.join(MOTOR, 'exemplos', '*.txt')))
    rng = random.Random(5)
    ts = [open(a, encoding='utf-8').read() for a in arqs] + SOLTOS + [sorteia(rng) for _ in range(n)]
    js = json.loads(subprocess.run(['node', os.path.join(AQUI, 'le.js')], input=json.dumps(ts).encode(), capture_output=True, check=True).stdout)
    ruins = 0
    for i, (t, j) in enumerate(zip(ts, js)):
        r = perto(python(t), j)
        if r:
            ruins += 1
            if ruins <= 6: print(f'--- texto {i} diferente: motor e app{r}\n{t[:900] if ruins <= 2 else ""}')
    print(f'{len(ts) - ruins} de {len(ts)} textos iguais')
    sys.exit(bool(ruins))
