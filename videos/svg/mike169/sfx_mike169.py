"""Som do Mike 16:9 (9 min): só gravações reais CC0 (BigSoundBank em bsb/, OpenGameArt em oga/, Commons) + sínteses curtas (relógio, pingo, flash, coração).
Sem música, sem narração. Linha do tempo igual à do mike169_src.html (SH)."""
import subprocess, glob, os, numpy as np, wave
from scipy.signal import butter, sosfilt

SR = 44100
TOTAL = 540.0
N = int(SR * TOTAL)
L = np.zeros(N, np.float32); Rr = np.zeros(N, np.float32)
HERE = os.path.dirname(os.path.abspath(__file__))
SONS = os.path.join(HERE, '..', '..', 'biblioteca3d', 'sons')
rng = np.random.default_rng(11)
_c = {}

def load(path):
    if path in _c: return _c[path]
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float); x = x / max(1e-6, np.abs(x).max()); _c[path] = x; return x
def src(i):
    for d in ('bsb', 'oga', 'commons'):
        for ext in ('ogg', 'wav', 'mp3'):
            p = os.path.join(SONS, d, f'{i}.{ext}')
            if os.path.exists(p): return load(p)
    raise FileNotFoundError(i)
def snd(i, a=0, d=None, fade=.02):
    x = src(i); x = x[int(a * SR):] if d is None else x[int(a * SR):int((a + d) * SR)]
    x = x.copy(); n = min(len(x) // 2, int(fade * SR))
    if n > 0: x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    if d is not None and len(x) < int(d * SR): x = np.concatenate([x, np.zeros(int(d * SR) - len(x))])
    return x
def loop(i, a, d, fade=.6):
    x = src(i); x = x[int(a * SR) % max(1, len(x) - SR):]
    if len(x) < SR: x = src(i)
    out = np.zeros(int(d * SR)); pos = 0; f = int(fade * SR)
    while pos < len(out):
        seg = x[:len(out) - pos].copy(); n = min(f, len(seg) // 2)
        if n > 0: seg[:n] *= np.linspace(0, 1, n); seg[-n:] *= np.linspace(1, 0, n)
        out[pos:pos + len(seg)] += seg; pos += max(1, len(seg) - n)
    return out
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def T(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.standard_normal(int(d * SR))
def env(n, a, r):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] = np.linspace(1, 0, nr)
    return e
def add(x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = (x[:N - i] * g).astype(np.float32)
    L[i:i + len(x)] += x * np.sqrt((1 - pan) / 2) * 1.414; Rr[i:i + len(x)] += x * np.sqrt((1 + pan) / 2) * 1.414
def bed(i, a, t, d, g, fi=.8, fo=.8, pan=0):
    x = loop(i, a, d); add(x * env(len(x), fi, fo), t, g, pan)

# ---------- sínteses curtas ----------
def whoosh(d, f0, f1_, g=.3):
    t = T(d); x = noise(d); out = np.zeros_like(x); seg = int(SR * .02)
    for k in range(0, len(x), seg):
        f = f0 + (f1_ - f0) * (k / len(x)); out[k:k + seg] = bp(x[max(0, k - 2000):k + seg], max(60, f * .6), min(15000, f * 1.6))[-len(x[k:k + seg]):]
    return out * np.sin(np.pi * t / d) ** 2 * g
def tick(g=.4): d = .05; t = T(d); return (bp(noise(d), 1800, 5200) * np.exp(-t * 140) + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 90) * .4) * g
def step(g=.35): d = .14; t = T(d); return (bp(noise(d), 300, 3000) * np.exp(-t * 40) + lp(noise(d), 200) * np.exp(-t * 30) * .6) * g
def tap(g=.2): d = .05; t = T(d); return bp(noise(d), 1500, 6000) * np.exp(-t * 120) * g
def drip(g=.35, f=1500): d = .22; t = T(d); return np.sin(2 * np.pi * (f * (1 + 1.4 * np.exp(-t * 28))) * t) * np.exp(-t * 22) * g
def ping(f=1760, d=1.2, g=.25): t = T(d); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t * 3.2) * g
def coin(g=.25): return ping(rng.uniform(2400, 3400), .5, g)
def thud(f=55, d=.6, g=.5): t = T(d); return np.sin(2 * np.pi * f * (1 + 1.5 * np.exp(-t * 30)) * t) * np.exp(-t * 7) * g
def cluck(g=.14):
    d = .16; t = T(d); f = 520 * (1 - .35 * t / d) * (1 + .15 * np.sin(2 * np.pi * 45 * t))
    x = (np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(f * 2.1) / SR)) * np.exp(-t * 14) * (1 + np.sin(2 * np.pi * 60 * t))
    return lp(x, 2600) * g
