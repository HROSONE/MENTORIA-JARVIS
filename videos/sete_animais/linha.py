# Linha do tempo do vídeo "7 animais que parecem inofensivos" (16:9, voz do dono).
# Cada plano começa numa palavra da fala ('@palavra' procura a partir do plano anterior, sem acento e minúsculo,
# na grafia do Whisper) ou num tempo em segundos. Saída: linha.json, lida pelo editor (index.html).
#   F(âncora, 'i:polvo_00', kb)   foto (i: iNaturalist, w: Wikipédia) com movimento lento (in, out, esq, dir, cima, baixo)
#   G(âncora, 'nome', ...)        gráfico 2D desenhado em js/g2d.js
#   Q(âncora, 'iru', quadro)      sequência de quadros 3D (iru: irukandji, tub: tubarão)
# Opções comuns: p=1 (perigo: cor mais escura e vermelha), tr='chicote'|'flash' (transição de entrada), sec=n (número do canto).
import math, json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
PAL = json.load(open(os.path.join(AQUI, 'palavras.json')))
FIM = 512.98
PLANOS = []
_ult = [0.0]

def ancora(a):
    if isinstance(a, (int, float)): return float(a)
    off = 0.0
    if '+' in a: a, o = a.split('+'); off = float(o)
    elif a.count('-') == 1 and a.rsplit('-', 1)[1].replace('.', '').isdigit(): a, o = a.rsplit('-', 1); off = -float(o)
    w = a.lstrip('@')
    for ini, fim, txt in PAL:
        if ini > _ult[0] + 0.1 and txt.startswith(w): return max(0.0, ini - 0.08 + off)
    raise SystemExit(f'palavra não achada depois de {_ult[0]:.2f}: {w}')

def _add(a, d):
    t = ancora(a); assert t >= _ult[0] - 1e-6, (a, t, _ult[0]); _ult[0] = t; d['t0'] = round(t, 3); PLANOS.append(d)
def F(anc, f, kb='in', **o): _add(anc, dict(k='foto', f=f, kb=kb, **o))
def G(anc, nome, **o): _add(anc, dict(k='g', g=nome, **o))
def Q(anc, src, ini=0, **o): _add(anc, dict(k='seq', src=src, ini=ini, **o))
# trechos das cenas 3D: qto (quarto3d), mar (mar3d), mic (micro3d); quadro inicial e final saem de segs_<src>.json (30 fps)
SEGS = {}
for _s in ('qto', 'mar', 'mic'):
    _t = 0
    for _n, _d in json.load(open(os.path.join(AQUI, f"segs_{dict(qto='qto', mar='mar', mic='micro')[_s]}.json"))): SEGS[_s, _n] = (math.ceil(_t * 30 - 1e-6), math.floor((_t + _d) * 30 - 1e-6)); _t += _d
def S(anc, src, seg, **o): i, f = SEGS[src, seg]; _add(anc, dict(k='seq', src=src, seg=seg, ini=i, ate=f, **o))

