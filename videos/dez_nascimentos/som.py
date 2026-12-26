"""Som de "10 nascimentos": voz cortada do dono, sem limpeza (ele prefere a original) + efeitos reais por plano + trilha baixa que muda a cada bicho.
Uso: python3 som.py <voz.wav> <pasta das faixas Mixkit> <saida.wav> [--lufs -35]
Trilha (Mixkit): 480 "Curiosity" (aprovada pelo dono), 440 "Infinity", 607 "Forest Walk", 597 "Vertigo". Efeitos: BigSoundBank (biblioteca3d/sons/bsb)."""
import sys, json, os, subprocess, argparse
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '..', 'biblioteca3d', 'sons'))
from mesa import ler, filtro, SR
ap = argparse.ArgumentParser(); ap.add_argument('voz'); ap.add_argument('mus'); ap.add_argument('saida'); ap.add_argument('--lufs', type=float, default=-35); A = ap.parse_args()
L = json.load(open(os.path.join(AQUI, 'linha.json'))); PL = L['planos']; fim = L['fim']; n = int(fim * SR)
def abrir(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def lufs(a): r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=a.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); return float([l for l in r.splitlines() if ' I:' in l][-1].split()[1])
voz = abrir(A.voz)[:n]; voz = voz * 10 ** ((-16 - lufs(voz)) / 20); fx = np.zeros((n, 2), np.float32)
def somar(a, t, db, dur=None, fade=0.08):
    """a = gravação nivelada: db é o pico em dBFS"""
    a = a[:int(dur * SR)].copy() if dur else a.copy(); f = min(len(a) // 2, int(fade * SR)); a *= 10 ** (db / 20) / max(1e-4, np.abs(a).max())
    if f > 1: a[-f:] *= np.linspace(1, 0, f)[:, None]; a[:min(f, 400)] *= np.linspace(0, 1, min(f, 400))[:, None]
    i = int(max(0, t) * SR); j = min(n, i + len(a))
    if i < n: fx[i:j] += a[:j - i]
def ambiente(a, t, db, dur):
    """laço contínuo com entrada e saída suaves"""
    m = int(dur * SR); r = np.concatenate([a] * (m // len(a) + 1))[:m].copy(); f = min(m // 2, int(0.35 * SR)); r *= 10 ** (db / 20) / max(1e-4, np.sqrt((r ** 2).mean()) * 4); r[:f] *= np.linspace(0, 1, f)[:, None]; r[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(t * SR); j = min(n, i + m); fx[i:j] += r[:j - i]
wh = [filtro(ler('1796', dur=0.9), hp=250), filtro(ler('1800', dur=0.9), hp=250)]; baque = filtro(ler('1023', dur=2.5), lp=260); coracao = filtro(ler('0218'), lp=900); clique = ler('0613', dur=0.4); bipe = filtro(ler('2254'), hp=300)
bolhas = filtro(ler('0150'), lp=1800); agua = ler('0651', ini=2, dur=20); molhado = filtro(ler('0651', ini=6, dur=8), lp=1600); mar = ler('1446', ini=20, dur=30); mata = ler('0100', ini=2, dur=45); savana = filtro(ler('1020', dur=20), hp=300); noite = filtro(ler('1880', ini=10, dur=40), hp=400)
queda = ler('2452'); queda2 = ler('2453'); osso = ler('1408'); casca = ler('1114', dur=1.2); mosca = ler('1000', dur=6); terra = ler('1305', ini=3, dur=5); splash = ler('1519'); vento = ler('0146', ini=5, dur=40); mastiga = filtro(ler('0407', dur=3), lp=2500); folhas = ler('0137', ini=4, dur=12)
AMB = {'girafa': (savana, -30), 'pipa_danca': (bolhas, -24), 'pipa_corte': (molhado, -30), 'pipa_ovos': (bolhas, -27), 'pipa_c': (molhado, -26), 'pipa_a': (molhado, -26), 'pipa_b': (molhado, -26), 'cavalo': (bolhas, -25), 'canguru_b': (savana, -31), 'canguru_c': (savana, -31), 'canguru_d': (coracao, -20), 'tatu': (coracao, -23), 'ra_a': (mata, -27), 'ra_b': (molhado, -29), 'ra_c': (mata, -27), 'mosca_a': (coracao, -23), 'mosca_c': (savana, -30), 'mosca_d': (terra, -26), 'mangona_a': (bolhas, -24), 'mangona_b': (coracao, -18), 'mangona_c': (coracao, -23), 'mangona_d': (coracao, -21), 'pulgao_a': (mata, -29), 'pulgao_b': (mata, -29), 'pulgao_c': (coracao, -24), 'pulgao_d': (mastiga, -27), 'lugar_amazonia': (mata, -22), 'lugar_australia': (vento, -25), 'lugar_alcatrazes': (mar, -21), 'v_mata': (mata, -23), 'v_horta': (mata, -25), 'v_couve': (mata, -25), 'kiwi_ovo': (noite, -30)}
FOTO = {'girafa': (savana, -31), 'cavalo': (bolhas, -28), 'mangona': (bolhas, -26), 'pipa': (mata, -30), 'canguru': (savana, -31), 'tatu': (noite, -31), 'kiwi': (noite, -30), 'tse': (savana, -31), 'couve': (mata, -31), 'pulgao': (mata, -31), 'nasa': (mata, -23)}
# instantes (tempo da cena) em que algo acontece: som, dB de pico
EV = {'girafa_b': [(3.40, queda, -9), (3.42, queda2, -13)], 'canguru_a': [], 'ra_c': [], 'mosca_c': [(0.5, molhado[:SR], -20), (2.42, queda2, -17), (3.3, terra, -20)], 'mangona_b': [(t, coracao[:int(.5 * SR)], -9) for t in (9.6, 10.9, 12.1, 13.2, 14.2)] + [(t, mastiga[:int(.5 * SR)], -17) for t in (9.65, 10.95, 12.15, 13.25, 14.25)],
      'mangona_d': [(1.98, osso, -9), (2.02, baque, -14)], 'pipa_b': [(1.0, casca[:int(.35 * SR)], -20), (2.6, splash[:int(.7 * SR)], -20)], 'pipa_c': [(4.6, casca[:int(.35 * SR)], -18), (7.0, splash[:int(.7 * SR)], -18), (9.2, splash[:int(.7 * SR)], -19), (11.0, splash[:int(.6 * SR)], -21)], 'cavalo_b': [(1.9, agua[:2 * SR], -19)], 'kiwi_ovo': [(0.9, casca, -17), (2.0, casca, -14), (3.1, casca, -12), (4.2, osso, -14)], 'pipa_danca': [(0.3, agua[:3 * SR], -22)]}
def quando(p, tc):
    """tempo da cena → tempo do vídeo (mesma conta do editor)"""
    disp = NQ[p['src']] - p['ini'] - 1; prec = (p['t1'] - p['t0']) * 30; v = min(p['vel'], disp / prec) if p.get('vel') else min(1, disp / prec); return p['t0'] + (tc * 30 - p['ini']) / (30 * max(v, 1e-3))
NQ = json.load(open(os.path.join(AQUI, 'quadros.json'))); k = 0
for i, p in enumerate(PL):
    t0, t1 = p['t0'], p['t1']; d = t1 - t0; g, src = p.get('g'), p.get('src')
    if p.get('tr') == 'chicote': somar(wh[k % 2], t0 - 0.25, -19); k += 1
    if p.get('p') and not (i and PL[i - 1].get('p')): somar(baque, t0 - 0.03, -12, dur=2.0, fade=0.6)
    if src:
        c = [q for q in sorted(AMB, key=len, reverse=True) if src.startswith(q)]
        if c: ambiente(AMB[c[0]][0], t0, AMB[c[0]][1], d)
        for tc, a, db in EV.get(src, []):
            t = quando(p, tc)
            if t0 - 0.05 <= t < t1 - 0.05: somar(a, t, db, dur=max(0.2, min(len(a) / SR, t1 - t + 0.3)), fade=0.2)
    elif p.get('k') == 'foto':
        q = p['f'].split(':')[1].split('_')[0]
        if q in FOTO: ambiente(FOTO[q][0], t0, FOTO[q][1], d)
    if g == 'meses':
        for q in range(p['n']): somar(clique, t0 + 0.15 + q * (d * 0.55 / p['n']), -22)
    if g == 'dez':
        for q in range(10): somar(clique, t0 + 0.15 + q * 0.13, -21)
    if g == 'placar':
        for q in range(5): somar(bipe, t0 + 0.8 + q * 0.35, -22)
        somar(baque, t0 + d - 2.4, -12, dur=2, fade=0.6)
    if g == 'final':
        for q in range(10): somar(clique, t0 + 0.1 + q * 0.09, -22)
        somar(wh[0], t0 + 0.7, -21)
    if g == 'misterio': somar(baque, t0, -13, dur=2, fade=0.7)
    if g == 'pesos': somar(queda2, t0 + 0.1, -20); somar(queda, t0 + d * 0.32 + 0.35, -14)
    if g == 'extinta': somar(baque, t0 + 1.1, -14, dur=1.5, fade=0.5); somar(baque, t0 + 1.9, -13, dur=1.8, fade=0.6)
    if g == 'mil': ambiente(bolhas, t0, -25, d)
    if g == 'embriao': ambiente(coracao, t0, -20, 5.3)
    if g == 'mapa' and p.get('ponto'): somar(queda2, t0 + 1.05, -19)
    if g == 'umOvo': somar(wh[1], t0 + 0.7, -21); somar(queda, t0 + 1.7, -18)
    if p.get('sobre') == 'pausa': somar(clique, t0 + 1.25, -13)
    if p.get('sobre') == 'aflicao': somar(bipe, t0 + 0.1, -20); somar(bipe, t0 + 0.35, -20)
for j, tt in enumerate(L['titulos']): somar(wh[j % 2], tt['t0'] - 0.15, -25)
# trilha: (seção, faixa, segundo em que entra); sai antes do próximo bicho e volta em outro ponto
ARR = [(0, 480, 0), (10, 440, 8), (9, 480, 24), (8, 607, 8), (7, 440, 40), (6, 480, 48), (5, 597, 16), (4, 607, 64), (3, 597, 88), (2, 480, 0), (1, 440, 0)]
t0s = {}; [t0s.setdefault(p['sec'], p['t0']) for p in PL]; bed = np.zeros((n, 2), np.float32); cache = {}
for i, (s, f, m) in enumerate(ARR):
    ti = t0s[s]; te = t0s[ARR[i + 1][0]] - 0.1 if i + 1 < len(ARR) else fim; fa = cache.setdefault(f, abrir(os.path.join(A.mus, f'{f}.mp3'))); m0, i0 = int(m * SR), int(ti * SR); q = min(int((te - ti) * SR), len(fa) - m0 - 6 * SR); a = fa[m0:m0 + q].copy(); a *= 10 ** ((A.lufs - lufs(a)) / 20)
    e, z = int((0.05 if not m else 0.5) * SR), int((1.4 if i + 1 < len(ARR) else 3) * SR); a[:e] *= np.linspace(0, 1, e)[:, None]; a[-z:] *= (np.linspace(1, 0, z) ** 1.4)[:, None]; bed[i0:i0 + q] += a[:n - i0]; print(f'sec {s}: faixa {f} de {m}s, {q / SR:.0f} s de {te - ti:.0f}')
bed = filtro(bed, hp=60)
# silêncio da pele se mexendo e do extinto: trilha some
for a, b in [(492.6, 496.3), (320.4, 322.8)]: i0, i1, f = int(a * SR), int(b * SR), int(0.4 * SR); env = np.full(i1 - i0, 0.18, np.float32); env[:f] = np.linspace(1, 0.18, f); env[-f:] = np.linspace(0.18, 1, f); bed[i0:i1] *= env[:, None]
mix = np.zeros((n, 2), np.float32); mix[:len(voz)] += voz; mix += fx + bed
print('voz', lufs(voz), 'efeitos', lufs(fx), 'trilha', lufs(bed), 'pico', round(float(np.abs(mix).max()), 2))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'alimiter=limit=0.95:level=0:latency=1', '-t', f'{fim:.3f}', '-c:a', 'pcm_s16le', A.saida], input=mix.astype(np.float32).tobytes(), check=True)
