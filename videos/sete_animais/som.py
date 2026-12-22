"""Som da edição dos 7 animais: a voz do dono intacta + efeitos por tipo de plano + (opcional) trilha abaixada sob a voz.
Uso: python3 som.py <voz_orig.wav> <saida.wav> [--trilha D.mp3,E.mp3 --por-secao 0,0,1,0,1,0,1,0 [--ss 0] [--lufs -21]]
Efeitos (BigSoundBank): whoosh nas trocas de animal e nos títulos, baque grave ao entrar no perigo, coração, bipe de monitor,
tique-taque, bolhas no mar, grilos e asas no quarto, golpe seco nas picadas."""
import sys, json, os, subprocess, argparse
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'biblioteca3d', 'sons'))
from mesa import ler, filtro, SR

ap = argparse.ArgumentParser(); ap.add_argument('voz'); ap.add_argument('saida')
ap.add_argument('--trilha', help='uma faixa ou várias separadas por vírgula'); ap.add_argument('--ss', type=float, default=0);
ap.add_argument('--arranjo', default='', help='uma faixa só, reentrando em pontos da música: seção:segundo_da_faixa,... ex.: 0:0,2:24,3:0'); ap.add_argument('--por-secao', default='', help='índice da faixa para cada seção 0..7, ex.: 0,0,1,0,1,0,1,0'); ap.add_argument('--lufs', type=float, default=-35); ap.add_argument('--fx', type=float, default=4, help='ganho dos efeitos em dB (4 com a voz a -15 LUFS)')
A = ap.parse_args()
L = json.load(open(os.path.join(AQUI, 'linha.json'))); PL = L['planos']; fim = L['fim']
voz = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', A.voz, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
n = max(len(voz), int(fim * SR) + SR)
fx = np.zeros((n, 2), np.float32)

def somar(a, t, db, dur=None, fade=0.08):
    a = a.copy()
    if dur: a = a[:int(dur * SR)]
    f = min(len(a), int(fade * SR))
    if f > 1: a[-f:] *= np.linspace(1, 0, f)[:, None]; a[:f] *= np.linspace(0, 1, f)[:, None]
    i = int(max(0, t) * SR); a = a * (10 ** (db / 20)); j = min(n, i + len(a))
    if i < n: fx[i:j] += a[:j - i]

def tom(freq, dur, ataque=0.005):
    tt = np.arange(int(dur * SR)) / SR; s = np.sin(2 * np.pi * freq * tt) * np.minimum(1, tt / ataque)
    return np.repeat(s[:, None], 2, 1).astype(np.float32)

wh1 = filtro(ler('1796', dur=0.9), hp=250); wh2 = filtro(ler('1800', dur=0.9), hp=250)
baque = filtro(ler('1023', dur=2.5), lp=260)
coracao = filtro(ler('0218'), lp=1500)
bipe = filtro(ler('2254'), hp=300)
tique = ler('2655', ini=2, dur=20)
bolhas = filtro(ler('0150'), lp=2500)
grilos = filtro(ler('1880', ini=10, dur=40), hp=400)
asas = ler('0840')
golpe = filtro(ler('2460'), lp=3000)
clique = ler('0613', dur=0.6)

k = 0
for i, p in enumerate(PL):
    t0, t1 = p['t0'], p['t1']; d = t1 - t0; ant = PL[i - 1] if i else {}
    if p.get('tr') == 'chicote': somar(wh1 if k % 2 == 0 else wh2, t0 - 0.25, -16); k += 1
    if p.get('p') and not ant.get('p'): somar(baque, t0 - 0.03, -9, dur=2.0, fade=0.6)
    g = p.get('g'); src = p.get('src')
    if g == 'coracao': somar(coracao, t0, -14, dur=d + 0.2)
    if g == 'ecg':
        for b in np.arange(t0 + 0.1, t1 - 0.3, 0.75): somar(bipe, b, -20)
        somar(tom(1000, 1.4), t1 - 1.0, -30, fade=0.4)                       # o bipe contínuo da linha reta
    if g == 'uti':
        for b in np.arange(t0 + 0.1, t1, 0.8): somar(bipe, b, -22)
    if g == 'relogio': somar(tique, t0, -18, dur=d)
    seg = p.get('seg')
    if src in ('iru', 'tub', 'mar') or seg in ('mordida',): somar(bolhas, t0, -24, dur=d, fade=0.3)
    if src == 'qto' and seg != 'manha':
        somar(grilos, t0, -24, dur=d, fade=0.4)
        if seg in ('entra', 'voa', 'espanta', 'perceber'):
            for q in np.arange(0.1, d - 0.4, 1.6): somar(asas, t0 + q, -14 if seg != 'voa' else -17, dur=min(1.6, d - q), fade=0.3)
        if seg == 'espanta': somar(clique, t0 + 0.08, -8, dur=0.5)
    if src == 'mic' and seg in ('coagl', 'coags', 'rick', 'virus') or g in ('quebra', 'transmite', 'nervoVirus', 'corpo', 'pulmoes', 'consciente', 'rins'): somar(coracao, t0, -21, dur=d, fade=0.3)
    # golpe seco no instante exato do contato de cada cena
    toque = dict(disparo=0.32, pisa=1.55, mordida=0.85, toque=1.7, picada=0.35, picada2=1.7).get(seg, 0.30 if g == 'perfura' else 0.75 if g == 'quebra' else None)
    if toque is not None and toque < d: somar(golpe, t0 + toque, -10 if seg in ('pisa', 'disparo') else -14)
    if g == 'canudinho': somar(golpe, t0 + min(1.5, d * 0.42), -10); somar(golpe, t0 + min(1.5, d * 0.42) + 0.15, -10)
