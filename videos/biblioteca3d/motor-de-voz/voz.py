#!/usr/bin/env python3
"""MOTOR DE VOZ: entra um roteiro, sai a narração pronta.

    python3 voz.py roteiro.txt            # sai roteiro.mp3, .wav, .srt (legenda) e .json (hora de cada palavra)
    python3 voz.py roteiro.txt --ver      # só confere o roteiro e diz quanto demora
    python3 voz.py --vozes                # lista as vozes e os jeitos

Na primeira vez ele se instala sozinho (uns 10 GB em ~/.cache/motor-de-voz). O que já foi gravado fica
guardado: mudar uma linha do roteiro só regrava aquela linha.
"""
import hashlib, json, os, re, subprocess, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import roteiro
CASA = os.environ.get('MOTOR_DE_VOZ', os.path.expanduser('~/.cache/motor-de-voz'))
SR, VERSAO = 48000, 1
# descrição de cada jeito: o modelo obedece em inglês, a fala sai em português
JEITO = {'narrador': 'engaging documentary narrator, calm and confident', 'conversa': 'casual friendly conversation, relaxed',
         'alegre': 'very happy, excited, smiling', 'triste': 'deeply sad, slow and soft, holding back tears',
         'bravo': 'furious, shouting angrily', 'medo': 'terrified, trembling voice, breathing fast',
         'sussurro': 'whispering very softly, breathy', 'suspense': 'dark mysterious storyteller, slow, low, tense'}


UNI = 'zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis dezessete dezoito dezenove'.split()
DEZ = '_ _ vinte trinta quarenta cinquenta sessenta setenta oitenta noventa'.split()
CEM = '_ cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos'.split()
IGUAL = {'para': 'pra', 'está': 'tá', 'estava': 'tava', 'estou': 'tô', 'catorze': 'quatorze', 'uma': 'um', 'duas': 'dois'}