def clucks(t0, n, g=.12, span=1.5, pan=0):
    for k in range(n): add(cluck(g * rng.uniform(.6, 1)), t0 + k * span / n + rng.uniform(0, .12), 1.0, pan + rng.uniform(-.2, .2))
def pop(g=.5): d = .35; t = T(d); return (noise(d) * np.exp(-t * 60) * .8 + np.sin(2 * np.pi * 1200 * t) * np.exp(-t * 35) * .3 + hp(noise(d), 4000) * np.exp(-t * 14) * .3) * g
def paper(g=.3): d = .16; t = T(d); return bp(noise(d), 2500, 9000) * np.exp(-t * 28) * g
def drone(d, f, g=.12):
    t = T(d); x = sum(np.sin(2 * np.pi * f * k * t + k) / k for k in (1, 2, 3)) * (.7 + .3 * np.sin(2 * np.pi * .2 * t))
    return lp(x, 900) * env(len(t), 1.2, 1.5) * g
def hum(d, f=120, g=.05): t = T(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2 * t) + .3 * lp(noise(d), 400)) * env(len(t), .4, .6) * g
def heart(g=.4): return thud(62, .35, g) + np.concatenate([np.zeros(int(.2 * SR)), thud(50, .3, g * .6)])[:int(.35 * SR)]
def applause(d, g=.25):
    x = np.zeros(int(d * SR))
    for _ in range(int(d * 90)):
        i = rng.integers(0, len(x) - 900); n = 600; x[i:i + n] += bp(noise(.015), 1500, 6500)[:n] * np.exp(-np.arange(n) / 120.) * rng.uniform(.3, 1)
    return lp(x, 7000) * env(len(x), .5, .9) * g
def gurgle(d, g=.2):
    t = T(d); x = lp(noise(d), 700) * (.5 + .5 * np.sin(2 * np.pi * 7 * t + 3 * np.sin(2 * np.pi * 1.3 * t))) ** 2
    return bp(x, 150, 900) * env(len(t), .15, .3) * g
def chuff(g=.3): d = .22; t = T(d); return (lp(noise(d), 1400) * np.exp(-t * 14) + bp(noise(d), 200, 700) * np.exp(-t * 20)) * g
def whistle(d=1.4, f=620, g=.18): t = T(d); fr = f * (1 + .04 * np.sin(2 * np.pi * 6 * t)) * (1 - .05 * t / d); return (np.sin(2 * np.pi * np.cumsum(fr) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(fr * 1.5) / SR)) * env(len(t), .06, .5) * g

