# Vozes do Musgão (gorila + alienígena) e ambiente do lado escuro da Lua.
# Feito de GRAVAÇÕES REAIS da BigSoundBank (licença livre, ver LISTA.md da biblioteca) processadas aqui:
#   gorila: arrotos graves (o "grunhido de contentamento" dos gorilas parece um arroto grave), porco, gato rosnando,
#   leões do zoológico, macacos do zoológico de Paris, zumbi; alienígena: deslocamento de frequência (afreqshift),
#   modulação em anel, flanger e um sopro de nave; ambiente: caverna, vento e chamados distantes.
#
#   python3 jogo/sons/monstro/gerar_sons_monstro.py <pasta_saida>      → .ogg (jogo) e .mp3 (para ouvir)
import os, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../videos/biblioteca3d/sons'))
from mesa import SR, BSB, filtro, resposta, grave

SAIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
os.makedirs(SAIDA, exist_ok=True)
R = np.random.default_rng(11)

def fx(fonte, ini=0.0, dur=None, af=None):
    """trecho de uma gravação do bsb passando por filtros do ffmpeg (rubberband, afreqshift, flanger…)"""
    f = os.path.join(BSB, f'{fonte}.ogg')
    if not os.path.exists(f):
        subprocess.run(['curl', '-s', '-f', f'https://bigsoundbank.com/UPLOAD/ogg/{fonte}.ogg', '-o', f], check=True)
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ini)] + (['-t', str(dur)] if dur else []) + ['-i', f]
    if af: cmd += ['-af', af]
    cmd += ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()

def tom(p, formante='shifted'):
    """muda a altura sem mudar a duração; formante 'shifted' = corpo maior junto (voz de bicho grande)"""
    return f'rubberband=pitch={p}:formant={formante}:transients=smooth'

def db(x): return 10 ** (x / 20)

def somar(base, som, t, ganho_db=0.0):
    i = int(t * SR); n = i + len(som)
    if n > len(base): base = np.concatenate([base, np.zeros((n - len(base), 2), np.float32)])
    base[i:n] += som * db(ganho_db); return base

def env_borda(a, ataque=0.008, soltura=0.08):
    n = len(a); e = np.ones(n, np.float32); k1, k2 = min(n, int(ataque * SR)), min(n, int(soltura * SR))
    if k1: e[:k1] = np.linspace(0, 1, k1)
    if k2: e[n - k2:] *= np.linspace(1, 0, k2)
    return a * e[:, None]

def reverb(a, espaco='vale', mistura=0.2):
    ir = resposta(espaco); out = np.zeros((len(a) + len(ir) - 1, 2), np.float32)
    from scipy.signal import fftconvolve
    for c in range(2): out[:, c] = fftconvolve(a[:, c], ir[:, c])
    out[:len(a)] *= 1; seco = np.zeros_like(out); seco[:len(a)] = a
    return seco * (1 - mistura) + out * mistura * 0.6

def seno(f0, f1, dur, anel=0.0, vib=0.0):
    t = np.arange(int(dur * SR)) / SR; f = f0 * (f1 / f0) ** (t / dur) * (1 + vib * np.sin(2 * np.pi * 6 * t))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    if anel: s *= np.sin(2 * np.pi * anel * t)
    s *= np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.7
    return np.stack([s, s], 1).astype(np.float32)

def ruido_grave(dur, f=(40, 160), bolhas=6.0):
    n = int(dur * SR); s = filtro(R.standard_normal((n, 1)).astype(np.float32), lp=f[1], hp=f[0])[:, 0]
    t = np.arange(n) / SR; am = np.clip(np.sin(2 * np.pi * bolhas * t + 3 * np.sin(2 * np.pi * 1.3 * t)), 0, 1) ** 2
    s = s * am * np.sin(np.pi * t / dur); return np.stack([s, s], 1).astype(np.float32)