for j, tt in enumerate(L.get('titulos', [])): somar(wh2 if j % 2 else wh1, tt['t0'] - 0.15, -24)

mix = np.zeros((n, 2), np.float32); mix[:len(voz)] += voz; mix += fx * 10 ** (A.fx / 20)
tmp = A.saida + '.sem_trilha.wav'
pico = np.abs(mix).max()
if pico > 0.98: mix *= 0.98 / pico
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-t', f'{fim:.3f}', '-c:a', 'pcm_s16le', tmp], input=mix.astype(np.float32).tobytes(), check=True)
if not A.trilha:
    os.replace(tmp, A.saida)
else:
    if A.arranjo:
        # uma faixa: em cada troca de bicho ela sai e volta em outro ponto (sempre no compasso); nos trechos longos de perigo fica abafada
        w = subprocess.run(['ffmpeg', '-v', 'error', '-i', A.trilha, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; fa = np.frombuffer(w, np.float32).reshape(-1, 2)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', A.trilha, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float([l for l in r.splitlines() if ' I:' in l][-1].split()[1]); fa = fa * 10 ** ((A.lufs - I) / 20)
        t0 = {}; [t0.setdefault(p.get('sec', 0), p['t0']) for p in PL]; ent = [(t0[int(q.split(':')[0])], float(q.split(':')[1])) for q in A.arranjo.split(',')]; bed = np.zeros((n, 2), np.float32)
        for i, (ti, tm) in enumerate(ent):
            te = ent[i + 1][0] - 0.15 if i + 1 < len(ent) else fim; i0, m0 = int(ti * SR), int(tm * SR); m = min(int((te - ti) * SR), len(fa) - m0, n - i0); seg = fa[m0:m0 + m].copy()
            e, f = int((0.05 if tm else 0.4) * SR), int((1.1 if i + 1 < len(ent) else 3.0) * SR); seg[:e] *= np.linspace(0, 1, e)[:, None]; seg[-f:] *= (np.linspace(1, 0, f) ** 1.5)[:, None]; bed[i0:i0 + m] += seg
        seco, tensao, ab = filtro(bed, hp=60), filtro(bed, lp=420, hp=60) * 1.25, np.zeros(n, np.float32); i = 0
        while i < len(PL):
            j = i
            while j < len(PL) and PL[j].get('p'): j += 1
            if j > i and PL[j - 1]['t1'] - PL[i]['t0'] >= 4: ab[int(PL[i]['t0'] * SR):int(PL[j - 1]['t1'] * SR)] = 1
            i = max(j, i + 1)
        jan = np.hanning(int(0.5 * SR)); ab = np.convolve(ab, jan / jan.sum(), 'same').astype(np.float32)[:, None]; bed = seco * (1 - ab) + tensao * ab
        print('entradas', ent, 'abafado em', round(float(ab.mean()) * fim), 's')
    else:
        # trilha: cada seção (gancho + 7 bichos) usa uma das faixas, que continua de onde parou; troca com crossfade de 1,5 s no chicote.
        # Nivelada a --lufs (~10 dB abaixo da voz) sem abaixamento automático.
        faixas = []
        for f in A.trilha.split(','):
            w = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(A.ss), '-i', f, '-af', f'loudnorm=I={A.lufs}:TP=-8', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
            faixas.append(np.frombuffer(w, np.float32).reshape(-1, 2))
        ordem = [int(x) for x in A.por_secao.split(',')] if A.por_secao else [0] * 8
        secs = []
        for p in PL:
            if not secs or p.get('sec', 0) != secs[-1][0]: secs.append([p.get('sec', 0), p['t0']])
        bordas = [(sec, t0, (secs[i + 1][1] if i + 1 < len(secs) else fim)) for i, (sec, t0) in enumerate(secs)]
        cab = [0] * len(faixas); bed = np.zeros((n, 2), np.float32); xf = int(1.5 * SR)
        for sec, t0, t1 in bordas:
            fi = ordem[sec % len(ordem)] % len(faixas); fa = faixas[fi]
            i0 = max(0, int(t0 * SR) - xf // 2); i1 = min(n, int(t1 * SR) + xf // 2); m = i1 - i0
            idx = (cab[fi] + np.arange(m)) % len(fa); seg = fa[idx].copy(); cab[fi] += m - xf
            env = np.ones(m, np.float32); env[:xf] = np.linspace(0, 1, xf); env[-xf:] = np.minimum(env[-xf:], np.linspace(1, 0, xf))
            if i0 == 0: env[:xf] = np.linspace(0, 1, xf) ** 0.5
            bed[i0:i1] += seg * env[:, None]
    fo = int(3 * SR); bed[int(fim * SR) - fo:int(fim * SR)] *= np.linspace(1, 0, fo)[:, None]
    tmpm = A.saida + '.trilha.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-t', f'{fim:.3f}', '-c:a', 'pcm_s16le', tmpm], input=bed.tobytes(), check=True)
    # soma direta, no nível das prévias aprovadas pelo dono (o sidechain tirava ~7 dB e a trilha sumia); alimiter com latency=1 para não atrasar a voz
    fc = '[1:a]equalizer=f=2200:t=q:w=0.6:g=-4[m];[0:a][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97:level=0:latency=1[a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', tmpm, '-filter_complex', fc, '-map', '[a]', '-c:a', 'pcm_s16le', A.saida], check=True)
    os.remove(tmpm)
    os.remove(tmp)
print('ok: whooshes', k, 'títulos', len(L.get('titulos', [])))