# ====================== PARTE 1 ======================
# 1. gancho 0–14: manhã, dias passando (tique-taque acelerando), clucks
bed('2749', 10, 0, 14.4, .55, .05, .8); bed('0100', 3, 0, 14.4, .35, .05, .8, -.3)
cr = loop('1880', 5, 12.4); tt = np.arange(len(cr)) / SR; cyc = np.clip((tt - .3) / 12.1, 0, 1); dday = (.33 + cyc * 5.0) % 1
night = ((dday < .22) | (dday > .84)).astype(float); night = np.convolve(night, np.ones(5000) / 5000, 'same')
add(cr * night * (cyc < 1), .3, .4)
tk, gap = .3, .55
while tk < 12.2: add(tick(.55), tk, 1.0, .3 * np.sin(tk * 3)); tk += gap; gap = max(.05, gap * .93)
for k in range(5): add(whoosh(.55, 300, 2400, .14), .5 + k * 2.4, 1.0, -.5 + .25 * k)
for k in range(12): add(tap(.22), .4 + k * .5, 1.0, .1)
clucks(1.0, 5, .1, 10)
add(thud(48, .9, .6), 12.4, 1.0); add(snd('0576', 0, .6), 12.4, .5); add(whoosh(.5, 3000, 500, .16), 12.2, 1.0); add(ping(1100, 2.0, .18), 12.45)
# 2. Fruita 14–40
bed('0100', 12, 14, 26.4, .6, 1.0, 1.0); bed('2749', 60, 14, 26.4, .35, 1.0, 1.0, .3)
clucks(15, 14, .1, 24)
for k in range(14): add(step(.3), 17.3 + k * .62, 1.0, .3 + .02 * k)      # Lloyd atravessa o quintal
add(whoosh(1.6, 300, 1200, .06), 18, 1.0)
for k in range(7): add(snd('2893', 0, 1.2) * env(int(1.2 * SR), .02, .5), 22 + k * 2.6, .08, rng.uniform(-.6, .6))
# 3. cozinha 40–62
add(lp(loop('0100', 5, 22.4), 1800), 40, .12)
for k in range(18): add(tick(.3), 40.6 + k * 1.0, 1.0, -.4)            # relógio da cozinha
bed('3322', 2, 41, 20, .12, 1.5, 1.5, -.3)                              # panela fervendo
add(drip(.18, 900), 41.8, 1.0); add(ping(800, .8, .06), 41.2)
bed('0291', 0, 47, 6.5, .22, 1.2, 2.0, .6)                               # o carro da sogra chegando, pela janela
for k in range(8): add(step(.25), 53.5 + k * .8, 1.0, .5)
add(snd('0616', 20, 2.2), 58.5, .35, .5); add(whoosh(1.4, 300, 1800, .1), 60, 1.0)
add(snd('0026', 0, 1.0), 40.0, .2)
# 4. a escolha 62–85
bed('2749', 100, 62, 23.4, .5, .6, .8); bed('0100', 20, 62, 23.4, .3, .6, .8, .4)
for k in range(16): add(step(.4), 62.6 + k * .85, 1.0, -.6 + .08 * k)
for k, tw in enumerate([65.2, 66.9, 68.6, 70.3]): add(snd('2891' if k % 2 else '2893', 0, 2.0) * env(int(2 * SR), .02, .8), tw, .5, rng.uniform(-.6, .6)); clucks(tw, 4, .13, 1.2)
add(drone(11, 49, .2), 74); add(lp(noise(9), 400) * env(int(9 * SR), 4, .5) * .05, 75, 1.0)
# 5. o toco 85–110
add(drone(18.2, 55, .22), 85); bed('0146', 5, 85, 18.2, .12, 3, 1.0)
for tt_ in [88.5, 92.0, 95.0, 97.5, 99.5, 101.0, 102.0, 102.7]: add(lp(snd('0616', 40, .4), 600), tt_, .22)
add(whoosh(.5, 600, 4000, .4), 102.85, 1.0)
HIT = 85 + 18.2
add(snd('qubodupImpactWood'), HIT, 1.0); add(snd('qubodupImpactMetal'), HIT + .005, .7); add(snd('0576', 0, .6), HIT, .8); add(thud(45, 1.0, .7), HIT)
add(snd('2891', 0, 2.4), HIT + .25, .5, -.3); add(snd('2893', 0, 1.9), HIT + .45, .4, .4)
add(snd('1388', 4, 3.0, .2), HIT + .3, .09)                              # zumbido
# 6. ele se levanta 110–140
bed('2749', 150, 110, 30.4, .22, 1.5, .8); bed('0100', 40, 111, 29.4, .15, 1.5, .8, .3)
add(snd('2891', 0, 2.4), 111.5, .4); add(snd('2893', 0, 1.9), 112, .3, .4)
for k in range(10): add(snd('0495', k * .9, .5, .05) * .8, 113.7 + k * .62, .3, -.1)
for k in range(8): add(step(.45), 115.2 + k * .75, 1.0, .5)               # Lloyd chega
AX = 110 + 9.6
add(snd('qubodupImpactMetal'), AX + .3, .8, .5); add(snd('qubodupImpactWood'), AX + .31, .7, .5); add(thud(50, .6, .5), AX + .3, 1.0, .5)
for k in range(8): add(paper(.12), 120.5 + k * .55, 1.0, rng.uniform(-.3, .3))   # ele se ajeita, ciscando as penas
for k in range(8): add(snd('1837', 0, .35, .02), 124 + k * .3, .35)              # arranhando o chão
add(snd('2893', 0, 1.0), 125.0, .5, .4); add(thud(60, .4, .35), 125.45, 1.0, .4)  # pula no varão
add(gurgle(4.5, .22), 131.2, 1.0, .1); add(lp(snd('Swallowing_gulp'), 800), 131.0, .5)
add(drone(8, 62, .08), 130)
# 7. noite no celeiro 140–162
bed('1880', 40, 140, 10, .35, 1.0, 1.5); bed('0425', 3, 141, 9, .15, 1.0, 1.5, .4)
for k in range(3): add(lp(snd('qubodupImpactWood'), 900), 144 + k * 1.8, .12, .3)
for k in range(5): add(lp(snd('1486', 0, 1.4), 900) * env(int(1.4 * SR), .5, .6), 141 + k * 2.5, .12)  # respiração baixinha
add(snd('0616', 50, 3.0), 149.2, .4, -.5); add(whoosh(2.4, 200, 1000, .08), 149, 1.0)
bed('0100', 60, 150, 12.4, .5, 2.0, 1.0); bed('2749', 30, 151, 11.4, .3, 2.0, 1.0, .3)
for k in range(6): add(step(.4), 150.6 + k * .9, 1.0, -.6 + .1 * k)
add(snd('2893', 0, 1.0), 154.4, .4); add(thud(60, .4, .3), 154.6)
clucks(158, 5, .1, 3)
# 8. conta-gotas 162–180
add(drone(18, 82, .07), 162); bed('0100', 80, 164, 16, .3, 3, 1.5)
for i in range(6):
    t0 = 162 + 1.6 + i * .6 + .32
    add(drip(.4), t0, 1.0, .05 * i); add(lp(snd('1519', 0, .4), 6000), t0 + .02, .3)
    if i < 3: add(lp(snd('Swallowing_gulp'), 1200), t0 + .5, .3)
