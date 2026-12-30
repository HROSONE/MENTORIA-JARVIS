#!/usr/bin/env python3
"""MONTADOR do Arroz soltinho: cenas prontas + efeitos por cena (som.py) + trilha (trilha.py) + voz, sem renderizar nada de novo.
uso: python3 monta.py pasta_seg pasta_sfx pasta_musicas saida.mp4 [--cenas b01-b07] [--voz falas.json voz.wav]
falas.json (quando a narração chegar) = {"b01": [inicio, fim], ...} em segundos dentro da voz.wav já limpa. A cena passa a durar fala + folga:
sobra é cortada no fim dos planos (nunca em cima de um golpe marcado em FICA) e falta é coberta com câmera lenta suave (até 12%)."""
import numpy as np, subprocess, sys, os, json, argparse
from scipy.signal import butter, sosfilt
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import roteiro; from limite import segura
ap = argparse.ArgumentParser(); [ap.add_argument(x) for x in ('seg', 'sfx', 'mus', 'saida')]; ap.add_argument('--cenas', default='b01-b77'); ap.add_argument('--voz', nargs=2); ap.add_argument('--musica', type=float, default=-24., help='nível da música nos vãos da fala'); ap.add_argument('--preto', type=float, default=9., help='quantos dB a música abaixa sob a fala'); ap.add_argument('--kbps', type=int, default=0, help='taxa do vídeo para caber no envio (6150 = 8 min em 390 MB)'); ap.add_argument('--alvo', type=float, help='duração total desejada em segundos: as folgas de ação entre as falas crescem ou encolhem juntas'); ap.add_argument('--previa', action='store_true', help='grava rápido'); ap.add_argument('--so-som', action='store_true', help='grava só o .wav (para trocar a trilha sem mexer na imagem)'); a = ap.parse_args(); SR = 48000
N = {}
for p in json.load(open(AQUI + '/linha.json'))['cenas']: N[p['n'][:3]] = N.get(p['n'][:3], 0) + p['nq']
for c in N:                                                                                    # quadros que existem de verdade no arquivo da cena
    if os.path.exists(f'{a.seg}/{c}.mp4'): N[c] = min(N[c], int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f'{a.seg}/{c}.mp4'], capture_output=True, text=True).stdout.strip().strip(',') or N[c]))
