"""O canto: pega a fala do personagem, acha cada sílaba e estica e afina nas notas pedidas.
A voz continua sendo a mesma; o que muda é a altura e a duração (vocoder WORLD)."""
import numpy as np

VOG = set('aeiouáéíóúâêôãõàü')
PASSO = .005                                                     # 5 ms por quadro


def alinha(y16, silabas, modelo):
    """Hora de cada letra na gravação. Devolve, por sílaba, (começo, começo da vogal, fim da vogal, fim)."""
    import torch, torchaudio
    proc, rede = modelo
    voc = proc.tokenizer.get_vocab(); barra = voc.get('|')
    ids, dono, eh_vog = [], [], []
    for k, (s, comeca) in enumerate(silabas):
        if comeca and k:
            ids.append(barra); dono.append(-1); eh_vog.append(False)
        for c in s.lower():
            if c in voc:
                ids.append(voc[c]); dono.append(k); eh_vog.append(c in VOG)
    with torch.inference_mode():
        e = torch.log_softmax(rede(proc(y16, sampling_rate=16000, return_tensors='pt').input_values).logits, -1)
        a, p = torchaudio.functional.forced_align(e, torch.tensor([ids]), blank=proc.tokenizer.pad_token_id)
    a, q = a[0].tolist(), len(y16) / 16000 / e.shape[1]
    # quadros de cada letra, na ordem
    t, j, ant = [[None, None] for _ in ids], -1, None
    for i, x in enumerate(a):
        if x != proc.tokenizer.pad_token_id and x != ant:
            j += 1; t[j][0] = i * q
        if x != proc.tokenizer.pad_token_id:
            t[j][1] = (i + 1) * q
        ant = x
    fora = []
    for k in range(len(silabas)):
        m = [i for i in range(len(ids)) if dono[i] == k]
        if not m:
            raise ValueError(f'não consegui achar a sílaba "{silabas[k][0]}" na gravação')
        v = [i for i in m if eh_vog[i]] or m
        prox = next((t[i][0] for i in range(m[-1] + 1, len(ids)) if dono[i] >= 0), None)
        aberta = v[-1] == m[-1]
        # sílaba fechada (tal, mar): a vogal vai até a letra que fecha
        fora.append([t[m[0]][0], t[v[0]][0], t[v[-1]][1] if aberta else t[v[-1] + 1][0], t[m[-1]][1], prox, aberta])
    s = []
    for k, (c, v0, v1, f, prox, aberta) in enumerate(fora):
        fim = min(prox, f + .18) if prox is not None else min(len(y16) / 16000, f + .22)
        v1 = fim - .015 if aberta else max(v1, v0 + .05)         # sílaba aberta: a vogal vai até a próxima letra
        v1 = max(v1, v0 + .04)
        s.append((max(0, c - .01), v0, v1, max(fim, v1)))
    return s


