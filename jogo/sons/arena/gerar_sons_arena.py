"""Sons da Arena HRYZ (jogo/sons/arena/arena.ogg + arena.json): GRAVAÇÕES em domínio público (CC0) do OpenGameArt, cortadas e somadas em camadas.
Uso: python3 gerar_sons_arena.py <pasta com os pacotes baixados e abertos> [pasta de saída]      fontes e autores: CREDITOS.md
Cada som tem de 1 a 5 variações, para o mesmo golpe não soar igual toda vez. O jogo toca pedaços de um arquivo só (menos downloads)."""
import sys, os, glob, json, hashlib, subprocess, numpy as np
SR = 44100; SRC = sys.argv[1]; SAI = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__)); IDX = {}
for f in sorted(glob.glob(SRC + '/**/*', recursive=True)):
    b = os.path.basename(f)
    if f.rsplit('.', 1)[-1].lower() in ('ogg', 'wav', 'flac', 'mp3') and not b.startswith('._'): p = os.path.relpath(f, SRC).split(os.sep)[0]; IDX.setdefault(p + '/' + b.split('.mp3')[0].rsplit('.', 1)[0] if '.mp3' not in b else p + '/' + b.split('.mp3')[0], f)
P = dict(s='socos37', w='swishes-sound-pack', e='20-sword-sound-effects-attacks-and-clashes', c='100-cc0-sfx', b='25-cc0-bang-firework-sfx', f='50-cc0-sci-fi-sfx', r='rpg-sound-pack', g='80-cc0-rpg-sfx', cu='cure-magic', el='electricity-game-sound-pack', ch='chimey-ui-sounds', d='energy-drain', h='hyper-ultra-fanfare', m='muffled-distant-explosion', k='35-wooden-crackshitsdestructions'); C = {}
def le(n):
    p, a = n.split(':'); q = P[p] + '/' + a
    if q not in C: C[q] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', IDX[q], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy()
    return C[q]
def tom(x, k): n = int(len(x) / k); return np.interp(np.arange(n) * k, np.arange(len(x)), x)
def filtra(x, lo=0, hi=0):
    X = np.fft.rfft(x, len(x) + 4096); f = np.fft.rfftfreq(len(x) + 4096, 1 / SR)
    if lo: X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: X *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X)[:len(x)]
def cam(n, g=1.0, t=1.0, em=0.0, dur=None, ini=None, lo=0, hi=0, inv=False, cola=.06):
    """uma camada: fonte, ganho, tom, atraso, duração, começo ('a' = no ataque), corta grave/agudo, de trás para frente"""
    x = le(n) * 1.0
    if ini == 'a': e = np.abs(x); lim = e.max() * .25; i = max(0, int(np.argmax(e > lim)) - int(.006 * SR)); x = x[i:]
    elif ini: x = x[int(ini * SR):]
    x = tom(x, t); x = x[:int(dur * SR)] if dur else x; x = filtra(x, lo, hi) if lo or hi else x; x = x[::-1] if inv else x; k = min(len(x), int(cola * SR)); x = x.copy(); x[-k:] *= np.linspace(1, 0, k) ** 1.5; x[:60] *= np.linspace(0, 1, min(60, len(x))); return int(em * SR), x / (np.abs(x).max() + 1e-9) * g