def extenso(n):
    if n < 20: return UNI[n]
    if n < 100: return DEZ[n // 10] + (' e ' + UNI[n % 10] if n % 10 else '')
    if n == 100: return 'cem'
    if n < 1000: return CEM[n // 100] + (' e ' + extenso(n % 100) if n % 100 else '')
    m, r = divmod(n, 1000)
    return ('' if m == 1 else extenso(m) + ' ') + 'mil' + ((' e ' if r < 100 or r % 100 == 0 else ' ') + extenso(r) if r else '')


def palavras(s):
    """Palavras pra comparar: "6 horas" e "seis horas" valem o mesmo, "para" e "pra" também."""
    s = re.sub(r'(?<=\d)\.(?=\d{3}\b)', '', s.lower())
    s = re.sub(r'\d+', lambda m: ' ' + (extenso(int(m[0])) if len(m[0]) < 7 else m[0]) + ' ', s)
    return [IGUAL.get(p, p) for p in re.sub(r'[^\w ]', ' ', s).split()]


def erradas(certo, ouvido):
    """Fração de palavras trocadas, engolidas ou inventadas."""
    a, b = palavras(certo), palavras(ouvido); d = list(range(len(b) + 1))
    if roteiro.simples(''.join(a)) == roteiro.simples(''.join(b)):       # "maré voltar" e "mar é voltar" soam igual
        return 0.
    for i, x in enumerate(a, 1):
        ant, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            ant, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, ant + (x != y))
    return d[-1] / max(1, len(a))


class Estudio:
    """Carrega cada modelo só na hora em que precisa dele."""
    def __init__(s):
        s._v = s._o = None

    @property
    def voz(s):
        if s._v is None:
            from voxcpm import VoxCPM
            s._v = VoxCPM.from_pretrained(f'{CASA}/m/VoxCPM2', load_denoiser=False, optimize=False)
        return s._v

    def ouve(s, caminho):
        if s._o is None:
            s._o = subprocess.Popen([sys.executable, f'{AQUI}/ouvinte.py', f'{CASA}/m/ouvinte'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        s._o.stdin.write(os.path.abspath(caminho) + '\n'); s._o.stdin.flush()
        r = s._o.stdout.readline()
        if not r:
            raise SystemExit('ERRO: o conferente parou')
        return json.loads(r)

    def grava(s, voz, jeito, texto, semente=0):
        """Uma fala: grava, escuta e, se alguma palavra saiu errada ou o canto tremeu, tenta de novo (até 3) e fica com a melhor."""
        import numpy as np, soundfile as sf, torch
        ref = f'{AQUI}/vozes/{voz}_{jeito}.wav'
        with open(f'{AQUI}/vozes/{voz}_{jeito}.txt', encoding='utf-8') as a:
            dito = a.read().strip()
        with open(ref, 'rb') as a:
            marca = hashlib.sha1(a.read()).hexdigest()
        ch = hashlib.sha1(json.dumps([VERSAO, marca, dito, texto, semente] + [TREMOR] * (jeito == 'canta')).encode()).hexdigest()[:20]
        os.makedirs(f'{CASA}/gravado', exist_ok=True); g = f'{CASA}/gravado/{ch}'
        if os.path.exists(g + '.json'):
            with open(g + '.json', encoding='utf-8') as a:
                return sf.read(g + '.wav', dtype='float32')[0], json.load(a)
        melhor = None
        for vez in range(3):
            torch.manual_seed(semente + 11 + vez * 101)
            y = s.voz.generate(text=texto, prompt_wav_path=ref, prompt_text=dito, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)
            y = apara(np.asarray(y, np.float32)); sf.write(g + '.tenta.wav', y, SR); t, ps = s.ouve(g + '.tenta.wav'); e = erradas(texto, t)
            if e > .08:
                print(f'    tentativa {vez + 1}: ouvi "{t}"', flush=True)
            tr = tremor(y) if jeito == 'canta' else 0.
            if tr > TREMOR:
                print(f'    tentativa {vez + 1}: a voz tremeu ({tr:.2f})', flush=True)
            nota = max(e, .08) + max(tr - TREMOR, 0.)              # palavra certa e voz firme
            if melhor is None or nota < melhor[1]['nota']:
                melhor = (y, {'nota': round(nota, 3), 'tremor': round(tr, 2), 'erro': round(e, 3), 'ouviu': t, 'palavras': ps, 'tentativas': vez + 1})
            if e <= .08 and tr <= TREMOR:
                break
        os.remove(g + '.tenta.wav')
        sf.write(g + '.wav', melhor[0], SR, subtype='FLOAT')
        with open(g + '.json', 'w', encoding='utf-8') as a:
            json.dump(melhor[1], a, ensure_ascii=False)
        return melhor


TREMOR = .9     # o canto que o dono aprovou oscila até .89; acima disso, grava de novo


def tremor(y):
    """Quanto a altura da voz balança (de 4 a 9 vezes por segundo), em semitons."""
    import numpy as np, pyworld as pw
    from scipy.signal import butter, sosfiltfilt
    y = np.asarray(y, np.float64); p, t = pw.harvest(y, SR, f0_floor=65, f0_ceil=600); p = pw.stonemask(y, p, t, SR)
    sos = butter(2, [4, 9], 'band', fs=200, output='sos'); r = []; i = 0
    while i < len(p):
        j = i + 1
        while p[i] > 0 and j < len(p) and p[j] > 0:
            j += 1
        if j - i >= 50:
            r.append(np.std(sosfiltfilt(sos, 69 + 12 * np.log2(p[i:j] / 440))))
        i = j
    return float(np.mean(r)) if r else 0.


def apara(y):
    """Tira o silêncio das pontas e suaviza a entrada e a saída."""
    import librosa, numpy as np
    _, (a, b) = librosa.effects.trim(y, top_db=42, frame_length=2048, hop_length=256)
    y = y[max(0, a - int(.03 * SR)):b + int(.09 * SR)].copy(); n = min(len(y) // 2, int(.012 * SR))
    if n:
        y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n)
    return y


def sopra(y):
    """Sussurro de verdade: as cordas vocais param de vibrar e só passa ar. A boca (o espectro) fica igual."""
    import numpy as np, pyworld as pw
    x = np.ascontiguousarray(y, np.float64); f0, t = pw.harvest(x, SR, f0_floor=60, f0_ceil=600); f0 = pw.stonemask(x, f0, t, SR)
    sp = pw.cheaptrick(x, f0, t, SR); f = np.linspace(0, SR / 2, sp.shape[1])
    som = (f0 > 0).astype(float); k = np.hanning(9); som = np.convolve(som, k / k.sum(), 'same')[:, None]
    # sem vibração sobra pouco grave e mais agudo; as consoantes, que já eram ar, ficam como estão
    db = np.interp(f, [0, 150, 500, 1200, 3000, 6000, SR / 2], [-34, -30, -16, -5, 2, 3, 0])
    sp = sp * 10 ** (db[None] * som / 10)
    z = pw.synthesize(np.zeros_like(f0), np.ascontiguousarray(sp), np.ones_like(sp), SR)[:len(y)]
    return z.astype(np.float32)


def nivela(y, jeito):
    """Todas as falas no mesmo volume; sussurro um pouco abaixo e grito um pouco acima."""
    import numpy as np
    r = np.sqrt(np.convolve(y ** 2, np.ones(4800) / 4800, 'same')); r = r[r > r.max() * .1]
    db = {'sussurro': -5, 'triste': -1.5, 'suspense': -1, 'medo': -1, 'bravo': 1.5}.get(jeito, 0)
    return y * (10 ** ((-14.5 + db) / 20) / max(1e-5, float(np.sqrt((r ** 2).mean()))))


def legenda(falas):
    def h(t):
        ms = round(t * 1000); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    return '\n'.join(f'{i}\n{h(f["inicio"])} --> {h(f["fim"])}\n{f["texto"]}\n' for i, f in enumerate(falas, 1))


def faz(caminho, semente=0):
    import librosa, numpy as np, soundfile as sf
    with open(caminho, encoding='utf-8') as a:
        dados, linhas = roteiro.le(a.read())
    est, partes, falas, agora, avisos = Estudio(), [], [], .15, []
    def poe(y, texto, l, ps):
        nonlocal agora
        partes.append((agora, y)); falas.append({'inicio': round(agora, 3), 'fim': round(agora + len(y) / SR, 3), 'voz': l['voz'], 'jeito': l['jeito'], 'texto': texto, 'palavras': ps})
        agora += len(y) / SR
    for i, l in enumerate(linhas):
        if l['tipo'] == 'pausa':
            agora += l['segundos']; continue
        if i and linhas[i - 1]['tipo'] != 'pausa':
            agora += dados['pausa']
        ps = roteiro.pedacos(l['texto'])
        for k, p in enumerate(ps):
            if k:
                agora += .32
            y, m = est.grava(l['voz'], l['jeito'], p, semente)
            if l['jeito'] == 'sussurro':
                y = sopra(y)
            poe(nivela(y, l['jeito']), p, l, [(w, round(agora + a, 3), round(agora + b, 3)) for w, a, b in m['palavras']])
            if m['erro'] > .08:
                avisos.append(f'linha {l["linha"]}: escuta esta com atenção. Era "{p}" e eu ouvi "{m["ouviu"]}"')
        print(f'  {i + 1}/{len(linhas)}  {l["voz"]} ({l["jeito"]})', flush=True)
    x = np.zeros(int((agora + .4) * SR), np.float32)
    for t, y in partes:
        a = int(t * SR); x[a:a + len(y)] += y[:len(x) - a]
    pico = float(np.abs(x).max())
    if pico > .89:                                               # segura só os picos, sem abaixar tudo
        lim = .6; m = np.abs(x) > lim; x[m] = np.sign(x[m]) * (lim + (.89 - lim) * np.tanh((np.abs(x[m]) - lim) / (.89 - lim)))
    base = os.path.splitext(caminho)[0]
    sf.write(base + '.wav', x, SR, subtype='PCM_24')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', base + '.wav', '-metadata', f'title={dados["titulo"]}', '-b:a', '192k', base + '.mp3'], check=True)
    with open(base + '.srt', 'w', encoding='utf-8') as a:
        a.write(legenda(falas))
    with open(base + '.json', 'w', encoding='utf-8') as a:
        json.dump({'titulo': dados['titulo'], 'duracao': round(len(x) / SR, 3), 'falas': falas}, a, ensure_ascii=False, indent=1)
    for v in avisos:
        print('AVISO', v)
    print(f'pronto: {base}.mp3  ({len(x) / SR:.1f} s)')
    return avisos


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if '--vozes' in sys.argv:
        print('vozes: ' + ', '.join(roteiro.vozes()) + '\njeitos: ' + ', '.join(roteiro.JEITOS)); return
    if len(a) != 1:
        print(__doc__); return
    try:
        with open(a[0], encoding='utf-8') as f:
            _, linhas = roteiro.le(f.read())
        n = sum(len(palavras(l['texto'])) for l in linhas if l['tipo'] == 'fala')
        s = n / 2.6 + sum(l.get('segundos', 0) for l in linhas)
        if not os.environ.get('VOZ_JA_AVISOU'):
            print(f'roteiro certo: {len(linhas)} linhas, mais ou menos {s:.0f} s de áudio. Sem placa de vídeo, cada segundo leva uns 6 para gravar.', flush=True)
        os.environ['VOZ_JA_AVISOU'] = '1'
        if '--ver' in sys.argv:
            return
        import instala
        instala.garante()   # troca para o Python do motor, se preciso
        faz(a[0])
    except roteiro.Erro as e:
        raise SystemExit(f'ERRO no roteiro: {e}')


if __name__ == '__main__':
    main()