def canta(y, sr, silabas, notas, bpm, modelo, oitava=0):
    """y é a letra FALADA pelo personagem. Devolve o áudio cantado e a lista (sílaba, hora, duração, nota)."""
    import pyworld as pw, librosa
    y = np.ascontiguousarray(y, np.float64)
    al = alinha(librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=16000), silabas, modelo)
    f0, t = pw.harvest(y, sr, f0_floor=60, f0_ceil=600, frame_period=PASSO * 1000)
    f0 = pw.stonemask(y, f0, t, sr)
    sp, ap = pw.cheaptrick(y, f0, t, sr), pw.d4c(y, f0, t, sr)
    beat = 60 / bpm; folga = .25                                 # espaço para a primeira consoante
    hora, alvo, k = folga, [], 0
    for n, b in notas:
        if n is not None:
            alvo.append((k, hora, b * beat, n + 12 * oitava)); k += 1
        hora += b * beat
    N = int((hora + .35) / PASSO)
    de = np.full(N, -1.); f = np.zeros(N); ganho = np.zeros(N); voz = np.zeros(N, bool); info = []
    for i, (k, h, d, n) in enumerate(alvo):
        c, v0, v1, fim = al[k]
        ini = h - min(v0 - c, .16)                               # a consoante vem antes, a vogal cai no tempo
        seg = alvo[i + 1] if i + 1 < len(alvo) else None
        if seg and seg[1] - (h + d) < .02:                       # nota colada na próxima: deixa lugar pra consoante dela
            c2, w0 = al[seg[0]][0], al[seg[0]][1]; ate = seg[1] - min(w0 - c2, .16)
        else:
            ate = h + d - .04
        coda = min(fim - v1, .14, max(0, (ate - h) * .4))
        va, vb = v0 + (v1 - v0) * .12, v1 - (v1 - v0) * .15      # o miolo limpo da vogal é o que estica
        x = np.array([ini, h, h + min(.05, (ate - h) * .2), ate - coda - .02, ate - coda, ate])
        o = np.array([h - (h - ini) - h + v0, v0, va, vb, v1, v1 + coda])
        x = np.maximum.accumulate(x + np.arange(6) * 1e-6)
        q = np.arange(max(0, int(ini / PASSO)), min(N, int(ate / PASSO) + 1)); tq = q * PASSO
        de[q] = np.interp(tq, x, o)
        voz[q] = (tq >= h - .005) & (tq <= ate - coda)
        f[q] = n
        g = np.ones(len(q)); r = max(2, int(.02 / PASSO)); g[:r] *= np.linspace(.3, 1, r)
        cola = seg and seg[1] - (h + d) < .02
        r = int((.02 if cola else min(.18, d * .3)) / PASSO); g[-r:] *= np.linspace(1, .6 if cola else 0, r)
        ganho[q] = g; info.append((silabas[k][0], h, d, n))
    # altura: nota firme, com passagem macia entre as notas. Só nota de mais de 2 s ganha, no fim, um vibrato leve
    usa = f > 0; idx = np.arange(N); alt = np.interp(idx, idx[usa], f[usa])
    jan = np.hanning(int(.13 / PASSO) | 1); alt = np.convolve(np.pad(alt, len(jan) // 2, mode='edge'), jan / jan.sum(), 'valid')
    vib = np.zeros(N)
    for k, h, d, n in alvo:
        q = np.arange(int(h / PASSO), min(N, int((h + d) / PASSO))); s = q * PASSO - h
        alt[q] -= .35 * np.exp(-s / .05) * (k == 0 or d > .7)     # entra um tiquinho por baixo, como quem canta
        if d > 2:
            vib[q] = .14 * np.clip((s - 1.) / .8, 0, 1) * np.sin(2 * np.pi * 5 * s)
    hz = 440 * 2 ** ((alt + vib - 69) / 12)
    fr = np.clip(de / PASSO, 0, len(f0) - 1.001); a = fr.astype(int); w = (fr - a)[:, None]
    lsp = np.log(sp + 1e-16); SP = np.exp(lsp[a] * (1 - w) + lsp[a + 1] * w); AP = ap[a] * (1 - w) + ap[a + 1] * w
    son = f0[np.clip(np.round(fr).astype(int), 0, len(f0) - 1)] > 0
    F = np.where((voz | son) & (de >= 0), hz, 0.)
    AP[voz] = np.minimum(AP[voz], np.linspace(.02, .75, AP.shape[1])[None] ** 1.2 + .02)   # vogal cantada tem menos ar
    SP[de < 0] = 1e-16
    z = pw.synthesize(F, np.ascontiguousarray(SP), np.ascontiguousarray(np.clip(AP, 0, 1)), sr, PASSO * 1000)
    g = np.interp(np.arange(len(z)) / sr / PASSO, idx, ganho)
    canta.altura = np.where(ganho > .02, F, 0.)                 # a cada 5 ms, pro cantor saber a nota exata
    return (z * g).astype(np.float32), [(s, round(h, 3), round(d, 3), n) for s, h, d, n in info]
