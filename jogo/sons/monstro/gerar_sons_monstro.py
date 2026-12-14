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

SAIDA = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else os.path.dirname(os.path.abspath(__file__))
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

# ------------------------------------------------------------------------------------------ ambientes v2 (3 versões)
def sala_longa(a, rt=6.0, mistura=0.5, brilho=3500, semente=3):
    """reverberação longa de espaço aberto/caverna enorme (mais longa que a da mesa)"""
    from scipy.signal import fftconvolve
    g = np.random.default_rng(semente); n = int(rt * 1.1 * SR); t = np.arange(n) / SR
    ir = g.standard_normal((n, 2)).astype(np.float32) * np.exp(-6.91 * t / rt)[:, None]; ir = filtro(ir, lp=brilho)
    ir /= np.sqrt((ir ** 2).sum() / 2) + 1e-9
    out = np.zeros((len(a) + n - 1, 2), np.float32)
    for c in range(2): out[:, c] = fftconvolve(a[:, c], ir[:, c])
    seco = np.zeros_like(out); seco[:len(a)] = a
    return seco * (1 - mistura) + out * mistura * 0.5

def pad(total, notas, corte=(180, 900), periodo=17.0, fase=0.0, harm=28):
    """colchão grave que respira: várias notas levemente desafinadas, com um 'filtro' que abre e fecha devagar"""
    t = np.arange(int(total * SR)) / SR; out = np.zeros((len(t), 2), np.float32)
    c = corte[0] + (corte[1] - corte[0]) * (0.5 + 0.5 * np.sin(2 * np.pi * t / periodo + fase))
    for k, f0 in enumerate(notas):
        for lado, desaf in ((0, -0.0025), (1, 0.0025)):
            f = f0 * (1 + desaf * (1 + k * 0.3)); x = np.zeros(len(t))
            for h in range(1, harm + 1):
                if f * h > 6000: break
                amp = (1 / h) / (1 + np.exp((f * h - c) / (0.25 * c)))
                x += amp * np.sin(2 * np.pi * f * h * t + h * (k + 1) * 1.7)
            out[:, lado] += x.astype(np.float32)
    return out / (np.abs(out).max() + 1e-9)

def chamado(dur, f0, f1, vib=0.04, formante=900, semente=0):
    """canto de criatura distante: voz deslizando com vibrato e um formante de ruído (meio baleia, meio bicho)"""
    g = np.random.default_rng(semente); t = np.arange(int(dur * SR)) / SR; u = t / dur
    f = f0 + (f1 - f0) * (0.5 - 0.5 * np.cos(np.pi * u)) ; f = f * (1 + vib * np.sin(2 * np.pi * 5.5 * t) * u)
    ph = 2 * np.pi * np.cumsum(f) / SR
    v = np.sin(ph) + 0.45 * np.sin(2 * ph + 0.3) + 0.2 * np.sin(3.01 * ph)
    rui = filtro(g.standard_normal((len(t), 1)).astype(np.float32), lp=formante * 1.3, hp=formante * 0.7)[:, 0] * 2.5
    e = np.sin(np.pi * u) ** 1.5
    s = (v * 0.8 + rui * 0.25) * e; return np.stack([s, s], 1).astype(np.float32)

def brilhos(total, n, semente=5, faixa=(1800, 5200)):
    """tilintar de cristal bem baixinho: senos agudos que nascem e somem devagar, espalhados no estéreo"""
    g = np.random.default_rng(semente); out = Z(total)
    for _ in range(n):
        d = g.uniform(1.5, 4.0); t0 = g.uniform(0, total - d); f = g.uniform(*faixa)
        tt = np.arange(int(d * SR)) / SR; s = np.sin(2 * np.pi * f * tt) * np.sin(np.pi * tt / d) ** 3 * (1 + 0.3 * np.sin(2 * np.pi * 7 * tt))
        p = g.uniform(-0.8, 0.8); st = np.stack([s * (1 - p) / 2, s * (1 + p) / 2], 1).astype(np.float32)
        out = somar(out, st, t0, -6)
    return out[:int(total * SR)]

def insetos(total, semente=8):
    """bichinhos alienígenas: trens de cliques agudos que aparecem e somem (como grilos de outro planeta)"""
    g = np.random.default_rng(semente); out = Z(total)
    for _ in range(int(total / 2.2)):
        t0 = g.uniform(0, total - 2); f = g.uniform(2600, 6200); taxa = g.uniform(14, 38); d = g.uniform(0.4, 1.6)
        tt = np.arange(int(d * SR)) / SR; trem = (np.sin(2 * np.pi * taxa * tt) > 0.6).astype(float)
        s = np.sin(2 * np.pi * f * tt * (1 + 0.06 * np.sin(2 * np.pi * 3 * tt))) * trem * np.sin(np.pi * tt / d) ** 2
        p = g.uniform(-0.9, 0.9); out = somar(out, np.stack([s * (1 - p) / 2, s * (1 + p) / 2], 1).astype(np.float32), t0, g.uniform(-8, 0))
    return filtro(out[:int(total * SR)], hp=1800)

def laco(a, dur, xfade):
    n, k = int(dur * SR), int(xfade * SR); a = a[:n + k]
    if len(a) < n + k: a = np.concatenate([a, np.zeros((n + k - len(a), 2), np.float32)])
    w = np.linspace(0, 1, k)[:, None]; out = a[:n].copy(); out[:k] = a[:k] * w + a[n:n + k] * (1 - w); return out

