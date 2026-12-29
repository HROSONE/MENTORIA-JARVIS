#!/usr/bin/env python3
"""OUVIDO: compara um som com descrições em palavras (modelo CLAP, gratuito, sem placa de vídeo).
  python3 videos/core/ouve.py PASTA_DO_MODELO arquivo.wav [arquivo2 …] --frases "boiling water" "sad piano music" …
  --passo 10   anda pelo arquivo de 10 em 10 s e diz o que mais parece em cada trecho
Modelo: huggingface.co/Xenova/clap-htsat-unfused (onnx/model_quantized.onnx + tokenizer.json). Frases em inglês.
Diz com o que o som PARECE; não julga gosto nem emoção: isso continua sendo do dono."""
import sys, argparse, subprocess, numpy as np, onnxruntime as ort
from tokenizers import Tokenizer
SR, NF, HOP, NM = 48000, 1024, 480, 64
def le(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], stdout=subprocess.PIPE, check=True).stdout, np.float32)
def filtros(fmin=50., fmax=14000.):
    h2m = lambda f: np.where(f < 1000, f * 3 / 200, 15 + np.log(np.maximum(f, 1e-9) / 1000) * 27 / np.log(6.4)); m2h = lambda m: np.where(m < 15, m * 200 / 3, 1000 * np.exp((m - 15) * np.log(6.4) / 27))
    p = m2h(np.linspace(h2m(np.array(fmin)), h2m(np.array(fmax)), NM + 2)); f = np.linspace(0, SR / 2, NF // 2 + 1); d = np.diff(p); r = p[None] - f[:, None]
    return np.maximum(0, np.minimum(-r[:, :-2] / d[:-1], r[:, 2:] / d[1:])) * (2 / (p[2:] - p[:-2]))
FB = filtros(); JAN = np.hanning(NF + 1)[:-1]
def mel(x):
    n = SR * 10; x = np.tile(x, n // max(1, len(x))) if 0 < len(x) < n else x; x = np.pad(x, (0, max(0, n - len(x))))[:n]; x = np.pad(x, NF // 2, mode='reflect')
    q = np.lib.stride_tricks.sliding_window_view(x, NF)[::HOP][:1001]; P = np.abs(np.fft.rfft(q * JAN, axis=1)) ** 2; return (10 * np.log10(np.maximum(1e-10, P @ FB))).astype(np.float32)
class Ouvido:
    def __init__(s, pasta):
        o = ort.SessionOptions(); o.intra_op_num_threads = 2; s.m = ort.InferenceSession(pasta + '/model_quantized.onnx', o); s.t = Tokenizer.from_file(pasta + '/tokenizer.json'); s.t.no_padding(); s.t.enable_padding(pad_id=1, pad_token='<pad>')
    def __call__(s, trechos, frases):
        e = s.t.encode_batch(frases); d = dict(input_ids=np.array([i.ids for i in e], np.int64), attention_mask=np.array([i.attention_mask for i in e], np.int64)); L = []
        for x in trechos: d['input_features'] = mel(x)[None, None]; r = dict(zip([o.name for o in s.m.get_outputs()], s.m.run(None, {i.name: d[i.name] for i in s.m.get_inputs()}))); L.append(np.asarray(r['logits_per_audio']).reshape(-1))
        L = np.array(L); p = np.exp(L - L.max(1, keepdims=True)); return p / p.sum(1, keepdims=True)
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('pasta'); a.add_argument('sons', nargs='+'); a.add_argument('--frases', nargs='+', required=True); a.add_argument('--passo', type=float, default=0); a = a.parse_args(); O = Ouvido(a.pasta)
    for p in a.sons:
        x = le(p); n = int(a.passo * SR); T = [x[i:i + SR * 10] for i in range(0, max(1, len(x) - SR), n)] if n else [x]
        for k, r in enumerate(O(T, a.frases)): i = np.argsort(-r)[:3]; print(f"{p.split('/')[-1]:34s} {k * a.passo:6.0f}s  " + '  '.join(f'{r[j] * 100:3.0f}% {a.frases[j]}' for j in i))
