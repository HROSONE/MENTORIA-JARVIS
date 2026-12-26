"""Som de "5 casos reais": voz do dono sem limpeza + gravações reais por plano + trilha aprovada, baixa, com silêncios nas viradas.
Uso: python3 som.py <voz.wav ou -> <pasta das trilhas> <saida.wav> [--lufs -36]
Trilhas: mk548 "A Voice from The Past", mk546 "The Farewell", mk538 "Nield Grohm Hanging 1" (Eugenio Mininni, Mixkit); "Signal to Noise" (Scott Buckley, CC BY 4.0).
Efeitos: BigSoundBank (biblioteca3d/sons/bsb). Os tempos vêm de linha.json; nada aqui tem tempo fixo."""
import sys, json, os, subprocess, argparse
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '..', 'biblioteca3d', 'sons'))
from mesa import ler, filtro, SR
ap = argparse.ArgumentParser(); ap.add_argument('voz'); ap.add_argument('mus'); ap.add_argument('saida'); ap.add_argument('--lufs', type=float, default=-36); A = ap.parse_args()
L = json.load(open(os.path.join(AQUI, 'linha.json'))); PL = L['planos']; fim = L['fim']; n = int(fim * SR)
def abrir(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def lufs(a): r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=a.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); return float([l for l in r.splitlines() if ' I:' in l][-1].split()[1])
voz = np.zeros((0, 2), np.float32)
if A.voz != '-': voz = abrir(A.voz)[:n]; voz = voz * 10 ** ((-16 - lufs(voz)) / 20)
fx = np.zeros((n, 2), np.float32)
def somar(a, t, db, dur=None, fade=0.08):
    """a = gravação nivelada: db é o pico em dBFS"""
    a = a[:int(dur * SR)].copy() if dur else a.copy(); f = min(len(a) // 2, int(fade * SR)); a *= 10 ** (db / 20) / max(1e-4, np.abs(a).max())
    if f > 1: a[-f:] *= np.linspace(1, 0, f)[:, None]; a[:min(f, 400)] *= np.linspace(0, 1, min(f, 400))[:, None]
    i = int(max(0, t) * SR); j = min(n, i + len(a))
    if i < n: fx[i:j] += a[:j - i]
def ambiente(a, t, db, dur):
    m = int(dur * SR); r = np.concatenate([a] * (m // len(a) + 1))[:m].copy(); f = min(m // 2, int(0.35 * SR)); r *= 10 ** (db / 20) / max(1e-4, np.sqrt((r ** 2).mean()) * 4); q = 10 ** (db / 20) * 1.1; r = q * np.tanh(r / q); r[:f] *= np.linspace(0, 1, f)[:, None]; r[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(t * SR); j = min(n, i + m); fx[i:j] += r[:j - i]
wh = [filtro(ler('1796', dur=0.9), hp=250), filtro(ler('1800', dur=0.9), hp=250)]; baque = filtro(ler('1023', dur=2.5), lp=260); coracao = filtro(ler('0218'), lp=900); clique = ler('0613', dur=0.4); bipe = filtro(ler('2254'), hp=300)
bolhas = filtro(ler('0150'), lp=1800); agua = ler('0651', ini=2, dur=20); mar = ler('1446', ini=20, dur=30); porto = ler('2573', ini=8, dur=40); splash = ler('1519'); vento = ler('0146', ini=5, dur=40); noite = filtro(ler('1880', ini=10, dur=40), hp=400); grilo = ler('0425', ini=1, dur=12)
chuva = ler('1289', ini=5, dur=40); fogo = ler('0988', ini=5, dur=40); publico = filtro(ler('3515', ini=10, dur=40), lp=2600); projetor = ler('2824', ini=6, dur=30); prensa = ler('3404', ini=3, dur=12); maquina = ler('2841', ini=3, dur=10); martelo = ler('1588'); tiro = ler('2853'); trovao = filtro(ler('2718', dur=8), lp=500)
papel = ler('0018', dur=0.7); folhas = ler('0137', ini=4, dur=12); passos = ler('3216', ini=2, dur=8); grade = ler('0616', ini=6, dur=2.2); relogio = ler('2655', ini=4, dur=20); uivo = filtro(ler('2953', ini=2, dur=5, vel=0.62), hp=150, lp=2400); rosna = ler('1888', vel=0.55); silvo = filtro(ler('0227', ini=1, dur=1.4), hp=2600); motor = filtro(ler('1145', ini=4, dur=30, vel=1.45), hp=110, lp=3200); pap = ler('2776', vel=0.86); queda = ler('2452')
AMB = {'aquario': (agua, -27), 'mar_': (bolhas, -25), 'mar_pesca': (mar, -22), 'porto_aereo': (porto, -22), 'porto_perseguicao': (motor, -20), 'porto_carro': (porto, -31), 'india_casa': (chuva, -21), 'india_aereo': (vento, -26), 'india_': (grilo, -33), 'pap_aereo': (vento, -27), 'pap_casa': (noite, -28), 'pap_celular': (grilo, -33), 'uluru_aereo': (vento, -23), 'uluru_camp': (fogo, -24), 'uluru_churrasco': (fogo, -21), 'uluru_': (grilo, -28), 'uluru_rastreador': (vento, -28), 'uluru_pedra': (vento, -25), 'uluru_pegadas': (vento, -27),
       'franca_': (vento, -26), 'franca_cacadores': (folhas, -23), 'franca_criancas': (folhas, -26), 'franca_versalhes': (publico, -33), 'tribunal': (publico, -32), 'papel_prensa': (prensa, -17)}
FOTO = {'naja': (grilo, -30), 'vib': (grilo, -30), 'dingo': (vento, -28), 'lobo': (vento, -27), 'grav': (vento, -28), 'tig': (bolhas, -26), 'pap': (noite, -31)}
MARCA = dict(agua=(splash, -11, 1.6), impacto=(baque, -8, 2.2), grave=(baque, -10, 2.4), papel=(papel, -19, 0.7), bote=(silvo, -17, 0.7), trena=(ler('0355', dur=1.2), -22, 1.0), silvo=(silvo, -19, 1.3), martelo=(martelo, -9, None), celular=(bipe, -20, None), tique=(relogio, -18, 2.6), vento=(vento, -21, 3.0), passos=(passos, -14, 2.4), grade=(grade, -16, 2.0), rosnado=(rosna, -13, 2.2), uivo=(uivo, -14, 4.5), tiro=(tiro, -4, None), barco=(mar, -18, 3.0), prensa=(prensa, -14, 2.4), lancha=(motor, -14, 3.0))
k = 0; sel = lambda D, s: next((D[q] for q in sorted(D, key=len, reverse=True) if s.startswith(q)), None)
for i, p in enumerate(PL):
    t0, t1 = p['t0'], p['t1']; d = t1 - t0; g, src = p.get('g'), p.get('src')
    if p.get('tr') == 'chicote': somar(wh[k % 2], t0 - 0.25, -19); k += 1
    if p.get('p') and not (i and PL[i - 1].get('p')): somar(baque, t0 - 0.03, -13, dur=2.0, fade=0.6)
    if src:
        c = sel(AMB, src)
        if c: ambiente(c[0], t0, c[1], d)
        if p.get('pb'): ambiente(projetor, t0, -29, d)
        if src.startswith('mesa_caso'): somar(papel, t0 + 0.5, -18)
    elif p['k'] == 'foto':
        c = sel(FOTO, p['f'].split(':')[1])
        if c: ambiente(c[0], t0, c[1], d)
    elif g == 'veredito': somar(martelo, t0 + 0.40, -11)
    elif g in ('relogio', 'calendario', 'anos', 'dias'): ambiente(relogio, t0, -24, d)
    elif g == 'mapa': somar(queda, t0 + 1.05, -21)
    elif g in ('fichas', 'rede', 'ligacao', 'provas', 'teorias', 'cinco', 'bens', 'mesmaMarca', 'corte', 'aviso', 'esquema', 'versao', 'casaquinho', 'recompensa', 'cartaMunicao', 'certidao'):
        for q in range({'cinco': 5, 'teorias': 4, 'versao': 3, 'bens': 3, 'provas': 3, 'ligacao': 3}.get(g, 1)): somar(papel, t0 + 0.05 + q * d * 0.22, -23)
        if g == 'certidao': somar(maquina, t0 + d * 0.35, -18, dur=max(.3, d * 0.5))
    elif g in ('afunda',): somar(splash, t0, -15); ambiente(bolhas, t0, -22, d)
    elif g == 'multidao': ambiente(passos, t0, -25, d)
    elif g == 'taxi': ambiente(motor, t0, -27, d)
    elif g == 'grades' and p.get('abre'): somar(grade, t0 + 0.2, -15)
    elif g in ('interroga', 'lenda', 'arma', 'cruzes'): somar(baque, t0, -14, dur=2, fade=0.7)
for m in L['marcas']:
    if m['tipo'] == 'silencio': continue
    a, db, du = MARCA[m['tipo']]; somar(a, m['t'], db, dur=du, fade=0.25 if du else 0.05)
for j, tt in enumerate(L['titulos']): somar(wh[j % 2], tt['t0'] - 0.15, -26)
# trilha: cada troca some em 1,2 s; se o trecho é maior que a faixa, ela volta do segundo 12 com emenda macia
bed = np.zeros((n, 2), np.float32); cache = {}; MU = L['musica']
for i, m in enumerate(MU):
    ti = m['t']; te = MU[i + 1]['t'] - 0.1 if i + 1 < len(MU) else fim
    if not m['faixa']: continue
    fa = cache.setdefault(m['faixa'], abrir(os.path.join(A.mus, m['faixa'] + '.mp3'))); q = int((te - ti) * SR); a = np.zeros((q, 2), np.float32); x = int(1.5 * SR); at, de = 0, int(m['de'] * SR); u = len(fa) - 5 * SR
    while at < q:
        b = fa[de:u].copy(); 
        if at or m['de']: z = x if at else int(.5 * SR); b[:z] *= np.linspace(0, 1, z)[:, None]
        if at + len(b) < q: b[-x:] *= np.linspace(1, 0, x)[:, None]
        r = min(q - at, len(b)); a[at:at + r] += b[:r]; at += len(b) - x; de = 12 * SR
    a *= 10 ** ((A.lufs - lufs(a)) / 20); z = min(q // 2, int((1.2 if i + 1 < len(MU) else 3) * SR)); a[-z:] *= (np.linspace(1, 0, z) ** 1.4)[:, None]; i0 = int(ti * SR); a = a[:n - i0]; bed[i0:i0 + len(a)] += a
    print(f"{ti:6.1f}-{te:6.1f} {m['faixa']} de {m['de']}s")
bed = filtro(bed, hp=60)
for m in L['marcas']:                   # silêncio de verdade nas viradas: trilha e ambientes somem
    if m['tipo'] != 'silencio': continue
    i0, i1, f = int(m['t'] * SR), int(m['t1'] * SR), int(0.12 * SR); env = np.zeros(i1 - i0, np.float32)
    if len(env) < 3 * f: continue
    env[:f] = np.linspace(1, 0, f); env[-f:] = np.linspace(0, 1, f); bed[i0:i1] *= env[:, None]; fx[i0:i1] *= (0.12 + 0.88 * env)[:, None] if m['t'] else env[:, None]; print(f"silêncio {m['t']:.1f}-{m['t1']:.1f}")
mix = np.zeros((n, 2), np.float32); mix[:len(voz)] += voz; mix += fx + bed
print('voz', lufs(voz) if len(voz) else '-', 'efeitos', lufs(fx), 'trilha', lufs(bed), 'pico', round(float(np.abs(mix).max()), 2))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'alimiter=limit=0.95:level=0:latency=1', '-t', f'{fim:.3f}', '-c:a', 'pcm_s16le', A.saida], input=mix.astype(np.float32).tobytes(), check=True)