add(ping(1320, 2.5, .2), 162 + 14.1)
# ====================== PARTE 2 ======================
# 9. rotina 180–212 (gotas, milho, minhoca, dias, balança)
bed('0100', 30, 180, 32.4, .22, .6, 1.0)
cr = loop('1880', 120, 8); add(cr, 196, .3)                              # noite no timelapse
bed('2749', 160, 200, 12, .3, 1.0, 1.0)
for i in range(8): t0 = 180 + 1.4 + i * .75 + .36; add(drip(.3), t0, 1.0, .1)
for i in range(9): add(tap(.3), 188.8 + i * .35 + .3, 1.0)                # grãos de milho
add(lp(snd('squish_03'), 3500), 194.5, .3); add(lp(snd('squish_04'), 3000), 196.0, .25)   # a minhoca
for k in range(10): add(tick(.35), 197 + k * .8, 1.0, -.3)
for k in range(8): add(step(.3), 197 + k * 1.0, 1.0, -.8 + .22 * k)       # Lloyd cruza o fundo
for k in range(52): add(tick(.22), 205 + 25 / 5.2 * 0 + 0.0 + k * .1 if False else 205 + k * .1, 1.0, .6)   # ponteiro da balança (matraca)
add(snd('qubodupImpactMetal'), 205.1, .3); add(ping(990, 1.5, .1), 211)
add(ping(1100, 1.8, .15), 183.2)
# 10. limpeza 212–232 (relógio rápido, bolhas, seringa)
add(drone(20, 70, .08), 212)
for k in range(110): add(tick(.2), 212.2 + k * .17, 1.0, -.5)
bed('1880', 10, 214, 5, .2, 1, 1.5); bed('0100', 30, 222, 8, .2, 1, 1.5)
for c in range(3):
    b = 212 + c * 6.6
    add(gurgle(2.0, .2), b, 1.0, .05); add(drip(.12, 900), b + 1.1, 1.0)
    add(lp(snd('1486', 0, 1.7), 3000) * env(int(1.7 * SR), .1, .3), b + .55 * 6.6, .5, .3)    # sucção
    add(tap(.45), b + .3 * 6.6 + .1, 1.0, .4); add(tap(.35), b + .82 * 6.6, 1.0, .4)