def finalizar(a, nome, alvo_rms=-17.0, mono=True, laco=False):
    a = a - a.mean(0)
    if mono: m = a.mean(1, keepdims=True); a = np.concatenate([m, m], 1)
    rms = 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9); a *= db(alvo_rms - rms)
    a = np.tanh(a * 1.1) / np.tanh(1.1)                             # limitador suave
    pico = np.abs(a).max(); a *= min(1.0, db(-1) / (pico + 1e-9))
    if not laco:                                                     # corta a cauda que já sumiu (≤ −48 dB do pico)
        e = np.abs(a).max(1); lim = e.max() * db(-48); idx = np.nonzero(e > lim)[0]
        a = a[:min(len(a), idx[-1] + int(0.05 * SR))] if len(idx) else a
        a = env_borda(a, 0.004, 0.12)
    raw = os.path.join(SAIDA, nome + '.f32')
    a.astype(np.float32).tofile(raw)
    base = ['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw]
    subprocess.run(base + (['-ac', '1'] if mono else []) + ['-ar', '44100', '-c:a', 'libvorbis', '-q:a', '4', os.path.join(SAIDA, nome + '.ogg')], check=True)
    subprocess.run(base + ['-ar', '44100', '-c:a', 'libmp3lame', '-q:a', '3', os.path.join(SAIDA, nome + '.mp3')], check=True)
    os.remove(raw)
    print(f'{nome}: {len(a) / SR:.2f} s · rms {alvo_rms} dB')
    return a

Z = lambda s=0.0: np.zeros((int(s * SR), 2), np.float32)
ALIEN = 'afreqshift=shift=-55'          # desloca todas as frequências: harmônicos "errados", soa de outro mundo

# ------------------------------------------------------------------------------------------ 1. grunhido feliz
def grunhido_feliz():
    a = Z(2.0)
    for t, b in [(0.0, '3250'), (0.42, '3252'), (0.8, '3254')]:
        g = env_borda(fx(b, 0, 0.9, tom(0.5)))
        a = somar(a, filtro(g, lp=2600), t, 0)
        a = somar(a, filtro(fx(b, 0, 0.9, f'{tom(0.5)},{ALIEN}'), lp=3000), t, -9)
    for t, (i, d) in [(0.05, (0.6, 0.2)), (0.48, (1.74, 0.22)), (0.86, (2.08, 0.24))]:
        a = somar(a, env_borda(fx('1658', i, d, tom(0.45))), t, -10)
    a = somar(a, reverb(seno(420, 1250, 0.28, anel=37), 'corredor', 0.4), 1.25, -20)   # piado alienígena no fim
    return reverb(a, 'vale', 0.12)

# ------------------------------------------------------------------------------------------ 2. carinho (ronronado grave)
def carinho():
    a = Z(2.6)
    r = fx('1888', 1.1, 2.4, f'{tom(0.42)},lowpass=f=1100,tremolo=f=21:d=0.55')
    a = somar(a, env_borda(r, 0.12, 0.5), 0.15, 0)
    a = somar(a, env_borda(fx('3251', 0, 0.8, tom(0.55))), 0.0, -5)
    a = somar(a, env_borda(fx('1888', 1.1, 2.4, f'{tom(0.42)},afreqshift=shift=90,lowpass=f=2500'), 0.2, 0.6), 0.15, -15)
    return reverb(a, 'vale', 0.1)

# ------------------------------------------------------------------------------------------ 3. fome (gemido + barriga)
def fome():
    a = Z(2.8)
    a = somar(a, env_borda(fx('2109', 0.0, 2.3, f'{tom(0.72)},lowpass=f=2800'), 0.05, 0.6), 0.1, 0)
    a = somar(a, env_borda(fx('1887', 2.3, 0.9, tom(0.55)), 0.05, 0.4), 0.9, -6)
    a = somar(a, ruido_grave(1.1), 1.55, -4)                                              # ronco de barriga
    a = somar(a, reverb(seno(640, 170, 1.0, anel=29, vib=0.03), 'corredor', 0.35), 0.5, -21)  # lamento alienígena
    return reverb(a, 'vale', 0.12)

# ------------------------------------------------------------------------------------------ 4. rosnado bravo
def rosnado():
    a = Z(2.3)
    a = somar(a, env_borda(fx('1888', 1.5, 2.0, tom(0.38)), 0.08, 0.3), 0.0, 0)
    a = somar(a, env_borda(fx('2106', 6.2, 0.9, tom(0.6)), 0.05, 0.3), 0.55, -4)
    a = somar(a, env_borda(fx('1888', 1.5, 2.0, f'{tom(0.38)},afreqshift=shift=-45,flanger=delay=3:depth=4:speed=0.7'), 0.1, 0.4), 0.0, -9)
    t = np.arange(len(a)) / SR; anel = (np.sin(2 * np.pi * 48 * t)[:, None] * a) * 0.25
    a = np.tanh((a + anel) * 1.6) / 1.6
    return reverb(filtro(a, lp=3400), 'vale', 0.15)

# ------------------------------------------------------------------------------------------ 5. rugido (gorila + leão + alien)
def rugido():
    a = Z(3.6)
    leao = env_borda(fx('1166', 81.6, 2.6, tom(0.62)), 0.05, 0.7)
    a = somar(a, leao, 0.35, 0)
    a = somar(a, env_borda(fx('1881', 0, 1.2, tom(0.45)), 0.01, 0.4), 0.3, -3)
    a = somar(a, env_borda(fx('2108', 6.1, 0.9, tom(0.55)), 0.02, 0.4), 0.42, -6)
    a = somar(a, grave(38, 1.3, 2.5), 0.3, -4)
    # brilho alienígena: o mesmo rugido uma oitava e meia acima, deslocado e com flanger
    a = somar(a, env_borda(fx('1166', 81.6, 2.6, f'{tom(1.45)},afreqshift=shift=210,flanger=delay=2:depth=6:speed=0.4'), 0.2, 0.8), 0.45, -15)
    # inspiração ao contrário antes do rugido
    sw = fx('1166', 81.6, 0.7, tom(0.62))[::-1].copy(); sw = env_borda(sw, 0.4, 0.02)
    a = somar(a, sw, 0.0, -12)
    return reverb(a, 'vale', 0.25)

# ------------------------------------------------------------------------------------------ 6. susto (grito curto)
def susto():
    a = Z(1.3)
    a = somar(a, env_borda(fx('1004', 69.95, 0.7, tom(0.72))), 0.0, 0)
    a = somar(a, env_borda(fx('1659', 1.96, 0.3, tom(0.8))), 0.05, -6)
    a = somar(a, env_borda(fx('1004', 69.95, 0.7, f'{tom(0.72)},afreqshift=shift=-80')), 0.0, -9)
    a = somar(a, reverb(seno(300, 1600, 0.35, anel=41), 'corredor', 0.4), 0.2, -18)
    return reverb(a, 'vale', 0.15)

# ------------------------------------------------------------------------------------------ 7. ambiente alienígena (laço)
def ambiente(dur=44.0, xfade=4.0):
    total = dur + xfade; a = Z(total)
    a = somar(a, fx('2135', 0, total, 'lowpass=f=2600'), 0, -4)                          # caverna
    a = somar(a, fx('0147', 20, total, 'lowpass=f=700'), 0, -12)                          # vento ao longe
    t = np.arange(int(total * SR)) / SR
    dr = (np.sin(2 * np.pi * 55 * t) + 0.8 * np.sin(2 * np.pi * 55.6 * t) + 0.35 * np.sin(2 * np.pi * 82.7 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 11))
    a[:len(dr)] += np.stack([dr, np.roll(dr, 400)], 1).astype(np.float32) * db(-30)       # zumbido grave
    for tt, ini in [(5.0, 3.0), (18.5, 26.0), (31.0, 38.0)]:                               # chamados de bichos lá longe
        c = env_borda(fx('1004', ini, 3.2, f'{tom(0.5)},afreqshift=shift=-120,lowpass=f=1800'), 0.4, 1.0)
        a = somar(a, reverb(c, 'vale', 0.6), tt, -17)
    for tt in [11.0, 26.0]:                                                                # nave passando ao contrário, bem longe
        nv = fx('1971', 0, 6, f'{tom(0.5)},lowpass=f=1500')[::-1].copy()
        a = somar(a, reverb(env_borda(nv, 1.5, 1.5), 'vale', 0.5), tt, -20)
    for tt in sorted(R.uniform(2, dur - 2, 9)):                                            # cristais tilintando
        p = fx('2380', 0, 0.25, f'{tom(float(R.choice([0.75, 1.0, 1.26, 1.5])), "preserved")},aecho=0.8:0.6:180|340:0.45|0.3')
        a = somar(a, reverb(p, 'vale', 0.5), tt, -26 + float(R.uniform(-3, 2)))
    a = a[:int(total * SR)]
    n, k = int(dur * SR), int(xfade * SR)                                                  # emenda: o fim entra no começo
    w = np.linspace(0, 1, k)[:, None]
    out = a[:n].copy(); out[:k] = a[:k] * w + a[n:n + k] * (1 - w)
    return out

if __name__ == '__main__':
    sons = [('monstro_grunhido_feliz', grunhido_feliz), ('monstro_carinho', carinho), ('monstro_fome', fome),
            ('monstro_rosnado', rosnado), ('monstro_rugido', rugido), ('monstro_susto', susto)]
    todos = []
    for nome, f in sons:
        todos.append(finalizar(f(), nome)); todos.append(Z(0.9))
    finalizar(ambiente(), 'ambiente_alien_lado_escuro', alvo_rms=-24, mono=False, laco=True)
    finalizar(np.concatenate(todos), 'AMOSTRA_vozes_do_monstro', alvo_rms=-17, mono=True)
