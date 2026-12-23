"""Transforma o que assar.js mediu nas texturas do jogo. uso: python3 preparar.py <pasta de assar.js> <pasta das ferramentas KTX (bin/toktx, lib)>
   chao_dia.ktx2 / chao_noite.ktx2: vermelho = sol no chão (borda macia), alfa = claridade do céu no chão, 4096 px (16 cm por ponto)
   altura_dia.png / altura_noite.png: altura (0,2 m por nível) até onde a sombra sobe, 2048 px, para paredes, telhados, carros e pessoas"""
import sys, os, subprocess
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, maximum_filter, zoom
E, K = sys.argv[1:3]; AQUI = os.path.dirname(os.path.abspath(__file__)); N = 4096; M = 640 / N          # metros por ponto
ceu = np.fromfile(E + '/ceu.bin', np.uint8).reshape(1024, 1024).astype(np.float32) / 255
ceu = np.clip(zoom(gaussian_filter(ceu, .8), 4, order=1), 0, 1)
for q in sys.argv[3:] or ('dia', 'noite'):
    H = np.fromfile(f'{E}/altura_{q}.bin', np.uint8).reshape(N, N).astype(np.float32) / 5
    s = (H > .55).astype(np.float32)
    # quanto mais alto o que faz a sombra, mais macia a borda
    alto = gaussian_filter(maximum_filter(H, 9), 6); a = np.clip(alto / 26, 0, 1)
    b1, b2, b3 = (gaussian_filter(s, x / M) for x in (.10, .28, .62))
    som = np.where(a < .4, b1 + (b2 - b1) * (a / .4), b2 + (b3 - b2) * ((a - .4) / .6))
    sol = 1 - np.clip(som, 0, 1)
    im = np.dstack([sol, sol, sol, ceu]); im = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(im, 'RGBA').save(f'{E}/chao_{q}.png')
    h = H.reshape(2048, 2, 2048, 2).max(axis=(1, 3)); Image.fromarray(np.clip(h * 5, 0, 255).astype(np.uint8), 'L').save(f'{AQUI}/altura_{q}.png', optimize=True)
    subprocess.run([K + '/bin/toktx', '--t2', '--encode', 'etc1s', '--clevel', '2', '--qlevel', '160', '--assign_oetf', 'linear', '--genmipmap', '--threads', '4', f'{AQUI}/chao_{q}.ktx2', f'{E}/chao_{q}.png'], check=True, env={**os.environ, 'LD_LIBRARY_PATH': K + '/lib'})