# 11. laboratório 232–262
add(hum(30, 100, .05), 232); add(lp(loop('0100', 10, 30), 1200), 232, .1)
for k in range(10): add(step(.25), 232.6 + k * .6, 1.0, -.7 + .08 * k)
for k in range(8): add(step(.25), 233.6 + k * .65, 1.0, .7 - .08 * k)
add(snd('0487', 3, .8), 238.2, .35, -.3); add(tap(.5), 238.6, 1.0, -.2); add(snd('0445', 0, 1.2), 239.1, .25, -.4)
for k in range(5): add(tap(.35), 238.9 + k * .5, 1.0)                       # reflexo da pata
add(snd('0026', 0, 1.0), 232 + 13, .5); add(hum(14, 160, .06), 245); add(ping(3000, .9, .1), 245.2)
add(drone(14, 60, .12), 248); add(whoosh(1.2, 300, 6000, .22), 260.2); add(pop(.5), 261.4)
# 12. estrada 262–288
bed('0291', 0, 262, 26.4, .22, 1.0, 1.0, 0); bed('1286', 5, 262, 26.4, .22, 1.0, 1.0, .2); bed('0146', 20, 262, 26.4, .1, 1.0, 1.0)
for k in range(9): add(whoosh(.7, 2500, 400, .08), 263 + k * 2.8, 1.0, .6)   # postes passando
add(whoosh(1.4, 2500, 300, .14), 262 + 8.2, 1.0, .5)                       # o outdoor
bed('1880', 60, 276, 12.4, .4, 4, 1.5); bed('1072', 100, 279, 9.4, .3, 4, 1.5, .5)   # o circo ao longe
# 13. show 288–322
add(loop('1072', 50, 12), 288, .35); add(hum(12, 110, .02), 288)
for i in range(5): t0 = 288 + 1 + i * 2.1 + .45; add(coin(.3), t0, 1.0, .3)
for k in range(10): add(step(.25), 289 + k * .9, 1.0, -.7 + .12 * k)
add(whoosh(.7, 300, 3000, .15), 299.4, 1.0)
bed('1072', 200, 300, 22.4, .55, 1.0, 1.0); add(applause(5.5, .3), 302, 1.0)
for k, f in enumerate([1.0, 1.7, 2.3, 3.1, 3.6, 4.4, 5.0, 5.7, 6.3, 7.4, 8.2, 9.1, 10, 10.8, 11.9, 13, 14.6, 16, 17.2, 19, 20.4]):
    add(pop(.4), 300 + f, 1.0, rng.uniform(-.7, .7))