for c, q in dict(b15=144).items(): N[c] = min(N[c], q)                                      # b15: para no "três" (depois a mão passa raspando no rosto)
i, j = [int(x[1:]) for x in a.cenas.split('-')]; LISTA = [f'b{k:02d}' for k in range(i, j + 1)]
if j == 77: LISTA = [c for c in LISTA if c < 'b65'] + ['b69', 'b73', 'b74', 'b75', 'b71', 'b76', 'b77']      # final escolhido pelo dono (29/12): ninguém come, é ESTE arroz que queima
def le(f, ini=0, dur=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ini)] + (['-t', str(dur)] if dur else []) + ['-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
# até que segundo a ação da cena precisa continuar na tela (o resto é folga)
FICA = dict(b01=3.6, b02=3.4, b03=5.2, b06=1.8, b11=3.0, b14=4.2, b19=3.0, b20=6.4, b29=7.0, b32=2.4, b35=3.2, b36=4.6, b40=5.0, b42=9.0, b43=5.4, b46=5.2, b52=7.4, b54=6.6, b57=9.2, b63=6.8, b65=3.6, b66=5.8, b68=9.6, b70=2.6, b72=11, b73=4.4, b74=3.6, b75=2.7, b77=4.0)
# relances: trecho de outra cena por cima desta, com o som dela: cena -> [(em que segundo entra, duração, cena de origem, segundo dela)]
RELANCE = dict(b04=[(1.10, .92, 'b17', 2.6), (2.02, .92, 'b40', 2.55), (2.94, .92, 'b45', 2.3), (3.86, .92, 'b59', 2.0)],
               b06=[(2.88, .95, 'b08', .9), (3.83, 1.1, 'b67', 1.4)])                             # "do pacote até o prato"
DUR, FAT = {}, {}
F = json.load(open(a.voz[0])) if a.voz else {}
if 'b65' in F: F['b73'] = F.pop('b65')                                                           # "Meio-dia em ponto" cai no relógio, e a câmera acha o fogo esquecido
def durac(G):
    for c in LISTA:
        k = int(c[1:]) - 1
        n = N[c] / 24
        if c in F: q = max(F[c][1] - F[c][0] + .15 + roteiro.B[k][2] * G, FICA.get(c, 0)); FAT[c] = min(1.12, max(1, q / n)); n = min(q, n * FAT[c])
        DUR[c] = round(n * 24) / 24
    return sum(DUR.values())
G = .5
if a.alvo:
    g0, g1 = .1, 4
    for _ in range(30): G = (g0 + g1) / 2; (g0, g1) = (G, g1) if durac(G) < a.alvo else (g0, G)
durac(G); print(f'folga x{G:.2f}') if F else None
for c in F:
    if c in DUR and DUR[c] < F[c][1] - F[c][0] + .12: print('FALTA IMAGEM', c, round(DUR[c], 2), 'para a fala de', round(F[c][1] - F[c][0], 2))
T, t = {}, 0
for c in LISTA: T[c] = t; t += DUR[c]
TOT = t; json.dump(dict(T=T, DUR=DUR, FAT=FAT), open(a.saida + '.tempos.json', 'w')); nn = int(TOT * SR) + SR; fx, mu, vz = (np.zeros((nn, 2)) for _ in range(3))
def soma(o, t, x): p = int(t * SR); n = min(len(x), len(o) - p); o[p:p + n] += x[:n]
for c in LISTA:
    x = le(f'{a.sfx}/{c}.wav'); m = int((DUR[c] + .35) * SR); x = x[:m]
    for em, d, de, ss in RELANCE.get(c, []):
        y = le(f'{a.sfx}/{de}.wav', ss, d + .15); k0 = int(em * SR); y = y[:len(x) - k0]; h = min(480, len(y)); y[:h] *= np.linspace(0, 1, h)[:, None]; y[-7200:] *= np.linspace(1, 0, len(y[-7200:]))[:, None]; x[k0:k0 + int(d * SR)] *= .0; x[k0:k0 + len(y)] += y * min(1.2, .28 / (np.abs(y).max() + 1e-9))
    r = min(len(x), int(.35 * SR)); x[-r:] *= np.linspace(1, 0, r)[:, None]; soma(fx, T[c], x)
    if c in F: soma(vz, T[c] + .10, le(a.voz[1], F[c][0], F[c][1] - F[c][0]))
# trilha: mapa de som em trilha.py. A música respira com a voz: fica PRETO dB mais baixa enquanto alguém fala e sobe nos vãos
import trilha
from scipy.ndimage import uniform_filter1d, gaussian_filter1d
def quando(c, s): return T[c] + (DUR[c] if s >= 90 else DUR[c] + s if -90 < s < -1 else s + 99 if s <= -90 else s)
AB = {os.path.splitext(f)[0]: f'{a.mus}/{f}' for f in os.listdir(a.mus) if f.endswith('.mp3')}
QS = []
for nome, en, sa, an, g, fim in trilha.CUES:
    if not {en[0], an[1]} <= set(LISTA): continue
    t0, t1 = quando(*en), quando(*sa) if sa[0] in T else TOT; m0 = an[0] - (T[an[1]] + an[2] - t0)
    if m0 < 0: t0 -= m0; m0 = 0
    if QS and QS[-1][0] == nome and abs(QS[-1][2] - t0) < .05 and nome in trilha.BATIDAS:   # emenda dentro da mesma música: leva o corte para a batida que serve às duas pontas
        q, B = QS[-1], np.array(trilha.BATIDAS[nome]); C = [(abs(B - (m0 + d)).min() + .02 * abs(d), d) for d in B - (q[3] + t0 - q[1]) if abs(d) < .9]; d = min(C)[1]; q[2] += d; t0 += d; m0 += d
    QS.append([nome, t0, t1, m0, g, fim])
for nome, t0, t1, m0, g, fim in QS:
    cauda = .06 if fim == 'seco' else fim; x = le(AB[nome], max(0, m0), t1 - t0 + cauda)
    # firma: aproxima o fraco do forte (a sala de casa e o celular não têm o silêncio do cinema), sem matar o crescendo
    e = np.sqrt(uniform_filter1d((x ** 2).mean(1), int(2.5 * SR), mode='nearest')) + 1e-5; q = (np.percentile(e, 80) / e) ** .45; x *= np.clip(q, .7, 2.6)[:, None]
    x *= 10 ** ((a.musica + g) / 20) / np.sqrt(np.mean(np.sort((x ** 2).mean(1))[len(x) // 4:])); r0, r1 = int(.03 * SR), min(len(x) - 1, int(cauda * SR)); x[:r0] *= np.linspace(0, 1, r0)[:, None]; x[-r1:] *= np.linspace(1, 0, r1)[:, None] ** 1.5; soma(mu, t0, x)
    print(f'  {nome:10s} {t0:6.1f} a {t1:6.1f} s   música {max(0, m0):6.1f} a {max(0, m0) + t1 - t0:6.1f}')
if a.voz:                                                                                      # a fala manda: efeitos abrem espaço, a música abaixa e perde os médios
    ev = uniform_filter1d((vz ** 2).mean(1), int(.05 * SR)) > .012 ** 2; ev = ev[:len(ev) // 480 * 480].reshape(-1, 480).mean(1); fala = np.interp(np.arange(len(vz)), np.arange(len(ev)) * 480 + 240, gaussian_filter1d(uniform_filter1d(ev, 70).clip(0, .25) * 4, 12))   # envelope a cada 10 ms
    fx *= (1 - .45 * fala)[:, None]; med = sosfilt(butter(2, (900, 3800), 'band', fs=SR, output='sos'), mu, 0); mu = mu - (.35 * fala)[:, None] * med; mu *= 10 ** (-a.preto * fala / 20)[:, None]
o = fx + mu + vz; m = np.abs(o).max(); o, _ = segura(o, .84)
print(f'{int(TOT // 60)}:{TOT % 60:04.1f}', 'pico', round(20 * np.log10(m), 1), 'música', round(20 * np.log10(np.sqrt(np.mean(mu ** 2)) + 1e-9), 1))
tmp = a.saida + '.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', tmp], input=o[:int(TOT * SR)].astype(np.float32).tobytes(), check=True)
a.so_som and sys.exit()
PEC = []                                                                                       # (cena de origem, primeiro quadro, quantos, fator de lentidão)
for c in LISTA:
    k, n = 0, round(DUR[c] * 24)
    for em, d, de, ss in RELANCE.get(c, []): q0, q1 = round(em * 24), round((em + d) * 24); (q0 > k) and PEC.append((c, k, q0 - k, FAT.get(c, 1))); PEC.append((de, round(ss * 24), q1 - q0, 1)); k = q1
    PEC.append((c, k, n - k, FAT.get(c, 1)))
falta = sorted({p[0] for p in PEC if not os.path.exists(f'{a.seg}/{p[0]}.mp4')})
if not falta:
    from lento import lento; from concurrent.futures import ProcessPoolExecutor                # câmera lenta com quadros do meio de verdade (lento.py), guardada em <seg>_lento
    LT = a.seg.rstrip('/') + '_lento'; os.makedirs(LT, exist_ok=True); fonte = lambda c, fa: f'{a.seg}/{c}.mp4' if fa <= 1.004 or a.previa else f'{LT}/{c}_{fa:.4f}_{int(os.path.getmtime(f"{a.seg}/{c}.mp4"))}.mp4'
    fz = sorted({(p[0], p[3]) for p in PEC if fonte(p[0], p[3]).startswith(LT) and not os.path.exists(fonte(p[0], p[3]))})
    with ProcessPoolExecutor(3) as ex: [r.result() for r in [ex.submit(lento, f'{a.seg}/{c}.mp4', fa, fonte(c, fa), c in ('b01', 'b35', 'b37')) for c, fa in fz]]
    E = sum([['-i', fonte(p[0], p[3])] for p in PEC], []); flt = ';'.join(f'[{k}:v]setpts={fa if fonte(c, fa).startswith(a.seg + '/') else 1:.5f}*(PTS-STARTPTS),fps=24,trim=start_frame={q}:end_frame={q + n},setpts=PTS-STARTPTS[v{k}]' for k, (c, q, n, fa) in enumerate(PEC)) + ';' + ''.join(f'[v{k}]' for k in range(len(PEC))) + f'concat=n={len(PEC)}:v=1[v]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + E + ['-i', tmp, '-filter_complex', flt, '-map', '[v]', '-map', f'{len(PEC)}:a', '-c:v', 'libx264', '-preset', 'veryfast' if a.previa else 'medium', *(['-b:v', f'{a.kbps}k', '-maxrate', f'{int(a.kbps * 1.6)}k', '-bufsize', f'{a.kbps * 3}k'] if a.kbps else ['-crf', '20' if a.previa else '17']), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', a.saida], check=True); print('VIDEO', a.saida)
else: print('só o áudio:', tmp, '| faltam', len(falta), falta)