# ---------------------------------------------------------------- abertura: o tubarão
Q(0, 'tub', 0)
F('@mordida', 'w:Great_white_shark_07', 'in', p=1)
F('@te+0.05', 'w:Great_white_shark_05', 'out', p=1)
G('@porem', 'sete')
G('@mandar', 'cova', p=1)
F('@ultimo', 'i:morcego_06', 'in', p=1)
S('@mata', 'qto', 'perceber', p=1)
# ---------------------------------------------------------------- 1 polvo-de-anéis-azuis
F('@primeiro', 'i:polvo_00', 'in', sec=1, tr='chicote')
F('@imagine', 'i:polvo_12', 'esq')
S('@palma', 'mic', 'palma', f='i:polvo_00', sobre='palma')
F('@mortal-0.3', 'i:polvo_04', 'in', p=1)
G('@minusculo', 'regua', f='i:polvo_12', mn=10, mx=20, tot=30)
F('@aguas', 'i:polvo_21', 'in')
G('@pacifico', 'mapa', reg='indopac')
G('@australia', 'mapa', reg='indopac', foco='aus_asia')
F('@torna', 'i:polvo_05', 'in')
F('@mecanismo', 'i:polvo_13', 'dir')
G('@quando', 'aneis', f='i:polvo_00')
F('@predadores', 'i:polvo_16', 'in', p=1)
F('@tocar', 'i:polvo_22', 'in')
S('@morder', 'mic', 'mordida', sobre='mordida', p=1)
G('@tetrodoxina', 'tetro')
G('@baiacum', 'igual', a='i:polvo_04', b='i:baiacu_07')
G('@bloqueia', 'nervo', modo='bloqueio')
G('@musculos', 'corpo', ef='paralisia')
G('@dormencia', 'corpo', ef='dormencia')
G('@paralisia', 'pulmoes', modo='para', p=1)
G('@consciente', 'consciente', p=1)
G('@antidoto', 'antidoto', tem=0)
G('@atendimento', 'uti')
G('@organismo', 'eliminar')
# ---------------------------------------------------------------- 2 caracol-cone
F('@segundo', 'i:cone_14', 'in', sec=2, tr='chicote')
F('@pegar', 'i:cone_06', 'in')
F('@dentro', 'i:cone_18', 'in', p=1)
F('@caracol', 'i:cone_15', 'out')
G('@medir', 'regua', f='i:cone_14', mn=5, mx=15, tot=20)
G('@aguas', 'mapa', reg='indopac')
F('@entre', 'i:cone_16', 'in')
F('@aparencia', 'i:cone_10', 'in')
S('@armo', 'mar', 'dente')
S('@quando', 'mar', 'tromba')
S('@dispara', 'mar', 'disparo', p=1)
S('@coquetel', 'mar', 'veneno', p=1)
F('@perigo', 'i:cone_18', 'esq')
F('@geografo', 'i:cone_14', 'in')
G('@toxicacoes', 'corpo', ef='alerta', p=1)
G('@toxina', 'nervo', modo='juncao')
G('@dor', 'corpo', ef='dor_mao')
G('@dormencia', 'corpo', ef='dormencia')
G('@paralisia', 'corpo', ef='paralisia')
G('@insuficiencia', 'pulmoes', modo='para', p=1)
G('@assustador', 'antidoto', tem=0)
G('@casos', 'uti')
F(134.38, 'i:cone_14', 'out')
F('@longe', 'i:cone_08', 'out')
F('@escondida-0.6', 'i:cone_16', 'in', p=1)
# ---------------------------------------------------------------- 3 água-viva irukandji
Q('@terceiro', 'iru', 0, sec=3, tr='chicote')
F('@entrar', 'w:Snorkeling_01', 'in')
S('@picada', 'mar', 'picada')
F('@nadando', 'w:Snorkeling_09', 'dir')
G('@alguns', 'relogio', modo='minutos')
G('@reagir', 'corpo', ef='sindrome', p=1)
Q('@essa', 'iru', 150)
F('@extremamente', 'w:Irukandji_jellyfish_00', 'in')
Q('@apenas', 'iru', 300)
Q('@tentaculos', 'iru', 450)
G('@vive', 'mapa', reg='aus_norte')
Q('@torna', 'iru', 500, p=1)
G('@sindrome', 'corpo', ef='sindrome', p=1)
S('@inicialmente', 'mar', 'picada2')
G('@porem', 'relogio', modo='minutos')
G('@dores', 'corpo', ef='costas', p=1)
G('@abdomen', 'corpo', ef='abdomen', p=1)
G('@nauseas', 'corpo', ef='vomito')
G('@suo', 'corpo', ef='suor')
G('@ansiedade', 'corpo', ef='ansiedade')
G('@sensacao', 'corpo', ef='pavor', p=1)
G('@casos', 'pressao', p=1)
G('@problemas', 'coracao', modo='arritmia', p=1)
G('@insuficiencia', 'coracao', modo='falha', p=1)
G(203.0, 'moeda')
Q(207.88, 'iru', 600)
Q(210.40, 'iru', 20)
# ---------------------------------------------------------------- 4 peixe-pedra
F('@quarto', 'i:pedra_18', 'in', sec=4, tr='chicote')
S('@caminhando', 'mar', 'andar')
S('@dai', 'mar', 'pisa')
F(223.96, 'i:pedra_17', 'in', p=1)
F('@esse', 'i:pedra_04', 'in')
G('@medir', 'regua', f='i:pedra_03', mn=30, mx=40, tot=50)
G('@aguas', 'mapa', reg='indopac')
F('@escondido', 'i:pedra_10', 'esq')
F(238.40, 'i:pedra_05', 'in', spot=[0.47, 0.5, 0.3])
F(242.28, 'i:pedra_08', 'in')
F('@cheia', 'i:pedra_15', 'dir')
F(248.2, 'i:pedra_06', 'in', spot=[0.5, 0.45, 0.32])
F(251.56, 'i:pedra_13', 'in')
S('@nadadeiras', 'mar', 'erguer')
G('@perfurar', 'perfura', p=1)
G('@picada', 'corpo', ef='dor_pe', p=1)
G('@enchar', 'corpo', ef='inchaco')
G('@alteracoes', 'pressao')
G('@fraqueza', 'corpo', ef='fraqueza')
G('@problemas', 'coracao', modo='arritmia', p=1)
G('@respira', 'pulmoes', modo='para', p=1)
F(269.62, 'i:pedra_07', 'in')
F(274.22, 'i:pedra_21', 'in')
F('@algumas', 'i:pedra_17', 'in', p=1)
# ---------------------------------------------------------------- 5 lonomia
F('@agora', 'i:lonlarva_09', 'out', sec=5, tr='chicote')
S('@sentir', 'mic', 'toque', sobre='toque')
F(289.84, 'i:lonlarva_08', 'in', p=1)
F('@essa', 'i:lonlarva_04', 'in')
G('@brasil', 'mapa', reg='brasil_sse')
G(301.16, 'regua', f='i:lonlarva_05', mn=5, mx=7, tot=10)
F('@agrupada', 'i:lonlarva_06', 'cima')
F('@aparencia', 'i:lonlarva_00', 'in')
F(309.12, 'i:lonlarva_03', 'in')
G('@quando', 'quebra', p=1)
G(317.10, 'corpo', ef='alerta')
S('@veneno', 'mic', 'coagl')
G('@matoma', 'corpo', ef='hematomas', p=1)
G('@nariz', 'rosto', p=1)
G('@hemorragias', 'corpo', ef='hemorragia', p=1)
G(331.46, 'rins', p=1)
G('@ate', 'ecg', modo='para', p=1)
G(335.28, 'corpo', ef='leve')
G('@enquanto', 'relogio', modo='horas')
G('@existe', 'antidoto', tem=1)
F(349.20, 'i:lonlarva_09', 'in')
F(353.46, 'i:lonlarva_07', 'in')
F('@consequencias', 'i:lonlarva_02', 'in', p=1)
# ---------------------------------------------------------------- 6 carrapato
F('@sexo', 'i:carrapato_00', 'in', sec=6, tr='chicote')
F(364.24, 'i:carrapato_05', 'esq')
F('@parasita', 'i:carrapato2_02', 'in', p=1)
F('@esse', 'i:carrapato_03', 'in')
F('@dependendo', 'i:carrapato_02', 'in')
G('@depois', 'crescer', a='i:carrapato3_07', b='i:carrapato2_02')
F(379.76, 'i:carrapato_00', 'in')
F('@pastagens', 'i:boi_02', 'in')
F('@urbanas', 'i:carrapato3_06', 'in')
F('@animais', 'i:cavalo_04', 'in')
F(386.86, 'i:carrapato2_02', 'in')
G('@durante', 'transmite')
F(396.22, 'i:carrapato_04', 'in')
S('@bacteria', 'mic', 'rick', p=1)
G('@depois', 'corpo', ef='febre')
G('@dor', 'corpo', ef='cabeca')
G('@musculares', 'corpo', ef='musculos')
G('@nauseas', 'corpo', ef='vomito')
G('@manchas', 'corpo', ef='manchas', p=1)
G(409.40, 'remedio')
G('@complicacoes', 'corpo', ef='alerta', p=1)
G('@levar', 'ecg', modo='para', p=1)
F(416.0, 'i:carrapato3_08', 'in')
G(421.64, 'checar', f='i:carrapato3_08')
F('@afinal', 'i:carrapato3_06', 'out', p=1)
# ---------------------------------------------------------------- 7 morcego-vampiro
S('@ultimo', 'qto', 'dorme', sec=7, tr='chicote')
S('@sem', 'qto', 'entra')
S('@pousar', 'qto', 'pousa')
S('@fazer', 'qto', 'corte', p=1)
F(444.92, 'i:morcego_00', 'in', p=1)
G('@americas', 'mapa', reg='americas', foco='brasil')
G(450.26, 'regua', f='i:morcego_07', mn=7, mx=9, tot=12)
F('@exclusivamente', 'i:morcego_15', 'in')
G('@animais', 'trio', a='i:boi_00', b='i:cavalo_05', c='i:galinha_03')
F(458.90, 'i:morcego_07', 'in')
G('@diferentemente', 'canudinho', f='i:morcego_07')
F(465.88, 'i:morcego_14', 'in', p=1)
S('@lambe', 'qto', 'lambe')
S(470.82, 'mic', 'coags')
F(477.60, 'i:morcego_13', 'in', p=1)
S(479.58, 'qto', 'corte2')
S('@maior', 'mic', 'virus', p=1)
G('@sistema', 'nervoVirus', p=1)
F(489.28, 'i:morcego_22', 'in')
S(490.82, 'qto', 'ferida')
S(496.0, 'qto', 'voa')
S(501.80, 'qto', 'espanta')
F('@afinal', 'i:morcego_19', 'in')
G(506.66, 'nervoVirus', p=1)
S('@ainda', 'qto', 'manha', p=1, fim=1)