add(applause(7, .3), 312, 1.0); add(applause(4, .28), 318, 1.0)
# 14. fama 322–360
add(hum(38, 90, .02), 322)
for i in range(9): t0 = 322 + .5 + i * 1.5; add(whoosh(.5, 3500, 600, .16), t0 + .1, 1.0, rng.uniform(-.6, .6)); add(snd('0576', 0, .4), t0 + .85, .3, rng.uniform(-.4, .4))
for i in range(12): t0 = 336 + .6 + i * .75 + .65; add(snd('0487', rng.uniform(0, 18), .25), t0, .28, rng.uniform(-.4, .4)); add(coin(.18), t0 + .1)
for i in range(8): add(paper(.3), 337.2 + i * .9, 1.0)
add(thud(70, .6, .45), 339.0); add(snd('qubodupImpactWood'), 339.0, .3)
add(whoosh(1.2, 200, 1600, .1), 349); add(ping(1500, 1.5, .1), 349.5)
add(whoosh(1.0, 800, 120, .2), 356.2); add(snd('qubodupImpactWood'), 358.1, .9); add(snd('qubodupImpactMetal'), 358.12, .4); add(thud(45, 1.2, .6), 358.1)
add(drone(6, 48, .16), 354)
# ====================== PARTE 3 ======================
# 15. turnê 360–396
bed('1072', 300, 360, 12.4, .45, .8, 1.0); add(hum(12, 80, .03), 360)
for k in range(12): add(tick(.25), 360.5 + k * .9, 1.0, .5)
add(lp(snd('0616', 10, 12.0), 700), 360, .15, .5)                        # a roda gigante rangendo
bed('1072', 350, 372, 12.4, .5, .6, .8); add(whoosh(2.8, 100, 700, .18), 372.5, 1.0); add(applause(8, .3), 375.5, 1.0)
for f in [4, 5.1, 6, 7.3, 8.4, 9.6, 10.5]: add(pop(.35), 372 + f, 1.0, rng.uniform(-.6, .6))
bed('0100', 25, 384, 12.4, .3, .6, 1.0); bed('1486', 0, 384.4, 6.5, .12, .4, .8, -.3)
add(whistle(1.6, 640, .22), 384.6, 1.0, .2)
for k in range(28): add(chuff(.35 + .1 * np.sin(k)), 385 + k * .28 * (1 + k / 70), 1.0, -.6 + k * .04)
for k in range(30): add(tick(.18), 385 + k * .24, 1.0, .5)
for k in range(8): add(step(.3), 385 + k * .95, 1.0, -.3)
# 16. auge 396–430
add(hum(14, 100, .03), 396)
for k, f in enumerate([1.2, 2.5, 3.6, 4.9, 6.1, 7.4, 8.5, 9.9, 11, 12.3]): add(pop(.5), 396 + f, 1.0, -.7 if k % 2 == 0 else .7); add(ping(5200, .5, .05), 396 + f + .05)
for i in range(6): t0 = 410 + .4 + i * 1.3; add(whoosh(.5, 3500, 600, .16), t0 + .1, 1.0, rng.uniform(-.6, .6)); add(snd('0576', 0, .4), t0 + .85, .28)
add(drone(14, 55, .1), 416)
for k in range(19): add(paper(.4), 420 + k * .26, 1.0, rng.uniform(-.2, .2))
add(drone(7, 40, .14), 423)
# 17. estrada à noite 430–442
bed('0291', 0, 430, 12.4, .18, .8, .6); bed('1286', 30, 430, 12.4, .12, .8, .6); bed('1880', 90, 430, 12.4, .45, .8, .8)
add(drone(12, 46, .1), 430)
# 18. motel 442–484
add(hum(8, 120, .09), 442); add(snd('1880', 150, 8, .5), 442, .2)
add(ping(1000, .8, .0), 442)
for k in range(8): add(snd('0495', k, .4, .05), 443.8 + k * .8, .3, .1)
add(snd('0616', 25, 2.4), 449.4, .35, -.2)
RM = 450
bed('0425', 4, RM, 33, .15, 1.0, 1.5); add(hum(29.5, 118, .06), RM)
for k in range(30): add(tick(.2), RM + 1 + k * 1.0, 1.0, -.4)
for k in range(7): add(lp(snd('1486', 0, 1.5), 1100) * env(int(1.5 * SR), .5, .6), RM + .5 + k * 2.2, .12)   # respiração
add(gurgle(6, .3), RM + 6, 1.0, -.2); add(gurgle(7, .38), RM + 11, 1.0, -.2); add(lp(snd('Swallowing_gulp'), 900), RM + 9, .5, -.2)
add(hum(1.0, 60, .08), RM + 6)
for k in range(10): add(tap(.35), RM + 6.5 + k * .35 + (k % 3) * .05, 1.0, -.3)   # a gaiola tremendo
add(snd('qubodupImpactWood'), RM + 7.4, .2, -.2); add(snd('2452', 0, 1.5), RM + 7.6, .25, .4)   # Lloyd acorda
for k in range(5): add(snd('0576', 0, .35), RM + 9.5 + k * 1.3, .3, .5); add(paper(.35), RM + 9.7 + k * 1.3, 1.0, .3)   # fuça na mala
add(snd('0445', 0, 1.2), RM + 12, .35, .4)
for k in range(8): add(step(.45), RM + 11 + k * .45, 1.0, .1)
for k in range(22):                                                    # coração desacelera até parar
    tt_ = RM + 8 + sum(.8 + .06 * j * j / 8 for j in range(k)); 
    if tt_ < RM + 29.4: add(heart(.5 * max(.2, 1 - k / 26)), tt_, 1.0, -.1)