def ambiente_vazio(dur=48.0, xf=6.0):
    """A · VAZIO CÓSMICO: colchão grave e misterioso que respira, cantos de criaturas bem longe, cristais e um vento fino"""
    T = dur + xf
    a = pad(T, [36.7, 55.0, 58.3, 87.3], corte=(150, 700), periodo=19) * db(-14)
    a += pad(T, [146.8, 155.6], corte=(300, 1400), periodo=13, fase=1.3, harm=12) * db(-28)          # meio-tom roçando: tensão
    a = somar(a, fx('0147', 30, T, 'lowpass=f=500,highpass=f=80'), 0, -20)
    for i, (t0, f0, f1) in enumerate([(4, 260, 180), (15, 310, 420), (27, 200, 150), (37, 360, 250)]):
        a = somar(a, sala_longa(chamado(3.2, f0, f1, semente=i), 7.0, 0.75), t0, -22)
    a += brilhos(T, 14) * db(-30)
    return laco(sala_longa(a, 3.5, 0.25), dur, xf)

def ambiente_caverna(dur=48.0, xf=6.0):
    """B · CAVERNA VIVA: vento uivando nas pedras, ronco grave do chão, rangidos metálicos ao longe e bichinhos alienígenas"""
    T = dur + xf
    a = somar(Z(T), fx('0147', 0, T, 'lowpass=f=1400,highpass=f=120,aphaser=type=t:speed=0.1:decay=0.6'), 0, -12)
    a = somar(a, fx('0155', 5, T, 'bandpass=f=700:w=500,afreqshift=shift=-90'), 0, -24)
    t = np.arange(int(T * SR)) / SR
    ronco = filtro(R.standard_normal((len(t), 1)).astype(np.float32), lp=70)[:, 0] * (0.7 + 0.3 * np.sin(2 * np.pi * t / 9))
    a[:len(t)] += np.stack([ronco, ronco], 1).astype(np.float32) * db(-12)
    for tt in [7.0, 22.0, 36.0]:                                                                 # rangido de metal/rocha gigante
        r = fx('1971', 2, 4, f'{tom(0.35)},lowpass=f=900')
        a = somar(a, sala_longa(env_borda(r, 1.0, 1.5), 5.0, 0.7), tt, -18)
    a += insetos(T) * db(-27)
    a = somar(a, sala_longa(chamado(2.8, 180, 120, semente=9), 7.0, 0.8), 30, -25)
    return laco(sala_longa(a, 2.5, 0.2), dur, xf)

def ambiente_tensao(dur=48.0, xf=6.0):
    """C · TENSÃO: pulso grave lento como um coração gigante, tom que sobe e desce, rugidos de criatura bem distantes"""
    T = dur + xf; a = Z(T)
    for k in range(int(T / 1.25)):                                                               # 48 batidas por minuto
        b = grave(34, 0.5, 7); a = somar(a, b, k * 1.25, -10); a = somar(a, grave(30, 0.4, 9), k * 1.25 + 0.28, -16)
    a += pad(T, [41.2, 43.65, 61.7], corte=(120, 600), periodo=11) * db(-16)                       # cluster grave desafinado
    t = np.arange(int(T * SR)) / SR
    gl = np.sin(2 * np.pi * np.cumsum(420 + 60 * np.sin(2 * np.pi * t / 16)) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 23))
    a[:len(t)] += np.stack([gl, np.roll(gl, 900)], 1).astype(np.float32) * db(-34)
    a = somar(a, fx('0147', 50, T, 'lowpass=f=600'), 0, -22)
    for tt in [12.0, 33.0]:                                                                      # um rugido distante da própria criatura
        r = fx('1166', 81.6, 2.6, f'{tom(0.45)},lowpass=f=700')
        a = somar(a, sala_longa(env_borda(r, 0.3, 1.0), 8.0, 0.85), tt, -20)
    a += brilhos(T, 8, semente=2, faixa=(900, 2200)) * db(-32)
    return laco(sala_longa(a, 2.0, 0.2), dur, xf)

if __name__ == '__main__':
    sons = [('monstro_grunhido_feliz', grunhido_feliz), ('monstro_carinho', carinho), ('monstro_fome', fome),
            ('monstro_rosnado', rosnado), ('monstro_rugido', rugido), ('monstro_susto', susto)]
    todos = []
    for nome, f in sons:
        todos.append(finalizar(f(), nome)); todos.append(Z(0.9))
    finalizar(ambiente(), 'ambiente_alien_lado_escuro', alvo_rms=-24, mono=False, laco=True)
    if True:                                                          # três versões do ambiente para o dono escolher
        finalizar(ambiente_vazio(), 'ambiente_A_vazio_cosmico', alvo_rms=-24, mono=False, laco=True)   # ESCOLHIDO: vai para o jogo como ambiente_lado_escuro.ogg
        finalizar(ambiente_caverna(), 'ambiente_B_caverna_viva', alvo_rms=-24, mono=False, laco=True)
        finalizar(ambiente_tensao(), 'ambiente_C_tensao', alvo_rms=-24, mono=False, laco=True)
    finalizar(np.concatenate(todos), 'AMOSTRA_vozes_do_monstro', alvo_rms=-17, mono=True)
