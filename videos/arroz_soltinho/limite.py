"""Segurador de pico: olha 4 ms à frente e solta em 60 ms. Só age no estalo; o resto do som não muda."""
import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
def segura(x, teto=.60, SR=48000):
    p = maximum_filter1d(np.abs(x if x.ndim == 1 else np.abs(x).max(1)), 385); q = np.minimum(1, teto / np.maximum(p, 1e-9)); m = -(-len(q) // 48); b = np.concatenate([q, np.ones(m * 48 - len(q))]).reshape(-1, 48).min(1); k = np.exp(-1 / 60); o = np.ones(m); a = 1.
    for i, v in enumerate(b): a = min(v, 1 - (1 - a) * k); o[i] = a
    g = np.minimum(uniform_filter1d(np.interp(np.arange(len(q)), np.arange(m) * 48 + 24, o), 97), q); return x * (g if x.ndim == 1 else g[:, None]), 100 * np.mean(o < .89)