add(drone(14, 44, .12), RM + 12)
add(lp(snd('2452', 0, 1.5), 400), RM + 28, .5, -.1)                    # o corpo vai ao chão
add(snd('0026', 0, 1.0), RM + 29.5, .45)                               # o neon se apaga
add(drone(5, 35, .06), RM + 28)
# 19. boatos 484–500
bed('2749', 200, 484, 16.4, .25, 1.0, 1.0); bed('1880', 200, 486, 14.4, .35, 2.0, 1.0); bed('0146', 30, 484, 16.4, .12, 2.0, 1.0)
for k in range(12): add(step(.3), 485 + k * .95, 1.0, -.3 + .05 * k)
for i in range(3): t0 = 484 + 1.5 + i * 3.5; add(whoosh(.5, 400, 2500, .1), t0, 1.0, -.5 + i * .5); add(snd('qubodupImpactWood'), t0 + .55, .4, -.5 + i * .5)
# 20. raio-X 500–526 (a explicação) e 21. festa 526–540
add(hum(26, 90, .1), 500); add(drone(26, 50, .12), 500); add(whoosh(.8, 200, 3500, .15), 500.4)
for k in range(10): add(tick(.2), 500.6 + k * .12, 1.0)
add(ping(1760, 1.6, .15), 503.8); add(whoosh(1.6, 300, 1200, .12), 503)
add(ping(1320, 1.2, .12), 505.4)
add(whoosh(1.4, 6000, 800, .22), 506.6); add(snd('0026', 0, 1.0), 507.8, .1)
add(ping(980, 1.4, .13), 509.8); add(thud(55, .8, .35), 510.3)
add(whoosh(1.2, 300, 1500, .1), 512)
for k in range(14): add(heart(.4), 512.4 + k * .838, 1.0)
for k in range(5): add(lp(snd('1486', 0, 1.6), 1400) * env(int(1.6 * SR), .5, .8), 512.6 + k * 2.62, .16)
add(ping(1200, 1.4, .12), 519.4)
for k in range(8): add(thud(70, .3, .3), 519.8 + k * .897, 1.0, .1); add(tap(.25), 519.9 + k * .897)
add(whoosh(1.0, 400, 5000, .2), 524.5); add(pop(.6), 525.6)
bed('1072', 400, 526, 14.4, .45, .6, 1.2); bed('2749', 10, 526, 14.4, .35, .6, 1.2); add(snd('Dove_cooing', 0, 6), 527, .25, .4)
add(applause(7, .35), 529, 1.0)
for k in range(8): add(step(.2), 527 + k * .5, 1.0, -.8 + .2 * k)
add(ping(1046, 3.5, .22), 536.2); add(thud(48, 1.0, .35), 536.2)
add(snd('Dove_cooing', 3, 5), 536, .12)

mx = np.stack([L, Rr], 1)
mx = np.tanh(mx * 1.15) / np.tanh(1.15); mx *= .9 / max(1e-6, np.abs(mx).max())
mx[:int(.2 * SR)] *= np.linspace(0, 1, int(.2 * SR))[:, None]; mx[-int(1.5 * SR):] *= np.linspace(1, 0, int(1.5 * SR))[:, None]
OUT = os.environ.get('OUT_DIR', HERE); out = os.path.join(OUT, 'mike169_sfx.wav')
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mx * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-b:a', '128k', os.path.join(OUT, 'mike169_sfx.mp3')])
print('ok', TOTAL)