# duração de cada plano = até o próximo
for a, b in zip(PLANOS, PLANOS[1:] + [dict(t0=FIM)]): a['t1'] = b['t0']
sec = 0
for p in PLANOS:
    sec = p.get('sec', sec); p['sec'] = sec
curtos = [(round(p['t0'], 2), p.get('g') or p.get('f') or p.get('src'), round(p['t1'] - p['t0'], 2)) for p in PLANOS if p['t1'] - p['t0'] < 0.9]

# ---------------------------------------------------------------- títulos grandes (nomes de bichos, toxinas, doenças)
# (âncora, texto, subtítulo, tipo): tipo 'nome' = animal (azul), 'perigo' = efeito grave (vermelho), 'termo' = substância/tratamento (amarelo)
TIT = [
    (15.84, 'POLVO-DE-ANÉIS-AZUIS', 'gênero Hapalochlaena', 'nome'),
    (46.88, 'TETRODOTOXINA', 'neurotoxina', 'termo'),
    (60.10, 'PARALISIA', 'dos músculos da respiração', 'perigo'),
    (88.26, 'CARACOL-CONE', 'família Conidae', 'nome'),
    (112.06, 'CONE-GEÓGRAFO', 'Conus geographus', 'nome'),
    (123.46, 'INSUFICIÊNCIA RESPIRATÓRIA', '', 'perigo'),
    (154.36, 'ÁGUA-VIVA IRUKANDJI', 'Carukia barnesi', 'nome'),
    (177.38, 'SÍNDROME DE IRUKANDJI', '', 'perigo'),
    (201.60, 'INSUFICIÊNCIA CARDÍACA', '', 'perigo'),
    (228.76, 'PEIXE-PEDRA', 'gênero Synanceia', 'nome'),
    (295.34, 'LONOMIA OBLIQUA', 'a taturana', 'nome'),
    (322.36, 'COAGULAÇÃO DO SANGUE', 'o veneno ataca', 'termo'),
    (327.78, 'HEMORRAGIA INTERNA', '', 'perigo'),
    (333.38, 'INSUFICIÊNCIA RENAL', '', 'perigo'),
    (345.42, 'SORO ANTILONÔMICO', 'Instituto Butantan', 'termo'),
    (397.98, 'CARRAPATO-ESTRELA', 'Amblyomma sculptum', 'nome'),
    (401.28, 'FEBRE MACULOSA', 'bactéria Rickettsia rickettsii', 'perigo'),
    (446.12, 'MORCEGO-VAMPIRO', 'Desmodus rotundus', 'nome'),
    (472.24, 'ANTICOAGULANTES', 'na saliva', 'termo'),
    (485.04, 'RAIVA', 'doença viral', 'perigo'),
]
TITULOS = []
for i, (t, txt, sub, tipo) in enumerate(TIT):
    prox = TIT[i + 1][0] if i + 1 < len(TIT) else FIM
    TITULOS.append(dict(t0=round(t - 0.05, 2), t1=round(min(t + 2.8, prox - 0.15), 2), txt=txt, sub=sub, tipo=tipo))

json.dump(dict(fim=FIM, planos=PLANOS, titulos=TITULOS), open(os.path.join(AQUI, 'linha.json'), 'w'), ensure_ascii=False, indent=0)
print(len(PLANOS), 'planos; média', round(FIM / len(PLANOS), 2), 's; curtos:', curtos)