def soma(*L, alvo=.16, teto=.92):
    n = max(a + len(x) for a, x in L); y = np.zeros(n)
    for a, x in L: y[a:a + len(x)] += x
    j = int(.12 * SR); r = max(np.sqrt((y[i:i + j] ** 2).mean()) for i in range(0, max(1, n - j), j // 3 or 1)); y *= alvo / (r + 1e-9); return np.tanh(y / teto) * teto     # volume igual pelo trecho mais forte de 120 ms
A = 'a'; S = {
 'soco': [soma(cam('w:swish-%d' % w, .35), cam('s:hit%02d' % h, 1, 1.0, .05, .34, A), cam('b:bang_03', .30, 1.5, .05, .20, A, hi=300), alvo=.20) for h, w in ((19, 10), (21, 4), (24, 7), (35, 11), (37, 5))],
 'rajada': [soma(cam('w:swish-%d' % w, .45, 1.15), cam('s:hit%02d' % h, 1, 1.18, .025, .15, A, cola=.05), alvo=.17) for h, w in ((20, 12), (22, 13), (25, 11), (33, 10), (36, 12))],
 'armadura': [soma(cam('r:%s' % sw, .4, .8), cam('s:hit%02d' % h, .9, .82, .06, .40, A), cam('c:metal_%02d' % m, .55, .9, .06, .5, A), cam('b:bang_09', .3, 1.1, .06, .3, A, hi=260), alvo=.20) for h, m, sw in ((21, 9, 'swing'), (35, 8, 'swing2'), (34, 7, 'swing3'))],
 'magia': [soma(cam('g:spell_01', .8, t), cam('g:spell_fire_07', .6, 1.3 * t, 0, .4), alvo=.12) for t in (1.0, 1.12, .92)],
 'metal': [soma(cam('c:metal_%02d' % m, 1, t, 0, .32, A), cam('e:sword_clash.%d' % e, .22, 1.1, .004, .2, A, hi=5000), alvo=.11) for m, e, t in ((3, 2, 1.1), (4, 4, 1.25), (10, 8, 1.3), (5, 5, 1.2))],
 'laser': [soma(cam('f:shoot_01', 1, t), cam('g:spell_02', .25, 1.4, 0, .2), alvo=.09) for t in (1.0, 1.12, .9)],
 'vazio': [soma(cam('w:swish-%d' % w, 1, t), alvo=.085) for w, t in ((10, 1), (4, 1.05), (7, 1.15), (11, .95), (5, 1.05))],
 'raio': [soma(cam('f:retro_laser_02', .45, .8, 0, .5, lo=120), cam('el:shieldhit', .5, 1.3, 0, .4, A), *[cam('el:crackleelectricityloop', .45, 1.0 + .06 * (i % 3), i * .40, .46, cola=.08) for i in range(4)], cam('f:loop_machine_02', .75, 1.7, 0, 1.62, lo=70, cola=.2), cam('f:rocket_01', .5, 1.2, 0, 1.6, .2, cola=.25), cam('g:spell_fire_04', .4, 1.0, .05, 1.5, cola=.3), alvo=.17)],
 'arranca': [soma(cam('g:stones_03', .9, .7, 0, 1.0), cam('k:impactwood05', .45, .6, 0, 1.1, cola=.3), cam('g:stones_02', .8, .8, .28, .8), cam('b:cannon_02', .55, .6, .02, .8, A, hi=200, cola=.3), cam('c:slam_02', .7, .7, .0, .5, A), cam('w:swish-9', .5, .4, .35), alvo=.21)],
 'racha': [soma(cam('c:slam_02', 1, .7, 0, .7, A), cam('b:cannon_02', .9, .7, 0, 1.4, A, hi=700, cola=.5), cam('f:explosion_01', .5, .75, 0, 1.6, A, cola=.5), cam('g:stones_03', .8, .8, .08, 1.3), cam('g:stones_02', .7, .9, .22, .8), cam('g:stones_01', .6, .75, .45, .8), alvo=.25)],
 'torre': [soma(cam('b:cannon_%02d' % c, 1, .95, 0, .7, A), cam('f:retro_laser_02', .35, 1.5, 0, .45, lo=200), cam('g:spell_fire_07', .5, .8, .02, .5), alvo=.19) for c in (3, 5)],
 'canhao': [soma(cam('b:cannon_%02d' % c, 1, .85, 0, 1.0, A), cam('b:bang_03', .5, .8, 0, .5, A, hi=220), alvo=.20) for c in (2, 1)],
 'corre': [soma(cam('w:swish-7', .8, .45), cam('w:swish-9', .6, .6, .05), cam('g:spell_fire_07', .55, 1.2, 0, .45), alvo=.15), soma(cam('w:swish-3', .8, .42), cam('w:swish-8', .6, .55, .06), cam('g:spell_fire_07', .5, 1.35, .02, .4), alvo=.15)],
 'volta': [soma(cam('w:swish-7', .8, .5, 0, None, None, inv=True), cam('g:spell_01', .5, 1.2, .05, .4, inv=True), alvo=.13)],
 'salto': [soma(cam('w:swish-9', .9, .38), cam('f:rocket_01', .5, 1.4, 0, .7, .2), cam('r:armor-light', .35, .9, 0, .4), alvo=.14)],
 'explode': [soma(cam('b:bang_%02d' % b, 1, .8, 0, 1.0, A), cam('f:explosion_01', .7, .9, 0, 1.3, A), cam('g:stones_%02d' % s, .4, .9, .12, .9), alvo=.24) for b, s in ((3, 3), (9, 2), (7, 3))],
 'feixe': [soma(cam('f:retro_laser_02', .55, .8, 0, .7, lo=120), cam('g:spell_fire_01', .7, 1.0, 0, .8), cam('el:shieldhit', .6, 1.4, 0, .5, A), alvo=.17)],
 'escudo': [soma(cam('el:powerup', .7, 1.5, 0, .9), cam('r:metal-ringing', .35, .6, .05, .7), cam('g:spell_02', .4, .8), alvo=.14)],
 'pancada': [soma(cam('c:slam_02', 1, .9, 0, .6, A), cam('b:bang_10', .6, .8, 0, .7, A, hi=500), alvo=.22)],
 'ciclone': [soma(*[cam('w:swish-%d' % (1 + i % 9), .5 + .3 * (i % 2), .42 + .03 * (i % 4), i * .16) for i in range(15)], cam('f:rocket_01', .5, .8, 0, 2.4, cola=.5), cam('g:spell_fire_04', .30, .7, .1, 2.2, cola=.6), alvo=.17)],
 'corrente': [soma(cam('w:swish-%d' % w, .6, t), cam('g:chain_%02d' % c, 1, 1.05 * t, .03, .42, A, lo=250), alvo=.15) for w, c, t in ((3, 1, 1.0), (8, 2, 1.08), (9, 3, .95))],
 'correnteLeve': [soma(cam('w:swish-%d' % w, .5, 1.2), cam('g:chain_%02d' % c, .9, 1.25 * t, .01, .20, A, lo=400), alvo=.10) for w, c, t in ((10, 1, 1), (4, 2, 1.1), (11, 3, 1), (7, 1, 1.15))],
 'correnteGira': [soma(*[cam('w:swish-%d' % (4 + i % 4), .5, .95 + .05 * i, i * .085) for i in range(4)], cam('g:chain_02', 1, 1.2, .02, .5, A, lo=300), alvo=.16)],
 'correnteBate': [soma(cam('g:chain_%02d' % c, .8, .95 * t, 0, .3, A, lo=200), cam('c:metal_%02d' % m, .55, t, 0, .3, A), cam('s:hit%02d' % h, .7, 1.05, 0, .22, A), cam('b:bang_03', .25, 1.4, 0, .2, A, hi=280), alvo=.18) for c, m, h, t in ((1, 9, 21, 1), (2, 8, 24, 1.08), (3, 7, 35, .94))],
 'correntePrende': [soma(cam('c:metal_09', .8, .9, 0, .4, A), cam('g:chain_01', 1, 1.0, .03, .55, A), cam('g:chain_03', .7, 1.2, .22, .5, A), alvo=.18)],
 'correnteTormenta': [soma(*[cam('w:swish-%d' % (1 + i % 9), .55, .55 + .03 * (i % 3), i * .185) for i in range(13)], *[cam('g:chain_%02d' % (1 + i % 3), .55, 1.0 + .06 * (i % 4), .05 + i * .37, .45, cola=.15) for i in range(6)], alvo=.17)],
 'cura': [soma(cam('cu:Cure2', 1, 1, 0, 1.1, cola=.3), alvo=.10), soma(cam('cu:Cure4', 1, 1, 0, 1.0, cola=.3), alvo=.10)],
 'nivel': [soma(cam('ch:Chime_LevelUp', 1, 1, cola=.3), cam('cu:Cure5', .4, 1.0, .1, 1.3, cola=.4), alvo=.14)],
 'aviso': [soma(cam('c:gong_02', .8, .8), cam('ch:Chime_Load', .6, 1, .05, 1.3, cola=.4), alvo=.13)],
 'abate': [soma(cam('el:killconfirmed', .7, 1, 0, 1.5, cola=.5), cam('c:gong_01', .6, .75), cam('b:bang_03', .5, .8, 0, .5, A, hi=250), alvo=.17)],
 'morri': [soma(cam('el:powerdown', 1, .85, 0, 2.0, cola=.6), cam('b:bang_10', .5, .7, 0, .8, A, hi=300), alvo=.14)],
 'desaba': [soma(cam('m:' + next(k.split('/')[1] for k in IDX if k.startswith(P['m'])), 1, 1.1, 0, 3.2, A, cola=1.2), cam('b:cannon_02', .6, .7, 0, 1.6, A), cam('k:impactwood05', .45, .7, .15, 2.6, cola=.8), cam('g:stones_03', .5, .7, .35, 1.6), cam('g:stones_01', .4, .6, .9, 1.1), alvo=.27)],
 'robo': [soma(cam('c:metal_%02d' % m, .9, t, 0, .5, A), cam('el:groundhit', .4, 1), cam('f:misc_04', .3, 1.3, 0, .4), alvo=.10) for m, t in ((7, 1.3), (6, 1.0), (8, 1.4))],
 'ouro': [soma(cam('g:item_coins_01', 1, 1), alvo=.07), soma(cam('g:item_coins_03', 1, 1), alvo=.07)],
 'vitoria': [soma(cam('h:sboe', 1, 1, cola=.8), alvo=.18)], 'derrota': [soma(cam('d:qubodup-PowerDrain', 1, .9, cola=1), cam('c:gong_02', .5, .55, .1), alvo=.15)], 'toque': [soma(cam('g:lock_03', 1, 1.2, 0, .12), alvo=.07)],
}
Y, J, t = [], {}, 0.0
for n, L in S.items():
    J[n] = []
    for x in L: J[n].append([round(t, 4), round(len(x) / SR, 4)]); v = np.zeros(int(.05 * SR)); Y += [x, v]; t += (len(x) + len(v)) / SR
y = np.concatenate(Y).astype(np.float32); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '3.5', SAI + '/arena.ogg'], input=y.tobytes(), check=True); J['_v'] = hashlib.md5(open(SAI + '/arena.ogg', 'rb').read()).hexdigest()[:8]; json.dump(J, open(SAI + '/arena.json', 'w'), separators=(',', ':')); print(len(S), 'sons', sum(map(len, S.values())), 'variações', round(t, 1), 's', os.path.getsize(SAI + '/arena.ogg') // 1024, 'KB', 'pico', round(float(np.abs(y).max()), 2))
